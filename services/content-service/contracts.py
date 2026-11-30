"""Closed server-to-server owner contracts. Selectors never confer authority."""
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, model_validator


class Owner(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    application_id: str = Field(pattern=r'^[a-z][a-z0-9-]{0,62}$')
    kind: Literal['application', 'organization', 'account']
    org_id: UUID | None = None
    account_id: UUID | None = None

    @model_validator(mode='after')
    def closed(self):
        if (self.kind == 'application' and (self.org_id or self.account_id)
                or self.kind == 'organization' and (not self.org_id or self.account_id)
                or self.kind == 'account' and (not self.account_id or self.org_id)):
            raise ValueError('owner_scope_invalid')
        return self

    def parameters(self):
        return {'app': self.application_id, 'kind': self.kind,
                'org': str(self.org_id) if self.org_id else '',
                'account': str(self.account_id) if self.account_id else ''}


class CreateContent(BaseModel):
    model_config = ConfigDict(extra='forbid')
    owner: Owner
    sha256: str = Field(pattern=r'^[a-f0-9]{64}$')
    size: int = Field(gt=0, le=134217728)
    media_type: Literal['application/pdf','image/jpeg','image/png','text/plain',
                        'application/xml','text/html','application/json','application/octet-stream']


class OwnerCommand(BaseModel):
    model_config = ConfigDict(extra='forbid')
    owner: Owner


class ContentMetadata(BaseModel):
    model_config=ConfigDict(extra='forbid')
    id: UUID
    application_id: str
    scope_kind: Literal['application','organization','account']
    org_id: UUID | None = None
    account_id: UUID | None = None
    sha256: str
    size: int
    media_type: str
    state: Literal['pending','finalizing','ready','failed']


class ContentSession(ContentMetadata):
    url: str | None = None
    expires_in: int | None = None


class ContentErrorResponse(BaseModel):
    model_config=ConfigDict(extra='forbid')
    error_id: str
    error: str
    details: dict[str,str|int] = Field(default_factory=dict)


ERROR_ID_HEADER='X-Content-Error-ID'


def error_headers(identifier):
    """Same safe identifier as JSON, including bodyless HEAD responses."""
    return {'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff',ERROR_ID_HEADER:identifier}
