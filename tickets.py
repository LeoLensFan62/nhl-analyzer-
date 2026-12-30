# -*- coding: utf-8 -*-
"""Les tickets du site (hockey, NBA et foot), ranges par cote : environ 5, 25, 50, 100, 250, 500 et 1000, 3 tickets par cote.
Securite : des paris probables ; plus la cote monte, plus il en faut (et une petite cote autour de 2, la plus sure de toutes).
Fun : peu de paris, mais des surprises (pepites, grosses cotes, equipes pas favorites).
Dans un ticket : un seul pari par match. D'un ticket a l'autre de la meme cote : d'autres paris, tant que la soiree le permet.
Rien n'est garanti : chaque ticket porte sa vraie chance (toutes les chances multipliees entre elles)."""
import json, math

SECU = (1.8, 2.3, 3.0)      # cotes visees : passe environ 1 fois sur 2, sur 2 ou 3, puis 1 fois sur 3
SECU_PE = 60                # un pari « sur » : au moins 60 % de chances (moins seulement si la soiree n'en a pas assez)
CIB = (5, 25, 50, 100, 250, 500, 1000)          # cotes visees
NB = 3                                          # tickets par cote
MAXJ = {"s": {5: 4, 25: 6, 50: 7, 100: 8, 250: 9, 500: 10, 1000: 10}, "f": {5: 2, 25: 3, 50: 4, 100: 4, 250: 5, 500: 6, 1000: 6}}      # paris au plus dans un ticket
S_PE = 25                   # securite : aucun pari sous 25 % de chances
F_PEP = 1.8                 # fun : une pepite a partir de 1,8 ; les autres joueurs a partir de 3
MAXM = 16                   # au plus 16 matchs regardes (calcul leger)

def ent(v): return int(math.floor(float(v) + .5))      # arrondi comme dans la page (56,5 -> 57)
def comme(v, n=None):
    """Le % a 1 chiffre apres la virgule, qui s'arrondit toujours comme celui de la carte (n : le % entier de la carte ; sans n : l'arrondi du % exact)."""
    v = float(v); n = ent(v) if n is None else int(n); x = round(v, 1)
    return round(n + .4, 1) if x >= n + .5 else (round(n - .5, 1) if x < n - .5 else x)
def equipe(pd, dom):
    """Le % entier d'une equipe, comme sur la carte du match : l'equipe a domicile arrondie, l'autre prend le reste."""
    n = ent(pd); return n if dom else 100 - n
def prudent(x):
    """Le % qui sert a CHOISIR un pari : avec une vraie cote, moitie notre %, moitie celui que la cote suppose (2 avis valent mieux qu'un).
    Jamais affiche : le % montre au public est toujours le notre (x["pe"]), le meme sur toutes les pages."""
    return (x["pe"] + x["pb"]) / 2.0 if x.get("ub") and x.get("pb") else x["pe"]
def _paris(D): return [x for s in D.get("sec") or [] for x in s.get("p") or [] if isinstance(x, dict)] + [x for _g, t in tous(D) for x in t.get("legs") or [] if isinstance(x, dict)]
def _refait(D):
    """La chance de chaque ticket, apres un changement des % de ses paris."""
    for _g, t in tous(D):
        p = math.prod((x.get("pe") or 0) / 100.0 for x in t.get("legs") or [])
        if p > 0: t["pe"] = round(100 * p, 2); t["n"] = max(1, int(round(1 / p)))
def un(D):
    """Les pronos gardes avant le 30/12/2026 montraient la moyenne avec la cote : on remet le % du tableau (« p0 »), pour la soiree en cours."""
    if not isinstance(D, dict) or D.get("pu"): return D
    for x in _paris(D):
        if x.get("p0") is not None: x["pe"] = x["p0"]
        x.pop("ps", None)
    _refait(D); D["pu"] = 1
    return D
def suit(D, val):
    """Les pronos figes au 1er match : le % montre reste celui de la page du match (compo officielle, absent...), pour n'en avoir qu'un partout.
    val(pari) -> son % sur la page du match, ou None. Rien n'est enregistre : le bilan compte toujours les % annonces avant."""
    ch = 0
    for x in _paris(D):
        try: v = val(x)
        except Exception: v = None
        if v is not None and 0 < v < 100 and abs(v - (x.get("pe") or 0)) >= 0.05: x["pe"] = x["p0"] = round(v, 1); ch = 1
    if ch: _refait(D)
    return D
