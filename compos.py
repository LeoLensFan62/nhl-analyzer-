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


# ------------------------------------------------------------------ TRADUCTION des commentaires (anglais -> francais)
# 1) le traducteur gratuit de Google ; 2) s'il ne repond pas : nos propres regles ;
# 3) si la phrase reste en anglais : on ne l'affiche pas (statut, blessure et retour restent en francais).
import re
_TRG = {}            # traductions Google gardees en memoire
_GKO = [0.0]         # heure du dernier refus de Google (on le laisse tranquille 1 h)
JOURS = {"monday": "lundi", "tuesday": "mardi", "wednesday": "mercredi", "thursday": "jeudi", "friday": "vendredi",
         "saturday": "samedi", "sunday": "dimanche"}
MOIS = {"january": "janvier", "february": "février", "march": "mars", "april": "avril", "may": "mai", "june": "juin",
        "july": "juillet", "august": "août", "september": "septembre", "october": "octobre", "november": "novembre",
        "december": "décembre"}
CHIF = {"one": "un", "two": "deux", "three": "trois", "four": "quatre", "five": "cinq", "six": "six", "seven": "sept",
        "eight": "huit", "nine": "neuf", "ten": "dix", "several": "plusieurs", "a few": "quelques", "a couple of": "quelques",
        "a couple": "quelques"}
UNIT = {"week": "semaine", "weeks": "semaines", "day": "jour", "days": "jours", "month": "mois", "months": "mois",
        "game": "match", "games": "matchs", "contest": "match", "contests": "matchs"}
ZONE = {"shoulder": "à l'épaule", "knee": "au genou", "ankle": "à la cheville", "hand": "à la main", "head": "à la tête",
        "lower-body": "au bas du corps", "lower body": "au bas du corps", "upper-body": "au haut du corps",
        "upper body": "au haut du corps", "back": "au dos", "groin": "à l'aine", "hip": "à la hanche", "foot": "au pied",
        "wrist": "au poignet", "elbow": "au coude", "neck": "au cou", "leg": "à la jambe", "arm": "au bras",
        "finger": "au doigt", "thumb": "au pouce", "face": "au visage", "rib": "aux côtes", "ribs": "aux côtes",
        "abdominal": "aux abdominaux", "oblique": "aux obliques", "achilles": "au tendon d'Achille",
        "hamstring": "aux ischio-jambiers", "quad": "à la cuisse", "calf": "au mollet", "eye": "à l'oeil",
        "jaw": "à la mâchoire", "lower-back": "au bas du dos", "chest": "au thorax", "core": "au tronc",
        "foot/ankle": "au pied", "mcl": "au ligament du genou", "acl": "au ligament croisé"}
_ZR = "(" + "|".join(sorted((re.escape(z) for z in ZONE), key=len, reverse=True)) + ")"
_N1 = r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)"
_NB = "(" + _N1 + r"(?:\s*(?:-|to)\s*" + _N1 + ")?|several|a few|a couple of|a couple)"
MOISC = {"jan": "janv.", "feb": "févr.", "mar": "mars", "apr": "avr.", "may": "mai", "jun": "juin", "jul": "juil.",
         "aug": "août", "sep": "sept.", "sept": "sept.", "oct": "oct.", "nov": "nov.", "dec": "déc."}
_UN = r"(weeks?|days?|months?|games?|contests?)"


def _nb(m):
    v = m.strip().lower()
    if v in CHIF:
        return CHIF[v]
    return " à ".join(CHIF.get(x, x) for x in re.split(r"\s*(?:-|\bto\b)\s*", v))


