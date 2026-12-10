/* ZIS boshqaruv paneli: yangiliklar.json va ustozlar.json fayllarini GitHub API orqali tahrirlaydi.
   Saqlangan har bir o'zgarish repozitoriyga commit bo'ladi, GitHub Actions saytni qayta yig'adi.
   Barcha foydalanuvchi matni textContent orqali chiqadi (XSS yo'q). */
(function () {
  'use strict';
  if (window.top !== window.self) { document.documentElement.style.display = 'none'; return; }
  // The token must never travel over plain http (an intermediary could inject a script and read it).
  if (location.protocol === 'http:' && !/^(localhost|127\.0\.0\.1)$/.test(location.hostname)) { location.replace('https://' + location.host + location.pathname); return; }

  const OWNER = 'hojimurodbektemirov-ui', REPO = 'zafar-school', BRANCH = 'main';
  const API = `https://api.github.com/repos/${OWNER}/${REPO}`;
  const FILES = { news: 'yangiliklar.json', teachers: 'ustozlar.json', gallery: 'galereya.json', videos: 'videolar.json', settings: 'sozlamalar.json' };
  const FILE_LABEL = { 'yangiliklar.json': 'Yangiliklar', 'ustozlar.json': 'Ustozlar', 'galereya.json': 'Galereya', 'videolar.json': 'Videolar', 'sozlamalar.json': "E'lon" };
  const GCATS = { Darslar: 'Darslar', Yutuqlar: 'Yutuqlar', Hayot: 'Maktab hayoti' };
  const CATS = { boshl: "Boshlang'ich sinf", til: 'Tillar', math: 'Matematika va SAT', it: 'IT', sanat: "San'at" };
  const $ = (s) => document.querySelector(s);
  const KEY = 'zis_panel_token';
  let token = '';
  let repoOk = false; // set once the token is known to reach the repository
  const data = { news: [], teachers: [], gallery: [], videos: [], settings: {} };
  const fresh = {}; // path -> dataURL for pictures uploaded in this session (not deployed yet)

  /* ---------- helpers ---------- */
  const el = (tag, attrs = {}, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === 'text') n.textContent = v; else if (k.startsWith('on')) n.addEventListener(k.slice(2), v); else n.setAttribute(k, v);
    }
    for (const c of kids) if (c != null) n.append(c);
    return n;
  };
  const b64enc = (s) => { let bin = ''; new TextEncoder().encode(s).forEach((b) => { bin += String.fromCharCode(b); }); return btoa(bin); };
  const b64dec = (b) => new TextDecoder().decode(Uint8Array.from(atob(b.replace(/\s/g, '')), (c) => c.charCodeAt(0)));
  const slug = (s) => (String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[ʻʼ'‘’`]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 30) || 'rasm') + '-' + Date.now().toString(36);
  const today = () => new Date().toISOString().slice(0, 10);
  let toastT;
  function toast(msg, bad) {
    const t = $('#toast'); t.textContent = msg; t.classList.toggle('bad', !!bad); t.hidden = false;
    clearTimeout(toastT); toastT = setTimeout(() => { t.hidden = true; }, bad ? 7000 : 4500);
  }

  async function gh(path, opts = {}) {
    const res = await fetch(path.startsWith('http') ? path : API + path, {
      ...opts,
      headers: { authorization: `Bearer ${token}`, accept: 'application/vnd.github+json', 'x-github-api-version': '2022-11-28', ...(opts.body ? { 'content-type': 'application/json' } : {}) },
    });
    if (res.status === 401) { logout(); throw new Error("Kalit yaroqsiz yoki muddati tugagan. Qaytadan kiring."); }
    const body = res.status === 204 ? null : await res.json().catch(() => null);
    if (!res.ok) { const e = new Error(body?.message || `GitHub xatosi (${res.status})`); e.status = res.status; throw e; }
    return body;
  }
  async function readJson(file) {
    try {
      const r = await gh(`/contents/${file}?ref=${BRANCH}&t=${Date.now()}`);
      return { list: JSON.parse(b64dec(r.content)), sha: r.sha };
    } catch (e) {
      // A missing file starts empty; the first save creates it.
      if (e.status === 404 && repoOk) return { list: file === FILES.settings ? {} : [], sha: null };
      throw e;
    }
  }
  async function putFile(path, contentB64, message, sha) {
    return gh(`/contents/${path}`, { method: 'PUT', body: JSON.stringify({ message, content: contentB64, branch: BRANCH, ...(sha ? { sha } : {}) }) });
  }
  async function readJsonAt(file, ref) {
    try { const r = await gh(`/contents/${file}?ref=${ref}`); return JSON.parse(b64dec(r.content)); }
    catch (e) { if (e.status === 404) return file === FILES.settings ? {} : []; throw e; }
  }
  const blob = (b64) => gh('/git/blobs', { method: 'POST', body: JSON.stringify({ content: b64, encoding: 'base64' }) });
  /** One commit with the changed JSON and any new pictures: the site rebuilds once and never sees half a change.
      Reads the newest version, applies fn, and retries if someone saved in between. */
  async function mutate(kind, fn, message, pictures = [], progress = () => {}) {
    const extra = [];
    for (const [i, f] of pictures.entries()) {
      progress(`Rasm ${i + 1}/${pictures.length} yuklanmoqda…`);
      extra.push({ path: f.path, mode: '100644', type: 'blob', sha: (await blob(f.b64)).sha });
    }
    progress('Saqlanmoqda…');
    for (let attempt = 0; attempt < 3; attempt++) {
      const head = (await gh(`/git/ref/heads/${BRANCH}`)).object.sha;
      const base = (await gh(`/git/commits/${head}`)).tree.sha;
      const list = await readJsonAt(FILES[kind], head);
      try { fn(list); } catch (e) { if (e instanceof Gone) { data[kind] = list; render(kind); } throw e; }
      if (Array.isArray(list)) list.forEach((x) => { if (x && typeof x === 'object' && !x.id) x.id = uid(); }); // permanent ids
      const jb = await blob(b64enc(JSON.stringify(list, null, 2) + '\n'));
      const tree = await gh('/git/trees', { method: 'POST', body: JSON.stringify({ base_tree: base, tree: [...extra, { path: FILES[kind], mode: '100644', type: 'blob', sha: jb.sha }] }) });
      const commit = await gh('/git/commits', { method: 'POST', body: JSON.stringify({ message, tree: tree.sha, parents: [head] }) });
      try {
        await gh(`/git/refs/heads/${BRANCH}`, { method: 'PATCH', body: JSON.stringify({ sha: commit.sha, force: false }) });
        data[kind] = list; render(kind); watchDeploy(); return;
      } catch (e) { if (e.status !== 422 || attempt === 2) throw e; } // 422 = someone saved meanwhile: rebase and retry
    }
  }
  const sameItem = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
  /** Find the item being edited: by its permanent id, then exact copy, then by its main fields. -1 if it is gone. */
  function findIndex(list, orig) {
    if (!orig) return -1;
    let i = orig.id ? list.findIndex((x) => x.id === orig.id) : -1;
    if (i < 0) i = list.findIndex((x) => sameItem(x, orig));
    if (i < 0 && !orig.id) {
      const key = (x) => [x.sarlavha, x.sana, x.ism, x.rasm].join('|');
      const hits = list.map((x, j) => (key(x) === key(orig) ? j : -1)).filter((j) => j >= 0);
      if (hits.length) i = hits[0];
    }
    return i;
  }
  class Gone extends Error {}
  const mustFind = (list, orig) => { const i = findIndex(list, orig); if (i < 0) throw new Gone("Bu yozuv boshqa oynada o'zgartirilgan yoki allaqachon o'chirilgan. Ro'yxat yangilandi — qaytadan urinib ko'ring."); return i; };

  /* ---------- pictures: resize in the browser before upload ---------- */
  // WebP is ~30-40% lighter than JPEG; browsers that cannot encode it (older Safari) fall back to JPEG
  function encodeCanvas(c, q) {
    let dataUrl = c.toDataURL('image/webp', q), ext = 'webp';
    if (!dataUrl.startsWith('data:image/webp')) { dataUrl = c.toDataURL('image/jpeg', q); ext = 'jpg'; }
    return { dataUrl, b64: dataUrl.split(',')[1], ext };
  }
  function processImage(file, mode) {
    return new Promise((resolve, reject) => {
      if (!file.type.startsWith('image/')) return reject(new Error('Faqat rasm fayl tanlang.'));
      const url = URL.createObjectURL(file); const img = new Image();
      img.onload = () => {
        let sx = 0, sy = 0, sw = img.naturalWidth, sh = img.naturalHeight, W, H;
        if (mode === 'portrait') { // 4:5, keep the upper part (faces)
          const r = 4 / 5;
          if (sw / sh > r) { const w = sh * r; sx = (sw - w) / 2; sw = w; } else { const h = sw / r; sy = (sh - h) * 0.15; sh = h; }
          W = Math.min(720, Math.round(sw)); H = Math.round(W / r);
        } else { const k = Math.min(1, 1400 / Math.max(sw, sh)); W = Math.round(sw * k); H = Math.round(sh * k); }
        const c = document.createElement('canvas'); c.width = W; c.height = H;
        const ctx = c.getContext('2d'); ctx.imageSmoothingQuality = 'high'; ctx.drawImage(img, sx, sy, sw, sh, 0, 0, W, H);
        URL.revokeObjectURL(url);
        resolve(encodeCanvas(c, 0.82));
      };
      img.onerror = () => { URL.revokeObjectURL(url); reject(new Error("Rasmni ochib bo'lmadi. Boshqa rasm tanlang (JPG yoki PNG).")); };
      img.src = url;
    });
  }
  const pic = (path, alt) => {
    const i = el('img', { alt: alt || '', loading: 'lazy' });
    if (fresh[path]) i.src = fresh[path];
    else i.src = '../assets/' + path;
    return i;
  };

  /* ---------- multi-photo picker (news, gallery) ---------- */
  function makePicker(box, input, errEl, max = 10) {
    let pics = []; // {path, src, b64?}; pics[0] is the main picture
    const wrap = box.closest('.pics-box'), title = wrap.querySelector('.pics-title'), pickTxt = wrap.querySelector('.pick-txt');
    const star = pickTxt.textContent.includes('*') ? ' *' : '';
    function label() { // the wording follows the number of pictures: single photo vs album
      const n = pics.length;
      title.className = 'pics-title' + (n > 1 ? ' album' : '');
      title.textContent = n === 0 ? 'Rasm' + star : n === 1 ? '1 ta rasm — saytda oddiy rasm bo\'lib chiqadi. Yana qo\'shsangiz, albom bo\'ladi.'
        : `📚 Albom: ${n} ta rasm — saytda "📷 Albom · ${n} ta rasm" bo'lib chiqadi, bosilganda varaqlanadi.`;
      pickTxt.textContent = (n ? "+ Albomga rasm qo'shish" : "+ Rasm qo'shish") + (n ? '' : star);
    }
    const draw = () => { label(); box.replaceChildren(...pics.map((p, i) => el('div', { class: 'pic' + (i === 0 ? ' cover' : '') },
      el('img', { src: p.src, alt: '' }),
      el('button', { type: 'button', class: 'star', title: 'Asosiy rasm qilish', 'aria-label': 'Asosiy rasm qilish', 'aria-pressed': String(i === 0), text: '★',
        onclick: () => { pics.unshift(pics.splice(i, 1)[0]); draw(); } }),
      el('button', { type: 'button', class: 'rm', title: 'Olib tashlash', 'aria-label': 'Rasmni olib tashlash', text: '×', onclick: () => { pics.splice(i, 1); draw(); } }),
      i === 0 ? el('span', { class: 'tag', text: pics.length > 1 ? 'ALBOM MUQOVASI' : 'ASOSIY' }) : null))); };
    input.addEventListener('change', async () => {
      const files = [...input.files]; input.value = '';
      if (pics.length + files.length > max) errEl.textContent = `${max} tadan ko'p rasm bo'lmaydi, ortiqchasi olinmadi.`;
      for (const file of files.slice(0, Math.max(0, max - pics.length))) {
        try { const r = await processImage(file, 'wide'); pics.push({ src: r.dataUrl, b64: r.b64, ext: r.ext }); draw(); }
        catch (e) { errEl.textContent = e.message; }
      }
    });
    return {
      set(item) { pics = photosOf(item).map((path) => ({ path, src: fresh[path] || '../assets/' + path })); draw(); },
      get count() { return pics.length; },
      /** Give new pictures file names; returns {main, all, uploads}. */
      finish(prefix, name) {
        const base = slug(name), uploads = [];
        const all = pics.map((p, i) => {
          if (p.path) return p.path;
          p.path = `${prefix}/${base}-${i + 1}.${p.ext || 'jpg'}`; fresh[p.path] = p.src;
          uploads.push({ path: `public/assets/${p.path}`, b64: p.b64 });
          return p.path;
        });
        return { main: all[0] || '', all, uploads };
      },
    };
  }
  const photosOf = (x) => { const list = (x?.rasmlar || []).filter(Boolean); const main = x?.rasm || list[0] || ''; return main ? [main, ...list.filter((p) => p !== main)] : []; };
  const setPhotos = (item, res) => { if (res.main) item.rasm = res.main; if (res.all.length > 1) item.rasmlar = res.all; };

  /* ---------- automatic translation (Uzbek -> Russian, English) ---------- */
  const mtCache = new Map();
  const decodeEntities = (t) => new DOMParser().parseFromString(t, 'text/html').documentElement.textContent;
  function chunks(text, size = 450) { // the free service takes up to ~500 characters per request
    const out = []; let cur = '';
    for (const part of text.match(/[^.!?\n]+[.!?]*\s*|\n/g) || [text]) {
      if ((cur + part).length > size && cur) { out.push(cur); cur = ''; }
      cur += part;
    }
    if (cur) out.push(cur);
    return out;
  }
  async function mt(text, to) {
    text = text.trim(); if (!text) return '';
    const key = to + '|' + text; if (mtCache.has(key)) return mtCache.get(key);
    const parts = [];
    for (const c of chunks(text)) {
      const r = await fetch(`https://api.mymemory.translated.net/get?langpair=uz|${to}&q=${encodeURIComponent(c.trim())}`);
      const j = await r.json().catch(() => null);
      if (!j || j.quotaFinished || Number(j.responseStatus) !== 200) throw new Error(j?.quotaFinished ? "Bugungi bepul tarjima limiti tugadi, ertaga yana ishlaydi. Hozircha qo'lda yozing." : "Tarjima xizmati javob bermadi. Keyinroq qayta urinib ko'ring.");
      parts.push(decodeEntities(j.responseData.translatedText || ''));
    }
    const out = parts.join(' ').replace(/\s+([.,!?])/g, '$1').trim();
    mtCache.set(key, out); return out;
  }
  // Uzbek Latin -> Russian Cyrillic for names (names are transliterated, not translated)
  function toCyr(s) {
    const M = [["o'", 'о'], ["g'", 'г'], ['sh', 'ш'], ['ch', 'ч'], ['yo', 'ё'], ['yu', 'ю'], ['ya', 'я'], ['ye', 'е'], ['ts', 'ц'],
      ['a', 'а'], ['b', 'б'], ['d', 'д'], ['e', 'е'], ['f', 'ф'], ['g', 'г'], ['h', 'х'], ['i', 'и'], ['j', 'дж'], ['k', 'к'], ['l', 'л'], ['m', 'м'],
      ['n', 'н'], ['o', 'о'], ['p', 'п'], ['q', 'к'], ['r', 'р'], ['s', 'с'], ['t', 'т'], ['u', 'у'], ['v', 'в'], ['x', 'х'], ['y', 'й'], ['z', 'з'], ['c', 'к'], ['w', 'в']];
    const t = String(s).replace(/[ʻʼ‘’`]/g, "'"); let out = '';
    for (let i = 0; i < t.length;) {
      const low = t.slice(i).toLowerCase(); const m = M.find(([a]) => low.startsWith(a));
      if (!m) { out += t[i] === "'" ? '' : t[i]; i++; continue; }
      const up = t[i] !== t[i].toLowerCase(); out += up ? m[1][0].toUpperCase() + m[1].slice(1) : m[1]; i += m[0].length;
    }
    return out.replace(/(^|\s)е/g, '$1э').replace(/(^|\s)Е/g, '$1Э');
  }
  /** Wire auto-translation into a form. pairs: [uzField, ruField, enField, kind] kind: 'text' | 'lines' | 'name' */
  function autoTranslate(form, pairs) {
    const det = form.querySelector('details.mt'), status = form.querySelector('.mt-status');
    let sum = det.querySelector('.mt-sum');
    if (!sum) { sum = el('span', { class: 'mt-sum' }); det.querySelector('summary').append(sum); }
    // Status is shown on the (closed) summary line too. The section is never opened automatically:
    // changing the layout while the user clicks "Saqlash" would move the button and swallow the click.
    const say = (t, cls) => {
      status.textContent = t; status.className = 'mt-status muted small' + (cls ? ' ' + cls : '');
      sum.textContent = t ? ' · ' + t.replace(/ — .*$/, '') : ''; sum.className = 'mt-sum' + (cls ? ' ' + cls : '');
    };
    const targets = pairs.flatMap(([, ru, en]) => [ru, en]).filter(Boolean).map((n) => form.elements[n]);
    targets.forEach((t) => t.addEventListener('input', () => { t.dataset.auto = '0'; t.classList.remove('auto'); }));
    let busy = 0;
    // mode: 'change' = the Uzbek text was edited (refresh all but hand-edited translations),
    //       'fill' = before saving (only empty ones), 'force' = the button (all)
    async function run(pair, mode) {
      const [src, ru, en, kind] = pair; const v = form.elements[src].value.trim();
      const want = (t) => mode === 'force' || !t.value.trim() || (mode === 'change' && t.dataset.auto === '1');
      const jobs = [[ru, 'ru'], [en, 'en']].filter(([n]) => n).map(([n, lang]) => [form.elements[n], lang])
        .filter(([t, lang]) => (kind !== 'name' || lang === 'ru') && want(t));
      if (!v || !jobs.length) return;
      busy++; say('🌐 Tarjima qilinmoqda…');
      try {
        for (const [t, lang] of jobs) {
          let out;
          if (kind === 'name') out = toCyr(v);
          else if (kind === 'lines') out = (await Promise.all(v.split('\n').filter((x) => x.trim()).map((x) => mt(x, lang)))).join('\n');
          else out = await mt(v, lang);
          t.value = out; t.dataset.auto = '1'; t.classList.add('auto');
        }
        if (!--busy) say("✓ Tarjima tayyor — ochib tekshirib chiqing (yashil maydonlar).", 'ok');
      } catch (e) { busy--; say(e.message, 'bad'); }
    }
    pairs.forEach((pair) => form.elements[pair[0]].addEventListener('change', () => run(pair, 'change')));
    form.querySelector('[data-mt]').addEventListener('click', () => pairs.forEach((pair) => run(pair, 'force')));
    return {
      // saved translations follow their Uzbek text: they are refreshed when it changes, unless edited by hand now
      reset() { targets.forEach((t) => { t.dataset.auto = '1'; t.classList.remove('auto'); }); say(''); },
      async fillEmpty() { await Promise.all(pairs.map((pair) => run(pair, 'fill'))); },
    };
  }

  /* ---------- deploy status ---------- */
  let deployTimer;
  function watchDeploy() {
    const d = $('#deploy'); d.hidden = false; d.className = 'deploy'; d.textContent = '⏳ Sayt yangilanmoqda…';
    clearInterval(deployTimer); let n = 0;
    deployTimer = setInterval(async () => {
      if (++n > 30) { clearInterval(deployTimer); return; }
      if (n < 2) return; // give GitHub a moment to start the run
      try {
        const r = (await gh('/actions/runs?per_page=1')).workflow_runs?.[0];
        if (!r || r.status !== 'completed') return;
        clearInterval(deployTimer);
        if (r.conclusion === 'success') { d.className = 'deploy ok'; d.textContent = '✓ Saytda chiqdi'; }
        else { d.className = 'deploy bad'; d.textContent = '✗ Sayt yangilanmadi'; toast("Sayt yangilanmadi. Ma'lumotni tekshirib qayta saqlang yoki GitHub → Actions bo'limini oching.", true); }
      } catch { clearInterval(deployTimer); d.hidden = true; } // token without Actions permission
    }, 10000);
  }

  /* ---------- lists ---------- */
  function render(kind) {
    ({ news: renderNews, teachers: renderTeachers, gallery: renderGallery, videos: renderVideos, settings: renderAnnounce })[kind]();
    renderStats();
  }
  /** Generic list actions (teachers, gallery). */
  let listBusy = false;
  async function moveItem(kind, item, dir, label) {
    if (listBusy) return; listBusy = true;
    try {
      await mutate(kind, (list) => {
        const i = mustFind(list, item), j = i + dir;
        if (j < 0 || j >= list.length) return;
        [list[i], list[j]] = [list[j], list[i]];
      }, `Panel: ${label} tartibi`);
      toast('Tartib saqlandi.');
    } catch (e) { toast(e.message, true); } finally { listBusy = false; }
  }
  async function deleteItem(kind, item, name, label) {
    if (listBusy || !confirm(`"${name}" ni o'chirasizmi?`)) return;
    listBusy = true;
    try {
      await mutate(kind, (list) => { list.splice(mustFind(list, item), 1); }, `Panel: ${label} o'chirildi — ${name.slice(0, 60)}`);
      toast("O'chirildi. Saytdan 1–2 daqiqada ketadi.");
    } catch (e) { toast(e.message, true); } finally { listBusy = false; }
  }

  function renderNews() {
    let shown = 0;
    const list = [...data.news].map((n, i) => ({ n, i })).sort((a, b) => (Number(!!b.n.muhim) - Number(!!a.n.muhim)) || b.n.sana.localeCompare(a.n.sana));
    const box = $('#newsList');
    if (!list.length) return box.replaceChildren(el('div', { class: 'empty', text: "Hali yangilik yo'q. \"+ Yangi yangilik\" tugmasini bosing." }));
    box.replaceChildren(...list.map(({ n }) => el('div', { class: 'item' },
      photosOf(n)[0] ? pic(photosOf(n)[0]) : el('div', { class: 'noimg' }),
      el('div', {}, el('h3', {}, n.sarlavha, n.muhim ? el('span', { class: 'pin', text: '📌 Muhim' }) : null, n.yashirin ? el('span', { class: 'badge', text: '🙈 Yashirin' }) : null),
        el('div', { class: 'meta', text: `${n.sana}${!n.yashirin && ++shown > 8 ? ' · saytda chiqmaydi (8 tadan eski)' : ''}` })),
      el('div', { class: 'btns' },
        el('button', { class: 'btn ghost small', text: 'Tahrirlash', onclick: () => openNews(n) }),
        el('button', { class: 'btn danger small', text: "O'chirish", onclick: () => delNews(n) })))));
  }

  function teacherPic(t) {
    if (fresh['teachers/' + t.rasm]) return pic('teachers/' + t.rasm, t.ism);
    const i = el('img', { alt: t.ism, loading: 'lazy', src: '../assets/teachers/p/' + t.rasm });
    i.addEventListener('error', () => { i.src = '../assets/teachers/' + t.rasm; }, { once: true });
    return i;
  }
  function renderTeachers() {
    const box = $('#teacherList'); const L = data.teachers;
    if (!L.length) return box.replaceChildren(el('div', { class: 'empty', text: "Hali ustoz yo'q." }));
    box.replaceChildren(...L.map((t, i) => el('div', { class: 'item t' },
      teacherPic(t),
      el('div', {}, el('h3', { text: t.ism }), el('div', { class: 'meta', text: `${CATS[t.yonalish] || t.yonalish} · ${t.uz?.lavozim || ''}` })),
      el('div', { class: 'btns' },
        el('button', { class: 'btn ghost small', text: '↑', title: 'Yuqoriga', 'aria-label': 'Yuqoriga', disabled: i === 0 ? '' : null, onclick: () => moveTeacher(t, -1) }),
        el('button', { class: 'btn ghost small', text: '↓', title: 'Pastga', 'aria-label': 'Pastga', disabled: i === L.length - 1 ? '' : null, onclick: () => moveTeacher(t, 1) }),
        el('button', { class: 'btn ghost small', text: 'Tahrirlash', onclick: () => openTeacher(t) }),
        el('button', { class: 'btn danger small', text: "O'chirish", onclick: () => delTeacher(t) })))));
  }

  /* ---------- news form ---------- */
  let editingNews = null;
  const nf = $('#newsForm');
  const newsPics = makePicker($('#newsPics'), $('#newsFile'), $('#newsErr'));
  const newsMT = autoTranslate(nf, [['sarlavha', 'ru_sarlavha', 'en_sarlavha'], ['matn', 'ru_matn', 'en_matn']]);
  function openNews(n) {
    editingNews = n || null; nf.reset(); $('#newsErr').textContent = '';
    $('#newsTitle').textContent = n ? 'Yangilikni tahrirlash' : 'Yangi yangilik';
    const f = nf.elements;
    f.sarlavha.value = n?.sarlavha || ''; f.matn.value = n?.matn || ''; f.sana.value = n?.sana || today();
    f.havola.value = n?.havola || ''; f.muhim.checked = !!n?.muhim; f.yashirin.checked = !!n?.yashirin;
    for (const l of ['ru', 'en']) { f[`${l}_sarlavha`].value = n?.[l]?.sarlavha || ''; f[`${l}_matn`].value = n?.[l]?.matn || ''; }
    newsPics.set(n); newsMT.reset(); nf.querySelector('details.mt').open = false;
    $('#newsDlg').showModal();
  }
  nf.addEventListener('submit', async (e) => {
    e.preventDefault();
    if ($('#newsSave').disabled) return; // already saving (double click / Enter)
    const f = nf.elements, err = $('#newsErr'), btn = $('#newsSave');
    const havola = f.havola.value.trim();
    if (havola && !/^https?:\/\//i.test(havola)) { err.textContent = 'Havola https:// bilan boshlansin.'; return; }
    const item = { sana: f.sana.value, sarlavha: f.sarlavha.value.trim(), matn: f.matn.value.trim() };
    if (item.sarlavha.length < 3) { err.textContent = 'Sarlavha kamida 3 ta harf.'; return; }
    btn.disabled = true; err.textContent = '';
    try {
      btn.textContent = 'Tarjima…'; await newsMT.fillEmpty().catch(() => {});
      if (havola) item.havola = havola;
      if (f.muhim.checked) item.muhim = true;
      if (f.yashirin.checked) item.yashirin = true;
      for (const l of ['ru', 'en']) {
        const t = f[`${l}_sarlavha`].value.trim(), m = f[`${l}_matn`].value.trim();
        if (t || m) item[l] = { ...(t ? { sarlavha: t } : {}), ...(m ? { matn: m } : {}) };
      }
      const res = newsPics.finish('news', item.sarlavha); setPhotos(item, res);
      const orig = editingNews; item.id = orig?.id || uid();
      await mutate('news', (list) => {
        if (item.muhim) list.forEach((x) => { delete x.muhim; }); // only one pinned news
        if (orig) list.splice(mustFind(list, orig), 1, item); else list.unshift(item);
      }, `Panel: yangilik ${orig ? 'tahrirlandi' : "qo'shildi"} — ${item.sarlavha.slice(0, 60)}`, res.uploads, (t) => { btn.textContent = t; });
      $('#newsDlg').close(); toast(item.yashirin ? 'Qoralama saqlandi (saytda chiqmaydi).' : 'Saqlandi. Saytda 1–2 daqiqada chiqadi.');
    } catch (ex) { err.textContent = ex.message; }
    finally { btn.disabled = false; btn.textContent = 'Saqlash'; }
  });
  const delNews = (n) => deleteItem('news', n, n.sarlavha, 'yangilik');


  /* ---------- teacher form ---------- */
  let editingT = null, tImg = null;
  const tf = $('#teacherForm');
  const lines = (s) => s.split('\n').map((x) => x.trim()).filter(Boolean).slice(0, 4);
  const teacherMT = autoTranslate(tf, [['ism', 'ru_ism', null, 'name'], ['lavozim', 'ru_lavozim', 'en_lavozim'], ['yutuq_izoh', 'ru_yutuq_izoh', 'en_yutuq_izoh'],
    ['fazilatlar', 'ru_fazilatlar', 'en_fazilatlar', 'lines'], ['batafsil', 'ru_batafsil', 'en_batafsil']]);
  function openTeacher(t) {
    editingT = t || null; tImg = null; tf.reset(); $('#teacherErr').textContent = '';
    $('#teacherTitle').textContent = t ? 'Ustozni tahrirlash' : 'Yangi ustoz';
    const f = tf.elements;
    f.ism.value = t?.ism || ''; f.yonalish.value = t?.yonalish || 'boshl'; f.video.value = t?.video || '';
    for (const k of ['lavozim', 'yutuq', 'yutuq_izoh', 'batafsil']) f[k].value = t?.uz?.[k] || '';
    f.fazilatlar.value = (t?.uz?.fazilatlar || []).join('\n');
    for (const l of ['ru', 'en']) {
      for (const k of ['ism', 'lavozim', 'yutuq', 'yutuq_izoh', 'batafsil']) f[`${l}_${k}`].value = t?.[l]?.[k] || '';
      f[`${l}_fazilatlar`].value = (t?.[l]?.fazilatlar || []).join('\n');
    }
    teacherMT.reset(); tf.querySelector('details.mt').open = false;
    const p = $('#teacherPrev');
    if (t) { const i = teacherPic(t); p.src = i.src; p.onerror = () => { p.onerror = null; p.src = '../assets/teachers/' + t.rasm; }; p.hidden = false; } else p.hidden = true;
    $('#teacherDlg').showModal();
  }
  $('#teacherFile').addEventListener('change', async (e) => {
    const file = e.target.files[0]; if (!file) return;
    try { tImg = await processImage(file, 'portrait'); const p = $('#teacherPrev'); p.onerror = null; p.src = tImg.dataUrl; p.hidden = false; }
    catch (err) { $('#teacherErr').textContent = err.message; }
    e.target.value = '';
  });
  tf.addEventListener('submit', async (e) => {
    e.preventDefault();
    if ($('#teacherSave').disabled) return; // already saving (double click / Enter)
    const f = tf.elements, err = $('#teacherErr'), btn = $('#teacherSave');
    if (!editingT && !tImg) { err.textContent = 'Ustoz rasmini tanlang.'; return; }
    const video = f.video.value.trim();
    if (video && !/^https?:\/\//i.test(video)) { err.textContent = 'Video havolasi https:// bilan boshlansin.'; return; }
    const item = {
      ism: f.ism.value.trim(), rasm: editingT?.rasm || '', yonalish: f.yonalish.value,
      uz: { lavozim: f.lavozim.value.trim(), yutuq: f.yutuq.value.trim(), yutuq_izoh: f.yutuq_izoh.value.trim(), fazilatlar: lines(f.fazilatlar.value), batafsil: f.batafsil.value.trim() },
    };
    if (video) item.video = video;
    if (item.ism.length < 3) { err.textContent = 'Ism-familiyani yozing.'; return; }
    btn.disabled = true; btn.textContent = 'Tarjima…'; await teacherMT.fillEmpty().catch(() => {});
    for (const l of ['ru', 'en']) {
      const x = {};
      for (const k of ['ism', 'lavozim', 'yutuq', 'yutuq_izoh', 'batafsil']) { const v = f[`${l}_${k}`].value.trim(); if (v) x[k] = v; }
      const fz = lines(f[`${l}_fazilatlar`].value); if (fz.length) x.fazilatlar = fz;
      if (Object.keys(x).length) item[l] = x;
    }
    err.textContent = '';
    try {
      const uploads = [];
      if (tImg) {
        const name = `${slug(item.ism)}.${tImg.ext || 'jpg'}`;
        uploads.push({ path: `public/assets/teachers/${name}`, b64: tImg.b64 });
        fresh['teachers/' + name] = tImg.dataUrl; item.rasm = name;
      }
      const orig = editingT; item.id = orig?.id || uid();
      await mutate('teachers', (list) => {
        if (orig) list.splice(mustFind(list, orig), 1, item); else list.push(item);
      }, `Panel: ustoz ${orig ? 'tahrirlandi' : "qo'shildi"} — ${item.ism}`, uploads, (t) => { btn.textContent = t; });
      $('#teacherDlg').close(); toast('Saqlandi. Saytda 1–2 daqiqada chiqadi.');
    } catch (ex) { err.textContent = ex.message; }
    finally { btn.disabled = false; btn.textContent = 'Saqlash'; }
  });
  const moveTeacher = (t, dir) => moveItem('teachers', t, dir, 'ustozlar');
  function delTeacher(t) {
    if (data.teachers.length <= 1) { toast("Oxirgi ustozni o'chirib bo'lmaydi.", true); return; }
    deleteItem('teachers', t, t.ism, 'ustoz');
  }

  /* ---------- gallery ---------- */
  function renderGallery() {
    const box = $('#galleryList'); const L = data.gallery;
    if (!L.length) return box.replaceChildren(el('div', { class: 'empty', text: "Galereya bo'sh. \"+ Rasm qo'shish\" tugmasini bosing." }));
    box.replaceChildren(...L.map((g, i) => el('div', { class: 'gitem' }, pic(photosOf(g)[0] || g.rasm, g.sarlavha),
      el('div', { class: 'gb' }, el('h3', { text: g.sarlavha }), el('div', { class: 'meta muted small', text: `${GCATS[g.turkum] || g.turkum}${photosOf(g).length > 1 ? ` · 📷 ${photosOf(g).length}` : ''}${g.izoh ? ' · ' + g.izoh : ''}` }),
        el('div', { class: 'btns' },
          el('button', { class: 'btn ghost small', text: '←', title: 'Oldinga', 'aria-label': 'Oldinga', disabled: i === 0 ? '' : null, onclick: () => moveItem('gallery', g, -1, 'galereya') }),
          el('button', { class: 'btn ghost small', text: '→', title: 'Orqaga', 'aria-label': 'Orqaga', disabled: i === L.length - 1 ? '' : null, onclick: () => moveItem('gallery', g, 1, 'galereya') }),
          el('button', { class: 'btn ghost small', text: 'Tahrirlash', onclick: () => openGallery(g) }),
          el('button', { class: 'btn danger small', text: "O'chirish", onclick: () => deleteItem('gallery', g, g.sarlavha, 'galereya rasmi') }))))));
  }
  let editingG = null;
  const gf = $('#galleryForm');
  const galleryPics = makePicker($('#galleryPics'), $('#galleryFile'), $('#galleryErr'));
  const galleryMT = autoTranslate(gf, [['sarlavha', 'ru_sarlavha', 'en_sarlavha'], ['izoh', 'ru_izoh', 'en_izoh']]);
  function openGallery(g) {
    editingG = g || null; gf.reset(); $('#galleryErr').textContent = '';
    $('#galleryTitle').textContent = g ? 'Rasmni tahrirlash' : "Galereyaga rasm qo'shish";
    const f = gf.elements;
    f.sarlavha.value = g?.sarlavha || ''; f.izoh.value = g?.izoh || ''; f.turkum.value = g?.turkum || 'Hayot'; f.havola.value = g?.havola || '';
    for (const l of ['ru', 'en']) { f[`${l}_sarlavha`].value = g?.[l]?.sarlavha || ''; f[`${l}_izoh`].value = g?.[l]?.izoh || ''; }
    galleryPics.set(g); galleryMT.reset(); gf.querySelector('details.mt').open = false;
    $('#galleryDlg').showModal();
  }
  gf.addEventListener('submit', async (e) => {
    e.preventDefault();
    if ($('#gallerySave').disabled) return; // already saving (double click / Enter)
    const f = gf.elements, err = $('#galleryErr'), btn = $('#gallerySave');
    if (!galleryPics.count) { err.textContent = 'Kamida bitta rasm tanlang.'; return; }
    const havola = f.havola.value.trim();
    if (havola && !/^https?:\/\//i.test(havola)) { err.textContent = 'Havola https:// bilan boshlansin.'; return; }
    const item = { rasm: '', sarlavha: f.sarlavha.value.trim(), izoh: f.izoh.value.trim(), turkum: f.turkum.value };
    if (item.sarlavha.length < 2) { err.textContent = 'Sarlavha yozing.'; return; }
    btn.disabled = true; err.textContent = '';
    try {
      btn.textContent = 'Tarjima…'; await galleryMT.fillEmpty().catch(() => {});
      if (havola) item.havola = havola;
      for (const l of ['ru', 'en']) {
        const t = f[`${l}_sarlavha`].value.trim(), z = f[`${l}_izoh`].value.trim();
        if (t || z) item[l] = { ...(t ? { sarlavha: t } : {}), ...(z ? { izoh: z } : {}) };
      }
      const res = galleryPics.finish('gallery', item.sarlavha); setPhotos(item, res);
      const orig = editingG; item.id = orig?.id || uid();
      await mutate('gallery', (list) => {
        if (orig) list.splice(mustFind(list, orig), 1, item); else list.unshift(item);
      }, `Panel: galereya ${orig ? 'tahrirlandi' : "qo'shildi"} — ${item.sarlavha.slice(0, 60)}`, res.uploads, (t) => { btn.textContent = t; });
      $('#galleryDlg').close(); toast('Saqlandi. Saytda 1–2 daqiqada chiqadi.');
    } catch (ex) { err.textContent = ex.message; }
    finally { btn.disabled = false; btn.textContent = 'Saqlash'; }
  });

  /* ---------- videos ---------- */
  const VMAX_MB = 40, VMAX_SEC = 180;
  const blobToB64 = (blob) => new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(String(r.result).split(',')[1]); r.onerror = () => rej(new Error("Faylni o'qib bo'lmadi.")); r.readAsDataURL(blob); });
  let audioCtx = null;
  const wakeAudio = () => { try { audioCtx = audioCtx || new (window.AudioContext || window.webkitAudioContext)(); audioCtx.resume(); } catch { audioCtx = null; } };
  function openVideoEl(src) {
    return new Promise((resolve, reject) => {
      const v = document.createElement('video');
      v.preload = 'auto'; v.playsInline = true; v.src = src;
      v.onloadedmetadata = () => resolve(v);
      v.onerror = () => reject(new Error("Bu videoni brauzer ocha olmadi. MP4 (telefon kamerasi) formatidagi video tanlang."));
    });
  }
  /** Grab a frame (WebP, or JPEG) to use as the cover picture. */
  async function grabFrame(v, at) {
    await new Promise((res) => { v.onseeked = res; v.currentTime = Math.min(Math.max(at, 0), Math.max(0, v.duration - 0.1)); });
    const k = Math.min(1, 720 / Math.max(v.videoWidth, v.videoHeight));
    const c = document.createElement('canvas'); c.width = Math.round(v.videoWidth * k); c.height = Math.round(v.videoHeight * k);
    c.getContext('2d').drawImage(v, 0, 0, c.width, c.height);
    return encodeCanvas(c, 0.8);
  }
  /** Re-encode in the browser to at most 720p / ~1.2 Mbit/s. Takes about as long as the video plays. */
  async function compressVideo(v, onProgress) {
    // H.264 MP4 plays everywhere; without an H.264 encoder fall back to WebM VP8 (widest support), never VP9-in-MP4
    const types = ['video/mp4;codecs=avc1.42E01F,mp4a.40.2', 'video/mp4;codecs=avc1.4D401F,mp4a.40.2', 'video/mp4;codecs=avc1,mp4a', 'video/webm;codecs=vp8,opus', 'video/webm;codecs=vp9,opus', 'video/webm'];
    const mime = window.MediaRecorder && types.find((t) => MediaRecorder.isTypeSupported(t));
    if (!mime) throw new Error("Bu brauzer videoni siqa olmaydi. Chrome yoki Safari'ning yangi versiyasida oching.");
    const k = Math.min(1, 1280 / Math.max(v.videoWidth, v.videoHeight), 720 / Math.min(v.videoWidth, v.videoHeight));
    const c = document.createElement('canvas'); c.width = Math.round(v.videoWidth * k / 2) * 2; c.height = Math.round(v.videoHeight * k / 2) * 2;
    const ctx = c.getContext('2d');
    const stream = c.captureStream(30);
    if (audioCtx) { // sound goes into the recording only, the speakers stay silent
      try { const src = audioCtx.createMediaElementSource(v), dest = audioCtx.createMediaStreamDestination(); src.connect(dest); dest.stream.getAudioTracks().forEach((t) => stream.addTrack(t)); } catch { /* no audio track */ }
    }
    const rec = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 1200000, audioBitsPerSecond: 96000 });
    const parts = []; rec.ondataavailable = (e) => { if (e.data.size) parts.push(e.data); };
    const stopped = new Promise((res) => { rec.onstop = res; });
    v.currentTime = 0; await new Promise((res) => { v.onseeked = res; });
    let raf = 0;
    const draw = () => { ctx.drawImage(v, 0, 0, c.width, c.height); onProgress(v.currentTime / v.duration); raf = v.requestVideoFrameCallback ? v.requestVideoFrameCallback(draw) : requestAnimationFrame(draw); };
    rec.start(1000); draw();
    await v.play();
    await new Promise((res) => { v.onended = res; });
    if (v.cancelVideoFrameCallback) v.cancelVideoFrameCallback(raf); else cancelAnimationFrame(raf);
    rec.stop(); await stopped;
    return { blob: new Blob(parts, { type: mime.split(';')[0] }), ext: mime.includes('mp4') ? 'mp4' : 'webm' };
  }
  function renderVideos() {
    const box = $('#videoList'); const L = data.videos;
    if (!L.length) return box.replaceChildren(el('div', { class: 'empty', text: "Hali video yo'q. \"+ Video qo'shish\" tugmasini bosing." }));
    box.replaceChildren(...L.map((v, i) => el('div', { class: 'gitem' }, pic(v.muqova, v.sarlavha),
      el('div', { class: 'gb' }, el('h3', { text: v.sarlavha }), el('div', { class: 'meta muted small', text: v.izoh || '' }),
        el('div', { class: 'btns' },
          el('button', { class: 'btn ghost small', text: '←', title: 'Oldinga', 'aria-label': 'Oldinga', disabled: i === 0 ? '' : null, onclick: () => moveItem('videos', v, -1, 'videolar') }),
          el('button', { class: 'btn ghost small', text: '→', title: 'Orqaga', 'aria-label': 'Orqaga', disabled: i === L.length - 1 ? '' : null, onclick: () => moveItem('videos', v, 1, 'videolar') }),
          el('button', { class: 'btn ghost small', text: 'Tahrirlash', onclick: () => openVideo(v) }),
          el('button', { class: 'btn danger small', text: "O'chirish", onclick: () => deleteItem('videos', v, v.sarlavha, 'video') }))))));
  }
  let editingV = null, vNew = null, vPoster = null, vEl = null, vBusy = false;
  const vf = $('#videoForm');
  const videoMT = autoTranslate(vf, [['sarlavha', 'ru_sarlavha', 'en_sarlavha'], ['izoh', 'ru_izoh', 'en_izoh']]);
  const vProg = (x) => { $('#videoProg').hidden = x == null; if (x != null) $('#videoProg i').style.width = Math.round(x * 100) + '%'; };
  function showPoster(src) { const p = $('#videoPoster'); p.src = src; p.hidden = !src; $('#videoNo').hidden = !!src; }
  function openVideo(v) {
    if (vBusy) return;
    editingV = v || null; vNew = null; vPoster = null; vEl = null; vf.reset(); $('#videoErr').textContent = ''; vProg(null);
    $('#videoTitle').textContent = v ? 'Videoni tahrirlash' : "Video qo'shish";
    const f = vf.elements;
    f.sarlavha.value = v?.sarlavha || ''; f.izoh.value = v?.izoh || ''; f.havola.value = v?.havola || '';
    for (const l of ['ru', 'en']) { f[`${l}_sarlavha`].value = v?.[l]?.sarlavha || ''; f[`${l}_izoh`].value = v?.[l]?.izoh || ''; }
    showPoster(v ? (fresh[v.muqova] || '../assets/' + v.muqova) : '');
    $('#videoFrame').hidden = true; $('#posterPickBtn').hidden = !v;
    $('#videoInfo').textContent = v ? "Videoning o'zini almashtirish uchun yangisini tanlang. Faqat matn yoki muqovani ham o'zgartirsa bo'ladi." : `${VMAX_SEC / 60} daqiqagacha. Telefondagi katta video saytga yuklashdan oldin shu yerda avtomatik siqiladi (720p).`;
    videoMT.reset(); vf.querySelector('details.mt').open = false;
    $('#videoDlg').showModal();
  }
  $('#videoPickBtn').addEventListener('click', wakeAudio);
  $('#videoFile').addEventListener('change', async (e) => {
    const file = e.target.files[0]; e.target.value = ''; if (!file) return;
    const err = $('#videoErr'), info = $('#videoInfo'), save = $('#videoSave');
    err.textContent = ''; vNew = null;
    if (!file.type.startsWith('video/')) { err.textContent = 'Video fayl tanlang.'; return; }
    vBusy = true; save.disabled = true;
    const url = URL.createObjectURL(file);
    try {
      vEl = await openVideoEl(url);
      if (vEl.duration > VMAX_SEC) throw new Error(`Video ${Math.round(vEl.duration)} soniya. ${VMAX_SEC / 60} daqiqadan qisqa video tanlang (yoki qirqib oling).`);
      vPoster = await grabFrame(vEl, Math.min(1, vEl.duration / 3)); showPoster(vPoster.dataUrl);
      $('#videoFrame').hidden = false; $('#posterPickBtn').hidden = false;
      const mb = file.size / 1048576;
      const origExt = /mp4/.test(file.type) ? 'mp4' : /webm/.test(file.type) ? 'webm' : '';
      const fits = origExt && Math.max(vEl.videoWidth, vEl.videoHeight) <= 1280;
      if (fits && mb <= 8) { vNew = { blob: file, ext: origExt }; info.textContent = `✓ Video tayyor (${mb.toFixed(1)} MB), siqish shart emas.`; }
      else {
        info.textContent = `⏳ Video siqilmoqda (${mb.toFixed(0)} MB → ~${Math.max(1, Math.round(vEl.duration * 0.16))} MB). Bu video davomiyligicha vaqt oladi — oynani yopmang va boshqa oynaga o'tmang.`;
        vProg(0);
        const out = await compressVideo(vEl, vProg);
        const outMb = out.blob.size / 1048576;
        if (outMb >= mb && fits && mb <= VMAX_MB) vNew = { blob: file, ext: origExt }; // the original was already smaller
        else vNew = out;
        const finalMb = vNew.blob.size / 1048576;
        if (finalMb > VMAX_MB) { vNew = null; throw new Error(`Siqilgandan keyin ham ${finalMb.toFixed(0)} MB. Qisqaroq video tanlang.`); }
        info.textContent = `✓ Video tayyor: ${mb.toFixed(1)} MB → ${finalMb.toFixed(1)} MB.`;
        vProg(1);
      }
      vEl.pause(); vEl.muted = true;
    } catch (ex) { err.textContent = ex.message; info.textContent = ''; vProg(null); }
    finally { vBusy = false; save.disabled = false; }
  });
  $('#videoFrame').addEventListener('click', async () => {
    if (!vEl) return;
    vPoster = await grabFrame(vEl, Math.random() * vEl.duration); showPoster(vPoster.dataUrl);
  });
  $('#posterFile').addEventListener('change', async (e) => {
    const file = e.target.files[0]; e.target.value = ''; if (!file) return;
    try { vPoster = await processImage(file, 'wide'); showPoster(vPoster.dataUrl); } catch (ex) { $('#videoErr').textContent = ex.message; }
  });
  $('#videoDlg').addEventListener('cancel', (e) => { if (vBusy) e.preventDefault(); }); // do not lose a running compression
  vf.querySelector('[data-close]').addEventListener('click', (e) => { if (vBusy && !confirm("Video hali siqilmoqda. Bekor qilasizmi?")) { e.stopImmediatePropagation(); } }, true);
  vf.addEventListener('submit', async (e) => {
    e.preventDefault();
    const f = vf.elements, err = $('#videoErr'), btn = $('#videoSave');
    if (btn.disabled || vBusy) return;
    if (!editingV && !vNew) { err.textContent = 'Video tanlang.'; return; }
    const havola = f.havola.value.trim();
    if (havola && !/^https?:\/\//i.test(havola)) { err.textContent = 'Havola https:// bilan boshlansin.'; return; }
    const item = { video: editingV?.video || '', muqova: editingV?.muqova || '', sarlavha: f.sarlavha.value.trim(), izoh: f.izoh.value.trim() };
    if (item.sarlavha.length < 2) { err.textContent = 'Sarlavha yozing.'; return; }
    btn.disabled = true; err.textContent = '';
    try {
      btn.textContent = 'Tarjima…'; await videoMT.fillEmpty().catch(() => {});
      if (havola) item.havola = havola;
      for (const l of ['ru', 'en']) {
        const t = f[`${l}_sarlavha`].value.trim(), z = f[`${l}_izoh`].value.trim();
        if (t || z) item[l] = { ...(t ? { sarlavha: t } : {}), ...(z ? { izoh: z } : {}) };
      }
      const base = slug(item.sarlavha), uploads = [];
      if (vNew) { btn.textContent = 'Tayyorlanmoqda…'; item.video = `videos/${base}.${vNew.ext}`; uploads.push({ path: `public/assets/${item.video}`, b64: await blobToB64(vNew.blob) }); }
      if (vPoster) { item.muqova = `videos/${base}.${vPoster.ext || 'jpg'}`; fresh[item.muqova] = vPoster.dataUrl; uploads.push({ path: `public/assets/${item.muqova}`, b64: vPoster.b64 }); }
      const orig = editingV; item.id = orig?.id || uid();
      await mutate('videos', (list) => {
        if (orig) list.splice(mustFind(list, orig), 1, item); else list.unshift(item);
      }, `Panel: video ${orig ? 'tahrirlandi' : "qo'shildi"} — ${item.sarlavha.slice(0, 60)}`, uploads, (t) => { btn.textContent = t.replace('Rasm', 'Fayl'); });
      $('#videoDlg').close(); toast('Saqlandi. Saytda 1–2 daqiqada chiqadi.');
    } catch (ex) { err.textContent = ex.message; }
    finally { btn.disabled = false; btn.textContent = 'Saqlash'; }
  });

  /* ---------- announcement ---------- */
  const af = $('#annForm');
  function annPreview() {
    const f = af.elements, p = $('#annPreview');
    const on = f.yoqilgan.checked && f.matn.value.trim();
    p.className = 'ann-preview' + (on ? '' : ' off');
    p.textContent = on ? f.matn.value.trim() + (f.havola_tur.value ? '  →' : '') : "E'lon o'chiq: saytda hech narsa chiqmaydi";
    $('#annCustom').hidden = f.havola_tur.value !== 'custom';
  }
  function renderAnnounce() {
    const e = data.settings.elon || {}, f = af.elements;
    f.yoqilgan.checked = !!e.yoqilgan; f.matn.value = e.matn || ''; f.ru.value = e.ru || ''; f.en.value = e.en || '';
    const h = e.havola || '';
    if (['#qabul', '#aloqa', '#yangiliklar', ''].includes(h)) { f.havola_tur.value = h; f.havola.value = ''; }
    else { f.havola_tur.value = 'custom'; f.havola.value = h; }
    annPreview(); annMT.reset();
  }
  af.addEventListener('input', annPreview); af.addEventListener('change', annPreview);
  const annMT = autoTranslate(af, [['matn', 'ru', 'en']]);
  af.addEventListener('submit', async (e) => {
    e.preventDefault();
    if ($('#annSave').disabled) return; // already saving (double click / Enter)
    const f = af.elements, err = $('#annErr'), btn = $('#annSave');
    const elon = { yoqilgan: f.yoqilgan.checked, matn: f.matn.value.trim(), havola: f.havola_tur.value === 'custom' ? f.havola.value.trim() : f.havola_tur.value };
    if (elon.yoqilgan && elon.matn.length < 3) { err.textContent = "E'lon matnini yozing."; return; }
    if (f.havola_tur.value === 'custom' && !/^https?:\/\//i.test(elon.havola)) { err.textContent = 'Havola https:// bilan boshlansin.'; return; }
    await annMT.fillEmpty().catch(() => {});
    if (f.ru.value.trim()) elon.ru = f.ru.value.trim();
    if (f.en.value.trim()) elon.en = f.en.value.trim();
    btn.disabled = true; err.textContent = '';
    try {
      await mutate('settings', (obj) => { obj.elon = elon; }, `Panel: e'lon ${elon.yoqilgan ? 'yangilandi' : "o'chirildi"}`);
      toast(elon.yoqilgan ? "E'lon saqlandi. Saytda 1–2 daqiqada chiqadi." : "E'lon o'chirildi.");
    } catch (ex) { err.textContent = ex.message; }
    finally { btn.disabled = false; }
  });

  /* ---------- dashboard ---------- */
  function renderStats() {
    const onSite = data.news.filter((n) => !n.yashirin).length, hidden = data.news.length - onSite;
    const e = data.settings.elon || {};
    const card = (num, label, tab) => el('button', { class: 'stat', type: 'button', onclick: () => go(tab) }, el('b', { text: String(num) }), el('span', { text: label }));
    $('#stats').replaceChildren(
      card(Math.min(onSite, 8), `yangilik saytda${hidden ? ` · ${hidden} ta yashirin` : ''}`, 'news'),
      card(data.teachers.length, 'ustoz', 'teachers'),
      card(data.gallery.length, 'galereyada rasm', 'gallery'),
      card(data.videos.length, 'video', 'videos'),
      card(e.yoqilgan ? 'Yoqiq' : "O'chiq", "e'lon", 'announce'));
  }

  /* ---------- history ---------- */
  const fmtTime = (iso) => new Date(iso).toLocaleString('uz-UZ', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' });
  async function loadHistory(limit = 25) {
    const per = await Promise.all(Object.values(FILES).map((file) =>
      gh(`/commits?path=${encodeURIComponent(file)}&sha=${BRANCH}&per_page=12`).then((cs) => cs.map((c) => ({ c, file }))).catch(() => [])));
    return per.flat().sort((a, b) => b.c.commit.author.date.localeCompare(a.c.commit.author.date)).slice(0, limit);
  }
  function historyRow({ c, file }, withRestore) {
    const who = c.author?.login || c.commit.author.name || '';
    return el('div', { class: 'item hist' }, el('div', { class: 'hicon', 'aria-hidden': 'true', text: { 'yangiliklar.json': '📰', 'ustozlar.json': '👩‍🏫', 'galereya.json': '🖼️', 'videolar.json': '🎬', 'sozlamalar.json': '📢' }[file] || '•' }),
      el('div', {}, el('h3', { text: c.commit.message.split('\n')[0].replace(/^Panel: /, '') }),
        el('div', { class: 'meta' }, el('b', { text: FILE_LABEL[file] }), ` · ${fmtTime(c.commit.author.date)} · ${who}`)),
      withRestore ? el('div', { class: 'btns' }, el('button', { class: 'btn ghost small', text: 'Shu holatga qaytarish', onclick: () => restore(file, c) })) : el('div'));
  }
  async function renderHistory() {
    const box = $('#historyList'); box.replaceChildren(el('div', { class: 'empty', text: 'Yuklanmoqda…' }));
    try {
      const rows = await loadHistory();
      box.replaceChildren(...(rows.length ? rows.map((r) => historyRow(r, true)) : [el('div', { class: 'empty', text: "Hali o'zgarish yo'q." })]));
    } catch (e) { box.replaceChildren(el('div', { class: 'empty', text: e.message })); }
  }
  async function renderRecent() {
    try {
      const rows = await loadHistory(5);
      $('#recent').replaceChildren(...(rows.length ? rows.map((r) => historyRow(r, false)) : [el('div', { class: 'empty', text: "Hali o'zgarish yo'q." })]));
    } catch { $('#recent').replaceChildren(); }
  }
  async function restore(file, c) {
    const label = FILE_LABEL[file];
    if (!confirm(`${label} bo'limi ${fmtTime(c.commit.author.date)} dagi holatiga qaytarilsinmi?\n\nKeyingi o'zgarishlar bekor bo'ladi (ular tarixda qoladi, xohlasangiz yana qaytara olasiz).`)) return;
    try {
      const old = await gh(`/contents/${file}?ref=${c.sha}`);
      const cur = await gh(`/contents/${file}?ref=${BRANCH}&t=${Date.now()}`);
      await putFile(file, old.content.replace(/\s/g, ''), `Panel: ${label} oldingi holatga qaytarildi (${fmtTime(c.commit.author.date)})`, cur.sha);
      const kind = Object.keys(FILES).find((k) => FILES[k] === file);
      data[kind] = JSON.parse(b64dec(old.content)); render(kind); watchDeploy(); renderHistory();
      toast(`${label} qaytarildi. Saytda 1–2 daqiqada ko'rinadi.`);
    } catch (e) { toast(e.message, true); }
  }
  $('#histReload').addEventListener('click', renderHistory);

  /* ---------- dialogs, tabs ---------- */
  document.querySelectorAll('[data-close]').forEach((b) => b.addEventListener('click', () => b.closest('dialog').close()));
  $('#addNews').addEventListener('click', () => openNews(null));
  $('#addTeacher').addEventListener('click', () => openTeacher(null));
  const TABS = ['home', 'news', 'teachers', 'gallery', 'videos', 'announce', 'history'];
  function go(tab, add) {
    document.querySelectorAll('.tabs button').forEach((x) => x.setAttribute('aria-selected', String(x.dataset.tab === tab)));
    TABS.forEach((t) => { $('#tab-' + t).hidden = t !== tab; });
    if (tab === 'history') renderHistory();
    if (tab === 'home') renderRecent();
    if (add) ({ news: () => openNews(null), teachers: () => openTeacher(null), gallery: () => openGallery(null), videos: () => openVideo(null) })[tab]?.();
    try { history.replaceState(null, '', '#' + tab); } catch { /* ignore */ }
  }
  document.querySelectorAll('.tabs button').forEach((b) => b.addEventListener('click', () => go(b.dataset.tab)));
  document.querySelectorAll('[data-go]').forEach((b) => b.addEventListener('click', () => go(b.dataset.go, b.dataset.add)));
  $('#addGallery').addEventListener('click', () => openGallery(null));
  $('#addVideo').addEventListener('click', () => openVideo(null));

  /* ---------- session ---------- */
  function logout() {
    token = ''; try { localStorage.removeItem(KEY); sessionStorage.removeItem(KEY); } catch { /* storage blocked */ }
    $('#appView').hidden = true; $('#loginView').hidden = false;
  }
  $('#logout').addEventListener('click', logout);

  // Auto-logout after 30 idle minutes unless the user chose "remember" on a personal device.
  let idleT;
  const IDLE_MS = 30 * 60 * 1000;
  const remembered = () => { try { return !!localStorage.getItem(KEY); } catch { return false; } };
  function bumpIdle() {
    clearTimeout(idleT);
    if (!token || remembered()) return;
    idleT = setTimeout(() => { if (token && !remembered()) { logout(); $('#loginErr').textContent = "Xavfsizlik uchun 30 daqiqa harakatsizlikdan so'ng chiqildi. Qaytadan kiring."; } }, IDLE_MS);
  }
  ['click', 'keydown', 'pointermove', 'touchstart'].forEach((ev) => addEventListener(ev, bumpIdle, { passive: true }));

  async function start() {
    const repo = await gh('');
    if (!repo.permissions?.push) throw new Error("Bu kalitda yozish ruxsati yo'q. Contents → Read and write tanlang.");
    repoOk = true;
    const kinds = Object.keys(FILES);
    const loaded = await Promise.all(kinds.map((k) => readJson(FILES[k])));
    kinds.forEach((k, i) => { data[k] = loaded[i].list; render(k); });
    $('#loginView').hidden = true; $('#appView').hidden = false; bumpIdle();
    const want = location.hash.slice(1);
    go(TABS.includes(want) ? want : 'home');
  }
  $('#loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = $('#loginBtn'), err = $('#loginErr');
    token = $('#token').value.trim(); err.textContent = '';
    if (/^gh[pousr]_/.test(token)) { err.textContent = "Bu klassik kalit: u barcha repozitoriyalaringizga ruxsat beradi, xavfli. Faqat zafar-school uchun \"fine-grained\" kalit yarating (github_pat_ bilan boshlanadi)."; token = ''; return; }
    if (!/^github_pat_[A-Za-z0-9_]{20,}$/.test(token)) { err.textContent = "Kalit github_pat_ bilan boshlanadi. To'liq nusxalanganini tekshiring."; token = ''; return; }
    btn.disabled = true; btn.textContent = 'Tekshirilmoqda…';
    try {
      await start();
      try { ($('#remember').checked ? localStorage : sessionStorage).setItem(KEY, token); } catch { /* storage blocked */ }
      $('#token').value = '';
    } catch (ex) { err.textContent = ex.status === 404 ? "Kalit zafar-school repozitoriyasiga ruxsat bermagan." : ex.message; token = ''; }
    finally { btn.disabled = false; btn.textContent = 'Kirish'; }
  });

  try { token = localStorage.getItem(KEY) || sessionStorage.getItem(KEY) || ''; } catch { token = ''; }
  if (token) start().catch((e) => { logout(); $('#loginErr').textContent = e.message; });
})();
