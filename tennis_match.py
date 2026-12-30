# -*- coding: utf-8 -*-
"""TENNIS : l'analyse d'un match (chance de gagner, sets, jeux, ce qui joue, pepite), a partir de la memoire du site.
« ext » = le joueur ecrit en premier (a gauche), « dom » = le deuxieme. Toutes les listes sont dans cet ordre : [ext, dom]."""
import math
import tennis_calcul as K, tennis_memoire as MEM, tickets
PEP = (.25, .50, .45, .10)      # pepite : le site lui donne de 25 a 50 %, le classement seul moins de 45 %, et au moins 10 points d'ecart
def _r1(v): return round(float(v), 1)
def _paire(L): n = tickets.ent(L[1]); return [tickets.comme(L[0], 100 - n), tickets.comme(L[1], n)]      # deux chances qui font toujours 100 a elles deux, meme arrondies
def lignes(J): return K.lignes_de(J)
def _mis(P):
    """Les chances, arrondies comme dans la page. g : {« 21.5 » : chance qu'il y ait PLUS de jeux}"""
    return {"v": _paire(P["v"]), "t1": [tickets.comme(x) for x in P["t1"]], "t0": [tickets.comme(x) for x in P["t0"]], "tu": _paire(P["tu"]), "td": tickets.comme(P["td"]), "j": _r1(P["j"]), "g": {"%.1f" % l: tickets.comme(x) for l, x in P["g"].items()}}
def chances(a, S=None):
    """Les chances d'un match deja analyse, avec le score du moment. S : [[jeux ext, jeux dom]...]"""
    return _mis(K.paris(a["p0"], a["g"], a["su"], a["bo"], S or None, [float(x) for x in a["P"]["g"]]))
def pct(a, code, k, P=None):
    """Le % d'un pari (« v », « t1 », « t0 », « tu », « td », « tn », « g21.5 », « h21.5 ») ; None si inconnu."""
    P = P or a.get("P")
    if not P: return None
    k = str(k)
    if k in ("v", "t1", "t0", "tu"): return P[k][0 if str(code) == str(a["ext"]) else 1] if str(code) in (str(a["ext"]), str(a["dom"])) else None
    if k == "td": return P["td"]
    if k == "tn": return round(100 - P["td"], 1)
    if k[:1] in "gh" and k[1:] in P["g"]: x = P["g"][k[1:]]; return x if k[0] == "g" else round(100 - x, 1)
    return None
def _repos(i, night):
    h = MEM.M["h"]; x = h.ix.get(i); j = MEM.dernier(x, MEM.jour_num(night)) if x is not None else None; return None if j is None else MEM.jour_num(night) - j
def analyse(m, T, ex, eq):
    """m : le match (tennis.py), avec p = la chance du joueur 1 avant le match ; T : le tournoi. -> dictionnaire du match, comme pour les autres sports"""
    g, a, b, su = m["g"], m["a"], m["b"], T["su"]; bo = 5 if g == "m" and T["M"] and not m["q"] else 3; ng = m["night"]
    r = dict(ex, nf=1, ha=False, g=g, to=m["to"], su=su, bo=bo, tr=m["r"], et=m["et"], te=[m.get("sa"), m.get("sb")])
    if m["ct"]: r["ct"] = m["ct"]
    if m["q"]: r["q"] = 1
    if m["et"] == "FINAL": r["rs"] = {"s": m["s"], "w": m["w"], "st": m.get("st") or "F"}
    p = m.get("p"); h = MEM.M["h"]; x, y = h.ix.get(a, -1), h.ix.get(b, -1); r["nm"] = [len(h.par[i]) if i >= 0 else 0 for i in (x, y)]; rp = [_repos(a, ng), _repos(b, ng)]; r["rp"] = rp
    D = MEM.duel(a, b, ng); r["dt"] = [sum(1 for z in D if z["w"]), sum(1 for z in D if not z["w"])]
    if D: r["dl"] = [{k: z[k] for k in ("d", "w", "s", "su", "to") if k in z} for z in D[:5]]
    if p is None: r.update(pd=50, att=1); return r
    F = MEM.M["F"]; t = MEM.jours(ng); si = "dtg".index(su); c5 = 1 if bo == 5 else 0; q = [30. if v is None else min(30., v) for v in rp]; P0 = K.paris(p, g, su, bo); P = _mis(P0); pd = P["v"][1]
    r.update(nc=1, p0=p, pd=pd, P=P)
    S = F.parts(g, x, y, t, si, c5, m["ra"][1], m["rb"][1], q[0], q[1]); av = .5; e = 0.; pas = []
    for k, v in zip(("tniv", "tsur", "trep"), S): e += v; pas.append([k, 100 * (K.lg(e) - av)]); av = K.lg(e)
    fav = "d" if tickets.ent(pd) >= 50 else "e"; pf = tickets.ent(P["v"][1 if fav == "d" else 0]); sg = -1. if fav == "d" else 1.; ec = [z for z in pas if abs(z[1]) >= .5]
    r["rq"] = {"p": pf, "fav": fav, "pr": pf, "nv": 0 if pf >= 70 else 1 if pf >= 58 else 2, "cal": 0, "n": h.n, "f": [[k, _r1(sg * v), h.n] for k, v in ec]}
    cr = F.par_rang(g, m["ra"][1], m["rb"][1], c5); r["cr"] = _r1(100 * cr)      # ce que dirait le classement mondial tout seul, pour ext
    for i, (c, u, v) in enumerate(((a, p, cr), (b, 1 - p, 1 - cr))):
        if PEP[0] <= u < PEP[1] and v < PEP[2] and u - v >= PEP[3]: r["pep"] = {"id": c, "v": tickets.ent(100 * v), "q": tickets.ent(P["v"][i])}
    if min(r["nm"]) < 12: r["pc"] = 1      # un joueur encore mal connu : la chance est moins precise
    return r
