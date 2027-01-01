# -*- coding: utf-8 -*-
# =====================================================================
#  REPONDRE A UNE QUESTION  -  hockey, basket et foot
#
#  questions.py lit la question. Ici, la reponse est cherchee dans les donnees
#  que le site a deja (les memes % et les memes cotes que sur les pages), puis
#  ecrite en phrases courtes. Rien n'est garde. Rien n'est promis non plus : un % reste un %.
#  Les mots a expliquer et l'aide du site sont dans lexique.py, l'ecran dans barre.py.
#  Quand le site n'a pas compris, une IA peut aider : seulement si elle est allumee (ia.py).
# =====================================================================
import math, re, sys, threading, time
from datetime import date, datetime, timedelta

import arret, jour, lexique, mieux, questions, rapide, sujets, tickets
try: import ia          # le bot IA, eteint tant qu'il n'a pas de cle
except ImportError: ia = None
if ia is not None: lexique.IA = ia.voulu

H = {}                 # outils donnes par serveur.py (voir la fin de serveur.py)
def init(**k): H.update(k)
SPORTS = ("nhl", "nba", "foot", "magnus", "khl", "liiga"); HOCKEY = ("nhl", "khl", "liiga", "magnus")
NOM = {"nhl": "NHL", "khl": "KHL", "liiga": "Liiga", "magnus": "Ligue Magnus", "nba": "NBA", "foot": "foot"}
JOURS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre")
_C = {}; _T = threading.local()
def _mem(k, ttl, f):
    """Une petite memoire : la meme question posee deux fois ne recalcule rien."""
    z = _C.get(k)
    if z and time.time() - z[0] < ttl: return z[1]
    v = f(); _C[k] = (time.time(), v)
    if len(_C) > 400:
        for x in sorted(_C, key=lambda x: _C[x][0])[:200]: _C.pop(x, None)
    return v
def _safe(f, *a, **k):
    try: return f(*a, **k)
    except Exception as e: print("reponse KO", getattr(f, "__name__", "?"), type(e).__name__, str(e)[:120]); return None

# ---------------- ecrire ----------------
def pc(p): return "%d\u00a0%%" % max(1 if p > 0 else 0, min(99, tickets.ent(p)))
def co(c): return ("%.2f" % c).replace(".", ",") if c < 100 else "{:,.0f}".format(c).replace(",", "\u202f")
def eur(v): return (("%.2f" % v).replace(".", ",") if abs(v - round(v)) > .004 else "{:,.0f}".format(v).replace(",", "\u202f")) + "\u00a0€"
def nb(v, n=1): x = "%.*f" % (n, v); return (x.rstrip("0").rstrip(".") if "." in x else x).replace(".", ",")
def plur(n, un, des=None): return "%d %s" % (n, (des or un + "s") if n > 1 else un)
def maj(t): return t[:1].upper() + t[1:]
def bas(t): return t if t[1:2].isupper() else t[:1].lower() + t[1:]          # « Les Oilers sont... » -> « les Oilers sont... », mais « NHL » reste « NHL »
def liste(L, fin="et"): L = [str(x) for x in L if x]; return "" if not L else L[0] if len(L) == 1 else ", ".join(L[:-1]) + " " + fin + " " + L[-1]
def fois(p):
    """« environ 7 fois sur 10 »"""
    n = int(round(p / 10.0))
    return "Ça passe environ %d fois sur 10." % n if 1 <= n <= 9 else ("C'est rare : environ 1 fois sur %d." % max(2, int(round(100 / max(p, 1)))) if n < 1 else "")
def verdict(p): return "Oui, c'est probable" if p >= 69.5 else "Plutôt oui" if p >= 54.5 else "C'est du 50/50" if p >= 44.5 else "Plutôt non" if p >= 29.5 else "Peu probable" if p >= 14.5 else "Très peu probable"
def avis(Q, v):
    """« C'est risqué Suzuki buteur ? » : on repond avec le meme mot. Sinon : oui, plutot non..."""
    if not re.search(r" (?:risques?|risquee?s?|dangereu\w*) ", Q["T"]) or "ticket" in Q["F"]: return verdict(v)
    return "Pas trop risqué" if v >= 64.5 else "Un peu risqué" if v >= 49.5 else "C'est risqué" if v >= 19.5 else "C'est très risqué"
def quand(t, court=False):
    """« ce soir à 20:45 », « cette nuit à 01:00 », « demain à 19:00 », « samedi à 21:00 »"""
    if not t: return ""
    d = datetime.fromtimestamp(t, H["fuseau"]); n = (jour._jour(t) - jour._jour(time.time())).days; h = d.strftime("%H:%M"); nuit = d.hour < 6
    if n <= 0: q = "cette nuit" if nuit else "ce soir" if d.hour >= 18 else "aujourd'hui"; return q if court else q + " à " + h
    e = d - timedelta(hours=5); q = "demain" if n == 1 else JOURS[e.weekday()] if n < 7 else "le %d %s" % (e.day, MOIS[e.month - 1])
    if nuit and not court: return ("dans la nuit de %s à %s, à " % (JOURS[e.weekday()], JOURS[d.weekday()]) if n < 7 else "dans la nuit du %d au %d %s, à " % (e.day, d.day, MOIS[d.month - 1])) + h
    return q if court else q + " à " + h
def jour_txt(d):
    """Un jour, dans une phrase : « hier », « ce soir », « samedi », « le 3 janvier »"""
    n = (d - jour._jour(time.time())).days
    return {0: "ce soir", 1: "demain", 2: "après-demain", -1: "hier", -2: "avant-hier"}.get(n) or (JOURS[d.weekday()] if 0 < n < 7 else "le %d %s" % (d.day, MOIS[d.month - 1]))
def periode(j): return jour_txt(j["a"]) if j["a"] == j["b"] else "ce week-end" if (j["b"] - j["a"]).days == 1 else "cette semaine"
def le_jour(s):
    """« 2026-12-27 » -> « le 27 décembre » (ou « hier »)"""
    try: return jour_txt(datetime.strptime(str(s)[:10], "%Y-%m-%d").date())
    except ValueError: return ""

# les equipes : « les Canadiens », « le Lightning », « CSKA »
_ART = {"Lightning": "le ", "Kraken": "le ", "Wild": "le ", "Mammoth": "le ", "Heat": "le ", "Magic": "le ", "Thunder": "le ", "Jazz": "le ", "Avalanche": "l'"}
_ARF = {"PSG": "le ", "Paris FC": "le ", "Real Madrid": "le ", "Barcelona": "le ", "Betis": "le ", "Celta Vigo": "le ", "Rayo": "le ", "Bayern": "le ", "Bayern Munich": "le ", "Havre": "le ", "Juventus": "la ", "Lazio": "la ", "Atalanta": "l'", "Inter": "l'", "Atlético": "l'", "Athletic": "l'", "Ajax": "l'", "Benfica": "le ", "Spurs": "les ", "CSKA": "le ", "SKA": "le ", "Lokomotiv": "le ", "Spartak": "le ", "Dynamo Msk": "le ", "Dinamo Mn": "le ", "Torpedo": "le ", "Metallurg Mg": "le ", "Avangard": "l'"}
def _art(T): return _ART.get(T["n"], "les ") if T["s"] in ("nhl", "nba") else _ARF.get(T["n"], "")
def le(T): return _art(T) + T["n"]
def Le(T): return maj(le(T))
def de(T):
    a, n = _art(T), T["n"]
    if a: return {"les ": "des ", "le ": "du ", "la ": "de la ", "l'": "de l'"}[a] + n
    return "du " + n[3:] if n[:3] == "Le " else ("d'" if jour.nu(n)[:1] in tuple("aeiou") else "de ") + n
def au(T): a, n = _art(T), T["n"]; return {"les ": "aux ", "le ": "au ", "la ": "à la ", "l'": "à l'", "": "à "}[a] + n
def acc(T, des, un): return des if _art(T) == "les " else un          # « ont » ou « a »
def _court(s, n):
    m = str(n or "").split(" ")
    if s == "nba": return m[-1]
    return " ".join(m[-2:] if len(m) > 1 and m[-2] in ("Maple", "Blue", "Red", "Golden") else m[-1:]) if s == "nhl" else str(n or "")

# ---------------- les matchs, tous sports : A a gauche, B a droite, comme sur les affiches ----------------
def _don(s): return _safe(H["donnees"], s) or {}
def _pret(s): return bool(_safe(H["pret"], s))
def _foot(): return H["foot"]()
def cote_eq(s, lg, c):
    """Une equipe : son nom court, son nom entier, son logo."""
    c = str(c); e = (_foot().E[lg].eq.get(c) if s == "foot" else (_don(s).get("eq") or {}).get(c)) or {}
    n = (e.get("court") or e.get("nom") or e.get("ab") or "?") if s == "foot" else _court(s, e.get("nom") or c)
    return {"s": s, "lg": lg, "c": c, "n": n, "nom": e.get("nom") or n, "lo": e.get("logo") or "", "e": e}
def _live(s):
    L = _safe(H["live"], s) or []
    return {str(g.get("id")): g for g in L if isinstance(g, dict) and g.get("id")}
def _norm(s, a, d, L):
    g = L.get(str(a.get("id"))) or {}; t = H["sec"](a.get("utc")); et = {"LIVE": "live", "CRIT": "live", "FINAL": "fin", "OFF": "fin"}.get(g.get("etat"), "pre")
    if et == "pre" and t and time.time() - t > 4.5 * 3600: et = "fin"
    A, B = cote_eq(s, s, a["ext"]), cote_eq(s, s, a["dom"]); pb = a.get("pd")
    if pb is not None: B["p"] = tickets.ent(pb); A["p"] = 100 - B["p"]
    A["x"], B["x"] = a.get("xe"), a.get("xd")
    if et != "pre" and g: A["b"], B["b"] = int(g.get("se") or 0), int(g.get("sd") or 0)
    return {"s": s, "lg": s, "id": str(a.get("id")), "d": str(a.get("night") or d), "t": t, "h": a.get("heure") or "", "A": A, "B": B, "N": None, "et": et, "m": "%s|%s@%s" % (a.get("night") or d, a["ext"], a["dom"]), "a": a, "g": g}
def _norm_foot(lg, m, calc=True):
    F = _foot(); A, B = cote_eq("foot", lg, m["h"]), cote_eq("foot", lg, m["a"]); st = m.get("st")
    M = {"s": "foot", "lg": lg, "id": str(m["eid"]), "d": m["date"], "t": H["sec"](m.get("utc")), "h": F.heure_paris(F.iso_utc(m.get("utc"))), "A": A, "B": B, "N": None, "et": {"in": "live", "post": "fin", "rep": "rep"}.get(st, "pre"), "m": "%s|%s|%s" % (lg, m["eid"], m["date"]), "f": m, "a": {}}
    if st in ("in", "post") and m.get("bh") is not None: A["b"], B["b"] = m["bh"], m["ba"]
    r = _safe(F.analyse_complet, lg, m) if calc and st != "rep" else None
    if r: A["p"], M["N"], B["p"] = r["p1"], r["pn"], r["p2"]; A["x"], B["x"] = r["xh"], r["xa"]; M["a"] = r
    return M
def _tous_hockey(s):
    def go():
        D = _don(s); L = _live(s); R = [_norm(s, a, D.get("night") or "", L) for a in D.get("an") or [] if a.get("id")]; vu = {M["id"] for M in R}
        for z in _safe(H["avenir"], s) or []: R += [_norm(s, a, str(z.get("date") or ""), {}) for a in z.get("games") or [] if a.get("id") and str(a["id"]) not in vu]
        return sorted(R, key=lambda M: (M["t"], M["id"]))
    return _mem(("m", s), 12, go)
def matchs(s, j=None, lg=None, maxc=14):
    """Les matchs d'un sport entre deux jours, du plus tot au plus tard. maxc : au foot, le nombre de matchs calcules (les autres : l'heure seulement)."""
    if s != "foot": return [M for M in _tous_hockey(s) if j is None or (M["t"] and j[0] <= jour._jour(M["t"]) <= j[1])]
    F = _foot()
    if F is None: return []
    a, b = (str(x) for x in (j or (jour._jour(time.time()), jour._jour(time.time()) + timedelta(days=7))))
    V = sorted(((x, m) for x in ([lg] if lg else F.LG_IDS) for m in list(F.E[x].m.values()) if a <= (m.get("date") or "") <= b), key=lambda z: (z[1].get("utc") or "", F.LG_IDS.index(z[0]), z[1]["eid"]))
    return _mem(("mf", a, b, lg, maxc), 12, lambda: [_norm_foot(x, m, i < maxc) for i, (x, m) in enumerate(V[:60])])
def prochain(s, c, lg=""):
    """Le match en cours d'une equipe, sinon le prochain. None s'il n'y en a pas de connu."""
    if s != "foot": return next((M for M in _tous_hockey(s) if c in (M["A"]["c"], M["B"]["c"]) and M["et"] in ("pre", "live")), None)
    F = _foot(); a = str(jour._jour(time.time()) - timedelta(days=1)); V = [(m.get("utc") or "", x, m) for x in dict.fromkeys(list(F.comps_de(c)) + ([lg] if lg in F.E else [])) for m in list(F.E[x].m.values()) if c in (m["h"], m["a"]) and m.get("st") in ("pre", "in") and (m.get("date") or "") >= a]
    if not V: return None
    _u, x, m = min(V, key=lambda z: z[0]); return _norm_foot(x, m)
def plus_loin(s, c):
    """« Le prochain match : samedi a 01:00 contre le Wild » quand il est trop loin pour etre deja calcule ; « » sinon."""
    for dom, ext, u in (_safe(H["loin"], s) or [] if s != "foot" else []):
        t = H["sec"](u)
        if c in (dom, ext) and t > time.time(): return "Le prochain match : %s contre %s." % (quand(t), le(cote_eq(s, s, ext if c == dom else dom)))
    return ""
PLUS_TARD = "Les % arrivent environ deux jours avant."
def cinq(s, c):
    """Les 5 derniers resultats d'une equipe. NHL : celles qui ne jouent pas ce soir n'en ont pas dans les donnees du soir, on lit leur calendrier a cote."""
    L = ((_don(s).get("eq") or {}).get(c) or {}).get("last5") or []
    if L or s != "nhl" or not H.get("cinq"): return L
    k = ("cinq", c); v = _C.get(k)
    if not v or time.time() - v[0] > 900:
        def lit():
            x = H["cinq"](c)
            if x: _C[k] = (time.time(), x)
        rapide.a_cote("question equipe nhl " + c, lit, 3.0); v = _C.get(k)
    return v[1] if v else []
def dernier(s, c, lg="", j=""):
    """Le dernier resultat d'une equipe : (jour, adversaire, ses buts, ceux d'en face, id du match). Celui de ce soir s'il est fini. j : « hier », meme si l'equipe a deja rejoue ce soir."""
    if s == "foot":
        F = _foot(); V = _safe(F._tous, lg, c) or []
        if not V: return None
        m, x = V[-1]; h = m["h"] == c; return m["date"], cote_eq("foot", x if x in F.E else lg, m["a"] if h else m["h"]), m["bh"] if h else m["ba"], m["ba"] if h else m["bh"], str(m["eid"])
    G = (_safe(H["hier"], s) or {}).get("games") or []
    for M in _tous_hockey(s)[::-1]:
        if j and any(c in (g["ext"], g["dom"]) and g.get("night") == j for g in G): break
        if M["et"] == "fin" and c in (M["A"]["c"], M["B"]["c"]) and M["A"].get("b") is not None: x, y = (M["A"], M["B"]) if M["A"]["c"] == c else (M["B"], M["A"]); return M["d"], y, x["b"], y["b"], M["id"]
    for g in G:
        if c in (g["ext"], g["dom"]): v = g.get("lv") or {}; h = g["dom"] == c; return g.get("night") or "", cote_eq(s, s, g["ext"] if h else g["dom"]), int(v.get("sd" if h else "se") or 0), int(v.get("se" if h else "sd") or 0), str(g.get("id"))
    z = cinq(s, c); z = max(z, key=lambda x: str(x.get("d") or "")) if z and z[0].get("d") else (z[0] if z else None)
    return (z.get("d") or "", cote_eq(s, s, z.get("opp")), z.get("ts"), z.get("os"), "") if z else None

# ---------------- un joueur dans un match ----------------
def dans(M, pid):
    """(le joueur, « A » ou « B ») dans un match ; (None, None) s'il n'y est pas."""
    for k, c in ((("jh", "A"), ("ja", "B")) if M["s"] == "foot" else (("je", "A"), ("jd", "B"), ("jxe", "A"), ("jxd", "B"))):
        for p in M["a"].get(k) or []:
            if str(p.get("id")) == pid: return p, c
    return None, None
CHAMP = {"b": ("but", 0), "a": ("passe", 1), "p": ("point", 2), "2": ("p2", 3)}; CHAMP_F = {"b": "but", "a": "passe", "d": "dec", "2": "dbl"}
def chance(M, p, k):
    """Le % d'un pari sur un joueur, le meme que sur les pages. None si le site ne le calcule pas."""
    if M["s"] == "nba": return max(1.0, min(99.0, H["nba_pct"](p, k))) if p.get("mu") and re.match(r"^[bap2]\d{1,2}$", k) else None
    if M["s"] == "foot": n, v = p.get(CHAMP_F.get(k)), (p.get("pr") or {}).get(k)
    else: q = CHAMP.get(k); n = p.get(q[0]) if q else None; x = p.get("x"); v = x[q[1]] if q and isinstance(x, list) and len(x) >= 4 else None
    return None if n is None else tickets.comme(v, n) if v is not None else float(n)
def moins(x, n):
    """La chance d'en faire au moins n quand on connait la chance d'en faire au moins 1 (loi de Poisson) : 2 buts, 3 buts..."""
    l = -math.log(max(1e-6, 1 - min(.99, x / 100.0))); return 100 * (1 - sum(math.exp(-l) * l ** i / math.factorial(i) for i in range(n)))
_PNCE = {"nhl": {"a": (.765, 1.035), "p": (.744, 1.018), "2": (.493, 1.57)}, "foot": {"b": (.56, 1.5), "d": (.518, 1.124), "a": (.442, 1.83), "2": (.374, 4.15)}}
def cote_estimee(s, p, k):
    """La meme formule que la page « Mon ticket » (pnCoteE)."""
    p = max(.012, min(.97, p / 100.0)); c = p ** -.88; z = _PNCE.get(s, {}).get(k)
    if z: c = min(c, z[1] / p ** z[0])
    s = .01 if c < 2 else .05 if c < 4 else .1 if c < 10 else .5 if c < 20 else 1; return max(1.05, min(50.0, round(round(c / s) * s, 2)))
def pronos(s): return [D for D in _safe(H["pronos"], s) or [] if isinstance(D, dict)]
def _index_pronos(s):
    D = pronos(s); k = ("ip", s); z = _C.get(k)
    if z and len(z[1]) == len(D) and all(a is b for a, b in zip(z[1], D)): return z[2]
    I = {}
    for d in D:
        for x in [x for S in d.get("sec") or [] for x in S.get("p") or [] if isinstance(x, dict)] + [x for x in (d.get("tks") or {}).get("b") or [] if isinstance(x, dict)]: I.setdefault((str(x.get("mid")), str(x.get("pid")), str(x.get("k"))), x)
    _C[k] = (time.time(), D, I); return I
def cote(M, pid, k, p):
    """(la cote, 1 si c'est une vraie cote lue sur un site de paris) : dans le meme ordre que la page « Mon ticket »."""
    x = _index_pronos(M["s"]).get((M["id"], pid, k))
    if x and x.get("ub") and (x.get("c") or 0) > 1: return x["c"], 1
    T = ((_safe(H["uo"], M["s"]) or {}).get(M["id"]) or {}).get(pid) or []; i = ({"b": 0, "d": 1, "a": 2, "2": 3, "v": 0, "n": 0, "dc": 1} if M["s"] == "foot" else {"b": 0, "a": 1, "p": 2, "2": 3, "v": 0}).get(k)
    if i is not None and len(T) > i and float(T[i] or 0) > 1: return float(T[i]), 1
    return (x["c"], 0) if x and (x.get("c") or 0) > 1 else (cote_estimee(M["s"], p, k), 0)
def pari(M, pid, k, p, r=""):
    """Un pari complet, pret a afficher et a mettre dans « Mon ticket »."""
    c, ub = cote(M, pid, k, max(1, min(99, tickets.ent(p)))); f = H["pari"]([M["lg"], M["d"], M["id"], pid, k, max(1, min(99, tickets.ent(p))), c, ub])
    if not f: return None
    f.update(s=M["s"], pe=round(p, 1), r=r, q=jour._quand(M["t"], time.time()) if M["t"] else "")
    if not f["h"]: f["h"] = M["h"]
    if not f["u"] and M["t"]: f["u"] = datetime.fromtimestamp(M["t"], H["fuseau"]).isoformat()
    return f
def pari_eq(M, c, k="v"):
    """Le pari sur une equipe : v gagne, dc gagne ou nul, n match nul (foot)."""
    T = M["A"] if M["A"]["c"] == c else M["B"]; p = M["N"] if k == "n" else T.get("p")
    if p is None: return None
    if k == "dc": p += M["N"] or 0
    return pari(M, "eq:N" if k == "n" else "eq:" + c, k, float(p))
VERBE = {"b": "marquer", "a": "faire une passe décisive", "p": "faire au moins un point", "2": "faire 2 points ou plus", "d": "marquer ou faire une passe", "v": "gagner", "n": "finir à égalité", "dc": "gagner ou faire match nul"}
def verbe(s, k):
    if s == "foot" and k == "2": return "marquer 2 buts ou plus"
    m = re.match(r"^([bap2])(\d{1,2})$", k) if s == "nba" else None
    if m: v, un, des = {"b": ("prendre", "rebond", "rebonds"), "a": ("faire", "passe", "passes"), "p": ("marquer", "point", "points"), "2": ("mettre", "panier à 3 points", "paniers à 3 points")}[m.group(1)]; n = int(m.group(2)); return "%s %d %s ou plus" % (v, n, des if n > 1 else un)
    return VERBE.get(k, k)
def genre(s, k, Q=None, p=None):
    """Le pari du site qui correspond aux mots de la question. NBA : le palier demande, sinon celui que le site propose pour ce joueur."""
    if s == "nba":
        g = {"r": "b", "3": "2", "a": "a"}.get(k, "p"); u = {"b": ("r", ""), "a": ("a", ""), "p": ("p", "b", ""), "2": ("p", "b", "")}[g]
        v = next((v for v, x in (Q or {}).get("N") or [] if (x in u or x == "plus") and 0 < v <= 70 and not (g == "2" and v == 3 and "3" == k)), None)
        if v is not None: return g + str(max(1, int(math.ceil(v)) if v != int(v) else int(v)))
        n = (p or {}).get("sl"); i = "bap2".index(g); return g + str(int(n[i])) if isinstance(n, list) and len(n) > i else None
    if k in ("r", "3"): return None
    if s == "foot": return {"p": "d"}.get(k, k)
    return {"d": "p"}.get(k, k)
def etat(M, p):
    """(« abs », « inc » ou « ok », la raison) : ce joueur devrait-il jouer ?"""
    if p is None: return "abs", ""
    s = M["s"]
    if s == "foot":
        if p.get("ab"): return "abs", str(p["ab"]) if isinstance(p["ab"], str) else ""
        if p.get("off") == 1: return "ok", "titulaire dans la composition officielle"
        if p.get("off") == 0: return "inc", "commence sur le banc"
        return ("inc", "pas souvent titulaire en ce moment") if p.get("tit") == 0 else ("ok", "")
    if p.get("ab"): return "abs", str(p.get("bl") or "")
    if p.get("bl"): return "inc", str(p["bl"]).lower()
    if p.get("rs") and s != "nba": return "inc", "pas dans l'alignement prévu"
    if p.get("mq"): return "inc", "a manqué " + ("le dernier match" if int(p["mq"]) == 1 else "les %d derniers matchs" % int(p["mq"])) if str(p["mq"]).isdigit() else "place incertaine"
    return "ok", ""

# ---------------- les noms ----------------
def _soir():
    """Les equipes qui jouent bientot (pour deviner de qui on parle)."""
    def go():
        a = jour._jour(time.time()); E = set()
        for s in ("nhl", "khl", "liiga", "magnus", "nba"):
            for M in _tous_hockey(s) if _don(s) else []:
                if M["et"] != "fin" and M["t"] and jour._jour(M["t"]) <= a: E |= {(s, M["A"]["c"]), (s, M["B"]["c"])}
        F = _foot()
        if F is not None: E |= {("foot", t) for x in F.LG_IDS for m in list(F.E[x].m.values()) if m.get("date") == str(a) and m.get("st") in ("pre", "in") for t in (m["h"], m["a"])}
        return E
    return _mem("soir", 120, go)
def _joue(E): return lambda z: (z[1], z[4] if z[3] == "t" else (z[11] if len(z) > 11 else "")) in E
def cle(z): return "%s|%s|%s" % (z[3], z[2], z[4])
def lien(z): return [z[3], z[2], z[4]]
def _photo(L):
    P = _safe(H["photos"], [z for z in L if z[3] == "p"]) or {}
    return {cle(z): P.get((z[2], z[4])) or z[7] for z in L}
def equipe_de(z): return z[4] if z[3] == "t" else str(z[11] if len(z) > 11 else "")
def fam(z):
    """Le nom court d'un joueur : « MacKinnon » (en KHL, le nom de famille est ecrit en premier)."""
    n = z[5]; i = n.find(" "); return n if i < 0 or z[3] == "t" else n[:i] if z[1] == "khl" else n[i + 1:]
def _nomj(z):
    """« Okulov Konstantin » -> « Konstantin Okulov »"""
    m = z[5].split(" "); return " ".join(m[1:] + m[:1]) if z[1] == "khl" and len(m) > 1 else z[5]

