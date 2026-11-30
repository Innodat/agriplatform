"""Controlled owner commands; authenticated database login determines authority."""
import json,re
from datetime import date,datetime,timezone
from typing import Annotated,Literal
from uuid import UUID
from pydantic import Field,TypeAdapter,field_validator,model_validator
from contracts import Closed,identifier,iso_date
from access_client import object_pairs
class OperationError(Exception):
    def __init__(self,code):self.code=code;super().__init__(code)
class Scope(Closed):
    kind:Literal['organization']
    org_id:UUID
    @field_validator('org_id')
    @classmethod
    def valid(cls,v):return identifier(v)
class CreatePayload(Closed):
    employment_id:UUID
    person_id:UUID
    expected_absent:Literal[True]
    @field_validator('employment_id','person_id')
    @classmethod
    def valid(cls,v):return identifier(v)
class PeriodPayload(Closed):
    employment_id:UUID
    period_id:UUID
    start_date:str
    end_date:str|None
    expected_revision:Annotated[str,Field(strict=True,pattern=r'^[1-9][0-9]{0,18}$')]
    @field_validator('employment_id','period_id')
    @classmethod
    def valid(cls,v):return identifier(v)
    @field_validator('start_date','end_date')
    @classmethod
    def dates(cls,v):return iso_date(v).isoformat() if v is not None else None
    @field_validator('expected_revision')
    @classmethod
    def revision(cls,v):
        if int(v)>9223372036854775807:raise ValueError('revision')
        return v
    @model_validator(mode='after')
    def ordered(self):
        if self.end_date is not None and self.end_date<self.start_date:raise ValueError('date')
        return self
class Envelope(Closed):
    schema_version:Literal[1]
    operation_id:UUID
    scope:Scope
    reason_code:Literal['initial_setup','synthetic_fixture','identity_adoption','access_change','setup_correction']
    evidence_ref:Annotated[str,Field(strict=True,pattern=r'^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,255}$')]|None=None
    @field_validator('operation_id')
    @classmethod
    def valid(cls,v):return identifier(v)
    @field_validator('evidence_ref')
    @classmethod
    def evidence(cls,v):
        if v is not None and '://' in v:raise ValueError('evidence')
        return v
class CreateCommand(Envelope):
    command:Literal['employment.create']
    payload:CreatePayload
class PeriodCommand(Envelope):
    command:Literal['employment.period_add']
    payload:PeriodPayload
Command=Annotated[CreateCommand|PeriodCommand,Field(discriminator='command')]

def parse_command(raw):
    try:
        if type(raw) is not bytes or len(raw)>65536:raise ValueError()
        value=json.loads(raw.decode('utf-8'),object_pairs_hook=object_pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError()))
        if type(value) is not dict or type(value.get('schema_version')) is not int:raise ValueError()
        if value.get('command')=='employment.create' and type(value.get('payload',{}).get('expected_absent')) is not bool:raise ValueError()
        return TypeAdapter(Command).validate_python(value)
    except Exception:raise OperationError('command_invalid') from None

def receipt(value,command,operation,org,employment,person=None,period=None):
    try:
        if type(value) is not dict or set(value)!={'operation_id','status','result','command_version','result_version','committed_at'} or value['status']!='committed' or value['operation_id']!=str(operation) or type(value['command_version']) is not int or value['command_version']!=1 or type(value['result_version']) is not int or value['result_version']!=1:raise ValueError()
        result=value['result'];target=result['target']
        expected={'org_id':str(org),'employment_id':str(employment)}
        if command=='employment.create':expected['person_id']=str(person)
        elif period is not None:expected['period_id']=str(period)
        if set(result)!={'command','target','disposition','revision','event_id'} or result['command']!=command or result['disposition']!=('created' if command=='employment.create' else 'changed') or not re.fullmatch(r'[1-9][0-9]{0,18}',result['revision']) or int(result['revision'])>9223372036854775807 or not identifier(result['event_id']):raise ValueError()
        if set(target)!=({'org_id','employment_id','person_id'} if command=='employment.create' else {'org_id','employment_id','period_id'}) or any(target[k]!=v for k,v in expected.items()):raise ValueError()
        for v in target.values():identifier(v)
        instant=datetime.fromisoformat(value['committed_at'])
        if instant.tzinfo is None or instant.utcoffset()!=timezone.utc.utcoffset(instant):raise ValueError()
        return value
    except Exception:raise OperationError('operation_verification_unavailable') from None

def mapped(error):
    state=getattr(error,'sqlstate',None) or getattr(getattr(error,'orig',None),'sqlstate',None)
    code={'42501':'access_denied','P0002':'operation_conflict','P0003':'operation_payload_mismatch','23505':'operation_conflict','23P01':'period_overlap','23503':'operation_conflict','23514':'command_invalid','22023':'command_invalid','22007':'command_invalid','22008':'command_invalid','22P02':'command_invalid','22003':'command_invalid','55P03':'operation_busy','57014':'operation_busy'}.get(state,'operation_unavailable')
    return OperationError(code)

async def reference_person(connection,command):
    try:
        async with connection.transaction():
            await connection.execute("SELECT set_config('statement_timeout','2000',true),set_config('lock_timeout','1000',true),set_config('TimeZone','UTC',true)")
            cur=await connection.execute('SELECT people.command_reference(%s,%s,%s,%s)',(command.command,command.scope.org_id,command.payload.employment_id,getattr(command.payload,'person_id',None)))
            return identifier((await cur.fetchone())[0])
    except Exception as error:raise mapped(error) from None

async def execute(connection,raw,setup_client):
    import time
    command=parse_command(raw)
    from psycopg.pq import TransactionStatus
    if connection.info.transaction_status!=TransactionStatus.IDLE:raise OperationError('connection_busy')
    # Resolve exact person and observe external references before owner locks.
    person=await reference_person(connection,command)
    try:await setup_client.references(command.scope.org_id,person,time.monotonic()+3)
    except Exception:raise OperationError('operation_verification_unavailable') from None
    normalized=command.model_dump(mode='json',exclude_none=False)
    try:
        async with connection.transaction():
            await connection.execute("SELECT set_config('statement_timeout','5000',true),set_config('lock_timeout','2000',true),set_config('TimeZone','UTC',true)")
            cur=await connection.execute('SELECT people.execute_command(%s::jsonb)',(json.dumps(normalized,separators=(',',':')),))
            value=(await cur.fetchone())[0]
            result=receipt(value,command.command,command.operation_id,command.scope.org_id,command.payload.employment_id,person,getattr(command.payload,'period_id',None))
        return result
    except OperationError:raise
    except Exception as error:raise mapped(error) from None

async def outcome(connection,command,operation,org,employment,person=None):
    if command not in ('employment.create','employment.period_add'):raise OperationError('command_invalid')
    try:
        operation=identifier(operation);org=identifier(org);employment=identifier(employment);person=identifier(person) if person else None
        async with connection.transaction():
            await connection.execute("SELECT set_config('statement_timeout','3000',true),set_config('lock_timeout','1000',true),set_config('TimeZone','UTC',true)")
            cur=await connection.execute('SELECT people.command_outcome(%s,%s,%s,%s,%s)',(command,org,employment,person,operation));value=(await cur.fetchone())[0]
            if value=={'operation_id':str(operation),'status':'unresolved'}:return value
            return receipt(value,command,operation,org,employment,person)
    except OperationError:raise
    except Exception as error:raise mapped(error) from None
