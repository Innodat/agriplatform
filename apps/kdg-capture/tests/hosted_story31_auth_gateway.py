"""Loopback fixture transport for the pinned GoTrue and its email template."""

from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import signal
from urllib.parse import urlsplit


class Gateway(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, body=b'', content_type='application/json'):
        self.send_response(status)
        origin = self.headers.get('Origin')
        if origin and urlsplit(origin).hostname == '127.0.0.1':
            self.send_header('Access-Control-Allow-Origin', origin)
            self.send_header('Access-Control-Allow-Headers', 'authorization,apikey,content-type,x-client-info,x-supabase-api-version')
            self.send_header('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
            self.send_header('Vary', 'Origin')
        self.send_header('Cache-Control', 'private, no-store')
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def forward(self):
        path = urlsplit(self.path).path
        if path == '/sign-in.html' and self.command == 'GET':
            self.reply(200, Path('/proof/sign-in.html').read_bytes(), 'text/html')
            return
        if path not in {'/auth/v1/user', '/auth/v1/otp', '/auth/v1/verify', '/auth/v1/token', '/auth/v1/logout'}:
            self.reply(404)
            return
        if self.command == 'OPTIONS':
            self.reply(204)
            return
        size = self.headers.get('Content-Length', '0')
        if not size.isdecimal() or int(size) > 65536:
            self.reply(413)
            return
        headers = {key: value for key, value in self.headers.items()
                   if key.lower() in {'apikey', 'authorization', 'content-type', 'x-client-info', 'x-supabase-api-version'}}
        client = HTTPConnection('127.0.0.1', 9999, timeout=5)
        try:
            client.request(self.command, self.path.removeprefix('/auth/v1'), self.rfile.read(int(size)), headers)
            response = client.getresponse()
            body = response.read(65537)
            if len(body) > 65536:
                self.reply(502)
                return
            self.reply(response.status, body, response.getheader('Content-Type', 'application/json'))
        finally:
            client.close()

    do_GET = do_POST = do_OPTIONS = forward


if __name__ == '__main__':
    def terminate(signum, frame):
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, terminate)
    with ThreadingHTTPServer(('0.0.0.0', 8080), Gateway) as server:
        server.serve_forever()
