# -*- coding: utf-8 -*-
"""NBA : les pronos du site, le suivi des resultats et la lecture des cotes Unibet (pages publiques).
Un pari de joueur porte son palier dans son nom : p20 = 20 points ou plus, b8 = 8 rebonds ou plus, a6 = 6 passes ou plus, 23 = 3 paniers a 3 points ou plus.
Tout le reste (choix des rubriques, tickets, bilan, reglement) passe par le meme moteur que le hockey (serveur.py, tickets.py)."""
import json, math, re, threading, time
from datetime import datetime, timedelta, timezone
import nba, nba_match as NM, nba_memoire, prix, tickets
CLE, ECH, ORD = NM.CLE, NM.ECH, NM.ORD
Q = {c: i for i, c in enumerate(CLE)}      # b, a, p, 2 -> place dans les listes (rebonds, passes, points, 3 points)
MOT = {"p": ("point", "points"), "b": ("rebond", "rebonds"), "a": ("passe", "passes"), "2": ("panier à 3 points", "paniers à 3 points")}
MINI = {"p": 8, "b": 4, "a": 3, "2": 1}      # paliers trop petits pour etre proposes
KP = re.compile(r"^([bap2])(\d{1,2})$")
H = {}
def init(**kw): H.update(kw)
def lit_k(k):
    """« p20 » -> ("p", 20) ; None si ce n'est pas un pari de joueur NBA"""
    m = KP.match(str(k or "")); return (m.group(1), int(m.group(2))) if m else None
def mots(k):
    z = lit_k(k)
    if not z: return str(k)
    return "%d %s ou plus" % (z[1], MOT[z[0]][1])      # « 1 paniers ou plus » n'arrive pas : voir en dessous
def texte(k):
    z = lit_k(k)
    if not z: return str(k)
    return ("au moins 1 " + MOT[z[0]][0]) if z[1] == 1 else mots(k)
def passe(k, r):
    """r : (rebonds, passes, points, 3 points)"""
    z = lit_k(k); return bool(z and r and int(r[Q[z[0]]] or 0) >= z[1])
def _regl():
    E = nba_memoire.M.get("E"); return E if E and E.C.get("al") else None
def chance(q, mu, n, bas=.02):
    """La chance (0 a 1) d'atteindre n quand on attend mu en moyenne (bas : le plus petit mu accepte ; pendant un match, comme dans la page : 0,001)."""
    E = _regl(); return E.chance(ORD[q], max(bas, float(mu)), int(n)) if E else 0.0
def pct(p, k):
    """Le % d'un pari (« p20 » : 20 points ou plus) d'apres ce qu'on attend du joueur ce soir."""
    c, n = lit_k(k); q = CLE.index(c); return 100 * chance(q, p["mu"][q], n, p.get("bas", .02))
def _deb(a):
    try:
        d = datetime.fromisoformat(str(a.get("utc") or "").replace("Z", "+00:00")); return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except Exception: return None
# ------------------------------------------------------------------ Unibet
PAGES = ("/paris-basketball/usa/nba", "/paris-basketball")
TTL, TTL_KO, GARDE = 2700, 900, 3 * 3600      # une lecture toutes les 45 minutes au plus
SURN = {re.sub(r"[^a-z0-9]", "", v.lower()): k for k, v in nba.SURNOM.items()}; SURN["blazers"] = "POR"; SURN["sixers"] = "PHI"
MK = (("performance joueur points", "p"), ("performance joueur rebonds", "b"), ("performance joueur passes decisives", "a"), ("performance joueur panier a 3pts", "2"))
U = {"t": 0.0, "tok": 0.0, "ev": {}, "veut": None, "run": False, "ok": None, "err": "", "lu": 0, "np": 0, "ne": 0, "nv": 0}
def _norm(s): return H["norm"](s)
def _equipe(s):
    s = _norm(s).replace(" ", "")
    for k in sorted(SURN, key=len, reverse=True):      # « hornets » avant « nets »
        if s.endswith(k): return SURN[k]
    return None
