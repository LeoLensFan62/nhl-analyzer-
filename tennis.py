# -*- coding: utf-8 -*-
"""TENNIS : les donnees (tournois, matchs, scores en direct, classements mondiaux, fiches). Meme role que nba.py : build() donne a la page un objet de la meme forme.
Un joueur tient la place d'une equipe : « ext » = le joueur ecrit en premier, « dom » = le deuxieme ; son code est son numero ESPN.
Sources : ESPN (matchs), le document public du classement ATP et la page publique du classement WTA. Seuls les simples entre deux joueurs du top 500 sont montres ;
les autres servent quand meme a mieux connaitre les joueurs (tennis_memoire.py). Calcul : tennis_calcul.py ; analyse d'un match : tennis_match.py."""
import json, os, re, threading, time, unicodedata, zlib
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import rapide, tennis_memoire as MEM
BASE = "https://site.api.espn.com/apis/site/v2/sports/tennis/"; TETE = "https://site.web.api.espn.com/apis/v2/scoreboard/header?sport=tennis&league=%s&dates=%s"; FICHE = "https://sports.core.api.espn.com/v2/sports/tennis/leagues/%s/athletes/%s"
ATP = "https://www.protennislive.com/posting/ramr/singles_entry_numerical.pdf"; WTA = "https://api.wtatennis.com/tennis/players/ranked?page=%d&pageSize=100&type=rankSingles&sort=asc&name=&metric=SINGLES&at=%s&nationality="
UA = {"User-Agent": "Mozilla/5.0 (compatible; TennisAnalyzer/1.0)"}; DRAP = "https://a.espncdn.com/combiner/i?img=/i/teamlogos/countries/500/%s.png&w=80&h=80"
TOP = 500; ICI = os.path.dirname(os.path.abspath(__file__)); PST = ZoneInfo("America/Los_Angeles"); NY = ZoneInfo("America/New_York"); UTC = timezone.utc
# pays : code -> (nom, couleur de la carte)
PAYS = {"fra": ("France", "#1f4aa8"), "usa": ("États-Unis", "#b3203a"), "ita": ("Italie", "#13824a"), "ger": ("Allemagne", "#c98a00"), "esp": ("Espagne", "#c4161c"), "aus": ("Australie", "#00704a"), "chn": ("Chine", "#d42a1e"), "rus": ("Russie", "#1c57a7"), "gbr": ("Royaume-Uni", "#1b2f7a"), "jpn": ("Japon", "#c01033"),
        "arg": ("Argentine", "#3b8fd0"), "rou": ("Roumanie", "#0a3f9c"), "cze": ("Tchéquie", "#1b4f8f"), "bra": ("Brésil", "#0a8f46"), "ned": ("Pays-Bas", "#e2661a"), "can": ("Canada", "#cf1b2b"), "sui": ("Suisse", "#cf2027"), "mex": ("Mexique", "#0b6b4a"), "por": ("Portugal", "#0b6e3f"), "ind": ("Inde", "#d97a17"),
        "swe": ("Suède", "#0b5a96"), "tur": ("Turquie", "#d3151f"), "aut": ("Autriche", "#c4182f"), "ukr": ("Ukraine", "#1c62b8"), "srb": ("Serbie", "#1a4a85"), "bel": ("Belgique", "#b8901a"), "col": ("Colombie", "#c79a06"), "cro": ("Croatie", "#c92531"), "pol": ("Pologne", "#cb1a3c"), "kor": ("Corée du Sud", "#1a5cb5"),
        "svk": ("Slovaquie", "#1a53a0"), "chi": ("Chili", "#1a4a9c"), "slo": ("Slovénie", "#1a63a6"), "hun": ("Hongrie", "#3f7a4e"), "kaz": ("Kazakhstan", "#0a92b0"), "bul": ("Bulgarie", "#0b8a63"), "nzl": ("Nouvelle-Zélande", "#1d2f78"), "blr": ("Biélorussie", "#b8303a"), "gre": ("Grèce", "#1a62ad"), "tpe": ("Taïwan", "#1f3f8c"),
        "hkg": ("Hong Kong", "#cf2a1e"), "ecu": ("Équateur", "#c79a06"), "tha": ("Thaïlande", "#24387f"), "tun": ("Tunisie", "#cd1f2d"), "mar": ("Maroc", "#b3202c"), "est": ("Estonie", "#1a6fb3"), "bol": ("Bolivie", "#0b7a3e"), "isr": ("Israël", "#1a56b0"), "lat": ("Lettonie", "#8f2a3a"), "bih": ("Bosnie-Herzégovine", "#1f3f94"),
        "uzb": ("Ouzbékistan", "#1a8fb0"), "phi": ("Philippines", "#1a45a5"), "rsa": ("Afrique du Sud", "#0b7a50"), "geo": ("Géorgie", "#cc1f2b"), "per": ("Pérou", "#c9182a"), "uru": ("Uruguay", "#2f7fc0"), "den": ("Danemark", "#c2142e"), "qat": ("Qatar", "#85193a"), "egy": ("Égypte", "#bd1a28"), "nor": ("Norvège", "#b51c32"),
        "fin": ("Finlande", "#1a4f94"), "ina": ("Indonésie", "#cc1f2b"), "ltu": ("Lituanie", "#0b7348"), "mon": ("Monaco", "#c91a2a"), "sgp": ("Singapour", "#d2202f"), "sin": ("Singapour", "#d2202f"), "cyp": ("Chypre", "#c77d17"), "ven": ("Venezuela", "#8a1f3a"), "arm": ("Arménie", "#c4501e"), "pur": ("Porto Rico", "#c4202f"),
        "mda": ("Moldavie", "#1a4aa5"), "lux": ("Luxembourg", "#1a8fc0"), "uae": ("Émirats arabes unis", "#0b7a45"), "par": ("Paraguay", "#c4242f"), "lie": ("Liechtenstein", "#1a3f94"), "lbn": ("Liban", "#c4202c"), "irl": ("Irlande", "#128a55"), "mkd": ("Macédoine du Nord", "#c9281e"), "syr": ("Syrie", "#a8202c"), "alg": ("Algérie", "#0b6e42"),
        "mlt": ("Malte", "#c01f2f"), "esa": ("Salvador", "#1a55a5"), "bar": ("Barbade", "#1a3f8c"), "mne": ("Monténégro", "#b8242e"), "and": ("Andorre", "#1a3f94"), "kuw": ("Koweït", "#0b7a45"), "dom": ("République dominicaine", "#1a3a80"), "jor": ("Jordanie", "#0b7045"), "zim": ("Zimbabwe", "#0b7a3a"), "vie": ("Viêt Nam", "#c9201c"),
        "mli": ("Mali", "#0b8a45"), "jam": ("Jamaïque", "#0b8040"), "bdi": ("Burundi", "#b82632"), "oma": ("Oman", "#b81f2c"), "ksa": ("Arabie saoudite", "#0b6e42"), "ken": ("Kenya", "#0b6a3a"), "civ": ("Côte d’Ivoire", "#d97a17"), "mas": ("Malaisie", "#1a3a8c"), "iri": ("Iran", "#148a4a"), "nga": ("Nigeria", "#0b8050")}