# ---------------- une reponse ----------------
def R(t, **k): return dict({"ok": True, "t": t}, **{a: b for a, b in k.items() if b not in (None, [], {}, "")})
def _match(M):
    """Une affiche, avec les logos."""
    c = lambda T: {"n": T["n"], "lo": T["lo"], "p": T.get("p"), "b": T.get("b")}
    g = M.get("g") or {}; tx = ""
    if M["et"] == "live":
        tx = "en cours" + ((", %se %s" % (g["per"], "quart-temps" if M["s"] == "nba" else "période") if (g.get("per") or 0) in (2, 3, 4) else ", 1er quart-temps" if M["s"] == "nba" and g.get("per") == 1 else ", 1re période" if g.get("per") == 1 else ", prolongation" if g.get("per") else "") if M["s"] != "foot" else (", " + str(M["f"].get("clk")) if M["f"].get("clk") else ""))
        if g.get("inter") and g.get("per") in (1, 2, 3): tx = "terminé" if g["per"] == 3 and g.get("se") != g.get("sd") else "pause après la %s période" % ("1re" if g["per"] == 1 else "%de" % g["per"])
    elif M["et"] == "fin": tx = "terminé"
    elif M["et"] == "rep": tx = "reporté"
    else: tx = quand(M["t"])
    return {"s": M["s"], "m": M["m"], "lg": M["lg"], "q": maj(tx), "et": M["et"], "A": c(M["A"]), "B": c(M["B"]), "N": M["N"]}
def _va(txt, s, v): return [txt, "va", s, v]
def _sp(s): return "le foot" if s == "foot" else "la " + NOM[s]
def _dans_sp(S): return "" if len(S) != 1 else " au foot" if S[0] == "foot" else " en " + NOM[S[0]]
def ouverts(M): return M["et"] == "pre" and M["t"] > time.time() + 60

# ---------------- joueurs ----------------
def _raisons(M, z, p, k):
    """Pourquoi ce % : les raisons deja ecrites pour les pronos, sinon les chiffres du match."""
    x = _index_pronos(M["s"]).get((M["id"], z[4], k)) or {}; W = [re.sub(r"^[^\w«»]+\s*", "", str(w)) for w in x.get("why") or []]
    T, O = (M["A"], M["B"]) if dans(M, z[4])[1] == "A" else (M["B"], M["A"]); s = M["s"]
    def nom(m):          # « CGY concede » -> « les Flames concedent » : personne ne connait tous les codes
        X = O if m.group(1) == O["c"] else T if m.group(1) == T["c"] else None
        return m.group(0) if X is None else le(X) + " " + (m.group(2) if acc(X, "a", "b") == "b" else {"concède": "concèdent", "encaisse": "encaissent", "a": "ont"}[m.group(2)])
    W = [maj(re.sub(r"\b([A-ZÄÖÅ]{2,4}) (concède|encaisse|a)\b", nom, w)).rstrip(".") + "." for w in W if len(w) > 8][:3]
    if W: return W
    W = []; f = p.get("fx") or []
    if s in HOCKEY:
        f5 = p.get("f5") or []; ts = p.get("ts") or []
        if len(f5) > 3 and f5[0]: W.append("Sur les %d derniers matchs : %s et %s." % (f5[0], plur(f5[1], "but"), plur(f5[2], "passe")))
        elif len(ts) > 2 and ts[2]: W.append("Cette saison : %s en %s." % (plur(ts[0], "but"), plur(ts[2], "match")))
        if "1er" in str(p.get("poste") or ""): W.append("Joue dans le 1er trio, celui qui a le plus de temps de jeu.")
        b = (O["e"] or {}).get("bcm")
        if b: W.append("%s %s %s buts par match : %s." % (Le(O), acc(O, "prennent", "prend"), nb(b), "c'est beaucoup" if b >= 3.25 else "c'est peu" if b <= 2.65 else "c'est dans la moyenne"))
    elif s == "nba":
        mu = p.get("mu") or []
        if len(mu) > 2: W.append("Le site attend environ %d points, %s rebonds et %s passes." % (round(mu[2]), nb(mu[0]), nb(mu[1])))
        if p.get("mn"): W.append("Temps de jeu prévu : %d minutes." % p["mn"])
    else:
        if T.get("x") is not None: W.append("%s devrait marquer environ %s but%s." % (Le(T), nb(T["x"]), "s" if round(T["x"], 1) >= 2 else ""))
        if p.get("min"): W.append("Temps de jeu prévu : %d minutes." % p["min"])
    F = {"def": ("La défense en face est fragile.", "L'équipe en face défend bien."), "role": ("Plus de temps de jeu que d'habitude en ce moment.", "Moins de temps de jeu que d'habitude en ce moment."), "gar": ("Le gardien en face est battable.", "Le gardien en face est solide."), "fat": ("L'équipe en face a joué hier.", "Son équipe a joué hier."), "dom": ("Match à domicile.", "Match à l'extérieur.")}
    if s == "magnus": F["role"] = ("Souvent sur la glace quand son équipe marque, en ce moment.", "Moins souvent sur la glace quand son équipe marque, en ce moment.")      # le temps de jeu n'est pas publie
    i = {"b": 1, "a": 2, "p": 3}.get(k[:1], 3)
    for q in sorted((q for q in f if isinstance(q, (list, tuple)) and len(q) > i and q[0] in F), key=lambda q: -abs(math.log(max(.05, float(q[i]) or 1)))):
        if abs(float(q[i]) - 1) >= .03 and len(W) < 3: W.append(F[q[0]][0 if q[i] > 1 else 1])
    return W[:3]
def _fiche(z, s=3.0):
    """La fiche de la saison, lue a cote : la reponse n'attend pas plus de s secondes."""
    k = ("fiche", z[1], z[2], z[4]); v = _C.get(k)
    if v and time.time() - v[0] < 900: return v[1]
    def lit():
        d = H["fiche"](z[1], z[2], z[4])
        if d: _C[k] = (time.time(), d)
    rapide.a_cote("question fiche %s %s" % (z[1], z[4]), lit, s); v = _C.get(k); return v[1] if v else None
def tous_les(n, m, un, des):
    """« 1 but tous les 3 matchs » : la moyenne dite avec des matchs entiers (meme regle que moF, panier.py)"""
    r = m / n; v = n / m
    if r > 40: return "%s en %d matchs" % (plur(n, un, des), m)
    if r < .95: return "%s %s par match" % (nb(v), des if v >= 1.95 else un)
    return "1 %s par match" % un if r < 1.2 else "2 %s tous les 3 matchs" % des if r < 1.75 else "1 %s tous les 2 matchs" % un if r < 2.25 else "2 %s tous les 5 matchs" % des if r < 2.75 else "1 %s tous les %d matchs" % (un, int(r + .5))
def _moyenne(b, a, g, k=None):
    """la phrase « en moyenne » d'un joueur : buts, passes, matchs"""
    if g < 5 or not (a or b): return []
    L = [tous_les(b, g, "but", "buts")] if b else []; P = [tous_les(a, g, "passe", "passes")] if a else []
    L = P + L if k == "a" else L + P; q = re.compile(r" (par match|tous les \d+ matchs)$"); z = [(q.search(x) or [0, ""])[1] for x in L]
    if len(L) == 2 and z[0] and z[0] == z[1]: L[0] = q.sub("", L[0])
    return ["En moyenne : %s." % " et ".join(L)]
def _saison(z, k=None):
    """(phrase principale, petites phrases) de la saison d'un joueur ; None si la fiche n'est pas arrivee."""
    F = _fiche(z); n = _nomj(z); s = z[1]
    if not F: return None
    if s == "nba":
        m = F.get("moy") or {}; g = int(m.get("n") or 0)
        if not g: return "%s n'a pas encore joué cette saison." % n, []
        L = [x for x in F.get("games") or [] if x.get("p") is not None][:5]
        return ("%s cette saison : %s paniers à 3 points par match." % (n, nb(m.get("2") or 0)) if k == "3" else "%s cette saison : %s points, %s rebonds et %s passes par match." % (n, nb(m.get("p") or 0), nb(m.get("b") or 0), nb(m.get("a") or 0))), ["%s joués, %s minutes par match." % (plur(g, "match"), nb(m.get("min") or 0, 0))] + (["Ses %d derniers matchs : %s %s." % (len(L), liste([int(x.get({"r": "b", "a": "a", "3": "2"}.get(k, "p")) or 0) for x in L]), {"r": "rebonds", "a": "passes", "3": "paniers à 3 points"}.get(k, "points"))] if len(L) > 1 else [])
    if s == "foot":
        S = F.get("S") or {}; g = int(S.get("mj") or 0); L = (F.get("der") or [])[:5]
        if not g: return "%s n'a pas encore joué cette saison." % n, []
        a, b = plur(S.get("g") or 0, "but"), plur(S.get("a") or 0, "passe décisive", "passes décisives"); MO = _moyenne(int(S.get("g") or 0), int(S.get("a") or 0), g, k)
        return ("%s a marqué %s en %s cette saison%s." % (n, a, plur(g, "match"), ", avec " + b if S.get("a") else "") if k in ("b", None, "d") else "%s a fait %s en %s cette saison, avec %s." % (n, b, plur(g, "match"), a)), MO + (["Ses %d derniers matchs, toutes compétitions : %s et %s." % (len(L), plur(sum(x.get("g") or 0 for x in L), "but"), plur(sum(x.get("a") or 0 for x in L), "passe"))] if len(L) > 1 else [])
    if s == "nhl":
        c = F.get("cur") or {}; g, b, a, p = (int(c.get(q) or 0) for q in ("gamesPlayed", "goals", "assists", "points")); L = F.get("last") or []
        if c.get("savePctg") is not None and not c.get("shots"): return "%s cette saison : %s, %s, %s\u00a0%% d'arrêts." % (n, plur(g, "match"), plur(int(c.get("wins") or 0), "victoire"), nb(100 * float(c["savePctg"]))), ["%s buts encaissés par match." % nb(float(c.get("goalsAgainstAvg") or 0), 2)]
    else:
        v = {x.get("id"): x.get("v") for x in F.get("stats") or [] if isinstance(x, dict)}; g = int(float(v.get("gp") or 0)); b, a = int(F.get("g") or 0), int(F.get("a") or 0); p = b + a; L = F.get("games") or []
    if not g: return "%s n'a pas encore joué cette saison." % n, []
    L = L[:5]; t = {"b": "%s a marqué %s en %s cette saison." % (n, plur(b, "but"), plur(g, "match")), "a": "%s a fait %s en %s cette saison." % (n, plur(a, "passe"), plur(g, "match"))}.get(k) or "%s a %s en %s cette saison : %s et %s." % (n, plur(p, "point"), plur(g, "match"), plur(b, "but"), plur(a, "passe"))
    D = ["Avec %s et %s." % ((plur(a, "passe") if k == "b" else plur(b, "but")), plur(p, "point"))] if k in ("b", "a") else []
    D = _moyenne(b, a, g, k) + D
    if len(L) > 1: D.append("Ses %d derniers matchs : %s et %s." % (len(L), plur(sum(int(x.get("g") or 0) for x in L), "but"), plur(sum(int(x.get("a") or 0) for x in L), "passe")))
    return t, D
def _fait(s, r):
    """Ce qu'un joueur a fait dans un match : r = {b, a} ou, en NBA, {r, a, p}"""
    if s == "nba": return "%s, %s et %s" % (plur(int(r.get("p") or 0), "point"), plur(int(r.get("r") or 0), "rebond"), plur(int(r.get("a") or 0), "passe"))
    b, a = int(r.get("b") or 0), int(r.get("a") or 0)
    return liste([plur(b, "but") if b else "", plur(a, "passe") if a else ""]) or "ni but ni passe"
def _fait1(s, r, g):
    """Au basket, seulement le chiffre qui compte pour ce pari (g : « p20 », « b10 »...) ; au hockey et au foot, tout ce qu'il a fait."""
    if s != "nba" or not g: return _fait(s, r)
    i = "bap2".index(g[0]); return plur(int(r.get("rapt"[i]) or 0), *(("rebond",), ("passe",), ("point",), ("panier à 3 points", "paniers à 3 points"))[i])
def _maintenant(M, pid):
    """Ce qu'il a deja fait dans le match en cours ou fini ce soir (le meme direct que les chances du moment, dans arret.py). None si on ne sait pas."""
    g = M.get("g") or {}
    if M["et"] not in ("live", "fin"): return None
    if M["s"] == "nba": q = (g.get("j") or {}).get(pid); return None if not g.get("j") else {"r": q[2], "a": q[3], "p": q[1], "t": q[4]} if q else {}
    if M["s"] == "foot": V = [(e.get("p"), [e.get("ap")]) for e in _foot().evs(M["f"]) if e.get("k") in ("but", "pen")]
    elif g: V = [(b.get("id"), b.get("aid") or []) for b in g.get("goals") or [] if not b.get("so")]
    else: return None
    return {"b": sum(1 for b, _a in V if str(b or "") == pid), "a": sum(1 for _b, a in V if pid in [str(i or "") for i in a])}
def _dernier_match(z, hier=False):
    """(jour, adversaire, ce qu'il a fait, a-t-il joue) de son dernier match."""
    s, pid, c = z[1], z[4], equipe_de(z)
    if s != "foot":
        for M in _tous_hockey(s):          # le match de ce soir, deja fini
            if M["et"] == "fin" and c in (M["A"]["c"], M["B"]["c"]) and M["A"].get("b") is not None:
                r = _maintenant(M, pid)
                if r is not None: return M["d"], M["B"] if M["A"]["c"] == c else M["A"], r, bool(r)
        h = _safe(H["hier"], s) or {}
        for g in h.get("games") or []:
            if c not in (g["ext"], g["dom"]): continue
            O = cote_eq(s, s, g["ext"] if g["dom"] == c else g["dom"]); v = g.get("lv") or {}
            if s == "nba": q = (v.get("j") or {}).get(pid); return h.get("night"), O, {"p": q[1], "r": q[2], "a": q[3]} if q and len(q) > 3 else {}, bool(q)
            G = v.get("goals") or []; b = sum(1 for x in G if str(x.get("id") or "") == pid and not x.get("so")); a = sum(1 for x in G if pid in [str(i) for i in x.get("aid") or []]); j = next((p for q in ("je", "jd") for p in g.get(q) or [] if str(p.get("id")) == pid), None)
            return h.get("night"), O, {"b": b, "a": a}, bool(b or a or (j and j.get("jou"))) if not (j and j.get("jou") is None) else None
        if hier: return h.get("night"), None, {}, False
    F = _fiche(z)
    if not F: return None
    if s == "foot":
        x = (F.get("der") or [None])[0]
        return (x["d"], cote_eq("foot", x["lg"] if x.get("lg") in _foot().E else z[2], x["o"]), {"b": x["g"], "a": x["a"]}, True) if x else None
    x = ((F.get("last") if s == "nhl" else F.get("games")) or [None])[0]
    return (x.get("d"), cote_eq(s, s, x.get("o")), {"b": x.get("g"), "a": x.get("a"), "p": x.get("p"), "r": x.get("b")} if s != "nba" else {"p": x.get("p"), "r": x.get("b"), "a": x.get("a")}, x.get("min") not in (0, "0", "") if s == "nba" else True) if x else None

def _paris_joueur(M, z, p, k, n=3):
    """Le pari demande, puis les autres paris du meme joueur."""
    s = M["s"]; K = [k] + [x for x in (("p", "b", "a", "2") if s in HOCKEY else ("b", "d", "a")) if x != k] if s != "nba" else [k] + [genre("nba", g, None, p) for g in ("p", "r", "a", "3")]; L = []
    for x in dict.fromkeys(q for q in K if q):
        c = chance(M, p, x)
        if c and (x == k or not L or c >= 4) and (s != "nba" or x == k or x[0] != k[0]):
            f = pari(M, z[4], x, c)
            if f: L.append(f)
        if len(L) >= n: break
    return L
_COMB = re.compile(r" combien (?:de |d )?(?:points?|rebonds?|passes?|paniers?|tirs? a 3|3 points) | (?:marquer?|marquera|met|mettre|mettra|prendre?|prendra|faire|fera|fait|finir|finira) (?:a |avec )?combien ")
def _nombre(e, i):
    """Basket : « environ 22 points », « environ 11,5 rebonds » (i : la place dans « bap2 »)."""
    v = nb(round(e), 0) if i == 2 or e >= 14.5 or (e > .8 and abs(e - round(e)) < .15) else nb(e, 1); u = (("rebond", "rebonds"), ("passe", "passes"), ("point", "points"), ("panier à 3 points", "paniers à 3 points"))[i]
    return "environ %s %s" % (v, u[1] if float(v.replace(",", ".")) >= 2 else u[0])
def _combien(Q, z, M, p, k, O, A, voir):
    """Basket, « combien de points pour Maxey ? » : un nombre d'abord, le % ensuite."""
    mu, i = p.get("mu"), "bap2".index(k[0]); v = chance(M, p, k); r = _maintenant(M, z[4]) if M["et"] == "live" else {}; n = _nomj(z)
    if not isinstance(mu, list) or len(mu) <= i or v is None or r is None or M["et"] not in ("pre", "live"): return None
    s_ = ["Et pour les rebonds ?" if k[:1] != "b" else "Et pour les points ?", "Qui va gagner ?"]; T = re.sub(r" (?:paniers?|tirs?) a 3(?: points?)? | 3 points ", " trois ", Q["T"])
    P = [x for x, y in ((2, " points? "), (0, " (?:rebonds?|rebs?) "), (1, " passes? "), (3, " trois ")) if re.search(y, T)]
    if len(P) > 1 and len(mu) > 3:
        f = arret.temps(M) if M["et"] == "live" else 1; l = liste([_nombre(float(r.get("rapt"[x]) or 0) + mu[x] * f, x).replace("environ ", "") for x in P])
        if M["et"] == "live": return R("%s devrait finir avec environ %s." % (n, l), d=["Pour le moment : %s." % _fait("nba", r)], E=[_match(M)], a=voir, s=s_[1:])
        e, x = etat(M, p); return R("%s : environ %s %s contre %s." % (n, l, quand(M["t"], True), le(O)), d=([A] if A else []) + (["Attention, présence pas certaine : %s." % x] if e == "inc" else []), L=_paris_joueur(M, z, p, k), a=voir, s=["Pourquoi ?"] + s_[1:])
    if M["et"] == "live":
        a = float(r.get("rapt"[i]) or 0); e = a + mu[i] * arret.temps(M); y = en_jeu(M, z[4], k, v)
        if e < .5: return None
        return R("%s devrait finir avec %s." % (n, _nombre(e if i != 2 and e - a < 3 and a < 14 else round(e), i)), d=["Pour le moment : %s." % _fait1("nba", r, k), "Encore %s de chances de %s." % (pc(y["p"]), verbe("nba", k)) if y and y.get("r") != "g" and 0 < y["p"] < 100 else "Avant le match, le site attendait %s." % _nombre(mu[i], i)], E=[_match(M)], a=voir, c={"k": Q["k"]}, s=s_)
    if mu[i] < .5: return None
    e, x = etat(M, p)
    return R("%s : %s %s contre %s." % (n, _nombre(mu[i], i), quand(M["t"], True), le(O)), d=([A] if A else []) + (["Attention, présence pas certaine : %s." % x] if e == "inc" else []) + ["%s de chances de %s." % (pc(v), verbe("nba", k))], L=_paris_joueur(M, z, p, k), a=voir, c={"k": Q["k"]}, s=["Pourquoi ?"] + s_)
def joueur(Q, z, C=None):
    """Tout ce qu'on peut demander sur un joueur."""
    F = Q["F"]; s, pid, eq = z[1], z[4], equipe_de(z); n = _nomj(z); k0 = Q["k"]; voir = [["Voir la fiche", "ouvre"] + lien(z)]; T = Q["T"]
    Gd = _gardien(z)
    if Gd and k0 not in ("b", "a", "p", "d", "2"): return Gd
    if _TIRS.search(T) and k0 not in ("b", "a", "d", "2", "3"): return _tirs(z, voir)
    fut = re.search(r" (?:va|vont|peut|pourrait|chances|marquer|gagner|ce soir|demain|prochain\w*|sera) ", T)
    total = bool(re.search(r" (?:combien|nombre) (?:de |d |il a |a il |a t il )", T)) and not (z[1] == "nba" and not re.search(r" (?:nombre de|a(?! combien| 3)|ont|a t il|cette (?:saison|annee)|deja|total) ", T)) and not fut and not Q["j"]["dit"] and " dernier" not in T          # « combien de buts a mis Haaland » : la saison
    mi = next((v for v, u in Q["N"] if u == "euros" and v > 0), 0); ct = next((v for v, u in Q["N"] if u in ("cote", "") and 1.01 <= v <= 1000 and (v != int(v) or u == "cote")), 0)
    if ct and (mi or "cote" in F) and Q["j"]["t"] != "hier":
        M = prochain(s, eq, z[2]) if eq else None; p = dans(M, pid)[0] if M else None; m = mi or 10
        K = [genre(s, x, None, p) for x in ([k0] if k0 not in (None, "v", "n") else ["p", "r", "a", "3"] if s == "nba" else ["b", "d", "a"] if s == "foot" else ["p", "b", "a", "2"])] if p else []
        k = min((x for x in K if x and chance(M, p, x)), key=lambda x: abs(math.log(cote(M, pid, x, chance(M, p, x))[0] / ct)), default=None); v = chance(M, p, k) if k else None          # sans le type de pari : celui dont la cote est la plus proche
        if v:
            jp = 100.0 / max(1, tickets.ent(v)); return R("%s sur %s à %s : tu reçois %s si ça passe." % (eur(m), n, co(ct), eur(m * ct)), d=["Le site lui donne %s de chances de %s. Le juste prix est donc %s." % (pc(v), verbe(s, k), co(jp)), "Ta cote est au-dessus : c'est bien payé." if ct >= jp * 1.02 else "Ta cote est en dessous : c'est un peu cher payé." if ct < jp * .98 else "Ta cote est juste.", "Si ça rate, tu perds tes %s." % eur(m)], L=_paris_joueur(M, z, p, k), a=voir, c={"k": k0})
    if ("passe_" in F or "hier" in F) and not fut and not total or Q["j"]["t"] == "hier": return _a_marque(Q, z)
    if "blesse" in F and not k0: return _presence(Q, z)
    if (("stats" in F and not (z[1] == "nba" and re.search(r" combien de (?:points|rebonds|passes) ", T) and not total and not re.search(r" (?:saison|moyennes?|stats|matchs?) ", T))) or total) and not (fut and k0) and not Q["j"]["dit"] and not re.search(r" double double | triple double ", T):
        x = _saison(z, k0); X = prochain(s, eq, z[2]) if x and eq else None; r = _maintenant(X, pid) if X and X["et"] == "live" and dans(X, pid)[0] else None
        if r is not None: x = (x[0], ["Dans le match en cours : %s." % _fait(s, r)] + x[1])
        if x: return R(x[0], d=x[1], a=voir, s=["%s va marquer ?" % fam(z) if s != "nba" else "Combien de points pour %s ?" % fam(z), "Son dernier match"])
        return R("Je n'arrive pas à lire les chiffres de %s pour le moment." % n, a=voir)
    M = prochain(s, eq, z[2]) if eq else None; j = Q["j"]
    if M is None:
        x = _saison(z)
        v = plus_loin(z[1], eq)
        return R(v.replace("Le prochain match", "Le prochain match de %s" % n if n[:1] not in "AEIOUYÉH" else "Le prochain match d'" + n) if v else "%s n'a pas de match prévu dans les prochains jours." % n, d=([PLUS_TARD] if v else []) + ([x[0]] if x else []), a=voir)
    if j["dit"] and M["t"] and not j["a"] <= jour._jour(M["t"]) <= j["b"]:
        W = next((X for X in matchs(s, (j["a"], j["b"]), z[2] if s == "foot" else None) if eq in (X["A"]["c"], X["B"]["c"])), None)
        if W: M = W
    A = ""          # une petite phrase avant la reponse
    if j["dit"] and M["t"] and not j["a"] <= jour._jour(M["t"]) <= j["b"]: A = "Pas de match %s pour %s. Le prochain : %s." % (periode(j), n, quand(M["t"]))
    p, c = dans(M, pid); O = M["B"] if (c or ("A" if M["A"]["c"] == eq else "B")) == "A" else M["A"]
    E_ = next((x for x in Q["E"] if x[1] == s and x[4] != eq), None)
    if E_ and E_[4] != O["c"]: A = "Le prochain match de %s est contre %s." % (n, le(O))
    if A and M["et"] == "pre" and not k0 and " joue" in T and not E_: return R("Pas %s : %s joue %s contre %s." % (periode(j), n, quand(M["t"]), le(O)), E=[_match(M)], a=voir, s=["%s va marquer ?" % fam(z) if s != "nba" else "Combien de points pour %s ?" % fam(z), "Qui va gagner ?"])
    if ("prochain" in F or "heure" in F or "matchs" in F) and not k0 and not (F & {"chances", "cote", "pourquoi"}):
        return R("%s joue %s contre %s." % (n, quand(M["t"]), le(O)) if M["et"] == "pre" else "%s joue en ce moment contre %s." % (n, le(O)), E=[_match(M)], a=voir, s=["%s va marquer ?" % fam(z) if s != "nba" else "Combien de points pour %s ?" % fam(z), "Qui va gagner ?"])
    if p is None or etat(M, p)[0] == "abs":
        r = etat(M, p)[1] if p else ""; ab = next((b for b in _absents(s, z[2], eq, M) if b["id"] == pid or jour.nu(b["n"]) == jour.nu(n)), None)
        r = _rais(ab) or r
        return R("%s ne devrait pas jouer %s contre %s%s." % (n, quand(M["t"], True), le(O), " : " + r[:1].lower() + r[1:] if r else ""), d=["Si le joueur ne joue pas, la plupart des sites de paris remboursent la mise."], a=voir, s=["Les blessés %s" % de(cote_eq(s, z[2], eq)), "Qui va marquer pour %s ?" % le(cote_eq(s, z[2], eq))])
    if s == "nba" and re.search(r" (?:double double|triple double) ", T): return _double(M, z, p, O, " triple double " in T)
    k = genre(s, k0 if k0 not in (None, "v", "n") else {"nba": "p", "foot": "b"}.get(s, "p"), Q, p)
    if k is None: return R("Les rebonds et les paniers à 3 points, c'est au basket. Pour %s, je peux te donner les chances de marquer, de passe et de point." % n, L=_paris_joueur(M, z, p, "p"), a=voir)
    # combien de buts : 2 ou 3 du meme joueur
    N = next((int(v) for v, u in Q["N"] if u in (("b", "plus", "") if k0 == "b" else ("p", "plus", "") if k0 in ("p", "d") else ()) and v in (2, 3, 4, 5)), 0) if s != "nba" else 0
    if re.search(r" (?:triples?|hat ?tricks?|coup du chapeau|3 buts) ", T) and s != "nba": N, k0 = 3, "b"
    if re.search(r" (?:doubles?|2 buts|deux buts) ", T) and s != "nba": N, k0 = 2, "b"
    if s == "nba" and _COMB.search(T) and not (F & {"cote", "chances", "pourquoi"}) and not [1 for v, _u in Q["N"] if not (v == 3 and k0 == "3")]:
        x = _combien(Q, z, M, p, k, O, A, voir)
        if x: return x
    if M["et"] == "live":
        x = _vif(Q, M, z, p, k, k0, N, O, voir)
        if x: return x
    if N and k0 == "b" and not (s == "foot" and N == 2):
        b = chance(M, p, "b"); v = moins(b, N)
        return R("%s : %s de chances de marquer %d buts ou plus %s contre %s." % (verdict(v), "environ " + pc(v) if v >= 1 else "moins de 1\u00a0%", N, quand(M["t"], True), le(O)), d=["Pour marquer au moins un but, c'est %s." % pc(b)], L=_paris_joueur(M, z, p, "b"), a=voir, c={"k": "b"})
    if N == 2: k = "2"
    if N > 2 and k0 != "b":
        v = moins(chance(M, p, "p") if s != "foot" else chance(M, p, "d"), N)
        return R("%s : %s de chances de faire %d points ou plus %s." % (verdict(v), "environ " + pc(v) if v >= 1 else "moins de 1\u00a0%", N, quand(M["t"], True)), L=_paris_joueur(M, z, p, "2"), a=voir)
    v = chance(M, p, k)
    if v is None: return R("Le site n'a pas encore de % pour " + n + ".", a=voir, E=[_match(M)])
    if s == "nba" and re.search(r" moins de [0-9]", T) and Q["N"]: v = 100 - v; k_ = verbe(s, k).replace(" ou plus", ""); return R("%s : %s de chances que %s fasse moins que ça (%s)." % (verdict(v), pc(v), n, k_.split(" ", 1)[-1]), L=_paris_joueur(M, z, p, k), a=voir)
    if M["et"] == "live":
        r = _maintenant(M, pid); return R("Le match est en cours." + (" %s %s." % (n, "a déjà fait " + _fait(s, r) if any(r.values()) else "n'a rien marqué pour le moment") if r is not None else ""), d=["Avant le match, le site donnait %s de chances de %s." % (pc(v), verbe(s, k))], E=[_match(M)], a=voir)
    if "cote" in F and not (F & {"chances"}) and k0 != "v":
        f = pari(M, pid, k, v)
        if f:
            jp = 100.0 / max(1, tickets.ent(v)); return R("%s à %s : cote %s%s." % (n, verbe(s, k), co(f["c"]), "" if f["ub"] else " environ"), d=["Avec %s de chances, le juste prix est %s. %s" % (pc(v), co(jp), "La cote est au-dessus : c'est bien payé." if f["c"] >= jp * 1.02 else "La cote est en dessous : le site de paris garde la différence." if f["c"] < jp * .98 else "La cote est juste."), "" if f["ub"] else "La cote exacte dépend de ton site de paris."], L=_paris_joueur(M, z, p, k), a=voir, c={"k": k0})
    e, r = etat(M, p); D = [A] if A else []
    if e == "inc": D.append("Attention, présence pas certaine : %s." % r)
    if "pourquoi" in F or "source" in F:
        return R("%s a %s de chances de %s contre %s. Voici pourquoi." % (n, pc(v), verbe(s, k), le(O)), d=D + _raisons(M, z, p, k), L=_paris_joueur(M, z, p, k, 1), a=voir, c={"k": k0}, s=["Son dernier match", "Ses stats cette saison"])
    W = _raisons(M, z, p, k)
    return R("%s : %s a %s de chances de %s %s contre %s." % (avis(Q, v), n, pc(v), verbe(s, k), quand(M["t"], True), le(O)) if k0 or avis(Q, v) != verdict(v) else "%s joue %s contre %s : %s de chances de %s." % (n, quand(M["t"]), le(O), pc(v), verbe(s, k)), d=(D + [fois(v)] + W[:1])[:3], L=_paris_joueur(M, z, p, k), a=voir, c={"k": k0},
             s=["Pourquoi ?"] + (["Et pour marquer ?"] if s != "nba" and k != "b" else ["Et pour une passe ?"] if s != "nba" else ["Et pour les rebonds ?" if k[:1] != "b" else "Et pour les points ?"]) + ["Qui va gagner ?"])
