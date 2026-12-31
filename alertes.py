# -*- coding: utf-8 -*-
# =====================================================================
#  MES JOUEURS ET LES ALERTES SUR LE TELEPHONE  -  hockey, basket et foot
#
#  - une etoile sur la fiche d'un joueur : il va dans « Mes joueurs » ;
#  - alertes (si la personne les active) : « il a marque », « il ne joue pas »,
#    ses tickets, suivis jusqu'au bout (voir veille.py), et le rendez-vous du
#    soir : deux messages par jour, a l'heure choisie (voir rdv.py).
#  Rien a installer sur le serveur : la signature demandee par Google,
#  Mozilla et Apple est faite ici, en Python pur. Le message lui-meme ne passe
#  pas par eux : ils reveillent seulement le telephone, qui vient le lire ici.
#  Aucun nom, aucune adresse e-mail, aucune adresse IP n'est garde : juste
#  l'adresse de reveil donnee par le navigateur, la liste des joueurs suivis et
#  les paris des tickets en cours.
# =====================================================================
import base64, hashlib, hmac, json, os, re, secrets, threading, time, urllib.parse
from datetime import datetime, timedelta, timezone
import rdv, veille

MAX_FAV = 30; MAX_TEL = 400
NUIT = (0, 8)          # de minuit a 8 h : silence (sauf si la personne veut etre reveillee), puis un resume le matin
LIGUES = {"nhl", "khl", "liiga", "magnus", "nba", "tennis"}
H = {}                 # outils donnes par serveur.py (voir init)
CONTACT = (os.environ.get("ALERTES_CONTACT") or os.environ.get("RENDER_EXTERNAL_URL") or "").strip().rstrip("/")      # adresse publique du site, donnee a Apple seulement (iPhone) : il l'exige ; vide = pas d'alertes sur iPhone
if not CONTACT.startswith(("https://", "mailto:")): CONTACT = ""

# ---------------- signature ES256 (courbe P-256) ----------------
_P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
_N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
_G = (0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296, 0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5)

def _dbl(p):
    x, y, z = p
    if not y: return (0, 1, 0)
    d = z * z % _P; g = y * y % _P; b = x * g % _P; a = 3 * (x - d) * (x + d) % _P
    x3 = (a * a - 8 * b) % _P
    return (x3, (a * (4 * b - x3) - 8 * g * g) % _P, ((y + z) ** 2 - g - d) % _P)

def _add(p, q):          # q : point simple (x, y)
    x1, y1, z1 = p; x2, y2 = q
    if not z1: return (x2, y2, 1)
    zz = z1 * z1 % _P; u = x2 * zz % _P; s = y2 * z1 * zz % _P; h = (u - x1) % _P; r = (s - y1) % _P
    if not h: return _dbl(p) if not r else (0, 1, 0)
    hh = h * h % _P; hhh = h * hh % _P; v = x1 * hh % _P; x3 = (r * r - hhh - 2 * v) % _P
    return (x3, (r * (v - x3) - y1 * hhh) % _P, z1 * h % _P)

def _fois(k):
    r = (0, 1, 0)
    for b in bin(k)[2:]:
        r = _dbl(r)
        if b == "1": r = _add(r, _G)
    zi = pow(r[2], -1, _P); z2 = zi * zi % _P
    return (r[0] * z2 % _P, r[1] * z2 * zi % _P)

def b64(b): return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

def publique(d):
    x, y = _fois(d); return b"\x04" + x.to_bytes(32, "big") + y.to_bytes(32, "big")

def signer(d, msg):
    e = int.from_bytes(hashlib.sha256(msg).digest(), "big")
    while True:
        k = secrets.randbelow(_N - 1) + 1; r = _fois(k)[0] % _N
        if not r: continue
        s = pow(k, -1, _N) * (e + r * d) % _N
        if s: return r.to_bytes(32, "big") + s.to_bytes(32, "big")

# ---------------- les reveils ----------------
_lk = threading.RLock()
_CLE = {"d": None, "pub": ""}
_JET = {}              # {service: (jeton, fin)}
ST = {"env": 0, "ko": 0, "t": 0.0, "err": "", "tour": 0.0}
_SERV = re.compile(r"^(?:fcm\.googleapis\.com|updates\.push\.services\.mozilla\.com|web\.push\.apple\.com|[a-z0-9-]+\.push\.apple\.com|[a-z0-9-]+\.notify\.windows\.com)$")

def adresse_ok(ep):
    """Seulement les vrais services d'alertes (Google, Mozilla, Apple, Microsoft) : le serveur n'ecrit nulle part ailleurs."""
    if not isinstance(ep, str) or not 20 < len(ep) <= 700 or not ep.isascii() or re.search(r"[\s\\]", ep): return False
    try: u = urllib.parse.urlsplit(ep); port = u.port
    except ValueError: return False
    return u.scheme == "https" and port is None and "@" not in u.netloc and bool(_SERV.match(u.hostname or "")) and len(u.path) > 1

def _apple(ep): return (urllib.parse.urlsplit(ep).hostname or "").endswith(".apple.com")

def cle():
    with _lk:
        if _CLE["d"] is None:
            c = H["kv_get"]("al:cle"); d = int(c[0], 16) if c and isinstance(c[0], str) else 0
            if not 0 < d < _N:
                d = secrets.randbelow(_N - 1) + 1; H["kv_set"]("al:cle", "%064x" % d)
            _CLE["d"] = d; _CLE["pub"] = b64(publique(d))
        return _CLE

