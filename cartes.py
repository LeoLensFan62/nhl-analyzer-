# -*- coding: utf-8 -*-
# ================== LE STYLE « LES CARTES » (hockey et foot) ==================
# Polices du site, couleurs des equipes, carte du jour (un joueur different chaque matin),
# et les cartes qui passent quand on change d'onglet.
import os, json, time, threading
from datetime import datetime, timedelta

FOND = "#ffc834"                                   # le jaune du site (barre du telephone, icone d'application)
MEMO = 14                                          # un joueur ne revient pas avant 14 jours

# ---------------- les polices (Sofia Sans, licence libre OFL : police-LICENCE.txt) ----------------
_POL = {"/police-texte.woff2", "/police-texte-ext.woff2", "/police-titre.woff2", "/police-titre-ext.woff2"}
_FIC = {}
LIC = "/police-licence.txt"
def fichier(chemin):
    """(contenu, type, duree du cache) d'une police, ou None."""
    if chemin not in _POL and chemin != LIC: return None
    if chemin not in _FIC:
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "police-LICENCE.txt" if chemin == LIC else chemin[1:]), "rb") as f: _FIC[chemin] = f.read()
        except OSError: return None
    return _FIC[chemin], "text/plain; charset=utf-8" if chemin == LIC else "font/woff2", "public, max-age=31536000, immutable"
_EXT = "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF"
_LAT = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
POLICES = "".join('@font-face{font-family:"%s";font-style:normal;font-weight:%s;font-display:swap;src:url(/%s.woff2) format("woff2");unicode-range:%s}' % z for z in (
    ("Sofia Sans", "1 1000", "police-texte-ext", _EXT), ("Sofia Sans", "1 1000", "police-texte", _LAT),
    ("Sofia Titre", "900", "police-titre-ext", _EXT), ("Sofia Titre", "900", "police-titre", _LAT))) + "\n"
# ---------------- les couleurs (hockey et foot) : fond jaune, cartes blanches, encre bleu nuit ----------------
VARS = r''':root{
--bg:#ffc834;--bg2:#fff4d6;--panel:#fff;--panel2:#fff4d6;--panel3:#ffe9b0;
--line:#1c1a3a24;--line2:#1c1a3a66;
--fg:#1c1a3a;--fg2:#37345a;--muted:#4d4660;--dim:#5a5168;
--acc:#2a66d8;--acc2:#1a45ad;--accbg:#2a66d81f;--acctx:#fff;
--home:#2a66d8;--away:#dc2a24;
--live:#c4161c;--ok:#0a5c34;--warn:#7a3c00;--gold:#6b4a00;--bad:#a8121a;
--ice:var(--acc2);--red:#dc2a24;--neon:var(--acc);--neon2:var(--live);--glow:var(--accbg);
--f:"Sofia Sans",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
--ft:"Sofia Titre","Sofia Sans","Arial Narrow",Arial,sans-serif;
--pts:radial-gradient(#f2b200 1.6px,#0000 1.8px);
color-scheme:light}'''
TETE = ('<link rel="preload" href="/police-texte.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/police-titre.woff2" as="font" type="font/woff2" crossorigin>')

# ---------------- les couleurs des equipes ----------------
COUL = {
 "nhl": {"ANA": "#cf4520", "BOS": "#ffb81c", "BUF": "#003087", "CAR": "#cc0000", "CBJ": "#002654", "CGY": "#c8102e", "CHI": "#cf0a2c", "COL": "#6f263d", "DAL": "#006847", "DET": "#ce1126",
         "EDM": "#d8420a", "FLA": "#c8102e", "LAK": "#1c1c1e", "MIN": "#154734", "MTL": "#af1e2d", "NJD": "#ce1126", "NSH": "#ffb81c", "NYI": "#f47d30", "NYR": "#0038a8", "OTT": "#c52032",
         "PHI": "#e04403", "PIT": "#fcb514", "SEA": "#0b2a3f", "SJS": "#006d75", "STL": "#002f87", "TBL": "#00308f", "TOR": "#003e7e", "UTA": "#5b9bd0", "VAN": "#00843d", "VGK": "#38454a",
         "WPG": "#041e42", "WSH": "#c8102e"},
 "khl": {"ADM": "#1b2a4a", "AKB": "#0c5c3c", "AMUR": "#d9480f", "AVA": "#c8102e", "AVT": "#cf222a", "BAR": "#0a7fae", "CSKA": "#cd1f29", "DIN": "#1a75a8", "DRA": "#d94a08", "DYN": "#0c54b4",
         "HCS": "#0c243c", "LADA": "#0c3c6c", "LOK": "#b51f2e", "MET": "#0c243c", "NEF": "#0b4ea2", "SAL": "#00703c", "SEV": "#f0b90b", "SIB": "#0c2a66", "SKA": "#0c3c84", "SPA": "#c8102e",
         "TOR": "#1a1f9c", "TRA": "#1c1c1e"},
 "liiga": {"HPK": "#e07a14", "IFK": "#b3152a", "ILV": "#f0b90b", "JOK": "#c40c22", "JUK": "#0c5484", "JYP": "#cf222a", "KAL": "#242424", "KES": "#0c5fc0", "KOO": "#d9560f", "KÄR": "#1c1c1e",
           "LUK": "#0b4a9e", "PEL": "#0b7f8e", "SAI": "#1c1c1e", "SPO": "#c8102e", "TAP": "#0c246c", "TPS": "#1c1c1e", "ÄSS": "#b8101c"}}

