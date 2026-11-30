"""Synthetic host metadata fixture; actual UID ownership is proved by native release."""
import json
import os
from types import SimpleNamespace
from unittest.mock import patch
import content_policy


def prepare(directory):
    path=directory/'content-service-policy.json'
    path.write_text(json.dumps({'version':1,'services':[{'key':'fixture-content-policy','application_id':'pts','executor_actor_id':'11111111-1111-4111-8111-111111111111','operations':['read'],'scope_kinds':['application']}]}))
    path.chmod(0o600)
    env=directory/'content.env'
    text=env.read_text() if env.exists() else ''
    if 'CONTENT_SERVICE_POLICY_FILE=' not in text:env.write_text(text+'CONTENT_SERVICE_POLICY_FILE='+content_policy.TARGET+'\n')
    return path


def validate(directory,values):
    real_fstat=os.fstat
    def metadata(fd):
        actual=real_fstat(fd)
        return SimpleNamespace(st_mode=actual.st_mode,st_uid=65532)
    with patch.object(content_policy.os,'fstat',side_effect=metadata):
        return content_policy.validate_policy(directory,values)
