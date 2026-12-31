# -*- coding: utf-8 -*-
"""Les pepites qui passent : recapitulatif jour par jour et % de reussite (page /pepites, hockey et foot).
Une pepite = un joueur a petit % qui avait une vraie occasion ce jour-la (but, passe, ou point / decisif).
Rien n'est choisi apres coup : le site garde ses pepites AVANT le match (pj / ft_pj), puis note le resultat.
« rejeu » = matchs recalcules ensuite avec seulement ce qui etait connu avant : toujours compte a part."""
import hashlib, json, threading, time

JOURS = 30; MAX_J = 700
_lk = threading.Lock(); _c = {}
BITS = (("b", 1), ("a", 2), ("p", 4))

def _vide(): return {k: [0, 0, 0.0] for k in ("b", "a", "p")}
def bilan(lignes, ligues, rejeu=None, debut="", auj="", nom_eq=None, sport="h"):
    """lignes : (ligue, jour, pid, nom, equipe, adversaire, domicile, %but, %passe, %point, buts, passes, a joue, pepite, vrai), la plus recente d'abord.
    -> par ligue ("*" = toutes) : v = pepites annoncees avant le match, r = matchs rejoues, [suivies, passees, somme des % annonces] par type."""
    T = {}; D = {}; A = []; nb = 0; ne = nom_eq or (lambda lg, e: e)
    for lg, jour, pid, nom, eq, opp, dom, pb, pa, pp, g, a, jou, pep, vrai, *ex in lignes:
        ex = ex[0] if ex else {}; ok_ = ex.get("ok") or {}      # NBA : la ligne apporte ses propres mots
        g, a, pep = int(g or 0), int(a or 0), int(pep or 0); P = []
        for (k, bit), v, ok in zip(BITS, (pb, pa, pp), (g > 0, a > 0, g + a > 0)):
            if not pep & bit: continue
            if ex: ok = bool(ok_.get(k))
            P.append([k, int(round(float(v or 0))), 1 if ok else 0])
            if jou == 1:
                for c in (lg, "*"):
                    z = T.setdefault(c, {"v": _vide(), "r": _vide()})["v" if vrai else "r"][k]
                    z[0] += 1; z[1] += 1 if ok else 0; z[2] += float(v or 0)
        if not P: continue
        x = {"lg": lg, "id": str(pid), "n": nom or "?", "eq": ne(lg, eq), "op": ne(lg, opp), "do": 1 if dom else 0, "p": P, "c": eq}
        if ex: x["w"] = ex.get("w") or {}; x["f"] = ex.get("f") or ""
        if jou is None:
            if jour >= auj and len(A) < 200: A.append(dict(x, d=jour, p=[[k, v] for k, v, _o in P]))
        elif jou == 1 and jour >= debut and nb < MAX_J:
            nb += 1; D.setdefault(jour, []).append(dict(x, g=g, a=a, v=1 if vrai else 0))
    for lg, R in (rejeu or {}).items():      # {ligue: {type: [suivies, % annonce, % arrive]}} : mesure deja faite ailleurs
        for c in (lg, "*"):
            for k in ("b", "a", "p"):
                n, att, reel = R.get(k) or (0, 0, 0); z = T.setdefault(c, {"v": _vide(), "r": _vide()})["r"][k]
                z[0] += int(n); z[1] += int(round(n * reel / 100.0)); z[2] += n * att
    for c in T.values():
        for m in c.values():
            for z in m.values(): z[2] = round(z[2], 1)
    A.sort(key=lambda x: (x["d"], x["lg"], x["n"]))
    return {"ok": True, "s": sport, "lgs": [[i, n] for i, n in ligues if i in T or any(x["lg"] == i for x in A)], "t": T,
            "j": [{"d": d, "l": sorted(L, key=lambda x: (-max(p[2] for p in x["p"]), min(p[1] for p in x["p"])))} for d, L in sorted(D.items(), reverse=True)], "a": A}