# ---------------- la carte du jour ----------------
# joueurs(lg, jour) -> les candidats, du meilleur au moins bon : {id, n, eq, ph:[photos], ...}
# photo(lg, L)      -> le premier candidat qui a une photo sure, avec son champ ph complete (ou None)
H = {}                                             # ligue -> ses fonctions (hockey dans serveur.py, foot dans foot_serveur.py)
_C = {}; _essai = {}; _lk = threading.Lock(); _un = threading.Lock()
def init(ligues, **k):
    for lg in ligues: H[lg] = k
def jour(t=None):
    """La carte change chaque matin a 8 h (les matchs de la nuit gardent la leur)."""
    return ((t or datetime.now(next(iter(H.values()))["fuseau"])) - timedelta(hours=8)).strftime("%Y-%m-%d")
def carte(lg):
    """La carte du jour de cette ligue. Jamais d'attente : si elle n'est pas prete, on la prepare a cote."""
    if lg not in H: return None
    j = jour(); c = _C.get(lg)
    if c is None and lg not in _C:                  # apres un redemarrage : la derniere carte gardee en base
        m = H[lg]["kv_get"]("cj:" + lg); _C[lg] = c = {"d": m.get("d"), "c": m["c"]} if isinstance(m, dict) and isinstance(m.get("c"), dict) else None
    if c and c["d"] == j: return c["c"]
    now = time.time()
    with _lk:
        if now - _essai.get(lg, 0) > 90: _essai[lg] = now; threading.Thread(target=_prepare, args=(lg, j), daemon=True).start()
    return c["c"] if c else None
def _prepare(lg, j):
    with _un: _prepare1(lg, j, H[lg])              # une ligue a la fois (petit serveur)
def _prepare1(lg, j, H):
    try:
        m = H["kv_get"]("cj:" + lg)
        m = m if isinstance(m, dict) else {}
        if m.get("d") == j and m.get("c"): _C[lg] = {"d": j, "c": m["c"]}; return
        L = H["joueurs"](lg, j) or []
        if not L: return                            # donnees pas encore la : nouvel essai dans 90 s
        vus = [str(x) for x in (m.get("h") or [])][-MEMO:]
        N = [x for x in L if str(x["id"]) not in vus] or L
        x = H["photo"](lg, N) or N[0]
        c = {k: v for k, v in x.items() if v not in (None, "", [])}
        _C[lg] = {"d": j, "c": c}
        H["kv_set"]("cj:" + lg, {"d": j, "c": c, "h": vus + [str(x["id"])]})
    except Exception as e: print("carte du jour KO", lg, type(e).__name__, e)