def liste(h):
    out = {}
    for path, eid, slug in re.findall(r"(/paris-basketball/usa/nba/(\d+)/([a-z0-9-]+))", h or ""):
        if "-vs-" not in slug or eid in out: continue
        a, b = (_equipe(z) for z in slug.split("-vs-", 1))
        if a and b and a != b: out[eid] = (path, frozenset((a, b)))
    return out
def garde(g):
    d = _norm(g.get("description")); return (d.startswith("face a face") and d.endswith(" match") and "handicap" not in d) or any(d.startswith(k) and d.endswith(" match") for k, _c in MK)
def lire_match(h):
    ev = H["evenement"](h, garde)
    if not ev: return None
    P = {}; FA = {}; prix = lambda o: float(str(o.get("price") or "0").replace(",", "."))
    for g in ev.get("groupedMarkets") or []:
        if not garde(g): continue
        d = _norm(g.get("description")); c = next((c for k, c in MK if d.startswith(k)), None)
        for m in (g.get("markets") or [])[:(1 if c is None else 60)]:
            if m.get("suspended"): continue
            for o in m.get("outcomes") or []:
                if o.get("hidden") or o.get("suspended"): continue
                try: v = prix(o)
                except ValueError: continue
                if v < 1.01: continue
                if c is None:
                    e = _equipe(o.get("description") or "")
                    if e: FA[e] = v
                    continue
                z = re.match(r"^(.*\S)\s+(\d+)\s*\+$", str(o.get("description") or "").strip())
                if z: P.setdefault(_norm(z.group(1)), {"n": z.group(1)[:40]}).setdefault(c, {})[int(z.group(2))] = v
    ix = {}
    for k in P:
        t = k.split()
        if len(t) >= 2: ix.setdefault((t[0][0], _fam(t)), []).append(k)
    A, B = ((ev.get(k) or {}).get("label") or "" for k in ("opponentA", "opponentB"))
    return {"id": ev.get("id"), "start": str(ev.get("parsedStart") or ""), "eq": (_equipe(A), _equipe(B)), "p": P, "ix": ix, "fa": FA if len(FA) == 2 else {}}
def _fam(t): t = [x for x in t if x not in ("jr", "sr", "ii", "iii", "iv")] or t; return t[-1]
def joueur_ub(M, nom):
    k = _norm(nom); o = M["p"].get(k)
    if o: return o
    t = k.split()
    if len(t) >= 2:
        L = M["ix"].get((t[0][0], _fam(t)))
        if L and len(L) == 1: return M["p"][L[0]]
    return None
def _maj(veut):
    ev = {}; lu = 0; err = ""
    try:
        L = {}
        for pg in PAGES:
            try: L = liste(H["ub_get"](pg)); lu += 1
            except Exception as e: err = str(e)[:120]
            if L: break
        if not L: raise Exception(err or "aucun match NBA sur la page Unibet")
        err = ""
        for mid, dom, ext, utc in veut:
            t0 = H["ub_dt"](utc)
            for path, pr in L.values():
                if pr != frozenset((dom, ext)): continue
                time.sleep(H["ub_pause"])
                try: M = lire_match(H["ub_get"](path)); lu += 1
                except Exception as e: err = str(e)[:120]; continue
                t1 = H["ub_dt"](M["start"]) if M else None
                if not M or (t0 and t1 and abs((t1 - t0).total_seconds()) > 8 * 3600): continue
                ev[mid] = M; break
        old = U["ev"] if time.time() - U["tok"] < GARDE else {}
        for mid in [v[0] for v in veut]:
            if mid not in ev and mid in old: ev[mid] = old[mid]
        U.update(ev=ev, ok=True, err=err, tok=time.time(), lu=lu, np=sum(sum(len(v[c]) for c in CLE if c in v) for M in ev.values() for v in M["p"].values()), ne=sum(1 for M in ev.values() if M["p"]), nv=len(veut))
    except Exception as e:
        print("Unibet NBA KO", e); U.update(ok=False, err=str(e)[:160], lu=lu)
        if time.time() - U["tok"] >= GARDE: U["ev"] = {}
    finally:
        U.update(t=time.time(), run=False)
        if H.get("rendre"): H["rendre"]()
