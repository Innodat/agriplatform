"""Explicit migration-authority adoption; no blanket tenant mapping or runtime route."""
import argparse
import hashlib
import json
import os
import re
from uuid import UUID,uuid4
from pydantic import BaseModel,ConfigDict,Field,model_validator
from sqlalchemy import create_engine,text
from contracts import Owner,CreateContent
from repository import Repository
from service_policy import Caller


class AdoptionItem(BaseModel):
    model_config=ConfigDict(extra='forbid',frozen=True)
    source_org_id: UUID
    source_content_id: UUID
    sha256: str=Field(pattern='^[a-f0-9]{64}$')
    size: int=Field(gt=0,le=134217728)
    media_type: str
    owner: Owner
    associations: list[str]

    @model_validator(mode='after')
    def valid(self):
        CreateContent(owner=self.owner,sha256=self.sha256,size=self.size,media_type=self.media_type)
        if len(set(self.associations))!=len(self.associations) or any(not value or len(value)>512 for value in self.associations):
            raise ValueError('adoption_associations_invalid')
        return self


class AdoptionManifest(BaseModel):
    model_config=ConfigDict(extra='forbid',frozen=True)
    version: int
    objects: list[AdoptionItem]

    @model_validator(mode='after')
    def closed(self):
        if self.version!=1 or not self.objects or len({item.source_content_id for item in self.objects})!=len(self.objects):
            raise ValueError('adoption_manifest_invalid')
        return self


class InventorySource(BaseModel):
    model_config=ConfigDict(extra='forbid',frozen=True)
    source_org_id: UUID
    source_content_id: UUID
    owner: Owner
    associations: list[str]

    @model_validator(mode='after')
    def unique(self):
        if len(set(self.associations))!=len(self.associations) or any(not value or len(value)>512 for value in self.associations):
            raise ValueError('adoption_associations_invalid')
        return self


class AdoptionInventory(BaseModel):
    """Independent approved application export; Content never queries app tables."""
    model_config=ConfigDict(extra='forbid',frozen=True)
    version: int
    sources: list[InventorySource]

    @model_validator(mode='after')
    def unique(self):
        if self.version!=1 or not self.sources or len({item.source_content_id for item in self.sources})!=len(self.sources):
            raise ValueError('adoption_inventory_invalid')
        return self


def validate_inventory(manifest,inventory):
    allowed={(item.source_org_id,item.source_content_id):item for item in inventory.sources}
    for item in manifest.objects:
        source=allowed.get((item.source_org_id,item.source_content_id))
        if source is None:raise ValueError('adoption_source_not_in_inventory')
        if source.owner!=item.owner:raise ValueError('adoption_owner_inventory_mismatch')
        if set(source.associations)!=set(item.associations):raise ValueError('adoption_association_inventory_mismatch')


def fingerprint(manifest):
    return hashlib.sha256(json.dumps(manifest.model_dump(mode='json'),sort_keys=True,separators=(',',':')).encode()).hexdigest()


def _source(c,item):
    identity=str(item.source_content_id)
    rows=c.execute(text('SELECT * FROM content.objects WHERE id=:id'),{'id':identity}).mappings().all()
    if len(rows)!=1 or str(rows[0]['org_id'])!=str(item.source_org_id):raise ValueError('adoption_unknown_or_colliding_identity')
    source=rows[0]
    if source['state']!='ready' or (source['sha256'],source['size'],source['media_type'])!=(item.sha256,item.size,item.media_type):
        raise ValueError('adoption_byte_identity_mismatch')
    return dict(source)


