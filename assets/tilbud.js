/* Hamidi Partners – tilbudskort på forslagssider. Vises kun når siden har .forslag-linjen. */
(function(){
function kjor(){
if(document.getElementById('hp-tilbud'))return;
var fb=document.querySelector('.forslag');if(!fb)return;
var firma=(document.title.split(/\s+[–-]\s+/)[0]||'').replace(/\s*\(forslag\)\s*$/i,'').trim()||'firmaet vårt';
var slug=(location.pathname.split('/').filter(Boolean)[0]||'ukjent');
var til='hamidipartnersweb@gmail.com';
function mail(emne,tekst){return 'mailto:'+til+'?subject='+encodeURIComponent(emne)+'&body='+encodeURIComponent(tekst)}
var ja=mail('Ja til nettsiden – '+firma,'Hei,\n\nVi vil gjerne ha nettsiden dere lagde til '+firma+' (demo.hamidipartners.com/'+slug+'/).\n\nBeste telefonnummer å nå oss på: \n\nHilsen\n');
var spm=mail('Spørsmål om nettsiden – '+firma,'Hei,\n\nJeg har et spørsmål om nettsiden til '+firma+':\n\n');
var nei=mail('Nei takk – '+firma,'Nei takk.\n\n(Valgfritt) Grunnen er: \n');
var css='#hp-tilbud{background:#0d0d0c;color:#e9e7e1;padding:clamp(56px,9vw,110px) 20px;font-family:inherit;position:relative;z-index:5}'+
'#hp-tilbud .hp-in{max-width:760px;margin:0 auto;text-align:center}'+
'#hp-tilbud .hp-k{font-size:12px;letter-spacing:.18em;text-transform:uppercase;color:#9a978e;margin:0 0 14px}'+
'#hp-tilbud h2{font-size:clamp(30px,5vw,52px);line-height:1.05;margin:0 0 14px;color:#fff;font-weight:600;letter-spacing:-.02em}'+
'#hp-tilbud .hp-p{font-size:clamp(16px,2vw,19px);color:#c9c6bd;margin:0 auto 30px;max-width:560px;line-height:1.5}'+
'#hp-tilbud .hp-pris{display:flex;justify-content:center;align-items:baseline;gap:10px;flex-wrap:wrap;margin:0 0 8px}'+
'#hp-tilbud .hp-pris b{font-size:clamp(44px,8vw,72px);color:#fff;font-weight:650;letter-spacing:-.03em;line-height:1}'+
'#hp-tilbud .hp-pris span{font-size:18px;color:#c9c6bd}'+
'#hp-tilbud ul{list-style:none;padding:0;margin:22px auto 34px;display:flex;flex-wrap:wrap;justify-content:center;gap:8px 10px;max-width:620px}'+
'#hp-tilbud li{border:1px solid #33322e;border-radius:99px;padding:8px 14px;font-size:14px;color:#dcd9d0}'+
'#hp-tilbud .hp-knapper{display:flex;flex-direction:column;gap:12px;align-items:center}'+
'#hp-tilbud .hp-ja{display:inline-flex;align-items:center;justify-content:center;gap:10px;background:#fff;color:#0d0d0c;font-weight:650;font-size:18px;padding:18px 34px;border-radius:99px;text-decoration:none;min-width:min(100%,340px);box-sizing:border-box;transition:transform .2s}'+
'#hp-tilbud .hp-ja:hover{transform:translateY(-2px)}'+
'#hp-tilbud .hp-sm{display:flex;gap:22px;justify-content:center;flex-wrap:wrap;margin-top:6px}'+
'#hp-tilbud .hp-sm a{color:#c9c6bd;font-size:15px;text-decoration:underline;text-underline-offset:4px}'+
'#hp-tilbud .hp-fot{font-size:13px;color:#8a877f;margin:28px 0 0}'+
'.forslag .hp-hopp{margin-left:8px;white-space:nowrap}';
var st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
var s=document.createElement('section');s.id='hp-tilbud';s.setAttribute('aria-label','Tilbud fra Hamidi Partners');
s.innerHTML='<div class="hp-in">'+
'<p class="hp-k">Fra Hamidi Partners</p>'+
'<h2>Vil dere ha denne siden?</h2>'+
'<p class="hp-p">Vi bytter inn deres egne bilder og tekster, kobler på domenet og legger den ut. Dere trenger ikke gjøre noe teknisk.</p>'+
'<div class="hp-pris"><b>990 kr</b><span>i måneden</span></div>'+
'<ul><li>0 kr i oppstart</li><li>Domene og drift inkludert</li><li>Små endringer inkludert</li><li>6 måneders binding</li></ul>'+
'<div class="hp-knapper"><a class="hp-ja" data-hp="ja" href="'+ja+'">Ja, vi vil ha den →</a>'+
'<div class="hp-sm"><a data-hp="sporsmal" href="'+spm+'">Jeg har et spørsmål</a><a data-hp="nei" href="'+nei+'">Nei takk</a></div></div>'+
'<p class="hp-fot">Et trykk åpner en ferdigskrevet e-post. Sier dere nei, hører dere ikke mer fra oss.</p>'+
'</div>';
var fot=document.querySelector('footer');
if(fot&&fot.parentNode)fot.parentNode.insertBefore(s,fot);else document.body.appendChild(s);
var h=document.createElement('a');h.className='hp-hopp';h.href='#hp-tilbud';h.textContent='Pris og bestilling ↓';
h.addEventListener('click',function(e){e.preventDefault();s.scrollIntoView({behavior:'smooth'})});
fb.appendChild(document.createTextNode(' '));fb.appendChild(h);
s.addEventListener('click',function(e){var a=e.target.closest('a[data-hp]');if(!a)return;
try{window.goatcounter&&window.goatcounter.count&&window.goatcounter.count({path:'klikk-'+a.getAttribute('data-hp')+'-'+slug,title:firma,event:true})}catch(_){}});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',kjor);else kjor();
})();
