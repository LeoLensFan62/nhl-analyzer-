# -*- coding: utf-8 -*-
"""Les tickets du site (hockey et foot) : 3 tickets « securite » et 3 tickets « fun ».
Securite : 2 ou 3 paris parmi les plus surs. Fun : seulement des outsiders (pepites, grosses cotes, equipes pas favorites).
Dans un ticket : un seul pari par match. D'un ticket a l'autre du meme groupe : d'autres paris, tant que la soiree le permet.
Rien n'est garanti : chaque ticket porte sa vraie chance (toutes les chances multipliees entre elles)."""
import math

SECU = (1.8, 2.3, 3.0)      # cotes visees : passe environ 1 fois sur 2, sur 2 ou 3, puis 1 fois sur 3
SECU_PE = 60                # un pari « sur » : au moins 60 % de chances (moins seulement si la soiree n'en a pas assez)
FUN_J = 15.0                # ticket de joueurs outsiders
FUN_MIX = 60.0              # le gros coup : equipe outsider + joueurs outsiders
FUN_MIN = 5.0               # un ticket fun paie au moins 5 fois la mise
MAXM = 16                   # au plus 16 matchs regardes (calcul leger)

def _cle(x): return (x.get("cp"), str(x.get("mid")))
def _id(x): return (str(x.get("pid")), x.get("k"))
def _ticket(L, leg, T):
    L = sorted(L, key=lambda x: str(x.get("utc") or "")); c = math.prod(x["c"] for x in L); p = math.prod(x["pe"] / 100.0 for x in L)
    return {"T": round(T, 1), "legs": [leg(x) for x in L], "c": round(c, 2), "pe": round(100 * p, 2), "n": max(1, int(round(1 / p)))}
def combine(cands, T, lo, hi, minj=2, maxj=3, bonus=None):
    """Les paris (un seul par match) dont la cote totale est proche de T et qui ont le plus de chances de passer ensemble."""
    by = {}
    for x in cands:
        if x["c"] > 1.05 and x["pe"] > 0: by.setdefault(_cle(x), []).append(x)
    val = lambda x: math.log(x["pe"] / 100.0) + (bonus(x) if bonus else 0.0)
    opts = []
    for L in by.values():      # par match : le meilleur pari de chaque petite tranche de cote
        D = {}
        for x in sorted(L, key=lambda x: (-val(x), str(x.get("pid")), str(x.get("k")))): D.setdefault(int(math.log(x["c"]) / 0.05), x)
        opts.append(list(D.values()))
    if len(opts) > MAXM: opts = sorted(opts, key=lambda o: -max(val(x) + math.log(x["c"]) for x in o))[:MAXM]
    PAS = 0.02; fin = int(math.log(T * hi) / PAS) + 2; E = {(0, 0): (0.0, ())}
    for L in opts:
        N = dict(E)
        for (n, b), (s, ch) in E.items():
            if n >= maxj: continue
            for x in L:
                k = (n + 1, b + int(round(math.log(x["c"]) / PAS))); s2 = s + val(x)
                if k[1] <= fin and (k not in N or N[k][0] < s2): N[k] = (s2, ch + (x,))
        E = N
    best = None
    for (n, _b), (s, ch) in E.items():
        if n < minj: continue
        c = math.prod(x["c"] for x in ch)
        if not T * lo <= c <= T * hi: continue
        z = s - 1.2 * abs(math.log(c / T))
        if best is None or z > best[0]: best = (z, ch)
    return list(best[1]) if best else None

def _sans(cands, pris): return [x for x in cands if _id(x) not in pris and str(x.get("pid")) not in {p for p, _k in pris}]
def _deja(L, faits): return frozenset(_id(x) for x in L) in faits
def securite(cands, leg):
    out = []; pris = set(); faits = set()
    for T in SECU + (2.7, 3.0):          # les 2 derniers : seulement si un des 3 premiers est impossible ce soir
        if len(out) >= 3: break
        L = None
        for vivier in (_sans(cands, pris), cands):          # d'abord d'autres paris, sinon les memes dans une autre combinaison
            for mini in (SECU_PE, 50, 40):
                L = combine([x for x in vivier if x["pe"] >= mini], T, 0.8, 1.2)
                if L and _deja(L, faits): L = None
                if L: break
            if L: break
        if not L: continue
        faits.add(frozenset(_id(x) for x in L)); pris |= {_id(x) for x in L}
        out.append(_ticket(L, leg, T))
    out.sort(key=lambda t: -t["pe"])
    for i, t in enumerate(out): t["i"] = i + 1
    return out

