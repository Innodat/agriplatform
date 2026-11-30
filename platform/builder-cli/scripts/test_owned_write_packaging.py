"""Invalid targets fail before creating output, bundles or running subprocesses."""
import subprocess,sys,tempfile,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
SCRIPT=Path(__file__).with_name('prove_owned_write_packaging.py')

class PackagingGuardTests(unittest.TestCase):
    def test_invalid_targets_do_not_write(self):
        with tempfile.TemporaryDirectory(prefix='owned-write-invalid-',dir='/tmp') as directory:
            outside=Path(directory)
            existing=outside/'existing/apps/reference';(existing/'api').mkdir(parents=True)
            for target in [outside/'missing/apps/reference',existing,outside/'short']:
                before=sorted(str(path.relative_to(outside)) for path in outside.rglob('*'))
                result=subprocess.run([sys.executable,str(SCRIPT),'--target',str(target),'--python',sys.executable,'--uv',sys.executable,'--cache',str(outside)],cwd=ROOT,capture_output=True,text=True,timeout=5)
                self.assertNotEqual(result.returncode,0)
                self.assertIn('packaging_target_invalid',result.stderr)
                self.assertEqual(sorted(str(path.relative_to(outside)) for path in outside.rglob('*')),before)

if __name__=='__main__':unittest.main()
