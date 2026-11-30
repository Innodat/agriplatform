"""Read-only current authority transactions; live provider runs before opening them."""
import asyncio
import time
import psycopg
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from database import AsyncDatabase
from access_errors import AccessFailure,remaining
from account_identity import account_uuid

SQL_SECONDS=2.0
LEAVE_OWN_READ = 'leave.request.own.read'
LEAVE_OWN_MANAGE = 'leave.request.own.manage'
LEAVE_OWN_SQL = """
SELECT r.account_id, r.org_id, r.membership_id, r.actor_id, r.person_id,
       m.present IS TRUE AS manage_present,
       m.account_id AS manage_account_id, m.org_id AS manage_org_id,
       m.membership_id AS manage_membership_id, m.actor_id AS manage_actor_id,
       m.person_id AS manage_person_id
FROM access.check_organization_capability(:read_permission) AS r
LEFT JOIN (
    SELECT TRUE AS present, capability.*
    FROM access.check_organization_capability(:manage_permission) AS capability
) AS m ON TRUE
"""

async def current(db,account,org,deadline,function,permission=None):
    # Function comes solely from the fixed owner-authored call sites.
    statement = 'SELECT * FROM '+function+('(:permission)' if permission is not None else '()')
    parameters = {'permission': permission} if permission is not None else {}
    return await _current(db, account, org, deadline, statement, parameters)


async def current_leave_own(db, account, org, deadline):
    parameters = {'read_permission': LEAVE_OWN_READ, 'manage_permission': LEAVE_OWN_MANAGE}
    return await _current(db, account, org, deadline, LEAVE_OWN_SQL, parameters)


async def _current(db, account, org, deadline, statement, parameters):
    if db is None:raise AccessFailure(503,'authorization_unavailable')
    try:
        budget=min(SQL_SECONDS,remaining(deadline))
        async with asyncio.timeout(budget):
            async with (db.begin(min(deadline,time.monotonic()+budget)) if isinstance(db,AsyncDatabase) else db.begin()) as conn:
                await conn.execute(text('SET TRANSACTION READ ONLY'))
                await conn.execute(text("SELECT set_config('app.context_kind','user',true),set_config('app.account_id',:account,true),set_config('app.actor_id','',true),set_config('app.org_id',:org,true),set_config('statement_timeout','2000',true),set_config('lock_timeout','1000',true),set_config('idle_in_transaction_session_timeout','2000',true)"),{'account':str(account),'org':str(org) if org else ''})
                row=(await conn.execute(text(statement),parameters)).mappings().one_or_none()
            remaining(deadline)
            return row
    except AccessFailure:raise
    except (SQLAlchemyError,psycopg.Error,TimeoutError,OSError,ValueError):
        raise AccessFailure(503,'authorization_unavailable') from None

def bind(row,account,org=None):
    if row is None:raise AccessFailure(403,'access_denied')
    try:
        if account_uuid(row['account_id'])!=account:raise ValueError('account')
        actor=None if row['actor_id'] is None else account_uuid(row['actor_id'])
        if org:
            if account_uuid(row['org_id'])!=org:raise ValueError('organization')
            member=row['membership_id']
            if type(member) is not int or not 0<member<=9223372036854775807:raise ValueError('membership')
            person=None if row['person_id'] is None else account_uuid(row['person_id'])
            return actor,str(member),person
        return actor,None,None
    except (ValueError,KeyError,TypeError):raise AccessFailure(503,'authorization_unavailable') from None


def bind_leave_own(row, account, org):
    read_binding = bind(row, account, org)
    columns = ('account_id', 'org_id', 'membership_id', 'actor_id', 'person_id')
    try:
        present = row['manage_present']
        manage_row = {column: row[f'manage_{column}'] for column in columns}
    except KeyError:
        raise AccessFailure(503, 'authorization_unavailable') from None

    if present is False and all(value is None for value in manage_row.values()):
        return read_binding, False
    # bind also verifies that both rows match the trusted account and organization.
    if present is not True or bind(manage_row, account, org) != read_binding:
        raise AccessFailure(503, 'authorization_unavailable')
    return read_binding, True
