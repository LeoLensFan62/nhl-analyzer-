# -*- coding: utf-8 -*-
"""NBA : les donnees (programme, scores en direct, classement, effectifs, blesses, fiches), lues chez ESPN.
Meme role que liiga.py : build() donne a la page un objet de la meme forme que la KHL et la Liiga.
Le calcul des chances est dans nba_calcul.py (memoire) et nba_match.py (analyse d'un match) ; la memoire est tenue a jour par nba_memoire.py."""
import json, threading, time
from datetime import date, datetime, timedelta, timezone
try:
    from zoneinfo import ZoneInfo
    ET = ZoneInfo("America/New_York")
except Exception:
    ET = timezone(timedelta(hours=-5))
import rapide
BASE = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/"
CLAS = "https://site.api.espn.com/apis/v2/sports/basketball/nba/standings"
UA = {"User-Agent": "Mozilla/5.0 (compatible; HockeyAnalyzer/1.0)", "Accept": "application/json"}
PHOTO = "https://a.espncdn.com/i/headshots/nba/players/full/%s.png"
LOGO = "https://a.espncdn.com/combiner/i?img=/i/teamlogos/nba/500/%s.png&w=240&h=240"
# numero ESPN : (code, ville, surnom, conference, division)
EQUIPES = {
    "1": ("ATL", "Atlanta", "Hawks", "East", "Sud-Est"), "2": ("BOS", "Boston", "Celtics", "East", "Atlantique"), "17": ("BKN", "Brooklyn", "Nets", "East", "Atlantique"),
    "30": ("CHA", "Charlotte", "Hornets", "East", "Sud-Est"), "4": ("CHI", "Chicago", "Bulls", "East", "Centrale"), "5": ("CLE", "Cleveland", "Cavaliers", "East", "Centrale"),
    "6": ("DAL", "Dallas", "Mavericks", "West", "Sud-Ouest"), "7": ("DEN", "Denver", "Nuggets", "West", "Nord-Ouest"), "8": ("DET", "Detroit", "Pistons", "East", "Centrale"),
    "9": ("GS", "Golden State", "Warriors", "West", "Pacifique"), "10": ("HOU", "Houston", "Rockets", "West", "Sud-Ouest"), "11": ("IND", "Indiana", "Pacers", "East", "Centrale"),
    "12": ("LAC", "Los Angeles", "Clippers", "West", "Pacifique"), "13": ("LAL", "Los Angeles", "Lakers", "West", "Pacifique"), "29": ("MEM", "Memphis", "Grizzlies", "West", "Sud-Ouest"),
    "14": ("MIA", "Miami", "Heat", "East", "Sud-Est"), "15": ("MIL", "Milwaukee", "Bucks", "East", "Centrale"), "16": ("MIN", "Minnesota", "Timberwolves", "West", "Nord-Ouest"),
    "3": ("NO", "New Orleans", "Pelicans", "West", "Sud-Ouest"), "18": ("NY", "New York", "Knicks", "East", "Atlantique"), "25": ("OKC", "Oklahoma City", "Thunder", "West", "Nord-Ouest"),
    "19": ("ORL", "Orlando", "Magic", "East", "Sud-Est"), "20": ("PHI", "Philadelphia", "76ers", "East", "Atlantique"), "21": ("PHX", "Phoenix", "Suns", "West", "Pacifique"),
    "22": ("POR", "Portland", "Trail Blazers", "West", "Nord-Ouest"), "23": ("SAC", "Sacramento", "Kings", "West", "Pacifique"), "24": ("SA", "San Antonio", "Spurs", "West", "Sud-Ouest"),
    "28": ("TOR", "Toronto", "Raptors", "East", "Atlantique"), "26": ("UTAH", "Utah", "Jazz", "West", "Nord-Ouest"), "27": ("WSH", "Washington", "Wizards", "East", "Sud-Est")}
CODE = {i: v[0] for i, v in EQUIPES.items()}
NUM = {v[0]: i for i, v in EQUIPES.items()}
NOM = {v[0]: v[1] + " " + v[2] for v in EQUIPES.values()}
SURNOM = {v[0]: v[2] for v in EQUIPES.values()}
H = {}
def init(**kw): H.update(kw)
_req = None
def _http():
    global _req
    if _req is None:
        import requests
        _req = H.get("req") or requests
    return _req
