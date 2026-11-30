"""Closed minimum People read variants; dates/revisions retain exact wire meaning."""
from datetime import date,datetime,timezone
from typing import Annotated,Literal
from uuid import UUID
from pydantic import BaseModel,ConfigDict,Field,field_validator,model_validator
import re
class Closed(BaseModel):model_config=ConfigDict(extra='forbid')
class References(Closed):
    org_id:UUID
    person_id:UUID
    @field_validator('org_id','person_id')
    @classmethod
    def nonzero(cls,v):
        if not v.int:raise ValueError('identifier')
        return v
class Observation(References):observed_at:datetime
class NotFound(Observation):status:Literal['not_found']
class Found(Observation):
    status:Literal['found']
    employment_id:UUID
    revision:Annotated[str,Field(pattern=r'^[1-9][0-9]{0,18}$')]
    has_periods:bool
class Period(Closed):
    period_id:UUID
    start_date:date
    end_date:date|None
class EffectiveBase(Observation):
    status:Literal['effective']
    employment_id:UUID
    revision:Annotated[str,Field(pattern=r'^[1-9][0-9]{0,18}$')]
    as_of_date:date
class EffectivePeriod(EffectiveBase):
    employment_state:Literal['current','future','ended']
    period:Period
class EffectiveSetup(EffectiveBase):
    employment_state:Literal['setup_required']
    period:None
Effective=Annotated[EffectivePeriod|EffectiveSetup,Field(discriminator='employment_state')]
Read=Annotated[NotFound|Found|Effective,Field(discriminator='status')]
class Error(Closed):
    error_id:Literal['authentication_required','access_denied','identity.actor_setup_required','identity.person_link_required','identity.verification_required','validation_failed','authorization_unavailable','dependency_unavailable','internal_error']
    error:str='Request could not be completed'
    details:Closed=Field(default_factory=Closed)

def iso_date(value):
    if type(value) is not str or re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}',value) is None:raise ValueError('date')
    result=date.fromisoformat(value)
    if result.isoformat()!=value:raise ValueError('date')
    return result

def identifier(value):
    if isinstance(value,UUID):result=value
    elif type(value) is str and len(value)==36:result=UUID(value)
    else:raise ValueError('identifier')
    if not result.int:raise ValueError('identifier')
    return result

def positive_revision(value):
    if type(value) is not int or not 0<value<=9223372036854775807:raise ValueError('revision')
    return str(value)
