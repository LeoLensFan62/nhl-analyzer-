# -*- coding: utf-8 -*-
"""La memoire du tennis : tous les matchs joues depuis 2019, hommes et femmes, 15 octets par match (61 000 matchs = 0,9 Mo).
1) au demarrage : on lit tennis_depart.json, on ajoute les matchs gardes en base (tennis:m:AAAA-MM), et on rejoue tout dans l'ordre : les forces des joueurs
   sont refaites en moins d'une demi-seconde de calcul (tennis_calcul.Forces) ;
2) chaque match termine lu chez ESPN (tennis.py) est appris tout de suite, avec le % que le site affichait AVANT le match ;
3) la meme liste sert aux derniers matchs, aux face-a-face et aux bilans par surface."""
import base64, bisect, json, os, struct, threading, time, zlib
from array import array
from datetime import date, timedelta
import tennis_calcul as K
ICI = os.path.dirname(os.path.abspath(__file__)); REC = struct.Struct("<HHHHH5s"); TR = REC.size; J0 = date(2010, 1, 1).toordinal(); EPO = date(1970, 1, 1).toordinal()
TOURS = ("Qualifications, 1er tour", "Qualifications, 2e tour", "Qualifications, dernier tour", "1er tour", "2e tour", "3e tour", "Huitième de finale", "Quart de finale", "Demi-finale", "Finale", "Poule", "Petite finale")
def jour_iso(j): return date.fromordinal(J0 + j).isoformat()
def jour_num(d): return date.fromisoformat(d[:10]).toordinal() - J0
class Histo:
    """La liste des matchs. Un joueur = son numero ESPN (texte) ; en memoire, sa place dans la liste."""
    def __init__(s): s.ids = []; s.ix = {}; s.nom = []; s.pays = []; s.g = []; s.T = []; s.tx = {}; s.B = bytearray(); s.par = []; s.n = 0; s.pc = {}
    def joueur(s, i, nom="", pays="", g=""):
        k = s.ix.get(i)
        if k is None: k = s.ix[i] = len(s.ids); s.ids.append(i); s.nom.append(nom); s.pays.append(pays); s.g.append(g); s.par.append(array("I"))
        else:
            if nom: s.nom[k] = nom
            if pays: s.pays[k] = pays
        return k
    def tournoi(s, t):
        k = s.tx.get(t)
        if k is None: k = s.tx[t] = len(s.T); s.T.append(t)
        return k
    def ajoute(s, a, b, j, to, info, S5):
        s.B += REC.pack(a, b, j, to, info, S5); s.par[a].append(s.n); s.par[b].append(s.n); s.n += 1; return s.n - 1
    def lis(s, k):
        """-> (joueur 1, joueur 2, jour, tournoi, info, [[jeux 1, jeux 2]...])"""
        a, b, j, to, info, S5 = REC.unpack_from(s.B, k * TR); return a, b, j, to, info, [[x >> 4, x & 15] for x in S5[:info >> 13]]
def info(g, su, maj, qu, st, gagnant, tour, ind, ns):
    """Tout le reste d'un match en 16 bits : circuit, surface, Grand Chelem, qualifications, statut (F fini, R abandon, W forfait), gagnant, tour, interieur, nombre de sets"""
    return (1 if g == "w" else 0) | "dtg".index(su) << 1 | (8 if maj else 0) | (16 if qu else 0) | "FRW".index(st) << 5 | gagnant << 7 | tour << 8 | (4096 if ind else 0) | ns << 13