NORM = {"rom": "rou", "ser": "srb", "tpo": "tpe", "lib": "lbn", "irn": "iri", "lao": "mar", "mol": "mda", "sui": "sui"}
def cp(c): c = str(c or "").lower()[:3]; c = NORM.get(c, c); return c if c.isalpha() else ""
def pays(c): return (PAYS.get(c) or ("", ""))[0]
def coul(c): return (PAYS.get(c) or ("", "#3d5a80"))[1]
H = {}
def init(**kw): H.update(kw)
_req = None
def _http():
    global _req
    if _req is None:
        import requests
        _req = H.get("req") or requests
    return _req
_ca = {}; _lk = {}; _lkg = threading.Lock()
def lit(url, ttl, timeout=30, lecteur=None, brut=False):
    """Une page gardee ttl secondes. En cas d'echec : la derniere bonne copie. lecteur : ne garde que l'utile."""
    c = _ca.get(url)
    if c and time.time() - c[0] < ttl: return c[1]
    with _lkg: k = _lk.setdefault(url, threading.Lock())
    with k:
        c = _ca.get(url)
        if c and time.time() - c[0] < ttl: return c[1]
        try:
            r = _http().get(H["base"](url) if H.get("base") else url, headers=UA, timeout=timeout)
            if r.status_code != 200: raise RuntimeError("HTTP %s" % r.status_code)
            d = lecteur(r.content if brut else r.text) if lecteur else r.json()
        except Exception as e:
            if c: _ca[url] = (time.time() - max(0, ttl - 60), c[1]); print("tennis : copie gardee", url[-60:], type(e).__name__, str(e)[:80]); return c[1]
            raise
        _ca[url] = (time.time(), d)
        if len(_ca) > 60:
            for u in sorted(_ca, key=lambda u: _ca[u][0])[:25]: _ca.pop(u, None); _lk.pop(u, None)
        return d
def _dt(t):
    try: d = datetime.fromisoformat(str(t).replace("Z", "+00:00")); return d if d.tzinfo else d.replace(tzinfo=UTC)
    except Exception: return None
def _i(v, d=0):
    try: return int(float(v))
    except Exception: return d
# ------------------------------------------------------------------ les tournois
_to = {}
def _tournois():
    if not _to:
        with open(os.path.join(ICI, "tennis_tournois.json"), encoding="utf-8") as f: _to.update(json.load(f))
    return _to
def _no(s): return re.sub(r"[^a-z]+", " ", unicodedata.normalize("NFKD", str(s or "").replace("ł", "l").replace("ø", "o").replace("đ", "d")).encode("ascii", "ignore").decode().lower()).strip()
_tv = {}
def tournoi(tid, nom="", lieu=""):
    """« 970-2027 » -> {nom, ville, pays, su (d, t ou g), int, tz, m, w (categories), M (Grand Chelem)}"""
    z = _tv.get(tid)
    if z: return z
    T = _tournois(); r = T["T"].get(tid.split("-")[0]); sur = 1
    if not r:      # tournoi que le site ne connait pas encore : sa ville, puis son pays
        v = [x.strip() for x in lieu.split(",") if x.strip()]; v, p = (v[-2], v[-1]) if len(v) >= 2 else (nom or "?", v[0] if v else ""); r = T["V"].get(_no(v)); f = T["P"].get(p) or ("", "Europe/Paris")
        if not r: r = [T["N"].get(_no(v)) or v, T["N"].get(_no(v)) or v, f[0], "d", T["F"].get(_no(v)) or f[1], "", "", 0]; sur = 0
    z = {"id": tid, "nom": r[0], "ville": r[1], "pays": r[2], "su": r[3][0], "int": 1 if r[3][1:] == "i" else 0, "tz": r[4], "m": r[5], "w": r[6], "M": r[7]}
    if not sur: z["ns"] = 1      # surface pas sure
    if nom or sur: _tv[tid] = z
    return z
def cat(t, g): return t.get(g) or ("WTA" if g == "w" else "ATP")
POIDS = {"Grand Chelem": 9, "Masters": 8, "Masters 1000": 7, "WTA 1000": 7, "ATP 500": 5, "WTA 500": 5, "ATP 250": 3, "WTA 250": 3, "WTA 125": 1}
# ------------------------------------------------------------------ lire une page ESPN
RD = {"Qualifying 1st Round": 0, "Qualifying 2nd Round": 1, "Qualifying 3rd Round": 2, "Qualifying Final": 2, "Round 1": 3, "Round 2": 4, "Round 3": 5, "Round 4": 6, "Quarterfinal": 7, "Semifinal": 8, "Final": 9, "Gold Medal Match": 9, "Group Stage": 10, "Round Robin": 10, "Bronze Medal Match": 11}
def _statut(ty, gagne):
    """-> (etat FUT, LIVE, FINAL ou PPD ; F fini, R abandon, W forfait ; 1 si le jeu est arrete)"""
    n, s = str(ty.get("name") or ""), str(ty.get("state") or "")
    if any(z in n for z in ("CANCEL", "POSTPON")): return "PPD", "", 0
    if s == "in": return "LIVE", "", 1 if any(z in n for z in ("DELAY", "SUSPEND", "INTERRUPT")) else 0
    if s == "post": return ("FINAL", "W" if "WALKOVER" in n else "F" if n == "STATUS_FINAL" else "R", 0) if gagne else ("PPD", "", 0)
    return "FUT", "", 0
def _sets(A, B):
    a, b = A.get("linescores") or [], B.get("linescores") or []; S = []; K = []
    for x, y in zip(a, b):
        S.append([_i(x.get("value")), _i(y.get("value"))]); t, u = x.get("tiebreak"), y.get("tiebreak"); K.append([_i(t), _i(u)] if t is not None and u is not None else 0)
    return S, (K if any(K) else [])
