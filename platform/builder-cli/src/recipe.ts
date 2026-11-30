import { z } from 'zod';
import { lstatSync } from 'node:fs';
import { join } from 'node:path';

export const patternIds = [
  'api.owner-http.v1', 'web.react-shell.v1', 'web.app-launcher.v1', 'web.reference-records.v1', 'web.leave-entry.v1', 'api.leave-context.v1', 'api.leave-choices.v1', 'api.leave-drafts.v1', 'api.leave-draft-input.v1', 'web.leave-draft-editor.v1', 'web.leave-editor-opening.v1', 'web.leave-organization-switch.v1', 'web.leave-draft-discard.v1', 'web.leave-draft-return.v1',
  'auth.organization-account.fixed.v1', 'auth.service-owner.v1',
  'errors.safe-envelope.v1', 'saving.none.v1', 'db.owner-migrations.v1', 'api.owned-create-read.v1',
] as const;
const text = z.string().min(1).max(512);
// Portable, normalized paths only. Never normalize away an unsafe input.
const path = text.refine(value => !value.includes('\\') && !value.includes(':') &&
  !value.includes('\0') && value.split('/').every(part => part !== '' && part !== '.' && part !== '..'));
const unique = (values: string[]) => new Set(values).size === values.length;
const refs = z.array(path).min(1).max(100).refine(unique);
const overlaps = (a: string, b: string) => a === b || a.startsWith(`${b}/`) || b.startsWith(`${a}/`);
export const recipeSchema = z.strictObject({
  schema_version: z.literal(1),
  owner_id: z.string().regex(/^[a-z][a-z0-9_]{1,63}$/),
  owner_kind: z.enum(['application', 'service']),
  sources: refs,
  contracts: refs,
  patterns: z.array(z.enum(patternIds)).min(1).max(100).refine(unique),
  extensions: z.array(z.strictObject({source: path, destination: path})).max(100),
  deployment_manifest: path,
  service: z.strictObject({database:z.literal('postgresql17'), api_origin:z.string().regex(/^http:\/\/(?:127\.0\.0\.1|localhost):[0-9]{1,5}$/).refine(value=>{try{const port=Number(new URL(value).port);return port>=1024&&port<=65535;}catch{return false;}})}).optional(),
  launcher: z.strictObject({directory_origin: z.string().url().refine(value=>{try{const parsed=new URL(value);return !parsed.username&&!parsed.password&&!parsed.search&&!parsed.hash&&parsed.pathname==='/'&&(parsed.protocol==='https:'||parsed.protocol==='http:'&&['localhost','127.0.0.1','[::1]'].includes(parsed.hostname));}catch{return false;}})}).optional(),
  backend: z.strictObject({database:z.literal('postgresql17')}).optional(),
  display_name: z.string().min(1).max(80).regex(/^[\p{L}\p{N}][\p{L}\p{N} ._()-]*$/u).optional(),
  local: z.strictObject({
    api_origin: z.string().regex(/^http:\/\/(?:127\.0\.0\.1|localhost):[0-9]{1,5}$/).refine(value => {try {const port = Number(new URL(value).port); return port >= 1024 && port <= 65535;} catch {return false;}}),
    web_port: z.number().int().min(1024).max(65535),
  }).optional(),
}).superRefine((recipe, ctx) => {
  const fail = () => ctx.addIssue({code:'custom', message:'recipe_invalid'});
  if (!unique([...recipe.sources, ...recipe.contracts])) fail();
  if(recipe.launcher && (recipe.owner_kind!=='application'||!recipe.local||!recipe.display_name||recipe.backend&&!recipe.patterns.some(id=>['web.reference-records.v1','web.leave-entry.v1'].includes(id))||recipe.service))fail();
  if(recipe.patterns.includes('web.reference-records.v1')&&(!recipe.backend||recipe.owner_id!=='reference'))fail();
  if(recipe.patterns.includes('web.app-launcher.v1')!==Boolean(recipe.launcher))fail();
  if(recipe.patterns.includes('web.leave-entry.v1')&&(!recipe.backend||recipe.owner_id!=='leave'||!recipe.launcher))fail();
  if(recipe.patterns.includes('web.leave-draft-return.v1')&&(!recipe.patterns.includes('web.leave-draft-discard.v1')||recipe.owner_id!=='leave'))fail();
  if(recipe.patterns.includes('web.leave-draft-discard.v1')&&(!recipe.patterns.includes('web.leave-organization-switch.v1')||recipe.owner_id!=='leave'))fail();
  if(recipe.patterns.includes('web.leave-organization-switch.v1')&&(!recipe.patterns.includes('web.leave-editor-opening.v1')||recipe.owner_id!=='leave'))fail();
  if(recipe.patterns.includes('web.leave-editor-opening.v1')&&(!recipe.patterns.includes('web.leave-draft-editor.v1')||recipe.owner_id!=='leave'))fail();
  if(recipe.patterns.includes('web.leave-draft-editor.v1')&&(!recipe.patterns.includes('api.leave-draft-input.v1')||recipe.owner_id!=='leave'))fail();
  if(recipe.patterns.includes('api.leave-draft-input.v1')&&(!recipe.patterns.includes('api.leave-drafts.v1')||recipe.owner_id!=='leave'))fail();
  if(recipe.patterns.includes('api.leave-drafts.v1')&&(!recipe.patterns.includes('api.leave-choices.v1')||recipe.owner_id!=='leave'))fail();
  if(recipe.patterns.includes('api.leave-choices.v1')&&(!recipe.patterns.includes('api.leave-context.v1')||recipe.owner_id!=='leave'))fail();
  if(recipe.patterns.includes('api.leave-context.v1')&&(!recipe.patterns.includes('web.leave-entry.v1')||recipe.owner_id!=='leave'))fail();
  if(recipe.backend && (recipe.owner_kind!=='application'||!['reference','leave'].includes(recipe.owner_id)||recipe.owner_id==='leave'&&!recipe.patterns.includes('web.leave-entry.v1')||!recipe.local||!recipe.display_name||recipe.service||recipe.deployment_manifest!==`apps/${recipe.owner_id}/deployment/manifest.json`)) fail();
  if(recipe.service && (recipe.owner_kind!=='service'||(recipe.owner_id.length>54||recipe.owner_id.startsWith('pg_')))) fail();
  if(recipe.service && (recipe.local||recipe.display_name)) fail();
  if(recipe.service && ![recipe.owner_id,recipe.owner_id.replaceAll('_','-')].some(owner=>recipe.deployment_manifest===`services/${owner}/deployment/manifest.json`)) fail();
  if ((recipe.display_name === undefined) !== (recipe.local === undefined)) fail();
  if (recipe.local) {
    if (recipe.owner_kind !== 'application') fail();
    try { if (Number(new URL(recipe.local.api_origin).port) === recipe.local.web_port) fail(); }
    catch { fail(); }
  }
  const required = ['api.owner-http.v1', 'errors.safe-envelope.v1', 'saving.none.v1',
    ...(recipe.owner_kind === 'application'
      ? ['web.react-shell.v1', ...(recipe.launcher?['web.app-launcher.v1']:[]), ...(recipe.backend?[...(recipe.owner_id==='reference'?['api.owned-create-read.v1']:[]),'db.owner-migrations.v1']:[]), ...(recipe.patterns.includes('web.reference-records.v1')?['web.reference-records.v1','auth.organization-account.fixed.v1']:[]), ...(recipe.patterns.includes('web.leave-entry.v1')?['web.leave-entry.v1','auth.organization-account.fixed.v1',...recipe.patterns.filter(id=>['api.leave-context.v1','api.leave-choices.v1','api.leave-drafts.v1','api.leave-draft-input.v1','web.leave-draft-editor.v1','web.leave-editor-opening.v1','web.leave-organization-switch.v1','web.leave-draft-discard.v1','web.leave-draft-return.v1'].includes(id))]:[]), ...(recipe.display_name !== undefined || recipe.local !== undefined ? [] : ['auth.organization-account.fixed.v1'])]
      : ['auth.service-owner.v1', ...(recipe.service?['db.owner-migrations.v1']:[])])];
  if (recipe.patterns.length !== required.length || required.some(id => !recipe.patterns.some(p => p === id))) fail();
  const ownerPaths = [recipe.owner_id, recipe.owner_id.replaceAll('_', '-')];
  const ownerRoot = recipe.owner_kind === 'application' ? 'apps' : 'services';
  if (!ownerPaths.some(owner => recipe.deployment_manifest.startsWith(`${ownerRoot}/${owner}/deployment/`))) fail();
  for (let i=0; i<recipe.extensions.length; i++) {
    for (const previous of recipe.extensions.slice(0, i)) {
      const current = recipe.extensions[i]!;
      if (overlaps(previous.source,current.source) || overlaps(previous.destination,current.destination)) fail();
    }
  }
});
export type Recipe = z.infer<typeof recipeSchema>;

