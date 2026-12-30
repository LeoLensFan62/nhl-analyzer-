# -*- coding: utf-8 -*-
"""TENNIS : le calcul (sans rien lire sur internet).
1) Forces : pour chaque joueur une force et une incertitude, en general et par surface (dur, terre, gazon). Chaque match termine les corrige :
   la victoire compte, et la part de jeux gagnes aussi (6-1 6-2 en dit plus que 7-6 7-6). Un joueur qu'on connait mal bouge vite.
2) chance() : la chance de gagner. Force sur la surface du match, melangee au classement mondial quand on connait mal le joueur, et les jours de repos.
   Regle sur 2021-2024, controle sur 2025-2026 (matchs jamais vus) : le vainqueur est trouve dans 65 % des matchs d'hommes et 66 % des matchs de femmes.
3) paris() : a partir de cette chance, les sets et les jeux. Un match = une suite de sets, un set = une suite de jeux de service ; la forme du jour
   est la meme pour tous les sets (quand on gagne le 1er, on a plus de chances de gagner le 2e). Marche aussi en plein match."""
import math
VER = 1
SURF = "dtg"; NOM_SURF = {"d": "dur", "t": "terre battue", "g": "gazon"}
GH = ((-2.8569700, .0112574), (-1.3556262, .2220759), (0., .5333333), (1.3556262, .2220759), (2.8569700, .0112574))      # la forme du jour, en 5 cas
SD = {("m", 3): 1.15, ("m", 5): .85, ("w", 3): 1.3}      # importance de la forme du jour
SERV = {"m": {"d": 1.4, "t": 1.2, "g": 1.6}, "w": {"d": .6, "t": .2, "g": 1.}}      # niveau de service (1,4 : 80 % de jeux de service gagnes)
def lg(x): return 1 / (1 + math.exp(-max(-30., min(30., x))))
def lo(p): p = max(1e-9, min(1 - 1e-9, p)); return math.log(p / (1 - p))

