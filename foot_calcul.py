# -*- coding: utf-8 -*-
# FOOT : LE NOUVEAU CALCUL, appris sur 2 saisons completes (2024-25 et 2025-26) puis verifie sur la saison en cours.
#  - chaque tir est juge sur sa qualite (d'ou, pied ou tete, contre-attaque...) : bien plus fiable que les seuls buts ;
#  - chaque passe qui amene un tir compte aussi, meme quand le tir est rate : c'est ce qui manquait pour les passeurs ;
#  - une memoire par equipe (attaque, defense), par joueur et par tireur de penalty, qui oublie doucement les vieux matchs ;
#  - la forme du moment de chaque equipe (qualite des tirs de ses derniers matchs) ;
#  - un buteur en feu (3 buts ou plus sur ses 5 derniers matchs) : il etait annonce a 28,7 % et marquait 33,9 % du temps (688 cas) -> petit bonus ;
#  - AUCUNE cote dans les 5 championnats (depuis le 01/01/2027). En Coupe d'Europe seulement, les cotes d'avant-match des 2 equipes (ESPN)
#    aident a comparer des clubs de pays differents : sans elles, le favori gagne 54 fois sur 100 au lieu de 62 (318 matchs rejoues).
# Les % d'un joueur sont ses chances S'IL JOUE. Tout est calcule avec ce qui etait connu AVANT le jour du match.
# Sans ce fichier ou sans foot_depart.json, le site garde l'ancien calcul.
import json, math, os, re, threading
from datetime import date

ICI = os.path.dirname(os.path.abspath(__file__))
DOM = ("l1", "liga", "pl", "bl", "sa")
P = {}      # reglages (lus dans foot_depart.json)
W = {}      # qualite des tirs : poids de chaque situation
PRI = {"G": (0.0005, 0.004), "CB": (0.050, 0.026), "FB": (0.047, 0.082), "DM": (0.05, 0.05), "CM": (0.085, 0.080), "AM": (0.20, 0.155),
       "W": (0.145, 0.132), "F": (0.33, 0.12), "": (0.10, 0.08), "D": (0.049, 0.050), "M": (0.12, 0.110)}
LREF = 1.38
LN2 = math.log(2)
def jour_n(d): return date(int(d[:4]), int(d[5:7]), int(d[8:10])).toordinal()
def saison(d): return int(d[:4]) if int(d[5:7]) >= 7 else int(d[:4]) - 1

# ---------------- lire une feuille de match : les tirs, les postes precis, les cotes d'avant-match ----------------
_ZON = (("centre of the box", "c"), ("left side of the box", "s"), ("right side of the box", "s"), ("very close range", "6"), ("difficult angle", "a"),
        ("outside the box", "o"), ("more than 35 yards", "l"), ("more than 40 yards", "l"), ("long range", "l"), ("the box", "c"))
def _zone(t):
    if "six yard box" in t: return "6"
    for k, z in _ZON:
        if k in t: return z
    return "c"
_RE_TIR = re.compile(r"(Attempt|Goal!|Penalty (saved|missed)|.{2,60}? hits the (bar|(left|right) post))")
_RE_QUI = re.compile(r"(?:^Attempt (?:missed|saved|blocked)\. |^Goal! .*?\. |^Penalty (?:saved|missed)[!.] (?:Still .*?\. |Bad penalty by )?|^)([^.()]+?) \(([^()]+)\)")
_RE_PASSE = re.compile(r"[Aa]ssisted by (.+?)(?: with | following |\.|$)")
def qualite(z, c, a, passe):
    """Chance qu'un tir de ce genre fasse but (0 a 1)."""
    s = W.get("z" + z, -2.5)
    if c == "h": s += W.get("h", 0.0) + W.get("h" + z, 0.0)
    if a != "-": s += W.get("a" + a, 0.0)
    if a in "BT" and z in "cs": s += W.get("bz", 0.0)
    if not passe: s += W.get("np", 0.0)
    return 1.0 / (1.0 + math.exp(-s))
