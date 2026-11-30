"""External reference waits cannot occur inside a supplied or local transaction."""
import asyncio,json,sys
from pathlib import Path
from contextlib import asynccontextmanager
from datetime import datetime,timezone
from uuid import uuid4,UUID
import pytest
from psycopg.pq import TransactionStatus
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from people_operator import execute,OperationError

def body():return dict(schema_version=1,operation_id=str(uuid4()),command='employment.create',scope={'kind':'organization','org_id':str(uuid4())},payload={'employment_id':str(uuid4()),'person_id':str(uuid4()),'expected_absent':True},reason_code='synthetic_fixture',evidence_ref=None)
class Connection:
    def __init__(self,command):
        self.command=command;self.info=type('Info',(),{'transaction_status':TransactionStatus.IDLE})();self.events=[];self.last=''
    @asynccontextmanager
    async def transaction(self):
        self.info.transaction_status=TransactionStatus.INTRANS;self.events.append('begin')
        try:yield
        finally:self.events.append('end');self.info.transaction_status=TransactionStatus.IDLE
    async def execute(self,query,parameters=None):self.last=query;self.events.append('reference' if 'command_reference' in query else 'write' if 'execute_command' in query else 'settings');return self
    async def fetchone(self):
        if 'command_reference' in self.last:return (UUID(self.command['payload']['person_id']),)
        c=self.command
        return ({'operation_id':c['operation_id'],'status':'committed','command_version':1,'result_version':1,'committed_at':datetime.now(timezone.utc).isoformat(),'result':{'command':c['command'],'target':{'org_id':c['scope']['org_id'],'employment_id':c['payload']['employment_id'],'person_id':c['payload']['person_id']},'disposition':'created','revision':'1','event_id':str(uuid4())}},)
class Client:
    def __init__(self,connection):self.connection=connection;self.calls=0
    async def references(self,org,person,deadline):
        assert self.connection.info.transaction_status==TransactionStatus.IDLE
        assert self.connection.events[-1]=='end' and 'write' not in self.connection.events
        self.connection.events.append('http');self.calls+=1

def test_reference_http_is_between_transactions():
    value=body();connection=Connection(value);client=Client(connection)
    result=asyncio.run(execute(connection,json.dumps(value).encode(),client))
    assert result['status']=='committed' and client.calls==1
    assert connection.events.index('http')<connection.events.index('write')
def test_busy_connection_refuses_before_reference_or_http():
    value=body();connection=Connection(value);connection.info.transaction_status=TransactionStatus.INTRANS;client=Client(connection)
    with pytest.raises(OperationError) as error:asyncio.run(execute(connection,json.dumps(value).encode(),client))
    assert error.value.code=='connection_busy' and not connection.events and not client.calls