def _cle(x): return (x.get("cp"), str(x.get("mid")))
def _pid(x): p = str(x.get("pid")); return p if p != "eq:N" else p + "@" + str(x.get("mid"))      # « eq:N » : un pari sur le match entier, donc un autre pari a chaque match
def _id(x): return (_pid(x), x.get("k"))
def _ticket(L, leg, T):
    L = sorted(L, key=lambda x: str(x.get("utc") or "")); c = math.prod(x["c"] for x in L); p = math.prod(x["pe"] / 100.0 for x in L)
    return {"T": round(T, 1), "legs": [leg(x) for x in L], "c": round(c, 2), "pe": round(100 * p, 2), "n": max(1, int(round(1 / p)))}
def combine(cands, T, lo, hi, minj=2, maxj=3, bonus=None):
    """Les paris (un seul par match) dont la cote totale est proche de T et qui ont le plus de chances de passer ensemble."""
    by = {}
    for x in cands:
        if x["c"] > 1.05 and x["pe"] > 0: by.setdefault(_cle(x), []).append(x)
    val = lambda x: math.log(prudent(x) / 100.0) + (bonus(x) if bonus else 0.0)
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

def _sans(cands, pris): return [x for x in cands if _id(x) not in pris and _pid(x) not in {p for p, _k in pris}]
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

# ---- une fabrique par groupe : un seul passage donne les tickets de toutes les cotes
def _val(g, tour=0):
    if g == "s": return lambda x: math.log(prudent(x) / 100.0) - 0.25 * math.log(x["c"]) ** 2          # a chances egales : plusieurs petits paris plutot qu'un gros
    if tour == 0: return lambda x: math.log(prudent(x) / 100.0) + (0.35 if x.get("pep") else 0.0)      # fun, 1er ticket : les pepites d'abord
    if tour == 1: return lambda x: math.log(prudent(x) / 100.0) - (0.2 if x["k"] in ("v", "dc") else 0.0)          # 2e : les joueurs a grosse cote
    return lambda x: math.log(prudent(x) / 100.0) + (0.35 if x["k"] in ("v", "dc") else 0.0)           # 3e : les equipes pas favorites
PAS = 0.04
def _plan(cands, val, maxj, larg):
    """Tous les tickets possibles : (nombre de paris, cote totale) -> le meilleur ticket."""
    by = {}
    for x in cands: by.setdefault(_cle(x), []).append(x)
    opts = []
    for L in by.values():          # par match : le meilleur pari de chaque petite tranche de cote
        D = {}
        for x in sorted(L, key=lambda x: (-val(x), str(x.get("pid")), str(x.get("k")))): D.setdefault(int(math.log(x["c"]) / larg), x)
        opts.append([(int(round(math.log(x["c"]) / PAS)), val(x), x) for x in D.values()])
    if len(opts) > MAXM: opts = sorted(opts, key=lambda o: -max(v + math.log(x["c"]) for _b, v, x in o))[:MAXM]
    fin = int(math.log(CIB[-1] * 1.3) / PAS) + 1; E = [{} for _ in range(maxj + 1)]; E[0][0] = (0.0, None)
    for L in opts:
        for n in range(maxj - 1, -1, -1):          # du plus long au plus court : un match ne sert qu'une fois
            N = E[n + 1]
            for b, z in list(E[n].items()):
                s = z[0]
                for bx, v, x in L:
                    k = b + bx
                    if k <= fin and (k not in N or N[k][0] < s + v): N[k] = (s + v, (x, z[1]))
    return E
def _suite(ch):
    L = []
    while ch: L.append(ch[0]); ch = ch[1]
    return L
def _lit(E, T, maxj, faits, commun):
    """Le meilleur ticket autour de la cote T ; au plus « commun » (part) de paris deja vus dans un autre ticket de cette cote."""
    lt = math.log(T); best = None; C = []
    for n in range(2, min(maxj, len(E) - 1) + 1):
        for b, (s, ch) in E[n].items():
            d = abs(b * PAS - lt)
            if d < 0.45: C.append((s - 1.5 * d, n, b, ch))
    for z, n, b, ch in sorted(C, key=lambda c: (-c[0], c[1], c[2]))[:60]:
        L = _suite(ch); c = math.prod(x["c"] for x in L)
        if not 0.8 * T <= c <= 1.25 * T: continue
        I = {_id(x) for x in L}
        if any(len(I & F) > commun * min(len(I), len(F)) for F in faits): continue
        z += 1.5 * abs(b * PAS - lt) - 1.5 * abs(math.log(c / T))          # avec la vraie cote du ticket, sans l'arrondi
        if best is None or z > best[0]: best = (z, L)
    return best and best[1]
