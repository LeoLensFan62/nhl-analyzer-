# -*- coding: utf-8 -*-
# =====================================================================
#  LES GARDIENS, COTE A COTE  -  NHL, KHL et foot
#
#  Un seul tableau, partout le meme : matchs, victoires, % d'arrets, buts
#  encaisses, blanchissages, forme du moment. Le meilleur chiffre est en gras,
#  et une phrase dit qui est le plus solide.
#    - la page d'une equipe : ses gardiens ;
#    - la page d'un match : le gardien de chaque equipe, face a face ;
#    - la fiche d'un gardien : lui et l'autre gardien de son equipe.
#  NHL : tout vient du journal de ses matchs (toute la saison, meme s'il a
#  change d'equipe). KHL : les chiffres de la ligue. Foot : les matchs que le
#  site connait deja (rien n'est demande en plus).
#  Rien n'est lu tant que personne n'ouvre le tableau.
#  Ce fichier est utilise par serveur.py, foot_serveur.py, page.py et foot_page.py.
# =====================================================================
import re, threading, time
from concurrent.futures import ThreadPoolExecutor

H = {}                 # outils donnes par serveur.py : club, journal, effectif, khl, equipes
_C = {}                # (ligue, equipe) -> (heure, liste)
_lk = {}; _lkg = threading.Lock()
TTL, TTL_KO = 1200, 60
CODE = re.compile(r"^[A-Z0-9]{2,6}$")

def init(**k): H.update(k)

def _n(v):
    try: return float(v or 0)
    except (TypeError, ValueError): return 0.0
def ar(v, d=1):
    """Arrondi comme a l'ecole : 56,25 -> 56,3."""
    p = 10 ** d; return int(v * p + 0.5 + 1e-9) / p
def _sec(t):
    """« 62:44 » -> 3764 secondes."""
    try: m, s = str(t).split(":")[:2]; return int(m) * 60 + int(s)
    except (TypeError, ValueError): return 0
def choix(L):
    """Les 2 gardiens qui jouent le plus ; un 3e seulement s'il compte vraiment."""
    L = sorted(L, key=lambda g: (-g["mj"], g["n"])); return L[:2] + [g for g in L[2:3] if g["mj"] >= 5]

# ---------------- NHL ----------------
def _arrets(x):
    """Les arrets d'un match, comme la ligue les compte (un but peut ne pas etre compte comme un tir rate par le gardien : on suit son % officiel)."""
    s, p = _n(x.get("shotsAgainst")), x.get("savePctg"); return int(s * _n(p) + 0.5) if p is not None else s - _n(x.get("goalsAgainst"))
def bilan_nhl(J):
    """Tous les chiffres d'un gardien d'apres le journal de ses matchs. None s'il n'a pas encore joue."""
    J = sorted((x for x in J or [] if isinstance(x, dict) and _sec(x.get("toi")) > 0), key=lambda x: str(x.get("gameDate")), reverse=True)
    if not J: return None
    dec = [str(x.get("decision") or "") for x in J]; tirs = lambda L: sum(_n(x.get("shotsAgainst")) for x in L); arr = lambda L: sum(_arrets(x) for x in L)
    n = len(J); t = sum(_sec(x.get("toi")) for x in J); b = sum(_n(x.get("goalsAgainst")) for x in J); s, a = tirs(J), arr(J); s5, a5 = tirs(J[:5]), arr(J[:5]); v = dec.count("W")
    return {"mj": n, "v": v, "d": dec.count("L"), "dp": dec.count("O"), "pv": ar(100.0 * v / n), "pa": ar(100 * a / s) if s else None, "ga": ar(3600 * b / t, 2),
            "bl": int(sum(_n(x.get("shutouts")) for x in J)), "am": ar(a / n), "p5": ar(100 * a5 / s5) if s5 else None, "eq": str(J[0].get("teamAbbrev") or ""), "dm": str(J[0].get("gameDate") or "")[:10]}
def _secours(g):
    """Le journal ne repond pas : les totaux de la saison avec cette equipe (sans la forme)."""
    n, t = int(_n(g.get("gp"))), _n(g.get("toi")); s, a = _n(g.get("sa")), _n(g.get("sv"))
    if n <= 0 or not t or g.get("w") is None: return None
    return {"mj": n, "v": int(_n(g.get("w"))), "d": int(_n(g.get("l"))), "dp": int(_n(g.get("ot"))), "pv": ar(100 * _n(g.get("w")) / n), "pa": ar(100 * a / s) if s else None, "ga": ar(3600 * _n(g.get("ga")) / t, 2),
            "bl": int(_n(g.get("so"))), "am": ar(a / n), "p5": None}
