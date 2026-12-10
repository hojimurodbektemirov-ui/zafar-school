import { test } from 'node:test';
import assert from 'node:assert/strict';
import { handle } from '../worker/src/index.js';

const ORIGIN = 'https://zafar-school.uz';
const env = { TELEGRAM_BOT_TOKEN: '123:abc', TELEGRAM_CHAT_ID: '-100555' };
const good = { parent: 'Aziza <b>Karimova</b>', phone: '90 123 45 67', child: 'Ali', grade: '3-sinf', message: '', lang: 'ru' };

function req(body, { origin = ORIGIN, method = 'POST', path = '/ariza' } = {}) {
  const headers = { 'content-type': 'application/json' };
  if (origin) headers.origin = origin;
  return new Request('https://zis-ariza.example.workers.dev' + path, {
    method, headers, body: method === 'POST' ? (typeof body === 'string' ? body : JSON.stringify(body)) : undefined,
  });
}
function tgMock(ok = true) {
  const calls = [];
  const f = async (url, opts) => {
    calls.push({ url: String(url), body: JSON.parse(opts.body) });
    return new Response(JSON.stringify(ok ? { ok: true } : { ok: false, description: 'chat not found' }));
  };
  f.calls = calls;
  return f;
}

test('valid application is sent to the Telegram group', async () => {
  const f = tgMock();
  const res = await handle(req(good), env, f);
  assert.equal(res.status, 201);
  assert.equal(res.headers.get('access-control-allow-origin'), ORIGIN);
  const data = await res.json();
  assert.match(data.id, /^\d{4}-[0-9A-F]{4}$/);
  assert.equal(f.calls.length, 1);
  assert.equal(f.calls[0].url, 'https://api.telegram.org/bot123:abc/sendMessage');
  const { chat_id, text, parse_mode } = f.calls[0].body;
  assert.equal(chat_id, '-100555');
  assert.equal(parse_mode, 'HTML');
  assert.ok(text.includes(`#${data.id}`));
  assert.ok(text.includes('+998 90 123 45 67'));
  assert.ok(text.includes('Aziza &lt;b&gt;Karimova&lt;/b&gt;'), 'user text is escaped');
  assert.ok(text.includes('(Toshkent)'));
  assert.ok(text.includes('Русский'));
});

test('foreign origin is refused and nothing is sent', async () => {
  const f = tgMock();
  const res = await handle(req(good, { origin: 'https://evil.example' }), env, f);
  assert.equal(res.status, 403);
  assert.equal(res.headers.get('access-control-allow-origin'), null);
  assert.equal(f.calls.length, 0);
});

test('CORS preflight from the school site', async () => {
  const res = await handle(req(null, { method: 'OPTIONS' }), env, tgMock());
  assert.equal(res.status, 204);
  assert.equal(res.headers.get('access-control-allow-origin'), ORIGIN);
  assert.match(res.headers.get('access-control-allow-headers'), /content-type/);
});

test('invalid fields come back per field', async () => {
  const f = tgMock();
  const res = await handle(req({ ...good, phone: '123', grade: '12-sinf' }), env, f);
  assert.equal(res.status, 400);
  const data = await res.json();
  assert.ok(data.fields.phone && data.fields.grade);
  assert.equal(f.calls.length, 0);
});

test('honeypot pretends success and sends nothing', async () => {
  const f = tgMock();
  const res = await handle(req({ ...good, website: 'http://spam' }), env, f);
  assert.equal(res.status, 201);
  assert.equal(f.calls.length, 0);
});

test('Telegram failure returns 502 so the page falls back', async () => {
  const res = await handle(req(good), env, tgMock(false));
  assert.equal(res.status, 502);
});

test('not configured returns 502', async () => {
  const res = await handle(req(good), {}, tgMock());
  assert.equal(res.status, 502);
});

test('rate limiter blocks with 429', async () => {
  const f = tgMock();
  const res = await handle(req(good), { ...env, RATE_LIMITER: { limit: async () => ({ success: false }) } }, f);
  assert.equal(res.status, 429);
  assert.equal(f.calls.length, 0);
});

test('bad JSON and oversized bodies', async () => {
  assert.equal((await handle(req('{oops'), env, tgMock())).status, 400);
  assert.equal((await handle(req('x'.repeat(10_001)), env, tgMock())).status, 413);
});

test('health and unknown paths', async () => {
  const h = await handle(req(null, { method: 'GET', path: '/health' }), env, tgMock());
  assert.deepEqual(await h.json(), { ok: true, telegram: true });
  assert.equal((await handle(req(good, { path: '/other' }), env, tgMock())).status, 404);
});

test('ALLOWED_ORIGINS override', async () => {
  const res = await handle(req(good, { origin: 'http://localhost:8000' }), { ...env, ALLOWED_ORIGINS: 'http://localhost:8000' }, tgMock());
  assert.equal(res.status, 201);
});