def _duo(J, S, T, faits):
    """Fun, petite cote : une surprise et un pari sur (d'un autre match)."""
    best = None; S = sorted(S, key=lambda x: -prudent(x))[:60]
    for x in J:
        for y in S:
            c = x["c"] * y["c"]
            if _cle(x) == _cle(y) or not 0.8 * T <= c <= 1.25 * T or any({_id(x), _id(y)} & F for F in faits): continue
            z = math.log(prudent(x) * prudent(y)) + (0.35 if x.get("pep") else 0.0) - 1.5 * abs(math.log(c / T))
            if best is None or z > best[0]: best = (z, [x, y])
    return best and best[1]
def _nom(L):
    """Le nom d'un ticket fun."""
    e = sum(1 for x in L if x["k"] in ("v", "dc")); p = sum(1 for x in L if x.get("pep"))
    return "Équipes surprises" if e == len(L) else ("Pépites" if p == len(L) else ("Équipes et joueurs surprises" if e else "Joueurs surprises"))
def groupe(g, cands, leg, surs=()):
    """Les tickets « s » (securite) ou « f » (fun) de chaque cote."""
    M = MAXJ[g]; maxj = max(M.values()); R = {T: [] for T in CIB}; F = {T: [] for T in CIB}; plans = []; pris = set(); prisd = set()
    cands = [x for x in cands if x["c"] > 1.1 and x["pe"] > 0]
    def garde(T, L, nom=None):
        F[T].append({_id(x) for x in L}); t = _ticket(L, leg, T); t["T"] = T; t["i"] = len(R[T]) + 1
        if g == "f": t["t"] = nom or _nom(L)
        R[T].append(t); return {_pid(x) for x in L}
    if g == "f":
        for _n in range(NB):          # cote 5 : une surprise avec un pari sur
            L = _duo([x for x in cands if _pid(x) not in prisd], [x for x in surs if _pid(x) not in prisd], CIB[0], F[CIB[0]])
            if not L: break
            prisd |= garde(CIB[0], L, "Une surprise et un pari sûr")
    for _n in range(NB):          # a chaque tour, sans les joueurs deja pris aux tours d'avant
        E = _plan([x for x in cands if _pid(x) not in pris], _val(g, _n), maxj, 0.1 if g == "s" else 0.15); plans.append(E); nv = set()
        for T in CIB:
            if len(R[T]) > _n: continue
            L = _lit(E, T, M[T], F[T], 0.0)
            if L: nv |= garde(T, L)
        if not nv: break
        pris |= nv
    for commun in (0.5, 0.8):          # petite soiree : il manque des tickets, on accepte des paris en commun
        for T in CIB:
            for E in plans:
                while len(R[T]) < NB:
                    L = _lit(E, T, M[T], F[T], commun)
                    if not L: break
                    garde(T, L)
    out = []
    for T in CIB:
        for i, t in enumerate(sorted(R[T], key=lambda t: -t["pe"])): t["i"] = i + 1; out.append(t)
    return out