def _nhl(eq):
    V = {str(g["id"]): g for g in (H["club"](eq) or {}).get("gk") or [] if isinstance(g, dict) and g.get("id")}
    R = {str(p["id"]): p for p in H["effectif"](eq) or [] if p.get("p") == "G" and p.get("id")}      # un gardien qui vient d'arriver n'a pas encore joue ici
    ids = list(V)[:4] + [i for i in R if i not in V][:2]
    if not ids: return None
    with ThreadPoolExecutor(max_workers=4) as ex: J = list(ex.map(H["journal"], ids))
    L = []; ko = False
    for i, j in zip(ids, J):
        f = bilan_nhl(j)
        if f is None and i in V: f = _secours(V[i]); ko = True
        if not f: continue
        parti = f.pop("eq", eq) != eq and i not in R      # il joue ailleurs maintenant
        if not parti: L.append(dict({"id": i, "n": (V.get(i) or {}).get("nom") or (R.get(i) or {}).get("n") or "?"}, **f))
    return choix(L), ko

# ---------------- KHL ----------------
def _khl(eq):
    kc = H["khl"]()
    if not kc: return None
    L = []
    for p in kc["players"].values():
        if p.get("t") != eq or p.get("pos") != "G": continue
        s = {x["id"]: x["v"] for x in p.get("stats") or []}; n = int(_n(s.get("gp"))); a, b, t = _n(s.get("sv")), _n(s.get("ga")), _n(s.get("toi"))
        if n <= 0 or a + b <= 0: continue
        v = int(_n(s.get("w")))      # sans les matchs finis aux tirs au but : la KHL les compte a part
        L.append({"id": p["id"], "n": p["n"], "ph": p.get("ph") or "", "mj": n, "v": v, "d": int(_n(s.get("l"))), "tb": int(_n(s.get("sop"))), "pv": ar(100.0 * v / n), "pa": ar(100 * a / (a + b)),
                  "ga": ar(60 * b / t, 2) if t else None, "bl": int(_n(s.get("so"))), "am": ar(a / n)})
    return choix(L), False

# ---------------- Ligue Magnus : additionnes feuille apres feuille (magnus.py) ----------------
def _magnus(eq):
    m = H.get("magnus")
    if m is None or not m._lc.get("d"): return None
    L = m.gardiens_de(eq); R = choix(L); t = str(((m._effectifs().get(eq) or {}).get("g") or {}).get("id") or "")          # celui qui garde le but en ce moment est toujours la, meme arrive en cours de saison
    if t and all(str(g["id"]) != t for g in R): R = R[:2] + [g for g in L if str(g["id"]) == t]
    return R, False

# ---------------- la reponse ----------------
def equipe(lg, eq):
    """Les gardiens d'une equipe ([] : aucun n'a joue). None : on ne sait pas."""
    k = (lg, eq); c = _C.get(k)
    if c and time.time() < c[0]: return c[1]
    with _lkg: lk = _lk.setdefault(k, threading.Lock())
    with lk:
        c = _C.get(k)
        if c and time.time() < c[0]: return c[1]
        try: r = {"nhl": _nhl, "khl": _khl, "magnus": _magnus}[lg](eq)
        except Exception as e: print("gardiens KO", lg, eq, type(e).__name__, str(e)[:80]); r = None
        L = r[0] if r else (c[1] if c else None)
        _C[k] = (time.time() + (TTL if r and not r[1] else TTL_KO), L); return L
def payload(lg, codes):
    """codes : « MTL,TOR » (2 equipes au plus, et seulement des equipes de la ligue)."""
    if lg not in ("nhl", "khl", "magnus"): return {"ok": False}
    E = [c for c in dict.fromkeys(str(codes or "")[:20].upper().split(",")) if CODE.match(c) and c in (H["equipes"](lg) or {})][:2]
    D = {c: equipe(lg, c) for c in E}; return {"ok": bool(D) and all(L is not None for L in D.values()), "E": D}

