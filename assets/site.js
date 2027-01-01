(function(){
var root=document.documentElement;
function setTheme(t){root.setAttribute('data-theme',t);try{localStorage.setItem('prianta-theme',t)}catch(e){}
 var b=document.querySelector('.theme-btn');if(b){b.textContent=t==='dark'?'Light':'Dark';b.setAttribute('aria-pressed',t==='dark'?'true':'false')}}
var saved=null;try{saved=localStorage.getItem('prianta-theme')}catch(e){}
setTheme(saved||(window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'));
document.addEventListener('click',function(e){
 if(e.target.classList.contains('theme-btn')){setTheme(root.getAttribute('data-theme')==='dark'?'light':'dark')}
 if(e.target.classList.contains('wish')){var on=e.target.getAttribute('aria-pressed')==='true';e.target.setAttribute('aria-pressed',String(!on));e.target.textContent=!on?'Saved to wishlist':'Save to wishlist'}
 var f=e.target.closest('[data-filter]');
 if(f){document.querySelectorAll('[data-filter]').forEach(function(x){x.setAttribute('aria-pressed','false')});f.setAttribute('aria-pressed','true');
  var cat=f.getAttribute('data-filter');
  document.querySelectorAll('[data-cat]').forEach(function(card){card.style.display=(cat==='all'||card.getAttribute('data-cat')===cat)?'':'none'})}
});
document.querySelectorAll('form[data-local]').forEach(function(form){
 form.addEventListener('submit',function(e){e.preventDefault();
  var out=form.querySelector('.form-status');
  if(out){out.textContent='Saved on this device only. Sending stays Not stated until contact channels are confirmed.'}});
});
var search=document.querySelector('[data-route-search]');
if(search){search.addEventListener('input',function(){var q=search.value.toLowerCase();
 document.querySelectorAll('[data-route]').forEach(function(li){li.style.display=li.textContent.toLowerCase().includes(q)?'':'none'})})}
})();