def _match(c, g, tid):
    P = sorted(c.get("competitors") or [], key=lambda x: _i(x.get("order"), 9))
    if len(P) != 2: return None
    A, B = P; ids = []
    for x in P:
        i = str(x.get("id") or ""); i = MEM.M["MEME"].get(i, i)
        if not i.isdigit(): return None      # adversaire pas encore connu
        ids.append(i)
    w = 0 if A.get("winner") else 1 if B.get("winner") else None; et, st, pz = _statut((c.get("status") or {}).get("type") or {}, w is not None); d = _dt(c.get("date")); S, K = _sets(A, B); r = str((c.get("round") or {}).get("displayName") or "")
    m = {"id": str(c.get("id")), "g": g, "to": tid, "utc": d.astimezone(UTC).isoformat() if d else "", "a": ids[0], "b": ids[1], "et": et, "s": S, "w": w if et == "FINAL" else None, "r": RD.get(r, 3), "q": 1 if r.startswith("Qual") else 0, "ct": str((c.get("venue") or {}).get("court") or "")[:40]}
    for k, x in (("a", A), ("b", B)):
        t = x.get("athlete") or {}; f = t.get("flag") or {}; m["n" + k] = str(t.get("displayName") or "?")[:40]; m["p" + k] = cp(str(f.get("href") or "").split("/")[-1].split(".")[0]); q = (x.get("curatedRank") or {}).get("current")
        if q and _i(q) < 60: m["s" + k] = _i(q)
    if not c.get("timeValid", True): m["tb"] = 1
    if st: m["st"] = st
    if K: m["k"] = K
    if pz: m["pz"] = 1
    return m
def _lit_page(t):
    """{numero du tournoi: le tournoi, avec TOUS ses matchs en simple (passes et a venir)}"""
    out = {}
    for e in json.loads(t).get("events") or []:
        tid = str(e.get("id") or ""); L = []; vide = n = 0; ve = str((e.get("venue") or {}).get("displayName") or "")
        for G in e.get("groupings") or []:
            sl = str((G.get("grouping") or {}).get("slug") or "")
            if sl not in ("mens-singles", "womens-singles"): continue
            for c in G.get("competitions") or []:
                n += 1; ve = ve or str((c.get("venue") or {}).get("fullName") or "")
                try: m = _match(c, sl[0], tid)
                except Exception as ex: print("tennis match illisible", c.get("id"), type(ex).__name__, ex); m = None
                if m: L.append(m)
                else: vide += 1
        if n:
            d, f = (_dt(e.get(k)) for k in ("date", "endDate")); tournoi(tid, str(e.get("name") or ""), ve)
            out[tid] = {"id": tid, "n": str(e.get("name") or "")[:80], "v": ve, "d": d.date().isoformat() if d else "", "f": (f - timedelta(hours=6)).date().isoformat() if f else "", "m": L, "vide": vide, "g": "".join(sorted({x["g"] for x in L}))}
    return out
def pages():
    """Les tournois en cours et ceux qui commencent dans les 9 jours."""
    j = datetime.now(PST).date(); out = {}; ko = ""
    for lg_ in ("atp", "wta"):
        for d, ttl in ((j.strftime("%Y%m%d"), 600 if _direct() else 1500), ("%s-%s" % ((j + timedelta(days=1)).strftime("%Y%m%d"), (j + timedelta(days=9)).strftime("%Y%m%d")), 1500 if _bientot() else 3600)):
            u = BASE + lg_ + "/scoreboard?dates=" + d
            try: P = lit(u, ttl, 40, _lit_page)
            except Exception as e: ko = (type(e).__name__ + " " + str(e))[:120]; print("tennis page KO", lg_, d, ko); continue
            h = _ca[u][0]
            for k, t in P.items():
                if k not in out or out[k][0] < h: out[k] = (h, t)
    if ko and not out: raise RuntimeError(ko)
    return {k: t for k, (_h, t) in out.items()}
def nuit_de(m):
    """La journee d'un match : la date dans la ville du tournoi."""
    d = _dt(m["utc"]); return d.astimezone(NY if m.get("tb") else ZoneInfo(tournoi(m["to"])["tz"])).date().isoformat() if d else ""
# ------------------------------------------------------------------ les classements mondiaux (officiels, une fois par semaine)
CL = {"m": None, "w": None}; RG = {}; IXN = {}; _cl = {"t": 0.0, "err": "", "lu": 0}
ALIAS = {"viktoria tomova traycheva": "viktoriya tomova", "caty mcnally": "catherine mcnally"}
def _so(t):
    for a, b in (("ae", "a"), ("oe", "o"), ("ue", "u"), ("iia", "ia"), ("ii", "i"), ("yu", "iu"), ("ya", "ia"), ("kh", "h"), ("y", "i"), ("ks", "x")): t = t.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", t)
class Noms:
    """nom -> valeur, meme si le nom est ecrit un peu autrement. Du plus sur au moins sur : tous les mots (dans n'importe quel ordre), tout colle, le 1er mot et un autre, un nom contenu dans l'autre ; puis pareil avec les ecritures voisines."""
    def __init__(s, L):
        s.N = [({}, {}, {}, []), ({}, {}, {}, [])]
        for n, v in L:
            for z, f in zip(s.N, (str, _so)):
                t = f(_no(n)).split()
                if not t: continue
                z[0].setdefault(" ".join(sorted(t)), []).append(v); z[1].setdefault("".join(sorted("".join(t))), []).append(v); z[3].append((frozenset(t), v))
                for q in {" ".join(sorted((t[0], x))) for x in t[1:]}: z[2].setdefault(q, []).append(v)
    def __call__(s, n):
        n = _no(n); n = ALIAS.get(n, n); un = lambda v: v[0] if v and len(set(map(str, v))) == 1 else None
        for z, f in zip(s.N, (str, _so)):
            t = f(n).split()
            if not t: return None
            r = un(z[0].get(" ".join(sorted(t))))
            if r is None: r = un(z[1].get("".join(sorted("".join(t)))))
            if r is None:
                for q in [" ".join(sorted((t[0], x))) for x in t[1:][::-1]]:
                    r = un(z[2].get(q))
                    if r is not None: break
            if r is None and len(t) > 1: e = frozenset(t); r = un([v for k, v in z[3] if len(k) > 1 and (k <= e or e <= k)])
            if r is not None: return r
        return None
def _endroit(n): a, _x, b = n.partition(","); return (b.strip() + " " + a.strip()).strip() if b else n      # « Sinner, Jannik » -> « Jannik Sinner »
def _relie(g, L):
    """L : [[rang, nom, pays, points]...] -> chaque joueur relie a son numero ESPN quand le site l'a deja vu jouer."""
    h = MEM.M["h"]; ix = Noms([(h.nom[k], h.ids[k]) for k in range(len(h.ids)) if h.g[k] == g and len(h.par[k])]); out = []; vus = set()
    for z in L:
        i = ix(_endroit(z[1])); i = i if i and i not in vus else ""; vus.add(i); out.append([z[0], z[1], z[2], z[3], i])
    return out
def _range():
    """Prepare la recherche du rang d'un joueur."""
    R = {}; N = {}
    for g in "mw":
        L = (CL[g] or {}).get("L") or []; X = []
        for z in L:
            if z[0] > TOP: continue
            if z[4]: R[z[4]] = (z[0], z[3])
            else: X.append((_endroit(z[1]), (z[0], z[3])))
        N[g] = Noms(X)
    RG.clear(); RG.update(R); IXN.clear(); IXN.update(N)
