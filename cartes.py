# -*- coding: utf-8 -*-
# ================== LE STYLE DU SITE (hockey et foot) ==================
# Le melange : les tribunes aux couleurs du club de la carte du jour (elle change chaque matin),
# la glace (ou la pelouse), des patinoires coupees en deux avec les visages des joueurs, les pepites en cartes dorees,
# et la surfaceuse (ou la tondeuse) quand on change d'onglet. Polices et couleurs des equipes aussi.
import os, json, time, threading
from datetime import datetime, timedelta

FOND = "#e3edf4"; PELOUSE = "#a9d793"              # la glace du hockey, la pelouse du foot (barre du telephone)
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
# ---------------- les textures : petites images raccordables, tres douces pour que les textes restent faciles a lire ----------------
GLACE = "url(data:image/webp;base64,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)"
GAZON = "url(data:image/webp;base64,UklGRsgCAABXRUJQVlA4ILwCAADwIgCdASpAAUABPm02mUmkIqIhICgAgA2JaW7gJcmHGJPKdXagHt/9eMduujb7AFCBDxCI0fojmifoFDzGmMrrpNThpCh4Nq48yTwNEsHoIkh8xEXHNM+e5EoonEOSUAj4IypojOJ1r09dctpz+DEh9h9xl1luHjRyHmZ0Cg8KeJpMTLbrRBEwnCHc9K77AbPUyCZRRJA8GPag+JmYNz9ULoAISKMTt07DczUxoE8epQjswpD0RX/yHvSrr50shzCEA8mSKJCaAFDQgOaSmoGf4VnfK3sXhNdEIK89Gx/9tkh5Rhxgts6Hgify983/o9z4uTj+vzvjCX4PiX6jxFBlNhSqVlMH8dpjSoikvsigssrgEfQi3rIEKrkawRNOIgAA/vD0DwT/1q0g4NX8/5toShHSuEyFkRGxG3RhTKjcqh//Yk+hyrgoGmZ5cm+ZlVJ7CHEPlMJLtMlziH+F8ZlVoECJT/gXpJ7clmenCXlBjohlByTB2BUZ7JaiFM6Hfrx3llI7hkPvphqu/6GDggxcjEf8YmuokIb25DHeNyCkF+tYgDb3tUur6KxlfPaV5I2g7Eog00iokPpLRVN1AYzRf2EqqSNSq43cZxS4Hm3cCZrJiwkzAlpat5Jn0hiT4j6sCGOES5v/xRkj4Ut5Dkuf455T3rgdFBzpTcWW5QVeMN+y8E605LefK+Foa9hGohSP0bAsJJN0+lJuLBkaqgeCKDXglW6yUdaraga71gR+rNN5A2tcq9Qj4FmNtCnh1oREyMcmbp6L3moQjqK9+/8j2gpF6yGhqNnWVBZ4gqxxMj6YktXEOMtQEcOkrZoukNFlGxDIxu9VhURXnBpkVmIVfG6O6qMaCpR1T2JvMdA0cnEY4i1TaKQZ+45ymYLT4811JxvKYMYT098LreYsOw+40vLLu7nkVIJNggAA)"
# ---------------- les couleurs : glace claire, cartes blanches, encre presque noire, palet et plinthe jaune ----------------
VARS = r''':root{
--bg:#e3edf4;--bg2:#eef3f7;--panel:#fff;--panel2:#edf3f7;--panel3:#d5e1ea;
--line:#0f1b2d24;--line2:#0f1b2d66;
--fg:#0f1b2d;--fg2:#2b394b;--muted:#3f4e61;--dim:#54637a;
--acc:#1f5fbf;--acc2:#1a4a99;--accbg:#1f5fbf1c;--acctx:#fff;
--home:#1f5fbf;--away:#c4122e;
--live:#b3131b;--ok:#0a5c34;--warn:#7a3c00;--gold:#6b4a00;--bad:#a8121a;
--ice:var(--acc2);--red:#c4122e;--neon:var(--acc);--neon2:var(--live);--glow:var(--accbg);
--enc:#0f1b2d;--pal:#12171c;--jau:#f7c62f;--rou:#c4122e;
--c1:#12325a;--c2:#0f1b2d;--t1:#fff;--t2:#fff;--p1:#ffffff1f;
--f:"Sofia Sans",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
--ft:"Sofia Titre","Sofia Sans","Arial Narrow",Arial,sans-serif;
--gl:__GL__;--gls:480px 480px;
color-scheme:light}
'''.replace("__GL__", GLACE)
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

# la 2e couleur du club (la partie droite des tribunes) ; sans elle, une version foncee de la premiere
COUL2 = {"nhl": {"ANA": "#17181b", "BOS": "#17181b", "BUF": "#ffb81c", "CAR": "#17181b", "CBJ": "#ce1126", "CGY": "#f1be48", "CHI": "#17181b", "COL": "#236192", "DAL": "#17181b", "DET": "#7c0a18",
         "EDM": "#0b2a5e", "FLA": "#041e42", "LAK": "#a2aaad", "MIN": "#a6192e", "MTL": "#1b2a78", "NJD": "#17181b", "NSH": "#041e42", "NYI": "#00539b", "NYR": "#ce1126", "OTT": "#17181b",
         "PHI": "#17181b", "PIT": "#17181b", "SEA": "#68a2b9", "SJS": "#17181b", "STL": "#fcb514", "TBL": "#5b9bd8", "TOR": "#00234b", "UTA": "#17181b", "VAN": "#00205b", "VGK": "#b4975a",
         "WPG": "#ac162c", "WSH": "#041e42"}}