def cotes(an):
    """Les paris Unibet des matchs de la soiree, lus en tache de fond."""
    if not H.get("ub_on"): return {}
    veut = tuple(sorted((a["id"], a["dom"], a["ext"], a.get("utc") or "") for a in an or [] if a.get("id") and a.get("gt") in (None, 3)))
    if not veut: return {}
    if not U["run"] and (veut != U["veut"] or time.time() - U["t"] > (TTL if U["ok"] else TTL_KO)): U.update(run=True, veut=veut); threading.Thread(target=_maj, args=(veut,), daemon=True).start()
    ids = {v[0] for v in veut}; return {m: e for m, e in U["ev"].items() if m in ids}
def etat_ub():
    if not H.get("ub_on"): return {"on": False}
    o = {"on": True, "ok": bool(U["ev"]), "ne": U["ne"], "nv": U["nv"], "np": U["np"]}
    if U["tok"] and U["ev"]: o["h"] = datetime.fromtimestamp(U["tok"], H["FUSEAU"]).strftime("%H:%M")
    if U["ok"] is None: o["att"] = 1
    if U["ok"] is False: o["ko"] = 1
    return o
# ------------------------------------------------------------------ les paris possibles ce soir
SERIE = 5      # en serie : le palier atteint a chacun de ses 5 derniers matchs
SEC = (("surs", "Les plus sûrs", "de grosses chances, une petite cote : l'idéal pour débuter", lambda x: x["pe"] >= 60 and x["c"] >= 1.2, 4),
       ("pts", "Les marqueurs", "le nombre de points qu'il marque pendant le match", lambda x: x["k"][0] == "p" and 45 <= x["pe"] < 80, 4),
       ("reb", "Rebonds et passes", "le nombre de rebonds pris, ou de passes décisives", lambda x: x["k"][0] in "ba" and 45 <= x["pe"] < 80, 4),
       ("tro", "Paniers à 3 points", "le nombre de paniers réussis de loin", lambda x: x["k"][0] == "2" and 40 <= x["pe"] < 80, 3),
       ("serie", "\U0001F525 En série", "il a atteint ce nombre à chacun de ses 5 derniers matchs", lambda x: x.get("se", 0) >= SERIE and x["pe"] >= 50 and x["c"] >= 1.2, 4),
       ("pep", "\U0001F48E Pépites", "plus de chances que d'habitude ce soir (le joueur 💎 des cartes) : grosse cote, ça passe moins souvent, mais ça paie bien", lambda x: bool(x.get("pep")) and x["c"] >= 1.8, 4),
       ("c2", "Cote autour de 2", "un seul pari, cote de 1,75 à 2,40 : ça passe à peu près 1 fois sur 2", lambda x: 1.75 <= x["c"] < 2.45 and x["pe"] >= 33, 3, "≈ 2", 2.0),
       ("c3", "Cote autour de 3", "un seul pari, cote de 2,55 à 3,70 : ça passe à peu près 1 fois sur 3", lambda x: 2.55 <= x["c"] < 3.75 and x["pe"] >= 22, 3, "≈ 3", 3.0),
       ("c4", "Cote 4 et plus", "plus risqué, plus gros gain : ça passe 1 fois sur 4 ou moins", lambda x: 3.75 <= x["c"] <= 10 and x["pe"] >= 9, 3, "4 +", 5.0))
def _joueurs(a):
    for c, L in (("d", a.get("jd")), ("e", a.get("je"))):
        for p in L or []: yield c, p