def _jeton(ep):
    u = urllib.parse.urlsplit(ep); aud = "https://" + u.netloc; j = _JET.get(aud); now = int(time.time())
    if not j or j[1] - now < 3600:
        c = {"aud": aud, "exp": now + 12 * 3600}
        if CONTACT and _apple(ep): c["sub"] = CONTACT
        t = b64(b'{"typ":"JWT","alg":"ES256"}') + "." + b64(json.dumps(c, separators=(",", ":")).encode())
        j = (t + "." + b64(signer(cle()["d"], t.encode())), c["exp"]); _JET[aud] = j
    return j[0]

def reveiller(ep):
    """Reveille un telephone. « ok », « parti » (alertes coupees dans le navigateur) ou « ko »."""
    try:
        r = H["post"](ep, headers={"TTL": "7200", "Urgency": "high", "Topic": "joueurs", "Authorization": "vapid t=" + _jeton(ep) + ", k=" + cle()["pub"]}, timeout=10, allow_redirects=False)
        c = r.status_code
    except Exception as e:
        ST["ko"] += 1; ST["err"] = type(e).__name__; return "ko"
    if c in (200, 201, 202, 204): ST["env"] += 1; ST["t"] = time.time(); return "ok"
    ST["ko"] += 1; ST["err"] = "code %d" % c
    return "parti" if c in (404, 410) else "ko"

# ---------------- les telephones ----------------
# Une alerte est liee au lien du site ou elle a ete activee : apres un changement de lien, celles de l'ancien lien ouvriraient une page morte.
ICI = (urllib.parse.urlsplit((os.environ.get("RENDER_EXTERNAL_URL") or "").strip()).hostname or "")
PREMIER_LIEN = "nhl-analyzer-68p7.onrender.com"      # le lien d'avant le 28/12/2026 (les alertes d'alors n'ont pas de « o »)
def _dici(T): return not ICI or (T.get("o") or PREMIER_LIEN) == ICI
TEL = None             # {adresse: {"fav":[...],"opt":{...},"abs":{...},"mat":[...]}}
_MSG = {}              # {adresse: [messages a lire]}
_DER = {}              # {adresse: dernier message lu}

def _tel():
    global TEL
    with _lk:
        if TEL is None:
            T = {}
            for ep, js in H["db"].q("SELECT ep,js FROM alertes", (), "all") or []:
                try: v = json.loads(js)
                except ValueError: continue
                if _dici(v): T[ep] = v
            TEL = T
        return TEL

def _garder(ep):
    H["db"].q("INSERT INTO alertes(ep,js,maj) VALUES(?,?,?) ON CONFLICT(ep) DO UPDATE SET js=excluded.js,maj=excluded.maj", (ep, json.dumps(_tel()[ep], separators=(",", ":"), ensure_ascii=True), int(time.time())))

def _oublier(ep):
    with _lk: _tel().pop(ep, None); _MSG.pop(ep, None); _DER.pop(ep, None)
    H["db"].q("DELETE FROM alertes WHERE ep=?", (ep,))

def _favs(L):
    out = []; vus = set()
    for f in (L if isinstance(L, list) else [])[:MAX_FAV]:
        if not isinstance(f, dict): continue
        lg = str(f.get("lg") or "")[:8]; i = str(f.get("id") or "")[:14]; s = "f" if f.get("s") == "f" else "h"
        if not i.isalnum() or not i.isascii() or not lg.isalnum() or not lg.isascii() or (s == "h" and lg not in LIGUES) or (s, lg, i) in vus: continue
        vus.add((s, lg, i)); out.append({"s": s, "lg": lg, "id": i, "n": " ".join(str(f.get("n") or "?").split())[:50], "eq": str(f.get("eq") or "")[:12]})
    return out

def api(h, b):
    """Toutes les demandes de la page : la cle, s'abonner, changer ses joueurs, se desabonner, lire ses messages."""
    q = b.get("q")
    if q == "cle": return {"ok": True, "cle": cle()["pub"], "ios": 1 if CONTACT else 0}
    if q == "qui": return {"ok": True, "r": _qui(b.get("L"))}
    if q == "rv": return rdv.exemple(b.get("rs"))
    ep = b.get("ep")
    if not adresse_ok(ep): return {"ok": False, "err": "Ce navigateur ne permet pas les alertes."}
    if q == "lire":
        with _lk:
            L = _MSG.pop(ep, None); L = L and ([m for m in L[:-1] if time.time() - m["q"] < 6 * 3600] + L[-1:])      # telephone eteint longtemps : pas les vieux messages
            if L: _DER[ep] = L[-1]
            elif _DER.get(ep): L = [dict(_DER[ep], re=1)]
        return {"ok": True, "m": L or []}
    if q == "fin": _oublier(ep); return {"ok": True}
    if q == "etat": T = _tel().get(ep) or {}; return {"ok": True, "on": bool(T), "opt": T.get("opt") or {}, "tk": [t["i"] for t in T.get("tk") or []], "tf": T.get("tf") or []}
    if q != "abo": return {"ok": False, "err": "Demande inconnue."}
    if _apple(ep) and not CONTACT: return {"ok": False, "err": "Les alertes sur iPhone ne sont pas encore ouvertes."}
    o = b.get("opt") if isinstance(b.get("opt"), dict) else {}
    tk = veille.recoit(_tel().get(ep) or {}, b["tk"]) if "tk" in b else None
    with _lk:
        T = _tel(); neuf = ep not in T
        if neuf and len(T) >= MAX_TEL: return {"ok": False, "err": "Trop de téléphones abonnés pour le moment."}
        v = T.get(ep) or {}; F = _favs(b.get("fav")); ids = {_id(f) for f in F}; rv = rdv.propre(o)
        T[ep] = {"fav": F, "opt": {"but": 0 if o.get("but") == 0 else 1, "abs": 0 if o.get("abs") == 0 else 1, "nuit": 1 if o.get("nuit") == 1 else 0, "tk": 0 if o.get("tk") == 0 else 1, **rv},
                 "abs": {k: x for k, x in (v.get("abs") or {}).items() if k in ids}, "mat": v.get("mat") or [], "o": ICI, "tk": v.get("tk") or [] if tk is None else tk, "tf": v.get("tf") or [], **({"rd": rdv.reprend(v, rv)} if rv or v.get("rd") else {})}
        _garder(ep); fini = T[ep]["tf"]; suit = [t["i"] for t in T[ep]["tk"]]
    if neuf:
        dire(ep, "Les alertes marchent", rdv.bienvenue(rv) or "Ton téléphone suit maintenant tes tickets et tes joueurs.", "/", "essai")
        r = envoyer([ep]).get(ep)
        if r != "ok":
            _oublier(ep); return {"ok": False, "err": "Le service d'alertes de ton téléphone a refusé. Réessaie dans un moment."}
    return {"ok": True, "on": True, "tk": suit, "tf": fini}

