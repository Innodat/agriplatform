"""Focused database checks on a disposable clone; no provider/browser/full proof."""
import hashlib,json,os,sys,uuid
from pathlib import Path
import psycopg,pytest
from psycopg import sql
from sqlalchemy.engine import make_url
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'platform/builder-cli/scripts'))
import leave_context_native_fixture as native

@pytest.fixture(scope='module')
def database():
    baseline=os.environ.get('LEAVE_CONTEXT_FOCUSED_BASELINE')
    if not baseline:pytest.skip('explicit passed synthetic baseline required for focused native checks')
    path=Path(baseline).resolve()
    assert path.is_relative_to(ROOT/'platform/deployment/.local/e1-context')
    source=native.read_private_json(path);assert json.loads((path.parent/'result.json').read_text())['status']=='passed'
    native.guard()
    database='idb_88a737ddad7b_context_review_'+uuid.uuid4().hex[:8]
    server=make_url(source['urls']['admin']).set(database='postgres')
    output=ROOT/'.local/e1-context/20261107T202857Z/review-fixes-01'/('native-focused-'+uuid.uuid4().hex[:8]);output.mkdir(mode=0o700)
    created=False
    try:
        with psycopg.connect(native.raw(server.render_as_string(hide_password=False)),autocommit=True) as c:
            c.execute(sql.SQL('CREATE DATABASE {} TEMPLATE {}').format(sql.Identifier(database),sql.Identifier(source['database'])))
        created=True
        admin=make_url(source['urls']['admin']).set(database=database).render_as_string(hide_password=False)
        runtime=make_url(source['leave_urls']['leave_runtime']).set(database=database).render_as_string(hide_password=False)
        yield admin,runtime,output
    finally:
        if created:
            with psycopg.connect(native.raw(server.render_as_string(hide_password=False)),autocommit=True) as c:c.execute(sql.SQL('DROP DATABASE {} WITH (FORCE)').format(sql.Identifier(database)))
        native.private(output/'custody.json',dict(database=database,source=str(path.relative_to(ROOT)),source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),created=created,terminal='dropped' if created else 'not_created'))

def test_populated_original_runtime_employment_scope(database):
    admin,runtime,output=database
    org,profile,actor=[str(uuid.uuid4()) for _ in range(3)]
    with psycopg.connect(native.raw(admin)) as c:
        c.execute("SELECT set_config('app.actor_id',%s,true)",(actor,))
        c.execute('INSERT INTO leave.work_profile(id,org_id,display_name) VALUES(%s,%s,%s)',(profile,org,'Focused scope fixture'))
    native.verify_employment_settings_scope(admin,runtime,org,profile,[str(uuid.uuid4()) for _ in range(2)],actor,output)

def test_actual_repository_retained_utc_boundaries(database):
    admin,runtime,output=database
    native.verify_configuration_boundaries(admin,runtime,*[str(uuid.uuid4()) for _ in range(3)],output)