_ca = {}
_lk = {}
_lkg = threading.Lock()
def lit(url, ttl, timeout=20, lecteur=None):
    """Une page ESPN gardee ttl secondes. En cas d'echec : la derniere bonne copie. lecteur : ne garde que l'utile."""
    c = _ca.get(url)
    if c and time.time() - c[0] < ttl: return c[1]
    with _lkg: k = _lk.setdefault(url, threading.Lock())
    with k:
        c = _ca.get(url)
        if c and time.time() - c[0] < ttl: return c[1]
        try:
            r = _http().get(url, headers=UA, timeout=timeout)
            if r.status_code != 200: raise RuntimeError("HTTP %s" % r.status_code)
            d = lecteur(r.text) if lecteur else r.json()
        except Exception as e:
            if c:
                _ca[url] = (time.time() - max(0, ttl - 30), c[1]); print("NBA : copie gardee", url[len(BASE):][:50] if url.startswith(BASE) else url[-40:], type(e).__name__, str(e)[:80]); return c[1]
            raise
        _ca[url] = (time.time(), d)
        if len(_ca) > 120:
            for u in sorted(_ca, key=lambda u: _ca[u][0])[:40]: _ca.pop(u, None); _lk.pop(u, None)
        return d
def _n(v, d=0.0):
    try: return float(v)
    except Exception: return d
def _i(v): return int(_n(v))
# ------------------------------------------------------------------ la journee NBA
def nuit(now=None):
    """La soiree affichee, a la date americaine : celle de la nuit passee jusqu'a 4 h a New York (10 h a Paris), comme pour la NHL ; tous ses matchs sont finis depuis longtemps."""
    n = (now or datetime.now(timezone.utc)).astimezone(ET)
    return (n - timedelta(hours=4)).strftime("%Y-%m-%d")
def saison(j): return int(j[:4]) + (1 if int(j[5:7]) >= 8 else 0)
def _dt(t):
    try: return datetime.fromisoformat(str(t).replace("Z", "+00:00"))
    except Exception: return None
TOURS = (("1st round", "1er tour"), ("semifinal", "Demi-finales de conférence"), ("conference final", "Finales de conférence"), ("nba finals", "Finales NBA"), ("play-in", "Play-in"))
def _match(e):
    c = (e.get("competitions") or [{}])[0]; T = {x.get("homeAway"): x for x in c.get("competitors") or []}; h, a = T.get("home"), T.get("away")
    if not h or not a: return None
    dom, ext = CODE.get(str((h.get("team") or {}).get("id"))), CODE.get(str((a.get("team") or {}).get("id")))
    if not dom or not ext: return None      # match des etoiles, equipes invitees
    s = e.get("status") or c.get("status") or {}; ty = s.get("type") or {}; nm = str(ty.get("name") or "")
    etat = "FINAL" if ty.get("completed") else ("LIVE" if ty.get("state") == "in" else "FUT")
    if any(z in nm for z in ("POSTPONED", "CANCELED", "SUSPENDED", "FORFEIT")): etat = "PPD"
    sai = e.get("season") or {}; ts = _i(sai.get("type")); note = " ".join(str(n.get("headline") or "") for n in c.get("notes") or [])
    d = _dt(e.get("date")); per = _i(s.get("period")); lq = [[_i(q.get("value")) for q in t.get("linescores") or []] for t in (a, h)]
    m = {"id": str(e.get("id")), "utc": d.astimezone(timezone.utc).isoformat() if d else "", "dom": dom, "ext": ext, "sd": _i(h.get("score")), "se": _i(a.get("score")), "etat": etat, "per": per,
         "clock": str(s.get("displayClock") or ""), "mi": 1 if nm == "STATUS_HALFTIME" else 0, "lq": lq, "ty": ts, "an": _i(sai.get("year")), "neutre": 1 if c.get("neutralSite") else 0, "note": note, "tbd": 0 if c.get("timeValid", True) else 1}
    if ts == 1: m["gt"] = 1
    elif ts in (3, 5):
        m["gt"] = 3; b = note.lower(); m["gtl"] = next((v for k, v in TOURS if k in b), "Play-in" if ts == 5 else "Playoffs"); sr = c.get("series") or {}
        if sr.get("summary") and ts == 3:
            w = {str(x.get("id")): _i(x.get("wins")) for x in sr.get("competitors") or []}; m["gts"] = "%s %d - %d %s" % (ext, w.get(NUM[ext], 0), w.get(NUM[dom], 0), dom)
    o = next((x for x in c.get("odds") or [] if isinstance(x, dict)), None)
    if o: m["cote"] = [o.get("spread"), o.get("overUnder")]
    return m
