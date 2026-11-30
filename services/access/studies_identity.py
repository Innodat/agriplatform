"""Studies-specific account evidence and setup with their existing owner SQL."""
from access_errors import AccessFailure as StudiesFailure
from account_identity import account_uuid
from database import transaction

def bound_actor(row,account,allow_absent=False):
    try:
        if row is None or account_uuid(row['account_id'])!=account:raise ValueError('binding')
        if row['actor_id'] is None and allow_absent:return None
        return account_uuid(row['actor_id'])
    except (ValueError,KeyError,TypeError):raise StudiesFailure(503,'identity.setup_unavailable') from None

async def evidence(db,account,deadline):
    row=await transaction(db,account,deadline,'SELECT account_id,actor_id FROM identity.studies_account_evidence()',readonly=True,error_id='identity.setup_unavailable')
    return bound_actor(row,account,True)

async def prepare(db,account,operation,deadline):
    row=await transaction(db,account,deadline,'SELECT account_id,actor_id FROM identity.prepare_studies_account(:operation)',{'operation':operation},error_id='identity.setup_unavailable')
    return bound_actor(row,account)

