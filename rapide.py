# -*- coding: utf-8 -*-
"""La vitesse du site (hockey et foot).

1. Un visiteur n'attend jamais un renouvellement : on lui donne tout de suite les donnees deja pretes,
   et les nouvelles se lisent a cote (a_cote). Avant, le premier visiteur attendait jusqu'a 6 secondes.
2. Une reponse deja compressee n'est pas compressee une 2e fois (gz).
3. /vig/... : des photos et des logos legers. La Liiga donne des photos de 500 Ko et la NHL de 100 Ko pour les
   afficher en tout petit ; ici elles pesent 10 a 20 Ko. Tant que la petite n'est pas prete, le telephone est
   envoye vers la photo d'origine : rien ne manque jamais.
"""
import gzip, hashlib, io, os, re, tempfile, threading, time
from collections import OrderedDict, deque

# ---------------- 1. les donnees deja pretes d'abord ----------------
_loc = threading.local()


def visite():
    """Ce fil repond a un visiteur (un fil par demande) : il ne doit pas attendre."""
    _loc.v = os.environ.get("RAPIDE") != "0"


def en_visite():
    return getattr(_loc, "v", False)


_lk = threading.Lock()
_en = {}


def a_cote(nom, fn, attendre=0.0):
    """Lance fn a cote (une seule fois a la fois par nom) et patiente au plus `attendre` secondes."""
    with _lk:
        ev = _en.get(nom)
        neuf = ev is None
        if neuf:
            ev = threading.Event()
            _en[nom] = ev

    def go():
        try:
            fn()
        except Exception as e:
            print("a cote KO", nom, type(e).__name__, e)
        finally:
            with _lk:
                _en.pop(nom, None)
            ev.set()
    if neuf:
        try:
            threading.Thread(target=go, daemon=True, name="a_cote").start()
        except Exception:
            with _lk:
                _en.pop(nom, None)
            ev.set()
    if attendre > 0:
        ev.wait(attendre)


def en_cours(nom):
    return nom in _en


def vieux(t, ttl):
    """1 si des donnees lues a l'heure t ont depasse leur duree : la page les redemande quelques secondes plus tard."""
    return 1 if en_visite() and time.time() - t > ttl else 0


_pr = {}


def pret(nom, refs, fn, ttl=110):
    """Un texte deja ecrit (la page, un gros fichier de donnees) ressert tant que ses donnees sont exactement les memes objets."""
    c = _pr.get(nom)
    if c and time.time() - c[0] < ttl and len(c[1]) == len(refs) and all(a is b or (type(a) in (int, str) and a == b) for a, b in zip(c[1], refs)):
        return c[2]
    b = fn()
    _pr[nom] = (time.time(), tuple(refs), b)
    return b


# ---------------- 2. la compression ----------------
_gz = OrderedDict()
_gz_lk = threading.Lock()
GZ_MAX = 3000000      # octets gardes, tout compris


def gz(b, niv=5):
    if len(b) < 3000:
        return gzip.compress(b, niv)
    k = hashlib.blake2b(b, digest_size=16).digest()
    with _gz_lk:
        r = _gz.get(k)
        if r is not None:
            _gz.move_to_end(k)
            return r
    r = gzip.compress(b, niv)
    with _gz_lk:
        _gz[k] = r
        t = sum(len(x) for x in _gz.values())
        while t > GZ_MAX and len(_gz) > 1:
            t -= len(_gz.popitem(last=False)[1])
    return r


# ---------------- 3. les photos legeres ----------------
try:
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = 6000000
except Exception:
    Image = None
DOS = os.path.join(tempfile.gettempdir(), "vignettes")
UA = "Mozilla/5.0 (compatible; HockeyAnalyzer/1.0)"
ACTIF = (os.environ.get("VIGNETTES") or "1") != "0"
LOGOS_M = {}          # Ligue Magnus : numero du club -> adresse du logo sur liguemagnus.com (rempli par magnus.py)
LIIGA = {}            # numero de la photo -> adresse complete (rempli par serveur.py : seulement les joueurs connus)
# nom : (forme du numero, adresse d'origine, adresse montree en attendant, largeur, extension acceptee)
SRC = {
    "nhle.com": (r"8\d{6}", lambda i: "https://assets.nhle.com/mugs/nhl/latest/%s.png" % i, None, 336),
    "actionshots": (r"8\d{6}", lambda i: "https://assets.nhle.com/mugs/actionshots/1296x729/%s.jpg" % i, None, 960),
    "liiga": (r"\d{4,12}", lambda i: LIIGA.get(i), None, 336),
    "magnus": (r"\d{2,5}", lambda i: LOGOS_M.get(i), None, 240),
    "espn.fc": (r"\d{1,7}", lambda i: "https://a.espncdn.com/i/teamlogos/soccer/500/%s.png" % i,
             lambda i: "https://a.espncdn.com/combiner/i?img=/i/teamlogos/soccer/500/%s.png&w=240&h=240" % i, 240),
    "espn.nba": (r"\d{1,12}", lambda i: "https://a.espncdn.com/i/headshots/nba/players/full/%s.png" % i,
                 lambda i: "https://a.espncdn.com/combiner/i?img=/i/headshots/nba/players/full/%s.png&w=350&h=254" % i, 350),
    "espn.pays": (r"[a-z]{3}", lambda i: "https://a.espncdn.com/combiner/i?img=/i/teamlogos/countries/500/%s.png&w=240&h=240" % i, None, 240),
}
MAX_FICHIERS, MAX_FILE, MAX_OCTETS = 2500, 700, 4000000
_file = deque()
_dans = {}            # photo dans la file -> 1 si un visiteur l'attend
PAUSE = 2.5            # entre deux photos preparees d'avance : le petit serveur garde sa force pour les visiteurs
_ses = [None]
_abs = {}             # photo qui n'existe pas -> heure
_v_lk = threading.Lock()
_v_ev = threading.Event()
_v_vif = threading.Event()
_v_th = [None]
etat = {"faites": 0, "ko": 0, "servies": 0, "attente": 0}


