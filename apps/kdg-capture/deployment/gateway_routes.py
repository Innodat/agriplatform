"""Same-origin APISIX routes for the KDG release candidate."""

HOST = 'kdg.machon.io'


def routes():
    return [
        {
            'id': 'kdg-api',
            'host': HOST,
            'uris': ['/api/v1/*'],
            'methods': ['GET', 'POST', 'PUT'],
            'vars': [['scheme', '==', 'https']],
            'upstream': {
                'type': 'roundrobin',
                'nodes': {'kdg-api:8000': 1},
                'timeout': {'connect': 5, 'send': 30, 'read': 30},
            },
        },
        {
            'id': 'kdg-web',
            'host': HOST,
            'uris': ['/', '/admin', '/sw.js', '/manifest.webmanifest', '/icon.svg', '/assets/*'],
            'methods': ['GET', 'HEAD'],
            'vars': [['scheme', '==', 'https']],
            'upstream': {
                'type': 'roundrobin',
                'nodes': {'kdg-web:8000': 1},
                'timeout': {'connect': 5, 'send': 30, 'read': 30},
            },
        },
    ]
