# -*- coding: utf-8 -*-
# ===================== LIIGA (hockey finlandais) =====================
# Meme structure de donnees que la NHL et la KHL : le site reutilise tout.
# API publique du site officiel liiga.fi, sans cle.
import math, threading, time, unicodedata
import rapide
from datetime import datetime, timezone, timedelta

API = "https://liiga.fi/api/v2"
UA = {"User-Agent": "hockey-analyzer/1.0", "Accept": "application/json"}
H = {}  # outils passes par serveur.py : req, FUSEAU, JOURS, analyse


def init(**kw):
    H.update(kw)


def saison(d=None):
    d = d or datetime.now(timezone.utc)
    return d.year + 1 if d.month >= 7 else d.year


def _get(path, params=None, timeout=30):
    r = H["req"].get(API + path, params=params, headers=UA, timeout=timeout)
    code = getattr(r, "status_code", 0)
    if code != 200:
        raise Exception("Liiga HTTP %s sur %s" % (code, path))
    return r.json()


def _n(x, d=0):
    try:
        v = float(x)
        return v if v == v else d
    except Exception:
        return d


def _nom(p):
    p = p or {}
    return ((p.get("firstName") or "") + " " + (p.get("lastName") or "")).strip()


def _sansaccent(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    return "".join(c for c in s if not unicodedata.combining(c))


def _code_nom(nom):
    s = "".join(c for c in _sansaccent(nom).upper() if c.isalnum())
    return (s[:3] or "???")


def _codes(rows, ps):
    """Abreviation de chaque equipe : celle de l'API si possible, sinon les 3 premieres lettres."""
    court = {}
    for p in ps or []:
        t, s = p.get("teamId"), (p.get("teamShortName") or "").strip().upper()
        if t is not None and s:
            court.setdefault(str(t), s)
    out, pris = {}, set()
    for t in rows or []:
        tid = str(t.get("teamId") or "")
        c = court.get(tid.split(":")[0]) or _code_nom(t.get("teamName"))
        if c in pris:
            base = c
            for i in range(2, 10):
                c = (base[:2] + str(i))
                if c not in pris:
                    break
        pris.add(c)
        out[tid] = c
    return out


# ---------------------------------------------------------------- horaires
def _dt(s):
    """'2026-12-02T16:30:00Z' -> datetime en heure de Paris."""
    try:
        t = str(s or "").replace("Z", "+00:00")
        return datetime.fromisoformat(t).astimezone(H["FUSEAU"])
    except Exception:
        return None


def _jour(s):
    d = _dt(s)
    return d.strftime("%Y-%m-%d") if d else ""


def _horloge(g):
    """Temps restant dans la periode, a partir du temps de jeu total en secondes."""
    try:
        per = int(g.get("currentPeriod") or 1)
        tot = int(g.get("gameTime") or 0)
        rest = max(0, per * 1200 - tot)
        if per > 3:
            rest = max(0, 300 - (tot - 3600))
        return "%02d:%02d" % (rest // 60, rest % 60)
    except Exception:
        return ""


def _tps_min(sec):
    try:
        v = int(_n(sec))
        return "%d:%02d" % (v // 60, v % 60) if v > 0 else None
    except Exception:
        return None


def _tps(gt, per):
    """Secondes depuis le debut du match -> temps dans la periode (mm:ss)."""
    try:
        s = int(gt) - (int(per) - 1) * 1200
        return "%02d:%02d" % (max(0, s) // 60, max(0, s) % 60)
    except Exception:
        return ""


PP = ("YV", "YV2", "RV")


def _buts(g, codes):
    """Les buts d'un match, des deux equipes, dans l'ordre."""
    out = []
    for cote in ("homeTeam", "awayTeam"):
        t = g.get(cote) or {}
        c = codes.get(str(t.get("teamId") or ""), _code_nom(t.get("teamName")))
        for b in t.get("goalEvents") or []:
            if not isinstance(b, dict):
                continue
            ty = [str(x).upper() for x in (b.get("goalTypes") or [])]
            if "VL" in ty:  # but de tirs au but : pas un vrai but
                continue
            out.append({"eq": c, "j": _nom(b.get("scorerPlayer")), "id": b.get("scorerPlayerId"),
                        "a": [_nom(x) for x in (b.get("assistantPlayers") or []) if isinstance(x, dict)],
                        "aid": [x.get("playerId") for x in (b.get("assistantPlayers") or []) if isinstance(x, dict)],
                        "per": b.get("period") or "", "t": _tps(b.get("gameTime"), b.get("period") or 1),
                        "str": "pp" if any(x in PP for x in ty) else ("sh" if "AV" in ty else ""),
                        "gt": _n(b.get("gameTime"))})
    out.sort(key=lambda x: (_n(x["per"]), x["gt"]))
    for b in out:
        b.pop("gt", None)
    return out


def _etat(g):
    if g.get("ended"):
        return "FINAL"
    if g.get("started"):
        return "LIVE"
    return "FUT"


def _match(g, codes):
    h, a = g.get("homeTeam") or {}, g.get("awayTeam") or {}
    return {"id": g.get("id"), "saison": g.get("season"),
            "dom": codes.get(str(h.get("teamId") or ""), _code_nom(h.get("teamName"))),
            "ext": codes.get(str(a.get("teamId") or ""), _code_nom(a.get("teamName"))),
            "sd": int(_n(h.get("goals"))), "se": int(_n(a.get("goals"))),
            "etat": _etat(g), "per": int(_n(g.get("currentPeriod"))), "clock": _horloge(g),
            "t": g.get("start"), "jour": _jour(g.get("start")),
            "fin": str(g.get("finishedType") or ""), "xgd": _n(h.get("expectedGoals")), "xge": _n(a.get("expectedGoals")),
            "patinoire": (g.get("iceRink") or {}).get("name") if isinstance(g.get("iceRink"), dict) else None}


# ---------------------------------------------------------------- caches
_sta = {"t": 0.0, "d": None}
_pst = {"t": 0.0, "d": None}
_sch = {"t": 0.0, "d": None}
_det = {}
_scs = {"t": 0.0, "d": None, "err": ""}
SERIES_MOIS = (2, 3, 4, 5, 6)      # les series se jouent de mi-mars a mai
_lk = {"sta": threading.Lock(), "pst": threading.Lock(), "sch": threading.Lock(), "det": threading.Lock(), "scs": threading.Lock()}


def _cache(box, lock, ttl, charge):
    if box["d"] is not None and time.time() - box["t"] < ttl:
        return box["d"]
    with lock:
        if box["d"] is not None and time.time() - box["t"] < ttl:
            return box["d"]
        box["d"] = charge()
        box["t"] = time.time()
        return box["d"]


def classement(S):
    return _cache(_sta, _lk["sta"], 120, lambda: (_get("/standings/", {"season": S}) or {}).get("season") or [])


def stats_joueurs(S):
    def go():
        d = _get("/players/stats/summed/%d/%d/runkosarja/true" % (S, S), {"dataType": "basicStats"})
        return [p for p in d if isinstance(p, dict)] if isinstance(d, list) else []
    return _cache(_pst, _lk["pst"], 1800, go)


def calendrier(S):
    """2,2 Mo : on le garde 1 h. Il contient deja les buts de chaque match."""
    def go():
        d = _get("/games", {"tournament": "runkosarja", "season": S}, 60)
        return [g for g in d if isinstance(g, dict)] if isinstance(d, list) else []
    return _cache(_sch, _lk["sch"], 3600, go)


def calendrier_series(S):
    """Matchs des series (playoffs, de mi-mars a mai). Hors periode : rien a demander.
    Une erreur ne bloque jamais le reste du site (on garde la derniere liste recue)."""
    mois = datetime.now(timezone.utc).month
    if _scs.get("S") != S:                                 # nouvelle saison : on repart de zero
        _scs.update({"S": S, "d": None, "t": 0.0})
    if mois not in SERIES_MOIS and not _scs["d"]:
        return []
    ttl = 900 if _scs["d"] else 3 * 3600
    if _scs["d"] is not None and time.time() - _scs["t"] < ttl:
        return _scs["d"]
    with _lk["scs"]:
        if _scs["d"] is not None and time.time() - _scs["t"] < ttl:
            return _scs["d"]
        try:
            d = _get("/games", {"tournament": "playoffs", "season": S}, 60)
            L = [g for g in d if isinstance(g, dict)] if isinstance(d, list) else []
            _scs["err"] = ""
        except Exception as e:
            L = _scs["d"] or []
            _scs["err"] = (type(e).__name__ + ": " + str(e))[:160]
        _scs["d"], _scs["t"] = L, time.time()
        return L


def _presaison(g):
    s_ = str(g.get("serie") or "").upper()
    return "VALMIST" in s_ or "PRESEASON" in s_ or "HARJOITUS" in s_


def tous(S):
    """Saison reguliere + series (sans les matchs de preparation)."""
    return [g for g in calendrier(S) if not _presaison(g)] + [g for g in calendrier_series(S) if not _presaison(g)]


def feuille(S, gid, ttl=20):
    """Feuille d'un match (45 Ko) : le direct, les penalites et les fiches joueurs."""
    k = str(gid)
    with _lk["det"]:
        c = _det.get(k)
        if c and time.time() - c[0] < ttl:
            return c[1]
    d = _get("/games/%s/%s" % (S, gid))
    with _lk["det"]:
        _det[k] = (time.time(), d)
        if len(_det) > 60:
            for vieux in sorted(_det, key=lambda x: _det[x][0])[:20]:
                _det.pop(vieux, None)
    return d


# ---------------------------------------------------------------- pour le nouveau calcul (kl_memoire.py)
def pour_memoire():
    """Les matchs de la saison (termines ou non), dans la forme que lit la memoire du nouveau calcul. Rien n'est demande a la Liiga si le programme n'est pas deja lu."""
    d = _lc.get("d")
    if not d:
        return None
    L = []
    for g in tous(d["S"]):
        h, a = g.get("homeTeam") or {}, g.get("awayTeam") or {}
        gh, ga = int(_n(h.get("goals"))), int(_n(a.get("goals")))
        if "WINNING_SHOT" in str(g.get("finishedType") or ""):      # but des tirs au but : ne compte pas
            gh, ga = (gh - 1, ga) if gh > ga else (gh, ga - 1)
        L.append({"id": g.get("id"), "S": g.get("season") or d["S"], "an": int(g.get("season") or d["S"]), "t": g.get("start") or "", "jour": _jour(g.get("start")), "h": str(h.get("teamId") or "").split(":")[0], "a": str(a.get("teamId") or "").split(":")[0],
                  "gh": gh, "ga": ga, "xh": _n(h.get("expectedGoals")), "xa": _n(a.get("expectedGoals")), "fini": bool(g.get("ended")), "brut": g})
    return {"auj": datetime.now(H["FUSEAU"]).strftime("%Y-%m-%d"), "L": L}


_co = {}


def composition(gid, utc):
    """Composition officielle d'un match qui commence bientot : ({numero: (defenseur, ligne)} domicile, exterieur), ou None.
    Demandee seulement dans les 80 minutes avant le match (toutes les 5 min), puis plus jamais une fois le match commence."""
    try:
        deb = datetime.fromisoformat(str(utc).replace("Z", "+00:00")).timestamp()
    except Exception:
        return None
    now = time.time()
    k = str(gid)
    c = _co.get(k)
    if not (deb - 4800 <= now <= deb + 5 * 3600) or (c and (now >= deb or now - c[0] < 280) and (c[1] or now - c[0] < 280)):
        return c[1] if c else None
    r = None
    try:
        import kl_memoire
        L = kl_memoire.compo_liiga(feuille((_lc.get("d") or {}).get("S") or saison(), gid, 240))
        r = tuple({str(p): (d, li) for c_, p, d, li, _nm in L if c_ == i} for i in (0, 1))
        if min(len(r[0]), len(r[1])) < 17:      # pas encore publiee en entier
            r = None
    except Exception as e:
        print("composition Liiga KO", gid, type(e).__name__, str(e)[:80])
    _co[k] = (now, r or (c[1] if c else None))
    if len(_co) > 60:
        for v in [v for v, z in _co.items() if now - z[0] > 86400]:
            _co.pop(v, None)
    return _co[k][1]


# ---------------------------------------------------------------- assemblage
def _effectifs(ps, codes):
    """Pour chaque equipe : ses meilleurs joueurs, avec leur rythme de buts et de passes."""
    par = {}
    num = {}
    for tid, c in codes.items():
        num[tid.split(":")[0]] = c
    for p in ps:
        c = num.get(str(p.get("teamId")))
        if not c or p.get("goalkeeper"):
            continue
        gp = _n(p.get("playedGames")) or _n(p.get("games"))
        if gp <= 0:
            continue
        g, a = _n(p.get("goals")), _n(p.get("assists"))
        role = str(p.get("role") or "").upper()
        pos = "D" if role.startswith("P") else "F"
        par.setdefault(c, []).append({"nom": _nom(p), "id": str(p.get("playerId")), "pos": pos,
                                      "pts": g + a, "rg": g / gp, "ra": a / gp, "rp": (g + a) / gp,
                                      "but": round((1 - math.exp(-(g / gp))) * 100),
                                      "passe": round((1 - math.exp(-(a / gp))) * 100),
                                      "point": round((1 - math.exp(-((g + a) / gp))) * 100), "mj": int(gp)})
    cl = {}
    tr = ["1er trio", "2e trio", "3e trio", "4e trio"]
    pa = ["1re paire", "2e paire", "3e paire"]
    for c, L in par.items():
        fwa = sorted([x for x in L if x["pos"] == "F"], key=lambda z: -z["pts"])
        dfa = sorted([x for x in L if x["pos"] == "D"], key=lambda z: -z["pts"])
        fw, df = fwa[:12], dfa[:6]
        for x in fw + df:
            x.pop("mj", None)
        for i, x in enumerate(fw):
            x["poste"] = "Att, " + tr[min(i // 3, 3)]
        for i, x in enumerate(df):
            x["poste"] = "Def, " + pa[min(i // 2, 2)]
        cl[c] = {"sk": fw + df, "g": None, "sx": fwa[12:] + dfa[6:]}      # les autres joueurs : un % quand meme (affichage)
    return cl


def _etat_series(jeux_s):
    """Pour chaque match des series : son numero dans la serie et le score de la serie
    (avant le match s'il n'est pas fini, apres s'il est fini)."""
    par = {}
    for m in sorted(jeux_s, key=lambda g: g["t"] or ""):
        if m["ph"] > 0 and m["pair"] > 0:
            par.setdefault((m["ph"], m["pair"]), []).append(m)
        else:
            m["gtl"] = "Séries"
    for (ph, _), L in par.items():
        v = {}
        for i, m in enumerate(L):
            m["gtl"] = "Séries · tour %d · match %d" % (ph, i + 1)
            a, b = m["dom"], m["ext"]
            if m["etat"] == "FINAL":                       # match fini : etat de la serie apres ce match
                w = a if m["sd"] > m["se"] else b
                v[w] = v.get(w, 0) + 1
            va, vb = v.get(a, 0), v.get(b, 0)
            if max(va, vb) >= m["req"]:
                m["gts"] = "%s gagne la série %d-%d" % ((a, va, vb) if va > vb else (b, vb, va))
            elif va == vb:
                m["gts"] = "Égalité %d-%d" % (va, vb) if va else ""
            else:
                m["gts"] = "%s mène %d-%d" % ((a, va, vb) if va > vb else (b, vb, va))


def build():
    S = saison()
    rows = classement(S)
    ps = stats_joueurs(S)
    sch = [g for g in calendrier(S) if not _presaison(g)]
    codes = _codes(rows, ps)
    jeux = [_match(g, codes) for g in sch]
    finis = [g for g in jeux if g["etat"] == "FINAL"]      # bilans domicile / exterieur : saison reguliere
    jeux_s = []
    for g in calendrier_series(S):                         # series : etiquette "Series", comptent dans la forme et le repos
        if _presaison(g):
            continue
        m = _match(g, codes); m["gt"] = 3
        m["ph"], m["pair"] = int(_n(g.get("playOffPhase"))), int(_n(g.get("playOffPair")))
        m["req"] = int(_n(g.get("playOffReqWins"))) or 4
        jeux_s.append(m)
    _etat_series(jeux_s)
    tous_j = sorted(jeux + jeux_s, key=lambda g: g["t"] or "")
    finis_t = [g for g in tous_j if g["etat"] == "FINAL"]
    # bilans domicile / exterieur et buts attendus (la Liiga publie ses propres xG)
    hd, ad = {}, {}
    for g in finis:
        for box, c_, pour, contre, xp, xc in ((hd, g["dom"], g["sd"], g["se"], g["xgd"], g["xge"]),
                                              (ad, g["ext"], g["se"], g["sd"], g["xge"], g["xgd"])):
            b = box.setdefault(c_, [0, 0, 0, 0.0, 0.0])
            b[0] += 1; b[1] += pour; b[2] += contre; b[3] += xp; b[4] += xc
    rmj = {}
    try:
        par = {}
        for g in tous_j:
            for t_ in (g["dom"], g["ext"]):
                par.setdefault(t_, set()).add(g["jour"])
        for t_, js in par.items():
            Lj = sorted(x for x in js if x)
            for i_, j_ in enumerate(Lj):
                if i_:
                    rmj[(t_, j_)] = (datetime.fromisoformat(j_) - datetime.fromisoformat(Lj[i_ - 1])).days
    except Exception as e:
        print("Liiga repos KO", e)
    eq = {}
    for t in rows:
        tid = str(t.get("teamId") or "")
        c = codes.get(tid)
        if not c:
            continue
        gp = int(_n(t.get("games")))
        v, vp = int(_n(t.get("wins"))), int(_n(t.get("overtimeWins")))
        d, dp = int(_n(t.get("losses"))), int(_n(t.get("overtimeLosses")))
        gf, ga = int(_n(t.get("goals"))), int(_n(t.get("goalsAgainst")))
        logos = t.get("teamLogos") if isinstance(t.get("teamLogos"), dict) else {}
        mine = [g for g in finis_t if c in (g["dom"], g["ext"])][-10:]
        l10v = l10d = l10dp = 0
        last = []
        for g in mine:
            ts, os_ = (g["sd"], g["se"]) if g["dom"] == c else (g["se"], g["sd"])
            prolong = "REGULAR" not in g["fin"]
            if ts > os_:
                l10v += 1
            elif prolong:
                l10dp += 1
            else:
                l10d += 1
            last.append({"win": ts > os_, "ts": ts, "os": os_, "opp": g["ext"] if g["dom"] == c else g["dom"]})
        serie = ""
        if last:
            k, wv = 0, last[-1]["win"]
            for x in reversed(last):
                if x["win"] != wv:
                    break
                k += 1
            serie = ("V" if wv else "D") + str(k)
        eq[c] = {"id": tid, "nom": t.get("teamName") or c, "ville": "", "logo": logos.get("darkBg") or logos.get("lightBg") or "",
                 "conf": "", "div": "", "gp": gp, "v": v + vp, "d": d, "dp": dp, "pts": int(_n(t.get("points"))),
                 "gf": gf, "ga": ga, "bpm": (gf / gp) if gp else 0, "bcm": (ga / gp) if gp else 0,
                 "l10v": l10v, "l10d": l10d, "l10dp": l10dp, "serie": serie, "last5": last[-5:][::-1],
                 "vreg": v, "vp": vp, "arena": None, "coach": None,
                 "hgp": (hd.get(c) or [0])[0] or None, "hgf": (hd.get(c) or [0, 0, 0])[1], "hga": (hd.get(c) or [0, 0, 0])[2],
                 "agp": (ad.get(c) or [0])[0] or None, "agf": (ad.get(c) or [0, 0, 0])[1], "aga": (ad.get(c) or [0, 0, 0])[2]}
        # moitie buts reels, moitie buts attendus : moins sensible a la reussite
        hx, ax = hd.get(c), ad.get(c)
        njx = ((hx or [0])[0]) + ((ax or [0])[0])
        if njx >= 6:
            xf = (((hx or [0] * 5)[3]) + ((ax or [0] * 5)[3])) / njx
            xa = (((hx or [0] * 5)[4]) + ((ax or [0] * 5)[4])) / njx
            if xf > 0 and xa > 0:
                eq[c]["xgf"] = round(xf, 2); eq[c]["xga"] = round(xa, 2)
                eq[c]["bpm"] = (eq[c]["bpm"] + xf) / 2
                eq[c]["bcm"] = (eq[c]["bcm"] + xa) / 2
    cl = _effectifs(ps, codes)
    for c in eq:
        cl.setdefault(c, {"sk": [], "g": None})
    auj = datetime.now(H["FUSEAU"]).strftime("%Y-%m-%d")
    jours = {}
    for g in tous_j:
        jours.setdefault(g["jour"], []).append(g)

    def ana(g, avec_jour):
        d = _dt(g["t"])
        ex = {"id": g["id"], "utc": d.astimezone(timezone.utc).isoformat() if d else "", "night": g["jour"]}
        if g.get("gt"):
            ex["gt"], ex["gtl"] = g["gt"], g.get("gtl") or "Séries"
            if g.get("gts"):
                ex["gts"] = g["gts"]
        if avec_jour:
            ex["jour"] = H["JOURS"][d.weekday()] + " " + d.strftime("%d/%m") if d else ""
        return H["analyse"](g["dom"], g["ext"], d.strftime("%H:%M") if d else "", eq, cl, ex,
                           {"rd": rmj.get((g["dom"], g["jour"])), "re": rmj.get((g["ext"], g["jour"]))})

    ok = lambda g: g["dom"] in eq and g["ext"] in eq
    an = [ana(g, False) for g in jours.get(auj, []) if ok(g)]
    av = [{"date": j, "games": [ana(g, True) for g in jours[j] if ok(g)]}
          for j in sorted(x for x in jours if x > auj)[:2]]
    SEM[:] = [(g["dom"], g["ext"], _dt(g["t"]).astimezone(timezone.utc).isoformat()) for j in sorted(x for x in jours if x > auj)[2:12] for g in jours[j] if ok(g) and _dt(g["t"])]
    live = [{"id": g["id"], "ext": g["ext"], "dom": g["dom"], "se": g["se"], "sd": g["sd"],
             "etat": g["etat"], "per": g["per"], "clock": g["clock"], "goals": [], **({"gt": 3, "gtl": g.get("gtl") or "Séries", "gts": g.get("gts") or ""} if g.get("gt") else {})} for g in jours.get(auj, [])]
    sk = [p for L in cl.values() for p in L["sk"]]
    vus = {}
    for p in ps:
        vus[str(p.get("playerId"))] = p

    def tete(k):
        L = sorted([p for p in ps if not p.get("goalkeeper")], key=lambda p: -_n(p.get(k)))[:10]
        return [{"prenom": p.get("firstName") or "", "nom": p.get("lastName") or "", "eq": (p.get("teamShortName") or "").upper(),
                 "val": int(_n(p.get(k))), "photo": p.get("pictureUrl") or "", "id": str(p.get("playerId"))} for p in L]

    def tete_points():
        g, a = lambda p: int(_n(p.get("goals"))), lambda p: int(_n(p.get("assists")))
        L = sorted([p for p in ps if not p.get("goalkeeper")], key=lambda p: (-g(p) - a(p), -g(p)))[:10]
        return [{"prenom": p.get("firstName") or "", "nom": p.get("lastName") or "", "eq": (p.get("teamShortName") or "").upper(),
                 "val": g(p) + a(p), "b": g(p), "a": a(p), "photo": p.get("pictureUrl") or "", "id": str(p.get("playerId"))} for p in L]

    en_series = bool(jeux_s) and all(g["etat"] == "FINAL" for g in jeux)
    return {"night": auj, "saison": ("Séries %d-%d" if en_series else "Saison reguliere %d-%d") % (S - 1, S), "codes": codes, "S": S,
            "eq": eq, "an": an, "av": av, "live": live, "but": tete("goals"), "pas": tete("assists"), "poi": tete_points(),
            "maj": datetime.now(H["FUSEAU"]).strftime("%H:%M")}


_lc = {"t": 0.0, "d": None, "fail": 0.0, "err": ""}
_lk_c = threading.Lock()


def cached():
    c = _lc
    if c["d"] is not None and time.time() - c["t"] < 300:
        return c["d"]
    if c["d"] is None and time.time() - c["fail"] < 20:
        return None
    if rapide.en_visite():      # un visiteur n'attend pas : la suite se lit a cote (au demarrage : 5 s au plus, puis la page redemande)
        rapide.a_cote("donnees liiga", cached, 0 if c["d"] is not None else 5)
        return c["d"]
    if not _lk_c.acquire(blocking=(c["d"] is None)):
        return c["d"]
    try:
        if c["d"] is not None and time.time() - c["t"] < 300:
            return c["d"]
        try:
            c["d"] = build()
            c["t"] = time.time()
            c["err"] = ""
        except Exception as e:
            print("Liiga KO:", type(e).__name__, e)
            c["fail"] = time.time()
            c["err"] = (type(e).__name__ + ": " + str(e))[:200]
            if c["d"] is not None:
                c["t"] = time.time() - 240
        return c["d"]
    finally:
        _lk_c.release()


_lv = {"t": 0.0, "d": None}
_lk_lv = threading.Lock()


TTL_DIRECT = 6      # pendant un match : feuille relue toutes les 6 s (20 s sinon)


def _lv_ttl():
    return TTL_DIRECT if any(m.get("etat") == "LIVE" for m in (_lv["d"] or [])) else 20


def live():
    """Scores du jour : la feuille de match pour les rencontres commencees."""
    if _lv["d"] is not None and time.time() - _lv["t"] < _lv_ttl():
        return _lv["d"]
    if rapide.en_visite() and (_lv["d"] is not None or _lc["d"] is not None):
        rapide.a_cote("direct liiga", live, 0.7 if time.time() - _lv["t"] > 60 else 0)
        return _lv["d"] if _lv["d"] is not None else _lc["d"].get("live")
    with _lk_lv:
        if _lv["d"] is not None and time.time() - _lv["t"] < _lv_ttl():
            return _lv["d"]
        L = cached()
        if not L:
            return None
        S, codes = L["S"], L["codes"]
        out = []
        for m in L["live"]:
            r = dict(m)
            r["goals"] = []
            if m["etat"] in ("LIVE", "FINAL"):
                try:
                    d = feuille(S, m["id"], TTL_DIRECT if m["etat"] == "LIVE" else 900)
                    g = d.get("game") if isinstance(d, dict) and isinstance(d.get("game"), dict) else d
                    if isinstance(g, dict):
                        h, a = g.get("homeTeam") or {}, g.get("awayTeam") or {}
                        r["sd"], r["se"] = int(_n(h.get("goals"))), int(_n(a.get("goals")))
                        r["etat"] = _etat(g)
                        r["per"] = int(_n(g.get("currentPeriod")))
                        r["clock"] = _horloge(g)
                        r["goals"] = _buts(g, codes)
                except Exception as e:
                    print("Liiga feuille KO", m["id"], type(e).__name__, e)
            out.append(r)
        _lv["d"], _lv["t"] = out, time.time()
        return out


_eqd = {}


def equipe(code):
    """Les 10 derniers matchs d'une equipe, avec les buts (et les penalites si dispo)."""
    c = _eqd.get(code)
    if c and time.time() - c[0] < 300:
        return c[1]
    L = cached()
    if not L or code not in L["eq"]:
        return None
    S, codes = L["S"], L["codes"]
    ids_s = {str(g.get("id")) for g in calendrier_series(S)}
    jeux = sorted((_match(g, codes) for g in tous(S)), key=lambda g: g["t"] or "")
    mine = [g for g in jeux if g["etat"] == "FINAL" and code in (g["dom"], g["ext"])][-10:]
    rows = []
    for g in mine:
        home = g["dom"] == code
        ts, os_ = (g["sd"], g["se"]) if home else (g["se"], g["sd"])
        row = {"date": g["jour"], "opp": g["ext"] if home else g["dom"], "home": home, "tS": ts, "oS": os_,
               "win": ts > os_, "fin": "REGULAR" not in g["fin"], "goals": [], "pens": [], "shots": None,
               "pp": None, "det": False, "dsrc": "Liiga", "gt": 3 if str(g["id"]) in ids_s else 2}
        try:
            d = feuille(S, g["id"], 86400)
            gg = d.get("game") if isinstance(d, dict) and isinstance(d.get("game"), dict) else d
            if isinstance(gg, dict):
                row["goals"] = _buts(gg, codes)
                h, a = gg.get("homeTeam") or {}, gg.get("awayTeam") or {}
                me, op = (h, a) if home else (a, h)
                noms = {}
                for cote in ("homeTeamPlayers", "awayTeamPlayers"):
                    for p in d.get(cote) or []:
                        if isinstance(p, dict):
                            noms[str(p.get("id"))] = _nom(p)
                for cote, t in (("h", h), ("a", a)):
                    cc = codes.get(str(t.get("teamId") or ""), "")
                    for v in t.get("penaltyEvents") or []:
                        if isinstance(v, dict):
                            row["pens"].append({"eq": cc, "j": noms.get(str(v.get("playerId")), ""),
                                                "type": str(v.get("penaltyFaultName") or "").lower(),
                                                "min": v.get("penaltyMinutes"), "per": v.get("period") or "",
                                                "t": _tps(v.get("gameTime"), v.get("period") or 1)})
                row["pp"] = {"t": int(_n(me.get("powerplayGoals"))), "o": int(_n(op.get("powerplayGoals"))),
                             "c": "%d/%d" % (_n(me.get("powerplayGoals")), _n(me.get("powerplayInstances")))}
                row["det"] = True
        except Exception as e:
            print("Liiga equipe KO", g["id"], type(e).__name__, e)
        rows.append(row)
    rows.reverse()
    _eqd[code] = (time.time(), rows)
    return rows


def joueurs():
    """Index de tous les joueurs de la ligue, pour la recherche."""
    L = cached()
    if not L:
        return None
    num = {}
    for tid, c in L["codes"].items():
        num[tid.split(":")[0]] = c
    out = []
    for p in stats_joueurs(L["S"]):
        c = num.get(str(p.get("teamId")))
        if not c:
            continue
        out.append({"id": str(p.get("playerId")), "n": _nom(p), "t": c, "no": p.get("jersey"),
                    "pos": "G" if p.get("goalkeeper") else ("D" if str(p.get("role") or "").upper().startswith("P") else "F"),
                    "ph": p.get("pictureUrl") or ""})
    out.sort(key=lambda x: x["n"])
    return out


_jd = {}
SEM = []          # les matchs plus lointains, sans calcul : [(domicile, exterieur, heure)]


def joueur(pid):
    """Fiche d'un joueur : stats de la saison + bio tiree d'une feuille de match."""
    pid = str(pid)
    c = _jd.get(pid)
    if c and time.time() - c[0] < 1800:
        return c[1]
    L = cached()
    if not L:
        return None
    S = L["S"]
    st = None
    for p in stats_joueurs(S):
        if str(p.get("playerId")) == pid:
            st = p
            break
    if not st:
        return None
    num = {}
    for tid, cc in L["codes"].items():
        num[tid.split(":")[0]] = cc
    code = num.get(str(st.get("teamId")), "")
    gp = _n(st.get("playedGames")) or _n(st.get("games"))
    eqi = (L["eq"].get(code) or {})

    def S_(i, t, v):
        return {"id": i, "t": t, "v": v}
    fiche = {"id": pid, "n": _nom(st), "t": code, "teamn": eqi.get("nom") or code, "teamlogo": eqi.get("logo") or "",
             "no": st.get("jersey"),
             "pos": "G" if st.get("goalkeeper") else ("D" if str(st.get("role") or "").upper().startswith("P") else "F"),
             "ph": st.get("pictureUrl") or "", "c": st.get("nationality") or "", "flag": "",
             "age": None, "bd": None, "cm": None, "kg": None, "stick": "", "nk": None, "clubs": [],
             "g": int(_n(st.get("goals"))), "a": int(_n(st.get("assists"))),
             "stats": [S_("gp", "Matchs", int(gp)), S_("g", "Buts", int(_n(st.get("goals")))),
                       S_("a", "Passes", int(_n(st.get("assists")))), S_("pts", "Points", int(_n(st.get("points")))),
                       S_("pm", "Difference +/-", int(_n(st.get("plusMinus")))),
                       S_("pim", "Minutes de penalite", int(_n(st.get("penaltyMinutes")))),
                       S_("sog", "Tirs", int(_n(st.get("shots")))),
                       S_("ppg", "Buts en superiorite", int(_n(st.get("powerplayGoals")))),
                       S_("gw", "Buts vainqueurs", int(_n(st.get("winningGoals")))),
                       S_("toi", "Temps de glace par match", _tps_min(st.get("timeOnIceAvg")))],
             "games": []}
    # ses 10 derniers matchs, avec ses buts et ses passes
    try:
        jeux = [_match(g, L["codes"]) for g in calendrier(S)]
        brut = {g.get("id"): g for g in calendrier(S)}
        mine = [g for g in jeux if g["etat"] == "FINAL" and code in (g["dom"], g["ext"])][-10:]
        for g in mine:
            src = brut.get(g["id"]) or {}
            nb = na = 0
            for cote in ("homeTeam", "awayTeam"):
                for b_ in (src.get(cote) or {}).get("goalEvents") or []:
                    if not isinstance(b_, dict):
                        continue
                    if str(b_.get("scorerPlayerId")) == pid:
                        nb += 1
                    if any(str(x) == pid for x in (b_.get("assistantPlayerIds") or [])):
                        na += 1
            home = g["dom"] == code
            ts, os_ = (g["sd"], g["se"]) if home else (g["se"], g["sd"])
            fiche["games"].append({"d": g["jour"], "o": g["ext"] if home else g["dom"], "h": home,
                                   "res": "V" if ts > os_ else "D", "fin": "" if "REGULAR" in g["fin"] else ("SO" if "WINNING_SHOT" in g["fin"] else "OT"),
                                   "sc": "%d-%d" % (ts, os_), "g": nb, "a": na, "p": nb + na, "s": None, "toi": ""})
        fiche["games"].reverse()
    except Exception as e:
        print("Liiga matchs joueur KO", pid, type(e).__name__, e)
    # bio : dans la feuille du dernier match de son equipe
    try:
        jeux = [_match(g, L["codes"]) for g in calendrier(S)]
        mine = [g for g in jeux if g["etat"] in ("FINAL", "LIVE") and code in (g["dom"], g["ext"])]
        if mine:
            d = feuille(S, mine[-1]["id"], 86400)
            for cote in ("homeTeamPlayers", "awayTeamPlayers"):
                for p in d.get(cote) or []:
                    if isinstance(p, dict) and str(p.get("id")) == pid:
                        fiche["bd"] = p.get("dateOfBirth")
                        fiche["cm"] = p.get("height")
                        fiche["kg"] = p.get("weight")
                        fiche["c"] = p.get("nationality") or fiche["c"]
                        fiche["stick"] = p.get("handedness") or ""
                        fiche["ville"] = p.get("placeOfBirth") or ""
                        fiche["cap"] = bool(p.get("captain"))
                        if not fiche["ph"]:
                            fiche["ph"] = p.get("pictureUrl") or ""
                        bd = str(p.get("dateOfBirth") or "")[:10]
                        if len(bd) == 10:
                            n = datetime.now(timezone.utc)
                            y, m, j = int(bd[:4]), int(bd[5:7]), int(bd[8:10])
                            fiche["age"] = n.year - y - ((n.month, n.day) < (m, j))
                        break
    except Exception as e:
        print("Liiga bio KO", pid, type(e).__name__, e)
    _jd[pid] = (time.time(), fiche)
    return fiche
