"""Bounded, recoverable certificate adoption under the release coordinator's lock."""
import argparse
import fcntl
import hashlib
import http.client
import io
import json
import os
import re
from pathlib import Path
import signal
import shutil
import socket
import ssl
import stat
import subprocess
import tempfile
import time
from urllib.parse import urlsplit

PRIMARY_SECONDS = 180
RECOVERY_SECONDS = 120
KDG_HOST = 'kdg.machon.io'


class Failure(Exception):
    """Only locally selected stable identifiers cross the diagnostic boundary."""
    def __init__(self, code):
        self.code = code
        super().__init__(code)


class Control:
    def __init__(self):
        self.interrupted = False

    def stop(self, signum, frame):
        # Drain the bounded current command. The next checkpoint enters recovery.
        self.interrupted = True


class Budget:
    def __init__(self, control=None, seconds=PRIMARY_SECONDS, recovery=False):
        self.control = control or Control()
        self.until = time.monotonic() + seconds
        self.recovery = recovery

    def check(self):
        if self.control.interrupted and not self.recovery:
            raise Failure('interrupted')
        if time.monotonic() >= self.until:
            raise Failure('operation_timeout')

    def timeout(self, maximum):
        self.check()
        return min(maximum, max(0.001, self.until - time.monotonic()))


def run(args, budget, code, maximum=10, **kwargs):
    try:
        result = subprocess.run(args, check=True, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL,
                                timeout=budget.timeout(maximum), **kwargs).stdout
    except Failure:
        raise
    except subprocess.TimeoutExpired:
        raise Failure('command_timeout') from None
    except Exception:
        raise Failure(code) from None
    budget.check()
    return result


def leaf_fingerprint(cert, budget=None):
    # OpenSSL reads the first leaf, even when its DER encoding has no Base64 padding.
    return hashlib.sha256(run(['openssl', 'x509', '-in', str(cert), '-outform', 'DER'],
                              budget or Budget(), 'certificate_parse')).hexdigest()


def validate(cert, key, host, budget=None):
    budget = budget or Budget()
    run(['openssl', 'x509', '-in', str(cert), '-noout', '-checkend', '86400'],
        budget, 'certificate_expiry')
    # x509 -checkhost prints a mismatch but exits zero on some OpenSSL releases.
    # Explicit leaf trust isolates hostname validation from the chain check below.
    run(['openssl', 'verify', '-trusted', str(cert), '-partial_chain',
         '-no-CAfile', '-no-CApath', '-no-CAstore', '-verify_hostname', host, str(cert)],
        budget, 'certificate_hostname')
    certkey = run(['openssl', 'x509', '-in', str(cert), '-pubkey', '-noout'],
                  budget, 'certificate_parse')
    privatekey = run(['openssl', 'pkey', '-in', str(key), '-passin', 'pass:', '-pubout'],
                     budget, 'private_key_parse')
    if certkey != privatekey:
        raise Failure('certificate_key_mismatch')
    run(['openssl', 'verify', '-purpose', 'sslserver', '-verify_hostname', host,
         '-untrusted', str(cert), str(cert)], budget, 'certificate_trust')
    return leaf_fingerprint(cert, budget)


def atomic(path, content, mode=0o600):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            os.fchmod(stream.fileno(), mode)
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
        directory_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try: os.fsync(directory_fd)
        finally: os.close(directory_fd)
    finally:
        if os.path.exists(name): os.unlink(name)


def save(path, document):
    atomic(path, (json.dumps(document, indent=2)+'\n').encode())



def diagnostic(path, report):
    try: save(path, report)
    except Exception: report['diagnostic_write_failed'] = True


def safe_code(error):
    return error.code if isinstance(error, Failure) else 'tls_operation_failed'


def durable_unlink(path):
    path.unlink()
    fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try: os.fsync(fd)
    finally: os.close(fd)


def discard_backup(state, pending):
    backup = Path(pending['backup'])
    if backup.parent == state and backup.name.startswith('tls-backup-'):
        try: shutil.rmtree(backup)
        except OSError: pass  # Completed transaction; retain leftovers for operator cleanup.


