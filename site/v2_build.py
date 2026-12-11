"""Three full test variants of the site, built from real content: public/variantlar/.
Run: python3 site/v2_build.py   (the live site is not touched)"""
import os
from v2_common import *  # noqa: F401,F403
from v2_common import (A, OUT, e, ic, dt, short, page, translit, JS, form_fields, FORM_NOTE, TEACHERS, NEWS, GALLERY, VIDEOS,
                       PILLARS, LEVELS, WINS, WIN_TABS, DAY, PERKS, STEPS, DOCS, FAQ, QUOTE, PHONE, PHONE_T, STREET, LANDMARK,
                       MAP, TG, TGA, IG, YT, nphoto)

LANGS = '<a href="../" aria-current="true">UZ</a><a href="../ru.html">RU</a><a href="../en.html">EN</a>'


def teacher_cards(cls, with_quote=False):
    out = []
    for i, t in enumerate(TEACHERS):
        u = t.get('uz', {})
        from v2_common import tphoto
        out.append(f'<button class="{cls}" data-teacher="{i}" aria-label="{e(t["ism"])}: batafsil"><img src="{tphoto(t)}" alt="" loading="lazy" width="300" height="375">'
                   f'<span class="t-meta"><b>{e(t["ism"])}</b><small>{e(u.get("lavozim", ""))}</small>'
                   f'<em>{e(u.get("yutuq", ""))} {e(u.get("yutuq_izoh", ""))}</em></span></button>')
    return '\n'.join(out)


def video_cards(cls):
    return '\n'.join(f'<button class="{cls}" data-video="{A}{e(v["video"])}"><img src="{A}{e(v["muqova"])}" alt="" loading="lazy">'
                     f'<span class="pl">{ic("play")}</span><b>{e(v["sarlavha"].strip("🧠 "))}</b><small>{e(v.get("izoh", ""))}</small></button>' for v in VIDEOS)


def news_cards(cls, n=3):
    out = []
    for x in NEWS[:n]:
        img = nphoto(x)
        out.append(f'<a class="{cls}" href="{e(x.get("havola") or TG)}" target="_blank" rel="noopener">'
                   + (f'<img src="{e(img)}" alt="" loading="lazy">' if img else '')
                   + f'<span><time datetime="{x["sana"]}">{dt(x["sana"])}</time><b>{e(short(x["sarlavha"], 90))}</b><small>{e(short(x.get("matn", ""), 120))}</small></span></a>')
    return '\n'.join(out)


def faq(cls='faq'):
    return f'<div class="{cls}" data-accordion>' + ''.join(
        f'<details name="faq"{" open" if i == 0 else ""}><summary>{e(q)}<span class="pm" aria-hidden="true"></span></summary><p>{e(a)}</p></details>'
        for i, (q, a) in enumerate(FAQ)) + '</div>'


def wins_cards(cls):
    return '\n'.join(f'<article class="{cls}{" has-img" if img else ""}" data-filter-item="{k}">'
                     + (f'<img src="{img}" alt="" loading="lazy">' if img else '')
                     + f'<div><span class="w-big">{e(big)}</span><h3>{e(t)}</h3><p>{e(d)}</p><small>{e(src)}</small></div></article>'
                     for k, big, t, d, src, img in WINS)


def chips(target, cls='chips'):
    return f'<div class="{cls}" data-filter="{target}" role="group" aria-label="Saralash">' + ''.join(
        f'<button type="button" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">{e(n)}</button>' for k, n in WIN_TABS) + '</div>'


def gallery_items(cls):
    return '\n'.join(f'<a class="{cls}" href="{A}{e(g["rasm"])}" data-lb="{i}" data-filter-item="{e(g.get("turkum", ""))}"><img src="{A}{e(g["rasm"])}" alt="{e(g["sarlavha"])}" loading="lazy">'
                     f'<span>{e(g["sarlavha"])}</span></a>' for i, g in enumerate(GALLERY))


def mbar():
    return (f'<nav class="mbar" aria-label="Tezkor aloqa"><a href="{PHONE_T}">{ic("phone")}Qo\'ng\'iroq</a>'
            f'<a href="{TGA}" target="_blank" rel="noopener">{ic("send")}Telegram</a><a class="p" href="#ariza">Ariza qoldirish</a></nav>')


