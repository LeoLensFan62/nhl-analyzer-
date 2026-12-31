# -*- coding: utf-8 -*-
# =====================================================================
#  J'ARRETE MON TICKET OU PAS ?  (hockey, NBA et foot)
#
#  Pendant les matchs, les sites de paris proposent de l'argent pour arreter un
#  ticket avant la fin (le « cash-out »). Dans « Mes tickets », le site dit si ce
#  prix est correct :
#     le juste prix = la chance du ticket en ce moment x ce qu'il rapporte.
#  La personne ecrit le prix propose, le site repond « Bon prix », « Correct » ou
#  « Trop bas ». Il ne dit jamais quoi faire. Le prix ecrit n'est garde nulle
#  part, et il s'efface au bout de 3 minutes : pendant un match, il change vite.
#
#  La courbe montre la chance du ticket depuis le debut du premier match, avec
#  la photo de chaque joueur au moment ou son pari est passe.
#
#  Cote serveur, direct() donne la chance de chaque pari, minute par minute,
#  refaite avec les buts du match (le score et le temps qui reste). C'est le meme
#  calcul que dans la page (pnVal et pnReste dans panier.py). Il sert aussi aux
#  paris d'un autre sport que celui de la page ouverte. Rien n'est garde.
#  Ce fichier est utilise par serveur.py, page.py et foot_page.py.
# =====================================================================
import json, math, re, time

import panier

R = None               # reponses.py : les matchs, le direct et les % deja calcules par le site
HOCKEY = ("nhl", "khl", "liiga", "magnus")
_G = {}                # match -> (heure, ses moments)

TEN = None             # tennis_pronos.py
def init(r, ten=None):
    global R, TEN; R = r; TEN = ten

# ---------------- la part de ses chances qui reste (la table de panier.py, pour n'en avoir qu'une) ----------------
def _nombres(t): return json.loads(re.sub(r"(?<![\d.])\.(\d)", r"0.\1", t))
_T = re.search(r"var PNMN=(\[[^\]]*\]),PNPR=(\[\[.*?\]\]),PNPO=([\d.]+);", panier.JS, re.S)
MN, PR, PO = _nombres(_T.group(1)), _nombres(_T.group(2)), float(_T.group(3))

def reste(mn, dif, per=3, ser=False):
    """Hockey : mn minutes jouees, dif = l'avance de son equipe, ser = match de series (pnReste)."""
    d = max(-2, min(3, int(dif))); L = PR[d + 2]; o = .167 if ser else PO; n = len(MN) - 1; i = 0
    if per > 3: return o if ser else 0.0 if per > 4 else o * max(0.0, 1 - (mn - 60) / 5.0)
    while i < n and MN[i + 1] <= mn: i += 1
    v = L[n] + ((0 if d else PO) - L[n]) * min(1.0, mn - 59) if i == n else L[i] + (L[i + 1] - L[i]) * (mn - MN[i]) / (MN[i + 1] - MN[i])
    return v + ((o - PO) * max(0.0, 1 - (60 - mn) / 20.0) if ser and not d else 0.0)
def _mmss(t):
    z = str(t or "").split(":")
    try: return int(z[0]) + int(z[1]) / 60.0 if len(z) == 2 else None
    except ValueError: return None
def minute(g):
    """(tiers-temps, minutes jouees). Sans chrono (KHL) : l'estimation du serveur, sinon le milieu du tiers-temps (pnMin)."""
    per = max(1, int(g.get("per") or 1)); cr = _mmss(g.get("clock"))
    if cr is None and g.get("em") is not None: return per, float(g["em"])
    if cr is None: cr = 2.5 if per > 3 else 10.0
    return per, 60 + max(0.0, 5 - cr) if per > 3 else min(60.0, (per - 1) * 20 + max(0.0, 20 - cr))
def _lois(l): return [math.exp(-l) * l ** k / math.factorial(k) for k in range(11)]
def _score(ld, le, sd, se):
    """(domicile gagne, egalite) : le score du moment + les buts encore attendus."""
    D, E = _lois(max(0.0, ld)), _lois(max(0.0, le)); g = n = 0.0
    for i, x in enumerate(D):
        for j, y in enumerate(E):
            if sd + i > se + j: g += x * y
            elif sd + i == se + j: n += x * y
    return g, n

