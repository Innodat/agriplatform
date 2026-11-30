"""Operator-owned mode0600 credential policy; no end-user authorization calls."""
import json
import os
import secrets
import stat
from dataclasses import dataclass
from uuid import UUID
from fastapi import HTTPException

MAX_POLICY_BYTES=1024*1024

def closed_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('service_policy_invalid')
        result[key]=value
    return result


@dataclass(frozen=True)
class Caller:
    application_id: str
    executor_actor_id: UUID
    operations: frozenset
    scope_kinds: frozenset


class ServicePolicy:
    def __init__(self, document):
        if not isinstance(document,dict) or set(document) != {'version','services'} or type(document['version']) is not int or document['version'] != 1 or not isinstance(document['services'],list):
            raise ValueError('service_policy_invalid')
        self.entries=[]
        for item in document['services']:
            if not isinstance(item,dict) or set(item) != {'key','application_id','executor_actor_id','operations','scope_kinds'}:
                raise ValueError('service_policy_invalid')
            if (not isinstance(item['key'],str) or not item['key'] or not item['key'].isascii() or not isinstance(item['application_id'],str)
                    or not isinstance(item['executor_actor_id'],str) or not isinstance(item['operations'],list)
                    or not isinstance(item['scope_kinds'],list) or any(not isinstance(value,str) for value in item['operations']+item['scope_kinds'])):
                raise ValueError('service_policy_invalid')
            if any(secrets.compare_digest(item['key'], key) for key,_ in self.entries):
                raise ValueError('service_policy_invalid')
            operations=frozenset(item['operations']); kinds=frozenset(item['scope_kinds'])
            if not operations or not operations <= {'create','finalize','metadata','read'} or not kinds or not kinds <= {'application','organization','account'}:
                raise ValueError('service_policy_invalid')
            from contracts import Owner
            Owner(application_id=item['application_id'], kind='application')
            self.entries.append((item['key'],Caller(item['application_id'],UUID(item['executor_actor_id']),operations,kinds)))

    @classmethod
    def load(cls, path):
        fd=os.open(path,os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
        try:
            info=os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode)!=0o600 or info.st_uid != os.geteuid():
                raise ValueError('service_policy_permissions_invalid')
            try:
                with os.fdopen(fd,'rb',closefd=False) as source:raw=source.read(MAX_POLICY_BYTES+1)
                if len(raw)>MAX_POLICY_BYTES:raise ValueError('service_policy_invalid')
                return cls(json.loads(raw.decode('utf-8'),object_pairs_hook=closed_object))
            except Exception:raise ValueError('service_policy_invalid') from None
        finally: os.close(fd)

    def authorize(self,key,operation,owner):
        if not isinstance(key,str) or not key.isascii():raise HTTPException(403,{'code':'content_denied'})
        for expected,caller in self.entries:
            if secrets.compare_digest(key,expected):
                if operation in caller.operations and owner.application_id==caller.application_id and owner.kind in caller.scope_kinds:
                    return caller
                break
        raise HTTPException(403,{'code':'content_denied'})
