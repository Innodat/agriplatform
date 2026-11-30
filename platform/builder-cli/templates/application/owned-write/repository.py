"""Owner seed: atomic owned records and compact receipts under restricted runtime."""
import asyncio,json,time
from datetime import timezone
from uuid import uuid4
import psycopg
from psycopg.rows import dict_row
from sqlalchemy.engine import make_url
from command_fingerprint import CommandFingerprint,create_fingerprint,verify_fingerprint,FingerprintError
from transaction_context import Budget,VerifiedContext,OutcomeKey,WriteError
from async_transaction_context import transaction,execute,outcome_lock
from contracts import Receipt,Record
from keys import Keyring

COMMAND='reference.record.create'

def document(context,label):
    return {'command_type':COMMAND,'command_version':1,'org_id':context.org_id,'executor_account_id':context.account_id,'payload':{'label':label}}

def stamp(value):return value.astimezone(timezone.utc).isoformat()

def verified_receipt(row,context,operation,keys):
    try:
        fingerprint=CommandFingerprint(row['fingerprint_version'],row['fingerprint_algorithm'],row['fingerprint_key_id'],bytes(row['fingerprint_digest']))
        # Lookup has no submitted command; verify metadata/key availability without
        # treating a dummy-document mismatch as proof of absent execution.
        verify_fingerprint({},fingerprint,keys=keys)
        result=Receipt.model_validate(row['result'])
        if (result.org_id,result.operation_id,result.record_id,result.created_by_actor_id)!=(context.org_id,operation,str(row['record_id']),str(row['created_by_actor_id'])):raise ValueError()
        if result.created_at!=stamp(row['created_at']):raise ValueError()
        return result.model_dump(),fingerprint
    except Exception:raise WriteError('operation_verification_unavailable') from None

class Repository:
    def __init__(self,url,keyring):
        try:
            parsed=make_url(url)
            if parsed.drivername!='postgresql+psycopg' or parsed.username!='reference_runtime' or parsed.query:raise ValueError()
            if type(keyring) is not Keyring:raise ValueError()
            self.url=parsed.set(drivername='postgresql').render_as_string(hide_password=False)
            self.keyring=keyring
        except Exception:raise ValueError('reference_database_configuration_invalid') from None
    def __repr__(self):return '<Repository redacted>'
    async def run(self,kind,context,budget,operation=None,label=None,record=None):
        # Every request uses a dedicated transport, never reused after cancellation.
        # Finish libpq before driver cleanup so stalled rollback cannot extend
        # the original deadline. A timeout never claims transaction rollback.
        connection=None;driver=None;expiry=None
        try:
            async with asyncio.timeout_at(budget.deadline):
                connection=await psycopg.AsyncConnection.connect(self.url,connect_timeout=max(1,min(3,int(budget.remaining()))),row_factory=dict_row)
                driver=connection
                expiry=asyncio.get_running_loop().call_at(budget.deadline,driver.pgconn.finish)
                return await self.local(connection,kind,context,budget,operation,label,record)
        except asyncio.CancelledError:
            raise
        except WriteError as error:
            if str(error)=='execution_timeout' and kind=='create':raise WriteError('outcome_unresolved') from None
            raise
        except Exception:
            raise WriteError('outcome_unresolved' if kind=='create' else 'operation_verification_unavailable') from None
        finally:
            if expiry is not None:expiry.cancel()
            if driver is not None:driver.pgconn.finish()
            if connection is not None:
                try:
                    # Local finish makes cleanup independent of server/network wait.
                    async with asyncio.timeout(.1):await connection.close()
                except BaseException:pass
    async def local(self,conn,kind,context,budget,operation,label,record):
        value=None
        async with transaction(conn,budget,context):
            if kind=='read':
                cursor=await execute(conn,budget,'SELECT id,org_id,label,created_by_actor_id,created_at,updated_by_actor_id,updated_at FROM reference.record WHERE id=%(id)s AND org_id=%(org)s',{'id':record,'org':context.org_id})
                row=await cursor.fetchone()
                if row is None:return None
                values={k:str(v) if k in ('id','org_id','created_by_actor_id','updated_by_actor_id') else stamp(v) if k in ('created_at','updated_at') else v for k,v in row.items()}
                value=Record.model_validate(values).model_dump()
            else:
                key=OutcomeKey('reference',context.org_id,context.account_id,COMMAND,operation)
                if kind=='create':await outcome_lock(conn,budget,key,context)
                cursor=await execute(conn,budget,'SELECT * FROM reference.operation_outcome WHERE org_id=%(org)s AND account_id=%(account)s AND command_type=%(command)s AND operation_id=%(operation)s',{'org':context.org_id,'account':context.account_id,'command':COMMAND,'operation':operation})
                row=await cursor.fetchone()
                if row is not None:
                    receipt,fingerprint=verified_receipt(row,context,operation,self.keyring.keys)
                    if kind=='create' and not verify_fingerprint(document(context,label),fingerprint,keys=self.keyring.keys):raise WriteError('operation_payload_mismatch')
                    value=(False,receipt) if kind=='create' else receipt
                elif kind=='create':
                    fingerprint=create_fingerprint(document(context,label),key_id=self.keyring.active,key=self.keyring.keys[self.keyring.active])
                    cursor=await execute(conn,budget,'INSERT INTO reference.record(id,org_id,label) VALUES(%(id)s,%(org)s,%(label)s) RETURNING id,created_by_actor_id,created_at',{'id':str(uuid4()),'org':context.org_id,'label':label})
                    row=await cursor.fetchone()
                    receipt=Receipt(result_version=1,command_type=COMMAND,operation_id=operation,org_id=context.org_id,record_id=str(row['id']),created_by_actor_id=str(row['created_by_actor_id']),created_at=stamp(row['created_at'])).model_dump()
                    await execute(conn,budget,'INSERT INTO reference.operation_outcome(org_id,account_id,command_type,operation_id,record_id,fingerprint_version,fingerprint_algorithm,fingerprint_key_id,fingerprint_digest,result) VALUES(%(org)s,%(account)s,%(command)s,%(operation)s,%(record)s,%(version)s,%(algorithm)s,%(key)s,%(digest)s,CAST(%(result)s AS jsonb))',{'org':context.org_id,'account':context.account_id,'command':COMMAND,'operation':operation,'record':receipt['record_id'],'version':fingerprint.version,'algorithm':fingerprint.algorithm,'key':fingerprint.key_id,'digest':fingerprint.digest,'result':json.dumps(receipt)})
                    value=True,receipt
        return value
