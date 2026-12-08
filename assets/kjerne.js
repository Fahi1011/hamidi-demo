/* Hamidi Partners – felles kjerne. Bruk: Kjerne({nokkel:'xx-sett', loader:1400, ramme:fn}) */
window.Kjerne=function(o){
o=o||{};
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const redusert=matchMedia('(prefers-reduced-motion: reduce)').matches,grov=matchMedia('(pointer:coarse)').matches;
const K={$,$$,redusert,grov,mobil:()=>innerWidth<=980,lenis:null};
const fb=$('.forslag');K.BH=38;function bh(){K.BH=fb?fb.offsetHeight:0;document.documentElement.style.setProperty('--bh',K.BH+'px')}bh();addEventListener('resize',bh);

/* preloader */
const laster=$('#laster');
function start(){document.body.classList.remove('laster');$$('.hero').forEach(h=>h.classList.add('klar'));o.start&&o.start()}
if(!laster||sessionStorage.getItem(o.nokkel)||redusert){laster&&laster.remove();requestAnimationFrame(start)}
else{setTimeout(()=>{laster.classList.add('ut');setTimeout(start,250);setTimeout(()=>laster.remove(),1300);sessionStorage.setItem(o.nokkel,1)},o.loader||1500)}

/* lenis + ankere */
if(window.Lenis&&!redusert){K.lenis=new Lenis({lerp:.09});(function raf(t){K.lenis.raf(t);requestAnimationFrame(raf)})(0)}
$$('a[href^="#"]').forEach(a=>a.addEventListener('click',e=>{const id=a.getAttribute('href');const el=id==='#top'?document.body:$(id);if(!el)return;e.preventDefault();document.documentElement.classList.remove('mopen');K.lenis?K.lenis.scrollTo(el,{offset:id==='#top'?0:-20,duration:1.6}):el.scrollIntoView({behavior:'smooth'})}));
const bu=$('#burger');if(bu)bu.onclick=()=>document.documentElement.classList.toggle('mopen');

/* cursor + magnet */
const cur=$('#cur');
if(cur){let mx=-100,my=-100,cx=-100,cy=-100;
addEventListener('mousemove',e=>{mx=e.clientX;my=e.clientY});
(function l(){cx+=(mx-cx)*.2;cy+=(my-cy)*.2;cur.style.transform=`translate(${cx}px,${cy}px)`;requestAnimationFrame(l)})();
document.addEventListener('mouseover',e=>{const t=e.target.closest('[data-cur],a,button,input,select,textarea,label');cur.classList.remove('stor','lenke');if(!t)return;if(t.dataset.cur==='stor'){cur.classList.add('stor');cur.querySelector('span').textContent=t.dataset.curtekst||'Se'}else cur.classList.add('lenke')});}
if(!grov)$$('.mag').forEach(b=>{b.addEventListener('mousemove',e=>{const r=b.getBoundingClientRect();b.style.transform=`translate(${(e.clientX-r.left-r.width/2)*.25}px,${(e.clientY-r.top-r.height/2)*.35}px)`});b.addEventListener('mouseleave',()=>{b.style.transition='transform .6s cubic-bezier(.2,.7,.1,1)';b.style.transform='';setTimeout(()=>b.style.transition='',600)})});

/* reveal */
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('vis');io.unobserve(e.target)}}),{threshold:.12});
$$('.rv,.steg4').forEach(el=>io.observe(el));

/* tellere: data-tell="2013" (år siden) eller data-til="42" */
const nå=new Date().getFullYear();$$('#yr').forEach(e=>e.textContent=nå);
$$('[data-tell],[data-til]').forEach(el=>{const mål=el.dataset.tell?nå-(+el.dataset.tell):+el.dataset.til;
  new IntersectionObserver((es,ob)=>{if(!es[0].isIntersecting)return;ob.disconnect();const t0=performance.now();(function f(n){const p=Math.min(1,(n-t0)/1800);el.textContent=Math.round((1-Math.pow(1-p,4))*mål);if(p<1)requestAnimationFrame(f)})(t0)}).observe(el)});

/* tjeneste-hover-bilde */
const flyt=$('#flyt');
if(flyt&&$('#liste')){const navn=[...new Set($$('.rad2').map(r=>r.dataset.img))];
flyt.innerHTML=navn.map(n=>`<img data-n="${n}" src="../assets/foto/${n}.jpg" alt="">`).join('');
let fx=0,fy=0,tx=0,ty=0;
$('#liste').addEventListener('mousemove',e=>{tx=e.clientX;ty=e.clientY});
$$('.rad2').forEach(r=>{r.addEventListener('mouseenter',()=>{flyt.classList.add('vis');flyt.querySelectorAll('img').forEach(i=>i.classList.toggle('p',i.dataset.n===r.dataset.img))});r.addEventListener('mouseleave',()=>flyt.classList.remove('vis'));
  r.addEventListener('click',()=>{const v=r.dataset.v;if(v)$$('#chips button').forEach(c=>c.classList.toggle('p',c.textContent===v))})});
(function fl(){fx+=(tx-fx)*.12;fy+=(ty-fy)*.12;flyt.style.left=(fx+30)+'px';flyt.style.top=(fy-190)+'px';flyt.style.rotate=((tx-fx)*.04)+'deg';requestAnimationFrame(fl)})();}

/* faq */
$$('.sp button').forEach(b=>b.onclick=()=>{const s=b.parentElement,var_=s.classList.contains('åpen');$$('.sp').forEach(x=>x.classList.remove('åpen'));if(!var_)s.classList.add('åpen')});

/* skjema */
$$('.chips').forEach(g=>{const multi=g.dataset.multi;g.querySelectorAll('button').forEach(c=>c.addEventListener('click',()=>{if(multi){c.classList.toggle('p')}else{g.querySelectorAll('button').forEach(x=>x.classList.remove('p'));c.classList.add('p')}}))});
$$('form.skjema').forEach(f=>f.onsubmit=e=>{e.preventDefault();const s=f.querySelector('.send');s.innerHTML='Takk! Dette er en demo, ingenting ble sendt';s.classList.add('ok');return false});

/* scroll-drevet */
const nav=$('#nav'),prog=$('#prog'),rb=$('#ringbar'),kontakt=$('#kontakt');
const omr=$('.omr>img');
let sist=0;
function ramme(){
  const y=scrollY,vh=innerHeight,h=document.documentElement.scrollHeight-vh;
  if(prog)prog.style.transform=`scaleX(${y/h})`;
  if(nav){nav.classList.toggle('fast',y>60);nav.classList.toggle('ned',y>K.BH);
    if(!document.documentElement.classList.contains('mopen')){if(y>sist+2&&y>600)nav.classList.add('skjul');if(y<sist-2)nav.classList.remove('skjul')}
    const el=document.elementsFromPoint(innerWidth/2,90).find(e=>!e.closest('nav,#mmeny,.cur,#flyt,#prog,.ringbar'));const m=el&&el.closest('.mork,.hero:not([data-lys]),[data-mork]');nav.classList.toggle('lys',!m)}
  if(flyt&&Math.abs(y-sist)>1)flyt.classList.remove('vis');
  sist=y;
  if(omr){const r=omr.parentElement.getBoundingClientRect();if(r.top<vh&&r.bottom>0)omr.style.transform=`translateY(${(r.top-vh)*.1}px)`}
  if(rb&&kontakt){const k=kontakt.getBoundingClientRect();rb.classList.toggle('skjult',k.top<vh*.6||y<vh*.5)}
  o.ramme&&o.ramme(y,vh);
  requestAnimationFrame(ramme);
}
requestAnimationFrame(ramme);
return K;
};
