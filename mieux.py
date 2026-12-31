# -*- coding: utf-8 -*-
# =====================================================================
#  AMELIORE MON TICKET  -  qui mettre a la place du pari le plus risque ?
#
#  Dans « Mon ticket », sous les paris : 3 noms a mettre a la place du pari qui
#  a le moins de chances (ou d'un joueur qui ne joue pas), avec la nouvelle
#  chance du ticket. On touche un nom : il prend la place. On retouche : tout
#  revient comme avant.
#    - le meme soir, le meme genre de pari, au moins 8 points de % de plus ;
#    - d'abord dans un match qui n'est pas deja dans le ticket ;
#    - pas un pari presque gagne d'avance : a une cote de 1,05, il ne sert a rien ;
#    - jamais un joueur absent, incertain, ou dont le match a commence.
#  Le serveur donne la liste des meilleurs du soir (la meme pour tout le monde,
#  gardee une minute). Le telephone choisit et calcule : le ticket n'est envoye
#  nulle part. Plus de chances, c'est souvent une cote plus petite : on le dit.
#  Ce fichier est utilise par serveur.py, page.py et foot_page.py.
# =====================================================================
import re, threading, time
from datetime import date

R = None               # reponses.py : les matchs, les % et les cotes deja calcules par le site
_C = {}                # (ligue, jour, pari) -> (heure, liste)
_lk = threading.Lock()
TTL = 60
PAR_MATCH, TETE, MATCHS = 3, 16, 14      # joueurs par match ; les meilleurs de tous ; matchs de foot calcules, au plus
PLAFOND, COTE = 86, 1.12                 # au-dela de ce %, ou sous cette cote, le pari ne rapporte presque rien
HOCKEY = ("nhl", "khl", "liiga", "magnus")
PARI = re.compile(r"^(?:[abdpv2n]|dc|[bap2]\d{1,2}|t[01udn]|[gh]\d{1,2}\.5)$")
TEN = None             # tennis_pronos.py

def init(r, ten=None):
    global R, TEN; R = r; TEN = ten

def genres(s, k):
    """Le meme pari d'abord, puis un pari plus facile s'il n'y a pas assez de monde. NBA : le meme palier, puis celui que le site choisit pour chaque joueur."""
    if k == "n": return ["v", "dc"]                      # a la place d'un match nul : une equipe
    if k == "dc": return ["dc"]
    if k == "v": return ["v", "dc"] if s == "foot" else ["v"]
    if s == "nba": return [k, k[:1]]
    if s == "foot": return [k] + {"b": ["d"], "a": ["d"], "2": ["b"]}.get(k, [])
    return [k] + (["p"] if k != "p" else [])

def _matchs(s, lg, d):
    """Les matchs du meme soir, pas encore commences. Au foot, le meme championnat d'abord."""
    if s != "foot": return [M for M in R.matchs(s) if M["d"] == d and R.ouverts(M)]
    F = R._foot(); V = []; now = time.time()
    if F is None: return []
    for i, x in enumerate(F.LG_IDS):
        for m in list(F.E[x].m.values()):
            if m.get("date") == d and m.get("st") == "pre" and R.H["sec"](m.get("utc")) > now + 60: V.append((x != lg, i, m.get("utc") or "", str(m["eid"]), x, m))
    V.sort(key=lambda z: z[:4]); return [R._norm_foot(z[4], z[5]) for z in V[:MATCHS]]

def _du_match(M, k):
    """Les paris les plus probables d'un match."""
    s = M["s"]; V = []
    if k in ("v", "dc"):
        V = [x for x in (R.pari_eq(M, T["c"], k) for T in (M["A"], M["B"])) if x and x["c"] >= COTE]; return [max(V, key=lambda x: x["pe"])] if V else []
    for q in ("jh", "ja") if s == "foot" else ("je", "jd"):
        for p in M["a"].get(q) or []:
            if not p.get("id") or R.etat(M, p)[0] != "ok": continue
            g = k if len(k) > 1 or s != "nba" else R.genre(s, {"b": "r", "2": "3"}.get(k, k), None, p); v = R.chance(M, p, g) if g else None
            if v and v <= PLAFOND: V.append((v, p, g))
    V.sort(key=lambda z: -z[0]); return [x for x in (R.pari(M, str(p["id"]), g, v) for v, p, g in V[:PAR_MATCH]) if x and x["c"] >= COTE]