def _nom(t, i):
    return os.path.join(DOS, t.replace(".", "_") + "-" + i + ".webp")


def demande(t, i, vite=True):
    """Met une photo dans la file (devant si un visiteur l'attend)."""
    if Image is None or not ACTIF:
        return
    k = (t, i)
    with _v_lk:
        if k in _dans:
            if vite and not _dans[k] and k in _file:      # elle attendait son tour : elle passe devant
                _dans[k] = 1
                _file.remove(k)
                _file.appendleft(k)
                _v_vif.set()
            return
        if len(_file) >= MAX_FILE:
            return
        _dans[k] = 1 if vite else 0
        _file.appendleft(k) if vite else _file.append(k)
        if _v_th[0] is None or not _v_th[0].is_alive():
            _v_th[0] = threading.Thread(target=_fil, daemon=True, name="vignettes")
            _v_th[0].start()
    if vite:
        _v_vif.set()
    _v_ev.set()


def _petite(b, larg):
    im = Image.open(io.BytesIO(b))
    if im.format == "JPEG":
        im.draft("RGB", (larg, larg))
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P", "PA") else "RGB")
    if im.width > larg:
        im = im.resize((larg, max(1, round(im.height * larg / im.width))), Image.LANCZOS, reducing_gap=2.0)
    o = io.BytesIO()
    im.save(o, "WEBP", quality=82, method=2, alpha_quality=85)
    return o.getvalue()


def _fait(t, i):
    import requests
    url = SRC[t][1](i)
    if not url:
        return
    if _ses[0] is None:
        _ses[0] = requests.Session()
        _ses[0].headers["User-Agent"] = UA
    with _ses[0].get(url, timeout=20, stream=True) as r:
        if r.status_code in (403, 404):
            if 0 < int(r.headers.get("Content-Length") or 0) < 20000: r.content      # reponse lue jusqu'au bout : la connexion resservira
            if len(_abs) > 4000:
                _abs.clear()
            _abs[(t, i)] = time.time()
            return
        if r.status_code != 200:
            raise ValueError("HTTP %s" % r.status_code)
        b = b""
        for m in r.iter_content(65536):
            b += m
            if len(b) > MAX_OCTETS:
                raise ValueError("photo trop lourde")
    v = _petite(b, SRC[t][3])
    os.makedirs(DOS, exist_ok=True)
    f = _nom(t, i)
    with open(f + ".tmp", "wb") as h:
        h.write(v)
    os.replace(f + ".tmp", f)
    etat["faites"] += 1
    if etat["faites"] % 100 == 0:
        L = sorted((e.stat().st_mtime, e.path) for e in os.scandir(DOS))
        for _t, p in L[:max(0, len(L) - MAX_FICHIERS)]:
            os.remove(p)


def _fil():
    """Un seul fil, sans se presser : le serveur est petit, les visiteurs passent avant."""
    while True:
        with _v_lk:
            k = _file.popleft() if _file else None
            if not (_file and _dans.get(_file[0])):
                _v_vif.clear()
            if k is None:
                _v_ev.clear()
        if k is None:
            if not _v_ev.wait(600):
                with _v_lk:
                    if not _file:
                        _v_th[0] = None
                        return
            continue
        try:
            if not os.path.exists(_nom(*k)):
                _fait(*k)
                if _dans.get(k):
                    time.sleep(0.15)
                else:
                    _v_vif.wait(PAUSE)      # interrompue des qu'un visiteur attend une photo
        except Exception as e:
            etat["ko"] += 1
            _ses[0] = None
            if etat["ko"] <= 5:
                print("vignette KO", k, type(e).__name__, str(e)[:120])
            time.sleep(2)
        finally:
            with _v_lk:
                _dans.pop(k, None)


