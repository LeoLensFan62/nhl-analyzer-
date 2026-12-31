# -*- coding: utf-8 -*-
# =====================================================================
#  ENVOYER UN TICKET A UN POTE  -  hockey, basket et foot
#
#  Un ticket compose sur le site devient un lien court (/t/xxxxxxx) :
#  - le lien s'ouvre dans le site, sans compte : le ticket, ses %, puis apres
#    les matchs s'il est passe ; un bouton le copie dans son propre ticket ;
#  - WhatsApp, SMS... montrent un bel apercu (titre, % et image faite ici).
#  Garde ici : seulement les paris (joueur, match, cote), 60 jours. Ni nom, ni
#  adresse IP, ni telephone.
#  Rien n'est cru sur parole : chaque match et chaque joueur doit exister dans
#  les donnees du site, qui remet lui-meme les noms, les logos et les photos.
#  Ce fichier est utilise par serveur.py, page.py et foot_page.py.
# =====================================================================
import hashlib, html, io, json, os, re, threading, time
from collections import OrderedDict
from datetime import datetime

H = {}                 # outils donnes par serveur.py : db, connu, limite, ajoute, ip, tete
_lk = threading.RLock(); _lr = threading.Lock()
MAX_PARIS = 60; MAX_ENVOIS = 3000; GARDE = 60 * 86400
TABLE = "CREATE TABLE IF NOT EXISTS envois(id TEXT PRIMARY KEY,js TEXT NOT NULL,t BIGINT NOT NULL)"
ALPHA = "abcdefghjkmnpqrstuvwxyz23456789"          # pas de lettres qui se ressemblent (l, i, o, 0, 1)
ID_RE = re.compile("^[" + ALPHA + "]{7}$")
JOUR_RE = re.compile(r"^20\d\d-[01]\d-[0-3]\d$")
PID_RE = re.compile(r"^(?:\d{1,14}|eq:[^\W_]{1,8})$")
HOCKEY = {"nhl", "khl", "liiga", "magnus"}; ACCUEIL = HOCKEY | {"nba", "tennis"}          # les ligues de la page d'accueil ; les autres sont celles du foot
MOTS = {"h": {"v": "gagne", "b": "marque", "a": "fait une passe", "p": "fait un point", "2": "fait 2 points ou plus"},
        "f": {"v": "gagne", "n": "après 90 minutes", "dc": "gagne ou fait match nul", "b": "marque", "a": "fait une passe", "d": "marque ou fait une passe", "2": "marque 2 buts ou plus"}}
_NB = {"b": ("prend", "rebond", "rebonds"), "a": ("fait", "passe", "passes"), "p": ("marque", "point", "points"), "2": ("met", "panier à 3 points", "paniers à 3 points")}

def init(**k): H.update(k)

def mots(lg, k, bo=None):
    """« fait un point » : les mots d'un pari, ou None si ce pari n'existe pas."""
    if lg == "tennis": return H["ten"].texte(k, bo or 3) if H.get("ten") and H["ten"].est(k) else None
    if lg != "nba": return MOTS["h" if lg in HOCKEY else "f"].get(k)
    if k == "v": return "gagne"
    m = re.match(r"^([bap2])(\d{1,2})$", k)
    if not m or not 1 <= int(m.group(2)) <= 70: return None
    v, un, des = _NB[m.group(1)]; n = int(m.group(2))
    return "%s %d %s ou plus" % (v, n, des if n > 1 else un)

# ---------------- creer un lien ----------------
def _err(t): return {"ok": False, "err": t}
def _nb(v, a, b):
    try: v = float(v)
    except (TypeError, ValueError): return None
    return v if a <= v <= b else None

def _pari(z):
    """[ligue, jour, match, joueur, pari, %, cote, vraie cote] -> le pari complet, avec les noms du site. None s'il est inconnu."""
    if not isinstance(z, list) or len(z) != 8: return None
    lg, d, mid, pid, k = (str(v)[:24] for v in z[:5])
    p, c = _nb(z[5], 1, 99), _nb(z[6], 1.01, 1000)
    if not re.match(r"^[a-z0-9]{2,8}$", lg) or not JOUR_RE.match(d) or not mid.isdigit() or not PID_RE.match(pid) or p is None or c is None: return None
    w = mots(lg, k); eq = pid[:3] == "eq:"
    if not w or (not H["ten"].pid_ok(pid, k) if lg == "tennis" else eq != (k in ("v", "n", "dc")) or (pid == "eq:N") != (k == "n")): return None
    f = H["connu"](lg, d, mid, pid)
    if not f or not f.get("n"): return None
    if f.get("bo"): w = mots(lg, k, f["bo"])
    x = {"lg": lg, "d": d, "mid": mid, "pid": pid, "k": k, "w": w, "p": int(round(p)), "c": round(c, 2), "ub": 1 if z[7] else 0}
    for q in ("n", "eq", "sg", "A", "B", "m", "h", "u", "ph", "lo", "co"): x[q] = str(f.get(q) or "")[:300]
    return x

