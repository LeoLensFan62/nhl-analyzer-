# -*- coding: utf-8 -*-
"""LIGUE MAGNUS (championnat de France de hockey sur glace).
Meme role que liiga.py : build() donne a la page un objet de la meme forme que la Liiga, le site reutilise tout.
Source : les flux publics du site officiel liguemagnus.com, ceux que sa propre page utilise (programme, classement, feuille d'un match).
On ne va jamais chercher les photos des joueurs (elles sont chez la federation, qui refuse les robots), ni sa page de statistiques individuelles (protegee) :
les chiffres de chaque joueur et de chaque gardien sont donc additionnes ici, feuille de match apres feuille de match.
Les feuilles deja lues sont livrees avec le site (magnus_depart.json), puis gardees en base : chaque match n'est demande qu'une fois."""
import base64, json, math, os, re, threading, time, zlib
from datetime import datetime, timezone, timedelta
import rapide

SITE = (os.environ.get("MAGNUS_BASE") or "https://liguemagnus.com").strip().rstrip("/")      # ne pas toucher (sert aux tests)
AJAX = SITE + "/wp-admin/admin-ajax.php"
UA = {"User-Agent": "Mozilla/5.0 (compatible; HockeyAnalyzer/1.0)", "Accept": "application/json"}
IMG = "https://liguemagnus.com/wp-content/uploads/sites/2/"
ICI = os.path.dirname(os.path.abspath(__file__))
H = {}                 # outils donnes par serveur.py : req, FUSEAU, JOURS, analyse, kv_get, kv_set
# numero du club -> code, ville, surnom, logo
CLUBS = {
    "103": ("AMI", "Amiens", "Gothiques d'Amiens", "2020/04/amiens.png"), "553": ("ANG", "Angers", "Ducs d'Angers", "2020/04/ANGERS250.png"),
    "75": ("ANL", "Anglet", "Hormadi d'Anglet", "2020/04/Anglet-Hormadi-RVB-01-1-300x300.png"), "1671": ("BOR", "Bordeaux", "Boxers de Bordeaux", "2020/03/logo-bordeaux.png"),
    "3409": ("BRI", "Briançon", "Diables Rouges de Briançon", "2020/04/Briancon-1-300x300.png"), "345": ("CER", "Cergy-Pontoise", "Jokers de Cergy-Pontoise", "2020/09/Logo-Jokers-2021-2022-Original_Plan-de-travail-1-300x300.png"),
    "611": ("CHA", "Chamonix", "Pionniers de Chamonix", "2020/04/ChamonixHeader.png"), "366": ("GAP", "Gap", "Rapaces de Gap", "2020/04/Gap250.png"),
    "327": ("GRE", "Grenoble", "Brûleurs de Loups de Grenoble", "2020/04/GrenobleHeader.png"), "3095": ("MAR", "Marseille", "Spartiates de Marseille", "2023/08/640px-MHC_logo_2016-285x300.png"),
    "472": ("NIC", "Nice", "Aigles de Nice", "2020/04/LOGO-seul_Plan-de-travail-1-copie-300x300.png"), "253": ("ROU", "Rouen", "Dragons de Rouen", "2020/04/RouenHeader.png")}
COMPET = {2027: (240, [714])}          # saison -> (competition, phases) : seulement si le site ne repond pas a la question


def init(**kw): H.update(kw)
for _i, _z in CLUBS.items(): rapide.LOGOS_M[_i] = IMG + _z[3]
def saison(d=None):
    d = d or datetime.now(timezone.utc); return d.year + 1 if d.month >= 7 else d.year
def _i(x, d=0):
    try: return int(float(x))
    except (TypeError, ValueError): return d
def _get(action, timeout=30, **p):
    r = H["req"].get(AJAX, params=dict({"action": action}, **p), headers=UA, timeout=timeout); c = getattr(r, "status_code", 0)
    if c != 200: raise Exception("Ligue Magnus HTTP %s (%s)" % (c, action))
    return r.json()
def _liste(j):
    d = j.get("data") if isinstance(j, dict) else None
    if isinstance(d, dict): d = d.get("data")
    return [x for x in d if isinstance(x, dict)] if isinstance(d, list) else []


# ---------------------------------------------------------------- noms, clubs, heures
def _maj1(m):
    t = m.group(0).capitalize(); return "Mc" + t[2:].capitalize() if t.startswith("Mc") and len(t) > 3 else t
def nom_joueur(s):
    """« DI DIO BALSAMO Cédric » -> « Cédric Di Dio Balsamo »"""
    t = str(s or "").split(); i = 0
    while i < len(t) and t[i] == t[i].upper(): i += 1
    if not t: return "?"
    f = " ".join(t[:i]).replace(" - ", "-"); f = re.sub(r"[^\W\d_]+", _maj1, f); p = t[i] if i < len(t) else ""
    return (re.sub(r"[^\W\d_]+", lambda m: m.group(0)[:1].upper() + m.group(0)[1:], p) + " " + f).strip()
_cl = {}
def _club(t):
    """L'equipe d'une ligne du programme -> son numero ; un club inconnu (qui vient de monter) recoit un code tout seul."""
    i = str((t or {}).get("id") or "")
    if i and i not in _cl:
        if i in CLUBS: c, n, s, l = CLUBS[i]; l = "/vig/magnus/%s.webp" % i      # rapide.py : le petit logo, garde ici
        else:
            n = str(t.get("libelle_court") or t.get("libelle_complet") or "?").strip(); n = re.sub(r"[^\W\d_]+", _maj1, n) if n == n.upper() else n; s = str(t.get("libelle_complet") or n); l = ""
            c = re.sub(r"[^A-Z0-9]", "", str(t.get("abreviation") or n).upper())[:4] or "X" + i[-2:]
            while c in {v["c"] for v in _cl.values()} | {v[0] for v in CLUBS.values()}: c = c[:3] + str(len(_cl) % 10)
        _cl[i] = {"c": c, "n": n, "s": s, "l": l}
    return i
def code(i): z = _cl.get(str(i)) or ({"c": CLUBS[str(i)][0]} if str(i) in CLUBS else None); return z["c"] if z else "?"
def _dt(s):
    """« 2026-12-28 20:00 » (heure de Paris) -> date et heure"""
    try: return datetime.fromisoformat(str(s)[:19].replace(" ", "T")).replace(tzinfo=H["FUSEAU"])
    except Exception: return None
def _iso(s):
    try: return datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except Exception: return None
def _auj(): return datetime.now(H["FUSEAU"]).strftime("%Y-%m-%d")