# ---------------- les moments d'un match ----------------
# un moment : (heure Unix, tiers-temps, minutes jouees, buts a domicile, buts a l'exterieur, {joueur : [buts, passes]})
def _reel_h(mn, per): return mn * 1.9 + (18 if per > 1 else 0) + (18 if per > 2 else 0) + (3 if per > 3 else 0)      # minutes de jeu -> vraies minutes (arrets de jeu, pauses)
def _reel_f(mn, per): return mn + (17 if per > 1 else 0)
def _suite(M, B, fin, per, mn, pas, bornes, reel):
    """B : les buts [(minute, tiers, « d » ou « e », buteur, passeurs)]. pas : un moment toutes les n minutes."""
    B.sort(key=lambda z: (z[1], z[0])); P = [(b[1], b[0], 1, b) for b in B]
    for i in range(int(mn // pas) + 1):
        x = float(i * pas); q = next((j + 1 for j, b in enumerate(bornes) if x < b), len(bornes) + 1)
        if (q, x) < (per, mn): P.append((q, x, 2, None))
    for j, b in enumerate(bornes):          # la pause : la fin d'une periode, puis le debut de la suivante
        if per > j + 1: P += [(j + 1, float(b), 2, None), (j + 2, float(b), 0, None)]
    P.append((max([per] + [b[1] for b in B]), max([mn] + [b[0] for b in B]), 3, None)); P.sort(key=lambda z: z[:3])
    t0 = M["t"]; r = reel(P[-1][1], P[-1][0]); k = 1.0 if fin or r < 6 else max(.7, min(1.8, (time.time() - t0) / 60.0 / r))
    sd = se = 0; J = {}; out = []
    for q, x, _o, b in P:
        t = t0 + 60 * k * reel(x, q)
        if b:
            out.append((t - 5, q, x, sd, se, J)); J = {i: list(v) for i, v in J.items()}
            if b[2] == "d": sd += 1
            else: se += 1
            if b[3]: J.setdefault(b[3], [0, 0])[0] += 1
            for i in b[4]: J.setdefault(i, [0, 0])[1] += 1
        out.append((t, q, x, sd, se, J))
    return out
def _hockey(M):
    g, dom, B = M["g"], M["a"]["dom"], []
    for b in g.get("goals") or []:
        x = _mmss(b.get("t"))
        if b.get("so") or x is None: continue
        q = max(1, int(b.get("per") or 1)); B.append(((q - 1) * 20 + x if q < 4 else 60 + x, q, "d" if b.get("eq") == dom else "e", str(b.get("id") or ""), [str(i) for i in b.get("aid") or [] if i]))
    fin = M["et"] == "fin"; per, mn = minute(g)
    if fin: per, mn = 3, 60.0
    return _suite(M, B, fin, per, mn, 2, (20, 40, 60), _reel_h)
def _minf(t):
    """« 45'+3' » -> (45, 3), « Mi-temps » -> (45, 0) ; None si ce n'est pas une minute."""
    z = re.match(r"^(\d+)'?(?:\s*\+\s*(\d+))?", "45" if str(t or "")[:2] == "Mi" else str(t or "")); return (int(z.group(1)), int(z.group(2) or 0)) if z else None
def _foot(M):
    m, B = M["f"], []; F = R._foot()
    for e in F.evs(m) if hasattr(F, "evs") else m.get("evd") or m.get("ev") or []:
        z = _minf(e.get("m"))
        if e.get("k") not in ("but", "pen", "csc") or not z or z[0] > 90: continue          # la prolongation ne compte pas dans ces paris
        c = e["k"] == "csc"; B.append((min(90, z[0]), 1 if z[0] <= 45 else 2, "d" if str(e.get("t")) == str(m["h"]) else "e", "" if c else str(e.get("p") or ""), [str(e["ap"])] if e.get("ap") and not c else []))
    fin = M["et"] == "fin"; z = _minf(m.get("clk")) or (0, 0); mn = 90 if fin else 95 if z[0] > 90 else 95 - max(1.0, 5 - .75 * z[1]) if z[0] == 90 else z[0]; per = 2 if mn > 45 or int(m.get("per") or 1) > 1 else 1
    return _suite(M, B, fin, per, float(mn), 3, (45,), _reel_f)
def _final(M):
    """Le score du moment, tel que les ligues le donnent : (domicile, exterieur). Tirs au but : le gagnant a un but de plus."""
    A, B = (M["A"], M["B"]) if M["s"] == "foot" else (M["B"], M["A"]); return (A.get("b"), B.get("b")) if A.get("b") is not None and B.get("b") is not None else (None, None)
def _moments(M):
    c = (M["lg"], M["id"]); z = _G.get(c); now = time.time(); m = M.get("f") or M.get("g") or {}; s = (_final(M), len(m.get("evd") or ()), len(m.get("ev") or ()), len(m.get("goals") or ()), M["et"])          # s : un but de plus, on recalcule tout de suite
    if z and now - z[0] < 6 and z[2] == s: return z[1]
    V = _foot(M) if M["s"] == "foot" else _hockey(M); x, y = _final(M)
    if x is not None and V and abs(V[-1][3] - x) + abs(V[-1][4] - y) > (1 if M["s"] != "foot" and int((M["g"].get("per") or 0)) > 4 else 0): V = [V[-1][:3] + (x, y) + V[-1][5:]]      # des buts manquent dans le detail : seulement le moment present, avec le vrai score
    _G[c] = (now, V, s)
    if len(_G) > 60:
        for x in sorted(_G, key=lambda x: _G[x][0])[:30]: _G.pop(x, None)
    return V

# ---------------- la chance d'un pari a un moment ----------------
def _fait(k, c, h): g, a = c; return g > 0 if k == "b" else a > 0 if k == "a" else (g + a > 1 if h else g > 1) if k == "2" else g + a > 0
def _encore(k, p0, n, f, bp):
    """Le % d'un pari pas encore passe : il lui reste la part f de ses chances. n : ce qu'il a deja (pour « 2 points ou + »)."""
    if k == "2" and bp is not None:
        l = -math.log(1 - min(.99, bp / 100.0)) * f; return 100 * (1 - math.exp(-l) * (1 if n else 1 + l))
    return 100 * (1 - (1 - min(.99, p0 / 100.0)) ** f)
def _suivi(M, pid, k, p0):
    """La chance d'un pari de hockey ou de foot a chaque moment du match."""
    h = M["s"] != "foot"; V = _moments(M); a = M["a"]; out = []
    if pid.startswith("eq:"):
        c = pid[3:]; dom = c == (a["dom"] if h else str(M["f"]["h"])); X = (a.get("xd"), a.get("xe")) if h else (M["A"].get("x"), M["B"].get("x"))
        if X[0] is None or X[1] is None: return [p0] * len(V)
        for _t, q, mn, sd, se, _J in V:
            f = (max(0.0, 65 - mn) if q > 3 else max(0.0, 60 - mn)) / 60.0 if h else max(0.0, 95 - mn) / 95.0; g, n = _score(X[0] * f, X[1] * f, sd, se)
            if h: g += n / 2; out.append(100 * (g if dom else 1 - g))
            else: e = max(0.0, 1 - g - n); out.append(100 * (n if k == "n" else (g if dom else e) + (n if k == "dc" else 0)))
        return out
    p, z = R.dans(M, pid); d = (z == "B") if h else (z == "A"); bp = (p or {}).get("point" if h else "but"); ser = h and (M["g"].get("gt") == 3 or a.get("gt") == 3); s = _sorti(M, pid)
    for _t, q, mn, sd, se, J in V:
        c = J.get(pid) or (0, 0); n = sum(c) if h else c[0]
        if _fait(k, c, h): out.append(100.0); continue
        f = reste(mn, (sd - se) * (1 if d else -1), q, ser) if h else max(0.0, 95 - mn) / 95.0; out.append(0.0 if s is not None and mn >= s else _encore(k, p0, n, f, bp))
    return out
def part(M, pid):
    """La part de ses chances qu'il reste a un joueur de hockey ou de foot : 1 au debut du match, 0 a la fin."""
    h = M["s"] != "foot"; _t, q, mn, sd, se, _J = _moments(M)[-1]; z = R.dans(M, pid)[1]; s = _sorti(M, pid)
    if s is not None and mn >= s: return 0.0
    return reste(mn, (sd - se) * (1 if z == "B" else -1), q, M["g"].get("gt") == 3 or M["a"].get("gt") == 3) if h else max(0.0, 95 - mn) / 95.0
def temps(M):
    """La part du match qu'il reste a jouer : 1 au debut, 0 a la fin."""
    if M["s"] == "nba":
        g = M["g"]; per = max(1, int(g.get("per") or 1)); t = str(g.get("clock") or ""); cr = _mmss(t) if ":" in t else float(t or 0) / 60.0
        return (min(5.0, cr or 0) if per > 4 else max(0.0, (4 - per) * 12 + min(12.0, cr or 0))) / 48.0
    _t, q, mn = _moments(M)[-1][:3]; return max(0.0, 95 - mn) / 95.0 if M["s"] == "foot" else (max(0.0, 65 - mn) if q > 3 else max(0.0, 60 - mn)) / 60.0
def _sorti(M, pid):
    """Foot : la minute ou ce joueur est sorti (il ne peut plus marquer). None s'il est encore la."""
    F = R._foot() if M["s"] == "foot" else None; z = getattr(F, "SORTIS", {}).get(M["id"]) if F is not None else None; return (z or {}).get(pid)
def _nba(M, pid, k, p0):
    """NBA : la feuille de match donne seulement les totaux, pas l'heure de chaque panier."""
    g, a = M["g"], M["a"]; per = max(1, int(g.get("per") or 1)); t = str(g.get("clock") or "")
    try: cr = _mmss(t) if ":" in t else float(t or 0) / 60.0
    except ValueError: cr = 0.0
    f = 0.0 if M["et"] == "fin" else (min(5.0, cr or 0) if per > 4 else max(0.0, (4 - per) * 12 + min(12.0, cr or 0))) / 48.0
    if pid.startswith("eq:"):
        d = int(g.get("sd") or 0) - int(g.get("se") or 0)
        if M["et"] == "fin": return 100.0 if (d > 0) == (pid[3:] == a["dom"]) else 0.0
        if a.get("pd") is None: return p0
        q = max(.5, min(99.5, float(a["pd"]))) / 100; b = a.get("k") or .14; v = math.log(q / (1 - q)) / b * f + d; v = max(1.0, min(99.0, 100 / (1 + math.exp(-b * v / math.sqrt(f + .008))))); return v if pid[3:] == a["dom"] else 100 - v
    z = re.match(r"^([bap2])(\d{1,2})$", k); p, _c = R.dans(M, pid)
    if not z: return p0
    i = "bap2".index(z.group(1)); n = int(z.group(2)) - int(((g.get("j") or {}).get(pid) or [0] * 5)[(2, 3, 1, 4)[i]] or 0)
    if n <= 0: return 100.0
    if M["et"] == "fin": return 0.0
    mu = (p or {}).get("mu"); return max(0.0, min(99.9, R.H["nba_pct"](dict(p, mu=[x * f for x in mu], bas=.001), z.group(1) + str(n)))) if mu else p0

# ---------------- ce que la page demande ----------------
def _match(lg, mid, I):
    s = lg if lg in HOCKEY or lg == "nba" else "foot"
    if s == "foot":
        F = R._foot(); m = F.E[lg].m.get(mid) if F is not None and lg in F.E else None; return R._norm_foot(lg, m) if m else None
    if s not in I: I[s] = {M["id"]: M for M in R._tous_hockey(s)} if R._pret(s) else {}
    return I[s].get(mid)
def etat(M, pid, k, p0):
    """{e : « » pas commence, « L » en cours, « F » fini ; p : la chance ; r : g passe, p rate, r rembourse ; h : la chance a chaque moment ; so : sorti du terrain}"""
    if M["et"] == "rep": return {"e": "F", "p": 100, "r": "r"}
    if M["et"] == "pre": return {"e": "", "p": p0}
    if M["s"] != "foot" and not M.get("g"): return None          # fini sans nouvelles du match : le controle officiel dira
    e = "F" if M["et"] == "fin" else "L"; o = {"e": e}; eq = pid.startswith("eq:")
    if M["s"] == "nba":
        if not eq and not M["g"].get("j"): return None          # la feuille des joueurs n'est pas encore lue
        v = _nba(M, pid, k, p0)
    else:
        if M["s"] == "foot" and e == "F" and (M["f"].get("ap") or M["f"].get("tab")) and eq: return {"e": e, "p": p0}          # coupe : le resultat apres 90 minutes viendra du controle officiel
        V = _suivi(M, pid, k, p0); v = V[-1]
        if e == "F" and eq:
            x, y = _final(M)
            if x is None: return None
            c = pid[3:] == (M["a"]["dom"] if M["s"] != "foot" else str(M["f"]["h"])); v = V[-1] = 100.0 if (x == y and k in ("n", "dc")) or (k != "n" and x != y and (x > y) == c) else 0.0
        if len(V) > 1: o["h"] = [round(x, 1) for x in V]
    if v >= 100: o.update(p=100, r="g")
    elif e == "F":
        p, _c = (None, None) if eq else R.dans(M, pid); j = (M.get("g") or {}).get("j") or {}
        o.update(p=0, r="r" if p is not None and (p.get("jou") == 0 or p.get("off") == -1 or (M["s"] == "nba" and pid not in j)) else "p")
    else:
        o["p"] = round(max(0.0, min(99.9, v)), 2)
        if not eq and _sorti(M, pid) is not None: o["so"] = 1
    return o
def direct(b):
    """POST /api/direct : k = [« ligue|jour|match|joueur|pari|% au depart »]. -> r : l'etat de chaque pari ; g : les moments de chaque match."""
    out, G, I = {}, {}, {}
    if R is None: return {"ok": False}
    for x in (b.get("k") if isinstance(b.get("k"), list) else [])[:80]:
        z = str(x)[:110].split("|")
        if len(z) != 6 or not re.match(r"^[a-z0-9]{2,8}$", z[0]) or not re.match(r"^[\w:\-]{1,24}$", z[3]) or not re.match(r"^[a-z0-9.]{1,5}$", z[4]): continue
        try: p0 = max(.5, min(99.0, float(z[5])))
        except ValueError: continue
        try:
            if z[0] == "tennis":
                if TEN is not None and TEN.pid_ok(z[3], z[4]): out["|".join(z[:5])] = TEN.en_jeu(z[2], z[3], z[4], p0)
                continue
            M = _match(z[0], z[2], I)
            if M is None: continue
            o = etat(M, z[3], z[4], p0)
            if o is None: continue
            out["|".join(z[:5])] = o
            if o.get("h"): G[z[0] + "|" + z[2]] = [int(v[0]) for v in _moments(M)]
        except Exception as e: print("direct KO", z[0], z[2], z[4], type(e).__name__, str(e)[:80])
    return {"ok": True, "t": int(time.time()), "r": out, "g": G}

JS = r'''
/* ===== j'arrete mon ticket ou pas ? ===== */
/* AX : l'etat de chaque pari, lu sur le serveur (tous les sports) ; g : les moments de chaque match. AXO : le prix propose, par ticket (jamais garde) */
var AX={t:0,a:0,r:{},g:{}},AXC={},AXO={},AXG='';
/* un pari que cette page ne voit pas (un autre sport, une autre ligue) */
function axVoit(x){var d=AX.r[x.id];return d&&d.e&&Date.now()-AX.t<6e5?{p:d.p,e:d.e,r:d.r,so:d.so}:null;}
function axNeuf(){return Date.now()-AX.t<60000;}
/* foot : ce joueur est sorti du terrain, il ne marquera plus */
function axSort(x){var d=AX.r[x.id];return !!(d&&d.so&&!d.r&&Date.now()-AX.t<6e5);}
/* les paris dont le match a commence ce soir ; ceux d'hier sont deja juges */
function axLit(){var now=Date.now(),K=[],vu={};if(AX.a||now-AX.t<15000||document.hidden)return;(NV.v==='recu'&&EVR?[EVR]:PNT).forEach(function(T){if(T.L.some(function(x){return x.r==='p';}))return;T.L.forEach(function(x){var t=Date.parse(x.u||'');if(vu[x.id]||!(t<=now)||now-t>252e5||K.length>=80)return;vu[x.id]=1;K.push(x.id+'|'+x.p);});});
if(!K.length)return;AX.a=1;api('/api/direct',{k:K}).then(function(d){AX.a=0;AX.t=Date.now();if(!d||!d.ok)return;AX.r=d.r||{};AX.g=d.g||{};AXC={};if(NV.v==='ticket'&&PNV==='t'||NV.v==='recu')prRe();baAx();},function(){AX.a=0;AX.t=Date.now();baAx();});}
/* le ticket est en jeu : un match a commence, rien n'est rate, tout n'est pas passe */
function axJeu(T,e){return !e.r&&(e.l||e.ok>0||T.L.some(function(x){return !x.r&&Date.parse(x.u||'')<=Date.now();}));}
/* on connait l'etat de tous les paris commences ? (sinon le juste prix serait faux) */
function axSur(T,e){return T.L.every(function(x,i){return x.r||e.W[i].e||!(Date.parse(x.u||'')<=Date.now())||(AX.r[x.id]&&axNeuf());});}
/* ce que rapporte le ticket */
function axGain(T,e){return T.m*e.c;}
/* le vrai ticket rapporte autre chose : c'est sa cote qui change, ou sa mise si l'ecart est trop grand */
function axPose(T,v){var e=pnEtat(T),q=v/(T.m*e.c),c=v/T.m*pnCx(T.L)/pnTot(T.L,e.W).c;if(q>.6&&q<1.7&&c>1.005)T.ct=Math.round(c*1000)/1000;else T.m=Math.max(.01,Math.round(100*v/e.c)/100);pnMetT();}
/* sur le ticket ferme */
function axTag(T,e){return axJeu(T,e)&&(axSur(T,e)||!axNeuf())?'<span class="ax-i">J’arrête ou pas ?</span>':'';}
function axPas(v,s){var p=v<5?.1:(v<20?.5:(v<100?1:5)),n=s>0?Math.floor(v/p+1e-6)+1:Math.ceil(v/p-1e-6)-1;return Math.max(.1,Math.round(n*p*100)/100);}
function axTx(v){return v?(v%1?v.toFixed(2):String(v)).replace('.',','):'';}
function axOf(i){var z=AXO[i];return z&&Date.now()-z.t<180000?z.v:0;}
/* le verdict : [sa couleur, son texte] */
function axVd(o,j,vieux){if(!(o>0))return ['',vieux?'<b>Leur prix a dû changer</b><p>Remets-le : en plein match, il bouge tout le temps.</p>':'<b>Quel est leur prix ?</b><p>'+(j>=.1?'Mets-le au-dessus. À partir de '+pnEu(j)+', il est bon.':'Le juste prix est presque à zéro : tout ce qu’on te donne est bon.')+'</p>'];
var r=o/Math.max(j,.01);return r>=1.6?['c','<b>Très haut</b><p>C’est bien plus que le juste prix. Vérifie ce que ton ticket rapporte, juste en dessous.</p>']:(r>=1.005?['d','<b>Bon prix</b><p>C’est au-dessus du juste prix.</p>']:(r>=.995?['d','<b>Bon prix</b><p>C’est le juste prix.</p>']:(r>=.93?['c','<b>Correct</b><p>C’est presque le juste prix.</p>']:['b','<b>Trop bas</b><p>Tu laisserais '+pnEu(Math.round((j-o)*100)/100)+' au site de paris.</p>'])));}
/* la chance du ticket a chaque moment : [[heure, chance]], et les paris passes : [[heure, chance, la place du pari]] */
function axPts(T,e){var z=AXC[T.i],now=Date.now()/1000;if(!z)z=AXC[T.i]=axPts0(T,e)||{};return z.P?{P:z.P.concat([[Math.max(now,z.P[z.P.length-1][0]+1),e.p]]),F:z.F}:null;}
function axPts0(T,e){var L=T.L,C=[],H={},P=[],F=[],ko=0,now=Date.now()/1000;L.forEach(function(x,i){var d=AX.r[x.id],g=AX.g[x.lg+'|'+x.mid];if(d&&d.h&&g&&g.length===d.h.length){C[i]=[g,d.h];g.forEach(function(t){if(t<now)H[t]=1;});}else if(d&&d.e||e.W[i].e==='L')ko=1;});
var X=Object.keys(H).map(Number).sort(function(a,b){return a-b;});if(ko||X.length<6)return null;
X.forEach(function(t){var W=L.map(function(x,i){var c=C[i],g,h,k,v;if(x.r==='r'||e.W[i].r==='r')return {p:100,r:'r'};if(!c)return {p:x.r==='g'?100:x.p,r:x.r||''};g=c[0];h=c[1];if(t<=g[0])return {p:x.p};for(k=1;k<g.length&&g[k]<=t;k++);v=k>=g.length?h[k-1]:h[k-1]+(h[k]-h[k-1])*(t-g[k-1])/Math.max(1,g[k]-g[k-1]);if(v>=99.95&&!F[i])F[i]=t;return {p:v,r:v>=99.95?'g':''};});P.push([t,pnTot(L,W).p]);});
return {P:P,F:F.map(function(t,i){return t&&P.filter(function(z){return z[0]===t;}).map(function(z){return [t,z[1],i];})[0];}).filter(Boolean)};}
function axHr(t){return new Date(t*1000).toLocaleTimeString('fr-FR',{hour:'2-digit',minute:'2-digit'});}
function axCourbe(T,e){var Z=axPts(T,e);if(!Z)return '';var P=Z.P,a=P[0][0],b=P[P.length-1][0],m=0,d='',n=P.length-1;P.forEach(function(z){m=Math.max(m,z[1]);});if(!(m>0)||b-a<240)return '';m*=1.12;
var x=function(t){return 100*(t-a)/(b-a);},y=function(p){return 100-100*p/m;};P.forEach(function(z,i){d+=(i?'L':'M')+(3*x(z[0])).toFixed(1)+' '+y(z[1]).toFixed(1);});
var o=[],V=Z.F.sort(function(p,q){return p[0]-q[0];}).slice(-6).map(function(z){var X=Math.max(6,Math.min(94,x(z[0]))),Y=y(z[1]),k=0;while(o.some(function(q){return Math.abs(q[0]-X)<12&&Math.abs(q[1]-Y)<30;})&&k++<3)Y=Y>50?Y-32:Y+32;o.push([X,Y]);return '<span class="ax-m" style="left:'+X.toFixed(1)+'%;top:'+Y.toFixed(1)+'%">'+pnTete(T.L[z[2]])+'</span>';}).join('');
return '<div class="ax-g" role="img" aria-label="'+esc('La chance du ticket : '+pnPc(P[0][1])+' % à '+axHr(a)+', '+pnPc(P[n][1])+' % maintenant')+'"><svg viewBox="0 0 300 100" preserveAspectRatio="none" aria-hidden="true"><path class="ax-a" d="'+d+'L300 100L0 100Z"/><path class="ax-b" d="M0 100H300"/><path class="ax-c" d="'+d+'"/></svg>'+V+'<i class="ax-n" style="top:'+y(P[n][1]).toFixed(1)+'%"></i></div><div class="ax-x" aria-hidden="true"><span>Au début : '+pnPh(P[0][1])+' %</span><span>Maintenant</span></div>';}
/* le bloc, en haut d'un ticket ouvert (ouv) */
function axHtml(T,e,ouv){if(!axJeu(T,e))return '';if(!ouv)return '<i hidden data-axl="1"></i>';var i=esc(T.i),h='<section class="ax"><h3>J’arrête ou pas ?</h3>';if(!axSur(T,e))return axNeuf()?'':h+'<p class="mg">Je regarde où en sont tes matchs…</p></section>';
var ga=axGain(T,e),j=ga*e.p,o=axOf(T.i),v=axVd(o,j,AXO[T.i]&&!o),so=T.L.filter(function(x,k){return e.W[k].so&&!e.W[k].r;}),av=T.L.some(function(x,k){return !x.r&&!e.W[k].e&&!(AX.r[x.id]&&AX.r[x.id].e);});
return h+'<p class="mg">On te propose de l’argent pour arrêter ton ticket ? Regarde si le prix est bon.</p>'+axCourbe(T,e)+'<div class="ax-2"><div><small>Ta chance</small><b data-axc="'+i+'">'+pnPh(e.p)+'&nbsp;%</b></div><div><small>Le juste prix</small><b data-axj="'+i+'">'+pnEu(Math.round(j*100)/100)+'</b></div></div>'+
so.map(function(x){return '<p class="ax-so"><b>'+esc(x.n)+'</b> est sorti du terrain.</p>';}).join('')+
'<div class="ax-o"><span><b>Leur prix</b><small>mets-le ici</small></span><span class="px-c"><button data-axm="-1" data-axi="'+i+'" aria-label="Baisser le prix proposé">&minus;</button><label><input data-garde="1" data-axof="'+i+'" inputmode="decimal" autocomplete="off" enterkeyhint="done" placeholder="?" aria-label="Le prix proposé, en euros" value="'+axTx(o)+'">€</label><button data-axm="1" data-axi="'+i+'" aria-label="Monter le prix proposé">+</button></span></div>'+
'<div class="px-v '+v[0]+'" data-axv="'+i+'" aria-live="polite">'+v[1]+'</div>'+
(AXG===T.i?'<p class="ax-ga"><label>Si tout passe, je touche <input data-garde="1" data-axga="'+i+'" inputmode="decimal" autocomplete="off" enterkeyhint="done" aria-label="Ce que ton ticket rapporte, en euros" value="'+axTx(Math.round(ga*100)/100)+'"> €</label></p>':
'<p class="mg ax-ga">Si tout passe, tu touches '+pnEu(Math.round(ga*100)/100)+'. <button class="px-r" data-axg="'+i+'">Ce n’est pas ça ?</button></p>')+(av?'<p class="mg">D’autres matchs de ton ticket n’ont pas commencé : leur prix sera souvent plus bas.</p>':'')+'</section>';}
/* un champ de ce bloc est ouvert : on ne redessine pas la page sous le clavier (vPose), on met seulement les nombres a jour */
function axTape(){var a=document.activeElement;return a&&a.getAttribute&&(a.getAttribute('data-axof')||a.getAttribute('data-axga'))||'';}
function axT(i){return PNT.filter(function(T){return T.i===i;})[0];}
/* apres un nouveau dessin : le champ montre le prix garde (vide au bout de 3 minutes) */
function axVal(){[].forEach.call(document.querySelectorAll('[data-axof]'),function(f){var v=axTx(axOf(f.getAttribute('data-axof')));if(f!==document.activeElement&&f.value!==v)f.value=v;});}
/* le prix a change : seuls le verdict et les deux nombres bougent */
function axMaj(k){var i=k||axTape(),T=axT(i),q=function(a){return document.querySelector('['+a+'="'+i+'"]');},d=q('data-axv'),e,v,j,o;if(!T||!d)return;e=pnEtat(T);if(!axSur(T,e))return;j=axGain(T,e)*e.p;v=axVd(axOf(i),j,0);if(d.className!=='px-v '+v[0])d.className='px-v '+v[0];v=typo(v[1]);if(d._h!==v){d._h=v;d.innerHTML=v;}
if((o=q('data-axc')))o.innerHTML=pnPh(e.p)+'&nbsp;%';if((o=q('data-axj')))o.innerHTML=pnEu(Math.round(j*100)/100);}
document.addEventListener('click',function(e){var t=e.target,b,i,T,E,v,f;if(!t||!t.closest)return;
if((b=t.closest('[data-axm]'))){i=b.getAttribute('data-axi');T=axT(i);if(!T)return;E=pnEtat(T);v=axOf(i);v=v?axPas(v,+b.getAttribute('data-axm')):Math.max(.1,axPas(axGain(T,E)*E.p+.001,-1));AXO[i]={v:v,t:Date.now()};f=document.querySelector('[data-axof="'+i+'"]');if(f)f.value=axTx(v);axMaj(i);}
else if((b=t.closest('[data-axg]'))){AXG=b.getAttribute('data-axg');prRe();f=document.querySelector('[data-axga]');if(f){f.focus();try{f.select();}catch(er){}}}
else return;e.stopPropagation();e.preventDefault();},true);
document.addEventListener('input',function(e){var i=e.target&&e.target.getAttribute&&e.target.getAttribute('data-axof'),v;if(!i)return;v=caNb(e.target.value);if(v>0&&v<1e6)AXO[i]={v:v,t:Date.now()};else delete AXO[i];axMaj(i);});
document.addEventListener('focusin',function(e){var t=e.target;if(t&&t.hasAttribute&&t.hasAttribute('data-axof'))setTimeout(function(){try{t.select();}catch(er){}},0);});
document.addEventListener('focusout',function(e){var t=e.target,i,T,v;if(!t||!t.getAttribute)return;if((i=t.getAttribute('data-axga'))){T=axT(i);v=caNb(t.value);if(T&&v>0&&v<1e7&&Math.abs(v-axGain(T,pnEtat(T)))>.006)axPose(T,v);AXG='';setTimeout(prRe,0);}});
/* un ticket s'ouvre : on y met le bloc (la courbe n'est calculee que pour les tickets ouverts) */
document.addEventListener('toggle',function(e){var d=e.target;if(d&&d.open&&d.querySelector&&d.querySelector('[data-axl]')){PRO_D[d.getAttribute('data-pli')]=1;prRe();}},true);
document.addEventListener('keydown',function(e){var t=e.target;if(e.key==='Enter'&&t&&t.hasAttribute&&(t.hasAttribute('data-axof')||t.hasAttribute('data-axga')))t.blur();});
'''

CSS = r'''
/* ---------- j'arrete mon ticket ou pas ? ---------- */
.ax{margin:14px 0 18px;padding:15px 14px 14px;border-radius:18px;background:var(--panel2)}.ax h3{margin:0;font:900 27px/1 var(--ft);text-transform:uppercase}.ax>.mg{margin:7px 0 0}
.ax-g{position:relative;height:128px;margin:20px 9px 0}.ax-g svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}.ax-g path{fill:none;vector-effect:non-scaling-stroke}.ax-c{stroke:var(--acc);stroke-width:3;stroke-linejoin:round}.ax-g .ax-a{fill:var(--acc);opacity:.13}.ax-b{stroke:#0f1b2d55;stroke-width:1}
.ax-n{position:absolute;left:100%;width:17px;height:17px;margin:-8.5px 0 0 -8.5px;border:3px solid #fff;border-radius:50%;background:var(--acc);box-shadow:0 1px 4px #0f1b2d66}.ax-m{position:absolute;width:0;height:0}.ax-m .x-av{position:absolute;left:-18px;top:-18px;width:36px;height:36px;box-shadow:0 0 0 2px #fff,0 0 0 5px var(--ok)}
.ax-x{display:flex;justify-content:space-between;margin:9px 0 0;font-size:16px;color:var(--muted)}
.ax-2{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:14px}.ax-2>div{padding:11px 8px 12px;border-radius:14px;background:#fff;text-align:center}.ax-2 small{display:block;font-size:16px;color:var(--muted)}.ax-2 b{display:block;margin-top:5px;font:900 34px/1 var(--ft);white-space:nowrap}
.ax-o{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:8px;padding:9px 9px 9px 14px;border-radius:14px;background:#fff}.ax-o>span:first-child b{display:block;font-size:18px;line-height:1.2}.ax-o small{display:block;font-size:16px;color:var(--muted)}.ax-o .px-c{margin:0;gap:4px}.ax-o .px-c button{background:var(--panel2)}.ax-o label{display:flex;align-items:center;font-size:19px;font-weight:700}.ax-o .px-c input{width:64px;font-size:27px}
.ax .px-v:not(.a):not(.b):not(.c):not(.d){background:#fff}.ax-so{margin:10px 2px 0;font-size:17px;line-height:1.35;color:#96101a}.ax-ga{margin:12px 0 0!important}.ax-ga input{width:96px;height:46px;padding:0;border:0;border-bottom:2px solid var(--fg);border-radius:0;background:none;color:var(--fg);font:900 25px/1 var(--ft);text-align:center}.ax p.ax-ga label{font-size:17px}
.ax-i{display:inline-block;margin-top:8px;padding:5px 12px 6px;border-radius:10px;background:var(--jau);color:var(--enc);font-size:17px;font-weight:700;line-height:1.2}details[open]>summary .ax-i{display:none}
@media (max-width:389px){.ax{padding:14px 11px 12px}.ax-2 b{font-size:30px}.ax-o{padding-left:11px;gap:4px}.ax-o>span:first-child b{font-size:17px}.ax-o .px-c{gap:2px}.ax-o .px-c button{width:42px}.ax-o .px-c input{width:58px;font-size:25px}}
'''
