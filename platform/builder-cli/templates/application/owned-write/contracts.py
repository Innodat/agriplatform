"""Owner seed: bounded reference DTOs. Client fields never establish authority."""
import json,re
from datetime import datetime,timezone
from typing import Literal,Annotated
from uuid import UUID
from pydantic import BaseModel,ConfigDict,field_validator,Field

Identifier=Annotated[str,Field(pattern=r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',json_schema_extra={'format':'uuid','not':{'const':'00000000-0000-0000-0000-000000000000'}})]
Label=Annotated[str,Field(min_length=1,max_length=80,pattern=r'^[A-Za-z0-9][A-Za-z0-9 ._-]{0,79}$')]
UtcTimestamp=Annotated[str,Field(json_schema_extra={'format':'date-time','description':'UTC timestamp'})]

class Closed(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)

def identifier(value):
    if type(value) is not str:raise ValueError('identifier')
    parsed=UUID(value)
    if not parsed.int or str(parsed)!=value:raise ValueError('identifier')
    return value

def object_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('duplicate')
        result[key]=value
    return result

def json_object(raw):
    return json.loads(raw,object_pairs_hook=object_pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('constant')))

class Create(Closed):
    operation_id:Identifier
    label:Label
    @field_validator('operation_id')
    @classmethod
    def operation(cls,value):return identifier(value)
    @field_validator('label')
    @classmethod
    def bounded(cls,value):
        if re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 ._-]{0,79}',value,flags=re.ASCII) is None:raise ValueError('label')
        return value

class Receipt(Closed):
    result_version:Literal[1]
    command_type:Literal['reference.record.create']
    operation_id:Identifier
    org_id:Identifier
    record_id:Identifier
    created_by_actor_id:Identifier
    created_at:UtcTimestamp
    @field_validator('result_version',mode='before')
    @classmethod
    def exact_version(cls,value):
        if type(value) is not int or value!=1:raise ValueError('version')
        return value
    @field_validator('operation_id','org_id','record_id','created_by_actor_id')
    @classmethod
    def ids(cls,value):return identifier(value)
    @field_validator('created_at')
    @classmethod
    def utc(cls,value):
        dt=datetime.fromisoformat(value)
        if dt.tzinfo is None or dt.utcoffset()!=timezone.utc.utcoffset(dt):raise ValueError('timestamp')
        return value

class Record(Closed):
    id:Identifier
    org_id:Identifier
    label:Label
    created_by_actor_id:Identifier
    created_at:UtcTimestamp
    updated_by_actor_id:Identifier
    updated_at:UtcTimestamp
    @field_validator('id','org_id','created_by_actor_id','updated_by_actor_id')
    @classmethod
    def ids(cls,value):return identifier(value)
    @field_validator('label')
    @classmethod
    def bounded(cls,value):return Create.bounded(value)
    @field_validator('created_at','updated_at')
    @classmethod
    def utc(cls,value):return Receipt.utc(value)

class Unresolved(Closed):
    status:Literal['unresolved']='unresolved'
    operation_id:Identifier
    @field_validator('operation_id')
    @classmethod
    def ids(cls,value):return identifier(value)