REGLES = [
    (r"^([A-Z][\w.'-]+) \(([^)]+)\)", lambda m: m.group(1) + " (" + _fr(m.group(2), LIEUX) + ")"),
    (r"\bwas transferred from the non-roster list to long-term injured reserve", "est passé de la liste hors effectif à la réserve des blessés longue durée"),
    (r"\b(?:was|has been) (?:transferred|moved|placed|put) (?:to|on) (?:the )?long-term injured reserve", "a été placé sur la réserve des blessés longue durée"),
    (r"\b(?:was|has been) (?:transferred|moved|placed|put) (?:to|on) (?:the )?injured reserve", "a été placé sur la réserve des blessés"),
    (r"\b(?:was|has been) (?:activated|reinstated) (?:off|from) (?:the )?(?:long-term )?injured reserve", "a été réactivé de la réserve des blessés"),
    (r"\bremains on (?:the )?(?:long-term )?injured reserve", "reste sur la réserve des blessés"),
    (r"\bis (?:considered |now |still )?week-to-week", "est absent pour plusieurs semaines"),
    (r"\bis (?:considered |now |still )?day-to-day", "est incertain au jour le jour"),
    (r"\bis (?:considered |now |still )?month-to-month", "est absent pour plusieurs mois"),
    (r"\bis (?:considered )?game-time decision", "sera fixé au dernier moment"),
    (r"\bis a game-time decision", "sera fixé au dernier moment"),
    (r"\bis (?:expected|likely|set|slated) to miss (?:at least |roughly |about |approximately )?" + _NB + r" (?:more |additional )?" + _UN,
     lambda m: "devrait manquer " + _nb(m.group(1)) + " " + UNIT[m.group(2).lower()]),
    (r"\bwill miss (?:at least |roughly |about |approximately )?" + _NB + r" (?:more |additional )?" + _UN,
     lambda m: "manquera " + _nb(m.group(1)) + " " + UNIT[m.group(2).lower()]),
    (r"\b(?:is expected to |will )miss the (?:rest|remainder) of the (?:regular )?season", "manquera le reste de la saison"),
    (r"\b(?:is|was) ruled out for the (?:rest of the )?season", "est forfait pour la saison"),
    (r"\bis out for the season", "est forfait pour la saison"),
    (r"\bis out indefinitely", "est absent pour une durée indéterminée"),
    (r"\b(?:is|has been) ruled out", "est forfait"),
    (r"\bto begin the (\d{4}-\d{2}) (?:regular )?season", r"en début de saison \1"),
    (r"\bwhile recovering from (?:an? |his )?" + _ZR + r" injury", lambda m: "le temps de soigner sa blessure " + ZONE[m.group(1).lower()]),
    (r"\bwhile recovering from (?:an? |his )?" + _ZR + r" surgery", lambda m: "le temps de se remettre d'une opération " + ZONE[m.group(1).lower()]),
    (r"\b(?:an? |his )" + _ZR + r" injury", lambda m: "une blessure " + ZONE[m.group(1).lower()]),
    (r"\b(?:a |his )?concussion", "une commotion cérébrale"),
    (r"\bunderwent (?:successful )?" + _ZR + r" surgery", lambda m: "a été opéré " + ZONE[m.group(1).lower()]),
    (r"\bunderwent (?:successful )?surgery", "a été opéré"),
    (r"\bwill (?:be re-?evaluated|be reassessed|be re-?examined) in " + _NB + " " + _UN,
     lambda m: "sera réexaminé dans " + _nb(m.group(1)) + " " + UNIT[m.group(2).lower()]),
    (r"\b(?:won't|will not) (?:play|suit up|dress|be available)", "ne jouera pas"),
    (r"\b(?:will|is expected to|is likely to|should) (?:play|suit up|dress)", "devrait jouer"),
    (r"\b(?:is expected to|should|is likely to|is set to) return", "devrait revenir"),
    (r"\bis (?:questionable|uncertain)", "est incertain"),
    (r"\bis doubtful", "est peu probable"),
    (r"\bis probable", "est probable"),
    (r"\b(?:will not|won't) travel with the team", "ne voyagera pas avec l'équipe"),
    (r"\bwas a full participant (?:in|at) practice", "s'est entraîné normalement"),
    (r"\b(?:took part in|participated in|skated at|was on the ice for) (?:the )?(?:morning skate|practice|morning practice)", "a participé à l'entraînement"),
    (r"\bremains (?:sidelined|out)", "reste absent"),
    (r"\bis (?:still )?(?:sidelined|out)", "est absent"),
    (r"\bis (?:officially )?listed as", "est annoncé"),
    (r"\b(?:on |for )?(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)'s (?:game|matchup|contest|tilt)",
     lambda m: "pour le match de " + JOURS[m.group(1).lower()]),
    (r"\b(?:against|versus|vs\.?) (?:the )?", "contre "),
    (r"\bretroactive to (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)[a-z]*\.? (\d{1,2})",
     lambda m: "avec effet rétroactif au " + m.group(2) + " " + MOISC[m.group(1).lower()]),
    (r",? (?:head )?coach ([A-Z][\w.'-]*(?: [A-Z][\w.'-]*)*) (?:said|told reporters|announced|confirmed|indicated)",
     r", selon l'entraîneur \1"),
    (r",? (?:the )?([A-Z][\w.'-]*(?: [A-Z][\w.'-]*)*) (?:announced|said|confirmed|reported)\b", r", selon \1"),
    (r",? (?:according to|per|reports?) ", ", selon "),
    (r",? ([A-Z][^,.]+?) reports?\.", r", selon \1."),
    (r"\bof (?=[A-Z])", "de "),
    (r"\b(?:on|this|next|last) (Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b", lambda m: m.group(1)),
    (r"\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b", lambda m: JOURS[m.group(1).lower()]),
    (r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\b", lambda m: MOIS[m.group(1).lower()]),
    (r"\bfor at least\b", "pendant au moins"), (r"\bat least\b", "au moins"),
    (r"\band\b", "et"), (r"\bbut\b", "mais"), (r"\bthe team\b", "l'équipe"),
]
REGLES = [(re.compile(a, re.I if not a.startswith("^(") and "(?=[A-Z])" not in a and "([A-Z]" not in a else 0), b) for a, b in REGLES]
# mots anglais qui, s'il en reste, montrent que la phrase n'a pas ete bien traduite
ANGL = set("is was the to of will has have had be been being with for on in at after his he him from that this but not "
           "game games expected return returned week weeks day days miss missed play played team season injury injured "
           "practice status update head coach said says told before during while recovering skate lineup out it its "
           "available sidelined listed could would should may might there their they than then when which who also "
           "back since last next return expected considered upcoming already".split())


def _regles(t):
    s = t.strip()
    for rx, rep in REGLES:
        s = rx.sub(rep, s)
    s = re.sub(r"\s+,", ",", re.sub(r"\s{2,}", " ", s)).replace(", ,", ",").strip()
    s = re.sub(r"^([^,]+?), selon", r"\1, selon", s)
    s = s.replace("..", ".")
    reste = [w for w in re.findall(r"[^\W\d_]+", s) if w[0].islower() and w.lower() in ANGL]
    return s if not reste else ""


def _google(textes):
    """Traduit une liste de textes d'un coup (None si Google refuse)."""
    if time.time() - _GKO[0] < 3600:
        return None
    out, paquet = [], []
    def envoie(p):
        r = H["req"].get("https://translate.googleapis.com/translate_a/single",
                         params={"client": "gtx", "sl": "en", "tl": "fr", "dt": "t", "q": "\n".join(p)},
                         headers=H.get("UA"), timeout=12)
        if getattr(r, "status_code", 200) != 200:
            raise ValueError("HTTP %s" % getattr(r, "status_code", "?"))
        seg = r.json()[0]
        res = "".join(x[0] for x in seg if x and x[0]).split("\n")
        if len(res) != len(p):
            raise ValueError("decoupage")
        return [x.strip() for x in res]
    try:
        for t in textes:
            if paquet and len("\n".join(paquet + [t])) > 1800:
                out += envoie(paquet); paquet = []
            paquet.append(t)
        if paquet:
            out += envoie(paquet)
        return out
    except Exception as e:
        _GKO[0] = time.time()
        print("traduction Google KO", type(e).__name__, str(e)[:80])
        return None


def _utile(t):
    t = (t or "").strip()
    return len(t) >= 18 and " " in t   # "ir", "ir-nr"... : codes internes, pas des phrases


def traduire(textes):
    """{texte anglais: texte francais} ; '' si on n'a pas su traduire."""
    res, manque = {}, []
    for t in set(textes):
        if not _utile(t):
            res[t] = ""
        elif t in _TRG:
            res[t] = _TRG[t]
        else:
            manque.append(t)
    if manque:
        g = _google(manque)
        for i, t in enumerate(manque):
            if g and g[i]:
                _TRG[t] = res[t] = g[i]
            else:
                res[t] = _regles(t)
        if len(_TRG) > 4000:
            _TRG.clear()
    return res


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
                          "retour": (det.get("returnDate") or "")[:10], "com": (x.get("shortComment") or "").strip(),
                          "date": (x.get("date") or "")[:10]})
        fr = traduire([b["com"] for L in out.values() for b in L])
        for L in out.values():
            for b in L:
                b["com"] = (fr.get(b["com"]) or "")[:320]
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
            if mes and (len(mes) <= 20 or etat not in ("FUT", "PRE", "")):      # (avant la feuille de match, la NHL donne tout l'effectif : 22 ou 23 noms)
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


