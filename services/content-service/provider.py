"""Supabase private Storage via S3 protocol. Never persist signed URLs."""
import hashlib
import os
import time
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

class Storage:
    def __init__(self):
        self.bucket=os.environ['CONTENT_BUCKET']
        self.client=boto3.client('s3',endpoint_url=os.environ['CONTENT_S3_ENDPOINT'],region_name=os.environ.get('CONTENT_S3_REGION','local'),
            aws_access_key_id=os.environ['CONTENT_S3_ACCESS_KEY'],aws_secret_access_key=os.environ['CONTENT_S3_SECRET_KEY'],
            config=Config(signature_version='s3v4',connect_timeout=5,read_timeout=30,retries={'max_attempts':1},s3={'addressing_style':'path'}))
    def upload(self,key,media_type):
        return self.client.generate_presigned_url('put_object',Params={'Bucket':self.bucket,'Key':key,'ContentType':media_type},ExpiresIn=900)
    def read(self,key):
        return self.client.generate_presigned_url('get_object',Params={'Bucket':self.bucket,'Key':key,'ResponseContentDisposition':'attachment'},ExpiresIn=300)
    def seal(self,staging,sealed,sha256,size):
        # Sealed namespace is never signed for upload. Copy once, then verify the copy.
        try: self.client.head_object(Bucket=self.bucket,Key=sealed)
        except ClientError as error:
            if str(error.response.get('Error',{}).get('Code')) not in ('404','NoSuchKey','NotFound'): raise
            self.client.copy_object(Bucket=self.bucket,Key=sealed,CopySource={'Bucket':self.bucket,'Key':staging})
        obj=self.client.get_object(Bucket=self.bucket,Key=sealed)
        if obj['ContentLength']!=size: obj['Body'].close();raise ValueError('content_size_mismatch')
        digest=hashlib.sha256();read=0;deadline=time.monotonic()+180
        try:
            while chunk:=obj['Body'].read(1024*1024):
                read+=len(chunk)
                if time.monotonic()>deadline:raise TimeoutError('verification_timeout')
                if read>size: raise ValueError('content_size_mismatch')
                digest.update(chunk)
        finally: obj['Body'].close()
        if read!=size or digest.hexdigest()!=sha256: raise ValueError('content_hash_mismatch')

    def verify_candidate(self,key,sha256,size,media_type):
        """Verify the already-copied candidate; reconciliation never copies again."""
        import codecs
        obj=self.client.get_object(Bucket=self.bucket,Key=key)
        digest=hashlib.sha256();read=0;prefix=b'';deadline=time.monotonic()+180
        decoder=codecs.getincrementaldecoder('utf-8')() if media_type in ('text/plain','application/xml','text/html','application/json') else None
        try:
            if obj['ContentLength']!=size:raise ValueError('content_size_mismatch')
            while chunk:=obj['Body'].read(1024*1024):
                read+=len(chunk)
                if read>size or time.monotonic()>deadline:raise ValueError('content_verification_failed')
                if len(prefix)<512:prefix+=chunk[:512-len(prefix)]
                if decoder:decoder.decode(chunk)
                digest.update(chunk)
            if decoder:decoder.decode(b'',final=True)
            if read!=size or digest.hexdigest()!=sha256:raise ValueError('content_hash_mismatch')
            valid=(media_type=='application/octet-stream' or media_type=='application/pdf' and prefix.startswith(b'%PDF-')
                or media_type=='image/png' and prefix.startswith(b'\x89PNG\r\n\x1a\n')
                or media_type=='image/jpeg' and prefix.startswith(b'\xff\xd8\xff')
                or media_type=='text/plain'
                or media_type in ('application/xml','text/html') and prefix.lstrip(b'\xef\xbb\xbf \t\r\n').startswith(b'<')
                or media_type=='application/json' and prefix.lstrip().startswith((b'{',b'[')))
            if not valid:raise ValueError('content_media_mismatch')
            etag=obj.get('ETag')
            if not isinstance(etag,str) or not 2<=len(etag)<=256 or '\r' in etag or '\n' in etag:raise ValueError('content_identity_missing')
            version=obj.get('VersionId')
            if version=='null':version=None
            return {'bucket':self.bucket,'key':key,'version_id':version,'etag':etag}
        finally:obj['Body'].close()

    def seal_candidate(self,staging,key,sha256,size,media_type):
        """A claim's unique candidate is written once, then verified before publication."""
        try:self.client.head_object(Bucket=self.bucket,Key=key)
        except ClientError as error:
            if str(error.response.get('Error',{}).get('Code')) not in ('404','NoSuchKey','NotFound'):raise
        else:raise ValueError('content_candidate_already_exists')
        self.client.copy_object(Bucket=self.bucket,Key=key,CopySource={'Bucket':self.bucket,'Key':staging})
        return self.verify_candidate(key,sha256,size,media_type)

    def open_fixed(self,locator,start=None,end=None):
        if locator['bucket']!=self.bucket:raise ValueError('content_provider_binding_invalid')
        parameters={'Bucket':self.bucket,'Key':locator['key'],'IfMatch':locator['etag']}
        if locator.get('version_id'):parameters['VersionId']=locator['version_id']
        if start is not None:parameters['Range']=f'bytes={start}-{end}'
        return self.client.get_object(**parameters)

    def open_fixed_async(self,locator,start=None,end=None):
        """Internal capability only; it is never returned, redirected or logged."""
        from contextlib import asynccontextmanager
        import httpx
        if locator['bucket']!=self.bucket:raise ValueError('content_provider_binding_invalid')
        params={'Bucket':self.bucket,'Key':locator['key'],'IfMatch':locator['etag']}
        headers={'If-Match':locator['etag']}
        if locator.get('version_id'):params['VersionId']=locator['version_id']
        if start is not None:params['Range']=headers['Range']=f'bytes={start}-{end}'
        url=self.client.generate_presigned_url('get_object',Params=params,ExpiresIn=900)
        @asynccontextmanager
        async def opened():
            async with httpx.AsyncClient(timeout=httpx.Timeout(connect=5,read=30,write=30,pool=5),follow_redirects=False,trust_env=False) as client:
                async with client.stream('GET',url,headers=headers) as response:yield response
        return opened()