# ---------------- pendant un match : la chance en ce moment, la meme que dans « J'arrete ou pas ? » (arret.py) ----------------
def en_jeu(M, pid, k, v):
    """{p ; r : « g » si c'est deja fait ; so : sorti du terrain}. None si le match n'est pas en cours, ou si on ne sait pas."""
    x = _safe(arret.etat, M, pid, k, v) if M["et"] == "live" and v is not None else None
    return x if x and x.get("e") == "L" else None
def _vif(Q, M, z, p, k, k0, N, O, voir):
    """Un joueur pendant son match : ce qu'il a deja fait, et sa chance d'ici la fin."""
    s, pid, n, F = z[1], z[4], _nomj(z), Q["F"]; r = _maintenant(M, pid) or {}; so = None
    if N > 2 or (N == 2 and k0 == "b" and s != "foot"):          # 2 buts, 3 buts, 3 points...
        u = "b" if k0 == "b" else "d" if s == "foot" else "p"; b = chance(M, p, u); f = _safe(arret.part, M, pid)
        if b is None or f is None: return None
        c = N - int(r.get("b") or 0) - (0 if u == "b" else int(r.get("a") or 0)); l = -math.log(max(1e-6, 1 - min(.99, b / 100.0))) * f; v = moins(b, N)
        w = 100.0 if c < 1 else 100 * (1 - sum(math.exp(-l) * l ** i / math.factorial(i) for i in range(c))); q = "marquer %d buts ou plus" % N if u == "b" else "faire %d points ou plus" % N
    else:
        k = "2" if N == 2 else k; v = chance(M, p, k); x = en_jeu(M, pid, k, v)
        if x is None: return None
        w = x["p"]; so = x.get("so"); q = verbe(s, k)
    f = _fait1(s, r, k if k0 else None) if r else ""; d = ["%sAvant le match, c'était %s." % ("Pour le moment : %s. " % f if f else "", pc(v))]
    if s == "nba" and re.search(r" moins de [0-9]", Q["T"]) and Q["N"]: t = "%s : %s de chances que %s fasse moins que ça (%s)." % (verdict(100 - w), pc(100 - w), n, q.replace(" ou plus", "").split(" ", 1)[-1]) if w < 100 else "Non, c'est déjà dépassé : %s a %s." % (n, f); d = ["Pour le moment : %s." % f] if f and w < 100 else []
    elif w >= 100: t = "C'est déjà fait : %s a %s." % (n, f) if any(r.values()) else "C'est déjà fait pour %s." % n; d = ["Avant le match, le site donnait %s de chances de %s." % (pc(v), q)]
    elif so: t = "Non : %s est sorti du terrain." % n
    elif w <= 0: t = "C'est trop tard pour %s : le match se termine." % n
    elif k0 or avis(Q, w) != verdict(w): t = "%s : %s a encore %s de chances de %s." % (avis(Q, w), n, pc(w), q)
    else: t = "%s joue en ce moment contre %s : encore %s de chances de %s." % (n, le(O), pc(w), q)
    if not k0 and w >= 100 and re.search(r" (?:joue|jouera|titulaire) ", Q["T"]): t, d = "%s joue en ce moment contre %s." % (n, le(O)), (["Pour le moment : %s." % f] if f else []) + ["Avant le match, le site donnait %s de chances de %s : c'est déjà fait." % (pc(v), q)]
    if "pourquoi" in F or "source" in F: d += _raisons(M, z, p, k)[:1 if "cote" in F else 2]
    if "cote" in F: d.append("Pendant un match, les cotes changent tout le temps : regarde sur ton site de paris.")
    return R(t, d=d, E=[_match(M)], a=voir, c={"k": k0}, s=(["Et pour marquer ?"] if s != "nba" and k != "b" else ["Et pour une passe ?"] if s != "nba" else ["Et pour les rebonds ?" if k[:1] != "b" else "Et pour les points ?"]) + ["Qui va gagner ?"])
def _restent(M, k, cotes=("A", "B"), Q=None, sauf=""):
    """Pendant un match : ceux qui peuvent encore le faire, du plus probable au moins probable, puis ceux qui l'ont deja fait. [(%, joueur, camp, pari)]"""
    s = M["s"]; V = []; D = []
    for q, c in ((("jh", "A"), ("ja", "B")) if s == "foot" else (("je", "A"), ("jd", "B"))):
        for p in (M["a"].get(q) or []) if c in cotes else []:
            if not p.get("id") or str(p["id"]) == sauf or etat(M, p)[0] == "abs": continue
            g = genre(s, k or {"nba": "p", "foot": "b"}.get(s, "p"), Q, p); v = chance(M, p, g) if g else None; x = en_jeu(M, str(p["id"]), g, v) if v else None
            if x: (D if x.get("r") == "g" else V).append((x["p"], p, c, g))
    return sorted(V, key=lambda z: -z[0]), D
def joueurs_vif(M, k, cotes=("A", "B"), Q=None, sauf="", tete="Le plus probable en ce moment"):
    """« Qui va marquer ? » pendant le match."""
    s = M["s"]; V, D = _restent(M, k, cotes, Q, sauf); voir = [["Voir le match", "match", s, M["m"]]]; L = []
    if s == "nba" and not (Q and [v for v, _u in Q["N"] if not (v == 3 and k == "3")]):          # « qui va marquer le plus ? » : ce qu'il a deja, plus ce qu'on attend encore de lui
        t = arret.temps(M); W = []
        for _w, p, c, g in V + D:
            i = "bap2".index(g[0]); r = _maintenant(M, str(p["id"])) or {}; x = pari(M, str(p["id"]), g, 50)
            if x and p.get("mu"): W.append((float(r.get("rapt"[i]) or 0) + p["mu"][i] * t, x, r, i, {"n": _nomx(x), "t": "%s, %s pour le moment" % (M[c]["n"], _fait1(s, r, g)), "ph": x.get("ph"), "lo": x.get("lo"), "co": x.get("co"), "o": ["p", M["lg"], str(p["id"])]}))
        W.sort(key=lambda z: -z[0])
        if W: e, x, r, i, _l = W[0]; return R("%s devrait finir avec le plus de %s : environ %d." % (_nomx(x), ("rebonds", "passes", "points", "paniers à 3 points")[i], round(e)), d=["Pour le moment : %s." % _fait1(s, r, "bap2"[i])], R=[dict(z[4], v="environ %d" % round(z[0])) for z in W[:4]], E=[_match(M)], a=voir, c={"k": k}, s=["Et pour les rebonds ?" if i != 0 else "Et pour les points ?", "Qui va gagner ?"])
    V = [z for z in V if z[0] > 0]
    for w, p, c, g in V[:4]:
        x = pari(M, str(p["id"]), g, w); r = _maintenant(M, str(p["id"])) or {}
        if x: L.append((x, w, g, {"n": _nomx(x), "t": M[c]["n"] + (", " + _fait1(s, r, g) if any(r.values()) else ""), "v": pc(w), "ph": x.get("ph"), "lo": x.get("lo"), "co": x.get("co"), "o": ["p", M["lg"], str(p["id"])]}))
    if not L: return R("Le match est en cours.", E=[_match(M)], a=voir)
    F_ = [(pari(M, str(p["id"]), g, 99), _maintenant(M, str(p["id"])) or {}, g) for _w, p, _c, g in D[:5]]; F_ = [_nomx(x) + (" (%s)" % _fait1(s, r, g) if any(r.values()) else "") for x, r, g in F_ if x]; x, w, g, _r = L[0]
    return R("%s : %s, encore %s de chances de %s." % (tete, _nomx(x), pc(w), verbe(s, g)), d=["Déjà fait : %s." % liste(F_[:4] + (["d'autres"] if len(D) > 4 else []))] if F_ else [], R=[z[3] for z in L], E=[_match(M)], a=voir, c={"k": k}, s=(["Et pour une passe ?" if k == "b" else "Et pour marquer ?"] if s != "nba" else ["Et pour les rebonds ?"]) + ["Qui va gagner ?"])
def _score_fin(M):
    """Pendant un match : les scores les plus probables a la fin [(A, B, %)] ; au basket, le score attendu."""
    A, B, s = M["A"], M["B"], M["s"]
    if A.get("x") is None or B.get("x") is None: return []
    f = arret.temps(M); a, b = int(A.get("b") or 0), int(B.get("b") or 0); x, y = A["x"] * f, B["x"] * f; P = {}
    if s == "nba": return [(int(round(a + x)), int(round(b + y)), 0)]
    for i in range(9):
        for j in range(9):
            p = math.exp(-x - y) * x ** i * y ** j / math.factorial(i) / math.factorial(j); u, v = a + i, b + j
            for c, d, q in ((u + 1, v, p / 2), (u, v + 1, p / 2)) if u == v and s in HOCKEY else ((u, v, p),): P[(c, d)] = P.get((c, d), 0) + q          # hockey : toujours un vainqueur
    return [(c, d, 100 * q) for (c, d), q in sorted(P.items(), key=lambda z: -z[1])[:3]]
def match_vif(Q, M, voir):
    """Un match en cours : le score, et les chances en ce moment."""
    A, B, F = M["A"], M["B"], Q["F"]; sc = "%s %s, %s %s" % (A["n"], A.get("b", 0), B["n"], B.get("b", 0)); t = "Le match est en cours : %s." % sc; D = []; x = y = n = None
    if A.get("p") is not None:
        x, y = en_jeu(M, "eq:" + A["c"], "v", float(A["p"])), en_jeu(M, "eq:" + B["c"], "v", float(B["p"])); n = en_jeu(M, "eq:N", "n", float(M["N"])) if M["N"] else None
        D = ["Avant le match : %s de chances pour %s, %s pour %s." % (pc(A["p"]), le(A), pc(B["p"]), le(B))]
    if x and y:
        D = ["En ce moment : %s de chances pour %s, %s pour %s%s." % (pc(x["p"]), le(A), pc(y["p"]), le(B), " et %s pour le match nul" % pc(n["p"]) if n else ""), "Avant le match, c'était %s et %s." % (pc(A["p"]), pc(B["p"]))]
        if Q["k"] == "n" and n: t = "%s : %s de chances de match nul en ce moment." % (verdict(n["p"]), pc(n["p"])); D = ["Le score : %s." % sc, "Avant le match, c'était %s." % pc(M["N"])]
        elif (F & {"gagne", "chances"} or Q["k"] == "v") and "exact" not in F and " score " not in Q["T"]:
            X = next((T for T in (A, B) if any(z[4] == T["c"] for z in Q["E"])), None) if not Q.get("deux") else None; w = (x if X is A else y)["p"]; D = ["Le score : %s." % sc]
            if X and re.search(r" (?:perd|perdre|perdra|perdent) ", Q["T"]): O, w = (B, y["p"]) if X is A else (A, x["p"]); t = "%s : %s de chances que %s perd%s." % (verdict(w), pc(w), le(X), acc(X, "ent", "e")); D.append("Avant le match, c'était %s." % pc(O["p"]))
            elif X: t = "%s : %s %s %s de chances de gagner en ce moment." % (avis(Q, w), le(X), acc(X, "ont", "a"), pc(w)); D.append("Avant le match, c'était %s." % pc(X["p"]))
            else: X, O = (A, B) if x["p"] >= y["p"] else (B, A); t = "%s %s de gagner en ce moment : %s, contre %s pour %s." % (Le(X), acc(X, "ont le plus de chances", "a le plus de chances"), pc(max(x["p"], y["p"])), pc(min(x["p"], y["p"])), le(O)); D += ["Match nul : %s." % pc(n["p"])] if n else []
    Z = (_safe(_score_fin, M) or []) if "exact" in F or re.search(r" score | fini(?:r\w*|t) ", Q["T"]) else []
    if Z:
        f = lambda z: ("%s%d%s%d pour %s" % ("environ " if M["s"] == "nba" else "", max(z[:2]), " à " if M["s"] == "nba" else "-", min(z[:2]), le(A if z[0] > z[1] else B)) if z[0] != z[1] else "environ %d partout" % z[0] if M["s"] == "nba" else "%d-%d" % z[:2]) + (" (%s)" % pc(z[2]) if z[2] else "")
        if re.search(r" (?:exacts?|finale?|probable|fini(?:r\w*|t)|pronos?\w*|attendu) ", Q["T"]): t = "%s : %s." % ("Score attendu à la fin" if M["s"] == "nba" else "Le score le plus probable à la fin", f(Z[0])); D = ["Pour le moment : %s." % sc] + (["Puis %s." % liste(f(z) for z in Z[1:])] if len(Z) > 1 else []) + D[:1]
        else: D.insert(0, "À la fin, le plus probable : %s." % f(Z[0]))
    return R(t, d=D, E=[_match(M)], a=voir, s=["Qui va marquer ?" if M["s"] != "nba" else "Qui va marquer le plus ?", "Les autres matchs en cours"])
def _total_vif(Q, M, voir):
    """Pendant un match : plus ou moins de 5,5 buts, les deux equipes marquent. Les buts deja la, plus ceux encore attendus."""
    A, B, s, T = M["A"], M["B"], M["s"], Q["T"]
    if A.get("x") is None or B.get("x") is None: return None
    f = arret.temps(M); a, b = int(A.get("b") or 0), int(B.get("b") or 0); c = a + b; x = (A["x"] + B["x"]) * f; E = [_match(M)]; u = "point" if s == "nba" else "but"; S_ = ["Qui va gagner ?", "Qui va marquer ?" if s != "nba" else "Qui va marquer le plus ?"]
    if re.search(r" (?:2|deux) equipes marquent| btts | but partout| chaque equipe", T) and s != "nba":
        if a and b: return R("C'est déjà fait : les deux équipes ont marqué.", E=E, a=voir, s=S_)
        w = 100 * (1 if a else 1 - math.exp(-A["x"] * f)) * (1 if b else 1 - math.exp(-B["x"] * f)); return R("%s : encore %s de chances que les deux équipes marquent." % (verdict(w), pc(w)), E=E, a=voir, s=S_)
    v = next((v for v, y in Q["N"] if y in ("b", "p", "", "plus") and (v < 15 if s != "nba" else 120 < v < 320)), None); D = ["Pour le moment : %s." % plur(c, u)]
    if v is None: return R("Environ %s attendus à la fin du match." % plur(int(round(c + x)), u), d=D, E=E, a=voir, s=S_)
    n = int(math.floor(v)) + (0 if v == int(v) and " ou plus " in T else 1) - c; mo = " moins de " in T; q = "%s de %s %ss" % ("moins" if mo else "plus", nb(v, 0 if v == int(v) else 1), u)
    if n < 1: return R("%s il y a déjà %s." % ("Non :" if mo else "C'est déjà fait :", plur(c, u)), E=E, a=voir, s=S_)
    w = 100 * .5 * math.erfc((v - c - x) / (19.0 * math.sqrt(2 * max(f, .002)))) if s == "nba" else 100 * (1 - sum(math.exp(-x) * x ** i / math.factorial(i) for i in range(n))); w = 100 - w if mo else w
    return R("%s : %s de chances d'avoir %s à la fin du match." % (verdict(w), pc(w), q), d=D, E=E, a=voir, s=S_)
def _double(M, z, p, O, triple):
    P = sorted((H["nba_pct"](p, g + "10") / 100.0 for g in "bap"), reverse=True); a, b, c = P
    v = 100 * (a * b * c if triple else a * b + a * c + b * c - 2 * a * b * c); n = _nomj(z); q = "triple-double" if triple else "double-double"
    if M["et"] == "live": r = _maintenant(M, z[4]) or {}; return R("Avant le match, le site donnait %s de chances de faire un %s à %s." % (pc(v), q, n), d=["Pour le moment : %s." % _fait("nba", r)] if r else [], E=[_match(M)], a=[["Voir la fiche", "ouvre"] + lien(z)])
    return R("%s : %s de chances de faire un %s %s contre %s." % (verdict(v), "environ " + pc(v) if v >= 1 else "moins de 1\u00a0%", q, quand(M["t"], True), le(O)), d=[("Il faut au moins 10 dans trois catégories" if triple else "Il faut au moins 10 dans deux catégories") + " (points, rebonds, passes)."] + _raisons(M, z, p, "p10")[:1], L=_paris_joueur(M, z, p, genre("nba", "p", None, p)), a=[["Voir la fiche", "ouvre"] + lien(z)])
def _a_marque(Q, z):
    """« Il a marque hier ? » """
    s, eq, n = z[1], equipe_de(z), _nomj(z); voir = [["Voir la fiche", "ouvre"] + lien(z)]; k = Q["k"] if Q["k"] in ("b", "a", "p", "d") else None; hier = Q["j"]["t"] == "hier"
    M = prochain(s, eq, z[2]) if eq else None
    if M and M["et"] == "live" and not hier:
        r = _maintenant(M, z[4])
        if r is None: return R("Le match de %s est en cours. Ses chiffres arrivent dans un instant." % n, E=[_match(M)], a=voir)
        p = dans(M, z[4])[0]; g = genre(s, k or {"nba": "p", "foot": "b"}.get(s, "p"), Q, p) if p else None; v = chance(M, p, g) if g else None; x = en_jeu(M, z[4], g, v)
        y = r.get("p") if s == "nba" else r.get("a") if k == "a" else int(r.get("b") or 0) + (int(r.get("a") or 0) if k in ("p", "d") else 0); f = _fait(s, r)
        return R("Oui : %s a %s pour le moment." % (n, f) if y else "Pas encore%s." % (" : %s a %s pour le moment" % (n, f) if any(r.values()) else " : %s n'a rien marqué pour le moment" % n), d=["Encore %s de chances de %s d'ici la fin du match." % (pc(x["p"]), verbe(s, g))] if x and 0 < x["p"] < 100 else [], E=[_match(M)], a=voir, s=["Son dernier match", "Qui va gagner ?"])
    x = _dernier_match(z, hier)
    if not x: return R("Je n'arrive pas à lire le dernier match de %s pour le moment." % n, a=voir)
    d, O, r, ok = x; q = le_jour(d) if d else "au dernier match"
    if O is None: return R("%s n'a pas joué %s." % (n, q or "hier"), a=voir, s=["Son dernier match", "Son prochain match"])
    if not ok and ok is not None and not any(r.values()): return R("%s n'a pas joué %s contre %s." % (n, q, le(O)), a=voir, s=["Son prochain match"])
    if s == "nba": t = "%s contre %s : %s." % (maj(q), le(O), _fait(s, r)); return R(n + ", " + t[:1].lower() + t[1:], a=voir, s=["Ses stats cette saison", "Son prochain match"])
    b, a = int(r.get("b") or 0), int(r.get("a") or 0); s_ = ["Ses stats cette saison", "%s va marquer ce soir ?" % fam(z)]
    if "but" in Q["F"] or k == "b":
        if b: return R("Oui : %s a marqué %s %s contre %s." % (n, plur(b, "but"), q, le(O)), d=["Et %s décisive%s." % (plur(a, "passe"), "s" if a > 1 else "")] if a else [], a=voir, s=s_)
        return R("Non : %s n'a pas marqué %s contre %s." % (n, q, le(O)), d=["Mais %s décisive%s." % (plur(a, "passe"), "s" if a > 1 else "")] if a else [], a=voir, s=s_)
    if k == "a": return R(("Oui : %s a fait %s %s contre %s." % (n, plur(a, "passe décisive", "passes décisives"), q, le(O))) if a else "Non : %s n'a pas fait de passe décisive %s contre %s." % (n, q, le(O)), d=["Mais %s." % plur(b, "but")] if b and not a else ["Et %s." % plur(b, "but")] if b else [], a=voir, s=s_)
    if k: return R("%s : %s, %s contre %s." % ("Oui" if a + b else "Non", _fait(s, r), q, le(O)), d=["%s, dans ce match : %s." % (n, plur(a + b, "point"))] if a + b and s != "foot" else [], a=voir, s=s_)
    return R("%s, %s contre %s : %s." % (n, q, le(O), _fait(s, r)), a=voir, s=["Ses stats cette saison", "Son prochain match"])
_TIRS = re.compile(r" (?:tirs?|shoots?|shots?|tirs? cadres?|frappes?)(?= )")
def _tirs(z, voir):
    """Les tirs : le site ne calcule pas de % dessus, mais la moyenne est connue en NHL."""
    F = _fiche(z) if z[1] == "nhl" else None; c = (F or {}).get("cur") or {}; g = int(c.get("gamesPlayed") or 0)
    if g and c.get("shots"): return R("%s tire %s fois par match en moyenne cette saison." % (_nomj(z), nb(float(c["shots"]) / g)), d=["%s en %s." % (plur(int(c["shots"]), "tir"), plur(g, "match")), "Le site ne calcule pas de chance sur les tirs, seulement sur les buts, les passes et les points."], a=voir, s=["%s va marquer ?" % fam(z)])
    return R("Je n'ai pas les tirs de %s." % _nomj(z), d=["Je calcule les buts, les passes et les points."], a=voir, s=["%s va marquer ?" % fam(z)])