# ---------------------------------------------------------------- le programme
FIN = {"S": "REG", "PRL": "OT", "TAB": "SO"}
def _match(r, gt):
    """Une ligne du programme."""
    h, a = _club(r.get("receveur")), _club(r.get("visiteur")); d = _dt(r.get("date_rencontre")); et = r.get("etat")
    if not h or not a or not d or et == "R": return None          # R : match annule ou reporte (il revient avec sa nouvelle date)
    s = {str(x.get("equipe_id")): _i(x.get("score")) for x in r.get("score") or [] if isinstance(x, dict)}
    m = {"id": r.get("id"), "gt": gt, "jo": r.get("tour"), "t": d.astimezone(timezone.utc).isoformat(), "jour": d.strftime("%Y-%m-%d"), "h": h, "a": a, "dom": code(h), "ext": code(a), "sd": s.get(h, 0), "se": s.get(a, 0),
         "etat": "FINAL" if et == "T" else ("LIVE" if r.get("en_cours") else "FUT"), "fin": FIN.get(r.get("victoire_par"), "REG") if et == "T" else ""}
    if gt == 3: m["lot"], m["tl"] = r.get("lot"), r.get("tour_libelle") or ""; m["req"] = (_i(((r.get("phase") or {}).get("parametrage") or {}).get("nombre_match_par_confrontation"), 7) + 1) // 2
    return m
_ph = {"t": 0.0, "S": None, "d": None}
def phases(S):
    """[(numero, saison reguliere 2 / series 3 / maintien 4)] de la saison (relu toutes les 12 h : les series arrivent en fevrier)."""
    if _ph["S"] == S and _ph["d"] and time.time() - _ph["t"] < 43200: return _ph["d"]
    try:
        c = next((x for x in _liste(_get("get_competition_by_type", id_type=1)) if _i(x.get("saison")) == S or str((x.get("saison") or {}) if isinstance(x.get("saison"), str) else "")[:4] == str(S)), None)
        i = c["id"] if c else COMPET[S][0]
        L = [(x["id"], 2 if "guli" in str(x.get("libelle") or "").lower() else (3 if str(x.get("type_phase")) == "T" else 4)) for x in _liste(_get("get_phases", competition_id=i)) if x.get("id")]
        if not L: raise Exception("aucune phase")
    except Exception as e:
        L = _ph["d"] if _ph["S"] == S and _ph["d"] else [(p, 2) for p in (COMPET.get(S) or (0, []))[1]]; print("Ligue Magnus phases KO", type(e).__name__, str(e)[:80])
        if not L: raise
        _ph.update(t=time.time() - 41400, S=S, d=L); return L      # nouvel essai dans 30 min
    _ph.update(t=time.time(), S=S, d=L); return L
_pg = {"t": 0.0, "S": None, "d": None}; _lkp = threading.Lock()
def programme(S, ttl=3600):
    """Tous les matchs de la saison : {numero: match}, relu toutes les heures (les soirs de match, voir _soir)."""
    if _pg["S"] == S and _pg["d"] is not None and time.time() - _pg["t"] < ttl: return _pg["d"]
    with _lkp:
        if _pg["S"] == S and _pg["d"] is not None and time.time() - _pg["t"] < ttl: return _pg["d"]
        D = {}
        for p, k in phases(S):
            for r in _liste(_get("get_rencontres", 60, phase_id=p, par_page=400)):
                m = _match(r, 2 if k == 2 else 3)
                if m:
                    if k == 4: m["mt"] = 1
                    m["p"] = p; D[str(m["id"])] = m
        if not D: raise Exception("programme vide")
        for i, m in D.items():          # un match deja lu comme termine ne redevient pas « a venir »
            v = (_pg["d"] or {}).get(i) if _pg["S"] == S else None
            if v and v["etat"] == "FINAL" and m["etat"] != "FINAL" and v["jour"] == m["jour"]: D[i] = v
        _pg.update(t=time.time(), S=S, d=D); return D
_so = {"t": 0.0}
def _soir(S, L):
    """Un soir de match : seulement les matchs du jour (une petite demande, 30 s au moins entre deux)."""
    if time.time() - _so["t"] < 30: return
    _so["t"] = time.time(); j = L[0]["jour"]; z = _dt(j + " 12:00").strftime("%z"); z = z[:3] + ":" + z[3:]
    for p in {m["p"] for m in L}:
        for r in _liste(_get("get_rencontres", 20, phase_id=p, par_page=30, date_min=j + "T00:00:00.000" + z, date_max=j + "T23:59:59.000" + z)):
            m = _match(r, 2); v = (_pg["d"] or {}).get(str(r.get("id")))
            if m and v and not (v["etat"] == "FINAL" and m["etat"] != "FINAL"): v.update({k: m[k] for k in ("t", "jour", "sd", "se", "etat", "fin")})


