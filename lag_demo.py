#!/usr/bin/env python3
"""Lager premium demosider fra en bransjemal + firmadata.

  python3 lag_demo.py demo_data/<slug>.json [...]

Skriver <slug>/index.html (demo.hamidipartners.com/<slug>/) med delt kjerne
(assets/kjerne.css/js). Firmafakta skal komme fra Brreg/egen sjekk. Bransjetekster
er eksempler, og siden er merket som forslag med «Eksempelbilde» på bildene.

JSON (minimum): slug, navn, kort, bransje, sted, region, adresse, postnr, poststed,
epost, orgnr. Valgfritt: tlf, etablert, ansatte, h1 (liste med 2 linjer, siste ord
i <s>..</s> blir aksentfarge), lead, kicker, tjenester, faq, steg, steder, modul,
aapningstider, merker, farge (acc, acc2, dark), font, hero_foto, galleri.
Alt i bransjemalen kan overstyres med samme nøkkel i JSON.
"""
import json, sys, os, html, re, urllib.parse, copy

ROOT = os.path.dirname(os.path.abspath(__file__))
FOTO = os.path.join(ROOT, 'assets', 'foto')
E = html.escape

PIL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
HAK = '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4"><path d="M5 12l5 5 9-10"/></svg>'
TLF = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>'
POST = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>'
PIN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M12 21s-7-6.3-7-11.5a7 7 0 0 1 14 0C19 14.7 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>'
DOK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h8M8 11h8M8 15h5"/></svg>'
KLOKKE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>'

FONTER = {
  'grotesk': ("Space+Grotesk:wght@300;400;500;600;700", "'Space Grotesk'"),
  'manrope': ("Manrope:wght@300;400;500;600;700;800", "'Manrope'"),
  'inter':   ("Inter+Tight:wght@300;400;500;600;700;800", "'Inter Tight'"),
  'barlow':  ("Barlow+Condensed:wght@500;600;700;800", "'Barlow Condensed'"),
  'unbounded': ("Unbounded:wght@400;500;600;700", "'Unbounded'"),
  'fraunces': ("Fraunces:opsz,wght@9..144,300;9..144,400;9..144,600", "'Fraunces'"),
  'bricolage': ("Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;12..96,700;12..96,800", "'Bricolage Grotesque'"),
}

