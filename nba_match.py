# -*- coding: utf-8 -*-
"""NBA : l'analyse d'un match (chance de gagner, chances de chaque joueur, pepites, explications).
Meme forme que l'analyse NHL / KHL / Liiga, avec d'autres paris a la place de but, passe, point et 2 points :
    but -> rebonds, passe -> passes, point -> points, p2 -> paniers a 3 points
chacun avec un palier propre au joueur (« 20 points ou plus ») : p["sl"] ; tous les paliers sont dans p["ec"]."""
import math
import nba_calcul as K, tickets
ORD = (1, 2, 0, 3)      # rebonds, passes, points, 3 points -> numero de la statistique dans nba_calcul
CLE = ("b", "a", "p", "2"); NOMS = ("but", "passe", "point", "p2")
ECH = tuple(K.ECH[k] for k in ORD)
POSTE = {"PG": "Meneur", "SG": "Arrière", "G": "Arrière", "SF": "Ailier", "PF": "Ailier fort", "F": "Ailier", "C": "Pivot", "GF": "Arrière-ailier", "FC": "Ailier-pivot"}
MONTRES = 10      # joueurs affiches par equipe
def _r1(v): return round(float(v), 1)
def _pc(p): return tickets.ent(100 * p)      # arrondi comme dans la page
def lois(E):
    """De quoi refaire le calcul sur le telephone pendant le match (dans l'ordre rebonds, passes, points, 3 points)."""
    return {"ech": ECH, "al": [E.C["al"][k] for k in ORD], "cal": [E.C["cal"][k] for k in ORD]} if E and E.C.get("al") else None
def palier(P):
    """Le palier montre : le plus haut atteint au moins une fois sur deux ; sinon le premier. P : chances de chaque palier."""
    b = 0
    for i, p in enumerate(P):
        if p >= .5: b = i
    return b
def _joueur(E, x, i, m, mu, f, r, A, G, e, po, st):
    """-> ce que la page montre d'un joueur"""
    n = x["n"]; s = x["s"]; o = {"nom": x["nm"], "id": i, "poste": POSTE.get(po, "Joueur")}; X = []; SL = []; EC = []; B0 = []; FX = [[k] for k in ("role", "rate", "def", "ryt", "dom", "fat", "abs", "ecart")]; B = E.C["st"]
    for q, k in enumerate(ORD):
        P = [E.chance(k, max(.02, round(mu[k], 2)), z) for z in ECH[q]]; j = palier(P); X.append(tickets.comme(100 * P[j])); SL.append(ECH[q][j]); EC.append([_pc(p) for p in P if p >= .005]); sm = s[2 + k] / n if n else None
        B0.append(_pc(E.chance(k, max(.05, sm), ECH[q][j])) if sm is not None else _pc(P[j])); b = B[k]; ms = s[1] / n if n else m
        g = [m / max(1.0, ms) if n else 1.0, (r[k] * math.exp(b[0] + b[10] * G[k])) / max(.004, s[2 + k] / max(1.0, s[1])) if n and s[2 + k] else 1.0, math.exp(b[1] * f[0] + b[9] * A[k]), math.exp(b[2] * f[1]), math.exp(b[3] * f[2]), math.exp(b[4] * f[3]), math.exp(b[5] * f[4]), math.exp(b[6] * f[5] + b[7] * f[6] + b[8] * f[7])]
        if e: g = [v * math.exp(w) for v, w in zip(g, e[k])]      # ce que les petits arbres ajoutent a chaque explication
        for z, v in zip(FX, g): z.append(round(max(.2, min(5.0, v)), 3))
    o.update(but=tickets.ent(X[0]), passe=tickets.ent(X[1]), point=tickets.ent(X[2]), p2=tickets.ent(X[3]), x=X, sl=SL, ec=EC, b0=B0, mu=[round(mu[k], 2) for k in ORD], mn=int(round(m)), fx=[z for z in FX if max(abs(v - 1) for v in z[1:]) >= .01])
    if n: o["ts"] = [_r1(s[2 + k] / n) for k in ORD] + [n, _r1(s[1] / n)]
    h = x["h"][-5:][::-1]
    if len(h) >= 2: o["d5"] = [[z[4 + k] for z in h] for k in ORD]      # ses derniers matchs, le plus recent d'abord
    cf = 3.0; w = []
    if n < 12: cf -= 1.5 if n < 6 else 1.0; w.append("gp")
    if x["abs"] >= 2: cf -= 1.0; w.append("mq")
    if st: cf -= 1.5; w.append("inc")
    if m < 15: cf -= 1.0; w.append("min")
    if n >= 5 and abs(x["mv"] - s[1] / n) >= 6: cf -= .5; w.append("role")
    o["cf"] = 2 if cf >= 2.5 else (1 if cf >= 1.5 else 0); o["n"] = n
    if w: o["cfr"] = w
    if x["abs"]: o["mq"] = x["abs"]
    pr = max(x["pr"], .97) if x["ml"] >= 14 else x["pr"]; o["pj"] = int(round(100 * pr * (.6 if st else 1)))
    if st: o["bl"] = st
    if x["ti"] >= .5: o["ti"] = 1
    return o
