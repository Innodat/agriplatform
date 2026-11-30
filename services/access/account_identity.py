"""Fresh verified primary-account evidence, independent of application authority."""
import asyncio
from datetime import datetime,timezone
from uuid import UUID
import httpx
from access_errors import AccessFailure,remaining

# Trust configuration is captured at process start; requests/credentials remain fresh.
_VERIFIED_TLS_CONTEXT = httpx.create_ssl_context(verify=True, trust_env=True)

def account_uuid(value):
    if not isinstance(value,(str,UUID)):raise ValueError('account')
    account=UUID(str(value))
    if not account.int:raise ValueError('account')
    return account

async def live_account(authorization,deadline,environment):
    if not authorization.startswith('Bearer ') or not authorization[7:].strip():
        raise AccessFailure(401,'authentication_required')
    try:
        budget=min(2.0,remaining(deadline))
        async with asyncio.timeout(budget):
            async with httpx.AsyncClient(timeout=budget,follow_redirects=False,verify=_VERIFIED_TLS_CONTEXT) as client:
                response=await client.get(environment['SUPABASE_URL'].rstrip('/')+'/auth/v1/user',
                    headers={'Authorization':authorization,'apikey':environment['SUPABASE_ANON_KEY']})
                if response.status_code in (401,403):raise AccessFailure(401,'authentication_required')
                response.raise_for_status()
                value=response.json()
                account=account_uuid(value['id'])
                if value.get('deleted_at') is not None or value.get('is_anonymous') is True:
                    raise AccessFailure(403,'access_denied')
                banned=value.get('banned_until')
                if banned and datetime.fromisoformat(banned.replace('Z','+00:00'))>datetime.now(timezone.utc):
                    raise AccessFailure(403,'access_denied')
                verified=value.get('email_confirmed_at')
                if not verified or not isinstance(value.get('email'),str) or not value['email'].strip():
                    raise AccessFailure(403,'identity.verification_required')
                timestamp=datetime.fromisoformat(verified.replace('Z','+00:00'))
                if timestamp.tzinfo is None or timestamp>datetime.now(timezone.utc):raise ValueError('verification')
                remaining(deadline)
                return account
    except AccessFailure:raise
    except (httpx.HTTPError,TimeoutError,ValueError,TypeError,KeyError,AttributeError):
        raise AccessFailure(503,'authorization_unavailable') from None