def prune_evidence(state):
    # Bound routine polling records only. Failures, recoveries and referenced
    # evidence remain available for explicit operational retention review.
    protected = set()
    def references(value):
        if isinstance(value, str): protected.add(value)
        elif isinstance(value, dict):
            for item in value.values(): references(item)
        elif isinstance(value, list):
            for item in value: references(item)
    try:
        for name in ('current.json', 'tls-pending.json', 'release-pending.json'):
            path = state/name
            if path.exists(): references(json.loads(path.read_text()))
        routine = []
        for path in state.glob('tls-[0-9]*.json'):
            document = json.loads(path.read_text())
            if (document.get('outcome') in ('already_active', 'pending_gateway_activation')
                    and not any(key in document for key in ('recovery', 'prior_recovery'))
                    and str(path) not in protected):
                routine.append(path)
        for path in sorted(routine, key=lambda item: item.stat().st_mtime_ns)[:-96]:
            path.unlink()
    except Exception: pass  # Retention failures must never interfere with recovery.


def protect_gateway(directory):
    directory.chmod(0o750)
    os.chown(directory, -1, 636)
    (directory/'apisix.yaml').chmod(0o640)
    os.chown(directory/'apisix.yaml', -1, 636)


def activate(compose, budget):
    run(['docker', 'compose', '-f', str(compose), 'up', '-d', '--no-deps',
         '--force-recreate', '--pull', 'never', 'gateway'],
        budget, 'gateway_activation', maximum=60)


class ProbeReader(io.RawIOBase):
    """Apply the same deadline to each read made by the HTTP parser."""
    def __init__(self, connection, budget):
        super().__init__()
        self.connection = connection
        self.budget = budget

    def makefile(self, mode):
        return io.BufferedReader(self)

    def readable(self):
        return True

    def readinto(self, buffer):
        self.connection.settimeout(self.budget.timeout(5))
        return self.connection.recv_into(buffer)


def unique_json_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('duplicate JSON member')
    return result


def verify_served(api, fingerprint, budget=None):
    budget = budget or Budget()
    target = urlsplit(api)
    port = target.port or 443
    kdg = target.hostname == KDG_HOST
    path = '/api/v1/context' if kdg else '/directory/api/v2/me/apps'
    route_error = 'kdg_route_health' if kdg else 'api_route_health'
    context = ssl.create_default_context()
    try:
        with socket.create_connection(('127.0.0.1', port), timeout=budget.timeout(5)) as tcp:
            tcp.settimeout(budget.timeout(5))
            with context.wrap_socket(tcp, server_hostname=target.hostname) as tls:
                if hashlib.sha256(tls.getpeercert(binary_form=True)).hexdigest() != fingerprint:
                    raise Failure('served_fingerprint')
                tls.settimeout(budget.timeout(5))
                tls.sendall(('GET '+path+' HTTP/1.1\r\nHost: '+target.netloc+
                             '\r\nConnection: close\r\n\r\n').encode('ascii'))
                response = http.client.HTTPResponse(ProbeReader(tls, budget))
                response.begin()
                if response.status != (401 if kdg else 200):
                    raise Failure(route_error)
                try:
                    length = response.length
                    payload = response.read(65537)
                    if len(payload) > 65536 or (length is not None and len(payload) != length):
                        raise Failure(route_error)
                    body = json.loads(payload, object_pairs_hook=unique_json_object)
                except (ValueError, TypeError, http.client.IncompleteRead):
                    raise Failure(route_error) from None
                if kdg:
                    if (not isinstance(body, dict) or body.get('error_id') != 'authentication_required'
                            or not isinstance(body.get('error'), str) or not body['error']
                            or response.getheader('Cache-Control') != 'private, no-store'
                            or response.getheader('WWW-Authenticate') != 'Bearer'):
                        raise Failure(route_error)
                elif body != {'apps': [], 'protected_access_status': 'sign_in_required'}:
                    raise Failure(route_error)
    except Failure:
        raise
    except ssl.SSLError:
        raise Failure('served_trust') from None
    except TimeoutError:
        budget.check()
        raise Failure('served_connection') from None
    except Exception:
        raise Failure('served_connection') from None
    budget.check()