# ---------------------------------------------------------------- bransjemaler
MALER = {
 'handverk': dict(
   farge=dict(acc='#e0893a', acc2='#f3ae6c', dark='#14212e', bg='#f1ede6'), font='manrope',
   h1=['Gjort ordentlig,', '<s>første gang.</s>'],
   lead='Fra befaring til ferdig jobb, med fast kontaktperson, tydelig pris og folk som rydder etter seg.',
   cta='Bestill befaring', skjema='Bestill befaring', modul='prosjekt',
   hero_foto='bygg-2', galleri=['bygg-4', 'bygg-6', 'bygg-1', 'bygg-7', 'bygg-8'],
   tjenester=[('Rehabilitering', 'Oppussing av bad, kjøkken og hele boliger, med én kontakt for alle fag.', 'bygg-3'),
              ('Tilbygg og påbygg', 'Mer plass uten å flytte. Vi hjelper med tegninger og søknad.', 'bygg-5'),
              ('Nybygg', 'Fra grunnmur til nøkkelferdig, med fast pris og tydelig fremdriftsplan.', 'bygg-1'),
              ('Små jobber', 'Vinduer, dører, kledning og alt det andre som skal fikses.', 'bygg-8')],
   faq=[('Tar dere små jobber også?', 'Ja. Ring eller send skjemaet, så sier vi raskt fra om vi kan ta den.'),
        ('Får jeg fast pris?', 'Etter befaring får du et skriftlig tilbud, så du vet hva jobben koster før vi starter.'),
        ('Hjelper dere med søknad til kommunen?', 'Ja, vi kan hjelpe med tegninger og søknad når jobben krever det.'),
        ('Hvor raskt kan dere starte?', 'Det kommer an på sesongen. Ta kontakt, så får du en ærlig dato.')]),
 'anlegg': dict(
   farge=dict(acc='#f5b800', acc2='#ffd34d', dark='#121212', bg='#efede8', accink='#121212'), font='barlow',
   h1=['Vi flytter', '<s>fjell.</s>'],
   lead='Grunnarbeid, drenering, tomter og utomhus. Riktig maskin, erfarne folk og en plan som holder.',
   cta='Bestill befaring', skjema='Bestill befaring', modul='prosjekt',
   hero_foto='grav-1', galleri=['grav-3', 'grav-5', 'grav-2', 'grav-7', 'grav-8'],
   tjenester=[('Grunnarbeid', 'Graving, sprengning og masseutskifting før bygget kommer opp.', 'grav-2'),
              ('Drenering', 'Ny drenering og tørre kjellere, gjort grundig én gang.', 'grav-4'),
              ('Vann og avløp', 'Tilknytning til offentlig nett og nye stikkledninger.', 'grav-6'),
              ('Utomhus', 'Innkjørsel, støttemur, plen og belegningsstein.', 'grav-8')],
   faq=[('Tar dere private oppdrag?', 'Ja, både private, borettslag og næring.'),
        ('Hjelper dere med gravemelding?', 'Ja, vi sørger for at kabler og rør er påvist før vi graver.'),
        ('Får jeg fast pris?', 'Etter befaring får du et skriftlig tilbud med det som er avtalt.'),
        ('Kjører dere bort massene?', 'Ja, vi ordner transport og levering til godkjent mottak.')]),
 'bilverksted': dict(
   farge=dict(acc='#e63322', acc2='#ff6a56', dark='#101215', bg='#efefed'), font='inter',
   h1=['Bilen din,', 'i <s>trygge hender.</s>'],
   lead='Service, reparasjon og EU-kontroll. Du får vite hva det koster før vi starter.',
   cta='Bestill time', skjema='Bestill verkstedtime', modul='eu',
   hero_foto='skade-1', galleri=['pleie-8', 'skade-5', 'bil-7', 'pleie-6', 'skade-3'],
   tjenester=[('Service', 'Service etter fabrikkens program, så garantien din fortsatt gjelder.', 'skade-5'),
              ('EU-kontroll', 'Vi kontrollerer bilen og retter feilene, så den går gjennom.', 'pleie-8'),
              ('Reparasjon', 'Bremser, clutch, eksos, lys og feilsøking med moderne utstyr.', 'skade-3'),
              ('Dekk og hjulskift', 'Skift, lagring og nye dekk når sesongen skifter.', 'pleie-6')],
   faq=[('Mister jeg garantien hvis jeg ikke bruker merkeverksted?', 'Nei. Følges fabrikkens serviceprogram med riktige deler, beholder du garantien.'),
        ('Når må bilen på EU-kontroll?', 'Personbiler skal kontrolleres første gang innen fire år etter registrering, og deretter annethvert år. Fristen står på vegvesen.no.'),
        ('Får jeg pris før dere starter?', 'Ja. Finner vi noe mer underveis, ringer vi deg før vi gjør det.'),
        ('Kan jeg vente mens dere jobber?', 'Ved korte jobber ja. Spør når du bestiller time.')]),
 'bruktbil': dict(
   farge=dict(acc='#2f6bff', acc2='#7aa2ff', dark='#0b0f1a', bg='#eef0f4'), font='unbounded',
   h1=['Neste bil', '<s>er her.</s>'],
   lead='Bruktbiler med tydelig informasjon, og hjelp med innbytte og finansiering samme sted.',
   cta='Se bilene', skjema='Spør om en bil', modul='aapent',
   hero_foto='bil-3', galleri=['bil-1', 'bil-5', 'bil-2', 'bil-6', 'bil-8'],
   tjenester=[('Bruktbil', 'Hele utvalget ligger på FINN. Her ser du de nyeste og kan be om visning.', 'bil-1'),
              ('Innbytte', 'Ta med bilen din, så gir vi deg et tilbud på stedet.', 'bil-4'),
              ('Finansiering', 'Vi hjelper deg med lån, slik at alt ordnes samme sted.', 'bil-6'),
              ('Omregistrering', 'Vi ordner papirene, så du kan kjøre hjem med bilen.', 'bil-7')],
   faq=[('Kan jeg prøvekjøre?', 'Ja. Ring eller send skjemaet, så avtaler vi et tidspunkt.'),
        ('Tar dere innbytte?', 'Ja. Ta med bilen, så får du et tilbud.'),
        ('Hvor ser jeg alle bilene?', 'Hele lageret ligger på FINN, og lenken står på siden.'),
        ('Kan dere hjelpe med finansiering?', 'Ja, vi hjelper deg å søke lån samtidig som du kjøper bilen.')]),
 'servering': dict(
   farge=dict(acc='#e2b25e', acc2='#f0cf8f', dark='#141012', bg='#f3eee6', accink='#141012'), font='fraunces',
   h1=['Velkommen', '<s>inn.</s>'],
   lead='God mat, hyggelig stemning og en plass til deg, enten du spiser her eller tar med hjem.',
   cta='Bestill bord', skjema='Bestill bord', modul='aapent',
   hero_foto='mat-1', galleri=['mat-3', 'mat-5', 'mat-2', 'mat-7', 'mat-9'],
   tjenester=[('Spis her', 'Et rolig sted for lunsj, middag eller en lang kveld.', 'mat-2'),
              ('Ta med', 'Bestill på telefon og hent når det passer deg.', 'mat-4'),
              ('Selskap', 'Bursdag, jobbmiddag eller familiefest. Vi lager en meny sammen.', 'mat-6'),
              ('Gavekort', 'En god middag er en gave alle blir glade for.', 'mat-8')],
   faq=[('Må jeg bestille bord?', 'Det er lurt i helgene. Andre dager er det som regel plass.'),
        ('Tar dere hensyn til allergier?', 'Ja. Si fra når du bestiller, så finner vi gode alternativer.'),
        ('Kan vi leie lokalet?', 'Ja, ta kontakt for selskap og større grupper.'),
        ('Har dere takeaway?', 'Ja. Ring inn bestillingen og hent når det passer.')]),
}

STEG = {
 'standard': [('Du tar kontakt', 'Ring eller send skjemaet. Bilder hjelper oss å forstå jobben.'),
              ('Befaring', 'Vi ser på stedet og forklarer hva som må gjøres.'),
              ('Fast pris', 'Du får et tydelig tilbud før vi starter.'),
              ('Ferdig', 'Arbeidet blir dokumentert, og vi rydder etter oss.')],
 'bil': [('Bestill time', 'Ring eller send skjemaet med registreringsnummer.'),
         ('Vi sjekker bilen', 'Du får beskjed om hva vi finner, og hva det koster.'),
         ('Du godkjenner', 'Vi gjør ingenting ekstra uten at du har sagt ja.'),
         ('Klar til henting', 'Du får melding når bilen er ferdig.')],
 'servering': [('Velg dag', 'Ring eller send skjemaet med dato og antall.'),
               ('Vi bekrefter', 'Du får svar så raskt vi kan.'),
               ('Kom som du er', 'Bordet står klart når du kommer.'),
               ('Velbekomme', 'Si gjerne fra hvordan det smakte.')],
}

