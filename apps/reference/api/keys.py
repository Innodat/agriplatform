"""Owner seed: explicit bounded retained keyring; no generated or active fallback."""
import base64,re
from contracts import json_object
from command_fingerprint import FingerprintError
class Keyring:
    def __init__(self,active,raw):
        try:
            if type(raw) is not str or len(raw)>16384:raise ValueError()
            values=json_object(raw)
            if type(values) is not dict or not 1<=len(values)<=64:raise ValueError()
            keys={}
            for key,value in values.items():
                if re.fullmatch(r'[A-Za-z0-9_-]{1,64}',key) is None or type(value) is not str:raise ValueError()
                decoded=base64.b64decode(value,validate=True)
                if len(decoded)!=32 or base64.b64encode(decoded).decode()!=value:raise ValueError()
                keys[key]=decoded
            if active not in keys:raise ValueError()
            self.active=active;self.keys=keys
        except Exception:raise FingerprintError('operation_verification_unavailable') from None
    def __repr__(self):return '<Keyring redacted>'