def adopt(db,storage,manifest,executor_actor_id,inventory):
    """Rehearse under maintenance after independent app-association inventory approval.

    The manifest records externally inventoried source association references. Content
    cannot query application-owned tables; release evidence must prove that inventory.
    Every source ID is checked globally, including unselected organization partitions.
    """
    validate_inventory(manifest,inventory)
    digest=fingerprint(manifest)
    repo=Repository(db)
    for item in manifest.objects:
        caller=Caller(item.owner.application_id,UUID(str(executor_actor_id)),frozenset(),frozenset())
        with repo.scope(item.owner,caller) as c:
            if c.execute(text('SELECT current_user')).scalar()!='content_migrator':raise ValueError('adoption_migration_authority_required')
            source=_source(c,item)
            existing=c.execute(text('SELECT * FROM content.legacy_adoptions WHERE source_org_id=:org AND source_content_id=:id'),{'org':item.source_org_id,'id':str(item.source_content_id)}).mappings().one_or_none()
            if existing:
                if existing['manifest_sha256']!=digest:raise ValueError('adoption_manifest_changed')
                continue
            if c.execute(text('SELECT id FROM content.owned_objects WHERE id=:id'),{'id':str(item.source_content_id)}).scalar():raise ValueError('adoption_identity_collision')
        claim=uuid4()
        # Candidate is attempt unique, sealed/verified outside any DB transaction.
        locator=storage.seal_candidate(f'{item.source_org_id}/sealed/{item.source_content_id}',
            f'owned/adopted/{item.source_content_id}/{claim}',item.sha256,item.size,item.media_type)
        with repo.scope(item.owner,caller) as c:
            c.execute(text("SELECT pg_advisory_xact_lock(hashtextextended('content-adoption-v1',0))"))
            if _source(c,item)!=source:raise ValueError('adoption_source_changed')
            existing=c.execute(text('SELECT manifest_sha256 FROM content.legacy_adoptions WHERE source_org_id=:org AND source_content_id=:id'),{'org':item.source_org_id,'id':str(item.source_content_id)}).scalar()
            if existing:
                if existing!=digest:raise ValueError('adoption_manifest_changed')
                continue
            p=item.owner.parameters() | {'id':str(item.source_content_id),'sha':item.sha256,'size':item.size,'mime':item.media_type,
                'claim':claim,'bucket':locator['bucket'],'key':locator['key'],'version':locator.get('version_id'),'etag':locator['etag']}
            c.execute(text('''INSERT INTO content.owned_objects(id,application_id,scope_kind,org_id,account_id,sha256,size,media_type,state,claim_id,provider_bucket,provider_key,provider_version,provider_etag)
              VALUES(:id,:app,:kind,NULLIF(:org,'')::uuid,NULLIF(:account,'')::uuid,:sha,:size,:mime,'ready',:claim,:bucket,:key,:version,:etag)'''),p)
            c.execute(text('''INSERT INTO content.legacy_adoptions(source_org_id,source_content_id,content_id,manifest_sha256,source_associations,source_created_by,source_created_at)
              VALUES(:org,:id,:id,:manifest,CAST(:associations AS jsonb),:actor,:created)'''),
              {'org':item.source_org_id,'id':str(item.source_content_id),'manifest':digest,'associations':json.dumps(item.associations),'actor':source['created_by'],'created':source['created_at']})
            repo.event(c,str(item.source_content_id),'legacy_adopted',claim)
    return digest


RECOVERY_PREFIX='finalization_recovery_'


def _recovery_inputs(identity,claim,executor,operation,evidence,stopped):
    if stopped is not True:raise ValueError('recovery_stopped_executor_required')
    if not isinstance(evidence,str) or re.fullmatch('[a-f0-9]{64}',evidence) is None:
        raise ValueError('recovery_evidence_invalid')
    try:return tuple(UUID(str(value)) for value in (identity,claim,executor,operation))
    except (ValueError,TypeError,AttributeError):raise ValueError('recovery_reference_invalid') from None


def _recovery_state(c,owner,identity,claim,executor,operation,event,*,lock=False):
    if c.execute(text('SELECT current_user')).scalar()!='content_migrator':
        raise ValueError('recovery_migration_authority_required')
    if lock:
        # Serialize the operation across identities before taking its content guard.
        c.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:operation,0))"),{'operation':'content-recovery:'+str(operation)})
    row=c.execute(text("""SELECT * FROM content.owned_objects WHERE id=:id
      AND application_id=:app AND scope_kind=:kind AND coalesce(org_id::text,'')=:org
      AND coalesce(account_id::text,'')=:account"""+(' FOR UPDATE' if lock else '')),
      owner.parameters()|{'id':str(identity)}).mappings().one_or_none()
    if row is None or row['claim_id']!=claim:raise ValueError('recovery_claim_conflict')
    existing=c.execute(text('SELECT content_id,event_type,executor_actor_id FROM content.owned_events WHERE operation_id=:operation'),{'operation':operation}).mappings().all()
    terminal='ready' if event.startswith(RECOVERY_PREFIX+'published:') else 'failed'
    if existing:
        if len(existing)!=1 or (existing[0]['content_id'],existing[0]['event_type'],existing[0]['executor_actor_id'])!=(str(identity),event,executor) or row['state']!=terminal:
            raise ValueError('recovery_operation_conflict')
        return dict(row),True
    if row['state']!='finalizing':raise ValueError('recovery_claim_conflict')
    return dict(row),False