PROSJEKT = {
 'handverk': [('Befaring', 'Vi ser på jobben sammen med deg, tar mål og hører hva du ønsker.', 'bygg-2'),
              ('Tilbud', 'Du får et skriftlig tilbud med pris, materialer og tidsplan.', 'bygg-4'),
              ('Arbeid', 'Vi jobber etter planen og holder deg oppdatert underveis.', 'bygg-6'),
              ('Ferdig', 'Vi går gjennom jobben med deg, rydder og leverer dokumentasjon.', 'bygg-7')],
 'anlegg': [('Befaring', 'Vi ser på tomten og grunnforholdene, og avklarer kabler og rør.', 'grav-1'),
            ('Graving', 'Riktig maskin til jobben, og masser som håndteres riktig.', 'grav-3'),
            ('Rør og drenering', 'Vann, avløp og drenering legges før vi fyller igjen.', 'grav-5'),
            ('Utomhus', 'Til slutt kommer innkjørsel, plen og stein på plass.', 'grav-7')],
}


def foto(n):
    if not os.path.exists(os.path.join(FOTO, n + '.jpg')):
        raise SystemExit(f'Mangler bilde assets/foto/{n}.jpg')
    return f'../assets/foto/{n}.jpg'


def h1html(linjer):
    out = []
    for l in linjer:
        l = re.sub(r'<s>(.*?)</s>', r'<span class="s">\1</span>', l)
        out.append(f'<span class="l"><span>{l}</span></span>')
    return ''.join(out)


def tlfvis(t):
    d = re.sub(r'\D', '', t or '')
    if len(d) != 8: return t, d
    return (f'{d[:3]} {d[3:5]} {d[5:]}' if d[0] in '49' else f'{d[:2]} {d[2:4]} {d[4:6]} {d[6:]}'), d


def orgvis(o):
    d = re.sub(r'\D', '', o or '')
    return f'{d[:3]} {d[3:6]} {d[6:]}' if len(d) == 9 else o


# ---------------------------------------------------------------- moduler
def modul_prosjekt(c):
    trinn = c.get('prosjekt') or PROSJEKT.get(c['bransje'], PROSJEKT['handverk'])
    knapper = ''.join(f'<button type="button" class="{"p" if i == 0 else ""}" data-i="{i}"><span>0{i+1}</span>{E(t)}</button>' for i, (t, _, _) in enumerate(trinn))
    bilder = ''.join(f'<img src="{foto(b)}" alt="" loading="lazy" class="{"vis" if i == 0 else ""}">' for i, (_, _, b) in enumerate(trinn))
    data = json.dumps([[t, x] for t, x, _ in trinn], ensure_ascii=False)
    css = """
.prj{display:grid;grid-template-columns:1fr 1.1fr;gap:56px;align-items:center}
.prj .knp{display:grid;gap:10px;margin-top:34px}
.prj .knp button{all:unset;cursor:pointer;display:flex;gap:18px;align-items:center;padding:18px 22px;border-radius:16px;border:1px solid var(--lined);font-size:20px;font-weight:600;transition:all .35s;position:relative;overflow:hidden}
.prj .knp button span{font:700 13px var(--mono);color:var(--mut2)}
.prj .knp button.p{background:var(--acc);color:var(--accink);border-color:var(--acc)}
.prj .knp button.p span{color:inherit;opacity:.7}
.prj .knp button i{position:absolute;left:0;bottom:0;height:3px;background:var(--accink);opacity:.5;width:0}
.prj .knp button.p i{animation:prjfyll 5s linear forwards}
@keyframes prjfyll{to{width:100%}}
.prj .bilde{position:relative;aspect-ratio:4/3.4;border-radius:calc(var(--r)*1.3);overflow:hidden}
.prj .bilde img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transform:scale(1.08);transition:opacity .8s,transform 1.6s var(--ease)}
.prj .bilde img.vis{opacity:1;transform:scale(1)}
.prj .boks{position:absolute;left:18px;right:18px;bottom:18px;background:rgba(10,10,10,.72);backdrop-filter:blur(10px);border-radius:16px;padding:20px 22px;color:#fff}
.prj .boks b{font-size:22px;display:block}.prj .boks p{color:#c9c9c9;margin-top:6px}
@media (max-width:980px){.prj{grid-template-columns:1fr;gap:30px}.prj>*{min-width:0}}"""
    html_ = f"""<section class="seksjon mork" id="prosjekt"><div class="wrap prj">
  <div><span class="etikett rv">Slik foregår det</span><h2 class="rv">Fra første<br><span class="s">prat til ferdig.</span></h2>
    <p class="rv d1 mut" style="margin-top:22px;max-width:440px">Trykk på stegene, så ser du hva som skjer underveis i et vanlig oppdrag.</p>
    <div class="knp rv d2" id="prjk">{knapper}</div></div>
  <div class="bilde rv d1" data-cur="stor">{bilder}<span class="eks">Eksempelbilde</span><div class="boks"><b id="prjt"></b><p id="prjx"></p></div></div>
</div></section>"""
    js = f"""
(()=>{{const T={data},k=[...document.querySelectorAll('#prjk button')],im=[...document.querySelectorAll('.prj .bilde img')];let i=0,tm;
k.forEach(b=>b.insertAdjacentHTML('beforeend','<i></i>'));
function vis(n){{i=n;k.forEach((b,j)=>b.classList.toggle('p',j===n));im.forEach((m,j)=>m.classList.toggle('vis',j===n));
document.getElementById('prjt').textContent=T[n][0];document.getElementById('prjx').textContent=T[n][1];clearTimeout(tm);tm=setTimeout(()=>vis((i+1)%T.length),5000)}}
k.forEach((b,j)=>b.addEventListener('click',()=>vis(j)));vis(0);}})();"""
    return css, html_, js, ('prosjekt', 'Slik jobber vi')


