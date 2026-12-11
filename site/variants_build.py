"""Test variants of the whole site (public/variantlar/). Real content from the JSON files and assets.
Run: python3 site/variants_build.py"""
import json, os, re, html, sys
from bs4 import BeautifulSoup, NavigableString, Comment

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from i18n_core import to_new_alphabet  # noqa: E402

PUB = os.path.join(ROOT, 'public')
OUT = os.path.join(PUB, 'variantlar')
A = '../assets/'
e = lambda s: html.escape(str(s), quote=True)


def load(name):
    return json.load(open(os.path.join(ROOT, name), encoding='utf-8'))


def photos(x):
    pics = [p for p in (x.get('rasmlar') or []) if p]
    main = x.get('rasm') or (pics[0] if pics else '')
    return ([main] if main else []) + [p for p in pics if p != main]


def tphoto(t):
    p = os.path.join(PUB, 'assets', 'teachers', 'p', t['rasm'])
    return A + ('teachers/p/' if os.path.exists(p) else 'teachers/') + t['rasm']


MONTHS = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr']
def dt(iso):
    y, m, d = (int(v) for v in iso.split('-'))
    return f'{d}-{MONTHS[m - 1]}, {y}'


TEACHERS = load('ustozlar.json')
NEWS = sorted([n for n in load('yangiliklar.json') if not n.get('yashirin')], key=lambda n: (bool(n.get('muhim')), n['sana']), reverse=True)[:6]
GALLERY = load('galereya.json')[:10]
VIDEOS = load('videolar.json')[:10]

# ---------- shared content (from the current site) ----------
PILLARS = [
    ('01', 'IT va informatika', "Kompyuter sinfida amaliy darslar: bola texnologiyadan foydalanibgina qolmay, uni o'zi yaratishni o'rganadi.",
     ['Kompyuter sinfida amaliy mashg\'ulotlar', 'Algoritmik fikrlash, loyiha ishlari', 'Olimpiadalarga tizimli tayyorgarlik']),
    ('02', 'Ingliz tili', "Ingliz tilini shunchaki o'rganmaydi, uni amalda ishlatadi. Pre-School'dan boshlab har kuni.",
     ['IELTS 7.5 natijali instructor', 'Speaking va Listening klublari', 'SAT va AP imtihonlariga tayyorlov']),
    ('03', 'Ildiz va tarbiya', "Dunyo tillarini o'rgatamiz, lekin ildizi ona tilida ekanini unutmaymiz.",
     ['Ona tili, adabiyot va tarix', "Davlat dasturi to'liq", "Odob, mehr va mustaqil fikrlash"]),
]
STATS = [('TOP-10', "IRN imtihonida respublika bo'yicha 4-o'rin"), ('100 mln', "so'mlik «ZIS Iqtidor Granti» fondi"),
         ('12', 'grant g\'olibi, bosh grant — o\'qish bepul'), ('50+', "o'quvchi IRN olimpiadasida")]
LEVELS = [('6 yosh · 0-sinf', 'Pre-School', "Bir yilda bola 1-sinf davlat dasturini tugatadi va kuchli ingliz tili bilimiga ega bo'ladi.", '18 bola guruhda', A + 'photos/preschool-04.webp'),
          ('1–4-sinflar', "Boshlang'ich ta'lim", "Tayyor javob berilmaydi: bola o'zi izlanadi, o'zi topadi va amalda sinab ko'radi.", '22 yillik tajribali ustozlar', A + 'campus/sinfxona.webp'),
          ('5–8-sinflar', 'Yuqori sinflar', "IT, matematika va ingliz tili chuqurlashtiriladi. Olimpiadalar, Zakovat, sayohatlar.", "20%–100% grant chegirmasi", A + 'campus/it-xona.webp')]
DAY = [('08:25', 'Nonushta', 'Maktabda issiq nonushta'), ('08:30', 'Darslar', "Interfaol metodlar, o'yinli ta'lim"), ('IT', 'Kompyuter sinfi', 'Mantiq, algoritm, loyiha'),
       ('Tush', 'Tushlik', 'Muvozanatli, foydali taomlar'), ('EN', 'English time', 'Speaking, listening, real muloqot'), ('16:00', 'Uyga', 'Avtobus yoki ota-ona bilan')]
PERKS = [('🚌', 'Maktab avtobusi', 'Konditsionerli, har bola alohida o\'rinda'), ('🍲', '3 mahal ovqat', 'Nonushta, tushlik va snack'),
         ('📚', 'Darsliklar bepul', 'Barcha sinflar uchun'), ('🔒', 'Xavfsizlik', 'Kelib-ketish ota-ona tilxati bilan'),
         ('💳', 'Click orqali to\'lov', 'Uydan turib, ilova orqali'), ('✈️', 'Sayohat va tadbirlar', 'Toshkent sayohati, Zakovat')]
STEPS = [('Ariza', "Forma, telefon yoki @ZISaloqa orqali"), ('Akademik test', '2–8-sinflar uchun, 3 ta imkoniyat'),
         ('Psixologik suhbat', 'Ota-ona va o\'quvchi bilan'), ('Shartnoma', 'Muvaffaqiyatli o\'tganlar bilan')]
QUOTE = "Bu boshlanishi. Xudo xohlasa, maktabimiz o'quvchilari endi dunyo olimpiadalarida ishtirok etishadi."
PHONE, PHONE_T = '78 113 77 73', 'tel:+998781137773'
ADDR = "Oltinko'l t., Chinobod ko'chasi, 7 · mo'ljal: Pochta binosi"
NAV = [('#yonalish', "Yo'nalishlar"), ('#sat-it', 'SAT · IT'), ('#ustozlar', 'Ustozlar'), ('#hayot', 'Maktab hayoti'), ('#qabul', 'Qabul'), ('#aloqa', 'Aloqa')]
TG, IG = 'https://t.me/zafar_international_school', 'https://www.instagram.com/zafar_international_school'

FONTS = {
    'elita': 'family=Fraunces:opsz,wght@9..144,500;9..144,700;9..144,800&family=Inter:wght@400;500;600;700',
    'bento': 'family=Plus+Jakarta+Sans:wght@400;500;600;700;800',
    'kino': 'family=Anton&family=Inter:wght@400;500;600;700;800',
}


def page(key, title, css, body):
    return f'''<!doctype html>
<html lang="uz">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{title} · ZIS sayt varianti</title>
<link rel="icon" href="{A}logo-256.jpg">
<link href="https://fonts.googleapis.com/css2?{FONTS[key]}&display=swap" rel="stylesheet">
<style>{css}{MOBILE_NAV}</style>
</head>
<body class="{key}">
<a class="vbadge" href="./">← Variantlar · {title}</a>
{body}
<dialog class="vmodal" id="vmodal"><button class="vclose" id="vclose" aria-label="Yopish">×</button><video id="vplayer" controls playsinline></video></dialog>
<script src="v.js"></script>
</body>
</html>'''


COMMON_CSS = '''
*{box-sizing:border-box;margin:0}img{display:block;max-width:100%}a{color:inherit}
.vbadge{position:fixed;left:14px;bottom:14px;z-index:999;background:#111;color:#fff;text-decoration:none;font:600 12.5px system-ui;padding:9px 14px;border-radius:999px;box-shadow:0 8px 24px rgba(0,0,0,.3)}
.vmodal{border:0;padding:0;background:transparent;max-width:min(92vw,440px);margin:auto}
.vmodal::backdrop{background:rgba(0,0,0,.85)}
.vmodal video{width:100%;max-height:86vh;border-radius:16px;background:#000;display:block}
.vclose{position:fixed;top:16px;right:16px;width:44px;height:44px;border-radius:50%;border:0;background:#fff;font-size:24px;cursor:pointer}
.row{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding-bottom:6px}.row::-webkit-scrollbar{display:none}
.row>*{scroll-snap-align:start;flex:none}
[data-video]{cursor:pointer}
.menu-btn{display:none}
'''
MOBILE_NAV = '''
@media (max-width:860px){.menu-btn{display:inline-flex}nav.navlinks{display:none}nav.navlinks.open{display:flex;flex-direction:column;position:absolute;top:100%;left:0;right:0;padding:16px 20px;gap:14px;box-shadow:0 18px 30px rgba(0,0,0,.18);border-radius:18px;z-index:60}header .btn.solid,header .pill,header .cta{display:none}}
'''