def I_g(i): return "w" if i & 1 else "m"
def I_su(i): return (i >> 1) & 3
def I_maj(i): return i >> 3 & 1
def I_qu(i): return i >> 4 & 1
def I_st(i): return "FRW"[i >> 5 & 3]
def I_ga(i): return i >> 7 & 1
def I_to(i): return i >> 8 & 15
def I_in(i): return i >> 12 & 1
def cinq(i): return 1 if i & 25 == 8 else 0      # hommes, Grand Chelem, tableau principal
def sets5(J): return bytes([min(15, a) << 4 | min(15, b) for a, b in J[:5]] + [0] * (5 - len(J[:5])))
M = {"h": None, "F": None, "R": None, "P": None, "D": {}, "MEME": {}, "ok": False, "err": "", "t": 0.0, "src": "", "note": "", "lus": 0, "jour": 0, "vus": {}, "av": {}, "neuf": {}, "ch": set(), "ts": 0.0, "cl": None}
_lk = threading.RLock(); _o = {"kv_get": None, "kv_set": None, "apres": None}
def init(**kw): _o.update(kw)
def _log(*a): print("memoire tennis :", *a)
def _apprend(k, pi=None, pj=None):
    """Fait entrer le match k dans les forces."""
    h = M["h"]; a, b, j, to, i, J = h.lis(k)
    if I_st(i) == "W": return
    D = M["D"]; w = 1 - I_ga(i); M["F"].apprend(I_g(i), a, b, j + J0 - EPO, I_su(i), w, sum(x[0] for x in J), sum(x[1] for x in J), I_st(i) == "R", cinq(i), I_qu(i), D.get(a) if pi is None else pi, D.get(b) if pj is None else pj)
def charge():
    """Lit et rejoue tout (une seule fois). -> True si le calcul peut servir."""
    if M["ok"]: return True
    with _lk:
        if M["ok"]: return True
        if M["err"] and time.time() - M["t"] < 60: return False
        try:
            with open(os.path.join(ICI, "tennis_depart.json"), encoding="utf-8") as f: d = json.load(f)
            h = Histo()
            for i, n, p, g in d["J"]: h.joueur(i, n, p, g)
            for t in d["T"]: h.tournoi(t)
            h.B = bytearray(zlib.decompress(base64.b64decode(d["M"]))); h.n = len(h.B) // TR
            for k in range(h.n): a, b = struct.unpack_from("<HH", h.B, k * TR); h.par[a].append(k); h.par[b].append(k)
            M.update(h=h, F=K.Forces(d["R"]), R=d["R"], P=d.get("P"), D={int(k): v for k, v in d["D"].items()}, MEME=d.get("MEME") or {}, cl=d.get("cl")); M["base"] = h.n; M["bj"] = len(h.ids)
            for k in range(h.n): _apprend(k)
            M["jour"] = REC.unpack_from(h.B, (h.n - 1) * TR)[2]; M["src"] = "depot"; M["ok"] = True; M["err"] = ""; _reprend()
            _log("prete (%s), %d matchs, %d joueurs, a jour jusqu'au %s" % (M["src"], h.n, len(h.ids), jour_iso(M["jour"])))
        except Exception as e: M["err"] = (type(e).__name__ + " " + str(e))[:200]; M["t"] = time.time(); M["ok"] = False; _log("illisible", M["err"])
        return M["ok"]
