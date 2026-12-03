(function(){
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