def lire(js, joueurs, h, a):
    """Feuille ESPN + ses joueurs [(pid, tid, ..., nom)] -> resume compact du match pour la memoire, ou None s'il n'y a pas le detail des tirs.
    {"p": {pid: [qualite de ses tirs, qualite des tirs qu'il a amenes, passes amenant un tir, penaltys tires, penaltys marques]}, "T": [qualite dom, ext, penaltys marques dom, ext], "g": {pid: poste}, "c": cotes}"""
    noms = {}
    for r in joueurs: noms[str(r[11]).lower()] = (r[0], r[1])
    X = {}; T = [0.0, 0.0, 0, 0]; vus = set(); n = 0
    for c in js.get("commentary") or []:
        if not isinstance(c, dict): continue
        t = str(c.get("text") or "")
        if not _RE_TIR.match(t) or "Own Goal" in t: continue
        pl = c.get("play") if isinstance(c.get("play"), dict) else {}
        i = pl.get("id") or t
        if i in vus: continue
        vus.add(i); m = _RE_QUI.search(t); q = noms.get(m.group(1).strip().lower()) if m else None
        if not q:
            pa = [((x or {}).get("athlete") or {}).get("displayName") for x in pl.get("participants") or [] if isinstance(x, dict)]
            q = noms.get(str(pa[0]).lower()) if pa else None
        if not q: continue
        n += 1; low = t.lower(); cote = 0 if q[1] == h else 1; but = t.startswith("Goal!")
        if low.startswith("penalty") or "converts the penalty" in low:
            o = X.setdefault(q[0], [0.0, 0.0, 0, 0, 0]); o[3] += 1
            if but: o[4] += 1; T[2 + cote] += 1
            continue
        ps = _RE_PASSE.search(t)
        act = ("K" if ("free kick" in low and ("from a free kick" in low or "direct free kick" in low)) else "S" if ("set piece" in low or "following a corner" in low) else "B" if "fast break" in low
               else "T" if "through ball" in low else "X" if "with a cross" in low else "H" if "headed pass" in low else "-")
        v = qualite(_zone(low), "h" if (" header " in low or "headed" in low) else "f", act, bool(ps))
        X.setdefault(q[0], [0.0, 0.0, 0, 0, 0])[0] += v; T[cote] += v
        qp = noms.get(ps.group(1).strip().lower()) if ps else None
        if qp: o = X.setdefault(qp[0], [0.0, 0.0, 0, 0, 0]); o[1] += v; o[2] += 1
    g = {}
    for r in js.get("rosters") or []:
        for p in (r or {}).get("roster") or []:
            if not isinstance(p, dict) or not isinstance(p.get("position"), dict): continue
            i = str((p.get("athlete") or {}).get("id") or ""); gr = groupe(p["position"].get("abbreviation"))
            if i and gr: g[i] = gr
    o = {"g": g}
    if n >= 6: o["p"] = {k: [round(v[0], 3), round(v[1], 3)] + v[2:] for k, v in X.items()}; o["T"] = [round(T[0], 3), round(T[1], 3), T[2], T[3]]
    c = cotes(js.get("pickcenter"))
    if c: o["c"] = c
    return o if (g or "p" in o) else None
def groupe(ab):
    """Poste precis d'ESPN (CD-L, LB, AM-R, CF...) -> defenseur central, lateral, milieu, ailier, attaquant..."""
    ab = str(ab or "").upper()
    if not ab or ab.startswith("SU"): return ""
    if ab[0] == "G": return "G"
    if ab.startswith(("CD", "CB", "SW", "D")) and not ab.startswith("DM"): return "CB"
    if ab.startswith(("LB", "RB", "LWB", "RWB")): return "FB"
    if ab.startswith(("DM", "CDM")): return "DM"
    if ab.startswith("AM"): return "W" if ab.endswith(("-L", "-R")) else "AM"
    if ab.startswith(("LM", "RM", "LW", "RW", "LF", "RF")): return "W"
    if ab.startswith(("CM", "M", "RCM", "LCM")): return "CM"
    if ab.startswith(("CF", "ST", "F", "SS", "RCF", "LCF")): return "F"
    return ""
def _ml(v):
    try: v = float(str(v).replace("EVEN", "100"))
    except (TypeError, ValueError): return None
    return round(1 + (v / 100 if v > 0 else 100 / -v), 3) if abs(v) >= 100 else None
