"""Proof-only source custody: no native workload or qualification replay."""
import hashlib,sys
from pathlib import Path
import pytest
SCRIPTS=Path(__file__).resolve().parents[1]/'scripts'
sys.path.insert(0,str(SCRIPTS))
from leave_draft_editor_reuse_fixture import short_sources,validate_short_options,BASELINE_MODULES

def source_tree(root):
 for owner in ('apps/leave','services/people','services/access','services/app-directory'):
  folder=root/owner;folder.mkdir(parents=True);(folder/'main.py').write_text('current source\n')
 for name in ('access_client.py','people_client.py'):
  path=root/'apps/leave/api'/name;path.parent.mkdir(exist_ok=True);path.write_text('current TLS\n')
 (root/'apps/leave/web').mkdir();(root/'apps/leave/web/node_modules').mkdir()
 for path in ('services/people/access_client.py','services/access/current_session_native.py','services/access/studies_identity.py'):(root/path).write_text('current TLS\n')
 for owner in ('apps/leave/api','services/people','services/access','services/app-directory'):
  folder=root/owner/'.venv/bin';folder.mkdir(parents=True);(folder/'python').write_text('qualified owner '+owner)

def test_short_option_guard_refuses_mixed_or_implicit_modes():
 from argparse import Namespace
 for options in [dict(short_regression=False,short_slow_baseline=True,fresh=None,setup_characterization=False),dict(short_regression=True,short_slow_baseline=False,fresh=None,setup_characterization=False),dict(short_regression=True,short_slow_baseline=False,fresh='/tmp/fresh',setup_characterization=True)]:
  with pytest.raises(AssertionError):validate_short_options(Namespace(**options))

def test_short_sources_copy_current_owners_and_do_not_consume_retained_targets(tmp_path):
 root=tmp_path/'repo';source_tree(root);out=tmp_path/'proof';out.mkdir();fresh=out/'fresh/apps/leave';fresh.mkdir(parents=True);(fresh/'api').mkdir();(fresh/'api/access_client.py').write_text('generated current TLS\n');(fresh/'api/people_client.py').write_text('generated current TLS\n')
 result=short_sources(root,out,fresh,False)
 targets,services,manifest=result
 assert targets[0]!=root/'apps/leave';assert targets[1]==fresh
 assert set(services)=={'people','access','app-directory'}
 assert manifest['arm']=='current' and len(manifest['baseline_overlays'])==0
 for path in manifest['sources']:assert Path(path).is_relative_to(out)
 assert (targets[0]/'api/access_client.py').read_text()=='current TLS\n'
 assert (root/'apps/leave/api/access_client.py').read_text()=='current TLS\n'
 assert (targets[0]/'web/node_modules').is_symlink()
 assert len(manifest['qualified_dependencies'])==5
 for dependency in manifest['qualified_dependencies']:
  assert Path(dependency['interpreter']).read_text()=='qualified owner '+str(Path(dependency['owner']).relative_to(root))
  assert (Path(dependency['executing_source'])/'.venv').is_symlink()

def test_baseline_refuses_missing_or_wrong_preserved_bytes_before_launch(tmp_path):
 root=tmp_path/'repo';source_tree(root);out=tmp_path/'proof';out.mkdir();fresh=out/'fresh/apps/leave';fresh.mkdir(parents=True)
 with pytest.raises((AssertionError,FileNotFoundError)):short_sources(root,out,fresh,True)

def test_baseline_inventory_binds_exact_five_original_modules():
 assert len(BASELINE_MODULES)==5
 assert {entry['sha256']for entry in BASELINE_MODULES}=={'ad3d21ad894e1bd044844e3702dad0f4dbe75edf36224097399261931f21d002','f4eb70942ad17bdd098b668eea6703331ecb9ab37fbdfc6e9bcc90d197cde59e','f11978c5ebd81dd536b7f1497936c057ea89cc3222c5cebd100fd3bb97158db0','d435f375025d18584776f04d8d60ec61d8bb7edbe032453d5f08c80e5dc35ac0','579d1b479c5f14562ed3b7d881b900fe537db3a29d0a16e33ff55b3fd5aa826c'}
 assert {entry['owner_path']for entry in BASELINE_MODULES}=={'apps/leave/api/access_client.py','apps/leave/api/people_client.py','services/people/access_client.py','services/access/current_session_native.py','services/access/studies_identity.py'}