# ---------------- cote page ----------------
JS = r'''
/* ===== le style « cartes » : couleurs des equipes, carte du jour, cartes qui passent entre les onglets ===== */
var COUL=__COUL__;
function clair(c){var n=parseInt(String(c).slice(1),16);return (.299*(n>>16)+.587*(n>>8&255)+.114*(n&255))>150;}
function sobre(){try{return document.body.classList.contains('calme')||matchMedia('(prefers-reduced-motion:reduce)').matches;}catch(e){return false;}}
/* deux cartes couvrent l'ecran, on change de page dessous, puis elles s'en vont */
var VOLT=0,VOLF=0;
function volStop(){if(VOLT){clearTimeout(VOLT);VOLT=0;}}
function volCartes(fn,nom){volStop();if(sobre()){fn();return;}var d=document.getElementById('vol');if(!d){d=document.createElement('div');d.id='vol';d.setAttribute('aria-hidden','true');document.body.appendChild(d);}
clearTimeout(VOLF);d.innerHTML='<i></i><i><b>'+esc(nom||'')+'</b></i>';VOLT=setTimeout(function(){VOLT=0;fn();},280);VOLF=setTimeout(function(){d.innerHTML='';},760);}
/* une page arrive : k = anim (cartes distribuees), glg (de la droite), gld (de la gauche). Toujours retire avant un simple rafraichissement ;
arriveFin rend l'arrivee qui venait juste de commencer (les donnees sont arrivees pendant l'animation) : on la rejoue sur la page complete. */
function arriveFin(c){clearTimeout(c._t);var r='';['anim','glg','gld'].forEach(function(k){if(c.classList.contains(k)){c.classList.remove(k);if(Date.now()-c._ar<400)r=k;}});return r;}
function arrive(c,k){arriveFin(c);if(sobre())return;void c.offsetWidth;c.classList.add(k);c._ar=Date.now();c._t=setTimeout(function(){arriveFin(c);},1100);}
/* la carte du jour. o : {n nom, s ligne du dessous, b chiffre du rond, bl son mot, ph photos, c couleur, dos html, lien} */
var CJR=0,CJI=null;
function carteJour(o){if(CJI!==o.id){CJI=o.id;CJR=0;}var P=o.ph||[],u=P[0]||o.logo||'',t=P[0]?cjTy(P[0]):' lo';
return '<section class="cj" style="--q:'+esc(o.c)+'" aria-label="Carte du jour : '+esc(o.n)+'"><div class="cj-c'+(CJR?' re':'')+'"><button class="cj-f" data-cj="1"><span class="cj-p'+t+'"><i aria-hidden="true">'+esc(o.code||'')+'</i>'+(u?'<img src="'+esc(u)+'" alt="" data-ph="'+esc(JSON.stringify(P.slice(1).concat(o.logo?[o.logo]:[])))+'">':'')+'</span><span class="cj-r">Carte du jour</span><span class="cj-t"><b>'+esc(o.n)+'</b><small>'+o.s+'</small></span>'+(o.b?'<span class="cj-b"><b>'+o.b+'</b><small>'+o.bl+'</small></span>':'')+'</button>'+
'<div class="cj-d"><b class="cj-dn">'+esc(o.n)+'</b>'+o.dos+'<div class="cj-g">'+o.lien+'<button data-cj="1">Retourner</button></div>'+(o.pg?'<a class="cj-w" href="'+esc(o.pg)+'" target="_blank" rel="noopener">Photo : Wikipédia</a>':'')+'</div></div></section>';}
function cjTy(u){return /actionshots/.test(u)?'':(/wikimedia|\.jpe?g(\?|$)/i.test(u)?' po':' de');}
/* une photo absente : la suivante, puis le logo */
document.addEventListener('error',function(e){var i=e.target,p=i&&i.getAttribute&&i.getAttribute('data-ph');if(!p)return;e.stopImmediatePropagation();var L=[];try{L=JSON.parse(p);}catch(er){}var u=L.shift();if(!u){i.removeAttribute('data-ph');i.style.visibility='hidden';return;}
i.setAttribute('data-ph',JSON.stringify(L));var d=i.parentNode;if(d.classList.contains('cj-p'))d.className='cj-p'+(L.length?cjTy(u):' lo');i.src=u;},true);
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-cj]');if(!b)return;CJR=CJR?0:1;var c=b.closest('.cj-c');c.classList.toggle('re',!!CJR);var f=c.querySelector(CJR?'.cj-g button':'.cj-f');if(f)setTimeout(function(){try{f.focus({preventScroll:true});}catch(er){}},320);});
'''.replace("__COUL__", json.dumps(COUL, ensure_ascii=True, separators=(",", ":")))