def classements():
    """Charge les classements (base, sinon fichier de depart)."""
    if CL["m"] and CL["w"]: return
    d = MEM.M.get("cl") or {}
    for g in "mw":
        k = None
        try: k = H["kv_get"]("tennis:cl:" + g) if H.get("kv_get") else None
        except Exception as e: print("tennis classement en base illisible", type(e).__name__)
        k = k[0] if k and isinstance(k[0], dict) else None
        CL[g] = k if k and k.get("L") and str(k.get("d")) >= str(d.get("d") or "") else {"d": d.get("d") or "", "L": [[z[0], z[1], cp(z[2]), z[3], z[4] or ""] for z in d.get(g) or []]}
    _range()
def rang(i, g="", nom=""):
    """(rang, points) ou None si hors du top 500."""
    r = RG.get(i)
    if r is None and nom and g in IXN and i not in _hors:
        r = IXN[g](nom)
        if r: RG[i] = r
        else: _hors.add(i)
    return r
_hors = set()
_ES = {110: 10, 114: 13, 116: 9, 98: 8, 102: 12}
def _txt(b, i):
    o = bytearray(); i += 1; n = 1
    while i < len(b):
        c = b[i]
        if c == 92:
            i += 1; c = b[i]
            if 48 <= c <= 55:
                j = i
                while j < i + 3 and 48 <= b[j] <= 55: j += 1
                o.append(int(b[i:j], 8) & 255); i = j; continue
            if c in (10, 13): i += 1; continue
            o.append(_ES.get(c, c))
        elif c == 40: n += 1; o.append(c)
        elif c == 41:
            n -= 1
            if not n: return bytes(o), i + 1
            o.append(c)
        else: o.append(c)
        i += 1
    return bytes(o), i
def _cmap(t):
    M = {}; h = lambda x: int(x, 16); u = lambda x: bytes.fromhex(x.decode()).decode("utf-16-be", "ignore")
    for m in re.finditer(rb"beginbfchar(.*?)endbfchar", t, re.S):
        for a, b in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", m.group(1)): M[h(a)] = u(b)
    for m in re.finditer(rb"beginbfrange(.*?)endbfrange", t, re.S):
        for a, b, c in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", m.group(1)):
            for k in range(h(a), min(h(b), h(a) + 300) + 1): M[k] = chr(h(c) + k - h(a))
        for a, b, l in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*\[(.*?)\]", m.group(1), re.S):
            for k, c in enumerate(re.findall(rb"<([0-9A-Fa-f]+)>", l)): M[h(a) + k] = u(c)
    return M
def _flux(b, n):
    m = re.search(rb"(?:^|[\r\n])" + str(n).encode() + rb" 0 obj\s*<<.*?>>\s*stream\r?\n", b, re.S); return zlib.decompressobj().decompress(b[m.end():], 8000000) if m else b""