def _mois(j): return jour_iso(j)[:7]
def _reprend():
    """Les matchs gardes en base, depuis la fin du fichier de depart."""
    if not _o["kv_get"]: return
    m0 = _mois(M["jour"]); L = []; m = m0
    for _ in range(40):
        try: kv = _o["kv_get"]("tennis:m:" + m)
        except Exception as e: _log("base illisible", type(e).__name__); M["relu"] = 0; return
        if kv and isinstance(kv[0], list): L += kv[0]
        a, b = int(m[:4]), int(m[5:]); m = "%04d-%02d" % (a + b // 12, b % 12 + 1)
        if m > (date.today() + timedelta(days=3)).isoformat()[:7]: break
    M["relu"] = 1; n = 0
    for z in sorted((z for z in L if isinstance(z, list) and len(z) >= 17), key=lambda z: (z[2], z[7], z[0])):
        if z[0] not in M["vus"]: _pose(z); n += 1
    if n: M["src"] = "base"; _log("%d matchs repris de la base" % n)
def _pose(z, neuf=False):
    """Une ligne gardee en base -> la liste et les forces. z : [numero ESPN, m|w, jour, tournoi, surface, Grand Chelem, qualif, tour, interieur, statut, joueur 1, joueur 2, gagnant, sets, % du joueur 1 avant le match, points 1, points 2, nom 1, pays 1, nom 2, pays 2]"""
    h = M["h"]; g = z[1]; a = h.joueur(z[10], *(z[17:19] if len(z) > 18 else ("", "")), g=g); b = h.joueur(z[11], *(z[19:21] if len(z) > 20 else ("", "")), g=g); i = info(g, z[4], z[5], z[6], z[9], z[12], z[7], z[8], len(z[13][:5]))
    k = h.ajoute(a, b, z[2], h.tournoi(z[3]), i, sets5(z[13])); M["vus"][z[0]] = k
    if z[14] is not None: h.pc[k] = z[14]
    _apprend(k, z[15], z[16]); M["jour"] = max(M["jour"], z[2]); M["neuf"].setdefault(_mois(z[2]), []).append(z if max(a, b) >= M["bj"] else z[:17])      # noms gardes seulement pour les joueurs que le fichier de depart ne connait pas
    if neuf: M["ch"].add(_mois(z[2])); M["lus"] += 1
    return k
def deja(mid, a=None, b=None, j=None):
    """Ce match est-il deja dans la memoire ? (par son numero, ou meme affiche a 5 jours pres dans le fichier de depart)"""
    if mid in M["vus"]: return True
    h = M["h"]
    if h is None or a not in h.ix or b not in h.ix: return False
    x, y = h.ix[a], h.ix[b]
    for k in reversed(h.par[x]):
        A, B, jj, _t, _i, _s = REC.unpack_from(h.B, k * TR)
        if jj < j - 5: break
        if k < M["base"] and {A, B} == {x, y}: M["vus"][mid] = k; return True
    return False
def apprend(L):
    """L : lignes (voir _pose) de matchs termines, jamais vus, appris dans l'ordre. La chance d'avant match manque ? Elle est calculee ici, juste avant d'apprendre le resultat. -> combien"""
    if not charge(): return 0
    n = 0
    with _lk:
        for z in sorted(L, key=lambda z: (z[2], z[7], z[0])):
            if deja(z[0], z[10], z[11], z[2]): continue
            if z[14] is None: z[14] = round(100 * chance(z[1], z[10], z[11], jour_iso(z[2]), "dtg".index(z[4]), 1 if z[1] == "m" and z[5] and not z[6] else 0, z[15], z[16]), 2)
            _pose(z, True); n += 1
    if n and _o["apres"]: _o["apres"]()
    return n
def sauve(force=False):
    """Garde en base les mois qui ont change (au plus une fois toutes les 25 minutes)."""
    if not M["ch"] or not _o["kv_set"] or (not force and time.time() - M["ts"] < 1500): return 0
    if not M.get("relu"): _reprend_plus_tard(); return 0
    M["ts"] = time.time(); n = 0
    for m in sorted(M["ch"]):
        try: _o["kv_set"]("tennis:m:" + m, M["neuf"].get(m) or []); M["ch"].discard(m); n += 1
        except Exception as e: _log("sauvegarde KO", type(e).__name__, str(e)[:80])
    return n
def _reprend_plus_tard():      # la base etait injoignable au demarrage : on relit avant d'ecrire, pour ne rien effacer
    with _lk: _reprend()
# ------------------------------------------------------------------ ce que la page montre
def jours(d): return date.fromisoformat(d[:10]).toordinal() - EPO
def chance(g, a, b, d, su, bo5, pa, pb):
    """La chance (0 a 1) que a batte b le jour d (AAAA-MM-JJ) ; pa, pb : leurs points au classement."""
    h = M["h"]; t = jours(d); x, y = h.ix.get(a, -1), h.ix.get(b, -1); r = [30., 30.]
    for n, i in enumerate((x, y)):
        if i >= 0 and len(h.par[i]): j = dernier(i, t - J0 + EPO); r[n] = 30. if j is None else min(30., t - J0 + EPO - j)
    return M["F"].chance(g, x, y, t, su, bo5, pa, pb, r[0], r[1])
def dernier(i, avant):
    """Le jour de son dernier match avant ce jour-la (ou None)"""
    h = M["h"]
    for k in reversed(h.par[i]):
        j = REC.unpack_from(h.B, k * TR)[2]
        if j < avant: return j
    return None
def _vue(k, i):
    """Un match vu par le joueur i : date, tournoi, adversaire, gagne ?, score dans son sens, surface, tour, statut"""
    h = M["h"]; a, b, j, to, f, J = h.lis(k); moi = 0 if a == i else 1; L = b if moi == 0 else a; o = {"d": jour_iso(j), "to": h.T[to], "o": h.ids[L], "n": h.nom[L], "p": h.pays[L], "w": 1 if I_ga(f) == moi else 0, "s": [x if moi == 0 else x[::-1] for x in J], "su": "dtg"[I_su(f)], "r": I_to(f)}
    if I_st(f) != "F": o["st"] = I_st(f)
    return o
def derniers(pid, n=5, avant=None):
    """Ses n derniers matchs (le plus recent d'abord), forfaits exclus ; avant : AAAA-MM-JJ"""
    h = M["h"]; i = h.ix.get(pid); out = []
    if i is None: return out
    a = jour_num(avant) if avant else 10 ** 6
    for k in reversed(h.par[i]):
        x = REC.unpack_from(h.B, k * TR)
        if x[2] >= a or I_st(x[4]) == "W": continue
        out.append(_vue(k, i))
        if len(out) >= n: break
    return out
def duel(p, q, avant=None):
    """Leurs matchs l'un contre l'autre, vus par p, le plus recent d'abord"""
    h = M["h"]; i, j = h.ix.get(p), h.ix.get(q)
    if i is None or j is None: return []
    a = jour_num(avant) if avant else 10 ** 6; c = i if len(h.par[i]) <= len(h.par[j]) else j; o = j if c == i else i; L = []
    for k in reversed(h.par[c]):
        x = REC.unpack_from(h.B, k * TR)
        if (x[0] == o or x[1] == o) and x[2] < a and I_st(x[4]) != "W": L.append(_vue(k, i))
    return L
def bilan(pid, depuis, avant=None):
    """{"t": [victoires, defaites], "d": dur, "t_": terre, "g": gazon} depuis une date"""
    h = M["h"]; i = h.ix.get(pid); o = {"n": [0, 0], "d": [0, 0], "t": [0, 0], "g": [0, 0]}
    if i is None: return o
    a = jour_num(avant) if avant else 10 ** 6; z = jour_num(depuis)
    for k in reversed(h.par[i]):
        x = REC.unpack_from(h.B, k * TR)
        if x[2] < z: break
        if x[2] >= a or I_st(x[4]) == "W": continue
        w = 0 if I_ga(x[4]) == (0 if x[0] == i else 1) else 1; o["n"][w] += 1; o["dtg"[I_su(x[4])]][w] += 1
    return o
def serie(pid, avant=None):
    """Sa serie en cours : +3 = trois victoires de suite, -2 = deux defaites"""
    s = 0
    for x in derniers(pid, 25, avant):
        if s and (x["w"] == 1) != (s > 0): break
        s += 1 if x["w"] else -1
    return s
def etat():
    h = M["h"]; return {"ok": M["ok"], "src": M["src"], "nb": h.n if h else 0, "date": jour_iso(M["jour"]) if h else "", "neufs": len(M["vus"]), "joueurs": len(h.ids) if h else 0, "note": M["note"], "err": M["err"]}
