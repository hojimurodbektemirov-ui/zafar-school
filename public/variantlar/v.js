(function(){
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