GARDE = ("lg", "d", "mid", "pid", "k", "w", "n", "eq", "A", "B", "m", "h", "u", "p", "c", "ub", "ph", "lo", "co")
def liste(lg, d, k):
    """Les meilleurs du soir pour ce pari. z : 0 le meme pari, 1 un autre genre."""
    s = lg if lg in HOCKEY or lg == "nba" else "foot"; MM = _matchs(s, lg, d); L = []; vus = set()
    for z, g in enumerate(genres(s, k)):
        V = sorted((x for M in MM for x in _du_match(M, g)), key=lambda x: -x["pe"]); match = set()
        for i, x in enumerate(V):
            q = (x["mid"], x["pid"], x["k"]); un = x["mid"] not in match; match.add(x["mid"])
            if q in vus or (i >= TETE and not un): continue          # le meilleur de chaque match reste toujours : le ticket en occupe peut-etre deja plusieurs
            vus.add(q); L.append(dict({c: x[c] for c in GARDE}, z=min(z, 1)))
    return L

def _tennis(d, k):
    """Le tennis : un pari par match, celui du joueur qui a le plus de chances."""
    L = []; n = {}
    for z, a, pid, g, p, c, ub in TEN.meilleurs(d, k) if TEN is not None else []:
        if p > PLAFOND or c < COTE or n.get(z, 0) >= TETE: continue
        x = R.H["pari"](["tennis", a["night"], a["id"], pid, g, max(1, min(99, R.tickets.ent(p))), c, ub])
        if x: n[z] = n.get(z, 0) + 1; L.append(dict({q: x.get(q) for q in GARDE}, z=z))
    return L

def payload(lg, d, k):
    lg, d, k = str(lg or "").lower(), str(d or ""), str(k or "")
    if R is None or not re.match(r"^[a-z0-9]{2,8}$", lg) or not re.match(r"^20\d\d-\d\d-\d\d$", d) or not PARI.match(k): return {"ok": False}
    s = lg if lg in HOCKEY or lg in ("nba", "tennis") else "foot"
    try: j = (date.fromisoformat(d) - date.today()).days
    except ValueError: return {"ok": False}
    if not -2 <= j <= 15 or (s == "foot" and (R._foot() is None or lg not in R._foot().E)): return {"ok": False}
    if s != "foot" and not R._pret(s): return {"ok": False, "att": 1}
    c = (lg, d, k)
    with _lk:
        z = _C.get(c)
        if z and time.time() - z[0] < TTL: return {"ok": True, "L": z[1]}
        L = _tennis(d, k) if s == "tennis" else liste(lg, d, k); _C[c] = (time.time(), L)
        if len(_C) > 120:
            for x in sorted(_C, key=lambda x: _C[x][0])[:60]: _C.pop(x, None)
    return {"ok": True, "L": L}