def modul_eu(c):
    css = """
.eu{display:grid;grid-template-columns:1fr 1fr;gap:60px;align-items:center}
.eukort{background:var(--dark2);border:1px solid var(--lined);border-radius:calc(var(--r)*1.4);padding:40px}
.eukort label{display:block;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--mut2);margin:18px 0 8px}
.eukort input{width:100%;background:transparent;border:1px solid rgba(255,255,255,.18);border-radius:14px;color:#fff;font:600 22px var(--mono);padding:14px 16px;outline:none;color-scheme:dark}
.eukort input:focus{border-color:var(--acc2)}
.eusvar{margin-top:26px;padding:26px;border-radius:18px;background:var(--acc);color:#fff}
.eusvar small{font-size:12px;letter-spacing:.16em;text-transform:uppercase;opacity:.8}
.eusvar b{display:block;font:700 40px/1.1 var(--disp);letter-spacing:-.03em;margin-top:6px}
.eusvar span{display:block;margin-top:8px;opacity:.9}
.eusvar.ok{background:#1f7a4d}
@media (max-width:980px){.eu{grid-template-columns:1fr;gap:30px}.eu>*{min-width:0}.eukort{padding:26px 20px}.eusvar b{font-size:30px}}"""
    html_ = """<section class="seksjon mork" id="eu"><div class="wrap eu">
  <div><span class="etikett rv">EU-kontroll</span><h2 class="rv">Når skal<br><span class="s">bilen inn?</span></h2>
    <p class="rv d1 mut" style="margin-top:22px;max-width:440px">Personbiler skal på kontroll første gang innen fire år etter førstegangsregistrering, og deretter annethvert år. Skriv inn datoene, så ser du når fristen er.</p>
    <p class="rv d2" style="margin-top:18px;color:var(--mut2);font-size:14px">Veiledende. Den offisielle fristen finner du på vegvesen.no.</p></div>
  <div class="eukort rv d1" data-cur="stor" data-curtekst="Sjekk">
    <label for="eu1">Førstegangsregistrert</label><input type="month" id="eu1" value="2019-06">
    <label for="eu2">Sist godkjent kontroll (kan stå tomt)</label><input type="month" id="eu2" value="2023-05">
    <div class="eusvar" id="eus"><small>Neste frist</small><b id="eub"></b><span id="eut"></span></div>
    <a class="btn btn-a mag" href="#kontakt" style="margin-top:20px;width:100%;justify-content:center">Bestill EU-kontroll """ + PIL + """</a>
  </div>
</div></section>"""
    js = """
(()=>{const $=s=>document.querySelector(s),M=['januar','februar','mars','april','mai','juni','juli','august','september','oktober','november','desember'];
function regn(){const a=$('#eu1').value,b=$('#eu2').value;if(!a){return}
 let [y,m]=a.split('-').map(Number);let f=new Date(y+4,m-1,1);
 if(b){const [y2,m2]=b.split('-').map(Number);const n=new Date(y2+2,m2-1,1);if(n>f)f=n}
 const nu=new Date();nu.setDate(1);
 const mnd=(f.getFullYear()-nu.getFullYear())*12+f.getMonth()-nu.getMonth();
 $('#eub').textContent=M[f.getMonth()]+' '+f.getFullYear();
 $('#eus').className='eusvar'+(mnd>6?' ok':'');
 $('#eut').textContent=mnd<0?'Fristen ser ut til å ha gått ut. Bestill time så snart du kan.':mnd<=6?'Om '+mnd+' måneder. Lurt å bestille time nå.':'Om '+mnd+' måneder. God tid, men vi minner deg gjerne på det.';}
const n0=new Date(),fm=(y,m)=>{const d=new Date(y,m,1);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')};
$('#eu1').value=fm(n0.getFullYear()-6,n0.getMonth()+4);$('#eu2').value=fm(n0.getFullYear()-2,n0.getMonth()+4);
['#eu1','#eu2'].forEach(s=>$(s).addEventListener('input',regn));regn();})();"""
    return css, html_, js, ('eu', 'EU-kontroll')


DAGER = ['Mandag', 'Tirsdag', 'Onsdag', 'Torsdag', 'Fredag', 'Lørdag', 'Søndag']