def _presence(Q, z):
    """« Il joue ce soir ? », « il est blesse ? »"""
    s, eq, n = z[1], equipe_de(z), _nomj(z); voir = [["Voir la fiche", "ouvre"] + lien(z)]; M = prochain(s, eq, z[2]) if eq else None
    if M is None: v = plus_loin(z[1], z[11] if len(z) > 11 else ""); return R(v.replace("Le prochain match", "Le prochain match de %s" % n if n[:1] not in "AEIOUYÉH" else "Le prochain match d'" + n) if v else "%s n'a pas de match prévu dans les prochains jours." % n, a=voir)
    p, c = dans(M, z[4]); O = M["B"] if M["A"]["c"] == eq else M["A"]; e, r = etat(M, p); ab = next((b for b in _absents(s, z[2], eq, M) if b["id"] == z[4] or jour.nu(b["n"]) == jour.nu(n)), None)
    of = _safe(H["absent"], {"lg": M["lg"], "id": z[4], "eq": eq, "n": z[5]}) if s in ("nhl", "nba", "foot") else None; q = quand(M["t"], True); s_ = ["%s va marquer ?" % fam(z) if s != "nba" else "Combien de points pour %s ?" % fam(z)]
    mal = bool(re.search(r" (?:blesse\w*|blessures?|absents?|absences?|forfaits?|indispo\w*|suspendu\w*|malades?|infirmerie|manque\w*) ", Q["T"])); oui, non = ("Non", "Oui") if mal else ("Oui", "Non")          # « blesse ? » : non, tout va bien
    if M["et"] == "live":
        r = _maintenant(M, z[4]); m = ((M.get("g") or {}).get("j") or {}).get(z[4]) if s == "nba" else None
        if s == "nba" and r == {}: return R("%s : %s n'est pas entré en jeu contre %s pour le moment." % (non, n, le(O)), a=voir, E=[_match(M)])
        if (m and m[0]) or (r and any(r.values())) or (of and of[0] == "joue") or (s == "foot" and p and p.get("off") == 1): return R("%s : %s joue en ce moment contre %s." % (oui, n, le(O)), d=["Pour le moment : %s." % (_fait(s, r) if any(r.values()) else "ni but ni passe")] if r else [], a=voir, E=[_match(M)], s=s_)
        if e != "abs" and not (ab and ab.get("sur")) and not (of and of[0] in ("abs", "susp", "banc")): return R("Non : aucune absence annoncée pour %s." % n if mal else "Oui, normalement %s joue en ce moment contre %s." % (n, le(O)), d=["Le match contre %s est en cours." % le(O)] if mal else [], a=voir, E=[_match(M)], s=s_)
    if of and of[0] == "joue": return R("%s : %s est dans la composition officielle contre %s." % (oui, n, le(O)), a=voir, E=[_match(M)], s=s_)
    if e == "abs" or (of and of[0] in ("abs", "susp")) or (ab and ab.get("sur")):
        r = _rais(ab) or (_net(of[1]) if of else "") or r
        return R("%s : %s ne devrait pas jouer %s contre %s." % (non, n, q, le(O)), d=[maj(r.rstrip(".")) + "." if r else ""], a=voir, s=["Les blessés %s" % de(cote_eq(s, z[2], eq))])
    if e == "inc" or ab or (of and of[0] == "banc"): r = _rais(ab) or (_net(of[1]) if of and of[1] else r); r = r[:1].lower() + r[1:].rstrip("."); return R("%s est %s." % (n, r) if r.startswith("incertain") else "Pas certain pour %s : %s." % (n, r), d=["Le prochain match : %s contre %s." % (quand(M["t"]), le(O)), "La composition officielle arrive peu avant le match."], a=voir, s=s_)
    return R("%s : aucune blessure annoncée pour %s." % (oui, n) if mal else "Oui, normalement %s joue %s contre %s." % (n, quand(M["t"]), le(O)), d=["Prochain match : %s contre %s." % (quand(M["t"]), le(O)) if mal else "Aucune blessure annoncée.", "La composition officielle arrive peu avant le match."], a=voir, E=[_match(M)], s=s_)
def _net(t):
    """« Il n'est pas dans la composition officielle (blessure) » -> « pas dans la composition officielle (blessure) »"""
    return re.sub(r"^(?:il|elle) n'est ", "", str(t or ""), flags=re.I)
def _rais(b):
    """La raison d'une absence, avec le retour prevu."""
    return (b["r"] + (", " if b["r"] else "") + "retour prévu " + b["ret"] if b.get("ret") else b.get("r") or "") if b else ""
def _absents(s, lg, eq, M=None):
    """Les blesses et les absents d'une equipe : [{id, n, r (raison), sur (certain)}]"""
    if s == "foot":
        if not M: return []
        return [{"id": str(b.get("id") or ""), "n": b.get("nom") or b.get("n") or "?", "r": str(b.get("txt") or b.get("why") or b.get("r") or b.get("raison") or ""), "sur": True} for b in M["a"].get("absh" if M["A"]["c"] == eq else "absa") or [] if isinstance(b, dict)]
    L = []
    for b in _safe(H["blesses"], s, eq) or []:
        t = str(b.get("s") or ""); l = str(b.get("lieu") or ""); r = str(b.get("retour") or ""); l = "" if l == "non précisé" else l; sur = not re.search(r"incertain|jour le jour|quotidien|douteux|probable", jour.nu(t)); su = "suspen" in jour.nu(t)
        x = "suspension" if su else ("blessure" if sur else "incertain") + (" (" + l + ")" if l else "")          # « Reserve des blesses (dos) » -> « blessure (dos) »
        ret = le_jour(r) if re.match(r"^20\d\d-\d\d-\d\d", r) and r[:10] > str(jour._jour(time.time())) else ""
        L.append({"id": str(b.get("id") or ""), "n": b.get("n") or "?", "r": x, "ret": ("vers " if ret[:3] == "le " else "") + ret if ret else "", "sur": sur})
    return L
def _gardiens(s, lg, c):
    L = _safe(H["gardiens"], s, lg, c) or []
    X = cote_eq(s, lg, c) if L else {}; return [dict(g, c=c, lo=X["lo"], co=str(X["e"].get("coul") or "")) for g in L if isinstance(g, dict)]
def _gardien(z):
    """La fiche d'un gardien (hockey) ; None si ce n'est pas un gardien."""
    if z[1] not in ("nhl", "khl", "magnus") or z[3] != "p": return None
    c = equipe_de(z); D = _tous_hockey(z[1]) if _don(z[1]) else []; M = next((M for M in D if c in (M["A"]["c"], M["B"]["c"]) and M["et"] != "fin"), None)
    g = (M["a"].get("ge" if M["A"]["c"] == c else "gd") or {}) if M else {}; est = str(g.get("id")) == z[4]
    if not est and M and dans(M, z[4])[0]: return None
    L = _gardiens(z[1], z[2], c); x = next((g for g in L if str(g.get("id")) == z[4]), None)
    if not x: return None
    n = _nomj(z); O = (M["B"] if M["A"]["c"] == c else M["A"]) if M else None
    t = "%s devrait garder le but %s contre %s." % (n, quand(M["t"], True), le(O)) if est else "%s n'est pas annoncé dans le but %s : ce serait %s." % (n, quand(M["t"], True), g["nom"]) if M and g.get("nom") else "%s : %s et %s cette saison." % (n, plur(int(x.get("mj") or 0), "match"), plur(int(x.get("v") or 0), "victoire"))
    D = ["%s joués, %s, %s\u00a0%% d'arrêts, %s buts encaissés par match." % (plur(int(x.get("mj") or 0), "match"), plur(int(x.get("v") or 0), "victoire"), nb(100 * float(x["pa"]) if float(x["pa"]) <= 1 else float(x["pa"])), nb(float(x.get("ga") or 0), 2))] if x.get("pa") else []
    return R(t, d=D, G={"lg": z[1], "L": [x]}, a=[["Voir la fiche", "ouvre"] + lien(z)], s=["Qui va gagner ?", "Qui va marquer contre %s ?" % le(cote_eq(z[1], z[2], c))])

# ---------------- equipes et matchs ----------------
def _phrase_match(M):
    A, B = M["A"], M["B"]
    if A.get("p") is None: return "%s contre %s, %s." % (Le(A), le(B), quand(M["t"]))
    F, O = (A, B) if A["p"] >= B["p"] else (B, A); e = F["p"] - O["p"]; N = " Match nul : %s." % pc(M["N"]) if M["N"] else ""
    if e < 7: return "Match très serré : %s pour %s, %s pour %s.%s" % (pc(F["p"]), le(F), pc(O["p"]), le(O), N)
    return "%s %s de gagner : %s de chances, contre %s pour %s.%s" % (Le(F), acc(F, "ont le plus de chances", "a le plus de chances"), pc(F["p"]), pc(O["p"]), le(O), N)
def _detail_match(M):
    A, B = M["A"], M["B"]; D = []
    if A.get("x") is None or B.get("x") is None: return D
    if M["s"] == "nba": return ["Score attendu : environ %d à %d pour %s." % (round(max(A["x"], B["x"])), round(min(A["x"], B["x"])), le(A if A["x"] >= B["x"] else B))]
    D.append("Environ %s buts attendus : %s pour %s, %s pour %s." % (nb(A["x"] + B["x"]), nb(A["x"]), le(A), nb(B["x"]), le(B)))
    return D
def surs_du_match(M, n=2, k=None, cotes=("A", "B"), Q=None):
    """Les joueurs du match qui ont le plus de chances."""
    s = M["s"]; V = []
    for q, c in ((("jh", "A"), ("ja", "B")) if s == "foot" else (("je", "A"), ("jd", "B"))):
        if c not in cotes: continue
        for p in M["a"].get(q) or []:
            if not p.get("id") or etat(M, p)[0] == "abs" or (etat(M, p)[0] == "inc" and n < 4): continue
            g = genre(s, k or {"nba": "p", "foot": "b"}.get(s, "p"), Q, p); v = chance(M, p, g) if g else None
            if v: V.append((p["mu"]["bap2".index(g[0])] if s == "nba" else v, v, p, g))
    V.sort(key=lambda z: -z[0]); L = []
    for _t, v, p, g in V[:n + 3]:
        f = pari(M, str(p["id"]), g, v)
        if f: L.append(f)
        if len(L) >= n: break
    return L
def match(Q, M):
    """Un match precis."""
    F = Q["F"]; s = M["s"]; A, B = M["A"], M["B"]; voir = [["Voir le match", "match", s, M["m"]]]; T = Q["T"]
    tot = "ouvert" in F or bool(re.search(r" (?:combien|nombre) de (?:buts|points)| btts | equipes marquent", T)) or (s == "nba" and any(120 < v < 320 for v, _u in Q["N"]))          # le total du match
    if M["et"] == "live" and Q["k"] in ("b", "a", "p", "d", "2", "r", "3") and not tot and not (F & {"gardien", "blesse", "exact"}):
        E_ = [x for x in Q["E"] if x[4] in (A["c"], B["c"])]; return _joueurs_de(M, Q["k"], ("A" if E_[0][4] == A["c"] else "B",) if len(E_) == 1 and not Q.get("deux") else ("A", "B"), Q=Q)
    if M["et"] == "live" and tot and not (F & {"gardien", "blesse"}):
        x = _safe(_total_vif, Q, M, voir)
        if x: return x
    if M["et"] == "live" and not (F & {"gardien", "blesse"}): return match_vif(Q, M, voir)
    if M["et"] == "fin": return R(("%s %s contre %s, %d à %d." % (Le(A if A["b"] > B["b"] else B), acc(A if A["b"] > B["b"] else B, "ont gagné", "a gagné"), le(B if A["b"] > B["b"] else A), max(A["b"], B["b"]), min(A["b"], B["b"])) if A["b"] != B["b"] else "Match nul entre %s et %s, %d à %d." % (le(A), le(B), A["b"], B["b"])) if A.get("b") is not None else "Ce match est terminé.", E=[_match(M)], a=voir)
    if "gardien" in F and s in ("nhl", "khl", "magnus", "foot"): return gardiens_de(Q, M)
    if "blesse" in F: return blesses(Q, [A, B], M)
    if "exact" in F or re.search(r" quel score| score ", T):
        if s == "nba": return R("Score attendu : environ %d à %d pour %s." % (round(max(A["x"], B["x"])), round(min(A["x"], B["x"])), le(A if A["x"] >= B["x"] else B)), d=["Au basket, tomber juste au point près est presque impossible."], E=[_match(M)], a=voir) if A.get("x") else None
        X = [(int(x["e"]), int(x["d"]), float(x["p"])) for x in M["a"].get("sc") or [] if isinstance(x, dict)] or [(int(x[0].split("-")[0]), int(x[0].split("-")[1]), float(x[1])) for x in M["a"].get("sc") or [] if isinstance(x, (list, tuple))]
        if X:
            f = lambda x: "%d-%d%s" % (max(x[:2]), min(x[:2]), " pour " + le(A if x[0] > x[1] else B) if x[0] != x[1] else "")
            return R("Le score le plus probable : %s (%s)." % (f(X[0]), pc(X[0][2])), d=["Puis %s." % liste("%s (%s)" % (f(x), pc(x[2])) for x in X[1:3]), "Un score exact passe rarement : c'est surtout pour le jeu."], E=[_match(M)], a=voir, s=["Qui va gagner ?", "Combien de buts ?"])
    if tot: return _total(Q, M)
    k = Q["k"]
    if k in ("b", "a", "p", "d", "2", "r", "3"):
        E_ = [x for x in Q["E"] if x[4] in (A["c"], B["c"])]; c = ("A",) if len(E_) == 1 and E_[0][4] == A["c"] else ("B",) if len(E_) == 1 and not Q.get("deux") else ("A", "B")
        return _joueurs_de(M, k, c, Q=Q)
    if k == "n": return R("%s : %s de chances de match nul entre %s et %s." % (verdict(M["N"]), pc(M["N"]), le(A), le(B)), L=[x for x in (pari_eq(M, A["c"], "n"),) if x], E=[_match(M)], a=voir) if M["N"] else R("%s, il y a toujours un vainqueur : prolongation, puis tirs au but s'il le faut." % ("Au hockey" if s in HOCKEY else "Au basket"), E=[_match(M)], a=voir)
    if "pourquoi" in F and A.get("p") is not None: X = A if A["p"] >= B["p"] else B; return _pourquoi_eq(M, X, B if X is A else A, voir)
    F_ = A if (A.get("p") or 0) >= (B.get("p") or 0) else B; L = [x for x in ([pari_eq(M, F_["c"])] if F_.get("p") else []) + surs_du_match(M, 1) if x] if ouverts(M) else []
    D = _detail_match(M)
    return R(_phrase_match(M), d=D[:2], E=[_match(M)], L=L, a=voir, s=["Qui va marquer ?", "Quel score ?", "Le gardien ?" if s in ("nhl", "khl", "magnus") else "Pourquoi ?"] if s != "nba" else ["Qui va marquer le plus ?", "Combien de points ?"])
def _total(Q, M):
    """Plus ou moins de 2,5 buts, les deux equipes marquent."""
    A, B, s = M["A"], M["B"], M["s"]; voir = [["Voir le match", "match", s, M["m"]]]
    if A.get("x") is None: return None
    x = A["x"] + B["x"]; v = next((v for v, u in Q["N"] if u in ("b", "p", "", "plus") and (v < 15 if s != "nba" else 120 < v < 320)), None); mo = " moins de " in Q["T"]
    if re.search(r" (?:2|deux) equipes marquent| btts | but partout| chaque equipe", Q["T"]) and s != "nba":
        b = M["a"].get("btts") if s == "foot" else 100 * (1 - math.exp(-A["x"])) * (1 - math.exp(-B["x"])); return R("%s : %s de chances que les deux équipes marquent." % (verdict(b), pc(b)), d=_detail_match(M), E=[_match(M)], a=voir)
    if s == "nba":
        if v is None: return R("Environ %d points attendus au total : %d pour %s, %d pour %s." % (round(x), round(A["x"]), le(A), round(B["x"]), le(B)), E=[_match(M)], a=voir)
        p = 100 * .5 * math.erfc((v - x) / (19.0 * math.sqrt(2)))
    else:
        v = v if v is not None else (2.5 if s == "foot" else 5.5); n = int(math.floor(v)) + (0 if v == int(v) and " ou plus " in Q["T"] else 1); p = 100 * (1 - sum(math.exp(-x) * x ** i / math.factorial(i) for i in range(n)))
        if s == "foot" and v == 2.5 and M["a"].get("o25") is not None: p = float(M["a"]["o25"])
        if re.search(r" combien de buts? | (?:marquer|mettre|avoir) combien ", Q["T"]) and not [1 for w, u in Q["N"] if u in ("b", "", "plus")]: return R("Environ %s buts attendus : %s pour %s, %s pour %s." % (nb(x, 1), nb(A["x"], 1), le(A), nb(B["x"], 1), le(B)), d=["%s de chances d'avoir plus de %s buts." % (pc(p), nb(v, 1))], E=[_match(M)], a=voir, s=["Quel score ?", "Qui va marquer ?"])
    if mo: p = 100 - p
    u = "points" if s == "nba" else "buts"
    return R("%s : %s de chances d'avoir %s de %s %s." % (verdict(p), pc(p), "moins" if mo else "plus", nb(v, 0 if v == int(v) else 1), u), d=_detail_match(M), E=[_match(M)], a=voir, s=["Quel score ?", "Qui va marquer ?"])
def _joueurs_de(M, k, cotes=("A", "B"), n=4, Q=None):
    """« Qui va marquer pour Montreal ? »"""
    s = M["s"]; T = M[cotes[0]] if len(cotes) == 1 else None; O = M["B" if cotes[0] == "A" else "A"]
    if s != "nba" and k in ("r", "3"): return R("Les rebonds et les paniers à 3 points, c'est au basket.", a=[["Voir le match", "match", s, M["m"]]])
    if M["et"] == "live": return joueurs_vif(M, k, cotes, Q)
    L = surs_du_match(M, n, k, cotes, Q)
    if not L: return R("Le site n'a pas encore de % pour ce match.", E=[_match(M)])
    x = L[0]; q = verbe(s, x["k"])
    return R("%s : %s de chances de %s." % (_nomx(x), pc(x["pe"]), q) + (" C'est le plus haut %s." % ("de l'équipe" if T else "du match") if s != "nba" else ""), d=["%s jou%s %s contre %s." % (Le(T), acc(T, "ent", "e"), quand(M["t"]), le(O))] if T else [], L=L, E=[_match(M)] if not T else [], a=[["Voir le match", "match", s, M["m"]]], c={"k": k}, s=["Et pour une passe ?" if k == "b" else "Et pour marquer ?", "Qui va gagner ?"] if s != "nba" else ["Et pour les rebonds ?", "Qui va gagner ?"])
def _nomx(x): m = str(x["n"]).split(" "); return " ".join(m[1:] + m[:1]) if x["lg"] == "khl" and len(m) > 1 and x["pid"].isdigit() else x["n"]
def gardiens_de(Q, M, T=None):
    s = M["s"]; A, B = M["A"], M["B"]; V = [T] if T else [A, B]; L = []; W = []
    for X in V:
        G = _gardiens(s, M["lg"], X["c"]); g = M["a"].get("ge" if X is A or X["c"] == A["c"] else "gd") or {}
        if s != "foot" and g.get("nom"): W.append((X, g["nom"], [y for y in G if str(y.get("id")) == str(g.get("id"))]))
        L += ([y for y in G if str(y.get("id")) == str(g.get("id"))] + [y for y in G if str(y.get("id")) != str(g.get("id"))])[:2 if T else 1]
    if s == "liiga": return R("La Liiga ne publie pas les chiffres de ses gardiens pour la saison.", E=[_match(M)])
    t = "Dans le but %s : %s." % (quand(M["t"], True), liste("%s pour %s" % (n, le(X)) for X, n, _g in W)) if W else "Le gardien n'est pas encore annoncé. Voici ceux de l'équipe." if T else "Les gardiens ne sont pas encore annoncés." if s != "foot" else "Voici " + ("le gardien %s." % de(T) if T else "les gardiens des deux équipes.")
    return R(t, G={"lg": M["lg"], "s": s, "L": L} if L else None, d=["C'est le gardien le plus probable, pas encore officiel." if M["et"] == "pre" else "C'était le gardien le plus probable avant le match."] if W and s != "foot" else [], a=[["Voir le match", "match", s, M["m"]]], s=["Qui va gagner ?", "Qui va marquer ?"])
def blesses(Q, V, M=None):
    W = []; tot = 0; s = V[0]["s"]
    for T in V:
        L = _absents(s, T["lg"], T["c"], M or prochain(s, T["c"], T["lg"])); tot += len(L)
        for b in L[:8 if len(V) == 1 else 5]: W.append({"n": b["n"], "t": (T["n"] + ", " if len(V) > 1 else "") + (b["r"][:1].lower() + b["r"][1:] if b["r"] else "absent"), "v": "retour " + b["ret"] if b.get("ret") else "", "lo": T["lo"], "o": ["p", T["lg"], b["id"]] if b["id"] else None})
    if s == "magnus" and not tot: return R("La Ligue Magnus n'annonce pas ses blessés. La composition officielle sort peu avant le match.", d=["Elle apparaît alors sur la page du match."])
    if s == "khl" and not tot: return R("La " + NOM[s] + " n'annonce pas ses blessés. Le site le voit seulement quand un joueur manque plusieurs matchs.")
    n = liste(le(T) for T in V); t = "Aucun absent annoncé pour %s." % n if not tot else "%s pour %s." % (plur(tot, "absent annoncé", "absents annoncés"), n)
    return R(t, R=[{a: b for a, b in w.items() if b} for w in W], d=["Les dates de retour sont des estimations."] if any(w["v"] for w in W) else [], a=[["Voir l'équipe", "ouvre", "t", V[0]["lg"], V[0]["c"]]] if len(V) == 1 else [], s=["Qui va gagner ?", "Qui va marquer pour %s ?" % le(V[0])])
def _compo(Q, M, X):
    """« Qui est titulaire ? » (foot) : la composition officielle, sinon ceux qui commencent d'habitude."""
    A = X["c"] == M["A"]["c"]; L = [p for p in M["a"].get("jh" if A else "ja") or [] if p.get("id") and not p.get("ab")]; of = [p for p in L if p.get("off") == 1]; V = of if len(of) > 6 else sorted((p for p in L if str(p.get("pos") or "")[:1].upper() != "G"), key=lambda p: -(p.get("min") or 0))[:10]
    if not V: return None
    P = {"G": 0, "D": 1, "M": 2, "F": 3}; N_ = {"G": "gardien", "D": "défenseur", "M": "milieu", "F": "attaquant"}; q = lambda p: str(p.get("pos") or "")[:1].upper(); V = sorted(V, key=lambda p: P.get(q(p), 2))[:11]
    voir = [["Voir le match", "match", M["s"], M["m"]]]
    return R("La composition officielle %s %s." % (de(X), quand(M["t"], True)) if of else "La composition %s n'est pas encore sortie. Voici ceux qui commencent d'habitude." % de(X), d=[] if of else ["Elle arrive environ 1 heure avant le match."], R=[{"n": p["nom"], "t": N_.get(q(p), ""), "v": "marque : " + pc(chance(M, p, "b") or 0) if chance(M, p, "b") and q(p) != "G" else "", "lo": X["lo"], "o": ["p", M["lg"], str(p["id"])]} for p in V], a=voir, s=["Qui va marquer pour %s ?" % le(X), "Qui va gagner ?"])
