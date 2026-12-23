# =====================================================================
#  MENAGE DE LA MEMOIRE DU SERVEUR  -  NHL/KHL Analyzer by xLeo62
#
#  A mettre sur GitHub a cote de serveur.py (meme dossier).
#
#  Le serveur gratuit de Render a 512 Mo de memoire. Au-dela, il est coupe
#  et redemarre. Les pages d'Unibet (surtout le foot) sont tres lourdes : les
#  lire d'un seul coup faisait monter la memoire a chaque lecture, sans jamais
#  redescendre. Avec ce fichier :
#   - une page de match est lue morceau par morceau, on ne garde que l'utile ;
#   - la memoire liberee est vraiment rendue au serveur ;
#   - si la memoire devient quand meme trop haute, le site sauvegarde tout de
#     suite ses donnees (rien n'est perdu en cas de redemarrage).
#  Sans ce fichier, le site marche comme avant.
# =====================================================================
import json, time, threading, gc

_C = None                                  # la bibliotheque C du systeme (Linux seulement)
_ST = {"regle": False, "rendu": 0, "t": 0.0, "alerte": 0, "alerte_t": 0.0, "fil": False}

def regler():
    """A appeler au tout debut, avant de lancer les fils : les gros blocs liberes sont rendus tout de suite au systeme."""
    global _C
    if _ST["regle"]: return True
    try:
        import ctypes
        c = ctypes.CDLL("libc.so.6")
        ok = c.mallopt(-8, 2)              # au plus 2 reserves de memoire (sinon une par fil : chacune garde ses trous)
        ok = c.mallopt(-3, 256 * 1024) and ok      # un bloc de 256 ko ou plus est rendu des qu'il est libere
        ok = c.mallopt(-1, 512 * 1024) and ok      # au plus 512 ko libres gardes en bout de reserve
        c.malloc_trim.argtypes = [ctypes.c_size_t]
        _C = c; _ST["regle"] = bool(ok)
    except Exception:
        _C = None
    return _ST["regle"]

def rendre(tout=False):
    """Rend au systeme la memoire deja liberee par Python (apres une grosse lecture)."""
    if tout: gc.collect()
    if _C is None: return False
    try:
        _C.malloc_trim(0); _ST["rendu"] += 1; _ST["t"] = time.time()
        return True
    except Exception:
        return False

# ---------------- mesure ----------------
def etat():
    """Memoire utilisee, le plus haut atteint et la limite, en Mo (vide si le systeme ne le dit pas)."""
    d = {}
    try:
        with open("/proc/self/status") as f:
            for l in f:
                if l.startswith("VmRSS:"): d["mo"] = int(l.split()[1]) // 1024
                elif l.startswith("VmHWM:"): d["max"] = int(l.split()[1]) // 1024
    except Exception:
        return {}
    lim = 512
    try:
        with open("/sys/fs/cgroup/memory.max") as f:
            v = f.read().strip()
            if v.isdigit() and int(v) < 64 << 30: lim = int(v) >> 20
    except Exception: pass
    d["lim"] = lim
    return d

def texte():
    e = etat()
    if not e.get("mo"): return "non mesurée sur ce système"
    p = round(100.0 * e["mo"] / e["lim"])
    s = "%d Mo utilisés sur %d (%d %%) · le plus haut depuis le démarrage : %d Mo" % (e["mo"], e["lim"], p, e.get("max") or e["mo"])
    s += " · mémoire rendue au serveur : %d fois" % _ST["rendu"] if _ST["regle"] else " · réglage du système indisponible"
    if _ST["alerte"]: s += " · ⚠ mémoire haute : %d sauvegarde(s) de précaution" % _ST["alerte"]
    return s