def modul_aapent(c):
    t = c.get('aapningstider')  # liste med 7 elementer: "10-18" eller "" (stengt)
    if not t or len(t) != 7:
        raise SystemExit('modul aapent krever aapningstider (7 strenger, "" = stengt)')
    rader = ''.join(f'<li data-d="{i}"><span>{d}</span><b>{"Ikke oppgitt" if t[i] is None else E(t[i].replace("-", "–")) if t[i] else "Stengt"}</b></li>' for i, d in enumerate(DAGER))
    kilde = E(c.get('aapningstider_kilde', 'oppgitt av bedriften'))
    css = """
.aap{display:grid;grid-template-columns:1fr 1fr;gap:60px;align-items:center}
.status{display:inline-flex;align-items:center;gap:12px;padding:12px 20px 12px 14px;border-radius:100px;background:rgba(255,255,255,.06);border:1px solid var(--lined);font-weight:600;margin-top:26px}
.status i{width:12px;height:12px;border-radius:50%;background:#ff5a4e;box-shadow:0 0 0 6px rgba(255,90,78,.18)}
.status.ja i{background:#5fd38d;box-shadow:0 0 0 6px rgba(95,211,141,.18);animation:puls 2s infinite}
@keyframes puls{50%{box-shadow:0 0 0 11px rgba(95,211,141,0)}}
.tider{list-style:none;background:var(--dark2);border:1px solid var(--lined);border-radius:calc(var(--r)*1.4);padding:16px 34px}
.tider li{display:flex;justify-content:space-between;padding:16px 0;border-bottom:1px solid var(--lined);font-size:18px;color:var(--mut2)}
.tider li:last-child{border:0}
.tider li b{color:#fff;font-weight:600;font-family:var(--mono);font-size:16px}
.tider li.idag{color:var(--acc2)}.tider li.idag b{color:var(--acc2)}
@media (max-width:980px){.aap{grid-template-columns:1fr;gap:30px}.aap>*{min-width:0}.tider{padding:8px 20px}}"""
    html_ = f"""<section class="seksjon mork" id="tider"><div class="wrap aap">
  <div><span class="etikett rv">Åpningstider</span><h2 class="rv">Er det<br><span class="s">åpent nå?</span></h2>
    <div class="status rv d1" id="stat"><i></i><span id="statt">Sjekker …</span></div>
    <p class="rv d2" style="margin-top:18px;color:var(--mut2);font-size:14px">Tidene er {kilde} og kontrolleres før siden publiseres.</p></div>
  <ul class="tider rv d1">{rader}</ul>
</div></section>"""
    js = f"""
(()=>{{const T={json.dumps(t)},D={json.dumps(DAGER, ensure_ascii=False)};const n=new Date(),d=(n.getDay()+6)%7,min=n.getHours()*60+n.getMinutes();
const p=s=>{{const [a,b]=s.split('-').map(x=>{{const [h,m]=x.split(':');return +h*60+(+m||0)}});return [a,b]}};
document.querySelector('.tider li[data-d="'+d+'"]').classList.add('idag');
let txt='Stengt nå',ja=false;if(T[d]===null){{txt='Ring for åpningstider i dag'}}else if(T[d]){{const [a,b]=p(T[d]);if(min>=a&&min<b){{ja=true;txt='Åpent nå, til '+T[d].split('-')[1]}}else if(min<a){{txt='Stengt nå, åpner kl. '+T[d].split('-')[0]}}}}
if(T[d]!==null&&!ja&&!txt.includes('åpner')){{for(let i=1;i<8;i++){{const k=(d+i)%7;if(T[k]){{txt='Stengt nå, åpner '+(i===1?'i morgen':D[k].toLowerCase())+' kl. '+T[k].split('-')[0];break}}}}}}
document.getElementById('stat').classList.toggle('ja',ja);document.getElementById('statt').textContent=txt;}})();"""
    return css, html_, js, ('tider', 'Åpningstider')


MODULER = {'prosjekt': modul_prosjekt, 'eu': modul_eu, 'aapent': modul_aapent}