# ---------------------------------------------------------------- une feuille de match
def feuille(d, gid):
    """La reponse du site pour un match -> seulement les faits, en court :
    J joueurs [numero, 0 domicile / 1 exterieur, A D ou G, maillot, nom] ; P [numero, cote, defenseur, buts, passes, tirs, +/-, min de penalite, buts en superiorite, but vainqueur, presences sur un but de son equipe] ;
    K gardiens [numero, cote, tirs recus, buts, secondes, V D ou P] ; B buts [seconde, cote, buteur, [passeurs], EG SUP1 INF1..., cage vide] ; N penalites [seconde, cote, joueur, minutes, motif]."""
    q = lambda x: x.get("id") if isinstance(x, dict) else None
    h, a = str(q(d.get("receveur")) or ""), str(q(d.get("visiteur")) or ""); c = {h: 0, a: 1}; k = lambda e: c.get(str(q(e.get("equipe")) or ""), -1)
    s = {str(x.get("equipe_id")): _i(x.get("score")) for x in d.get("scores") or [] if isinstance(x, dict)}; ck = d.get("chronometre") or {}
    F = {"i": gid, "h": h, "a": a, "sc": [s.get(h, 0), s.get(a, 0)], "et": "FINAL" if d.get("est_terminee") else ("LIVE" if d.get("est_debute") else "FUT"),
         "ck": [_i(ck.get("milisecondes_total")), 1 if ck.get("en_pause") else 0, ck.get("reference_debut"), 1 if d.get("est_en_pause") else 0], "J": [], "P": [], "K": [], "B": [], "N": [], "T": []}      # T : chaque tir [periode, cote, tireur] (pour tirs.py, pas garde avec les feuilles rangees)
    ev = sorted((e for e in d.get("evenements") or [] if isinstance(e, dict)), key=lambda e: _i(e.get("temps"))); R = {}; part = {}; G = {}
    for j in d.get("joueurs") or []:
        i, cc = j.get("id"), c.get(str(j.get("equipe_id")), -1); po = {"GB": "G", "D": "D"}.get((j.get("position") or {}).get("code"), "A")
        if not i or cc < 0: continue
        F["J"].append([i, cc, po, j.get("numero"), nom_joueur(j.get("nom_complet"))]); part[j.get("participant_id")] = i
        if po == "G": G[i] = [i, cc, 0, 0, 0, ""]
        else: R[i] = [i, cc, 1 if po == "D" else 0, 0, 0, 0, 0, 0, 0, 0, 0]
    M = [(q(m.get("personne")), c.get(str(q(m.get("equipe")) or ""), -1), _i(m.get("temps_rentree_secondes")), m.get("temps_sortie_secondes")) for m in d.get("mouvements") or [] if isinstance(m, dict)]
    def cage(cc, t):
        """Le gardien de ce cote a cet instant (None : cage vide)."""
        return next((i for i, x, e, z in M if x == cc and e <= t and (z is None or t <= z)), None) if M else next((g[0] for g in G.values() if g[1] == cc), None)
    fin = max([3600 if F["et"] == "FINAL" else 0] + [_i(e.get("temps")) for e in ev if e.get("type") == "BUT"]); bh, ba = [_i(e.get("temps")) for e in ev if e.get("type") == "BUT" and k(e) == 0], [_i(e.get("temps")) for e in ev if e.get("type") == "BUT" and k(e) == 1]
    n = [0, 0]
    for e in ev:
        t, cc, y = _i(e.get("temps")), k(e), e.get("type")
        if cc < 0: continue
        if y == "BUT":
            b = q(e.get("buteur")); A_ = [x for x in (q(z) for z in e.get("assistants") or []) if x]; su = str((e.get("surnombre") or {}).get("code") or "") if isinstance(e.get("surnombre"), dict) else ""; n[cc] += 1
            g = q(e.get("gardien")) or (cage(1 - cc, t) if not e.get("joueurs_moins_ids") else None)
            F["B"].append([t, cc, b, A_, su, 0 if g else 1]); F["T"].append([min(4, max(0, t - 1) // 1200 + 1), cc, b])
            if b in R: R[b][3] += 1; R[b][5] += 1; R[b][8] += 1 if su[:3] == "SUP" else 0
            for x in A_:
                if x in R: R[x][4] += 1
            if g in G: G[g][2] += 1; G[g][3] += 1
            for x in e.get("joueurs_plus_ids") or []:
                if part.get(x) in R: R[part[x]][10] += 1
            if su[:3] != "SUP":
                for v, L in ((1, e.get("joueurs_plus_ids")), (-1, e.get("joueurs_moins_ids"))):
                    for x in L or []:
                        if part.get(x) in R: R[part[x]][6] += v
        elif y == "TIR":
            x = q(e.get("tireur")); g = q(e.get("gardien")) or cage(1 - cc, t)
            if x in R: R[x][5] += 1
            if g in G: G[g][2] += 1
            F["T"].append([min(4, max(0, t - 1) // 1200 + 1), cc, x])
        elif y == "SANCTION":
            x = q(e.get("joueur")); m_ = _i(e.get("temps_penalite"))
            if not m_: continue
            F["N"].append([t, cc, x, m_, str((e.get("sanction") or {}).get("libelle_court") or (e.get("sanction") or {}).get("libelle") or "")[:40]])
            if x in R: R[x][7] += m_
    if F["et"] == "FINAL":
        eg = len(bh) == len(ba); w = (0 if F["sc"][0] > F["sc"][1] else 1); fin = 3900 if eg and fin < 3900 else fin; v = (bh, ba)[w]
        tv = fin if eg else (v[len((bh, ba)[1 - w])] if len(v) > len((bh, ba)[1 - w]) else fin)          # l'instant du but vainqueur
        if not eg:
            z = next((x for x in F["B"] if x[1] == w and x[0] == tv), None)
            if z and z[2] in R: R[z[2]][9] = 1
        vu = {}
        for i, x, e_, z in sorted(M, key=lambda q_: q_[2]):          # un gardien est parfois note deux fois sur la meme periode
            if i in G: z = fin if z is None else min(_i(z), fin); e_ = max(e_, vu.get(i, 0)); G[i][4] += max(0, z - e_); vu[i] = max(z, vu.get(i, 0))
        if not M:
            for x in (0, 1):
                g = max((g for g in G.values() if g[1] == x), key=lambda g: g[2], default=None)
                if g: g[4] = fin
        for x in (0, 1):
            g = cage(x, max(0, tv - 1)) or next((g[0] for g in sorted(G.values(), key=lambda g: -g[4]) if g[1] == x), None)
            if g in G: G[g][5] = "V" if x == w else ("P" if fin > 3600 else "D")
    F["P"] = list(R.values()); F["K"] = [g for g in G.values() if g[4] or g[2]]; F["n"] = n; F["f"] = "REG" if fin <= 3600 else ("SO" if len(bh) == len(ba) else "OT")
    return F
_det = {}; _lkd = threading.Lock()
def detail(gid, ttl=45):
    """La feuille d'un match (8 Ko), gardee ttl secondes."""
    k = str(gid)
    with _lkd: c = _det.get(k)
    if c and time.time() - c[0] < ttl: return c[1]
    F = feuille(_get("live_rencontre_maj", 25, rencontre_id=k), int(k))
    with _lkd:
        _det[k] = (time.time(), F)
        for v in sorted(_det, key=lambda x: _det[x][0])[:-24]: _det.pop(v)
    return F


# ---------------------------------------------------------------- toutes les feuilles de la saison
_T = {}; _N = {}; _dep = set(); _st = {"ok": False, "S": None, "v": 0, "err": "", "lus": 0, "note": ""}; _lkt = threading.RLock()
def _ouvre(z): return json.loads(zlib.decompress(base64.b64decode(z)).decode("utf-8"))
def ferme(o): return base64.b64encode(zlib.compress(json.dumps(o, separators=(",", ":"), ensure_ascii=False).encode("utf-8"), 9)).decode("ascii")
def _prend(F, j, gt):
    """Range une feuille terminee (en texte : 2 Ko par match) et note qui sont les joueurs."""
    for i, c, p, no, n in F["J"]:
        v = _N.get(str(i))
        if not v or j >= v[4]: _N[str(i)] = [n, no, p, F["a"] if c else F["h"], j]
    _T[str(F["i"])] = json.dumps({"i": F["i"], "j": j, "gt": gt, "h": F["h"], "a": F["a"], "g": F["n"], "sc": F["sc"], "f": F["f"], "P": F["P"], "K": F["K"], "B": F["B"], "N": F["N"]}, separators=(",", ":"), ensure_ascii=False)
def charge():
    """Les feuilles livrees avec le site, puis celles gardees en base (une seule fois)."""
    S = saison()
    if _st["ok"] and _st["S"] == S: return True
    with _lkt:
        if _st["ok"] and _st["S"] == S: return True
        _T.clear(); _N.clear(); _dep.clear()
        def pose(o, depot):
            if o.get("S") != S: return
            for f in o["T"]: _T[str(f["i"])] = json.dumps(f, separators=(",", ":"), ensure_ascii=False); _dep.add(str(f["i"])) if depot else None
            for i, v in o["N"].items():
                if i not in _N or v[4] >= _N[i][4]: _N[i] = v
        try:
            with open(os.path.join(ICI, "magnus_depart.json"), encoding="utf-8") as f: pose(_ouvre(json.load(f)["z"]), True)
        except FileNotFoundError: pass
        except Exception as e: print("magnus_depart.json illisible", type(e).__name__)
        try:
            v = H["kv_get"]("mg:T") if H.get("kv_get") else None
            if v and isinstance(v[0], dict) and v[0].get("S") == S: pose(_ouvre(v[0]["z"]), False)
        except Exception as e: print("Ligue Magnus : copie en base illisible", type(e).__name__, str(e)[:80])
        _st.update(ok=True, S=S, v=_st["v"] + 1); print("Ligue Magnus : %d feuilles de match, %d joueurs" % (len(_T), len(_N))); return True
def _garde():
    if not H.get("kv_set"): return
    with _lkt: o = {"S": _st["S"], "T": [json.loads(t) for i, t in _T.items() if i not in _dep], "N": {i: v for i, v in _N.items()}}
    H["kv_set"]("mg:T", {"S": _st["S"], "n": len(o["T"]), "z": ferme(o)})
def match(gid):
    """La feuille rangee d'un match termine, ou None."""
    t = _T.get(str(gid)); return json.loads(t) if t else None
def manquants():
    D = _pg["d"] if _pg["S"] == saison() else None
    return sorted((m for i, m in (D or {}).items() if m["etat"] == "FINAL" and i not in _T), key=lambda m: m["t"]) if _st["ok"] else []
_lkl = threading.Lock()
def tour(maxi=15, pause=1.0):
    """Le robot : lit les feuilles des matchs termines qui manquent, une par une, sans se presser."""
    if not charge() or not _lkl.acquire(blocking=False): return 0
    n = 0
    try:
        for m in manquants()[:maxi]:
            try: F = detail(m["id"], 20)
            except Exception as e: _st["note"] = "feuille %s : %s" % (m["id"], str(e)[:80]); break
            if F["et"] != "FINAL" or len(F["P"]) < 24:
                if (datetime.now(timezone.utc) - datetime.fromisoformat(m["t"])).days < 3: _st["note"] = "feuille %s pas encore complete" % m["id"]; continue
                if not F["P"]: continue
            with _lkt: _prend(F, m["jour"], m["gt"]); _st["v"] += 1
            n += 1; time.sleep(pause)
        if n: _st["lus"] += n; _st["note"] = ""; _garde(); _lc["t"] = 0.0; _eqd.clear(); _jd.clear()
    finally: _lkl.release()
    return n


# ---------------------------------------------------------------- les totaux de la saison
_tt = {"v": -1, "d": None}
def totaux():
    """{joueur: chiffres de la saison reguliere + ses matchs}. Refait seulement quand une feuille arrive."""
    charge()
    if _tt["v"] == _st["v"]: return _tt["d"]
    with _lkt:
        v = _st["v"]; J = {}; F = sorted((json.loads(t) for t in _T.values()), key=lambda f: (f["j"], f["i"]))
        for f in F:
            r = f["gt"] == 2
            for p in f["P"]:
                x = J.setdefault(str(p[0]), {"gp": 0, "g": 0, "a": 0, "s": 0, "pm": 0, "pim": 0, "pp": 0, "gw": 0, "L": []}); x["L"].append((f["j"], code(f["a"] if p[1] == 0 else f["h"]), p[3], p[4], str(f["i"])))
                if r: x["gp"] += 1; x["g"] += p[3]; x["a"] += p[4]; x["s"] += p[5]; x["pm"] += p[6]; x["pim"] += p[7]; x["pp"] += p[8]; x["gw"] += p[9]
            for k in f["K"]:
                if k[4] <= 0: continue
                x = J.setdefault(str(k[0]), {"gp": 0, "g": 0, "a": 0, "L": [], "K": []}); x.setdefault("K", []).append((f["j"], k[2], k[3], k[4], k[5], str(f["i"]), 1 if r else 0, 1 if len([z for z in f["K"] if z[1] == k[1] and z[4] > 0]) == 1 and not f["g"][1 - k[1]] else 0))
        _tt.update(v=v, d=J); return J
def _gar(i, tous=False):
    """Les chiffres d'un gardien (saison reguliere), ou None s'il n'a pas joue."""
    K = [k for k in (totaux().get(str(i)) or {}).get("K") or [] if k[6] or tous]
    if not K: return None
    n = len(K); s, b, t = sum(k[1] for k in K), sum(k[2] for k in K), sum(k[3] for k in K); D = [k[4] for k in K]; q = K[-5:]; s5, b5 = sum(k[1] for k in q), sum(k[2] for k in q)
    return {"mj": n, "v": D.count("V"), "d": D.count("D"), "dp": D.count("P"), "sa": s, "gc": b, "sec": t, "pa": 100.0 * (s - b) / s if s else None, "ga": 3600.0 * b / t if t else None, "bl": sum(k[7] for k in K), "p5": 100.0 * (s5 - b5) / s5 if s5 else None, "dm": K[-1][0], "der": K[-1][5]}
def gardiens_de(c):
    """Pour le tableau « Les gardiens » (gardiens.py)."""
    L = []; r = lambda v, d: int(v * 10 ** d + 0.5 + 1e-9) / 10 ** d if v is not None else None
    for i, v in list(_N.items()):
        g = _gar(i) if v[2] == "G" and code(v[3]) == c else None
        if g: L.append({"id": i, "n": v[0], "mj": g["mj"], "v": g["v"], "d": g["d"], "dp": g["dp"], "pv": r(100.0 * g["v"] / g["mj"], 1), "pa": r(g["pa"], 1), "ga": r(g["ga"], 2), "bl": g["bl"], "am": r((g["sa"] - g["gc"]) / float(g["mj"]), 1), "p5": r(g["p5"], 1), "dm": g["dm"]})
    return L
def _titulaire(c):
    """Le gardien probable : celui qui a commence le plus de ses 6 derniers matchs, a egalite le dernier vu."""
    V = []
    for f in sorted((json.loads(t) for t in list(_T.values())), key=lambda f: (f["j"], f["i"]))[::-1]:
        s = 0 if code(f["h"]) == c else (1 if code(f["a"]) == c else -1)
        if s < 0: continue
        k = max((k for k in f["K"] if k[1] == s), key=lambda k: k[4], default=None)
        if k: V.append(str(k[0]))
        if len(V) >= 6: break
    V = [i for i in V if code((_N.get(i) or ["", "", "", ""])[3]) == c]
    if not V: return None
    i = max(dict.fromkeys(V), key=lambda x: (V.count(x), -V.index(x))); g = _gar(i, True)
    return {"nom": _N[i][0], "arret": round(g["pa"] / 100.0, 4) if g and g["pa"] is not None else None, "gp": g["mj"] if g else 0, "id": i, "p": min(95, int(round(100.0 * V.count(i) / len(V))))}


# ---------------------------------------------------------------- pour le calcul (kl_memoire.py), le suivi et les pronos (serveur.py)
def pour_memoire():
    """Les matchs de la saison dans la forme que lit la memoire du calcul. Rien n'est demande si le programme n'est pas deja lu."""
    S = saison(); D = _pg["d"] if _pg["S"] == S else None
    if not D: return None
    L = []
    for i, m in D.items():
        gh, ga = m["sd"], m["se"]
        if m["fin"] == "SO": gh, ga = (gh - 1, ga) if gh > ga else (gh, ga - 1)          # le but des tirs au but ne compte pas
        L.append({"id": m["id"], "an": S, "t": m["t"], "jour": m["jour"], "h": m["h"], "a": m["a"], "gh": gh, "ga": ga, "fini": m["etat"] == "FINAL"})
    return {"auj": _auj(), "L": L}
def pour_calcul(g):
    """La feuille d'un match pour la memoire du calcul : lue ici si elle manque encore."""
    f = match(g["id"])
    if f is None: tour(); f = match(g["id"])
    return f
def lit(f):
    """-> [(0 domicile / 1 exterieur, numero, defenseur, buts, passes, tirs, None, nom)]"""
    return [(p[1], p[0], p[2], p[3], p[4], p[5], p[10] if len(p) > 10 else 0, (_N.get(str(p[0])) or ["?"])[0]) for p in (f or {}).get("P") or []]
def resultat(mid):
    """Qui a marque, qui a fait une passe : {joueur: (buts, passes)} ; None tant que le match n'est pas fini et lu."""
    f = match(mid); return {str(p[0]): (p[3], p[4]) for p in f["P"]} if f and f["P"] else None
_memo = {}
def _garde_v(k, f):
    """Refait seulement quand une feuille arrive."""
    z = _memo.get(k)
    if not z or z[0] != _st["v"]: z = _memo[k] = (_st["v"], f())
    return z[1]
def regularite(): return _garde_v("r", _regularite)
def contre(): return _garde_v("c", _contre)
def _regularite():
    """{joueur: {n, h, t, n10, h10}} : dans combien de matchs il a marque, passe, fait 1 point, 2 points (toute la saison)."""
    out = {}
    for i, x in (totaux() or {}).items():
        L = [(z[2], z[3]) for z in x["L"]][::-1]
        if not L or x.get("K"): continue
        h = lambda S_: [sum(1 for g, a in S_ if g > 0), sum(1 for g, a in S_ if a > 0), sum(1 for g, a in S_ if g + a > 0), sum(1 for g, a in S_ if g + a >= 2)]
        out[i] = {"n": len(L), "h": h(L), "t": [sum(g for g, a in L), sum(a for g, a in L), sum(g + a for g, a in L)], "n10": min(10, len(L)), "h10": h(L[:10])}
    return out
def _contre():
    """{joueur: {adversaire: [(AAAAMMJJ, buts, passes)]}} du plus recent au plus ancien."""
    out = {}
    for i, x in (totaux() or {}).items():
        for j, o, g, a, _ in x["L"][::-1]: out.setdefault(i, {}).setdefault(o, []).append((int(j.replace("-", "")), g, a))
    return out
_co = {}
def composition(gid, utc):
    """Les joueurs annonces d'un match qui commence bientot : ({numero: (defenseur, None)} domicile, exterieur), ou None.
    Demandee seulement dans l'heure et quart avant le match (toutes les 5 min), puis plus jamais une fois publiee."""
    deb = _iso(utc); now = time.time(); k = str(gid); c = _co.get(k)
    if deb is None or not (deb - 4500 <= now <= deb + 5 * 3600) or (c and (c[1] or now >= deb or now - c[0] < 290)): return c[1] if c else None
    r = None
    try:
        F = detail(gid, 240); r = tuple({str(j[0]): (1 if j[2] == "D" else 0, None) for j in F["J"] if j[1] == x and j[2] != "G"} for x in (0, 1))
        if min(len(r[0]), len(r[1])) < 15: r = None
        for i, x, p, no, n in F["J"]: _N.setdefault(str(i), [n, no, p, F["a"] if x else F["h"], ""])
    except Exception as e: print("composition Ligue Magnus KO", gid, type(e).__name__, str(e)[:80])
    _co[k] = (now, r)
    for v in [v for v, z in _co.items() if now - z[0] > 86400]: _co.pop(v, None)
    return r
def annonces(gid):
    """Pour la page Compositions : la feuille d'un match qui n'a pas encore commence, ou qui se joue."""
    F = detail(gid, 240)      # J : [numero, cote, A|D|G, maillot, nom]
    return {"etat": F["et"], "J": [{"id": str(i), "cote": c, "n": n, "no": no, "pos": {"A": "F"}.get(p, p)} for i, c, p, no, n in F["J"]]}


# ---------------------------------------------------------------- les buts, pour la page
def _tps(s, per): s -= (per - 1) * 1200; return "%02d:%02d" % (max(0, s) // 60, max(0, s) % 60)
def _nj(i): return (_N.get(str(i)) or [""])[0]
def buts(f, D=None, E=None, noms=None):
    n = lambda i: (noms or {}).get(i) or _nj(i); out = []
    for t, c, b, A_, su, vide in f["B"]:
        per = min(4, max(0, t - 1) // 1200 + 1); z = {"eq": E if c else D, "j": n(b), "id": str(b) if b else None, "a": [n(x) for x in A_], "aid": [str(x) for x in A_], "per": per, "t": _tps(t, per), "str": "pp" if su[:3] == "SUP" else ("sh" if su[:3] == "INF" else "")}
        if vide: z["en"] = 1
        out.append(z)
    return out
def hier(cour, jmin):
    """La derniere journee terminee avant cour : (jour, matchs)."""
    L = [m for m in programme(saison()).values() if m["etat"] == "FINAL" and jmin <= m["jour"] < cour]
    if not L: return "", []
    j = max(m["jour"] for m in L); O = []
    for m in sorted((m for m in L if m["jour"] == j), key=lambda m: m["t"]):
        f = match(m["id"]); O.append({"id": m["id"], "ext": m["ext"], "dom": m["dom"], "se": m["se"], "sd": m["sd"], "etat": "FINAL", "per": 0, "fin": m["fin"], "goals": buts(f, m["dom"], m["ext"]) if f else []})
    return j, O


# ---------------------------------------------------------------- assemblage
TRIO = ("1er trio", "2e trio", "3e trio", "4e trio"); PAIRE = ("1re paire", "2e paire", "3e paire")
def _effectifs():
    """Pour chaque equipe : ses meilleurs joueurs, avec leur rythme de buts et de passes ; son gardien probable."""
    par = {}; J = totaux()
    for i, v in list(_N.items()):
        x = J.get(i)
        if v[2] == "G" or not x or not x["gp"]: continue
        g, a, n = x["g"], x["a"], float(x["gp"]); p = lambda l: round((1 - math.exp(-l)) * 100)
        par.setdefault(code(v[3]), []).append({"nom": v[0], "id": i, "pos": "D" if v[2] == "D" else "F", "pts": g + a, "rg": g / n, "ra": a / n, "rp": (g + a) / n, "but": p(g / n), "passe": p(a / n), "point": p((g + a) / n), "mj": int(n)})
    cl = {}
    for c, L in par.items():
        L.sort(key=lambda z: (-z["pts"], z["mj"], z["nom"])); fa, da = [x for x in L if x["pos"] == "F"], [x for x in L if x["pos"] == "D"]; fw, df = fa[:12], da[:6]
        for i, x in enumerate(fw): x["poste"] = "Att, " + TRIO[min(i // 3, 3)]; x.pop("mj")
        for i, x in enumerate(df): x["poste"] = "Def, " + PAIRE[min(i // 2, 2)]; x.pop("mj")
        cl[c] = {"sk": fw + df, "g": _titulaire(c), "sx": fa[12:] + da[6:]}
    return cl
def _etat_series(L):
    """Series : le numero du match et ou en est la serie (avant le match s'il n'est pas fini, apres s'il l'est)."""
    par = {}
    for m in sorted(L, key=lambda g: g["t"]):
        if m.get("mt"): m["gtl"] = "Maintien"
        elif m.get("lot"): par.setdefault((m["tl"], m["lot"]), []).append(m)
        else: m["gtl"] = "Playoffs"
    for (tl, _), M in par.items():
        v = {}
        for i, m in enumerate(M):
            m["gtl"] = "Playoffs · %smatch %d" % ((tl.lower().replace("quarts", "quart").replace("demi-finales", "demi-finale").replace("demies-finales", "demi-finale") + " · ") if tl else "", i + 1); a, b = m["dom"], m["ext"]
            if m["etat"] == "FINAL": w = a if m["sd"] > m["se"] else b; v[w] = v.get(w, 0) + 1
            va, vb = v.get(a, 0), v.get(b, 0); x = (a, va, vb) if va > vb else (b, vb, va)
            m["gts"] = "%s gagne la série %d-%d" % x if max(va, vb) >= m["req"] else (("Égalité %d-%d" % (va, vb) if va else "") if va == vb else "%s mène %d-%d" % x)
_cls = {"t": 0.0, "d": {}}
def _officiel(S):
    """Les points du classement officiel (un club peut avoir une penalite de points). Vide : on garde notre addition."""
    if time.time() - _cls["t"] < 1800: return _cls["d"]
    try:
        p = next((p for p, k in phases(S) if k == 2), None); j = _get("get_classementsphase", 20, phase_id=p); d = j.get("data") if isinstance(j, dict) else None; L = []
        def cherche(o):
            if isinstance(o, dict):
                if o.get("equipe") and o.get("nombre_point") is not None: L.append(o)
                else: [cherche(v) for v in o.values()]
            elif isinstance(o, list): [cherche(v) for v in o]
        cherche(d); _cls["d"] = {str((x["equipe"] or {}).get("id")): (_i(x.get("nombre_point")), _i(x.get("position"))) for x in L if isinstance(x["equipe"], dict)}
    except Exception as e: print("classement Ligue Magnus KO", type(e).__name__, str(e)[:80])
    _cls["t"] = time.time(); return _cls["d"]
SEM = []          # les matchs plus lointains, sans calcul : [(domicile, exterieur, heure)]
def build():
    S = saison(); charge(); P = programme(S); T = sorted(P.values(), key=lambda g: (g["t"], g["id"])); reg = [m for m in T if m["gt"] == 2]; ser = [m for m in T if m["gt"] == 3]; _etat_series(ser); off = _officiel(S)
    ids = list(dict.fromkeys(i for m in reg for i in (m["h"], m["a"]))); eq = {}; rep = {}; par = {}
    for m in T:
        for i in (m["h"], m["a"]): par.setdefault(i, []).append(m["jour"])
    for i, L in par.items():
        for a_, b_ in zip(L, L[1:]): rep[(i, b_)] = (datetime.fromisoformat(b_) - datetime.fromisoformat(a_)).days
    for i in ids:
        c = code(i); z = _cl[i]; w = {"v": 0, "vp": 0, "d": 0, "dp": 0, "gf": 0, "ga": 0, "H": [0, 0, 0], "A": [0, 0, 0]}
        for m in reg:
            if m["etat"] != "FINAL" or i not in (m["h"], m["a"]): continue
            dom = m["h"] == i; p, q = (m["sd"], m["se"]) if dom else (m["se"], m["sd"]); x = m["fin"] != "REG"; w["gf"] += p; w["ga"] += q; b = w["H" if dom else "A"]; b[0] += 1; b[1] += p; b[2] += q
            w[("vp" if x else "v") if p > q else ("dp" if x else "d")] += 1
        gp = w["v"] + w["vp"] + w["d"] + w["dp"]; last = []; l10 = [0, 0, 0]
        for m in [m for m in T if m["etat"] == "FINAL" and i in (m["h"], m["a"])][-10:]:
            p, q = (m["sd"], m["se"]) if m["h"] == i else (m["se"], m["sd"]); l10[0 if p > q else (2 if m["fin"] != "REG" else 1)] += 1; last.append({"win": p > q, "ts": p, "os": q, "opp": m["ext"] if m["h"] == i else m["dom"]})
        k = 0
        for x in reversed(last):
            if x["win"] != last[-1]["win"]: break
            k += 1
        o = off.get(i); ad = 3 * w["v"] + 2 * w["vp"] + w["dp"]; pts = o[0] if o and abs(o[0] - ad) <= 12 and gp else ad
        eq[c] = {"id": i, "nom": z["n"], "sn": z["s"], "ville": "", "logo": z["l"], "conf": "", "div": "", "gp": gp, "v": w["v"] + w["vp"], "d": w["d"], "dp": w["dp"], "pts": pts, "gf": w["gf"], "ga": w["ga"], "bpm": w["gf"] / gp if gp else 0, "bcm": w["ga"] / gp if gp else 0,
                 "l10v": l10[0], "l10d": l10[1], "l10dp": l10[2], "serie": (("V" if last[-1]["win"] else "D") + str(k)) if last else "", "last5": last[-5:][::-1], "vreg": w["v"], "vp": w["vp"], "arena": None, "coach": None,
                 "hgp": w["H"][0] or None, "hgf": w["H"][1], "hga": w["H"][2], "agp": w["A"][0] or None, "agf": w["A"][1], "aga": w["A"][2]}
    cl = _effectifs()
    for c in eq: cl.setdefault(c, {"sk": [], "g": None})
    auj = _auj(); J = {}
    for m in T: J.setdefault(m["jour"], []).append(m)
    def ana(m, avec):
        d = datetime.fromisoformat(m["t"]).astimezone(H["FUSEAU"]); ex = {"id": m["id"], "utc": m["t"], "night": m["jour"]}
        if m["gt"] == 3: ex["gt"], ex["gtl"] = 3, m.get("gtl") or "Playoffs"; ex.update({"gts": m["gts"]} if m.get("gts") else {})
        if avec: ex["jour"] = H["JOURS"][d.weekday()] + " " + d.strftime("%d/%m")
        return H["analyse"](m["dom"], m["ext"], d.strftime("%H:%M"), eq, cl, ex, {"rd": rep.get((m["h"], m["jour"])), "re": rep.get((m["a"], m["jour"]))})
    ok = lambda m: m["dom"] in eq and m["ext"] in eq; suite = sorted(x for x in J if x > auj)
    an = [ana(m, False) for m in J.get(auj, []) if ok(m)]; av = [{"date": j, "games": [ana(m, True) for m in J[j] if ok(m)]} for j in suite[:2]]
    SEM[:] = [(m["dom"], m["ext"], m["t"]) for j in suite[2:12] for m in J[j] if ok(m)]
    live_ = [dict({"id": m["id"], "ext": m["ext"], "dom": m["dom"], "se": m["se"], "sd": m["sd"], "etat": m["etat"], "per": 0, "clock": "", "goals": []}, **({"gt": 3, "gtl": m.get("gtl") or "Playoffs", "gts": m.get("gts") or ""} if m["gt"] == 3 else {})) for m in J.get(auj, [])]
    X = [(i, v, _N[i]) for i, v in totaux().items() if i in _N and _N[i][2] != "G" and v["gp"]]
    def tete(f, plus=None):
        O = []
        for i, v, n in sorted(X, key=lambda z: (-f(z[1]), -z[1]["g"], z[1]["gp"], z[2][0]))[:10]:
            p, _, q = n[0].partition(" "); O.append(dict({"prenom": p if q else "", "nom": q or p, "eq": code(n[3]), "val": f(v), "photo": "", "id": i}, **({"b": v["g"], "a": v["a"]} if plus else {})))
        return O
    ens = bool(ser) and all(m["etat"] == "FINAL" for m in reg)
    return {"night": auj, "saison": ("Playoffs %d-%d" if ens else "Saison reguliere %d-%d") % (S - 1, S), "S": S, "eq": eq, "an": an, "av": av, "live": live_, "but": tete(lambda v: v["g"]), "pas": tete(lambda v: v["a"]), "poi": tete(lambda v: v["g"] + v["a"], 1), "maj": datetime.now(H["FUSEAU"]).strftime("%H:%M")}
_lc = {"t": 0.0, "d": None, "fail": 0.0, "err": ""}; _lk_c = threading.Lock()
def perime(): _lc["t"] = 0.0
def cached():
    c = _lc
    if c["d"] is not None and time.time() - c["t"] < 300: return c["d"]
    if c["d"] is None and time.time() - c["fail"] < 20: return None
    if rapide.en_visite():          # un visiteur n'attend pas : la suite se lit a cote
        rapide.a_cote("donnees magnus", cached, 0 if c["d"] is not None else 5); return c["d"]
    if not _lk_c.acquire(blocking=(c["d"] is None)): return c["d"]
    try:
        if c["d"] is not None and time.time() - c["t"] < 300: return c["d"]
        try: c["d"] = build(); c["t"] = time.time(); c["err"] = ""
        except Exception as e:
            print("Ligue Magnus KO:", type(e).__name__, str(e)[:160]); c["fail"] = time.time(); c["err"] = (type(e).__name__ + ": " + str(e))[:200]
            if c["d"] is not None: c["t"] = time.time() - 240
        return c["d"]
    finally: _lk_c.release()


# ---------------------------------------------------------------- le direct
_lv = {"t": 0.0, "d": None}; _lk_lv = threading.Lock(); TTL_DIRECT = 10; TTL_FEUILLE = 45      # pendant un match : la liste toutes les 30 s, chaque feuille toutes les 45 s (tout de suite si le score bouge)
def _lv_ttl(): return TTL_DIRECT if any(m.get("etat") == "LIVE" for m in (_lv["d"] or [])) else 25
def _chrono(F, prol=300):
    """(periode, temps restant, pause entre deux periodes) d'apres le chronometre officiel. prol : duree d'une prolongation (20 min en series)."""
    ms, pause, ref, inter = F["ck"]; r = _iso(ref); s = ms / 1000.0 if pause or r is None else max(0.0, time.time() - r); s = min(s, 3600.0 + (prol if prol == 300 else 12000)); per = min(4, int(max(0.0, s - 0.5) // 1200) + 1)
    fin = 1200 * per if per < 4 else 3600 + prol * (int(max(0.0, s - 3600.5) // prol) + 1); rest = int(max(0, fin - s)); return per, "%02d:%02d" % (rest // 60, rest % 60), bool(pause and rest <= 1)
def live():
    """Les scores du jour. Rien n'est demande tant qu'aucun match n'a commence."""
    if _lv["d"] is not None and time.time() - _lv["t"] < _lv_ttl(): return _lv["d"]
    if rapide.en_visite() and (_lv["d"] is not None or _lc["d"] is not None):
        rapide.a_cote("direct magnus", live, 0.7 if time.time() - _lv["t"] > 60 else 0); return _lv["d"] if _lv["d"] is not None else _lc["d"].get("live")
    with _lk_lv:
        if _lv["d"] is not None and time.time() - _lv["t"] < _lv_ttl(): return _lv["d"]
        L = cached()
        if not L: return None
        S = saison(); P = _pg["d"] or {}; M = [P[str(m["id"])] for m in L["live"] if str(m["id"]) in P]; now = time.time(); en = [m for m in M if m["etat"] != "FINAL" and _iso(m["t"]) - 300 <= now <= _iso(m["t"]) + 6 * 3600]
        if en:
            try: _soir(S, en)
            except Exception as e: print("direct Ligue Magnus KO", type(e).__name__, str(e)[:80])
        out = []
        for b in L["live"]:
            m = P.get(str(b["id"])); r = dict(b, goals=[])
            if m:
                r.update(sd=m["sd"], se=m["se"], etat=m["etat"]); f = match(m["id"]) if m["etat"] == "FINAL" else None
                if f: r["goals"] = buts(f, m["dom"], m["ext"]); r["fin"] = m["fin"]; r["per"] = 3 if m["fin"] == "REG" else 4
                elif m["etat"] != "FUT" or now >= _iso(m["t"]) - 60:
                    c = _det.get(str(m["id"])); bouge = bool(c) and c[1]["sc"] != [m["sd"], m["se"]] and now - c[0] > 12
                    try:
                        F = detail(m["id"], 12 if bouge or m["etat"] == "FINAL" else TTL_FEUILLE); noms = {j[0]: j[4] for j in F["J"]}
                        if F["et"] == "FINAL" and m["etat"] != "FINAL": m.update(etat="FINAL", sd=F["sc"][0], se=F["sc"][1], fin=F["f"])
                        elif F["et"] == "LIVE" and m["etat"] == "FUT": m["etat"] = "LIVE"
                        if m["etat"] != "FINAL": m["sd"], m["se"] = max(m["sd"], F["sc"][0]), max(m["se"], F["sc"][1]); m["sd"], m["se"] = (F["sc"] if F["et"] != "FUT" and now - _det[str(m["id"])][0] < 5 else (m["sd"], m["se"]))
                        r.update(sd=m["sd"], se=m["se"], etat=m["etat"], goals=buts(F, m["dom"], m["ext"], noms))
                        if m["etat"] == "LIVE":
                            r["per"], r["clock"], x = _chrono(F, 1200 if m["gt"] == 3 else 300)
                            if x: r["inter"] = 1
                        elif m["etat"] == "FINAL": r["per"] = 3 if F["f"] == "REG" else 4; r["fin"] = m["fin"]
                    except Exception as e: print("feuille Ligue Magnus KO", m["id"], type(e).__name__, str(e)[:80])
            out.append(r)
        _lv["d"], _lv["t"] = out, time.time()
    if manquants(): rapide.a_cote("feuilles magnus", tour)
    return _lv["d"]


# ---------------------------------------------------------------- une equipe, un joueur
_eqd = {}; _jd = {}
def _logo(c): return next((z["l"] for z in _cl.values() if z["c"] == c), "")
def equipe(c):
    """Les 10 derniers matchs d'une equipe : score, tirs, buts, penalites."""
    z = _eqd.get(c)
    if z and time.time() - z[0] < 300: return z[1]
    L = cached()
    if not L or c not in L["eq"]: return None
    rows = []
    for m in [m for m in sorted(programme(saison()).values(), key=lambda m: m["t"]) if m["etat"] == "FINAL" and c in (m["dom"], m["ext"])][-10:]:
        dom = m["dom"] == c; p, q = (m["sd"], m["se"]) if dom else (m["se"], m["sd"]); f = match(m["id"]); x = 0 if dom else 1
        r = {"date": m["jour"], "opp": m["ext"] if dom else m["dom"], "home": dom, "tS": p, "oS": q, "win": p > q, "fin": m["fin"] != "REG", "goals": [], "pens": [], "shots": None, "pp": None, "det": False, "dsrc": "Ligue Magnus", "gt": m["gt"]}
        if f:
            t = [sum(g[2] for g in f["K"] if g[1] == y) for y in (1, 0)]; b = [sum(1 for g in f["B"] if g[1] == y and g[4][:3] == "SUP") for y in (0, 1)]
            r.update(det=True, goals=buts(f, m["dom"], m["ext"]), shots={"t": t[x], "o": t[1 - x]}, pp={"t": b[x], "o": b[1 - x], "c": None}, pens=[{"eq": m["ext"] if n[1] else m["dom"], "j": _nj(n[2]), "type": n[4].lower(), "min": n[3], "per": min(4, max(0, n[0] - 1) // 1200 + 1), "t": _tps(n[0], min(4, max(0, n[0] - 1) // 1200 + 1))} for n in f["N"]])
        rows.append(r)
    rows.reverse(); _eqd[c] = (time.time(), rows); return rows
def joueurs():
    """Tous les joueurs vus cette saison, pour la recherche et les fiches."""
    L = cached()
    if not L: return None
    return sorted(({"id": i, "n": v[0], "t": code(v[3]), "no": v[1], "pos": "F" if v[2] == "A" else v[2], "ph": ""} for i, v in list(_N.items()) if code(v[3]) in L["eq"]), key=lambda x: x["n"])
def joueur(pid):
    """La fiche d'un joueur ou d'un gardien."""
    pid = str(pid); z = _jd.get(pid)
    if z and time.time() - z[0] < 900: return z[1]
    L = cached(); v = _N.get(pid)
    if not L or not v: return None
    c = code(v[3]); e = L["eq"].get(c) or {}; x = totaux().get(pid) or {}; P = _pg["d"] or {}; S_ = lambda i, t, w: {"id": i, "t": t, "v": w}
    F = {"id": pid, "n": v[0], "t": c, "teamn": e.get("nom") or c, "teamlogo": e.get("logo") or "", "no": v[1], "pos": "F" if v[2] == "A" else v[2], "ph": "", "c": "", "flag": "", "age": None, "bd": None, "cm": None, "kg": None, "stick": "", "nk": None, "clubs": [], "g": x.get("g") or 0, "a": x.get("a") or 0, "stats": [], "games": []}
    def ligne(j, i, **k):
        m = P.get(i); f = None if m else match(i)
        if not m and not f: return
        h = (v[3] == m["h"]) if m else (v[3] == f["h"]); f = f or match(i); me = next((0 if y[1] == 0 else 1 for y in f["P"] + f["K"] if str(y[0]) == pid), 0); s = f["sc"]; p, q = s[me], s[1 - me]
        F["games"].append(dict({"d": j, "o": code(f["a"] if me == 0 else f["h"]), "h": me == 0, "res": "V" if p > q else "D", "fin": "" if f["f"] == "REG" else f["f"], "sc": "%d-%d" % (p, q), "g": 0, "a": 0, "p": 0, "s": None, "toi": ""}, **k))
    if v[2] == "G":
        g = _gar(pid)
        if g: F["stats"] = [S_("gp", "Matchs", g["mj"]), S_("w", "Victoires", g["v"]), S_("l", "Défaites", g["d"] + g["dp"]), S_("sv_pct", "% d'arrêts", round(g["pa"] / 100.0, 4) if g["pa"] is not None else None), S_("gaa", "Buts encaissés par match", round(g["ga"], 2) if g["ga"] is not None else None), S_("so", "Blanchissages", g["bl"]), S_("sv", "Arrêts", g["sa"] - g["gc"]), S_("ga", "Buts encaissés", g["gc"])]
        for k in (x.get("K") or [])[-10:]: ligne(k[0], k[5], toi="%d:%02d" % (k[3] // 60, k[3] % 60), ar=k[1] - k[2], ti=k[1])
    else:
        if x.get("gp"): F["stats"] = [S_("gp", "Matchs", x["gp"]), S_("g", "Buts", x["g"]), S_("a", "Passes", x["a"]), S_("pts", "Points", x["g"] + x["a"]), S_("pm", "Différence +/-", x["pm"]), S_("pim", "Minutes de pénalité", x["pim"]), S_("shots", "Tirs", x["s"]), S_("ppg", "Buts en supériorité", x["pp"]), S_("gw", "Buts vainqueurs", x["gw"])]
        for j, _o, b, a, i in (x.get("L") or [])[-10:]:
            f = match(i); t = next((y[5] for y in f["P"] if str(y[0]) == pid), None) if f else None; ligne(j, i, g=b, a=a, p=b + a, s=t)
    F["games"].reverse(); _jd[pid] = (time.time(), F)
    if len(_jd) > 300: _jd.clear()
    return F
def tops_club(c, k):
    """Les meilleurs d'une equipe : [(numero, nom, total, matchs)], k : b buts, a passes, p points."""
    J = totaux() or {}; f = {"b": lambda x: x["g"], "a": lambda x: x["a"]}.get(k, lambda x: x["g"] + x["a"])
    return [(i, v[0], f(J[i]), J[i]["gp"]) for i, v in list(_N.items()) if v[2] != "G" and code(v[3]) == c and i in J and J[i]["gp"]]
def etat():
    """Pour le diagnostic."""
    return {"feuilles": len(_T), "joueurs": len(_N), "manquantes": len(manquants()), "lues": _st["lus"], "note": _st["note"], "err": _lc["err"]}