def cotes(L):
    """Les cotes d'avant-match donnees par ESPN -> [1, N, 2, ligne de buts, plus, moins], ou None."""
    for p in L or []:
        if not isinstance(p, dict): continue
        c = [_ml((p.get(k) or {}).get("moneyLine")) for k in ("homeTeamOdds", "drawOdds", "awayTeamOdds")]
        ml = p.get("moneyline") if isinstance(p.get("moneyline"), dict) else {}      # autre forme (tableau des scores) : {"home": {"close": {"odds": "+115"}}...}
        for i, k in enumerate(("home", "draw", "away")):
            if not c[i]:
                z = ml.get(k) or {}; c[i] = _ml((z.get("close") or z.get("open") or {}).get("odds"))
        if not all(c): continue
        if not 1.0 < sum(1 / x for x in c) < 1.25: continue
        o, u = _ml(p.get("overOdds")), _ml(p.get("underOdds"))
        if not (o and u):
            t = p.get("total") or {}
            o = _ml((((t.get("over") or {}).get("close") or {}).get("odds"))); u = _ml((((t.get("under") or {}).get("close") or {}).get("odds")))
        try: li = float(p.get("overUnder"))
        except (TypeError, ValueError): li = None
        return c + ([li, o, u] if (li and o and u) else [None, None, None])
    return None
RHO = -0.06
def matrice(lh, la, n=9):
    ph = [math.exp(-lh) * lh ** i / math.factorial(i) for i in range(n + 1)]; pa = [math.exp(-la) * la ** i / math.factorial(i) for i in range(n + 1)]
    M = [[x * y for y in pa] for x in ph]
    M[0][0] *= max(0.0, 1 - lh * la * RHO); M[0][1] *= max(0.0, 1 + lh * RHO); M[1][0] *= max(0.0, 1 + la * RHO); M[1][1] *= max(0.0, 1 - RHO)
    s = sum(map(sum, M)); return [[v / s for v in r] for r in M]
_IMP = {}
def implique(c):
    """Cotes d'avant-match -> buts attendus de chaque equipe, sans la marge du site de paris."""
    k = tuple(c)
    if k in _IMP: return _IMP[k]
    q = [1.0 / v for v in c[:3]]; s = sum(q); q = [v / s for v in q]; tot = None
    if len(c) > 5 and c[3] and c[4] and c[5]:
        o, u, li = 1.0 / c[4], 1.0 / c[5], float(c[3]); po = o / (o + u); e = int(li)
        if abs(li - e) < .01 or abs(li - e - .5) < .01:
            lo, hi = 1.0, 5.5
            for _ in range(22):
                m = (lo + hi) / 2; X = [math.exp(-m) * m ** z / math.factorial(z) for z in range(13)]
                g = sum(X[e + 1:]); v = g / (g + sum(X[:e])) if abs(li - e) < .01 else g
                if v < po: lo = m
                else: hi = m
            tot = (lo + hi) / 2
    if not tot or not 1.3 < tot < 5.2: tot = 2.75
    lo, hi = 0.08, tot - 0.08; cible = q[0] / (q[0] + q[2])
    for _ in range(18):
        m = (lo + hi) / 2; M = matrice(m, tot - m); n = len(M)
        a = sum(M[i][j] for i in range(n) for j in range(i)); b = 1 - a - sum(M[i][i] for i in range(n))
        if a / (a + b) < cible: lo = m
        else: hi = m
    if len(_IMP) > 3000: _IMP.clear()
    _IMP[k] = r = ((lo + hi) / 2, tot - (lo + hi) / 2)
    return r
def melange(lh, la, c, dom=True):
    """Buts attendus : notre calcul seul dans les championnats ; en Coupe d'Europe, reuni avec les cotes d'avant-match des 2 equipes."""
    w = P.get("pm", 0.0) if dom else P.get("pmc", 0.7)
    if not c or not w: return lh, la
    x, y = implique(c)
    return lh ** (1 - w) * x ** w, la ** (1 - w) * y ** w

def nette(lh, la, seul=False):
    """Le resultat du match : les favoris gagnent un peu plus souvent que ce que donnent les buts attendus (verifie sur 2 saisons). -> buts attendus, ecart x P["net"]"""
    r = (lh / la) ** ((P.get("nets" if seul else "net", 1.0) - 1) / 2); return lh * r, la / r