def equipe(Q, z):
    """Tout ce qu'on peut demander sur une equipe."""
    F = Q["F"]; s, lg, c = z[1], z[2], z[4]; X = cote_eq(s, lg, c); voir = [["Voir l'équipe", "ouvre", "t", lg, c]]; k = Q["k"]; T = Q["T"]; j = Q["j"]
    if not X["e"]: X.update(n=z[5], nom=z[5], lo=z[8])
    fut = re.search(r" (?:va|vont|peut|chances|gagner|ce soir|demain|prochain\w*|marquer) ", T)
    if not k and j["t"] != "hier" and re.search(r" (?:fini|finie|termine|terminee) ", T):          # « le match des Bulls est fini ? »
        M = prochain(s, c, lg)
        if M and M["et"] == "live": r = match_vif(Q, M, voir); return dict(r, t=r["t"].replace("Le match est en cours", "Pas encore, le match est en cours"))
        if M and M["et"] == "pre" and jour._jour(M["t"]) == j["a"]: return R("Pas encore commencé : %s jou%s %s contre %s." % (le(X), acc(X, "ent", "e"), quand(M["t"]), le(M["B"] if M["A"]["c"] == c else M["A"])), E=[_match(M)], a=voir, s=["Qui va gagner ?", "Le dernier résultat %s" % de(X)])
        return _resultat(Q, X, voir)
    if j["t"] == "hier" or (F & {"passe_", "hier"} and not fut): return _resultat(Q, X, voir)
    if "classement" in F or re.search(r" (?:combien de points|quelle place|quel rang)", T): return _rang(X, voir)
    if "stats" in F and not k and not re.search(r" (?:combien|nombre) de buts? .*(?:le|du|ce|au) (?:prochain )?match ", T): return _forme(X, voir)
    M = prochain(s, c, lg)
    if j["dit"]:
        W = next((Y for Y in matchs(s, (j["a"], j["b"])) if c in (Y["A"]["c"], Y["B"]["c"])), None)
        if W: M = W
    if M is None:
        if "gardien" in F and s in ("nhl", "khl", "magnus", "foot"): return R("Les gardiens %s :" % de(X), G={"lg": lg, "s": s, "L": _gardiens(s, lg, c)[:3]}, a=voir)
        if "blesse" in F: return blesses(Q, [X])
        v = plus_loin(s, X["c"])
        return R(v.replace("Le prochain match", "Le prochain match " + de(X)) if v else "%s n'%s pas de match prévu dans les prochains jours." % (Le(X), acc(X, "ont", "a")), d=[PLUS_TARD] if v else [], a=voir, s=["La forme %s" % de(X), "Le classement"])
    X = M["A"] if M["A"]["c"] == c else M["B"]; O = M["B"] if X is M["A"] else M["A"]; A = []
    if j["dit"] and M["t"] and not j["a"] <= jour._jour(M["t"]) <= j["b"]: A = ["Pas de match %s pour %s. Le prochain : %s." % (periode(j), le(X), quand(M["t"]))]
    if "gardien" in F and s != "nba": return gardiens_de(Q, M, X)
    if "blesse" in F: return (_compo(Q, M, X) if s == "foot" and re.search(r" (?:titulaires?|compos?|composition\w*|remplacants?|alignements?|qui joue) ", T) else None) or blesses(Q, [X], M)
    if F & {"ouvert", "exact"} or re.search(r" (?:combien|nombre) de buts", T): return match(Q, M)
    if k in ("b", "a", "p", "d", "2", "r", "3"): r = _joueurs_de(M, k, ("A",) if X is M["A"] else ("B",), Q=Q); r["d"] = (A + (r.get("d") or []))[:2]; return r
    if (F & {"prochain", "heure"} or ("matchs" in F and not k)) and not (F & {"chances", "cote", "gagne"}):
        return R("%s jou%s %s contre %s." % (Le(X), acc(X, "ent", "e"), quand(M["t"]), le(O)) if M["et"] == "pre" else "%s jou%s en ce moment contre %s." % (Le(X), acc(X, "ent", "e"), le(O)), E=[_match(M)], a=[["Voir le match", "match", s, M["m"]]] + voir, s=["Qui va gagner ?", "Qui va marquer ?"])
    if M["et"] != "pre" or X.get("p") is None: return match(Q, M)
    v = float(X["p"]); L = [x for x in (pari_eq(M, c, "n" if k == "n" else "v"), pari_eq(M, c, "dc") if s == "foot" and k != "n" else None) if x] if ouverts(M) else []
    if M["N"] and re.search(r" gagn\w* ou (?:\w+ ){0,3}nuls? | nuls? ou (?:\w+ ){0,3}(?:gagn\w*|victoire) | victoire ou (?:\w+ ){0,2}nuls? | (?:double chance|perd\w* pas|pas perdre) ", T): w = float(X["p"]) + M["N"]; return R("%s : %s %s %s de chances de gagner ou de faire match nul %s contre %s." % (verdict(w), le(X), acc(X, "ont", "a"), pc(w), quand(M["t"], True), le(O)), d=["Gagner : %s. Match nul : %s." % (pc(v), pc(M["N"])), "Ce pari s'appelle « double chance »."], E=[_match(M)], L=L[::-1], a=voir)
    if k == "n" and M["N"]: return match(Q, M)
    if "cote" in F and L and not (F & {"chances"}): x = L[0]; jp = 100.0 / v; return R("%s à la victoire : cote %s%s." % (Le(X), co(x["c"]), "" if x["ub"] else " environ"), d=["Avec %s de chances, le juste prix est %s." % (pc(v), co(jp))], L=L, E=[_match(M)], a=voir)
    if re.search(r" (?:perd|perdre|perdra|perdent) ", T): v = float(O["p"]); return R("%s : %s de chances que %s perd%s %s contre %s." % (verdict(v), pc(v), le(X), acc(X, "ent", "e"), quand(M["t"], True), le(O)), E=[_match(M)], a=voir)
    if "pourquoi" in F: return _pourquoi_eq(M, X, O, voir)
    t = "%s : %s %s %s de chances de gagner %s contre %s." % (avis(Q, v), le(X), acc(X, "ont", "a"), pc(v), quand(M["t"], True), le(O))
    return R(t, d=(A + (["Match nul : %s." % pc(M["N"])] if M["N"] else []) + _detail_match(M))[:3], E=[_match(M)], L=L, a=[["Voir le match", "match", s, M["m"]]] + voir, s=["Pourquoi ?", "Qui va marquer pour %s ?" % le(X), "Quel score ?"] if s != "nba" else ["Pourquoi ?", "Qui va marquer le plus ?"])
def _pourquoi_eq(M, X, O, voir):
    s = M["s"]; D = []; e, o = X["e"] or {}, O["e"] or {}
    if s == "foot":
        F = _foot(); a, b = (next((r for r in ((_safe(F.classement, M["lg"]) or {}).get("rows") or []) if r["t"] == T["c"]), None) for T in (X, O))
        if a and b and a.get("mj") and b.get("mj"): D += ["%s est %s du classement, %s est %s." % (X["n"], _eme(a["rk"]), O["n"], _eme(b["rk"])), "Buts par match : %s contre %s." % (nb(a["bp"] / a["mj"]), nb(b["bp"] / b["mj"]))]
    else:
        if e.get("v") is not None and o.get("v") is not None: D.append("Cette saison : %s pour %s, %s pour %s." % (plur(e["v"], "victoire"), le(X), plur(o["v"], "victoire"), le(O)))
        if e.get("l10v") is not None and o.get("l10v") is not None: D.append("Sur les 10 derniers matchs : %d victoires contre %d." % (e["l10v"], o["l10v"]))
    D.append("Match à domicile pour %s." % le(M["A"] if s == "foot" else M["B"]))
    return R("%s %s %s de chances de gagner. Voici pourquoi." % (Le(X), acc(X, "ont", "a"), pc(X["p"])), d=D[:3], E=[_match(M)], a=voir)
def _eme(n): return "1er" if int(n) == 1 else "%de" % int(n)
def _resultat(Q, X, voir):
    j = Q["j"]; x = dernier(X["s"], X["c"], X["lg"], str(j["a"])[:10] if j["t"] == "hier" else "")
    if not x: return R("Je n'ai pas le dernier résultat %s." % de(X), a=voir)
    d, O, a, b, mid = x
    if j["t"] == "hier" and d and str(j["a"]) != str(d)[:10]: A = ["%s n'%s pas joué %s." % (Le(X), acc(X, "ont", "a"), jour_txt(j["a"]))]
    else: A = []
    if a is None or b is None: return R("Dernier match %s : contre %s, %s." % (de(X), le(O), le_jour(d)), a=voir)
    t = "%s %s %s contre %s, %d à %d." % (Le(X), acc(X, "ont", "a") + (" gagné" if a > b else " perdu" if a < b else " fait match nul"), le_jour(d) or "au dernier match", le(O), max(a, b), min(a, b))
    return R(t if not A else A[0], d=[t] if A else [], a=voir, s=["Le prochain match %s" % de(X), "La forme %s" % de(X)])
def _rangs(s, lg):
    """[(equipe, points, matchs, place)] du classement."""
    if s == "foot": return [(r["t"], r["pts"], r["mj"], r["rk"]) for r in (_safe(_foot().classement, lg) or {}).get("rows") or []]
    E = _don(s).get("eq") or {}; L = sorted(E.items(), key=lambda z: (-(z[1].get("pc") or 0) if s == "nba" else -(z[1].get("pts") or 0), z[1].get("gp") or 0, -(z[1].get("v") or 0)))
    return [(c, e.get("v") if s == "nba" else e.get("pts"), e.get("gp"), i + 1) for i, (c, e) in enumerate(L)]
def _rang(X, voir):
    s = X["s"]; L = _rangs(s, X["lg"]); r = next((r for r in L if r[0] == X["c"]), None)
    if not r: return R("Je n'ai pas le classement %s pour le moment." % de(X), a=voir)
    e = X["e"] or {}; t = "%s %s %s de la conférence %s." % (Le(X), acc(X, "sont", "est"), _eme(e["rg"]), "Est" if e.get("conf") == "East" else "Ouest") if s == "nba" and e.get("rg") else "%s %s %s sur %d, avec %d points en %d matchs." % (Le(X), acc(X, "sont", "est"), _eme(r[3]), len(L), r[1], r[2])
    i = L.index(r); V = L[max(0, min(i - 2, len(L) - 5)):][:5]
    return R(t, R=[_ligne_eq(s, X["lg"], q) for q in V], a=voir + [_va("Voir le classement", s if s != "foot" else X["lg"], "class")], s=["La forme %s" % de(X), "Le prochain match %s" % de(X)])
def _ligne_eq(s, lg, q):
    T = cote_eq(s, lg, q[0]); return {"n": "%d. %s" % (q[3], T["n"]), "t": plur(q[2] or 0, "match"), "v": plur(q[1] or 0, "victoire") if s == "nba" else "%d pts" % (q[1] or 0), "lo": T["lo"], "o": ["t", lg, q[0]]}
def _forme(X, voir):
    s = X["s"]
    if s == "foot":
        r = next((r for r in ((_safe(_foot().classement, X["lg"]) or {}).get("rows") or []) if r["t"] == X["c"]), None)
        if not r: return R("Je n'ai pas la forme %s pour le moment." % de(X), a=voir)
        f = r.get("f5") or ""; return R("%s : %s, %s et %s sur les %d derniers matchs de championnat." % (X["n"], plur(f.count("V"), "victoire"), plur(f.count("N"), "nul"), plur(f.count("D"), "défaite"), len(f)), d=["Cette saison : %s marqués et %s encaissés en %s." % (plur(r["bp"], "but"), plur(r["bc"], "but"), plur(r["mj"], "match"))] if r.get("mj") else [], a=voir, s=["Le prochain match %s" % de(X), "Le classement %s" % de(X)])
    e = X["e"] or {}; L = cinq(s, X["c"]); v = sum(1 for g in L if g.get("win"))
    return R("%s : %s sur les %d derniers matchs." % (Le(X), plur(v, "victoire"), len(L)) if L else "%s : %s sur les 10 derniers matchs." % (Le(X), plur(e["l10v"], "victoire")) if e.get("l10v") is not None else "%s : %s cette saison." % (Le(X), plur(e.get("v") or 0, "victoire")), d=["Cette saison : %s et %s." % (plur(e.get("v") or 0, "victoire"), plur((e.get("d") or 0) + (e.get("dp") or 0), "défaite")), "En moyenne : %s %s marqués et %s encaissés par match." % (nb(e.get("bpm") or 0), "points" if s == "nba" else "buts", nb(e.get("bcm") or 0))], a=voir, s=["Le prochain match %s" % de(X), "Le classement %s" % de(X)])

# ---------------- comparer, assembler ----------------
def remplacants(Q, z):
    """« Qui mettre à la place de McMichael ? » : les mieux places du meme soir, pour le meme pari (mieux.py)."""
    M = prochain(z[1], equipe_de(z), z[2]); p = dans(M, z[4])[0] if M else None
    if p is None or M["et"] != "pre": return None
    k = genre(z[1], Q["k"] if Q["k"] not in (None, "v", "n") else {"nba": "p", "foot": "b"}.get(z[1], "p"), Q, p); v = chance(M, p, k); ab = etat(M, p)[0] == "abs"
    if not v: return None
    V = [x for x in mieux.payload(M["lg"], M["d"], k).get("L") or [] if x["pid"] != str(z[4]) and (ab or x["p"] >= v + 8)]; V.sort(key=lambda x: (x["z"], x["mid"] == str(M["id"]), -x["p"])); L = []
    for x in V[:4]:
        N = next((N for N in (_tous_hockey(z[1]) if z[1] != "foot" else [_norm_foot(x["lg"], _foot().E[x["lg"]].m[x["mid"]])]) if str(N["id"]) == x["mid"]), None); q = dans(N, x["pid"])[0] if N else None; y = pari(N, x["pid"], x["k"], chance(N, q, x["k"])) if q else None
        if y: L.append(y)
    n = _nomj(z); d = "d'" if jour.nu(n)[:1] in tuple("aeiou") else "de "
    if not L: return R("Je n'ai personne de mieux placé que %s ce soir-là pour %s." % (n, verbe(z[1], k)), s=["Le pari le plus sûr", "Les pépites"], c={"k": k})
    if L[0]["k"] == k: t = "%s, le mieux placé du même soir : " % ("%s ne devrait pas jouer. À sa place" % n if ab else "À la place %s%s (%s)" % (d, n, pc(v)))
    else: t = "%s : personne n'est nettement mieux placé ce soir-là que %s (%s). Un pari plus facile : " % (maj(verbe(z[1], k)), n, pc(v))
    t += "%s, %s de chances de %s." % (_nomx(L[0]), pc(L[0]["pe"]), verbe(z[1], L[0]["k"]))
    return R(t, d=["Plus de chances, c'est souvent une cote plus petite."], L=L, a=[["Ouvrir mon ticket", "nav", "ticket"]], s=["Un ticket avec eux ?"] if len(L) > 1 else [], c={"k": k})
def _attendus(Q, V):
    """Basket, « Siakam ou Strus ? » : le total attendu de chacun a la fin de son match (ce qu'il a deja, plus ce qu'on attend encore). [(total, nom, match, ce qu'il a, joueur, pari)], ou None s'il en manque un."""
    W = []
    for z in V[:4]:
        M = prochain(z[1], equipe_de(z), z[2]) if z[1] == "nba" and z[3] == "p" else None; p = dans(M, z[4])[0] if M else None; r = _maintenant(M, z[4]) if M and M["et"] == "live" else {}
        if not p or not p.get("mu") or etat(M, p)[0] == "abs" or r is None: return None
        g = genre("nba", Q["k"] if Q["k"] not in (None, "v", "n") else "p", Q, p) or "p10"; i = "bap2".index(g[0]); W.append((float(r.get("rapt"[i]) or 0) + p["mu"][i] * (arret.temps(M) if M["et"] == "live" else 1), z, M, r, p, g))
    return sorted(W, key=lambda w: -w[0])
def comparer(Q, V):
    """« Crosby ou Ovechkin ? » : deux a quatre noms cote a cote."""
    At = _safe(_attendus, Q, V) if len(V) > 1 and all(z[1] == "nba" and z[3] == "p" for z in V[:4]) else None
    if At and any(w[2]["et"] == "live" for w in At):          # un match de basket en cours : on compare les totaux attendus a la fin
        q = ("rebonds", "passes", "points", "paniers à 3 points")["bap2".index(At[0][5][0])]; a, b = At[0], At[1]; f = lambda w: pari(w[2], w[1][4], w[5], 50) or {}
        t = ("Presque pareil : environ %d %s pour %s et %d pour %s." % (round(a[0]), q, _nomj(a[1]), round(b[0]), _nomj(b[1])) if round(a[0]) - round(b[0]) < 2 else "Plutôt %s : environ %d %s à la fin du match, contre %d pour %s." % (_nomj(a[1]), round(a[0]), q, round(b[0]), _nomj(b[1])))
        return R(t, R=[{"n": _nomj(w[1]), "t": _fait1("nba", w[3], w[5]) + " pour le moment" if w[2]["et"] == "live" else quand(w[2]["t"]), "v": "environ %d" % round(w[0]), "ph": f(w).get("ph"), "lo": f(w).get("lo"), "co": f(w).get("co"), "o": lien(w[1])} for w in At], c={"k": Q["k"]})
    J = []; manque = []; vif = []; deja = []; nq = lambda z: _nomj(z) if z[3] == "p" else le(cote_eq(z[1], z[2], z[4]))
    for z in V[:4]:
        M = prochain(z[1], equipe_de(z), z[2]); k0 = Q["k"]; p = dans(M, z[4])[0] if M and z[3] == "p" else None
        if z[3] == "t":
            x = pari_eq(M, z[4]) if M and M["et"] in ("pre", "live") else None; y = en_jeu(M, x["pid"], x["k"], x["pe"]) if x else None
            if y: x = dict(x, pe=y["p"]); vif.append((x, z))
            if x and (y or M["et"] == "pre"): J.append((float(x["pe"]), x, z))
            else: manque.append(nq(z))
            continue
        k = genre(z[1], k0 if k0 not in (None, "v", "n") else {"nba": "p", "foot": "b"}.get(z[1], "p"), Q, p) if p else None; v = chance(M, p, k) if k and etat(M, p)[0] != "abs" else None; y = en_jeu(M, z[4], k, v) if v else None; x = pari(M, z[4], k, y["p"] if y else v) if v and (y or M["et"] == "pre") else None
        if y and y.get("r") == "g": r = _maintenant(M, z[4]) or {}; deja.append(_nomj(z) + (" (%s)" % _fait1(z[1], r, k if k0 else None) if any(r.values()) else ""))
        elif x:
            J.append((y["p"] if y else v, x, z))
            if y: vif.append((x, z))
        else: manque.append(_nomj(z))
    G = [g for z in V[:3] if z[1] in ("nhl", "khl", "magnus") for g in ((_gardien(z) or {}).get("G") or {}).get("L") or []]
    if len(G) == len(V[:3]) and len({z[1] for z in V[:3]}) == 1:          # « Dobes ou Fowler ? » : deux gardiens
        m = max(G, key=lambda g: float(g.get("pa") or 0)); X = [_gardien(z)["t"] for z in V[:3]]; x = next((t for t in X if "devrait garder" in t), "")
        return R(x or "%s arrête plus de tirs cette saison : %s\u00a0%%." % (m["n"], nb(m["pa"])), d=["%s arrête plus de tirs cette saison : %s\u00a0%%." % (m["n"], nb(m["pa"]))] if x else [], G={"lg": V[0][1], "s": V[0][1], "L": G}, s=["Qui va gagner ?"])
    D = (["Déjà fait : %s." % liste(deja)] if deja else []) + (["%s jou%s en ce moment : c'est la chance d'ici la fin du match." % (maj(liste(nq(z) for _x, z in vif)), "ent" if len(vif) > 1 or nq(vif[0][1]).startswith("les ") else "e")] if vif else []) + (["Pas de % pour " + liste(manque) + " : pas de match prochainement, ou absence."] if manque else [])
    if not J: return R("C'est déjà fait pour %s." % liste(deja)) if deja else R("Pas de match prochainement pour %s." % liste(manque))
    J.sort(key=lambda q: -q[0]); a = J[0]; vifs = [id(x) for x, _z in vif]; pre = [x for _v, x, _z in J if id(x) not in vifs]; R_ = [{"n": _nomx(x) if z[3] == "p" else x["n"], "t": "En ce moment", "v": pc(v), "ph": x.get("ph"), "lo": x.get("lo"), "co": x.get("co"), "o": lien(z)} for v, x, z in J if id(x) in vifs]
    if all(z[3] == "t" for z in V[:4]) and len(J) > 1 and len({x["mid"] for _v, x, _z in J}) == len(J):
        D.append("Ce sont %s matchs différents." % ("deux" if len(J) == 2 else str(len(J))))
        if len({(z[1], z[2]) for z in V[:4]}) == 1:
            W = {r[0]: r[3] for r in _rangs(V[0][1], V[0][2])}; P = [(cote_eq(z[1], z[2], z[4]), W.get(z[4])) for z in V[:4]]
            if all(r for _t, r in P): D.append("Au classement : %s." % liste("%s %s" % (le(t), _eme(r)) for t, r in P))
    if len(J) == 1: return R("%s : %s de chances de %s %s." % (maj(nq(a[2])), pc(a[0]), verbe(a[1]["s"], a[1]["k"]), "d'ici la fin du match" if vif else quand(H["sec"](a[1]["u"]), True)), d=[x for x in D if not (vif and " en ce moment : " in x)], L=pre, R=R_)
    b = J[1]; e = a[0] - b[0]
    if a[1]["k"] != b[1]["k"]: t = "%s : %s de chances de %s. %s : %s de chances de %s." % (maj(nq(a[2])), pc(a[0]), verbe(a[1]["s"], a[1]["k"]), maj(nq(b[2])), pc(b[0]), verbe(b[1]["s"], b[1]["k"]))
    else: t = ("Presque pareil : %s pour %s, %s pour %s." % (pc(a[0]), nq(a[2]), pc(b[0]), nq(b[2])) if e < 3 else "Plutôt %s : %s de chances de %s, contre %s pour %s." % (nq(a[2]), pc(a[0]), verbe(a[1]["s"], a[1]["k"]), pc(b[0]), nq(b[2])))
    if At: D.insert(0, "Le site attend environ %s." % liste("%d %s pour %s" % (round(w[0]), ("rebonds", "passes", "points", "paniers à 3 points")["bap2".index(w[5][0])], _nomj(w[1])) for w in At))
    return R(t, d=D, L=pre, R=R_, s=[] if vif else ["Les deux ensemble ?", "Pourquoi ?"] if len(J) == 2 else ["Tous ensemble ?"], c={"k": Q["k"]})
def ensemble(Q, V):
    """Plusieurs noms dans un seul ticket. Le % et la cote du ticket entier sont calcules sur le telephone, exactement comme « Mon ticket »."""
    L = []; manque = []; com = []
    for z in V[:12]:
        M = prochain(z[1], equipe_de(z), z[2]); x = None
        if M and M["et"] == "live": com.append(_nomj(z) if z[3] == "p" else z[5]); continue
        if M and ouverts(M):
            if z[3] == "t": x = pari_eq(M, z[4])
            else:
                p = dans(M, z[4])[0]; k = genre(z[1], Q["k"] if Q["k"] not in (None, "v", "n") else {"nba": "p", "foot": "b"}.get(z[1], "p"), Q, p) if p else None; v = chance(M, p, k) if k and etat(M, p)[0] != "abs" else None
                x = pari(M, z[4], k, v) if v else None
        if x: L.append(x)
        else: manque.append(_nomj(z) if z[3] == "p" else z[5])
    if len(L) < 2 and com and len(V) > 1 and re.search(r" (?:tickets?|combines?|ensemble) ", Q["T"]):
        return R("Trop tard pour %s : %s déjà commencé." % (liste(com), "le match a" if len(com) == 1 else "les matchs ont"), d=(["Il reste %s : %s de chances de %s." % (L[0]["n"], pc(L[0]["pe"]), verbe(L[0]["s"], L[0]["k"]))] if L else []) + ["On ne peut plus ajouter un pari quand le match a commencé."], L=L, s=["Un ticket pour ce soir", "Les matchs en cours"])
    if len(L) < 2: return comparer(Q, V)
    return R("Ensemble : {P} de chances, cote {C}.", d=["Un seul raté et le ticket est perdu."] + (["Le match a déjà commencé pour %s." % liste(com)] if com else []) + (["Pas de match à venir pour %s." % liste(manque)] if manque else []), tk={"L": L}, s=["Un ticket plus sûr", "Lequel est le plus risqué ?"])

# ---------------- la soiree ----------------
def _sports(Q, lg, tout=True):
    """Les sports concernes : ceux de la question, sinon celui de la page, sinon tous."""
    if Q["S"]: return [s for s in SPORTS if s in Q["S"]]
    s = "foot" if lg and lg not in HOCKEY and lg not in ("nba", "tous", "tennis") else lg
    return [s] if s in SPORTS else list(SPORTS)
def _soiree(S, j, lgf=None):
    L = []
    for s in S: L += _safe(matchs, s, (j["a"], j["b"]), lgf) or []
    return sorted(L, key=lambda M: M["t"])
def _suivant(S, lgf=None):
    """Le prochain match, quand il n'y a rien le jour demande."""
    a = jour._jour(time.time()); L = [M for s in S for M in (_safe(matchs, s, (a, a + timedelta(days=12)), lgf, 0) or []) if ouverts(M)]
    return min(L, key=lambda M: M["t"]) if L else None
def _rien(S, j, lgf=None):
    M = _suivant(S, lgf); n = _dans_sp(S) if not lgf else " de " + _foot().LIGUES[lgf]["nom"]
    return R("Pas de match%s %s." % (n, periode(j)) + (" Le prochain : %s." % quand(M["t"]) if M else ""), E=[_match(M)] if M else [], s=["Les matchs %s" % quand(M["t"], True)] if M else [])
def les_matchs(Q, lg):
    S = _sports(Q, lg); j = Q["j"]; L = _soiree(S, j, Q["lg"])
    if j["a"] == j["b"] == jour._jour(time.time()) and not j["dit"] and not [M for M in L if M["et"] != "fin"]:
        M = _suivant(S, Q["lg"])
        if M: d = jour._jour(M["t"]); j = dict(j, a=d, b=d); L = _soiree(S, j, Q["lg"])
    V = [M for M in L if M["et"] in ("pre", "live")] or L
    if not V: return _rien(S, j, Q["lg"])
    P = [M for M in V if M["et"] == "pre"]; n = len(V)
    if len(S) > 1 and n > 8:          # beaucoup de matchs : les 2 premiers de chaque sport
        W = []; [W.append(M) for s in S for M in [M for M in V if M["s"] == s][:2]]; V = sorted(W, key=lambda M: M["t"])
    N = [(s, sum(1 for M in L if M["s"] == s and M["et"] in ("pre", "live"))) for s in S]
    t = "%s%s %s%s." % (plur(n, "match"), _dans_sp(S) if not Q["lg"] else " de " + _foot().LIGUES[Q["lg"]]["nom"], periode(j), ", le premier à " + P[0]["h"] if P and n > 1 and j["a"] == j["b"] else " à " + P[0]["h"] if P and n == 1 else "")
    return R(t, d=[", ".join("%s : %d" % (maj(NOM[s]), c) for s, c in N if c) + "."] if len(S) > 1 else [], E=[_match(M) for M in V[:10]], a=[_va("Voir tous les matchs", S[0], "matchs")] if len(S) == 1 else [], s=["Le pari le plus sûr", "Qui va marquer ?", "Les pépites"])
def en_direct(Q, lg):
    S = _sports(Q, lg); L = [M for M in _soiree(S, dict(Q["j"], a=jour._jour(time.time()) - timedelta(days=1), b=jour._jour(time.time()))) if M["et"] == "live"]
    if not L and len(S) == 1 and not Q["S"]: L = [M for M in _soiree(SPORTS, dict(Q["j"], a=jour._jour(time.time()) - timedelta(days=1), b=jour._jour(time.time()))) if M["et"] == "live"]
    if not L: M = _suivant(S); return R("Aucun match en cours%s." % _dans_sp(S) + (" Le prochain : %s." % quand(M["t"]) if M else ""), E=[_match(M)] if M else [])
    return R("%s en ce moment." % (plur(len(L), "match") + " en cours"), E=[_match(M) for M in L[:10]])