JS = r'''
/* ===== les gardiens, cote a cote ===== */
var GA={},GAZ={},GAV={},GATTL=1200000;
/* [le chiffre, son nom, 1 : le plus haut est le meilleur (-1 : le plus bas, 0 : ni l'un ni l'autre), comment l'ecrire, en clair] */
var GAL=[['mj','Matchs joués',0,''],['v','Victoires',1,''],['nu','Nuls',0,''],['d','Défaites',0,''],['dp','Défaites en prolongation',0,''],['tb','Matchs aux tirs au but',0,''],['pv','% de victoires',1,'%'],['pa','% d’arrêts',1,'%','les tirs qu’il arrête'],['ga','Buts encaissés par match',-1,'2'],['bl','Blanchissages',1,'','matchs sans prendre un but'],['cs','Matchs sans prendre de but',1,''],['am','Arrêts par match',1,'1'],['p5','% d’arrêts, 5 derniers matchs',1,'%','sa forme du moment'],['g5','Buts encaissés, 5 derniers matchs',-1,'1','par match : sa forme du moment']];
function gaOn(){return XF?!!LG:LG==='nhl'||LG==='khl'||LG==='magnus';}
function gaLit(E){var lg=LG,M=E.filter(function(c){var o=GA[lg+'|'+c];return c&&(!o||!o.w&&Date.now()-o.t>GATTL);});if(!M.length)return;
M.forEach(function(c){var o=GA[lg+'|'+c]||(GA[lg+'|'+c]={});o.w=1;o.t=Date.now();});
var fin=function(d){M.forEach(function(c){var o=GA[lg+'|'+c],L=d&&d.E&&d.E[c];o.w=0;o.ko=!L;if(L)o.L=L;else o.t=Date.now()-GATTL+15000;});gaPeint();};
jget('gardiens.json?lg='+lg+'&eq='+encodeURIComponent(M.join(',')),30000).then(fin,function(){fin();});}
/* E : les equipes. o.m : un match (le duel). o.moi : la fiche de ce gardien */
function gaBloc(E,o){o=o||{};var k=LG+'|'+E.join(',')+'|'+(o.m?'m':'e')+'|'+(o.moi||'');GAZ[k]={lg:LG,E:E,o:o};gaLit(E);return '<div class="ga-b" data-gaz="'+esc(k)+'">'+gaIn(k)+'</div>';}
function gaPeint(){Array.prototype.forEach.call(document.querySelectorAll('[data-gaz]'),function(d){var k=d.getAttribute('data-gaz'),z=GAZ[k];if(z)withLg(z.lg,function(){d.innerHTML=typo(gaIn(k));});});}
/* « Fowler » (en KHL, le nom de famille est ecrit en premier) */
function gaNom(g){var n=String(g.n||''),i=n.indexOf(' ');return i<0?n:(LG==='khl'?n.slice(0,i):n.slice(i+1));}
function gaF(v,f){return v==null?'–':(f==='%'?fjN((+v).toFixed(1))+'&nbsp;%':(f?fjN((+v).toFixed(+f)):String(v)));}
/* le meilleur des deux, ou -1 (egalite, ou un chiffre qui ne dit pas qui est le meilleur) */
function gaTop(G,z){var b=-1,x=null,eg=0,n=0;if(!z[2])return -1;G.forEach(function(g,i){var v=g[z[0]];if(v==null)return;n++;if(x==null||(v-x)*z[2]>0){x=v;b=i;eg=0;}else if(v===x)eg=1;});return eg||n<2?-1:b;}
/* un nom long est ecrit un peu plus petit, pour ne pas etre coupe */
function gaLg(n){var m=Math.max.apply(null,n.split(/[\s-]/).map(function(x){return x.length+(x.match(/[mw]/gi)||[]).length/2;}));return m>10?' class="l2"':(m>8?' class="l1"':'');}
function gaTab(G,sous){return '<table class="ga-t n'+G.length+'"><thead><tr><td></td>'+G.map(function(g){return '<th scope="col"><button data-gap="'+esc(g.id)+'">'+xAv(g.ph?[g.ph]:vPhs(g.id),g.lo||vLo(g.c),g.co||vCo(g.c),'v')+'<b'+gaLg(gaNom(g))+'>'+esc(gaNom(g))+'</b>'+(sous?'<small>'+sous(g)+'</small>':'')+'</button></th>';}).join('')+'</tr></thead><tbody>'+
GAL.filter(function(z){return G.some(function(g){return g[z[0]]!=null;});}).map(function(z){var m=gaTop(G,z);return '<tr><th scope="row">'+z[1]+(z[4]?'<small>'+z[4]+'</small>':'')+'</th>'+G.map(function(g,i){var v=gaF(g[z[0]],z[3]);return '<td>'+(i===m?'<b>'+v+'</b>':v)+'</td>';}).join('')+'</tr>';}).join('')+'</tbody></table>';}
/* qui est le plus solide, en une ou deux phrases */
function gaMot(G){if(G.length<2)return '';var a=XF?'ga':'pa',f=XF?'g5':'p5',s=XF?-1:1,V=G.filter(function(g){return g.mj>=5&&g[a]!=null;}),t=function(k,n){return V.slice().sort(function(x,y){return (y[k]-x[k])*s;});};
if(V.length<2){var p=G.filter(function(g){return g.mj<5;})[0];return p?'<b>Trop tôt pour comparer</b><p>'+esc(gaNom(p))+' n’a joué que '+p.mj+' match'+(p.mj>1?'s':'')+'.</p>':'';}
var A=t(a),h=A[0],b=A[1],e=(h[a]-b[a])*s,F=V.every(function(g){return g[f]!=null;})?t(f):null,q=F?(F[0][f]-F[1][f])*s:0,m=XF?.25:1,
N=e<(XF?.15:.4)?0:(e<(XF?.35:1)?1:2),
r=!N?'<b>Ils se valent</b><p>'+(XF?'Presque autant de buts encaissés cette saison.':'Presque le même % d’arrêts cette saison.'):'<b>'+(N<2?'Petit avantage à '+esc(gaNom(h)):esc(gaNom(h))+(XF?' encaisse moins':' est le plus solide'))+'</b><p>'+(XF?gaF(h.ga,'2')+' but'+(h.ga>=2?'s':'')+' par match, contre '+gaF(b.ga,'2')+' pour '+esc(gaNom(b))+'. La défense compte aussi.':'Il arrête '+gaF(h.pa,'%')+' des tirs, contre '+gaF(b.pa,'%')+' pour '+esc(gaNom(b))+'.');
if(q>=m)r+=!N?' En ce moment, '+esc(gaNom(F[0]))+' est le plus en forme.':(F[0]===h?' Et c’est aussi le plus en forme en ce moment.':' Mais en ce moment, '+esc(gaNom(F[0]))+' est le plus en forme.');return r+'</p>';}
function gaVd(G){var m=gaMot(G);return m?'<div class="ga-v">'+m+'</div>':'';}
/* le gardien attendu d'une equipe : celui que le site annonce, sinon le dernier qui a joue */
function gaSoir(L,q){var n=q&&q.nom;return (n&&L.filter(function(g){return g.n===n;})[0])||(L.some(function(g){return g.dm;})?L.slice().sort(function(x,y){return x.dm<y.dm?1:x.dm>y.dm?-1:y.mj-x.mj;})[0]:L[0]);}
function gaIn(k){var z=GAZ[k],E=z.E,o=z.o,D=E.map(function(c){return GA[LG+'|'+c]||{};});
if(!D.every(function(d){return d.L;}))return D.some(function(d){return d.ko;})&&!D.some(function(d){return d.w;})?'<p class="mg">Les chiffres des gardiens ne sont pas disponibles pour le moment. <button class="mbt ga-r" data-gar="'+esc(k)+'">Réessayer</button></p>':'<p class="mg ld">Chargement des gardiens…</p>';
var T=E.map(function(c,i){return D[i].L.map(function(g){var x=vCopie(g);x.c=c;return x;});}),v=GAV[k]||'0',G,h='';
if(!o.m){G=T[0];if(!G.length)return '<p class="mg">Aucun gardien n’a encore joué cette saison.</p>';if(o.moi){G=G.filter(function(g){return g.id===o.moi;}).concat(G.filter(function(g){return g.id!==o.moi;}));}return gaTab(G)+gaVd(G);}
if(!XF&&T.some(function(L){return L.length>1;}))h=vSeg('gav',v,[['0','Le duel']].concat(E.map(function(c,i){return [String(i+1),esc(vCourt(c))];})),' ga-s');else v='0';
if(v!=='0'){G=T[v-1];return h+(G.length?gaTab(G)+gaVd(G):'<p class="mg">Aucun gardien n’a encore joué cette saison.</p>');}
G=T.map(function(L,i){return L.length?gaSoir(L,(o.q||[])[i]):null;}).filter(Boolean);
return h+(G.length?gaTab(G,function(g){return esc(vCourt(g.c));})+gaVd(G):'<p class="mg">Aucun gardien n’a encore joué cette saison.</p>')+(XF||o.fini?'':'<p class="mg ga-n">'+((o.q||[]).some(function(q){return q&&!(q.p>=99);})?'Gardiens probables : ils sont confirmés peu avant le match. ':'')+(LG==='nhl'?'Les % des joueurs en tiennent déjà compte.':'')+'</p>');}
/* la page d'un match, la page d'une equipe, la fiche d'un gardien */
function gaMatch(a,e){if(!gaOn()||!XF&&!(a.ge||a.gd))return '';var E=XF?[a.h,a.a]:[a.ext,a.dom],q=XF?[]:[a.ge,a.gd],n=q.map(function(g){return g&&g.nom?gaNom({n:g.nom}):'';});
return vPli('ga'+E.join(''),'Les gardiens',n[0]&&n[1]?esc(n[0])+' contre '+esc(n[1]):'Qui est le plus solide ?',function(){return gaBloc(E,{m:1,q:q,fini:e==='F'});});}
function gaEq(c){return gaOn()&&c?'<h2>Les gardiens</h2><div class="card ga-c">'+gaBloc([c])+'</div>':'';}
function gaFi(c,id){return gaOn()&&c?'<h2>Les gardiens de l’équipe</h2><div class="card ga-c">'+gaBloc([c],{moi:String(id)})+'</div>':'';}
document.addEventListener('click',function(e){var t=e.target,b,d,k;if(!t||!t.closest)return;
if((b=t.closest('[data-gav]'))){d=b.closest('[data-gaz]');k=d&&d.getAttribute('data-gaz');if(k){GAV[k]=b.getAttribute('data-gav');gaPeint();}}
else if((b=t.closest('[data-gap]'))){k=b.getAttribute('data-gap');if(NV.v==='joueurs'&&String((NV.x||{}).p)===k)return;navTo('joueurs',{p:k});}
else if((b=t.closest('[data-gar]'))){k=b.getAttribute('data-gar');if(GAZ[k]){GAZ[k].E.forEach(function(c){var o=GA[LG+'|'+c];if(o&&o.ko)o.t=0;});gaLit(GAZ[k].E);gaPeint();}}
else return;e.stopPropagation();e.preventDefault();},true);
'''