# =====================================================================================
# 1 — AKADEMIYA: British independent-school structure (utility bar, mega menu,
#     action band under the hero, head's welcome, results with filters, admissions hub)
# =====================================================================================
def akademiya():
    fonts = 'family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&family=Inter:wght@400;500;600;700'
    css = '''
:root{--ink:#0E3D38;--ink2:#14524B;--g:#2DB441;--gd:#1F8A3A;--paper:#FBFAF6;--paper2:#F2EFE6;--line:#E3DFD3;--text:#1B2623;--muted:#5E6B66;--serif:"Newsreader",Georgia,serif;--sans:"Inter",system-ui,sans-serif}
body{font:17px/1.65 var(--sans);color:var(--text);background:var(--paper)}
.w{max-width:1240px;margin:0 auto;padding:0 28px}
h1,h2,h3{font-family:var(--serif);font-weight:500;letter-spacing:-.01em;line-height:1.12;color:var(--ink)}
h2{font-size:clamp(32px,4.2vw,52px)}
.kick{font:600 12.5px/1 var(--sans);letter-spacing:.16em;text-transform:uppercase;color:var(--gd);display:flex;align-items:center;gap:10px;margin-bottom:18px}
.kick::before{content:"";width:28px;height:1.5px;background:currentColor}
.lead{font-size:19px;color:var(--muted);max-width:640px;margin-top:16px}
section{padding:110px 0}
.btn{display:inline-flex;align-items:center;gap:10px;padding:14px 22px;border-radius:4px;font-weight:600;font-size:15px;text-decoration:none;border:1.5px solid transparent;transition:background .2s,color .2s,border-color .2s}
.btn .ic{width:18px;height:18px;transition:transform .2s}.btn:hover .ic{transform:translateX(3px)}
.btn-p{background:var(--ink);color:#fff}.btn-p:hover{background:var(--ink2)}
.btn-o{border-color:var(--ink);color:var(--ink)}.btn-o:hover{background:var(--ink);color:#fff}
.lnk{font-weight:600;color:var(--ink);text-decoration:none;border-bottom:1.5px solid var(--g);padding-bottom:2px}
/* utility + header */
.util{background:var(--ink);color:#CFE3DC;font-size:13.5px}
.util .w{display:flex;justify-content:space-between;align-items:center;min-height:40px;gap:16px}
.util a{text-decoration:none}.util a:hover{color:#fff}.util .r{display:flex;gap:20px;align-items:center}
.util .ln{display:flex;gap:2px}.util .ln a{padding:3px 7px;border-radius:3px}.util .ln a[aria-current]{background:rgba(255,255,255,.14);color:#fff}
.util .open{display:flex;align-items:center;gap:8px}.util .open i{width:7px;height:7px;border-radius:50%;background:var(--g);box-shadow:0 0 0 4px rgba(45,180,65,.25)}
header{position:sticky;top:0;z-index:50;background:rgba(251,250,246,.97);border-bottom:1px solid var(--line);transition:box-shadow .2s}
header.stuck{box-shadow:0 6px 24px rgba(14,61,56,.08)}
.hd{display:flex;align-items:center;gap:28px;min-height:84px;transition:min-height .2s}header.stuck .hd{min-height:68px}
.brand{display:flex;align-items:center;gap:12px;text-decoration:none;margin-right:auto}.brand img{width:48px;height:48px;border-radius:10px}
.brand b{font:600 19px/1.1 var(--serif);color:var(--ink);display:block}.brand small{font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.nav{display:flex;align-items:center;gap:4px}
.nav>a,.has-mega>button{background:none;border:0;padding:10px 12px;font-weight:600;font-size:15px;text-decoration:none;display:flex;align-items:center;gap:4px;border-radius:4px}
.nav>a:hover,.has-mega>button:hover{background:var(--paper2)}
.has-mega{position:relative}.has-mega>button .ic{width:16px;height:16px;transition:transform .2s}
.has-mega>button[aria-expanded=true] .ic{transform:rotate(180deg)}
.mega{position:absolute;top:calc(100% + 12px);left:-12px;width:560px;background:#fff;border:1px solid var(--line);border-radius:6px;box-shadow:0 24px 60px rgba(14,61,56,.14);padding:22px;display:none;grid-template-columns:1fr 1fr;gap:6px 22px}
.has-mega>button[aria-expanded=true]+.mega{display:grid}
.mega a{display:block;padding:10px 12px;border-radius:4px;text-decoration:none}.mega a:hover{background:var(--paper)}
.mega a b{display:block;font-size:15px;color:var(--ink)}.mega a small{color:var(--muted);font-size:13.5px;line-height:1.45;display:block}
.hd .cta{display:flex;gap:10px}
.burger{display:none;background:none;border:1.5px solid var(--line);border-radius:6px;width:46px;height:46px;place-items:center}
/* hero */
.hero{position:relative;min-height:min(86vh,760px);display:flex;align-items:flex-end;color:#fff;padding:0;overflow:hidden;background:#0b2522}
.hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 40%}
.hero::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(6,24,21,.86) 0%,rgba(6,24,21,.55) 45%,rgba(6,24,21,.1) 75%),linear-gradient(0deg,rgba(6,24,21,.7),transparent 45%)}
.hero .w{position:relative;z-index:1;width:100%;padding-bottom:150px}
.hero .kick{color:#8BE89A}
.hero h1{color:#fff;font-size:clamp(42px,6.4vw,86px);max-width:880px;line-height:1.02}
.hero h1 em{font-style:italic;color:#B7F0C0}
.hero p{max-width:560px;font-size:19px;color:#DDE9E5;margin-top:22px}
.band{position:relative;z-index:2;margin-top:-92px}
.band .w{display:grid;grid-template-columns:repeat(3,1fr);gap:0;box-shadow:0 30px 60px rgba(14,61,56,.18)}
.band a{background:#fff;padding:28px 30px;text-decoration:none;display:flex;flex-direction:column;gap:6px;border-right:1px solid var(--line);transition:background .2s}
.band a:last-child{border-right:0;background:var(--ink);color:#fff}.band a:last-child b,.band a:last-child .ic{color:#fff}.band a:last-child small{color:#B9D3CB}
.band a:hover{background:var(--paper2)}.band a:last-child:hover{background:var(--ink2)}
.band b{font:500 24px/1.2 var(--serif);color:var(--ink);display:flex;justify-content:space-between;align-items:center;gap:10px}
.band small{color:var(--muted);font-size:14.5px}
/* facts */
.facts{padding:80px 0 30px}.facts .w{display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid var(--line)}
.facts .w>div{padding:30px 24px 0 0}.facts b{font:500 clamp(40px,5vw,64px)/1 var(--serif);color:var(--ink);display:block}
.facts .l{color:var(--muted);font-size:15px;display:block;margin-top:10px;max-width:240px}
/* welcome */
.welcome .w{display:grid;grid-template-columns:5fr 7fr;gap:80px;align-items:center}
.welcome figure{position:relative}.welcome figure img{width:100%;aspect-ratio:4/5;object-fit:cover;object-position:50% 30%;border-radius:4px}
.welcome figcaption{font-size:13.5px;color:var(--muted);margin-top:10px}
.welcome blockquote{font:400 clamp(26px,2.8vw,36px)/1.35 var(--serif);color:var(--ink);margin:6px 0 26px;text-indent:-.4em}
.welcome .body p{color:var(--muted);margin-bottom:14px;max-width:620px}
.sign{display:flex;align-items:center;gap:16px;margin-top:26px;padding-top:22px;border-top:1px solid var(--line)}
.sign b{font:500 22px var(--serif);color:var(--ink);display:block}.sign small{color:var(--muted)}
/* levels */
.levels{background:var(--paper2)}
.lv-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin-top:56px}
.lv{background:#fff;display:flex;flex-direction:column;border-radius:4px;overflow:hidden;border:1px solid var(--line)}
.lv img{width:100%;aspect-ratio:4/3;object-fit:cover}
.lv div{padding:26px 26px 28px;display:flex;flex-direction:column;gap:10px;flex:1}
.lv .age{font-size:13px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--gd)}
.lv h3{font-size:30px}.lv p{color:var(--muted)}
.lv ul{list-style:none;padding:0;margin:6px 0 10px;border-top:1px solid var(--line)}.lv li{padding:10px 0;border-bottom:1px solid var(--line);font-size:15px;display:flex;gap:10px}
.lv li .ic{width:18px;height:18px;color:var(--g);margin-top:3px}
.lv .entry{font-size:14px;color:var(--muted);background:var(--paper);padding:12px 14px;border-radius:4px}
.lv .lnk{margin-top:auto;align-self:flex-start}
/* pillars */
.pil{display:grid;grid-template-columns:1fr 1fr;gap:80px;align-items:center;margin-top:90px}
.pil:nth-child(even) figure{order:2}
.pil img{width:100%;aspect-ratio:5/6;object-fit:cover;border-radius:4px}
.pil .n{font:500 15px var(--serif);font-style:italic;color:var(--gd)}
.pil h3{font-size:clamp(32px,3.4vw,46px);margin:8px 0 16px}.pil p{color:var(--muted);font-size:18px}
.pil ul{list-style:none;padding:0;margin-top:22px;columns:2;column-gap:24px}.pil li{padding:9px 0 9px 22px;position:relative;break-inside:avoid;font-size:15.5px}
.pil li::before{content:"";position:absolute;left:0;top:19px;width:10px;height:1.5px;background:var(--g)}
/* results */
.results{background:var(--ink);color:#fff}.results h2{color:#fff}.results .lead{color:#B9D3CB}.results .kick{color:#8BE89A}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:36px 0 30px}
.chips button{background:transparent;border:1px solid rgba(255,255,255,.3);color:#fff;padding:9px 16px;border-radius:999px;font-weight:600;font-size:14px}
.chips button[aria-pressed=true]{background:#fff;color:var(--ink);border-color:#fff}
.wins{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.win{background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.14);border-radius:4px;padding:28px;display:flex;flex-direction:column;gap:16px;min-height:250px}
.win:first-child{grid-column:span 2}.win:first-child img{aspect-ratio:21/9}
.win img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:3px;opacity:.92}
.w-big{font:500 46px/1 var(--serif);color:#8BE89A;display:block;margin-bottom:12px}
.win h3{color:#fff;font-size:22px;margin-bottom:8px}.win p{color:#B9D3CB;font-size:15px}.win small{display:block;margin-top:14px;color:#8FB0A7;font-size:12.5px;letter-spacing:.1em;text-transform:uppercase}
/* day */
.day ol{list-style:none;padding:0;display:grid;grid-template-columns:repeat(6,1fr);margin-top:56px;border-top:1.5px solid var(--ink);counter-reset:d}
.day li{padding:22px 18px 0 0;position:relative}.day li::before{content:"";position:absolute;top:-6px;left:0;width:10px;height:10px;border-radius:50%;background:var(--g);box-shadow:0 0 0 4px var(--paper)}
.day b{font:500 26px var(--serif);color:var(--ink);display:block}.day h3{font:600 15.5px var(--sans);margin:8px 0 4px;color:var(--text)}.day p{font-size:14.5px;color:var(--muted)}
/* teachers */
.tgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:28px 22px;margin-top:56px}
.tc{background:none;border:0;padding:0;text-align:left;display:flex;flex-direction:column;gap:14px}
.tc img{width:100%;aspect-ratio:4/5;object-fit:cover;object-position:top;border-radius:4px;filter:saturate(.9);transition:filter .3s,transform .3s}
.tc:hover img{filter:none;transform:translateY(-4px)}
.t-meta b{font:500 21px/1.2 var(--serif);color:var(--ink);display:block}.t-meta small{display:block;color:var(--muted);font-size:14.5px;margin-top:3px}
.t-meta em{display:inline-block;margin-top:10px;font-style:normal;font-size:12.5px;font-weight:600;color:var(--gd);background:#E8F6EA;padding:4px 9px;border-radius:3px}
/* life */
.life{background:var(--paper2)}
.mosaic{display:grid;grid-template-columns:repeat(4,1fr);grid-auto-rows:220px;gap:14px;margin-top:56px}
.gi{position:relative;overflow:hidden;border-radius:4px;display:block}.gi:nth-child(1){grid-row:span 2;grid-column:span 2}.gi:nth-child(4){grid-row:span 2}
.gi img{width:100%;height:100%;object-fit:cover;transition:transform .5s}.gi:hover img{transform:scale(1.04)}
.gi span{position:absolute;left:0;right:0;bottom:0;padding:30px 16px 14px;color:#fff;font-weight:600;font-size:14.5px;background:linear-gradient(transparent,rgba(0,0,0,.65))}
.gi:nth-child(n+8){display:none}
.rail-h{display:flex;justify-content:space-between;align-items:end;margin-top:90px;gap:20px}
.arrows{display:flex;gap:8px}.arrows button{width:46px;height:46px;border-radius:50%;border:1.5px solid var(--ink);background:none;display:grid;place-items:center}.arrows button:hover{background:var(--ink);color:#fff}
.rail{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;margin-top:26px;padding-bottom:4px}.rail::-webkit-scrollbar{display:none}
.vc{flex:none;width:230px;scroll-snap-align:start;background:none;border:0;padding:0;text-align:left;position:relative}
.vc img{width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:4px}
.vc .pl{position:absolute;top:14px;right:14px;width:40px;height:40px;border-radius:50%;background:rgba(255,255,255,.92);color:var(--ink);display:grid;place-items:center}.vc .pl .ic{width:16px;height:16px}
.vc b{display:block;font-size:15px;margin-top:10px;line-height:1.35}.vc small{color:var(--muted);font-size:13px}
/* news */
.ngrid{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin-top:56px}
.nc{text-decoration:none;display:flex;flex-direction:column;gap:16px}.nc img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:4px}
.nc time{font-size:13px;color:var(--gd);font-weight:600;letter-spacing:.04em}.nc b{display:block;font:500 22px/1.3 var(--serif);color:var(--ink);margin:6px 0}
.nc:hover b{text-decoration:underline;text-decoration-color:var(--g);text-underline-offset:4px}.nc small{color:var(--muted);font-size:15px;display:block}
.sec-h{display:flex;justify-content:space-between;align-items:end;gap:24px;flex-wrap:wrap}
/* admissions */
.adm .grid{display:grid;grid-template-columns:7fr 5fr;gap:70px;margin-top:56px}
.steps{list-style:none;padding:0;counter-reset:s}.steps li{counter-increment:s;display:grid;grid-template-columns:70px 1fr;padding:24px 0;border-top:1px solid var(--line)}
.steps li::before{content:"0" counter(s);font:500 34px/1 var(--serif);color:var(--g)}
.steps h3{font-size:24px}.steps p{color:var(--muted);margin-top:4px}
.docs{background:#fff;border:1px solid var(--line);padding:30px;border-radius:4px}.docs h3{font-size:24px;margin-bottom:12px}
.docs ul{list-style:none;padding:0}.docs li{display:flex;gap:10px;padding:10px 0;border-bottom:1px solid var(--line);font-size:15.5px}.docs li .ic{color:var(--g);width:18px;height:18px;margin-top:4px}
.grant{margin-top:70px;display:grid;grid-template-columns:1fr 1fr;background:var(--ink);color:#fff;border-radius:4px;overflow:hidden}
.grant>div{padding:48px}.grant h3{color:#fff;font-size:clamp(28px,3vw,40px)}.grant p{color:#B9D3CB;margin-top:16px}
.grant .f{background:#0A2E2A;font:500 15px/1.9 ui-monospace,Menlo,monospace;color:#CFE3DC;display:flex;flex-direction:column;justify-content:center}
.grant .f i{color:#8BE89A;font-style:normal}
.perks{display:grid;grid-template-columns:repeat(3,1fr);gap:0;margin-top:70px;border-top:1px solid var(--line)}
.perk{padding:28px 28px 28px 0;border-bottom:1px solid var(--line);display:flex;gap:16px}.perk .ic{width:28px;height:28px;color:var(--gd)}
.perk h3{font:600 16.5px var(--sans);color:var(--text)}.perk p{font-size:14.5px;color:var(--muted);margin-top:3px}
.faq{max-width:900px;margin-top:40px}.faq details{border-top:1px solid var(--line)}.faq details:last-child{border-bottom:1px solid var(--line)}
.faq summary{display:flex;justify-content:space-between;gap:24px;padding:22px 0;font:500 21px/1.35 var(--serif);color:var(--ink)}
.pm{width:16px;height:16px;position:relative;flex:none;margin-top:6px}.pm::before,.pm::after{content:"";position:absolute;left:0;top:7px;width:16px;height:1.6px;background:var(--gd);transition:transform .25s}.pm::after{transform:rotate(90deg)}
details[open] .pm::after{transform:rotate(0)}.faq p{padding:0 0 24px;color:var(--muted);max-width:760px}
/* contact */
.contact{background:var(--paper2)}.contact .grid{display:grid;grid-template-columns:5fr 6fr;gap:70px}
.cinfo{list-style:none;padding:0;margin-top:34px}.cinfo li{border-top:1px solid var(--line);padding:18px 0}.cinfo small{display:block;color:var(--muted);font-size:13px;letter-spacing:.08em;text-transform:uppercase}
.cinfo a{font:500 22px var(--serif);color:var(--ink);text-decoration:none}.cinfo a:hover{color:var(--gd)}
.form{background:#fff;padding:38px;border-radius:4px;border:1px solid var(--line)}.form h3{font-size:30px;margin-bottom:22px}
.form .btn{width:100%;justify-content:center;margin-top:6px;border:0}.form .note{font-size:13.5px;color:var(--muted);margin-top:14px}
footer{background:#081F1C;color:#B9D3CB;padding:80px 0 30px;font-size:15px}
.ft{display:grid;grid-template-columns:2fr 1fr 1fr 1fr;gap:40px}.ft h4{color:#fff;font:600 13px var(--sans);letter-spacing:.14em;text-transform:uppercase;margin-bottom:16px}
.ft a{display:block;text-decoration:none;padding:4px 0}.ft a:hover{color:#fff}.ft .brand b{color:#fff}.ft p{margin-top:16px;max-width:360px}
.fb{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;border-top:1px solid rgba(255,255,255,.12);margin-top:60px;padding-top:24px;font-size:13.5px;color:#8FB0A7}.fb a{text-decoration:none}
@media (max-width:1100px){.nav{display:none}.burger{display:grid}.hd .cta .btn-o{display:none}
 .nav.open{display:flex;position:fixed;left:0;right:0;bottom:0;top:84px;background:var(--paper);flex-direction:column;align-items:stretch;padding:20px 28px;overflow:auto;gap:0;z-index:60}
 .nav.open>a,.nav.open .has-mega>button{font-size:20px;padding:16px 0;border-bottom:1px solid var(--line);width:100%;justify-content:space-between}
 .nav.open .mega{position:static;width:auto;box-shadow:none;border:0;padding:4px 0 12px;grid-template-columns:1fr}
 .tgrid{grid-template-columns:repeat(3,1fr)}}
@media (max-width:900px){section{padding:76px 0}.w{padding:0 20px}
 .band .w{grid-template-columns:1fr;padding:0}.band{margin-top:0}.band a{border-right:0;border-bottom:1px solid var(--line)}
 .hero .w{padding-bottom:60px}.hero{min-height:78vh}
 .facts .w{grid-template-columns:1fr 1fr;gap:0 16px}.facts .w>div{padding:24px 8px 0 0}.facts{padding:56px 0 10px}.util .open{font-size:12.5px}.welcome .w,.pil,.adm .grid,.contact .grid,.grant{grid-template-columns:1fr;gap:36px}
 .pil:nth-child(even) figure{order:0}.pil{margin-top:60px}.pil img{aspect-ratio:4/3}.lv-grid,.wins,.ngrid{grid-template-columns:1fr}
 .day ol{grid-template-columns:1fr 1fr;gap:24px 12px;border-top:0}.day li{border-top:1.5px solid var(--ink)}
 .tgrid{grid-template-columns:1fr 1fr;gap:22px 14px}.mosaic{grid-template-columns:1fr 1fr;grid-auto-rows:170px}.gi:nth-child(4){grid-row:auto}
 .perks{grid-template-columns:1fr}.ft{grid-template-columns:1fr 1fr}.win:first-child{grid-column:auto}.util .hide-m{display:none}.grant>div{padding:30px}.form{padding:24px}
 .hd .cta .btn-p{padding:11px 14px;font-size:14px}.brand small{display:none}}
@media (max-width:420px){.hd .cta{display:none}}
'''
    lv = ''.join(f'''<article class="lv rv"><img src="{x['img']}" alt="" loading="lazy"><div><span class="age">{e(x['age'])} · {e(x['grades'])}</span><h3>{e(x['name'])}</h3><p>{e(x['text'])}</p>
<ul>{''.join(f'<li>{ic("check")}{e(f)}</li>' for f in x['facts'])}</ul><p class="entry"><b>Qabul:</b> {e(x['entry'])}</p>
<a class="lnk" href="#ariza" data-grade="{e(x['grade'])}">{e(x['grades'])}ga ariza →</a></div></article>''' for x in LEVELS)
    pil = ''.join(f'''<div class="pil rv"><figure><img src="{img}" alt="" loading="lazy"></figure><div><span class="n">0{i + 1} — yo'nalish</span><h3>{e(t)}</h3><p>{e(d)}</p>
<ul>{''.join(f'<li>{e(x)}</li>' for x in li)}</ul></div></div>''' for i, (t, d, li, img) in enumerate(PILLARS))
    day = ''.join(f'<li><b>{e(a)}</b><h3>{e(b)}</h3><p>{e(c)}</p></li>' for a, b, c in DAY)
    steps = ''.join(f'<li><span><h3>{e(a)}</h3><p>{e(b)}</p></span></li>' for a, b in STEPS)
    docs = ''.join(f'<li>{ic("check")}{e(d)}</li>' for d in DOCS)
    perks = ''.join(f'<div class="perk">{ic(i)}<div><h3>{e(t)}</h3><p>{e(d)}</p></div></div>' for i, t, d in PERKS)
    mega = lambda items: '<div class="mega">' + ''.join(f'<a href="{h}"><b>{e(t)}</b><small>{e(s)}</small></a>' for h, t, s in items) + '</div>'
    body = f'''
<div class="util"><div class="w"><span class="open"><i></i>Qabul ochiq: Pre-School va 1–8-sinflar</span>
<div class="r"><a class="hide-m" href="{PHONE_T}">+998 {PHONE}</a><a class="hide-m" href="{TGA}" target="_blank" rel="noopener">@ZISaloqa</a><span class="ln">{LANGS}</span></div></div></div>
<header data-header><div class="w hd">
<a class="brand" href="#main"><img src="{A}logo-256.jpg" alt="" width="48" height="48"><span><b>Zafar International School</b><small>Oltinko'l · 2026</small></span></a>
<nav class="nav" id="nav" data-menu aria-label="Asosiy menyu">
<div class="has-mega"><button type="button" data-mega aria-expanded="false">Maktab {ic('down')}</button>{mega([('#asoschi', "Asoschi so'zi", 'Zafar Ne\'matov maktab haqida'), ('#natijalar', 'Natijalar', 'Olimpiada, grant, hamkorlik'), ('#ustozlar', 'Ustozlar', 'Tajriba va video tanishuv'), ('#yangiliklar', 'Yangiliklar', 'Telegram kanaldan')])}</div>
<div class="has-mega"><button type="button" data-mega aria-expanded="false">Ta'lim {ic('down')}</button>{mega([('#bosqichlar', "Ta'lim bosqichlari", 'Pre-School, 1–4, 5–8-sinflar'), ('#yonalishlar', "Yo'nalishlar", "IT, ingliz tili, ildiz va tarbiya"), ('#kun', 'Kun tartibi', '08:25 dan 16:00 gacha'), ('#hayot', 'Maktab hayoti', 'Suratlar va videolar')])}</div>
<div class="has-mega"><button type="button" data-mega aria-expanded="false">Qabul {ic('down')}</button>{mega([('#qabul', 'Qabul bosqichlari', 'Ariza, test, suhbat, shartnoma'), ('#grant', 'ZIS Iqtidor Granti', "100 mln so'mlik fond"), ('#savollar', 'Savollar', 'Ota-onalar so\'raydi'), ('#ariza', 'Ariza va tashrif', 'Onlayn ariza qoldirish')])}</div>
<a href="#aloqa">Aloqa</a></nav>
<div class="cta"><a class="btn btn-o" href="#ariza" data-type="Maktabga tashrif">Tashrifga yozilish</a><a class="btn btn-p" href="#ariza" data-type="Qabulga ariza">Ariza topshirish</a></div>
<button class="burger" type="button" data-menu-btn aria-controls="nav" aria-expanded="false" aria-label="Menyu">{ic('menu')}</button>
</div></header>
<main id="main">
<section class="hero"><img src="{A}campus/sertifikatlar.webp" alt="ZIS o'quvchilari sertifikatlari bilan" fetchpriority="high">
<div class="w"><p class="kick">Oltinko'l · Andijon viloyati</p><h1>Xalqaro ta'lim, <em>milliy</em> ildiz.</h1>
<p>IT va ingliz tiliga ixtisoslashgan xususiy maktab. Pre-School va 1–8-sinflar. Davlat dasturi to'liq, ustiga dunyo bilan erkin muloqot.</p></div></section>
<div class="band"><div class="w">
<a href="#ariza" data-type="Qabulga ariza"><b>Ariza topshirish {ic('arrow')}</b><small>2 daqiqa: forma, telefon yoki Telegram orqali</small></a>
<a href="#ariza" data-type="Maktabga tashrif"><b>Maktabga tashrif {ic('arrow')}</b><small>Sinfxonalar, IT xona, oshxona va ustozlar</small></a>
<a href="#grant"><b>ZIS Iqtidor Granti {ic('arrow')}</b><small>100 mln so'mlik fond · 20%–100% chegirma</small></a></div></div>
<div class="facts"><div class="w">
<div class="rv"><b>TOP-10</b><span class="l">IRN imtihonida respublika bo'yicha 4-o'rin</span></div>
<div class="rv"><b><span data-count="100">100</span> mln</b><span class="l">so'mlik «ZIS Iqtidor Granti» fondi</span></div>
<div class="rv"><b data-count="12">12</b><span class="l">grant g'olibi, bosh grant — o'qish bepul</span></div>
<div class="rv"><b data-count="50" data-suffix="+">50+</b><span class="l">o'quvchi IRN olimpiadasida</span></div></div></div>
<section class="welcome" id="asoschi"><div class="w">
<figure class="rv"><img src="{A}founder/nyc.webp" alt="Zafar Ne'matov" loading="lazy"><figcaption>Zafar Ne'matov · Nyu-York, 2025</figcaption></figure>
<div class="body rv"><p class="kick">Asoschi so'zi</p><blockquote>“{e(QUOTE)}”</blockquote>
<p>Zafar International School 2026-yil sentyabrda eshiklarini ochdi. Birinchi oylarning o'zidayoq o'quvchilarimiz respublika olimpiadasida TOP-10 ga kirdi, 12 nafar bola grant yutdi.</p>
<p>Maqsadimiz: bola dunyo tillarini va texnologiyani o'rgansin, lekin ildizi ona tilida, odobi va mehrida qolsin.</p>
<div class="sign"><div><b>Zafar Ne'matov</b><small>Tadbirkor, maktab asoschisi</small></div></div></div></div></section>
<section class="levels" id="bosqichlar"><div class="w"><p class="kick">Ta'lim bosqichlari</p><h2>Har bir yoshga o'z yo'li</h2>
<p class="lead">Davlat dasturi to'liq o'tiladi. Ustiga har kuni ingliz tili, IT va mantiq.</p><div class="lv-grid">{lv}</div></div></section>
<section id="yonalishlar"><div class="w"><p class="kick">Yo'nalishlar</p><h2>Biz bolani faqat imtihonga emas, dunyoga tayyorlaymiz</h2>{pil}</div></section>
<section class="results" id="natijalar"><div class="w"><p class="kick">Natijalar</p><h2>Birinchi yilning o'zidayoq</h2>
<p class="lead">Maktab 2026-yil sentyabrda ochildi. Mana bir necha oydagi natijalar.</p>{chips('winsList')}
<div class="wins" id="winsList">{wins_cards('win')}</div></div></section>
<section class="day" id="kun"><div class="w"><p class="kick">Kun tartibi</p><h2>08:25 dan 16:00 gacha: hammasi o'ylangan</h2>
<p class="lead">Qishki kun tartibi (noyabr–fevral). Pre-School, 1–4 va 5–8-sinflar uchun jadvallar alohida tuziladi.</p><ol>{day}</ol></div></section>
<section id="ustozlar" style="padding-top:20px"><div class="w"><div class="sec-h"><div><p class="kick">Ustozlar</p><h2>Bolangizni kim o'qitadi</h2></div><p class="lead" style="margin:0">Ustozni bosing: tajribasi, yondashuvi va video tanishuv.</p></div>
<div class="tgrid">{teacher_cards('tc')}</div></div></section>
<section class="life" id="hayot"><div class="w"><p class="kick">Maktab hayoti</p><h2>Darsdan tashqari ham maktab</h2>
<div class="mosaic">{gallery_items('gi')}</div>
<div data-rail><div class="rail-h"><h3 style="font-size:32px">Videolavhalar</h3><div class="arrows"><button type="button" data-dir="-1" aria-label="Orqaga">‹</button><button type="button" data-dir="1" aria-label="Oldinga">›</button></div></div>
<div class="rail">{video_cards('vc')}</div></div></div></section>
<section id="yangiliklar"><div class="w"><div class="sec-h"><div><p class="kick">Yangiliklar</p><h2>Maktabda nima bo'lyapti</h2></div><a class="lnk" href="{TG}" target="_blank" rel="noopener">Barcha yangiliklar Telegram kanalda →</a></div>
<div class="ngrid">{news_cards('nc')}</div></div></section>
<section class="adm" id="qabul" style="border-top:1px solid var(--line)"><div class="w"><p class="kick">Qabul 2026–2027</p><h2>Tanlov: sifatning boshlanishi</h2>
<p class="lead">Pre-School va 1–8-sinflarga qabul ochiq. O'rinlar soni cheklangan. Natija bolaning kelajagi haqidagi hukm emas: har bir bola o'z vaqtida ochiladi.</p>
<div class="grid"><ol class="steps">{steps}</ol><div class="docs rv"><h3>Kerakli hujjatlar</h3><ul>{docs}</ul></div></div>
<div class="grant rv" id="grant"><div><p class="kick" style="color:#8BE89A">ZIS Iqtidor Granti</p><h3>100 000 000 so'mlik grant: o'rin uchun emas, ball uchun.</h3>
<p>5–8-sinf o'quvchilari uchun. Matematika, ingliz tili, mantiq va o'qib tushunish. O'quvchi boshqalar bilan emas, o'zi bilan kurashadi. Natija va intizom saqlansa, grant keyingi davrlarda ham saqlanadi.</p></div>
<div class="f"><span># yakuniy ball qanday hisoblanadi</span><span>yakuniy = test × <i>0.7</i> + suhbat × <i>0.3</i></span><span>agar yakuniy ≥ <i>60</i>:</span><span>&nbsp;&nbsp;&nbsp;&nbsp;grant = <i>"20% … 100%"</i></span></div></div>
<div class="perks">{perks}</div></div></section>
<section id="savollar" style="padding-top:0"><div class="w"><p class="kick">Savollar</p><h2>Ota-onalar so'raydi, biz javob beramiz</h2>{faq()}</div></section>
<section class="contact" id="aloqa"><div class="w grid"><div><p class="kick">Aloqa</p><h2>Kelib, o'z ko'zingiz bilan ko'ring</h2>
<p class="lead">"Yuz marta eshitgandan bir marta ko'rgan yaxshi." Maktab bilan tanishing, savollaringizga xotirjam javob oling.</p>
<ul class="cinfo"><li><small>Telefon</small><a href="{PHONE_T}">+998 {PHONE}</a></li><li><small>Aloqa markazi · Telegram</small><a href="{TGA}" target="_blank" rel="noopener">@ZISaloqa</a></li>
<li><small>Manzil · {LANDMARK}</small><a href="{MAP}" target="_blank" rel="noopener">{STREET} ↗</a></li><li><small>Ish vaqti</small><a href="{PHONE_T}">Du–Ju · 08:00–18:00</a></li></ul></div>
<form class="form" id="ariza" data-apply novalidate><h3>Ariza yoki tashrif</h3>{form_fields('a', True)}
<button class="btn btn-p" type="submit">Yuborish {ic('arrow')}</button><p class="note">{FORM_NOTE}</p></form></div></section>
</main>
<footer><div class="w"><div class="ft"><div><a class="brand" href="#main"><img src="{A}logo-256.jpg" alt="" width="48" height="48"><span><b>Zafar International School</b></span></a>
<p>Xalqaro ta'limga milliy yondashuv. {STREET}, {LANDMARK}.</p></div>
<div><h4>Maktab</h4><a href="#asoschi">Asoschi so'zi</a><a href="#natijalar">Natijalar</a><a href="#ustozlar">Ustozlar</a><a href="#yangiliklar">Yangiliklar</a></div>
<div><h4>Qabul</h4><a href="#qabul">Bosqichlar</a><a href="#grant">Grant</a><a href="#savollar">Savollar</a><a href="#ariza">Ariza</a></div>
<div><h4>Ijtimoiy tarmoqlar</h4><a href="{TG}" target="_blank" rel="noopener">Telegram kanal</a><a href="{IG}" target="_blank" rel="noopener">Instagram</a><a href="{YT}" target="_blank" rel="noopener">YouTube</a></div></div>
<div class="fb"><span>© <span data-year>2026</span> Zafar International School</span><a href="https://xojimurodbektemirov.uz/" target="_blank" rel="noopener">Developed by Master Xojimurod</a></div></div></footer>
{mbar()}'''
    return page('akademiya', 'Akademiya', fonts, css, body, '#0E3D38')


