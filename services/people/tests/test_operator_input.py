"""Typed setup commands; no payload can establish executor authority."""
import sys,json
from pathlib import Path
from uuid import uuid4
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from people_operator import parse_command,OperationError

def command(kind='employment.create'):
    return dict(schema_version=1,operation_id=str(uuid4()),command=kind,scope={'kind':'organization','org_id':str(uuid4())},payload={'employment_id':str(uuid4()),'person_id':str(uuid4()),'expected_absent':True} if kind=='employment.create' else {'employment_id':str(uuid4()),'period_id':str(uuid4()),'start_date':'0001-01-01','end_date':'9999-12-31','expected_revision':'9223372036854775807'},reason_code='synthetic_fixture',evidence_ref='proof:people')
@pytest.mark.parametrize('kind',['employment.create','employment.period_add'])
def test_exact_commands(kind):assert parse_command(json.dumps(command(kind)).encode()).command==kind
@pytest.mark.parametrize('field',['actor_id','initiator_actor_id','owner','sql'])
def test_spoofed_extra_fields(field):
    body=command();body[field]=str(uuid4())
    with pytest.raises(OperationError):parse_command(json.dumps(body).encode())
@pytest.mark.parametrize('date',['infinity','0000-01-01','10000-01-01','2026-02-30','20260101'])
def test_date_bounds(date):
    body=command('employment.period_add');body['payload']['start_date']=date
    with pytest.raises(OperationError):parse_command(json.dumps(body).encode())
@pytest.mark.parametrize('revision',['0','01','9223372036854775808',1,True])
def test_revision_bounds(revision):
    body=command('employment.period_add');body['payload']['expected_revision']=revision
    with pytest.raises(OperationError):parse_command(json.dumps(body).encode())
def test_duplicate_key_and_size():
    for body in (b'{"schema_version":1,"schema_version":1}',b' '*65537):
        with pytest.raises(OperationError):parse_command(body)
