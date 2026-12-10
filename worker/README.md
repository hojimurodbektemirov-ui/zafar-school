# Qabul arizalari endpointi (Cloudflare Worker)

Sayt GitHub Pages'da turadi va o'zining serveri yo'q. Bu kichik Worker qabul formasidan kelgan arizani
tekshiradi va **bot orqali qabul bo'limining Telegram guruhiga darhol yuboradi**. Ota-onaga hech narsa
nusxalash yoki Telegram ochish kerak bo'lmaydi.

- Bepul: Cloudflare Workers bepul tarifi kuniga 100 000 so'rovgacha.
- Bot tokeni faqat Cloudflare'da (maxfiy qiymat) saqlanadi, sayt kodida yo'q.
- Faqat `zafar-school.uz` sahifalaridan kelgan so'rov qabul qilinadi; bitta IP'dan daqiqasiga 3 ta ariza;
  botlar uchun yashirin maydon (honeypot).
- Telegram xabari yuborilmasa, sayt avtomatik eski usulga o'tadi (matn nusxalanadi, @ZISaloqa ochiladi),
  ya'ni ariza yo'qolmaydi.
- Tekshiruv qoidalari va xabar formati to'liq backend bilan bir xil (`src/validate.js`, `src/telegram.js`).

## Joylash (bir marta, ~10 daqiqa)

Kerak: Cloudflare hisobi (bepul) va kompyuterda Node.js.

1. **Bot**: README'dagi "Telegram botni ulash" bo'limi bo'yicha bot yarating, uni qabul bo'limi guruhiga qo'shing
   va guruh `chat_id` raqamini oling (`-100...`).
2. **Worker'ni joylash**:
   ```bash
   cd worker
   npx wrangler login
   npx wrangler secret put TELEGRAM_BOT_TOKEN     # tokenni kiriting
   npx wrangler secret put TELEGRAM_CHAT_ID       # -100... raqamini kiriting
   npx wrangler deploy
   ```
   Oxirida manzil chiqadi, masalan `https://zis-ariza.<sizning-nomingiz>.workers.dev`.
3. **Tekshirish**: brauzerda `https://zis-ariza.<...>.workers.dev/health` ni oching.
   `{"ok":true,"telegram":true}` chiqishi kerak.
4. **Saytga ulash**: `sozlamalar.json` dagi manzilni to'ldiring va `main` ga yuboring:
   ```json
   "ariza": { "url": "https://zis-ariza.<...>.workers.dev/ariza" }
   ```
   GitHub Actions saytni qayta yig'adi: sahifaga endpoint manzili va xavfsizlik siyosatiga (CSP) ruxsat qo'shiladi.
5. Saytdagi formadan sinov arizasi yuboring: guruhga `🆕 Yangi ariza #1210-AB12` ko'rinishidagi xabar keladi.
   Shu raqam ota-onaga ham ko'rsatiladi.

O'chirish: `sozlamalar.json` da `url` ni bo'sh qoldiring, forma yana eski usulda ishlaydi.

## Sinov

```bash
npm test                     # worker testlari: test/worker.test.js
```