_cot = {"d": None, "t": 0.0}
def cote_avant(m):
    """La cote d'avant-match (ecart et total annonces par ESPN) disparait au coup d'envoi : on garde la derniere vue, pour que le % affiche ne change pas une fois le match commence."""
    if _cot["d"] is None:
        try: kv = H["kv_get"]("nba:cot") if H.get("kv_get") else None; _cot["d"] = {k: v for k, v in ((kv[0] if kv else None) or {}).items() if isinstance(v, list) and len(v) == 3}
        except Exception as e: print("NBA cotes en base illisibles", type(e).__name__); return m
    D = _cot["d"]; v = m.get("cote")
    if m["etat"] == "FUT":
        if v and v[0] is not None and v[1] and (D.get(m["id"]) or [])[:2] != v:
            D[m["id"]] = [v[0], v[1], m["night"]]
            for k in [k for k, x in D.items() if x[2] < min(m["night"], nuit()) and (date.fromisoformat(nuit()) - date.fromisoformat(x[2])).days > 3]: del D[k]
            _cot["ch"] = 1
        elif not v and m["id"] in D: m["cote"] = D[m["id"]][:2]
    else:      # match commence ou fini : jamais une cote du direct
        m.pop("cote", None)
        if m["id"] in D: m["cote"] = D[m["id"]][:2]
    return m
def _cotes_garde():
    if _cot.get("ch") and time.time() - _cot["t"] > 600 and H.get("kv_set"):
        _cot["ch"] = 0; _cot["t"] = time.time()
        try: H["kv_set"]("nba:cot", _cot["d"])
        except Exception as e: print("NBA cotes : sauvegarde KO", type(e).__name__)
def _lit_jour(t):
    L = []
    for e in (json.loads(t).get("events") or []):
        try: m = _match(e)
        except Exception as ex: print("NBA match illisible", e.get("id"), type(ex).__name__, ex); m = None
        if m: L.append(m)
    L.sort(key=lambda m: (m["utc"], m["id"])); return L
def jour(j, ttl=60):
    """Les matchs d'une date americaine (AAAA-MM-JJ)."""
    return [dict(m, night=j) for m in lit(BASE + "scoreboard?dates=" + j.replace("-", ""), ttl, lecteur=_lit_jour)]
# ------------------------------------------------------------------ une feuille de match
def _int2(v):
    try: a, b = str(v).split("-"); return int(a), int(b)
    except Exception: return 0, 0
def _lit_feuille(t):
    """Ne lit que la partie « boxscore » (8 fois plus rapide que toute la page). -> {code: {"j": [joueurs], "t": equipe}}"""
    i = t.find('"boxscore":')
    if i < 0: return {}
    b, _ = json.JSONDecoder().raw_decode(t, i + 11); out = {}
    for T in b.get("players") or []:
        c = CODE.get(str((T.get("team") or {}).get("id"))); S = (T.get("statistics") or [{}])[0]; K_ = S.get("names") or S.get("labels") or []; J = []
        if not c: continue
        for p in S.get("athletes") or []:
            a = p.get("athlete") or {}; v = dict(zip(K_, p.get("stats") or [])); po = (a.get("position") or {}).get("abbreviation") or "F"; mi = _i(v.get("MIN"))
            if p.get("didNotPlay") or not v or (mi == 0 and not any(_i(v.get(k)) for k in ("PTS", "REB", "AST", "PF", "STL", "BLK", "TO")) and _int2(v.get("FG"))[1] == 0):
                J.append([str(a.get("id")), a.get("displayName") or "", po, 0, str(p.get("reason") or "")[:60]]); continue
            f, f3, fl = _int2(v.get("FG")), _int2(v.get("3PT")), _int2(v.get("FT"))
            J.append([str(a.get("id")), a.get("displayName") or "", po, 2 if p.get("starter") else 1, mi, _i(v.get("PTS")), _i(v.get("REB")), _i(v.get("AST")), f3[0], f3[1], f[0], f[1], fl[0], fl[1], _i(v.get("STL")), _i(v.get("BLK")), _i(v.get("TO")), _i(v.get("PF"))])
        out[c] = {"j": J}
    for T in b.get("teams") or []:
        c = CODE.get(str((T.get("team") or {}).get("id"))); v = {x.get("name"): x.get("displayValue") for x in T.get("statistics") or []}
        if c in out:
            f, f3, fl = (_int2(v.get(k)) for k in ("fieldGoalsMade-fieldGoalsAttempted", "threePointFieldGoalsMade-threePointFieldGoalsAttempted", "freeThrowsMade-freeThrowsAttempted"))
            out[c]["t"] = [f[0], f[1], f3[0], f3[1], fl[0], fl[1], _i(v.get("offensiveRebounds")), _i(v.get("totalRebounds")), _i(v.get("assists")), _i(v.get("totalTurnovers", v.get("turnovers")))]
    return out