def dire(ep, titre, texte, url, tag):
    with _lk:
        L = _MSG.setdefault(ep, []); L[:] = [m for m in L if m["g"] != tag][-7:]
        L.append({"t": titre[:80], "b": texte[:240], "u": url, "g": tag, "q": int(time.time())})

def envoyer(eps):
    out = {}
    for ep in eps:
        out[ep] = r = reveiller(ep)
        if r == "parti": _oublier(ep)
    return out

# ---------------- la surveillance ----------------
def _id(f): return f["s"] + ":" + f["lg"] + ":" + f["id"]
_VU = {}               # {match: {joueur: buts deja annonces}}
_BAS = {}              # buts retires : confirmes au 2e passage

def buts_neufs(matchs):
    """matchs : [{cle, s, lg, buts:{joueur: n}, txt}] -> [(match, joueur, nombre de buts, refuse)].
    Un match vu pour la 1re fois sert de point de depart : les buts deja marques ne sont pas annonces (redemarrage du site)."""
    out = []
    for m in matchs:
        if m["cle"] not in _VU: _VU[m["cle"]] = dict(m["buts"]); continue
        vu = _VU[m["cle"]]
        for p, n in m["buts"].items():
            if n > vu.get(p, 0): vu[p] = n; out.append((m, p, n, False))
        for p, n0 in list(vu.items()):          # but refuse par la video : on attend un 2e passage pour etre sur
            n = m["buts"].get(p, 0); k = (m["cle"], p)
            if n >= n0: _BAS.pop(k, None); continue
            _BAS[k] = _BAS.get(k, 0) + 1
            if _BAS[k] >= 2: vu[p] = n; _BAS.pop(k, None); out.append((m, p, n, True))
    if len(_VU) > 400:
        for k in list(_VU)[:200]: _VU.pop(k, None)
    return out

def _nuit(now=None):
    h = (now or datetime.now(H["fuseau"])).hour
    return NUIT[0] <= h < NUIT[1]