# ------------------------------------------------------------------ Ligue Magnus
def magnus_compo(gid, dom, ext):
    def go():
        L = H["magnus"]
        a = L.annonces(gid) or {}
        tous = L.joueurs()
        equipes = []
        for c, cote in ((ext, 1), (dom, 0)):
            A = [x for x in a.get("J") or [] if x["cote"] == cote]
            J = [{"id": p["id"], "n": p["n"], "no": p.get("no"), "pos": p.get("pos") or "F", "ph": ""} for p in (A or [p for p in tous if p.get("t") == c])]
            equipes.append({"c": c, "statut": "officielle" if A else "probable", "groupes": _grouper(J), "absents": [], "coach": "",
                            "note": "Composition officielle publiée par la Ligue Magnus." if A else "Effectif de la saison. La Ligue Magnus ne publie pas de liste des blessés ; la composition officielle arrive peu avant le match."})
        return {"etat": a.get("etat") or "FUT", "equipes": equipes, "source": "Ligue Magnus"}
    return _memo("magnus:" + str(gid), 90, go)


def blesses_equipe(lg, ab):
    if lg == "nhl":
        b = nhl_blesses()
        return None if b is None else (b.get(ab) or [])
    if lg == "liiga":
        return liiga_blesses(ab)
    return []