# ------------------------------------------------------------------ les forces
class Forces:
    def __init__(s, R): s.R = R; s.J = {}; s.n = 0      # R : les reglages {"m": {...}, "w": {...}} ; J : {joueur: [force, incertitude, jour, [ecart dur, terre, gazon], [leur incertitude], matchs]}
    def _j(s, P, i, t, qu, pts=None):
        a = s.J.get(i)
        if a is None:
            m, v = (P["mq"], P["vq"]) if qu else (P["m0"], P["v0"])
            if pts is not None and P.get("dep"): m, v = P["ra"] + P["rb"] * math.log(max(0, pts) + 10), P["dep"]      # premier match connu : on part de son classement (femmes)
            a = s.J[i] = [m, v, t, [0., 0., 0.], [P["u0"]] * 3, 0]; return a
        dt = t - a[2]
        if dt > 0: a[1] = min(1.5, a[1] + P["q"] * min(dt, 400)); a[4] = [min(P["u0"] * 1.5, x + P["qs"] * min(dt, 400)) for x in a[4]]; a[2] = t
        return a
    def apprend(s, g, i, j, t, su, w, gi, gj, abandon=0, cinq=0, qu=0, pi=None, pj=None):
        """Un match termine : i contre j, w = 1 si i gagne, gi et gj = jeux gagnes, t = jours (heure Unix / 86400), su = 0 dur, 1 terre, 2 gazon ; pi, pj : leurs points au classement."""
        P = s.R[g]; A = s._j(P, i, t, qu, pi); B = s._j(P, j, t, qu, pj); va, ua, vb, ub = A[1], A[4][su], B[1], B[4][su]; D = A[0] + A[3][su] - B[0] - B[3][su]; V = va + ua + vb + ub; f = P["bo5"] if cinq else 1.
        G = gi + gj; e = p = 0.
        if G >= 6: r = max(.02, P["sg"] ** 2 / G / P["kp"] ** 2); p += 1 / r; e += ((gi - gj) / G / P["kp"] - D) / r
        pw = lg(D * f); h = P["la"] * (P["ret"] if abandon else 1.); p += h * pw * (1 - pw) * f * f; e += h * (w - pw) * f
        S = 1 / (1 / V + p); d = S * e; c = (V - S) / V / V
        A[0] += va / V * d; A[3][su] += ua / V * d; B[0] -= vb / V * d; B[3][su] -= ub / V * d
        A[1] = va - va * va * c; A[4][su] = ua - ua * ua * c; B[1] = vb - vb * vb * c; B[4][su] = ub - ub * ub * c; A[5] += 1; B[5] += 1; s.n += 1
    def force(s, g, i, t, su, pts=None):
        """(force sur cette surface, incertitude, matchs connus) ; pts : ses points au classement mondial (None : pas classe)"""
        P = s.R[g]; a = s.J.get(i)
        if a is None: m, v, n = P["mq"], P["v0"] + P["u0"], 0
        else: dt = max(0., min(400., t - a[2])); m, v, n = a[0] + a[3][su], min(1.5, a[1] + P["q"] * dt) + min(P["u0"] * 1.5, a[4][su] + P["qs"] * dt), a[5]
        if pts is not None: r = P["ra"] + P["rb"] * math.log(max(0, pts) + 10); k = v / (v + P["rs"]); m, v = m * (1 - k) + r * k, v * (1 - k)
        return m, v, n
    def chance(s, g, i, j, t, su, cinq=0, pi=None, pj=None, ri=30., rj=30.):
        """La chance (0 a 1) que i batte j. ri, rj : jours depuis leur dernier match (30 au plus)."""
        P = s.R[g]; a, va, na = s.force(g, i, t, su, pi); b, vb, nb = s.force(g, j, t, su, pj)
        return lg(P["ech"] * P["al"] * (P["bo5"] if cinq else 1.) * (a - b) / math.sqrt(1 + P["inc"] * (va + vb)) + P["rep"] * (math.log1p(min(30., max(0., ri))) - math.log1p(min(30., max(0., rj)))))

    def parts(s, g, i, j, t, su, cinq=0, pi=None, pj=None, ri=30., rj=30.):
        """D'ou vient la chance : [niveau general et classement, surface, repos], en logit (leur somme donne chance())."""
        P = s.R[g]; X = []; V = 0.
        for q, pts in ((i, pi), (j, pj)):
            m, v, _n = s.force(g, q, t, su); a = s.J.get(q); e = a[3][su] if a else 0.; k = r = 0.
            if pts is not None: r = P["ra"] + P["rb"] * math.log(max(0, pts) + 10); k = v / (v + P["rs"])
            X.append(((m - e) * (1 - k) + r * k, e * (1 - k))); V += v * (1 - k)
        c = P["ech"] * P["al"] * (P["bo5"] if cinq else 1.) / math.sqrt(1 + P["inc"] * V); l = lambda x: math.log1p(min(30., max(0., x)))
        return [c * (X[0][0] - X[1][0]), c * (X[0][1] - X[1][1]), P["rep"] * (l(ri) - l(rj))]
    def par_rang(s, g, pi, pj, cinq=0):
        """Ce que dirait le classement mondial tout seul (0 a 1)."""
        P = s.R[g]; return lg(P.get("rg", .62) * P["rb"] * (P["bo5"] if cinq else 1.) * (math.log(max(0, pi) + 10) - math.log(max(0, pj) + 10)))