def tour():
    """Un passage : les buts et les absences des joueurs suivis, les tickets, le rendez-vous du soir. Ne fait rien si personne n'a active les alertes."""
    ST["tour"] = time.time(); T = _tel()
    with _lk: tels = {ep: v for ep, v in T.items() if v.get("fav") or v.get("tk") or (v.get("opt") or {}).get("rv")}
    if not tels: return 0
    SUIVIS = {}; BUT = {}
    for ep, v in tels.items():
        for f in v["fav"]: SUIVIS.setdefault(_id(f), (f, []))[1].append(ep)
    for f, eps in SUIVIS.values(): BUT.setdefault(("f", f["id"]) if f["s"] == "f" else (f["lg"], f["id"]), []).append((f, eps))      # au foot, un joueur a le meme numero dans toutes les competitions
    P = {x["lg"] for x in veille.lignes(tels)}; M = []
    lgs = {f["lg"] for f, _ in SUIVIS.values() if f["s"] == "h"} | (P & LIGUES); foot = any(f["s"] == "f" for f, _ in SUIVIS.values()) or bool(P - LIGUES)
    for fn, oui in ((lambda: H["buts_hockey"](lgs), lgs), (H["buts_foot"], foot)):
        if not oui: continue
        try: M += fn() or []
        except Exception as e: ST["err"] = "buts " + type(e).__name__; print("alertes buts KO", type(e).__name__, e)
    nuit = _nuit(); ici = set(); AB = {}
    def absent(f):          # un joueur suivi et dans un ticket : une seule recherche
        i = _id(f)
        if i not in AB: AB[i] = H["absent_foot" if f["s"] == "f" else "absent_hockey"](f)
        return AB[i]
    try: a_env, a_gard, finis, dits, dabs = veille.passage(tels, M, absent, dire, lambda v: nuit and not v["opt"].get("nuit"))
    except Exception as e: a_env, a_gard, finis, dits, dabs = set(), set(), {}, set(), set(); ST["err"] = "tickets " + type(e).__name__; print("alertes tickets KO", type(e).__name__, e)
    with _lk:
        for ep, L in finis.items():          # finis : on ne les suit plus, et on s'en souvient (le telephone peut les renvoyer)
            w = _tel().get(ep)
            if w: w["tk"] = [t for t in w.get("tk") or [] if t["i"] not in L]; w["tf"] = ((w.get("tf") or []) + L)[-30:]
    for m, p, n, non in buts_neufs(M):
        for f, eps in BUT.get(("f" if m["s"] == "f" else m["lg"], p), ()):
            cle_ = m["cle"] + ":" + p
            for ep in eps:
                v = tels[ep]
                if not v["opt"].get("but") or (ep, cle_) in ici: continue
                ici.add((ep, cle_))
                if (ep, "foot" if m["s"] == "f" else m["lg"], p) in dits: continue          # deja dit, avec son ticket
                ten = m.get("mots") == "tennis"; fait = f["n"] + " " + str((m.get("dit") or {}).get(p) or "a joué") if ten else ""
                if ten and non: continue
                if nuit and not v["opt"].get("nuit"):
                    if ten: v["mat"] = [x for x in v.get("mat") or [] if x[0] != cle_][-19:] + [[cle_, fait, 1, "t"]]; a_gard.add(ep); continue
                    v["mat"] = [x for x in v.get("mat") or [] if x[0] != cle_][-19:] + ([[cle_, f["n"], n] + (["p"] if m.get("mots") else [])] if n > 0 else [])
                    a_gard.add(ep); continue
                if ten: dire(ep, fait, m["scores"].get(p) or "", _lien(f), "but:" + cle_); a_env.add(ep); continue          # tennis : la fin de son match
                if m.get("mots"):      # basket : tous les 10 points (10, 20, 30...)
                    if non: continue
                    dire(ep, "%s a atteint %d points" % (f["n"], 10 * n), m["txt"], _lien(f), "but:" + cle_); a_env.add(ep); continue
                dire(ep, f["n"] + (" : but refusé" if non else (" a marqué !" if n == 1 else " : %d buts !" % n)), m["txt"], _lien(f), "but:" + cle_); a_env.add(ep)
    try: A = {_id(f): r for f, r in ((f, absent(f)) for f, _ in SUIVIS.values()) if r}
    except Exception as e: A = {}; ST["err"] = "absences " + type(e).__name__; print("alertes absences KO", type(e).__name__, e)
    for i, (etat, txt) in A.items():
        f, eps = SUIVIS[i]
        for ep in eps:
            v = tels[ep]; av = (v.get("abs") or {}).get(i)
            if etat == "joue":
                if av: v["abs"].pop(i, None); a_gard.add(ep)
                continue
            if (ep, i) in dabs: v.setdefault("abs", {})[i] = etat; a_gard.add(ep); continue          # deja dit, avec son ticket
            if av == etat or not v["opt"].get("abs") or (nuit and not v["opt"].get("nuit")): continue      # deja dit : on ne le repete pas tant qu'il n'a pas rejoue
            v.setdefault("abs", {})[i] = etat; a_gard.add(ep)
            dire(ep, f["n"] + {"banc": " est remplaçant", "susp": " est sans doute suspendu"}.get(etat, " ne joue pas"), txt, _lien(f), "abs:" + i); a_env.add(ep)
    if not nuit:          # le matin : un seul message pour toute la nuit
        for ep, v in tels.items():
            L = v.get("mat") or []
            if not L: continue
            v["mat"] = []; a_gard.add(ep); D = {}; Te = [x for x in L if x[3:4] == ["t"]]; L = [x for x in L if x[3:4] != ["t"]]
            if Te: dire(ep, "Cette nuit : " + (Te[0][1] if len(Te) == 1 else "%d de tes joueurs de tennis ont joué" % len(Te)), ", ".join(x[1] for x in Te) + ".", "/", "nuit-t"); a_env.add(ep)
            if not L: continue
            for x in L: D[(x[1], len(x) > 3)] = D.get((x[1], len(x) > 3), 0) + x[2]
            dire(ep, "Cette nuit, " + (L[0][1] + " a marqué" if len(D) == 1 else "%d de tes joueurs ont marqué" % len(D)), ", ".join(k[0] + (" : %d points ou plus" % (10 * n) if k[1] else " : %d but%s" % (n, "s" if n > 1 else "")) for k, n in D.items()), "/", "nuit"); a_env.add(ep)
    b_env, b_gard = rdv.passage(tels, dire); a_env |= b_env; a_gard |= b_gard
    for ep in a_gard:
        with _lk:
            if ep in _tel(): _garder(ep)
    envoyer(sorted(a_env))
    return len(a_env)

def _lien(f): return ("/foot/" if f["s"] == "f" else "/") + "#j=" + f["lg"] + "-" + f["id"]

def _qui(L):
    """Pour « Mon ticket » : parmi ces joueurs, qui ne joue pas ? L : [[ligue, joueur, equipe, nom]] -> {ligue|joueur: [etat, raison]}. Rien n'est garde."""
    out = {}
    for z in (L if isinstance(L, list) else [])[:60]:
        if not isinstance(z, list) or len(z) != 4: continue
        lg, i, eq, n = (str(q)[:50] for q in z)
        if not lg.isalnum() or not i.isalnum() or not i.isascii(): continue
        s = "h" if lg in LIGUES else "f"
        try: r = H["absent_foot" if s == "f" else "absent_hockey"]({"s": s, "lg": lg, "id": i, "n": n, "eq": eq})
        except Exception as e: print("alertes qui KO", type(e).__name__); r = None
        if r and r[0] != "joue": out[lg + "|" + i] = [r[0], r[1]]
    return out

def pas():
    """Secondes avant le prochain passage."""
    if not TEL: return 60
    try: return 20 if H["en_cours"]() else 60
    except Exception: return 60

def init(**k): H.update(k)

