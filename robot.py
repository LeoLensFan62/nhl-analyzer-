# -*- coding: utf-8 -*-
# ROBOT ANTI-VEILLE + DIAGNOSTIC LIIGA - NHL/KHL Analyzer by xLeo62
# 1) visite le site toutes les 10 min : Render ne l'endort plus
# 2) rafraichit les donnees en arriere-plan : aucune attente a l'ouverture
# 3) page /robot : etat du robot + diagnostic de l'API finlandaise
import os, json, threading, time, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

PING_S = int(os.environ.get("ROBOT_PING_S") or 600)
ADRESSE_DU_SITE = "https://analyzer-68p7.onrender.com"
LIIGA = "https://liiga.fi/api/v2"
ETAT = {"actif": False, "depart": None, "url": "", "ping": {"n": 0, "ok": 0, "t": None, "res": "", "next": None}, "taches": {}}
DIAG = {"etat": "repos", "rep": None, "t": 0.0}
_lk = threading.Lock()


def _maintenant():
    return time.time()


def adresse_publique():
    u = (os.environ.get("ROBOT_URL") or os.environ.get("RENDER_EXTERNAL_URL") or (ADRESSE_DU_SITE if os.environ.get("RENDER") else "")).strip().rstrip("/")
    return u if u.startswith(("http://", "https://")) else ""


def _boucle_ping():
    time.sleep(min(60, PING_S))
    while True:
        p = ETAT["ping"]
        try:
            req = urllib.request.Request(ETAT["url"] + "/ping", headers={"User-Agent": "robot-anti-veille"})
            with urllib.request.urlopen(req, timeout=45) as r:
                r.read(64)
                ok = 200 <= r.status < 300
            res = "OK" if ok else "code %d" % r.status
        except Exception as e:
            ok, res = False, (type(e).__name__ + " " + str(e))[:120]
        with _lk:
            p["n"] += 1
            p["ok"] += 1 if ok else 0
            p["t"] = _maintenant()
            p["res"] = res
            p["next"] = _maintenant() + (PING_S if ok else 60)
        time.sleep(PING_S if ok else 60)


def _boucle_tache(nom, fn, intervalle, attente):
    st = ETAT["taches"][nom]
    time.sleep(attente)
    while True:
        t0 = _maintenant()
        try:
            fn()
            ok, err = True, ""
        except Exception as e:
            ok, err = False, (type(e).__name__ + " " + str(e))[:120]
        try:
            pause = max(5, float(intervalle() if callable(intervalle) else intervalle))
        except Exception:
            pause = 120
        with _lk:
            st["n"] += 1
            st["ok"] = ok
            st["err"] = err
            st["t"] = _maintenant()
            st["duree"] = round(_maintenant() - t0, 1)
            st["next"] = _maintenant() + pause
        time.sleep(pause)


def demarrer(taches):
    if ETAT["actif"]:
        return ETAT
    ETAT["actif"] = True
    ETAT["depart"] = _maintenant()
    ETAT["url"] = adresse_publique()
    for nom, fn, intervalle, attente in taches:
        ETAT["taches"][nom] = {"n": 0, "ok": None, "err": "", "t": None, "duree": None, "next": _maintenant() + attente}
        threading.Thread(target=_boucle_tache, args=(nom, fn, intervalle, attente), daemon=True).start()
    if ETAT["url"]:
        ETAT["ping"]["next"] = _maintenant() + min(60, PING_S)
        threading.Thread(target=_boucle_ping, daemon=True).start()
    print("Robot anti-veille actif |", ETAT["url"] or "pas d'adresse publique", "|", len(taches), "taches de fond")
    return ETAT


def etat_json():
    with _lk:
        return {"actif": ETAT["actif"], "depart": ETAT["depart"], "url": ETAT["url"], "ping": dict(ETAT["ping"]),
                "taches": {k: dict(v) for k, v in ETAT["taches"].items()}}


# ------------------------- diagnostic Liiga -------------------------
def _forme(x, p=0):
    if isinstance(x, dict):
        if p >= 2:
            return "{" + ",".join(list(x.keys())[:25]) + "}"
        return {k: _forme(v, p + 1) for k, v in list(x.items())[:40]}
    if isinstance(x, list):
        return [_forme(x[0], p + 1)] if x else []
    return type(x).__name__


