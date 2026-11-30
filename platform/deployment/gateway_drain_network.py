"""Observe accepted TCP work and manage the exact operation-owned ingress fence."""

from ipaddress import ip_address
import json
import os
from pathlib import Path
import re
from time import monotonic, sleep
from uuid import UUID


NFT = '/usr/sbin/nft'
IP = '/usr/sbin/ip'
PROC = Path('/proc')
HOST_PORT = 443
GATEWAY_PORT = 9443
LIMIT = 262144
TCP_STATES = {f'{state:02X}' for state in range(1, 13)}
TCP_FLAGS = ('fin', 'syn', 'rst', 'ack')


class Refusal(ValueError):
    pass


def require(ok, reason):
    if not ok:
        raise Refusal(reason)


def table_name(operation_id):
    operation = UUID(operation_id)
    require(str(operation) == operation_id, 'maintenance_scope_invalid')
    return 'agriplatform_drain_' + operation.hex


def address_rows(bindings):
    require(type(bindings) is list and 1 <= len(bindings) <= 12, 'maintenance_scope_invalid')
    result = set()
    for binding in bindings:
        name, address, family = (binding[key] for key in ('interface', 'address', 'family'))
        canonical = ip_address(address)
        require(type(name) is str and re.fullmatch(r'[0-9A-Za-z_.-]{1,15}', name) and name != 'lo'
                and family in (4, 6) and family == canonical.version and str(canonical) == address
                and not (canonical.is_loopback or canonical.is_multicast or canonical.is_unspecified
                         or canonical.is_link_local), 'maintenance_scope_invalid')
        result.add((name, address, family))
    require(len(result) == len(bindings), 'maintenance_scope_invalid')
    return sorted(result)


def fence_script(operation_id, bindings):
    name = table_name(operation_id)
    rows = address_rows(bindings)
    rules = [
        f'  iifname "{interface}" {"ip" if family == 4 else "ip6"} daddr {address} '
        f'tcp dport {HOST_PORT} tcp flags & (fin | syn | rst | ack) == syn drop comment "{name}"'
        for interface, address, family in rows
    ]
    return ('create table inet ' + name + '\n'
            + 'add chain inet ' + name + ' stop_new_tls { type filter hook prerouting priority -110; policy accept; }\n'
            + ''.join('add rule inet ' + name + ' stop_new_tls ' + row.strip() + '\n' for row in rules)).encode()


def verified_table(operation_id, bindings, output):
    """Verify exact rule semantics and return the kernel identities for custody."""
    name = table_name(operation_id)
    rows = address_rows(bindings)
    document = json.loads(output)
    entries = [entry for entry in document['nftables'] if set(entry) != {'metainfo'}]
    require(len(entries) == len(rows) + 2 and set(entries[0]) == {'table'} and set(entries[1]) == {'chain'},
            'maintenance_table_changed')
    table, chain = entries[0]['table'].copy(), entries[1]['chain'].copy()
    handles = [table.pop('handle'), chain.pop('handle')]
    require(table == {'family': 'inet', 'name': name} and chain == {
        'family': 'inet', 'table': name, 'name': 'stop_new_tls', 'type': 'filter',
        'hook': 'prerouting', 'prio': -110, 'policy': 'accept',
    }, 'maintenance_table_changed')
    def left(kind, **fields):
        return {kind: fields}
    for entry, (interface, address, family) in zip(entries[2:], rows, strict=True):
        require(set(entry) == {'rule'}, 'maintenance_table_changed')
        rule = entry['rule'].copy()
        expressions = rule.pop('expr')
        handles.append(rule.pop('handle'))
        require(rule == {'family': 'inet', 'table': name, 'chain': 'stop_new_tls', 'comment': name}
                and len(expressions) == 5 and expressions[-1] == {'drop': None}, 'maintenance_table_changed')
        values = ((left('meta', key='iifname'), interface),
                  (left('payload', protocol='ip' if family == 4 else 'ip6', field='daddr'), address),
                  (left('payload', protocol='tcp', field='dport'), HOST_PORT))
        for actual, (field, value) in zip(expressions[:3], values, strict=True):
            require(actual == {'match': {'op': '==', 'left': field, 'right': value}}, 'maintenance_table_changed')
        match = expressions[3]['match']
        mask = match['left']['&'][1]
        if type(mask) is dict and set(mask) == {'set'}:
            mask = mask['set']
        require(set(expressions[3]) == {'match'} and set(match) == {'op', 'left', 'right'}
                and match['op'] == '==' and match['right'] in ('syn', 2)
                and set(match['left']) == {'&'} and len(match['left']['&']) == 2
                and match['left']['&'][0] == left('payload', protocol='tcp', field='flags')
                and (mask == 23 or type(mask) is list and len(mask) == 4 and set(mask) == set(TCP_FLAGS)),
                'maintenance_table_changed')
    require(all(type(handle) is int and handle > 0 for handle in handles), 'maintenance_table_changed')
    return handles


def selected_addresses(run, bindings, deadline):
    expected = address_rows(bindings)
    links = json.loads(run((IP, '-j', 'address', 'show'), deadline))
    observed = set()
    all_addresses = set()
    for link in links:
        name = link['ifname']
        if name == 'lo':
            continue
        for row in link['addr_info']:
            if row['family'] not in ('inet', 'inet6') or row['scope'] != 'global':
                continue
            address = ip_address(row['local'])
            if address.is_global or name == 'wg0':
                observed.add((name, str(address), address.version))
            all_addresses.add(str(address))
    require(observed == set(expected) and len(all_addresses) >= len(expected), 'maintenance_ingress_changed')
    for family in (4, 6):
        routes = json.loads(run((IP, '-j', f'-{family}', 'route', 'show', 'table', 'main', 'default'), deadline))
        expected_devices = {name for name, ip, version in expected if version == family and ip_address(ip).is_global}
        require(routes and {route['dev'] for route in routes} == expected_devices, 'maintenance_ingress_changed')
    return expected


