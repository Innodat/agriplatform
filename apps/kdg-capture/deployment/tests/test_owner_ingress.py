"""Acceptance checks for the KDG-only boundary on the hosted Access image."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from owner_ingress import restrict_owner_routes


class PrivateOwnerIngress(unittest.IsolatedAsyncioTestCase):
    async def request(self, scope):
        owner_calls = []
        sent = []

        async def receive():
            return {'type': 'http.request', 'body': b'', 'more_body': False}

        async def send(message):
            sent.append(message)

        async def owner(incoming, inbound, outbound):
            self.assertIs(incoming, scope)
            self.assertIs(inbound, receive)
            self.assertIs(outbound, send)
            owner_calls.append(incoming)

        await restrict_owner_routes(owner)(scope, receive, send)
        return owner_calls, sent

    async def test_exact_routes_and_lifespan_reach_the_owner(self):
        for method, path in (
            ('GET', '/health'),
            ('POST', '/v2/check'),
            ('POST', '/v2/identity/actor-displays'),
        ):
            with self.subTest(method=method, path=path):
                scope = {'type': 'http', 'method': method, 'path': path}
                self.assertEqual(await self.request(scope), ([scope], []))
        scope = {'type': 'lifespan'}
        self.assertEqual(await self.request(scope), ([scope], []))

    async def test_other_operations_are_closed_before_owner_dispatch(self):
        for method, path in (
            ('GET', '/openapi.json'),
            ('POST', '/v1/check'),
            ('GET', '/v2/identity/actor-displays'),
            ('GET', '/v2/check'),
            ('OPTIONS', '/v2/check'),
            ('POST', '/v2/check/'),
            ('POST', '/v2/identity/actor-displays/'),
            ('POST', '/v2/identity/current-session'),
            ('HEAD', '/health'),
            ('POST', '/health'),
        ):
            with self.subTest(method=method, path=path):
                calls, responses = await self.request({'type': 'http', 'method': method, 'path': path})
                self.assertEqual(calls, [])
                self.assertEqual(responses[0]['status'], 404)
                self.assertIn((b'cache-control', b'no-store'), responses[0]['headers'])

    async def test_websocket_does_not_reach_the_owner(self):
        self.assertEqual(
            await self.request({'type': 'websocket', 'path': '/v2/check'}),
            ([], [{'type': 'websocket.close', 'code': 1008}]),
        )

    async def test_encoded_alias_is_refused_before_owner_dispatch(self):
        calls, responses = await self.request({
            'type': 'http', 'method': 'POST', 'path': '/v2/check', 'raw_path': b'/v2/%63heck',
        })
        self.assertEqual(calls, [])
        self.assertEqual(responses[0]['status'], 404)


if __name__ == '__main__':
    unittest.main()
