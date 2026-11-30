"""
App Directory — Pydantic schemas.

AppEntry mirrors the Zod schema in platform/app-directory-client/src/schemas.ts.
Keep these two in sync — they are the cross-app contract.
"""
from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing import Optional, Literal


class AppEntry(BaseModel):
    """A single app in the catalog."""
    id: str
    name: str
    url: str          # HttpUrl serialises to str in JSON; keep as str for simplicity
    icon: str         # lucide-react icon name, e.g. "book-open", "network"
    description: str
    enabled: bool = True


class MeContext(BaseModel):
    """Resolved identity context for the current request."""
    org_id: Optional[str] = None
    member_id: Optional[int] = None
    roles: list[str] = []


class MeAppsResponse(BaseModel):
    apps: list[AppEntry]
    context: MeContext


class CurrentAppsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    apps: list[AppEntry] = Field(max_length=128)
    protected_access_status: Literal["complete", "sign_in_required", "unavailable"]

    @model_validator(mode='after')
    def valid_links(self):
        if self.protected_access_status!='complete' and self.apps or len({app.id for app in self.apps})!=len(self.apps) or any(not app.enabled for app in self.apps):
            raise ValueError('Invalid discovery observation')
        return self

class SafeErrorDetails(BaseModel):
    model_config = ConfigDict(extra='forbid')

class DirectoryErrorPayload(BaseModel):
    model_config = ConfigDict(extra='forbid')
    error: str = 'Request could not be completed'
    error_id: Literal['authentication_required','access_denied','authorization_unavailable','internal_error','not_found','request_failed','validation_failed']
    details: SafeErrorDetails = Field(default_factory=SafeErrorDetails)