def court(B):
    """Le resume pour l'accueil et la page Pronos : le % et le dernier jour, par ligue."""
    out = {}
    for lg, T in B["t"].items():
        for J in B["j"]:
            L = [x for x in J["l"] if lg in ("*", x["lg"])]
            if L: break
        else: L = []
        P = [p for x in L for p in x["p"]]
        out[lg] = {"v": _som(T["v"]), "r": _som(T["r"]), "d": J["d"] if L else "", "n": len(P), "ok": sum(p[2] for p in P), "j": [x["n"] for x in L if any(p[2] for p in x["p"])][:6],
                   "w": [[x["id"], x["n"], x["c"], next(p[0] for p in x["p"] if p[2])] + ([x["w"].get(next(p[0] for p in x["p"] if p[2])) or ""] if x.get("w") else []) for x in L if any(p[2] for p in x["p"])][:6]}
    return {"ok": True, "s": B["s"], "l": out}
def _som(m): return [sum(z[0] for z in m.values()), sum(z[1] for z in m.values()), round(sum(z[2] for z in m.values()), 1)]

def servir(sport, calcule, resume=False, duree=300):
    """Garde le resultat 5 minutes : un seul calcul, meme si tout le monde ouvre la page."""
    with _lk:
        c = _c.get(sport)
        if not c or time.time() - c[0] > duree:
            B = calcule(); c = _c[sport] = (time.time(), B, court(B))
    return c[2] if resume else c[1]

# ---------------- la page /pepites ----------------
try:
    from cartes import POLICES as _POL
except ImportError: _POL = ""
_CSS = r'''
:root{color-scheme:light}*{box-sizing:border-box}[hidden]{display:none!important}
body{margin:0;background:linear-gradient(#fff 0 7px,#f7c62f 7px) 0 0/100% 13px no-repeat #e3edf4;padding-top:13px;color:#0f1b2d;font:16px/1.5 "Sofia Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;font-variant-numeric:tabular-nums}
main{max-width:720px;margin:0 auto;padding:14px 16px calc(28px + env(safe-area-inset-bottom))}
a{color:inherit}.haut{display:flex;justify-content:space-between;gap:10px}
.r,.ch button{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:8px 16px;border:1px solid #0f1b2d66;border-radius:12px;background:#fff;color:#0f1b2d;font:inherit;font-size:16px;font-weight:600;text-decoration:none;cursor:pointer}
:focus-visible{outline:2px solid #1a4a99;outline-offset:2px}
h1{font:900 36px/.95 "Sofia Titre","Arial Narrow",sans-serif;text-transform:uppercase;margin:18px 0 6px}h2{font:900 26px/1 "Sofia Titre","Arial Narrow",sans-serif;text-transform:uppercase;margin:26px 0 2px}.m{margin:0 0 12px;color:#3f4e61;font-size:16px}
.ch{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}.ch button[aria-pressed=true]{border-color:#12171c;background:#12171c;color:#fff}
.gr{padding:18px 16px;border:1px solid #0f1b2d24;border-radius:16px;background:#fff}
.deux{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:18px}.gr strong{display:block;margin:2px 0;font-size:40px;line-height:1.1;letter-spacing:-.02em}.gr p{margin:0}.gr small{display:block;color:#3f4e61;font-size:16px;line-height:1.4}.gr .cl{margin-top:16px}.gr .m{margin:8px 0 0}
dl{display:grid;grid-template-columns:1fr auto auto;gap:6px 14px;margin:14px 0 0;padding-top:12px;border-top:1px solid #0f1b2d24;font-size:16px}dt,dd{margin:0}dd{text-align:right}dd.p{font-weight:700}dd.n{color:#3f4e61}
ul{margin:8px 0 0;padding:0;list-style:none}
li a,li>div{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:52px;padding:8px 0;border-bottom:1px solid #0f1b2d24;text-decoration:none}
li b{display:block;font-weight:600}li small{color:#3f4e61;font-size:16px}.et{display:flex;flex-direction:column;align-items:flex-end;gap:4px;text-align:right}
.b{padding:2px 9px;border-radius:9px;background:#edf3f7;color:#3f4e61;font-size:16px;font-weight:600;white-space:nowrap}.b.ok{background:#d3f3e0;color:#0a5c34}
details summary{display:flex;align-items:center;min-height:44px;color:#1a4a99;font-size:16px;cursor:pointer}
'''
def page(foot=False):
    r = ("/foot/", "foot", "/pepites", "Hockey") if foot else ("/", "hockey", "/pepites?foot", "Foot")
    return ('<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#e3edf4">'
            '<title>Les pépites qui passent</title><link rel="icon" href="/icone-192.png?v=3" type="image/png"><style>' + _POL + _CSS + '</style></head><body data-s="' + ("f" if foot else "h") + '"><main>'
            '<div class="haut"><a class="r" href="' + r[0] + '">← Retour au ' + r[1] + '</a><a class="r" href="' + r[2] + '">' + r[3] + '</a></div>'
            '<h1>Les pépites qui passent</h1><p class="m">Une pépite est un joueur à petit %, mais avec une vraie occasion ce jour-là. Le site les choisit avant le match, puis note le résultat.</p>'
            '<div id="z"><p class="m" role="status">Chargement…</p></div><noscript>Cette page a besoin de JavaScript.</noscript></main><script src="/pepites.js?v=' + VPAGE + '"></script></body></html>')