def video_cards(cls):
    out = []
    for v in VIDEOS:
        out.append(f'<button class="{cls}" data-video="{A}{e(v["video"])}"><img src="{A}{e(v["muqova"])}" alt="" loading="lazy">'
                   f'<span class="play">▶</span><b>{e(v["sarlavha"])}</b><small>{e(v.get("izoh", ""))}</small></button>')
    return '\n'.join(out)


# ======================================================================================
# VARIANT 1 — ELITA (premium editorial)
# ======================================================================================
def elita():
    css = COMMON_CSS + '''
:root{--bg:#F6F1E8;--paper:#FBF8F2;--ink:#10203A;--ink2:#1E3354;--gold:#B8893B;--muted:#5D6677;--line:#E2D8C6;--serif:"Fraunces",Georgia,serif;--sans:"Inter",system-ui,sans-serif}
body{background:var(--bg);color:var(--ink);font:16px/1.65 var(--sans)}
.wrap{max-width:1180px;margin:0 auto;padding:0 28px}
.util{background:var(--ink);color:#D9DFEA;font-size:13px}.util .wrap{display:flex;justify-content:space-between;gap:16px;padding-top:8px;padding-bottom:8px}
.util a{color:#F1D9A8;text-decoration:none}
header{position:sticky;top:0;z-index:50;background:rgba(246,241,232,.94);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
header .wrap{display:flex;align-items:center;justify-content:space-between;height:78px;position:relative}
.logo{display:flex;align-items:center;gap:12px;text-decoration:none}.logo img{width:44px;height:44px;border-radius:10px}
.logo b{font:800 20px var(--serif);letter-spacing:.04em;display:block;line-height:1}.logo small{font-size:11px;letter-spacing:.22em;text-transform:uppercase;color:var(--muted)}
.navlinks{display:flex;gap:26px;background:var(--bg)}.navlinks a{text-decoration:none;font-weight:500;font-size:14.5px}.navlinks a:hover{color:var(--gold)}
.btn{display:inline-flex;align-items:center;gap:8px;padding:13px 22px;border-radius:2px;font-weight:600;text-decoration:none;font-size:15px;border:1px solid var(--ink)}
.btn.solid{background:var(--ink);color:#fff}.btn.solid:hover{background:var(--gold);border-color:var(--gold)}
.btn.line:hover{background:var(--ink);color:#fff}
.menu-btn{background:none;border:1px solid var(--ink);padding:8px 12px;font:600 14px var(--sans)}
.kicker{font:600 12px var(--sans);letter-spacing:.24em;text-transform:uppercase;color:var(--gold)}
h1,h2,h3{font-family:var(--serif);font-weight:700;letter-spacing:-.01em;line-height:1.08}
h2{font-size:clamp(32px,4vw,52px);margin:12px 0 18px}
section{padding:96px 0}
.hero{padding:70px 0 90px}
.hero .wrap{display:grid;grid-template-columns:1.05fr .95fr;gap:56px;align-items:center}
.hero h1{font-size:clamp(42px,5.6vw,78px);margin:18px 0 22px}.hero h1 i{color:var(--gold)}
.hero p.lead{font-size:19px;color:var(--muted);max-width:520px}
.hero .cta{display:flex;gap:14px;flex-wrap:wrap;margin-top:30px}
.collage{position:relative;height:560px}
.collage img{position:absolute;object-fit:cover;box-shadow:0 30px 60px rgba(16,32,58,.18)}
.collage .c1{left:0;top:0;width:62%;height:72%}.collage .c2{right:0;top:12%;width:44%;height:50%;border:10px solid var(--paper)}
.collage .c3{left:20%;bottom:0;width:52%;height:40%;border:10px solid var(--paper)}
.seal{position:absolute;right:6%;bottom:6%;width:132px;height:132px;border-radius:50%;background:var(--ink);color:#F1D9A8;display:grid;place-items:center;text-align:center;font:700 13px/1.25 var(--serif);padding:14px;box-shadow:0 0 0 6px var(--bg),0 0 0 7px var(--gold)}
.seal b{display:block;font-size:30px}
.stats{background:var(--ink);color:#fff;padding:54px 0}.stats .wrap{display:grid;grid-template-columns:repeat(4,1fr);gap:24px}
.stats b{font:700 44px var(--serif);color:#F1D9A8;display:block}.stats span{color:#C7CFDC;font-size:14.5px}
.letter .wrap{display:grid;grid-template-columns:.85fr 1.15fr;gap:64px;align-items:center}
.letter figure{position:relative}.letter figure img{width:100%;aspect-ratio:4/5;object-fit:cover;object-position:50% 20%}
.letter figure figcaption{position:absolute;left:-18px;bottom:28px;background:var(--paper);padding:14px 18px;border-left:3px solid var(--gold);font-size:14px;box-shadow:0 18px 36px rgba(16,32,58,.15)}
.letter blockquote{font:500 clamp(24px,2.6vw,34px)/1.35 var(--serif);margin:22px 0}
.letter blockquote::before{content:"“";color:var(--gold);font-size:1.6em;line-height:0;vertical-align:-.35em;margin-right:4px}
.sign{font:italic 700 30px var(--serif);color:var(--gold)}.sign small{display:block;font:500 14px var(--sans);color:var(--muted);font-style:normal}
.facts{display:flex;gap:10px;flex-wrap:wrap;margin-top:22px}.facts span{border:1px solid var(--line);padding:7px 12px;font-size:13.5px;background:var(--paper)}
.pillars{display:grid;grid-template-columns:repeat(3,1fr);border-top:1px solid var(--ink);margin-top:40px}
.pillars article{padding:30px 28px 10px 0;border-right:1px solid var(--line)}.pillars article+article{padding-left:28px}.pillars article:last-child{border:0}
.pillars .n{font:700 54px var(--serif);color:var(--gold);line-height:1}
.pillars h3{font-size:26px;margin:14px 0 10px}.pillars p{color:var(--muted)}
.pillars ul{list-style:none;padding:0;margin-top:14px}.pillars li{padding:9px 0;border-top:1px solid var(--line);font-size:14.5px}
.levels{background:var(--paper)}.lv{display:grid;grid-template-columns:repeat(3,1fr);gap:26px;margin-top:40px}
.lv article{background:#fff;border:1px solid var(--line)}.lv img{width:100%;aspect-ratio:4/3;object-fit:cover}
.lv div{padding:24px}.lv small{color:var(--gold);font-weight:600;letter-spacing:.1em;text-transform:uppercase;font-size:12px}.lv h3{font-size:26px;margin:8px 0}
.lv p{color:var(--muted)}.lv b{display:inline-block;margin-top:14px;border-top:2px solid var(--gold);padding-top:8px;font-size:14px}
.feature{display:grid;grid-template-columns:1fr 1fr;gap:0;margin-top:40px;background:var(--ink);color:#fff}
.feature>div{padding:48px}.feature h3{font-size:34px;margin:12px 0}.feature p{color:#C7CFDC}
.feature .big{font:700 64px var(--serif);color:#F1D9A8;line-height:1}
.feature img{width:100%;height:100%;object-fit:cover;min-height:420px}
.feature.rev{direction:rtl}.feature.rev>*{direction:ltr}
.tg{display:grid;grid-template-columns:repeat(4,1fr);gap:22px;margin-top:40px}
.tc img{width:100%;aspect-ratio:4/5;object-fit:cover;object-position:50% 20%;filter:grayscale(1);transition:filter .5s}
.tc:hover img{filter:none}.tc h3{font-size:20px;margin:14px 0 2px}.tc p{color:var(--gold);font-weight:600;font-size:13.5px}.tc span{color:var(--muted);font-size:14px}
.masonry{columns:4 220px;column-gap:14px;margin-top:40px}.masonry figure{break-inside:avoid;margin:0 0 14px;position:relative}
.masonry figcaption{font-size:13px;color:var(--muted);padding:6px 0 2px}
.vcard{width:220px;position:relative;border:0;padding:0;background:#000;aspect-ratio:9/16;overflow:hidden;text-align:left;color:#fff;font:inherit}
.vcard img{width:100%;height:100%;object-fit:cover;opacity:.85}.vcard .play{position:absolute;top:12px;right:12px;width:38px;height:38px;border-radius:50%;background:#F1D9A8;color:var(--ink);display:grid;place-items:center;font-size:13px}
.vcard b{position:absolute;left:14px;right:14px;bottom:30px;font:700 17px var(--serif)}.vcard small{position:absolute;left:14px;bottom:12px;font-size:12px;opacity:.8}
.news{display:grid;grid-template-columns:1.3fr 1fr;gap:34px;margin-top:40px}
.news .lead-n img{width:100%;aspect-ratio:16/10;object-fit:cover}.news .lead-n h3{font-size:32px;margin:16px 0 8px}
.news ul{list-style:none;padding:0}.news li{display:grid;grid-template-columns:110px 1fr;gap:16px;padding:16px 0;border-top:1px solid var(--line)}
.news li img{width:110px;height:84px;object-fit:cover}.news li h4{font:700 18px/1.3 var(--serif)}.news time{font-size:12.5px;color:var(--gold);font-weight:600;letter-spacing:.06em;text-transform:uppercase}
.steps{display:grid;grid-template-columns:repeat(4,1fr);gap:0;margin-top:40px;counter-reset:s}
.steps div{padding:28px 24px;border-top:3px solid var(--ink);position:relative}.steps div::before{counter-increment:s;content:"0" counter(s);font:700 40px var(--serif);color:var(--gold);display:block}
.steps h3{font-size:22px;margin:6px 0}.steps p{color:var(--muted);font-size:14.5px}
.grant{margin-top:40px;border:1px solid var(--gold);padding:34px;display:flex;gap:30px;align-items:center;background:var(--paper)}.grant b{font:700 48px var(--serif);color:var(--gold);white-space:nowrap}
.perks{display:grid;grid-template-columns:repeat(3,1fr);gap:1px;background:var(--line);margin-top:40px;border:1px solid var(--line)}
.perks div{background:var(--bg);padding:26px}.perks i{font-style:normal;font-size:26px}.perks h3{font-size:19px;margin:10px 0 4px}.perks p{color:var(--muted);font-size:14.5px}
.contact{background:var(--ink);color:#fff}.contact .wrap{display:grid;grid-template-columns:1fr 1fr;gap:56px}
.contact h2{color:#fff}.contact p{color:#C7CFDC}.contact a.tel{font:700 40px var(--serif);color:#F1D9A8;text-decoration:none;display:block;margin:18px 0}
.contact form{background:var(--paper);color:var(--ink);padding:34px;display:grid;gap:12px}
.contact input,.contact select{font:inherit;padding:13px 14px;border:1px solid var(--line);background:#fff}
footer{background:#0B1628;color:#93A0B5;font-size:14px;padding:30px 0}footer .wrap{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
@media (max-width:980px){.hero .wrap,.letter .wrap,.news,.contact .wrap,.feature{grid-template-columns:1fr}.collage{height:420px}.stats .wrap,.tg{grid-template-columns:1fr 1fr}
.pillars,.lv,.steps,.perks{grid-template-columns:1fr}.pillars article,.pillars article+article{padding:24px 0;border-right:0;border-bottom:1px solid var(--line)}.feature.rev{direction:ltr}.feature>div{padding:32px}
.letter figure figcaption{left:12px}.logo small{display:none}.util .wrap{flex-direction:column;gap:2px}.grant{flex-direction:column;align-items:flex-start}section{padding:70px 0}}
'''
    teachers = ''.join(f'<article class="tc"><img src="{tphoto(t)}" alt="{e(t["ism"])}" loading="lazy"><h3>{e(t["ism"])}</h3><p>{e(t["uz"]["lavozim"])}</p>'
                       f'<span>{e(t["uz"]["yutuq"])} · {e(t["uz"]["yutuq_izoh"])}</span></article>' for t in TEACHERS[:8])
    gal = ''.join(f'<figure><img src="{A}{e(photos(g)[0])}" alt="" loading="lazy"><figcaption>{e(g["sarlavha"])}</figcaption></figure>' for g in GALLERY)
    n0 = NEWS[0]
    news_rest = ''.join(f'<li><img src="{A}{e(photos(n)[0])}" alt="" loading="lazy"><div><time>{dt(n["sana"])}</time><h4>{e(n["sarlavha"])}</h4></div></li>' for n in NEWS[1:5] if photos(n))
    body = f'''
<div class="util"><div class="wrap"><span>2026–2027 o'quv yili: qabul ochiq · Pre-School va 1–8-sinflar</span><span><a href="{PHONE_T}">{PHONE}</a> · <a href="https://t.me/ZISaloqa">@ZISaloqa</a></span></div></div>
<header><div class="wrap"><a class="logo" href="#"><img src="{A}logo-256.jpg" alt=""><span><b>ZAFAR</b><small>International School</small></span></a>
<nav class="navlinks" id="nav">{''.join(f'<a href="{h}">{t}</a>' for h, t in NAV)}</nav>
<a class="btn solid" href="#qabul">Ariza qoldirish</a><button class="menu-btn" data-menu="nav">Menyu</button></div></header>

<section class="hero"><div class="wrap">
 <div><p class="kicker">Oltinko'l · IT va ingliz tili maktabi</p>
 <h1>Farzandingiz kod tilida ham, <i>English</i>da ham gapiradi.</h1>
 <p class="lead">Zafar International School — xalqaro ta'lim, milliy qadriyatlar asosida. Pre-School va 1–8-sinflar.</p>
 <div class="cta"><a class="btn solid" href="#qabul">Qabul tartibi</a><a class="btn line" href="{PHONE_T}">{PHONE}</a></div></div>
 <div class="collage"><img class="c1" src="{A}campus/oquvchilar.webp" alt=""><img class="c2" src="{A}campus/ingliz-darsi.webp" alt=""><img class="c3" src="{A}campus/it-xona-2.webp" alt="">
 <div class="seal"><span><b>TOP-10</b>IRN · respublika</span></div></div>
</div></section>

<div class="stats"><div class="wrap">{''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in STATS)}</div></div>

<section class="letter"><div class="wrap">
 <figure><img src="{A}founder/tv-speech.webp" alt="Zafar Ne'matov" style="aspect-ratio:4/5"><figcaption>O'zbekiston 24 efiridan · Nyu-York, 24.09.2025</figcaption></figure>
 <div><p class="kicker">Asoschi so'zi</p><h2>Har bir bola dunyo darajasidagi imkoniyatga loyiq.</h2>
 <blockquote>{QUOTE}</blockquote>
 <p class="sign">Zafar Ne'matov<small>Tadbirkor · Zafar International School asoschisi</small></p>
 <div class="facts"><span>📺 O'zbekiston 24 efirida</span><span>🇺🇸 Nyu-York · 2025</span><span>🤝 Vatandoshlar xalqaro biznes marafoni</span></div></div>
</div></section>

<section id="yonalish"><div class="wrap"><p class="kicker">Ta'lim falsafasi</p><h2>Uch ustun. Bitta kelajak.</h2>
<p style="max-width:640px;color:var(--muted)">Biz bolani faqat imtihonga emas, dunyo bilan erkin muloqot qilishga va texnologiya yaratishga tayyorlaymiz.</p>
<div class="pillars">{''.join(f'<article><div class="n">{n}</div><h3>{t}</h3><p>{d}</p><ul>{"".join(f"<li>{x}</li>" for x in li)}</ul></article>' for n, t, d, li in PILLARS)}</div></div></section>

<section class="levels"><div class="wrap"><p class="kicker">Sinflar</p><h2>Poydevordan yuqori sinflargacha</h2>
<div class="lv">{''.join(f'<article><img src="{img}" alt="" loading="lazy"><div><small>{a}</small><h3>{t}</h3><p>{d}</p><b>{f}</b></div></article>' for a, t, d, f, img in LEVELS)}</div></div></section>

<section id="sat-it"><div class="wrap"><p class="kicker">Xalqaro dasturlar</p><h2>SAT, AP va IT: dunyo universitetlariga yo'l</h2>
<div class="feature"><div><p class="kicker">SAT · AP</p><div class="big">800/800</div><h3>SAT Math mutaxassisi bilan</h3>
<p>Baxriddin Davlatmurodov: 100 o'quvchini SAT Math'da 700+ natijaga olib chiqqan, 200+ o'quvchining universitetlarga kirishiga yordam bergan.</p></div><img src="{A}photos/expert-bd.webp" alt="" loading="lazy"></div>
<div class="feature rev"><div><p class="kicker">IT yo'nalishi</p><div class="big">50+</div><h3>Kelajak kasblarini bugun o'rganamiz</h3>
<p>Xojimurod Bektemirov: 6 yillik tajriba, "One Million Prompters" TOP-100 da 6-o'rin, ASTRUM va IC3 sertifikatlari. Scratch'dan sun'iy intellektgacha.</p></div><img src="{A}photos/xojimurod.webp" alt="" loading="lazy" style="object-position:50% 15%"></div>
</div></section>

<section id="ustozlar" style="background:var(--paper)"><div class="wrap"><p class="kicker">Pedagogik jamoa</p><h2>Kuchli ustozlar, kuchli kelajak</h2><div class="tg">{teachers}</div></div></section>

<section id="hayot"><div class="wrap"><p class="kicker">Maktab hayoti</p><h2>Kadrlar va lavhalar</h2><div class="masonry">{gal}</div>
<h3 style="font-size:28px;margin:50px 0 18px">ZIS'da bir kun — videoda</h3><div class="row">{video_cards("vcard")}</div></div></section>

<section style="background:var(--paper)"><div class="wrap"><p class="kicker">Yangiliklar</p><h2>So'nggi voqealar</h2>
<div class="news"><article class="lead-n"><img src="{A}{e(photos(n0)[0])}" alt=""><time>{dt(n0["sana"])}</time><h3>{e(n0["sarlavha"])}</h3><p style="color:var(--muted)">{e(n0.get("matn", ""))[:260]}</p></article>
<ul>{news_rest}</ul></div></div></section>

<section id="qabul"><div class="wrap"><p class="kicker">Qabul 2026–2027</p><h2>Tanlov: sifatning boshlanishi</h2>
<div class="steps">{''.join(f'<div><h3>{a}</h3><p>{b}</p></div>' for a, b in STEPS)}</div>
<div class="grant"><b>100 mln</b><p>so'mlik «ZIS Iqtidor Granti»: o'rin uchun emas, ball uchun. 5–8-sinf o'quvchilari uchun 20% dan 100% gacha chegirma.</p></div>
<div class="perks">{''.join(f'<div><i>{i}</i><h3>{t}</h3><p>{d}</p></div>' for i, t, d in PERKS)}</div></div></section>

<section class="contact" id="aloqa"><div class="wrap"><div><p class="kicker">Aloqa</p><h2>Kelib, o'z ko'zingiz bilan ko'ring.</h2>
<p>"Yuz marta eshitgandan bir marta ko'rgan yaxshi." Maktab bilan tanishing.</p><a class="tel" href="{PHONE_T}">+998 {PHONE}</a><p>{ADDR}</p><p style="margin-top:12px">Telegram: @ZISaloqa</p></div>
<form onsubmit="return false"><h3 style="font-size:26px">Qabulga ariza</h3><input placeholder="Ota-ona ismi"><input placeholder="Telefon"><input placeholder="Farzand ismi"><select><option>Sinfni tanlang</option></select><button class="btn solid" type="button">Arizani yuborish</button><small style="color:var(--muted)">Test sahifa: forma ishlamaydi</small></form></div></section>
<footer><div class="wrap"><span>© 2026 ZIS. All rights reserved.</span><span>Developed by Master Xojimurod</span></div></footer>
'''
    return page('elita', 'Elita', css, body)


