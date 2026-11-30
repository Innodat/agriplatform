"""Provision registered Machon app hostnames through the pinned Cloudflare CLI contract."""
import ipaddress
import json
import os
from pathlib import Path
import re
import stat
import subprocess
from tempfile import TemporaryDirectory
import time
from uuid import uuid4


DNS = 'dns-only-a'
WORKER = 'worker-custom-domain'
LABEL = r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?'
CREDENTIALS = {
    'dns': ('MACHON_CLOUDFLARE_DNS_TOKEN', 'cloudflare-machon.token'),
    'workers': ('MACHON_CLOUDFLARE_WORKERS_TOKEN', 'cloudflare-machon-release.token'),
}


class DomainError(ValueError):
    pass


def require(condition, code):
    if not condition:
        raise DomainError(code)


def unique_object(pairs):
    fields = dict(pairs)
    require(len(fields) == len(pairs), 'app_domain_duplicate_key')
    return fields


def load_registry(path):
    data = json.loads(path.read_bytes(), object_pairs_hook=unique_object)
    require(data.keys() == {'version', 'zone', 'apps'} and type(data['version']) is int and data['version'] == 1,
            'app_domain_registry_invalid')
    zone = data['zone']
    require(zone.keys() == {'name', 'id', 'account_id'} and zone['name'] == 'machon.io'
            and all(re.fullmatch('[a-f0-9]{32}', zone[key]) for key in ('id', 'account_id')),
            'app_domain_zone_invalid')
    hosts = set()
    workers = set()
    for app, route in data['apps'].items():
        host, kind = route['hostname'], route['kind']
        require(re.fullmatch(LABEL, app) and re.fullmatch(LABEL + r'\.machon\.io', host) and host not in hosts,
                'app_domain_hostname_invalid_or_duplicate')
        hosts.add(host)
        if kind == DNS:
            address = ipaddress.IPv4Address(route['address'])
            require(route.keys() == {'hostname', 'kind', 'address', 'ttl'} and address.is_global
                    and not address.is_multicast and type(route['ttl']) is int and 60 <= route['ttl'] <= 86400,
                    'app_domain_dns_target_invalid')
        else:
            require(kind == WORKER and route.keys() == {'hostname', 'kind', 'worker'}
                    and re.fullmatch(LABEL, route['worker']) and route['worker'] not in workers,
                    'app_domain_worker_target_invalid_or_duplicate')
            workers.add(route['worker'])
    return data


def token_for(root, role):
    variable, filename = CREDENTIALS[role]
    token = os.environ.get(variable)
    if token is None:
        path = root / '.local' / 'credentials' / filename
        try:
            with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as secret:
                info = os.fstat(secret.fileno())
                require(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode) == 0o600
                        and info.st_uid == os.getuid() and info.st_nlink == 1 and info.st_size <= 512,
                        'app_domain_' + role + '_credential_custody_invalid')
                token = secret.read(513).decode('ascii').strip()
        except (OSError, UnicodeError):
            raise DomainError('app_domain_' + role + '_credential_unavailable') from None
    require(re.fullmatch('[A-Za-z0-9_-]{20,180}', token), 'app_domain_' + role + '_credential_invalid')
    return token


class Cloudflare:
    def __init__(self, root, zone, work):
        self.root, self.zone, self.work = root, zone, work

    def run(self, phase, role, args, *, json_result=True):
        env = {key: value for key, value in os.environ.items()
               if not key.startswith(('CF_', 'CLOUDFLARE_', 'WRANGLER_', 'MACHON_CLOUDFLARE_'))}
        env.update(CLOUDFLARE_API_TOKEN=token_for(self.root, role), CLOUDFLARE_ACCOUNT_ID=self.zone['account_id'],
                   CLOUDFLARE_ZONE_ID=self.zone['id'], CF_SEND_TELEMETRY='false', CI='true')
        try:
            result = subprocess.run(['cf', *args], cwd=self.work, env=env,
                                    stdin=subprocess.DEVNULL, capture_output=True, timeout=45)
            if result.returncode == 0:
                return json.loads(result.stdout, object_pairs_hook=unique_object) if json_result else None
        except (OSError, subprocess.TimeoutExpired, ValueError):
            pass
        raise DomainError('app_domain_' + phase + '_failed')

    def permissions(self):
        zone = self.zone
        result = self.run('zone_read', 'dns', ['zones', 'list', '--name', zone['name'],
                                              '--account-id', zone['account_id']])
        require(isinstance(result, list) and len(result) == 1, 'app_domain_zone_mismatch')
        item, = result
        require(item['id'] == zone['id'] and item['name'] == zone['name'] and item['status'] == 'active'
                and item['account']['id'] == zone['account_id'], 'app_domain_zone_mismatch')
        return item['permissions']

    def records(self, hostname):
        records = self.run('dns_read', 'dns', ['dns', 'records', 'list', '--zone', self.zone['id'],
                                               '--name', hostname, '--per-page', '100'])
        require(isinstance(records, list) and all(record['name'] == hostname for record in records),
                'app_domain_dns_read_mismatch')
        return records