def verify_retry(api, fingerprint, budget):
    for attempt in range(3):
        try:
            verify_served(api, fingerprint, budget)
            return
        except Failure:
            budget.check()
            if attempt == 2: raise
            time.sleep(min(1, budget.timeout(1)))


def certificate_settings(config, certificate_id):
    if certificate_id == 'api':
        return config
    selected = config.get('kdg_tls')
    if (certificate_id != 'kdg' or config['environment'] != 'production'
            or not isinstance(selected, dict) or set(selected) != {'cert', 'key'}
            or any(not isinstance(value, str) or not Path(value).is_absolute() for value in selected.values())):
        raise Failure('invalid_target')
    destinations = {field: str(Path(selected[field]).resolve()) for field in ('cert', 'key')}
    paths = set(destinations.values())
    shared = (config, *config.get('file_origins', {}).values())
    reserved = {str(Path(settings[field]).resolve()) for settings in shared for field in ('cert', 'key')}
    if len(paths) != 2 or paths & reserved or any('letsencrypt' in Path(path).parts for path in paths):
        raise Failure('invalid_target')
    return {**config, **destinations, 'api': 'https://' + KDG_HOST}


def verify_adoption(config, selected, fingerprint, shared_fingerprint, budget):
    verify_retry(selected['api'], fingerprint, budget)
    if shared_fingerprint is not None:
        verify_retry(config['api'], shared_fingerprint, budget)


def pending_certificate_settings(config, pending):
    certificate_id = pending.get('certificate_id', 'api')
    selected = certificate_settings(config, certificate_id)
    if certificate_id == 'kdg' and (
            pending['previous'] is None or not pending.get('shared_fingerprint')
            or config['api'] != pending.get('shared_origin')
            or pending.get('certificate_paths') != {field: selected[field] for field in ('cert', 'key')}):
        raise Failure('pending_certificate_target_changed')
    return selected


def restore_pending(config, pending, budget, attempt_uncertain=False):
    """Also used after process loss/reboot; intent survives until recovery completes."""
    state = Path(config['state_dir'])
    if pending.get('docker_state_uncertain') and not attempt_uncertain:
        raise Failure('docker_state_uncertain')
    selected = pending_certificate_settings(config, pending)
    previous = pending['previous']
    if previous is not None:
        activate(Path(previous['compose']), budget)
        verify_adoption(config, selected, pending['previous_fingerprint'], pending.get('shared_fingerprint'), budget)
    for field in ('cert', 'key'):
        destination = Path(selected[field])
        backup = Path(pending['backup'])/field
        if field in pending['existed']:
            atomic(destination, backup.read_bytes())
        elif destination.exists():
            destination.unlink()
        budget.check()
    if previous is not None:
        save(state/'current.json', previous)
    if pending.get('docker_state_uncertain'):
        raise Failure('docker_state_uncertain')
    durable_unlink(state/'tls-pending.json')
    discard_backup(state, pending)


def install_pair(config, cert, key, budget):
    for field, source in (('cert', cert), ('key', key)):
        budget.check()
        atomic(Path(config[field]), source.read_bytes())
        budget.check()


def gateway_certificate(document, host=None, certificate_id='api'):
    """Select the explicit certificate owner and reject overlapping SNI names."""
    certificates=document.get('ssls')
    if not isinstance(certificates,list) or not certificates or any(not isinstance(value,dict) for value in certificates):
        raise Failure('unsupported_tls_configuration')
    identifiers=[value.get('id') for value in certificates]
    if (any(not isinstance(value, str) for value in identifiers) or len(set(identifiers)) != len(identifiers)
            or 'api' not in identifiers or certificate_id not in identifiers):
        raise Failure('unsupported_tls_configuration')
    selected=certificates[identifiers.index(certificate_id)];names=[]
    for certificate in certificates:
        snis=certificate.get('snis')
        # Preserve the supported single-certificate predecessor representation.
        if snis is None and len(certificates)==1:continue
        if not isinstance(snis,list) or not snis or any(not isinstance(name,str) or not re.fullmatch(r'[a-zA-Z0-9.-]+',name) for name in snis):
            raise Failure('unsupported_tls_configuration')
        names.extend(name.lower() for name in snis)
    if len(names)!=len(set(names)) or (host is not None and selected.get('snis') is not None and selected['snis']!=[host]):
        raise Failure('unsupported_tls_configuration')
    return selected