def qui(Q, lg, k):
    """« Qui va marquer ce soir ? »"""
    S = _sports(Q, lg); j = Q["j"]; F_ = Q["F"]
    if k in ("r", "3") or (k == "p" and len(S) > 1 and "nba" in S and "top" in F_ and " points " in Q["T"]): S = ["nba"]
    elif k == "b" and len(S) > 1: S = [s for s in S if s != "nba"]
    L = [M for M in _soiree(S, j, Q["lg"]) if ouverts(M)]
    if not L and not j["dit"]:
        M = _suivant(S, Q["lg"])
        if M: d = jour._jour(M["t"]); j = dict(j, a=d, b=d); L = [M for M in _soiree(S, j, Q["lg"]) if ouverts(M)]
    if not L: return _rien(S, j, Q["lg"])
    n = next((int(v) for v, u in Q["N"] if (u == "n" or re.search(r" (?:buteurs|passeurs|pointeurs|marqueurs) ", Q["T"])) and 1 <= v <= 8), 5); V = []; o = Q.get("o", 0)
    for M in L: V += surs_du_match(M, 3, k, Q=Q)
    V.sort(key=lambda x: -x["pe"])
    if S == ["nba"] and k and "top" in F_:          # le plus de points, de rebonds... : ce que le site attend, pas le % d'un petit palier
        i = "bap2".find("b" if k == "r" else "2" if k == "3" else k[:1]); W = sorted(((float(p["mu"][i]), M, p) for M in L for c in ("jd", "je") for p in M["a"].get(c) or [] if i >= 0 and p.get("mu") and not p.get("ab")), key=lambda w: -w[0])[o:o + n]
        U = [x for x in (pari(M, str(p["id"]), genre("nba", k, None, p), chance(M, p, genre("nba", k, None, p)) or 50) for _v, M, p in W) if x]; m = {"b": "rebonds", "a": "passes", "p": "points", "2": "paniers à 3 points"}["bap2"[i]] if i >= 0 else ""
        if W and U: return R("%s %s : %s, environ %s %s %s." % ("Le plus de " + m if not o else "Ensuite", periode(j), _nomj2(W[0][2]), nb(W[0][0]) if i != 2 else str(int(round(W[0][0]))), m, "attendues" if m == "passes" else "attendus"), d=["Puis %s." % liste("%s (%s)" % (_nomj2(p), nb(v) if i != 2 else str(int(round(v)))) for v, _m, p in W[1:4])] if len(W) > 1 else [], L=U, c={"k": k}, a=[_va("Voir tous les pronos", "nba", "tips")], s=["Un ticket avec eux ?", "Et pour les rebonds ?" if k != "r" else "Et pour les points ?", "Les pépites"])
    V = V[o:o + n]
    if not V: return R("Le site n'a pas encore de % pour ces matchs.", E=[_match(M) for M in L[:5]])
    x = V[0]; q = {"b": "de marquer", "a": "de faire une passe", "p": "de faire un point", "2": "de faire 2 points ou plus", "d": "de marquer ou faire une passe"}.get(x["k"], "de " + verbe(x["s"], x["k"]))
    t = "%s %s : %s, avec %s de chances %s." % ("Le plus probable" if not o else "Ensuite", periode(j), _nomx(x), pc(x["pe"]), q)
    return R(t, d=["Même les plus probables ratent souvent : %s, c'est environ %d fois sur 10." % (pc(x["pe"]), round(x["pe"] / 10))] if x["pe"] < 68 else [], L=V, c={"k": k}, a=[_va("Voir tous les pronos", x["s"], "tips")], s=["Un ticket avec eux ?", "Et pour une passe ?" if k == "b" else "Et pour marquer ?", "Les pépites"])
def _nomj2(p): return str(p.get("nom") or "?")
def surs(Q, lg):
    """Le pari le plus sur."""
    S = _sports(Q, lg); V = []; o = Q.get("o", 0); now = time.time(); j = Q["j"]
    for s in S:
        for D in pronos(s):
            W = [x for x in jour._paris(D) if H["sec"](x.get("utc")) > now + 60 and (not j["dit"] or j["a"] <= jour._jour(H["sec"](x.get("utc"))) <= j["b"])]; vu = set(); n = 0
            for x in W[:40]:
                if x.get("pid") in vu: continue
                f = _safe(jour._complet, s, D, x)
                if f: vu.add(x.get("pid")); f["q"] = jour._quand(H["sec"](f["u"]), now); V.append(f); n += 1
                if n >= (6 if len(S) == 1 else 3): break
            if n: break
    if not V: L = [M for M in _soiree(S, j, Q["lg"]) if ouverts(M)]; return R("Les pronos %s ne sont pas encore prêts." % periode(j), d=[PLUS_TARD], E=[_match(M) for M in L[:5]], s=["Le pari le plus sûr ce soir"]) if L else _rien(S, j)
    V.sort(key=lambda x: -x["pe"]); V = V[o:o + (3 if len(S) == 1 or o else 4)]
    if not V: return R("Je n'ai pas d'autre pari aussi sûr pour le moment.", s=["Les pépites", "Un ticket à cote 5"])
    x = V[0]
    return R("%s : %s, %s de chances de %s %s." % ("Le pari le plus sûr" if not o else "Un autre", _nomx(x), pc(x["pe"]), verbe(x["s"], x["k"]), quand(H["sec"](x["u"]), True)), d=["Le plus sûr ne veut pas dire certain : ça rate encore environ %d fois sur 10." % max(1, 10 - round(x["pe"] / 10))], L=V, a=[_va("Voir tous les pronos", S[0], "tips")] if len(S) == 1 else [], s=["Un autre", "Un ticket pour ce soir", "Les pépites"])
def pepites(Q, lg):
    S = _sports(Q, lg); now = time.time(); V = []; hier = Q["j"]["t"] == "hier" or "passe_" in Q["F"] or "fiable" in Q["F"] or bool(_SOUVENT.search(Q["T"]))
    if hier: return _pepites_passees(S, Q)
    for s in S:
        for D in pronos(s):
            W = [x for z in D.get("sec") or [] if z.get("k") == "pep" for x in z.get("p") or [] if isinstance(x, dict) and H["sec"](x.get("utc")) > now + 60]
            for x in W[:4 if len(S) == 1 else 2]:
                f = _safe(jour._complet, s, D, x)
                if f: f["q"] = jour._quand(H["sec"](f["u"]), now); V.append(f)
            if W: break
    if not V: M = _suivant(S); return R("Pas de pépite%s pour le moment." % _dans_sp(S), d=["Le prochain match : %s." % quand(M["t"])] if M else [], s=["Le pari le plus sûr", "Les matchs du soir"])
    a = min(jour._jour(H["sec"](x["u"])) for x in V); W = [x for x in V if jour._jour(H["sec"](x["u"])) == a]; V = W if len(W) > 2 or Q["j"]["dit"] else V
    o = Q.get("o", 0); V = V[o:] or V; x = V[0]
    return R("La pépite : %s, %s de chances de %s, cote %s." % (_nomx(x), pc(x["pe"]), verbe(x["s"], x["k"]), co(x["c"])), d=["Une pépite, c'est un petit % mais une vraie occasion. Ça rate plus souvent que ça ne passe."], L=V[:5], a=[_va("Voir tous les pronos", S[0], "tips")] if len(S) == 1 else [], s=["Les pépites d'hier", "Le pari le plus sûr"])
_SOUVENT = re.compile(r" (?:semaine|souvent|passent|passaient|taux|en general|toujours|jamais|en moyenne|mois) ")
def _pepites_passees(S, Q):
    J = {}
    for s_, D in (_safe(H["pepites"]) or {}).items():
        for z in (D or {}).get("j") or []:
            for x in z.get("l") or []:
                q = x.get("lg") if x.get("lg") in SPORTS else "foot"
                if q in S: J.setdefault(str(z.get("d")), []).append(x)
    if not J: return R("Je n'ai pas encore de pépites terminées à te montrer.", s=["Les pépites du soir"])
    ok = lambda x: any(p[2] for p in x.get("p") or [] if len(p) > 2); F_ = sorted(d for d in J if d < str(jour._jour(time.time())))          # p : [pari, %, passe ou non] ; F_ : les soirs finis
    if F_ and Q["j"]["t"] != "hier" and (_SOUVENT.search(Q["T"]) or "fiable" in Q["F"] or " combien " in Q["T"]):
        F_ = F_[-7:]; n = sum(len(J[d]) for d in F_); g = sum(1 for d in F_ for x in J[d] if ok(x)); v = 100.0 * g / n
        return R("Sur les %d derniers soirs : %d pépites passées sur %d, soit %s." % (len(F_), g, n, pc(v)) if len(F_) > 1 else "%s : %d pépites passées sur %d." % (maj(le_jour(F_[0])), g, n), d=["Environ %d fois sur 10. Une pépite paie mieux qu'un favori, mais elle rate plus souvent." % max(1, round(v / 10)) if v < 60 else "C'est une bonne période : ça ne dure pas toujours."], a=[["Toutes les pépites", "url", "/pepites"]], s=["Les pépites du soir", "Les pépites d'hier"])
    d = str(Q["j"]["a"]) if str(Q["j"]["a"]) in J and Q["j"]["t"] == "hier" else F_[-1] if F_ else max(J); L = J[d]; g = [x for x in L if ok(x)]
    return R("%s : %d pépite%s sur %d %s passée%s." % (maj(le_jour(d)), len(g), "s" if len(g) > 1 else "", len(L), "sont" if len(g) > 1 else "est", "s" if len(g) > 1 else ""), d=["Passées : %s%s." % (liste(str(x.get("n")) for x in g[:8]) if len(g) < 9 else ", ".join(str(x.get("n")) for x in g[:8]), " et %d autres" % (len(g) - 8) if len(g) > 8 else "")] if g else ["Aucune n'est passée ce soir-là, ça arrive."], a=[["Toutes les pépites", "url", "/pepites"]], s=["Les pépites du soir"])
def favoris(Q, lg):
    """« Quelle equipe va gagner ? »"""
    S = _sports(Q, lg); j = Q["j"]; L = [M for M in _soiree(S, j, Q["lg"]) if ouverts(M) and M["A"].get("p") is not None]
    if not L and not j["dit"]:
        M = _suivant(S, Q["lg"])
        if M: d = jour._jour(M["t"]); j = dict(j, a=d, b=d); L = [M for M in _soiree(S, j, Q["lg"]) if ouverts(M) and M["A"].get("p") is not None]
    if not L: return _rien(S, j, Q["lg"])
    V = []
    for M in sorted(L, key=lambda M: -max(M["A"]["p"], M["B"]["p"]))[Q.get("o", 0):][:4]:
        x = pari_eq(M, (M["A"] if M["A"]["p"] >= M["B"]["p"] else M["B"])["c"])
        if x: V.append((x, M))
    if not V: return _rien(S, j, Q["lg"])
    x, M = V[0]; T = M["A"] if "eq:" + M["A"]["c"] == x["pid"] else M["B"]; O = M["B"] if T is M["A"] else M["A"]
    return R("L'équipe qui a le plus de chances %s : %s, %s contre %s." % (periode(j), le(T), pc(x["pe"]), le(O)), L=[x for x, _m in V], a=[_va("Voir tous les matchs", S[0], "matchs")] if len(S) == 1 else [], s=["Un ticket avec les favoris", "Qui va marquer ?"])
def plus_ouvert(Q, lg):
    S = [s for s in _sports(Q, lg) if s != "nba"] or ["nba"]; j = Q["j"]; L = [M for M in _soiree(S, j, Q["lg"]) if ouverts(M) and M["A"].get("x") is not None]
    if not L: return _rien(S, j, Q["lg"])
    L.sort(key=lambda M: -(M["A"]["x"] + M["B"]["x"])); M = L[0]
    return R("Le match avec le plus de %s attendus %s : %s contre %s, environ %s." % ("points" if S == ["nba"] else "buts", periode(j), le(M["A"]), le(M["B"]), nb(M["A"]["x"] + M["B"]["x"])), E=[_match(M) for M in L[:4]], s=["Qui va marquer ?", "Le pari le plus sûr"])
def hier(Q, lg):
    """Les resultats d'hier."""
    S = _sports(Q, lg); k = Q["k"]; F = Q["F"]; E = []; B = {}
    if "ticket" in F or "sur" in F or "fiable" in F: return bilan(Q, lg, True)
    for s in S:
        if s == "foot":
            F_ = _foot(); d = str(Q["j"]["a"] if Q["j"]["t"] == "hier" else jour._jour(time.time()) - timedelta(days=1))
            for x in ([Q["lg"]] if Q["lg"] else F_.LG_IDS):
                for m in list(F_.E[x].m.values()):
                    if m.get("date") == d and m.get("st") == "post":
                        E.append(_match(_norm_foot(x, m, False)))
                        for e in m.get("evd") or m.get("ev") or []:
                            if e.get("k") in ("but", "pen") and e.get("n"): B[(x, str(e.get("p") or e["n"]))] = [B.get((x, str(e.get("p") or e["n"])), [0])[0] + 1, e["n"], "foot"]
        else:
            h = _safe(H["hier"], s) or {}
            for g in h.get("games") or []:
                v = g.get("lv") or {}; A, D = cote_eq(s, s, g["ext"]), cote_eq(s, s, g["dom"]); E.append({"s": s, "m": "%s|%s@%s" % (g.get("night") or h.get("night"), g["ext"], g["dom"]), "lg": s, "q": maj(le_jour(h.get("night"))), "et": "fin", "A": {"n": A["n"], "lo": A["lo"], "b": int(v.get("se") or 0)}, "B": {"n": D["n"], "lo": D["lo"], "b": int(v.get("sd") or 0)}})
                for x in v.get("goals") or []:
                    if x.get("id") and not x.get("so"): B[(s, str(x["id"]))] = [B.get((s, str(x["id"])), [0])[0] + 1, x.get("j") or "?", s]
    if not E: return R("Je n'ai pas de résultat%s pour %s." % (_dans_sp(S), jour_txt(Q["j"]["a"]) if Q["j"]["t"] == "hier" else "hier"), s=["Les matchs du soir"])
    if k in ("b", "p", "d") or re.search(r" qui a ", Q["T"]):
        V = sorted(B.items(), key=lambda z: (-z[1][0], z[1][1]))
        if V: return R("%s : %s." % ("Les buteurs", liste("%s (%s)" % (v[1], plur(v[0], "but")) if v[0] > 1 else v[1] for _k, v in V[:8])), d=["Et %d autres." % (len(V) - 8)] if len(V) > 8 else [], E=E[:4], s=["Les pépites d'hier"])
    return R("%s." % (plur(len(E), "match") + " terminé" + ("s" if len(E) > 1 else "") + _dans_sp(S)), E=E[:12], s=["Qui a marqué hier ?", "Les pépites d'hier", "Les matchs du soir"])

# ---------------- les tickets ----------------
CIBLES = (2, 5, 25, 50, 100, 250, 500, 1000)
def _candidats(S, j, k=None):
    """Tous les paris des pronos encore possibles : [(pari brut, sport, pronos)]"""
    now = time.time(); V = []
    for s in S:
        for D in pronos(s):
            vu = set(); n = 0
            for x in [x for z in D.get("sec") or [] for x in z.get("p") or [] if isinstance(x, dict)] + [x for x in (D.get("tks") or {}).get("b") or [] if isinstance(x, dict)]:
                t = H["sec"](x.get("utc")); q = (str(x.get("mid")), str(x.get("pid")), str(x.get("k")))
                if q in vu or t < now + 60 or not (x.get("c") or 0) > 1.05 or not x.get("pe") or not str(x.get("mid") or "").isdigit() or (j["dit"] and not j["a"] <= jour._jour(t) <= j["b"]): continue
                if k and not (q[2] == k or (s == "nba" and q[2][:1] == k)): continue
                vu.add(q); V.append((x, s, D)); n += 1
            if n: break
    return V
def _tk(L, S_):
    """Un ticket pret a afficher (None si un de ses paris n'est plus connu)."""
    J = [_safe(jour._complet, s, D, x) for x, s, D in L]
    if not J or not all(J): return None
    now = time.time()
    for x in J: x["q"] = jour._quand(H["sec"](x["u"]), now)
    return {"L": sorted(J, key=lambda x: x["u"])}
def ticket(Q, lg):
    """« Fais-moi un ticket a cote 5 »"""
    S = _sports(Q, lg); F = Q["F"]; j = Q["j"]; T = None; n = 0; o = Q.get("o", 0); k = Q["k"] if Q["k"] in ("b", "a", "p", "d", "2", "v") else None
    e = [v for v, u in Q["N"] if u == "euros"]; c = [v for v, u in Q["N"] if u in ("cote", "") and v > 1.2]; m = [v for v, u in Q["N"] if u in ("n", "b", "p", "a") and 1 <= v <= 12]
    if m and len(m) == 1: n = int(m[0])
    if len(e) == 1 and e[0] >= 10 and not c and not n and re.search(r" (?:gagne\w*|touche\w*|recevoir|empocher|rapporte\w*|avoir|faire|obtenir) (?:\w+ ){0,2}%s euros " % ("%g" % e[0]).replace(".", "v"), Q["T"]) and not re.search(r" (?:avec|mise\w*|parie\w*|mets|mettre|joue\w*) ", Q["T"]): e = [10 if e[0] >= 100 else 5 if e[0] >= 20 else 2, e[0]]          # « fais-moi gagner 100 € » : 10 € a cote 10
    if len(e) >= 2 and min(e) > 0 and max(e) / min(e) > 1.2: T = max(e) / min(e)
    elif c: T = max(c)
    if "sur" in F and not e and not c and not n: T = max(2, (Q.get("cible") or 4) / 2.0)          # « un plus sur » : une cote plus petite que celle d'avant
    if T is None: T = 100 if re.search(r" (?:jackpot|enorme|fou|folle|delire) ", Q["T"]) else 25 if "fun" in F or "pepite" in F else 0 if n else 2
    T = min(T, 5000)
    if "pepite" in F: k = None
    for s_ in ([S] if len(S) == 1 else [S] + [[s] for s in S]):          # un ticket deja prepare par le site, s'il y en a un a cette cote
        if n or k or T not in CIBLES or len(S) > 1 or j["dit"] and j["a"] != jour._jour(time.time()): break
        for D in pronos(s_[0]):
            K = D.get("tks") or {}; b = K.get("b") or []; V = [t for g in (("f", "s") if "fun" in F or "pepite" in F else ("s", "f")) for t in K.get(g) or [] if t.get("T") == T]
            for t in V[o:] or V:
                L = [(b[i], s_[0], D) for i in t.get("l") or [] if 0 <= i < len(b)]
                if len(L) > 1 and all(H["sec"](x.get("utc")) > time.time() + 60 for x, _s, _d in L):
                    x = _tk(L, S)
                    if x: return _rep_ticket(x, T, s_[0], n, e)
    V = _candidats(S, j, {"d": "p" if S and S[0] in HOCKEY else "d"}.get(k, k))
    if not j["dit"] and V:          # sans jour dans la question : la soiree la plus proche, si elle suffit
        a = min(jour._jour(H["sec"](x.get("utc"))) for x, _s, _d in V); W = [z for z in V if jour._jour(H["sec"](z[0].get("utc"))) == a]
        if len({z[0].get("mid") for z in W}) >= max(2, min(n or 2, 4)) or len(W) == len(V): V = W
    if not V: return _rien(S, j) if not _soiree(S, j) else R("Je n'ai pas assez de paris pour faire ce ticket maintenant.", s=["Les matchs du soir", "Le pari le plus sûr"])
    if len(Q["S"]) > 1 and len({s for _x, s, _d in V}) > 1 and not n:
        L = []; v = max(T, 1.2 ** len(S)) ** (1.0 / len({s for _x, s, _d in V}))
        for s in S:
            W = sorted((z for z in V if z[1] == s), key=lambda z: (abs(math.log(z[0]["c"] / v)) > .2, -z[0]["pe"] if abs(math.log(z[0]["c"] / v)) <= .2 else abs(math.log(z[0]["c"] / v))))
            if W: L.append(W[min(o, len(W) - 1)])
        x = _tk(L, S)
        if x: return _rep_ticket(x, T, "", 0, e)
    pid = lambda x: str(x.get("mid")) + "|" + str(x.get("pid")) + "|" + str(x.get("k")); I = {id(x): (x, s, D) for x, s, D in V}; X = [x for x, _s, _d in V]; pris = set()
    maxj = n or (3 if T <= 4 else 4 if T <= 8 else 6 if T <= 60 else 8 if T <= 300 else 10); minj = n or 2; L = None
    if n == 1: L = [max(X, key=lambda x: x["pe"])]
    elif not T:          # « un combine de 3 matchs » : les plus surs, un par match
        L = []; vus = set()
        for x in sorted(X, key=lambda x: -x["pe"]):
            if x.get("mid") in vus: continue
            if len(L) < n: L.append(x); vus.add(x.get("mid"))
        for x in sorted(X, key=lambda x: -x["pe"]):          # pas assez de matchs : un 2e joueur du meme match
            if len(L) < n and all(pid(x) != pid(y) and x.get("pid") != y.get("pid") for y in L) and sum(1 for y in L if y.get("mid") == x.get("mid")) < 2: L.append(x)
        if len(L) < 2: L = None
    else:
        for tour in range(o + 1):
            W = [x for x in X if pid(x) not in pris]; L = None
            for lo, hi in ((.88, 1.15), (.75, 1.35), (.5, 2.0)):
                L = tickets.combine(W, T, lo, hi, minj, maxj)
                if L: break
            if not L: break
            pris |= {pid(x) for x in L}
        if not L and pris and o: return R("Je n'ai pas d'autre ticket à cette cote pour le moment.", s=["Un ticket à cote %d" % (5 if T != 5 else 10), "Les pépites"])
    if not L: return R("Avec les matchs %s, je n'arrive pas à faire %s." % (periode(j), "un ticket à cette cote" if c or e else "ce ticket"), s=["Un ticket à cote 5", "Le pari le plus sûr"])
    x = _tk([I[id(y)] for y in L], S)
    return _rep_ticket(x, T, S[0] if len(S) == 1 else "", n, e) if x else R("Je n'arrive pas à préparer ce ticket pour le moment.", s=["Le pari le plus sûr"])
def _manque_sport(Q, r):
    """« Un ticket avec du foot et du hockey », mais pas de foot ce soir : le dire."""
    L = (r.get("tk") or {}).get("L") or []; f = lambda s: "hockey" if s in HOCKEY else s
    if L and len({f(s) for s in Q["S"]}) > 1:
        m = [s for s in dict.fromkeys(f(s) for s in Q["S"]) if s not in {f(x["s"]) for x in L}]
        if m: r["d"] = ["Il n'y a pas de %s dans ce ticket : pas de pari prêt pour ce soir." % liste({"foot": "foot", "nba": "NBA", "hockey": "hockey"}[s] for s in m)] + (r.get("d") or [])[-1:]
    return r
def _rep_ticket(x, T, s, n, e=()):
    m = min(e) if e else 0
    return R("Voici un ticket de %d paris : cote {C}, {P} de chances." % len(x["L"]) if len(x["L"]) >= max(2, n) else "Je n'en trouve que %d : cote {C}, {P} de chances." % len(x["L"]) if len(x["L"]) > 1 else "%s : %s de chances de %s." % (_nomx(x["L"][0]), pc(x["L"][0]["pe"]), verbe(x["L"][0]["s"], x["L"][0]["k"])), d=(["Avec %s, tu recevrais {%s} si tout passe." % (eur(m), "G%g" % m)] if m else []) + ["Un seul raté et le ticket est perdu. Joue seulement ce que tu peux perdre." if T and T >= 20 else "Un seul raté et le ticket est perdu."], tk=x if len(x["L"]) > 1 else None, L=x["L"] if len(x["L"]) == 1 else [], c={"T": T}, s=["Un autre", "Un ticket plus sûr" if T and T > 3 else "Un ticket à cote 5", "Un ticket à cote %s" % ("25" if not T or T < 20 else "100")])