// Inspect every existing component, including ancestors of an absent first manifest.
// Authority documents are stat'ed only; their content is never loaded.
function safeReference(root: string, reference: string, kind: 'file' | 'directory', allowAbsent=false): boolean {
  let current = root;
  const parts = reference.split('/');
  for (let i=0; i<parts.length; i++) {
    current = join(current, parts[i]!);
    try {
      const stat = lstatSync(current);
      if (stat.isSymbolicLink()) return false;
      if (i < parts.length-1 ? !stat.isDirectory() : kind === 'file' ? !stat.isFile() : !stat.isDirectory()) return false;
    } catch (error) {
      return allowAbsent && (error as NodeJS.ErrnoException).code === 'ENOENT';
    }
  }
  return true;
}
export function validateRecipe(input: unknown, root: string, allowAbsentExtensions = false): boolean {
  const result = recipeSchema.safeParse(input);
  if (!result.success) return false;
  const recipe = result.data;
  return [...recipe.sources,...recipe.contracts].every(ref => safeReference(root,ref,'file')) &&
    recipe.extensions.every(ext => safeReference(root,ext.source,'directory',allowAbsentExtensions)) &&
    safeReference(root,recipe.deployment_manifest,'file',true);
}
export function jsonSchema() {
  return {...z.toJSONSchema(recipeSchema, {target:'draft-2020-12'}),
    $id:'https://agriplatform.local/schema/scaffold-v1.json',
    title:'Scaffold recipe v1 (read-only candidate preflight)',
    description:'Zod refinements enforce pattern composition, distinct references, owner manifest scope and extension overlap; filesystem preflight additionally verifies paths. Validity never proves generation readiness.'};
}