# pepites : d'habitude un palier peu probable, mais nettement plus de chances ce soir
PEP_B = (.10, .42); PEP_X, PEP_P = 1.22, .06
PEP_L = {"role": "plus de minutes que d’habitude", "rate": "en grande forme", "def": "défense adverse perméable", "ryt": "match au rythme rapide", "dom": "à domicile", "abs": "un coéquipier important est absent"}
def pepites(E, J, brut):
    out = {}
    for q, c in enumerate(CLE[:3]):
        k = ORD[q]; top = {o["id"] for o in sorted(J, key=lambda o: -o["mu"][q])[:3]}; best = None
        for o in J:
            x, mu = brut[o["id"]]; n = x["n"]
            if n < 8 or o["id"] in top or o["cf"] == 0 or o["mn"] < 16 or o.get("bl"): continue
            sm = max(.05, x["s"][2 + k] / n)
            for z in ECH[q]:
                b = E.chance(k, sm, z); v = E.chance(k, max(.02, round(mu[k], 2)), z)
                if (q == 0 and z < 6) or (q == 1 and z < 4) or (q == 2 and z < 10): continue
                if PEP_B[0] <= b < PEP_B[1] and v >= b * PEP_X and v >= b + PEP_P and v >= .2 and (best is None or v / b * math.sqrt(v) > best[0]): best = (v / b * math.sqrt(v), b, v, z, o)
        if best:
            _s, b, v, z, o = best; w = sorted([f for f in o["fx"] if f[1 + q] >= 1.03 and f[0] in PEP_L], key=lambda f: -f[1 + q])[:3]
            out[c] = {"id": o["id"], "nom": o["nom"], "v": _pc(b), "q": _pc(v), "n": z, "why": [PEP_L[f[0]] for f in w]}
    return out or None
_an = {}
def pour(E, an):
    """La memoire, prete pour la saison du match (a la rentree : niveaux ramenes vers la moyenne)."""
    if not E or not an or an <= E.an: return E
    if _an.get("k") != (id(E), an): E2 = E.copie(); E2.saison(an); _an.update(k=(id(E), an), e=E2)
    return _an["e"]
def dispos(E, t, bl, eff):
    """Qui est disponible ce soir : {joueur: 1 ou .5}, {joueur: poste}, {joueur incertain: motif}, [absents]. t : numero ; eff : effectif actuel (ou None)."""
    B = {b["id"]: b for b in bl or []}; D = {}; PO = {}; INC = {}; ABS = []
    R = {p["id"]: p for p in (eff or {}).get("j") or []}; L = dict(E.effectif(t))
    if len(R) >= 10:
        L = {i: x for i, x in L.items() if i in R}; L.update({i: E.J[i] for i in R if i in E.J and i not in L and (E.J[i]["n"] or E.J[i]["w"][0] >= 40)})
    for i, x in L.items():
        b = B.get(i); PO[i] = (R.get(i) or {}).get("po") or x["po"]
        if b and (b["st"] in ("Out", "Suspension", "Doubtful")): continue
        if not b and x["abs"] >= 25: continue
        D[i] = .5 if b and b["st"] not in ("Probable",) else 1
        if D[i] == .5: INC[i] = b.get("lieu") or "incertain"
    for b in bl or []:
        if b["st"] in ("Out", "Suspension", "Doubtful"):
            x = E.J.get(b["id"]); ABS.append(dict({k: b[k] for k in ("id", "n", "s", "lieu", "ret")}, m=_r1(x["ml"]) if x else 0, p=_r1(x["s"][2] / x["n"]) if x and x["n"] else 0))
    ABS.sort(key=lambda b: (-b["m"], b["n"])); return D, PO, INC, ABS
