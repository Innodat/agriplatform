"""Production must produce every ignored frozen bundle before invoking Docker."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('runtime_preparation',ROOT/'platform/deployment/prepare-runtime-bundles.py')
preparation=importlib.util.module_from_spec(spec);spec.loader.exec_module(preparation)


class RuntimePreparation(unittest.TestCase):
 def test_all_registered_frozen_owners_are_inventoried(self):
  self.assertEqual(preparation.owners(ROOT),['apps/pts','services/access','services/content-service','services/app-directory'])

 def test_network_cache_preparation_requires_explicit_opt_in(self):
  with self.assertRaisesRegex(ValueError,'runtime_network_preparation_not_authorized'):
   preparation.prepare(ROOT,Path('/selected/python'),Path('/selected/uv'),Path('/selected/cache'),allow_network=False)

 def test_stale_owner_bundle_is_preserved_and_refused(self):
  with tempfile.TemporaryDirectory() as temporary:
   root=Path(temporary);bundle=root/'owner/runtime-bundle';bundle.mkdir(parents=True);(bundle/'preserve').write_text('existing')
   with self.assertRaisesRegex(ValueError,'runtime_bundle_already_exists'):
    preparation.package_owner(root,'owner',Path('/selected/python'),Path('/selected/uv'),Path('/selected/cache'))
   self.assertEqual((bundle/'preserve').read_text(),'existing')

 def test_production_acquires_selected_tools_prepares_cache_then_packages_offline_before_docker(self):
  source=(ROOT/'.github/workflows/production.yml').read_text()
  for value in ("version: '0.13.1'",'uv python install 3.15.0','--prepare-cache --allow-network','--package-offline'):
   self.assertIn(value,source)
  ordered=['uv python install 3.15.0','--prepare-cache --allow-network','--package-offline','ci-build.py']
  positions=[source.index(value) for value in ordered];self.assertEqual(positions,sorted(positions))
  self.assertIn('UV_PYTHON_DOWNLOADS: never',source)
  self.assertIn('prepare-runtime-bundles.py', (ROOT/'platform/deployment/ci-build.py').read_text())