def _recover(db,storage,owner,identity,claim,executor_actor_id,operation_id,evidence_sha256,*,executor_stopped,outcome):
    identity,claim,executor,operation=_recovery_inputs(identity,claim,executor_actor_id,operation_id,evidence_sha256,executor_stopped)
    event=RECOVERY_PREFIX+outcome+':sha256:'+evidence_sha256
    caller=Caller(owner.application_id,executor,frozenset(),frozenset());repo=Repository(db)
    with repo.scope(owner,caller) as c:
        row,resolved=_recovery_state(c,owner,identity,claim,executor,operation,event)
    if resolved:return row
    locator=None
    if outcome=='published':
        # The exact original candidate is re-verified, never copied or allocated.
        key=f'owned/sealed/{identity}/{claim}'
        locator=storage.verify_candidate(key,row['sha256'],row['size'],row['media_type'])
        if locator.get('key')!=key:raise ValueError('recovery_candidate_conflict')
    with repo.scope(owner,caller) as c:
        row,resolved=_recovery_state(c,owner,identity,claim,executor,operation,event,lock=True)
        if resolved:return row
        params={'id':str(identity),'claim':claim}
        if locator is None:
            statement="UPDATE content.owned_objects SET state='failed' WHERE id=:id AND state='finalizing' AND claim_id=:claim RETURNING *"
        else:
            params|={'bucket':locator['bucket'],'key':locator['key'],'version':locator.get('version_id'),'etag':locator['etag']}
            statement="""UPDATE content.owned_objects SET state='ready',provider_bucket=:bucket,provider_key=:key,
              provider_version=:version,provider_etag=:etag WHERE id=:id AND state='finalizing' AND claim_id=:claim RETURNING *"""
        updated=c.execute(text(statement),params).mappings().one_or_none()
        if updated is None:raise ValueError('recovery_claim_conflict')
        # The state and immutable evidence share one transaction. Failure rolls back
        # both, preserving the original claim/candidate for deliberate reconciliation.
        repo.event(c,identity,event,operation)
        return dict(updated)


def reconcile_finalization(db,storage,owner,identity,claim,executor_actor_id,operation_id,evidence_sha256,*,executor_stopped=False):
    return _recover(db,storage,owner,identity,claim,executor_actor_id,operation_id,evidence_sha256,
                    executor_stopped=executor_stopped,outcome='published')


def fail_finalization(db,owner,identity,claim,executor_actor_id,operation_id,evidence_sha256,*,executor_stopped=False):
    return _recover(db,None,owner,identity,claim,executor_actor_id,operation_id,evidence_sha256,
                    executor_stopped=executor_stopped,outcome='failed')



def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',required=True)
    parser.add_argument('--inventory',required=True)
    parser.add_argument('--executor-actor-id',type=UUID,required=True)
    parser.add_argument('--maintenance-and-association-inventory-confirmed',action='store_true',required=True)
    args=parser.parse_args()
    try:
        manifest=AdoptionManifest.model_validate_json(open(args.manifest).read())
        inventory=AdoptionInventory.model_validate_json(open(args.inventory).read())
        from provider import Storage
        db=create_engine(os.environ['CONTENT_MIGRATION_DATABASE_URL'],hide_parameters=True)
        adopt(db,Storage(),manifest,args.executor_actor_id,inventory)
    except Exception:raise SystemExit('adoption_failed_requires_reconciliation') from None
    print('adoption_completed')


if __name__=='__main__':main()
