"""Closed identity evidence. A current session never implies application authority."""
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID

from pydantic import Field
from actor_display_contract import Closed, ActorUUID


class CurrentSessionResponse(Closed):
    account_id: ActorUUID
    session_id: ActorUUID
    credential_expires_at: str = Field(pattern=r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$')
    observed_at: str = Field(pattern=r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$')


class FileCleanupProof(Closed):
    """Historical original-credential ownership; never current read authority."""
    account_id: ActorUUID
    session_id: ActorUUID
    provider_session: Literal['present', 'absent']
    observed_at: str = Field(pattern=r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$')


class SessionError(Closed):
    error: Literal['Request could not be completed'] = 'Request could not be completed'
    details: Closed = Field(default_factory=Closed)


class SessionAuthenticationRequired(SessionError):
    error_id: Literal['authentication_required'] = 'authentication_required'


class SessionDenied(SessionError):
    error_id: Literal['service_access_denied', 'access_denied', 'identity.verification_required']


class SessionInvalid(SessionError):
    error_id: Literal['validation_failed'] = 'validation_failed'


class SessionUnavailable(SessionError):
    error_id: Literal['identity.current_session_unavailable'] = 'identity.current_session_unavailable'


class SessionFailure(Exception):
    def __init__(self, status, error_id=None):
        self.status = status
        self.error_id = error_id or {401: 'authentication_required', 403: 'access_denied',
                                    503: 'identity.current_session_unavailable'}[status]
        super().__init__(self.error_id)


@dataclass(frozen=True, repr=False)
class Credential:
    account_id: UUID
    session_id: UUID
    expires_at: int


def utc(timestamp=None):
    value = datetime.now(timezone.utc) if timestamp is None else datetime.fromtimestamp(timestamp, timezone.utc)
    return value.isoformat().replace('+00:00', 'Z')
