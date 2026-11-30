"""Read-only guard for the one explicit disposable Leave service acceptance adapter.

No setup, provisioning, migration, lifecycle or credential output belongs here.
"""
import json
import re
import uuid
from pathlib import Path
from sqlalchemy.engine import make_url


def load_fixture(path, owner, repository_root):
    import sys
    deployment=Path(repository_root)/'platform/deployment'
    sys.path.insert(0,str(deployment))
    import dev
    import native_cli as native
    try:
        path=Path(path)
        with dev.directory(path.parent) as parent:
            fixture=dev.decode(dev.read_at(parent,path.name,protected=True))
        if (type(fixture) is not dict or set(fixture) != {'migrator','runtime','operator','foreign_schema',
                'target_id','run_id','owner_id','native_target'}
                or fixture['target_id']!='leave-local' or fixture['owner_id']!=owner
                or fixture['native_target']!='platform/deployment/environments/leave-local.json'
                or str(uuid.UUID(fixture['run_id']))!=fixture['run_id']
                or type(fixture['foreign_schema']) is not str
                or re.fullmatch(r'[a-z][a-z0-9_]{0,62}',fixture['foreign_schema']) is None):
            raise ValueError()
        for kind in ('migrator','runtime','operator'):
            url=make_url(fixture[kind])
            if (url.drivername!='postgresql+psycopg' or url.host != '127.0.0.1'
                    or url.port!=55582 or url.database!='postgres' or url.username!=owner+'_'+kind
                    or not url.password or url.query):
                raise ValueError()
        target_path=Path(repository_root)/fixture['native_target']
        raw=dev.read(target_path);target=dev.decode(raw)
        native.validate_target(target)
        if (target['target_id']!='leave-local' or target['environment_kind']!='local_disposable'
                or target['workspace_root']!=str(Path(repository_root)) or target['ports']['database']!=55582):
            raise ValueError()
        run=native.run_path(target,fixture['run_id'])
        native.check_run(run,target,raw,fixture['run_id'])
        network_id=native.network(target,fixture['run_id'],False,run)
        project=dev.project_identity(target,fixture['run_id'])
        container='supabase_db_'+project
        rows=dev.decode(native.docker(['container','inspect',container],run))
        if type(rows) is not list or len(rows)!=1:raise ValueError()
        row=rows[0]
        networks=row.get('NetworkSettings',{}).get('Networks',{})
        bindings=row.get('NetworkSettings',{}).get('Ports',{}).get('5432/tcp')
        if (row.get('Name')!='/'+container or row.get('State',{}).get('Running') is not True
                or networks.get(project+'-network',{}).get('NetworkID')!=network_id
                or bindings!=[{'HostIp':'127.0.0.1','HostPort':'55582'}]):
            raise ValueError()
        if dev.read(target_path)!=raw:raise ValueError()
        return fixture
    except Exception:
        raise ValueError('service_native_fixture_invalid') from None
