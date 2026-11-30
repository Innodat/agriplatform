"""Approved E1 own-employment discovery/effective contract."""
import sys
from pathlib import Path
from datetime import date
from uuid import UUID
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from employment import interpret
ORG=UUID('33333333-3333-4333-8333-333333333333')
PERSON=UUID('44444444-4444-4444-8444-444444444444')
EMP=UUID('55555555-5555-4555-8555-555555555555')
PERIOD=UUID('66666666-6666-4666-8666-666666666666')

def row(periods):return {'id':EMP,'revision':9223372036854775807,'periods':periods}
def period(start,end=None,id=PERIOD):return {'id':str(id),'start_date':start,'end_date':end}
def test_authorized_absence_and_no_periods():
    assert set(interpret(None,ORG,PERSON,None))=={'status','org_id','person_id','observed_at'}
    result=interpret(row([]),ORG,PERSON,None)
    assert result['status']=='found' and result['has_periods'] is False and result['revision']=='9223372036854775807'
    dated=interpret(row([]),ORG,PERSON,date(2026,1,1))
    assert dated['employment_state']=='setup_required' and dated['period'] is None
@pytest.mark.parametrize('day,state,start',[
 ('2026-01-01','current','2026-01-01'),('2026-03-31','current','2026-01-01'),
 ('2026-04-01','future','2026-06-01'),('2026-06-01','current','2026-06-01'),
 ('2026-12-31','ended','2026-06-01')])
def test_inclusive_and_rehire_gap(day,state,start):
    value=interpret(row([period('2026-01-01','2026-03-31'),period('2026-06-01','2026-12-30',UUID(int=7))]),ORG,PERSON,date.fromisoformat(day))
    assert value['employment_state']==state and value['period']['start_date']==start
@pytest.mark.parametrize('periods',[
 [period('2026-01-01','2026-03-31'),period('2026-03-31',None,UUID(int=7))],
 [period('2026-01-01'),period('2027-01-01',None,UUID(int=7))],
 [period('2026-03-31','2026-01-01')],
 [period('infinity')],
])
def test_inconsistent_storage_fails(periods):
    with pytest.raises(ValueError):interpret(row(periods),ORG,PERSON,date(2026,1,1))

def test_finite_gregorian_boundaries():
    for day in ('0001-01-01','9999-12-31'):
        result=interpret(row([period(day,day)]),ORG,PERSON,date.fromisoformat(day))
        assert result['employment_state']=='current'