# ---------------- garde-fou ----------------
def surveiller(sauver=None, pas=60.0):
    """Toutes les minutes : a 80 % de la limite on fait le menage ; a 90 % on sauvegarde les donnees tout de suite (au plus toutes les 15 min)."""
    if _ST["fil"]: return
    _ST["fil"] = True
    def tour():
        men = 0.0
        while True:
            time.sleep(pas)
            try:
                e = etat(); now = time.time()
                if not e.get("mo"): continue
                if e["mo"] >= 0.80 * e["lim"] and now - men > 600: men = now; rendre(tout=True); e = etat()
                if e["mo"] >= 0.90 * e["lim"] and now - _ST["alerte_t"] > 900:
                    _ST["alerte_t"] = now; _ST["alerte"] += 1
                    print("Memoire haute : %d Mo sur %d, sauvegarde de precaution" % (e["mo"], e["lim"]), flush=True)
                    if sauver: sauver()
            except Exception as ex:
                print("menage KO", type(ex).__name__, flush=True)
    threading.Thread(target=tour, daemon=True, name="menage").start()

# ---------------- lecture d'une page de match Unibet, morceau par morceau ----------------
_D = json.JSONDecoder(); _W = json.decoder.WHITESPACE.match
_DEB = '<script id="serverApp-state" type="application/json">'
_CH = ("id", "opponentA", "opponentB", "parsedStart")
class _Assez(Exception): pass              # le 1er match est lu : la suite de la page ne sert pas
def _objet(s, i, voir):
    """s[i] = « { » : appelle voir(cle, position de la valeur) -> position de fin, pour chaque valeur. Renvoie la position apres « } »."""
    i = _W(s, i + 1).end()
    if s[i] == "}": return i + 1
    while True:
        if s[i] != '"': raise ValueError("cle attendue")
        k, i = _D.raw_decode(s, i); i = _W(s, i).end()
        if s[i] != ":": raise ValueError("« : » attendu")
        i = _W(s, voir(k, _W(s, i + 1).end())).end()
        if s[i] == "}": return i + 1
        if s[i] != ",": raise ValueError("« , » attendu")
        i = _W(s, i + 1).end()
def _liste(s, i, voir):
    """s[i] = « [ » : appelle voir(position) -> position de fin, pour chaque element."""
    i = _W(s, i + 1).end()
    if s[i] == "]": return i + 1
    while True:
        i = _W(s, voir(i)).end()
        if s[i] == "]": return i + 1
        if s[i] != ",": raise ValueError("« , » attendu")
        i = _W(s, i + 1).end()
def evenement(h, garde):
    """Page d'un match Unibet -> le match (equipes, heure) avec seulement les groupes de paris ou garde(groupe) est vrai. None si la page est illisible."""
    h = h or ""; i = h.find(_DEB)
    if i < 0: return None
    i = _W(h, i + len(_DEB)).end()
    if h.startswith("{&q;", i):            # ancienne ecriture : guillemets remplaces par « &q; »
        f = h.find("</script>", i); h = h[i:f if f > 0 else len(h)]; i = 0
        for a, b in (("&q;", '"'), ("&s;", "'"), ("&l;", "<"), ("&g;", ">"), ("&a;", "&")): h = h.replace(a, b)
    ev = {}
    def groupe(j):
        g, e = _D.raw_decode(h, j)
        if isinstance(g, dict) and garde(g): ev["groupedMarkets"].append(g)
        return e
    def champ(k, j):
        if k == "groupedMarkets" and h[j] == "[":
            ev[k] = []; return _liste(h, j, groupe)
        v, e = _D.raw_decode(h, j)
        if k in _CH: ev[k] = v
        return e
    def premier(j):
        _objet(h, j, champ); raise _Assez()
    def detail(k, j): return _liste(h, j, premier) if k == "events" and h[j] == "[" else _D.raw_decode(h, j)[1]
    def racine(k, j): return _objet(h, j, detail) if k == "EventsDetail" and h[j] == "{" else _D.raw_decode(h, j)[1]
    try:
        if h[i:i + 1] != "{": return None
        _objet(h, i, racine)
    except _Assez: return ev
    except (ValueError, IndexError, RecursionError): return None
    return None