def feuille(mid, ttl=86400): return lit(BASE + "summary?event=" + str(mid), ttl, 25, _lit_feuille)
def fiche_match(m, ttl=86400):
    """Un match termine, au format que la memoire sait apprendre (nba_calcul.Memoire.apprend). None si la feuille est vide."""
    F = feuille(m["id"], ttl); h, a = F.get(m["dom"]), F.get(m["ext"])
    if not h or not a or sum(1 for p in h["j"] if p[3]) < 5 or sum(1 for p in a["j"] if p[3]) < 5: return None
    return {"id": m["id"], "an": m["an"], "jour": m["night"], "h": NUM[m["dom"]], "a": NUM[m["ext"]], "hs": m["sd"], "as": m["se"], "ot": max(0, m["per"] - 4), "neutre": m["neutre"], "ht": h.get("t"), "at": a.get("t"), "hj": h["j"], "aj": a["j"]}
# ------------------------------------------------------------------ blesses, effectifs, classement
STATUT = {"Out": "Absent", "Day-To-Day": "Incertain", "Suspension": "Suspendu", "Doubtful": "Très incertain", "Questionable": "Incertain", "Probable": "Devrait jouer"}
LIEU = {"ankle": "cheville", "knee": "genou", "hamstring": "ischio-jambiers", "calf": "mollet", "foot": "pied", "back": "dos", "shoulder": "épaule", "wrist": "poignet", "hand": "main", "finger": "doigt", "thumb": "pouce", "hip": "hanche",
        "groin": "aine", "quadriceps": "quadriceps", "quad": "quadriceps", "thigh": "cuisse", "elbow": "coude", "achilles": "tendon d'Achille", "head": "tête", "concussion": "commotion", "illness": "maladie", "rest": "repos", "toe": "orteil", "neck": "cou",
        "rib": "côtes", "ribs": "côtes", "abdomen": "abdominaux", "oblique": "abdominaux", "heel": "talon", "leg": "jambe", "lower leg": "jambe", "nose": "nez", "face": "visage", "eye": "oeil", "chest": "poitrine", "personal": "raison personnelle", "conditioning": "remise en forme",
        "forearm": "avant-bras", "arm": "bras", "bicep": "biceps", "biceps": "biceps", "glute": "fessier", "shin": "tibia", "pelvis": "bassin", "acl": "ligament du genou", "plantar fascia": "voûte plantaire", "coach's decision": "choix de l'entraîneur"}
def _lit_blesses(t):
    out = {}
    for T in json.loads(t).get("injuries") or []:
        c = CODE.get(str(T.get("id")))
        if not c: continue
        for x in T.get("injuries") or []:
            a = x.get("athlete") or {}; pid = ""
            for l in a.get("links") or []:
                q = str(l.get("href") or "").split("/id/")
                if len(q) > 1: pid = "".join(z for z in q[1].split("/")[0] if z.isdigit()); break
            d = x.get("details") or {}; st = str(x.get("status") or ""); ty = str(d.get("type") or "").strip()
            r = str(d.get("returnDate") or "")[:10]; li = LIEU.get(ty.lower(), ty.lower() if ty else "")
            out.setdefault(c, []).append({"id": pid, "n": a.get("displayName") or "", "st": st, "s": STATUT.get(st, st), "lieu": li, "ret": r, "d": str(x.get("date") or "")[:10], "po": ((a.get("position") or {}).get("abbreviation") or "")})
    return out
def blesses(ttl=900): return lit(BASE + "injuries", ttl, 25, _lit_blesses)
def absent(b): return b["st"] in ("Out", "Suspension", "Doubtful")
def al_absent(f):
    """Pour les alertes : ce joueur est-il annonce absent d'un match des 12 prochaines heures ? (« abs », raison), (« joue », «») ou None."""
    now = datetime.now(timezone.utc); D = _lc["d"] or {}; pid = str(f.get("id"))
    for a in list(D.get("an") or []) + [g for d in D.get("av") or [] for g in d["games"]]:
        t = _dt(a.get("utc")); c = next((c for c, L in (("dom", a.get("jd")), ("ext", a.get("je"))) if any(p["id"] == pid for p in L or [])), None); c = a[c] if c else f.get("eq")
        if not t or c not in (a["dom"], a["ext"]) or not timedelta(minutes=-5) < t - now < timedelta(hours=12): continue
        b = next((b for b in ((_ca.get(BASE + "injuries") or (0, {}))[1] or {}).get(c) or [] if b["id"] == pid), None)
        if b and absent(b): return ("abs", b["s"] + (" (" + b["lieu"] + ")" if b["lieu"] else "") + " pour %s @ %s à %s." % (a["ext"], a["dom"], a.get("heure") or "?"))
        return None if b else ("joue", "")
    return None