def diag():
    T = TEL or {}
    return {"telephones": len(T), "joueurs": len({_id(f) for v in T.values() for f in v.get("fav") or []}), "tickets": sum(len(v.get("tk") or []) for v in T.values()), "rendez_vous": sum(1 for v in T.values() if (v.get("opt") or {}).get("rv")), "envoyees": ST["env"], "ratees": ST["ko"], "erreur": ST["err"], "iphone": bool(CONTACT)}

# ---------------- petit programme du telephone (recoit le reveil, affiche le message) ----------------
SW = r'''self.addEventListener('install',function(){self.skipWaiting();});
self.addEventListener('activate',function(e){e.waitUntil(self.clients.claim());});
function voir(m){return self.registration.showNotification(m.t,{body:m.b||'',tag:m.g||'site',renotify:!m.re&&!!m.g,icon:'/icone-192.png?v=3',badge:'/icone-badge.png',lang:'fr',data:{u:m.u||'/'}});}
self.addEventListener('push',function(e){e.waitUntil(self.registration.pushManager.getSubscription().then(function(s){if(!s)throw 0;return fetch('/api/alertes',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({q:'lire',ep:s.endpoint})});}).then(function(r){return r.json();}).then(function(d){var L=(d&&d.m)||[];if(!L.length)throw 0;return Promise.all(L.map(voir));}).catch(function(){return voir({t:'Du nouveau sur le site',b:'Ouvre le site pour voir.',g:'site',u:'/'});}));});
self.addEventListener('notificationclick',function(e){e.notification.close();var u=(e.notification.data||{}).u||'/';if(u.charAt(0)!=='/'||u.charAt(1)==='/')u='/';e.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(function(L){for(var i=0;i<L.length;i++){if('navigate' in L[i])return L[i].navigate(u).then(function(c){return (c||L[i]).focus();}).catch(function(){return self.clients.openWindow(u);});}return self.clients.openWindow(u);}));});
'''

MANIFESTE = {"id": "/", "name": "PépiStat", "short_name": "PépiStat", "lang": "fr", "start_url": "/", "scope": "/", "display": "standalone", "background_color": "#e3edf4", "theme_color": "#e3edf4",
             "icons": [{"src": "/icone-192.png?v=3", "sizes": "192x192", "type": "image/png", "purpose": "any"}, {"src": "/icone-512.png?v=3", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}
TETE = '<link rel="manifest" href="/app.webmanifest"><link rel="icon" href="/icone-192.png?v=3" type="image/png"><link rel="apple-touch-icon" href="/icone-192.png?v=3"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="PépiStat"><meta name="apple-mobile-web-app-status-bar-style" content="default">'

_FIC = {}
def fichier(chemin):
    """(contenu, type, duree du cache) des petits fichiers de l'application, ou None."""
    if chemin == "/sw.js": return SW.encode(), "text/javascript; charset=utf-8", "no-cache"
    if chemin == "/app.webmanifest": return json.dumps(MANIFESTE, ensure_ascii=True).encode(), "application/manifest+json", "public, max-age=3600"
    if chemin in ("/icone-192.png", "/icone-512.png", "/icone-badge.png"):
        if chemin not in _FIC:
            try:
                with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), chemin[1:]), "rb") as f: _FIC[chemin] = f.read()
            except OSError: return None
        return _FIC[chemin], "image/png", "public, max-age=604800"
    return None