_RE = re.compile(r"^/vig/([a-z.]{4,12})/(\d{1,12})\.webp$")


def fichier(chemin):
    """/vig/<source>/<numero>.webp -> (code, contenu, cache, adresse d'origine)."""
    m = _RE.match(chemin)
    if not m or m.group(1) not in SRC:
        return 404, b"", "no-store", None
    t, i = m.groups()
    S = SRC[t]
    if not re.fullmatch(S[0], i):
        return 404, b"", "no-store", None
    try:
        with open(_nom(t, i), "rb") as h:
            etat["servies"] += 1
            return 200, h.read(), "public, max-age=1209600", None
    except OSError:
        pass
    a = _abs.get((t, i))
    if a and time.time() - a < 86400:
        return 404, b"", "public, max-age=3600", None
    u = (S[2] or S[1])(i)
    if not u:
        return 404, b"", "no-store", None
    demande(t, i)
    etat["attente"] += 1
    return 302, b"", "no-store", u


def octets(t, i, attendre=0.0):
    """La petite photo elle-meme (pour l'image d'un ticket envoye), en l'attendant un peu. None si elle n'existe pas, b"" si elle n'est pas encore prete."""
    if t not in SRC or not re.fullmatch(SRC[t][0], i):
        return None
    fin = time.time() + attendre
    while True:
        try:
            with open(_nom(t, i), "rb") as h:
                return h.read()
        except OSError:
            pass
        if (t, i) in _abs or Image is None or not ACTIF:
            return None
        demande(t, i)
        if time.time() >= fin:
            return b""
        time.sleep(0.1)


def liiga_photos(L):
    """Les adresses des photos des joueurs connus de la Liiga (https seulement, chez elle)."""
    for u in L:
        u = str(u or "")
        m = re.match(r"^https://liiga-backend-prod\.s3\.[a-z0-9-]+\.amazonaws\.com/[\w%:./-]+/(\d{4,12})\.png$", u)
        if m:
            LIIGA[m.group(1)] = u


def prepare(L):
    """Prepare a l'avance les photos des pages d'accueil : L = [(source, numero)...]."""
    n = 0
    for t, i in L:
        i = str(i)
        if t in SRC and re.fullmatch(SRC[t][0], i) and (t, i) not in _abs and not os.path.exists(_nom(t, i)):
            demande(t, i, False)
            n += 1
    return n


def repond(h, chemin):
    """Repond a /vig/... (h = la demande en cours)."""
    code, b, cache, u = fichier(chemin)
    h.send_response(code)
    if u:
        h.send_header("Location", u)
    else:
        h.send_header("Content-Type", "image/webp" if code == 200 else "text/plain")
    h.send_header("Cache-Control", cache)
    h.send_header("Content-Length", str(len(b)))
    h.end_headers()
    if b and h.command != "HEAD":
        try:
            h.wfile.write(b)
        except (BrokenPipeError, ConnectionResetError):
            h.close_connection = True


# ---------------- cote page : l'adresse legere d'une photo, et l'originale si elle manque ----------------
JS = r'''
/* photos legeres (rapide.py) : VIGO garde l'adresse d'origine, au cas ou la petite manquerait */
var VIGO={};
function vig(u){var m;if(!u||VIGN)return u;u=String(u);
if((m=/^https:\/\/assets\.nhle\.com\/mugs\/nhl\/(?:latest|\d{8}\/[A-Z]{3})\/(8\d{6})\.png$/.exec(u)))m='nhle.com/'+m[1];
else if((m=/^https:\/\/assets\.nhle\.com\/mugs\/actionshots\/1296x729\/(8\d{6})\.jpg$/.exec(u)))m='actionshots/'+m[1];
else if((m=/^https:\/\/liiga-backend-prod\.s3\.[^\/]+\/.+\/(\d{4,12})\.png$/.exec(u)))m='liiga/'+m[1];
else if((m=/^https:\/\/liguemagnus\.com\/[^?#]+\.png#(\d{2,5})$/.exec(u)))m='magnus/'+m[1];
else if((m=/^https:\/\/a\.espncdn\.com\/i\/teamlogos\/soccer\/500\/(\d{1,7})\.png$/.exec(u)))m='espn.fc/'+m[1];
else if((m=/^https:\/\/a\.espncdn\.com\/i\/headshots\/nba\/players\/full\/(\d{1,12})\.png$/.exec(u)))m='espn.nba/'+m[1];
if(!m)return u;m='/vig/'+m+'.webp';VIGO[m]=u;return m;}
/* page ouverte sans le serveur (fichier partage.html) : les adresses d'origine */
var VIGN=!/^https?:$/.test(location.protocol);
document.addEventListener('error',function(e){var i=e.target,s=i&&i.tagName==='IMG'&&i.getAttribute('src'),o=s&&VIGO[s];if(!o)return;e.stopImmediatePropagation();i._s0=i._s0||s;i.src=o;},true);
'''