def candidats(d, now=None):
    """Tous les paris de joueurs des matchs pas encore commences, avec leur chance et leur cote."""
    now = now or datetime.now(timezone.utc); UBV = cotes((d or {}).get("an")); ubm = any(M["p"] for M in UBV.values()); out = []; nm = 0; hors = 0; g_ = H["gamma"]; npp = [0, 0, 0]; R = []
    for a in (d or {}).get("an") or []:
        t = _deb(a)
        if a.get("gt") not in (None, 3) or not a.get("nc") or not t or now >= t - timedelta(minutes=5): continue
        M = UBV.get(a["id"]) if ubm else None
        if ubm and not (M and M["p"]): hors += 1; continue
        nm += 1; PE = a.get("pep") or {}; npp[0] += sum(len(v) for v in PE.values())
        for co, p in _joueurs(a):
            if p.get("cf") == 0 or p.get("bl") or (p.get("pj") or 0) < 80: continue
            o = joueur_ub(M, p["nom"]) if M else None
            if ubm and not o: continue
            moi, lui = (a["dom"], a["ext"]) if co == "d" else (a["ext"], a["dom"])
            for q, c in enumerate(CLE):
                pp = (PE.get(co) or {}).get(c); pp = pp if pp and str(pp["id"]) == str(p["id"]) else None; mu = p["mu"][q]
                N = sorted((o.get(c) or {}).items()) if o else [(n, 0) for n in ECH[q]]
                for n, ct in N:
                    if n < MINI[c]: continue
                    p0 = chance(q, mu, n)
                    if not .07 <= p0 <= .93: continue
                    pe = p0          # le % affiche : toujours le notre
                    if ct: pb = min(.95, ct ** (-1 / g_)); ev = (p0 + pb) / 2 * ct; R.append((c, p0, ct))          # pour choisir : l'avis de la cote compte aussi
                    else: ct = H["cote"](p0); pb = p0; ev = pe ** (1 - g_)
                    if o and ev < H["evmin"]: continue
                    x = {"pid": str(p["id"]), "n": p["nom"][:40], "eq": moi, "opp": lui, "dom": co == "d", "mid": a["id"], "h": a.get("heure") or "", "utc": a.get("utc") or "", "k": c + str(n), "pf": tickets.ent(100 * p0), "pe": tickets.comme(100 * pe), "p0": tickets.comme(100 * p0), "pb": round(100 * pb, 1), "c": round(ct, 2), "ev": round(ev, 4), "cf": p["cf"], "mu": mu, "_": (p, q, n, a)}
                    if o: x["ub"] = 1
                    if n == p["sl"][q]: x["pr"] = 1
                    s = 0
                    for v in (p.get("d5") or [[]] * 4)[q]:
                        if v < n: break
                        s += 1
                    if s: x["se"] = s
                    if pp and (n == pp["n"] or (o and c == "p" and abs(n - pp["n"]) == 1 and pp["n"] not in (o.get(c) or {}))): x["pep"] = 1; npp[1] += 1; npp[2] += 1 if o else 0
                    out.append(x)
    if ubm:
        for a in (d or {}).get("an") or []:
            for eq, ct in ((UBV.get(a["id"]) or {}).get("fa") or {}).items():
                if a.get("pd") is not None and eq in (a["dom"], a["ext"]): R.append(("v", (a["pd"] if eq == a["dom"] else 100 - a["pd"]) / 100, ct))
        U.update(rt=prix.resume(R, nm), rtn=(d or {}).get("night"), rtt=time.time())
    return out, nm, hors, ubm, npp
def paie(night):
    """Quels paris paient le mieux ce soir-la (prix.py) ? None si les vraies cotes ne sont pas lues."""
    return U.get("rt") if night and U.get("rtn") == night and time.time() - U["rtt"] < 12 * 3600 else None
def _v(v, d=1): return (("%%.%df" % d) % v).replace(".", ",")
NOMF = {"role": ("il joue plus de minutes en ce moment", "il joue moins de minutes en ce moment"), "rate": ("il est en grande forme", "il est un peu moins bon en ce moment"), "def": ("la défense adverse est perméable", "la défense adverse est solide"), "ryt": ("match au rythme rapide", "match au rythme lent"),
        "dom": ("il joue à domicile", "il joue à l'extérieur"), "fat": ("", "2e match en 2 soirs"), "abs": ("il récupère des ballons : un coéquipier est absent", "le retour d'un coéquipier lui prend des ballons"), "ecart": ("", "match déséquilibré : il peut finir sur le banc")}
