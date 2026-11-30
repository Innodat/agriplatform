import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


path = Path(__file__).resolve().parents[1] / 'verify_frontend_artifact.py'
spec = importlib.util.spec_from_file_location('verify_frontend_artifact', path)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


def digest(value):
    return hashlib.sha256(value).hexdigest()


class FrontendArtifact(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.dist = self.root / 'dist'
        (self.dist / 'assets').mkdir(parents=True)
        self.config = {
            'schema_version': 1,
            'environment_kind': 'production',
            'app_origin': 'https://kdg.machon.io',
            'auth_url': 'https://gjbsnxmbhxsvcblzgfts.supabase.co',
            'org_id': '44444444-4444-4444-8444-444444444444',
            'auth_public_key': 'sb_publishable_synthetic_public',
        }
        self.manifest = {
            'schema_version': 1,
            'environment_kind': 'production',
            'public_config': {key: self.config[key] for key in ('app_origin', 'auth_url', 'org_id')},
            'artifacts': [],
        }
        self.write_index()
        for name in ('sw.js', 'manifest.webmanifest', 'icon.svg', 'assets/app-1.js'):
            self.record(name, b'disposable artifact')

    def record(self, name, payload):
        path = self.dist / name
        path.write_bytes(payload)
        self.manifest['artifacts'] = [item for item in self.manifest['artifacts'] if item['path'] != name]
        self.manifest['artifacts'].append({'path': name, 'bytes': len(payload), 'sha256': digest(payload)})

    def write_index(self):
        public = json.dumps(self.config).encode()
        self.manifest['public_config']['sha256'] = digest(public)
        self.record('index.html', b'<script id="kdg-local-config" type="application/json">'
                    + public + b'</script>')

    def write_manifest(self):
        data = json.dumps(self.manifest).encode()
        (self.root / 'artifact.json').write_bytes(data)
        return digest(data)

    def test_exact_artifact_and_configuration_are_accepted(self):
        validator.verify(self.root, self.write_manifest())

    def test_changed_manifest_or_file_refuses(self):
        identity = self.write_manifest()
        with self.assertRaises(ValueError):
            validator.verify(self.root, 'f' * 64)
        (self.dist / 'sw.js').write_bytes(b'extra bytes')
        with self.assertRaises(ValueError):
            validator.verify(self.root, identity)

    def test_extra_file_duplicate_entry_and_symlink_refuse(self):
        identity = self.write_manifest()
        extra = self.dist / 'secret.txt'
        extra.write_text('synthetic material')
        with self.assertRaises(ValueError):
            validator.verify(self.root, identity)
        extra.unlink()
        self.manifest['artifacts'].append(self.manifest['artifacts'][0])
        with self.assertRaises(ValueError):
            validator.verify(self.root, self.write_manifest())
        self.manifest['artifacts'].pop()
        asset = self.dist / 'assets/app-1.js'
        moved = self.root / 'replacement.js'
        asset.rename(moved)
        asset.symlink_to(moved)
        with self.assertRaises(OSError):
            validator.verify(self.root, self.write_manifest())

    def test_nonproduction_origin_and_nonpublic_key_refuse(self):
        self.config['auth_public_key'] = 'sb_secret_disposable_example'
        self.write_index()
        with self.assertRaises(ValueError):
            validator.verify(self.root, self.write_manifest())
        self.config['auth_public_key'] = 'sb_publishable_synthetic_public'
        self.config['app_origin'] = self.manifest['public_config']['app_origin'] = 'https://foreign.example'
        self.write_index()
        with self.assertRaises(ValueError):
            validator.verify(self.root, self.write_manifest())

    def test_legacy_anon_key_requires_canonical_complete_signature(self):
        def encode(value):
            return base64.urlsafe_b64encode(value).decode().rstrip('=')

        header = encode(b'{"typ":"JWT","alg":"HS256"}')
        claims = encode(b'{"role":"anon"}')
        complete = encode(b'a' * 32)
        alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
        noncanonical = complete[:-1] + alphabet[alphabet.index(complete[-1]) ^ 1]
        for signature in (encode(b'a'), noncanonical):
            with self.subTest(signature=signature):
                self.config['auth_public_key'] = '.'.join((header, claims, signature))
                self.write_index()
                with self.assertRaises(ValueError):
                    validator.verify(self.root, self.write_manifest())
        self.config['auth_public_key'] = '.'.join((header, claims, complete))
        self.write_index()
        validator.verify(self.root, self.write_manifest())


if __name__ == '__main__':
    unittest.main()