def api(h, b):
    if b.get("q") != "cree": return _err("Demande inconnue.")
    L = b.get("L"); ip = H["ip"](h)
    if not isinstance(L, list) or not L: return _err("Ton ticket est vide.")
    if len(L) > MAX_PARIS: return _err("Ce ticket a trop de paris.")
    if H["limite"]("env:" + ip, 3600) >= 40 or H["limite"]("envt", 3600) >= 600: return _err("Beaucoup de tickets d'un coup. Réessaie dans quelques minutes.")
    J = [_pari(z) for z in L]
    if None in J: return _err("Un pari de ce ticket n'est plus connu du site. Enlève-le, puis réessaie.")
    if len({(x["lg"], x["mid"], x["pid"]) for x in J}) != len(J): return _err("Un joueur est deux fois dans ce ticket.")
    # le % et la cote du ticket entier sont calcules sur le telephone (liens entre joueurs d'un meme match) : on verifie seulement qu'ils se tiennent
    pr = cr = 1.0
    for x in J: pr *= x["p"] / 100; cr *= x["c"]
    mi, ma = min(x["p"] for x in J) / 100, max(x["c"] for x in J)
    p, c = _nb(b.get("p"), 0, 1), _nb(b.get("c"), 1, 1e12)
    p = pr if p is None or p > mi * 1.01 + .005 else p
    moi = bool(b.get("ct")) and c is not None and 1.01 <= c <= cr * 3      # la cote mise a la main : celle de son site de paris
    if not moi: c = cr if c is None or c > cr * 1.01 or c < ma * .99 else c
    js = json.dumps({"m": _nb(b.get("m"), .01, 100000) or 5, "p": round(p, 9), "c": round(c, 2), "L": J, **({"ct": 1} if moi else {})}, separators=(",", ":"), ensure_ascii=True, sort_keys=True)
    now = int(time.time()); i = None
    with _lk:
        for e in range(4):          # le meme ticket garde le meme lien
            n = int.from_bytes(hashlib.sha256(("%d|" % e + js).encode()).digest()[:8], "big"); i = ""
            for _ in range(7): n, r = divmod(n, len(ALPHA)); i += ALPHA[r]
            a = H["db"].q("SELECT js FROM envois WHERE id=?", (i,), "one")
            if not a or a[0] == js: break
        else: return _err("Impossible de créer le lien. Réessaie.")
        H["ajoute"]("env:" + ip); H["ajoute"]("envt")
        if a: H["db"].q("UPDATE envois SET t=? WHERE id=?", (now, i))
        else:
            H["db"].q("INSERT INTO envois(id,js,t) VALUES(?,?,?)", (i, js, now)); _menage(now)
        _garde(_tk, i, json.loads(js), 200)
    threading.Thread(target=lambda: image(i), daemon=True).start()      # l'image est prete quand WhatsApp la demande
    return {"ok": True, "id": i}

_men = [0.0]
def _menage(now):
    if now - _men[0] < 3600: return
    _men[0] = now
    H["db"].q("DELETE FROM envois WHERE t<?", (now - GARDE,))
    n = H["db"].q("SELECT COUNT(*) FROM envois", (), "one")[0]
    if n > MAX_ENVOIS: H["db"].q("DELETE FROM envois WHERE id IN (SELECT id FROM envois ORDER BY t LIMIT ?)", (n - MAX_ENVOIS,))

# ---------------- relire un ticket ----------------
_tk = OrderedDict()
def _garde(D, k, v, n):
    with _lk:
        D[k] = v; D.move_to_end(k)
        while len(D) > n: D.popitem(last=False)
def ticket(i):
    """Le ticket d'un lien, ou None s'il n'existe pas (ou plus)."""
    if not ID_RE.match(str(i or "")): return None
    T = _tk.get(i)
    if T is None:
        r = H["db"].q("SELECT js FROM envois WHERE id=?", (i,), "one")
        if not r: return None
        T = json.loads(r[0]); _garde(_tk, i, T, 200)
    return T
def du_foot(T): return bool(T) and T["L"][0]["lg"] not in ACCUEIL

def _pc(p):
    v = 100 * p
    if v >= 99.5: return "100" if p >= 1 else "99"
    return str(int(v + .5)) if v >= 10 else ("%.1f" % v if v >= .095 else ("%.2f" % v if v >= .01 else "moins de 0.01")).replace(".", ",")
def _co(c):
    if c >= 1e6: return "%d M" % round(c / 1e6)
    return "{:,.0f}".format(c).replace(",", "\u202f") if c >= 100 else ("%.2f" % c).replace(".", ",")
def _sec(u):
    """L'heure du match, en secondes (0 : inconnue)."""
    try: return datetime.fromisoformat(str(u).replace("Z", "+00:00")).timestamp()
    except ValueError: return 0