JS = r'''
/* ===== ameliore mon ticket ===== */
/* MXR : les meilleurs du soir (serveur), par ligue, jour et pari. MX : le changement en cours : o l'ancien pari, id le nouveau, k les paris du ticket */
var MXR={},MX={},MXT=0;
function mxDe(n){return (/^[aàâäeéèêëiîïoôöuùûü]/i.test(n)?'d’':'de ')+n;}
function mxNom(x){return x.k==='n'?'':jrNom(x);}
function mxPlace(x){return x.k==='n'?'À la place du match nul':'À la place '+mxDe(mxNom(x));}
/* le pari a remplacer : un joueur qui ne joue pas, sinon celui qui a le moins de chances */
function mxI(L,W){var i=-1;L.forEach(function(x,j){if(i<0&&pnAbs(x))i=j;});if(i>=0||L.length<2)return i;i=0;L.forEach(function(x,j){if(W[j].p<W[i].p)i=j;});return i;}
/* la liste du serveur, gardee 3 minutes. Rien n'est envoye du ticket : seulement la ligue, le jour et le genre de pari */
function mxLit(x){var c=x.lg+'|'+x.d+'|'+x.k,Z=MXR[c],now=Date.now();if(Z&&(Z.a||now-Z.t<(Z.L?180000:20000)))return Z.L;Z=MXR[c]=Z||{};Z.a=1;
var fin=function(d){Z.a=0;Z.t=Date.now();if(d&&d.ok&&d.L){Z.L=d.L.map(jrId);if(document.querySelector('#feu .pn-s'))mxRend('.px');}};
jget('/mieux.json?lg='+encodeURIComponent(x.lg)+'&d='+encodeURIComponent(x.d)+'&k='+encodeURIComponent(x.k),30000).then(fin,function(){fin();});return Z.L;}
/* les 3 remplacants du pari i : [{x, p la chance du ticket avec lui}]. Le meme pari dans un autre match d'abord ; jamais deux fois le meme joueur, ni une equipe dans un match deja pris */
function mxV(L,i){var x=L[i],Z=mxLit(x),ab=!!pnAbs(x),J={},M={},R=L.filter(function(y,j){return j!==i;});if(!Z)return null;
L.forEach(function(y){J[y.lg+'|'+y.pid]=1;});R.forEach(function(y){M[y.lg+'|'+y.mid]=1;});
return Z.filter(function(y){return !J[y.lg+'|'+y.pid]&&!jrParti(y)&&!pnAbs(y)&&(ab||y.p>=x.p+8)&&!(M[y.lg+'|'+y.mid]&&/^eq:/.test(y.pid));}).map(function(y,n){return {x:PNX[y.id]||y,n:n,g:(y.z?2:0)+(M[y.lg+'|'+y.mid]?1:0)};})
.sort(function(a,b){return a.g-b.g||b.x.p-a.x.p||a.n-b.n;}).slice(0,3).map(function(z){z.p=pnTot(R.concat([z.x])).p;return z;}).sort(function(a,b){return b.p-a.p;});}
/* ou en est-on : i la place du pari, o l'ancien pari, on le remplacant choisi, V les 3 noms. null : rien a proposer */
function mxEtat(L,W){var i=-1,o,B,V;if(MX.o&&MX.k!==pxK(L))MX={};if(MX.o)L.forEach(function(x,j){if(x.id===MX.id)i=j;});if(i<0){MX={};i=mxI(L,W);}if(i<0)return null;
o=MX.o||L[i];B=L.slice();B[i]=o;V=mxV(B,i);return V&&V.length?{i:i,o:o,on:MX.id||'',V:V}:null;}
/* l'etiquette sous le pari */
function mxTag(m,i){return !m||m.i!==i?'':(m.on?'<em class="mx-t ok">'+esc(mxPlace(m.o))+'</em>':(pnAbs(m.o)?'':'<em class="mx-t">Le plus risqué</em>'));}
/* encore un pari a ameliorer apres celui-la ? */
function mxEncore(m,L,W){if(!m.on)return 0;var i=mxI(L,W),V=i<0||i===m.i?null:mxV(L,i);return V&&V.length;}
function mxHtml(m,L,W){if(!m)return '';var eq=/^eq:/.test(m.o.pid);
return '<section class="mx"><div class="mx-h"><b>'+(m.on?'Touche encore pour annuler':esc(mxPlace(m.o))+' ?')+'</b><small>ton ticket</small></div><ul class="mx-l">'+m.V.map(function(z){var x=z.x,on=x.id===m.on,q=prTx(x.w),n=x.n;
return '<li><button class="mx-b'+(on?' on':'')+'" data-mx="'+esc(x.id)+'" aria-pressed="'+on+'" aria-label="'+esc(n+', '+q+', '+x.p+' % de chances. '+(on?'Touche encore pour annuler':mxPlace(m.o))+'. Ton ticket : '+pnPc(z.p)+' %')+'">'+pnTete(x)+'<span class="mtx"><b>'+esc(n)+'</b><small>'+(x.k!==m.o.k||x.lg==='nba'&&!eq?esc(q)+' : ':'')+x.p+' %, cote '+prC(x.c)+'</small></span><span class="mx-p">'+pnPh(z.p)+'<i>%</i></span></button></li>';}).join('')+'</ul>'+
'<p class="mg">'+(pnAbs(m.o)&&!m.on?'Touche un nom : il prend sa place dans ton ticket.':'Plus de chances, mais souvent une cote plus petite : c’est toi qui choisis.')+'</p>'+(mxEncore(m,L,W)?'<button class="mbt mx-e" data-mxe="1">Améliorer encore</button>':'')+'</section>';}
/* redessine la fenetre sans que ce qu'on regarde bouge */
function mxRend(q){var d=document.querySelector('#feu .mfeu'),e=d&&d.querySelector(q),a=e?e.getBoundingClientRect().top:0,h=d?d.getBoundingClientRect().top+60:0;pnFeu();e=d&&d.querySelector(q);if(e&&(q!=='.px'||a<h))d.scrollTop+=e.getBoundingClientRect().top-a;}
function mxTouche(id){var L=PN.L,m=mxEtat(L,pnMoi().W),y=PNX[id];if(!m||!y)return;if(m.on===id){L[m.i]=m.o;MX={};}else{L[m.i]=y;MX={o:m.o,id:id,k:pxK(L)};}
pnMet();var d=document.querySelector('#feu .mfeu'),e=d&&d.querySelector('.mx'),a=e?e.getBoundingClientRect().top:0;pnSync();e=d&&d.querySelector('.mx');if(e)d.scrollTop+=e.getBoundingClientRect().top-a;}
/* le ticket vient de changer : on demande la liste avant que la fenetre s'ouvre */
function mxVeille(){clearTimeout(MXT);if(!PN.L.length)return;MXT=setTimeout(function(){var L=PN.L,i=L.length?mxI(L,L):-1;if(i>=0&&!document.hidden)mxLit(L[i]);},900);}
document.addEventListener('click',function(e){var t=e.target,b;if(!t||!t.closest)return;if((b=t.closest('[data-mx]')))mxTouche(b.getAttribute('data-mx'));else if(t.closest('[data-mxe]')){MX={};mxRend('.mx');}else return;e.stopPropagation();e.preventDefault();},true);
'''