def _probe(nom, path, params=None, essai=False):
    st = {"nom": nom, "url": path + (("?" + urllib.parse.urlencode(params)) if params else "")}
    if essai:
        st["essai"] = True
    t = time.time()
    try:
        req = urllib.request.Request(LIIGA + st["url"], headers={"User-Agent": "hockey-analyzer/1.0", "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            st["http"] = r.status
        st["ms"] = int((time.time() - t) * 1000)
        st["ko"] = len(raw) // 1024
        st["ok"] = st["http"] == 200
        try:
            return st, json.loads(raw.decode("utf-8", "replace"))
        except Exception:
            st["ok"] = False
            st["texte"] = raw[:200].decode("utf-8", "replace")
            return st, None
    except Exception as e:
        st["ms"] = int((time.time() - t) * 1000)
        st["ok"] = False
        st["http"] = getattr(e, "code", None)
        st["erreur"] = (type(e).__name__ + ": " + str(e))[:200]
        return st, None


def liiga_diag():
    n = datetime.now(timezone.utc)
    S = n.year + 1 if n.month >= 7 else n.year
    rep = {"saison": S, "etapes": [], "resume": {}}
    R = rep["resume"]

    def add(st, j, k=900):
        f = j
        if isinstance(j, list):
            st["n"] = len(j)
            f = j[0] if j else None
        elif isinstance(j, dict):
            st["cles"] = list(j.keys())[:25]
        st["forme"] = _forme(f) if f is not None else None
        st["exemple"] = json.dumps(f, ensure_ascii=False, default=str)[:k] if f is not None else None
        rep["etapes"].append(st)
        return j

    st, j = _probe("Classement", "/standings/", {"season": S})
    sta = add(st, j)
    rows = None
    if isinstance(sta, dict):
        for k in ("season", "runkosarja", "standings", "teams"):
            if isinstance(sta.get(k), list) and sta[k]:
                rows, R["cle_classement"] = sta[k], k
                break
    elif isinstance(sta, list):
        rows, R["cle_classement"] = sta, "(racine)"
    if rows:
        R["equipes"] = len(rows)
        R["exemple_equipes"] = [{"id": t.get("teamId"), "nom": t.get("teamName"), "rang": t.get("ranking"), "mj": t.get("games"),
                                 "v": t.get("wins"), "vp": t.get("overtimeWins"), "dp": t.get("overtimeLosses"), "d": t.get("losses"),
                                 "bp": t.get("goals"), "bc": t.get("goalsAgainst"), "pts": t.get("points"),
                                 "logo": (t.get("teamLogos") or {}).get("darkBg") if isinstance(t.get("teamLogos"), dict) else t.get("teamLogos")}
                                for t in rows[:16] if isinstance(t, dict)]
    st, j = _probe("Matchs de la saison", "/games", {"tournament": "runkosarja", "season": S})
    L = [g for g in add(st, j, 700) if isinstance(g, dict)] if isinstance(j, list) else []
    fin = live = nxt = None
    if L:
        R["matchs"] = len(L)
        ser = {}
        for g in L:
            ser[g.get("serie") or "?"] = ser.get(g.get("serie") or "?", 0) + 1
            if g.get("ended"):
                fin = g
            elif g.get("started"):
                live = live or g
            elif nxt is None:
                nxt = g
        R["series"] = ser

        def gs(g):
            h, a = g.get("homeTeam") or {}, g.get("awayTeam") or {}
            return {"id": g.get("id"), "saison": g.get("season"), "dom": h.get("teamName"), "ext": a.get("teamName"),
                    "score": "%s-%s" % (h.get("goals"), a.get("goals")), "debut": g.get("start"),
                    "commence": g.get("started"), "fini": g.get("ended"), "type_fin": g.get("finishedType")}
        for cle, g in (("dernier_termine", fin), ("en_cours", live), ("prochain", nxt)):
            if g:
                R[cle] = gs(g)
    ref = live or fin
    if ref and ref.get("id") is not None:
        sid = ref.get("season") or S
        st, j = _probe("Feuille d'un match", "/games/%s/%s" % (sid, ref["id"]))
        det = add(st, j, 1200)
        if isinstance(det, dict):
            g = det.get("game") if isinstance(det.get("game"), dict) else det
            h, a = g.get("homeTeam") or {}, g.get("awayTeam") or {}
            gl = [x for x in (h.get("goalEvents") or []) + (a.get("goalEvents") or []) if isinstance(x, dict)]
            pe = (h.get("penaltyEvents") or []) + (a.get("penaltyEvents") or [])
            pl = (det.get("homeTeamPlayers") or []) + (det.get("awayTeamPlayers") or [])
            g0 = gl[0] if gl else None
            nom = lambda p: ((p or {}).get("firstName") or "") + " " + ((p or {}).get("lastName") or "")
            R["feuille"] = {"periode": g.get("currentPeriod"), "periodes": len(g.get("periods") or []), "buts": len(gl),
                            "penalites": len(pe), "joueurs_listes": len(pl), "pp_dom": h.get("powerplayInstances"),
                            "premier_but": {"buteur": nom(g0.get("scorerPlayer")), "id_buteur": g0.get("scorerPlayerId"),
                                            "passeurs": [nom(x) for x in (g0.get("assistantPlayers") or []) if isinstance(x, dict)],
                                            "ids_passeurs": [x.get("playerId") or x.get("id") for x in (g0.get("assistantPlayers") or []) if isinstance(x, dict)],
                                            "periode": g0.get("period"), "temps": g0.get("gameTime"), "types": g0.get("goalTypes")} if g0 else None,
                            "exemple_joueur": {k: v for k, v in (pl[0] or {}).items()
                                               if k in ("id", "firstName", "lastName", "jersey", "role", "picture", "image", "dateOfBirth", "nationality", "height", "weight")} if pl and isinstance(pl[0], dict) else None}
        st, j = _probe("Statistiques d'un match", "/games/stats/%s/%s" % (sid, ref["id"]), None, True)
        add(st, j, 400)
    st, j = _probe("Statistiques des joueurs", "/players/stats/summed/%s/%s/runkosarja/true" % (S, S), {"dataType": "basicStats"})
    ps = add(st, j, 900)
    P = [p for p in ps if isinstance(p, dict)] if isinstance(ps, list) else []
    if P:
        R["joueurs"] = len(P)
        R["gardiens"] = sum(1 for p in P if p.get("goalkeeper"))
        top = sorted([p for p in P if not p.get("goalkeeper")], key=lambda p: -(p.get("points") or 0))[:5]
        R["meilleurs"] = [{"id": p.get("playerId"), "nom": (p.get("firstName") or "") + " " + (p.get("lastName") or ""),
                           "eq": p.get("teamShortName") or p.get("teamId"), "mj": p.get("games"), "b": p.get("goals"),
                           "pa": p.get("assists"), "pts": p.get("points"), "tirs": p.get("shots"), "pm": p.get("plusMinus"),
                           "photo": p.get("picture") or p.get("image")} for p in top]
        R["champs_joueur"] = sorted(P[0].keys())[:60]
        pid = (top[0].get("playerId") or top[0].get("id")) if top else None
        if pid:
            for nm, pa, pr in (("Essai fiche joueur 1", "/players/info", {"playerId": pid}), ("Essai fiche joueur 2", "/players/%s" % pid, None)):
                st, j = _probe(nm, pa, pr, True)
                add(st, j, 400)
    rep["ok"] = sum(1 for e in rep["etapes"] if e.get("ok") and not e.get("essai"))
    rep["total"] = sum(1 for e in rep["etapes"] if not e.get("essai"))
    return rep


def _diag_go():
    try:
        rep = liiga_diag()
    except Exception as e:
        rep = {"erreur": (type(e).__name__ + ": " + str(e))[:300], "etapes": [], "resume": {}}
    with _lk:
        DIAG["rep"], DIAG["t"], DIAG["etat"] = rep, _maintenant(), "fini"


# ------------------------------ page /robot ------------------------------
def _esc(x):
    return str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&#39;")


def _heure(ts):
    if not ts:
        return "-"
    try:
        from zoneinfo import ZoneInfo
        d = datetime.fromtimestamp(ts, ZoneInfo("Europe/Paris"))
    except Exception:
        d = datetime.fromtimestamp(ts, timezone(timedelta(hours=1)))
    return d.strftime("%H:%M:%S")


def _ilya(ts):
    if not ts:
        return "jamais"
    s = int(_maintenant() - ts)
    return "il y a %d s" % max(0, s) if s < 60 else ("il y a %d min" % (s // 60) if s < 3600 else "il y a %d h %02d" % (s // 3600, (s % 3600) // 60))


def _dans(ts):
    if not ts:
        return ""
    s = int(ts - _maintenant())
    return "en cours" if s <= 0 else ("dans %d s" % s if s < 60 else "dans %d min" % (s // 60))


def _diag_html():
    with _lk:
        etat, rep = DIAG["etat"], DIAG["rep"]
        lance = etat == "repos" or (etat == "fini" and rep is not None and not rep.get("ok") and _maintenant() - DIAG["t"] > 120)
        if lance:
            DIAG["etat"] = "en cours"
    if lance:
        threading.Thread(target=_diag_go, daemon=True).start()
        etat = "en cours"
    if etat != "fini" or rep is None:
        return "<h2>Diagnostic Liiga</h2><p class='wait'>Interrogation de liiga.fi en cours, une dizaine de secondes. La page se rafraichit toute seule.</p>"
    et = rep.get("etapes") or []
    ko = [x for x in et if not x.get("ok") and not x.get("essai")]
    if rep.get("erreur"):
        tete = "<p class='ko'><b>Le diagnostic n'a pas pu tourner :</b> %s</p>" % _esc(rep["erreur"])
    elif not et:
        tete = "<p class='ko'><b>Aucune reponse de liiga.fi.</b></p>"
    elif ko:
        tete = "<p class='ko'><b>%s etape(s) sur %s ont fonctionne.</b> Bloque sur : %s (%s)</p>" % (
            rep.get("ok", 0), rep.get("total", 0), _esc(ko[0].get("nom", "")), _esc(ko[0].get("erreur") or ("HTTP " + str(ko[0].get("http")))))
    else:
        tete = "<p class='ok'><b>Tout fonctionne : %s etapes sur %s.</b></p>" % (rep.get("ok", 0), rep.get("total", 0))
    li = ""
    for x in et:
        cl = "ok" if x.get("ok") else ("wait" if x.get("essai") else "ko")
        d = ("HTTP %s" % x.get("http")) if x.get("http") else _esc(str(x.get("erreur", ""))[:40])
        li += "<tr><td class='%s'>%s%s</td><td>%s<br><small>%s ms%s</small></td></tr>" % (
            cl, _esc(x.get("nom", "")), " <small>(essai)</small>" if x.get("essai") else "", d, x.get("ms", "?"),
            (" - %s Ko" % x.get("ko")) if x.get("ko") else "")
    R = rep.get("resume") or {}
    res = ""
    for k, v in (("Saison", rep.get("saison")), ("Equipes", R.get("equipes")), ("Matchs", R.get("matchs")),
                 ("Joueurs", R.get("joueurs")), ("Buts sur la feuille", (R.get("feuille") or {}).get("buts"))):
        if v is not None:
            res += "<tr><td>%s</td><td><b>%s</b></td></tr>" % (k, _esc(v))
    return ("<h2>Diagnostic Liiga</h2>" + tete + "<table>" + li + "</table>" + ("<table>" + res + "</table>" if res else "")
            + "<button id='cp'>Tout copier</button><p><small>Touche le bouton, puis colle le resultat dans la conversation avec Claude.</small></p>"
            + "<textarea id='jj' readonly>" + _esc(json.dumps(rep, ensure_ascii=False, indent=1)) + "</textarea>"
            + "<script>document.getElementById('cp').onclick=function(){var t=document.getElementById('jj'),o=this;t.select();"
              "t.setSelectionRange(0,999999);var f=function(){try{document.execCommand('copy');o.textContent='Copie !';}"
              "catch(e){o.textContent='Selectionne le texte ci-dessous et copie-le';}};"
              "try{navigator.clipboard.writeText(t.value).then(function(){o.textContent='Copie !';},f);}catch(e){f();}};</script>")


def page_etat():
    e = etat_json()
    p = e["ping"]
    up = int(_maintenant() - e["depart"]) if e["depart"] else 0
    if not e["url"]:
        veille = "<b class='ko'>Adresse publique inconnue</b> : normal en local."
    elif p["n"] == 0:
        veille = "<b>Premiere visite anti-veille %s.</b>" % _dans(p["next"])
    elif p["res"] == "OK":
        veille = "<b class='ok'>Le site reste eveille</b> : derniere visite %s (%s), prochaine %s. %d sur %d reussies." % (
            _ilya(p["t"]), _heure(p["t"]), _dans(p["next"]), p["ok"], p["n"])
    else:
        veille = "<b class='ko'>Derniere visite ratee</b> %s : %s. Nouvel essai %s." % (_ilya(p["t"]), _esc(p["res"]), _dans(p["next"]))
    rows = ""
    for nom, t in e["taches"].items():
        if t["n"] == 0:
            s = "<span class='wait'>demarre %s</span>" % _dans(t["next"])
        elif t["ok"]:
            s = "<span class='ok'>%s</span>" % _ilya(t["t"])
        else:
            s = "<span class='ko'>%s</span><br><small>%s</small>" % (_ilya(t["t"]), _esc(t["err"]))
        rows += "<tr><td>%s</td><td>%s<br><small>%s</small></td></tr>" % (_esc(nom), s, _dans(t["next"]) if t["n"] else "")
    liiga = _diag_html()
    fini = DIAG["etat"] == "fini" and DIAG["rep"] is not None
    return ("<!doctype html><html lang='fr'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>"
            "%s<title>Robot anti-veille</title><style>*{box-sizing:border-box}"
            "body{margin:0;padding:16px;background:#ece2cc;color:#2b2217;font-family:Georgia,serif;overflow-wrap:break-word}"
            ".c{max-width:560px;margin:0 auto;background:#fbf5e6;border:2px solid #1d4b78;border-radius:8px;padding:16px}"
            "h1,h2{font-family:Oswald,Impact,sans-serif;letter-spacing:1px;text-transform:uppercase;color:#1d4b78;margin:0 0 4px}"
            "h2{font-size:18px;margin-top:22px;border-top:3px double #c9b48a;padding-top:14px}"
            "p{line-height:1.5}.ok{color:#2e7d4f}.ko{color:#b3302e}.wait{color:#7c6b54}"
            "table{width:100%%;table-layout:fixed;border-collapse:collapse;margin-top:8px;font-size:14px}"
            "td{padding:7px 4px;border-bottom:1px dotted #c9b48a;vertical-align:top;word-break:break-word}"
            "td:last-child{color:#7c6b54;font-size:12px;text-align:right;width:40%%}small{color:#7c6b54}a{color:#1d4b78}"
            "button{width:100%%;padding:15px;font-size:16px;font-weight:700;border:0;border-radius:8px;background:#1d4b78;color:#fbf5e6;margin-top:10px}"
            "textarea{width:100%%;height:140px;background:#2b2217;color:#9fd6b4;border:1px solid #c9b48a;border-radius:6px;font-family:monospace;font-size:10px;padding:8px}"
            "</style></head><body><div class='c'><h1>Robot anti-veille</h1>"
            "<p>En marche depuis <b>%s</b> (demarre a %s, heure de Paris).</p><p>%s</p>"
            "<p><b>Donnees gardees a jour en arriere-plan :</b></p><table>%s</table>%s"
            "<p><small>%s<a href='/'>Retour au site</a></small></p></div></body></html>") % (
        "" if fini else "<meta http-equiv='refresh' content='10'>",
        "%d h %02d min" % (up // 3600, (up % 3600) // 60) if up >= 60 else "%d s" % up, _heure(e["depart"]), veille, rows,
        liiga, "" if fini else "Cette page se met a jour toute seule. ")