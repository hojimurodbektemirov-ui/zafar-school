/* ZIS ariza endpointi (Cloudflare Worker).
   Saytdagi qabul formasi (GitHub Pages) shu manzilga POST qiladi, Worker ma'lumotni tekshiradi
   va qabul bo'limining Telegram guruhiga bot orqali yuboradi. Bot tokeni faqat shu yerda
   (Cloudflare secret) saqlanadi, brauzerga hech qachon chiqmaydi.
   Tekshirish va xabar formati backend bilan bir xil: ../../src/validate.js, ../../src/telegram.js */
import { validateApplication } from '../../src/validate.js';
import { createTelegram, escapeHtml } from '../../src/telegram.js';

const DEFAULT_ORIGINS = ['https://zafar-school.uz', 'https://www.zafar-school.uz'];
const LANGS = { uz: "O'zbekcha", ru: 'Русский', en: 'English' };

function allowedOrigins(env) {
  const extra = String(env.ALLOWED_ORIGINS || '').split(',').map((s) => s.trim()).filter(Boolean);
  return extra.length ? extra : DEFAULT_ORIGINS;
}

function json(body, status, origin) {
  const headers = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', vary: 'Origin' };
  if (origin) headers['access-control-allow-origin'] = origin;
  return new Response(JSON.stringify(body), { status, headers });
}

/** Short reference the parent can quote on the phone, e.g. 1210-4F7A. */
function reference(now = new Date()) {
  const mmdd = String(now.getUTCMonth() + 1).padStart(2, '0') + String(now.getUTCDate()).padStart(2, '0');
  const rnd = crypto.getRandomValues(new Uint16Array(1))[0].toString(16).toUpperCase().padStart(4, '0');
  return `${mmdd}-${rnd}`;
}

export function buildMessage(v, { ref, lang, now = new Date() }) {
  // Tashkent time (UTC+5, no DST) so staff read it as local time.
  const local = new Date(now.getTime() + 5 * 3600e3).toISOString().slice(0, 16).replace('T', ' ');
  const base = createTelegram({}).applicationMessage({ ...v, id: ref, created_at: local });
  return base.replace(' (UTC)', ' (Toshkent)') + (LANGS[lang] ? `\n🌐 Sayt tili: ${escapeHtml(LANGS[lang])}` : '');
}

export async function handle(request, env, fetchImpl = globalThis.fetch) {
  const origin = request.headers.get('origin') || '';
  const okOrigin = allowedOrigins(env).includes(origin) ? origin : '';
  const url = new URL(request.url);

  if (request.method === 'OPTIONS') {
    if (!okOrigin) return new Response(null, { status: 403 });
    return new Response(null, {
      status: 204,
      headers: {
        'access-control-allow-origin': okOrigin,
        'access-control-allow-methods': 'POST, OPTIONS',
        'access-control-allow-headers': 'content-type',
        'access-control-max-age': '86400',
        vary: 'Origin',
      },
    });
  }
  if (url.pathname === '/health' && request.method === 'GET') {
    return json({ ok: true, telegram: Boolean(env.TELEGRAM_BOT_TOKEN && env.TELEGRAM_CHAT_ID) }, 200, okOrigin);
  }
  if (request.method !== 'POST' || !['/', '/ariza', '/api/applications'].includes(url.pathname)) {
    return json({ error: 'not_found' }, 404, okOrigin);
  }
  // Only the school's own pages may submit (stops other sites and casual scripts).
  if (!okOrigin) return json({ error: 'forbidden_origin' }, 403, '');

  if (env.RATE_LIMITER) {
    const ip = request.headers.get('cf-connecting-ip') || 'unknown';
    const { success } = await env.RATE_LIMITER.limit({ key: ip });
    if (!success) {
      return json({ error: "Juda ko'p urinish. Birozdan so'ng qayta urinib ko'ring yoki 78 113 77 73 ga qo'ng'iroq qiling." }, 429, okOrigin);
    }
  }

  const raw = await request.text();
  if (raw.length > 10_000) return json({ error: 'too_large' }, 413, okOrigin);
  let body;
  try { body = JSON.parse(raw); } catch { return json({ error: 'bad_json' }, 400, okOrigin); }
  if (!body || typeof body !== 'object') return json({ error: 'bad_json' }, 400, okOrigin);

  // Honeypot: bots fill the hidden "website" field; pretend success, send nothing.
  if (body.website) return json({ ok: true }, 201, okOrigin);

  const { value, errors } = validateApplication(body);
  if (errors) return json({ error: "Ma'lumotlarni tekshiring.", fields: errors }, 400, okOrigin);

  const tg = createTelegram({
    telegramBotToken: env.TELEGRAM_BOT_TOKEN,
    telegramChatId: env.TELEGRAM_CHAT_ID,
    telegramApiBase: env.TELEGRAM_API_BASE || 'https://api.telegram.org',
  }, fetchImpl);
  const ref = reference();
  const sent = await tg.send(buildMessage(value, { ref, lang: String(body.lang || '') }));
  // There is no database here: the Telegram message is the delivery. If it fails, tell the page,
  // so it falls back to the copy-and-open-Telegram flow and the application is not lost.
  if (!sent.ok) {
    console.log(`telegram failed: ${sent.reason}`);
    return json({ error: 'delivery_failed' }, 502, okOrigin);
  }
  return json({ ok: true, id: ref }, 201, okOrigin);
}

export default { fetch: (request, env) => handle(request, env) };
