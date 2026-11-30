"""Qualification-only exact fresh-session mutation/count; never application runtime."""
import argparse,json,sys
from pathlib import Path
from uuid import UUID
import psycopg
from sqlalchemy.engine import make_url
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'services/access/tests'),str(ROOT/'platform/builder-cli/examples/owner-fixtures')]
from identity_native_guard import guard,RUN
from private_json import read_private_json

def main(args):
 guard();path=Path(args.fixture).resolve()
 assert path.is_relative_to(ROOT/'platform/deployment/.local/e1-a1') and path.name=='browser-private.json'
 f=read_private_json(path);assert f['run_id']==RUN
 url=make_url(f['admin_url']);assert (url.username,url.host,url.port)==('supabase_admin','127.0.0.1',55582) and url.database==f['database'] and url.database.startswith('ids_88a737ddad7b_') and not url.query
 assert any(s['account']==args.account for s in f['subjects'])
 with psycopg.connect(f['admin_url'].replace('postgresql+psycopg:','postgresql:',1)) as c:
  if args.action=='count-selection':
   count=c.execute('SELECT count(*) FROM leave.organization_selection WHERE account_id=%s',(UUID(args.account),)).fetchone()[0]
   print(json.dumps({'count':count}));return
  assert args.action=='revoke-session'
  session=UUID(args.session);row=c.execute('SELECT user_id FROM auth.sessions WHERE id=%s',(session,)).fetchone();assert row and str(row[0])==args.account
  changed=c.execute('DELETE FROM auth.sessions WHERE id=%s AND user_id=%s',(session,UUID(args.account))).rowcount;assert changed==1
 print(json.dumps({'revoked':True}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--fixture',required=True);p.add_argument('--action',choices=['count-selection','revoke-session'],required=True);p.add_argument('--account',required=True);p.add_argument('--session');main(p.parse_args())
