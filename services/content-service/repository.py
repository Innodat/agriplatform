"""Short SQL transactions only; provider operations happen after these scopes exit."""
from contextlib import contextmanager
from uuid import uuid4
from fastapi import HTTPException
from sqlalchemy import text


class Repository:
    def __init__(self,db): self.db=db

    @contextmanager
    def scope(self,owner,caller):
        values=owner.parameters() | {'actor':str(caller.executor_actor_id)}
        with self.db.begin() as connection:
            connection.execute(text("""SELECT set_config('app.content_app',:app,true),
              set_config('app.content_kind',:kind,true),set_config('app.content_org',:org,true),
              set_config('app.content_account',:account,true),set_config('app.org_id','',true),
              set_config('app.actor_id',:actor,true),set_config('statement_timeout','5000',true),
              set_config('lock_timeout','3000',true)"""),values)
            yield connection

    def event(self,c,content_id,event,operation,actor=None,account=None):
        c.execute(text('''INSERT INTO content.owned_events(id,content_id,event_type,operation_id,initiator_actor_id,initiator_account_id)
          VALUES(:id,:content,:event,:operation,:actor,:account)'''),
          {'id':uuid4(),'content':str(content_id),'event':event,'operation':operation,'actor':actor,'account':account})

    def observe(self,owner,caller,content_id,event,operation,actor=None,account=None):
        with self.scope(owner,caller) as c:self.event(c,content_id,event,operation,actor,account)

    def get(self,owner,caller,identity,ready=False):
        with self.scope(owner,caller) as c:
            row=c.execute(text("""SELECT * FROM content.owned_objects WHERE id=:id AND application_id=:app AND scope_kind=:kind
              AND coalesce(org_id::text,'')=:org AND coalesce(account_id::text,'')=:account"""),owner.parameters() | {'id':str(identity)}).mappings().one_or_none()
        if row is None:raise HTTPException(404,{'code':'content_missing'})
        if ready and row['state']!='ready':raise HTTPException(409,{'code':'content_not_ready'})
        return dict(row)

    def create(self,body,caller,operation,actor=None,account=None):
        owner=body.owner
        params=owner.parameters() | {'id':str(uuid4()),'sha':body.sha256,'size':body.size,'mime':body.media_type,'actor':actor,'initiator_account':account}
        with self.scope(owner,caller) as c:
            c.execute(text('''INSERT INTO content.owned_objects(id,application_id,scope_kind,org_id,account_id,sha256,size,media_type,initiator_actor_id,initiator_account_id)
              VALUES(:id,:app,:kind,NULLIF(:org,'')::uuid,NULLIF(:account,'')::uuid,:sha,:size,:mime,:actor,:initiator_account)
              ON CONFLICT DO NOTHING'''),params)
            row=c.execute(text("SELECT * FROM content.owned_objects WHERE sha256=:sha AND state<>'failed'"),params).mappings().one()
            if row['size']!=body.size or row['media_type']!=body.media_type:raise HTTPException(409,{'code':'content_identity_conflict'})
            self.event(c,row['id'],'create_resolved',operation,actor,account)
        return dict(row)

    def claim(self,owner,caller,identity,operation,actor=None,account=None):
        with self.scope(owner,caller) as c:
            row=c.execute(text("""SELECT * FROM content.owned_objects WHERE id=:id AND application_id=:app AND scope_kind=:kind
              AND coalesce(org_id::text,'')=:org AND coalesce(account_id::text,'')=:account FOR UPDATE"""),owner.parameters() | {'id':str(identity)}).mappings().one_or_none()
            if row is None:raise HTTPException(404,{'code':'content_missing'})
            if row['state']=='ready':return dict(row),None
            if row['state']!='pending':raise HTTPException(409,{'code':'finalization_requires_recovery' if row['state']=='failed' else 'finalization_in_progress'})
            claim=uuid4()
            c.execute(text("""UPDATE content.owned_objects SET state='finalizing',claim_id=:claim WHERE id=:id
              AND application_id=:app AND scope_kind=:kind AND coalesce(org_id::text,'')=:org
              AND coalesce(account_id::text,'')=:account"""),owner.parameters() | {'claim':claim,'id':str(identity)})
            self.event(c,identity,'finalization_claimed',operation,actor,account)
        return dict(row),claim

    def publish(self,owner,caller,identity,claim,locator,operation,actor=None,account=None):
        with self.scope(owner,caller) as c:
            result=c.execute(text("""UPDATE content.owned_objects SET state='ready',provider_bucket=:bucket,provider_key=:key,
              provider_version=:version,provider_etag=:etag WHERE id=:id AND state='finalizing' AND claim_id=:claim
              AND application_id=:app AND scope_kind=:kind AND coalesce(org_id::text,'')=:org
              AND coalesce(account_id::text,'')=:account RETURNING id"""),
              owner.parameters() | {'id':str(identity),'claim':claim,'bucket':locator['bucket'],'key':locator['key'],'version':locator.get('version_id'),'etag':locator['etag']}).scalar()
            if result is None:raise HTTPException(409,{'code':'publication_conflict'})
            self.event(c,identity,'finalized',operation,actor,account)