# ---------------- la memoire ----------------
# equipe : [buts pour, attendus, buts contre, attendus, jour, saison, depart attaque, depart defense]
# joueur : [matchs joues (ponderes), qualite des tirs, buts, tirs cadres, qualite des passes, passes decisives, passes amenant un tir, jour, poste, {postes}, min titulaire, n, min remplacant, n]
class Memoire:
    def __init__(self): self.eq = {}; self.lg = {}; self.j = {}; self.pen = {}; self.fo = {}; self.nb = 0
    def copie(self):
        o = Memoire(); o.nb = self.nb
        o.eq = {k: list(v) for k, v in self.eq.items()}; o.lg = {k: list(v) for k, v in self.lg.items()}
        o.j = {k: v[:9] + [dict(v[9])] + v[10:] for k, v in self.j.items()}; o.pen = {k: dict(v) for k, v in self.pen.items()}; o.fo = {k: list(v) for k, v in self.fo.items()}
        return o
    # -- equipes --
    def _eq(self, t, t0, an):
        s = self.eq.get(t)
        if s is None: s = self.eq[t] = [0.0, 0.0, 0.0, 0.0, t0, an, P["pa"], P["pd"]]      # club qui monte : un peu moins fort que la moyenne
        if t0 > s[4] or s[5] != an:
            f = math.exp(-LN2 / P["Hte"] * max(0, t0 - s[4]))
            if s[5] != an: f *= P["cs"]; s[5] = an
            for i in range(4): s[i] *= f
            s[4] = max(t0, s[4])
        return s
    def force(self, t, t0, an):
        """(attaque, defense) d'un club de championnat : 1 = la moyenne, defense < 1 = solide."""
        s = self.eq.get(t); K = P["Kt"]
        if s is None: return P["pa"], P["pd"]
        f = math.exp(-LN2 / P["Hte"] * max(0, t0 - s[4])) * (P["cs"] if s[5] != an else 1.0)
        x, y = self.forme(t, an)
        return x * (f * s[0] + K * s[6]) / (f * s[1] + K), y * (f * s[2] + K * s[7]) / (f * s[3] + K)
    def forme(self, t, an):
        """Ses derniers matchs de la saison (qualite des tirs, compares a ce qu'on attendait) -> (attaque, defense), 1 = comme d'habitude."""
        z = self.fo.get(t); g = P.get("fg", 0.0); K = P.get("fk", 8.0)
        if not g or not z or z[4] != an: return 1.0, 1.0
        return ((z[0] + K) / (z[1] + K)) ** g, ((z[2] + K) / (z[3] + K)) ** g
    def moyennes(self, lg):
        L = self.lg.get(lg)
        return (L[0] / L[2], L[1] / L[2]) if L else (1.50, 1.22)
    # -- joueurs --
    def _j(self, pid, t0, gr):
        s = self.j.get(pid)
        if s is None: s = self.j[pid] = [0.0] * 7 + [t0, gr, {}, 0.0, 0.0, 0.0, 0.0]
        if t0 > s[7]:
            f = math.exp(-LN2 / P["Hj"] * (t0 - s[7]))
            for i in range(7): s[i] *= f
            s[7] = t0
        return s
    def taux(self, pid, t0, pos=""):
        """Le joueur en ce moment -> (buts par match plein, passes par match plein, minutes titulaire, minutes remplacant, matchs connus, poste)."""
        s = self.j.get(pid)
        if s is None:
            pg, pa = PRI.get(pos, PRI[""]); return pg, pa, P["ms"], P["mb"], 0.0, pos
        f = math.exp(-LN2 / P["Hj"] * max(0, t0 - s[7])); gp = s[8] or pos; pg, pa = PRI.get(gp, PRI[""]); n = f * s[0]
        bg = f * ((1 - P["ag"] - P["asot"]) * s[1] + P["ag"] * s[2] + P["asot"] * 0.30 * s[3])
        ba = f * ((1 - P["aa"] - P["akp"]) * s[4] + P["aa"] * s[5] + P["akp"] * 0.095 * s[6])
        return ((bg + P["Kj"] * pg) / (n + P["Kj"]), (ba + P["Kp"] * pa) / (n + P["Kp"]), (s[10] + P["Km"] * P["ms"]) / (s[11] + P["Km"]),
                (s[12] + P["Km"] * P["mb"]) / (s[13] + P["Km"]), n, gp)
    def part_pen(self, t, pid):
        q = self.pen.get(t)
        return q.get(pid, 0.0) / (sum(q.values()) + P["Kpen"]) if q else 0.0
    # -- apprendre un match termine --
    def apprend(self, m, rows, x, lam=None):
        """m : le match ; rows : ses joueurs (tuples J_* du site) ; x : resume de lire() ; lam : buts attendus (coupes)."""
        t0 = jour_n(m["date"]); an = saison(m["date"]); h, a = m["h"], m["a"]; lg = m["lg"]; dom = lg in DOM; x = x or {}
        if dom:
            L = self.lg.setdefault(lg, [P["Kl"] * 1.50, P["Kl"] * 1.22, P["Kl"]]); mh, ma = L[0] / L[2], L[1] / L[2]
            sh, sa = self._eq(h, t0, an), self._eq(a, t0, an); K = P["Kt"]
            ah, dh = (sh[0] + K * sh[6]) / (sh[1] + K), (sh[2] + K * sh[7]) / (sh[3] + K); aa, da = (sa[0] + K * sa[6]) / (sa[1] + K), (sa[2] + K * sa[7]) / (sa[3] + K)
            lh, la = mh * ah * da, ma * aa * dh
        else: lh, la = lam or (1.6, 1.25)
        l0, l1 = lh, la; lh, la = melange(lh, la, x.get("c"), dom); XP = x.get("p"); G = x.get("g") or {}
        for t, l_ in ((h, lh), (a, la)):
            e90 = l_ / LREF
            for r in rows:
                if r[2] != t: continue
                pid = r[1]; gr = G.get(pid) or ""; s = self._j(pid, t0, gr or r[12])
                if gr: s[9][gr] = s[9].get(gr, 0) + 1; s[8] = max(s[9], key=s[9].get)
                elif not s[8]: s[8] = r[12]
                mi = r[5]
                if mi <= 0: continue
                v = (XP or {}).get(pid) or (0.0, 0.0, 0, 0, 0)
                s[0] += mi / 90.0 * e90; s[2] += r[6] - v[4]; s[3] += max(0, r[9] - v[3]); s[5] += r[7]
                if XP is not None: s[1] += v[0]; s[4] += v[1]; s[6] += v[2]
                else: s[1] += 0.30 * r[9]; s[4] += r[7]
                if r[4]: s[10] = s[10] * 0.85 + min(90, mi); s[11] = s[11] * 0.85 + 1
                else: s[12] = s[12] * 0.85 + mi; s[13] = s[13] * 0.85 + 1
                if v[3]:
                    q = self.pen.setdefault(t, {})
                    for k in list(q):
                        q[k] *= 0.8
                        if q[k] < 0.05: del q[k]
                    q[pid] = q.get(pid, 0.0) + v[3]
        if dom:
            w = P["wg"]; T = x.get("T")
            xh = w * m["bh"] + (1 - w) * (T[0] * 1.03 + 0.8 * T[2]) if T else m["bh"]; xa = w * m["ba"] + (1 - w) * (T[1] * 1.03 + 0.8 * T[3]) if T else m["ba"]
            sh[0] += xh; sh[1] += mh * da; sh[2] += xa; sh[3] += ma * aa; sa[0] += xa; sa[1] += ma * dh; sa[2] += xh; sa[3] += mh * ah
            f = 0.5 ** (1 / P.get("fd", 10.0))
            for t, v in ((h, (xh, l0, xa, l1)), (a, (xa, l1, xh, l0))):      # la forme du moment : elle repart de zero a chaque saison
                z = self.fo.get(t); z = z if z and z[4] == an else [0.0] * 4; self.fo[t] = [q * f + w_ for q, w_ in zip(z, v)] + [an]
            L[0] = L[0] * 0.997 + m["bh"]; L[1] = L[1] * 0.997 + m["ba"]; L[2] = L[2] * 0.997 + 1
        self.nb += 1
    # -- sauver / relire --
    def json(self, t0=None, nmin=0.15):
        r = lambda v: round(v, 3)
        J = {}
        for k, s in self.j.items():
            f = math.exp(-LN2 / P["Hj"] * max(0, (t0 or s[7]) - s[7]))
            if s[0] * f < nmin and s[11] + s[13] < 1.5: continue
            J[k] = [r(v) for v in s[:7]] + [s[7], s[8], s[9]] + [round(v, 1 if i % 2 == 0 else 2) for i, v in enumerate(s[10:14])]
        return {"eq": {k: [r(v) for v in s[:4]] + s[4:] for k, s in self.eq.items()}, "lg": {k: [r(v) for v in s] for k, s in self.lg.items()}, "j": J,
                "pen": {k: {p: r(v) for p, v in q.items()} for k, q in self.pen.items() if q}, "nb": self.nb}
