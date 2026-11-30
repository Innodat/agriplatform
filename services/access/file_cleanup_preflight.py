"""One-shot restricted Identity prerequisite; never called on API startup."""
import asyncio
import os
import time

from current_session_native import PrivateConnection
from file_cleanup_native import NativeFileCleanup

QUERY="""SELECT CASE WHEN
 current_user='identity_current_session_runtime'
 AND to_regclass('identity.file_cleanup_receipts') IS NOT NULL
 AND to_regprocedure('identity.prepare_file_cleanup(uuid,uuid,text,bigint)') IS NOT NULL
 AND to_regprocedure('identity.file_cleanup_proof(text)') IS NOT NULL
 THEN has_function_privilege(current_user,'identity.prepare_file_cleanup(uuid,uuid,text,bigint)','EXECUTE')
 AND has_function_privilege(current_user,'identity.file_cleanup_proof(text)','EXECUTE')
 AND NOT has_table_privilege(current_user,'identity.file_cleanup_receipts','SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER')
 AND (SELECT relrowsecurity AND relforcerowsecurity FROM pg_class WHERE oid='identity.file_cleanup_receipts'::regclass)
 ELSE false END"""


async def check(conninfo):
    owner=NativeFileCleanup(PrivateConnection(conninfo))
    deadline=time.monotonic()+2
    async with asyncio.timeout_at(deadline):
        rows=await owner._execute(QUERY,(), '0'*64,deadline)
    if rows!=[(True,)]:raise ValueError('identity_file_cleanup_not_ready')


def main():
    try:asyncio.run(check(os.environ['IDENTITY_CURRENT_SESSION_DATABASE_URL']))
    except Exception:raise SystemExit('identity_file_cleanup_prerequisite_failed') from None
    print('identity_file_cleanup_ready')


if __name__=='__main__':main()
