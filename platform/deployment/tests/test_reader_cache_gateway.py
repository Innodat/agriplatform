"""PtS conditional JSON reads survive the real gateway CORS boundary."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import render_gateway as gateway

def test_reader_validators_are_allowed_and_exposed_only_on_pts_json_route():
    routes=gateway.routes(file_origins={'pts':{'origin':'https://files.scribeswell.com','frontend_origin':'https://scribeswell.com','cert':'/fixture/cert','key':'/fixture/key'}})
    for route in routes:
        cors=route['plugins']['cors']
        if route['id']=='pts':
            assert 'if-none-match' in cors['allow_headers'].lower().split(',')
            assert 'etag' in cors.get('expose_headers','').lower().split(',')
        else:
            expected='Authorization,Content-Type,Range,If-Range' if route['id'].startswith('pts-file-') else 'Authorization,Content-Type,X-Org-ID'
            assert cors['allow_headers']==expected
            assert 'expose_headers' not in cors
        assert cors['allow_origins']=='https://scribeswell.com'
        assert cors['allow_credential'] is True
