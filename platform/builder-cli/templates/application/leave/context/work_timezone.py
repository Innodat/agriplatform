"""Leave-owned timezone chain, selected by retained UTC applicability intervals."""
import asyncio,time
from dataclasses import dataclass
from zoneinfo import ZoneInfo
import psycopg
from psycopg.rows import dict_row
from runtime_database import validated_url
from access_client import Failure

@dataclass(frozen=True,repr=False)
class TimezoneObservation:
    zone:str|None
    notice:str|None
    evidence:dict

def resolve(row,org,employment,now):
    missing=lambda:TimezoneObservation(None,'work_timezone_missing',{})
    invalid=lambda:TimezoneObservation(None,'work_timezone_invalid',{})
    if not row:return missing()
    assignment=row.get('assignment');settings=row.get('settings');profile=row.get('profile');version=row.get('version')
    for value in (settings,assignment,profile,version):
        if value is not None and value['org_id']!=org:return invalid()
    if assignment is not None and assignment['employment_id']!=employment:return invalid()
    selected=assignment['profile_id'] if assignment and assignment['profile_id'] is not None else settings['default_profile_id'] if settings else None
    if selected is None:return missing()
    if profile is None or profile['id']!=selected or profile['archived_at'] is not None:return invalid()
    if version is None:return missing()
    if version['profile_id']!=selected:return invalid()
    # The database selects by UTC, and these checks retain that noncircular basis.
    from datetime import datetime
    def stamp(v):return datetime.fromisoformat(v.replace('Z','+00:00'))
    for value in (assignment,version):
        if value is not None and not(stamp(value['effective_from'])<=now and (value['effective_until'] is None or now<stamp(value['effective_until']))):return invalid()
    zone=assignment['timezone_override'] if assignment and assignment['timezone_override'] is not None else version['work_timezone']
    if zone is None:return missing()
    try:
        if type(zone) is not str or not zone or len(zone)>255 or zone in ('localtime','posixrules') or zone.startswith(('/',':','posix/','right/')):raise ValueError()
        ZoneInfo(zone)
    except (ValueError,KeyError):return invalid()
    return TimezoneObservation(zone,None,{'settings':settings,'assignment':assignment,'profile':profile,'version':version,'resolved_at':now.isoformat()})

class ConfigurationRepository:
    def __init__(self,url):self.url=validated_url(url).set(drivername='postgresql').render_as_string(hide_password=False)
    def __repr__(self):return '<LeaveConfigurationRepository private>'
    async def timezone(self,context,employment,budget,now):
        conn=None;expiry=None
        try:
            async with asyncio.timeout_at(budget.deadline):
                conn=await psycopg.AsyncConnection.connect(self.url,connect_timeout=max(1,min(3,int(budget.remaining()))),row_factory=dict_row)
                expiry=asyncio.get_running_loop().call_at(budget.deadline,conn.pgconn.finish)
                async with conn.transaction():
                    await conn.execute('SET TRANSACTION READ ONLY')
                    await conn.execute("SELECT set_config('transaction_timeout',%s,true),set_config('statement_timeout',%s,true),set_config('lock_timeout',%s,true),set_config('app.org_id',%s,true),set_config('app.actor_id',%s,true),set_config('app.employment_id',%s,true),set_config('app.mode','own_read',true)",(str(budget.milliseconds(2)),str(budget.milliseconds(2)),str(budget.milliseconds(1)),context.decision.authorization_scope.org_id,context.decision.actor_id,employment))
                    # One statement/snapshot covers default, explicit assignment,
                    # profile and applicable version; no external HTTP in this scope.
                    cursor=await conn.execute('''SELECT to_jsonb(s) settings,to_jsonb(a) assignment,to_jsonb(p) profile,to_jsonb(v) version
                        FROM (SELECT %s::uuid org_id) o
                        LEFT JOIN leave.organization_settings s ON s.org_id=o.org_id
                        LEFT JOIN leave.employment_settings a ON a.org_id=o.org_id AND a.employment_id=%s::uuid AND a.effective_from<=%s AND (a.effective_until IS NULL OR %s<a.effective_until)
                        LEFT JOIN leave.work_profile p ON p.org_id=o.org_id AND p.id=coalesce(a.profile_id,s.default_profile_id)
                        LEFT JOIN leave.work_profile_version v ON v.org_id=p.org_id AND v.profile_id=p.id AND v.effective_from<=%s AND (v.effective_until IS NULL OR %s<v.effective_until)''',(context.decision.authorization_scope.org_id,employment,now,now,now,now))
                    rows=await cursor.fetchall()
                    if len(rows)!=1:raise ValueError()
                budget.remaining()
                return resolve(rows[0],context.decision.authorization_scope.org_id,employment,now)
        except asyncio.CancelledError:raise
        except Exception:raise Failure(503,'dependency_unavailable') from None
        finally:
            if expiry is not None:expiry.cancel()
            if conn is not None:
                conn.pgconn.finish()
                try:
                    async with asyncio.timeout(.1):await conn.close()
                except BaseException:pass
