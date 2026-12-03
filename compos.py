# -*- coding: utf-8 -*-
# ============ COMPOSITIONS ET BLESSES (NHL, KHL, Liiga) ============
# Composition officielle des qu'elle est publiee, sinon composition probable
# (effectif actuel moins les blesses connus). Rafraichie en continu.
import threading, time, unicodedata
from datetime import datetime, timezone

H = {}  # outils passes par serveur.py


def init(**kw):
    H.update(kw)


def _nrm(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return "".join(c if c.isalnum() else " " for c in s).split()


def _txt(v):
    if isinstance(v, dict):
        return str(v.get("default") or v.get("fr") or "")
    return str(v or "")


def _heure():
    return datetime.now(H["FUSEAU"]).strftime("%H:%M")


_cache = {}
_lk = threading.Lock()


def _memo(cle, ttl, f):
    c = _cache.get(cle)
    if c and time.time() - c[0] < ttl:
        return c[1]
    v = f()
    with _lk:
        _cache[cle] = (time.time(), v)
        if len(_cache) > 300:
            for k in sorted(_cache, key=lambda x: _cache[x][0])[:100]:
                _cache.pop(k, None)
    return v


STATUTS = {"day-to-day": "Incertain", "out": "Absent", "injured reserve": "Réserve des blessés",
           "long-term injured reserve": "Réserve longue durée", "suspension": "Suspendu", "suspended": "Suspendu",
           "questionable": "Incertain", "doubtful": "Peu probable", "probable": "Probable"}
LIEUX = {"knee": "genou", "upper body": "haut du corps", "lower body": "bas du corps", "ankle": "cheville",
         "shoulder": "épaule", "head": "tête", "concussion": "commotion", "hand": "main", "wrist": "poignet",
         "foot": "pied", "back": "dos", "groin": "aine", "hip": "hanche", "illness": "maladie", "leg": "jambe",
         "arm": "bras", "elbow": "coude", "neck": "cou", "face": "visage", "finger": "doigt", "thumb": "pouce",
         "abdomen": "abdomen", "ribs": "côtes", "personal": "raison personnelle", "undisclosed": "non précisé"}


def _fr(x, table):
    k = str(x or "").strip().lower()
    return table.get(k, str(x or "").strip())


# ------------------------------------------------------------------ NHL
def nhl_blesses():
    """Tous les blesses NHL (ESPN), ranges par equipe : {abreviation: [...]}"""
    def go():
        d = H["req"].get("https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/injuries",
                         headers=H["UA"], timeout=30).json()
        eq = H["eq_nhl"]() or {}
        noms = {}
        for ab, t in eq.items():
            w = _nrm(t.get("nom"))
            noms[" ".join(w)] = ab
            if w:
                noms.setdefault(w[-1], ab)
        out = {}
        for e in d.get("injuries") or []:
            w = _nrm(e.get("displayName"))
            ab = noms.get(" ".join(w)) or (noms.get(w[-1]) if w else None)
            if not ab:
                continue
            L = out.setdefault(ab, [])
            for x in e.get("injuries") or []:
                a = x.get("athlete") or {}
                det = x.get("details") if isinstance(x.get("details"), dict) else {}
                typ = (x.get("type") or {}).get("description") if isinstance(x.get("type"), dict) else x.get("type")
                lieu = det.get("type") or det.get("location") or ""
                L.append({"n": a.get("displayName") or ((a.get("firstName") or "") + " " + (a.get("lastName") or "")).strip(),
                          "s": _fr(x.get("status") or typ, STATUTS), "lieu": _fr(lieu, LIEUX),
                          "retour": (det.get("returnDate") or "")[:10], "com": (x.get("shortComment") or "")[:200],
                          "date": (x.get("date") or "")[:10]})
        return out
    try:
        return _memo("nhl_blesses", 1200, go)
    except Exception as e:
        print("blesses NHL KO", type(e).__name__, e)
        c = _cache.get("nhl_blesses")
        return c[1] if c else None


GROUPES = (("F", "Attaquants"), ("D", "Défenseurs"), ("G", "Gardiens"))


def _pos(p):
    p = str(p or "").upper()
    if p.startswith("G"):
        return "G"
    if p.startswith("D") or p in ("LD", "RD") or "DEFENSE" in p:
        return "D"
    return "F"


def _grouper(joueurs):
    out = []
    for k, t in GROUPES:
        L = [j for j in joueurs if j["pos"] == k]
        if L:
            L.sort(key=lambda j: (int(j["no"]) if str(j.get("no") or "").isdigit() else 99))
            out.append({"t": t, "j": L})
    return out


def _bless_nom(L):
    return {" ".join(_nrm(b["n"])) for b in (L or [])}


def nhl_compo(gid, dom, ext, gardiens=None):
    def go():
        ttl_info = {}
        pbp = H["getj"](H["NHL"] + "/gamecenter/" + str(gid) + "/play-by-play")
        try:
            rr = H["getj"](H["NHL"] + "/gamecenter/" + str(gid) + "/right-rail")
        except Exception:
            rr = {}
        etat = pbp.get("gameState") or ""
        tid = {}
        for cote in ("homeTeam", "awayTeam"):
            t = pbp.get(cote) or {}
            tid[t.get("id")] = _txt(t.get("abbrev")) or (dom if cote == "homeTeam" else ext)
        spots = pbp.get("rosterSpots") or []
        gi = (rr or {}).get("gameInfo") or {}
        bl = nhl_blesses() or {}
        idx = {}
        try:
            for p in (H["roster_nhl"]() or []):
                idx.setdefault(p.get("t"), []).append(p)
        except Exception:
            pass
        equipes = []
        for c, cote in ((ext, "awayTeam"), (dom, "homeTeam")):
            mes = [s for s in spots if tid.get(s.get("teamId")) == c]
            scr = []
            for x in ((gi.get(cote) or {}).get("scratches") or []):
                scr.append({"n": (_txt(x.get("firstName")) + " " + _txt(x.get("lastName"))).strip() or _txt(x.get("name")),
                            "s": "Écarté du match", "lieu": "", "retour": "", "com": ""})
            if mes:
                J = [{"id": s.get("playerId"), "n": (_txt(s.get("firstName")) + " " + _txt(s.get("lastName"))).strip(),
                      "no": s.get("sweaterNumber"), "pos": _pos(s.get("positionCode")), "ph": s.get("headshot") or ""} for s in mes]
                equipes.append({"c": c, "statut": "officielle", "groupes": _grouper(J), "absents": scr + (bl.get(c) or []),
                                "coach": _txt(((gi.get(cote) or {}).get("headCoach") or {}).get("default") if isinstance((gi.get(cote) or {}).get("headCoach"), dict) else (gi.get(cote) or {}).get("headCoach")),
                                "note": "Feuille de match officielle déposée par l'équipe."})
            else:
                out = _bless_nom(bl.get(c))
                J = [{"id": p.get("id"), "n": p.get("n"), "no": p.get("no"), "pos": _pos(p.get("p")), "ph": p.get("ph") or ""}
                     for p in idx.get(c, []) if " ".join(_nrm(p.get("n"))) not in out]
                g = (gardiens or {}).get(c)
                for j in J:
                    if j["pos"] == "G" and g and " ".join(_nrm(j["n"])) == " ".join(_nrm(g)):
                        j["tag"] = "titulaire probable"
                equipes.append({"c": c, "statut": "probable", "groupes": _grouper(J), "absents": bl.get(c) or [],
                                "coach": "", "note": "Effectif actuel, sans les blessés connus. La feuille officielle arrive environ 1 h avant le match."})
        return {"etat": etat, "equipes": equipes, "source": "NHL + ESPN"}
    return _memo("nhl:" + str(gid), 90, go)


# ------------------------------------------------------------------ KHL
def _krole(r):
    r = str(r or "").lower()
    return "G" if r.startswith("goal") else ("D" if r.startswith("def") else "F")


def khl_compo(eid, dom, ext):
    def go():
        d = H["kd"](H["kget"]("/event_v2.json", {"id": eid, "locale": "en"}))
        kc = H["k_cached"]() or {}
        etat = d.get("game_state_key") or ""
        equipes = []
        for c, cote in ((ext, "team_b"), (dom, "team_a")):
            t = d.get(cote) or {}
            sf = [H["khl_unwrap"](x) for x in (t.get("start_fives") or [])]
            sf = [x for x in sf if isinstance(x, dict)]
            pl = [H["khl_unwrap"](x) for x in (t.get("players") or [])]
            pl = [x for x in pl if isinstance(x, dict)]
            ids5 = {str(x.get("id")) for x in sf}
            if pl or sf:
                J = [{"id": str(x.get("id")), "n": x.get("name") or "?", "no": x.get("shirt_number"), "pos": _krole(x.get("role_key")),
                      "ph": x.get("image") or "", "tag": "cinq de départ" if str(x.get("id")) in ids5 else ""} for x in (pl or sf)]
                G = _grouper(J)
                if sf:
                    G.insert(0, {"t": "Cinq de départ", "j": [j for j in J if j["tag"]]})
                equipes.append({"c": c, "statut": "officielle", "groupes": G, "absents": [], "coach": "",
                                "note": "Composition officielle publiée par la KHL."})
            else:
                J = [{"id": p["id"], "n": p["n"], "no": p.get("no"), "pos": p.get("pos") or "F", "ph": p.get("ph") or ""}
                     for p in (kc.get("players") or {}).values() if p.get("t") == c]
                equipes.append({"c": c, "statut": "probable", "groupes": _grouper(J), "absents": [], "coach": "",
                                "note": "Effectif de la saison. La KHL ne publie pas de liste des blessés ; la composition officielle arrive peu avant le match."})
        return {"etat": etat, "equipes": equipes, "source": "KHL"}
    return _memo("khl:" + str(eid), 90, go)


# ------------------------------------------------------------------ Liiga
def _lpos(p):
    r = str(p.get("roleCode") or p.get("role") or "").upper()
    if r.startswith("G") or "GOAL" in r or r == "M":
        return "G"
    if r in ("LD", "RD", "D", "P") or "DEFENSE" in r:
        return "D"
    return "F"


LIGNES = {"1": "1re ligne", "2": "2e ligne", "3": "3e ligne", "4": "4e ligne", "5": "5e ligne"}


def liiga_blesses(code):
    L = H["liiga"]
    lc = L.cached() or {}
    num = {tid.split(":")[0]: c for tid, c in (lc.get("codes") or {}).items()}
    out = []
    for p in L.stats_joueurs(lc.get("S") or L.saison()):
        if num.get(str(p.get("teamId"))) == code and (p.get("injured") or p.get("suspended")):
            out.append({"n": ((p.get("firstName") or "") + " " + (p.get("lastName") or "")).strip(),
                        "s": "Suspendu" if p.get("suspended") and not p.get("injured") else "Blessé", "lieu": "", "retour": "", "com": ""})
    return out


def liiga_compo(gid, dom, ext):
    def go():
        L = H["liiga"]
        lc = L.cached() or {}
        S = lc.get("S") or L.saison()
        d = L.feuille(S, gid, 90)
        g = d.get("game") if isinstance(d.get("game"), dict) else {}
        etat = "LIVE" if g.get("started") and not g.get("ended") else ("FINAL" if g.get("ended") else "FUT")
        num = {tid.split(":")[0]: c for tid, c in (lc.get("codes") or {}).items()}
        equipes = []
        for c, cote in ((ext, "awayTeamPlayers"), (dom, "homeTeamPlayers")):
            P = [p for p in (d.get(cote) or []) if isinstance(p, dict)]
            abs_ = [{"n": ((p.get("firstName") or "") + " " + (p.get("lastName") or "")).strip(),
                     "s": "Blessé" if p.get("injured") else ("Suspendu" if p.get("suspended") else "Retiré"), "lieu": "", "retour": "", "com": ""}
                    for p in P if p.get("injured") or p.get("suspended") or p.get("removed")]
            ok = [p for p in P if not (p.get("injured") or p.get("suspended") or p.get("removed"))]
            if ok:
                J = [{"id": str(p.get("id")), "n": ((p.get("firstName") or "") + " " + (p.get("lastName") or "")).strip(),
                      "no": p.get("jersey"), "pos": _lpos(p), "ph": p.get("pictureUrl") or "", "line": str(p.get("line") or ""),
                      "tag": "capitaine" if p.get("captain") else ("assistant" if p.get("alternateCaptain") else "")} for p in ok]
                G = []
                gk = [j for j in J if j["pos"] == "G"]
                if gk:
                    G.append({"t": "Gardiens", "j": gk})
                lignes = sorted({j["line"] for j in J if j["pos"] != "G" and j["line"] not in ("", "0", "None")})
                for li in lignes:
                    G.append({"t": LIGNES.get(li, "Ligne " + li), "j": sorted([j for j in J if j["pos"] != "G" and j["line"] == li], key=lambda j: (j["pos"] != "D", j["n"]))})
                reste = [j for j in J if j["pos"] != "G" and j["line"] in ("", "0", "None")]
                if reste:
                    G.append({"t": "Autres joueurs", "j": reste})
                equipes.append({"c": c, "statut": "officielle", "groupes": G, "absents": abs_ or liiga_blesses(c), "coach": "",
                                "note": "Composition officielle publiée par la Liiga, ligne par ligne."})
            else:
                bl = liiga_blesses(c)
                out = {" ".join(_nrm(b["n"])) for b in bl}
                J = []
                for p in L.stats_joueurs(S):
                    if num.get(str(p.get("teamId"))) != c:
                        continue
                    nm = ((p.get("firstName") or "") + " " + (p.get("lastName") or "")).strip()
                    if " ".join(_nrm(nm)) in out or p.get("removed") or p.get("current") is False:
                        continue
                    J.append({"id": str(p.get("playerId")), "n": nm, "no": p.get("jersey"),
                              "pos": "G" if p.get("goalkeeper") else ("D" if str(p.get("role") or "").upper().startswith("P") else "F"),
                              "ph": p.get("pictureUrl") or ""})
                equipes.append({"c": c, "statut": "probable", "groupes": _grouper(J), "absents": bl, "coach": "",
                                "note": "Effectif actuel sans les blessés et suspendus. Les lignes officielles arrivent avant le match."})
        return {"etat": etat, "equipes": equipes, "source": "Liiga"}
    return _memo("liiga:" + str(gid), 90, go)


def blesses_equipe(lg, ab):
    if lg == "nhl":
        b = nhl_blesses()
        return None if b is None else (b.get(ab) or [])
    if lg == "liiga":
        return liiga_blesses(ab)
    return []