def resultats(T):
    """Le resultat de chaque pari : g (passe), p (rate), r (rembourse), '' (pas encore). Demande au plus toutes les 2 minutes, et seulement apres les matchs."""
    with _lr:          # l'image et la page sont souvent demandees au meme moment : la 2e attend la 1re
        R = T.setdefault("_r", [""] * len(T["L"])); now = time.time()
        A = [j for j, x in enumerate(T["L"]) if not R[j] and now - _sec(x["u"]) > 5400]
        if A and H.get("res") and now - T.get("_t", 0) > 120:
            T["_t"] = now
            try: V = H["res"]([T["L"][j] for j in A])
            except Exception as e: print("envoi : resultats KO", type(e).__name__); V = []
            for j, r in zip(A, V): R[j] = r or ""
        return R
def passe(T):
    """Tout le ticket est passe (un pari rembourse ne compte pas)."""
    R = resultats(T); return "g" in R and all(r in ("g", "r") for r in R)
def titre(T):
    n = len(T["L"]); x = T["L"][0]; c = ", cote " + _co(T["c"])
    if passe(T): return ("Ticket passé ! %d paris" % n if n > 1 else "Pari passé ! " + x["n"]) + c
    return ("Un ticket de %d paris" % n if n > 1 else "Un pari : %s %s" % (x["n"], x["w"])) + c
def phrase(T):
    N = [x["n"] for x in T["L"]]; n = len(N)
    return ("Il avait " if passe(T) else "") + _pc(T["p"]) + "\u00a0% de chances, sur PépiStat" + (". " + ", ".join(N[:3 if n > 4 else 4]) + (" et %d autres" % (n - 3) if n > 4 else "") if n > 1 else "") + "."

# ---------------- l'en-tete des pages : ce que montrent WhatsApp, les SMS... ----------------
ADR = (os.environ.get("RENDER_EXTERNAL_URL") or "").strip().rstrip("/")
if not ADR.startswith("https://"): ADR = ""
def _og(base, ti, tx, img, url, plus=""):
    e = lambda s: html.escape(s, quote=True)
    return ('<meta property="og:site_name" content="PépiStat"><meta property="og:type" content="website"><meta property="og:locale" content="fr_FR"><meta property="og:title" content="' + e(ti) + '"><meta property="og:description" content="' + e(tx) + '">'
            '<meta name="description" content="' + e(tx) + '"><meta property="og:url" content="' + e(base + url) + '"><meta property="og:image" content="' + e(base + img) + '"><meta property="og:image:type" content="image/jpeg">'
            '<meta property="og:image:width" content="%d"><meta property="og:image:height" content="%d"><meta name="twitter:card" content="summary_large_image">' % (LARG, HAUT) + plus)
LARG, HAUT = 1200, 630
MARQUE = ("PépiStat", "La chance de chaque joueur et de chaque match : hockey, basket, tennis et foot. Compose ton ticket, c’est gratuit et sans compte.")
TETE = "<!--og-->" + (_og(ADR, MARQUE[0], MARQUE[1], "/apercu.jpg", "/") if ADR else '<meta name="description" content="' + html.escape(MARQUE[1], quote=True) + '">') + "<!--/og-->"

def base_de(h):
    """L'adresse publique du site (celle de Render, sinon celle de la demande)."""
    if ADR: return ADR
    n = (h.headers.get("Host") or "").strip()
    if not re.match(r"^[A-Za-z0-9.-]{1,100}(:\d{1,5})?$", n): return ""
    return ("https://" if (h.headers.get("X-Forwarded-Proto") or "").lower() == "https" else "http://") + n