def gateway_file_bindings(compose):
    directory = Path('/usr/local/apisix/conf')
    targets = {directory / name: name for name in ('config.yaml', 'apisix.yaml')}
    bindings = {}
    for index, mount in enumerate(compose['services']['gateway']['volumes']):
        if isinstance(mount, str):
            parts = mount.split(':')
            target_path = parts[0] if len(parts) == 1 else parts[1] if len(parts) in (2, 3) else None
        else:
            parts = []
            target_path = mount.get('target') if isinstance(mount, dict) else None
        if not isinstance(target_path, str):
            raise Failure('unsupported_gateway_mount')
        if not target_path.startswith('/'):
            raise Failure('unsupported_gateway_mount')
        target = Path('/' + target_path.lstrip('/'))
        if '..' in target.parts:
            raise Failure('unsupported_gateway_mount')
        if target not in targets:
            if any(target in path.parents or path in target.parents for path in targets):
                raise Failure('unsupported_gateway_mount')
            continue
        name = targets[target]
        if len(parts) != 3 or parts[1:] != [str(target), 'ro'] or name in bindings:
            raise Failure('unsupported_gateway_mount')
        source = Path(parts[0])
        if not source.is_absolute() or source.name != name or source.resolve() != source:
            raise Failure('unsupported_gateway_mount')
        info, parent = source.lstat(), source.parent.lstat()
        if (not stat.S_ISREG(info.st_mode) or not stat.S_ISDIR(parent.st_mode)
                or any(item.st_uid != os.geteuid() or item.st_mode & 0o022 for item in (info, parent))):
            raise Failure('unsupported_gateway_mount')
        if name == 'apisix.yaml' and info.st_mode & stat.S_IROTH and parent.st_mode & stat.S_IXOTH:
            raise Failure('unsupported_gateway_mount')
        bindings[name] = (index, source)
    if set(bindings) != set(targets.values()) or len({source.parent for _, source in bindings.values()}) != 1:
        raise Failure('unsupported_gateway_mount')
    return bindings


def gateway_release_inputs(previous):
    compose = json.loads(previous.read_text(), object_pairs_hook=unique_json_object)
    bindings = gateway_file_bindings(compose)
    routing = bindings['apisix.yaml'][1].read_text().removesuffix('\n#END\n')
    return compose, bindings, json.loads(routing, object_pairs_hook=unique_json_object)


def retain_relative_gateway_binds(volumes, project_directory):
    # A new Compose filename otherwise resolves relative binds from the renewal directory.
    for index, mount in enumerate(volumes):
        if isinstance(mount, str):
            source, separator, rest = mount.partition(':')
            if separator and (source in ('.', '..') or source.startswith(('./', '../'))):
                volumes[index] = os.path.abspath(project_directory / source) + ':' + rest
        elif mount.get('type') == 'bind':
            source = mount.get('source')
            if (isinstance(source, str) and not Path(source).is_absolute()
                    and source != '~' and not source.startswith('~/')):
                volumes[index] = {**mount, 'source': os.path.abspath(project_directory / source)}


def prepare_gateway(current, cert, key, state, host=None, certificate_id='api'):
    previous = Path(current['compose'])
    compose, bindings, old = gateway_release_inputs(previous)
    selected=gateway_certificate(old,host,certificate_id)
    material = {'cert': cert.read_text(), 'key': key.read_text()}
    if all(selected[field] == value for field, value in material.items()):
        return None
    directory = Path(tempfile.mkdtemp(prefix='tls-gateway-', dir=state))
    selected.update(material)
    atomic(directory/'apisix.yaml', (json.dumps(old, indent=2)+'\n#END\n').encode())
    atomic(directory/'config.yaml', bindings['config.yaml'][1].read_bytes(), 0o644)
    volumes = compose['services']['gateway']['volumes']
    for name, (index, _) in bindings.items():
        volumes[index] = str(directory/name)+':/usr/local/apisix/conf/'+name+':ro'
    retain_relative_gateway_binds(volumes, previous.parent)
    save(directory/'compose.json', compose)
    protect_gateway(directory)
    return directory/'compose.json'


