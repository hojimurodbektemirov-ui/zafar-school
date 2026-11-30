"""Galereya va e'lon: galereya.json, sozlamalar.json (loyiha ildizida) -> sahifaga, har bir til uchun."""
import json, os, re, html, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, 'public', 'assets')
CATS = {'Darslar', 'Yutuqlar', 'Hayot'}
SAFE = re.compile(r'(?:[a-z0-9-]+/)?[A-Za-z0-9][A-Za-z0-9._-]*\.(?:jpe?g|png|webp)')  # e.g. gallery/x.jpg, no ../

def _load(name):
    try:
        return json.load(open(os.path.join(ROOT, name), encoding='utf-8'))
    except json.JSONDecodeError as e:
        raise SystemExit(f"\n❌ {name}: {e.lineno}-qatorda yozuv xatosi: {e.msg}\n")

def figures(lang, translit):
    data = _load('galereya.json')
    x_ = lambda v: html.escape(v, quote=False)
    out = []
    for n, g in enumerate(data, 1):
        who = g.get('sarlavha') or f'{n}-rasm'
        pics = photos(g)
        if not pics or len(pics) > 10:
            raise SystemExit(f'\n❌ galereya.json: "{who}": 1 tadan 10 tagacha rasm bo\'lsin\n')
        for r in pics:
            if not SAFE.fullmatch(r) or not os.path.exists(os.path.join(ASSETS, r)):
                raise SystemExit(f'\n❌ galereya.json: "{who}": rasm topilmadi — public/assets/{r}\n')
        if g.get('turkum') not in CATS:
            raise SystemExit(f'\n❌ galereya.json: "{who}": turkum faqat Darslar, Yutuqlar yoki Hayot\n')
        if g.get('havola') and not re.match(r'https?://', g['havola']):
            raise SystemExit(f'\n❌ galereya.json: "{who}": havola http(s):// bilan boshlansin\n')
        loc = g.get(lang) or {}
        def t(k):
            v = (loc.get(k) if lang != 'uz' else None) or g.get(k, '')
            return translit(v) if lang == 'uz' else v
        link = f' data-link="{html.escape(g["havola"])}"' if g.get('havola') else ''
        small = f'<small>{x_(t("izoh"))}</small>' if t('izoh') else ''
        album, count = '', ''
        if len(pics) > 1:
            album = f' data-album="{html.escape(json.dumps(["assets/" + p for p in pics]))}"'
            count = f'<span class="g-count">📷 {ALBUM[lang]} · {len(pics)}</span>'
        out.append(f'      <figure class="reveal" data-cat="{g["turkum"]}"{link}{album}><img src="assets/{html.escape(pics[0])}" '
                   f'alt="{html.escape(t("sarlavha"))}" loading="lazy">{count}<figcaption>{x_(t("sarlavha"))}{small}</figcaption></figure>')
    return '\n'.join(out)

def photos(x):
    pics = [p for p in (x.get('rasmlar') or []) if p]
    main = x.get('rasm') or (pics[0] if pics else '')
    return ([main] if main else []) + [p for p in pics if p != main]

ALBUM = {'uz': 'Albom', 'ru': 'Альбом', 'en': 'Album'}

VSAFE = re.compile(r'videos/[A-Za-z0-9][A-Za-z0-9._-]*\.(?:mp4|webm)')
PSAFE = re.compile(r'videos/[A-Za-z0-9][A-Za-z0-9._-]*\.(?:jpe?g|png|webp)')
PLAY = '<i class="play"><svg viewBox="0 0 10 12"><path d="M0 0l10 6-10 6z"/></svg></i>'

def reels(lang, translit):
    """Video cards for "ZIS'da bir kun — videoda" from videolar.json."""
    data = _load('videolar.json')
    x_ = lambda v: html.escape(v, quote=False)
    out = []
    for n, v in enumerate(data, 1):
        who = v.get('sarlavha') or f'{n}-video'
        for k, rx in (('video', VSAFE), ('muqova', PSAFE)):
            if not v.get(k) or not rx.fullmatch(v[k]) or not os.path.exists(os.path.join(ASSETS, v[k])):
                raise SystemExit(f'\n❌ videolar.json: "{who}": {k} topilmadi — public/assets/{v.get(k)}\n')
        if v.get('havola') and not re.match(r'https?://[^\s"<>]+$', v['havola']):
            raise SystemExit(f'\n❌ videolar.json: "{who}": havola http(s):// bilan boshlansin\n')
        loc = v.get(lang) or {}
        def t(k):
            val = (loc.get(k) if lang != 'uz' else None) or v.get(k, '')
            return translit(val) if lang == 'uz' else val
        link = f' data-link="{html.escape(v["havola"])}"' if v.get('havola') else ''
        small = f'<small>{x_(t("izoh"))}</small>' if t('izoh') else ''
        out.append(f'        <button class="reel" type="button" data-src="assets/{html.escape(v["video"])}"{link}>'
                   f'<img src="assets/{html.escape(v["muqova"])}" alt="" loading="lazy">{PLAY}<span>{x_(t("sarlavha"))}{small}</span></button>')
    return '\n'.join(out)

CLOSE = {'uz': 'Yopish', 'ru': 'Закрыть', 'en': 'Close'}

def banner(lang, translit):
    e = _load('sozlamalar.json').get('elon') or {}
    if not e.get('yoqilgan') or not e.get('matn'):
        return ''
    text = (e.get(lang) if lang != 'uz' else None) or e['matn']
    if lang == 'uz':
        text = translit(text)
    link = e.get('havola') or ''
    if link and not re.match(r'(https?://|#)', link):
        link = ''
    bid = hashlib.md5((e['matn'] + link).encode()).hexdigest()[:8]
    inner = html.escape(text, quote=False) + (' <b aria-hidden="true">→</b>' if link else '')
    body = (f'<a href="{html.escape(link)}"' + (' target="_blank" rel="noopener"' if link.startswith('http') else '') + f'>{inner}</a>') if link else f'<span>{inner}</span>'
    return (f'<div class="announce" id="announce" data-id="{bid}">{body}'
            f'<button type="button" class="announce-x" aria-label="{CLOSE[lang]}">×</button></div>')