def analyse(E, m, ex, eq, bl, num, eff=None):
    """m : le match (nba.py) ; bl : {equipe: blesses} ; num : {code: numero} ; eff : {code: effectif}. -> dictionnaire du match"""
    E = pour(E, m.get("an")); dom, ext = m["dom"], m["ext"]; r = {"dom": dom, "ext": ext, "heure": ex.get("heure"), "nf": 1, "ha": True}; r.update(ex)
    if E is None or not E.C.get("st"): r.update(pd=50, xd=None, xe=None, jd=[], je=[], att=1); return r
    h, a = num[dom], num[ext]; eff = eff or {}; Z = {t: dispos(E, num[t], (bl or {}).get(t), eff.get(t)) for t in (dom, ext)}
    z = E.equipes(h, a, m["night"], Z[dom][0], Z[ext][0], m.get("neutre")); mg = E.marge(z); q0 = mg[3]; av2 = E.avis(mg, m.get("cote")); q = av2[3] if av2 else q0; pd = 100 * q
    c = E.C["eq"]; lg = lambda e: 1 / (1 + math.exp(-c["k"] * e)); p = z["poss"] / 100; e = 0.0; av = .5; pas = []
    for k, v in (("nniv", c["n"] * (z["nh"] - z["na"]) * p + c.get("q", 0) * z["q"]), ("ndom", c["d"] * z["dom"]), ("nfat", c["b"] * ((z["ra"] == 1) - (z["rh"] == 1))), ("nabs", c["v"] * (z["c"][0]["v"] - z["c"][1]["v"]) + c.get("j", 0) * E.dj(z))): e += v; pas.append((k, lg(e) - av)); av = lg(e)
    if av2: pas.append(("ncot", q - q0))
    pi = int(math.floor(_r1(pd) + .5)); fav = "d" if pi >= 50 else "e"; pf = max(pi, 100 - pi); sg = 1.0 if fav == "d" else -1.0
    ma = av2 or mg; r.update(pd=_r1(pd), xd=_r1(ma[1]), xe=_r1(ma[2]), rd=z["rh"], re=z["ra"], nc=1, k=c["k"])
    if av2: r["pd0"] = _r1(100 * q0)      # notre calcul seul, sans la cote : sert a choisir les paris (nba_pronos.victoires), jamais affiche
    NX = {}; pep = {}
    for cote, t, o, co in (("d", dom, ext, 0), ("e", ext, dom, 1)):
        D, PO, INC, ABS = Z[t]; L = E.joueurs(num[t], num[o], z, co, D, mg); J = []; A = []; brut = {}
        L.sort(key=lambda x: -x[1] * (.35 + .65 * (max(E.J[x[0]]["pr"], .97) if E.J[x[0]]["ml"] >= 14 else E.J[x[0]]["pr"])))
        for n_, (i, mi, mu, f, ry, dv, gs, ef_, _v) in enumerate(L):
            y = _joueur(E, E.J[i], i, mi, mu, f, ry, dv, gs, ef_, PO.get(i) or "F", INC.get(i)); brut[i] = (E.J[i], mu); (J if n_ < MONTRES else A).append(y)
        J.sort(key=lambda y: -y["mu"][2]); A.sort(key=lambda y: -y["mu"][2])
        for y in A: y["rs"] = 1; [y.pop(k_, None) for k_ in ("fx", "d5", "b0", "cfr")]
        pp = pepites(E, J, brut)
        if pp: pep[cote] = pp
        r["j" + cote] = J
        if A: r["jx" + cote] = A[:9]
        if ABS: r.setdefault("abs", {})[cote] = ABS[:14]
        O = E.eq(num[o]); NX[cote] = {"df": _r1(-O["d"]), "a": [_r1(100 * (math.exp(O["a"][k]) - 1)) for k in ORD], "ry": _r1(100 * (z["poss"] / E.L["poss"] - 1))}
    r["rq"] = {"p": pf, "fav": fav, "pr": pf, "nv": 0 if pf >= 70 else (1 if pf >= 58 else 2), "cal": 0, "n": E.nb, "f": [[k, _r1(100 * v * sg), E.nb] for k, v in pas if abs(100 * v) >= .25]}; r["nx"] = NX
    if pep: r["pep"] = pep
    return r
def tetes(E, num, photo):
    """Les 10 meilleurs de la saison, en moyenne par match : points, rebonds, passes, paniers a 3 points."""
    code = {v: k for k, v in num.items()}; out = {}
    for q, c in enumerate(CLE):
        k = ORD[q]; L = [(x["s"][2 + k] / x["n"], i, x) for i, x in E.J.items() if x["n"] >= max(3, .55 * (E.T.get(x["eq"]) or {"n": 0})["n"]) and x["eq"] in code]
        L.sort(key=lambda z: (-z[0], -z[2]["n"])); out[c] = [{"prenom": " ".join(x["nm"].split()[:1]), "nom": " ".join(x["nm"].split()[1:]) or x["nm"], "eq": code[x["eq"]], "val": ("%.1f" % v).replace(".", ","), "photo": photo % i, "id": i, "n": x["n"]} for v, i, x in L[:10]]
    return out