def relit(o):
    m = Memoire(); m.eq = {k: list(v) for k, v in o["eq"].items()}; m.lg = {k: list(v) for k, v in o["lg"].items()}
    m.j = {k: list(v[:9]) + [dict(v[9])] + list(v[10:]) for k, v in o["j"].items()}; m.pen = {k: dict(v) for k, v in o["pen"].items()}; m.nb = o.get("nb", 0)
    return m

# ---------------- les % des joueurs d'une equipe ----------------
_GP = {"G": 0, "CB": 1, "FB": 2, "DM": 3, "CM": 4, "AM": 5, "W": 6, "F": 7, "D": 1, "M": 4}
def arbres(A, v):
    """La somme de petits arbres de decision, appris sur les saisons passees. Un arbre : [ingredient, seuil, branche <=, branche >] ou un nombre (feuille)."""
    s = 0.0
    for a in A:
        while a.__class__ is list: a = a[2] if v[a[0]] <= a[1] else a[3]
        s += a
    return s
def _corrige(bg, ba, rg, ra, mi, n, sp, lam, gp, tit):
    """Tireur ou passeur, minutes, titulaire ou remplacant, nombre de matchs connus... regardes ensemble. bg, ba : buts et passes attendus."""
    A = P.get("ar")
    if not A or n < 1.5: return bg, ba
    v = [math.log(max(1e-4, bg)), math.log(max(1e-4, ba)), rg, ra, mi, n, sp, lam, _GP.get(gp, 8), tit]; x, y = (math.exp(max(-.5, min(.5, arbres(a, v)))) for a in A); return bg * x, ba * y