def pourquoi(x):
    """Les raisons, en clair (calculees seulement pour les paris choisis)."""
    p, q, n, a = x["_"]; c = CLE[q]; w = []; m = MOT[c][1]; ts = p.get("ts")
    w.append("On attend %s %s de lui ce soir%s" % (_v(p["mu"][q]), m, " (sa moyenne : %s en %d matchs)" % (_v(ts[q]), ts[4]) if ts else ""))
    D = (p.get("d5") or [[]] * 4)[q]
    if len(D) >= 3: w.append("Ses %d derniers matchs : %s. Au moins %d : %d fois sur %d" % (len(D), ", ".join(str(v) for v in D), n, sum(1 for v in D if v >= n), len(D)))
    F = sorted([f for f in p.get("fx") or [] if abs(f[1 + q] - 1) >= .03], key=lambda f: -abs(math.log(f[1 + q])))[:3]; L = [NOMF[f[0]][0 if f[1 + q] > 1 else 1] for f in F if f[0] in NOMF]; L = [t for t in L if t]
    if L: w.append(("Ce soir : " + ", ".join(L))[:220])
    if x.get("ub"): w.append("Notre calcul dit %d %% ; la cote Unibet (%s) en suppose %d %%" % (round(x["p0"]), _v(x["c"], 2), round(x["pb"])))
    if x.get("pep"):
        pp = ((a.get("pep") or {}).get("d" if x["dom"] else "e") or {}).get(c) or {}
        w.insert(0, "\U0001F48E Pépite du site%s : %d %% de chances ce soir contre %d %% d'habitude%s" % (" (pour %d %s)" % (pp["n"], m) if pp.get("n") != n else "", pp.get("q") or 0, pp.get("v") or 0, " (" + ", ".join(pp.get("why") or []) + ")" if pp.get("why") else ""))
    z = H["tranche"](c, x["p0"], "nba")
    if z: x["tb"] = [z[0], min(z[1], 100), z[4], z[2]]; x["tbr"] = 1
    return w
def _fin(x):
    """Un pari choisi, pret pour la page."""
    if "_" in x: y = dict(x); y["why"] = x.get("why") or pourquoi(y); y.pop("_", None); return y
    return x
# ------------------------------------------------------------------ les autres facons de jouer
VAR = ("var", "\U0001F500 Variantes", "d'autres façons de jouer : 2 joueurs dont un seul doit réussir, la victoire d'une équipe, ou un palier plus bas, plus sûr")
def _db(C, nmax=2):
    """Deux joueurs du meme match : il suffit que l'un des deux atteigne le palier."""
    G = {}
    for x in C:
        if x["k"] in ("p20", "p25", "p30") and x["pe"] >= 25: G.setdefault((x["mid"], x["k"]), []).append(x)
    O = []
    for L in G.values():
        L = sorted(L, key=lambda x: (-x["pe"], x["pid"]))[:2]
        if len(L) < 2: continue
        a, b = L; pa, pb = a["pe"] / 100, b["pe"] / 100; pe = 1 - (1 - pa) * (1 - pb); c = H["cote"](min(.95, pe))
        if 55 <= 100 * pe <= 88 and c >= 1.15: O.append((pe * int(a["k"][1:]), a, b, pe, c))
    O.sort(key=lambda z: -z[0]); out = []; vus = set()
    for _s, a, b, pe, c in O:
        if a["mid"] in vus: continue
        vus.add(a["mid"]); n = int(a["k"][1:])
        out.append({"pid": a["pid"] + "+" + b["pid"], "p2": [a["pid"], b["pid"]], "n": a["n"] + " ou " + b["n"], "nn": [a["n"], b["n"]], "ee": [a["eq"], b["eq"]], "pp": [a["pe"], b["pe"]], "cc": [a["c"], b["c"]], "eq": a["eq"], "opp": a["opp"], "dom": a["dom"], "mid": a["mid"], "h": a["h"], "utc": a["utc"],
                    "k": "db%d" % n, "pe": round(100 * pe, 1), "pb": round(100 * pe, 1), "c": c, "ev": round(pe * c, 3), "why": ["Il suffit que l'un des deux marque %d points ou plus : %s (%d %%) ou %s (%d %%)" % (n, a["n"], round(a["pe"]), b["n"], round(b["pe"])), "Cote estimée : sur Unibet, c'est le pari « Double Chance : un des deux joueurs marque %d pts ou + »" % n]})
        if len(out) >= nmax: break
    return out
