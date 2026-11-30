# GENERATED neutral owner-copy tests; update builder source and regenerate consumers.
"""Independent canonical-byte vectors and retained comparison behavior."""
import hashlib,hmac,unittest
from dataclasses import replace
from command_fingerprint import create_fingerprint,verify_fingerprint,FingerprintError

KEY=bytes(range(32))

class FingerprintTests(unittest.TestCase):
    def test_independent_canonical_bytes_and_full_digest(self):
        for document,canonical in [
            ({'z':1,'a':[True,2]},b'{"a":[true,2],"z":1}'),
            ({'small':.000001,'n':1e30,'negative_zero':-0.0},b'{"n":1e+30,"negative_zero":0,"small":0.000001}'),
            ({'\ue000':2,'\U0001f600':1},'{"\U0001f600":1,"\ue000":2}'.encode()),
            ({'label':'Exact Label  '},b'{"label":"Exact Label  "}'),
        ]:
            with self.subTest(document=document):
                stored=create_fingerprint(document,key_id='old',key=KEY)
                self.assertEqual(stored.digest,hmac.new(KEY,canonical,hashlib.sha256).digest())
                self.assertEqual(len(stored.digest),32)
                self.assertTrue(verify_fingerprint(document,stored,keys={'old':KEY}))

    def test_exact_input_and_retained_key(self):
        stored=create_fingerprint({'label':'Exact Label  '},key_id='old',key=KEY)
        for label in ['Exact Label','exact Label  ','Changed']:
            self.assertFalse(verify_fingerprint({'label':label},stored,keys={'old':KEY,'new':b'n'*32}))
        self.assertEqual(repr(stored),'<CommandFingerprint redacted>')

    def test_unsupported_or_missing_material_refuses(self):
        stored=create_fingerprint({'label':'x'},key_id='old',key=KEY)
        for changed,keys in [(replace(stored,version=2),{'old':KEY}),(replace(stored,algorithm='unknown'),{'old':KEY}),(replace(stored,digest=b'x'),{'old':KEY}),(stored,{'new':b'n'*32})]:
            with self.assertRaisesRegex(FingerprintError,'operation_verification_unavailable'):
                verify_fingerprint({'label':'x'},changed,keys=keys)

    def test_constant_time_comparison(self):
        from unittest.mock import patch
        stored=create_fingerprint({'label':'x'},key_id='old',key=KEY)
        original=hmac.compare_digest
        with patch('command_fingerprint.hmac.compare_digest',wraps=original) as compare:
            self.assertFalse(verify_fingerprint({'label':'y'},stored,keys={'old':KEY}))
            self.assertEqual(tuple(map(len,compare.call_args.args)),(32,32))

if __name__=='__main__':unittest.main()