CSS = r'''
/* ---------- ameliore mon ticket ---------- */
.mx{margin:18px 0 14px}.mx-h{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin:0 2px 9px}.mx-h b{font-size:19px;line-height:1.25}.mx-h small{flex:none;font-size:16px;color:var(--muted)}
.mx-l{display:grid;gap:8px;margin:0;padding:0;list-style:none}.mx-b{display:flex;align-items:center;gap:11px;width:100%;min-height:72px;padding:7px 14px 7px 9px;border:2px solid transparent;border-radius:16px;background:var(--panel2);color:var(--fg);text-align:left;transition:background .15s,transform .12s}.mx-b:active{transform:scale(.98)}
.mx-b .mtx b{font-size:18px}.mx-p{flex:none;font:900 32px/1 var(--ft);white-space:nowrap}.mx-p i{margin-left:2px;font-size:20px;font-style:normal}.mx-b.on{border-color:var(--enc);background:var(--jau);color:var(--enc)}.mx-b.on small{color:var(--enc)}
.mx-t{display:inline-block;margin-top:6px;padding:3px 10px 4px;border-radius:9px;background:#fde1e2;color:#96101a;font-size:16px;font-style:normal;font-weight:700;line-height:1.25}.mx-t.ok{background:#e3f3ea;color:#0a5c34}.mfeu .mx .mg{margin:9px 2px 0}.mx-e{margin-top:12px;background:var(--panel2)}
@media (prefers-reduced-motion:reduce){.mx-b{transition:none}}
'''
