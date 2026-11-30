import hashlib,io
from pathlib import Path
import sys
import pytest
from botocore.exceptions import ClientError
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from provider import Storage


def storage(data,etag='"fixed"'):
    adapter=object.__new__(Storage);adapter.bucket='private'
    class S3:
        def get_object(self,**params):
            self.params=params;self.body=io.BytesIO(data)
            return {'Body':self.body,'ContentLength':len(data),'ETag':etag,'VersionId':'version-1'}
        def head_object(self,**params):return {}
        def copy_object(self,**params):raise AssertionError('overwriting candidate')
    adapter.client=S3();return adapter


def test_fixed_candidate_retains_verified_version_and_closes_body():
    data=b'%PDF-1.7\n';adapter=storage(data)
    assert adapter.verify_candidate('sealed',hashlib.sha256(data).hexdigest(),len(data),'application/pdf')=={'bucket':'private','key':'sealed','etag':'"fixed"','version_id':'version-1'}
    assert adapter.client.body.closed
    with pytest.raises(ValueError,match='already_exists'):adapter.seal_candidate('staging','sealed','0'*64,9,'application/pdf')


@pytest.mark.parametrize('mime,data',[('application/pdf',b'not pdf'),('image/png',b'bad png'),('text/plain',b'\xff'),('application/json',b'not json')])
def test_candidate_rejects_wrong_media_even_with_matching_hash(mime,data):
    adapter=storage(data)
    with pytest.raises((ValueError,UnicodeError)):adapter.verify_candidate('sealed',hashlib.sha256(data).hexdigest(),len(data),mime)
    assert adapter.client.body.closed


def test_fixed_reads_pin_provider_identity_and_range():
    adapter=storage(b'fixed');obj=adapter.open_fixed({'bucket':'private','key':'sealed','etag':'"fixed"','version_id':'version-1'},1,3)
    assert adapter.client.params=={'Bucket':'private','Key':'sealed','IfMatch':'"fixed"','VersionId':'version-1','Range':'bytes=1-3'}
    obj['Body'].close()
    with pytest.raises(ValueError):adapter.open_fixed({'bucket':'foreign','key':'sealed','etag':'"fixed"'})