# ======================================================================================
# VARIANT 2 — BENTO (modern bright)
# ======================================================================================
def bento():
    css = COMMON_CSS + '''
:root{--bg:#F4F7F2;--ink:#0F2A24;--muted:#5B6A66;--mint:#D7F5DF;--lime:#E8F7A8;--sky:#DCEBFF;--peach:#FFE2D1;--lilac:#ECE3FF;--green:#1FA34A;--f:"Plus Jakarta Sans",system-ui,sans-serif}
body{background:var(--bg);color:var(--ink);font:16px/1.6 var(--f)}
.wrap{max-width:1240px;margin:0 auto;padding:0 20px}
header{position:sticky;top:12px;z-index:50;margin:12px auto 0;max-width:1240px;padding:0 20px}
header .bar{background:rgba(255,255,255,.85);backdrop-filter:blur(14px);border-radius:999px;display:flex;align-items:center;justify-content:space-between;padding:8px 10px 8px 16px;box-shadow:0 8px 30px rgba(15,42,36,.08);position:relative}
.logo{display:flex;align-items:center;gap:10px;font-weight:800;text-decoration:none}.logo img{width:36px;height:36px;border-radius:10px}
.navlinks{display:flex;gap:6px;background:#fff;border-radius:20px}.navlinks a{text-decoration:none;font-weight:600;font-size:14px;padding:8px 13px;border-radius:999px}.navlinks a:hover{background:var(--mint)}
.pill{display:inline-flex;align-items:center;gap:8px;background:var(--ink);color:#fff;text-decoration:none;font-weight:700;padding:11px 18px;border-radius:999px;font-size:14.5px;border:0}
.pill.light{background:#fff;color:var(--ink)}.pill.green{background:var(--green)}
.menu-btn{border:0;background:var(--mint);border-radius:999px;padding:10px 14px;font:700 14px var(--f)}
h1,h2,h3{letter-spacing:-.03em;line-height:1.05}
h2{font-size:clamp(30px,4vw,50px);margin:0 0 22px}
section{padding:34px 0}
.grid{display:grid;grid-template-columns:repeat(12,1fr);gap:14px}
.t{border-radius:30px;padding:26px;position:relative;overflow:hidden;background:#fff}
.t.mint{background:var(--mint)}.t.lime{background:var(--lime)}.t.sky{background:var(--sky)}.t.peach{background:var(--peach)}.t.lilac{background:var(--lilac)}.t.dark{background:var(--ink);color:#fff}
.t.photo{padding:0}.t.photo img,.t.photo video{width:100%;height:100%;object-fit:cover;position:absolute;inset:0}
.t .lbl{position:absolute;left:16px;bottom:16px;background:rgba(255,255,255,.9);border-radius:999px;padding:7px 13px;font-weight:700;font-size:13.5px}
.s12{grid-column:span 12}.s8{grid-column:span 8}.s7{grid-column:span 7}.s6{grid-column:span 6}.s5{grid-column:span 5}.s4{grid-column:span 4}.s3{grid-column:span 3}
.hero h1{font-size:clamp(40px,5.2vw,76px);font-weight:800}.hero h1 em{font-style:normal;background:linear-gradient(transparent 60%,var(--lime) 60%)}
.hero p{font-size:18px;color:var(--muted);max-width:560px;margin:16px 0 22px}
.big{font-size:52px;font-weight:800;letter-spacing:-.04em;line-height:1}.sub{color:var(--muted);font-weight:600;font-size:14.5px}
.t.dark .sub{color:#B7CBC4}
.chip{display:inline-block;background:rgba(15,42,36,.08);border-radius:999px;padding:6px 12px;font-weight:700;font-size:12.5px;margin:0 6px 6px 0}
.t.dark .chip{background:rgba(255,255,255,.12)}
.founder-t{display:grid;grid-template-columns:1.1fr 1fr;gap:0;padding:0}
.founder-t>div{padding:34px}.founder-t img{width:100%;height:100%;object-fit:cover}
.founder-t q{display:block;font-size:24px;font-weight:700;line-height:1.35;margin:16px 0}
.p-list{list-style:none;padding:0;margin-top:14px}.p-list li{padding:8px 0;border-top:1px solid rgba(15,42,36,.12);font-weight:600;font-size:14.5px}
.emoji{font-size:40px}
.tcard{width:250px;background:#fff;border-radius:26px;overflow:hidden}.tcard img{width:100%;aspect-ratio:4/5;object-fit:cover;object-position:50% 20%}
.tcard div{padding:16px}.tcard b{display:block;font-size:17px}.tcard span{color:var(--green);font-weight:700;font-size:13px}.tcard small{display:block;color:var(--muted)}
.vtile{width:200px;aspect-ratio:9/16;border-radius:24px;border:0;padding:0;overflow:hidden;position:relative;background:#000;color:#fff;text-align:left;font:inherit}
.vtile img{width:100%;height:100%;object-fit:cover}.vtile .play{position:absolute;top:12px;left:12px;background:#fff;color:var(--ink);border-radius:999px;padding:4px 10px;font-size:12px;font-weight:800}
.vtile b{position:absolute;left:12px;right:12px;bottom:28px;font-size:15px}.vtile small{position:absolute;left:12px;bottom:10px;font-size:12px;opacity:.85}
.news-t img{width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:20px;margin-bottom:14px}.news-t time{font-weight:700;color:var(--green);font-size:13px}.news-t h3{font-size:20px;margin-top:4px}
.gal{columns:5 200px;column-gap:14px}.gal img{border-radius:20px;margin-bottom:14px;width:100%}
.step{display:flex;gap:14px;align-items:flex-start}.step b{width:40px;height:40px;border-radius:12px;background:var(--ink);color:#fff;display:grid;place-items:center;flex:none}
.form{display:grid;gap:10px}.form input,.form select{font:inherit;padding:14px 16px;border-radius:16px;border:0;background:#fff}
footer{padding:40px 0 70px;color:var(--muted);font-size:14px;text-align:center}
@media (max-width:980px){.s8,.s7,.s6,.s5,.s4,.s3{grid-column:span 12}.founder-t{grid-template-columns:1fr}.founder-t img{aspect-ratio:16/10}}
@media (min-width:600px) and (max-width:980px){.s3,.s4{grid-column:span 6}}
'''
    teachers = ''.join(f'<article class="tcard"><img src="{tphoto(t)}" alt="{e(t["ism"])}" loading="lazy"><div><b>{e(t["ism"])}</b><span>{e(t["uz"]["yutuq"])} · {e(t["uz"]["yutuq_izoh"])}</span><small>{e(t["uz"]["lavozim"])}</small></div></article>' for t in TEACHERS)
    news = ''.join(f'<article class="t s4 news-t">' + (f'<img src="{A}{e(photos(n)[0])}" alt="" loading="lazy">' if photos(n) else '') +
                   f'<time>{dt(n["sana"])}</time><h3>{e(n["sarlavha"])}</h3></article>' for n in NEWS[:3])
    gal = ''.join(f'<img src="{A}{e(photos(g)[0])}" alt="" loading="lazy">' for g in GALLERY)
    colors = ['mint', 'sky', 'peach']
    body = f'''
<header><div class="bar"><a class="logo" href="#"><img src="{A}logo-256.jpg" alt="">ZAFAR</a>
<nav class="navlinks" id="nav">{''.join(f'<a href="{h}">{t}</a>' for h, t in NAV)}</nav>
<a class="pill" href="#qabul">Ariza →</a><button class="menu-btn" data-menu="nav">☰</button></div></header>

<section class="hero"><div class="wrap grid">
 <div class="t s7 lime" style="padding:40px"><span class="chip">2026–2027: qabul ochiq</span><h1>Farzandingiz <em>kod tilida</em> ham, English'da ham gapiradi.</h1>
 <p>IT va ingliz tiliga ixtisoslashgan xususiy maktab. Pre-School va 1–8-sinflar, Oltinko'l.</p>
 <a class="pill" href="#qabul">Qabul tartibi</a> <a class="pill light" href="{PHONE_T}">📞 {PHONE}</a></div>
 <div class="t s5 photo" style="min-height:420px"><video src="{A}videos/ochilish.mp4" poster="{A}videos/ochilish.webp" autoplay muted loop playsinline></video><span class="lbl">▶ Maktab ochilishi</span></div>
 <div class="t s3 dark"><div class="big">TOP-10</div><p class="sub">IRN imtihoni · respublikada 4-o'rin</p></div>
 <div class="t s3 sky"><div class="big">100 mln</div><p class="sub">so'mlik grant fondi</p></div>
 <div class="t s3 peach"><div class="big">6–18</div><p class="sub">yosh · Pre-School'dan 8-sinfgacha</p></div>
 <div class="t s3 photo" style="min-height:170px"><img src="{A}campus/it-xona.webp" alt=""><span class="lbl">💻 IT xona</span></div>
</div></section>

<section><div class="wrap grid">
 <div class="t s12 founder-t lilac"><div><span class="chip">Asoschimiz</span><h2 style="margin:10px 0 0">Zafar Ne'matov</h2><p class="sub">Tadbirkor · Zafar International School asoschisi</p>
 <q>{QUOTE}</q><span class="chip">📺 O'zbekiston 24 efirida</span><span class="chip">🇺🇸 Nyu-York · 2025</span><span class="chip">🤝 Vatandoshlar biznes marafoni</span></div>
 <img src="{A}founder/tv-speech.webp" alt="Zafar Ne'matov"></div>
</div></section>

<section id="yonalish"><div class="wrap"><h2>Uch ustun. Bitta kelajak.</h2><div class="grid">
 {''.join(f'<div class="t s4 {c}"><div class="emoji">{emo}</div><h3 style="font-size:26px;margin:10px 0 6px">{t}</h3><p class="sub">{d}</p><ul class="p-list">{"".join(f"<li>{x}</li>" for x in li)}</ul></div>' for (n, t, d, li), c, emo in zip(PILLARS, colors, ['💻', '🇬🇧', '🇺🇿']))}
</div></div></section>

<section><div class="wrap"><h2>Poydevordan yuqori sinflargacha</h2><div class="grid">
 {''.join(f'<div class="t s4 photo" style="min-height:360px"><img src="{img}" alt=""><div style="position:absolute;left:14px;right:14px;bottom:14px;background:#fff;border-radius:22px;padding:18px"><span class="chip">{a}</span><h3 style="font-size:22px">{t}</h3><p class="sub" style="margin-top:6px">{f}</p></div></div>' for a, t, d, f, img in LEVELS)}
</div></div></section>

<section id="sat-it"><div class="wrap grid">
 <div class="t s6 dark" style="padding:34px"><span class="chip">SAT · AP</span><div class="big" style="font-size:72px;margin:10px 0">800<span style="font-size:30px">/800</span></div><h3 style="font-size:26px">SAT Math mutaxassisi Baxriddin Davlatmurodov</h3><p class="sub" style="margin-top:8px">100 o'quvchi SAT Math'da 700+ · 200+ o'quvchi universitetlarda</p></div>
 <div class="t s6 mint" style="padding:34px"><span class="chip">IT yo'nalishi</span><div class="big" style="font-size:72px;margin:10px 0">TOP</div><h3 style="font-size:26px">Xojimurod Bektemirov — IT yo'nalishi rahbari</h3><p class="sub" style="margin-top:8px">One Million Prompters · 6-o'rin · ASTRUM, IC3 · 50+ loyiha</p></div>
</div></section>

<section id="ustozlar"><div class="wrap"><h2>Kuchli ustozlar</h2><div class="row">{teachers}</div></div></section>

<section><div class="wrap grid">
 <div class="t s12 peach"><h2 style="margin-bottom:16px">08:25 dan 16:00 gacha</h2><div class="grid">{''.join(f'<div class="t s2" style="grid-column:span 2;background:#fff;padding:18px"><b style="font-size:22px">{a}</b><p style="font-weight:700;margin-top:6px">{t}</p><p class="sub">{d}</p></div>' for a, t, d in DAY)}</div></div>
</div></section>

<section id="hayot"><div class="wrap"><h2>Maktab hayoti</h2><div class="gal">{gal}</div>
<h3 style="font-size:26px;margin:26px 0 14px">Videolar</h3><div class="row">{video_cards("vtile")}</div></div></section>

<section><div class="wrap"><h2>Yangiliklar</h2><div class="grid">{news}</div></div></section>

<section id="qabul"><div class="wrap grid">
 <div class="t s7 sky" style="padding:34px"><h2>Qabul: 4 qadam</h2><div style="display:grid;gap:16px">{''.join(f'<div class="step"><b>{i}</b><div><h3 style="font-size:19px">{a}</h3><p class="sub">{b}</p></div></div>' for i, (a, b) in enumerate(STEPS, 1))}</div></div>
 <div class="t s5 lime" style="padding:34px"><div class="big" style="font-size:64px">100 mln</div><p style="font-weight:700;margin:10px 0">so'mlik «ZIS Iqtidor Granti»</p><p class="sub">O'rin uchun emas, ball uchun. 5–8-sinflar, 20%–100% chegirma.</p></div>
 {''.join(f'<div class="t s4" style="display:flex;gap:14px;align-items:center"><span style="font-size:30px">{i}</span><div><b>{t}</b><p class="sub">{d}</p></div></div>' for i, t, d in PERKS)}
</div></section>

<section id="aloqa"><div class="wrap grid">
 <div class="t s6 dark" style="padding:40px"><h2>Kelib, o'z ko'zingiz bilan ko'ring.</h2><a href="{PHONE_T}" style="font-size:40px;font-weight:800;text-decoration:none;display:block;margin:10px 0">+998 {PHONE}</a><p class="sub">{ADDR}</p><p style="margin-top:16px"><a class="pill light" href="https://t.me/ZISaloqa">Telegram @ZISaloqa</a></p></div>
 <form class="t s6 mint form" onsubmit="return false"><h3 style="font-size:26px">Qabulga ariza</h3><input placeholder="Ota-ona ismi"><input placeholder="Telefon"><input placeholder="Farzand ismi"><select><option>Sinfni tanlang</option></select><button class="pill green" type="button">Arizani yuborish →</button><small class="sub">Test sahifa: forma ishlamaydi</small></form>
</div></section>
<footer>© 2026 ZIS. All rights reserved. · Developed by Master Xojimurod</footer>
'''
    return page('bento', 'Bento', css, body)