_mem = {}          # memes paris et memes cotes qu'au tour d'avant : on garde les tickets deja faits
def faire(surs, joueurs, equipes, leg):
    """surs : tous les paris proposes et les favoris ; joueurs : paris de joueurs a grosse cote ; equipes : victoires d'equipes pas favorites."""
    # vraies cotes Unibet lues : plus de cote estimee pour ces paris-la. Equipes et joueurs a part : Unibet ouvre souvent
    # les equipes des jours avant les joueurs, et sans les joueurs il n'y a plus ni pepites ni tickets fun.
    eqp = lambda x: x["k"] in ("v", "dc")
    lu = {f: any(x.get("ub") for x in surs + joueurs + equipes if eqp(x) == f) for f in (True, False)}
    surs, joueurs, equipes = ([x for x in L if x.get("ub") or not lu[eqp(x)]] for L in (surs, joueurs, equipes))
    sig = hash(tuple(tuple((x.get("cp"), str(x.get("mid")), str(x.get("pid")), x["k"], x["c"], x["pe"], bool(x.get("pep")), str(x.get("utc"))) for x in L) for L in (surs, joueurs, equipes)))
    if sig not in _mem:
        S = securite([x for x in surs if x["pe"] >= 40], lambda x: x)
        for t in S: t["T"] = 2
        S += groupe("s", [x for x in surs if x["pe"] >= S_PE], lambda x: x)
        D = {"v": 2, "b": [], "s": S, "f": groupe("f", joueurs + equipes, lambda x: x, [x for x in surs if x["pe"] >= 55])}; N = {}
        for t in D["s"] + D["f"]:          # chaque pari n'est ecrit qu'une fois : les tickets n'ont que son numero
            t["l"] = []
            for x in t.pop("legs"):
                k = (_cle(x), _id(x), x["c"])
                if k not in N: N[k] = len(D["b"]); D["b"].append(leg(x))
                t["l"].append(N[k])
        while len(_mem) >= 8: _mem.pop(next(iter(_mem)))
        _mem[sig] = json.dumps(D)
    return json.loads(_mem[sig])
class _Vu:
    """Un ticket range par numeros de paris : se lit comme un ticket ordinaire (« legs » = ses paris) ; ce qu'on y note reste dans le ticket."""
    def __init__(self, t, b): self.t = t; self.b = b
    def get(self, k, d=None): return [self.b[i] for i in self.t.get("l") or [] if 0 <= i < len(self.b)] if k == "legs" else self.t.get(k, d)
    def __getitem__(self, k): return self.get(k)
    def __setitem__(self, k, v): self.t[k] = v
def tous(D):
    """(« ts » ou « tf », ticket) de la soiree."""
    K = D.get("tks") or {}; b = K.get("b")
    for g in ("s", "f"):
        for t in K.get(g) or []:
            if isinstance(t, dict): yield "t" + g, (t if b is None else _Vu(t, b))
def compte(B, ck, c):
    """Le bilan par cote (nouvelle formule seulement) : B["tc"]["s25"] = tickets securite autour de 25."""
    if not isinstance(c, _Vu): return
    o = B.setdefault("tc", {}).setdefault("%s%d" % (ck[1:], int(c.get("T") or 0)), {"n": 0, "g": 0, "gain": 0.0}); o["n"] += 1
    if c.get("r") == "g": o["g"] += 1; o["gain"] = round(o["gain"] + float(c.get("cr") or c.get("c") or 1) - 1, 2)
    else: o["gain"] = round(o["gain"] - 1, 2)
def ligne(D):
    """Pour le diagnostic."""
    def f(g):
        N = {}
        for t in (D.get("tks") or {}).get(g) or []: N[t.get("T")] = N.get(t.get("T"), 0) + 1
        return ", ".join("~%s x%d" % (str(T).replace(".", ","), n) for T, n in N.items()) or "aucun"
    return "tickets sécurité : %s ; fun : %s" % (f("s"), f("f")) if "tks" in D else "tickets : figés avant la nouvelle formule"

