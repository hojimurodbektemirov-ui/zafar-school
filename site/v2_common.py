"""Shared content, icons, JS and helpers for the site variants (public/variantlar/).
All text comes from the real site and the panel JSON files; nothing is invented."""
import json, os, html, sys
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


def tphoto(t):
    p = os.path.join(PUB, 'assets', 'teachers', 'p', t['rasm'])
    return A + ('teachers/p/' if os.path.exists(p) else 'teachers/') + t['rasm']


def nphoto(n):
    pics = [p for p in (n.get('rasmlar') or []) if p]
    r = n.get('rasm') or (pics[0] if pics else '')
    return (A + r) if r else ''


MONTHS = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr']


def dt(iso):
    y, m, d = (int(v) for v in iso.split('-'))
    return f'{d}-{MONTHS[m - 1]}, {y}'


def short(s, n=150):
    s = ' '.join(str(s).split())
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + '…'


TEACHERS = load('ustozlar.json')
NEWS = sorted([n for n in load('yangiliklar.json') if not n.get('yashirin')], key=lambda n: n['sana'], reverse=True)[:6]
GALLERY = load('galereya.json')[:10]
VIDEOS = load('videolar.json')[:8]

PHONE, PHONE_T = '78 113 77 73', 'tel:+998781137773'
STREET = "Oltinko'l t., Chinobod ko'chasi, 7"
LANDMARK = "mo'ljal: Pochta binosi"
MAP = 'https://yandex.uz/maps/org/zafar_international_school/184743663201'
TG, TGA, IG, YT = ('https://t.me/zafar_international_school', 'https://t.me/ZISaloqa',
                   'https://www.instagram.com/zafar_international_school', 'https://youtube.com/@zafar_school')
QUOTE = "Bu boshlanishi. Xudo xohlasa, maktabimiz o'quvchilari endi dunyo olimpiadalarida ishtirok etishadi."

PILLARS = [
    ('IT va informatika', "Kompyuter sinfida amaliy darslar: bola texnologiyadan foydalanibgina qolmay, uni o'zi yaratishni o'rganadi.",
     ["Scratch va robototexnika", "Python va veb-sayt", "Sun'iy intellekt bilan loyihalar", "IC3 Digital Literacy sertifikati"], A + 'campus/it-xona.webp'),
    ('Ingliz tili', "Ingliz tilini shunchaki o'rganmaydi, uni amalda ishlatadi. Pre-School'dan boshlab har kuni.",
     ['IELTS 7.5 natijali instructor', 'Speaking va Listening klublari', 'SAT va AP imtihonlariga tayyorlov', "ADChTI bilan hamkorlik memorandumi"], A + 'campus/ingliz-darsi.webp'),
    ('Ildiz va tarbiya', "Dunyo tillarini o'rgatamiz, lekin ildizi ona tilida ekanini unutmaymiz.",
     ['Ona tili, adabiyot va tarix', "Davlat dasturi to'liq", "Odob, mehr va mustaqil fikrlash", 'Rus tili barcha sinflarda'], A + 'campus/sinfxona.webp'),
]

LEVELS = [
    {'key': 'pre', 'age': '6 yosh', 'grades': '0-sinf', 'name': 'Pre-School', 'grade': 'Pre-School (0-sinf)',
     'text': "Bir yilda bola 1-sinf davlat dasturini tugatadi va kuchli ingliz tili bilimiga ega bo'ladi.",
     'facts': ['18 bola guruhda', "Har kuni ingliz tili", "O'yin orqali mantiq va hisob"],
     'entry': "Test yo'q: ota-ona va bola bilan psixologik suhbat.", 'img': A + 'campus/doska.webp'},
    {'key': 'boshl', 'age': '7–10 yosh', 'grades': '1–4-sinflar', 'name': "Boshlang'ich ta'lim", 'grade': '1-sinf',
     'text': "Tayyor javob berilmaydi: bola o'zi izlanadi, o'zi topadi va amalda sinab ko'radi.",
     'facts': ['22 yillik tajribali ustozlar', 'Ingliz va rus tili barcha uchun', 'Kompyuter sinfi, sanʼat, gimnastika'],
     'entry': "1-sinf: to'g'ridan-to'g'ri suhbat. 2–4-sinflar: akademik test (3 ta imkoniyat) va suhbat.", 'img': A + 'campus/sinfxona.webp'},
    {'key': 'yuqori', 'age': '11–14 yosh', 'grades': '5–8-sinflar', 'name': 'Yuqori sinflar', 'grade': '5-sinf',
     'text': "IT, matematika va ingliz tili chuqurlashtiriladi. Olimpiadalar, Zakovat, sayohatlar.",
     'facts': ["20%–100% grant chegirmasi", 'SAT va AP yo\'li', 'IRN olimpiadasiga tayyorgarlik'],
     'entry': "Akademik test (3 ta imkoniyat) va psixologik suhbat. Grant uchun alohida tanlov.", 'img': A + 'campus/it-xona-2.webp'},
]

