# -*- coding: utf-8 -*-
# =====================================================================
#  ROBOT ANTI-VEILLE  -  NHL/KHL Analyzer by xLeo62
#
#  A mettre sur GitHub a cote de serveur.py (meme dossier).
#  serveur.py le demarre tout seul s'il le trouve.
#
#  1) Anti-veille : toutes les 10 minutes, le robot visite l'adresse
#     publique du site. Render ne voit donc jamais 15 minutes sans
#     visite et ne met plus le serveur en veille.
#  2) Prechauffage : le robot rafraichit les donnees en arriere-plan
#     (scores en direct, matchs, classement, KHL...). Quand quelqu'un
#     ouvre le site, tout est deja pret : aucune attente.
#
#  Etat du robot : ouvre  https://ton-site.onrender.com/robot
# =====================================================================
import os, threading, time, urllib.request
from datetime import datetime, timezone, timedelta

PING_S = int(os.environ.get("ROBOT_PING_S") or 600)   # 10 minutes (Render s'endort apres 15)
ADRESSE_DU_SITE = "https://analyzer-68p7.onrender.com"  # utilisee seulement sur Render, si Render ne donne pas l'adresse
ETAT = {"actif": False, "depart": None, "url": "", "ping": {"n": 0, "ok": 0, "t": None, "res": "", "next": None}, "taches": {}}
_lk = threading.Lock()


def _maintenant():
    return time.time()


def adresse_publique():
    # Render donne lui-meme l'adresse du site dans RENDER_EXTERNAL_URL
    u = (os.environ.get("ROBOT_URL") or os.environ.get("RENDER_EXTERNAL_URL") or (ADRESSE_DU_SITE if os.environ.get("RENDER") else "")).strip().rstrip("/")
    return u if u.startswith(("http://", "https://")) else ""


def _boucle_ping():
    time.sleep(min(60, PING_S))
    while True:
        p = ETAT["ping"]
        url = ETAT["url"]
        try:
            req = urllib.request.Request(url + "/ping", headers={"User-Agent": "robot-anti-veille"})
            with urllib.request.urlopen(req, timeout=45) as r:
                r.read(64)
                ok = 200 <= r.status < 300
            res = "OK" if ok else "code %d" % r.status
        except Exception as e:
            ok = False
            res = (type(e).__name__ + " " + str(e))[:120]
        with _lk:
            p["n"] += 1
            p["ok"] += 1 if ok else 0
            p["t"] = _maintenant()
            p["res"] = res
            p["next"] = _maintenant() + (PING_S if ok else 60)
        if not ok:
            print("robot : visite anti-veille ratee (" + res + "), nouvel essai dans 1 min")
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
    """taches : liste de (nom, fonction, intervalle en secondes ou fonction qui le donne, attente au depart)."""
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
    print("Robot anti-veille : actif |", ("visite " + ETAT["url"] + (" toutes les %d min" % (PING_S // 60) if PING_S >= 60 else " toutes les %d s" % PING_S)) if ETAT["url"] else "pas d'adresse publique (normal en local)", "|", len(taches), "rafraichissements en fond")
    return ETAT


# ---------------------------- page d'etat ----------------------------
def _heure(ts):
    if not ts:
        return "–"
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
    if s < 60:
        return "il y a %d s" % max(0, s)
    if s < 3600:
        return "il y a %d min" % (s // 60)
    return "il y a %d h %02d" % (s // 3600, (s % 3600) // 60)


def _dans(ts):
    if not ts:
        return ""
    s = int(ts - _maintenant())
    if s <= 0:
        return "en cours"
    return "dans %d s" % s if s < 60 else "dans %d min" % (s // 60)


def etat_json():
    with _lk:
        return {"actif": ETAT["actif"], "depart": ETAT["depart"], "url": ETAT["url"], "ping": dict(ETAT["ping"]),
                "taches": {k: dict(v) for k, v in ETAT["taches"].items()}}


def page_etat():
    e = etat_json()
    p = e["ping"]
    up = int(_maintenant() - e["depart"]) if e["depart"] else 0
    if not e["url"]:
        veille = "<b class='ko'>Adresse publique inconnue</b> : en local c'est normal. Sur Render, l'adresse est donnée automatiquement."
    elif p["n"] == 0:
        veille = "<b>Première visite anti-veille %s</b> (le robot attend que le site soit bien démarré)." % _dans(p["next"])
    elif p["res"] == "OK":
        veille = "<b class='ok'>&#10003; Le site reste éveillé</b> : dernière visite %s (%s), prochaine %s. %d visite%s réussie%s sur %d." % (
            _ilya(p["t"]), _heure(p["t"]), _dans(p["next"]), p["ok"], "s" if p["ok"] > 1 else "", "s" if p["ok"] > 1 else "", p["n"])
    else:
        veille = "<b class='ko'>&#9888; Dernière visite ratée</b> %s : %s. Nouvel essai %s." % (_ilya(p["t"]), _esc(p["res"]), _dans(p["next"]))
    rows = ""
    for nom, t in e["taches"].items():
        if t["n"] == 0:
            etat = "<span class='wait'>démarre %s</span>" % _dans(t["next"])
        elif t["ok"]:
            etat = "<span class='ok'>&#10003; %s</span>" % _ilya(t["t"])
        else:
            etat = "<span class='ko'>&#9888; %s</span><br><small>%s</small>" % (_ilya(t["t"]), _esc(t["err"]))
        rows += "<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (_esc(nom), etat, _dans(t["next"]) if t["n"] else "")
    return ("<!doctype html><html lang='fr'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>"
            "<meta http-equiv='refresh' content='20'><title>Robot anti-veille</title><style>"
            "body{margin:0;padding:16px;background:#ece2cc;color:#2b2217;font-family:Georgia,serif}"
            ".c{max-width:560px;margin:0 auto;background:#fbf5e6;border:2px solid #1d4b78;border-radius:8px;padding:16px;box-shadow:0 0 0 4px #ece2cc,0 0 0 6px #1d4b78}"
            "h1{font-family:Oswald,Impact,sans-serif;letter-spacing:1px;text-transform:uppercase;color:#1d4b78;margin:0 0 4px;font-size:24px}"
            "p{line-height:1.5;margin:10px 0}.ok{color:#2e7d4f}.ko{color:#b3302e}.wait{color:#7c6b54;white-space:nowrap}"
            "table{width:100%%;border-collapse:collapse;margin-top:8px;font-size:14px}td{padding:7px 4px;border-bottom:1px dotted #c9b48a;vertical-align:top}"
            "td:last-child{color:#7c6b54;font-size:12px;text-align:right;white-space:nowrap}small{color:#7c6b54}a{color:#1d4b78}"
            "</style></head><body><div class='c'><h1>&#129302; Robot anti-veille</h1>"
            "<p>Robot en marche depuis <b>%s</b> (démarré à %s, heure de Paris).</p><p>%s</p>"
            "<p style='margin-bottom:0'><b>Données gardées à jour en arrière-plan :</b></p><table>%s</table>"
            "<p><small>Cette page se met à jour toute seule toutes les 20 s. <a href='/'>&larr; Retour au site</a></small></p></div></body></html>") % (
        "%d h %02d min" % (up // 3600, (up % 3600) // 60) if up >= 60 else "%d s" % up, _heure(e["depart"]), veille, rows)


def _esc(x):
    return str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&#39;")