def victoires(d, outs=False, nmax=99, now=None):
    """L'equipe qui gagne (prolongation comprise). outs : les outsiders."""
    now = now or datetime.now(timezone.utc); UBV = cotes((d or {}).get("an")); out = []
    for a in (d or {}).get("an") or []:
        t = _deb(a)
        if a.get("gt") not in (None, 3) or not a.get("nc") or not t or now >= t - timedelta(minutes=5): continue
        for dom in (True, False):
            p0 = tickets.equipe(a["pd"], dom) / 100; ps = a.get("pd0", a["pd"]); ps = (ps if dom else 100 - ps) / 100; moi, lui = (a["dom"], a["ext"]) if dom else (a["ext"], a["dom"]); c = ((UBV.get(a["id"]) or {}).get("fa") or {}).get(moi); ub = bool(c)
            pe = p0          # le % affiche : celui de la page du match
            if c: pb = min(.97, c ** (-1 / H["gamma"])); pm = (ps + pb) / 2      # pour choisir : notre calcul seul et la cote Unibet, a egalite
            else: pb = pm = p0; c = H["cote"](p0)
            if (outs and not .20 <= pe <= .44) or (not outs and (pe < .55 or c < 1.08)) or (ub and not outs and pm * c < .85): continue
            w = ["Le site voit %s gagner contre %s dans %d %% des cas (prolongation comprise)%s" % (nba.NOM[moi], nba.NOM[lui], round(100 * p0), " ; la cote Unibet (%s) en suppose %d %%" % (_v(c, 2), round(100 * pb)) if ub else "")]
            x_, y_ = (a["xd"], a["xe"]) if dom else (a["xe"], a["xd"]); w.append("Score attendu : %s %d, %s %d" % (moi, round(x_), lui, round(y_)))
            A = (a.get("abs") or {}).get("e" if dom else "d") or []; A = [z["n"] for z in A if z.get("m", 0) >= 20][:3]
            if A: w.append("Absents en face : " + ", ".join(A))
            z = next((z for z in ((H["preuve"]("vic", "nba") or {}).get("tr") or []) if z[0] <= 100 * p0 < z[1] or (z[1] >= 100 and 100 * p0 >= z[0])), None)
            if z and not outs: w.append("Les favoris du site à %d-%d %% ont vraiment gagné %d %% du temps (%d matchs rejoués)" % (z[0], min(z[1], 100), round(z[4]), z[2]))
            x = {"pid": "eq:" + moi, "n": nba.NOM[moi], "eq": moi, "opp": lui, "dom": dom, "mid": a["id"], "h": a.get("heure") or "", "utc": a.get("utc") or "", "k": "v", "pe": round(100 * pe, 1), "p0": round(100 * p0, 1), "pb": round(100 * pb, 1), "c": round(c, 2), "ev": round(pm * c, 3), "why": w}
            if ub: x["ub"] = 1
            if not outs: x["nv"] = (a.get("rq") or {}).get("nv", 1)
            out.append(x)
    out.sort(key=lambda x: (-x["ev"], -x["pe"], x["mid"])); return out[:nmax]
def _bas(C, sec, nmax=2):
    """Le meme joueur, un palier plus bas : plus sur."""
    D = {}
    for s in sec:
        if s["k"] in ("pts", "reb", "tro", "c2"):
            for y in s["p"]: D.setdefault((y["pid"], y["k"][0]), lit_k(y["k"])[1])
    out = []; vus = set()
    for x in sorted(C, key=lambda x: (-x["ev"], -x["pe"])):
        c, n = lit_k(x["k"]); h = D.get((x["pid"], c))
        if h and n < h and 65 <= x["pe"] <= 90 and x["c"] >= 1.12 and x["mid"] not in vus:
            vus.add(x["mid"]); y = _fin(x); y["why"] = ["Variante plus sûre : %s est proposé plus haut pour %d %s, ici %d suffisent" % (x["n"], h, MOT[c][1], n)] + y["why"]; out.append(y)
            if len(out) >= nmax: break
    return out