def worker_package(path, route, zone):
    output = path / '.cloudflare' / 'output' / 'v0'
    workers = output / 'workers'
    config = json.loads((output / 'config.json').read_bytes(), object_pairs_hook=unique_object)
    worker = json.loads((workers / 'default' / 'worker.config.json').read_bytes(), object_pairs_hook=unique_object)
    require(config == {'accountId': zone['account_id'], 'buildContext': {'isPreview': False}}
            and {item.name for item in workers.iterdir()} == {'default'}
            and worker.keys() <= {'assets', 'compatibilityDate', 'compatibilityFlags', 'domains', 'env', 'manifest',
                                  'name', 'observability', 'previewUrls', 'workersDev'}
            and worker['name'] == route['worker'] and worker['domains'] == [route['hostname']]
            and worker['previewUrls'] is False and worker['workersDev'] is False,
            'app_domain_worker_package_mismatch')


def dns_body(route):
    return {'type': 'A', 'name': route['hostname'], 'content': route['address'], 'ttl': route['ttl'], 'proxied': False}


def matches_record(item, desired):
    return all(item.get(key) == value for key, value in desired.items())


def observed(cf, route):
    records = cf.records(route['hostname'])
    if not records:
        return 'available'
    require(len(records) == 1, 'app_domain_hostname_conflict')
    item, = records
    if route['kind'] == DNS:
        require(matches_record(item, dns_body(route)), 'app_domain_hostname_conflict')
        return 'dns_record_verified'
    require(item.get('type') == 'AAAA' and item.get('content') == '100::' and item.get('proxied') is True,
            'app_domain_hostname_conflict')
    return 'worker_edge_dns_present'


def readback(cf, route):
    for attempt in range(3):
        state = observed(cf, route)
        if state != 'available':
            return state
        if attempt < 2:
            time.sleep(1)
    raise DomainError('app_domain_publication_unverified')


def withdraw_conflicting_create(cf, desired):
    current = cf.records(desired['name'])
    ours = [item for item in current if item.get('comment') == desired['comment']]
    if not ours:
        return
    require(len(ours) == 1 and matches_record(ours[0], desired), 'app_domain_created_record_changed')
    identifier = ours[0].get('id')
    require(isinstance(identifier, str) and re.fullmatch('[a-f0-9]{32}', identifier),
            'app_domain_dns_create_not_identified')
    cf.run('dns_concurrent_conflict_restore', 'dns',
           ['dns', 'records', 'delete', identifier, '--zone', cf.zone['id'], '--force'], json_result=False)
    require(all(item.get('id') != identifier for item in cf.records(desired['name'])),
            'app_domain_dns_concurrent_conflict_restore_unverified')


def reconcile(cf, route, mode):
    require(mode != 'apply' or route['kind'] == DNS, 'app_domain_worker_uses_release_publication')
    permissions = cf.permissions()
    require('#dns_records:read' in permissions, 'app_domain_dns_read_required')
    state = observed(cf, route)
    if mode == 'inspect' or state != 'available':
        if state == 'worker_edge_dns_present':
            worker = cf.run('worker_read', 'workers', ['workers', 'get', route['worker']])
            require(worker['name'] == route['worker'], 'app_domain_worker_mismatch')
        return {'state': state, 'changed': False, 'dns_write_available': '#dns_records:edit' in permissions}
    require('#dns_records:edit' in permissions, 'app_domain_dns_write_required')
    desired = {**dns_body(route), 'comment': 'Machon app domain operation ' + uuid4().hex}
    args = ['dns', 'records', 'create', '--zone', cf.zone['id'], '--body', json.dumps(desired)]
    receipt = {'changed': True}
    try:
        cf.run('dns_create', 'dns', args)
    except DomainError:
        receipt = {'changed': None, 'reconciled': True}
    try:
        return {'state': readback(cf, route), **receipt}
    except DomainError as error:
        if str(error) == 'app_domain_hostname_conflict':
            withdraw_conflicting_create(cf, desired)
            raise DomainError('app_domain_concurrent_dns_conflict_recovered') from None
        raise


def configure(parser):
    parser.add_argument('app')
    parser.add_argument('mode', choices=('plan', 'inspect', 'apply'))
    parser.add_argument('--worker-package', type=Path)


def execute(root, args):
    try:
        registry = load_registry(root / 'platform/deployment/app-domains.json')
        require(args.app in registry['apps'], 'app_domain_unknown')
        zone, route = registry['zone'], registry['apps'][args.app]
        if args.worker_package is not None:
            require(route['kind'] == WORKER and args.mode in ('plan', 'inspect'), 'app_domain_unexpected_worker_package')
            worker_package(args.worker_package, route, zone)
        plan = {'app': args.app, 'zone': zone['name'], **route}
        if args.mode == 'plan':
            return {**plan, 'state': 'planned'}
        with TemporaryDirectory(prefix='machon-app-domain-') as work:
            return {**plan, **reconcile(Cloudflare(root, zone, work), route, args.mode)}
    except DomainError as error:
        raise SystemExit(str(error)) from None
    except (OSError, ValueError, AttributeError, KeyError, TypeError):
        raise SystemExit('app_domain_input_or_provider_invalid') from None
