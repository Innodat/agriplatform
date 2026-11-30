import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gateway_routes import routes


class GatewayRoutes(unittest.TestCase):
    def test_same_origin_routes_are_scoped_to_https_and_their_upstreams(self):
        api, web = routes()
        self.assertEqual({route['host'] for route in (api, web)}, {'kdg.machon.io'})
        self.assertEqual({tuple(route['vars'][0]) for route in (api, web)}, {('scheme', '==', 'https')})
        self.assertEqual(api['uris'], ['/api/v1/*'])
        self.assertEqual(api['methods'], ['GET', 'POST', 'PUT'])
        self.assertEqual(api['upstream']['nodes'], {'kdg-api:8000': 1})
        self.assertEqual(web['uris'], ['/', '/admin', '/sw.js', '/manifest.webmanifest', '/icon.svg', '/assets/*'])
        self.assertEqual(web['methods'], ['GET', 'HEAD'])
        self.assertEqual(web['upstream']['nodes'], {'kdg-web:8000': 1})


if __name__ == '__main__':
    unittest.main()