def lit_pdf(b, nmax=TOP):
    """Le classement ATP officiel (document PDF public), sans bibliotheque. -> (AAAA-MM-JJ, [[rang, « Nom, Prenom », pays, points]...])"""
    P = {}
    for m in re.finditer(rb"(?:^|[\r\n])(\d+) 0 obj\s*<<(?:(?!endobj).)*?/ToUnicode (\d+) 0 R", b, re.S): P[int(m.group(1))] = _cmap(_flux(b, int(m.group(2))))
    F = {k.decode(): P[int(v)] for k, v in re.findall(rb"/(R\d+)\s*(\d+)\s+0\s+R", b) if int(v) in P}; out = []; dat = ""
    for n in [int(x) for x in re.findall(rb"/Contents (\d+) 0 R", b)]:
        d = _flux(b, n); L = {}
        for m in re.finditer(rb"BT\s*/(R\d+) [\d.]+ Tf\s*[-\d.]+ [-\d.]+ [-\d.]+ [-\d.]+ ([-\d.]+) ([-\d.]+) Tm\s*", d):
            i = m.end(); M = F.get(m.group(1).decode(), {}); s = ""
            if d[i:i + 1] == b"(": s = "".join(M.get(c, "") for c in _txt(d, i)[0])
            elif d[i:i + 1] == b"[":
                i += 1
                while i < len(d) and d[i] != 93:
                    if d[i] == 40: t, i = _txt(d, i); s += "".join(M.get(c, "") for c in t)
                    else: i += 1
            if s.strip(): L.setdefault(round(float(m.group(3))), []).append((float(m.group(2)), s))
        for y in sorted(L, reverse=True):
            t = " ".join(s.strip() for _x, s in sorted(L[y])); z = re.search(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* (\d{1,2}), (20\d\d)\b", t)
            if z and not dat: dat = "%s-%02d-%02d" % (z.group(3), "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split().index(z.group(1)) + 1, int(z.group(2)))
            m = re.match(r"^(\d{1,4})\s*T?\s+(.+?,.*?)\s*(?:\(([A-Z]{3})\))?\s+([\d,]+)\s", t + " ")
            if m: out.append([int(m.group(1)), m.group(2).strip()[:60], cp(m.group(3)), int(m.group(4).replace(",", ""))])
        if len(out) >= nmax: break
    return dat, [z for z in out if z[0] <= nmax]
def _lit_wta(t): return [[_i(z.get("ranking")), str((z.get("player") or {}).get("fullName") or "")[:60], cp((z.get("player") or {}).get("countryCode")), _i(z.get("points")), str(z.get("rankedAt") or "")[:10]] for z in json.loads(t).get("content") or []]
def classements_tour(force=False):
    """Robot : relit chaque classement quand il a plus de 7 jours (nouveau classement chaque lundi)."""
    if not MEM.charge(): return
    classements(); auj = datetime.now(UTC).date(); lundi = auj - timedelta(days=auj.weekday()); ch = 0
    for g in "mw":
        if not force and str((CL[g] or {}).get("d")) >= lundi.isoformat(): continue
        try:
            if g == "m": d, L = lit(ATP, 0 if force else 9000, 60, lit_pdf, True)
            else:
                L = []
                for p in range(5): L += lit(WTA % (p, lundi.isoformat()), 0 if force else 9000, 40, _lit_wta); time.sleep(H.get("pause", 1.5))
                d = max((z[4] for z in L), default=""); L = [z[:4] for z in L if 0 < z[0] <= TOP and z[1]]
            if len(L) < 450 or len({z[0] for z in L}) < 400: raise RuntimeError("classement incomplet : %d lignes" % len(L))
            if d <= str((CL[g] or {}).get("d") or "") and not force: continue
            CL[g] = {"d": d, "L": _relie(g, L)}; ch = 1; _cl["lu"] += 1; print("tennis : classement %s du %s, %d joueurs, %d relies" % ("ATP" if g == "m" else "WTA", d, len(L), sum(1 for z in CL[g]["L"] if z[4])))
            if H.get("kv_set"): H["kv_set"]("tennis:cl:" + g, CL[g])
        except Exception as e: _cl["err"] = "%s : %s %s" % (g, type(e).__name__, str(e)[:120]); print("tennis classement KO", _cl["err"])
    if ch: _hors.clear(); _range(); perime()
# ------------------------------------------------------------------ la page du tennis
_fige = {}      # numero du match -> chance du joueur 1, prise AVANT le match
def _p(m, t, pa, pb):
    """La chance (0 a 1) du joueur 1 avant le match : ne bouge plus une fois le match commence."""
    i = m["id"]; bo5 = 1 if m["g"] == "m" and t["M"] and not m["q"] else 0; k = MEM.M["vus"].get(i); q = MEM.M["h"].pc.get(k) if k is not None else None
    if q is not None: return q / 100
    if m["et"] != "FUT" and i in _fige: return _fige[i]
    if k is not None and k < MEM.M.get("base", 0): return None      # match du fichier de depart : le % d'avant n'a pas ete garde
    p = _fige[i] = round(MEM.chance(m["g"], m["a"], m["b"], nuit_de(m), "dtg".index(t["su"]), bo5, pa, pb), 4); return p
def _ligne(m, t):
    """Un match termine, au format de la memoire (tennis_memoire._pose)."""
    a, b = rang(m["a"], m["g"], m["na"]), rang(m["b"], m["g"], m["nb"]); p = _fige.get(m["id"])
    return [m["id"], m["g"], MEM.jour_num(nuit_de(m)), m["to"], t["su"], t["M"], m["q"], m["r"], t["int"], m["st"], m["a"], m["b"], m["w"], m["s"][:5], None if p is None else round(100 * p, 2), a and a[1], b and b[1], m["na"], m["pa"], m["nb"], m["pb"]]
HORS = {"865"}      # Masters des jeunes : sets en 4 jeux, le calcul n'est pas fait pour
def apprend(T):
    L = []
    for t in T.values():
        i = tournoi(t["id"])
        if t["id"].split("-")[0] in HORS: continue
        for m in t["m"]:
            if m["et"] == "FINAL" and m["w"] is not None and m["id"] not in MEM.M["vus"]: L.append(_ligne(m, i))
    n = MEM.apprend(L) if L else 0
    if n: print("tennis : %d match(s) appris, %d au total" % (n, MEM.M["h"].n))
    MEM.sauve(); return n
def _deux(m): a, b = rang(m["a"], m["g"], m["na"]), rang(m["b"], m["g"], m["nb"]); return (a, b) if a and b else None
def _choisis(T):
    """Les matchs montres : deux joueurs du top 500, avec leur journee."""
    out = []
    for t in T.values():
        if t["id"].split("-")[0] in HORS: continue
        for m in t["m"]:
            r = _deux(m) if m["et"] != "PPD" else None
            if r: out.append(dict(m, night=nuit_de(m), ra=r[0], rb=r[1]))
    out.sort(key=lambda m: (m["utc"], m["id"])); return out
def journee(L, now=None):
    """La journee affichee : la premiere qui a encore un match a jouer, si elle commence dans les 30 heures ; sinon aujourd'hui."""
    now = now or datetime.now(UTC); auj = now.astimezone(H["FUSEAU"]).date().isoformat(); R = {}
    for m in L:
        d = _dt(m["utc"])
        if m["et"] == "LIVE" or (m["et"] == "FUT" and d and now - d < timedelta(hours=14)): R[m["night"]] = min(R.get(m["night"], d), d)
    j = min(R, default=None); return j if j and (j <= auj or R[j] - now < timedelta(hours=30)) else auj
FAM = set("bai bu cai cao chen cheng cui dai deng dong du duan fan feng gao guo han he hu huang jia jiang kang lei li liang lin liu lu luo ma mi mo pan peng ren shang shi song sun tan tang tian wang wei wu xia xiao xu yang yao ye you yuan zeng zhang zhao zheng zhou zhu".split())
def _ordre(nom, pa):
    """[prenom, nom] : la source ecrit souvent les noms chinois a l'envers (« Zheng Qinwen » : Zheng est le nom de famille)."""
    t = nom.split(); return [t[1], t[0]] if pa == "chn" and len(t) == 2 and t[0].lower() in FAM else t
def fiche_courte(i, g, nom, pa, r, night):
    """Ce que la page sait d'un joueur, a la place d'une equipe."""
    an = (date.fromisoformat(night) - timedelta(days=365)).isoformat(); b = MEM.bilan(i, an, night); D = MEM.derniers(i, 5, night); s = MEM.serie(i, night); t = _ordre(nom, pa)
    e = {"nom": nom, "nc": (t[0][0] + ". " + " ".join(t[1:])) if len(t) > 1 else nom, "g": g, "cp": pa, "pays": pays(pa), "co": coul(pa), "logo": DRAP % pa if pa else "", "rg": r[0], "pts": r[1], "v": b["n"][0], "d": b["n"][1], "gp": sum(b["n"]), "su": {k: b[k] for k in "dtg" if sum(b[k])}, "serie": ("V%d" % s if s > 0 else "D%d" % -s) if s else "",
         "last5": [{"win": bool(x["w"]), "ts": sum(1 for z in x["s"] if z[0] > z[1]), "os": sum(1 for z in x["s"] if z[1] > z[0]), "opp": x["n"], "oid": x["o"], "d": x["d"], "s": x["s"], "su": x["su"], "to": tournoi(x["to"])["nom"], **({"st": x["st"]} if x.get("st") else {})} for x in D]}
    p = H["photo"](i) if H.get("photo") else ""
    if p: e["ph"] = p
    if D: e["der"] = D[0]["d"]
    return e
_an = {}
def _un(m, avec, eq, vu):
    """Un match pour la page. avec : avec le nom du jour ; eq : les fiches courtes deja faites ; vu : les matchs montres."""
    t = _dt(m["utc"]); t = t.astimezone(H["FUSEAU"]) if t else None; T_ = tournoi(m["to"])
    for k, i, r in (("a", m["a"], m["ra"]), ("b", m["b"], m["rb"])):
        if i not in eq: eq[i] = fiche_courte(i, m["g"], m["n" + k], m["p" + k], r, m["night"])
    ex = {"id": m["id"], "utc": m["utc"], "night": m["night"], "heure": t.strftime("%H:%M") if t and not m.get("tb") else "", "dom": m["b"], "ext": m["a"]}
    if m.get("tb"): ex["tb"] = 1
    if avec and t: ex["jour"] = H["JOURS"][date.fromisoformat(m["night"]).weekday()] + " " + m["night"][8:] + "/" + m["night"][5:7]
    vu.add(m["id"]); c = (m["p"], m["ra"], m["rb"], m["utc"], m["et"] == "FUT", ex.get("jour"), m["ct"], m.get("tb"), MEM.M["h"].n if m["et"] == "FUT" else 0); z = _an.get(m["id"])
    if not z or z[0] != c: z = _an[m["id"]] = (c, H["analyse"](m, T_, ex, eq))
    return z[1]
def build():
    if not MEM.charge(): raise RuntimeError("memoire du tennis : " + str(MEM.M["err"]))
    classements(); T = pages(); apprend(T); L = _choisis(T)      # d'abord les nouveaux resultats, puis les chances des matchs a venir
    for m in L: m["p"] = _p(m, tournoi(m["to"]), m["ra"][1], m["rb"][1])
    now = datetime.now(UTC); P = now.astimezone(H["FUSEAU"]); n0 = journee(L, now); eq = {}; vu = set()
    def un(m, avec): return _un(m, avec, eq, vu)
    J = {}
    for m in L: J.setdefault(m["night"], []).append(m)
    an = [un(m, 0) for m in J.get(n0) or []]; S = sorted(j for j in J if j > n0)[:3]; av = [{"date": j, "games": [un(m, 1) for m in J[j]]} for j in S]; live = [leger(m) for m in J.get(n0) or []]
    for k in [k for k in _an if k not in vu and k not in _hi["ids"]]: _an.pop(k, None)
    auj = P.date().isoformat(); TO = {}
    for t in sorted(T.values(), key=lambda t: (t["d"], t["id"])):
        i = tournoi(t["id"]); n = sum(1 for m in L if m["to"] == t["id"] and m["et"] in ("FUT", "LIVE"))
        if t["f"] < auj or t["id"].split("-")[0] in HORS: continue
        TO[t["id"]] = dict({k: i[k] for k in ("nom", "ville", "pays", "su", "int", "m", "w", "M")}, d=t["d"], f=t["f"], n=n, po=max(POIDS.get(i["m"], 0), POIDS.get(i["w"], 0)), **({"ti": 1} if not t["m"] and t["vide"] else {}))
    for a in an + [g for d in av for g in d["games"]]:
        if a["to"] not in TO: i = tournoi(a["to"]); TO[a["to"]] = dict({k: i[k] for k in ("nom", "ville", "pays", "su", "int", "m", "w", "M")}, d="", f="", n=1, po=1)
    return {"night": n0, "saison": "Saison " + n0[:4], "S": int(n0[:4]), "eq": eq, "an": an, "av": av, "live": live, "to": TO, "but": [], "pas": [], "poi": [], "cl": {g: (CL[g] or {}).get("d") or "" for g in "mw"}, "maj": P.strftime("%H:%M")}
def leger(m):
    """Un match pour le direct : sets gagnes (se, sd), jeux de chaque set (s), jeux decisifs (k)."""
    S = m["s"]; r = {"id": m["id"], "ext": m["a"], "dom": m["b"], "etat": m["et"], "se": 0, "sd": 0, "per": len(S), "clock": "", "s": S, "goals": []}
    for a, b in S:
        if (a >= 6 or b >= 6) and abs(a - b) >= 2 or a >= 7 or b >= 7: r["se" if a > b else "sd"] += 1
    if m["et"] == "FINAL":
        r["w"] = m["w"]
        if m.get("st") != "F": r["st"] = m["st"]      # abandon ou forfait : le gagnant peut avoir moins de sets
    for k in ("k", "pz", "sv"):
        if m.get(k): r[k] = m[k]
    return r
_lc = {"t": 0.0, "d": None, "fail": 0.0, "err": ""}; _lk_c = threading.Lock(); TTL = 300
def cached():
    c = _lc
    if c["d"] is not None and time.time() - c["t"] < TTL: return c["d"]
    if c["d"] is None and time.time() - c["fail"] < 20: return None
    if rapide.en_visite():      # un visiteur n'attend pas : la suite se lit a cote
        rapide.a_cote("donnees tennis", cached, 0 if c["d"] is not None else 5); return c["d"]
    if not _lk_c.acquire(blocking=(c["d"] is None)): return c["d"]
    try:
        if c["d"] is not None and time.time() - c["t"] < TTL: return c["d"]
        try: c["d"] = build(); c["t"] = time.time(); c["err"] = ""
        except Exception as e:
            print("tennis KO:", type(e).__name__, e); c["fail"] = time.time(); c["err"] = (type(e).__name__ + ": " + str(e))[:200]
            if c["d"] is not None: c["t"] = time.time() - TTL + 60
        return c["d"]
    finally: _lk_c.release()
def perime(): _lc["t"] = min(_lc["t"], time.time() - TTL - 1)
def annule(mid):
    """Un match qui ne se jouera pas : annule, ou disparu des pages alors qu'elles sont bien lues (et jamais appris)."""
    if not _lc["d"] or time.time() - _lc["t"] > 3600 or str(mid) in MEM.M["vus"]: return False
    try: T = pages()
    except Exception: return False
    m = next((m for t in T.values() for m in t["m"] if m["id"] == str(mid)), None)
    return bool(T) and (m is None or m["et"] == "PPD")
_ra = {"t": 0.0, "f": 0}
def rattrape():
    """Robot : apres une longue panne, les pages du jour ne montrent plus les tournois finis entre-temps. On relit une page tous les 3 jours depuis le dernier match connu (20 au plus, sans se presser)."""
    if _ra["f"] or not MEM.charge() or not MEM.M.get("relu") or time.time() - _ra["t"] < 3600: return 0
    _ra["t"] = time.time(); auj = datetime.now(PST).date(); j = date.fromisoformat(MEM.jour_iso(MEM.M["jour"])); n = 0; ko = 0
    if (auj - j).days <= 3: _ra["f"] = 1; return 0
    J = []; d = j + timedelta(days=1)
    while d < auj and len(J) < 10: J.append(d); d += timedelta(days=3)
    for d in J:
        for lg_ in ("atp", "wta"):
            try: n += apprend(lit(BASE + lg_ + "/scoreboard?dates=" + d.strftime("%Y%m%d"), 600, 40, _lit_page))
            except Exception as e: ko += 1; print("tennis rattrapage KO", lg_, d, type(e).__name__, str(e)[:80])
            time.sleep(H.get("pause", 1.5))
    if not ko: _ra["f"] = 1
    print("tennis : rattrapage de %d jours, %d matchs appris" % ((auj - j).days, n)); return n
def robot(): rattrape(); classements_tour()
def _tous(): d = _lc["d"] or {}; return list(d.get("an") or []) + [g for x in d.get("av") or [] for g in x["games"]]
# ------------------------------------------------------------------ le direct : une petite page ESPN (5 Ko), seulement quand un match se joue
_lv = {"t": 0.0, "d": None}; _lk_lv = threading.Lock(); _pl = {}; TTL_DIRECT = 12
def _lit_tete(t):
    out = {}
    for s in json.loads(t).get("sports") or []:
        for l in s.get("leagues") or []:
            for e in l.get("events") or []:
                if "singles" not in str((e.get("competitionType") or {}).get("slug")): continue
                P = sorted(e.get("competitors") or [], key=lambda x: _i(x.get("order"), 9))
                if len(P) != 2: continue
                A, B = P; w = 0 if A.get("winner") else 1 if B.get("winner") else None; ty = dict((e.get("fullStatus") or {}).get("type") or {}); ty.setdefault("state", e.get("status")); et, st, pz = _statut(ty, w is not None); S, K = _sets(A, B); r = {"et": et, "s": S, "w": w if et == "FINAL" else None}
                if st: r["st"] = st
                if K: r["k"] = K
                if pz: r["pz"] = 1
                for n, x in enumerate(P):
                    if x.get("possession") or x.get("serving"): r["sv"] = n + 1
                out[str(e.get("competitionId") or "")] = r
    return out
def _direct(): return any(g.get("etat") == "LIVE" for g in _lv["d"] or [])
def _bientot(h=24):
    now = datetime.now(UTC); return any(a and (_dt(a["utc"]) or now) - now < timedelta(hours=h) for a in _tous())
def _attendus():
    """Les matchs a suivre maintenant : en cours, ou dont l'heure est passee."""
    now = datetime.now(UTC); D = {g["id"]: g["etat"] for g in _lv["d"] or []}; L = []
    for a in _tous():
        d = _dt(a["utc"])
        if d and not a.get("tb") and -timedelta(hours=12) < d - now < timedelta(minutes=8) and (D.get(a["id"]) or a.get("et")) != "FINAL": L.append(a)
    return L
def _lv_ttl(): return TTL_DIRECT if _direct() else 40 if _attendus() else 90
def live():
    """Les scores de la journee, avec les chances recalculees des que le score change."""
    if _lv["d"] is not None and time.time() - _lv["t"] < _lv_ttl(): return _lv["d"]
    if _lc["d"] is None: return cached() and _lc["d"]["live"]
    if rapide.en_visite():
        rapide.a_cote("direct tennis", live, 0.7 if time.time() - _lv["t"] > 90 else 0); return _lv["d"] if _lv["d"] is not None else _lc["d"].get("live")
    with _lk_lv:
        if _lv["d"] is not None and time.time() - _lv["t"] < _lv_ttl(): return _lv["d"]
        X = _attendus(); V = {}
        for lg_, j in sorted({("atp" if a["g"] == "m" else "wta", _dt(a["utc"]).astimezone(PST).strftime("%Y%m%d")) for a in X}):
            try: V.update(lit(TETE % (lg_, j), TTL_DIRECT - 3, 15, _lit_tete))
            except Exception as e: print("tennis direct KO", lg_, j, type(e).__name__, str(e)[:80])
        vieux = {g["id"]: g for g in _lv["d"] or []}; base = {g["id"]: g for g in _lc["d"].get("live") or []}; out = []; fin = 0
        for a in _lc["d"].get("an") or []:
            v = V.get(a["id"]); g = leger(dict(v, id=a["id"], a=a["ext"], b=a["dom"])) if v else None; o = vieux.get(a["id"]); b = base.get(a["id"])
            if g is None: g = b if b and (b["etat"] == "FINAL" or not o) else (o or b)
            if g is None: continue
            if g["etat"] == "FINAL" and b and b["etat"] != "FINAL": fin = 1
            if g["etat"] == "LIVE" and a.get("p0") is not None:
                c = json.dumps([g["s"], a["p0"]]); z = _pl.get(a["id"])
                if not z or z[0] != c: z = _pl[a["id"]] = (c, H["chances"](a, g["s"]))
                g = dict(g, p=z[1])
            out.append(g)
        ids = {g["id"] for g in out}
        for k in [k for k in _pl if k not in ids]: _pl.pop(k, None)
        if fin and time.time() - _lc["t"] > 90:      # un match vient de finir : la suite du tableau est relue plus tot
            for u in list(_ca):
                if "/scoreboard?dates=" in u and u.startswith(BASE) and time.time() - _ca[u][0] > 240: _ca[u] = (0, _ca[u][1])
            perime()
        _lv["d"], _lv["t"] = out, time.time(); return out
# ------------------------------------------------------------------ hier, fiches, listes
_hi = {"k": None, "d": None, "ids": set()}
def hier():
    """La derniere journee finie, dans la meme forme que la page du jour : chaque match avec son analyse d'avant match et son score (lv)."""
    c = _lc["d"]
    if not c: return None
    L = [m for m in _choisis(pages()) if m["et"] == "FINAL" and m["night"] < c["night"]]
    if not L: return {"ok": True, "night": "", "games": [], "eq": {}, "to": {}}
    j = max(m["night"] for m in L); L = [m for m in L if m["night"] == j]; k = (c["night"], j, tuple(m["id"] for m in L))
    if _hi["k"] == k: return _hi["d"]
    eq = {}; G = []; vu = set(); TO = {}
    for m in L:
        i = tournoi(m["to"]); m["p"] = _p(m, i, m["ra"][1], m["rb"][1]); a = {x: y for x, y in _un(m, 0, eq, vu).items() if x not in ("rq", "rs")}; G.append(dict(a, lv=leger(m)))
        TO.setdefault(m["to"], dict({x: i[x] for x in ("nom", "ville", "pays", "su", "int", "m", "w", "M")}, po=max(POIDS.get(i["m"], 0), POIDS.get(i["w"], 0))))
    _hi.update(k=k, d={"ok": True, "night": j, "games": G, "eq": eq, "to": TO}, ids=vu); return _hi["d"]
def resultat(mid):
    """Le resultat d'un match termine : {"s": sets, "w": gagnant 0 ou 1, "st": F, R ou W, "a", "b"}, None s'il n'est pas fini."""
    mid = str(mid); k = MEM.M["vus"].get(mid); h = MEM.M["h"]
    if k is not None: a, b, _j, _t, i, S = h.lis(k); return {"s": S, "w": MEM.I_ga(i), "st": MEM.I_st(i), "a": h.ids[a], "b": h.ids[b]}
    g = next((g for g in _lv["d"] or [] if g["id"] == mid and g["etat"] == "FINAL"), None)
    return {"s": g["s"], "w": g["w"], "st": g.get("st") or "F", "a": g["ext"], "b": g["dom"]} if g and g.get("w") is not None else None
def liste(g):
    """Le classement montre : [[rang, nom, pays, points, numero ESPN ou « »]...]"""
    h = MEM.M["h"]; return [[z[0], h.nom[h.ix[z[4]]] if z[4] in h.ix else _endroit(z[1]), z[2] or (h.pays[h.ix[z[4]]] if z[4] in h.ix else ""), z[3], z[4]] for z in (CL[g] or {}).get("L") or [] if z[0] <= TOP]
_li = {}
def classement():
    if not MEM.charge(): return None
    classements(); k = (id(CL["m"]), id(CL["w"]))
    if _li.get("k") != k: _li.update(k=k, d={"d": {g: CL[g]["d"] for g in "mw"}, "m": liste("m"), "w": liste("w"), "pays": {c: v[0] for c, v in PAYS.items()}})
    return _li["d"]
def joueurs():
    """Les joueurs du top 500 que le site a deja vus jouer, pour la recherche et les listes."""
    c = classement()
    if not c: return None
    if _li.get("kj") != _li["k"]: _li.update(kj=_li["k"], j=[dict({"id": z[4], "n": z[1], "t": z[4], "g": g, "r": z[0], "pt": z[3], "cp": z[2], "pos": g}, **({"ph": H["photo"](z[4])} if H.get("photo") and H["photo"](z[4]) else {})) for g in "mw" for z in c[g] if z[4]])
    return _li["j"]
def _nf(n): return n.split(" ", 1)[-1]      # le nom de famille (« Fils », « de Minaur ») : partout ou la place manque
def _hm(u): t = _dt(u); return t.astimezone(H["FUSEAU"]).strftime("%H:%M") if t else ""
def connu(d, mid, pid):
    """Un pari sur un match : les vrais noms, le drapeau, la photo. None si le match ou le joueur n'existe pas."""
    mid, c = str(mid), str(pid)[3:]; h = MEM.M["h"]; E = (_lc["d"] or {}).get("eq") or {}
    if str(pid)[:3] != "eq:" or not MEM.M["ok"]: return None
    a = next((a for a in _tous() if a["id"] == mid), None)
    bo = a.get("bo") if a else None
    if a: x, y, u, d = a["ext"], a["dom"], a["utc"], a["night"]
    else:
        k = MEM.M["vus"].get(mid)
        if k is None: return None
        i, j, jj, _t, _i, _s = h.lis(k); x, y, u, d = h.ids[i], h.ids[j], "", MEM.jour_iso(jj)
    if c != "N" and c not in (x, y): return None
    def f(i): e = E.get(i) or {}; k = h.ix.get(i); return (e.get("nom") or (h.nom[k] if k is not None else "?"), e.get("cp") or (h.pays[k] if k is not None else ""))
    (A, pa), (B, pb) = f(x), f(y); n, p, i = (_nf(A) + " – " + _nf(B), "", x) if c == "N" else (A, pa, x) if c == x else (B, pb, y)
    return {"n": n, "bo": bo, "eq": i, "sg": p.upper(), "A": _nf(A), "B": _nf(B), "m": d + "|" + x + "@" + y, "h": "" if a and a.get("tb") else _hm(u), "u": u, "lo": DRAP % p if p else "", "co": coul(p), "ph": (H["photo"](i) if c != "N" and H.get("photo") else "") or ""}
def tete(pid, sg, s=0.0):
    """Pour l'image d'un ticket envoye : la photo libre du joueur, sinon son drapeau. b"" : pas encore pret."""
    b = H["octets"](pid) if H.get("octets") else None
    return b or (rapide.octets("espn.pays", str(sg).lower(), s) if sg else None)
def pour_recherche():
    """(sport, ligue, p, numero, nom, ligne du dessous, photo, drapeau, couleur, importance, « equipe » = lui-meme)"""
    A = {i for a in _tous() for i in (a["ext"], a["dom"])}
    for z in joueurs() or []:
        w = min(.88, max(.05, .9 - .23 * max(0., (z["r"] ** .5 - 1) / 5)) + (.04 if z["id"] in A else 0))
        yield ("tennis", "tennis", "p", z["id"], z["n"], ("N° %d mondial, tennis " % z["r"]) + ("femmes" if z["g"] == "w" else "hommes"), z.get("ph") or "", DRAP % z["cp"] if z["cp"] else "", coul(z["cp"]), round(w, 2), z["id"])
def _lit_fiche(t):
    d = json.loads(t); return {"age": d.get("age"), "bd": str(d.get("dateOfBirth") or "")[:10], "cm": round(float(d["height"]) * 2.54) if d.get("height") else None, "kg": round(float(d["weight"]) * .4536) if d.get("weight") else None, "ville": str((d.get("birthPlace") or {}).get("summary") or "").split(",")[0].strip()[:40], "main": {"RIGHT": "Droite", "LEFT": "Gauche"}.get(str((d.get("hand") or {}).get("type") or "").upper(), ""), "pro": _i(d.get("debutYear")) or None}
def joueur(pid):
    """La fiche d'un joueur : identite, classement, bilan par surface sur 12 mois, 12 derniers matchs, prochain match."""
    pid = str(pid); h = MEM.M["h"]
    if not MEM.charge() or pid not in MEM.M["h"].ix: return None
    h = MEM.M["h"]; classements(); k = h.ix[pid]; g = h.g[k]; auj = datetime.now(UTC).date(); r = RG.get(pid); an = (auj - timedelta(days=365)).isoformat(); f = {}
    try: f = lit(FICHE % ("atp" if g == "m" else "wta", pid), 86400, 8, _lit_fiche)
    except Exception as e: print("tennis fiche KO", pid, type(e).__name__, str(e)[:60])
    D = MEM.derniers(pid, 12); b = MEM.bilan(pid, an); s = MEM.serie(pid); c = h.pays[k]
    o = {"id": pid, "n": h.nom[k], "g": g, "t": pid, "cp": c, "pays": pays(c), "co": coul(c), "logo": DRAP % c if c else "", "rg": r and r[0], "pts": r and r[1], "b12": b, "ban": MEM.bilan(pid, "%d-01-01" % auj.year), "serie": s, "cl": CL[g]["d"] if CL[g] else "",
         "der": [dict(x, to=tournoi(x["to"])["nom"], ry=MEM.TOURS[x["r"]]) for x in D]}
    o.update({x: y for x, y in f.items() if y})
    p = H["photo"](pid) if H.get("photo") else ""
    if p: o["ph"] = p
    if H.get("credit") and H["credit"](pid): o["cr"] = H["credit"](pid)
    a = next((a for a in _tous() if pid in (a["dom"], a["ext"]) and a.get("et") != "FINAL"), None)
    if a: o["px"] = {"night": a["night"], "ext": a["ext"], "dom": a["dom"], "utc": a["utc"], "heure": a["heure"], "to": a["to"]}
    return o
def etat(): D = _lc.get("d") or {}; return dict(MEM.etat(), an=len(D.get("an") or []), av=sum(len(x["games"]) for x in D.get("av") or []), night=D.get("night"), cl={g: ((CL[g] or {}).get("d"), len((CL[g] or {}).get("L") or [])) for g in "mw"}, clerr=_cl["err"], err2=_lc["err"])
