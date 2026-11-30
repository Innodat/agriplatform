import assert from 'node:assert/strict';
import { readFileSync, lstatSync } from 'node:fs';
import { test } from 'node:test';
import { jsonSchema, patternIds } from '../src/recipe.ts';
const root = new URL('../../../', import.meta.url);
test('exported schema matches authoritative Zod source', () => {
  assert.equal(readFileSync(new URL('../schema/scaffold-v1.json',import.meta.url),'utf8'),`${JSON.stringify(jsonSchema(),null,2)}\n`);
});
test('catalogue qualifies bounded application and service compositions with scoped proof references',()=>{
 const catalogue=JSON.parse(readFileSync(new URL('../schema/patterns-v1.json',import.meta.url),'utf8'));
 assert.equal(catalogue.status,'partially-qualified');assert.equal(catalogue.generation_ready,false);
 assert.deepEqual(catalogue.patterns.map(p=>p.id),[...patternIds]);
 assert.equal(catalogue.public_reference_composition.owner_id,'reference');assert.equal(catalogue.public_reference_composition.patterns.length,8);assert.deepEqual(catalogue.public_reference_composition.optional_patterns,['web.app-launcher.v1']);
 assert.equal(catalogue.patterns.find(p=>p.id==='auth.organization-account.fixed.v1').reference_qualification_scope,'reference-authenticated-create-read-only');
 const leaveCandidates={
  'web.leave-editor-opening.v1':'leave-composed-editor-opening-only',
  'web.leave-organization-switch.v1':'leave-editor-organization-switch-only',
  'web.leave-draft-discard.v1':'leave-editor-draft-discard-only',
  'web.leave-draft-return.v1':'leave-editor-draft-sign-in-return-only',
 };
 for(const pattern of catalogue.patterns){
  if(leaveCandidates[pattern.id]){
   assert.equal(pattern.status,'candidate');
   assert.equal(pattern.qualification_scope,leaveCandidates[pattern.id]);
   for(const ref of [...pattern.contracts,...pattern.tests])assert.ok(lstatSync(new URL(ref,root)).isFile());
   continue;
  }
  if(pattern.id==='web.leave-draft-editor.v1'){assert.equal(pattern.status,'qualified');assert.equal(pattern.qualification_scope,'leave-local-draft-browser-editor-only');assert.equal(pattern.template_version,'1-leave-draft-editor');for(const ref of [...pattern.contracts,...pattern.tests,pattern.evidence])assert.ok(lstatSync(new URL(ref,root)).isFile());continue;}
  if(pattern.id==='api.leave-draft-input.v1'){
   assert.equal(pattern.status,'qualified');assert.equal(pattern.qualification_scope,'leave-guarded-draft-input-save-and-current-read-only');assert.equal(pattern.template_version,'1-leave-draft-input');assert.equal(pattern.evidence,'apps/leave/docs/testing/e1-d2-a-evidence.md');assert.equal(pattern.proof,'platform/builder-cli/scripts/prove-leave-draft-input.mjs');for(const ref of [...pattern.contracts,...pattern.tests,pattern.evidence])assert.ok(lstatSync(new URL(ref,root)).isFile());continue;
  }
  if(pattern.id==='api.leave-drafts.v1'){
   assert.equal(pattern.status,'qualified');assert.equal(pattern.qualification_scope,'leave-draft-start-and-current-read-only');assert.equal(pattern.template_version,'1-leave-drafts');
   assert.equal(pattern.evidence,'apps/leave/docs/testing/e1-d1-evidence.md');assert.equal(pattern.proof,'platform/builder-cli/scripts/prove-leave-drafts.mjs');
   assert.deepEqual(pattern.contracts,['apps/leave/docs/architecture/contracts/e1-draft-persistence-and-recovery.md','apps/leave/docs/architecture/contracts/e1-work-timezone-configuration.md','platform/docs/architecture/contracts/identity-access-employment-e1.md']);
   assert.deepEqual(pattern.tests,['platform/builder-cli/tests/leave-drafts-generation.test.mjs','platform/builder-cli/scripts/prove-leave-drafts.mjs']);
   for(const ref of [...pattern.contracts,...pattern.tests,pattern.evidence])assert.ok(lstatSync(new URL(ref,root)).isFile());continue;
  }
  if(pattern.id==='api.leave-choices.v1'){assert.equal(pattern.status,'qualified');assert.equal(pattern.qualification_scope,'leave-draft-choices-only');assert.equal(pattern.template_version,'1-leave-choices');assert.equal(pattern.evidence,'apps/leave/docs/testing/e1-choices-evidence.md');for(const ref of [...pattern.contracts,...pattern.tests])assert.ok(lstatSync(new URL(ref,root)).isFile());continue;}
  if(pattern.id==='api.leave-context.v1'){assert.equal(pattern.status,'qualified');assert.equal(pattern.qualification_scope,'leave-draft-preparation-read-only');assert.equal(pattern.template_version,'1-leave-context');for(const ref of [...pattern.contracts,...pattern.tests])assert.ok(lstatSync(new URL(ref,root)).isFile());continue;}
  if(pattern.id==='web.leave-entry.v1'){
   assert.equal(pattern.status,'qualified');assert.equal(pattern.qualification_scope,'leave-authorized-entry-only');assert.equal(pattern.template_version,'1-leave-entry');
   assert.equal(pattern.evidence,'apps/leave/docs/testing/e1-a1-evidence.md');
   for(const ref of [...pattern.contracts,...pattern.tests])assert.ok(lstatSync(new URL(ref,root)).isFile());continue;
  }
  if(['api.owned-create-read.v1','web.reference-records.v1'].includes(pattern.id)){assert.equal(pattern.status,'qualified');assert.equal(pattern.qualification_scope,pattern.id==='web.reference-records.v1'?'reference-authenticated-create-read-only':'reference-owned-create-read-only');assert.equal(pattern.template_version,'1-reference');for(const ref of [...pattern.contracts,...pattern.tests])assert.ok(lstatSync(new URL(ref,root)).isFile());continue;}
  const candidate=pattern.id==='auth.organization-account.fixed.v1';
  const serviceOnly=['auth.service-owner.v1','db.owner-migrations.v1'].includes(pattern.id);
  assert.equal(pattern.status,candidate?'candidate':'qualified');assert.equal(pattern.template_version,candidate?'1-candidate':serviceOnly?'1-service':pattern.id==='web.app-launcher.v1'?'1-launcher':'1-shell');
  if(!candidate)assert.equal(pattern.qualification_scope,serviceOnly?'service-health-postgresql-hooks-only':'application-health-shell-only');
  if(catalogue.public_service_composition.patterns.includes(pattern.id))assert.equal(pattern.service_qualification_scope,'service-health-postgresql-hooks-only');
  assert.ok(pattern.contracts.length>0 && pattern.tests.length>0);
  for(const ref of [...pattern.contracts,...pattern.tests]) assert.ok(lstatSync(new URL(ref,root)).isFile());
 }
});