PAGEJS = r'''(function(){'use strict';
var F=document.body.getAttribute('data-s')==='f',z=document.getElementById('z'),B=null,LG='*',NJ=5,NB=String.fromCharCode(160),TY={b:F?'Buteur':'But',a:F?'Passeur':'Passe',p:F?'Décisif':'Point'};
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e;}
function add(p){for(var i=1;i<arguments.length;i++)if(arguments[i])p.appendChild(arguments[i]);return p;}
function mil(n){return String(n).replace(/\B(?=(\d{3})+$)/g,NB);}
function pc(a){return Math.round(100*a[1]/a[0])+NB+'%';}
function som(m){var s=[0,0,0];['b','a','p'].forEach(function(k){for(var i=0;i<3;i++)s[i]+=m[k][i];});return s;}
function plus(a,b){var o={};['b','a','p'].forEach(function(k){o[k]=a[k].map(function(v,i){return v+b[k][i];});});return o;}
function jour(d){var x=new Date(d+'T12:00:00').toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long'});return F?x.charAt(0).toUpperCase()+x.slice(1):'Soirée du '+x;}
function s(n){return n>1?'s':'';}
function fait(x){var L=[];if(x.f)return x.f;if(x.g)L.push(x.g+' but'+s(x.g));if(x.a)L.push(x.a+' passe'+s(x.a));return L.join(', ');}
function ligne(x,av){var li=el('li'),num=/^\d{1,14}$/.test(x.id),a=el(num?'a':'div');if(num)a.href=(F?'/foot/':'/')+'#j='+x.lg+'-'+x.id;var g=el('div'),n=(B.lgs.filter(function(l){return l[0]===x.lg;})[0]||[])[1];
add(g,el('b','',x.n),el('small','',(x.do?x.eq+' contre '+x.op:x.eq+' chez '+x.op)+(LG==='*'&&n?' · '+n:'')+(!av&&fait(x)?' · '+fait(x):'')));var e=el('div','et');
x.p.forEach(function(p){e.appendChild(el('span','b'+(!av&&p[2]?' ok':''),(av?'':p[2]?'✓ ':'✗ ')+(x.w&&x.w[p[0]]||TY[p[0]])+' '+p[1]+NB+'%'));});return add(li,add(a,g,e));}
function chif(t,titre,txt){var d=el('div');return add(d,el('small','',titre),el('strong','',pc(t)),el('p','',mil(t[1])+' passée'+s(t[1])+' sur '+mil(t[0])),el('small','',txt));}
function haut(T){var v=som(T.v),r=som(T.r),M=plus(T.v,T.r),t=som(M),c=el('div','gr'),w=el('div','deux');
if(!t[0])return add(c,el('p','','Aucune pépite terminée pour le moment.'));
if(v[0])w.appendChild(chif(v,'En vrai, avant le match',v[0]<100?'Encore peu de pépites : ce chiffre va bouger':'Le site annonçait '+Math.round(v[2]/v[0])+NB+'%'));
if(r[0])w.appendChild(chif(r,'Matchs rejoués','Le site annonçait '+Math.round(r[2]/r[0])+NB+'%'));c.appendChild(w);
var q=t[1]?Math.round(t[0]/t[1]):0;if(q>1)c.appendChild(el('p','cl','En clair : environ 1 pépite sur '+q+' passe. Les autres ratent, donc garde de petites mises.'));
if(r[0])c.appendChild(el('p','m','« Rejoué » : le site refait son calcul sur un ancien match, avec seulement ce qui était connu avant.'));
var d=el('dl'),X=LG==='*'?[['nba','NBA'],['tennis','Tennis']].filter(function(l){return B.t[l[0]];}).map(function(l){return [l[1],plus(B.t[l[0]].v,B.t[l[0]].r)];}):[];['b','a','p'].forEach(function(k){var x=M[k].map(function(v,i){return X.reduce(function(s,N){return s-N[1][k][i];},v);});if(x[0])add(d,el('dt','',(LG==='nba'?{b:'Rebonds',a:'Passes',p:'Points'}:LG==='tennis'?{p:'Victoires'}:TY)[k]),el('dd','n',mil(x[1])+' sur '+mil(x[0])),el('dd','p',pc(x)));});X.forEach(function(z){var N=som(z[1]);if(N[0])add(d,el('dt','',z[0]),el('dd','n',mil(N[1])+' sur '+mil(N[0])),el('dd','p',pc(N)));});return add(c,d);}
function plie(t,L,av){var d=el('details');add(d,el('summary','',t));var u=el('ul');L.forEach(function(x){u.appendChild(ligne(x,av));});return add(d,u);}
function dessine(){z.textContent='';var ok=function(x){return LG==='*'||x.lg===LG;};
if(B.lgs.length>1){var ch=el('div','ch');ch.setAttribute('role','group');ch.setAttribute('aria-label','Choisir la ligue');[['*','Tout']].concat(B.lgs).forEach(function(l){var b=el('button','',l[1]);b.type='button';b.setAttribute('aria-pressed',LG===l[0]?'true':'false');b.onclick=function(){LG=l[0];NJ=5;dessine();};ch.appendChild(b);});z.appendChild(ch);}
var T=B.t[LG];if(T)z.appendChild(haut(T));else z.appendChild(add(el('div','gr'),el('p','','Aucune pépite terminée pour le moment.')));
var A=B.a.filter(ok);if(A.length)z.appendChild(plie(A.length+' joueur'+s(A.length)+' en pépite, match'+s(A.length)+' à venir ou en cours',A,true));
var J=B.j.map(function(j){return {d:j.d,l:j.l.filter(ok)};}).filter(function(j){return j.l.length;});
J.slice(0,NJ).forEach(function(j){var n=0,g=0;j.l.forEach(function(x){x.p.forEach(function(p){n++;g+=p[2];});});var B1=j.l.filter(function(x){return x.p.some(function(p){return p[2];});}),R=j.l.filter(function(x){return B1.indexOf(x)<0;});
add(z,el('h2','',jour(j.d)),el('p','m',g+' pépite'+s(g)+' passée'+s(g)+' sur '+n+' ('+Math.round(100*g/n)+NB+'%)'+(j.l.every(function(x){return !x.v;})?' · matchs rejoués':'')));
var u=el('ul');B1.forEach(function(x){u.appendChild(ligne(x));});if(B1.length)z.appendChild(u);if(R.length)z.appendChild(plie(R.length>1?'Voir les '+R.length+' joueurs ratés':'Voir le joueur raté',R));});
if(J.length>NJ){var b=el('button','','Voir les jours d’avant');b.type='button';b.onclick=function(){NJ+=7;dessine();};var w=el('div','ch');w.style.marginTop='18px';z.appendChild(add(w,b));}}
function lit(){fetch((F?'/foot':'')+'/pepites.json').then(function(r){return r.json();}).then(function(d){if(!d||!d.ok)throw 0;B=d;var m=/^#([a-z0-9]{2,8})$/.exec(location.hash);if(m&&d.lgs.some(function(l){return l[0]===m[1];}))LG=m[1];dessine();}).catch(function(){z.textContent='';z.appendChild(el('p','m','Les pépites ne sont pas disponibles pour le moment. Nouvel essai dans un instant…'));setTimeout(lit,8000);});}
lit();})();
'''
VPAGE = hashlib.sha1(PAGEJS.encode()).hexdigest()[:10]
def fichier(chemin, foot=False):
    if chemin.rstrip("/") == "/pepites": return (page(foot).replace("#e3edf4", "#a9d793") if foot else page()).encode(), "text/html; charset=utf-8", "no-cache"
    if chemin == "/pepites.js": return PAGEJS.encode(), "text/javascript; charset=utf-8", "public, max-age=86400"
    return None