WINS = [
    ('olimp', 'TOP-10', "IRN imtihonida respublika bo'yicha 4-o'rin",
     "IRON olimpiadasi tashkilotchilari maktabga tashrif buyurib, g'oliblarni shaxsan taqdirladi va maktabga maxsus sovrin topshirdi.", 'noyabr 2026', A + 'photos/irn-sovrin.webp'),
    ('grant', '12', "grant g'olibi", "Bosh grant: 8-sinf o'quvchisi, 85,61 ball, o'qish butunlay bepul.", 'ZIS Iqtidor Granti', A + 'campus/sertifikatlar.webp'),
    ('grant', '284', 'nomzod test topshirdi', "\"ZIS Iqtidor Granti\"ga 400 dan ortiq o'quvchi ro'yxatdan o'tdi.", 'ZIS Iqtidor Granti', ''),
    ('olimp', '50+', "o'quvchi IRN olimpiadasida", "Olimpiada uchun barcha adabiyotlar olib kelinib, maxsus tayyorgarlik o'tkazildi.", 'oktabr 2026', A + 'photos/olimpiada-jamoa.webp'),
    ('hamkor', 'ADChTI', 'hamkorlik memorandumi', "Andijon davlat chet tillari instituti bilan ingliz tili ta'limi sifatini oshirish bo'yicha rasmiy hamkorlik.", 'hamkorlik', ''),
    ('hamkor', '🇨🇦', 'Kanadalik professor', "Mr. Louis Schilder o'quvchilar bilan ingliz tilida erkin suhbat qurdi.", 'mehmon', ''),
    ('olimp', '3-o\'rin', 'Xalqaro gimnastika', "Samarqanddagi musobaqada 1-sinf o'quvchimiz 3-o'rinni egalladi.", 'sport', A + 'photos/gimnastika.webp'),
]
WIN_TABS = [('all', 'Barchasi'), ('olimp', 'Olimpiada va sport'), ('grant', 'Grant'), ('hamkor', 'Hamkorlik')]

DAY = [('08:25', 'Nonushta', 'Maktabda issiq nonushta 08:25 gacha ochiq.'), ('08:30', 'Darslar boshlanadi', "Interfaol metodlar, o'yinli ta'lim, amaliyot."),
       ('IT', 'Kompyuter sinfi', 'Informatika va IT: mantiq, algoritm, loyiha.'), ('13:00', 'Tushlik', "Muvozanatli, foydali taomlar. Menyuni ba'zan bolalar tanlaydi."),
       ('EN', 'English time', 'Speaking, listening, real muloqot.'), ('16:00', 'Uyga', 'Avtobus yoki ota-ona bilan, tilxat asosida.')]

PERKS = [('bus', 'Maktab avtobusi', "Konditsionerli, har bola alohida o'rinda."), ('meal', '3 mahal ovqat', 'Nonushta, tushlik va afternoon snack.'),
         ('book', 'Darsliklar bepul', "2026–2027 o'quv yilida barcha sinflar uchun."), ('shield', 'Xavfsizlik', "Mustaqil kelib-ketish faqat ota-ona tilxati bilan."),
         ('card', "Click orqali to'lov", "Uydan turib, ilova orqali."), ('pin', 'Sayohat va tadbirlar', 'Toshkent sayohati, Zakovat, ochiq darslar.')]

STEPS = [('Ariza qoldiring', "Forma, telefon yoki @ZISaloqa orqali."), ('Akademik test', '2–8-sinflar uchun. Jami 3 ta imkoniyat beriladi.'),
         ('Psixologik suhbat', "Ota-ona va o'quvchi bilan. 0–1-sinflar to'g'ridan-to'g'ri suhbatga."), ('Shartnoma', "Muvaffaqiyatli o'tganlar bilan shartnoma rasmiylashtiriladi.")]
DOCS = ["Tug'ilganlik guvohnomasi (asli)", '3×4 rasm, 6 dona', 'Ota-ona pasporti', "Emlash ma'lumotnomasi", 'Tibbiy daftarcha']