# ---------------- cote page (hockey et foot) ----------------
JS = r'''
/* ===== mes joueurs (etoile) et les alertes sur le telephone : une seule liste pour le hockey et le foot ===== */
var FA={L:[],opt:{but:1,abs:1,nuit:0,tk:1},on:0,run:0,msg:'',ok:0,aide:0,tk:[],tf:[],sig:''},FAS=location.pathname.indexOf('/foot')===0?'f':'h',FAJ={},FAT=null,
FASV='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m12 3 2.7 5.6 6.1.8-4.5 4.2 1.1 6.1L12 16.8l-5.4 2.9 1.1-6.1L3.2 9.4l6.1-.8z"/></svg>';
function faGet(k,d){try{var v=JSON.parse(localStorage.getItem(k)||'null');return v==null?d:v;}catch(e){return d;}}
function faSet(k,v){try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}
function faLit(){var L=faGet('favoris',[]);FA.L=Array.isArray(L)?L.filter(function(f){return f&&f.id&&f.lg&&f.n;}):[];var o=faGet('alertes_opt',null)||{},r=rvOpt(o);FA.opt={but:o.but===0?0:1,abs:o.abs===0?0:1,nuit:o.nuit===1?1:0,tk:o.tk===0?0:1,rv:r.rv,rh:r.rh,rs:r.rs};}
/* les alertes des joueurs et des tickets sont-elles en marche ? (le rendez-vous du soir peut l'etre tout seul) */
function faVit(){return !!FA.on&&(FA.opt.but||FA.opt.abs||FA.opt.tk)?1:0;}
function faK(f){return f.s+':'+f.lg+':'+f.id;}
function faIdx(k){for(var i=0;i<FA.L.length;i++)if(faK(FA.L[i])===k||(k.charAt(0)==='f'&&FA.L[i].s==='f'&&String(FA.L[i].id)===k.split(':')[2]))return i;return -1;}
function faBtn(id,n,eq,lg){if(!id||!n)return '';var f={s:FAS,lg:String(lg),id:String(id),n:String(n),eq:String(eq||'')},k=faK(f),on=faIdx(k)>=0;FAJ[k]=f;
return '<button class="fa-b'+(on?' on':'')+'" data-fa="'+esc(k)+'" aria-pressed="'+(on?'true':'false')+'">'+FASV+'<span>'+(on?'Dans mes joueurs':'Suivre ce joueur')+'</span></button>';}
function faEq(f){if(f.s!==FAS)return f.s==='f'?'foot':(f.lg==='tennis'?'':f.eq);return f.lg==='tennis'?'':FAS==='f'?(typeof tn==='function'?tn(f.eq):''):f.eq;}
function faInfo(f){if(f.s!=='h'||FAS!=='h'||f.lg!==LG)return '';var r=null;try{r=chFind(LG==='nhl'?S:K,f.id);}catch(e){}if(!r)return '';var j=r.jour?dlabel(r.jour):'ce soir';if(LG==='tennis')return (r.jour?j:'aujourd’hui')+' '+(r.a.heure||'')+' contre '+withLg('tennis',function(){return vCourt(r.opp);})+(r.p.v!=null?' : '+r.p.v+' % de gagner':'');return j+' '+(r.a.heure||'')+' contre '+r.opp+(LG==='nba'?(r.p.sl&&r.p.point!=null?' : '+r.p.point+' % '+VKP['p'+r.p.sl[2]]:''):(r.p.but!=null?' : '+r.p.but+' % de marquer':''));}
function faLg(f){return f.s==='f'?'Foot':({nhl:'NHL',khl:'KHL',liiga:'Liiga',magnus:'Ligue Magnus',nba:'NBA',tennis:'Tennis'}[f.lg]||'Hockey');}
function faRe(){if(NV.v==='mes'||NV.v==='ticket'||NV.v==='rdv')prRe();}
/* la carte de l'accueil */
function faAcc(h){return FA.L.length?faHtml()+h:h+faHtml();}
function faHtml(){var h='<h2>Mes joueurs</h2><div class="card fa-c">';
if(!FA.L.length)return h+'<div class="fa-v"><b>Suis tes joueurs</b><span>Ouvre la fiche d’un joueur et touche l’étoile. Tu le retrouveras ici, et ton téléphone pourra te prévenir quand il marque ou quand il ne joue pas.</span></div></div>';
h+=FA.L.map(function(f){var i=faInfo(f);return '<div class="fa-l"><button class="fa-g" data-fag="'+esc(faK(f))+'"><b>'+esc(f.n)+'</b><small>'+esc(faLg(f)+(faEq(f)&&faEq(f)!=='foot'?' · '+faEq(f):'')+(i?' · '+i:''))+'</small></button><button class="fa-x" data-fa="'+esc(faK(f))+'" aria-label="Ne plus suivre '+esc(f.n)+'">'+FASV+'</button></div>';}).join('');
return h+'<div class="fa-a">'+faAl()+'</div></div>';}
function faTg(k,t){return '<label class="fa-o"><input type="checkbox" data-fao="'+k+'"'+(FA.opt[k]?' checked':'')+'><span>'+t+'</span></label>';}
/* q = 1 : sur la page Mes tickets */
function faAl(q){var m=FA.msg?'<div class="fa-m'+(FA.ok?' ok':'')+'" role="status">'+esc(FA.msg)+'</div>':'';
if(FA.aide==='ios')return '<b class="fa-t">Sur iPhone, encore une étape</b><ol class="fa-ol"><li>Dans Safari, touche le bouton Partager (le carré avec une flèche vers le haut).</li><li>Choisis « Sur l’écran d’accueil », puis « Ajouter ».</li><li>Ouvre le site avec la nouvelle icône, remets tes joueurs et active les alertes.</li></ol>'+m;
if(FA.aide==='non')return '<b class="fa-t">Alertes bloquées</b><div class="small">Ton navigateur bloque les notifications de ce site. Ouvre les réglages du site (le cadenas à côté de l’adresse), autorise les notifications, puis recharge la page.</div>'+m;
if(!faVit())return m+'<button class="fa-go" data-fac="on"'+(FA.run?' disabled':'')+'>'+(FA.run?'Un instant…':'Me prévenir sur ce téléphone')+'</button><div class="small">'+(q?'Un joueur absent, un pari passé, ton ticket gagné ou raté : ton téléphone te le dit, même site fermé.':'Une alerte quand un de tes joueurs marque ou ne joue pas, et pour tes tickets en cours.')+' Tu peux couper quand tu veux.</div>';
return m+'<details class="fa-d"'+(FA.pli?' open':'')+'><summary>Alertes activées sur ce téléphone</summary>'+faTg('tk','Mes tickets : joueur absent (NHL, NBA, foot), pari passé, ticket gagné ou raté')+faTg('but','Mes joueurs : un but (basket : tous les 10 points, tennis : la fin du match)')+faTg('abs','Mes joueurs : il ne joue pas (NHL, NBA, foot)')+faTg('nuit','Me réveiller aussi la nuit, de minuit à 8 h')+'<div class="small">'+(FA.opt.nuit?'Les alertes arrivent tout de suite, même la nuit.':'La nuit, ton téléphone reste silencieux : tu reçois un résumé le matin.')+' Une alerte peut arriver avec une ou deux minutes de retard.</div><button class="fa-s" data-fac="off">Couper les alertes</button></details>';}
/* l'abonnement du telephone */
function faU8(s){s=s.replace(/-/g,'+').replace(/_/g,'/');while(s.length%4)s+='=';var b=atob(s),u=new Uint8Array(b.length);for(var i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u;}
function faPeut(){return 'serviceWorker' in navigator&&'PushManager' in window&&'Notification' in window;}
function faIos(){return /iPhone|iPad|iPod/.test(navigator.userAgent)||(/Macintosh/.test(navigator.userAgent)&&navigator.maxTouchPoints>1);}
/* les tickets a suivre : les 8 derniers, 120 paris au plus (comme le serveur). Un ticket fini reste dans la liste tant que le site n'a pas annonce son resultat */
function faTks(){var O=[],n=0,now=Date.now();if(!FA.opt.tk)return O;PNT.forEach(function(T){var fini=T.L.some(function(x){return x.r==='p';})||T.L.every(function(x){return x.r;}),f=Math.max.apply(null,T.L.map(function(x){return Date.parse(x.u||'')||0;}));
if(O.length>=8||n+T.L.length>120||T.L.length>60||now-f>432e6||FA.tf.indexOf(T.i)>=0||(fini&&FA.tk.indexOf(T.i)<0))return;n+=T.L.length;O.push({i:T.i,m:T.m,c:T.c,L:T.L.map(function(x){return [x.lg,x.d,String(x.mid),x.pid,x.k];})});});return O;}
function faSig(L){return L.map(function(t){return t.i||t;}).sort().join();}
function faEnv(ep){var K=faTks();return api('/api/alertes',{q:'abo',ep:ep,fav:FA.L.slice(0,30),opt:FA.opt,tk:K}).then(function(d){if(d&&d.ok){FA.tk=d.tk||[];FA.tf=d.tf||[];FA.sig=faSig(K);}return d;});}
/* un ticket ajoute, change ou supprime (panier.py) */
function faTk(){if(FA.on&&FA.opt.tk&&faSig(faTks())!==FA.sig)faMaj();}
function faFin(msg,ok){FA.run=0;FA.msg=msg||'';FA.ok=ok?1:0;if(!FA.on&&FA.opt.rv){FA.opt.rv=0;faSet('alertes_opt',FA.opt);}faRe();}
function faOn(){FA.msg='';if(!faPeut()){if(faIos()){FA.run=1;faRe();return api('/api/alertes',{q:'cle'}).then(function(d){if(d&&d.ok&&d.ios){FA.aide='ios';faFin('');}else faFin('Les alertes ne sont pas encore ouvertes sur iPhone.');}).catch(function(){faFin('Le serveur ne répond pas. Réessaie dans un moment.');});}
return faFin('Ce navigateur ne permet pas les alertes. Essaie avec Chrome ou Firefox.');}
var P=Notification.requestPermission();FA.run=1;faRe();P.then(function(p){if(p==='denied'){FA.aide='non';return faFin('');}if(p!=='granted')return faFin('Il faut autoriser les notifications pour recevoir les alertes.');
return api('/api/alertes',{q:'cle'}).then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'');if(faIos()&&!d.ios)throw new Error('Les alertes ne sont pas encore ouvertes sur iPhone.');
return navigator.serviceWorker.register('/sw.js',{scope:'/'}).then(function(){return navigator.serviceWorker.ready;}).then(function(r){var o={userVisibleOnly:true,applicationServerKey:faU8(d.cle)};return r.pushManager.subscribe(o).catch(function(e){return r.pushManager.getSubscription().then(function(s){if(!s)throw e;return s.unsubscribe().then(function(){return r.pushManager.subscribe(o);});});});});})
.then(function(s){return faEnv(s.endpoint);}).then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'');FA.on=1;faSet('alertes_on',1);faFin('C’est fait : une première alerte arrive pour vérifier.',1);});})
.catch(function(e){var t=e&&e.message||'';faFin(/^(Les alertes|Le service|Trop|Ce navigateur)/.test(t)?t:'Impossible d’activer les alertes sur ce téléphone. Réessaie dans un moment.');});}
function faSub(){return navigator.serviceWorker.getRegistration('/').then(function(r){return r?r.pushManager.getSubscription():null;});}
function faTous(v){FA.opt.but=FA.opt.abs=FA.opt.tk=v;faSet('alertes_opt',FA.opt);}
function faOff(m){if(rvOn()){faTous(0);faFin('Alertes coupées. Le rendez-vous du soir continue.',1);faMaj();return;}FA.run=0;FA.on=0;faSet('alertes_on',0);faSub().then(function(s){if(!s)return;var ep=s.endpoint;return s.unsubscribe().then(function(){return api('/api/alertes',{q:'fin',ep:ep});});}).catch(function(){});faFin(m||'Alertes coupées.',1);}
function faMaj(){if(!FA.on||!faPeut())return;clearTimeout(FAT);FAT=setTimeout(faPart,1200);}
function faPart(){clearTimeout(FAT);FAT=null;return faSub().then(function(s){if(s)return faEnv(s.endpoint).then(function(d){if(!d||!d.ok)faFin((d&&d.err)||'Le changement n’est pas passé. Réessaie.');});}).catch(function(){faFin('Le changement n’est pas passé. Vérifie ta connexion.');});}
/* le telephone change d'application : on envoie tout de suite */
document.addEventListener('visibilitychange',function(){if(document.hidden&&FAT)faPart();});
function faDeb(){faLit();setTimeout(faRe,0);if(!faGet('alertes_on',0)||!faPeut())return;FA.on=1;setTimeout(function(){faSub().then(function(s){if(!s||Notification.permission!=='granted'){FA.on=0;faSet('alertes_on',0);faRe();return;}return api('/api/alertes',{q:'etat',ep:s.endpoint}).then(function(d){if(!d||!d.ok)return;FA.tk=d.tk||[];FA.tf=d.tf||[];FA.sig=faSig(faTks());if(!d.on||FA.sig!==faSig(FA.tk))return faEnv(s.endpoint);});}).catch(function(){});},4000);}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;var x;
if((x=t.closest('[data-fa]'))){e.preventDefault();e.stopPropagation();var k=x.getAttribute('data-fa'),i=faIdx(k);if(i>=0){FAJ[k]=FAJ[k]||FA.L[i];FA.L.splice(i,1);}else{if(!FAJ[k])return;if(FA.L.length>=30){x.querySelector('span')&&(x.querySelector('span').textContent='30 joueurs au maximum');return;}FA.L.push(FAJ[k]);}
faSet('favoris',FA.L);var on=i<0;[].forEach.call(document.querySelectorAll('.fa-b'),function(b){if(b.getAttribute('data-fa')!==k)return;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on?'true':'false');b.querySelector('span').textContent=on?'Dans mes joueurs':'Suivre ce joueur';});faRe();faMaj();return;}
if((x=t.closest('[data-fag]'))){e.stopPropagation();var f=FA.L[faIdx(x.getAttribute('data-fag'))];if(f)faVa(f.s,f.lg,f.id);return;}
if((x=t.closest('[data-fac]'))){e.stopPropagation();if(x.getAttribute('data-fac')!=='on')faOff();else{if(!(FA.opt.but||FA.opt.abs||FA.opt.tk))faTous(1);if(FA.on){faFin('C’est fait.',1);faMaj();}else faOn();}}},true);
document.addEventListener('change',function(e){var t=e.target,k=t&&t.getAttribute&&t.getAttribute('data-fao');if(!k)return;FA.opt[k]=t.checked?1:0;faSet('alertes_opt',FA.opt);FA.msg='';faRe();faMaj();});
document.addEventListener('toggle',function(e){if(e.target&&e.target.className==='fa-d')FA.pli=e.target.open?1:0;},true);
window.addEventListener('storage',function(e){if(e.key==='favoris'||e.key==='alertes_opt'){faLit();faRe();}});
/* aller sur la fiche d'un joueur (accueil, ou en touchant une alerte) */
function faVa(s,lg,id){if(s!==FAS){location.href=(s==='f'?'/foot/':'/')+'#j='+lg+'-'+id;return;}navGo(lg,s==='h'&&lg==='nhl'?'fiches':'joueurs','p',id);}
function faHash(){if(jrLien())return;var t=/^#t=([\w-]{0,24})$/.exec(location.hash);if(t){try{history.replaceState(history.state,'',location.pathname);}catch(e){}pnMontre(t[1]);return;}
var m=/^#j=([a-z0-9]{2,8})-(\d{1,14})$/.exec(location.hash);if(!m)return;try{history.replaceState(history.state,'',location.pathname);}catch(e){}if(FAS==='h'&&['nhl','khl','liiga','magnus','nba','tennis'].indexOf(m[1])<0)return;faVa(FAS,m[1],m[2]);}
window.addEventListener('hashchange',faHash);window.addEventListener('load',function(){setTimeout(faHash,60);});
faDeb();
'''
JS = rdv.JS + JS