def _p(lg_, la_):
    eg, ea = math.exp(-lg_), math.exp(-la_)
    return {"but": 1 - eg, "passe": 1 - ea, "dec": 1 - eg * ea, "dbl": 1 - eg * (1 + lg_), "et": (1 - eg) * (1 - ea), "p2": 1 - ea * (1 + la_), "lg": lg_, "la": la_}
def joueurs(M, t0, tid, lam, L):
    """L : [{"id","pos","tit": 1 titulaire officiel / 0 remplacant officiel / None pas encore de compo, "ptit": chance d'etre titulaire s'il joue, "pj": chance de jouer}]
    -> {pid: {"but",...} (s'il joue) avec aussi "t" (s'il est titulaire)}. lam : buts attendus de l'equipe."""
    R = []; som = mn = 0.0; CH = {x["id"] for x in L if x.get("ch")}      # « ch » : 3 buts ou plus sur ses 5 derniers matchs
    for x in L:
        rg, ra, ms, mb, n, gp = M.taux(x["id"], t0, x.get("pos") or "")
        if gp == "G" or x.get("pos") == "G": continue
        pt = 1.0 if x["tit"] == 1 else (0.0 if x["tit"] == 0 else x["ptit"]); pj = 1.0 if x["tit"] == 1 else x["pj"]
        mi = pj * (pt * ms + (1 - pt) * mb); som += rg * mi / 90.0; mn += mi; R.append((x["id"], rg, ra, ms, mb, pt, n, gp))
    if not R: return {}
    k = 900.0 / max(450.0, mn); som = max(0.12, som * k); e90 = lam / LREF      # 10 joueurs de champ x 90 minutes
    nrm = (lam * (1 - P["ppen"] * 0.78) * 0.975 / max(0.3, som * e90)) ** P["th"]; nrm = min(1.6, max(0.6, nrm)); O = {}
    for pid, rg, ra, ms, mb, pt, n, gp in R:
        ug = P["cg"] * (rg * nrm) ** P["gg"] * e90 * (P.get("chaud", 1.0) if pid in CH else 1.0); ua = P["ca"] * (ra * nrm ** P["ta"]) ** P["ga"] * e90; pe = M.part_pen(tid, pid) * P["ppen"] * 0.78 * lam
        t_, b_ = ((ug + pe) * ms / 90.0, ua * ms / 90.0), ((ug * P["fb"] + pe) * mb / 90.0, ua * P["fba"] * mb / 90.0); T, B = _p(*t_), _p(*b_); s0 = {c: pt * T[c] + (1 - pt) * B[c] for c in T}
        if P.get("ar"): sp = M.part_pen(tid, pid); T, B = _p(*_corrige(*t_, rg, ra, ms, n, sp, lam, gp, 1)), _p(*_corrige(*b_, rg, ra, mb, n, sp, lam, gp, 0))
        o = {c: pt * T[c] + (1 - pt) * B[c] for c in T}; o["t"] = T
        N = _p(P["cg"] * rg ** P["gg"] * (pt * ms + (1 - pt) * mb * P["fb"]) / 90.0 + (pe * LREF / lam) * (pt * ms + (1 - pt) * mb) / 90.0, P["ca"] * ra ** P["ga"] * (pt * ms + (1 - pt) * mb * P["fba"]) / 90.0)
        o["up"] = [s0[c] / max(0.005, N[c]) for c in ("but", "passe", "dec")]      # aujourd'hui / dans un match ordinaire
        o["rg"], o["ra"] = rg, ra; o["n"] = n; o["gp"] = gp; o["pen"] = 1 if pe > 0 and M.part_pen(tid, pid) >= 0.4 else 0; O[pid] = o
    return O