def habille(txt, i, base):
    """La page du site, ouverte sur le ticket recu : ses balises d'apercu et ses donnees."""
    T = ticket(i)
    if T:
        R = resultats(T); d = {"i": i, "m": T["m"], "p": T["p"], "c": T["c"], "L": [dict(x, r=r) if r else x for x, r in zip(T["L"], R)], **({"ct": 1} if T.get("ct") else {})}
        o = _og(base, titre(T), phrase(T), "/t/" + i + ".jpg" + ("?r=g" if passe(T) else ""), "/t/" + i, '<meta name="robots" content="noindex">')
    else: d = {"i": i, "L": []}; o = '<meta name="robots" content="noindex">'
    j = json.dumps(d, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    a, z = txt.find("<!--og-->"), txt.find("<!--/og-->")
    if a >= 0 and z > a: txt = txt[:a] + o + txt[z + 10:]
    k = txt.rfind('<script id="d0"')
    return txt[:k] + '<script id="t0" type="application/json">' + j + "</script>" + txt[k:] if k >= 0 else txt

# ---------------- l'image de l'apercu ----------------
_im = OrderedDict(); _sem = threading.Semaphore(1)
_PO = {}
def _police(q, t):
    """La police du site a la taille t : [lettres courantes, lettres accentuees d'ailleurs]. q : titre, ou graisse du texte."""
    k = (q, t)
    if k not in _PO:
        from PIL import ImageFont
        d = os.path.dirname(os.path.abspath(__file__)); L = []
        for s in ("", "-ext"):
            f = ImageFont.truetype(os.path.join(d, ("police-titre" if q == "t" else "police-texte") + s + ".woff2"), t)
            if q != "t": f.set_variation_by_axes([q])
            L.append(f)
        if len(_PO) > 40: _PO.clear()
        _PO[k] = L
    return _PO[k]
def _bouts(s):
    """Coupe un texte selon la police qui connait ses lettres."""
    L = []
    for ch in s:
        e = 1 if 0x100 <= ord(ch) <= 0x2ff and ch not in "\u0131\u0152\u0153\u02c6\u02da\u02dc" or 0x1e00 <= ord(ch) <= 0x1eff else 0
        if L and L[-1][0] == e: L[-1][1] += ch
        else: L.append([e, ch])
    return L
def _larg(s, q, t): return sum(_police(q, t)[e].getlength(b) for e, b in _bouts(s))
def _ecrit(D, x, y, s, q, t, c, ancre="ls"):
    """ancre : l (gauche), m (milieu) ou r (droite) ; y est la ligne de base."""
    if ancre[0] != "l": x -= _larg(s, q, t) / (2 if ancre[0] == "m" else 1)
    for e, b in _bouts(s):
        f = _police(q, t)[e]; D.text((x, y), b, font=f, fill=c, anchor="ls"); x += f.getlength(b)
def _tient(s, q, t, larg, mini):
    while t > mini and _larg(s, q, t) > larg: t -= 2
    while len(s) > 3 and _larg(s, q, t) > larg: s = s[:-2].rstrip(" .-") + "…"
    return s, t
def _rgb(c, k=1.0):
    c = c if re.match(r"^#[0-9a-fA-F]{6}$", c or "") else "#33414f"
    return tuple(max(0, min(255, int(int(c[j:j + 2], 16) * k))) for j in (1, 3, 5))
def _clair(c): return .299 * c[0] + .587 * c[1] + .114 * c[2] > 150
def _pepite(D, x, y, t):
    """Le petit dessin du site : la pepite et ses barres."""
    k = t / 100; P = lambda *v: [(x + a * k, y + b * k) for a, b in v]
    D.polygon(P((27, 24), (73, 24), (89, 44), (50, 84), (11, 44)), fill="#ffffff")
    for a, b, l, h, c in ((33, 44, 9, 13, "#dd4a10"), (45.5, 36, 9, 27, "#0c2b61"), (58, 40, 9, 17, "#dd4a10")): D.rectangle([x + a * k, y + b * k, x + (a + l) * k, y + (b + h) * k], fill=c)
def _fond(c1, c2):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (LARG, HAUT), c1); D = ImageDraw.Draw(im)
    D.polygon([(LARG * .66, 0), (LARG, 0), (LARG, HAUT), (LARG * .5, HAUT)], fill=c2)
    v = Image.new("L", (LARG, HAUT), 0); V = ImageDraw.Draw(v)
    for j, y in enumerate(range(24, HAUT, 48)):
        for x in range(24 + (j % 2) * 24, LARG, 48): V.ellipse([x - 7, y - 7, x + 7, y + 7], fill=26)
    im.paste("#ffffff", (0, 0), v); return im
ATTENTE = 6.0       # secondes : le temps laisse aux 3 photos pour arriver (juste apres un redemarrage, elles ne sont pas encore pretes)
def _photo(x, sec):
    """La photo d'un pari. b"" : elle existe mais n'est pas encore prete."""
    try: return H["tete"](x, max(0.0, sec)) if H.get("tete") else None
    except Exception as e: print("apercu : photo KO", type(e).__name__)
