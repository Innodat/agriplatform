"""Bounded PostgreSQL connection policy shared by the KDG runtime pools."""
from ipaddress import ip_address
from pathlib import Path
import re
import ssl
from urllib.parse import parse_qsl, unquote, urlsplit

from sqlalchemy.engine import URL, make_url


DRIVERS = ('postgresql', 'postgresql+psycopg')
RUNTIME_ROLE = 'kdg_capture_runtime'
TLS_OPTIONS = {'hostaddr', 'sslmode', 'sslrootcert'}
DNS_LABEL = re.compile(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?')


def _is_dns_hostname(hostname):
    name = hostname.removesuffix('.')
    if len(name) > 253 or not all(DNS_LABEL.fullmatch(label) for label in name.split('.')):
        return False
    try:
        ip_address(name)
    except ValueError:
        return True
    return False


def _verified_connection(value, expected_role):
    if '#' in value or re.search(r'[\x00-\x20\x7f]|%(?![0-9a-fA-F]{2})', value):
        raise ValueError('invalid_database_policy')
    parsed = urlsplit(value)
    hostname, port = parsed.hostname, parsed.port
    username = unquote(parsed.username or '', errors='strict')
    password = unquote(parsed.password or '', errors='strict')
    database = unquote(parsed.path[1:], errors='strict')
    authority = parsed.netloc.rsplit('@', 1)[-1]
    if (parsed.scheme not in DRIVERS or not hostname or not _is_dns_hostname(hostname)
            or not port or authority.startswith('[') or parsed.netloc.count('@') != 1
            or username != expected_role
            or not password or not database or '\x00' in password or '\x00' in database):
        raise ValueError('invalid_database_policy')

    pairs = parse_qsl(parsed.query, strict_parsing=True, keep_blank_values=True,
                      max_num_fields=len(TLS_OPTIONS), errors='strict')
    tls = dict(pairs)
    if (tls.keys() != TLS_OPTIONS or tls['sslmode'] != 'verify-full'
            or '%' in tls['hostaddr'] or '\x00' in tls['sslrootcert']):
        raise ValueError('invalid_database_policy')
    tls['hostaddr'] = str(ip_address(tls['hostaddr']))
    ca = Path(tls['sslrootcert'])
    if not ca.is_absolute() or not ca.is_file():
        raise ValueError('invalid_database_policy')
    ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT).load_verify_locations(cafile=ca)

    url = URL.create('postgresql+psycopg', username=username, password=password,
                     host=hostname, port=port, database=database)
    return url, tls


def database_connection(database_url, *, expected_role=RUNTIME_ROLE):
    """Return the SQLAlchemy URL and explicit psycopg arguments without connecting."""
    parsed = make_url(database_url)
    if parsed.query and isinstance(database_url, str):
        url, options = _verified_connection(database_url, expected_role)
        options['gssencmode'] = 'disable'
    else:
        url = _legacy_url(parsed)
        options = {'hostaddr': url.host}
    return url, dict(options, port=url.port or 5432, connect_timeout=3,
                     passfile='/dev/null')


def _legacy_url(url):
    if (url.drivername not in DRIVERS or url.query
            or not url.username or not url.password or not url.database or not url.host
            or (url.port is not None and not 1 <= url.port <= 65535)):
        raise ValueError('invalid_database_policy')
    ip_address(url.host)
    return url.set(drivername='postgresql+psycopg')