# ------------------------------------------------------------------ un set
def _jd(h1, h2): return lg(.55 * (lo(h1) - lo(h2)))      # le jeu decisif, a 6-6
def fin_set(h1, h2, a=0, b=0, sv=None):
    """{(jeux 1, jeux 2): chance} de la fin du set depuis a-b. h1, h2 : chance de gagner son jeu de service. sv : 1 si le joueur 1 sert, 0 sinon, None : on ne sait pas (moyenne des deux)."""
    if sv is None:
        x = fin_set(h1, h2, a, b, 1); y = fin_set(h1, h2, a, b, 0); return {k: (x.get(k, 0) + y.get(k, 0)) / 2 for k in set(x) | set(y)}
    P = {(a, b, sv): 1.}; R = {}
    while P:
        N = {}
        for (i, j, s), p in P.items():
            if (i >= 6 or j >= 6) and abs(i - j) >= 2 or i >= 7 or j >= 7: R[(i, j)] = R.get((i, j), 0) + p; continue
            if i == 6 and j == 6: t = _jd(h1, h2); R[(7, 6)] = R.get((7, 6), 0) + p * t; R[(6, 7)] = R.get((6, 7), 0) + p * (1 - t); continue
            w = h1 if s else 1 - h2
            for k, q in (((i + 1, j, 1 - s), w), ((i, j + 1, 1 - s), 1 - w)): N[k] = N.get(k, 0) + p * q
        P = N
    return R
PAS, BORD = .25, 5.      # la chance de gagner un set (en logit), de 0,25 en 0,25
_T = {}
def _ligne(H, k):
    """Pour un niveau de service H et une chance de set lg(k x 0,25) : (ecart de service d, [[chance que le set dure n jeux et soit gagne par 1], [... par 2]] pour n = 6 a 13)"""
    z = _T.get((H, k))
    if z is None:
        c = lg(k * PAS); lo_, hi = -9., 9.
        for _ in range(26):
            m = (lo_ + hi) / 2; p = sum(v for (i, j), v in fin_set(lg(H + m / 2), lg(H - m / 2)).items() if i > j)
            if p < c: lo_ = m
            else: hi = m
        d = (lo_ + hi) / 2; L = ([0.] * 8, [0.] * 8)
        for (i, j), v in fin_set(lg(H + d / 2), lg(H - d / 2)).items(): L[0 if i > j else 1][i + j - 6] += v
        z = _T[(H, k)] = (d, L)
    return z
def _set(H, x):
    """Le set moyen quand la chance de le gagner vaut lg(x) : (d, longueurs si gagne, longueurs si perdu)"""
    y = max(-BORD, min(BORD - 1e-6, x)) / PAS; k = math.floor(y); f = y - k; (d0, A), (d1, B) = _ligne(H, k), _ligne(H, k + 1)
    return d0 + (d1 - d0) * f, [a * (1 - f) + b * f for a, b in zip(A[0], B[0])], [a * (1 - f) + b * f for a, b in zip(A[1], B[1])]

# ------------------------------------------------------------------ un match
def _arbre(s, bo, a=0, b=0):
    """Chances de finir sur chaque score en sets, chaque set gagne avec la chance s : {(sets 1, sets 2): p}"""
    N = (bo + 1) // 2; P = {(a, b): 1.}; R = {}
    while P:
        Q = {}
        for (i, j), p in P.items():
            if i == N or j == N: R[(i, j)] = R.get((i, j), 0) + p; continue
            Q[(i + 1, j)] = Q.get((i + 1, j), 0) + p * s; Q[(i, j + 1)] = Q.get((i, j + 1), 0) + p * (1 - s)
        P = Q
    return R
def gagne(mu, sd, bo): N = (bo + 1) // 2; return sum(w * sum(p for (i, _j), p in _arbre(lg(mu + sd * x), bo).items() if i == N) for x, w in GH)
_MU = {}
def mu_de(p, sd, bo):
    """La force « par set » qui donne cette chance de gagner le match."""
    k = (round(p, 3), sd, bo); m = _MU.get(k)
    if m is None:
        a, b = -9., 9.
        for _ in range(30):
            m = (a + b) / 2
            if gagne(m, sd, bo) < k[0]: a = m
            else: b = m
        if len(_MU) > 4000: _MU.clear()
        m = _MU[k] = (a + b) / 2
    return m