# ---------------- la section dans la page Pronos ----------------
JS = r'''
/* ===== les tickets : on choisit la cote (5, 25, 50...), le site en montre 3 ; on touche un ticket pour l'ouvrir ===== */
var TKC={s:[2,5,25,50,100,250,500,1000],f:[5,25,50,100,250,500,1000]},TKG={s:2,f:5};
/* chaque pari n'arrive qu'une fois (K.b) : on le remet dans ses tickets */
function tkK(P){var K=P&&P.tks;if(K&&K.b&&!K.ex){K.ex=1;['s','f'].forEach(function(g){(K[g]||[]).forEach(function(c){c.legs=(c.l||[]).map(function(i){return K.b[i];}).filter(Boolean);});});}return K;}
function tkMil(n){return String(Math.round(+n||0)).replace(/\B(?=(\d{3})+(?!\d))/g,'\u202f');}
function tkCh(c){return (+c.pe||0)>=10?Math.round(c.pe)+'&nbsp;%, '+smFois(c.pe).t:'1 chance sur '+tkMil(c.n||1);}
/* ce que le joueur (ou l'equipe) doit faire pour que le pari passe */
var TKV={b:'marque',a:'fait une passe',p:XF?'fait 2 passes ou plus':'fait un point','2':XF?'marque 2 buts ou plus':'fait 2 points ou plus',d:'marque ou fait une passe',e:'marque et fait une passe',v:'gagne',dc:'gagne ou fait match nul',db:'l’un des deux marque'};
var TKA=['c5','c10','c15','c20','c25','c30','c50','c100','c250','c500'];
function tkAnc(P){var L=[];TKA.forEach(function(k){if(P&&P[k])L=L.concat([P[k]],(P.alt||{})[k]||[]);});return L;}
function tkN(P){var K=P&&P.tks;return K?(K.s||[]).length+(K.f||[]).length:tkAnc(P).length;}
function tkUn(P){var K=tkK(P);return K?(K.s||[])[0]||null:(P&&(P.c5||P.c10||P.c15))||null;}
/* un ticket : la cote sur le talon, puis qui doit faire quoi ; on le touche pour le detail (long ticket : 4 paris, puis tout) */
function tkL(c,k,nom,f,ty){var L=c.legs||[],lg=L.length>5;
return '<details class="tk-d'+(f?' f':'')+(c.r?' res-'+c.r:'')+'" data-pli="'+k+'"'+(PRO_D[k]?' open':'')+'><summary><span class="tk-c"><small>cote</small><b>'+(c.c>=100?tkMil(c.c):prC(c.c))+'</b></span><span class="tk-t"><b>'+nom+'</b>'+(ty?'<small>'+ty+'</small>':'')+'<small>'+tkCh(c)+'</small>'+(c.r?prRes(c.r,1):'')+
L.map(function(x,i){return '<span class="tk-j'+(lg&&i>3?' pl':'')+'">'+prTete(x)+'<span><b>'+prNom(x)+(x.pep?' '+GEM:'')+'</b><small>'+(TKV[x.k]||esc(PRML[x.k]||x.k))+'</small></span>'+(x.r?'<i class="tk-r '+x.r+'">'+(x.r==='g'?'&#10003;':(x.r==='p'?'&#10007;':'&#8634;'))+'</i>':'')+'</span>';}).join('')+(lg?'<span class="tk-pl">+ '+(L.length-4)+' autres paris</span>':'')+'</span></summary><div class="tk-b"><ul>'+
L.map(function(x){return '<li><span class="tk-w">'+prWho(x)+'<small>'+prQ(x.pe)+'&nbsp;% de chances</small><small>'+prMatch(x)+'</small></span><span class="tk-x">'+prC(x.c)+'</span></li>';}).join('')+
'</ul><p>5&nbsp;€ joués donnent <b>'+prE(5*(c.cr||c.c))+'&nbsp;€</b> si tout passe. Un seul raté et c’est perdu.</p>'+prPayT(c)+'</div></details>';}
/* g = 's' (securite) ou 'f' (fun) */
function tkCartes(P,g){var K=tkK(P),A=K?null:tkAnc(P),L=K?K[g]||[]:(g==='s'?A:[]);
if(A&&A.length)return '<p class="mg">'+(g==='s'?'Ces tickets étaient déjà figés avant la nouvelle formule. ':'')+'Les tickets par cote (5, 25, 50, 100…) arrivent aux prochains matchs.</p>'+L.map(function(c,i){return tkL(c,'tka'+i,'Ticket '+(i+1));}).join('');
if(!L.length)return '<p class="mvide">Pas assez de matchs pour faire un ticket. Il en faut au moins 2 pas encore commencés.</p>';
if(K&&K.b)return tkCo(L,g);
return '<p class="mg">Ces tickets étaient déjà bloqués. Les tickets par cote (5, 25, 50, 100…) arrivent aux prochains matchs.</p><div class="tk" id="tk">'+L.map(function(c,i){return tkL(c,'tk'+g+i,g==='f'?esc(c.t||'Fun '+(i+1)):'Sécurité '+(i+1),g==='f');}).join('')+'</div>'+(L.length<3?'<p class="mg">Peu de matchs : le site n’en propose que '+L.length+'.</p>':'');}
/* le choix de la cote, puis ses 3 tickets */
function tkCo(L,g){var by={},T=TKG[g],V;L.forEach(function(c){(by[c.T]=by[c.T]||[]).push(c);});V=by[T]||[];
var n=V.map(function(c){return +c.n||1;}).sort(function(a,b){return a-b;})[Math.floor(V.length/2)]||0;
return '<b class="tk-ti">Choisis la cote</b><div class="tk-cs" role="group" aria-label="Cote du ticket">'+TKC[g].map(function(t){return '<button data-tkc="'+g+':'+t+'" class="'+(t===T?'on':'')+(by[t]?'':' vi')+'" aria-pressed="'+(t===T)+'">'+tkMil(t)+((by[t]||[]).some(function(c){return c.r==='g';})?'<i title="Un ticket est passé">&#10003;</i>':'')+'</button>';}).join('')+'</div>'+
(V.length?'<p class="tk-in">Passe environ <b>1 fois sur '+tkMil(n)+'</b>. 5&nbsp;€ donnent à peu près '+tkMil(5*T)+'&nbsp;€.</p><div class="tk" id="tk">'+V.map(function(c,i){return tkL(c,'tk'+g+T+'-'+i,'Ticket '+(i+1),g==='f',c.t?esc(c.t):'');}).join('')+'</div>'+(V.length<3?'<p class="mg">Peu de matchs : le site n’en propose que '+V.length+' à cette cote.</p>':''):
'<p class="mvide">Pas assez de matchs pour cette cote. '+(L.length?'Choisis-en une plus petite'+(g==='s'?', ou regarde les tickets Fun.':'.'):'Il en faut au moins 2 pas encore commencés.')+'</p>');}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-tkc]');if(!b)return;var z=b.getAttribute('data-tkc').split(':');TKG[z[0]]=+z[1];VDI=1;prRe();});
/* le bilan de chaque cote */
function tkBc(B,g){var D=B.tc||{};return TKC[g].map(function(t){var z=D[g+t];return z&&z.n?'<div class="pr-bsr" style="padding-left:14px"><span>cote '+tkMil(t)+'</span><b>'+z.g+' sur '+z.n+'</b><em class="'+(z.gain>=0?'up':'dn')+'">'+(z.gain>=0?'+':'&minus;')+prE(Math.abs(z.gain))+'&nbsp;€</em></div>':'';}).join('');}
function tkBil(B){var o=function(t,z){return z&&z.n?'<div class="pr-bsr"><span>'+t+'</span><b>'+z.g+' gagné'+(z.g>1?'s':'')+' sur '+z.n+'</b><em class="'+(z.gain>=0?'up':'dn')+'">'+(z.gain>=0?'+':'&minus;')+prE(Math.abs(z.gain))+'&nbsp;€</em></div>':'';},A={n:0,g:0,gain:0};
TKA.concat(['tpp']).forEach(function(k){var z=B[k];if(z){A.n+=z.n||0;A.g+=z.g||0;A.gain+=z.gain||0;}});return o('Tickets sécurité',B.ts)+tkBc(B,'s')+o('Tickets fun',B.tf)+tkBc(B,'f')+o('Anciens tickets (arrêtés)',A);}
function tkAcc(P){var K=P&&P.tks||{},a=(K.s||[])[0],b=(K.f||[])[0];return (a?'<span class="tk">Ticket sécurité <b>'+prC(a.c)+'</b></span>':'')+(b?'<span class="tk">Ticket fun <b>'+prC(b.c)+'</b></span>':'');}
'''
CSS = r'''
.tk-ti{display:block;margin:18px 0 10px;font-size:19px;font-weight:800}.tk-cs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.tk-cs button{position:relative;min-height:50px;padding:0 2px;border:0;border-radius:12px;background:#fff;color:var(--fg);font:900 26px/1 var(--ft)}
.tk-cs .on{background:radial-gradient(ellipse at 40% 20%,#3c464f,var(--pal) 62%);color:#fff;box-shadow:0 4px 0 #000}.fb .tk-cs .on{background:var(--jau);color:var(--enc);box-shadow:0 4px 0 #0f1b2d38}.tk-cs .vi:not(.on){background:#ffffff8c;color:var(--muted)}.tk-cs i{position:absolute;top:-6px;right:-4px;width:22px;height:22px;border-radius:50%;background:var(--ok);color:#fff;font:800 14px/22px var(--fn,sans-serif)}.tk-cs button:active{transform:scale(.97)}.tk-in{margin:14px 0 0;font-size:17px}
.tk-j.pl{display:none}.tk-d[open] .tk-j.pl{display:grid}.tk-pl{display:block;margin-top:11px;font-size:17px;font-weight:700;color:var(--fg2)}.tk-d[open] .tk-pl{display:none}@media (min-width:760px){.tk-cs{grid-template-columns:repeat(8,minmax(0,1fr))}}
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