def blesses_equipe(c):
    """La liste des blesses d'une equipe, comme pour les autres ligues ; None si l'equipe est inconnue."""
    if c not in NUM: return None
    O = {"Out": 0, "Suspension": 0, "Doubtful": 1}
    return [{"n": b["n"], "id": b["id"], "s": b["s"], "lieu": b["lieu"], "retour": b["ret"], "com": "", "date": b["d"]} for b in sorted(blesses().get(c) or [], key=lambda b: (O.get(b["st"], 2), b["n"]))]
def _lit_effectif(t):
    d = json.loads(t); L = []
    for p in d.get("athletes") or []:
        if not isinstance(p, dict): continue
        bp = p.get("birthPlace") or {}
        L.append({"id": str(p.get("id")), "n": p.get("displayName") or "", "no": p.get("jersey"), "po": (p.get("position") or {}).get("abbreviation") or "F", "cm": int(round(_n(p.get("height")) * 2.54)) or None, "kg": int(round(_n(p.get("weight")) * .45359)) or None,
                  "age": p.get("age"), "bd": str(p.get("dateOfBirth") or "")[:10], "c": bp.get("country") or "", "ville": bp.get("city") or "", "univ": (p.get("college") or {}).get("name") or "", "exp": (p.get("experience") or {}).get("years"), "ph": (p.get("headshot") or {}).get("href") or ""})
    co = d.get("coach") or []; return {"j": L, "coach": (str(co[0].get("firstName") or "") + " " + str(co[0].get("lastName") or "")).strip() if co and isinstance(co[0], dict) else ""}
_ro = {}      # code -> effectif ; rempli petit a petit (robot), garde en base pour les redemarrages
_ros = {"lu": 0, "t": 0.0}
def _ro_base():
    if _ros["lu"]: return
    _ros["lu"] = 1
    try:
        kv = H["kv_get"]("nba:eff") if H.get("kv_get") else None
        for c, v in ((kv[0] if kv else None) or {}).items():
            if c in NUM and v.get("j") and c not in _ro: _ro[c] = v
    except Exception as e: print("NBA effectifs en base illisibles", type(e).__name__)
def effectif(c, ttl=43200, attendre=True):
    _ro_base(); r = _ro.get(c)
    if r and time.time() - r.get("t", 0) < ttl or (r and not attendre): return r
    if not attendre: return None
    try:
        d = dict(lit(BASE + "teams/%s/roster" % NUM[c], 600, 20, _lit_effectif), t=int(time.time()))
        if d["j"]: _ro[c] = d; _ros["ch"] = 1
    except Exception as e: print("NBA effectif", c, "KO", type(e).__name__, str(e)[:80])
    return _ro.get(c)
def effectifs_tour(n=6):
    """Robot : relit quelques effectifs anciens (12 h), avec une pause ; les 30 sont gardes en base."""
    _ro_base(); L = sorted(NUM, key=lambda c: (_ro.get(c) or {}).get("t", 0)); f = 0
    if len(_ro) < 30: n = 15
    for c in L[:n]:
        if time.time() - (_ro.get(c) or {}).get("t", 0) < 43200: break
        effectif(c); f += 1; time.sleep(.6)
    if _ros.pop("ch", 0) and len(_ro) == 30 and H.get("kv_set"):
        try: H["kv_set"]("nba:eff", _ro)
        except Exception as e: print("NBA effectifs : sauvegarde KO", type(e).__name__)
    return f
def _lit_classement(t):
    out = {}; d = json.loads(t)
    for g in d.get("children") or []:
        for e in (g.get("standings") or {}).get("entries") or []:
            c = CODE.get(str((e.get("team") or {}).get("id")))
            if c: out[c] = {x.get("name"): x.get("displayValue") for x in e.get("stats") or []}
    return out
def classement(ttl=900): return lit(CLAS, ttl, 25, _lit_classement)
def _bil(s):
    try: a, b = str(s).split("-")[:2]; return int(a), int(b)
    except Exception: return 0, 0