CSS = r'''
.fa-b{display:inline-flex;align-items:center;gap:8px;min-height:44px;margin:0 0 12px;padding:8px 14px;border:1px solid var(--line2);border-radius:10px;background:none;color:var(--fg);font:inherit;font-size:16px;font-weight:600;cursor:pointer}
.fa-b svg,.fa-x svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linejoin:round}
.fa-b.on{border-color:var(--gold);color:var(--gold)}.fa-b.on svg,.fa-x svg{fill:currentColor}
.fa-v b,.fa-t{display:block;font-size:16px;color:var(--fg)}.fa-v span{display:block;margin-top:3px;font-size:16px;line-height:1.45;color:var(--fg2)}
.fa-l{display:flex;align-items:center;gap:8px;border-bottom:1px solid var(--line)}
.fa-g{flex:1;min-width:0;min-height:52px;padding:9px 0;border:0;background:none;color:var(--fg);font:inherit;text-align:left;cursor:pointer}
.fa-g b{display:block;font-size:16px;font-weight:600;overflow-wrap:anywhere}.fa-g small{display:block;margin-top:2px;font-size:16px;color:var(--fg2)}
.fa-x{flex:none;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border:0;background:none;color:var(--gold);cursor:pointer}
.fa-a{margin-top:12px}.fa-go{display:block;width:100%;min-height:46px;margin-bottom:8px;border:0;border-radius:10px;background:var(--enc);color:#fff;font:inherit;font-size:16px;font-weight:700;cursor:pointer}.fa-go[disabled]{opacity:.6}
.fa-o{display:flex;align-items:center;gap:12px;min-height:44px;font-size:16px;color:var(--fg);cursor:pointer}.fa-o input{flex:none;width:22px;height:22px;margin:0;accent-color:var(--acc)}
.fa-m{margin-bottom:10px;font-size:16px;line-height:1.45;color:var(--warn)}.fa-m.ok{color:var(--ok)}
.fa-d summary{min-height:44px;display:flex;align-items:center;justify-content:space-between;font-size:16px;font-weight:600;color:var(--ok);cursor:pointer;list-style:none}.fa-d summary::-webkit-details-marker{display:none}.fa-d summary:after{content:'Régler';font-size:16px;color:var(--acc2)}.fa-d[open] summary:after{content:'Fermer'}
.fa-ol{margin:8px 0;padding-left:20px;font-size:16px;line-height:1.5;color:var(--fg2)}.fa-ol li{margin-bottom:6px}
.fa-s{min-height:44px;padding:0;border:0;background:none;color:var(--fg2);font:inherit;font-size:16px;text-decoration:underline;cursor:pointer}
'''
CSS += rdv.CSS