def install(config, cert, key, control=None, *, certificate_id='api'):
    control = control or Control()
    budget = Budget(control)
    state = Path(config['state_dir'])
    state.mkdir(parents=True, exist_ok=True, mode=0o750)
    evidence = state/('tls-'+str(time.time_ns())+'.json')
    report = {'operation': 'tls_adoption', 'started_at': int(time.time()),
              'outcome': 'failed', 'phase': 'lock'}
    if certificate_id == 'kdg':
        report['certificate_id'] = certificate_id
    pending_path = state/'tls-pending.json'
    diagnostic(evidence, report)
    try:
        with (state/'release.lock').open('a') as lock:
            try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError: raise Failure('release_busy') from None
            if (state/'release-pending.json').exists():
                raise Failure('release_activation_pending')
            if certificate_id == 'kdg' and any((state/name).exists() for name in (
                    'maintenance-pending.json', 'maintenance-forward-pending.json', 'forward-pending.json')):
                raise Failure('maintenance_pending')
            target = urlsplit(config['api'])
            if (config['environment'] not in ('production', 'staging') or target.scheme != 'https'
                    or not target.hostname or target.username or target.password
                    or target.path or target.query or target.fragment):
                raise Failure('invalid_target')
            if pending_path.exists():
                report['phase'] = 'interrupted_operation_recovery'
                diagnostic(evidence, report)
                try:
                    pending = json.loads(pending_path.read_text(), object_pairs_hook=unique_json_object)
                    if isinstance(pending, dict) and ('schema_version' in pending or 'selection' in pending):
                        raise Failure('shared_tls_recovery_pending')
                    report['recovered_certificate_id'] = pending.get('certificate_id', 'api')
                    restore_pending(config, pending,
                                    Budget(control, RECOVERY_SECONDS, recovery=True))
                    report['prior_recovery'] = 'verified'
                except Exception as error:
                    report['prior_recovery_code'] = safe_code(error)
                    report['prior_recovery'] = 'failed'
                    if report['prior_recovery_code'] == 'shared_tls_recovery_pending':
                        raise
                    raise Failure('prior_recovery_failed') from None
                # Bound a reboot reconciliation to recovery only; next timer adopts.
                report['outcome'] = 'recovered_retry_required'
                return report
            selected = certificate_settings(config, certificate_id)
            host = KDG_HOST if certificate_id == 'kdg' else target.hostname
            current_path = state/'current.json'
            current = json.loads(current_path.read_text()) if current_path.exists() else None
            if certificate_id == 'kdg' and current is None:
                raise Failure('kdg_gateway_not_active')
            if certificate_id == 'kdg' and (
                    {Path(selected[field]).resolve() for field in ('cert', 'key')} & {cert.resolve(), key.resolve()}):
                raise Failure('invalid_target')
            report['phase'] = 'validation'
            with tempfile.TemporaryDirectory(prefix='tls-candidate-', dir=state) as temp:
                snapshot = Path(temp)
                atomic(snapshot/'fullchain.pem', cert.read_bytes())
                atomic(snapshot/'privkey.pem', key.read_bytes())
                cert, key = snapshot/'fullchain.pem', snapshot/'privkey.pem'
                fingerprint = validate(cert, key, host, budget)
                report['fingerprint'] = fingerprint
                candidate = None
                previous_fingerprint = None
                shared_fingerprint = None
                if current:
                    _, _, old = gateway_release_inputs(Path(current['compose']))
                    atomic(snapshot/'previous.pem', gateway_certificate(old, host, certificate_id)['cert'].encode())
                    previous_fingerprint = leaf_fingerprint(snapshot/'previous.pem', budget)
                    if certificate_id == 'kdg':
                        atomic(snapshot/'shared.pem', gateway_certificate(old, target.hostname)['cert'].encode())
                        shared_fingerprint = leaf_fingerprint(snapshot/'shared.pem', budget)
                    candidate = prepare_gateway(current, cert, key, state, host, certificate_id)
                    if candidate is None:
                        verify_adoption(config, selected, fingerprint, shared_fingerprint, budget)
                if candidate is None and all(Path(selected[field]).exists() and
                        Path(selected[field]).read_bytes() == source.read_bytes()
                        for field, source in (('cert', cert), ('key', key))):
                    report['outcome'] = 'already_active' if current else 'pending_gateway_activation'
                    return report
                backup = Path(tempfile.mkdtemp(prefix='tls-backup-', dir=state))
                existed = []
                for field in ('cert', 'key'):
                    source = Path(selected[field])
                    if source.exists():
                        atomic(backup/field, source.read_bytes())
                        existed.append(field)
                pending = {'previous': current, 'previous_fingerprint': previous_fingerprint,
                           'backup': str(backup), 'existed': existed,
                           'candidate_compose': str(candidate) if candidate else None,
                           'evidence': str(evidence)}
                if certificate_id == 'kdg':
                    pending.update(certificate_id=certificate_id, shared_origin=config['api'],
                                   shared_fingerprint=shared_fingerprint,
                                   certificate_paths={field: selected[field] for field in ('cert', 'key')})
                report['phase'] = 'installation'
                report['previous_compose'] = current['compose'] if current else None
                report['candidate_compose'] = pending['candidate_compose']
                diagnostic(evidence, report)
                save(pending_path, pending)  # fsync intent before any gateway/copy mutation
                try:
                    budget.check()
                    if candidate:
                        report['phase'] = 'gateway_activation'; diagnostic(evidence, report)
                        activate(candidate, budget)
                        budget.check()
                        report['phase'] = 'gateway_verification'; diagnostic(evidence, report)
                        verify_adoption(config, selected, fingerprint, shared_fingerprint, budget)
                    install_pair(selected, cert, key, budget)
                    if candidate:
                        save(current_path, {**current, 'compose': str(candidate), 'tls_evidence': str(evidence)})
                    budget.check()
                    report['outcome'] = ('activated' if candidate else
                                         'already_active' if current else 'pending_gateway_activation')
                    diagnostic(evidence, report)
                    durable_unlink(pending_path)
                    discard_backup(state, pending)
                except BaseException as original_error:
                    if safe_code(original_error) == 'command_timeout':
                        pending['docker_state_uncertain'] = True
                        report['docker_state_uncertain'] = True
                        try: save(pending_path, pending)
                        except Exception: report['intent_write_failed'] = True
                    report['recovery'] = 'failed'; diagnostic(evidence, report)
                    try:
                        restore_pending(config, pending, Budget(control, RECOVERY_SECONDS, recovery=True), attempt_uncertain=True)
                        report['recovery'] = 'verified'
                    except Exception as error:
                        report['recovery_code'] = safe_code(error)
                        if safe_code(error) == 'command_timeout':
                            pending['docker_state_uncertain'] = True
                            report['docker_state_uncertain'] = True
                            try: save(pending_path, pending)
                            except Exception: report['intent_write_failed'] = True
                    raise
    except Failure as failure:
        report['code'] = failure.code
        report['outcome'] = 'failed'
        raise
    except Exception:
        report['code'] = 'tls_operation_failed'
        report['outcome'] = 'failed'
        raise Failure('tls_operation_failed') from None
    finally:
        report['interrupted'] = control.interrupted
        report['finished_at'] = int(time.time())
        diagnostic(evidence, report)
        prune_evidence(state)
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--lineage', required=True, type=Path)
    parser.add_argument('--certificate-id', choices=('api', 'kdg'), default='api')
    args = parser.parse_args()
    control = Control()
    for signum in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(signum, control.stop)
    try:
        report = install(json.loads(args.config.read_text()), args.lineage/'fullchain.pem',
                         args.lineage/'privkey.pem', control, certificate_id=args.certificate_id)
        print(json.dumps({'operation': 'tls_adoption', 'outcome': report['outcome']}))
        if report['outcome'] == 'recovered_retry_required' or report.get('diagnostic_write_failed'): return 1
    except Exception:
        print('TLS adoption failed; inspect protected tls evidence; timer will retry', file=__import__('sys').stderr)
        return 1
    return 0


if __name__ == '__main__': raise SystemExit(main())
