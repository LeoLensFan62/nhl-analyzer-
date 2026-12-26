# -*- coding: utf-8 -*-
"""La memoire NBA du site (meme idee que nhl_memoire.py et kl_memoire.py).
1) au demarrage : on reprend la memoire la plus recente (celle du depot, nba_depart.json, ou celle gardee en base) ;
2) quand tous les matchs d'une soiree sont finis : on lit leurs feuilles, une par une, avec une pause, et on apprend la soiree d'un coup ;
3) on garde aussi la memoire d'AVANT cette soiree (E0) : les % affiches pour des matchs deja joues restent ceux d'avant le match."""
import json, os, threading, time
from datetime import date, timedelta
import nba_calcul as K, nba_match, nba
ICI = os.path.dirname(os.path.abspath(__file__)); PAUSE = 0.7; ABANDON = 2      # secondes entre deux feuilles ; jours apres lesquels un match sans feuille est laisse
M = {"E": None, "E0": None, "P": None, "src": "", "ok": False, "err": "", "t": 0.0, "lus": 0, "sans": 0, "note": ""}
_lk = threading.Lock(); _lkc = threading.Lock(); _o = {"kv_get": None, "kv_set": None, "apres": None, "dormir": time.sleep}
def init(**kw): _o.update(kw)
def _log(*a): print("memoire NBA :", *a)
def _cle(E): return (E.date or "", E.nb)
def _base(k):
    try:
        kv = _o["kv_get"](k) if _o["kv_get"] else None
        if kv and isinstance(kv[0], dict) and kv[0].get("v") == K.VER: return K.Memoire.importe(K.decompresse(kv[0]["e"]))
    except Exception as e: _log("copie en base illisible", type(e).__name__, str(e)[:80])
    return None
def _reprend():
    """La copie en base, si elle est plus recente (reglages : toujours ceux du depot)."""
    E = M["E"]; b = _base("nba:e")
    if not b or _cle(b) <= _cle(E): return False
    b.C = E.C; b0 = _base("nba:e0"); M["E0"] = b0 if b0 and _cle(b0) < _cle(b) else None
    if M["E0"]: M["E0"].C = E.C
    M["E"] = b; M["src"] = "base"; return True
def charge():
    """Charge la memoire et la preuve (une seule fois). -> True si le calcul peut servir."""
    if M["ok"]: return True
    with _lkc:
        if M["ok"]: return True
        if M["err"] and time.time() - M["t"] < 60: return False
        try:
            with open(os.path.join(ICI, "nba_depart.json"), encoding="utf-8") as f: d = json.load(f)
            M["E"] = K.Memoire.importe(K.decompresse(d["etat"])); M["P"] = d.get("preuve"); M["src"] = "depot"; _reprend(); M["ok"] = True; M["err"] = ""
            _log("prete (%s), %d matchs etudies, a jour jusqu'au %s" % (M["src"], M["E"].nb, M["E"].date))
        except Exception as e: M["err"] = (type(e).__name__ + " " + str(e))[:200]; M["t"] = time.time(); _log("illisible", M["err"])
        return M["ok"]
def pour(n):
    """La memoire a utiliser pour un match du jour n : jamais une memoire qui connait deja ce jour-la."""
    if not charge(): return None
    E, E0 = M["E"], M["E0"]; return E if not E.date or E.date < n or E0 is None else (E0 if E0.date < n else E)
def sauve():
    if not _o["kv_set"]: return
    for k, E in (("nba:e0", M["E0"]), ("nba:e", M["E"])):
        if E: d = E.export(); d["C"] = {}; _o["kv_set"](k, {"v": K.VER, "date": E.date, "nb": E.nb, "e": K.compresse(d)})
def tour():
    """Robot : apprend les soirees finies, dans l'ordre. -> nombre de matchs appris"""
    if not charge() or not _lk.acquire(blocking=False): return 0
    try:
        if M["src"] == "depot" and not M.get("relu"): M["relu"] = 1; _reprend()      # base peut-etre injoignable au tout debut
        n0 = nba.nuit(); fait = 0; j = date.fromisoformat(M["E"].date) + timedelta(days=1)
        for _ in range(4):
            js = j.isoformat()
            if js > n0: break
            L = [m for m in nba.jour(js, 120 if js == n0 else 3600) if m["ty"] in (2, 3, 5) and m["etat"] != "PPD"]; vieux = (date.fromisoformat(n0) - j).days >= ABANDON
            if any(m["etat"] != "FINAL" for m in L):
                if not vieux: M["note"] = "soiree du %s : matchs pas tous finis" % js; break
                L = [m for m in L if m["etat"] == "FINAL"]
            G = []; att = 0
            for m in L:
                try: g = nba.fiche_match(m, 86400)
                except Exception as e: g = None; _log("feuille", m["id"], type(e).__name__, str(e)[:60])
                if g: G.append(g)
                else: att += 1; nba._ca.pop(nba.BASE + "summary?event=" + m["id"], None)
                _o["dormir"](PAUSE)
            if att and not vieux: M["note"] = "soiree du %s : %d feuille(s) pas encore la" % (js, att); break
            if G:
                N = M["E"].copie(); N.C = M["E"].C
                for g in sorted(G, key=lambda g: g["id"]): N.apprend(g)
                N.date = js; M["E0"], M["E"] = M["E"], N; fait += len(G); M["lus"] += len(G)
            else: M["E"].date = js      # jour sans match
            M["sans"] += att; M["note"] = ""; j += timedelta(days=1)
        if fait:
            _log("%d match(s) appris, a jour jusqu'au %s (%d au total)" % (fait, M["E"].date, M["E"].nb))
            try: sauve()
            except Exception as e: _log("sauvegarde KO", type(e).__name__, str(e)[:80])
            if _o["apres"]: _o["apres"]()
        return fait
    finally: _lk.release()
def etat():
    E = M["E"]; return {"ok": M["ok"], "src": M["src"], "nb": E.nb if E else 0, "date": E.date if E else "", "avant": M["E0"].date if M["E0"] else "", "lus": M["lus"], "sans": M["sans"], "note": M["note"], "err": M["err"]}
