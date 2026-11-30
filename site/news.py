"""Yangiliklar: yangiliklar.json (loyiha ildizida) -> #news ichiga, har bir til uchun.
Rasmlar: public/assets/<rasm>. Eng yangi 8 tasi chiqadi, birinchisi katta karta."""
import json, os, re, html
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FILE = os.path.join(ROOT, 'yangiliklar.json')
ASSETS = os.path.join(ROOT, 'public', 'assets')
SHOW = 8
SAFE = re.compile(r'(?:[a-z0-9-]+/)?[A-Za-z0-9][A-Za-z0-9._-]*\.(?:jpe?g|png|webp)')  # e.g. news/x.jpg, no ../
MONTHS = {
    'uz': ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr'],
    'ru': ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря'],
    'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
}

def fail(msg):
    raise SystemExit('\n❌ yangiliklar.json: ' + msg + '\n')

def load():
    try:
        data = json.load(open(FILE, encoding='utf-8'))
    except json.JSONDecodeError as e:
        fail(f"{e.lineno}-qatorda yozuv xatosi (vergul, qo'shtirnoq yoki qavsni tekshiring): {e.msg}")
    if not isinstance(data, list):
        fail("fayl [ ... ] ro'yxat bo'lishi kerak")
    for n, x in enumerate(data, 1):
        who = x.get('sarlavha') or f'{n}-yangilik'
        for k in ('sana', 'sarlavha'):
            if not x.get(k):
                fail(f'"{who}" uchun "{k}" yozilmagan')
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', x['sana']):
            fail(f'"{who}": sana YYYY-MM-DD shaklida bo\'lsin, masalan 2026-11-28')
        pics = photos(x)
        if len(pics) > 10:
            fail(f'"{who}": 10 tadan ko\'p rasm bo\'lmasin')
        for r in pics:
            if not SAFE.fullmatch(r) or not os.path.exists(os.path.join(ASSETS, r)):
                fail(f'"{who}": rasm topilmadi — public/assets/{r}')
        if x.get('havola') and not re.match(r'https?://', x['havola']):
            fail(f'"{who}": havola http(s):// bilan boshlansin')
    # "muhim": true = pinned to the top (big card), then newest first
    data = [x for x in data if not x.get('yashirin')]  # drafts stay in the file, not on the site
    return sorted(data, key=lambda x: (bool(x.get('muhim')), x['sana']), reverse=True)

def photos(x):
    """All pictures of an item, the main one (rasm) first."""
    pics = [p for p in (x.get('rasmlar') or []) if p]
    main = x.get('rasm') or (pics[0] if pics else '')
    return ([main] if main else []) + [p for p in pics if p != main]

COUNT_LABEL = {'uz': "ta rasm", 'ru': 'фото', 'en': 'photos'}
ALBUM = {'uz': 'Albom', 'ru': 'Альбом', 'en': 'Album'}
VIEW_ALBUM = {'uz': "Albomni ko'rish", 'ru': 'Смотреть альбом', 'en': 'View album'}

def fmt_date(iso, lang, year):
    y, m, d = (int(v) for v in iso.split('-'))
    mon = MONTHS[lang][m - 1]
    if not year:
        return f'{d}-{mon}' if lang == 'uz' else f'{d} {mon}'
    return f'{d}-{mon}, {y}' if lang == 'uz' else f'{d} {mon} {y}'

def cards(lang, labels, translit):
    """labels: {'tg': "Telegram'da o'qish", 'more': 'Batafsil'} already in the page language."""
    x_ = lambda v: html.escape(v, quote=False)
    out = []
    for i, n in enumerate(load()[:SHOW]):
        loc = n.get(lang) or {}
        def g(k):
            v = (loc.get(k) if lang != 'uz' else None) or n.get(k, '')
            return translit(v) if lang == 'uz' else v
        cls = 'post reveal' + (' feature' if i == 0 else '')
        link = n.get('havola', '')
        more = (labels['tg'] if 't.me/' in link else labels['more']) if link else ''
        pics = photos(n)
        img = f'<img src="assets/{html.escape(pics[0])}" alt="" loading="lazy">' if pics else ''
        head = f'<div class="body"><time datetime="{n["sana"]}">{fmt_date(n["sana"], lang, i == 0)}</time><h3>{x_(g("sarlavha"))}</h3><p>{x_(g("matn"))}</p>'
        if len(pics) > 1:
            # album: the picture opens a viewer with all photos, the text link goes to Telegram
            album = html.escape(json.dumps(['assets/' + p for p in pics]))
            thumbs = ''.join(f'<img src="assets/{html.escape(p)}" alt="" loading="lazy">' for p in pics[1:4])
            extra = f'<b>+{len(pics) - 4}</b>' if len(pics) > 4 else ''
            n_label = f'{ALBUM[lang]} · {len(pics)} {COUNT_LABEL[lang]}'
            view = translit(VIEW_ALBUM[lang]) if lang == 'uz' else VIEW_ALBUM[lang]
            media = (f'<button type="button" class="post-media" data-album="{album}" data-cap="{html.escape(g("sarlavha"))}"'
                     + (f' data-link="{html.escape(link)}"' if link else '') + f' aria-label="{html.escape(n_label)}">'
                     f'{img}<span class="post-thumbs" aria-hidden="true">{thumbs}{extra}</span><span class="post-count">📷 {x_(n_label)}</span></button>')
            tail = ('<div class="post-actions"><button type="button" class="more album-open">📚 ' + x_(view) + f' ({len(pics)})</button>'
                    + (f'<a class="more" href="{html.escape(link)}" target="_blank" rel="noopener">{x_(more)}</a>' if link else '') + '</div></div>')
            out.append(f'      <article class="{cls} album">{media}{head}{tail}</article>')
            continue
        body = head + (f'<span class="more">{x_(more)}</span>' if more else '') + '</div>'
        if link:
            out.append(f'      <a class="{cls}" href="{html.escape(link)}" target="_blank" rel="noopener">{img}{body}</a>')
        else:
            out.append(f'      <article class="{cls}">{img}{body}</article>')
    return '\n'.join(out)