# ======================================================================================
# VARIANT 3 — KINO (cinematic, video-first, dark)
# ======================================================================================
def kino():
    css = COMMON_CSS + '''
:root{--bg:#07110F;--bg2:#0D1B18;--ink:#F2F5F0;--muted:#9FB3AC;--acc:#7CF29A;--d:"Anton",Impact,sans-serif;--f:"Inter",system-ui,sans-serif}
body{background:var(--bg);color:var(--ink);font:16px/1.6 var(--f)}
.wrap{max-width:1280px;margin:0 auto;padding:0 28px}
header{position:fixed;top:0;left:0;right:0;z-index:50;mix-blend-mode:normal;background:linear-gradient(rgba(7,17,15,.85),transparent)}
header .wrap{display:flex;justify-content:space-between;align-items:center;height:76px;position:relative}
.logo{font:400 26px var(--d);letter-spacing:.06em;text-decoration:none}
.navlinks{display:flex;gap:24px;background:var(--bg)}.navlinks a{text-decoration:none;font-weight:600;font-size:13.5px;text-transform:uppercase;letter-spacing:.12em;color:var(--muted)}.navlinks a:hover{color:var(--acc)}
.cta{display:inline-flex;align-items:center;gap:10px;background:var(--acc);color:#05140f;font-weight:800;text-decoration:none;padding:13px 20px;border-radius:999px;font-size:14.5px;border:0}
.cta.ghost{background:transparent;color:var(--ink);border:1.5px solid rgba(255,255,255,.4)}
.menu-btn{background:none;border:1.5px solid rgba(255,255,255,.4);color:#fff;border-radius:999px;padding:8px 14px;font:700 13px var(--f)}
.d{font-family:var(--d);font-weight:400;text-transform:uppercase;letter-spacing:.01em;line-height:.92}
h2.d{font-size:clamp(46px,7vw,110px)}
.k{font:700 12.5px var(--f);letter-spacing:.3em;text-transform:uppercase;color:var(--acc)}
section{padding:110px 0}
.hero{position:relative;height:100vh;min-height:640px;display:flex;align-items:flex-end;padding:0 0 70px;overflow:hidden}
.hero video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(.55) saturate(1.1)}
.hero::after{content:"";position:absolute;inset:0;background:linear-gradient(0deg,var(--bg) 2%,transparent 55%),linear-gradient(90deg,rgba(7,17,15,.7),transparent 60%)}
.hero .wrap{position:relative;z-index:2;width:100%}
.hero h1{font-size:clamp(58px,10.5vw,170px)}.hero h1 span{color:var(--acc)}
.hero p{max-width:520px;color:#D4DED9;font-size:18px;margin:18px 0 26px}
.scroll{position:absolute;right:28px;bottom:70px;z-index:2;writing-mode:vertical-rl;font:700 12px var(--f);letter-spacing:.3em;color:var(--muted)}
.marquee{overflow:hidden;border-block:1px solid rgba(255,255,255,.12);padding:18px 0;white-space:nowrap}
.marquee div{display:inline-block;animation:mq 30s linear infinite;font:400 34px var(--d);letter-spacing:.04em;color:var(--muted)}.marquee b{color:var(--acc);font-weight:400;margin:0 18px}
@keyframes mq{to{transform:translateX(-50%)}}
.chapter{display:grid;grid-template-columns:1fr 1fr;gap:60px;align-items:center}
.chapter .frame{position:relative;border-radius:6px;overflow:hidden}
.chapter .frame img{width:100%;aspect-ratio:16/10;object-fit:cover}
.chapter .frame span{position:absolute;top:14px;left:14px;background:#e5484d;color:#fff;font:800 11.5px var(--f);letter-spacing:.14em;padding:6px 10px;border-radius:4px}
.chapter q{display:block;font:600 clamp(22px,2.4vw,30px)/1.4 var(--f);margin:22px 0;color:#fff}
.chapter q::before{content:"— ";color:var(--acc)}
.nums{display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid rgba(255,255,255,.12)}
.nums div{padding:34px 20px 0 0}.nums b{font:400 clamp(54px,6vw,92px) var(--d);color:var(--acc);line-height:1}.nums span{display:block;color:var(--muted);max-width:220px}
.hscroll>*{flex:none}
.hscroll{display:flex;gap:18px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding:0 28px 10px}.hscroll::-webkit-scrollbar{display:none}
.panel{flex:0 0 min(78vw,520px);scroll-snap-align:start;background:var(--bg2);border-radius:6px;overflow:hidden;position:relative}
.panel img{width:100%;aspect-ratio:4/3;object-fit:cover;filter:saturate(.9)}
.panel div{padding:26px}.panel .n{font:400 70px var(--d);color:rgba(124,242,154,.25);position:absolute;top:10px;right:20px}
.panel h3{font:400 40px var(--d);text-transform:uppercase}.panel p{color:var(--muted)}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:40px}
.duo article{position:relative;border-radius:6px;overflow:hidden;min-height:520px;display:flex;align-items:flex-end}
.duo img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 20%;filter:brightness(.55)}
.duo div{position:relative;padding:32px}.duo b{font:400 92px var(--d);color:var(--acc);line-height:.9;display:block}.duo h3{font:400 34px var(--d);text-transform:uppercase}.duo p{color:#D4DED9}
.tcard{flex:0 0 280px;scroll-snap-align:start;position:relative;border-radius:6px;overflow:hidden;aspect-ratio:3/4}
.tcard img{width:100%;height:100%;object-fit:cover;object-position:50% 20%;filter:grayscale(.3) brightness(.85);transition:filter .4s,transform .6s}
.tcard:hover img{filter:none;transform:scale(1.04)}
.tcard div{position:absolute;left:0;right:0;bottom:0;padding:20px;background:linear-gradient(transparent,rgba(7,17,15,.95))}
.tcard b{font:400 30px var(--d);color:var(--acc);display:block}.tcard h3{font-size:17px}.tcard small{color:var(--muted)}
.reel{width:240px;aspect-ratio:9/16;border-radius:6px;border:0;padding:0;overflow:hidden;position:relative;background:#000;color:#fff;text-align:left;font:inherit}
.reel img{width:100%;height:100%;object-fit:cover;transition:transform .5s}.reel:hover img{transform:scale(1.05)}
.reel .play{position:absolute;inset:auto auto 50% 50%;transform:translate(-50%,50%);width:58px;height:58px;border-radius:50%;background:rgba(124,242,154,.9);color:#05140f;display:grid;place-items:center;font-size:18px}
.reel b{position:absolute;left:14px;right:14px;bottom:30px;font:400 24px var(--d);text-transform:uppercase}.reel small{position:absolute;left:14px;bottom:12px;color:var(--muted);font-size:12px}
.mosaic{display:grid;grid-template-columns:repeat(4,1fr);grid-auto-rows:200px;gap:10px;margin-top:40px}
.mosaic img{width:100%;height:100%;object-fit:cover;border-radius:4px}.mosaic img:nth-child(1){grid-column:span 2;grid-row:span 2}.mosaic img:nth-child(6){grid-row:span 2}
.newsl{margin-top:40px;border-top:1px solid rgba(255,255,255,.12)}
.newsl a{display:grid;grid-template-columns:140px 1fr 160px;gap:24px;align-items:center;padding:22px 0;border-bottom:1px solid rgba(255,255,255,.12);text-decoration:none}
.newsl time{color:var(--acc);font-weight:700;font-size:13px;letter-spacing:.08em}.newsl h3{font:400 30px var(--d);text-transform:uppercase}
.newsl img{width:160px;height:100px;object-fit:cover;border-radius:4px;filter:grayscale(.4)}.newsl a:hover img{filter:none}
.steps{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin-top:40px}
.steps div{border-top:2px solid var(--acc);padding-top:18px}.steps b{font:400 56px var(--d);color:rgba(255,255,255,.2)}.steps h3{font:400 30px var(--d);text-transform:uppercase}.steps p{color:var(--muted)}
.end{position:relative;overflow:hidden;text-align:center;padding:140px 0}
.end img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(.3)}
.end .wrap{position:relative}.end a.tel{font:400 clamp(48px,8vw,120px) var(--d);color:var(--acc);text-decoration:none;display:block;margin:20px 0}
footer{padding:30px 0;color:var(--muted);font-size:14px;text-align:center;border-top:1px solid rgba(255,255,255,.1)}
@media (max-width:900px){.chapter,.duo{grid-template-columns:1fr}.nums,.steps{grid-template-columns:1fr 1fr}.mosaic{grid-template-columns:1fr 1fr}.newsl a{grid-template-columns:1fr}.newsl img{width:100%;height:160px}.scroll{display:none}}
'''
    panels = ''.join(f'<article class="panel"><img src="{img}" alt="" loading="lazy"><span class="n">{n}</span><div><p class="k">{a}</p><h3>{t}</h3><p>{d}</p></div></article>'
                     for n, (a, t, d, f, img) in zip(['01', '02', '03'], LEVELS))
    pillars = ''.join(f'<article class="panel"><img src="{img}" alt="" loading="lazy"><span class="n">{n}</span><div><h3>{t}</h3><p>{d}</p></div></article>'
                      for (n, t, d, li), img in zip(PILLARS, [A + 'campus/it-xona-2.webp', A + 'campus/ingliz-darsi.webp', A + 'campus/bayroq.webp']))
    teachers = ''.join(f'<article class="tcard"><img src="{tphoto(t)}" alt="{e(t["ism"])}" loading="lazy"><div><b>{e(t["uz"]["yutuq"])}</b><h3>{e(t["ism"])}</h3><small>{e(t["uz"]["lavozim"])}</small></div></article>' for t in TEACHERS)
    mosaic = ''.join(f'<img src="{A}{e(photos(g)[0])}" alt="" loading="lazy">' for g in GALLERY[:8])
    news = ''.join(f'<a href="{e(n.get("havola") or TG)}" target="_blank" rel="noopener"><time>{dt(n["sana"])}</time><h3>{e(n["sarlavha"])}</h3>' +
                   (f'<img src="{A}{e(photos(n)[0])}" alt="" loading="lazy">' if photos(n) else '<span></span>') + '</a>' for n in NEWS[:5])
    words = ' '.join(f'{w}<b>●</b>' for w in ['IT', 'English', 'SAT', 'AP', 'Python', "Sun'iy intellekt", 'Olimpiada', 'Grant', 'Pre-School'])
    body = f'''
<header><div class="wrap"><a class="logo" href="#">ZAFAR</a><nav class="navlinks" id="nav">{''.join(f'<a href="{h}">{t}</a>' for h, t in NAV)}</nav>
<a class="cta" href="#qabul">Ariza</a><button class="menu-btn" data-menu="nav">Menyu</button></div></header>

<section class="hero"><video src="{A}videos/ochilish.mp4" poster="{A}videos/ochilish.webp" autoplay muted loop playsinline></video>
<div class="wrap"><p class="k">Zafar International School · Oltinko'l</p>
<h1 class="d">Kod tilida.<br><span>English</span>da.<br>O'zbekcha qalb bilan.</h1>
<p>IT va ingliz tiliga ixtisoslashgan xususiy maktab. Pre-School va 1–8-sinflar. 2026–2027 o'quv yiliga qabul ochiq.</p>
<a class="cta" href="#qabul">Qabul tartibi →</a> <a class="cta ghost" data-video="{A}videos/ochilish.mp4" href="javascript:void 0">▶ Videoni ko'rish</a></div><span class="scroll">Pastga suring ↓</span></section>

<div class="marquee"><div>{words} {words}</div></div>

<section><div class="wrap chapter">
 <div class="frame"><img src="{A}founder/tv-speech.webp" alt="Zafar Ne'matov"><span>● EFIRDAN · NYU-YORK</span></div>
 <div><p class="k">1-bob · Asoschi</p><h2 class="d" style="font-size:clamp(46px,6vw,96px)">Zafar<br>Ne'matov</h2><q>{QUOTE}</q><p style="color:var(--muted)">Tadbirkor, Zafar International School asoschisi. O'zbekiston 24 efirida, Vatandoshlar xalqaro biznes marafonida, Nyu-York, 2025.</p></div>
</div></section>

<section style="padding-top:0"><div class="wrap"><p class="k">2-bob · Natijalar</p><h2 class="d">Birinchi yilning o'zidayoq</h2>
<div class="nums">{''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in STATS)}</div></div></section>

<section id="yonalish" style="padding-top:0"><div class="wrap"><p class="k">3-bob · Yo'nalishlar</p><h2 class="d" style="margin-bottom:36px">Uch ustun</h2></div><div class="hscroll">{pillars}{panels}</div></section>

<section id="sat-it" style="padding-top:0"><div class="wrap"><p class="k">4-bob · Xalqaro dasturlar</p><h2 class="d">SAT · AP · IT</h2>
<div class="duo"><article><img src="{A}photos/expert-bd.webp" alt=""><div><b>800/800</b><h3>SAT Math</h3><p>Baxriddin Davlatmurodov · 100 o'quvchi 700+ natijada</p></div></article>
<article><img src="{A}photos/xojimurod.webp" alt=""><div><b>50+</b><h3>IT loyihalar</h3><p>Xojimurod Bektemirov · One Million Prompters · 6-o'rin</p></div></article></div></div></section>

<section id="ustozlar" style="padding-top:0"><div class="wrap"><p class="k">5-bob · Ustozlar</p><h2 class="d" style="margin-bottom:36px">Kuchli ustozlar</h2></div><div class="hscroll">{teachers}</div></section>

<section id="hayot" style="padding-top:0"><div class="wrap"><p class="k">6-bob · Videolar</p><h2 class="d" style="margin-bottom:36px">ZIS'da bir kun</h2></div>
<div class="hscroll">{video_cards("reel")}</div>
<div class="wrap"><div class="mosaic">{mosaic}</div></div></section>

<section style="padding-top:0"><div class="wrap"><p class="k">7-bob · Yangiliklar</p><h2 class="d">Sahna ortidan</h2><div class="newsl">{news}</div></div></section>

<section id="qabul" style="padding-top:0"><div class="wrap"><p class="k">8-bob · Qabul</p><h2 class="d">4 qadam</h2>
<div class="steps">{''.join(f'<div><b>0{i}</b><h3>{a}</h3><p>{b}</p></div>' for i, (a, b) in enumerate(STEPS, 1))}</div>
<p style="margin-top:40px;font-size:20px;max-width:760px"><span style="color:var(--acc);font:400 44px var(--d)">100 MLN</span> so'mlik «ZIS Iqtidor Granti» — o'rin uchun emas, ball uchun. 5–8-sinflar uchun 20%–100% chegirma.</p></div></section>

<section class="end" id="aloqa"><img src="{A}campus/kirish.webp" alt=""><div class="wrap"><p class="k">Final · Aloqa</p><h2 class="d">Kelib, o'z ko'zingiz bilan ko'ring</h2>
<a class="tel" href="{PHONE_T}">{PHONE}</a><p style="color:#D4DED9">{ADDR}</p><p style="margin-top:22px"><a class="cta" href="https://t.me/ZISaloqa">Telegram @ZISaloqa</a> <a class="cta ghost" href="{IG}">Instagram</a></p></div></section>
<footer>© 2026 ZIS. All rights reserved. · Developed by Master Xojimurod</footer>
'''
    return page('kino', 'Kino', css, body)


