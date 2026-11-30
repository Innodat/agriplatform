"""Interpret a single consistent owned relationship/period snapshot."""
from datetime import date,datetime,timezone
from contracts import identifier,iso_date,positive_revision

def interpret(row,org,person,as_of):
    common=dict(org_id=str(org),person_id=str(person),observed_at=datetime.now(timezone.utc).isoformat())
    if row is None:return dict(status='not_found',**common)
    employment=identifier(row['id']);revision=positive_revision(row['revision'])
    periods=[];ids=set()
    for raw in row['periods']:
        if set(raw)!={'id','start_date','end_date'}:raise ValueError('period')
        key=identifier(raw['id']);start=iso_date(raw['start_date']);end=iso_date(raw['end_date']) if raw['end_date'] is not None else None
        if key in ids or end is not None and end<start:raise ValueError('period')
        ids.add(key);periods.append((start,end,key))
    periods.sort(key=lambda p:p[0])
    for previous,current in zip(periods,periods[1:]):
        if previous[1] is None or current[0]<=previous[1]:raise ValueError('period_overlap')
    common.update(employment_id=str(employment),revision=revision)
    if as_of is None:return dict(status='found',**common,has_periods=bool(periods))
    if not periods:return dict(status='effective',**common,as_of_date=as_of.isoformat(),employment_state='setup_required',period=None)
    current=next((p for p in periods if p[0]<=as_of and (p[1] is None or p[1]>=as_of)),None)
    future=next((p for p in periods if p[0]>as_of),None)
    selected=current or future or periods[-1]
    state='current' if current else 'future' if future else 'ended'
    return dict(status='effective',**common,as_of_date=as_of.isoformat(),employment_state=state,period=dict(period_id=str(selected[2]),start_date=selected[0].isoformat(),end_date=selected[1].isoformat() if selected[1] else None))