FAQ = [
    ("Maktabda rus va ingliz sinflari alohidami?", "Yo'q. 1–8-sinflarda ingliz va rus tillari barcha o'quvchilarga teng o'qitiladi. Hech bir sinf yoki o'quvchi ajratib qo'yilmaydi."),
    ("Darslar soat nechada boshlanib, nechada tugaydi?", "Qishki tartibda darslar 08:30 da boshlanadi, 16:00 da uyga javob beriladi. Nonushta 08:25 gacha ochiq. Shanba kuni o'quvchilar dam oladi, ustozlar uchun trening o'tkaziladi."),
    ("Testdan o'ta olmasa nima bo'ladi?", "Akademik test uchun jami 3 ta imkoniyat beriladi. Keyingi urinish tayyorgarlik bilan, kamida 5 kundan keyin topshiriladi. Grant chegarasidan o'tmagan nomzodlar ham bo'sh o'rin bo'lsa qabul qilinishi mumkin."),
    ("Farzandimning o'qishini qanday kuzataman?", "Har bir sinfning yopiq guruhi bor: jadval, e'lonlar, foto va videolar. O'zlashtirish, davomat, to'lov va ustoz bilan uchrashuv bo'yicha murojaatlar yagona aloqa markazi @ZISaloqa orqali qabul qilinadi."),
    ("Avtobus xizmati bormi?", "Ha, konditsionerli maktab avtobuslari bor. Xizmat qo'shimcha to'lov evaziga. O'rinlar cheklangani uchun uzoqda yashovchilar va kichik sinf o'quvchilariga ustunlik beriladi."),
    ("Ovqatlanish qanday tashkil etilgan?", "Kuniga 3 mahal: nonushta, tushlik va afternoon snack. Menyu muvozanatli, ba'zan uni bolalar va ustozlar birga tanlaydi."),
    ("Darsliklarni o'zimiz sotib olishimiz kerakmi?", "Yo'q. 2026–2027 o'quv yilida barcha sinflarni darsliklar bilan maktabning o'zi ta'minlaydi."),
    ("Maktabga telefon olib kelsa bo'ladimi?", "Yo'q. O'quvchilar maktabga telefonsiz keladi: bu darsga to'liq e'tibor uchun. Qoida, ayniqsa, yuqori sinflarga tegishli."),
    ("Maktabni oldindan ko'rsam bo'ladimi?", "Albatta. \"Ochiq eshiklar kuni\" muntazam o'tkaziladi: ekskursiya, ochiq dars, ustozlar bilan suhbat va taomlar degustatsiyasi. Boshqa kunlari ham oldindan kelishib tashrif buyurishingiz mumkin."),
]

GRADES = ['Pre-School (0-sinf)'] + [f'{i}-sinf' for i in range(1, 9)]

ICONS = {
    'bus': '<rect x="4" y="3" width="16" height="14" rx="2.5"/><path d="M4 10h16M8 17v3M16 17v3"/><circle cx="8" cy="13.5" r=".8"/><circle cx="16" cy="13.5" r=".8"/>',
    'meal': '<path d="M6 3v7a2 2 0 0 0 4 0V3M8 10v11M17 21V3c-2.2 1.6-3 4.3-3 7.5 0 1.4.9 2.5 3 2.5"/>',
    'book': '<path d="M4 4.5A1.5 1.5 0 0 1 5.5 3H20v15H5.5A1.5 1.5 0 0 0 4 19.5z"/><path d="M4 19.5A1.5 1.5 0 0 0 5.5 21H20"/>',
    'shield': '<path d="M12 2.5l7.5 3.5v5.6c0 4.6-3.2 8.3-7.5 9.9-4.3-1.6-7.5-5.3-7.5-9.9V6z"/><path d="M9 12l2 2 4-4"/>',
    'card': '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3 10h18M7 15h3"/>',
    'pin': '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    'send': '<path d="M21 3L3 10.5l7 2.5 2.5 7z"/><path d="M10 13l11-10"/>',
    'play': '<path d="M8 5v14l11-7z" fill="currentColor" stroke="none"/>',
    'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
    'close': '<path d="M6 6l12 12M18 6L6 18"/>',
    'down': '<path d="M6 9l6 6 6-6"/>',
    'cal': '<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    'cap': '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>',
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
}


def ic(name, cls='ic'):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


STRINGS = {
    'ePhone': "Telefon raqamini to'liq kiriting: +998 90 123 45 67", 'eParent': 'Ismingizni kiriting', 'eChild': 'Farzandingiz ismini kiriting',
    'done': "Ariza matni nusxalandi. Telegram'da @ZISaloqa ochildi: matnni joylab, yuboring.",
    'gOk': "Grant uchun nomzod: 20% … 100%. Aniq foizni natijaga qarab komissiya belgilaydi.",
    'gNo': "Grant chegarasi — 60 ball. Akademik testga 3 ta imkoniyat beriladi.",
}