# ---------------- cote pages hockey et foot : le lien du menu et la petite carte ----------------
JS = r'''
/* ===== les pepites qui passent : lien du menu, carte sur l'accueil et sur la page Pronos ===== */
var PEB=null,PET=0,PEF=location.pathname.indexOf('/foot')===0;
function peMenu(){return '<div class="drw-s"><div class="drw-r"><a class="drw-go" style="text-decoration:none" href="/pepites'+(PEF?'?foot':'')+'"><span class="drw-ic">&#128142;</span>Pépites passées</a></div></div>';}
function peIn(){peLit();var k=PEF?'*':LG,x=PEB&&PEB.l&&PEB.l[k];if(PEB&&PEB.l&&!(x&&x.n)){k='*';x=PEB.l['*'];}if(!x||!x.n)return '';
var d=new Date(x.d+'T12:00:00').toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long'}),t=[x.v[0]+x.r[0],x.v[1]+x.r[1]],pc=function(a,b){return Math.round(100*a/b)+'&nbsp;%';};
return '<h2>Les pépites qui passent</h2><a class="card pe-c" href="/pepites'+(PEF?'?foot':'')+(k==='*'?'':'#'+k)+'"><b>'+x.ok+' passée'+(x.ok>1?'s':'')+' sur '+x.n+' <span>('+pc(x.ok,x.n)+')</span></b><small>'+(PEF?'':'Soirée du ')+esc(d)+'</small>'+
(x.j.length?'<p>&#128142; '+x.j.map(esc).join(', ')+(x.ok>x.j.length&&x.j.length===6?'…':'')+'</p>':'')+(t[0]?'<small>En moyenne, '+pc(t[1],t[0])+' des pépites passent</small>':'')+'<em>Voir toutes les pépites</em></a>';}
function peHtml(){return '<div class="pe-z">'+peIn()+'</div>';}
function peLit(){if(Date.now()-PET<600000)return;PET=Date.now();fetch((PEF?'/foot':'')+'/pepites.json?r=1').then(function(r){return r.json();}).then(function(d){if(!d||!d.ok)return;PEB=d;if(d.ph&&typeof phAdd==='function')phAdd(d.ph);[].forEach.call(document.querySelectorAll('.pe-z'),function(z){z.innerHTML=peIn();});if(typeof NV!=='undefined'&&(NV.v==='bilan'||NV.v==='tips'))prRe();}).catch(function(){PET=Date.now()-540000;});}
'''
CSS = r'''
.pe-c{display:block;color:var(--fg);text-decoration:none}.pe-c b{display:block;font-size:18px}.pe-c b span{color:var(--ok)}.pe-c small{display:block;color:var(--fg2);font-size:16px}.pe-c p{margin:8px 0;font-size:16px;line-height:1.45}.pe-c em{display:block;margin-top:8px;color:var(--acc2);font-size:16px;font-weight:600;font-style:normal}
'''