# ---------------- classements, bilan ----------------
def meilleurs(Q, lg):
    """« Le meilleur buteur de NHL »"""
    S = ["nba"] if Q["k"] in ("r", "3") else _sports(Q, lg); s = S[0] if len(S) == 1 else ("foot" if Q["lg"] else "nhl"); k = Q["k"] or ("b" if s == "foot" else "p"); L = []
    if s == "foot":
        F = _foot(); C = [Q["lg"]] if Q["lg"] else ([lg] if lg in F.E else list(F.LG_DOM)); i = 7 if k == "a" else 6; J = [r for r in F.joueurs_index() if r[2] in C]; J.sort(key=lambda r: (-(r[i] if k != "d" else r[6] + r[7]), r[8])); V = J[:5]; P = _safe(F.photos_pour, [str(r[0]) for r in V]) or {}
        for r in V: h = P.get(str(r[0])) or ""; e = F.E[r[2]].eq.get(r[3]) or {}; L.append({"n": r[1], "t": e.get("court") or e.get("nom") or r[4], "v": plur(r[i] if k != "d" else r[6] + r[7], "passe" if k == "a" else "but" if k != "d" else "action décisive", "passes" if k == "a" else "buts" if k != "d" else "actions décisives"), "ph": "/foot/" + h if h.startswith("ph/") else h, "lo": e.get("logo") or "", "o": ["p", r[2], str(r[0])]})
        ou = " de " + F.LIGUES[C[0]]["nom"] if len(C) == 1 else " des 5 grands championnats"
    else:
        D = _don(s); c = {"b": "poi" if s == "nba" else "but", "a": "pas", "r": "but", "3": "tro"}.get(k, "poi"); u = {"poi": ("point", "points"), "but": ("rebond", "rebonds") if s == "nba" else ("but", "buts"), "pas": ("passe", "passes"), "tro": ("panier à 3 points", "paniers à 3 points")}[c]
        for p in (D.get(c) or [])[:5]: v = p.get("val"); T = cote_eq(s, s, p.get("eq")); L.append({"n": " ".join(str(p.get(q) or "") for q in (("nom", "prenom") if s == "khl" else ("prenom", "nom"))).strip(), "t": T["n"], "v": "%s %s" % (v, u[1] if s == "nba" or (v or 0) > 1 else u[0]), "ph": p.get("photo") or "", "lo": T["lo"], "o": ["p", s, str(p.get("id"))]})
        ou = " de " + NOM[s]
    if not L: return R("Je n'ai pas encore ce classement.", s=["Les matchs du soir"])
    q = {"b": "Le meilleur buteur" if s != "nba" else "Le meilleur marqueur", "a": "Le meilleur passeur", "r": "Le meilleur rebondeur", "3": "Le plus adroit à 3 points"}.get(k, "Le meilleur pointeur" if s in HOCKEY else "Le meilleur marqueur" if s == "nba" else "Le joueur le plus décisif")
    return R("%s%s : %s, avec %s%s." % (q, ou, L[0]["n"], L[0]["v"], " par match" if s == "nba" else ""), d=["C'est sur toute la saison : le site ne compte pas par mois ni par semaine."] if re.search(r" (?:mois|semaine|janvier|fevrier|mars|avril|octobre|novembre|decembre) ", Q["T"]) else [], R=L, a=[_va("Voir le classement", s if s != "foot" else (Q["lg"] or (lg if lg in _foot().E else "l1")), "joueurs")], c={"k": k}, s=["Le meilleur passeur" if k != "a" else "Le meilleur buteur", "Le classement des équipes"])
def classement(Q, lg):
    S = _sports(Q, lg); F = _foot(); s = S[0] if len(S) == 1 else ("foot" if Q["lg"] else "nhl"); x = Q["lg"] or (lg if F is not None and lg in F.E else "l1") if s == "foot" else s; L = _rangs(s, x)
    if not L: return R("Je n'ai pas encore le classement%s." % _dans_sp(S))
    der = re.search(r" dernier| relega| descend", Q["T"]); V = L[-5:] if der else L[:5]; T = cote_eq(s, x, (V[-1] if der else V[0])[0]); n = F.LIGUES[x]["nom"] if s == "foot" else NOM[s]
    return R("%s : %s %s %s." % (maj(n), le(T), acc(T, "sont", "est"), "en dernière place" if der else "en tête"), R=[_ligne_eq(s, x, q) for q in V], a=[_va("Voir le classement", x, "class")], s=["Le meilleur buteur", "Les matchs du soir"])
def bilan(Q, lg, hier=False):
    """Les pronos du site passent-ils ?"""
    S = _sports(Q, lg)
    if hier:
        I = (jour._J["d"] or {}).get("hi"); L = [z for z in (I or {}).get("L") or [] if z[0] in S]
        if L: g, n = sum(z[1] for z in L), sum(z[2] for z in L); return R("%s : %d paris du site passés sur %d." % ("Hier" if I.get("h") else maj(le_jour(I["d"])), g, n), d=[", ".join("%s : %d sur %d" % (maj(NOM[z[0]]), z[1], z[2]) for z in L) + "." if len(L) > 1 else "", "Tous les paris proposés comptent, même les plus risqués."], a=[_va("Voir le bilan", L[0][0], "bilan")] if len(L) == 1 else [], s=["Les pépites d'hier", "Le pari le plus sûr"])
    n = g = at = 0; D = []
    for s in S:
        b = (_safe(H["bilan"], s) or {}).get("s") or {}
        if b.get("n"): n += b["n"]; g += b["g"]; at += b["n"] * float(b.get("att") or 0) / 100; D.append("%s : %d sur %d" % (maj(NOM[s]), b["g"], b["n"]))
    if not n: return R("Le bilan n'est pas encore prêt. Il arrive avec les premiers matchs terminés.", a=[_va("Voir le bilan", S[0], "bilan")])
    return R("Depuis le début, %d paris du site sont passés sur %d : %s." % (g, n, pc(100.0 * g / n)), d=["On en attendait %d : %s." % (round(at), "les % annoncés sont donc à peu près justes" if abs(at - g) <= max(4, .05 * n) else "un peu moins que prévu" if g < at else "un peu plus que prévu") if at else "", ", ".join(D) + "." if len(D) > 1 else "", "Personne ne peut garantir un gain : un % reste un %."], a=[_va("Voir le bilan", S[0], "bilan"), _va("Les % sont-ils justes ?", S[0], "fiab")] if len(S) == 1 else [], s=["Le pari le plus sûr", "Les pépites d'hier"])

# ---------------- calculer ----------------
def calcul(Q):
    """« 10 € a 2,50 », « cote 3 ca fait combien de chances », « 60 % ca fait quelle cote »"""
    N = Q["N"]; F = Q["F"]; W = Q["W"]; e = [v for v, u in N if u == "euros"]; p = [v for v, u in N if u == "pourcent"]; dec = [questions.nombre(w) for w in W if re.match(r"^\d{1,4}v\d{1,3}$", w)]; c = [v for v, u in N if u in ("cote", "", "plus") and 1.01 <= v <= 5000]
    if len(e) == 1 and c and not p and not Q["J"] and not Q["E"]:
        if "ticket" in F and not dec and not ("cote" in F and re.search(r" (?:gagne|gagner|rapporte|ca fait|combien|donne)", Q["T"])): return None
        x = c[0] if len(c) == 1 else math.prod(dec) if len(dec) > 1 else c[0]; g = e[0] * x
        return R("%s à %s : tu reçois %s si ça passe, donc %s de gagnés." % (eur(e[0]), co(x), eur(g), eur(g - e[0])), d=["Si ça rate, tu perds tes %s." % eur(e[0]), "Une cote de %s laisse penser à environ %s de chances." % (co(x), pc(min(99, 100 / x)))], s=["C'est quoi une cote ?", "Un ticket à cote %d" % max(2, min(100, round(x)))])
    if Q["J"] or Q["E"]: return None
    if len(dec) > 1 and not e and (F & {"ticket"} or " x " in " " + " ".join(W) + " " or " fois " in Q["T"] or " et " in Q["T"] or len(W) <= len(dec) + 3):
        x = math.prod(dec); return R("Les cotes se multiplient : %s = %s." % (" × ".join(co(v) for v in dec), co(x)), d=["Avec 5\u00a0€, tu recevrais %s si tout passe." % eur(5 * x), "Pour plusieurs joueurs d'un même match, le site de paris donne souvent un peu moins."], s=["C'est quoi un combiné ?"])
    if len(p) == 1 and 0 < p[0] < 100 and re.search(r" (?:rate\w*|passe\w*|echou\w*|perd\w*|gagn\w*|fois|risques?|sur|fiable) ", Q["T"]) and "cote" not in F and "ticket" not in F and not c and not e:
        v = p[0]; n = int(round(v / 10)); return R("À %s, un pari passe environ %d fois sur 10%s." % (pc(v), n, " et rate %d fois sur 10" % (10 - n) if n < 10 else "") if 1 <= n <= 9 else "À %s, un pari passe environ %d fois sur 100." % (pc(v), round(v)), d=["C'est une moyenne : ça peut rater plusieurs fois de suite."], s=["Le pari le plus sûr", "C'est quoi un combiné ?"])
    if p and "cote" in F and len(p) == 1 and 0 < p[0] < 100: return R("Avec %s de chances, le juste prix est une cote de %s." % (pc(p[0]), co(100 / p[0])), d=["Au-dessus, c'est bien payé. En dessous, le site de paris garde la différence."], s=["C'est quoi le juste prix ?"])
    if c and "cote" in F and (F & {"chances", "def"} or re.search(r" (?:combien|probable|ca fait|equivaut|correspond|veut dire)", Q["T"])) and not e and "ticket" not in F:
        v = 100 / c[0]; return R("Une cote de %s laisse penser à environ %s de chances." % (co(c[0]), pc(v)), d=["En vrai un peu moins, car le site de paris garde sa part.", "5\u00a0€ joués donneraient %s." % eur(5 * c[0])], s=["C'est quoi le juste prix ?", "Un ticket à cote %d" % max(2, min(100, round(c[0])))])
    if len(p) > 1 and all(0 < v < 100 for v in p): return R("Ensemble : %s de chances." % pc(100 * math.prod(v / 100 for v in p)), d=["On multiplie les chances entre elles : plus il y a de paris, plus c'est dur."], s=["C'est quoi un combiné ?"])
    return None

# ---------------- choisir la reponse ----------------
def _pas_compris(Q, lg):
    P = []
    for m, L in Q["flou"]: P += L
    if P: return R("Je ne trouve personne à ce nom. Tu parlais peut-être de :", qui=_choix(P[:4]), s=exemples(lg)[:2])
    if Q["reste"]: return R("Je ne connais pas « %s »." % " ".join(Q["reste"][:3]), d=["Vérifie l'orthographe, ou essaie seulement le nom de famille."], s=exemples(lg)[:3], a=[["Demander à l'admin", "url", "/demande"]], k="inconnu")
    return R("Je n'ai pas compris cette question.", d=["Je réponds sur le hockey, la NBA, le tennis et le foot.", "Essaie avec un nom de joueur, une équipe, ou un mot comme « ticket » ou « pépite »."], s=exemples(lg)[:3], a=[["Demander à l'admin", "url", "/demande"]], k="inconnu")
def _attend(Q, lg):
    """Le site vient de demarrer : le sport demande est-il deja lu ? Sinon son nom (la page redemandera)."""
    if jour._I["n"] >= len(jour.SPORTS): return ""
    S = list(Q["S"]) or ([] if Q["J"] or Q["E"] else [lg if lg in SPORTS else "foot"] if lg and lg not in ("tous", "tennis") else []); X = questions._X["a"]
    lus = None
    for w in Q["W"]:          # « lakers », « wemby » : un surnom connu, mais pas encore de NBA
        v = questions.ALIAS.get(w)
        if v and w not in X:          # ce sport n'a pas encore ses joueurs dans la liste : ne pas repondre avec quelqu'un qui a presque ce nom
            lus = {z[1] for z in jour._I["L"] if z[3] == "p"} if lus is None else lus; s = re.split("[:>]", v)[0]
            if s in SPORTS and s not in lus: return s
        if v and w not in X and not (Q["J"] or Q["E"]): S.append(re.split("[:>]", v)[0])
    return next((s for s in S if s in SPORTS and not _pret(s)), "")
def _choix(L):
    P = _photo(L); return [{"e": cle(z), "s": z[1], "n": _nomj(z) if z[3] == "p" else z[5], "m": z[6], "ph": P.get(cle(z)) or "", "lo": z[8], "co": z[9]} for z in L]
def _soi(Q):
    """Les reponses calculees sur le telephone : rien de personnel n'est envoye au site."""
    F = Q["F"]; T = Q["T"]
    if lexique.CASH.search(T) and not (F & {"comment", "def"} or lexique._DEF.search(T)):          # « j'arrete ou pas ? », « on me propose 12 euros »
        m = re.search(r" (?:propose|offre|donne)\w*(?: [a-z]+){0,3} (\d+(?:v\d+)?) euros? ", T); n = [v for v, u in Q["N"] if u == "euros"]
        return dict(lexique.ARRET, ok=True, k="aide", loc="arret", **({"px": round(float(m.group(1).replace("v", ".")) if m else n[0], 2)} if m or len(n) == 1 else {}))
    if "moi_ticket" in F and not (F & {"comment"}): return R("Ton ticket est vide pour le moment.", loc="ticket", ou="mieux" if lexique.MIEUX.search(T) else None, d=["Touche un % dans un match, puis « Ajouter à mon ticket ».", "Ensuite, le site te donne 3 noms à mettre à la place du plus risqué." if lexique.MIEUX.search(T) else ""], a=[["Ouvrir mon ticket", "nav", "ticket"]], s=["Un ticket pour ce soir", "Le pari le plus sûr"])
    if "moi_budget" in F and not ("comment" in F and "mise" in F): return R("Tu n'as pas encore choisi de budget pour le mois.", loc="budget", ou=1 if re.search(r" (?:ou (?:part|passe|va|vont|partent)|mes depenses|point faible) ", Q["T"]) else None, d=["Dans « Bilan », dis combien tu peux perdre : le site compte ce qu'il te reste."], a=[["Choisir mon budget", "nav", "bilan"]])
    if "moi_gains" in F: return R("Tu n'as pas encore noté de vrai pari.", loc="gains", d=["Dans « Mon ticket », touche « Je l'ai joué » : le site suit tes gains et tes pertes."], a=[["Mes vrais paris", "nav", "bilan"]])
    if "moi_fav" in F: return R("Tu ne suis encore personne.", loc="favoris", d=["Ouvre la fiche d'un joueur et touche l'étoile."], a=[["Mes joueurs et alertes", "nav", "mes"]])
    return None
def suivis(f, Q):
    """« Mes joueurs jouent ce soir ? » : la liste est gardee sur le telephone, elle ne sert qu'a cette reponse."""
    Z = [z for z in (trouve(x) or (next((z for z in jour._I["L"] if z[3] == "p" and z[1] == "foot" and z[4] == str(x).split("|")[-1]), None) if str(x).count("|") == 2 and str(x).split("|")[1] not in HOCKEY + ("nba",) else None) for x in f[:30]) if z]
    if not Z: return None
    k0 = Q["k"] if Q["k"] not in (None, "v", "n") else None; J = Q["j"]; a = jour._jour(time.time()); A, B = (J["a"], J["b"]) if J["dit"] else (a, a); V = []; R_ = []; P = _photo(Z)
    for z in Z:
        if z[1] == "tennis":          # il est son equipe
            m = _ten_match(z[4]) if H.get("ten") else None; R_.append({"n": z[5], "v": pc(m[1]) if m and m[1] is not None else "", "t": maj(quand(m[3])) + " contre " + m[2] if m else "Pas de match prévu", "ph": P.get(cle(z)) or "", "lo": z[8], "co": z[9], "o": lien(z)}); continue
        M = prochain(z[1], equipe_de(z), z[2]); p = dans(M, z[4])[0] if M else None; O = None if not M else M["B"] if M["A"]["c"] == equipe_de(z) else M["A"]; ab = M and p is not None and etat(M, p)[0] == "abs"
        k = genre(z[1], k0 or {"nba": "p", "foot": "b"}.get(z[1], "p"), Q, p) if p and not ab else None; v = chance(M, p, k) if k else None; x = pari(M, z[4], k, v) if v and M["et"] == "pre" else None
        y = en_jeu(M, z[4], k, v) if v else None
        if x: V.append((jour._jour(M["t"]), v, x))
        else: R_.append({"n": _nomj(z), "v": "" if not y else "fait" if y.get("r") == "g" else pc(y["p"]), "t": "Pas de match prévu" if not M else "Absence, %s" % quand(M["t"], True) if ab else "Joue en ce moment contre %s" % le(O) if M["et"] == "live" else maj(quand(M["t"])) + " contre " + le(O), "ph": P.get(cle(z)) or "", "lo": z[8], "co": z[9], "o": lien(z)})
    S_ = [x for x in V if A <= x[0] <= B]; T = sorted(S_ or V, key=lambda x: (x[0], -x[1])); L = [x for _j, _v, x in T[:8]]; m = max(T, key=lambda x: x[1]) if T else None; q = periode({"a": A, "b": B}) if J["dit"] else "ce soir"; n = len(S_)
    if S_: t = "%s %s. " % ("Un de tes joueurs joue" if n == 1 else "%d de tes joueurs jouent" % n, q) + "%s : %s de chances de %s." % (_nomx(m[2]) if n == 1 else "Le mieux placé, " + _nomx(m[2]), pc(m[1]), verbe(m[2]["s"], m[2]["k"]))
    elif T: t = "Aucun de tes joueurs ne joue %s. Voici %s." % (q, "leur prochain match" if len(T) > 1 else "le prochain match")
    else: t = "Pas de % pour tes joueurs en ce moment."
    if S_: R_ += [{"n": _nomx(x), "t": maj(quand(H["sec"](x["u"]))), "ph": x["ph"], "lo": x["lo"], "co": x["co"], "o": ["p", x["lg"], x["pid"]]} for _j, _v, x in sorted((y for y in V if y not in S_), key=lambda y: y[2]["u"])]
    return R(t, L=L, R=R_[:12], a=[["Mes joueurs et alertes", "nav", "mes"]], s=["Tous ensemble ?"] if 1 < len(L) < 7 else [], c={"k": k0})
def _ten_match(i):
    """Le prochain match d'un joueur de tennis : (match, sa chance, son adversaire, l'heure). None s'il n'en a pas."""
    t = H["ten"].tennis; E = (t._lc["d"] or {}).get("eq") or {}
    for a in t._tous():
        if i in (a["ext"], a["dom"]) and a.get("et") != "FINAL": q = 0 if i == a["ext"] else 1; o = a["dom"] if q == 0 else a["ext"]; return a, (a.get("P") or {}).get("v", [None, None])[q], (E.get(o) or {}).get("nom") or "?", H["sec"](a["utc"]) or 0
    return None
def _ten_joueur(z):
    n = z[5]; M = _ten_match(z[4]); voir = [["Voir sa fiche", "ouvre"] + lien(z)]
    if not M: return R("Pas de match prévu pour %s dans les prochains jours." % n, d=["%s." % maj(z[6])], a=voir)
    a, p, o, t = M; live = a["id"] in {g["id"] for g in H["live"]("tennis") if g.get("etat") == "LIVE"}; x = None; m = a["night"] + "|" + a["ext"] + "@" + a["dom"]
    if p is not None and not live and t > time.time():
        c = ((H["uo"]("tennis") or {}).get(a["id"]) or {}).get("eq:" + z[4], {}).get("v"); x = H["pari"](["tennis", a["night"], a["id"], "eq:" + z[4], "v", max(1, min(99, tickets.ent(p))), c or H["ten"].H["cote"](p / 100), 1 if c else 0])
        if x: x.update(s="tennis", pe=round(p, 1), r="", q="")
    q = "en ce moment" if live else "aujourd'hui, l'heure n'est pas encore connue," if a.get("tb") else quand(t)
    return R("%s joue %s contre %s%s." % (n, q, o, " : %s de chances de gagner" % pc(p) if p is not None and not live else ""), d=["%s." % maj(z[6])], L=[x] if x else [], a=[["Voir le match", "match", "tennis", m]] + voir)
def _tennis(Q, lg):
    """Le tennis : un joueur, ou les pronos du jour. None : la question parle d'autre chose."""
    if not H.get("ten"): return None
    V = [z for z in Q["J"] if z[1] == "tennis"]; T = Q["T"]; dit = " tennis " in T
    if V and len(V) == len(Q["J"] + Q["E"]) and not (Q["F"] & {"detresse", "accro", "mineur"}):
        x = _ten_joueur(V[0]); return x
    if Q["J"] or Q["E"] or not (dit or (lg == "tennis" and re.search(r" (?:matchs?|joue|jouent|surs?|paris?|pronos?|pepites?|gagne\w*|programme|aujourd|demain|soir) ", T) and not Q["S"] and not (Q["F"] & {"def", "comment", "moi_ticket", "moi_budget", "moi_gains", "moi_fav", "detresse", "accro", "mineur"}))): return None
    voir = [["Les matchs de tennis", "va", "tennis", "matchs"], ["Tous les pronos tennis", "va", "tennis", "tips"]]
    if not _pret("tennis"): return R("Je lis encore les matchs de tennis. Réessaie dans une minute.", a=voir[:1])
    now = time.time(); L = []; vu = set()
    for D in _safe(jour.H["pronos"], "tennis") or []:
        for y in jour._paris(D, "tennis"):
            if y["mid"] in vu or (H["sec"](y.get("utc")) or 0) < now + 60 or ("pepite" in Q["F"] and not y.get("pep")): continue
            f = jour._complet("tennis", D, y)
            if f: vu.add(y["mid"]); f["q"] = jour._quand(H["sec"](f["u"]) or now, now); L.append(f)
            if len(L) > 2: break
        if L: break
    if L: return R("%s : %s, %s." % ("La pépite du tennis" if "pepite" in Q["F"] else "Le plus sûr au tennis", _nomx(L[0]) + " " + L[0]["w"], pc(L[0]["pe"])), L=L, a=voir)
    t = [d for d in (H["donnees"]("tennis").get("av") or []) if d.get("games")]
    return R("Pas de pépite au tennis pour le moment." if "pepite" in Q["F"] else "Pas de pari de tennis à proposer pour le moment.", d=["Prochains matchs %s." % jour_txt(date.fromisoformat(t[0]["date"]))] if t and "pepite" not in Q["F"] else [], a=voir[:1])
