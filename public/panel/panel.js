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
  const FILES = { news: 'yangiliklar.json', teachers: 'ustozlar.json', gallery: 'galereya.json', settings: 'sozlamalar.json' };
  const FILE_LABEL = { 'yangiliklar.json': 'Yangiliklar', 'ustozlar.json': 'Ustozlar', 'galereya.json': 'Galereya', 'sozlamalar.json': "E'lon" };
  const GCATS = { Darslar: 'Darslar', Yutuqlar: 'Yutuqlar', Hayot: 'Maktab hayoti' };
  const CATS = { boshl: "Boshlang'ich sinf", til: 'Tillar', math: 'Matematika va SAT', it: 'IT', sanat: "San'at" };
  const $ = (s) => document.querySelector(s);
  const KEY = 'zis_panel_token';
  let token = '';
  let repoOk = false; // set once the token is known to reach the repository
  const data = { news: [], teachers: [], gallery: [], settings: {} };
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
  /** Load the newest file, change it with fn, save. Retries once if someone saved in between. */
  async function mutate(kind, fn, message) {
    for (let attempt = 0; attempt < 2; attempt++) {
      const { list, sha } = await readJson(FILES[kind]);
      fn(list);
      try {
        await putFile(FILES[kind], b64enc(JSON.stringify(list, null, 2) + '\n'), message, sha);
        data[kind] = list; render(kind); watchDeploy(); return;
      } catch (e) { if (e.status !== 409 || attempt) throw e; }
    }
  }
  const sameItem = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const findIndex = (list, orig, fallback) => { const i = list.findIndex((x) => sameItem(x, orig)); return i >= 0 ? i : fallback; };

  /* ---------- pictures: resize in the browser before upload ---------- */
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
        const dataUrl = c.toDataURL('image/jpeg', 0.85);
        resolve({ dataUrl, b64: dataUrl.split(',')[1] });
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
    ({ news: renderNews, teachers: renderTeachers, gallery: renderGallery, settings: renderAnnounce })[kind]();
    renderStats();
  }
  /** Generic list actions (teachers, gallery). */
  async function moveItem(kind, item, dir, label) {
    try {
      await mutate(kind, (list) => {
        const i = findIndex(list, item, -1), j = i + dir;
        if (i < 0 || j < 0 || j >= list.length) return;
        [list[i], list[j]] = [list[j], list[i]];
      }, `Panel: ${label} tartibi`);
      toast('Tartib saqlandi.');
    } catch (e) { toast(e.message, true); }
  }
  async function deleteItem(kind, item, name, label) {
    if (!confirm(`"${name}" ni o'chirasizmi?`)) return;
    try {
      await mutate(kind, (list) => { const i = findIndex(list, item, -1); if (i >= 0) list.splice(i, 1); }, `Panel: ${label} o'chirildi — ${name.slice(0, 60)}`);
      toast("O'chirildi. Saytdan 1–2 daqiqada ketadi.");
    } catch (e) { toast(e.message, true); }
  }

  function renderNews() {
    let shown = 0;
    const list = [...data.news].map((n, i) => ({ n, i })).sort((a, b) => (Number(!!b.n.muhim) - Number(!!a.n.muhim)) || b.n.sana.localeCompare(a.n.sana));
    const box = $('#newsList');
    if (!list.length) return box.replaceChildren(el('div', { class: 'empty', text: "Hali yangilik yo'q. \"+ Yangi yangilik\" tugmasini bosing." }));
    box.replaceChildren(...list.map(({ n }) => el('div', { class: 'item' },
      n.rasm ? pic(n.rasm) : el('div', { class: 'noimg' }),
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
  let editingNews = null, newsImg = undefined; // undefined = unchanged, null = remove, {..} = new picture
  const nf = $('#newsForm');
  function openNews(n) {
    editingNews = n || null; newsImg = undefined; nf.reset(); $('#newsErr').textContent = '';
    $('#newsTitle').textContent = n ? 'Yangilikni tahrirlash' : 'Yangi yangilik';
    const f = nf.elements;
    f.sarlavha.value = n?.sarlavha || ''; f.matn.value = n?.matn || ''; f.sana.value = n?.sana || today();
    f.havola.value = n?.havola || ''; f.muhim.checked = !!n?.muhim; f.yashirin.checked = !!n?.yashirin;
    for (const l of ['ru', 'en']) { f[`${l}_sarlavha`].value = n?.[l]?.sarlavha || ''; f[`${l}_matn`].value = n?.[l]?.matn || ''; }
    const p = $('#newsPrev');
    if (n?.rasm) { p.src = fresh[n.rasm] || '../assets/' + n.rasm; p.hidden = false; } else p.hidden = true;
    $('#newsDlg').showModal();
  }
  $('#newsFile').addEventListener('change', async (e) => {
    const file = e.target.files[0]; if (!file) return;
    try { newsImg = await processImage(file, 'wide'); const p = $('#newsPrev'); p.src = newsImg.dataUrl; p.hidden = false; }
    catch (err) { $('#newsErr').textContent = err.message; }
    e.target.value = '';
  });
  $('#newsNoImg').addEventListener('click', () => { newsImg = null; $('#newsPrev').hidden = true; });
  nf.addEventListener('submit', async (e) => {
    e.preventDefault();
    const f = nf.elements, err = $('#newsErr'), btn = $('#newsSave');
    const havola = f.havola.value.trim();
    if (havola && !/^https?:\/\//i.test(havola)) { err.textContent = 'Havola https:// bilan boshlansin.'; return; }
    const item = { sana: f.sana.value, sarlavha: f.sarlavha.value.trim(), matn: f.matn.value.trim() };
    if (item.sarlavha.length < 3) { err.textContent = 'Sarlavha kamida 3 ta harf.'; return; }
    if (newsImg === undefined && editingNews?.rasm) item.rasm = editingNews.rasm;
    if (havola) item.havola = havola;
    if (f.muhim.checked) item.muhim = true;
    if (f.yashirin.checked) item.yashirin = true;
    for (const l of ['ru', 'en']) {
      const s = f[`${l}_sarlavha`].value.trim(), m = f[`${l}_matn`].value.trim();
      if (s || m) item[l] = { ...(s ? { sarlavha: s } : {}), ...(m ? { matn: m } : {}) };
    }
    btn.disabled = true; err.textContent = '';
    try {
      if (newsImg) {
        btn.textContent = 'Rasm yuklanmoqda…';
        const path = `news/${slug(item.sarlavha)}.jpg`;
        await putFile(`public/assets/${path}`, newsImg.b64, `Panel: yangilik rasmi (${item.sarlavha.slice(0, 40)})`);
        fresh[path] = newsImg.dataUrl; item.rasm = path;
      }
      btn.textContent = 'Saqlanmoqda…';
      const orig = editingNews;
      await mutate('news', (list) => {
        if (item.muhim) list.forEach((x) => { delete x.muhim; }); // only one pinned news
        if (orig) list.splice(findIndex(list, orig, -1) >= 0 ? findIndex(list, orig, -1) : list.length, 1, item);
        else list.unshift(item);
      }, `Panel: yangilik ${orig ? 'tahrirlandi' : "qo'shildi"} — ${item.sarlavha.slice(0, 60)}`);
      $('#newsDlg').close(); toast(item.yashirin ? 'Qoralama saqlandi (saytda chiqmaydi).' : 'Saqlandi. Saytda 1–2 daqiqada chiqadi.');
    } catch (ex) { err.textContent = ex.message; }
    finally { btn.disabled = false; btn.textContent = 'Saqlash'; }
  });
  async function delNews(n) {
    if (!confirm(`"${n.sarlavha}" yangiligini o'chirasizmi?`)) return;
    try {
      await mutate('news', (list) => { const i = findIndex(list, n, -1); if (i >= 0) list.splice(i, 1); }, `Panel: yangilik o'chirildi — ${n.sarlavha.slice(0, 60)}`);
      toast("O'chirildi. Saytdan 1–2 daqiqada ketadi.");
    } catch (e) { toast(e.message, true); }
  }

  /* ---------- teacher form ---------- */
  let editingT = null, tImg = null;
  const tf = $('#teacherForm');
  const lines = (s) => s.split('\n').map((x) => x.trim()).filter(Boolean).slice(0, 4);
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
    const f = tf.elements, err = $('#teacherErr'), btn = $('#teacherSave');
    if (!editingT && !tImg) { err.textContent = 'Ustoz rasmini tanlang.'; return; }
    const video = f.video.value.trim();
    if (video && !/^https?:\/\//i.test(video)) { err.textContent = 'Video havolasi https:// bilan boshlansin.'; return; }
    const item = {
      ism: f.ism.value.trim(), rasm: editingT?.rasm || '', yonalish: f.yonalish.value,
      uz: { lavozim: f.lavozim.value.trim(), yutuq: f.yutuq.value.trim(), yutuq_izoh: f.yutuq_izoh.value.trim(), fazilatlar: lines(f.fazilatlar.value), batafsil: f.batafsil.value.trim() },
    };
    if (video) item.video = video;
    for (const l of ['ru', 'en']) {
      const x = {};
      for (const k of ['ism', 'lavozim', 'yutuq', 'yutuq_izoh', 'batafsil']) { const v = f[`${l}_${k}`].value.trim(); if (v) x[k] = v; }
      const fz = lines(f[`${l}_fazilatlar`].value); if (fz.length) x.fazilatlar = fz;
      if (Object.keys(x).length) item[l] = x;
    }
    if (item.ism.length < 3) { err.textContent = 'Ism-familiyani yozing.'; return; }
    btn.disabled = true; err.textContent = '';
    try {
      if (tImg) {
        btn.textContent = 'Rasm yuklanmoqda…';
        const name = `${slug(item.ism)}.jpg`;
        await putFile(`public/assets/teachers/${name}`, tImg.b64, `Panel: ustoz rasmi (${item.ism})`);
        fresh['teachers/' + name] = tImg.dataUrl; item.rasm = name;
      }
      btn.textContent = 'Saqlanmoqda…';
      const orig = editingT;
      await mutate('teachers', (list) => {
        const i = orig ? findIndex(list, orig, -1) : -1;
        if (i >= 0) list.splice(i, 1, item); else list.push(item);
      }, `Panel: ustoz ${orig ? 'tahrirlandi' : "qo'shildi"} — ${item.ism}`);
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
    box.replaceChildren(...L.map((g, i) => el('div', { class: 'gitem' }, pic(g.rasm, g.sarlavha),
      el('div', { class: 'gb' }, el('h3', { text: g.sarlavha }), el('div', { class: 'meta muted small', text: `${GCATS[g.turkum] || g.turkum}${g.izoh ? ' · ' + g.izoh : ''}` }),
        el('div', { class: 'btns' },
          el('button', { class: 'btn ghost small', text: '←', title: 'Oldinga', 'aria-label': 'Oldinga', disabled: i === 0 ? '' : null, onclick: () => moveItem('gallery', g, -1, 'galereya') }),
          el('button', { class: 'btn ghost small', text: '→', title: 'Orqaga', 'aria-label': 'Orqaga', disabled: i === L.length - 1 ? '' : null, onclick: () => moveItem('gallery', g, 1, 'galereya') }),
          el('button', { class: 'btn ghost small', text: 'Tahrirlash', onclick: () => openGallery(g) }),
          el('button', { class: 'btn danger small', text: "O'chirish", onclick: () => deleteItem('gallery', g, g.sarlavha, 'galereya rasmi') }))))));
  }
  let editingG = null, gImg = null;
  const gf = $('#galleryForm');
  function openGallery(g) {
    editingG = g || null; gImg = null; gf.reset(); $('#galleryErr').textContent = '';
    $('#galleryTitle').textContent = g ? 'Rasmni tahrirlash' : "Galereyaga rasm qo'shish";
    const f = gf.elements;
    f.sarlavha.value = g?.sarlavha || ''; f.izoh.value = g?.izoh || ''; f.turkum.value = g?.turkum || 'Hayot'; f.havola.value = g?.havola || '';
    for (const l of ['ru', 'en']) { f[`${l}_sarlavha`].value = g?.[l]?.sarlavha || ''; f[`${l}_izoh`].value = g?.[l]?.izoh || ''; }
    const p = $('#galleryPrev');
    if (g) { p.src = fresh[g.rasm] || '../assets/' + g.rasm; p.hidden = false; } else p.hidden = true;
    $('#galleryDlg').showModal();
  }
  $('#galleryFile').addEventListener('change', async (e) => {
    const file = e.target.files[0]; if (!file) return;
    try { gImg = await processImage(file, 'wide'); const p = $('#galleryPrev'); p.src = gImg.dataUrl; p.hidden = false; }
    catch (err) { $('#galleryErr').textContent = err.message; }
    e.target.value = '';
  });
  gf.addEventListener('submit', async (e) => {
    e.preventDefault();
    const f = gf.elements, err = $('#galleryErr'), btn = $('#gallerySave');
    if (!editingG && !gImg) { err.textContent = 'Rasm tanlang.'; return; }
    const havola = f.havola.value.trim();
    if (havola && !/^https?:\/\//i.test(havola)) { err.textContent = 'Havola https:// bilan boshlansin.'; return; }
    const item = { rasm: editingG?.rasm || '', sarlavha: f.sarlavha.value.trim(), izoh: f.izoh.value.trim(), turkum: f.turkum.value };
    if (item.sarlavha.length < 2) { err.textContent = 'Sarlavha yozing.'; return; }
    if (havola) item.havola = havola;
    for (const l of ['ru', 'en']) {
      const t = f[`${l}_sarlavha`].value.trim(), z = f[`${l}_izoh`].value.trim();
      if (t || z) item[l] = { ...(t ? { sarlavha: t } : {}), ...(z ? { izoh: z } : {}) };
    }
    btn.disabled = true; err.textContent = '';
    try {
      if (gImg) {
        btn.textContent = 'Rasm yuklanmoqda…';
        const path = `gallery/${slug(item.sarlavha)}.jpg`;
        await putFile(`public/assets/${path}`, gImg.b64, `Panel: galereya rasmi (${item.sarlavha.slice(0, 40)})`);
        fresh[path] = gImg.dataUrl; item.rasm = path;
      }
      btn.textContent = 'Saqlanmoqda…';
      const orig = editingG;
      await mutate('gallery', (list) => {
        const i = orig ? findIndex(list, orig, -1) : -1;
        if (i >= 0) list.splice(i, 1, item); else list.unshift(item);
      }, `Panel: galereya ${orig ? 'tahrirlandi' : "rasm qo'shildi"} — ${item.sarlavha.slice(0, 60)}`);
      $('#galleryDlg').close(); toast('Saqlandi. Saytda 1–2 daqiqada chiqadi.');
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
    annPreview();
  }
  af.addEventListener('input', annPreview); af.addEventListener('change', annPreview);
  af.addEventListener('submit', async (e) => {
    e.preventDefault();
    const f = af.elements, err = $('#annErr'), btn = $('#annSave');
    const elon = { yoqilgan: f.yoqilgan.checked, matn: f.matn.value.trim(), havola: f.havola_tur.value === 'custom' ? f.havola.value.trim() : f.havola_tur.value };
    if (elon.yoqilgan && elon.matn.length < 3) { err.textContent = "E'lon matnini yozing."; return; }
    if (f.havola_tur.value === 'custom' && !/^https?:\/\//i.test(elon.havola)) { err.textContent = 'Havola https:// bilan boshlansin.'; return; }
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
    return el('div', { class: 'item hist' }, el('div', { class: 'hicon', 'aria-hidden': 'true', text: { 'yangiliklar.json': '📰', 'ustozlar.json': '👩‍🏫', 'galereya.json': '🖼️', 'sozlamalar.json': '📢' }[file] || '•' }),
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
  const TABS = ['home', 'news', 'teachers', 'gallery', 'announce', 'history'];
  function go(tab, add) {
    document.querySelectorAll('.tabs button').forEach((x) => x.setAttribute('aria-selected', String(x.dataset.tab === tab)));
    TABS.forEach((t) => { $('#tab-' + t).hidden = t !== tab; });
    if (tab === 'history') renderHistory();
    if (tab === 'home') renderRecent();
    if (add) ({ news: () => openNews(null), teachers: () => openTeacher(null), gallery: () => openGallery(null) })[tab]?.();
    try { history.replaceState(null, '', '#' + tab); } catch { /* ignore */ }
  }
  document.querySelectorAll('.tabs button').forEach((b) => b.addEventListener('click', () => go(b.dataset.tab)));
  document.querySelectorAll('[data-go]').forEach((b) => b.addEventListener('click', () => go(b.dataset.go, b.dataset.add)));
  $('#addGallery').addEventListener('click', () => openGallery(null));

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