def equipes(E):
    """Classement + ce que la memoire sait des 10 derniers matchs. -> {code: ...} (meme forme que la KHL)"""
    C = classement(); eq = {}
    for c, i in NUM.items():
        s = C.get(c) or {}; v, d = _i(s.get("wins")), _i(s.get("losses")); gp = v + d; pf, pa = _n(s.get("avgPointsFor")), _n(s.get("avgPointsAgainst")); h, a, l = _bil(s.get("Home")), _bil(s.get("Road")), _bil(s.get("Last Ten Games")); st = str(s.get("streak") or "")
        T = E.T.get(i) if E else None; hi = list((T or {}).get("h") or [])
        eq[c] = {"id": i, "nom": NOM[c], "ville": EQUIPES[i][1], "logo": LOGO % c.lower(), "conf": EQUIPES[i][3], "div": EQUIPES[i][4], "gp": gp, "v": v, "d": d, "dp": 0, "pts": v, "pc": round(v / gp, 3) if gp else 0.0,
                 "gf": _i(str(s.get("pointsFor") or "").replace(",", "")), "ga": _i(str(s.get("pointsAgainst") or "").replace(",", "")), "bpm": pf, "bcm": pa, "l10v": l[0], "l10d": l[1], "l10dp": 0, "serie": ("V" if st[:1] == "W" else "D") + st[1:] if st else "", "rg": _i(s.get("playoffSeed")), "gb": str(s.get("gamesBehind") or "-"),
                 "last5": [{"win": x[4] > x[5], "ts": x[4], "os": x[5], "opp": CODE.get(str(x[2]), "?")} for x in hi[-5:][::-1]], "vreg": v, "vp": 0, "arena": None, "coach": (_ro.get(c) or {}).get("coach") or None,
                 "hv": list(h), "av": list(a), "hgp": sum(h) or None, "hgf": 0, "hga": 0, "agp": sum(a) or None, "agf": 0, "aga": 0}
        if T: eq[c].update(att=round(T["o"], 1), dfs=round(T["d"], 1), ryt=round(T["p"], 1))
    return eq
# ------------------------------------------------------------------ tout assembler
def _mem(n): return H["memoire"](n) if H.get("memoire") else None
SEM = []          # les matchs plus lointains, sans calcul : [(domicile, exterieur, heure)]
def _loin(suite):
    """Les 3 journees d'apres, lues a cote : la page ne les attend pas."""
    try:
        d = date.fromisoformat(suite[-1][0]); L = []
        for k in range(1, 4): L += [(m["dom"], m["ext"], m["utc"]) for m in jour((d + timedelta(days=k)).isoformat(), 3600) or []]
        SEM[:] = L
    except Exception as e: print("NBA matchs lointains KO", type(e).__name__, str(e)[:80])
def build():
    n0 = nuit(); auj = jour(n0, 60); E = _mem("9999"); eq = equipes(E); suite = []; bl = {}
    try: bl = blesses()
    except Exception as e: print("NBA blesses KO", type(e).__name__, str(e)[:80])
    d = datetime.fromisoformat(n0)
    for k in range(1, 9):      # les 2 prochaines journees avec des matchs
        j = (d + timedelta(days=k)).strftime("%Y-%m-%d"); L = jour(j, 900)
        if L: suite.append((j, L))
        if len(suite) >= 2: break
    if suite and "NBA loin" not in {t.name for t in threading.enumerate()}: threading.Thread(target=_loin, args=(suite,), daemon=True, name="NBA loin").start()
    ana = H["analyse"]; P = datetime.now(H["FUSEAU"])
    def un(m, avec):
        t = _dt(m["utc"]); t = t.astimezone(H["FUSEAU"]) if t else None
        ex = {"id": m["id"], "utc": m["utc"], "night": m["night"], "heure": t.strftime("%H:%M") if t and not m["tbd"] else "", "dom": m["dom"], "ext": m["ext"]}
        for k in ("gt", "gtl", "gts"):
            if m.get(k): ex[k] = m[k]
        if avec and t: ex["jour"] = H["JOURS"][t.weekday()] + " " + t.strftime("%d/%m")
        return ana(cote_avant(m), ex, eq, _mem(m["night"]), bl)
    an = [un(m, 0) for m in auj]; av = [{"date": j, "games": [un(m, 1) for m in L]} for j, L in suite]
    _cotes_garde(); live = [leger(m) for m in auj]; T = H["tetes"](E) if H.get("tetes") else {}
    y = saison(n0); ser = any(m["ty"] == 3 for m in auj) or any(m["ty"] == 3 for _j, L in suite for m in L)
    return {"night": n0, "saison": ("Playoffs %d-%d" if ser else "Saison régulière %d-%d") % (y - 1, y), "S": y, "eq": eq, "an": an, "av": av, "live": live, "but": T.get("b") or [], "pas": T.get("a") or [], "poi": T.get("p") or [], "tro": T.get("2") or [],
            "al": H["lois"](E) if H.get("lois") else None, "maj": P.strftime("%H:%M")}