CSS = r'''
/* ---------- les gardiens, cote a cote ---------- */
.ga-c{padding:16px 16px 18px}.ga-t{width:100%;border-collapse:collapse;table-layout:fixed}.ga-t thead td{width:46%}.ga-t.n1 thead td{width:62%}
.ga-t th,.ga-t td{padding:0}.ga-t thead th{padding:0 2px 12px;vertical-align:top}.ga-t thead button{display:flex;flex-direction:column;align-items:center;width:100%;min-height:44px;padding:0;border:0;background:none;color:var(--fg);font:inherit;text-align:center;cursor:pointer}
.ga-t thead b{display:block;max-width:100%;margin-top:7px;font:900 21px/1.05 var(--ft);overflow-wrap:anywhere}.ga-t thead b.l1{font-size:20px}.ga-t thead b.l2{font-size:18px}.ga-t thead small{display:block;margin-top:3px;font-size:16px;font-weight:500;line-height:1.15;color:var(--muted)}
.ga-t tbody th{padding:11px 8px 11px 0;font-size:17px;font-weight:500;line-height:1.22;text-align:left}.ga-t tbody small{display:block;margin-top:1px;font-size:16px;font-weight:400;line-height:1.2;color:var(--muted)}
.ga-t tbody tr{border-top:1px solid var(--line)}.ga-t tbody td{padding:9px 2px;font-size:19px;font-weight:500;text-align:center;font-variant-numeric:tabular-nums;white-space:nowrap}.ga-t tbody td b{display:inline-block;padding:4px 9px;border-radius:10px;background:#e3f3ea;color:#0a5c34;font-weight:800}
.ga-v{margin-top:14px;padding:13px 16px 14px;border-radius:16px;background:var(--panel2)}.ga-v b{display:block;font:900 24px/1.02 var(--ft);text-transform:uppercase}.ga-v p{margin:6px 0 0;font-size:17px;line-height:1.38}
.ga-n{margin:12px 0 0}.mbt.ga-r{margin:12px 0 0}.mseg.ga-s{margin:2px 0 16px}
/* 3 gardiens : le nom de la ligne passe au-dessus des 3 chiffres */
.ga-t.n3,.ga-t.n3 thead,.ga-t.n3 tbody{display:block}.ga-t.n3 tr{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));align-items:center}.ga-t.n3 thead tr{align-items:start}.ga-t.n3 thead td{display:none}.ga-t.n3 tbody th{grid-column:1/-1;padding:10px 0 0;text-align:center}.ga-t.n3 tbody th small{display:inline;margin-left:6px}.ga-t.n3 tbody td{padding:5px 2px 10px}
@media (max-width:379px){.ga-t:not(.n1) thead b.l1{font-size:18px}.ga-t:not(.n1) thead b.l2{font-size:16px;letter-spacing:-.3px}.ga-t.n2 thead td{width:41%}.ga-t tbody th,.ga-t tbody small{font-size:16px}.ga-t tbody td{font-size:18px}.ga-t tbody td b{padding:4px 7px}}
'''