# ---------------------------------------------------------------- side
def bygg(c):
    m = copy.deepcopy(MALER[c['bransje']])
    m.update({k: v for k, v in c.items() if v is not None})
    c = m
    f = {**MALER[c['bransje']]['farge'], **c.get('farge', {})}
    f.setdefault('accink', '#fff')
    fnt_url, fnt = FONTER[c['font']]
    navn, kort, sted = c['navn'], c['kort'], c['sted']
    tvis, tdig = tlfvis(c.get('tlf', ''))
    har_tlf = len(tdig) == 8
    org = orgvis(c['orgnr'])
    adr = f"{c['adresse']}, {c['postnr']} {c['poststed']}"
    q = urllib.parse.quote_plus(adr)
    under = c.get('undertittel', f"{c.get('yrke', '')} i {sted}".strip())
    steg = c.get('steg') or STEG.get('bil' if c['bransje'] in ('bilverksted', 'bruktbil') else 'servering' if c['bransje'] == 'servering' else 'standard')

    mcss, mhtml, mjs, mmenu = MODULER[c['modul']](c) if c.get('modul') else ('', '', '', None)

    meny = [('tjenester', 'Tjenester')] + ([mmenu] if mmenu else []) + [('kontakt', 'Kontakt')]
    menyhtml = ''.join(f'<a href="#{a}">{E(b)}</a>' for a, b in meny)
    mmeny = ''.join(f'<a class="st" href="#{a}"><span>0{i+1}</span>{E(b)}</a>' for i, (a, b) in enumerate(meny))

    tj = ''.join(f'<a href="#kontakt" class="rad2 rv" data-img="{b}" data-v="{E(t)}"><span class="nr">0{i+1}</span><h3>{E(t)}</h3><p>{E(x)}</p><span class="pil">{PIL}</span><div class="mimg"><img src="{foto(b)}" alt="" loading="lazy"></div></a>'
                 for i, (t, x, b) in enumerate(c['tjenester']))
    chips = ''.join(('<button type="button" class="p">' if i == 0 else '<button type="button">') + f'{E(t)}</button>' for i, (t, _, _) in enumerate(c['tjenester'])) + '<button type="button">Annet</button>'
    gal = ''.join(f'<figure class="rv{" d1" if i % 3 == 1 else " d2" if i % 3 == 2 else ""}" data-cur="stor"><img src="{foto(b)}" alt="" loading="lazy"><span class="eks">Eksempelbilde</span></figure>' for i, b in enumerate(c['galleri'][:5]))
    faq = ''.join(f'<div class="sp{" åpen" if i == 0 else ""}"><button>{E(s)}<i></i></button><div class="svar"><div><p>{E(v)}</p></div></div></div>' for i, (s, v) in enumerate(c['faq']))
    st4 = ''.join(f'<div><span class="n">0{i+1}</span><h4>{E(t)}</h4><p>{E(x)}</p></div>' for i, (t, x) in enumerate(steg))
    merker = ''.join(f'<span><i>{HAK}</i>{E(x)}</span>' for x in c.get('merker', []))
    stripe = []
    if c.get('etablert'): stripe.append(('Etablert', E(str(c['etablert']))))
    stripe.append(('Base', E(sted)))
    if c.get('ansatte'): stripe.append(('Ansatte', f'<span data-til="{int(c["ansatte"])}">{int(c["ansatte"])}</span> <span class="s">ansatte</span>'))
    stripe.append(('Org.nr.', org))
    stripehtml = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in stripe)
    steder = c.get('steder') or [sted]
    stederhtml = ''.join(('<span class="her">' if i == 0 else '<span>') + f'{E(s)}</span>' for i, s in enumerate(steder))
    initial = E(kort[:1].upper())
    logo = f'<svg viewBox="0 0 38 38" fill="none"><rect width="38" height="38" rx="10" fill="{f["acc"]}"/><text x="19" y="26" text-anchor="middle" font-size="20" font-weight="700" fill="{f["accink"]}" font-family="system-ui">{initial}</text></svg><span>{E(kort)}<small>{E(under)}</small></span>'
    ring = f'<a class="btn btn-a mag" href="tel:+47{tdig}">{TLF}{tvis}</a>' if har_tlf else f'<a class="btn btn-a mag" href="#kontakt">{E(c["cta"])}</a>'
    kontakttop = f'<a class="tlf rv d1" href="tel:+47{tdig}">{tvis}</a>' if har_tlf else f'<a class="tlf rv d1" href="mailto:{E(c["epost"])}" style="font-size:clamp(26px,3.4vw,44px)">{E(c["epost"])}</a>'
    ringbar = (f'<a class="btn btn-a" href="tel:+47{tdig}">Ring {tvis}</a>' if har_tlf else f'<a class="btn btn-a" href="mailto:{E(c["epost"])}">Send e-post</a>') + '<a class="btn btn-d" href="#kontakt" style="background:#fff;color:var(--ink)">Send melding</a>'
    kicker = c.get('kicker', f"{c.get('yrke', kort)} i {c.get('region', sted)}")
    lenke2 = f'<a class="btn btn-glass mag" href="#{mmenu[0]}">{E(mmenu[1])}</a>' if mmenu else ''
    finn = f'<a class="btn btn-line mag" href="{E(c["finn"])}" target="_blank" rel="noopener" style="margin-top:26px">Se alle bilene på FINN {PIL}</a>' if c.get('finn') else ''
    nokkel = re.sub(r'[^a-z]', '', c['slug'])[:6] + '-sett'

    return f"""<!DOCTYPE html>
<html lang="no">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(navn)} – {E(under)} (forslag)</title>
<meta name="robots" content="noindex">
<meta name="description" content="Forslag til ny nettside for {E(navn)}, laget av Hamidi Partners.">
<meta name="theme-color" content="{f['dark']}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family={fnt_url}&family=Instrument+Serif:ital@1&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/kjerne.css">
<style>
:root{{--bg:{f.get('bg', '#f1efea')};--bg2:color-mix(in srgb,var(--bg) 88%,#000);--ink:{f['dark']};--mut:#5a6068;--mut2:#959ba3;--dark:{f['dark']};--dark2:color-mix(in srgb,{f['dark']} 88%,#fff);--dark3:color-mix(in srgb,{f['dark']} 78%,#fff);
--acc:{f['acc']};--acc2:{f['acc2']};--accink:{f['accink']};--line:rgba(0,0,0,.12);--lined:rgba(255,255,255,.1);
--disp:{fnt},system-ui,sans-serif;--ser:'Instrument Serif',Georgia,serif;--sans:{fnt if c['font'] not in ('barlow', 'unbounded', 'fraunces') else "'Inter Tight'"},system-ui,sans-serif;--mono:'JetBrains Mono',monospace}}
.logo{{font-weight:800;letter-spacing:-.03em;font-size:21px}}
h2{{font-weight:600;letter-spacing:-.05em;font-size:clamp(44px,5.8vw,90px)}}
#laster .ring{{width:76px;height:76px;border-radius:50%;border:3px solid rgba(255,255,255,.12);border-top-color:var(--acc);animation:snu 1s linear infinite}}
@keyframes snu{{to{{transform:rotate(360deg)}}}}
.hero{{position:relative;min-height:100vh;color:#fff;background:var(--dark);overflow:hidden;isolation:isolate;display:grid;grid-template-columns:1.05fr .95fr}}
.hero .tekst{{padding:200px 0 70px 4vw;display:flex;flex-direction:column;justify-content:flex-end;position:relative;z-index:2}}
.hero .foto{{position:relative;margin:130px 2vw 30px 0;border-radius:calc(var(--r)*1.6);overflow:hidden;clip-path:inset(100% 0 0 0 round 40px);transition:clip-path 1.6s var(--ease2) .2s}}
.klar .foto{{clip-path:inset(0 0 0 0 round 40px)}}
.hero .foto img{{width:100%;height:100%;object-fit:cover;transform:scale(1.2);transition:transform 2.4s var(--ease) .2s}}
.klar .foto img{{transform:scale(1)}}
.kicker{{color:var(--acc2)}}
.hero .kicker{{text-shadow:0 1px 12px rgba(0,0,0,.5)}}
h1{{font-family:var(--disp);font-weight:600;font-size:clamp(54px,7.4vw,124px);line-height:.92;letter-spacing:-.05em;margin:22px 0 28px}}
h1 .s{{color:var(--acc2)}}
.hero .lead{{font-size:19px;color:#c3ccd6;max-width:470px}}
.hero .cta{{display:flex;gap:12px;flex-wrap:wrap;margin-top:34px}}
.glod{{position:absolute;width:60vw;height:60vw;left:-20vw;bottom:-30vw;border-radius:50%;background:radial-gradient(circle,color-mix(in srgb,var(--acc) 30%,transparent),transparent 65%);z-index:-1;filter:blur(20px)}}
.merker{{display:flex;gap:10px;flex-wrap:wrap;margin-top:40px}}
.merker span{{display:inline-flex;align-items:center;gap:10px;padding:10px 16px 10px 10px;border-radius:100px;background:rgba(255,255,255,.06);border:1px solid var(--lined);font-size:14px}}
.merker span i{{width:28px;height:28px;border-radius:50%;background:var(--acc);display:grid;place-items:center}}
.merker svg{{width:15px;height:15px}}
.stripe dd .s{{color:var(--acc2)}}
.gal{{display:grid;grid-template-columns:1fr 1.3fr 1fr;grid-template-rows:280px 280px;gap:14px}}
.gal figure{{position:relative;border-radius:18px;overflow:hidden}}
.gal figure:nth-child(2){{grid-row:span 2}}
.gal img{{width:100%;height:100%;object-fit:cover;transition:transform 1.2s var(--ease)}}
.gal figure:hover img{{transform:scale(1.06)}}
.rad2>*{{min-width:0}}
{mcss}
@media (max-width:980px){{
  .hero{{grid-template-columns:1fr;min-height:auto}}
  .hero .tekst{{padding:150px 5vw 30px}}
  .hero .foto{{margin:0 4vw 30px;height:340px}}
  .hero .lead{{font-size:17px}}
  .gal{{grid-template-columns:1fr 1fr;grid-template-rows:200px 200px 200px}}
  .gal figure:nth-child(2){{grid-row:auto;grid-column:span 2}}
  .rad2 h3{{overflow-wrap:anywhere}}
}}
</style>
</head>
<body class="laster">
<div id="laster" aria-hidden="true"><div class="ring"></div><div class="navn">{E(kort.upper())}</div></div>
<div class="cur" id="cur"><span>Se</span></div>
<div id="prog"></div><div id="flyt"></div>

<div class="forslag"><b>Forslag:</b> Slik kan nettsiden til {E(navn)} se ut. Laget av <a href="https://hamidipartners.com" target="_blank" rel="noopener">Hamidi Partners</a>, ikke publisert. Tekst og bilder er eksempler og byttes med deres egne.</div>

<nav id="nav"><div class="wrap in">
  <a href="#top" class="logo">{logo}</a>
  <div class="menu">{menyhtml}</div>
  <div class="navh">{ring}<button class="burger" id="burger" aria-label="Meny"><i></i><i></i></button></div>
</div></nav>
<div id="mmeny"><div>{mmeny}</div><div class="bunn">{tvis + '<br>' if har_tlf else ''}{E(c['epost'])}<br>{E(c['adresse'])}, {E(c['poststed'])}</div></div>

<header class="hero" id="top">
  <div class="glod"></div>
  <div class="tekst">
    <span class="kicker fade"><i></i>{E(kicker)}</span>
    <h1>{h1html(c['h1'])}</h1>
    <p class="lead fade">{E(c['lead'])}</p>
    <div class="cta fade"><a class="btn btn-a mag" href="#kontakt">{E(c['cta'])} {PIL}</a>{lenke2}</div>
    {f'<div class="merker fade">{merker}</div>' if merker else ''}
  </div>
  <div class="foto"><img src="{foto(c['hero_foto'])}" alt="" fetchpriority="high"><span class="eks">Eksempelbilde</span></div>
</header>
<div class="stripe"><div class="wrap rad">{stripehtml}</div></div>

<section class="seksjon" id="tjenester"><div class="wrap">
  <div class="hode"><div><span class="etikett rv">Tjenester</span><h2 class="rv">{c.get('tj_tittel', 'Det vi<br><span class="s">er gode på.</span>')}</h2></div><p class="rv d1">{E(c.get('tj_ingress', f'For privatkunder og bedrifter i {c.get("region", sted)}.'))}</p></div>
  <div class="liste" id="liste">{tj}</div>
  {finn}
</div></section>

{mhtml}

<section class="seksjon"><div class="wrap">
  <div class="hode"><div><span class="etikett rv">Bilder</span><h2 class="rv">{c.get('gal_tittel', 'Fra<br><span class="s">hverdagen.</span>')}</h2></div><p class="rv d1">Her kommer egne bilder. Bildene under er eksempler.</p></div>
  <div class="gal">{gal}</div>
</div></section>

<section class="seksjon" style="padding-top:0"><div class="wrap">
  <div class="hode"><div><span class="etikett rv">Slik gjør vi det</span><h2 class="rv">Enkelt fra<br><span class="s">start til slutt.</span></h2></div></div>
  <div class="steg4">{st4}</div>
</div></section>

<section style="padding-bottom:150px"><div class="wrap">
  <div class="omr rv"><img src="{foto(c.get('omr_foto', 'fjord-hus'))}" alt="" loading="lazy">
    <div class="t"><span class="etikett" style="color:var(--acc2)">Område</span><h2>{E(c.get('omr_tittel', 'Her finner du oss.'))}</h2><p>Vi holder til i {E(c['adresse'])} i {E(c['poststed'])}.</p>
      <div class="steder">{stederhtml}</div></div>
    <div class="radar"><i></i><i></i><i></i><b></b><span>{E(c['poststed'])}</span></div>
  </div>
</div></section>

<section class="seksjon" style="padding-top:0"><div class="wrap faq">
  <div><span class="etikett rv">Spørsmål</span><h2 class="rv">Lurer du<br><span class="s">på noe?</span></h2><p class="rv d1" style="color:var(--mut);margin-top:24px;max-width:340px">Finner du ikke svaret, er det bare å ta kontakt.</p></div>
  <div class="rv d1">{faq}</div>
</div></section>

<section class="kontakt mork" id="kontakt"><div class="wrap">
  <div class="grid">
    <div><span class="etikett rv">Kontakt</span><h2 class="rv">Hva kan<br><span class="s">vi hjelpe med?</span></h2>
      {kontakttop}
      <div class="kinfo rv d2">
        <a href="mailto:{E(c['epost'])}">{POST}{E(c['epost'])}</a>
        <div>{PIN}{E(adr)}</div>
        <div>{DOK}Org.nr. {org}</div>
      </div></div>
    <form class="skjema rv d1">
      <h3>{E(c['skjema'])}</h3><p>Tar under ett minutt. Vi tar kontakt så fort vi kan.</p>
      <span class="lbl">Hva gjelder det?</span>
      <div class="chips" id="chips">{chips}</div>
      <div class="to"><div class="felt"><input id="f1" placeholder=" " autocomplete="off"><label for="f1">Navn</label></div><div class="felt"><input id="f2" placeholder=" " autocomplete="off"><label for="f2">Telefon</label></div></div>
      <div class="felt"><textarea id="f3" placeholder=" "></textarea><label for="f3">Kort om hva du trenger</label></div>
      <button type="submit" class="btn btn-a send">Send forespørsel {PIL}</button>
    </form>
  </div>
  <div class="kart rv"><iframe loading="lazy" title="Kart" src="https://www.google.com/maps?q={q}&z=13&output=embed"></iframe>
    <div class="nal"><div><b>{E(navn)}</b><span>{E(c['adresse'])}, {E(c['poststed'])}</span></div><a href="https://www.google.com/maps/dir/?api=1&destination={q}" target="_blank" rel="noopener" aria-label="Veibeskrivelse"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 11l18-8-8 18-2-8z"/></svg></a></div></div>
</div>
<footer>
  <div class="wrap fgrid">
    <div><a href="#top" class="logo">{logo}</a><p style="max-width:34ch">{E(c.get('fot', f'{under}.'))}</p></div>
    <div><h5>Tjenester</h5>{''.join(f'<a href="#tjenester">{E(t)}</a>' for t, _, _ in c['tjenester'])}</div>
    <div><h5>Snarveier</h5>{menyhtml}</div>
    <div><h5>Kontakt</h5>{f'<a href="tel:+47{tdig}">{tvis}</a>' if har_tlf else ''}<a href="mailto:{E(c['epost'])}">E-post</a><p>{E(c['adresse'])}<br>{E(c['postnr'])} {E(c['poststed'])}</p></div>
  </div>
  <div class="gigant" style="--gs:{max(9, min(18, int(150 / max(len(kort), 1))))}vw">{E(kort)}</div>
  <div class="wrap rad"><span>© <span id="yr">2026</span> {E(navn)} · Org.nr. {org}</span><span>Forslag laget av <a href="https://hamidipartners.com" target="_blank" rel="noopener">Hamidi Partners</a> · Foto: Unsplash</span><a href="#top" class="opp" aria-label="Til toppen"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 19V5M6 11l6-6 6 6"/></svg></a></div>
</footer>
</section>
<div class="ringbar" id="ringbar">{ringbar}</div>

<script src="https://unpkg.com/lenis@1.1.13/dist/lenis.min.js"></script>
<script src="../assets/kjerne.js"></script>
<script>
Kjerne({{nokkel:'{nokkel}',loader:1300}});
{mjs}
</script>
<script data-goatcounter="https://hamidipartners.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script src="../assets/tilbud.js" defer></script>
</body>
</html>
"""


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for p in sys.argv[1:]:
        c = json.load(open(p, encoding='utf-8'))
        for k in ('tjenester', 'faq', 'steg', 'prosjekt'):
            if k in c: c[k] = [tuple(x) for x in c[k]]
        ut = os.path.join(ROOT, c['slug'], 'index.html')
        os.makedirs(os.path.dirname(ut), exist_ok=True)
        open(ut, 'w', encoding='utf-8').write(bygg(c))
        print('skrev', os.path.relpath(ut, ROOT))


if __name__ == '__main__':
    main()