CSS = r'''
/* ===== carte du jour ===== */
.cj{position:relative;isolation:isolate;width:calc(100% - 36px);max-width:312px;margin:14px auto 26px;perspective:1100px}
.cj::before,.cj::after{content:"";position:absolute;inset:0;z-index:-1;border-radius:18px;background:#fff;box-shadow:0 2px 6px #1c1a3a40;transform:rotate(-6deg) translate(-5px,3px)}.cj::after{z-index:-2;background:var(--acc);transform:rotate(5deg) translate(6px,3px)}
.cj-c{position:relative;transform-style:preserve-3d;transition:transform .6s cubic-bezier(.3,1.25,.5,1)}.cj-c.re{transform:rotateY(180deg)}
.cj-f,.cj-d{display:block;width:100%;border:0;border-radius:18px;-webkit-backface-visibility:hidden;backface-visibility:hidden;transition:visibility 0s .2s}
.cj-f{position:relative;padding:10px 10px 14px;background:#fff;color:var(--fg);text-align:left;box-shadow:0 8px 22px #1c1a3a4d}
.cj-d{position:absolute;inset:0;display:flex;flex-direction:column;padding:16px;transform:rotateY(180deg);background:#1c1a3a;color:#fff}
.cj-c:not(.re) .cj-d,.cj-c.re .cj-f{visibility:hidden}
.cj-p{position:relative;display:block;aspect-ratio:4/3;overflow:hidden;border-radius:10px;background:linear-gradient(155deg,var(--q),#1c1a3a 130%)}
.cj-p i{position:absolute;inset:0;display:grid;place-items:center;color:#ffffff38;font:900 150px/1 var(--ft);letter-spacing:-.02em}.cj-p img{position:relative;display:block;width:100%;height:100%;object-fit:cover;object-position:55% 30%}.cj-p.po img{object-position:50% 14%}.cj-p.de img{object-fit:contain;object-position:50% 100%}.cj-p.lo img{object-fit:contain;padding:18px;background:#fff}
.cj-p::after{content:"";position:absolute;inset:-40%;background:linear-gradient(115deg,#fff0 42%,#ffffff70 50%,#fff0 58%);transform:translateX(-75%);animation:cjb 4.5s ease-in-out 1s infinite}@keyframes cjb{0%,60%{transform:translateX(-75%)}100%{transform:translateX(75%)}}
.cj-r{position:absolute;left:0;top:calc(75% * .92);margin-top:-58px;padding:5px 20px 5px 14px;background:#dc2a24;color:#fff;font:900 19px/1.1 var(--ft);text-transform:uppercase;clip-path:polygon(0 0,100% 0,calc(100% - 10px) 50%,100% 100%,0 100%)}
.cj-t{display:block;min-height:66px;padding:10px 80px 0 4px}.cj-t b{display:block;font:900 34px/.9 var(--ft);text-transform:uppercase}.cj-t small{display:block;margin-top:6px;font-size:15px;line-height:1.25;color:var(--fg2)}
.cj-b{position:absolute;right:14px;bottom:14px;display:grid;place-content:center;width:68px;height:68px;border-radius:50%;background:var(--acc);color:#fff;text-align:center}.cj-b b{font:900 27px/.9 var(--ft);white-space:nowrap}.cj-b small{font-size:13px;font-weight:700;line-height:1.1}
.cj-dn{font:900 31px/.95 var(--ft);text-transform:uppercase}.cj-q{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0 8px}.cj-q div{padding:8px 4px 6px;border-radius:10px;background:#ffffff1c;text-align:center}.cj-q b{display:block;font:900 27px/1 var(--ft)}.cj-q small{font-size:14px}
.cj-d p{margin:0;font-size:15px;line-height:1.35}.cj-g{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:auto}.cj-g button{min-height:44px;padding:4px 6px;border:1.5px solid #ffffff80;border-radius:10px;background:none;color:#fff;font-size:15px;font-weight:700}.cj-g button:first-child{border-color:#fff;background:#fff;color:#1c1a3a}.cj-d :focus-visible{outline-color:#ffc834}
.cj-w{margin-top:6px;color:#fff;font-size:13px;text-align:center}
#content.anim .cj-c,#kc.anim .cj-c{animation:cjd .55s cubic-bezier(.2,1.2,.4,1)}@keyframes cjd{from{transform:translateY(-50px) rotate(-10deg);opacity:0}}
/* une page qui arrive de la droite (on ouvre) ou de la gauche (on revient) */
#content.glg,#kc.glg{animation:glg .3s cubic-bezier(.2,.9,.3,1)}@keyframes glg{from{transform:translateX(64px);opacity:0}}
#content.gld,#kc.gld{animation:gld .3s cubic-bezier(.2,.9,.3,1)}@keyframes gld{from{transform:translateX(-64px);opacity:0}}
@keyframes dist{from{transform:translateY(46px) scale(.86) rotate(7deg);opacity:0}}
/* ===== les cartes qui passent quand on change d'onglet ===== */
#vol{position:fixed;inset:0;z-index:58;overflow:hidden;pointer-events:none}#vol:empty{display:none}
#vol b{font:900 clamp(56px,20vw,150px)/.9 var(--ft);text-transform:uppercase;color:#fff;transform:rotate(-6deg)}#vol i{position:absolute;display:grid;place-items:center;left:-15%;top:-12%;width:130%;height:125%;border:12px solid #fff;border-radius:28px;background:var(--acc) radial-gradient(#ffffff2b 3px,#fff0 3.4px) 0 0/26px 26px;box-shadow:0 0 30px #1c1a3a55;transform:translateY(118%) rotate(13deg);animation:volc .66s cubic-bezier(.55,0,.35,1) both;will-change:transform}#vol i+i{background-color:#dc2a24;animation-delay:.07s}
@keyframes volc{42%,52%{transform:none}100%{transform:translateY(-118%) rotate(-11deg)}}
@media (max-width:339px){.cj-t b{font-size:29px}.cj-q{margin:6px 0}.cj-q div{padding:5px 2px}}
'''