def calcul(d):
    """Les pronos de la soiree (meme forme que serveur.pr_calcul)."""
    C, nm, hors, ubm, npp = candidats(d); choisir, avant, GR = H["choisir"], H["avantage"], H["groupes"]; sec = []; deja = set(); etoile = lambda x: (-x.get("pr", 0), -x["mu"] / ECH[Q[x["k"][0]]][3], -x["pe"])
    for S in SEC:
        k, titre, sous, f, nmax = S[:5]
        if k in GR: L = choisir(C, f, nmax, deja, cle=lambda x, T=S[6]: (-avant(x, T), -x["pe"])); o = {"g": GR[k], "b": S[5], "T": S[6]}; L = [dict(x, va=round(avant(x, S[6]), 3)) for x in L]
        elif k == "pep": vu = {(y["pid"], y["k"]) for s in sec for y in s["p"]}; L = choisir([x for x in C if (x["pid"], x["k"]) not in vu], f, nmax, set()); deja |= {x["pid"] for x in L}; sous += H["mesure"]("nba"); o = {}
        elif k == "serie": L = choisir(C, f, nmax, deja, cle=lambda x: (-x["pe"] * lit_k(x["k"])[1] / ECH[Q[x["k"][0]]][2], x["pid"])); o = {}
        elif k == "surs":      # les plus grosses chances d'abord, meme avec les vraies cotes ; un seul pari a 3 points au plus
            L = choisir([x for x in C if x["k"][0] != "2"], f, nmax, deja, cle=lambda x: (-x["pe"], -x["ev"])); o = {}
            if len(L) < nmax: L += choisir([x for x in C if x["k"][0] == "2" and x["pid"] not in {y["pid"] for y in L}], f, 1, deja, cle=None)
        else: L = choisir(C, f, nmax, deja, cle=None if ubm else etoile); o = {}
        sec.append(dict({"k": k, "t": titre, "s": sous, "p": [_fin(x) for x in L]}, **o))
    fav = victoires(d); V = []
    for f in (lambda: _db(C), lambda: fav[:2], lambda: _bas(C, sec)):
        try: V += f()
        except Exception as e: print("variantes NBA KO", type(e).__name__, e)
    sec.insert(next((i for i, s in enumerate(sec) if s.get("g") == "cotes"), len(sec)), {"k": VAR[0], "t": VAR[1], "s": VAR[2], "p": V})
    out = {"night": d.get("night") or "", "maj": datetime.now(H["FUSEAU"]).strftime("%d/%m %H:%M"), "sec": sec, "nm": nm, "nc": len(C), "att": 0, "lg": "nba", "pps": npp, "vc": H["vc"]}
    if H.get("ub_on"): out["ub"] = dict(etat_ub(), m=1 if ubm else 0, hors=hors)
    J = [x for x in C if x["pe"] >= 8 and (H["tickets"].F_PEP if x.get("pep") else 3.0) <= x["c"] <= 10]
    out["tks"] = H["tickets"].faire([x for x in C if x["pe"] >= H["tickets"].S_PE] + fav, J, victoires(d, True), H["leg"])
    return out
# ------------------------------------------------------------------ le suivi : ce qu'on annoncait, ce qui est arrive
def note(p, a, co):
    """Ce qu'on garde d'un joueur avant le match, en plus des colonnes communes (table pj, colonne nx)."""
    o = {"s": p["sl"], "x": p["x"], "m": p["mu"]}; q = {c: [v["n"], v["q"], v["v"]] for c, v in ((a.get("pep") or {}).get(co) or {}).items() if str(v["id"]) == str(p["id"])}
    if q: o["q"] = q
    return json.dumps(o, separators=(",", ":"))
def resultat(mid):
    """{joueur: (rebonds, passes, points, 3 points)} d'un match termine, sinon None."""
    m = next((m for n in (0, 1, 2, 3, 4) for m in nba.jour((datetime.fromisoformat(nba.nuit()) - timedelta(days=n)).strftime("%Y-%m-%d"), 60 if not n else 3600) if m["id"] == str(mid)), None)
    if not m or m["etat"] != "FINAL": return None
    F = nba.feuille(mid, 1800); R = {p[0]: (p[6], p[7], p[5], p[8]) for t in F.values() for p in t["j"] if p[3]}; return R if len(R) >= 10 else None