def _fun_joueurs(J, T, maxj):
    b = lambda x: 0.35 if x.get("pep") else 0.0          # a chances egales, une pepite d'abord
    for f in (1.0, 0.6):          # petite soiree : une cote un peu moins haute
        L = combine(J, T * f, 0.6, 1.5, 2, maxj, b)
        if L: return L
def _fun_mix(J, Q, T):
    best = None
    for q in sorted(Q, key=lambda x: -x["pe"])[:5]:
        for f in (1.0, 0.5, 0.25):
            r = max(2.0, T * f / q["c"]); L = combine([x for x in J if _cle(x) != _cle(q)], r, 0.6, 1.5, 1, 3, lambda x: 0.35 if x.get("pep") else 0.0)
            if not L: continue
            z = math.log(q["pe"]) + sum(math.log(x["pe"]) - math.log(100) for x in L) - 1.2 * abs(math.log(q["c"] * math.prod(x["c"] for x in L) / T))
            if best is None or z > best[0]: best = (z, [q] + L)
            break
    return best and best[1]
def fun(joueurs, equipes, leg):
    """joueurs : paris de joueurs a grosse cote ; equipes : victoires d'equipes pas favorites."""
    out = []; pris = set(); faits = set()
    Te = max(9.0, min(40.0, sorted(x["c"] for x in equipes)[len(equipes) // 3] ** 3)) if equipes else 15.0          # 3 equipes outsiders ordinaires
    plan = ((lambda J, Q: _fun_joueurs(J, FUN_J, 3), "j", FUN_J), (lambda J, Q: combine(Q, Te, 0.35, 1.5, 2, 3), "e", Te), (lambda J, Q: _fun_mix(J, Q, FUN_MIX), "m", FUN_MIX),
            (lambda J, Q: _fun_joueurs(J, FUN_MIX, 4), "j", FUN_MIX), (lambda J, Q: _fun_joueurs(J, 2.5 * FUN_J, 4), "j", 2.5 * FUN_J))      # les 2 derniers : seulement si un des 3 premiers manque
    for f, g, T in plan:
        if len(out) >= 3: break
        L = f(_sans(joueurs, pris), _sans(equipes, pris)) or f(joueurs, equipes)
        if not L or _deja(L, faits) or math.prod(x["c"] for x in L) < FUN_MIN: continue
        faits.add(frozenset(_id(x) for x in L)); pris |= {_id(x) for x in L}
        t = _ticket(L, leg, T); np = sum(1 for x in L if x.get("pep"))
        t["t"] = "Équipes surprises" if g == "e" else ("Équipe et joueurs surprises" if g == "m" else ("Pépites" if np == len(L) else "Joueurs surprises"))
        out.append(t)
    out.sort(key=lambda t: -t["pe"])
    for i, t in enumerate(out): t["i"] = i + 1
    return out
def faire(surs, joueurs, equipes, leg):
    # vraies cotes Unibet lues : plus de cote estimee pour ces paris-la. Equipes et joueurs a part : Unibet ouvre souvent
    # les equipes des jours avant les joueurs, et sans les joueurs il n'y a plus ni pepites ni tickets fun.
    eqp = lambda x: x["k"] in ("v", "dc")
    lu = {f: any(x.get("ub") for x in surs + joueurs + equipes if eqp(x) == f) for f in (True, False)}
    surs, joueurs, equipes = ([x for x in L if x.get("ub") or not lu[eqp(x)]] for L in (surs, joueurs, equipes))
    S = securite(surs, leg); pris = {_cle(x) for t in S for x in t["legs"] if x["k"] in ("v", "dc")}
    E = [x for x in equipes if _cle(x) not in pris]          # pas « BUF gagne » en securite et « NJD gagne » en fun
    return {"s": S, "f": fun(joueurs, E if len(E) >= 3 else equipes, leg)}
def tous(D):
    """(« ts » ou « tf », ticket) de la soiree."""
    for g in ("s", "f"):
        for t in ((D.get("tks") or {}).get(g) or []):
            if isinstance(t, dict): yield "t" + g, t
def ligne(D):
    """Pour le diagnostic."""
    f = lambda g: ", ".join(("%.2f" % t["c"]).replace(".", ",") for t in ((D.get("tks") or {}).get(g) or [])) or "aucun"
    return "tickets sécurité : %s ; fun : %s" % (f("s"), f("f")) if "tks" in D else "tickets : figés avant la nouvelle formule"

# ---------------- la section dans la page Pronos ----------------
JS = r'''
/* ===== les tickets : 3 securite, 3 fun (un ticket = une ligne, on touche pour l'ouvrir) ===== */
function tkMil(n){return String(Math.round(+n||0)).replace(/\B(?=(\d{3})+(?!\d))/g,'\u202f');}
function tkCh(c){return (+c.pe||0)>=10?Math.round(c.pe)+'&nbsp;%, '+smFois(c.pe).t:'1 chance sur '+tkMil(c.n||1);}
/* ce que le joueur (ou l'equipe) doit faire pour que le pari passe */
var TKV={b:'marque',a:'fait une passe',p:XF?'fait 2 passes ou plus':'fait un point','2':XF?'marque 2 buts ou plus':'fait 2 points ou plus',d:'marque ou fait une passe',e:'marque et fait une passe',v:'gagne',dc:'gagne ou fait match nul',db:'l’un des deux marque'};
var TKA=['c5','c10','c15','c20','c25','c30','c50','c100','c250','c500'];
function tkAnc(P){var L=[];TKA.forEach(function(k){if(P&&P[k])L=L.concat([P[k]],(P.alt||{})[k]||[]);});return L;}
function tkN(P){var K=P&&P.tks;return K?(K.s||[]).length+(K.f||[]).length:tkAnc(P).length;}
function tkUn(P){var K=P&&P.tks;return K?(K.s||[])[0]||null:(P&&(P.c5||P.c10||P.c15))||null;}
/* un ticket : la cote sur le talon, puis qui doit faire quoi ; on le touche pour le detail */
function tkL(c,k,nom,f){var L=c.legs||[];
return '<details class="tk-d'+(f?' f':'')+(c.r?' res-'+c.r:'')+'" data-pli="'+k+'"'+(PRO_D[k]?' open':'')+'><summary><span class="tk-c"><small>cote</small><b>'+prC(c.c)+'</b></span><span class="tk-t"><b>'+nom+'</b><small>'+tkCh(c)+'</small>'+(c.r?prRes(c.r,1):'')+
L.map(function(x){return '<span class="tk-j">'+prTete(x)+'<span><b>'+prNom(x)+(x.pep?' '+GEM:'')+'</b><small>'+(TKV[x.k]||esc(PRML[x.k]||x.k))+'</small></span>'+(x.r?'<i class="tk-r '+x.r+'">'+(x.r==='g'?'&#10003;':(x.r==='p'?'&#10007;':'&#8634;'))+'</i>':'')+'</span>';}).join('')+'</span></summary><div class="tk-b"><ul>'+
L.map(function(x){return '<li><span class="tk-w">'+prWho(x)+'<small>'+prP(x.pe)+'&nbsp;% de chances</small><small>'+prMatch(x)+'</small></span><span class="tk-x">'+prC(x.c)+'</span></li>';}).join('')+
'</ul><p>5&nbsp;€ joués donnent <b>'+prE(5*(c.cr||c.c))+'&nbsp;€</b> si tout passe. Un seul raté et c’est perdu.</p>'+prPayT(c)+'</div></details>';}
/* g = 's' (securite) ou 'f' (fun) */
function tkCartes(P,g){var K=P&&P.tks,A=K?null:tkAnc(P),L=K?K[g]||[]:(g==='s'?A:[]);
if(A&&A.length)return '<p class="mg">'+(g==='s'?'Ces tickets étaient déjà figés avant la nouvelle formule. ':'')+'Les 3 tickets sécurité et les 3 tickets fun arrivent aux prochains matchs.</p>'+L.map(function(c,i){return tkL(c,'tka'+i,'Ticket '+(i+1));}).join('');
if(!L.length)return '<p class="mvide">Pas assez de matchs pour faire un ticket. Il en faut au moins 2 pas encore commencés.</p>';
return '<div class="tk" id="tk">'+L.map(function(c,i){return tkL(c,'tk'+g+i,g==='f'?esc(c.t||'Fun '+(i+1)):'Sécurité '+(i+1),g==='f');}).join('')+'</div>'+(L.length<3?'<p class="mg">Peu de matchs : le site n’en propose que '+L.length+'.</p>':'');}
function tkBil(B){var o=function(t,z){return z&&z.n?'<div class="pr-bsr"><span>'+t+'</span><b>'+z.g+' gagné'+(z.g>1?'s':'')+' sur '+z.n+'</b><em class="'+(z.gain>=0?'up':'dn')+'">'+(z.gain>=0?'+':'&minus;')+prE(Math.abs(z.gain))+'&nbsp;€</em></div>':'';},A={n:0,g:0,gain:0};
TKA.concat(['tpp']).forEach(function(k){var z=B[k];if(z){A.n+=z.n||0;A.g+=z.g||0;A.gain+=z.gain||0;}});return o('Tickets sécurité',B.ts)+o('Tickets fun',B.tf)+o('Anciens tickets (arrêtés)',A);}
function tkAcc(P){var K=P&&P.tks||{},a=(K.s||[])[0],b=(K.f||[])[0];return (a?'<span class="tk">Ticket sécurité <b>'+prC(a.c)+'</b></span>':'')+(b?'<span class="tk">Ticket fun <b>'+prC(b.c)+'</b></span>':'');}
'''
CSS = r'''
.tk{display:grid;gap:16px;margin:16px 0}.tk-d{position:relative;overflow:hidden;border-radius:14px;background:#fff}
.tk-d summary{display:grid;grid-template-columns:96px minmax(0,1fr);cursor:pointer;list-style:none}.tk-d summary::-webkit-details-marker{display:none}
.tk-d:not([open]){-webkit-mask:radial-gradient(circle 9px at 96px 0,#0000 97%,#000) 0 0/100% 51% no-repeat,radial-gradient(circle 9px at 96px 100%,#0000 97%,#000) 0 100%/100% 51% no-repeat;mask:radial-gradient(circle 9px at 96px 0,#0000 97%,#000) 0 0/100% 51% no-repeat,radial-gradient(circle 9px at 96px 100%,#0000 97%,#000) 0 100%/100% 51% no-repeat}
.tk-c{display:grid;align-content:center;justify-items:center;gap:2px;background:var(--c1);color:var(--t1);border-right:2px dashed #fff}.tk-d.f .tk-c{background:var(--jau);color:var(--enc)}.tk-c small{font-size:17px;font-weight:700;color:inherit}.tk-c b{font:900 37px/.9 var(--ft)}
.tk-t{position:relative;display:block;min-width:0;padding:14px 12px 14px 16px}.tk-t>b{display:block;padding-right:30px;font-size:19px;font-weight:800;line-height:1.25}.tk-t>small{display:block;font-size:17px;color:var(--fg2)}.tk-t::after{content:"";position:absolute;top:20px;right:18px;width:10px;height:10px;border:solid var(--fg);border-width:0 2.5px 2.5px 0;transform:rotate(45deg)}.tk-d[open] .tk-t::after{top:25px;transform:rotate(-135deg)}
.tk-j{display:grid;grid-template-columns:54px minmax(0,1fr) auto;gap:11px;align-items:center;margin-top:11px;line-height:1.2}.tk-j b{display:block;font-size:18px;font-weight:700;overflow-wrap:anywhere}.tk-j small{display:block;font-size:17px;color:var(--fg2)}
.tk-r{font-style:normal;font-size:22px;font-weight:800;color:var(--muted)}.tk-r.g{color:var(--ok)}.tk-r.p{color:var(--bad)}
.tk-b{padding:4px 16px 14px;border-top:2px dashed #0f1b2d40}.tk-b ul{margin:0;padding:0;list-style:none}.tk-b li{display:flex;align-items:center;gap:10px;padding:10px 0;border-bottom:1px solid var(--line)}.tk-w{flex:1;min-width:0}.tk-w b{font-size:17px}.tk-w small{display:block;font-size:16px;color:var(--fg2)}.tk-w small i{font-style:normal}.tk-w small u{text-decoration:none}.tk-x{font:900 25px/1 var(--ft)}.tk-b p{margin:12px 0 8px;font-size:17px;line-height:1.35}
@media (max-width:389px){.tk-d summary{grid-template-columns:78px minmax(0,1fr)}.tk-d:not([open]){-webkit-mask:none;mask:none}.tk-c b{font-size:30px}.tk-t{padding:12px 10px 12px 12px}.tk-j{grid-template-columns:46px minmax(0,1fr) auto;gap:9px}.tk-j .x-av{width:46px;height:46px}}
'''