class IngressFence:
    def __init__(self, operation_id, bindings, run):
        self.operation = operation_id
        self.name = table_name(operation_id)
        self.bindings = bindings
        self.run = run

    def identity(self, deadline):
        tables = json.loads(self.run((NFT, '-j', 'list', 'tables'), deadline))['nftables']
        matching = [entry['table'] for entry in tables if 'table' in entry
                    and entry['table'].get('family') == 'inet' and entry['table'].get('name') == self.name]
        if not matching:
            return None
        require(len(matching) == 1, 'maintenance_table_changed')
        return verified_table(self.operation, self.bindings,
                              self.run((NFT, '-j', '-a', 'list', 'table', 'inet', self.name), deadline))

    def prepare(self, deadline):
        selected_addresses(self.run, self.bindings, deadline)
        self.run((NFT, '--check', '-f', '-'), deadline,
                 value=fence_script(self.operation, self.bindings))

    def install(self, deadline):
        require(self.identity(deadline) is None, 'maintenance_table_already_exists')
        self.prepare(deadline)
        self.run((NFT, '-f', '-'), deadline, value=fence_script(self.operation, self.bindings))
        handles = self.identity(deadline)
        require(handles is not None, 'maintenance_table_unconfirmed')
        return handles

    def remove(self, handles, deadline):
        require(handles is not None and self.identity(deadline) == handles, 'maintenance_table_changed')
        self.run((NFT, 'delete', 'table', 'inet', 'handle', str(handles[0])), deadline)
        require(self.identity(deadline) is None, 'maintenance_cleanup_unconfirmed')


def tcp_rows(raw, family):
    lines = raw.decode('ascii').splitlines()
    remote = 'rem_address' if family == 4 else 'remote_address'
    require(lines and lines[0].split()[:4] == ['sl', 'local_address', remote, 'st'],
            'namespace_census_unavailable')
    address_size = 8 if family == 4 else 32
    address = re.compile(rf'[0-9A-F]{{{address_size}}}:[0-9A-F]{{4}}\Z')
    for line in lines[1:]:
        row = line.split()
        require(len(row) >= 10 and address.fullmatch(row[1]) and address.fullmatch(row[2])
                and row[3] in TCP_STATES and re.fullmatch(r'[0-9A-F]{8}:[0-9A-F]{8}', row[4]),
                'namespace_census_unavailable')
        yield row[1], row[2], row[3], tuple(int(value, 16) for value in row[4].split(':'))


def proc_file(path):
    with path.open('rb') as stream:
        data = stream.read(LIMIT + 1)
    require(0 < len(data) <= LIMIT, 'namespace_census_unavailable')
    return data


def process_start(pid):
    row = proc_file(PROC / str(pid) / 'stat').rsplit(b')', 1)[-1].split()
    require(len(row) >= 20 and row[19].isdigit(), 'namespace_census_unavailable')
    return row[19]


def namespace_identity(pid, sandbox):
    identity = (PROC / str(pid) / 'ns' / 'net').stat()
    mount = sandbox.stat()
    host = (PROC / 'self' / 'ns' / 'net').stat()
    key = (identity.st_dev, identity.st_ino)
    require(key == (mount.st_dev, mount.st_ino) and key != (host.st_dev, host.st_ino),
            'namespace_binding_changed')
    return key


def port_census(directory, port):
    counts = [0, 0]
    listener_families = []
    for family in (4, 6):
        raw = proc_file(directory / ('tcp' if family == 4 else 'tcp6'))
        for local, _, state, queues in tcp_rows(raw, family):
            if int(local[-4:], 16) != port:
                continue
            if state == '0A':
                counts[0] += 1
                if family not in listener_families:
                    listener_families.append(family)
            if state not in ('0A', '06') or any(queues):
                counts[1] += 1
    return {'listeners': counts[0], 'listener_families': listener_families, 'active': counts[1]}


def host_census(port):
    return port_census(PROC / 'self' / 'net', port)


def namespace_census(pid, sandbox, port, *, require_listener=True):
    """Count accepted and queued TCP work from one bound Docker network namespace."""
    base = PROC / str(pid)
    namespace = base / 'ns' / 'net'
    start = process_start(pid)
    with namespace.open('rb') as held:
        info = os.fstat(held.fileno())
        identity = (info.st_dev, info.st_ino)
        require(identity == namespace_identity(pid, sandbox),
                'namespace_binding_changed')
        counts = port_census(base / 'net', port)
        require(namespace_identity(pid, sandbox) == identity and process_start(pid) == start
                and (not require_listener or counts['listeners'] > 0), 'namespace_binding_changed')
    return counts


def wait_for_zero(observe, deadline, *, interval=2):
    """Require two complete zero observations. A stream may outlast this window."""
    previous = False
    while deadline > monotonic():
        empty = observe(deadline)
        require(type(empty) is bool, 'affected_work_unavailable')
        if empty and previous and deadline > monotonic():
            return
        previous = empty
        sleep(max(0, min(interval, deadline - monotonic())))
    raise Refusal('accepted_work_not_settled')
