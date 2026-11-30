import { request } from 'node:http';

const MAX_BODY = 65536;
const AUTH_PATHS = new Map([
  ['/auth/v1/otp', 'POST'],
  ['/auth/v1/verify', 'POST'],
  ['/auth/v1/user', 'GET'],
  ['/auth/v1/token?grant_type=refresh_token', 'POST'],
  ['/auth/v1/logout?scope=local', 'POST'],
]);

export function privateDeviceOrigin(value) {
  const url = new URL(value);
  const parts = url.hostname.split('.');
  if (url.origin !== value || url.protocol !== 'https:' || url.port !== '8443'
      || parts.length !== 4 || !parts.every(part => /^\d{1,3}$/.test(part) && Number(part) <= 255)) {
    throw Error('invalid_kdg_device_origin');
  }
  const [first, second] = parts.map(Number);
  if (first !== 10 && !(first === 172 && second >= 16 && second <= 31) && !(first === 192 && second === 168)) {
    throw Error('invalid_kdg_device_origin');
  }
  return url;
}

function codeRequest(path, body) {
  const signin = path === '/auth/v1/otp';
  const verify = path === '/auth/v1/verify';
  if (!signin && !verify) return body;
  const value = JSON.parse(body);
  if (typeof value?.email !== 'string' || !/^[a-z0-9-]{1,100}@example\.invalid$/.test(value.email)) return null;
  if (signin) {
    return value.create_user === false ? Buffer.from(JSON.stringify({ email: value.email, create_user: false })) : null;
  }
  if (value.type !== 'email' || typeof value.token !== 'string' || !/^\d{6}$/.test(value.token)) return null;
  return Buffer.from(JSON.stringify({ email: value.email, type: 'email', token: value.token }));
}

export function createDeviceAuthRelay({ upstream, publicKey }) {
  const target = new URL(upstream);
  if (target.origin !== upstream || target.protocol !== 'http:' || target.hostname !== '127.0.0.1' || !target.port) {
    throw Error('invalid_kdg_device_auth_upstream');
  }
  return (req, res) => {
    const path = req.url;
    if (path !== '/auth' && !path?.startsWith('/auth/')) return false;
    const expected = AUTH_PATHS.get(path);
    let backend;
    let settled = false;
    const finish = (status, body = Buffer.from('{}')) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      if (!req.complete) res.shouldKeepAlive = false;
      res.writeHead(status, {
        'Content-Type': 'application/json',
        'Cache-Control': 'private, no-store',
        'X-Content-Type-Options': 'nosniff',
      });
      res.end(body);
      backend?.destroy();
    };
    const timer = setTimeout(() => finish(503), 8000);
    res.once('close', () => {
      settled = true;
      clearTimeout(timer);
      backend?.destroy();
    });
    if (!expected || req.method !== expected) {
      finish(expected ? 405 : 404);
      return true;
    }
    const authorization = req.headers.authorization;
    const duplicatedAuthorization = req.headersDistinct.authorization?.length > 1;
    if (req.headers.apikey !== publicKey || duplicatedAuthorization || req.headersDistinct.apikey?.length !== 1
        || (authorization && !/^Bearer [\x21-\x7e]{1,8192}$/i.test(authorization))) {
      finish(401);
      return true;
    }
    if (req.headers['content-encoding'] || (expected === 'GET'
        && (req.headers['transfer-encoding'] || Number(req.headers['content-length'])))) {
      finish(422);
      return true;
    }
    const forward = body => {
      if (settled) return;
      const headers = { apikey: publicKey, Accept: 'application/json' };
      if (authorization) headers.Authorization = authorization;
      if (body.length) {
        headers['Content-Type'] = 'application/json';
        headers['Content-Length'] = body.length;
      }
      backend = request(new URL(path, target), { method: expected, headers }, reply => {
        if (![200, 204, 400, 401, 403, 422, 429, 500, 503].includes(reply.statusCode)) {
          reply.destroy();
          finish(503);
          return;
        }
        const chunks = [];
        let size = 0;
        reply.on('data', chunk => {
          size += chunk.length;
          if (size > MAX_BODY) finish(503);
          else chunks.push(chunk);
        });
        reply.on('end', () => finish(reply.statusCode, Buffer.concat(chunks)));
        reply.on('error', () => finish(503));
        reply.on('aborted', () => finish(503));
      });
      backend.on('error', () => finish(503));
      backend.end(body);
    };
    if (expected === 'GET') {
      forward(Buffer.alloc(0));
      return true;
    }
    const chunks = [];
    let size = 0;
    req.on('error', () => finish(422));
    req.on('data', chunk => {
      if (settled) return;
      size += chunk.length;
      if (size > MAX_BODY) finish(422);
      else chunks.push(chunk);
    });
    req.on('end', () => {
      if (settled) return;
      try {
        const body = codeRequest(path, Buffer.concat(chunks));
        if (body === null) {
          finish(422);
          return;
        }
        forward(body);
      } catch {
        finish(422);
      }
    });
    return true;
  };
}