def choisit(Q, lg):
    """La bonne reponse pour cette question."""
    x = _tennis(Q, lg)
    if x: return x
    F = Q["F"]; T = Q["T"]; J, E = Q["J"], Q["E"]; k = Q["k"]; W = Q["W"]; court = len(W) <= 3; nom = bool(J or E); j = Q["j"]
    if "detresse" in F: return lexique.DETRESSE
    if "accro" in F and (not nom or re.search(r" (?:j ai (?:tout )?perdu|me refaire|mes pertes|endett\w*|dettes?|accros?|addict\w*|arreter) ", " " + " ".join(W) + " ")): return lexique.ACCRO
    if "mineur" in F: return lexique.MINEUR
    if "insulte" in F and not nom and len(W) < 7: return R("Dommage que ça ne te plaise pas. Dis-moi ce que tu cherches et je réessaie.", s=exemples(lg)[:3])
    x = _soi(Q)
    if x and not nom: return x
    if not nom:
        x = calcul(Q)
        if x: return x
        x = lexique.definition(Q, lg)
        if x: return x
        x = lexique.aide(Q, lg)
        if x: return x
    x = _safe(sujets.avant, Q, lg, sys.modules[__name__])          # l'age, le salaire, la meilleure defense... : la reponse au sujet demande
    if x: return x
    if not nom:
        if "garanti" in F: x = surs(Q, lg); return dict(x, t="Non : aucun pari n'est sûr à 100\u00a0%, et aucune méthode ne gagne à tous les coups.", d=["Le plus probable en ce moment : %s." % (_nomx(x["L"][0]) + ", " + pc(x["L"][0]["pe"]))] if x.get("L") else [])
        if "ailleurs" in F: return R("Je connais le hockey (NHL, Ligue Magnus, KHL, Liiga), la NBA, le tennis et le foot. Pas ce sport-là.", s=exemples(lg)[:3], k="hors")
        if "heure_" in F: n = datetime.now(H["fuseau"]); return R("Il est %s à Paris." % n.strftime("%H:%M"), d=["On est %s %d %s %d." % (JOURS[n.weekday()], n.day, MOIS[n.month - 1], n.year)], s=["Les matchs du soir"])
        if "hors" in F: return R("Je connais seulement le hockey, la NBA, le tennis et le foot.", d=["Pour le reste, je préfère ne rien inventer."], s=exemples(lg)[:3], k="hors")
        if "mise" in F and "ticket" not in F and len([1 for v, u in Q["N"] if u == "euros"]) < 2 and not re.search(r" (?:sur )?(?:qui|quoi) ", T): return lexique.MISE
    if "chaine" in F and re.search(r" (?:chaine|canal|dazn|bein|tele|television|streaming|stream|diffus)", T): return R("Je ne connais pas les chaînes de télé, seulement l'heure des matchs.", E=[_match(M) for M in [prochain(z[1], equipe_de(z), z[2]) for z in (J + E)[:1]] if M], s=["Les matchs du soir"])
    if "champion" in F and not J and not (F & {"matchs"}) and re.search(r" (?:champion|titre|stanley|remporter|gagner la|trophee|ballon|mvp)", T): x = classement(Q, lg) if not E else _rang(cote_eq(E[0][1], Q["lg"] if Q["lg"] and any(r[0] == E[0][4] for r in _rangs("foot", Q["lg"])) else E[0][2], E[0][4]), []); return dict(x, t="Je ne sais pas qui sera champion : le site calcule les matchs un par un.", d=["Pour le moment : " + bas(x["t"])])
    if nom:
        V = J + E
        if lexique._PAS.search(T): x = dict(lexique.PAS_LA); M = prochain(V[0][1], equipe_de(V[0]), V[0][2]); return dict(x, E=[_match(M)] if M else [], s=["Qui va gagner ?", "Qui va marquer ?"])
        if len(J) >= 2 or (len(J) == 1 and len(E) >= 1 and "ticket" in F):
            if F & {"ensemble", "ticket"} or (len(J) > 2 and " ou " not in T) or (" et " in T and not (F & {"ouou"}) and len(J) >= 2 and k and re.search(r" (?:marque(?:nt|r)?|tous|combien|chances)", T)): return ensemble(Q, J if len(J) > 1 else V)
            return comparer(Q, J)
        x = _safe(remplacants, Q, J[0]) if len(J) == 1 and re.search(r" (?:a la place|remplac\w*) ", T) else None
        if not x and len(J) == 1 and " a la place " in T:
            M = prochain(J[0][1], equipe_de(J[0]), J[0][2]); x = joueur(Q, J[0]) if M and M["et"] == "live" else None
            if x: x = dict(x, t="Trop tard pour changer : le match de %s a déjà commencé." % _nomj(J[0]), d=[x["t"]], s=["Le pari le plus sûr", "Améliore mon ticket"])
        if x: return x
        if J: return sujets.doute(Q, joueur(Q, J[0]))
        if len(E) >= 2:
            A, B = E[0], E[1]
            if A[1] == B[1] and len(E) == 2 and "ticket" not in F and (j["t"] == "hier" or F & {"passe_", "hier"} and not re.search(r" (?:va|vont|peut|chances|ce soir|demain|prochain\w*) ", T)): return sujets.entre(sys.modules[__name__], Q, A, B)
            M = prochain(A[1], A[4], A[2]) if A[1] == B[1] else None
            if M and B[4] not in (M["A"]["c"], M["B"]["c"]): M = next((X for X in (matchs(A[1]) if A[1] != "foot" else matchs("foot", (jour._jour(time.time()), jour._jour(time.time()) + timedelta(days=40)), None, 0)) if {A[4], B[4]} == {X["A"]["c"], X["B"]["c"]} and X["et"] != "fin"), None); M = _norm_foot(M["lg"], M["f"]) if M and M["s"] == "foot" else M
            if M and len(E) == 2 and "ticket" not in F: Q["deux"] = 1; return match(Q, M) or _pas_compris(Q, lg)
            if "gardien" in F and A[1] == B[1] and A[1] in ("nhl", "khl", "magnus", "foot"):          # « les gardiens de Montréal et Boston » : le premier de chaque equipe, cote a cote
                G = [y for z in (A, B) for y in _gardiens(z[1], z[2], z[4])[:1]]
                if len(G) == 2: return R("Voici le gardien numéro un des deux équipes.", G={"lg": A[2], "s": A[1], "L": G}, s=["Le prochain match %s" % de(cote_eq(z[1], z[2], z[4])) for z in (A, B)])
            if "ticket" in F or len(E) > 2 and " ou " not in T: return ensemble(Q, E)
            if " ou " in T or A[1] != B[1]: return comparer(Q, E)
            P = [(cote_eq(z[1], z[2], z[4]), prochain(z[1], z[4], z[2])) for z in (A, B)]
            return R("%s et %s ne jouent pas l'un contre l'autre prochainement." % (Le(P[0][0]), le(P[1][0])), d=["Voici le prochain match de chacun."] if P[0][1] and P[1][1] else [], E=[_match(M) for _x, M in P if M], s=["%s %s gagner ?" % (Le(P[0][0]), acc(P[0][0], "vont", "va")), "Qui va marquer pour %s ?" % le(P[1][0])])
        if "ticket" in F and k != "v" and not (F & {"stats"}): M = prochain(E[0][1], E[0][4], E[0][2]); return _joueurs_de(M, k or ("b" if E[0][1] == "foot" else "p"), ("A",) if M["A"]["c"] == E[0][4] else ("B",)) if M and M["et"] == "pre" else equipe(Q, E[0])
        return sujets.doute(Q, equipe(Q, E[0]))
    if Q["reste"] and (len(W) <= 5 or re.search(r" tou(?:s|tes) les combien ", Q["T"])) and not (F & {"salut", "merci", "cava", "bye", "quies", "aide", "blague"}): return _pas_compris(Q, lg)
    # ---- plus de nom : la soiree
    if "fiable" in F and "pepite" not in F: return bilan(Q, lg, j["t"] == "hier")
    m = re.search(r" (?:(triples?|hat ?tricks?|coup du chapeau)|doubles?) ", T)
    if m and "ticket" not in F and j["t"] != "hier" and not re.search(r" (?:double double|triple double|double chance) ", T) and k in (None, "b", "2"):
        x = sujets.triple(sys.modules[__name__], Q, lg, 3 if m.group(1) else 2)
        if x: return x
    if "pepite" in F and "ticket" not in F and k in ("b", "a", "p", "d", "2") and re.search(r" cotes? ", T) and j["t"] != "hier":
        x = sujets.grosse(sys.modules[__name__], Q, lg, k)
        if x: return x
    if "pepite" in F and "ticket" not in F: return pepites(Q, lg)
    if j["t"] == "hier" or ("passe_" in F and not (F & {"ticket", "top", "sur"}) and not re.search(r" (?:va|vont|ce soir|demain) ", T)): return hier(Q, lg)
    if "ticket" in F or ([1 for v, u in Q["N"] if u == "euros"] and re.search(r" (?:gagner|faire|transformer|avoir) ", T)): return _manque_sport(Q, ticket(Q, lg))
    if "live" in F and not k and "exact" not in F and ("live" in F and re.search(r" (?:direct|live|en cours|en ce moment|maintenant|scores?|mene)", T)): return en_direct(Q, lg)
    if "gardien" in F: return R("Les gardiens de quel match ? Donne-moi une équipe.", s=["Le gardien %s ce soir" % de(M["B"]) for M in [M for M in _soiree([s for s in _sports(Q, lg) if s != "nba"] or ["nhl"], j) if ouverts(M)][:3]])
    if "blesse" in F and re.search(r" (?:blesse\w*|blessures?|absents?|absences?|forfaits?|infirmerie|indispo\w*|suspendu\w*) ", T):
        x = sujets.absents(sys.modules[__name__], Q, lg)
        if x: return x
    if "blesse" in F: return R("Les blessés de quelle équipe ? Donne-moi son nom.", s=["Les blessés %s" % de(M["B"]) for M in [M for M in _soiree(_sports(Q, lg), j) if ouverts(M)][:3]])
    if "top" in F and k in ("b", "a", "p", "d", "r", "3") and not j["dit"] and "sur" not in F: return meilleurs(Q, lg)
    if "classement" in F: return meilleurs(Q, lg) if k in ("b", "a", "r", "3") or (k == "p" and "pointeurs" in T) else classement(Q, lg)
    if "ouvert" in F: return plus_ouvert(Q, lg)
    if "exact" in F: return R("Le score de quel match ? Donne-moi une équipe.", s=["Quel score pour %s ?" % le(M["B"]) for M in [M for M in _soiree(_sports(Q, lg), j) if ouverts(M)][:3]])
    if k == "n": L = [M for M in _soiree(["foot"], j, Q["lg"]) if ouverts(M)]; V = sorted((x for x in (pari_eq(M, M["A"]["c"], "n") for M in L if M["N"]) if x), key=lambda x: -x["pe"]); return R("Le match nul le plus probable %s : %s - %s, %s de chances." % (periode(j), V[0]["A"], V[0]["B"], pc(V[0]["pe"])), d=["Seulement au foot : au hockey et au basket, il y a toujours un vainqueur."] if not Q["S"] and lg in ("", "tous") + HOCKEY + ("nba",) else [], L=V[:4]) if V else R("Les % des matchs de foot ne sont pas encore prêts.", d=[PLUS_TARD], E=[_match(M) for M in L[:5]]) if L else _rien(["foot"], j, Q["lg"])
    if "sur" in F and k in ("b", "a", "d", "2", "r", "3"): return qui(Q, lg, k)
    if k == "v" or "favori" in F: return favoris(Q, lg)
    if "sur" in F: return surs(Q, lg)
    if k in ("b", "a", "p", "d", "2", "r", "3"): return qui(Q, lg, k)
    if F & {"matchs", "heure", "prochain"} or j["dit"] or (Q["S"] and court): return les_matchs(Q, lg)
    if "quies" in F: return lexique.QUI_IA if ia is not None and ia.prete() else lexique.QUI
    if "aide" in F: return dict(lexique.AIDE, s=exemples(lg)[:4])
    if "cava" in F: return R("Ça va, merci ! Tu cherches quoi pour ce soir ?", s=exemples(lg)[:3])
    if "merci" in F: return R("Avec plaisir. Une autre question ?", s=["Un ticket pour ce soir", "Les pépites"])
    if "bye" in F: return R("À bientôt, et bonne chance.")
    if "blague" in F: return R("Pourquoi les hockeyeurs sont-ils toujours polis ? Parce qu'ils savent briser la glace.", s=exemples(lg)[:2])
    if "salut" in F: return R("Salut ! Pose-moi une question sur un joueur, une équipe ou un match.", s=exemples(lg)[:4])
    if "autre" in F: return surs(dict(Q, o=1), lg)
    return _pas_compris(Q, lg)
def exemples(lg=""):
    """Des questions qui marchent ce soir, avec de vrais noms."""
    def go():
        X = []; s = "foot" if lg and lg not in HOCKEY and lg not in ("nba", "tous", "tennis") else lg; P = sorted((x for x in (jour._J["d"] or {}).get("p") or [] if (s not in SPORTS or x["s"] == s) and H["sec"](x.get("u")) > time.time() + 300), key=lambda x: SPORTS.index(x["s"]) if x["s"] in SPORTS else 9)
        for x in P[:2]:
            f = str(x["n"]).split(" "); f = f[0] if x["lg"] == "khl" else " ".join(f[1:]) or f[0]; X.append("%s va marquer %s?" % (f, "ce soir " if jour._jour(H["sec"](x["u"])) == jour._jour(time.time()) else "") if x["s"] != "nba" else "Combien de points pour %s ?" % f)
        a = jour._jour(time.time()); L = [M for q in ([s] if s in SPORTS else ("nhl", "foot")) for M in (_safe(matchs, q, (a, a), None, 0) or []) if ouverts(M)]
        if L: M = max(L, key=lambda M: M["t"] and (M["A"].get("p") or 0)); X.insert(1, "Qui va gagner %s - %s ?" % (M["A"]["n"], M["B"]["n"]))
        return X[:3] + ["Un ticket à cote 5", "Le pari le plus sûr", "Les pépites du soir"]
    return _mem(("ex", lg), 300, go)

# ---------------- la suite d'une conversation ----------------
_REF = re.compile(r" (?:il|elle|lui|ils|elles|ce joueur|cette equipe|eux|son|sa|ses|leur|leurs|ce match) ")
def _suite(Q, C, q):
    """« et demain ? », « pourquoi ? », « et pour une passe ? » : ce qui manque vient de la question d'avant."""
    if not isinstance(C, dict) or not C: return Q
    F = Q["F"]; W = Q["W"]; T = Q["T"]; et = W[:1] in (["et"], ["ou"], ["alors"], ["mais"], ["donc"], ["pour"]) or W[:2] == ["et", "si"]; n = len(W); Z = [z for z in (trouve(e) for e in C.get("e") or []) if z]; i = C.get("i")
    neuf = bool(re.search(r" (?:qui|quel|quels|quelle|quelles|ticket|tickets|pepites?|pari|paris|matchs|les|combine|classement) ", T)) and not et
    if Q["J"] or Q["E"]:
        if not Q["k"] and C.get("k") and (et or n <= 3) and not (F & {"stats", "blesse", "gardien", "prochain", "heure", "classement"}): Q["k"] = C["k"]
        if et and not Q["j"]["dit"] and C.get("d"): Q["j"] = _lit_j(C["d"]) or Q["j"]
        return Q
    if Q["reste"] and not et: return Q
    ref = bool(_REF.search(T)) or ("pourquoi" in F and n <= 5) or ("ensemble" in F and len(Z) > 1) or " le plus risque " in T
    if Z and i in ("j", "e", "m"):          # on parlait d'un joueur, d'une equipe ou d'un match
        ref = ref or (et and not (F & {"ticket", "pepite", "salut", "merci"}) and not Q["S"]) or (n <= 6 and not neuf and (Q["k"] or Q["j"]["dit"] or F & {"stats", "blesse", "prochain", "heure", "gardien", "exact", "cote", "chances", "hier", "passe_", "ouvert", "classement"})) or (re.search(r" qui va (?:gagner|marquer)|quel score|combien de buts|combien de points|le gardien", T) and not Q["j"]["dit"] and n <= 7)
    if Z and ref and not (F & {"ticket", "pepite"} and i == "s"):
        for z in Z: (Q["J"] if z[3] == "p" else Q["E"]).append(z)
        if Q["J"] and re.search(r" qui va | quel score| combien de buts | le gardien ", T): c = trouve_eq(Q["J"][0]); Q["J"] = []; Q["E"] = [c] if c else []
        if not Q["k"] and C.get("k") and (et or F & {"pourquoi", "ensemble", "cote"}): Q["k"] = C["k"]
        if len(Z) > 1 and "ensemble" in F: F.add("ticket")
    elif (et or "autre" in F or n <= 3 or ("sur" in F and n <= 5)) and i and not neuf and not (F & {"salut", "merci", "bye", "cava"}):          # « et au foot ? », « et demain ? », « un autre »
        for f in C.get("f") or []: F.add(f)
        if not Q["k"] and C.get("k"): Q["k"] = C["k"]
        if not Q["S"] and not Q["lg"] and C.get("s"): Q["S"] = list(C["s"]); Q["lg"] = C.get("l")
        if C.get("N") and not Q["N"] and not ("sur" in F and C.get("T")): Q["N"] = [tuple(x) for x in C["N"]]
        try: Q["cible"] = float(C.get("T") or 0)
        except (TypeError, ValueError): pass
        if "autre" in F: Q["o"] = max(0, min(20, int(C.get("o") or 0))) + 1
        if not Q["j"]["dit"] and C.get("d"): Q["j"] = _lit_j(C["d"]) or Q["j"]
    return Q
_RANG = {"premier": 0, "premiere": 0, "1": 0, "1er": 0, "deuxieme": 1, "second": 1, "seconde": 1, "2": 1, "2e": 1, "2eme": 1, "troisieme": 2, "3": 2, "3e": 2, "quatrieme": 3, "4": 3, "4e": 3, "dernier": -1, "derniere": -1}
def _repond_choix(q, C):
    """« Tu parles de qui ? » -> « le premier », « Quinn », « celui de Vancouver » : le nom choisi, ou None."""
    L = [z for z in (trouve(e) for e in C.get("e") or []) if z]; W = [w for w in questions.mots(q) if w not in ("le", "la", "l", "de", "du", "des", "celui", "celle", "c", "est", "les", "en", "a", "au", "joueur", "non", "je", "parle", "parlais")]
    if not L or not W or len(W) > 4: return None
    if len(W) == 1 and W[0] in _RANG: i = _RANG[W[0]]; return L[i] if -1 <= i < len(L) else None
    M = [z for z in L if all(" " + w + " " in " " + z[0] + " " + jour.nu(z[6]) + " " + z[1] + " " for w in W)]
    return M[0] if len(M) == 1 else None
def _lit_j(d):
    """Le jour de la question d'avant : [debut, fin] en jours, 0 pour aujourd'hui."""
    try: a, b = (jour._jour(time.time()) + timedelta(days=max(-9, min(30, int(x)))) for x in d[:2]); return {"a": a, "b": b, "dit": 1, "t": "hier" if b < jour._jour(time.time()) else "jour"}
    except (TypeError, ValueError): return None
def trouve(e):
    """« p|nhl|8478402 » -> le joueur"""
    m = re.match(r"^([pt])\|([a-z0-9]{2,8})\|([^\W_]{1,14})$", str(e or ""))
    if not m: return None
    I = _mem(("cles", id(jour._I["L"])), 3600, lambda: {cle(z): z for z in jour._I["L"]}); return I.get(m.group(0))
def trouve_eq(z):
    c = equipe_de(z); return next((x for x in jour._I["L"] if x[3] == "t" and x[1] == z[1] and x[4] == c), None)
GARDE = {"ticket", "sur", "pepite", "favori", "matchs", "live", "top", "classement", "ouvert", "fiable", "fun", "hier"}
def repond(q, lg="", C=None, e=None, f=None):
    """La reponse a une question, prete pour la page."""
    if not jour.liste_prete(): return {"ok": True, "att": 1, "t": "Je me réveille, la réponse arrive…"}
    q = str(q or "").strip()[:200]
    if len(jour.nu(q)) < 2: return {"ok": True, "ex": exemples(lg)}
    s = "foot" if lg and lg not in HOCKEY and lg not in ("nba", "tous", "tennis") else lg; Z = [z for z in (trouve(x) for x in (e or [])[:4]) if z]
    if not Z and isinstance(C, dict) and C.get("q"):          # on attendait un nom : « Tu parles de qui ? »
        z = _repond_choix(q, C)
        if z: return repond(str(C["q"]), lg, None, [cle(z)], f)
        C = None
    Q = questions.comprends(q, s if s in SPORTS else (lg if lg in SPORTS else ""), jour._jour(time.time()), _joue(_soir()), Z)
    if Q["amb"] and not Z and lg and lg != "tous":          # « Jones » sur la page NHL : pas la joueuse de tennis ; sur la page Tennis, l'inverse
        x = [z for z in Q["amb"]["L"] if (z[1] == "tennis") == (lg == "tennis")]
        if len(x) == 1 < len(Q["amb"]["L"]) and (lg == "tennis" or (x[0][1] == s and " tennis " not in Q["T"])): return repond(q, lg, C, [cle(x[0])], f)
    if not Z: Q = _suite(Q, C, q)
    _T.Q = Q; x = _attend(Q, lg)
    if x: return {"ok": True, "att": 1, "t": "Je lis encore les matchs de %s. La réponse arrive…" % ("foot" if x == "foot" else NOM[x])}
    if Q.get("mal") and not Z and not Q.get("suite"):
        x = lexique._PAS.search(" " + " ".join(Q["W"]) + " "); y = dict(lexique.PAS_LA) if x else _safe(lexique.aide, dict(Q, T=" " + " ".join(Q["W"]) + " ", X=Q["W"], J=[], E=[]), lg)
        if y: return y
    if Q["amb"] and not Z and sujets.hors(Q): Q["amb"] = None; Q["J"] = []; Q["E"] = []          # « le salaire de Hughes » : inutile de demander lequel, le site ne sait pas
    if Q["amb"] and not Z and len(Q["amb"]["L"]) > 1 and len(Q["J"]) < 2 and not (Q["F"] & {"detresse", "accro", "mineur"}): return {"ok": True, "t": "Tu parles de qui ?", "qui": _choix(Q["amb"]["L"]), "q": q, "c": {"q": q, "e": [cle(z) for z in Q["amb"]["L"]]}}
    r = dict((suivis(f, Q) if f and "moi_fav" in Q["F"] and not (Q["J"] or Q["E"]) else None) or choisit(Q, lg) or _pas_compris(Q, lg)); V = Q["J"] + Q["E"]; a = jour._jour(time.time())
    r["c"] = dict({"i": "j" if Q["J"] else "m" if len(Q["E"]) > 1 else "e" if Q["E"] else "s", "e": [cle(z) for z in V[:6]], "k": Q["k"], "f": sorted(Q["F"] & GARDE), "s": Q["S"], "l": Q["lg"], "N": Q["N"][:3], "o": Q.get("o", 0), "d": [(Q["j"]["a"] - a).days, (Q["j"]["b"] - a).days] if Q["j"]["dit"] else None}, **{x: y for x, y in (r.get("c") or {}).items() if y})
    if f and "moi_fav" in Q["F"] and r.get("L"): r["c"]["e"] = ["p|%s|%s" % (x["lg"], x["pid"]) for x in r["L"][:6]]; r["c"]["i"] = "j"
    elif not V and r.get("L"): r["c"]["e"] = ["%s|%s|%s" % (("p", x["lg"], x["pid"]) if x["pid"].isdigit() else ("t", x["lg"], x["pid"][3:])) for x in r["L"][:1]]; r["c"]["i"] = "s"
    for x in ("d", "s"): r[x] = [y for y in r.get(x) or [] if y]
    return {x: y for x, y in r.items() if y not in (None, [], "")}
# ---------------- quand le site ne sait pas : l'IA, si elle est allumee ----------------
def en_clair(r):
    """Une reponse du site, en texte simple."""
    W = [str(r.get("t") or "")] + [str(x) for x in r.get("d") or []]
    for x in r.get("L") or []: W.append("- %s (%s - %s, %s%s) : %s, %s de chances, cote %s%s" % (_nomx(x), x["A"], x["B"], (x["q"] + " ") if x.get("q") else "", x["h"], x["w"], pc(x["pe"]), co(x["c"]), "" if x.get("ub") else " (estimée)"))
    for m in (r.get("E") or [])[:12]:
        c = lambda T: T["n"] + (" %s" % T["b"] if m["et"] in ("live", "fin") and T.get("b") is not None else " %s %%" % T["p"] if T.get("p") is not None else ""); W.append("- %s : %s, %s%s" % (m["q"], c(m["A"]), c(m["B"]), ", nul %s %%" % m["N"] if m.get("N") is not None and m["et"] == "pre" else ""))
    for z in (r.get("R") or [])[:8]: W.append("- " + ", ".join(str(y) for y in (z.get("n"), z.get("t"), z.get("v")) if y not in (None, "")))
    for g in (r.get("G") or {}).get("L") or []: W.append("- %s, gardien : %s matchs, %s victoires%s, %s buts encaissés par match" % (g.get("n"), g.get("mj"), g.get("v"), ", %s %% d'arrêts" % nb(float(g["pa"])) if g.get("pa") else "", nb(float(g.get("ga") or 0), 2)))
    return re.sub(r"\{[PCG][\d.]*\}\s*(?:€)?", "?", "\n".join(x for x in W if x)).replace("\u00a0", " ").replace("\u202f", " ")
def faits(Q, lg):
    """Les chiffres du site utiles a cette question. Ce sont les reponses du site a quelques questions simples."""
    a = jour._jour(time.time()); X = []; vu = set(); s_ = _joue(_soir())
    def sous(titre, q, z=None):
        l = z[2] if z else lg
        def go(): return choisit(questions.comprends(q + (" " + z[5] if z else ""), (z[1] if z[1] == "foot" else l) if z else (lg if lg in SPORTS else "foot" if lg and lg not in ("tous", "tennis") else ""), a, s_, [z] if z else ()), l)
        t = en_clair(_safe(go) or {})
        if len(t) > 3 and t not in vu: vu.add(t); X.append("[%s]\n%s" % (titre, t))
    for z in Q["J"][:3]:
        n = _nomj(z) + ", " + str(z[6])
        for t, q in (("prochain match et chances", "chances"), ("ce qui joue pour ou contre", "pourquoi"), ("saison", "stats de la saison"), ("dernier match", "dernier match"), ("présence", "blessé")): sous(n + " : " + t, q, z)
    for z in Q["E"][:2]:
        for t, q in (("prochain match", "va gagner"), ("ce qui joue pour ou contre", "pourquoi va gagner"), ("qui peut marquer", "qui va marquer pour"), ("forme", "forme"), ("classement", "classement"), ("absents", "les blessés"), ("gardiens", "les gardiens")): sous(z[5] + " : " + t, q, z)
    if not Q["J"] and not Q["E"]:
        for t, q in (("les matchs", "les matchs du soir"), ("les paris les plus probables", "le pari le plus sûr"), ("les pépites", "les pépites du soir"), ("les pronos du site passent-ils", "le site est fiable"), ("hier", "résultats d'hier")): sous(t, q)
    n = datetime.now(H["fuseau"]); return ("Nous sommes le %s %d %s %d, il est %s à Paris.\n\n" % (JOURS[n.weekday()], n.day, MOIS[n.month - 1], n.year, n.strftime("%H:%M")) + "\n\n".join(X))[:7000]
_DEV = re.compile(r" (?:pourquoi|expliqu\w*|analys\w*|avis|penses?|crois|conseil\w*|racont\w*|resum\w*|differen\w*|histoire|strateg\w*|que vaut|vaut mieux|avantage\w*|inconvenient\w*|risque\w*|comment) ")
def _aide_ia(q, r, Q, lg, h, ip):
    """L'IA repond a la place du site quand il n'a pas compris, ou a une longue question qui demande une explication. None : la reponse du site reste."""
    if ia is None or not ia.prete(ip) or not Q or any(r.get(x) for x in ("att", "qui", "ex", "loc")) or r.get("k") in ("aide", "def", "ticket") or Q["F"] & {"detresse", "accro", "mineur", "insulte", "salut", "merci", "bye", "cava", "quies"}: return None
    V = Q["J"] or Q["E"]
    if len(re.sub(r"[^a-z0-9]", "", jour.nu(q))) < 4 or (r.get("k") == "inconnu" and len(Q["W"]) < 2 and not V) or ("ailleurs" in Q["F"] and not V and not _DEV.search(" " + " ".join(Q["W"]) + " ")): return None          # « ?? », « asdfgh », « tennis ce soir ? »
    if not (r.get("k") in ("inconnu", "hors", "panne") or len(Q["reste"]) >= 3 or (len(Q["W"]) >= 9 and _DEV.search(" " + " ".join(Q["W"]) + " "))): return None
    P = ia.reponse(q, "\nLe site n'a pas de chiffres sur ce sujet." if r.get("k") == "hors" else faits(Q, lg), h, ip)
    if not P: return None
    x = {k: v for k, v in r.items() if k in (("ok", "s", "c") if r.get("k") == "inconnu" else ("ok", "L", "E", "R", "G", "s", "c"))}
    return dict(x, t=P[0][:400], ia=1, **({"d": [" ".join(P[1:])[:700]]} if len(P) > 1 else {}))
def api(h, b):
    """POST /api/question {q, lg, c, e, f}. c : de quoi on parlait ; e : le nom choisi au doigt ; f : les joueurs suivis, envoyes seulement quand la question parle d'eux (rien n'est garde)."""
    ip = H["ip"](h)
    if H["limite"]("qst:" + ip, 60) >= 40: return {"ok": False, "err": "Doucement ! Réessaie dans une minute."}
    H["ajoute"]("qst:" + ip); rapide.visite(); lg = str(b.get("lg") or "")[:8]; e = b.get("e") if isinstance(b.get("e"), list) else []
    lg = lg if re.match(r"^[a-z0-9]{2,8}$", lg) else ""; _T.Q = None
    try: r = repond(b.get("q"), lg, b.get("c") if isinstance(b.get("c"), dict) else None, e, b.get("f") if isinstance(b.get("f"), list) else None)
    except Exception as x:
        import traceback; print("question KO", type(x).__name__, str(x)[:200]); traceback.print_exc()
        r = {"ok": True, "t": "Je n'arrive pas à répondre à ça pour le moment.", "s": ["Les matchs du soir", "Le pari le plus sûr"], "k": "panne"}
    if ia is not None and ia.prete():
        if r.get("ex"): r["ia"] = 1          # la page sait que le bot est allume : elle joindra les deux dernieres questions, pour suivre la conversation
        r = _safe(_aide_ia, str(b.get("q") or "").strip()[:200], r, getattr(_T, "Q", None), lg, b.get("h") if isinstance(b.get("h"), list) else [], ip) or r
    return r