def _tuile(x, larg, haut, b):
    """La carte d'un pari : le joueur sur la couleur de son equipe, son nom et son %. Et vrai si c'est une photo de Wikimedia (a crediter)."""
    from PIL import Image, ImageDraw
    q = _rgb(x["co"]); im = Image.new("RGB", (larg, haut), q); D = ImageDraw.Draw(im); bas = 116; nom = x["n"]
    D.polygon([(larg * .62, 0), (larg, 0), (larg, haut), (larg * .3, haut)], fill=tuple(int(v * .82) for v in q))
    h = haut - bas; ok = 0
    if b:
        try:
            t = Image.open(io.BytesIO(b)).convert("RGBA")
            if x["pid"][:3] == "eq:":                                       # le logo d'un club, en entier, sur du blanc
                D.rectangle([0, 0, larg, h], fill="#eef3f7"); k = min(170 / t.width, 170 / t.height); y = -1
            elif t.width > t.height * 1.15: k = (h - 8) / t.height; y = 8       # portrait detoure (NHL, NBA) : pose sur la bande du bas
            else: k = max(larg / t.width, h / t.height); y = 0                    # portrait plein cadre (foot, Liiga) : il remplit la carte
            l, m = int(t.width * k + .99), int(t.height * k + .99); t = t.resize((l, m), Image.LANCZOS); im.paste(t, ((larg - l) // 2, (h - m) // 2 if y < 0 else y), t); ok = 1 if y < 0 or x["lg"] in HOCKEY or x["lg"] == "nba" else 2
        except Exception as e: print("apercu : photo KO", type(e).__name__)
    if not ok:
        s, t = _tient(("Nul" if x["k"] == "n" else ("Sets" if x["k"][0] == "t" else "Jeux") if x["pid"] == "eq:N" else x["sg"] or nom[:3]).upper(), "t", 130, larg - 24, 40)
        _ecrit(D, larg / 2, h / 2 + t * .36, s, "t", t, "#0f1b2d" if _clair(q) else "#ffffff", "m")
    D.rectangle([0, haut - bas, larg, haut], fill="#ffffff")
    court = "Match nul" if x["k"] == "n" else (_court(x) if x["pid"][:3] == "eq:" else (nom.split()[0] if x["lg"] == "khl" else (nom.split(" ", 1)[1] if " " in nom else nom)))
    s, t = _tient(court.upper(), "t", 54, larg - 16, 28); _ecrit(D, larg / 2, haut - bas + 52, s, "t", t, "#0f1b2d", "m")
    _ecrit(D, larg / 2, haut - 16, "%d %%" % x["p"], "t", 50, "#c2410c", "m"); return im, ok == 2
def _court(x): return x["n"] if x["pid"] == "eq:N" else x["A"] if x["A"] and x["A"] in x["n"] else (x["B"] if x["B"] and x["B"] in x["n"] else x["n"])

def _dessine(T, ok):
    """L'image d'un ticket, et vrai s'il y manque une photo pas encore prete."""
    from PIL import Image, ImageDraw
    L = T["L"]; n = len(L); Q = [x for x in L if x["k"] != "n"] or L; c1 = _rgb(Q[0]["co"]); c2 = next((_rgb(x["co"]) for x in Q if _rgb(x["co"]) != c1), None)
    if _clair(c1): c1, c2 = (c2, c1) if c2 and not _clair(c2) else ((12, 43, 97), c1)      # le texte est blanc : il lui faut un fond fonce
    im = _fond(c1, c2 or tuple(int(v * .72) for v in c1)); D = ImageDraw.Draw(im); m = min(n, 3); tl, th, ec = 216, 372, 20
    x0 = LARG - 56 - m * tl - (m - 1) * ec
    if m < 3: x0 -= (3 - m) * 60
    _pepite(D, 44, 34, 92); _ecrit(D, 142, 100, "PépiStat", "t", 68, "#ffffff")
    p = _pc(T["p"]) if T["p"] >= .0001 else "0,01"; larg = x0 - 60 - 56
    s, t = _tient("PASSÉ !" if ok else p + " %", "t", 220, larg, 90); _ecrit(D, 56, 330, s, "t", t, "#ffffff"); _ecrit(D, 60, 400, "%s %% au départ" % p if ok else "de chances", 700, 44, "#ffffff")
    s, t = _tient("COTE " + _co(T["c"]), "t", 104, larg, 56); _ecrit(D, 56, 512, s, "t", t, "#ffe08a"); _ecrit(D, 60, 574, "%d paris" % n if n > 1 else "1 pari", 700, 44, "#ffffff")
    ms = Image.new("L", (tl * 3, th * 3), 0); ImageDraw.Draw(ms).rounded_rectangle([0, 0, tl * 3 - 1, th * 3 - 1], 66, fill=255); ms = ms.resize((tl, th), Image.LANCZOS)
    bo = Image.new("L", ((tl + 12) * 3, (th + 12) * 3), 0); ImageDraw.Draw(bo).rounded_rectangle([0, 0, (tl + 12) * 3 - 1, (th + 12) * 3 - 1], 82, fill=255); bo = bo.resize((tl + 12, th + 12), Image.LANCZOS)
    y0 = (HAUT - th) // 2 + 6; libre = False; fin = time.time() + ATTENTE
    P = [_photo(x, 0) for x in L[:3]]; P = [_photo(x, fin - time.time()) if b == b"" else b for x, b in zip(L, P)]       # les 3 sont demandees d'abord, puis attendues
    for j, x in enumerate(L[:3]):
        a = x0 + j * (tl + ec); t, w = _tuile(x, tl, th, P[j]); libre = libre or w; im.paste("#ffffff", (a - 6, y0 - 6), bo); im.paste(t, (a, y0), ms)
    D = ImageDraw.Draw(im)
    if n > 3:
        s = "+ %d" % (n - 3); l = _larg(s, "t", 76) + 48; a = LARG - 40 - l
        D.rounded_rectangle([a, y0 - 44, a + l, y0 + 44], 44, fill="#f7c62f"); _ecrit(D, a + l / 2, y0 + 26, s, "t", 76, "#0f1b2d", "m")
    if libre: _ecrit(D, LARG - 50, HAUT - 34, "Photos : Wikimedia Commons, auteurs sur " + (ADR.replace("https://", "") or "le site") + "/foot/photos", 600, 22, "#0f1b2d" if _clair(c2 or c1) else "#ffffff", "r")
    return _jpeg(im), b"" in P
def _jpeg(im):
    o = io.BytesIO(); im.save(o, "JPEG", quality=86, optimize=False); return o.getvalue()
def _dessine_marque():
    """L'image du site lui-meme (quand on envoie juste son adresse)."""
    from PIL import ImageDraw
    im = _fond((12, 43, 97), (221, 74, 16)); D = ImageDraw.Draw(im); _pepite(D, 70, 90, 300)
    _ecrit(D, 370, 300, "PépiStat", "t", 220, "#ffffff"); _ecrit(D, 96, 430, "La chance de chaque joueur", 800, 66, "#ffffff"); _ecrit(D, 96, 512, "Hockey, basket, tennis et foot", 800, 66, "#ffe08a")
    return _jpeg(im)
def _prete(k):
    z = _im.get(k); s = z[1] - time.time() if z else 0
    return (z[0], min(86400, int(s))) if s > 0 else None
def image(i):
    """L'image d'un ticket ('' : celle du site) et le temps, en secondes, pendant lequel on peut la garder. (None, 0) si le ticket n'existe pas."""
    T = ticket(i) if i else None
    if i and not T: return None, 0
    ok = bool(T) and passe(T); k = (i, ok); z = _prete(k)
    if z: return z
    with _sem:          # une seule image dessinee a la fois : la 2e demande attend la 1re
        z = _prete(k)
        if z: return z
        try: b, manque = _dessine(T, ok) if i else (_dessine_marque(), False)
        except Exception as e:
            print("apercu KO", type(e).__name__, str(e)[:120])
            if not i: return None, 0
            b, manque = _dessine_marque(), True
        s = 60 if manque else 30 * 86400        # une photo manque encore : l'image sera refaite dans une minute
        _garde(_im, k, (b, time.time() + s), 12)
        return b, min(86400, s)

# ---------------- cote page (hockey et foot) ----------------
# tout au debut du script : /t/xxxxxxx devient /?t=xxxxxxx (ou /foot/?t=xxxxxxx), pour que la page retrouve ses fichiers, et qu'on puisse la recharger
DEBUT = r'''(function(){var m=/^\/t\/([a-z0-9]{1,12})/.exec(location.pathname);if(m)try{history.replaceState(history.state,'',(document.body.classList.contains('fb')?'/foot/':'/')+'?t='+m[1]);}catch(e){}})();
'''
JS = r'''
/* ===== envoyer un ticket a un pote (envoi.py) ===== */
/* EVR : le ticket recu par lien ; EVT : celui que j'envoie ; EVE : les liens deja demandes ; EVI : mes propres liens */
var EVR=null,EVT=null,EVE={},EVI=[];
var EVIC='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 3 10.500 13.500M21 3l-6.500 18-4-7.500L3 9.500z"/></svg>';
function evLit(){var e=document.getElementById('t0'),o=null;if(e)try{o=JSON.parse(e.textContent);}catch(x){}return o&&o.i?o:null;}
/* la ligue a ouvrir : celle du premier pari */
function evLg(o){var l=o.L&&o.L[0]&&o.L[0].lg;return (XF?LGN[l]&&!LGN[l].fd:/^(nhl|khl|liiga|magnus|nba|tennis)$/.test(l))?l:LG;}
function evCharge(){var o=evLit(),l=pnLit('pne');EVI=Array.isArray(l)?l:[];if(!o)return;var L=Array.isArray(o.L)?o.L:[];L.forEach(function(x){x.id=[x.lg,x.d,x.mid,x.pid,x.k].join('|');});EVR={i:String(o.i),m:+o.m||5,p:+o.p||0,c:+o.c||1,L:pnBonL(L)};if(o.ct)EVR.ct=EVR.c;}
function evBtn(k,t){return '<button class="mbt pn-mb" data-evt="'+esc(k)+'">'+EVIC+(t||'Envoyer à un pote')+'</button>';}

/* ---------- la fenetre d'envoi ---------- */
function evOuvre(T,ok){EVT={L:T.L,m:T.m,p:T.p,c:Math.round(T.c*100)/100,ct:+T.ct>1?1:0,ok:ok?1:0,i:'',e:''};feu(vHd('Envoyer à un pote',(T.L.length>1?pnN(T.L.length):esc(T.L[0].n))+', cote '+pnC(EVT.c))+'<div class="ev-f"></div>','Envoyer à un pote');evLien();}
/* le site garde les paris 60 jours et donne un lien court. Le meme ticket garde le meme lien */
function evLien(){var T=EVT,b={q:'cree',L:T.L.map(function(x){return [x.lg,x.d,String(x.mid),x.pid,x.k,x.p,x.c,x.ub?1:0];}),m:T.m,p:T.p,c:T.c};if(T.ct)b.ct=1;var k=JSON.stringify(b);T.e='';T.i=EVE[k]||'';evPose();if(T.i)return;
api('/api/envoi',b).then(function(d){if(d&&d.ok&&d.id){T.i=EVE[k]=d.id;EVI=[d.id].concat(EVI.filter(function(i){return i!==d.id;})).slice(0,60);try{localStorage.setItem('pne',JSON.stringify(EVI));}catch(e){}}else T.e=(d&&d.err)||'Le lien n’a pas pu être créé.';},function(){T.e='Le site ne répond pas pour le moment.';}).then(function(){if(EVT===T)evPose();});}
function evUrl(i){return location.origin+'/t/'+i;}
/* le texte qui part avec le lien */
function evMot(T){var n=T.L.length,x=T.L[0];return T.ok?'Mon ticket est passé ! '+(n>1?pnN(n)+', ':'')+'cote '+pnC(T.c):'Regarde mon '+(n>1?'ticket : '+pnN(n):'pari : '+x.n+' '+prTx(pnQuoi(x)))+', '+pnPc(T.p)+' % de chances, cote '+pnC(T.c);}
function evPose(){var d=document.querySelector('#feu .ev-f'),T=EVT,h;if(!d||!T)return;
if(T.e)h='<p class="mvide">'+esc(T.e)+'</p><button class="mbt p" data-evre="1">Réessayer</button>';
else if(!T.i)h='<div class="ev-im"></div><p class="pn-i ev-at">Je prépare ton lien…</p>';
else{var q=encodeURIComponent(evMot(T)+'\n'+evUrl(T.i));h='<div class="ev-im"><img src="/t/'+T.i+'.jpg'+(T.ok?'?r=g':'')+'" width="1200" height="630" alt="L’image que ton pote verra dans le message"></div><p class="pn-i">Ton pote voit cette image, il la touche, et ton ticket s’ouvre avec les&nbsp;%. <b>Pas de compte à créer.</b></p>'+
'<a class="mbt pn-mb ev-wa" href="https://wa.me/?text='+q+'" target="_blank" rel="noopener">'+EVIC+'WhatsApp</a><a class="mbt" href="sms:?&amp;body='+q+'">SMS</a>'+(navigator.share?'<button class="mbt" data-evs="1">Une autre application</button>':'')+'<button class="mbt" data-evc="1">Copier le lien</button><p class="mg">Le lien marche 60 jours. Il montre seulement les paris, jamais ton nom.</p>';}
d.innerHTML=typo(h);}
function evCopieLien(b){var u=evUrl(EVT.i),ok=function(){b.innerHTML='&#10003; Lien copié';},non=function(){var z=document.createElement('textarea'),r=false;z.value=u;z.className='ev-cp';b.parentNode.appendChild(z);z.select();try{r=document.execCommand('copy');}catch(e){}z.parentNode.removeChild(z);if(r)ok();else b.textContent=u;};
if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(u).then(ok,non);else non();}

/* ---------- le ticket recu ---------- */
/* les paris qu'on peut encore prendre : match pas commence */
function evReste(){return EVR.L.filter(function(x,i){var w=pnVal(x),t=Date.parse(x.u||'');return !w.r&&!w.e&&!(t<=Date.now());});}
function evFini(T,E){var g=E.r==='g',r=E.r==='r',a=' Il avait '+pnPh(T.p)+'&nbsp;% de chances.';return '<div class="pn-g '+(g?'n1':(r?'n2':'n4'))+'"><b class="pn-p">'+(g?'&#10003;':(r?'&#8634;':'&#10007;'))+'</b><div><b>'+(g?'Ticket passé !':(r?'Remboursé':'Ticket raté'))+'</b><span>'+
(g?pnEu(T.m)+' donnaient '+pnEu(T.m*E.c)+'.'+a:(r?'La mise est rendue.':E.ok+' sur '+T.L.length+(E.ok>1?' sont passés.':' est passé.')+a))+'</span></div></div>';}
function evQuoi(){return '<div class="card ev-q"><h2>PépiStat, c’est quoi ?</h2><p>Un site gratuit qui calcule la chance de chaque joueur et de chaque match : hockey, basket, tennis et foot. Sans compte, sans argent.</p><button class="mbt" data-pnv="">Faire mon ticket</button><button class="mbt" data-vv="tips">Voir les pronos du jour</button></div>';}
function rRecu(){if(!PNX)return '<p class="mvide">Chargement…</p>';if(!EVR||!EVR.L.length)return '<h1>Ticket introuvable</h1><p class="mvide">Ce lien ne marche plus. Demande à ton pote de te le renvoyer.</p>'+evQuoi();
pnRegle();var T=EVR,E=pnEtat(T),n=T.L.length,R=E.r?[]:evReste(),moi=EVI.indexOf(T.i)>=0,mis=PNT.some(function(z){return z.de===T.i;}),
h='<h1>'+(moi?'Ce que voit ton pote':'Le ticket de ton pote')+'</h1><p class="x-sub">'+pnN(n)+', pour de faux, sans argent.</p>'+(E.r?evFini(T,E):pnGros(E.p,E.l?'. <b class="mdi">C’est en direct.</b>':''));
h+=pnParM(T.L).map(function(I){return '<section class="pn-gm ev-m">'+pnTm(T.L,I,E.W)+'<ul class="mul">'+I.map(function(i){var w=E.W[i];return pnLi(T.L[i],w,w.r?'<i class="tk-r '+w.r+'">'+(w.r==='g'?'&#10003;':(w.r==='p'?'&#10007;':'&#8634;'))+'</i>':'');}).join('')+'</ul></section>';}).join('');
h+='<div class="pn-m ev-t"><div><small>Cote totale</small><b>'+pnC(E.c)+'</b></div><div><small>'+(moi?'Ta':'Sa')+' mise</small><b>'+pnEu(T.m)+'</b></div><div><small>'+(E.r==='g'?'Gagné':'Si tout passe')+'</small><b>'+pnEu(T.m*E.c)+'</b></div></div>';
if(moi)h+=evBtn('r','Renvoyer ce ticket');
else if(mis)h+='<button class="mbt p" data-evv="1">&#10003; Ajouté à tes tickets</button>';
else if(R.length)h+='<button class="mbt pn-mb" data-evk="1">'+PNIC+(R.length<n?'Copier '+(R.length>1?'les '+R.length+' paris qui restent':'le pari qui reste'):'Copier ce ticket')+'</button><button class="mbt" data-evm="1">Le modifier</button>';
else if(!E.r)h+='<p class="mg">Les matchs ont commencé : ce ticket ne peut plus être copié.</p>';
return h+(moi||PNT.length||PN.L.length?'':evQuoi())+VJEU;}
/* « Copier ce ticket » : il part dans Mes tickets, le site dira tout seul s'il passe */
function evCopie(){var T=EVR,L=evReste().slice(0,PNMAX).map(function(x){return vCopie(x);}),q;if(L.length){q=pnTot(L);PNT.unshift({i:caId(),t:Date.now(),m:T.m,c:Math.round(q.c*100)/100,p:q.p,L:L,de:T.i});pnMetT();}prRe();}
/* « Le modifier » : il devient mon ticket en cours */
function evModif(b){var L=evReste();if(!L.length){prRe();return;}if(!b._d&&PN.L.some(function(x){return !L.some(function(y){return y.id===x.id;});})){b._d=1;b.textContent='Il remplace ton ticket en cours : touche encore';return;}
PN={L:L.slice(0,PNMAX).map(function(x){return vCopie(x);}),m:EVR.m};pnMet();pnSync();pnOuvre();}

/* ---------- ce qu'on touche ---------- */
document.addEventListener('click',function(e){var t=e.target,b;if(!t||!t.closest)return;
if((b=t.closest('[data-evt]'))){var k=b.getAttribute('data-evt'),T=k==='r'?EVR:PNT.filter(function(z){return z.i===k;})[0],q;
if(!k){pnMaj();if(PN.L.length){q=pnMoi();evOuvre({L:PN.L.slice(),m:PN.m,p:q.p,c:q.c,ct:q.ct});}else pnSync();}else if(T)evOuvre(T,pnEtat(T).r==='g');}
else if(t.closest('[data-evre]'))evLien();
else if((b=t.closest('[data-evc]')))evCopieLien(b);
else if(t.closest('[data-evs]')){try{navigator.share({text:evMot(EVT),url:evUrl(EVT.i)}).catch(function(){});}catch(er){}}
else if(t.closest('[data-evk]'))evCopie();
else if((b=t.closest('[data-evm]')))evModif(b);
else if(t.closest('[data-evv]')){PNV='t';pnAller();}
else return;e.stopPropagation();e.preventDefault();},true);
evCharge();
'''
CSS = r'''
/* ---------- envoyer un ticket a un pote ---------- */
.ev-f a.mbt{display:flex;align-items:center;justify-content:center;text-decoration:none}
.ev-im{aspect-ratio:1200/630;overflow:hidden;border-radius:16px;background:linear-gradient(100deg,var(--panel2) 30%,#fff 50%,var(--panel2) 70%) 0 0/300% 100%;animation:evim 1.4s linear infinite}@keyframes evim{from{background-position:100% 0}to{background-position:0 0}}.ev-im img{display:block;width:100%;height:auto}.ev-im:has(img){animation:none}
.ev-at{text-align:center}.mfeu .mbt.pn-mb{background:var(--jau)}.mfeu .mbt.ev-wa{background:#25d366;color:#07230f}.mfeu .pn-mb{margin-top:0}.ev-f .pn-i{margin:14px 0}.ev-cp{position:fixed;left:0;top:0;width:1px;height:1px;opacity:0}
.ev-m{padding:12px 14px 4px;border-radius:16px;background:var(--panel)}.ev-m .mul{margin:0;padding:0;background:none}.ev-t{background:var(--panel)}.x-sub+.pn-g{margin-top:12px}.ev-q{margin:18px 0 0}.ev-q h2{margin:0 0 8px}.ev-q p{margin:0 0 14px;font-size:17px;line-height:1.4}
@media (prefers-reduced-motion:reduce){.ev-im{animation:none}}.calme .ev-im{animation:none}
'''