COUL["nba"] = {"ATL": "#c8102e", "BOS": "#008348", "BKN": "#1c1c1e", "CHA": "#008ca8", "CHI": "#ce1141", "CLE": "#860038", "DAL": "#0064b1", "DEN": "#0e2240", "DET": "#1d428a", "GS": "#fdb927", "HOU": "#ce0e2d", "IND": "#0c2340", "LAC": "#12173f", "LAL": "#552583", "MEM": "#5d76a9", "MIA": "#98002e", "MIL": "#00471b", "MIN": "#266092", "NO": "#0a2240", "NY": "#006bb6", "OKC": "#007ac1", "ORL": "#0077c0", "PHI": "#1d428a", "PHX": "#29127a", "POR": "#e03a3e", "SAC": "#5a2d81", "SA": "#1c1c1e", "TOR": "#d91244", "UTAH": "#4e008e", "WSH": "#002b5c"}
COUL2["nba"] = {"ATL": "#fdb927", "BOS": "#17181b", "BKN": "#707271", "CHA": "#1d1160", "CHI": "#17181b", "CLE": "#fdbb30", "DAL": "#00285e", "DEN": "#fec524", "DET": "#c8102e", "GS": "#1d428a", "HOU": "#17181b", "IND": "#fdbb30", "LAC": "#c8102e", "LAL": "#fdb927", "MEM": "#12173f", "MIA": "#f9a01b", "MIL": "#0077c0", "MIN": "#0c2340", "NO": "#c8102e", "NY": "#f58426", "OKC": "#ef3b24", "ORL": "#17181b", "PHI": "#ed174c", "PHX": "#e56020", "POR": "#17181b", "SAC": "#63727a", "SA": "#8a9399", "TOR": "#17181b", "UTAH": "#5d9bd3", "WSH": "#e31837"}
COUL["nhl"]["STL"] = "#2f6fc4"; COUL["nhl"]["MTL"] = "#a5182a"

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
/* ===== le style du site : couleurs des equipes, carte du jour, patinoires, cartes dorees, surfaceuse ===== */
var COUL=__COUL__,COUL2=__COUL2__,XF=location.pathname.indexOf('/foot')===0;
function clair(c){var n=parseInt(String(c).slice(1),16);return (.299*(n>>16)+.587*(n>>8&255)+.114*(n&255))>150;}
/* la couleur du texte qui se lit le mieux sur une couleur */
function encre(c){var n=parseInt(String(c).slice(1),16),f=function(v){v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4);},l=.2126*f(n>>16)+.7152*f(n>>8&255)+.0722*f(n&255);return 1.05/(l+.05)>=4?'#fff':'#0f1b2d';}
function fonce(c,k){var n=parseInt(String(c).slice(1),16),f=function(v){return ('0'+Math.max(0,Math.min(255,Math.round(v*k))).toString(16)).slice(-2);};return '#'+f(n>>16)+f(n>>8&255)+f(n&255);}
/* les couleurs trop vives (surtout au foot) sont adoucies */
function doux(c){c=String(c||'').toLowerCase();if(!/^#[0-9a-f]{6}$/.test(c))return '#33414f';if(/^#f[a-f0-9]f[a-f0-9]f[a-f0-9]$/.test(c))return '#eceff3';if(/^#0[0-9a-f][0-3][0-9a-f][ef][0-9a-f]$/.test(c))return '#0a55b5';if(/^#[ef][0-9a-f][0-3][0-9a-f][0-3][0-9a-f]$/.test(c)&&XF)return '#cf1f2b';return c;}
function sobre(){try{return document.body.classList.contains('calme')||matchMedia('(prefers-reduced-motion:reduce)').matches;}catch(e){return false;}}

/* ---------- les couleurs du jour : celles du club de la carte ; acc = on est sur la page d'accueil (les tribunes) ---------- */
var TN={c1:'#12325a',c2:'#0f1b2d',no:''};
function teinte(c1,c2,no,acc){var r=document.documentElement.style,k=c1+c2,b=document.body,m;TN={c1:c1,c2:c2,no:no||''};if(teinte.k!==k){teinte.k=k;[['--c1',c1],['--c2',c2],['--t1',encre(c1)],['--t2',encre(c2)],['--p1',encre(c1)==='#fff'?'#ffffff1f':'#0000001c']].forEach(function(z){r.setProperty(z[0],z[1]);});}
b.classList.toggle('x-acc',!!acc);var t=acc?c1:(XF?'#a9d793':LG==='nba'?'#efdec3':'#e3edf4');if(teinte.t!==t){teinte.t=t;m=document.querySelector('meta[name=theme-color]');if(m)m.setAttribute('content',t);}}

/* ---------- les images : une photo, puis la suivante si elle manque, puis le logo ---------- */
/* ac = photo de match, de = joueur detoure, ph = photo ordinaire, ec = logo */
function xTy(u){return /actionshots/.test(u)?'ac':(/wikimedia|(^|\/)ph\/\d|\.jpe?g(\?|$)/i.test(u)?'ph':'de');}
/* pf = photo preparee pour le site : le visage est toujours au meme endroit */
function xPf(u){return /(^|\/)ph\/\d/.test(u)?(/[?&]g=1/.test(u)?' pf pg':' pf'):'';}
/* une equipe sans logo (ou dont le logo n'existe pas) : ses initiales dans sa couleur */
var SIGL={};
function xSig(t,c){return 'data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><text x="50" y="'+(t.length>3?61:64)+'" text-anchor="middle" font-family="Arial Narrow,Arial,sans-serif" font-weight="700" font-size="'+(t.length>3?33:42)+'" fill="'+(c||'#0f1b2d')+'">'+String(t).replace(/[<&>]/g,'')+'</text></svg>');}
function xImg(P,logo,cl,nl){P=(P||[]).filter(Boolean);var u=P[0]||logo||'';if(!u)return '';var L=P.slice(1).concat(logo&&P[0]?[logo]:[]);
return '<img class="x-i '+(P[0]?xTy(u)+xPf(u):'ec')+(cl?' '+cl:'')+'" src="'+esc(vig(u))+'" alt=""'+(nl?'':' loading="lazy"')+' decoding="async" data-ph="'+esc(JSON.stringify(L))+'"'+(logo?' data-lo="1"':'')+'>';}
document.addEventListener('error',function(e){var i=e.target,p=i&&i.getAttribute&&i.getAttribute('data-ph');if(!p)return;e.stopImmediatePropagation();var L=[];try{L=JSON.parse(p);}catch(er){}var u=L.shift();if(!u&&SIGL[i.getAttribute('src')])u=xSig.apply(null,SIGL[i.getAttribute('src')]);if(!u){i.removeAttribute('data-ph');i.style.visibility='hidden';return;}
i._s0=i._s0||i.getAttribute('src');i.setAttribute('data-ph',JSON.stringify(L));var t=!L.length&&(i.hasAttribute('data-lo')||!i.classList.contains('x-i'))?'ec':xTy(u);['ac','de','ph','ec'].forEach(function(k){i.classList.toggle(k,k===t);});if(t==='ec')i.classList.remove('pf');var d=i.parentNode;if(d.classList.contains('x-fo'))d.classList.toggle('ro',t==='ph');i.src=vig(u);},true);
/* change seulement ce qui a bouge dans la page : les photos ne clignotent pas, les listes gardent leur position */
function xMo(a,b){var i=0,x,y;for(;i<b.childNodes.length;i++){x=a.childNodes[i];y=b.childNodes[i];if(!x){a.appendChild(y.cloneNode(true));continue;}if(x.isEqualNode(y))continue;
if(x.nodeType!==1||y.nodeType!==1||x.nodeName!==y.nodeName){if(x.nodeType===3&&y.nodeType===3)x.nodeValue=y.nodeValue;else a.replaceChild(y.cloneNode(true),x);continue;}
if(x.nodeName==='IMG'&&(x._s0||x.getAttribute('src'))===y.getAttribute('src')){if(!x._s0&&x.className!==y.className)x.className=y.className;continue;}
if(x.nodeName==='IMG'){a.replaceChild(y.cloneNode(true),x);continue;}
var A=x.attributes,B=y.attributes,j;for(j=A.length-1;j>=0;j--)if(!y.hasAttribute(A[j].name))x.removeAttribute(A[j].name);for(j=0;j<B.length;j++)if(x.getAttribute(B[j].name)!==B[j].value)x.setAttribute(B[j].name,B[j].value);xMo(x,y);}
while(a.childNodes.length>b.childNodes.length)a.removeChild(a.lastChild);}
function xMaj(c,h){var t=document.createElement('template');t.innerHTML=h;xMo(c,t.content);}
/* tete ronde : pe = pepite (anneau dore), q = couleur du club */
function xAv(P,logo,q,cl){P=(P||[]).filter(Boolean);return '<span class="x-av'+(P.length?'':' lg')+(cl?' '+cl:'')+'" style="--q:'+esc(q||'#d5dee5')+'">'+xImg(P,logo)+'</span>';}
var GEM='<svg class="x-gem" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12l5 7-11 12L1 10z" fill="#f2b01e"/><path d="M6 3l3 7H1zM18 3l5 7h-8z" fill="#ffe08a"/><path d="M9 10h6l-3 12z" fill="#c98508"/><path d="M6 3h12l-3 7H9z" fill="#ffd24a"/></svg>';
var BAL='<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19" fill="#fff" stroke="#12171c" stroke-width="2"/><path d="M20 12l7.600 5.500-2.900 8.900h-9.400l-2.900-8.900z" fill="#12171c"/><path d="M20 12V3.500M27.600 17.500l8-2.800M24.700 26.400l5 7M15.300 26.400l-5 7M12.400 17.500l-8-2.800" stroke="#12171c" stroke-width="2"/><path d="M14 2.600h12L20 6zM37.600 12l.9 11-4-4zM31 35l-9.800 3.700 3-5zM9 35l9.800 3.700-3-5zM2.400 12l-.9 11 4-4z" fill="#12171c"/></svg>';
function xPc(v){return v==null||v===''||isNaN(v)?'–':Math.round(v)+'<small>&nbsp;%</small>';}
/* « Leon Draisaitl » sur deux lignes : le prenom, puis le reste */
function xNom2(n){n=String(n||'?').trim();var i=n.indexOf(' ');return i<0?esc(n):esc(n.slice(0,i))+'<br>'+esc(n.slice(i+1));}
/* l'en-tete d'une fiche : le nom sur la couleur du club, la photo a droite */
function xTete(n,s,ph,logo,q){var c=doux(q),P=(ph||[]).filter(Boolean);return '<div class="x-he" style="--q:'+c+';--qs:'+fonce(c,clair(c)?.86:.72)+';color:'+encre(c)+'"><div><h1'+(xLong(n,9)?' class="lo"':'')+'>'+xNom2(n)+'</h1><p>'+s+'</p></div>'+xImg(P,logo,'',1)+'</div>';}
/* les espaces qui ne doivent pas se couper : « 12 % », « Aussi : », « 2 pts ou + » */
function typo(h){return String(h).replace(/(\d) (?=(?:%|pts\b|min\b))/g,'$1&nbsp;').replace(/ (?=[:;?!»](?:[\s<]|&|$))/g,'&nbsp;').replace(/(«|&laquo;) /g,'$1&nbsp;').replace(/ &raquo;/g,'&nbsp;&raquo;').replace(/ou \+/g,'ou&nbsp;+');}
/* une phrase qui commence : la premiere lettre en majuscule */
function fjMaj(h){return String(h).replace(/>(&#\d+; ?)?([a-z])/,function(m,a,b){return '>'+(a||'')+b.toUpperCase();});}
function xLong(n,k){return Math.max.apply(0,String(n||'').split(' ').map(function(w){return w.length;}))>(k||9);}

/* ---------- la carte du jour, posee devant les tribunes ----------
o : {id, n nom, no maillot ou code, b grand chiffre, pc 1 = c'est un %, u ce qu'il veut dire, s contre qui, ph photos, logo, op cadrage, c1, c2, q [[mot, %]...], txt, lien, pg} */
var CJR=0,CJI=null;
function carteJour(o){if(CJI!==o.id){CJI=o.id;CJR=0;}var P=o.ph||[],no=String(o.no==null?'':o.no);
return '<section class="x-tri" aria-label="Carte du jour : '+esc(o.n)+'"><div class="x-hr">'+(no?'<div class="x-no'+(no.length>2?' lo':'')+'" aria-hidden="true">'+esc(no)+'</div>':'')+
'<div class="x-pc cj"><div class="x-ca cj-c'+(CJR?' re':'')+'"><button class="x-fa cj-f" data-cj="1" aria-label="Carte du jour : '+esc(o.n)+'. Retourner la carte"><span class="x-fe"'+(o.op?' style="--op:'+esc(o.op)+'"':'')+'>'+xImg(P,o.logo,'',1)+'</span><span class="x-ru">Carte du jour</span><span class="x-cn'+(xLong(o.n)?' lo':'')+'">'+xNom2(o.n)+'</span></button>'+
'<div class="x-fa x-do cj-d"><b class="x-dn">'+esc(o.n)+'</b>'+((o.q||[]).length?'<div class="x-dq">'+o.q.map(function(z){return '<div><b>'+z[1]+'</b><span>'+z[0]+'</span></div>';}).join('')+'</div>':'')+'<p>'+o.txt+'</p><div class="x-dg">'+(o.lien||'')+'<button data-cj="1" class="x-dr" aria-label="Retourner la carte"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 10a8 8 0 1 1 1 7M4 4v6h6"/></svg></button></div>'+(o.pg?'<a class="x-dw" href="'+esc(o.pg)+'" target="_blank" rel="noopener">Photo : '+esc(o.cr||'Wikipédia')+'</a>':'')+'</div></div></div>'+
'<div class="x-dd">'+(o.b!=null&&o.b!==''?'<b>'+o.b+(o.pc?'<small>&nbsp;%</small>':'')+'</b><p>'+o.u+'</p>':'')+'<p>'+o.s+'</p></div></div></section><div class="x-bande"></div>';}
document.addEventListener('click',function(e){var t=e.target,b=t&&t.closest&&t.closest('[data-cj],.cj-d');if(!b||(!b.hasAttribute('data-cj')&&t.closest('a,button')))return;CJR=CJR?0:1;var c=b.closest('.cj-c');c.classList.toggle('re',!!CJR);var f=c.querySelector(CJR?'.x-dg button':'.cj-f');if(f)setTimeout(function(){try{f.focus({preventScroll:true});}catch(er){}},320);});

/* ---------- une pepite : la carte doree ----------
o : {at attributs, n, v %, u, ph, logo, g bas gauche, d bas droite, why, r} */
function carteOr(o,i){return '<button class="x-or" '+(o.at||'')+' style="--n:'+(i||0)+'"><span class="x-oi"><span class="x-ot"><b'+(xLong(o.n)?' class="lo"':'')+'>'+xNom2(o.n)+'</b><em>'+xPc(o.v)+'</em><span>'+o.u+'</span></span><span class="x-om">'+xImg(o.ph,o.logo)+'</span></span>'+
(o.g||o.d||o.why||o.r?'<span class="x-ob">'+(o.g||o.d?'<span class="x-ol"><span>'+(o.g||vMaj(o.d))+'</span>'+(o.g&&o.d?'<span>'+o.d+'</span>':'')+'</span>':'')+(o.r?'<span class="'+(o.r==='g'?'mok':'mko')+'">'+(o.r==='g'?'&#10003; Passée':(o.r==='p'?'&#10007; Ratée':'Remboursée'))+'</span>':'')+(o.why?'<span class="x-oy">'+o.why+'</span>':'')+'</span>':'')+'</button>';}

/* ---------- un match : la patinoire (ou le terrain) coupee en deux camps, un joueur de chaque equipe qui depasse ----------
o : {at, cl, aria, tag, x limite des couleurs, y (foot : fin du match nul), p palet, m au milieu, b dessous, e et z : {c couleur, ph, logo photo, lo petit logo, n nom, v chiffre, f favori, at}} */
function xCote(t,z){var g=t.at?'button':'span';return '<'+g+' class="x-eq'+(z?' z':'')+(t.f?' fv':'')+'"'+(t.at?' '+t.at:'')+'>'+(t.lo?'<img class="mlo" src="'+esc(vig(t.lo))+'" alt="">':'')+'<span><b'+(xLong(t.n,10)?' class="lo"':'')+'>'+esc(t.n)+'</b><em>'+t.v+'</em></span></'+g+'>';}
function xMatch(o,i){var lim=/\bxg\b/.test(o.cl||'')?42:38,x=Math.max(lim,Math.min(100-lim,o.x)),y=o.y==null?x:o.y,k=o.y==null?x/100:(o.x+o.y)/200,st='--n:'+(i||0)+';--a:'+esc(o.e.c)+';--z:'+esc(o.z.c)+';--x:'+(o.y==null?x:o.x)+'%;--y:'+y+'%;--k3:'+k,T=o.tag||'button';
return '<'+T+' class="x-ma'+(o.cl?' '+o.cl:'')+'" '+(o.at||'')+(o.aria?' aria-label="'+esc(o.aria)+'"':'')+' style="'+st+'"><span class="x-pw"><span class="x-pt"><i class="a"></i><i class="z"></i><i class="r"></i></span><span class="x-vi">'+xImg(o.e.ph,o.e.logo,'ga')+xImg(o.z.ph,o.z.logo,'dr')+'</span>'+(o.p||'')+xConf(o)+'</span>'+
'<span class="x-nm">'+xCote(o.e,0)+'<span class="x-mi">'+(o.m||'')+'</span>'+xCote(o.z,1)+'</span>'+(o.b?'<span class="x-mb">'+o.b+'</span>':'')+'</'+T+'>';}

/* ---------- un joueur : la carte dont le visage depasse ----------
o : {at, n, v, q couleur, ph, logo, s petite ligne, ok, g pepite} */
function xJou(o,i){var P=(o.ph||[]).filter(Boolean),c=doux(o.q);return '<li><button class="x-jo mjo'+(o.ok?' ok':'')+'" '+(o.at||'')+' style="--n:'+(i||0)+';--q:'+c+';--qs:'+fonce(c,clair(c)?.86:.72)+'"><span class="x-fo'+(P[0]?(xTy(P[0])==='ph'?' ro':''):'')+'">'+xImg(P,o.logo)+'</span><b'+(xLong(o.n,8)?' class="lo'+(xLong(o.n,11)?' tl':'')+'"':'')+'><span>'+xNom2(o.n)+(o.g?' '+GEM:'')+'</span></b><em>'+xPc(o.v)+'</em>'+(o.s?'<small>'+o.s+'</small>':'')+'</button></li>';}

/* ---------- le bilan : le palet (ou le ballon) s'arrete au bon % ---------- */
function xBa(){return XF?BAL:'';}
function xBar(o){var r=o.v==null;return '<'+(o.at?'button':'div')+' class="x-bl" '+(o.at||'')+'><span class="x-bh"><span><b>'+o.t+'</b><small>'+(o.s||'')+'</small></span>'+(r?'':'<em>'+xPc(o.v)+'</em>')+'</span>'+(r?'':'<span class="x-jg" style="--x:'+Math.max(0,Math.min(100,+o.v||0))+'%"><i></i><u>'+xBa()+'</u></span>')+'</'+(o.at?'button':'div')+'>'+(o.h||'');}

/* ---------- la surfaceuse (ou la tondeuse) passe et laisse la nouvelle page : elle est deja la, dessous, on n'attend pas ---------- */
function xEngin(){var a=TN.c1,b=TN.c2;return XF?'<svg viewBox="0 0 250 150"><path d="M40 104V74q0-9 9-9h62l12-30q3-8 12-8h8v10h-6l-10 28h58q22 0 24 22v17z" fill="'+a+'"/><path d="M52 104V84h58v20z" fill="'+b+'"/><path d="M92 62h34v-8H98q-6 0-6 8zM84 34h12v28H84z" fill="#12171c"/><circle cx="106" cy="20" r="11" fill="#f1c7a3"/><path d="M94 18q12-20 24 0z" fill="'+b+'"/><path d="M94 32h26v24H94z" fill="'+b+'"/><path d="M118 100h70v14h-70z" fill="#2c3640"/><circle cx="66" cy="112" r="24" fill="#12171c"/><circle cx="66" cy="112" r="10" fill="#dfe8ee"/><circle cx="196" cy="118" r="17" fill="#12171c"/><circle cx="196" cy="118" r="7" fill="#dfe8ee"/></svg>'
:'<svg viewBox="0 0 250 150"><path d="M6 112h44v20H6z" fill="#8a99a6"/><path d="M2 130h50v7H2z" fill="#5c6b78"/><path d="M44 78q0-6 6-6h176q12 0 12 12v32H44z" fill="'+a+'"/><path d="M106 72V34q0-7 7-7h96q8 0 11 8l12 37z" fill="#fff"/><path d="M106 58h121l4.500 14H106z" fill="'+b+'"/><text x="160" y="53" text-anchor="middle" font-size="29" font-weight="900" font-family="Sofia Titre" fill="'+(clair(a)?'#0f1b2d':a)+'">'+esc(TN.no)+'</text><path d="M46 44h9v28h-9z" fill="#12171c"/><path d="M57 42h25q4 0 4 4v26H57z" fill="'+b+'"/><path d="M80 50l17 6v6l-17-3z" fill="'+b+'"/><path d="M94 48l5 24" stroke="#12171c" stroke-width="4" stroke-linecap="round"/><circle cx="71" cy="31" r="11" fill="#f1c7a3"/><path d="M58 30q3-16 26-6l-1 5z" fill="'+a+'"/><path d="M44 104h194v12H44z" fill="#0f1b2d"/><circle cx="232" cy="92" r="5" fill="#f7c62f"/><circle cx="88" cy="118" r="20" fill="#12171c"/><circle cx="88" cy="118" r="8" fill="#dfe8ee"/><circle cx="196" cy="118" r="20" fill="#12171c"/><circle cx="196" cy="118" r="8" fill="#dfe8ee"/></svg>';}
var VOLF=0;
function volCartes(fn,nom){fn();if(!nom||sobre())return;var d=document.getElementById('vol');if(!d){d=document.createElement('div');d.id='vol';d.setAttribute('aria-hidden','true');document.body.appendChild(d);}
clearTimeout(VOLF);d.innerHTML='<i style="color:'+(XF?'#fff':(clair(TN.c1)?(clair(TN.c2)?'#0f1b2d':TN.c2):TN.c1))+'"><b>'+esc(nom||'')+'</b></i>'+xEngin();VOLF=setTimeout(function(){d.innerHTML='';},560);}
/* une page arrive : k = anim (tout se met en place), glg (de la droite), gld (de la gauche). Toujours retire avant un simple rafraichissement ;
arriveFin rend l'arrivee qui venait juste de commencer (les donnees sont arrivees pendant l'animation) : on la rejoue sur la page complete. */
function arriveFin(c){clearTimeout(c._t);var r='';['anim','glg','gld'].forEach(function(k){if(c.classList.contains(k)){c.classList.remove(k);if(Date.now()-c._ar<400)r=k;}});return r;}
function arrive(c,k){arriveFin(c);if(sobre())return;void c.offsetWidth;c.classList.add(k);c._ar=Date.now();c._t=setTimeout(function(){arriveFin(c);},1050);}
'''.replace("__COUL__", json.dumps(COUL, ensure_ascii=True, separators=(",", ":"))).replace("__COUL2__", json.dumps(COUL2, ensure_ascii=True, separators=(",", ":")))

CSS = r'''
@property --x{syntax:"<percentage>";inherits:true;initial-value:50%}
@property --y{syntax:"<percentage>";inherits:true;initial-value:50%}
.x-i,.x-av img{display:block}.x-gem{display:inline-block;width:.8em;height:.8em;margin-right:.22em;vertical-align:-.04em}
/* ===== 1. les tribunes : aux couleurs du club du jour ===== */
.x-tri{position:relative;margin:calc(-1*var(--top)) calc(-1*var(--pad)) 0;padding-top:var(--top);color:var(--t1);background:linear-gradient(104deg,#0000 0 60%,var(--c2) 60.2%),radial-gradient(circle at 50% 50%,var(--p1) 2.1px,#0000 2.4px) 0 0/13px 13px,var(--c1)}
.x-hr{position:relative;display:grid;grid-template-columns:minmax(0,58%) minmax(0,1fr);gap:16px;height:326px;padding:6px 14px 0 20px}
.x-no{position:absolute;right:6px;top:-20px;font:900 230px/.88 var(--ft);letter-spacing:-.03em;color:var(--t2);opacity:.17}.x-no.lo{top:6px;font-size:92px}
.x-dd{position:relative;align-self:end;min-width:0;padding-bottom:44px;color:var(--t2)}.x-dd b{display:block;font:900 clamp(46px,14.4vw,58px)/.88 var(--ft);white-space:nowrap}.x-dd b small{font-size:.6em}.x-dd p{margin:4px 0 0;font-size:18px;font-weight:700;line-height:1.2}.x-dd p+p{margin-top:8px;font-weight:500}
.x-pc{position:relative;z-index:4;height:346px;margin-top:2px;perspective:900px;transform:rotate(-3.5deg)}.x-pc::before{content:"";position:absolute;inset:0;border-radius:16px;background:#fff;box-shadow:0 2px 6px #0004;transform:rotate(7deg) translate(7px,2px)}
.x-ca{position:relative;width:100%;height:100%;transform-style:preserve-3d;transition:transform .7s cubic-bezier(.3,1.3,.5,1)}.x-ca.re{transform:rotateY(180deg)}.anim .x-ca:not(.re){animation:xdn .34s cubic-bezier(.2,1.2,.4,1)}@keyframes xdn{from{transform:translateY(-70px) rotate(-14deg);opacity:0}}
.x-fa{position:absolute;inset:0;display:block;width:100%;padding:7px;border:0;border-radius:16px;background:#fff;color:var(--enc);text-align:left;box-shadow:0 10px 24px #0f1b2d5c;-webkit-backface-visibility:hidden;backface-visibility:hidden;transition:visibility 0s .22s}.x-ca.re .cj-f,.x-ca:not(.re) .cj-d{visibility:hidden}
.x-fe{display:block;height:280px;overflow:hidden;border-radius:10px 10px 0 0;background:#fff}.x-fe img{width:100%;height:100%;object-fit:cover;object-position:var(--op,50%) 20%;-webkit-mask:linear-gradient(#000 74%,#0000 99%);mask:linear-gradient(#000 74%,#0000 99%)}.x-fe img.ph{object-position:var(--op,50%) 14%}
.x-fe:has(.de){background:linear-gradient(170deg,var(--c1),var(--c2))}.x-fe img.de{height:86%;margin-top:14%;object-fit:cover;object-position:50% 0;-webkit-mask:none;mask:none}.x-fe:has(.de)::after{content:"";position:absolute;left:0;right:0;bottom:0;height:40%;background:linear-gradient(#fff0,#fff 78%)}.x-fe{position:relative}.x-fe img.ec{padding:24px 24px 60px;object-fit:contain;object-position:50% 50%;-webkit-mask:none;mask:none}
.x-ru{position:absolute;left:-6px;top:18px;padding:6px 18px 6px 12px;background:var(--c2);color:var(--t2);font:900 20px/.95 var(--ft);text-transform:uppercase;clip-path:polygon(0 0,100% 0,calc(100% - 9px) 50%,100% 100%,0 100%)}
.x-cn{position:absolute;left:14px;right:8px;bottom:14px;font:900 clamp(26px,8vw,33px)/.9 var(--ft);text-transform:uppercase}.x-cn.lo{font-size:clamp(22px,6.8vw,28px)}
.x-do{display:flex;flex-direction:column;padding:16px 14px;transform:rotateY(180deg);background:var(--enc);color:#fff;cursor:pointer}.x-dn{font:900 27px/.9 var(--ft);text-transform:uppercase}.x-dq{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:10px 0 0}.x-dq div{padding:7px 2px 6px;border-radius:9px;background:#ffffff1c;text-align:center}.x-dq b{display:block;font:900 28px/1 var(--ft)}.x-dq small{font-size:.62em}.x-dq span{display:block;font-size:16px;line-height:1.15}
.x-do p{margin:9px 0 0;font-size:16px;line-height:1.25}.x-dg{display:flex;gap:6px;margin-top:auto}.x-dg button{flex:1;min-height:44px;padding:0 6px;border:0;border-radius:10px;background:#fff;color:var(--enc);font-size:16px;font-weight:700}.x-dg .x-dr{flex:none;width:44px;background:#ffffff2b;color:#fff}.x-dr svg{display:block;width:22px;margin:auto;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}.x-do :focus-visible{outline-color:var(--jau)}.x-dw{margin-top:7px;color:#fff;font-size:16px;text-align:center}
/* ===== 2. la bande : elle separe les tribunes du jeu ===== */
.x-bande{position:relative;z-index:2;height:42px;margin:0 calc(-1*var(--pad));background:linear-gradient(var(--c2) 0 5px,#fff 5px 31px,var(--jau) 31px);box-shadow:0 5px 10px #0f1b2d26}.fb .x-bande{background:linear-gradient(var(--c2) 0 5px,#fff 5px)}
/* ===== 3. les titres et les choix : le palet (ou le carton jaune) montre ou tu es ===== */
.x-hx{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:24px 0 0}.x-hx h2{margin:0}.x-hx button{flex:none;min-height:44px;padding:0;border:0;background:none;color:var(--fg);font-size:17px;font-weight:700;text-decoration:underline;text-underline-offset:3px}
.x-sub{margin:5px 0 0;font-size:17px;font-weight:600;line-height:1.35}
/* ===== 4. les pepites : la carte doree ===== */
.x-or{position:relative;display:block;width:100%;padding:4px;border:0;border-radius:16px;background:linear-gradient(112deg,#ffd95a,#f2b01e 38%,#ffe894 52%,#eda414 78%,#ffcf45);color:#2b1c00;text-align:left;box-shadow:0 6px 0 #a56a0040,0 10px 16px #0f1b2d26}.x-or:active,.x-ma:active .x-pw,.x-jo:active{scale:.98}
.x-oi{position:relative;display:block;min-height:150px;padding:11px 0 10px 13px}.x-oi::after{content:"";position:absolute;inset:0;border-radius:12px;background:linear-gradient(105deg,#fff0 42%,#ffffff9e 50%,#fff0 58%) 130% 0/300% 100% no-repeat;pointer-events:none}.anim .x-oi::after{animation:xbri .7s ease-in-out .25s}@keyframes xbri{100%{background-position:-40% 0}}
.x-ot{position:relative;z-index:2;display:block;width:calc(100% - 142px)}.x-ot b{display:block;font:900 27px/.92 var(--ft);text-transform:uppercase}.x-ot b.lo{font-size:24px}.x-ot em{display:block;margin-top:9px;font:900 45px/.9 var(--ft)}.x-ot em small{font-size:.6em}.x-ot span{display:block;margin-top:2px;font-size:18px;font-weight:700;line-height:1.15}
.x-om{position:absolute;right:0;bottom:0;width:158px;height:100%;clip-path:inset(-60px -20px 0 0 round 0 0 12px 0)}.x-om img{position:absolute;right:-10px;bottom:0;width:172px;height:172px;max-width:none;object-fit:contain;object-position:50% 100%}
.x-om:has(.ph){clip-path:none}.x-om img.ph{right:12px;bottom:12px;width:118px;height:158px;object-fit:cover;object-position:50% 12%;border:4px solid #fff;border-radius:9px;rotate:3deg;box-shadow:0 4px 9px #6b440066}.x-om img.ec{right:18px;bottom:22px;width:104px;height:104px;padding:14px;border-radius:50%;background:#fff;object-position:50% 50%}
.x-ob{display:block;padding:10px 12px;border-radius:0 0 12px 12px;background:#fffdf5;font-size:17px;line-height:1.3}.x-ob>span{display:block}.x-ob>span+span{margin-top:4px}.x-ob .x-ol{display:flex;justify-content:space-between;gap:8px;font-weight:700}.x-ol>span:last-child:not(:first-child){flex:none}
.x-dl{display:flex;gap:14px;margin:0 calc(-1*var(--pad));padding:14px var(--pad) 18px;overflow-x:auto;scroll-snap-type:x proximity;scroll-padding:var(--pad);scrollbar-width:none}.x-dl::-webkit-scrollbar{display:none}.x-dl .x-or{flex:0 0 min(306px,86vw);scroll-snap-align:start}.x-dl.v{padding-top:24px}
.x-pl{padding-bottom:14px}.x-pl .x-or{margin-top:18px}.x-pl.v .x-or{margin-top:32px}
.x-or.att{background:#f3dfa3;box-shadow:0 6px 0 #a56a0022}.x-or.att .x-oi{min-height:206px}
/* ===== 5. un match : la patinoire coupee en deux camps ===== */
.x-ma{display:block;width:100%;margin:0 0 26px;padding:16px 0 0;border:0;background:none;color:var(--fg);text-align:left}
.x-pw{position:relative;display:block}.x-pt{position:relative;display:block;height:100px;overflow:hidden;border:5px solid #fff;border-radius:50px;background:#fff;box-shadow:0 0 0 2px var(--enc),0 7px 0 1px #0f1b2d26}
.x-pt i{position:absolute;inset:0}.x-pt .a{background:var(--a);clip-path:polygon(0 0,calc(var(--x) + 6px) 0,calc(var(--x) - 16px) 100%,0 100%)}.x-pt .z{background:var(--z);clip-path:polygon(calc(var(--y) + 16px) 0,100% 0,100% 100%,calc(var(--y) - 6px) 100%)}.x-pt .r{background:var(--rou);clip-path:polygon(calc(var(--x) + 9px) 0,calc(var(--x) + 13px) 0,calc(var(--x) - 9px) 100%,calc(var(--x) - 13px) 100%)}
.x-vi{position:absolute;inset:0 5px 5px;clip-path:inset(-60px 0 0 0 round 0 0 45px 45px)}.x-vi img{position:absolute;bottom:0;width:130px;height:130px;max-width:none;object-fit:contain;object-position:50% 100%}.x-vi .ga{left:-1px}.x-vi .dr{right:-1px}
.x-vi:has(.ph){clip-path:none}.x-vi img.ph{bottom:5px;width:78px;height:108px;object-fit:cover;object-position:50% 12%;border:4px solid #fff;border-radius:9px;background:#fff;box-shadow:0 4px 9px #0f1b2d59}.x-vi .ph.ga{left:22px;rotate:-3deg}.x-vi .ph.dr{right:22px;rotate:3deg}
.x-vi img.ec{bottom:13px;width:70px;height:70px;padding:9px;border-radius:50%;background:#fff;object-position:50% 50%}.x-vi .ec.ga{left:26px}.x-vi .ec.dr{right:26px}
.x-pk{position:absolute;left:calc(5px + (100% - 10px)*var(--k3));top:50%;display:grid;place-items:center;align-content:center;width:56px;height:56px;margin:-30px 0 0 -28px;border-radius:50%;background:radial-gradient(circle at 38% 26%,#4a545e,var(--pal) 62%);color:#fff;font-size:17px;font-weight:800;line-height:1.05;text-align:center;box-shadow:0 4px 0 #000,0 8px 10px #0006}
.x-nm{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:6px;align-items:center;margin-top:14px;padding:0 2px}.x-eq{display:flex;align-items:center;gap:8px;min-width:0;padding:0;border:0;background:none;color:inherit;text-align:left}.x-eq.z{flex-direction:row-reverse;text-align:right}.x-eq .mlo{flex:none;width:36px;height:36px;object-fit:contain}.x-eq>span:last-child{min-width:0}.x-eq b{display:block;font-size:17px;font-weight:600;line-height:1.05;overflow-wrap:anywhere}.x-eq em{display:block;margin-top:2px;font:900 25px/.95 var(--ft)}.x-eq em small{font-size:.66em}.x-eq.fv b{font-weight:800}.x-eq b.lo{font-size:16px;letter-spacing:-.045em}.x-eq.fv em{font-size:32px}
.x-mi{display:block;font-size:17px;font-weight:700;line-height:1.15;text-align:center}.x-mi b{display:block;font-size:20px;font-weight:800}.x-mb{display:block;margin-top:8px;font-size:17px;font-weight:600;line-height:1.3;text-align:center}.x-mb .gtag{margin:0 6px 0 0}
/* en direct : le palet s'allume ; un but : la patinoire aussi */
.x-ma.dir .x-pt{box-shadow:0 0 0 3px var(--live),0 7px 0 2px #0f1b2d26}.x-ma.dir .x-pk{width:66px;height:66px;margin:-36px 0 0 -33px;outline:3px solid #ff5a50}.anim .x-ma.dir .x-pk,.anim .x-ma.dir .x-bal{animation:xdir .9s ease-in-out}@keyframes xdir{25%,75%{outline-color:#fff}50%{outline-color:#ff5a50}}
.x-ma.but .x-pt{animation:xbut 1.7s ease-out}@keyframes xbut{0%,40%{box-shadow:0 0 0 7px var(--jau),0 0 34px 16px #f7c62f}}
.x-ma.xg{margin-bottom:8px;padding-top:44px}.xg .x-pt{height:122px;border-radius:61px}.xg .x-vi{clip-path:inset(-60px 0 0 0 round 0 0 56px 56px)}.xg .x-vi:has(.ph){clip-path:none}.xg .x-vi img{width:162px;height:162px}.xg .x-vi img.ph{width:92px;height:128px}.xg .x-vi img.ec{width:86px;height:86px;bottom:16px}.xg .x-pk{width:66px;height:66px;margin:-36px 0 0 -33px;font-size:19px}.xg .x-eq .mlo{width:48px;height:48px}.xg .x-eq.fv em{font-size:36px}.xg .x-eq em{font-size:27px}.xg .x-eq{min-height:52px}
/* le foot : un terrain ; au milieu, le match nul ; les photos sont des vignettes */
.fb .x-ma{padding-top:22px}.fb .x-ma.xg{padding-top:42px}.fb .x-pt{height:94px;border-radius:14px;background:repeating-linear-gradient(90deg,#4f9f49 0 16px,#479441 16px 32px)}.fb .x-pt .a{clip-path:polygon(0 0,var(--x) 0,var(--x) 100%,0 100%)}.fb .x-pt .z{clip-path:polygon(var(--y) 0,100% 0,100% 100%,var(--y) 100%)}.fb .x-pt .r{background:#fff;clip-path:polygon(var(--x) 0,calc(var(--x) + 3px) 0,calc(var(--x) + 3px) 100%,calc(var(--y) - 3px) 100%,calc(var(--y) - 3px) 0,var(--y) 0,var(--y) 100%,var(--x) 100%)}
.fb .x-vi{clip-path:none}.fb .x-vi .ph.ga{left:7px}.fb .x-vi .ph.dr{right:7px}.fb .x-vi .ec.ga{left:9px}.fb .x-vi .ec.dr{right:9px}.fb .x-vi img.ec{bottom:10px}.fb .xg .x-pt{height:112px;border-radius:16px}.fb .xg .x-vi img.ph{width:96px;height:132px}.fb .xg .x-vi img.ec{width:80px;height:80px;bottom:14px}
.x-bal{position:absolute;left:calc(5px + (100% - 10px)*var(--k3));top:50%;width:42px;height:42px;margin:-21px;border-radius:50%;box-shadow:0 5px 8px #0006}.x-bal svg{display:block}.x-ma.dir .x-bal{outline:4px solid #ff5a50}
/* arrivee : les couleurs s'ouvrent depuis le centre, les joueurs montent */
.anim .x-pw{animation:xcp .34s cubic-bezier(.2,.9,.25,1) both;animation-delay:calc(min(var(--n),4)*25ms)}@keyframes xcp{from{--x:50%;--y:50%}}.anim .x-vi img{animation:xvi .3s cubic-bezier(.2,1.3,.4,1) both;animation-delay:calc(min(var(--n),4)*25ms + 50ms)}@keyframes xvi{from{transform:translateY(70px)}}
/* ===== 6. les joueurs : des cartes dont le visage depasse ===== */
.x-fo img.de:not([src*="nhle.com"]){width:154px;height:154px;margin-left:-77px}.x-vi img.de:not([src*="nhle.com"]){width:112px;height:112px}.xg .x-vi img.de:not([src*="nhle.com"]){width:146px;height:146px}.x-gr{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:36px 14px;margin:0;padding:36px 0 8px;list-style:none}.x-gr>li:nth-child(4n+1){rotate:-1.1deg}.x-gr>li:nth-child(4n+2){rotate:.9deg}.x-gr>li:nth-child(4n+3){rotate:.7deg}.x-gr>li:nth-child(4n){rotate:-.9deg}
.x-he{position:relative;display:grid;align-items:center;min-height:150px;margin-bottom:14px;padding:14px 150px 14px 16px;border-radius:16px;background:linear-gradient(104deg,var(--q) 0 58%,var(--qs) 58.3%)}.x-he h1{margin:0;color:inherit;font-size:30px}.x-he h1.lo{font-size:25px}.x-he p{margin:6px 0 0;font-size:17px;line-height:1.25;color:inherit}.x-he img{position:absolute;right:0;bottom:0;width:168px;height:168px;object-fit:contain;object-position:50% 100%;border-radius:0 0 16px 0}.x-he img.ph{right:12px;top:12px;bottom:12px;width:112px;height:calc(100% - 24px);object-fit:cover;object-position:50% 14%;border:4px solid #fff;border-radius:10px;rotate:2deg}.x-he img.ec{right:20px;bottom:auto;top:calc(50% - 52px);width:104px;height:104px;padding:16px;border-radius:50%;background:#fff}
.x-jo{position:relative;display:grid;grid-template:minmax(116px,1fr) auto/minmax(0,1fr) auto;gap:6px;align-items:center;width:100%;height:100%;padding:8px 8px 10px;border:0;border-radius:14px;background:#fff;color:var(--fg);text-align:left;box-shadow:0 5px 0 #0f1b2d1f}.x-jo.ok{box-shadow:0 0 0 3px #0d7a45,0 6px 0 3px #0f1b2d26}
.x-fo{position:relative;grid-column:1/-1;display:block;height:100%;min-height:116px;border-radius:9px;clip-path:inset(-60px 0 0 0 round 0 0 9px 9px)}.x-fo::before{content:"";position:absolute;inset:0;border-radius:9px;background:linear-gradient(104deg,var(--q) 0 62%,var(--qs) 62.3%)}.x-fo img{position:absolute;left:50%;bottom:0;width:186px;height:186px;max-width:none;margin-left:-93px;object-fit:contain;object-position:50% 100%}
.x-fo img.ec{bottom:calc(50% - 40px);width:80px;height:80px;margin-left:-40px;padding:11px;border-radius:50%;background:#fff;object-position:50% 50%}.x-fo.ro{min-height:150px}.x-fo.ro:has(.ec){min-height:116px}.x-fo img.ph{inset:0;width:100%;height:100%;margin:0;object-fit:cover;object-position:50% 16%;border-radius:9px}
.x-jo b{display:flex;align-items:center;min-height:45px;padding-left:4px;font:900 23px/.92 var(--ft);text-transform:uppercase}.x-jo b.lo{font-size:20px;letter-spacing:-.01em}.x-jo b.tl{font-size:17px}.x-jo b .x-gem{margin:0;vertical-align:-.1em}.x-jo em{font:900 32px/.9 var(--ft);white-space:nowrap}.x-jo em small{font-size:.58em}.x-jo>small{grid-column:1/-1;padding:0 4px;font-size:16px;line-height:1.2}
.anim .x-gr>li,.glg .x-gr>li{animation:xpo .3s cubic-bezier(.2,1.4,.4,1) backwards;animation-delay:calc(min(var(--n,0),5)*24ms)}@keyframes xpo{from{transform:translateY(-26px) rotate(7deg);opacity:0}}
/* ===== 7. les tetes rondes ===== */
.x-av{position:relative;flex:none;display:block;width:54px;height:54px;overflow:hidden;border-radius:50%;background:var(--q)}.x-av img{width:100%;height:100%;object-fit:cover;object-position:50% 8%}.x-av img.pf{position:absolute;left:-23%;top:-20%;width:146%;max-width:none;height:auto}.x-av img.pf.pg{left:-3%;top:-7%;width:106%}.x-av.lg,.x-av:has(.ec){background:#fff;box-shadow:inset 0 0 0 2px #d5dee5}.x-av img.ec{object-fit:contain;object-position:50% 50%;padding:9px}.x-av.pe,.x-av.pe.lg,.x-av.pe:has(.ec){box-shadow:0 0 0 3px #f2b01e}
.x-vs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px 8px;margin:14px 0 0;padding:0;list-style:none}.x-vs>li{min-width:0}.x-vs button{display:grid;justify-items:center;align-content:start;gap:6px;width:100%;padding:0;border:0;background:none;color:inherit;font-size:17px;font-weight:600;line-height:1.15;text-align:center;overflow-wrap:anywhere}.x-vs .x-av{width:82px;height:82px}.x-vs .x-av img.ec{padding:15px}.x-vs small{font-size:16px;font-weight:500;color:var(--fg2)}
/* ===== 8. le bilan : le palet s'arrete au bon % ===== */
.x-bl{display:block;width:100%;margin:0 0 14px;padding:14px 16px 18px;border:0;border-radius:16px;background:#fff;color:var(--fg);text-align:left}.x-bh{display:flex;align-items:flex-end;justify-content:space-between;gap:10px}.x-bh>span{min-width:0}.x-bh b{display:block;font-size:19px;font-weight:800;line-height:1.2}.x-bh small{font-size:17px;line-height:1.25}.x-bh>span>small{display:block;color:var(--fg2)}.x-bh em{flex:none;font:900 36px/.9 var(--ft)}.x-bh em small{font-size:.62em}
.x-jg{position:relative;display:block;height:12px;margin:16px 13px 4px;border-radius:6px;background:#dbe4eb}.x-jg i{position:absolute;inset:0 auto 0 -13px;width:calc(var(--x) + 13px);border-radius:6px;background:var(--cj,var(--c1))}.x-jg u{position:absolute;left:var(--x);top:50%;width:26px;height:26px;margin:-14px;border-radius:50%;background:radial-gradient(circle at 38% 26%,#4a545e,var(--pal) 62%);box-shadow:0 3px 0 #000}.fb .x-jg u{background:none;box-shadow:none}.fb .x-jg u svg{display:block;width:28px;height:28px}.anim .x-jg{animation:xjg .45s cubic-bezier(.2,.9,.25,1) both}@keyframes xjg{from{--x:0%}}
/* une page qui arrive de la droite (on ouvre) ou de la gauche (on revient) */
#content.glg,#kc.glg{animation:glg .2s cubic-bezier(.2,.9,.3,1)}@keyframes glg{from{transform:translateX(64px);opacity:0}}
#content.gld,#kc.gld{animation:gld .2s cubic-bezier(.2,.9,.3,1)}@keyframes gld{from{transform:translateX(-64px);opacity:0}}
@keyframes dist{from{transform:translateY(30px) scale(.94) rotate(3deg);opacity:0}}
/* ===== 9. la surfaceuse (ou la tondeuse) passe et laisse la nouvelle page ===== */
#vol{position:fixed;inset:0;z-index:58;overflow:hidden;pointer-events:none}#vol:empty{display:none}
#vol i{position:absolute;inset:0;display:grid;place-items:center;background:linear-gradient(90deg,#f6fbfe,#e6f1f8 70%,#b9d5e6);font-style:normal;animation:xea .5s cubic-bezier(.45,.05,.7,.6) both}#vol b{font:900 clamp(64px,23vw,150px)/.88 var(--ft);text-transform:uppercase;text-align:center;transform:rotate(-5deg)}.fb #vol i{background:repeating-linear-gradient(90deg,#8fc877 0 60px,#7fbb67 60px 120px)}.fb #vol b{text-shadow:0 3px 0 #0f1b2d40}
#vol svg{position:absolute;left:0;bottom:calc(var(--bn) + 26px + env(safe-area-inset-bottom));width:250px;filter:drop-shadow(0 8px 6px #0f1b2d40);animation:xzz .5s cubic-bezier(.45,.05,.7,.6) both}
@keyframes xea{0%,16%{transform:none}100%{transform:translateX(101%)}}@keyframes xzz{0%,16%{transform:translateX(-200px)}100%{transform:translateX(calc(100vw - 100px))}}
@media (max-width:389px){.x-hr{padding-left:14px;gap:12px}.x-vi img{width:112px;height:112px}.x-pt{height:90px}.x-pk{width:52px;height:52px;margin:-28px 0 0 -26px;font-size:16px}.x-nm{gap:4px}.x-eq{gap:6px}.x-eq .mlo{width:30px;height:30px}.x-eq b{font-size:16px;letter-spacing:-.02em}.x-mi{font-size:16px}.x-mi b{font-size:18px}.x-eq.fv em{font-size:28px}.xg .x-vi img{width:134px;height:134px}.xg .x-pt{height:106px}.xg .x-eq .mlo{width:36px;height:36px}.x-vi img.ec{width:62px;height:62px}.fb .x-vi img.ph{width:66px;height:94px}.fb .x-pt{height:84px}.fb .xg .x-vi img.ph{width:78px;height:112px}.x-bal{width:34px;height:34px;margin:-17px}.x-jo b{padding-left:1px;font-size:20px}.x-jo b.lo{font-size:17px}.x-jo em{font-size:26px}.x-jo{gap:3px;padding:7px 6px 9px}.x-gr{gap:34px 10px}.fb .x-eq .mlo{width:24px;height:24px}.fb .x-eq{gap:5px}.x-dd p{font-size:16px}.x-ot b{font-size:25px}.x-ot b.lo{font-size:22px}.x-ot em{font-size:41px}.x-om img{width:158px;height:158px}.x-ot{width:calc(100% - 128px)}}
@media (min-width:600px){.x-tri{background-image:linear-gradient(104deg,#0000 0 40%,var(--c2) 40.2%),radial-gradient(circle at 50% 50%,var(--p1) 2.1px,#0000 2.4px)}.x-hr{grid-template-columns:250px minmax(0,1fr);gap:30px;padding-left:32px}.x-dd b{font-size:92px}.x-dd p{font-size:20px}.x-no{right:24px}.x-gr{grid-template-columns:repeat(3,minmax(0,1fr))}.x-dl{scroll-snap-type:none}.x-pl{display:grid;grid-template-columns:1fr 1fr;gap:18px 16px}.x-pl .x-or{height:100%}.x-vs{grid-template-columns:repeat(6,minmax(0,1fr))}}
@media (min-width:900px){.x-gr{grid-template-columns:repeat(4,minmax(0,1fr))}.x-tri{border-radius:0 0 0 0}.x-or:hover,.x-jo:hover{transform:translateY(-3px)}.x-ma:hover .x-pt{box-shadow:0 0 0 3px var(--enc),0 7px 0 2px #0f1b2d26}}
'''