# =====================================================================================
# 2 — OILA: parent-first school site (age picker, collage hero, guided 3-step form,
#     gallery with categories). Warm, rounded, calm.
# =====================================================================================
def oila():
    fonts = 'family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Figtree:wght@400;500;600;700'
    css = '''
:root{--ink:#12302B;--g:#2DB441;--gd:#1E8A3C;--cream:#FFF8EE;--sand:#F6EBDA;--card:#fff;--line:#EADFCB;--muted:#62706B;--sun:#FFC44D;--coral:#F2785C;--d:"Bricolage Grotesque",system-ui,sans-serif;--b:"Figtree",system-ui,sans-serif}
body{font:17px/1.65 var(--b);color:var(--ink);background:var(--cream)}
.w{max-width:1200px;margin:0 auto;padding:0 24px}
h1,h2,h3{font-family:var(--d);line-height:1.06;letter-spacing:-.02em;font-weight:700}
h2{font-size:clamp(34px,4.6vw,58px)}
.tag{display:inline-flex;align-items:center;gap:8px;background:#fff;border:1px solid var(--line);padding:7px 14px;border-radius:999px;font-weight:600;font-size:14px;margin-bottom:18px}
.tag i{width:8px;height:8px;border-radius:50%;background:var(--g)}
.lead{font-size:19px;color:var(--muted);max-width:620px;margin-top:14px}
section{padding:100px 0}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;padding:16px 26px;border-radius:999px;font-weight:700;font-size:16px;text-decoration:none;border:0;transition:transform .15s,background .2s}
.btn:active{transform:scale(.98)}.btn .ic{width:18px;height:18px}
.btn-p{background:var(--ink);color:#fff}.btn-p:hover{background:#1b4740}
.btn-g{background:var(--g);color:#06301A}.btn-g:hover{background:#3ac24e}
.btn-l{background:#fff;color:var(--ink);border:1.5px solid var(--line)}.btn-l:hover{border-color:var(--ink)}
header{position:sticky;top:0;z-index:50;background:rgba(255,248,238,.92);backdrop-filter:saturate(1.4) blur(10px);-webkit-backdrop-filter:saturate(1.4) blur(10px);transition:box-shadow .2s}
header.stuck{box-shadow:0 1px 0 var(--line)}
.hd{display:flex;align-items:center;gap:20px;min-height:76px}
.brand{display:flex;align-items:center;gap:11px;text-decoration:none;margin-right:auto}.brand img{width:44px;height:44px;border-radius:12px}
.brand b{font:800 18px/1 var(--d);letter-spacing:-.01em}.brand small{display:block;font-size:12.5px;color:var(--muted);margin-top:3px}
.nav{display:flex;gap:2px}.nav a{padding:9px 14px;border-radius:999px;text-decoration:none;font-weight:600;font-size:15.5px}
.nav a:hover,.nav a.on{background:#fff}
.lang{display:flex;gap:2px;font-size:13.5px;font-weight:700}.lang a{padding:6px 8px;border-radius:8px;text-decoration:none;color:var(--muted)}.lang a[aria-current]{color:var(--ink);background:#fff}
.burger{display:none;width:46px;height:46px;border-radius:50%;border:1.5px solid var(--line);background:#fff;place-items:center}
/* hero */
.hero{padding:40px 0 90px}.hero .w{display:grid;grid-template-columns:1.05fr 1fr;gap:56px;align-items:center}
.hero h1{font-size:clamp(44px,6vw,80px)}
.hero h1 .hl{position:relative;white-space:nowrap}.hero h1 .hl::after{content:"";position:absolute;left:-2%;right:-2%;bottom:.06em;height:.3em;background:var(--sun);z-index:-1;border-radius:4px}
.hero p.lead{font-size:20px}
.hero .acts{display:flex;gap:12px;flex-wrap:wrap;margin-top:32px}
.trust{display:flex;gap:26px;margin-top:40px;flex-wrap:wrap}.trust div{display:flex;flex-direction:column}.trust b{font:800 30px/1 var(--d)}.trust span{font-size:14px;color:var(--muted);margin-top:6px;max-width:150px}
.collage{position:relative;height:600px}
.collage img{position:absolute;object-fit:cover;border-radius:28px;box-shadow:0 30px 60px -20px rgba(18,48,43,.35)}
.c1{left:0;top:30px;width:56%;height:420px}.c2{right:0;top:0;width:40%;height:270px}.c3{right:4%;bottom:0;width:48%;height:300px}
.chip{position:absolute;background:#fff;border-radius:18px;padding:12px 16px;box-shadow:0 16px 34px -10px rgba(18,48,43,.3);font-weight:700;font-size:14.5px;display:flex;gap:10px;align-items:center;line-height:1.25}
.chip small{display:block;font-weight:500;color:var(--muted);font-size:12.5px}.chip .dot{width:36px;height:36px;border-radius:12px;display:grid;place-items:center;font:800 14px var(--d)}
.k1{left:-18px;bottom:110px}.k1 .dot{background:var(--sun)}.k2{right:-10px;top:300px}.k2 .dot{background:#DDF5E1;color:var(--gd)}
/* age picker */
.picker{background:var(--ink);color:#fff;border-radius:36px;padding:56px;margin-top:-30px}
.picker h2{color:#fff;font-size:clamp(30px,3.8vw,46px)}
.tabs{display:flex;gap:10px;flex-wrap:wrap;margin:28px 0 34px}
.tabs button{border:1.5px solid rgba(255,255,255,.25);background:transparent;color:#fff;border-radius:999px;padding:12px 20px;font-weight:700;font-size:16px;display:flex;flex-direction:column;align-items:flex-start;line-height:1.2}
.tabs button small{font-weight:500;font-size:13px;opacity:.7}
.tabs button[aria-selected=true]{background:var(--sun);border-color:var(--sun);color:var(--ink)}
.panel{display:grid;grid-template-columns:1fr 1.1fr;gap:40px;align-items:center}
.panel img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:24px}
.panel h3{font-size:36px;color:#fff}.panel p{color:#C9DDD6;margin-top:10px}
.panel ul{list-style:none;padding:0;margin:20px 0;display:grid;gap:10px}.panel li{display:flex;gap:10px;align-items:flex-start}.panel li .ic{color:var(--sun);width:20px;height:20px;margin-top:3px}
.panel .entry{background:rgba(255,255,255,.08);border-radius:16px;padding:14px 16px;font-size:15px;color:#DCEAE5;margin-bottom:22px}
/* why */
.why{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:50px}
.wc{background:var(--card);border-radius:28px;overflow:hidden;border:1px solid var(--line);display:flex;flex-direction:column}
.wc img{width:100%;aspect-ratio:16/11;object-fit:cover}.wc div{padding:24px 26px 28px}.wc h3{font-size:26px}.wc p{color:var(--muted);margin:8px 0 14px}
.wc ul{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:6px}.wc li{background:var(--sand);border-radius:999px;padding:5px 12px;font-size:13.5px;font-weight:600}
/* perks */
.perks{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:46px}
.perk{background:#fff;border-radius:22px;padding:24px;display:flex;gap:16px;align-items:flex-start;border:1px solid var(--line)}
.perk .ic{width:46px;height:46px;padding:11px;border-radius:14px;background:#E6F6E9;color:var(--gd)}
.perk:nth-child(3n+2) .ic{background:#FFF1CF;color:#9A6A00}.perk:nth-child(3n) .ic{background:#FDE5DE;color:#B44A2F}
.perk h3{font:700 18px var(--b);letter-spacing:0}.perk p{font-size:15px;color:var(--muted);margin-top:2px}
/* day */
.dayw{background:var(--sand);border-radius:36px;padding:60px;margin-top:0}
.tl{list-style:none;padding:0;display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin-top:40px}
.tl li{background:#fff;border-radius:20px;padding:20px}.tl b{font:800 22px var(--d);color:var(--gd)}.tl h3{font:700 16px var(--b);margin:8px 0 4px;letter-spacing:0}.tl p{font-size:14px;color:var(--muted)}
/* results */
.bento{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:46px}
.bx{background:#fff;border-radius:24px;padding:26px;border:1px solid var(--line);display:flex;flex-direction:column;justify-content:space-between;gap:14px;min-height:200px;overflow:hidden}
.bx img{display:none}
.bx:first-child{grid-column:span 2;background:var(--g);border-color:var(--g)}.bx:first-child p,.bx:first-child small{color:#0B3A1C}
.w-big{font:800 44px/1 var(--d);display:block;margin-bottom:8px}.bx h3{font:700 19px/1.3 var(--b);letter-spacing:0}.bx p{font-size:15px;color:var(--muted);margin-top:6px}.bx small{font-size:12.5px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);display:block;margin-top:10px}
/* teachers */
.rail-h{display:flex;justify-content:space-between;align-items:end;gap:20px;flex-wrap:wrap}
.arrows{display:flex;gap:8px}.arrows button{width:50px;height:50px;border-radius:50%;border:1.5px solid var(--line);background:#fff;font-size:22px}.arrows button:hover{border-color:var(--ink)}
.rail{display:flex;gap:18px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;margin-top:36px;padding:4px 2px 10px}.rail::-webkit-scrollbar{display:none}
.tc{flex:none;width:260px;scroll-snap-align:start;background:#fff;border:1px solid var(--line);border-radius:26px;padding:10px;text-align:left;transition:transform .2s,box-shadow .2s}
.tc:hover{transform:translateY(-4px);box-shadow:0 20px 40px -20px rgba(18,48,43,.35)}
.tc img{width:100%;aspect-ratio:1;object-fit:cover;object-position:top;border-radius:18px}
.t-meta{display:block;padding:14px 8px 8px}.t-meta b{display:block;font:700 18px/1.25 var(--d)}.t-meta small{display:block;color:var(--muted);font-size:14px;margin-top:3px}
.t-meta em{display:inline-block;font-style:normal;margin-top:10px;background:#FFF1CF;padding:4px 10px;border-radius:999px;font-size:13px;font-weight:700}
.vc{flex:none;width:220px;scroll-snap-align:start;background:none;border:0;padding:0;text-align:left;position:relative}
.vc img{width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:24px}.vc .pl{position:absolute;left:14px;top:14px;width:42px;height:42px;border-radius:50%;background:var(--sun);display:grid;place-items:center}.vc .pl .ic{width:16px;height:16px}
.vc b{display:block;font-weight:700;margin-top:10px;font-size:15px;line-height:1.35}.vc small{color:var(--muted);font-size:13px}
/* gallery */
.chips{display:flex;gap:8px;flex-wrap:wrap;margin-top:26px}
.chips button{background:#fff;border:1.5px solid var(--line);border-radius:999px;padding:9px 18px;font-weight:700;font-size:14.5px}
.chips button[aria-pressed=true]{background:var(--ink);color:#fff;border-color:var(--ink)}
.gal{columns:4 240px;column-gap:14px;margin-top:26px}.gi{display:block;margin-bottom:14px;border-radius:22px;overflow:hidden;position:relative;break-inside:avoid}
.gi img{width:100%;transition:transform .5s}.gi:hover img{transform:scale(1.04)}
.gi span{position:absolute;left:10px;bottom:10px;right:10px;background:rgba(255,255,255,.94);border-radius:12px;padding:8px 12px;font-weight:700;font-size:13.5px}
/* admissions */
.adm{display:grid;grid-template-columns:1fr 1.05fr;gap:50px;align-items:start}
.steps{list-style:none;padding:0;margin-top:30px;display:grid;gap:12px;counter-reset:s}
.steps li{counter-increment:s;background:#fff;border:1px solid var(--line);border-radius:20px;padding:18px 20px;display:flex;gap:16px;align-items:flex-start}
.steps li::before{content:counter(s);flex:none;width:38px;height:38px;border-radius:12px;background:var(--sun);display:grid;place-items:center;font:800 17px var(--d)}
.steps h3{font:700 18px var(--b);letter-spacing:0}.steps p{font-size:15px;color:var(--muted)}
.docs{margin-top:22px;background:var(--sand);border-radius:20px;padding:20px 22px}.docs b{display:block;margin-bottom:8px}.docs ul{padding-left:20px;font-size:15px;color:var(--muted)}
.form{background:#fff;border-radius:32px;padding:34px;box-shadow:0 40px 80px -40px rgba(18,48,43,.4);position:sticky;top:96px}
.form h3{font-size:30px}.form .sub{color:var(--muted);margin:6px 0 20px;font-size:15px}
.prog{height:6px;background:var(--sand);border-radius:99px;overflow:hidden;margin-bottom:8px}.prog i{display:block;height:100%;background:var(--g);transition:width .3s;width:33%}
.stl{font-size:13px;font-weight:700;color:var(--muted);margin-bottom:16px;display:block}
.step h4{font:700 19px var(--d);margin-bottom:14px}
.navb{display:flex;gap:10px;margin-top:6px}.navb .btn{flex:1}
.form .note{font-size:13px;color:var(--muted);margin-top:14px}
.sum{background:var(--cream);border-radius:16px;padding:14px 16px;font-size:15px;margin-bottom:14px}
.fld input,.fld select,.fld textarea{border-radius:14px;background:var(--cream);border-color:var(--line)}
/* faq */
.faq{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:40px;align-items:start}
.faq details{background:#fff;border:1px solid var(--line);border-radius:22px;padding:0 22px}
.faq summary{display:flex;justify-content:space-between;gap:16px;padding:20px 0;font-weight:700;font-size:17px}
.pm{width:28px;height:28px;border-radius:50%;background:var(--sand);position:relative;flex:none}.pm::before,.pm::after{content:"";position:absolute;left:8px;top:13px;width:12px;height:2px;background:var(--ink);transition:transform .25s}.pm::after{transform:rotate(90deg)}
details[open] .pm{background:var(--sun)}details[open] .pm::after{transform:rotate(0)}.faq p{color:var(--muted);padding-bottom:20px;font-size:15.5px}
/* news + contact */
.ngrid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:40px}
.nc{background:#fff;border:1px solid var(--line);border-radius:24px;overflow:hidden;text-decoration:none;display:flex;flex-direction:column}
.nc img{width:100%;aspect-ratio:16/10;object-fit:cover}.nc span{padding:20px 22px 24px}.nc time{font-size:13px;font-weight:700;color:var(--gd)}
.nc b{display:block;font:700 19px/1.3 var(--d);margin:6px 0}.nc small{color:var(--muted);font-size:14.5px;display:block}
.visit{background:var(--g);border-radius:36px;padding:56px;display:grid;grid-template-columns:1.3fr 1fr;gap:30px;align-items:center;color:#06301A}
.visit h2{font-size:clamp(30px,3.6vw,46px)}.visit p{margin-top:10px;font-size:18px}
.vlist{display:grid;gap:10px}.vlist a{background:rgba(255,255,255,.9);border-radius:18px;padding:16px 18px;text-decoration:none;display:flex;gap:12px;align-items:center;font-weight:700}
.vlist a small{display:block;font-weight:500;color:var(--muted);font-size:13px}
footer{padding:60px 0 30px;color:var(--muted);font-size:15px}
.ft{display:flex;justify-content:space-between;gap:30px;flex-wrap:wrap;border-top:1px solid var(--line);padding-top:36px}
.ft nav{display:flex;gap:18px;flex-wrap:wrap}.ft a{text-decoration:none}.ft a:hover{color:var(--ink)}
@media (max-width:1020px){.nav,.lang{display:none}.burger{display:grid}.hd>.btn{display:none}
 .nav.open{display:flex;position:fixed;left:0;right:0;bottom:0;top:76px;background:var(--cream);flex-direction:column;padding:20px 24px;gap:4px;z-index:60}
 .nav.open a{font-size:22px;padding:14px 18px;background:#fff}
 .tl{grid-template-columns:repeat(3,1fr)}.bento{grid-template-columns:1fr 1fr}}
@media (max-width:860px){section{padding:70px 0}.hero .w,.panel,.adm,.visit{grid-template-columns:1fr}.hero{padding-top:10px}
 .collage{height:420px}.c1{height:300px}.c2{height:190px}.c3{height:210px}.k2{top:200px}
 .picker,.dayw,.visit{padding:30px 22px;border-radius:28px}.why,.perks,.ngrid,.faq{grid-template-columns:1fr}.tl{grid-template-columns:1fr 1fr}
 .bento{grid-template-columns:1fr}.bx:first-child{grid-column:auto}
 .form{position:static;padding:24px}.tabs{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.tabs button{border-radius:16px;padding:10px 12px;font-size:15px}}
'''
    tabs = ''.join(f'<button type="button" role="tab" id="t-{x["key"]}" aria-controls="p-{x["key"]}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}" data-grade="{e(x["grade"])}">{e(x["age"])}<small>{e(x["grades"])}</small></button>' for i, x in enumerate(LEVELS))
    panels = ''.join(f'''<div class="panel" role="tabpanel" id="p-{x['key']}" aria-labelledby="t-{x['key']}"{'' if i == 0 else ' hidden'}><img src="{x['img']}" alt="" loading="lazy">
<div><h3>{e(x['name'])}</h3><p>{e(x['text'])}</p><ul>{''.join(f'<li>{ic("check")}{e(f)}</li>' for f in x['facts'])}</ul><p class="entry"><b>Qabul:</b> {e(x['entry'])}</p>
<a class="btn btn-g" href="#ariza" data-grade="{e(x['grade'])}">{e(x['grades'])}ga ariza {ic('arrow')}</a></div></div>''' for i, x in enumerate(LEVELS))
    why = ''.join(f'<article class="wc rv"><img src="{img}" alt="" loading="lazy"><div><h3>{e(t)}</h3><p>{e(d)}</p><ul>{"".join(f"<li>{e(x)}</li>" for x in li)}</ul></div></article>' for t, d, li, img in PILLARS)
    perks = ''.join(f'<div class="perk rv">{ic(i)}<div><h3>{e(t)}</h3><p>{e(d)}</p></div></div>' for i, t, d in PERKS)
    day = ''.join(f'<li><b>{e(a)}</b><h3>{e(b)}</h3><p>{e(c)}</p></li>' for a, b, c in DAY)
    steps = ''.join(f'<li><span><h3>{e(a)}</h3><p>{e(b)}</p></span></li>' for a, b in STEPS)
    cats = sorted({g.get('turkum', '') for g in GALLERY if g.get('turkum')})
    gchips = '<div class="chips" data-filter="galList" role="group" aria-label="Turkum"><button type="button" data-f="all" aria-pressed="true">Barchasi</button>' + ''.join(f'<button type="button" data-f="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in cats) + '</div>'
    from v2_common import grade_options
    body = f'''
<header data-header><div class="w hd">
<a class="brand" href="#main"><img src="{A}logo-256.jpg" alt="" width="44" height="44"><span><b>Zafar School</b><small>Oltinko'l · xususiy maktab</small></span></a>
<nav class="nav" id="nav" data-menu data-spy aria-label="Asosiy menyu"><a href="#bosqich">Bosqichlar</a><a href="#nega">Nega ZIS</a><a href="#ustozlar">Ustozlar</a><a href="#hayot">Hayot</a><a href="#qabul">Qabul</a><a href="#savollar">Savollar</a></nav>
<span class="lang">{LANGS}</span><a class="btn btn-p" href="#ariza">Ariza qoldirish</a>
<button class="burger" type="button" data-menu-btn aria-controls="nav" aria-expanded="false" aria-label="Menyu">{ic('menu')}</button></div></header>
<main id="main">
<section class="hero"><div class="w"><div>
<span class="tag"><i></i>2026–2027: Pre-School va 1–8-sinflarga qabul</span>
<h1>Ingliz tili, IT va <span class="hl">mustahkam</span> ildiz.</h1>
<p class="lead">Biz bolani faqat imtihonga emas, dunyo bilan erkin muloqot qilishga va texnologiya yaratishga tayyorlaymiz. Ildizi esa ona tilida qoladi.</p>
<div class="acts"><a class="btn btn-p" href="#bosqich">Farzandim uchun mos sinf {ic('arrow')}</a><a class="btn btn-l" href="{PHONE_T}">{ic('phone')} {PHONE}</a></div>
<div class="trust"><div><b>TOP-10</b><span>IRN imtihonida respublika bo'yicha</span></div><div><b>12</b><span>grant g'olibi birinchi yilda</span></div><div><b>3 mahal</b><span>issiq ovqat maktabda</span></div></div></div>
<div class="collage" aria-hidden="true"><img class="c1" src="{A}campus/oquvchilar.webp" alt=""><img class="c2" src="{A}campus/it-xona.webp" alt=""><img class="c3" src="{A}campus/doska.webp" alt="">
<span class="chip k1"><span class="dot">18</span><span>bola guruhda<small>Pre-School</small></span></span><span class="chip k2"><span class="dot">EN</span><span>Har kuni ingliz tili<small>Pre-School'dan boshlab</small></span></span></div></div></section>
<div class="w" id="bosqich"><div class="picker rv"><h2>Farzandingiz necha yoshda?</h2>
<div class="tabs" role="tablist" aria-label="Yosh">{tabs}</div>{panels}</div></div>
<section id="nega"><div class="w"><span class="tag"><i></i>Nega ZIS</span><h2>Uch ustun, bitta maqsad</h2><div class="why">{why}</div>
<div class="perks">{perks}</div></div></section>
<div class="w"><div class="dayw rv"><span class="tag"><i></i>Bir kun maktabda</span><h2>08:25 dan 16:00 gacha</h2><p class="lead">Qishki kun tartibi (noyabr–fevral). Jadvallar har bosqich uchun alohida tuziladi.</p><ol class="tl">{day}</ol></div></div>
<section id="natijalar"><div class="w"><span class="tag"><i></i>Birinchi yilning o'zidayoq</span><h2>Natijalar</h2><p class="lead">Maktab 2026-yil sentyabrda ochildi. Mana bir necha oydagi natijalar.</p>
<div class="bento">{wins_cards('bx rv')}</div></div></section>
<section id="ustozlar" style="padding-top:0"><div class="w" data-rail><div class="rail-h"><div><span class="tag"><i></i>Ustozlar</span><h2>Farzandingizni kim o'qitadi</h2></div>
<div class="arrows"><button type="button" data-dir="-1" aria-label="Orqaga">‹</button><button type="button" data-dir="1" aria-label="Oldinga">›</button></div></div>
<div class="rail">{teacher_cards('tc')}</div></div></section>
<section id="hayot" style="padding-top:0"><div class="w"><span class="tag"><i></i>Maktab hayoti</span><h2>Suratlarda</h2>{gchips}
<div class="gal" id="galList">{gallery_items('gi')}</div>
<div data-rail style="margin-top:60px"><div class="rail-h"><h3 style="font-size:32px">Videolar</h3><div class="arrows"><button type="button" data-dir="-1" aria-label="Orqaga">‹</button><button type="button" data-dir="1" aria-label="Oldinga">›</button></div></div>
<div class="rail">{video_cards('vc')}</div></div></div></section>
<section id="qabul" style="padding-top:0"><div class="w adm"><div><span class="tag"><i></i>Qabul</span><h2>To'rt qadam</h2>
<p class="lead">O'rinlar soni cheklangan. Natija bolaning kelajagi haqidagi hukm emas: har bir bola o'z vaqtida ochiladi.</p>
<ol class="steps">{steps}</ol><div class="docs"><b>Kerakli hujjatlar</b><ul>{''.join(f'<li>{e(d)}</li>' for d in DOCS)}</ul></div></div>
<form class="form" id="ariza" data-apply data-steps novalidate><h3>Ariza qoldirish</h3><p class="sub">Uch qisqa qadam. Aloqa markazi o'zi qo'ng'iroq qiladi.</p>
<div class="prog"><i data-progress></i></div><span class="stl">Qadam <span data-steplabel>1 / 3</span></span>
<div class="step"><h4>Farzandingiz haqida</h4><div class="fld"><label for="bchild">Farzand ismi</label><input id="bchild" name="child" maxlength="80" required><small class="err"></small></div>
<div class="fld"><label for="bgrade">Qaysi sinfga?</label><select id="bgrade" name="grade">{grade_options()}</select></div><div class="navb"><button class="btn btn-p" data-next>Davom etish {ic('arrow')}</button></div></div>
<div class="step" hidden><h4>Siz bilan aloqa</h4><div class="fld"><label for="bparent">Ota-ona ismi</label><input id="bparent" name="parent" autocomplete="name" maxlength="80" required><small class="err"></small></div>
<div class="fld"><label for="bphone">Telefon</label><input id="bphone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+998 90 123 45 67" maxlength="20" required><small class="err"></small></div>
<div class="navb"><button class="btn btn-l" data-prev>Orqaga</button><button class="btn btn-p" data-next>Davom etish {ic('arrow')}</button></div></div>
<div class="step" hidden><h4>Oxirgi qadam</h4><div class="fld"><label for="bmsg">Izoh <span class="opt">(ixtiyoriy)</span></label><textarea id="bmsg" name="message" rows="3" maxlength="500" placeholder="Masalan: qachon qo'ng'iroq qilish qulay"></textarea></div>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<div class="navb"><button class="btn btn-l" data-prev>Orqaga</button><button class="btn btn-g" type="submit">Yuborish {ic('send')}</button></div></div>
<p class="note">{FORM_NOTE}</p></form></div></section>
<section id="savollar" style="padding-top:0"><div class="w"><span class="tag"><i></i>Savollar</span><h2>Ota-onalar so'raydi</h2>{faq()}</div></section>
<section id="yangiliklar" style="padding-top:0"><div class="w"><div class="rail-h"><div><span class="tag"><i></i>Yangiliklar</span><h2>So'nggi xabarlar</h2></div><a class="btn btn-l" href="{TG}" target="_blank" rel="noopener">Telegram kanal {ic('arrow')}</a></div>
<div class="ngrid">{news_cards('nc')}</div></div></section>
<div class="w" id="aloqa"><div class="visit rv"><div><h2>Maktabni o'z ko'zingiz bilan ko'ring</h2><p>Sinfxonalar, kompyuter xonasi, oshxona va ustozlar bilan tanishing. "Ochiq eshiklar kuni" muntazam o'tkaziladi.</p>
<p style="margin-top:22px"><a class="btn btn-p" href="#ariza" data-grade="1-sinf">Tashrifga yozilish {ic('arrow')}</a></p></div>
<div class="vlist"><a href="{PHONE_T}">{ic('phone')}<span>+998 {PHONE}<small>Du–Ju · 08:00–18:00</small></span></a><a href="{TGA}" target="_blank" rel="noopener">{ic('send')}<span>@ZISaloqa<small>Aloqa markazi · Telegram</small></span></a>
<a href="{MAP}" target="_blank" rel="noopener">{ic('pin')}<span>{STREET}<small>{LANDMARK}</small></span></a></div></div></div>
</main>
<footer><div class="w ft"><span>© <span data-year>2026</span> Zafar International School</span>
<nav aria-label="Ijtimoiy tarmoqlar"><a href="{TG}" target="_blank" rel="noopener">Telegram</a><a href="{IG}" target="_blank" rel="noopener">Instagram</a><a href="{YT}" target="_blank" rel="noopener">YouTube</a><a href="https://xojimurodbektemirov.uz/" target="_blank" rel="noopener">Developed by Master Xojimurod</a></nav></div></footer>
{mbar()}'''
    return page('oila', 'Oila', fonts, css, body, '#FFF8EE')


# =====================================================================================
# 3 — KELAJAK: university / STEM structure (video wall hero, chapter index,
#     programme tabs, interactive grant calculator, results timeline). Dark.
# =====================================================================================
def kelajak():
    fonts = 'family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500;600'
    css = '''
:root{--bg:#07130F;--bg2:#0C1D18;--bg3:#12281F;--line:rgba(255,255,255,.1);--t:#E9F2EE;--m:#93ABA3;--lime:#8BE89A;--g:#2DB441;--d:"Space Grotesk",system-ui,sans-serif;--b:"Inter",system-ui,sans-serif;--mono:"JetBrains Mono",ui-monospace,monospace}
body{font:16.5px/1.65 var(--b);color:var(--t);background:var(--bg)}
.w{max-width:1280px;margin:0 auto;padding:0 28px}
h1,h2,h3{font-family:var(--d);font-weight:600;letter-spacing:-.03em;line-height:1.02}
h2{font-size:clamp(36px,5vw,66px)}
.idx{font:500 13px var(--mono);color:var(--lime);letter-spacing:.06em;display:block;margin-bottom:18px}
.lead{color:var(--m);font-size:18px;max-width:600px;margin-top:16px}
section{padding:120px 0;border-top:1px solid var(--line)}
.btn{display:inline-flex;align-items:center;gap:10px;padding:15px 24px;border-radius:10px;font-weight:600;text-decoration:none;border:1px solid transparent;transition:background .2s,border-color .2s,color .2s}
.btn .ic{width:18px;height:18px}.btn-l{background:var(--lime);color:#06210F}.btn-l:hover{background:#a6f0b2}
.btn-o{border-color:var(--line);color:var(--t)}.btn-o:hover{border-color:var(--lime);color:var(--lime)}
header{position:fixed;top:0;left:0;right:0;z-index:50;transition:background .25s,border-color .25s;border-bottom:1px solid transparent}
header.stuck{background:rgba(7,19,15,.9);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-color:var(--line)}
.hd{display:flex;align-items:center;gap:22px;min-height:76px}
.brand{display:flex;gap:11px;align-items:center;text-decoration:none;margin-right:auto}.brand img{width:40px;height:40px;border-radius:10px}
.brand b{font:600 17px var(--d);letter-spacing:-.01em}.brand small{display:block;font:500 11px var(--mono);color:var(--m);letter-spacing:.1em}
.nav{display:flex;gap:4px}.nav a{padding:8px 12px;text-decoration:none;color:var(--m);font-weight:500;font-size:15px;border-radius:8px}.nav a:hover,.nav a.on{color:var(--t);background:rgba(255,255,255,.06)}
.lang{display:flex;font:500 12.5px var(--mono)}.lang a{padding:6px 7px;text-decoration:none;color:var(--m)}.lang a[aria-current]{color:var(--lime)}
.burger{display:none;width:44px;height:44px;border-radius:10px;border:1px solid var(--line);background:none;place-items:center;color:var(--t)}
/* hero */
.hero{min-height:100vh;padding:120px 0 0;border:0;display:flex;flex-direction:column;position:relative;overflow:hidden}
.hero::before{content:"";position:absolute;inset:0;background-image:linear-gradient(var(--line) 1px,transparent 1px),linear-gradient(90deg,var(--line) 1px,transparent 1px);background-size:80px 80px;mask-image:radial-gradient(ellipse at 70% 30%,#000 20%,transparent 70%);-webkit-mask-image:radial-gradient(ellipse at 70% 30%,#000 20%,transparent 70%);opacity:.5}
.hero .w{position:relative;display:grid;grid-template-columns:1.1fr 1fr;gap:50px;align-items:center;flex:1}
.hero h1{font-size:clamp(46px,6vw,90px)}.hero h1 span{color:var(--lime)}
.hero .lead{font-size:19px}
.hero .acts{display:flex;gap:12px;margin-top:34px;flex-wrap:wrap}
.vwall{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;height:min(70vh,620px)}
.vwall figure{position:relative;border-radius:18px;overflow:hidden;background:var(--bg3)}
.vwall figure:nth-child(2){transform:translateY(-40px)}.vwall figure:nth-child(3){transform:translateY(30px)}
.vwall video{width:100%;height:100%;object-fit:cover}
.vwall figcaption{position:absolute;left:10px;bottom:10px;font:500 11.5px var(--mono);background:rgba(7,19,15,.75);padding:5px 8px;border-radius:6px}
.ticker{position:relative;border-top:1px solid var(--line);margin-top:60px;overflow:hidden;white-space:nowrap}
.ticker div{display:inline-flex;gap:56px;padding:20px 0;animation:tk 40s linear infinite;font:500 14px var(--mono);color:var(--m)}
.ticker b{color:var(--t);font-weight:600}
@keyframes tk{to{transform:translateX(-50%)}}
/* chapter layout */
.ch{display:grid;grid-template-columns:220px 1fr;gap:40px}.ch>div,.hero .w>*{min-width:0}
.toc{position:sticky;top:110px;align-self:start;list-style:none;padding:0;font:500 13px var(--mono)}
.toc a{display:flex;gap:10px;padding:7px 0;text-decoration:none;color:var(--m)}.toc a.on{color:var(--lime)}.toc a span{opacity:.5}
.toc a.on::after{content:"";flex:1;height:1px;background:var(--lime);margin:auto 0}
.ch>div>section:first-child{border-top:0;padding-top:40px}
/* programmes tabs */
.tabs{display:flex;gap:6px;margin:40px 0 0;border-bottom:1px solid var(--line);overflow-x:auto;scrollbar-width:none}
.tabs button{background:none;border:0;border-bottom:2px solid transparent;padding:14px 18px;color:var(--m);font:600 17px var(--d);white-space:nowrap}
.tabs button[aria-selected=true]{color:var(--t);border-color:var(--lime)}
.tp{display:grid;grid-template-columns:1fr 1fr;gap:40px;padding-top:40px;align-items:center}
.tp img{width:100%;aspect-ratio:4/3.4;object-fit:cover;border-radius:16px}
.tp h3{font-size:36px}.tp p{color:var(--m);margin-top:12px;font-size:17px}
.tp ul{list-style:none;padding:0;margin-top:22px;border-top:1px solid var(--line)}.tp li{padding:13px 0;border-bottom:1px solid var(--line);display:flex;gap:12px;font-size:15.5px}
.tp li::before{content:"→";color:var(--lime);font-family:var(--mono)}
/* levels */
.lv{display:grid;grid-template-columns:repeat(3,1fr);gap:1px;background:var(--line);border:1px solid var(--line);border-radius:16px;overflow:hidden;margin-top:50px}
.lv article{background:var(--bg2);padding:30px;display:flex;flex-direction:column;gap:12px}
.lv small{font:500 12.5px var(--mono);color:var(--lime)}.lv h3{font-size:28px}.lv p{color:var(--m);font-size:15.5px}
.lv ul{list-style:none;padding:0;font-size:14.5px;display:grid;gap:6px;margin:6px 0 12px}.lv li::before{content:"+ ";color:var(--lime);font-family:var(--mono)}
.lv .entry{font-size:13.5px;color:var(--m);border-top:1px solid var(--line);padding-top:12px}
.lv a{margin-top:auto;color:var(--lime);font-weight:600;text-decoration:none}
/* stats */
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--line);border:1px solid var(--line);border-radius:16px;overflow:hidden;margin-top:50px}
.stats div{background:var(--bg);padding:30px 26px}.stats b{font:600 clamp(40px,4.6vw,64px)/1 var(--d);color:var(--lime);display:block;letter-spacing:-.04em}.stats span{color:var(--m);font-size:14.5px;display:block;margin-top:12px}
/* grant calculator */
.calc{display:grid;grid-template-columns:1.1fr 1fr;gap:0;border:1px solid var(--line);border-radius:20px;overflow:hidden;margin-top:50px}
.calc .in{padding:36px;background:var(--bg2)}.calc .out{padding:36px;background:var(--bg3);display:flex;flex-direction:column;justify-content:center;gap:14px;transition:background .3s}
.calc.ok .out{background:#123C27}
.rng{margin-bottom:28px}.rng label{display:flex;justify-content:space-between;font-weight:600;margin-bottom:12px}.rng label b{font:600 20px var(--mono);color:var(--lime)}
.rng input{width:100%;accent-color:var(--lime);height:28px}
.rng small{color:var(--m);font-size:13px}
.fin{font:600 clamp(60px,8vw,104px)/1 var(--d);letter-spacing:-.05em}.calc.ok .fin{color:var(--lime)}
.meter{height:8px;border-radius:99px;background:rgba(255,255,255,.1);position:relative;overflow:hidden}.meter i{position:absolute;left:0;top:0;bottom:0;background:var(--lime);transition:width .2s}
.meter::after{content:"";position:absolute;left:60%;top:-4px;bottom:-4px;width:2px;background:#fff}
.calc code{font:500 13.5px var(--mono);color:var(--m)}
/* results timeline */
.chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:36px}
.chips button{background:none;border:1px solid var(--line);color:var(--m);border-radius:8px;padding:8px 14px;font:500 13.5px var(--mono)}
.chips button[aria-pressed=true]{border-color:var(--lime);color:var(--lime)}
.res{margin-top:26px;border-top:1px solid var(--line)}
.ri{display:flex;gap:30px;padding:28px 0;border-bottom:1px solid var(--line);align-items:center}
.ri img{order:2;width:170px;height:112px;object-fit:cover;border-radius:10px;flex:none}
.ri>div{flex:1;display:grid;grid-template-columns:170px 1fr;column-gap:30px;align-items:baseline}
.w-big{font:600 40px/1 var(--d);color:var(--lime);letter-spacing:-.03em;grid-row:span 3}
.ri h3{font-size:22px;letter-spacing:-.01em}.ri p{color:var(--m);font-size:15px;margin-top:6px}.ri small{font:500 12px var(--mono);color:var(--m);margin-top:8px;text-transform:uppercase}
/* teachers */
.tgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:50px}
.tc{background:var(--bg2);border:1px solid var(--line);border-radius:16px;padding:0;overflow:hidden;text-align:left;transition:border-color .2s}
.tc:hover{border-color:var(--lime)}.tc img{width:100%;aspect-ratio:1;object-fit:cover;object-position:top;filter:grayscale(.35)}.tc:hover img{filter:none}
.t-meta{display:block;padding:16px 18px 20px}.t-meta b{font:600 18px/1.25 var(--d);display:block}.t-meta small{color:var(--m);font-size:14px;display:block;margin-top:4px}
.t-meta em{font:500 12px var(--mono);font-style:normal;color:var(--lime);display:block;margin-top:10px}
/* media */
.vgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:50px}
.vc{background:none;border:0;padding:0;text-align:left;position:relative;color:var(--t)}
.vc img{width:100%;aspect-ratio:9/14;object-fit:cover;border-radius:14px}
.vc .pl{position:absolute;top:12px;left:12px;width:38px;height:38px;border-radius:50%;background:var(--lime);color:#06210F;display:grid;place-items:center}.vc .pl .ic{width:15px;height:15px}
.vc b{display:block;margin-top:10px;font-weight:600;font-size:15px;line-height:1.35}.vc small{color:var(--m);font:500 12px var(--mono)}
.ngrid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:40px}
.nc{background:var(--bg2);border:1px solid var(--line);border-radius:16px;overflow:hidden;text-decoration:none;display:flex;flex-direction:column}.nc:hover{border-color:var(--lime)}
.nc img{width:100%;aspect-ratio:16/10;object-fit:cover}.nc span{padding:18px 20px 22px}.nc time{font:500 12px var(--mono);color:var(--lime)}
.nc b{display:block;font:600 18px/1.3 var(--d);margin:8px 0}.nc small{color:var(--m);font-size:14px;display:block}
.sec-h{display:flex;justify-content:space-between;align-items:end;gap:20px;flex-wrap:wrap}
/* admissions */
.steps{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:50px;list-style:none;padding:0;counter-reset:s}
.steps li{counter-increment:s;border:1px solid var(--line);border-radius:16px;padding:24px;background:var(--bg2)}
.steps li::before{content:"0" counter(s);font:600 13px var(--mono);color:var(--lime);display:block;margin-bottom:22px}
.steps h3{font-size:22px}.steps p{color:var(--m);font-size:15px;margin-top:6px}
.docs{display:flex;gap:8px;flex-wrap:wrap;margin-top:22px}.docs span{border:1px solid var(--line);border-radius:999px;padding:7px 14px;font-size:14px;color:var(--m)}
.perks{display:grid;grid-template-columns:repeat(3,1fr);gap:1px;background:var(--line);border:1px solid var(--line);border-radius:16px;overflow:hidden;margin-top:40px}
.perk{background:var(--bg);padding:24px;display:flex;gap:14px}.perk .ic{color:var(--lime);width:26px;height:26px}.perk h3{font:600 16px var(--b);letter-spacing:0}.perk p{color:var(--m);font-size:14px}
.faq{margin-top:40px;border-top:1px solid var(--line)}.faq details{border-bottom:1px solid var(--line)}
.faq summary{display:flex;justify-content:space-between;gap:20px;padding:22px 0;font:500 19px var(--d)}
.pm{width:14px;height:14px;position:relative;flex:none;margin-top:6px}.pm::before,.pm::after{content:"";position:absolute;left:0;top:6px;width:14px;height:1.6px;background:var(--lime);transition:transform .25s}.pm::after{transform:rotate(90deg)}
details[open] .pm::after{transform:rotate(0)}.faq p{color:var(--m);padding-bottom:22px;max-width:760px}
.contact{display:grid;grid-template-columns:1fr 1fr;gap:50px;margin-top:50px}
.form{background:var(--bg2);border:1px solid var(--line);border-radius:20px;padding:32px}
.form .fld label{color:var(--t)}.form .fld input,.form .fld select,.form .fld textarea{background:var(--bg);border-color:var(--line);color:var(--t)}
.form .btn{width:100%;justify-content:center;border:0;font-size:16px}.form .note{color:var(--m);font-size:13px;margin-top:14px}
.form .seg span{border-color:var(--line)}.form .seg input:checked+span{background:var(--lime);border-color:var(--lime);color:#06210F}
.cl{list-style:none;padding:0}.cl li{border-top:1px solid var(--line);padding:18px 0}.cl small{font:500 12px var(--mono);color:var(--m);display:block}
.cl a{font:600 24px var(--d);text-decoration:none}.cl a:hover{color:var(--lime)}
footer{border-top:1px solid var(--line);padding:40px 0 30px;color:var(--m);font-size:14px}
.ft{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap}.ft nav{display:flex;gap:18px;flex-wrap:wrap}.ft a{text-decoration:none}.ft a:hover{color:var(--lime)}
.err{color:#FF8B8B}.fld.bad input{border-color:#FF8B8B}
.mbar{background:rgba(12,29,24,.96)!important}.mbar a{color:var(--t)!important}.mbar a.p{background:var(--lime)!important;color:#06210F!important}
@media (max-width:1100px){.nav,.lang{display:none}.burger{display:grid}.hd>.btn{display:none}
 .nav.open{display:flex;position:fixed;left:0;right:0;bottom:0;top:76px;background:var(--bg);flex-direction:column;padding:20px 28px;z-index:60}
 .nav.open a{font-size:22px;padding:14px 0;border-bottom:1px solid var(--line);color:var(--t)}
 .ch{grid-template-columns:1fr}.toc{display:none}.tgrid,.vgrid{grid-template-columns:repeat(3,1fr)}}
@media (max-width:860px){section{padding:80px 0}.w{padding:0 20px}.hero{padding-top:100px}.hero .w{grid-template-columns:1fr;gap:36px}
 .vwall{height:360px}.tp,.calc,.contact{grid-template-columns:1fr}.lv,.ngrid,.steps,.perks{grid-template-columns:1fr}.stats{grid-template-columns:1fr 1fr}
 .tgrid,.vgrid{grid-template-columns:1fr 1fr}.stats b{font-size:34px}.vwall{height:300px}.vwall figure:nth-child(n){transform:none}.ticker{margin-top:30px}.ri img{display:none}.ri>div{grid-template-columns:1fr}.w-big{font-size:30px;grid-row:auto;margin-bottom:8px}
 .calc .in,.calc .out,.form{padding:24px}}
'''
    vids = [('it-5sinf', '5-sinf · IT darsi'), ('english-7sinf', '7-sinf · English'), ('ochilish', 'Maktab ochilishi')]
    wall = ''.join(f'<figure><video data-autoplay muted loop playsinline preload="metadata" poster="{A}videos/{v}.webp" src="{A}videos/{v}.mp4"></video><figcaption>{e(c)}</figcaption></figure>' for v, c in vids)
    tick = ['<b>TOP-10</b> IRN imtihonida respublika bo\'yicha', '<b>100 mln</b> so\'mlik grant fondi', '<b>12</b> grant g\'olibi', '<b>50+</b> o\'quvchi IRN olimpiadasida',
            '<b>IELTS 7.5</b> natijali instructor', '<b>ADChTI</b> bilan hamkorlik', '<b>3 mahal</b> ovqat', '<b>08:30–16:00</b> dars vaqti']
    tick_html = ''.join(f'<span>{t}</span>' for t in tick) * 2
    tabs = ''.join(f'<button type="button" role="tab" id="pt{i}" aria-controls="pp{i}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{e(t)}</button>' for i, (t, d, li, img) in enumerate(PILLARS))
    pans = ''.join(f'<div class="tp" role="tabpanel" id="pp{i}" aria-labelledby="pt{i}"{"" if i == 0 else " hidden"}><div><h3>{e(t)}</h3><p>{e(d)}</p><ul>{"".join(f"<li>{e(x)}</li>" for x in li)}</ul></div><img src="{img}" alt="" loading="lazy"></div>' for i, (t, d, li, img) in enumerate(PILLARS))
    lv = ''.join(f'<article><small>{e(x["age"])} · {e(x["grades"])}</small><h3>{e(x["name"])}</h3><p>{e(x["text"])}</p><ul>{"".join(f"<li>{e(f)}</li>" for f in x["facts"])}</ul><p class="entry">{e(x["entry"])}</p><a href="#ariza" data-grade="{e(x["grade"])}">Ariza →</a></article>' for x in LEVELS)
    steps = ''.join(f'<li><h3>{e(a)}</h3><p>{e(b)}</p></li>' for a, b in STEPS)
    perks = ''.join(f'<div class="perk">{ic(i)}<div><h3>{e(t)}</h3><p>{e(d)}</p></div></div>' for i, t, d in PERKS)
    toc = [('yonalish', "Yo'nalishlar"), ('bosqich', 'Bosqichlar'), ('grant', 'Grant'), ('natija', 'Natijalar'), ('ustoz', 'Ustozlar'), ('media', 'Hayot'), ('qabul', 'Qabul'), ('aloqa', 'Aloqa')]
    toc_html = '<nav class="toc" data-spy aria-label="Bo\'limlar">' + ''.join(f'<a href="#{k}"><span>0{i + 1}</span>{e(n)}</a>' for i, (k, n) in enumerate(toc)) + '</nav>'
    body = f'''
<header data-header><div class="w hd">
<a class="brand" href="#main"><img src="{A}logo-256.jpg" alt="" width="40" height="40"><span><b>Zafar International School</b><small>OLTINKO'L · EST. 2026</small></span></a>
<nav class="nav" id="nav" data-menu data-spy aria-label="Asosiy menyu"><a href="#yonalish">Ta'lim</a><a href="#grant">Grant</a><a href="#natija">Natijalar</a><a href="#ustoz">Ustozlar</a><a href="#qabul">Qabul</a><a href="#aloqa">Aloqa</a></nav>
<span class="lang">{LANGS}</span><a class="btn btn-l" href="#ariza">Ariza</a>
<button class="burger" type="button" data-menu-btn aria-controls="nav" aria-expanded="false" aria-label="Menyu">{ic('menu')}</button></div></header>
<main id="main">
<section class="hero"><div class="w"><div><span class="idx">// IT va ingliz tiliga ixtisoslashgan maktab</span>
<h1>Kod tilida ham, <span>English</span>da ham.</h1>
<p class="lead">Pre-School va 1–8-sinflar. Dasturlash, sun'iy intellekt va kuchli ingliz tili, davlat dasturi to'liq. Oltinko'l tumani.</p>
<div class="acts"><a class="btn btn-l" href="#ariza">Ariza qoldirish {ic('arrow')}</a><a class="btn btn-o" href="#grant">Grantni hisoblash</a></div></div>
<div class="vwall" aria-label="Darslardan lavhalar">{wall}</div></div>
<div class="ticker" aria-hidden="true"><div>{tick_html}</div></div></section>
<div class="w ch">{toc_html}<div>
<section id="yonalish"><span class="idx">01 / Yo'nalishlar</span><h2>Uch yo'nalish, bir jadvalda</h2><p class="lead">Biz bolani faqat imtihonga emas, dunyo bilan erkin muloqot qilishga va texnologiya yaratishga tayyorlaymiz.</p>
<div class="tabs" role="tablist" aria-label="Yo'nalishlar">{tabs}</div>{pans}</section>
<section id="bosqich"><span class="idx">02 / Bosqichlar</span><h2>6 yoshdan 14 yoshgacha</h2><div class="lv">{lv}</div>
<div class="stats"><div><b>TOP-10</b><span>IRN imtihonida respublika bo'yicha 4-o'rin</span></div><div><b data-count="100">100</b><span>mln so'mlik «ZIS Iqtidor Granti» fondi</span></div><div><b data-count="12">12</b><span>grant g'olibi, bosh grant — o'qish bepul</span></div><div><b data-count="50" data-suffix="+">50+</b><span>o'quvchi IRN olimpiadasida</span></div></div></section>
<section id="grant"><span class="idx">03 / ZIS Iqtidor Granti</span><h2>Grant: o'rin uchun emas, ball uchun</h2>
<p class="lead">5–8-sinf o'quvchilari uchun. Matematika, ingliz tili, mantiq va o'qib tushunish. Slayderlarni surib, yakuniy ball qanday hisoblanishini ko'ring.</p>
<div class="calc" data-calc><div class="in"><div class="rng"><label for="cT">Akademik test <b data-out="test">70</b></label><input id="cT" type="range" name="test" min="0" max="100" value="70"><small>Matematika, ingliz tili, mantiq, o'qib tushunish · 70%</small></div>
<div class="rng"><label for="cS">Suhbat <b data-out="suhbat">60</b></label><input id="cS" type="range" name="suhbat" min="0" max="100" value="60"><small>Psixologik suhbat · 30%</small></div>
<code>yakuniy = test × 0.7 + suhbat × 0.3</code></div>
<div class="out" aria-live="polite"><code>yakuniy ball</code><div class="fin" data-out="final">67,0</div><div class="meter"><i data-out="bar"></i></div><p data-out="verdict"></p>
<small style="color:var(--m)">Ma'lumot uchun: bosh grant g'olibi 85,61 ball to'plagan.</small></div></div></section>
<section id="natija"><span class="idx">04 / Natijalar</span><h2>Birinchi yilning o'zidayoq</h2><p class="lead">Maktab 2026-yil sentyabrda ochildi.</p>{chips('resList')}
<div class="res" id="resList">{wins_cards('ri')}</div></section>
<section id="ustoz"><span class="idx">05 / Ustozlar</span><h2>Ustozlar</h2><p class="lead">Kartani bosing: tajriba, yondashuv va video tanishuv.</p><div class="tgrid">{teacher_cards('tc')}</div></section>
<section id="media"><div class="sec-h"><div><span class="idx">06 / Maktab hayoti</span><h2>Darslardan lavhalar</h2></div><a class="btn btn-o" href="{TG}" target="_blank" rel="noopener">Telegram kanal {ic('arrow')}</a></div>
<div class="vgrid">{video_cards('vc')}</div><div class="ngrid">{news_cards('nc')}</div></section>
<section id="qabul"><span class="idx">07 / Qabul 2026–2027</span><h2>To'rt bosqich</h2><p class="lead">Pre-School va 1–8-sinflarga qabul ochiq. O'rinlar soni cheklangan.</p>
<ol class="steps">{steps}</ol><div class="docs">{''.join(f'<span>{e(d)}</span>' for d in DOCS)}</div><div class="perks">{perks}</div>{faq()}</section>
<section id="aloqa"><span class="idx">08 / Aloqa</span><h2>Kelib ko'ring</h2><div class="contact">
<ul class="cl"><li><small>TELEFON</small><a href="{PHONE_T}">+998 {PHONE}</a></li><li><small>TELEGRAM · ALOQA MARKAZI</small><a href="{TGA}" target="_blank" rel="noopener">@ZISaloqa</a></li>
<li><small>MANZIL · {LANDMARK.upper()}</small><a href="{MAP}" target="_blank" rel="noopener">{STREET} ↗</a></li><li><small>ISH VAQTI</small><a href="{PHONE_T}">Du–Ju 08:00–18:00</a></li></ul>
<form class="form" id="ariza" data-apply novalidate>{form_fields('k', True)}<button class="btn btn-l" type="submit">Yuborish {ic('send')}</button><p class="note">{FORM_NOTE}</p></form></div></section>
</div></div>
</main>
<footer><div class="w ft"><span>© <span data-year>2026</span> Zafar International School</span><nav aria-label="Ijtimoiy tarmoqlar"><a href="{TG}" target="_blank" rel="noopener">Telegram</a><a href="{IG}" target="_blank" rel="noopener">Instagram</a><a href="{YT}" target="_blank" rel="noopener">YouTube</a><a href="https://xojimurodbektemirov.uz/" target="_blank" rel="noopener">Developed by Master Xojimurod</a></nav></div></footer>
{mbar()}'''
    return page('kelajak', 'Kelajak', fonts, css, body, '#07130F')


INDEX = '''<!doctype html><html lang="uz"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>ZIS · sayt variantlari</title><link rel="icon" href="../assets/logo-256.jpg">
<style>*{box-sizing:border-box}body{margin:0;font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif;background:#F4F2EC;color:#14231F;padding:48px 20px}main{max-width:1160px;margin:0 auto}
h1{font-size:clamp(28px,4vw,40px);margin:0 0 8px;letter-spacing:-.02em}p.s{color:#5E6B66;max-width:720px;margin:0}
.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:22px;margin-top:34px}
a.c{display:flex;flex-direction:column;background:#fff;text-decoration:none;color:inherit;border-radius:18px;overflow:hidden;border:1px solid #E3DFD3;transition:transform .2s,box-shadow .2s}
a.c:hover{transform:translateY(-4px);box-shadow:0 24px 50px -24px rgba(14,61,56,.4)}
a.c img{width:100%;aspect-ratio:16/10;object-fit:cover;object-position:top;border-bottom:1px solid #E3DFD3}
a.c div{padding:20px 22px 24px}a.c b{font-size:21px}a.c span{display:block;color:#5E6B66;font-size:15px;margin-top:6px}
a.c em{display:block;font-style:normal;font-size:13px;color:#1F8A3A;font-weight:600;margin-top:12px}
.cur{margin-top:26px;display:inline-block;color:#0E3D38;font-weight:600}</style></head>
<body><main><h1>Saytning 3 ta yangi varianti</h1>
<p class="s">Har birini oching va oxirigacha ko'rib chiqing: menyu, filtrlar, ustozlar oynasi, galereya, videolar va ariza formasi ishlaydi. Matn, rasm va videolar saytdagi haqiqiy ma'lumotlardan. Hozirgi sayt o'zgarmagan.</p>
<div class="g">
<a class="c" href="1-akademiya.html"><img src="shot-akademiya.webp" alt=""><div><b>1 · Akademiya</b><span>Britaniya xususiy maktablari tuzilmasi (Eton, Harrow): mega-menyu, rasm ostida 3 ta asosiy harakat, asoschi so'zi, filtrlanadigan natijalar, qabul markazi.</span><em>Andoza: Eton College, Harrow</em></div></a>
<a class="c" href="2-oila.html"><img src="shot-oila.webp" alt=""><div><b>2 · Oila</b><span>Ota-onaga qaratilgan, iliq uslub: "Farzandingiz necha yoshda?" tanlovi, kollaj, 3 qadamli ariza, turkumli galereya.</span><em>Andoza: Thompson International School, ISB</em></div></a>
<a class="c" href="3-kelajak.html"><img src="shot-kelajak.webp" alt=""><div><b>3 · Kelajak</b><span>Universitet va STEM uslubi, to'q fon: darslardan jonli videolar, bo'limlar ko'rsatkichi, grantni hisoblovchi kalkulyator.</span><em>Andoza: WIUT, Minerva, STEM maktablari</em></div></a>
</div><a class="cur" href="../">← Hozirgi saytga qaytish</a></main></body></html>'''


if __name__ == '__main__':
    import glob
    os.makedirs(OUT, exist_ok=True)
    for old in glob.glob(os.path.join(OUT, '*.html')) + glob.glob(os.path.join(OUT, '*.js')):  # keep shot-*.webp previews
        os.remove(old)
    for name, fn in (('1-akademiya.html', akademiya), ('2-oila.html', oila), ('3-kelajak.html', kelajak)):
        open(os.path.join(OUT, name), 'w', encoding='utf-8').write(translit(fn()))
        print('public/variantlar/' + name)
    open(os.path.join(OUT, 'v.js'), 'w', encoding='utf-8').write(JS)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(translit(INDEX))