def regle(DB, mid, res):
    for pid, nx in DB.q("SELECT pid,nx FROM pj WHERE lg='nba' AND mid=? AND jou IS NULL", (str(mid),), "all") or []:
        r = res.get(str(pid)); o = _js(nx)
        if r is None: DB.q("UPDATE pj SET jou=0 WHERE lg='nba' AND mid=? AND pid=?", (str(mid), pid)); continue
        o["r"] = list(r); DB.q("UPDATE pj SET g=?,a=?,jou=1,nx=? WHERE lg='nba' AND mid=? AND pid=?", (int(r[0]), int(r[1]), json.dumps(o, separators=(",", ":")), str(mid), pid))
def _js(t):
    try: o = json.loads(t) if isinstance(t, str) else (t or {}); return o if isinstance(o, dict) else {}
    except Exception: return {}
def lus(DB, mid):
    """{joueur: ((rebonds, passes, points, 3 pts) ou None, a joue)} : ce que le suivi sait d'un match."""
    return {str(p): (_js(nx).get("r"), j) for p, j, nx in DB.q("SELECT pid,jou,nx FROM pj WHERE lg='nba' AND mid=?", (str(mid),), "all") or []}
def juge(x, R, feuille=None):
    """-> "g", "p", "r" (rembourse) ou None (pas encore connu), pour un pari de joueur ou une double chance. feuille : resultat complet si le suivi n'a pas ce joueur."""
    P = [str(p) for p in (x.get("p2") or [x.get("pid")])]; k = str(x.get("k")); k = "p" + k[2:] if k[:2] == "db" else k; S = []
    for p in P:
        r = R.get(p)
        if r and r[1] is not None: S.append(None if not int(r[1]) else passe(k, r[0]))
        elif feuille is not None: S.append(passe(k, feuille[p]) if p in feuille else None)
        else: S.append("?")
    if any(s is True for s in S): return "g"
    if "?" in S: return None
    return "r" if all(s is None for s in S) else "p"
def lignes(DB, n=30000):
    """Le suivi NBA termine, pour « Les % sont-ils justes ? » : [(ligne pj, chances en %, reussi)] dans l'ordre rebonds, passes, points, 3 points."""
    out = []
    for r in DB.q("SELECT nom,eq,opp,night,dom,rep,orep,pw,pid,pep,nx FROM pj WHERE lg='nba' AND jou=1 AND nx IS NOT NULL ORDER BY night DESC LIMIT ?", (n,), "all") or []:
        o = _js(r[10])
        if not o.get("r") or not o.get("s"): continue
        out.append((r, tuple(o["x"]), tuple(o["r"][i] >= o["s"][i] for i in range(4)), o))
    return out
def pep_lignes(DB):
    """Les pepites NBA gardees avant les matchs, au format de pepites.bilan (une ligne par joueur, avec les mots en plus)."""
    out = []
    for lg, night, pid, nom, eq, opp, dom, jou, pep, nx in DB.q("SELECT lg,night,pid,nom,eq,opp,dom,jou,pep,nx FROM pj WHERE lg='nba' AND pep>0 AND nx IS NOT NULL ORDER BY night DESC LIMIT 6000", (), "all") or []:
        o = _js(nx); q = o.get("q") or {}; r = o.get("r")
        if not q: continue
        ok = {c: bool(r and r[Q[c]] >= v[0]) for c, v in q.items()}
        out.append((lg, night, pid, nom, eq, opp, dom, *[(q.get(c) or [0, 0])[1] for c in ("b", "a", "p")], 0, 0, jou, sum({"b": 1, "a": 2, "p": 4}[c] for c in q if c in "bap"), True,
                    {"ok": ok, "w": {c: texte(c + str(v[0])) for c, v in q.items()}, "f": "%d points, %d rebonds, %d passes" % (r[2], r[0], r[1]) if r else ""}))
    return out