JS = r'''(function(){
  const m=document.getElementById('vmodal'), v=document.getElementById('vplayer');
  document.addEventListener('click',function(ev){
    const t=ev.target.closest('[data-video]'); if(t){ev.preventDefault(); v.src=t.dataset.video; m.showModal(); v.play().catch(function(){});}
    const b=ev.target.closest('[data-menu]'); if(b){document.getElementById(b.dataset.menu).classList.toggle('open');}
    if(ev.target.closest('.navlinks a')){document.querySelectorAll('.navlinks').forEach(function(n){n.classList.remove('open')});}
  });
  document.getElementById('vclose').onclick=function(){m.close()};
  m.addEventListener('click',function(ev){if(ev.target===m)m.close()});
  m.addEventListener('close',function(){v.pause();v.removeAttribute('src');v.load()});
})();
'''

INDEX = '''<!doctype html><html lang="uz"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>ZIS sayt variantlari</title><link rel="icon" href="../assets/logo-256.jpg">
<style>body{margin:0;font:16px/1.6 system-ui,sans-serif;background:#0E3D38;color:#fff;padding:40px 20px}main{max-width:1100px;margin:0 auto}h1{font-size:34px;margin:0 0 6px}p{color:#B9D3CB}
.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:18px;margin-top:26px}a.c{display:block;background:#fff;color:#14213D;text-decoration:none;border-radius:18px;overflow:hidden}
a.c img{width:100%;aspect-ratio:16/10;object-fit:cover;object-position:top}a.c div{padding:16px 18px}a.c b{font-size:20px}a.c span{display:block;color:#5A6478;font-size:14.5px}
.cur{border:2px dashed #8BE89A;background:transparent!important;color:#fff!important}.cur span{color:#B9D3CB!important}</style></head>
<body><main><h1>ZIS sayt variantlari</h1><p>Har birini oching, oxirigacha ko'rib chiqing. Barcha matn va rasmlar saytdagi haqiqiy ma'lumotlardan. Test sahifalar: formalar ishlamaydi.</p>
<div class="g">
<a class="c" href="1-elita.html"><img src="shot-elita.jpg" alt=""><div><b>1 · Elita</b><span>Nufuzli xalqaro maktab uslubi: fil suyagi fon, to'q ko'k va oltin, serifli sarlavhalar, "asoschi maktubi".</span></div></a>
<a class="c" href="2-bento.html"><img src="shot-bento.jpg" alt=""><div><b>2 · Bento</b><span>Zamonaviy va yorqin: rangli kartalar to'ri, bosh sahifada jonli video, yumaloq shakllar.</span></div></a>
<a class="c" href="3-kino.html"><img src="shot-kino.jpg" alt=""><div><b>3 · Kino</b><span>Video birinchi: butun ekranli fon videosi, ulkan harflar, "boblar" bo'yicha hikoya, gorizontal suriladigan bo'limlar.</span></div></a>
<a class="c cur" href="../"><div><b>Hozirgi sayt</b><span>Solishtirish uchun: zafar-school.uz</span></div></a>
</div></main></body></html>'''


def translit(htm):
    """Same improved Uzbek alphabet as the real site (text nodes only)."""
    soup = BeautifulSoup(htm, 'html.parser')
    for node in list(soup.find_all(string=True)):
        if isinstance(node, Comment) or node.parent.name in ('style', 'script'):
            continue
        new = to_new_alphabet(str(node))
        if new != str(node):
            node.replace_with(NavigableString(new))
    for el in soup.find_all(True):
        for a in ('alt', 'placeholder', 'aria-label', 'title'):
            if el.has_attr(a):
                el[a] = to_new_alphabet(el[a])
    return '<!doctype html>\n' + str(soup).replace('<!DOCTYPE html>', '').lstrip()


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (('1-elita.html', elita), ('2-bento.html', bento), ('3-kino.html', kino)):
        open(os.path.join(OUT, name), 'w', encoding='utf-8').write(translit(fn()))
        print('public/variantlar/' + name)
    open(os.path.join(OUT, 'v.js'), 'w').write(JS)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(INDEX)
