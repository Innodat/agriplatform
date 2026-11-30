"""Acceptance contracts for one production environment and fail-stop sequencing."""
from pathlib import Path
import re
import subprocess
from textwrap import dedent
import unittest
ROOT=Path(__file__).resolve().parents[3]
class ProductionWorkflow(unittest.TestCase):
 def test_only_production_trigger_and_main_guard(self):
  workflows=ROOT/'.github/workflows'
  self.assertFalse((workflows/'staging.yml').exists())
  text=(workflows/'production.yml').read_text()
  self.assertRegex(text,r'push:\s+branches: \[main\]')
  self.assertIn('workflow_dispatch:',text)
  self.assertIn("if: github.ref == 'refs/heads/main'",text)
  self.assertIn('environment: production',text)
  self.assertIn('RELEASE_SHA: ${{ github.sha }}',text)
  self.assertIn('cancel-in-progress: false',text)
  self.assertNotIn('verify-promotion.py',text)
  self.assertNotIn('needs.verify',text)
 def test_all_gates_precede_live_mutations(self):
  text=(ROOT/'.github/workflows/production.yml').read_text()
  ordered=['check-ci-inputs.py','release.py check','install-frontends.py','build-release.mjs','playwright.release.config.cjs','gateway_smoke.py','ci-build.py','container_smoke.py','ci-deploy.sh','publish-frontend.py','record-production.py']
  positions=[text.rindex(item) if item=='record-production.py' else text.index(item) for item in ordered]
  self.assertEqual(positions,sorted(positions))
  self.assertNotIn('continue-on-error:',text)
  self.assertNotIn('--alias=staging',text)
  self.assertIn('packages: write',text)
  self.assertIn('if: always()',text)
  self.assertIn('platform/deployment/public-release/',text)
  self.assertIn('            netlify.toml',text)
  self.assertLess(text.index('record-production.py --preflight'),text.index('ci-deploy.sh'))
  self.assertIn('npm exec --workspace=apps/pts/web -- playwright install --with-deps chromium',text)
  self.assertIn('npm run test:browser --workspace=apps/pts/web',text)
  self.assertNotIn('--prefix apps/pts/web',text)
  self.assertNotIn('apps/pts/web/node_modules/.bin/',text)
 def test_initial_size_and_environment(self):
  text=(ROOT/'platform/deployment/terraform/example.tfvars').read_text()
  self.assertRegex(text,r'environment\s*= "production"')
  self.assertRegex(text,r'server_type\s*= "cpx12"')

 def test_frontend_filter_preserves_backend_gates_and_evidence(self):
  text=(ROOT/'.github/workflows/production.yml').read_text()
  self.assertIn('fetch-depth: 0',text)
  self.assertIn('force_frontend_build:',text)
  self.assertIn('record-production.py --select',text)
  self.assertIn('record-production.py --retained',text)
  self.assertIn('            frontend-plan.json',text)
  steps=re.split(r'      - ',text)
  for command in ['install-frontends.py','build-release.mjs','playwright.release.config.cjs','publish-frontend.py']:
   step=next(step for step in steps if command in step)
   self.assertIn("if: steps.frontend.outputs.build == 'true'",step)
  for command in ['gateway_smoke.py','container_smoke.py']:
   step=next(step for step in steps if command in step)
   self.assertNotIn('if:',step)
  self.assertLess(text.index('record-production.py --select'),text.index('install-frontends.py'))
  for command in ['runner.py setup', 'ci-deploy.sh']:
   step=next(step for step in steps if command in step)
   self.assertIn('if: inputs.runtime_build_only != true',step)
  replay=next(step for step in steps if 'ci-build.py --reuse' in step)
  self.assertIn("if: inputs.runtime_artifact_run_id != ''",replay)
  self.assertIn('actions/download-artifact@v4',text)
  self.assertIn('hosted-runtime-${{ github.sha }}-${{ github.run_attempt }}',text)

 def test_runtime_dispatch_separates_build_and_exact_replay(self):
  text=(ROOT/'.github/workflows/production.yml').read_text()
  steps={step.splitlines()[0]:step for step in re.split(r'^      - name: ',text,flags=re.M)[1:]}

  def enabled(name,build_only,replay,frontend):
   condition=re.search(r'^        if: (.*)$',steps[name],re.M)
   if not condition:return True
   values={"inputs.runtime_build_only != true":not build_only,
           "inputs.runtime_artifact_run_id == ''":not replay,
           "inputs.runtime_artifact_run_id != ''":replay,
           "steps.frontend.outputs.build == 'true'":frontend=='true',
           "steps.frontend.outputs.build == 'false'":frontend=='false'}
   return any(all(values[term] for term in group.split(' && ')) for group in condition[1].split(' || '))

  operations=('Build immutable hosted runtime images','Recover exact hosted runtime artifact',
              'Select frontend publication','Bind the retained frontend for exact runtime promotion',
              'Connect private deployment tunnel and verify SSH','Activate approved hosted runtime images',
              'Publish production frontend','Verify retained frontend and production API')
  for arguments,expected in (((True,False,''),(True,False,False,False,False,False,False,False)),
                             ((False,True,''),(False,True,False,True,True,True,False,True)),
                             ((False,False,'true'),(True,False,True,False,True,True,True,False))):
   with self.subTest(arguments=arguments):
    self.assertEqual(tuple(enabled(step,*arguments) for step in operations),expected)
  self.assertLess(text.index('record-production.py --select-retained'),text.index('ci-deploy.sh'))

  validator=dedent(steps['Validate exact artifact selection'].split('        run: |\n',1)[1])
  for run,attempt,sha,build_only,success in (('', '', '', 'true', True),
           ('123', '2', 'a'*40, 'false', True), ('123', '', 'a'*40, 'false', False),
           ('123', '2', 'a'*40, 'true', False)):
   with self.subTest(run=run,attempt=attempt,build_only=build_only):
    result=subprocess.run(['/bin/bash','-e','-c',validator],check=False,env={
     'ARTIFACT_RUN':run,'ARTIFACT_ATTEMPT':attempt,'ARTIFACT_SHA':sha,'RUNTIME_BUILD_ONLY':build_only})
    self.assertEqual(result.returncode==0,success)

 def test_pinned_proven_node_and_npm_precede_frontend_install(self):
  text=(ROOT/'.github/workflows/production.yml').read_text()
  self.assertIn("node-version: '26.11.1'",text)
  self.assertIn('npm install --global --ignore-scripts npm@12.2.0',text)
  self.assertLess(text.index('npm install --global --ignore-scripts npm@12.2.0'),text.index('install-frontends.py'))