def fini(a, b): return (a >= 6 or b >= 6) and abs(a - b) >= 2 or a >= 7 or b >= 7
def lit(J):
    """[[jeux 1, jeux 2]...] -> (sets 1, sets 2, le set en cours ou None, jeux deja joues, sets finis)"""
    s = [0, 0]; g = 0; c = None; F = []
    for a, b in J or []:
        if fini(a, b): s[0 if a > b else 1] += 1; g += a + b; F.append((a, b))
        elif c is None: c = (a, b)
    return s[0], s[1], c, g, F
def paris(p, g, su, bo=3, J=None, lignes=None):
    """Toutes les chances d'un match (en %, joueur 1 puis joueur 2), a partir de la chance p du joueur 1 AVANT le match.
    J : le score, si le match a commence. -> {v: gagne, t1: gagne au moins un set, t0: gagne sans perdre un set, tu: gagne le 1er set, td: set decisif, j: [jeux attendus], g: {ligne: chance qu'il y ait PLUS de jeux}}"""
    H = SERV[g][su]; sd = SD[(g, bo)]; mu = mu_de(p, sd, bo); N = (bo + 1) // 2; a0, b0, c, deja, F = lit(J); fin = max(a0, b0) >= N
    v = [0., 0.]; t1 = [0., 0.]; t0 = [0., 0.]; tu = [0., 0.]; td = W = 0.; D = {}
    for x, w in GH:
        s = lg(mu + sd * x)
        for a, b in F: w *= s if a > b else 1 - s      # ce que les sets deja joues disent de la forme du jour
        d, G1, G2 = _set(H, mu + sd * x); E = {(a0, b0): {0: 1.}}
        if c and not fin:      # le set en cours part de son score ; ce score dit aussi quelque chose de la forme du jour
            h1, h2 = lg(H + d / 2), lg(H - d / 2); r = (h1 + 1 - h2) / 2; w *= r ** c[0] * (1 - r) ** c[1]; Z = fin_set(h1, h2, c[0], c[1]); q = sum(y for (i, j), y in Z.items() if i > j); X = {}; Y = {}
            for (i, j), y in Z.items(): M = X if i > j else Y; M[i + j] = M.get(i + j, 0) + y
            E = {(a0 + 1, b0): X, (a0, b0 + 1): Y}
        else: q = s
        W += w; R = {}
        if not F: tu[0] += w * q; tu[1] += w * (1 - q)
        while E:
            Q = {}
            for (i, j), M in E.items():
                if i == N or j == N: R[(i, j)] = M; continue
                for k, L in (((i + 1, j), G1), ((i, j + 1), G2)):
                    T = Q.setdefault(k, {})
                    for n, y in M.items():
                        for l in range(8):
                            if L[l]: T[n + 6 + l] = T.get(n + 6 + l, 0) + y * L[l]
            E = Q
        for (i, j), M in R.items():
            y = w * sum(M.values()); k = 0 if i == N else 1; v[k] += y
            if i: t1[0] += y
            if j: t1[1] += y
            if not (j if k == 0 else i): t0[k] += y
            if i + j == bo: td += y
            for n, z in M.items(): D[n] = D.get(n, 0) + w * z
    pc = lambda L: [100 * z / W for z in L]
    if F: tu = [100., 0.] if F[0][0] > F[0][1] else [0., 100.]
    else: tu = pc(tu)
    m = deja + sum(n * y for n, y in D.items()) / W; o = {"v": pc(v), "t1": pc(t1), "t0": pc(t0), "tu": tu, "td": 100 * td / W, "j": m}
    o["g"] = {l: 100 * sum(y for n, y in D.items() if deja + n > l) / W for l in (lignes if lignes is not None else lignes_de(m))}
    return o
def lignes_de(m, n=3, pas=2):
    """Les lignes proposees autour du nombre de jeux attendu : 20,5 / 22,5 / 24,5"""
    c = math.floor(m) + .5; c = c if abs(c - m) <= abs(c - 1 - m) else c - 1; return [c + pas * (k - n // 2) for k in range(n)]