def tj(obj):
    """JSON for inline scripts, with Uzbek strings in the site's alphabet."""
    def conv(o):
        if isinstance(o, str):
            return o if o.startswith(('http', '../')) else to_new_alphabet(o)
        if isinstance(o, list):
            return [conv(x) for x in o]
        if isinstance(o, dict):
            return {k: conv(v) for k, v in o.items()}
        return o
    return json.dumps(conv(obj), ensure_ascii=False).replace('</', '<\\/')


def teachers_json():
    out = []
    for i, t in enumerate(TEACHERS):
        u = t.get('uz', {})
        out.append({'i': i, 'ism': t['ism'], 'rasm': tphoto(t), 'lav': u.get('lavozim', ''), 'yut': u.get('yutuq', ''),
                    'yiz': u.get('yutuq_izoh', ''), 'bio': u.get('batafsil', ''), 'faz': u.get('fazilatlar', []), 'video': t.get('video') or ''})
    return tj(out)


def gallery_json():
    return tj([{'src': A + g['rasm'], 'cap': g['sarlavha'] + (' · ' + g['izoh'] if g.get('izoh') else ''), 'href': g.get('havola') or TG}
                       for g in GALLERY])


def grade_options(sel=''):
    return ''.join(f'<option{" selected" if g == sel else ""}>{e(g)}</option>' for g in GRADES)


def form_fields(prefix='f', with_type=False):
    """Application form fields. Same validation + delivery as the live site (Telegram aloqa markazi)."""
    typ = ''
    if with_type:
        typ = ('<fieldset class="seg" aria-label="Murojaat turi">'
               '<label><input type="radio" name="type" value="Qabulga ariza" checked><span>Qabulga ariza</span></label>'
               '<label><input type="radio" name="type" value="Maktabga tashrif"><span>Maktabga tashrif</span></label>'
               '<label><input type="radio" name="type" value="Savol"><span>Savol</span></label></fieldset>')
    return f'''{typ}
<div class="f-row"><div class="fld"><label for="{prefix}parent">Ota-ona ismi</label><input id="{prefix}parent" name="parent" autocomplete="name" maxlength="80" required><small class="err"></small></div>
<div class="fld"><label for="{prefix}phone">Telefon</label><input id="{prefix}phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+998 90 123 45 67" maxlength="20" required><small class="err"></small></div></div>
<div class="f-row"><div class="fld"><label for="{prefix}child">Farzand ismi</label><input id="{prefix}child" name="child" maxlength="80" required><small class="err"></small></div>
<div class="fld"><label for="{prefix}grade">Sinf</label><select id="{prefix}grade" name="grade">{grade_options()}</select></div></div>
<div class="fld"><label for="{prefix}msg">Izoh <span class="opt">(ixtiyoriy)</span></label><textarea id="{prefix}msg" name="message" rows="2" maxlength="500" placeholder="Masalan: qachon qo'ng'iroq qilish qulay"></textarea></div>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">'''


FORM_NOTE = "Yuborish tugmasini bosganingizda ariza matni nusxalanadi va aloqa markazimiz @ZISaloqa Telegram'da ochiladi: matnni joylab, yuboring. Aloqa markazi 08:00–18:00 da qo'ng'iroq qiladi."


def page(key, title, fonts, css, body, theme='#0E3D38'):
    return f'''<!doctype html>
<html lang="uz">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="{theme}">
<title>Zafar International School — Oltinko'l</title>
<link rel="icon" href="{A}logo-256.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{fonts}&display=swap" rel="stylesheet">
<style>{BASE_CSS}{css}</style>
</head>
<body class="v-{key}">
<a class="skip" href="#main">Asosiy mazmunga o'tish</a>
{body}
<dialog class="dlg lb" id="lb" aria-label="Rasm"><button class="x" data-close aria-label="Yopish">{ic('close')}</button>
<button class="nv prev" id="lbPrev" aria-label="Oldingi">‹</button><button class="nv next" id="lbNext" aria-label="Keyingi">›</button>
<figure><img id="lbImg" alt=""><figcaption><span id="lbCap"></span> <a id="lbLink" target="_blank" rel="noopener">Telegram'da ko'rish</a></figcaption></figure></dialog>
<dialog class="dlg vd" id="vd" aria-label="Video"><button class="x" data-close aria-label="Yopish">{ic('close')}</button><video id="vdV" controls playsinline preload="none"></video></dialog>
<dialog class="dlg td" id="td" aria-labelledby="tdName"><button class="x" data-close aria-label="Yopish">{ic('close')}</button>
<div class="td-in"><img id="tdImg" alt="" width="132" height="132"><div><p class="td-role" id="tdRole"></p><h3 id="tdName"></h3><p class="td-cred" id="tdCred"></p></div></div>
<p id="tdBio"></p><ul id="tdList"></ul><a class="td-link" id="tdLink" target="_blank" rel="noopener">Video tanishuvni ko'rish →</a></dialog>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<a class="vback" href="./" title="Barcha variantlar">Variantlar</a>
<script>window.ZT={teachers_json()};window.ZG={gallery_json()};window.ZS={tj(STRINGS)};</script>
<script src="v.js" defer></script>
</body>
</html>'''