def leger(m):
    r = {k: m[k] for k in ("id", "ext", "dom", "se", "sd", "etat", "per", "clock", "lq")}; r["goals"] = []
    for k in ("mi", "gt", "gtl", "gts"):
        if m.get(k): r[k] = m[k]
    return r
_lc = {"t": 0.0, "d": None, "fail": 0.0, "err": ""}
_lk_c = threading.Lock()
TTL = 300
def cached():
    c = _lc
    if c["d"] is not None and time.time() - c["t"] < TTL and c["d"]["night"] == nuit(): return c["d"]
    if c["d"] is None and time.time() - c["fail"] < 20: return None
    if rapide.en_visite():      # un visiteur n'attend pas : la suite se lit a cote (au demarrage : 5 s au plus, puis la page redemande)
        rapide.a_cote("donnees nba", cached, 0 if c["d"] is not None else 5); return c["d"]
    if not _lk_c.acquire(blocking=(c["d"] is None)): return c["d"]
    try:
        if c["d"] is not None and time.time() - c["t"] < TTL and c["d"]["night"] == nuit(): return c["d"]
        try: c["d"] = build(); c["t"] = time.time(); c["err"] = ""
        except Exception as e:
            print("NBA KO:", type(e).__name__, e); c["fail"] = time.time(); c["err"] = (type(e).__name__ + ": " + str(e))[:200]
            if c["d"] is not None: c["t"] = time.time() - TTL + 60
        return c["d"]
    finally: _lk_c.release()
def perime(): _lc["t"] = min(_lc["t"], time.time() - TTL - 1)
# ------------------------------------------------------------------ le direct
_lv = {"t": 0.0, "d": None}
_lk_lv = threading.Lock()
_fe = {}      # match -> [heure de lecture, {joueur: [min, pts, reb, passes, 3 pts]}, fini]
TTL_DIRECT, TTL_FEUILLE = 9, 40      # scores toutes les 9 s ; feuille des joueurs d'un match en cours : toutes les 40 s, une a la fois
def _lv_ttl(): return TTL_DIRECT if any(m.get("etat") == "LIVE" for m in (_lv["d"] or [])) else 25
def _stats(mid, ttl):
    F = feuille(mid, ttl); return {p[0]: [p[4], p[5], p[6], p[7], p[8]] for t in F.values() for p in t["j"] if p[3]}
def live():
    """Scores du soir et feuille des joueurs (points, rebonds, passes, 3 points)."""
    if _lv["d"] is not None and time.time() - _lv["t"] < _lv_ttl(): return _lv["d"]
    if rapide.en_visite() and (_lv["d"] is not None or _lc["d"] is not None):
        rapide.a_cote("direct nba", live, 0.7 if time.time() - _lv["t"] > 60 else 0); return _lv["d"] if _lv["d"] is not None else _lc["d"].get("live")
    with _lk_lv:
        if _lv["d"] is not None and time.time() - _lv["t"] < _lv_ttl(): return _lv["d"]
        n0 = nuit(); L = jour(n0, TTL_DIRECT - 2); now = time.time(); ids = {m["id"] for m in L}
        for i in [i for i in _fe if i not in ids]: _fe.pop(i, None)
        F = [m for m in L if m["etat"] in ("LIVE", "FINAL") and not (_fe.get(m["id"]) or [0, 0, 0])[2]]
        F.sort(key=lambda m: (_fe.get(m["id"]) or [0])[0]); lus = 0
        for m in F:
            v = _fe.get(m["id"]); fin = m["etat"] == "FINAL"
            if v and now - v[0] < (15 if fin else TTL_FEUILLE): continue
            if lus >= (2 if v else 4): break
            lus += 1
            try: s = _stats(m["id"], 5)
            except Exception as e: print("NBA feuille KO", m["id"], type(e).__name__, str(e)[:60]); s = None
            tot = sum(z[1] for z in (s or {}).values())
            _fe[m["id"]] = [time.time(), s if s else (v[1] if v else {}), bool(fin and s and (tot == m["sd"] + m["se"] or (v and v[0] and now - v[3] > 1800))), (v[3] if v and len(v) > 3 else now)]
        out = []
        for m in L:
            r = leger(m); v = _fe.get(m["id"])
            if v and v[1] and m["etat"] in ("LIVE", "FINAL"): r["j"] = v[1]
            out.append(r)
        _lv["d"], _lv["t"] = out, time.time(); return out