# ---------------- la memoire « telle qu'elle etait le matin du jour D » ----------------
class Suivi:
    """Rejoue les matchs dans l'ordre. Deux memoires en cours : une pour aujourd'hui, une pour les anciens matchs (fiabilite)."""
    def __init__(self): self.base = None; self.deb = ""; self.fx = {}; self.lk = threading.RLock(); self.et = {}; self.err = ""; self.src = ""; self.cpt = 0; self.preuve = None
    def charge(self, chemin=None):
        with self.lk:
            if self.base is not None: return True
            try:
                d = json.load(open(chemin or os.path.join(ICI, "foot_depart.json"), encoding="utf-8"))
                P.clear(); P.update(d["P"]); W.clear(); W.update(d["W"])
                self.base = relit(d["M"]); self.deb = d["deb"]; self.fx = d.get("x") or {}; self.preuve = d.get("preuve"); self.src = "fichier"; self.err = ""
                return True
            except Exception as e:
                self.err = type(e).__name__ + " " + str(e)[:120]; return False
    def base_de(self, o, deb):
        """Nouvelle saison : la memoire de fin de saison derniere, gardee en base."""
        with self.lk: self.base = relit(o); self.deb = deb; self.et = {}; self.src = "base"
    def le(self, D, matchs, sig):
        """La memoire avant le jour D. matchs() : tous les matchs termines dans l'ordre : (date, match, joueurs, resume, signature, lam)."""
        with self.lk:
            self.cpt += 1; k = (D, sig)
            for e in self.et.values():
                if e["k"] == k: e["u"] = self.cpt; return e["M"]
            L = matchs(); V = [z[4] for z in L if z[0] < D]; nom = None
            for n_, e in self.et.items():      # une memoire deja la, dont tous les matchs sont inchanges : il suffit d'ajouter les suivants
                if len(e["vu"]) <= len(V) and e["vu"] == V[:len(e["vu"])] and (nom is None or len(e["vu"]) > len(self.et[nom]["vu"])): nom = n_
            if nom is None or (len(self.et) < 3 and len(self.et[nom]["vu"]) < len(V)):
                src = self.et.get(nom); nom = len(self.et) if len(self.et) < 3 else min(self.et, key=lambda n_: self.et[n_]["u"])
                self.et[nom] = {"M": src["M"].copie() if src else self.base.copie(), "vu": list(src["vu"]) if src else []}
            e = self.et[nom]; M = e["M"]
            for z in L[len(e["vu"]):len(V)]: M.apprend(z[1], z[2], z[3](), z[5](M) if z[5] else None)
            e.update(vu=V, k=k, u=self.cpt)
            return M
S = Suivi()
