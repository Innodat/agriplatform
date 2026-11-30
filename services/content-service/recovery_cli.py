"""Explicit migration-only finalization recovery after stopping the old executor."""
import argparse
import os
from pathlib import Path
from uuid import UUID

from contracts import Owner
from adoption import fail_finalization,reconcile_finalization


def parser():
    result=argparse.ArgumentParser(description=__doc__)
    result.add_argument('outcome',choices=('publish','fail'))
    result.add_argument('--owner',type=Path,required=True,help='Closed typed owner JSON file')
    result.add_argument('--content-id',type=UUID,required=True)
    result.add_argument('--claim-id',type=UUID,required=True)
    result.add_argument('--executor-actor-id',type=UUID,required=True)
    result.add_argument('--operation-id',type=UUID,required=True)
    result.add_argument('--evidence-sha256',required=True)
    result.add_argument('--executor-stopped-confirmed',action='store_true',required=True)
    return result


def main():
    args=parser().parse_args()
    db=None
    try:
        owner=Owner.model_validate_json(args.owner.read_text())
        from sqlalchemy import create_engine
        db=create_engine(os.environ['CONTENT_MIGRATION_DATABASE_URL'],hide_parameters=True,connect_args={'connect_timeout':5})
        values=(owner,args.content_id,args.claim_id,args.executor_actor_id,args.operation_id,args.evidence_sha256)
        if args.outcome=='publish':
            from provider import Storage
            reconcile_finalization(db,Storage(),*values,executor_stopped=args.executor_stopped_confirmed)
        else:fail_finalization(db,*values,executor_stopped=args.executor_stopped_confirmed)
    except Exception:raise SystemExit('content_recovery_failed_requires_reconciliation') from None
    finally:
        if db is not None:db.dispose()
    print('content_recovery_completed')


if __name__=='__main__':main()