# ------------------------------------------------------------------ fiches
def equipe(code):
    """Les 10 derniers matchs d'une equipe (memoire du site)."""
    E = _mem("9999"); i = NUM.get(code)
    if not E or i not in E.T: return None
    R = []
    for x in (E.T[i].get("h") or [])[-10:][::-1]:
        R.append({"id": x[0], "date": x[1], "opp": CODE.get(str(x[2]), "?"), "home": bool(x[3]), "tS": x[4], "oS": x[5], "win": x[4] > x[5], "fin": bool(x[6]), "goals": [], "pens": [], "shots": None, "pp": None, "det": False, "dsrc": "NBA", "gt": 2, "top": x[7]})
    return R
def _nomj(p, r): return (r or {}).get("n") or p
def joueurs():
    """Tous les joueurs des effectifs, pour la recherche et les listes."""
    _ro_base(); E = _mem("9999"); out = []
    for c in NUM:
        for p in (_ro.get(c) or {}).get("j") or []: out.append({"id": p["id"], "n": p["n"], "t": c, "no": p["no"], "pos": {"G": "G", "C": "C"}.get(p["po"][-1:], "F"), "ph": p["ph"], "age": p["age"], "cm": p["cm"]})
    if E and len(_ro) < 30:      # effectifs pas encore lus : les joueurs deja vus cette saison
        vu = {p["id"] for p in out}
        for i, x in E.J.items():
            if x["n"] and x["eq"] in CODE and CODE[x["eq"]] not in _ro and i not in vu: out.append({"id": i, "n": x["nm"], "t": CODE[x["eq"]], "no": None, "pos": x["po"], "ph": PHOTO % i})
    out.sort(key=lambda x: x["n"]); return out or None
def joueur(pid):
    """Fiche d'un joueur : effectif (taille, age...), stats de la saison et derniers matchs (memoire)."""
    pid = str(pid); E = _mem("9999"); x = E.J.get(pid) if E else None; r = c = None
    for k in NUM:
        for p in (_ro.get(k) or {}).get("j") or []:
            if p["id"] == pid: r, c = p, k
    if r is None and x and x["eq"] in CODE and CODE[x["eq"]] not in _ro:      # effectif pas encore lu
        c = CODE[x["eq"]]; r = next((p for p in (effectif(c) or {}).get("j") or [] if p["id"] == pid), None)
    if r is None and x is None: return None
    c = c or CODE.get(x["eq"]); s = x["s"] if x and x["n"] else [0] * 7; n = s[0] or 0; m = lambda v: round(v / n, 1) if n else None
    f = {"id": pid, "n": (r or {}).get("n") or x["nm"], "t": c or "", "teamn": NOM.get(c, ""), "teamlogo": LOGO % c.lower() if c else "", "no": (r or {}).get("no"), "pos": {"G": "G", "C": "C"}.get((r or {}).get("po", "")[-1:], x["po"] if x else "F"), "ph": (r or {}).get("ph") or PHOTO % pid, "c": (r or {}).get("c") or "", "flag": "",
         "age": (r or {}).get("age"), "bd": (r or {}).get("bd"), "cm": (r or {}).get("cm"), "kg": (r or {}).get("kg"), "exp": (r or {}).get("exp"), "univ": (r or {}).get("univ") or "", "ville": (r or {}).get("ville") or "", "nk": None, "clubs": [], "g": s[3], "a": s[4],
         "moy": {"n": n, "min": m(s[1]), "p": m(s[2]), "b": m(s[3]), "a": m(s[4]), "2": m(s[5]), "tit": s[6]}, "stats": [], "games": []}
    H_ = {}
    if x and c:
        for z in (E.T.get(x["eq"]) or {}).get("h") or []: H_[z[1]] = z
        for g in x["h"][::-1][:10]:
            z = H_.get(g[0]); f["games"].append({"d": g[0], "o": CODE.get(str(g[1]), "?"), "h": bool(g[2]), "res": ("V" if z[4] > z[5] else "D") if z else "", "sc": "%d-%d" % (z[4], z[5]) if z else "", "min": g[3], "p": g[4], "b": g[5], "a": g[6], "2": g[7]})
    b = next((b for b in ((_ca.get(BASE + "injuries") or (0, {}))[1].get(c) or []) if b["id"] == pid), None) if c else None
    if b: f["bl"] = {"s": b["s"], "lieu": b["lieu"], "ret": b["ret"], "abs": 1 if absent(b) else 0}
    return f