BASE_CSS = '''
*,*::before,*::after{box-sizing:border-box}*{margin:0}html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
img,video{display:block;max-width:100%}a{color:inherit}button{font:inherit;color:inherit;cursor:pointer}
.ic{width:22px;height:22px;flex:none}
.skip{position:absolute;left:-999px;top:8px;z-index:999;background:#000;color:#fff;padding:10px 14px;border-radius:8px}.skip:focus{left:8px}
:focus-visible{outline:3px solid #2DB441;outline-offset:3px}
[hidden]{display:none!important}
.hp{position:absolute;left:-9999px;width:1px;height:1px;opacity:0}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.rv{opacity:0;transform:translateY(18px);transition:opacity .7s cubic-bezier(.2,.7,.2,1),transform .7s cubic-bezier(.2,.7,.2,1)}.rv.in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}.rv{opacity:1;transform:none;transition:none}*{animation:none!important}}
.dlg{border:0;padding:0;background:transparent;color:inherit;max-width:none;max-height:none}
.dlg::backdrop{background:rgba(5,15,13,.86)}
.dlg .x{position:fixed;top:14px;right:14px;width:46px;height:46px;border-radius:50%;border:0;background:#fff;color:#111;display:grid;place-items:center;z-index:2}
.lb{width:100vw;height:100vh;display:none;place-items:center}.lb[open]{display:grid}
.lb figure{max-width:min(1100px,92vw)}.lb img{max-height:78vh;margin:0 auto;border-radius:12px}
.lb figcaption{color:#fff;margin-top:12px;font-size:15px;text-align:center}.lb figcaption a{color:#8BE89A}
.lb .nv{position:fixed;top:50%;transform:translateY(-50%);width:52px;height:52px;border-radius:50%;border:0;background:rgba(255,255,255,.14);color:#fff;font-size:30px;line-height:1}
.lb .prev{left:12px}.lb .next{right:12px}
.vd{margin:auto}.vd video{max-width:min(92vw,460px);max-height:86vh;border-radius:16px;background:#000}
.td{margin:auto;width:min(560px,92vw);background:#fff;color:#14231F;border-radius:22px;padding:30px;max-height:90vh;overflow:auto}
.td .x{position:absolute;top:12px;right:12px;width:40px;height:40px;background:#F1F4F2}
.td-in{display:flex;gap:18px;align-items:center;margin-bottom:16px}.td-in img{width:104px;height:104px;border-radius:18px;object-fit:cover;object-position:top}
.td-role{font-size:13px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#1F8A3A}.td h3{font-size:22px;line-height:1.25;margin:4px 0}
.td-cred{color:#5B6B66;font-size:14.5px}.td p#tdBio{color:#33433E;line-height:1.65}.td ul{margin:14px 0 18px;padding-left:20px;line-height:1.8}
.td-link{font-weight:700;color:#1F8A3A}
.toast{position:fixed;left:50%;bottom:22px;transform:translate(-50%,calc(100% + 40px));visibility:hidden;background:#0E3D38;color:#fff;padding:14px 20px;border-radius:14px;max-width:min(520px,92vw);z-index:1000;box-shadow:0 18px 40px rgba(0,0,0,.25);transition:transform .35s ease;font-size:15px;line-height:1.5}
.toast.show{transform:translate(-50%,0);visibility:visible}
@media (max-width:860px){.toast.show{transform:translate(-50%,-70px)}}
.vback{position:fixed;left:14px;bottom:14px;z-index:90;background:#111;color:#fff;text-decoration:none;font:600 12.5px system-ui,sans-serif;padding:8px 13px;border-radius:999px;opacity:.82}
.fld{display:flex;flex-direction:column;gap:6px;margin-bottom:14px;min-width:0}.fld label{font-weight:600;font-size:14px}.opt{font-weight:500;opacity:.6}
.fld input,.fld select,.fld textarea{font:inherit;font-size:16px;padding:13px 14px;border-radius:12px;border:1.5px solid rgba(0,0,0,.16);background:#fff;color:#14231F;width:100%}
.fld input:focus,.fld select:focus,.fld textarea:focus{border-color:#2DB441;outline:none;box-shadow:0 0 0 4px rgba(45,180,65,.16)}
.fld.bad input{border-color:#D64545}.err{color:#C13B3B;font-size:13px;min-height:0}
.f-row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
@media (max-width:560px){.f-row{grid-template-columns:1fr;gap:0}}
.seg{border:0;padding:0;display:flex;gap:6px;flex-wrap:wrap;margin-bottom:16px}.seg label{cursor:pointer}.seg input{position:absolute;opacity:0}
.seg span{display:inline-block;padding:9px 14px;border-radius:999px;border:1.5px solid rgba(0,0,0,.16);font-weight:600;font-size:14px}
.seg input:checked+span{background:#0E3D38;border-color:#0E3D38;color:#fff}.seg input:focus-visible+span{outline:3px solid #2DB441}
details>summary{list-style:none;cursor:pointer}details>summary::-webkit-details-marker{display:none}
[data-filter-item].hide{display:none!important}
.mbar{display:none}
@media (max-width:860px){.mbar{position:fixed;left:10px;right:10px;bottom:10px;z-index:80;display:grid;grid-template-columns:1fr 1fr 1.4fr;gap:6px;padding:6px;border-radius:16px;background:rgba(255,255,255,.96);box-shadow:0 10px 30px rgba(0,0,0,.18)}
.mbar a{display:flex;align-items:center;justify-content:center;gap:6px;padding:12px 6px;border-radius:11px;font-weight:700;font-size:14px;text-decoration:none;color:#0E3D38}
.mbar a.p{background:#0E3D38;color:#fff}body{padding-bottom:78px}.vback{display:none}}
'''