def test_historical_five_file_baseline_refuses_extracted_access_graph_before_copy(tmp_path):
 root=tmp_path/'repo';source_tree(root);out=tmp_path/'proof';out.mkdir();fresh=out/'fresh/apps/leave';fresh.mkdir(parents=True)
 (root/'services/access/account_identity.py').write_text('new owner graph')
 with pytest.raises(AssertionError,match='preserved_baseline_module_graph_changed'):
  short_sources(root,out,fresh,True)
 assert not(out/'short-sources').exists()

def test_baseline_overlays_both_leave_owners_and_all_shared_sites_only_in_proof(tmp_path,monkeypatch):
 import leave_draft_editor_reuse_fixture as helper
 root=tmp_path/'repo';source_tree(root);out=tmp_path/'proof';out.mkdir();fresh=out/'fresh/apps/leave';(fresh/'api').mkdir(parents=True)
 for name in ('access_client.py','people_client.py'):(fresh/'api'/name).write_text('generated current TLS\n')
 entries=[]
 for entry in BASELINE_MODULES:
  value=dict(entry);path=root/value['preimage'];path.parent.mkdir(parents=True,exist_ok=True);path.write_text('preserved '+value['owner_path']);value['sha256']=hashlib.sha256(path.read_bytes()).hexdigest();entries.append(value)
 monkeypatch.setattr(helper,'BASELINE_MODULES',entries)
 targets,services,manifest=short_sources(root,out,fresh,True)
 assert manifest['arm']=='preserved-pre-TLS-baseline';assert len(manifest['baseline_overlays'])==7
 assert (targets[0]/'api/access_client.py').read_text()==(targets[1]/'api/access_client.py').read_text()=='preserved apps/leave/api/access_client.py'
 assert (services['access']/'studies_identity.py').read_text()=='preserved services/access/studies_identity.py'
 assert (root/'apps/leave/api/access_client.py').read_text()=='current TLS\n'
 assert (root/'services/access/studies_identity.py').read_text()=='current TLS\n'

def test_short_copy_and_source_inventory_skip_unused_production_directories_only(tmp_path):
 from leave_draft_editor_reuse_fixture import source_hashes
 root=tmp_path/'repo';source_tree(root);out=tmp_path/'proof';out.mkdir();fresh=out/'fresh/apps/leave';(fresh/'api').mkdir(parents=True)
 payloads=[]
 for owner in ('apps/leave/api','services/access','services/people','services/app-directory'):
  payload=root/owner/'.production-package-unused/payload/sentinel.bin';payload.parent.mkdir(parents=True);payload.write_bytes(b'original qualified package remains untouched');payloads.append(payload)
  (root/owner/'.production-notes.txt').write_text('ordinary source file, not a package directory\n')
 original_hashes={str(path):hashlib.sha256(path.read_bytes()).hexdigest()for path in payloads}
 inventory=source_hashes([root/'services/access'])
 assert not any('.production-package-unused'in path for path in inventory),'source traversal must prune unused payload directories'
 assert any(path.endswith('/.production-notes.txt')for path in inventory),'bounded directory exclusion preserves ordinary source files'
 targets,services,manifest=short_sources(root,out,fresh,False)
 for destination in [targets[0]/'api',*services.values()]:
  assert not(destination/'.production-package-unused').exists(),'proof copy must reuse dependencies without copying unused package payload'
  assert (destination/'.production-notes.txt').read_text()=='ordinary source file, not a package directory\n'
  assert(destination/'.venv').is_symlink()
 assert (targets[0]/'api/access_client.py').read_text()=='current TLS\n'
 assert len(manifest['qualified_dependencies'])==5
 assert not any('.production-package-unused'in path for path in manifest['sources'])
 assert {str(path):hashlib.sha256(path.read_bytes()).hexdigest()for path in payloads}==original_hashes
