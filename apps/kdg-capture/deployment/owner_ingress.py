"""Limit the private KDG carrier to the owner operations KDG consumes."""

_ROUTES = frozenset({
    ('GET', '/health'),
    ('POST', '/v2/check'),
    ('POST', '/v2/identity/actor-displays'),
})


def restrict_owner_routes(owner):
    async def app(scope, receive, send):
        kind = scope['type']
        if kind == 'lifespan':
            await owner(scope, receive, send)
            return
        if kind == 'websocket':
            await send({'type': 'websocket.close', 'code': 1008})
            return
        method, path = scope['method'], scope['path']
        if (method, path) in _ROUTES and scope.get('raw_path', path.encode()) == path.encode():
            await owner(scope, receive, send)
            return
        await send({'type': 'http.response.start', 'status': 404,
                    'headers': [(b'cache-control', b'no-store'), (b'content-length', b'0')]})
        await send({'type': 'http.response.body', 'body': b''})

    return app


def create_app():
    from main import app as access_owner

    return restrict_owner_routes(access_owner)