JS = r'''(function(){
"use strict";
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var S=window.ZS||{};var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
function toast(t){var el=$('#toast');el.textContent=t;el.classList.add('show');clearTimeout(toast.t);toast.t=setTimeout(function(){el.classList.remove('show')},6500)}

/* header: shrink + scrollspy */
var hdr=$('[data-header]');
function onScroll(){if(hdr)hdr.classList.toggle('stuck',scrollY>30)}
addEventListener('scroll',onScroll,{passive:true});onScroll();
var spyLinks=$$('[data-spy] a[href^="#"]');
if(spyLinks.length&&'IntersectionObserver' in window){
  var map={};spyLinks.forEach(function(a){var id=a.getAttribute('href').slice(1);(map[id]=map[id]||[]).push(a)});
  var so=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){spyLinks.forEach(function(a){a.classList.remove('on')});(map[en.target.id]||[]).forEach(function(a){a.classList.add('on')})}})},{rootMargin:'-45% 0px -50% 0px'});
  Object.keys(map).forEach(function(id){var s=document.getElementById(id);if(s)so.observe(s)});
}

/* mobile menu + mega menu */
var menuBtn=$('[data-menu-btn]'),menu=$('[data-menu]');
function setMenu(open){if(!menu)return;if(open){var hb=(menu.closest('header')||document.querySelector('[data-header]'));if(hb)menu.style.top=hb.getBoundingClientRect().bottom+'px'}menu.classList.toggle('open',open);document.body.classList.toggle('menu-open',open);document.documentElement.style.overflow=open?'hidden':'';if(menuBtn)menuBtn.setAttribute('aria-expanded',open)}
if(menuBtn)menuBtn.addEventListener('click',function(){setMenu(!menu.classList.contains('open'))});
$$('[data-mega]').forEach(function(b){b.addEventListener('click',function(){var o=b.getAttribute('aria-expanded')!=='true';$$('[data-mega]').forEach(function(x){x.setAttribute('aria-expanded','false')});b.setAttribute('aria-expanded',o)})});
document.addEventListener('click',function(ev){
  if(!ev.target.closest('.has-mega'))$$('[data-mega]').forEach(function(x){x.setAttribute('aria-expanded','false')});
  if(ev.target.closest('[data-menu] a'))setMenu(false);
});
document.addEventListener('keydown',function(ev){if(ev.key==='Escape'){setMenu(false);$$('[data-mega]').forEach(function(x){x.setAttribute('aria-expanded','false')})}});

/* reveal */
if(!reduce&&'IntersectionObserver' in window){
  var ro=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){en.target.classList.add('in');ro.unobserve(en.target)}})},{rootMargin:'0px 0px -8% 0px'});
  $$('.rv').forEach(function(el){ro.observe(el)});
}else $$('.rv').forEach(function(el){el.classList.add('in')});

/* counters */
$$('[data-count]').forEach(function(el){
  var end=parseFloat(el.dataset.count),suf=el.dataset.suffix||'',done=false;
  if(reduce||!('IntersectionObserver' in window)){el.textContent=end+suf;return}
  var o=new IntersectionObserver(function(es){if(es[0].isIntersecting&&!done){done=true;var t0=performance.now();(function f(t){var p=Math.min(1,(t-t0)/1200);el.textContent=Math.round(end*(1-Math.pow(1-p,3)))+suf;if(p<1)requestAnimationFrame(f)})(t0);o.disconnect()}});o.observe(el);
});

/* dialogs */
$$('.dlg').forEach(function(d){d.addEventListener('click',function(ev){if(ev.target===d||ev.target.closest('[data-close]'))d.close()})});
var vd=$('#vd'),vdV=$('#vdV');
vd.addEventListener('close',function(){vdV.pause();vdV.removeAttribute('src');vdV.load()});
var lb=$('#lb'),li=0;
function showLb(i){var g=window.ZG;li=(i+g.length)%g.length;$('#lbImg').src=g[li].src;$('#lbImg').alt=g[li].cap;$('#lbCap').textContent=g[li].cap;$('#lbLink').href=g[li].href}
$('#lbPrev').addEventListener('click',function(){showLb(li-1)});$('#lbNext').addEventListener('click',function(){showLb(li+1)});
lb.addEventListener('keydown',function(ev){if(ev.key==='ArrowLeft')showLb(li-1);if(ev.key==='ArrowRight')showLb(li+1)});
var td=$('#td');
function showT(i){var t=window.ZT[i];$('#tdImg').src=t.rasm;$('#tdImg').alt=t.ism;$('#tdName').textContent=t.ism;$('#tdRole').textContent=t.lav;
  $('#tdCred').textContent=(t.yut+' '+t.yiz).trim();$('#tdBio').textContent=t.bio;var ul=$('#tdList');ul.innerHTML='';
  t.faz.forEach(function(f){var l=document.createElement('li');l.textContent=f;ul.appendChild(l)});var a=$('#tdLink');a.hidden=!t.video;if(t.video)a.href=t.video;td.showModal()}
document.addEventListener('click',function(ev){
  var v=ev.target.closest('[data-video]');if(v){ev.preventDefault();vdV.src=v.dataset.video;vd.showModal();vdV.play().catch(function(){});return}
  var g=ev.target.closest('[data-lb]');if(g){ev.preventDefault();showLb(+g.dataset.lb);lb.showModal();return}
  var t=ev.target.closest('[data-teacher]');if(t){ev.preventDefault();showT(+t.dataset.teacher);return}
  var gr=ev.target.closest('[data-grade]');if(gr){$$('select[name=grade]').forEach(function(s){s.value=gr.dataset.grade});var tp=gr.dataset.type;if(tp)$$('input[name=type]').forEach(function(r){r.checked=r.value===tp})}
});

/* filters (chips) */
$$('[data-filter]').forEach(function(group){
  var scope=document.getElementById(group.dataset.filter);
  group.addEventListener('click',function(ev){var b=ev.target.closest('button[data-f]');if(!b)return;
    $$('button',group).forEach(function(x){x.setAttribute('aria-pressed',x===b)});
    $$('[data-filter-item]',scope).forEach(function(it){it.classList.toggle('hide',b.dataset.f!=='all'&&it.dataset.filterItem.split(' ').indexOf(b.dataset.f)<0)})});
});

/* tabs */
$$('[role=tablist]').forEach(function(tl){
  var tabs=$$('[role=tab]',tl);
  function act(t,focus){tabs.forEach(function(x){var on=x===t;x.setAttribute('aria-selected',on);x.tabIndex=on?0:-1;document.getElementById(x.getAttribute('aria-controls')).hidden=!on});if(focus)t.focus();
    if(t.dataset.grade)$$('select[name=grade]').forEach(function(s){s.value=t.dataset.grade})}
  tabs.forEach(function(t,i){t.addEventListener('click',function(){act(t)});t.addEventListener('keydown',function(ev){var k=ev.key==='ArrowRight'?1:ev.key==='ArrowLeft'?-1:0;if(k){ev.preventDefault();act(tabs[(i+k+tabs.length)%tabs.length],true)}})});
});

/* exclusive accordion fallback */
$$('[data-accordion]').forEach(function(acc){$$('details',acc).forEach(function(d){d.addEventListener('toggle',function(){if(d.open)$$('details',acc).forEach(function(o){if(o!==d)o.open=false})})})});

/* horizontal rails: arrow buttons */
$$('[data-rail]').forEach(function(w){var r=$('.rail',w);$$('[data-dir]',w).forEach(function(b){b.addEventListener('click',function(){r.scrollBy({left:+b.dataset.dir*r.clientWidth*.8,behavior:reduce?'auto':'smooth'})})})});

/* grant calculator: final = test*0.7 + suhbat*0.3, grant from 60 */
var calc=$('[data-calc]');
if(calc){var ti=$('[name=test]',calc),si=$('[name=suhbat]',calc);
  function upd(){var t=+ti.value,s=+si.value,f=Math.round((t*.7+s*.3)*100)/100;$('[data-out=test]',calc).textContent=t;$('[data-out=suhbat]',calc).textContent=s;
    $('[data-out=final]',calc).textContent=f.toFixed(1).replace('.',',');var ok=f>=60;calc.classList.toggle('ok',ok);
    $('[data-out=verdict]',calc).textContent=ok?S.gOk:S.gNo;
    var bar=$('[data-out=bar]',calc);if(bar)bar.style.width=f+'%'}
  ti.addEventListener('input',upd);si.addEventListener('input',upd);upd()}

/* multi-step form */
$$('form[data-steps]').forEach(function(f){var steps=$$('.step',f),cur=0,bar=$('[data-progress]',f);
  function go(i){cur=i;steps.forEach(function(s,k){s.hidden=k!==i});if(bar)bar.style.width=((i+1)/steps.length*100)+'%';var lab=$('[data-steplabel]',f);if(lab)lab.textContent=(i+1)+' / '+steps.length;var fi=$('input,select',steps[i]);if(fi&&i)fi.focus()}
  f.addEventListener('click',function(ev){var n=ev.target.closest('[data-next]'),p=ev.target.closest('[data-prev]');
    if(n){ev.preventDefault();if(check(f,steps[cur]))go(cur+1)}if(p){ev.preventDefault();go(cur-1)}});go(0)});

/* application forms: same validation and delivery as the live site */
function setErr(inp,msg){var fl=inp.closest('.fld');if(!fl)return;fl.classList.toggle('bad',!!msg);var s=$('.err',fl);if(s)s.textContent=msg||''}
function check(form,scope){var ok=true,first=null;scope=scope||form;
  $$('[name=parent],[name=child],[name=phone]',scope).forEach(function(i){var v=i.value.trim(),m='';
    if(i.name==='phone'){var d=v.replace(/\D/g,'');if(!(d.length===9||(d.length===12&&d.indexOf('998')===0)))m=S.ePhone}
    else if(v.length<2)m=i.name==='parent'?S.eParent:S.eChild;
    setErr(i,m);if(m){ok=false;first=first||i}});if(first)first.focus();return ok}
$$('form[data-apply]').forEach(function(form){
  $$('input',form).forEach(function(i){i.addEventListener('input',function(){setErr(i,'')})});
  form.addEventListener('submit',function(ev){ev.preventDefault();if(form.website&&form.website.value)return;if(!check(form))return;
    var d=new FormData(form),type=d.get('type')||'Qabulga ariza';
    var txt=type+' — Zafar International School\nOta-ona: '+d.get('parent')+'\nTelefon: '+d.get('phone')+'\nFarzand: '+d.get('child')+'\nSinf: '+d.get('grade')+(d.get('message')?'\nIzoh: '+d.get('message'):'');
    var done=function(){toast(S.done);window.open('https://t.me/ZISaloqa','_blank','noopener');form.reset();var st=$$('.step',form);if(st.length){st.forEach(function(s,k){s.hidden=k!==0})}};
    if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(txt).then(done,done);else done();
  });
});

/* hero video: play only when visible, respect reduced motion */
$$('video[data-autoplay]').forEach(function(v){if(reduce){v.removeAttribute('autoplay');return}v.muted=true;var p=function(){v.play().catch(function(){})};
  if('IntersectionObserver' in window)new IntersectionObserver(function(es){es[0].isIntersecting?p():v.pause()}).observe(v);else p()});
var yr=$('[data-year]');if(yr)yr.textContent=new Date().getFullYear();
})();
'''


def translit(htm):
    """Same improved Uzbek alphabet as the real site (text nodes and readable attributes only)."""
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
    return '<!doctype html>\n' + str(soup).replace('<!DOCTYPE html>', '').replace('<!doctype html>', '').lstrip()
