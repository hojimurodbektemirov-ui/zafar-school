/* ZIS boshqaruv paneli: yangiliklar.json va ustozlar.json fayllarini GitHub API orqali tahrirlaydi.
   Saqlangan har bir o'zgarish repozitoriyga commit bo'ladi, GitHub Actions saytni qayta yig'adi.
   Barcha foydalanuvchi matni textContent orqali chiqadi (XSS yo'q). */
(function () {
  'use strict';
  if (window.top !== window.self) { document.documentElement.style.display = 'none'; return; }

  const OWNER = 'hojimurodbektemirov-ui', REPO = 'zafar-school', BRANCH = 'main';
  const API = `https://api.github.com/repos/${OWNER}/${REPO}`;
  const FILES = { news: 'yangiliklar.json', teachers: 'ustozlar.json' };
  const CATS = { boshl: "Boshlang'ich sinf", til: 'Tillar', math: 'Matematika va SAT', it: 'IT', sanat: "San'at" };
  const $ = (s) => document.querySelector(s);
  const KEY = 'zis_panel_token';
  let token = '';
  const data = { news: [], teachers: [] };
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
    const r = await gh(`/contents/${file}?ref=${BRANCH}&t=${Date.now()}`);
    return { list: JSON.parse(b64dec(r.content)), sha: r.sha };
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
  function render(kind) { kind === 'news' ? renderNews() : renderTeachers(); }

  function renderNews() {
    const list = [...data.news].map((n, i) => ({ n, i })).sort((a, b) => (Number(!!b.n.muhim) - Number(!!a.n.muhim)) || b.n.sana.localeCompare(a.n.sana));
    const box = $('#newsList');
    if (!list.length) return box.replaceChildren(el('div', { class: 'empty', text: "Hali yangilik yo'q. \"+ Yangi yangilik\" tugmasini bosing." }));
    box.replaceChildren(...list.map(({ n }, pos) => el('div', { class: 'item' },
      n.rasm ? pic(n.rasm) : el('div', { class: 'noimg' }),
      el('div', {}, el('h3', {}, n.sarlavha, n.muhim ? el('span', { class: 'pin', text: '📌 Muhim' }) : null),
        el('div', { class: 'meta', text: `${n.sana}${pos >= 8 ? ' · saytda chiqmaydi (8 tadan eski)' : ''}` })),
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
    f.havola.value = n?.havola || ''; f.muhim.checked = !!n?.muhim;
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
      $('#newsDlg').close(); toast('Saqlandi. Saytda 1–2 daqiqada chiqadi.');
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
  async function moveTeacher(t, dir) {
    try {
      await mutate('teachers', (list) => {
        const i = findIndex(list, t, -1), j = i + dir;
        if (i < 0 || j < 0 || j >= list.length) return;
        [list[i], list[j]] = [list[j], list[i]];
      }, `Panel: ustozlar tartibi (${t.ism})`);
      toast("Tartib saqlandi.");
    } catch (e) { toast(e.message, true); }
  }
  async function delTeacher(t) {
    if (!confirm(`${t.ism} ni ustozlar ro'yxatidan o'chirasizmi?`)) return;
    if (data.teachers.length <= 1) { toast("Oxirgi ustozni o'chirib bo'lmaydi.", true); return; }
    try {
      await mutate('teachers', (list) => { const i = findIndex(list, t, -1); if (i >= 0) list.splice(i, 1); }, `Panel: ustoz o'chirildi — ${t.ism}`);
      toast("O'chirildi. Saytdan 1–2 daqiqada ketadi.");
    } catch (e) { toast(e.message, true); }
  }

  /* ---------- dialogs, tabs ---------- */
  document.querySelectorAll('[data-close]').forEach((b) => b.addEventListener('click', () => b.closest('dialog').close()));
  $('#addNews').addEventListener('click', () => openNews(null));
  $('#addTeacher').addEventListener('click', () => openTeacher(null));
  document.querySelectorAll('.tabs button').forEach((b) => b.addEventListener('click', () => {
    document.querySelectorAll('.tabs button').forEach((x) => x.setAttribute('aria-selected', String(x === b)));
    $('#tab-news').hidden = b.dataset.tab !== 'news'; $('#tab-teachers').hidden = b.dataset.tab !== 'teachers';
  }));

  /* ---------- session ---------- */
  function logout() {
    token = ''; try { localStorage.removeItem(KEY); sessionStorage.removeItem(KEY); } catch { /* storage blocked */ }
    $('#appView').hidden = true; $('#loginView').hidden = false;
  }
  $('#logout').addEventListener('click', logout);

  async function start() {
    const repo = await gh('');
    if (!repo.permissions?.push) throw new Error("Bu kalitda yozish ruxsati yo'q. Contents → Read and write tanlang.");
    const [n, t] = await Promise.all([readJson(FILES.news), readJson(FILES.teachers)]);
    data.news = n.list; data.teachers = t.list;
    $('#loginView').hidden = true; $('#appView').hidden = false;
    renderNews(); renderTeachers();
  }
  $('#loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = $('#loginBtn'), err = $('#loginErr');
    token = $('#token').value.trim(); err.textContent = '';
    if (!/^(github_pat_|ghp_)[A-Za-z0-9_]{20,}$/.test(token)) { err.textContent = "Kalit github_pat_ bilan boshlanadi. To'liq nusxalanganini tekshiring."; return; }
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
