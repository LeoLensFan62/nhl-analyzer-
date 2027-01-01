# -*- coding: utf-8 -*-
# ===================== FOOT ANALYZER by xLeo62 =====================
# Ligue 1, LaLiga, Premier League, Bundesliga, Serie A + Ligue des champions, Ligue Europa, Ligue Conference.
# Donnees : ESPN (gratuit, sans cle). Le site garde tous les matchs de la saison dans sa base
# et recalcule tout lui-meme : forces des equipes, % de victoire / nul / defaite, % des joueurs,
# fiabilite et risques. Fichiers : foot_serveur.py (ce fichier), foot_page.py, foot_design.py.
# Ils se mettent a cote du serveur.py du hockey : le foot s'ouvre a l'adresse /foot/ du meme site.
# (seul, il marche aussi : python foot_serveur.py)
import http.server, socketserver, requests, reseau, math, json, time, sys, os, threading, re
import hashlib, hmac, secrets, random, urllib.parse, gzip, unicodedata, html as _html
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta, date as _date
try: _ICI = os.path.dirname(os.path.abspath(__file__))
except NameError: _ICI = os.getcwd()
sys.path.insert(0, _ICI or ".")
try:
    import menage; menage.regler()      # memoire du serveur rendue apres chaque grosse lecture (fichier menage.py)
except Exception: menage = None
try:
    from zoneinfo import ZoneInfo
    FUSEAU = ZoneInfo("Europe/Paris")
except Exception:
    FUSEAU = timezone.utc

# ---------------- les 5 championnats + les 3 coupes d'Europe ----------------
# zones : (de, a, code, nom). Si ESPN donne les zones exactes (notes du classement), on prend les siennes.
# q = niveau du championnat (1 = Premier League) : sert a comparer des clubs de pays differents en Coupe d'Europe.
# eu = coupe d'Europe ; nbj = matchs par equipe dans la phase de ligue ; inc = niveau suppose d'un club qu'on ne connait pas
# (club etranger : ni L1, ni Liga, ni PL, ni Bundesliga, ni Serie A) en (attaque, defense).
# cn = coupe nationale (Coupe de France) : un seul match par tour, tirs au but directement si egalite, des clubs amateurs
# (inc = niveau suppose d'un club amateur : il recoit en general, et perd le plus souvent contre un club pro).
EU_ZONES = [(1, 8, "q8", "Qualifié pour les 8es"), (9, 24, "kob", "Barrages (16es)"), (25, 36, "elim", "Éliminé")]
try: import pepites as recap_pep      # les pepites qui passent (commun avec le hockey)
except ImportError: recap_pep = None
try: import cartes            # le style « les cartes » : polices et carte du jour (commun avec le hockey)
except ImportError: cartes = None
import rapide               # la vitesse : reponse immediate aux visiteurs, photos legeres (commun avec le hockey)
import tickets              # les tickets securite et fun, 3 par cote (commun avec le hockey)
import prix                 # le juste prix, et quels paris paient le mieux (commun avec le hockey)
import gardiens             # les gardiens, cote a cote (commun avec le hockey)
import tirs                 # les tirs du match : combien, quand, et qui (commun avec le hockey)
import envoi                # envoyer un ticket a un pote (commun avec le hockey)
import veille               # les tickets suivis par les alertes (commun avec le hockey)
LIGUES = OrderedDict([
    ("l1",   {"espn": "fra.1", "nom": "Ligue 1", "court": "L1", "pays": "France", "q": 0.85,
              "zones": [(1, 3, "ldc", "Ligue des champions"), (4, 4, "ldcq", "Ligue des champions (qualif.)"), (5, 5, "lde", "Ligue Europa"),
                        (6, 6, "conf", "Ligue Conférence"), (16, 16, "bar", "Barrage"), (17, 18, "rel", "Relégation")]}),
    ("liga", {"espn": "esp.1", "nom": "LaLiga", "court": "Liga", "pays": "Espagne", "q": 0.95,
              "zones": [(1, 4, "ldc", "Ligue des champions"), (5, 5, "lde", "Ligue Europa"), (6, 6, "conf", "Ligue Conférence"), (18, 20, "rel", "Relégation")]}),
    ("pl",   {"espn": "eng.1", "nom": "Premier League", "court": "PL", "pays": "Angleterre", "q": 1.0,
              "zones": [(1, 4, "ldc", "Ligue des champions"), (5, 5, "lde", "Ligue Europa"), (6, 6, "conf", "Ligue Conférence"), (18, 20, "rel", "Relégation")]}),
    ("bl",   {"espn": "ger.1", "nom": "Bundesliga", "court": "Bundes.", "pays": "Allemagne", "q": 0.93,
              "zones": [(1, 4, "ldc", "Ligue des champions"), (5, 5, "lde", "Ligue Europa"), (6, 6, "conf", "Ligue Conférence"),
                        (16, 16, "bar", "Barrage"), (17, 18, "rel", "Relégation")]}),
    ("sa",   {"espn": "ita.1", "nom": "Serie A", "court": "Serie A", "pays": "Italie", "q": 0.93,
              "zones": [(1, 4, "ldc", "Ligue des champions"), (5, 5, "lde", "Ligue Europa"), (6, 6, "conf", "Ligue Conférence"), (18, 20, "rel", "Relégation")]}),
    ("ucl",  {"espn": "uefa.champions", "nom": "Ligue des champions", "court": "LDC", "pays": "Europe", "eu": True, "nbj": 8, "inc": (1.05, 0.98), "zones": EU_ZONES}),
    ("uel",  {"espn": "uefa.europa", "nom": "Ligue Europa", "court": "Europa", "pays": "Europe", "eu": True, "nbj": 8, "inc": (0.95, 1.05), "zones": EU_ZONES}),
    ("uecl", {"espn": "uefa.europa.conf", "nom": "Ligue Conférence", "court": "Conf.", "pays": "Europe", "eu": True, "nbj": 6, "inc": (0.82, 1.18), "zones": EU_ZONES}),
    ("cdf",  {"espn": "fra.coupe_de_france", "nom": "Coupe de France", "court": "Coupe Fr.", "pays": "France", "cn": True, "inc": (0.45, 2.3), "zones": []}),
])
LG_IDS = list(LIGUES.keys())
def _coupe(lg): return bool(LIGUES.get(lg, {}).get("eu") or LIGUES.get(lg, {}).get("cn"))
LG_DOM = [lg for lg in LG_IDS if not _coupe(lg)]      # les 5 championnats
LG_EU = [lg for lg in LG_IDS if _coupe(lg)]           # les coupes : les 3 coupes d'Europe + la Coupe de France
LG_DEF = "l1"
def est_eu(lg): return _coupe(lg)                      # une coupe (d'Europe ou de France) : peu de matchs, clubs de niveaux differents
def est_europe(lg): return bool(LIGUES.get(lg, {}).get("eu"))     # seulement les coupes d'Europe
def est_cn(lg): return bool(LIGUES.get(lg, {}).get("cn"))          # la Coupe de France
# coupes nationales (seulement pour savoir qui a joue en semaine : fatigue). La Coupe de France est une competition a part.
COUPES = OrderedDict([("esp.copa_del_rey", "Coupe du Roi"), ("eng.fa", "FA Cup"),
                      ("eng.league_cup", "Coupe de la Ligue anglaise"), ("ger.dfb_pokal", "Coupe d'Allemagne"), ("ita.coppa_italia", "Coupe d'Italie")])
EUROPE = ("uefa.champions", "uefa.europa", "uefa.europa.conf")
# championnats des clubs etrangers (Benfica, Ajax, Celtic...) : on garde seulement les resultats, pour mesurer le niveau
# de ces clubs en Coupe d'Europe, leur forme et leur fatigue. (nom, abreviation, q = niveau du championnat, 1 = Premier League)
# Un championnat qu'ESPN ne donne pas est simplement ignore (le site reessaie chaque jour).
FOND = OrderedDict([
    ("fra.2", ("Ligue 2", "L2", 0.64)),          # les clubs de Ligue 2 en Coupe de France
    ("por.1", ("Liga Portugal", "POR", 0.80)), ("ned.1", ("Eredivisie (Pays-Bas)", "NED", 0.80)), ("bel.1", ("Pro League (Belgique)", "BEL", 0.74)),
    ("tur.1", ("Süper Lig (Turquie)", "TUR", 0.73)), ("aut.1", ("Bundesliga (Autriche)", "AUT", 0.69)), ("cze.1", ("Championnat tchèque", "CZE", 0.68)),
    ("gre.1", ("Super League (Grèce)", "GRE", 0.68)), ("sco.1", ("Premiership (Écosse)", "SCO", 0.67)), ("sui.1", ("Super League (Suisse)", "SUI", 0.67)),
    ("den.1", ("Superliga (Danemark)", "DAN", 0.66)), ("nor.1", ("Eliteserien (Norvège)", "NOR", 0.64)), ("ukr.1", ("Premier League (Ukraine)", "UKR", 0.63)),
    ("pol.1", ("Ekstraklasa (Pologne)", "POL", 0.63)), ("cro.1", ("HNL (Croatie)", "CRO", 0.62)), ("swe.1", ("Allsvenskan (Suède)", "SUE", 0.60)),
    ("srb.1", ("SuperLiga (Serbie)", "SRB", 0.60)), ("isr.1", ("Ligat HaAl (Israël)", "ISR", 0.60)), ("cyp.1", ("Championnat chypriote", "CYP", 0.60)),
    ("rou.1", ("Liga I (Roumanie)", "ROU", 0.58)), ("hun.1", ("NB I (Hongrie)", "HUN", 0.56)),
])
def est_fond(x): return x in FOND
_EB = (os.environ.get("ESPN_BASE") or "https://site.api.espn.com").strip().rstrip("/")   # ne pas toucher (sert aux tests)
ESPN_SITE = _EB + "/apis/site/v2/sports/soccer/"
ESPN_V2 = _EB + "/apis/v2/sports/soccer/"
# 2e adresse officielle d'ESPN (celle de son site web) : essayee si la 1re refuse la demande
ESPN_ALT = ((os.environ.get("ESPN_ALT_BASE") or "").strip().rstrip("/") + "/apis/site/v2/sports/soccer/") if os.environ.get("ESPN_ALT_BASE") \
    else ("" if os.environ.get("ESPN_BASE") else "https://site.web.api.espn.com/apis/site/v2/sports/soccer/")
PHOTO = "https://a.espncdn.com/i/headshots/soccer/players/full/%s.png"
UA = {"User-Agent": "Mozilla/5.0 (compatible; foot-analyzer/1.0)", "Accept": "application/json"}
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]

# ---------------- petits outils ----------------
def _num(v, d=0.0):
    try:
        x = float(v)
        return x if x == x else d
    except Exception:
        return d
def _int(v, d=0):
    try: return int(float(v))
    except Exception: return d
def _jz(o): return json.dumps(o, separators=(",", ":"), ensure_ascii=True) if o is not None else None
def _jl(s, d=None):
    try: return json.loads(s) if s else d
    except Exception: return d
def maintenant(): return datetime.now(timezone.utc)
def aujourdhui(): return datetime.now(FUSEAU).strftime("%Y-%m-%d")
def jour_plus(d, n): return (datetime.strptime(d, "%Y-%m-%d") + timedelta(days=n)).strftime("%Y-%m-%d")
def iso_utc(s):
    """'2026-12-12T20:00Z' -> datetime UTC (ou None)."""
    if not s: return None
    try:
        s = str(s).strip().replace("Z", "+00:00")
        if re.match(r".*T\d\d:\d\d\+", s): s = s.replace("+", ":00+", 1)
        d = datetime.fromisoformat(s)
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except Exception:
        return None
def jour_paris(dt): return dt.astimezone(FUSEAU).strftime("%Y-%m-%d") if dt else ""
def heure_paris(dt): return dt.astimezone(FUSEAU).strftime("%H:%M") if dt else ""
def jour_long(d):
    try:
        x = datetime.strptime(d, "%Y-%m-%d")
        return "%s %d %s" % (JOURS[x.weekday()], x.day, MOIS[x.month - 1])
    except Exception:
        return d or ""
def saison_bornes():
    """La saison en cours : du 1er juillet au 30 juin."""
    n = datetime.now(FUSEAU); y = n.year if n.month >= 7 else n.year - 1
    return "%d-07-01" % y, "%d-06-30" % (y + 1)
def safe(f, *a, **k):
    try: return f(*a, **k)
    except Exception as e:
        print("KO", getattr(f, "__name__", "?"), type(e).__name__, str(e)[:160]); return None

# ---------------- appels a ESPN (avec suivi pour la page de diagnostic) ----------------
NET = {"ok": 0, "ko": 0, "last": "", "err": [], "t": 0.0}
_netlk = threading.Lock()
class HttpErr(Exception):
    def __init__(s, code, msg):
        Exception.__init__(s, msg); s.code = code
def _qs(params):
    return ("?" + "&".join("%s=%s" % kv for kv in params.items())) if params else ""
def net_err(txt):
    with _netlk:
        NET["ko"] += 1; NET["last"] = txt[:240]
        NET["err"] = (NET["err"] + [time.strftime("%H:%M:%S") + " " + NET["last"]])[-12:]
def getj(url, params=None, tries=2, timeout=15, quiet=False):
    """quiet=True : l'echec n'est pas note dans le diagnostic (celui qui appelle va essayer autre chose)."""
    last = None
    for i in range(tries):
        try:
            r = reseau.get(url, params=params, headers=UA, timeout=timeout)
            if r.status_code == 200:
                js = r.json()
                with _netlk: NET["ok"] += 1; NET["t"] = time.time()
                return js
            corps = " ".join(str(getattr(r, "text", "") or "").split())[:110]
            last = HttpErr(r.status_code, "HTTP %d sur %s%s%s" % (r.status_code, url.split("//", 1)[-1][:90], _qs(params),
                                                                 (" : " + corps) if corps else ""))
            if r.status_code in (400, 401, 403, 404, 405, 406, 422): break
        except Exception as e:
            last = e
        if i < tries - 1: time.sleep(0.5 * (i + 1))
    if not quiet: net_err(type(last).__name__ + " " + str(last))
    raise last

# ---------------- base de donnees (Postgres sur Render, sinon un fichier local) ----------------
# Toutes les tables du site foot commencent par ft_ : on peut utiliser LA MEME base que le site hockey
# sans rien melanger.
DB_URL = (os.environ.get("DATABASE_URL") or "").strip()
ADMIN_USER = (os.environ.get("ADMIN_USER") or "").strip().lower()
UNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,20}$")
NIGHT_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SESS_DAYS = 30; MAX_BUT = 3; PW_ITER = 200000
TABLES = (
    "CREATE TABLE IF NOT EXISTS ft_users(id {PK},uname TEXT NOT NULL,uname_lc TEXT NOT NULL UNIQUE,pw TEXT NOT NULL,created BIGINT NOT NULL,last_login BIGINT,last_seen BIGINT,logins INTEGER NOT NULL DEFAULT 0,device TEXT)",
    "CREATE TABLE IF NOT EXISTS ft_sessions(token TEXT PRIMARY KEY,user_id INTEGER NOT NULL,created BIGINT NOT NULL,expires BIGINT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS ft_picks(id {PK},user_id INTEGER NOT NULL,night TEXT NOT NULL,kind TEXT NOT NULL,game_id BIGINT NOT NULL,sel TEXT NOT NULL,label TEXT NOT NULL,team TEXT,opp TEXT,prob INTEGER,cote REAL,start_utc TEXT,status TEXT NOT NULL DEFAULT 'attente',points INTEGER NOT NULL DEFAULT 0,created BIGINT NOT NULL,lg TEXT,UNIQUE(user_id,kind,game_id,sel))",
    "CREATE INDEX IF NOT EXISTS ft_picks_night ON ft_picks(night)",
    "CREATE TABLE IF NOT EXISTS ft_visits(day TEXT PRIMARY KEY,n INTEGER NOT NULL DEFAULT 0)",
    "CREATE TABLE IF NOT EXISTS ft_kv(k TEXT PRIMARY KEY,v TEXT NOT NULL,t BIGINT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS ft_match(lg TEXT NOT NULL,eid TEXT NOT NULL,date TEXT NOT NULL,utc TEXT,h TEXT,a TEXT,bh INTEGER,ba INTEGER,st TEXT,det INTEGER NOT NULL DEFAULT 0,js TEXT,PRIMARY KEY(lg,eid))",
    "CREATE TABLE IF NOT EXISTS ft_pm(lg TEXT NOT NULL,eid TEXT NOT NULL,pid TEXT NOT NULL,tid TEXT,date TEXT,st INTEGER,mins INTEGER,g INTEGER,a INTEGER,sh INTEGER,sot INTEGER,yc INTEGER,rc INTEGER,pos TEXT,nom TEXT,PRIMARY KEY(lg,eid,pid))",
    "CREATE TABLE IF NOT EXISTS ft_cup(eid TEXT PRIMARY KEY,comp TEXT,date TEXT,utc TEXT,h TEXT,a TEXT,st TEXT)",
    "CREATE TABLE IF NOT EXISTS ft_photo(pid TEXT PRIMARY KEY,url TEXT,page TEXT,t BIGINT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS ft_fond(eid TEXT PRIMARY KEY,comp TEXT,date TEXT,utc TEXT,h TEXT,a TEXT,bh INTEGER,ba INTEGER,st TEXT)",
    "CREATE TABLE IF NOT EXISTS ft_px(eid TEXT PRIMARY KEY,js TEXT)",      # resume des tirs et des postes d'un match (foot_calcul.py)
    "CREATE TABLE IF NOT EXISTS ft_prev(lg TEXT NOT NULL,eid TEXT NOT NULL,date TEXT NOT NULL,h TEXT,a TEXT,p1 INTEGER,pn INTEGER,p2 INTEGER,fav TEXT,pf INTEGER,o25 INTEGER,xh REAL,xa REAL,res TEXT,bh INTEGER,ba INTEGER,mode TEXT,k TEXT,cx TEXT,created BIGINT NOT NULL,PRIMARY KEY(lg,eid))",
    "CREATE INDEX IF NOT EXISTS ft_prev_date ON ft_prev(lg,date)",
    "CREATE TABLE IF NOT EXISTS ft_pj(lg TEXT NOT NULL,eid TEXT NOT NULL,pid TEXT NOT NULL,date TEXT NOT NULL,nom TEXT,tid TEXT,opp TEXT,dom INTEGER,pos TEXT,tit INTEGER,mexp INTEGER,xg REAL,oga REAL,pw INTEGER,pb INTEGER,pa INTEGER,pp INTEGER,p2 INTEGER,g INTEGER,a INTEGER,jou INTEGER,mins INTEGER,pep INTEGER,k TEXT,mode TEXT,created BIGINT NOT NULL,PRIMARY KEY(lg,eid,pid))",
    "CREATE INDEX IF NOT EXISTS ft_pj_jou ON ft_pj(lg,jou,date)",
    "CREATE TABLE IF NOT EXISTS ft_prono(lg TEXT NOT NULL,night TEXT NOT NULL,data TEXT NOT NULL,fige INTEGER NOT NULL DEFAULT 0,regle INTEGER NOT NULL DEFAULT 0,created BIGINT NOT NULL,maj BIGINT NOT NULL,PRIMARY KEY(lg,night))",
)
FOOT_TABLES = tuple(re.findall(r"CREATE TABLE IF NOT EXISTS (\w+)", " ".join(TABLES)))
class Store:
    def __init__(self):
        self.lk = threading.RLock(); self.cx = None; self.ready = False; self.fail_t = 0.0; self.err = ""
        self.kind = "postgres" if DB_URL.startswith(("postgres://", "postgresql://")) else "sqlite"
        self.persistent = (self.kind == "postgres") or bool(os.environ.get("DB_PATH"))
        self.eco = None
        if self.kind == "postgres":   # MODE ECONOME (fichier econome.py) : copie locale, Neon lu au demarrage, sauvegarde toutes les heures
            try:
                import econome
                if econome.actif(): self.eco = econome.copie("foot", os.path.join(os.environ.get("ECO_DOSSIER") or ".", "eco_foot.db"), FOOT_TABLES, self)
            except ImportError: pass
            except Exception as e: print("mode econome indisponible :", type(e).__name__)
        self.pg = (self.kind == "postgres" and self.eco is None)   # True : chaque requete part directement vers Postgres
    def _connect(self):
        if time.time() - self.fail_t < 20: raise Exception("base injoignable, nouvel essai dans quelques secondes")
        try:
            if self.pg:
                import psycopg2
                cx = psycopg2.connect(DB_URL, connect_timeout=10); cx.autocommit = True
            else:
                import sqlite3
                if self.eco is not None and self.eco.preparer(): self.ready = False   # copie telechargee depuis Neon
                cx = sqlite3.connect(self.eco.chemin if self.eco is not None else (os.environ.get("DB_PATH") or "foot.db"), check_same_thread=False, timeout=15); cx.isolation_level = None
            self.cx = cx
            if not self.ready:
                self._schema(); self.ready = True
            if self.eco is not None: self.eco.apres_schema()
            self.err = ""
        except Exception as e:
            if self.cx is not None:
                try: self.cx.close()
                except Exception: pass
            self.cx = None; self.fail_t = time.time(); self.err = str(e)[:200]
            print("base de donnees KO:", self.err); raise
    def _schema(self):
        pk = "SERIAL PRIMARY KEY" if self.pg else "INTEGER PRIMARY KEY AUTOINCREMENT"
        for q in TABLES: self._run(q.replace("{PK}", pk))
    def _run(self, q, args=(), fetch=None):
        if self.pg: q = q.replace("?", "%s")
        cur = self.cx.cursor()
        try:
            cur.execute(q, tuple(args))
            if fetch == "one": return cur.fetchone()
            if fetch == "all": return cur.fetchall()
            return cur.rowcount
        finally:
            cur.close()
    def q(self, q, args=(), fetch=None):
        with self.lk:
            for attempt in (0, 1):
                if self.cx is None: self._connect()
                try:
                    r = self._run(q, args, fetch)
                    if self.eco is not None and q.lstrip()[:6].upper() in ("INSERT", "DELETE", "UPDATE"): self.eco.note(q)
                    return r
                except Exception as e:
                    if type(e).__name__ not in ("OperationalError", "InterfaceError") or attempt == 1: raise
                    try: self.cx.close()
                    except Exception: pass
                    self.cx = None
    def many(self, tete, rows, fin=""):
        """INSERT en paquets : 'INSERT INTO t(a,b) VALUES' + (?,?),(?,?)... + fin. Beaucoup plus rapide ligne par ligne."""
        if not rows: return 0
        nc = len(rows[0]); paq = max(1, min(200, 900 // nc)); n = 0
        for i in range(0, len(rows), paq):
            bloc = rows[i:i + paq]
            ph = ",".join(["(" + ",".join(["?"] * nc) + ")"] * len(bloc))
            args = [v for r in bloc for v in r]
            self.q(tete + " " + ph + (" " + fin if fin else ""), args); n += len(bloc)
        return n
DB = Store()
# ---------------- LE NOUVEAU CALCUL (foot_calcul.py + foot_depart.json). Sans ces 2 fichiers, l'ancien calcul continue. ----------------
try: import foot_calcul as FC
except ImportError: FC = None
NC_V = "2"                 # version du calcul : quand elle change, les % des matchs passes de la saison sont recalcules
PXM = {}                   # resume des tirs et des postes, match par match (texte JSON) : ceux lus par le site ; les plus anciens sont dans foot_depart.json
def nc_ok():
    try: return FC is not None and FC.S.charge()
    except Exception: return False
def _px(eid):
    s = PXM.get(str(eid))
    if s: return _jl(s)
    return FC.S.fx.get(str(eid)) if FC is not None else None
def _cotes_av(m):
    """Les cotes d'avant-match du match (donnees publiques d'ESPN), ou None."""
    c = m.get("oc") or ((_px(m["eid"]) or {}).get("c") if m.get("st") == "post" else None)
    return c if isinstance(c, list) and len(c) >= 3 else None
def _fc_lam(M, lg, m):
    """Buts attendus d'un match de coupe, d'apres le niveau des 2 clubs dans leur championnat (la memoire apprend avec ca)."""
    t0 = FC.jour_n(m["date"]); an = FC.saison(m["date"]); F = []
    for t in (m["h"], m["a"]):
        d = dom_de(t)
        if d: q = LIGUES[d].get("q", 0.9); a_, d_ = M.force(t, t0, an); F.append((a_ * q, d_ / q)); continue
        f = fond_de(t); F.append((FOND[f][2], 1 / FOND[f][2]) if f else (LIGUES[lg].get("inc") or (0.9, 1.1)))
    lh, la = 1.5 * F[0][0] * F[1][1], 1.2 * F[1][0] * F[0][1]; rc = FC.P.get("rc", 0.5)
    return max(0.3, min(3.5, 1.6 * (lh / 1.6) ** rc)), max(0.25, min(3.2, 1.25 * (la / 1.25) ** rc))
def _fc_matchs():
    L = []
    for lg in LG_IDS:
        cup = lg not in LG_DOM
        for m in index(lg)["fin"]:
            d = int(m.get("det") or 0)
            if d != 1 and d > -3: continue           # feuille pas encore lue : elle comptera des qu'elle le sera
            eid = m["eid"]; k = {"lg": lg, "date": m["date"], "h": m["h"], "a": m["a"], "bh": m["bh"], "ba": m["ba"]}
            L.append((m["date"], k, E[lg].pm.get(eid) or (), (lambda e=eid: _px(e)), (eid, m["bh"], m["ba"], d, 1 if (eid in PXM or eid in FC.S.fx) else 0),
                      (lambda M, lg=lg, m=k: _fc_lam(M, lg, m)) if cup else None, m.get("utc") or ""))
    L.sort(key=lambda z: (z[0], z[6], z[4][0]))
    return L
def fc_mem(D):
    """La memoire du calcul le matin du jour D (a utiliser sous FC.S.lk)."""
    return FC.S.le(D, _fc_matchs, tuple(E[lg].ver for lg in LG_IDS))
_nc_r = {"ok": False}
def nc_regle():
    """Avec le nouveau calcul, tout est deja dans le % : les corrections apprises apres coup repartent de zero, avec beaucoup de prudence."""
    global RQ_K, RQ_KC, RJ_K, RJ_KC
    if _nc_r["ok"] or not nc_ok(): return
    _nc_r["ok"] = True; RQ_K, RQ_KC, RJ_K, RJ_KC = 400.0, 300.0, 1500.0, 150.0
    for k in RQ_PRIOR: RQ_PRIOR[k] = 0.0
    for k in RJ_PRIOR: RJ_PRIOR[k] = 1.0
def fc_fin_saison():
    """En juin : la memoire est gardee en base, elle servira de depart a la saison suivante."""
    if not nc_ok(): return
    deb = "%s-07-01" % aujourdhui()[:4]
    if aujourdhui()[5:7] != "06" or kv_get("fc:base", 20 * 3600): return
    with FC.S.lk: kv_set("fc:base", {"deb": deb, "M": fc_mem(deb).json(FC.jour_n(deb))})
def kv_get(k, maxage=None):
    try:
        r = DB.q("SELECT v,t FROM ft_kv WHERE k=?", (k,), "one")
        if not r: return None
        if maxage is not None and time.time() - int(r[1]) > maxage: return None
        return _jl(r[0])
    except Exception as e:
        print("kv lecture KO", k, e); return None
def kv_set(k, v):
    try:
        DB.q("INSERT INTO ft_kv(k,v,t) VALUES(?,?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v,t=excluded.t", (k, _jz(v), int(time.time())))
    except Exception as e:
        print("kv ecriture KO", k, e)

# ===================== LES DONNEES : ESPN -> base -> memoire =====================
# Chaque match de la saison est garde (score, buteurs, compos, minutes de chaque joueur).
# Ainsi le site recalcule lui-meme toutes les stats, et peut verifier ses pronostics
# sur toute la saison en n'utilisant que ce qui etait connu AVANT chaque match.
class Ligue:
    def __init__(self, lg):
        self.lg = lg; self.cfg = LIGUES[lg]; self.code = self.cfg["espn"]
        self.eq = {}        # tid -> equipe
        self.m = {}         # eid -> match (jamais modifie sur place : on remplace le dict entier)
        self.pm = {}        # eid -> [lignes joueurs]
        self.pl = {}        # pid -> {"nom","pos","tid","d"}
        self.cl = None      # classement officiel ESPN (tid -> ligne)
        self.cal = None; self.cal_x = None; self.cal_t = 0.0; self.mode = None
        self.ver = 0; self.idx = None
        self.sync = {"etat": "en attente", "fait": 0, "total": 0, "t": 0.0, "init": False, "err": ""}
        self.t_fen = 0.0; self.t_cl = 0.0; self.t_live = 0.0; self.t_xi = 0.0
E = {lg: Ligue(lg) for lg in LG_IDS}
CUP = {"par": {}, "n": 0, "t": 0.0, "init": False}
_LK = threading.RLock()
# colonnes d'une ligne joueur (tuple)
J_EID, J_PID, J_TID, J_DATE, J_ST, J_MIN, J_G, J_A, J_SH, J_SOT, J_YC, J_RC, J_POS = range(13)

def logo_de(tid): return "https://a.espncdn.com/i/teamlogos/soccer/500/%s.png" % tid
def _equipe(t):
    if not isinstance(t, dict): return None
    tid = str(t.get("id") or "").strip()
    if not tid or not tid.isdigit(): return None
    logo = t.get("logo") or ""
    if not logo:
        L = t.get("logos") or []
        if L and isinstance(L[0], dict): logo = L[0].get("href") or ""
    nom = t.get("displayName") or t.get("name") or t.get("shortDisplayName") or tid
    court = t.get("shortDisplayName") or t.get("name") or nom
    ab = re.sub(r"[^A-Z0-9]", "", str(t.get("abbreviation") or court[:3]).upper())[:4] or tid[:3]
    coul = str(t.get("color") or "")
    return {"id": tid, "ab": ab, "nom": str(nom)[:40], "court": str(court)[:24], "logo": logo if str(logo).startswith("https://") else logo_de(tid),
            "coul": coul if re.match(r"^[0-9a-fA-F]{6}$", coul) else ""}
def _minute(s):
    """"67'" -> 67 ; "45'+2'" -> 45 ; "90'+4'" -> 90."""
    m = re.match(r"\s*(\d+)", str(s or ""))
    return min(120, int(m.group(1))) if m else None
def _poste(p):
    if isinstance(p, dict): ab = str(p.get("abbreviation") or "").upper(); nm = str(p.get("name") or p.get("displayName") or "").lower()
    else: ab = str(p or "").upper(); nm = ""
    if ab in ("SUB", "S", "SU") or "substitute" in nm: return ""
    if ab.startswith("G") or "goalkeeper" in nm: return "G"
    if re.match(r"^(CD|CB|LB|RB|LWB|RWB|SW|D)", ab) or "defender" in nm or "back" in nm: return "D"
    if re.match(r"^(CM|DM|AM|LM|RM|CDM|CAM|M)", ab) or "midfield" in nm: return "M"
    if re.match(r"^(ST|CF|LW|RW|SS|F|W)", ab) or "forward" in nm or "striker" in nm or "wing" in nm: return "F"
    return ""

# ---------------- la phase d'un match de coupe d'Europe ----------------
# ESPN l'ecrit dans les "notes" du match (ex : "League Phase - Matchday 6", "Round of 16 - 2nd Leg").
PHASES = (("league phase", "l", "Phase de ligue"), ("league stage", "l", "Phase de ligue"), ("group stage", "l", "Phase de ligue"),
          ("knockout round play", "bar", "Barrages"), ("knockout phase play", "bar", "Barrages"), ("knockout play", "bar", "Barrages"),
          ("round of 64", "r64", "32es de finale"), ("round of 32", "r32", "16es de finale"),
          ("sixth round", "t6", "6e tour"), ("seventh round", "t7", "7e tour"), ("eighth round", "t8", "8e tour"),
          ("round of 16", "r16", "8es de finale"), ("round of sixteen", "r16", "8es de finale"), ("quarter", "qf", "Quarts de finale"),
          ("semi", "sf", "Demi-finales"), ("qualif", "q", "Qualifications"), ("play-off", "bar", "Barrages"), ("playoff", "bar", "Barrages"),
          ("final", "f", "Finale"))
def phase_txt(txt, leg=None):
    """'Round of 16 - 2nd Leg' -> ('r16', '8es de finale · retour', None, 2)."""
    t = str(txt or "").lower()
    if not t and not leg: return None
    code = lab = None
    for k, c, l in PHASES:
        if k in t: code, lab = c, l; break
    md = None
    mm = re.search(r"(?:matchday|journ[ée]e|round)\s*(\d+)", t) if code == "l" else None
    if mm: md = int(mm.group(1)); lab += " · J%d" % md
    if leg is None:
        if re.search(r"1st leg|first leg|\bleg 1\b", t): leg = 1
        elif re.search(r"2nd leg|second leg|\bleg 2\b", t): leg = 2
    if code is None:
        if not leg: return None
        code, lab = "ko", "Phase finale"
    if leg in (1, 2) and code != "l": lab += " · " + ("aller" if leg == 1 else "retour")
    return code, lab, md, leg
def _phase_ev(ev, comp):
    txt = " ".join(str((n or {}).get("headline") or (n or {}).get("text") or "") for n in comp.get("notes") or [] if isinstance(n, dict))
    leg = comp.get("leg")
    leg = _int((leg or {}).get("value"), None) if isinstance(leg, dict) else _int(leg, None) if leg not in (None, "") else None
    lg_ = leg if leg in (1, 2) else None
    r = phase_txt(txt, lg_) if txt.strip() else None
    if r is None or r[0] == "ko":      # note sans le tour (ex : « Nice advance 6-5 on penalties ») : le tour d'apres la saison ESPN
        slug = str((ev.get("season") or {}).get("slug") or "").replace("-", " ")
        r2 = phase_txt(slug, lg_) if slug and slug not in ("regular season",) else None
        if r2 and (r is None or r2[0] != "ko"): r = r2
    if r is None and lg_: r = phase_txt("", lg_)
    return r

def _event(ev):
    """Un match du tableau des scores ESPN -> (match, equipe_dom, equipe_ext) ou None."""
    if not isinstance(ev, dict): return None
    comp = (ev.get("competitions") or [{}])[0] or {}
    stt = comp.get("status") or ev.get("status") or {}
    typ = stt.get("type") or {}
    state = str(typ.get("state") or ""); nm = str(typ.get("name") or "").upper()
    dt = iso_utc(ev.get("date") or comp.get("date"))
    H = A = None; hs = as_ = None; so = {}; adv = {}
    for c in comp.get("competitors") or []:
        t = _equipe((c or {}).get("team") or {})
        if not t: continue
        sc = c.get("score")
        if isinstance(sc, dict): sc = sc.get("value", sc.get("displayValue"))
        v = _int(sc, None) if sc not in (None, "") else None
        cote = "h" if c.get("homeAway") == "home" else "a"
        if cote == "h": H, hs = t, v
        else: A, as_ = t, v
        if c.get("shootoutScore") not in (None, ""): so[cote] = _int(c.get("shootoutScore"), None)      # tirs au but
        if c.get("advance") is True: adv[cote] = t["id"]                                               # qualifie pour le tour suivant
    if not H or not A or not dt: return None
    if any(x in nm for x in ("POSTPON", "CANCEL", "SUSPEND", "ABANDON", "FORFEIT")): st = "rep"
    elif state == "post" or typ.get("completed"): st = "post"
    elif state == "in": st = "in"
    else: st = "pre"
    evl = []
    for d in comp.get("details") or []:
        if not isinstance(d, dict): continue
        tx = str((d.get("type") or {}).get("text") or "").lower()
        if d.get("shootout"): continue
        if d.get("scoringPlay") or ("goal" in tx and "miss" not in tx and "saved" not in tx):
            k = "csc" if (d.get("ownGoal") or "own goal" in tx) else ("pen" if (d.get("penaltyKick") or "penalty" in tx) else "but")
        elif d.get("redCard") or "red card" in tx: k = "rouge"
        elif d.get("yellowCard") or "yellow card" in tx: k = "jaune"
        else: continue
        ath = d.get("athletesInvolved") or []
        a0 = ath[0] if ath and isinstance(ath[0], dict) else {}
        evl.append({"k": k, "m": str((d.get("clock") or {}).get("displayValue") or "")[:8], "t": str((d.get("team") or {}).get("id") or ""),
                    "p": str(a0.get("id") or ""), "n": str(a0.get("displayName") or a0.get("shortName") or "")[:40]})
    ven = ((comp.get("venue") or {}).get("fullName") or "")[:50]
    m = {"eid": str(ev.get("id") or comp.get("id") or ""), "date": jour_paris(dt), "utc": dt.strftime("%Y-%m-%dT%H:%MZ"),
         "h": H["id"], "a": A["id"], "bh": hs if st in ("in", "post") else None, "ba": as_ if st in ("in", "post") else None,
         "st": st, "clk": "Mi-temps" if st == "in" and nm == "STATUS_HALFTIME" else str(stt.get("displayClock") or "")[:10], "per": _int(stt.get("period"), 0), "ev": evl, "ven": ven}
    ph = _phase_ev(ev, comp)
    if ph: m["ph"], m["phl"], m["md"], m["leg"] = ph
    if st in ("in", "post"):
        if any(x in nm for x in ("AET", "EXTRA")): m["ap"] = 1      # prolongation (coupes)
        elif any(x in nm for x in ("PEN", "SHOOTOUT")):
            mc = re.match(r"\s*(\d+)", str(stt.get("displayClock") or ""))
            if not (mc and 0 < int(mc.group(1)) <= 105): m["ap"] = 1      # tirs au but apres prolongation ; sinon directement apres 90 min (Coupe de France)
        if so.get("h") is not None and so.get("a") is not None and (so["h"] or so["a"]): m["tab"] = [so["h"], so["a"]]
        if st == "post" and len(adv) == 1: m["qw"] = list(adv.values())[0]
    if not m["eid"].isdigit(): return None
    if st == "pre" and FC is not None:
        oc = safe(FC.cotes, comp.get("odds"))
        if oc: m["oc"] = oc
    return m, H, A

SORTIS = {}                                             # match en cours -> {joueur : la minute ou il est sorti (remplace ou exclu)}, pour les tickets en direct (arret.py)
def _summary(js):
    """Feuille de match ESPN -> joueurs (minutes, buts, passes, tirs, cartons), stats d'equipe, compos, faits du match."""
    out = {"j": [], "stats": {}, "form": {}, "xi": {}, "evd": [], "so": {}, "ok": False}
    hdr = ((js.get("header") or {}).get("competitions") or [{}])[0] or {}
    for t in ((js.get("boxscore") or {}).get("teams") or []):
        tid = str(((t or {}).get("team") or {}).get("id") or "")
        m = {}
        for s in (t or {}).get("statistics") or []:
            v = s.get("displayValue") if s.get("displayValue") not in (None, "") else s.get("value")
            for k in (s.get("name"), s.get("label"), s.get("abbreviation")):
                if k: m[str(k).lower().replace(" ", "")] = v
        def pk(*ks):
            for k in ks:
                if m.get(k) not in (None, ""): return m.get(k)
            return None
        if tid:
            out["stats"][tid] = {"sot": _int(pk("shotsontarget", "shotsongoal", "ontarget"), None), "tirs": _int(pk("totalshots", "shots"), None),
                                 "poss": _num(str(pk("possessionpct", "possession") or "").replace("%", ""), None), "cor": _int(pk("woncorners", "corners", "cornerkicks"), None)}
    # remplacements (minute d'entree / de sortie) d'apres les faits du match
    noms = {}
    for r in js.get("rosters") or []:
        for p in (r or {}).get("roster") or []:
            a = (p or {}).get("athlete") or {}
            if a.get("id"): noms[str(a.get("displayName") or "").lower()] = str(a["id"])
    entre = {}; sort_ = {}; buts = {}; passes = {}; evd = []
    for e in js.get("keyEvents") or []:
        if not isinstance(e, dict): continue
        tx = str((e.get("type") or {}).get("text") or ""); tl = tx.lower()
        mn = _minute((e.get("clock") or {}).get("displayValue")); txt = str(e.get("text") or "")
        parts = [((p or {}).get("athlete") or {}) for p in e.get("participants") or []]
        tid = str((e.get("team") or {}).get("id") or "")
        if "substitution" in tl:
            mm = re.search(r"([^.,]+?)\s+replaces\s+([^.]+)", txt)
            pin = pout = None
            if mm:
                pin = noms.get(mm.group(1).strip().lower()); pout = noms.get(mm.group(2).strip().lower())
            if (not pin or not pout) and len(parts) >= 2:
                pin = pin or str(parts[0].get("id") or ""); pout = pout or str(parts[1].get("id") or "")
            if pin and mn is not None: entre[pin] = mn
            if pout and mn is not None: sort_[pout] = mn
            continue
        if e.get("scoringPlay") or ("goal" in tl and "miss" not in tl and "saved" not in tl and "disallowed" not in tl):
            og = "own goal" in tl or "own goal" in txt.lower()
            sc = str(parts[0].get("id") or "") if parts else ""
            asl = str(parts[1].get("id") or "") if len(parts) > 1 else ""
            if not asl:
                ma = re.search(r"[Aa]ssisted by ([^.]+)", txt)
                if ma: asl = noms.get(ma.group(1).strip().lower(), "")
            if sc and not og: buts[sc] = buts.get(sc, 0) + 1
            if asl and not og: passes[asl] = passes.get(asl, 0) + 1
            evd.append({"k": "csc" if og else ("pen" if "penalty" in tl else "but"), "m": str((e.get("clock") or {}).get("displayValue") or "")[:8], "t": tid,
                        "p": sc, "n": str(parts[0].get("displayName") or "")[:40] if parts else "", "ap": asl if not og else "",
                        "an": (str(parts[1].get("displayName") or "")[:40] if len(parts) > 1 else "") if not og else ""})
        elif "red card" in tl or "yellow card" in tl:
            evd.append({"k": "rouge" if "red" in tl else "jaune", "m": str((e.get("clock") or {}).get("displayValue") or "")[:8], "t": tid,
                        "p": str(parts[0].get("id") or "") if parts else "", "n": str(parts[0].get("displayName") or "")[:40] if parts else ""})
            if "red" in tl and parts and mn is not None: out["so"][str(parts[0].get("id") or "")] = mn
    for e in evd:
        if e.get("ap") and not e.get("an"):
            e["an"] = next((n for n, i in noms.items() if i == e["ap"]), "").title()
    out["evd"] = evd
    a_stats = False
    for r in js.get("rosters") or []:
        if not isinstance(r, dict): continue
        tid = str((r.get("team") or {}).get("id") or "")
        if not tid: continue
        if r.get("formation"): out["form"][tid] = str(r.get("formation"))[:12]
        xi = []; banc = []
        for p in r.get("roster") or []:
            if not isinstance(p, dict): continue
            a = p.get("athlete") or {}; pid = str(a.get("id") or "")
            if not pid.isdigit(): continue
            nom = str(a.get("displayName") or a.get("fullName") or "")[:40]
            pos = _poste(p.get("position")); starter = bool(p.get("starter"))
            si = p.get("subbedIn"); so = p.get("subbedOut")
            si = bool(si.get("didSub")) if isinstance(si, dict) else bool(si)
            so = bool(so.get("didSub")) if isinstance(so, dict) else bool(so)
            S = {}
            for s in p.get("stats") or []:
                if isinstance(s, dict) and s.get("name"): S[str(s["name"]).lower()] = _num(s.get("value"), 0.0)
            if S: a_stats = True
            mi = mo = None
            for pl in p.get("plays") or []:
                if isinstance(pl, dict) and pl.get("substitution"):
                    x = _minute((pl.get("clock") or {}).get("displayValue"))
                    if x is not None:
                        if starter: mo = x
                        else: mi = x
            if mi is None: mi = entre.get(pid)
            if mo is None: mo = sort_.get(pid)
            if mo is not None: out["so"].setdefault(pid, mo)
            if pid in entre and not starter: si = True
            if pid in sort_ and starter: so = True
            if starter: mins = (mo if (so and mo is not None) else (65 if so else 90))
            elif si: mins = max(1, 90 - (mi if mi is not None else 70))
            else: mins = 0
            if S.get("appearances", 0) > 0 and mins == 0: mins = 15
            g = int(S.get("totalgoals", buts.get(pid, 0)) or 0); ast = int(S.get("goalassists", passes.get(pid, 0)) or 0)
            if not S: g, ast = buts.get(pid, 0), passes.get(pid, 0)
            out["j"].append((pid, tid, 1 if starter else 0, int(mins), g, ast, int(S.get("totalshots", 0) or 0), int(S.get("shotsontarget", 0) or 0),
                             int(S.get("yellowcards", 0) or 0), int(S.get("redcards", 0) or 0), pos, nom))
            (xi if starter else banc).append([pid, nom, pos, str(p.get("jersey") or "")[:3]])
        if xi: out["xi"][tid] = {"f": out["form"].get(tid, ""), "xi": xi, "banc": banc}
    # si les stats joueurs manquent mais que les buts sont dans les faits du match : on garde ceux-la
    if not a_stats and (buts or passes):
        out["j"] = [(r[0], r[1], r[2], r[3], buts.get(r[0], 0), passes.get(r[0], 0)) + r[6:] for r in out["j"]]
    out["ok"] = bool(out["j"])
    return out

# ---------------- memoire <-> base ----------------
def _js_match(m):
    return _jz({k: m.get(k) for k in ("clk", "per", "ev", "evd", "ven", "stats", "form", "xi", "xit", "ph", "phl", "md", "leg", "ap", "tab", "qw", "oc") if m.get(k) not in (None, "", [], {})})
def charger():
    """Au demarrage : tout ce qui est deja en base revient en memoire (aucun appel a ESPN)."""
    t0 = time.time(); deb = saison_bornes()[0]; SAISON["deb"] = deb
    for lg in LG_IDS:
        L = E[lg]
        eq = kv_get("eq:" + lg) or {}
        if isinstance(eq, dict): L.eq = {k: v for k, v in eq.items() if isinstance(v, dict)}
        cl = kv_get("cl:" + lg)
        if isinstance(cl, dict) and cl: L.cl = cl
        M = {}
        for eid, d, utc, h, a, bh, ba, st, det, js in DB.q("SELECT eid,date,utc,h,a,bh,ba,st,det,js FROM ft_match WHERE lg=? AND date>=?", (lg, deb), "all") or []:
            m = {"eid": str(eid), "date": d, "utc": utc, "h": h, "a": a, "bh": bh, "ba": ba, "st": st, "det": int(det or 0)}
            m.update(_jl(js, {}) or {})
            M[str(eid)] = m
        P = {}; PL = {}
        for r in DB.q("SELECT eid,pid,tid,date,st,mins,g,a,sh,sot,yc,rc,pos,nom FROM ft_pm WHERE lg=? AND date>=? ORDER BY date", (lg, deb), "all") or []:
            t = (str(r[0]), str(r[1]), str(r[2]), r[3], int(r[4] or 0), int(r[5] or 0), int(r[6] or 0), int(r[7] or 0), int(r[8] or 0), int(r[9] or 0), int(r[10] or 0), int(r[11] or 0), r[12] or "")
            P.setdefault(t[0], []).append(t)
            o = PL.get(t[1])
            if o is None or (r[3] or "") >= o["d"]:
                PL[t[1]] = {"nom": r[13] or (o or {}).get("nom", ""), "pos": t[J_POS] or (o or {}).get("pos", ""), "tid": t[J_TID], "d": r[3] or ""}
            elif not o["pos"] and t[J_POS]: o["pos"] = t[J_POS]
        with _LK:
            L.m = M; L.pm = P; L.pl = PL; L.ver += 1
    if nc_ok():
        nc_regle()
        try:
            tous = {e for lg in LG_IDS for e in E[lg].m}; PXM.clear()
            PXM.update({str(e): j for e, j in DB.q("SELECT eid,js FROM ft_px", (), "all") or [] if str(e) in tous and j})
            if FC.S.deb < deb:                    # nouvelle saison : on repart de la memoire de fin de saison
                o = kv_get("fc:base")
                if isinstance(o, dict) and o.get("deb") == deb: FC.S.base_de(o["M"], deb)
        except Exception as e: print("memoire du calcul foot KO", type(e).__name__, e)
    par = {}; n = 0
    for eid, comp, d, utc, h, a, st in DB.q("SELECT eid,comp,date,utc,h,a,st FROM ft_cup WHERE date>=?", (deb,), "all") or []:
        if st == "rep" or not utc or comp not in COUPES: continue      # (les coupes d'Europe sont maintenant des competitions a part)
        for t in (h, a):
            par.setdefault(str(t), []).append((utc, comp))
        n += 1
    for t in par: par[t].sort()
    CUP["par"] = par; CUP["n"] = n
    try: charger_fond(deb)
    except Exception as e: print("championnats etrangers (base) KO", e)
    print("Base chargee en %.1f s : %s" % (time.time() - t0, ", ".join("%s %d matchs" % (lg, len(E[lg].m)) for lg in LG_IDS)))
SAISON = {"deb": None}

def _enreg_matchs(lg, liste):
    """Ajoute / met a jour des matchs (memoire + base). Renvoie le nombre de matchs qui ont change."""
    L = E[lg]; neuf = []
    uniq = OrderedDict()
    for m in liste: uniq[m["eid"]] = m            # un meme match peut revenir 2 fois (jours voisins)
    liste = list(uniq.values())
    with _LK:
        M = dict(L.m); ch = 0
        for m in liste:
            old = M.get(m["eid"])
            nm = dict(old) if old else {"det": 0}
            for k in ("date", "utc", "h", "a", "bh", "ba", "st", "clk", "per", "ev", "ven", "ph", "phl", "md", "leg", "ap", "tab", "qw"):
                if k in m: nm[k] = m[k]
            if m.get("oc"):          # cotes d'avant-match : gardees si elles ont vraiment bouge (sinon, pas d'ecriture pour rien)
                o0 = nm.get("oc")
                if not o0 or any(abs(x_ / y_ - 1) > 0.04 for x_, y_ in zip(m["oc"][:3], o0[:3])): nm["oc"] = m["oc"]
            nm["eid"] = m["eid"]
            if old and old.get("st") == "post" and nm.get("st") != "post" and nm.get("st") != "rep":
                nm["st"] = "post"      # un match fini ne redevient pas "en cours" (donnees en retard)
                for k in ("bh", "ba"): nm[k] = old.get(k)
            if old and old.get("det") == 1 and (old.get("bh"), old.get("ba")) != (nm.get("bh"), nm.get("ba")):
                nm["det"] = 0          # score corrige apres coup : on relira la feuille de match
            if old is None or any(old.get(k) != nm.get(k) for k in ("date", "utc", "h", "a", "bh", "ba", "st", "clk", "ev", "det", "phl", "oc")):
                M[m["eid"]] = nm; neuf.append(nm); ch += 1
                if (old or {}).get("st") != nm.get("st") or (old or {}).get("bh") != nm.get("bh") or (old or {}).get("ba") != nm.get("ba"): L.ver += 1
        if ch: L.m = M
    if neuf:
        rows = [(lg, m["eid"], m["date"], m["utc"], m["h"], m["a"], m.get("bh"), m.get("ba"), m["st"], int(m.get("det") or 0), _js_match(m)) for m in neuf]
        try:
            DB.many("INSERT INTO ft_match(lg,eid,date,utc,h,a,bh,ba,st,det,js) VALUES", rows,
                    "ON CONFLICT(lg,eid) DO UPDATE SET date=excluded.date,utc=excluded.utc,h=excluded.h,a=excluded.a,bh=excluded.bh,ba=excluded.ba,st=excluded.st,det=excluded.det,js=excluded.js")
        except Exception as e:
            print("enregistrement matchs KO", lg, e)
    return len(neuf)

def _enreg_equipes(lg, eqs):
    L = E[lg]; ch = False
    with _LK:
        EQ = dict(L.eq)
        for t in eqs:
            if t and EQ.get(t["id"]) != t:
                old = EQ.get(t["id"]) or {}
                nt = dict(old); nt.update({k: v for k, v in t.items() if v})
                if nt != old: EQ[t["id"]] = nt; ch = True
        if ch: L.eq = EQ
    if ch: kv_set("eq:" + lg, L.eq)

def _maj_match(lg, eid, **kw):
    L = E[lg]
    with _LK:
        old = L.m.get(eid)
        if not old: return None
        nm = dict(old); nm.update(kw)
        M = dict(L.m); M[eid] = nm; L.m = M
    try: DB.q("UPDATE ft_match SET det=?,js=? WHERE lg=? AND eid=?", (int(nm.get("det") or 0), _js_match(nm), lg, eid))
    except Exception as e: print("maj match KO", lg, eid, e)
    return nm

# ---------------- recuperer le calendrier ----------------
# Plusieurs formes de demande : si ESPN en refuse une (HTTP 400...), on essaie la suivante
# et on garde celle qui marche. Tout est visible dans /foot/diag.
SBV = {"i": None, "ok_t": 0.0, "ko": {}, "essais": {}}
REFUS = (400, 401, 403, 405, 406, 422)
SORTES = {"plage": "plusieurs jours", "jour": "un jour", "simple": "sans date"}
def _sb_variantes():
    V = [(ESPN_SITE, "500", "adresse 1, limit=500"), (ESPN_SITE, "", "adresse 1, sans limit"), (ESPN_SITE, "100", "adresse 1, limit=100")]
    if ESPN_ALT: V += [(ESPN_ALT, "500", "adresse 2, limit=500"), (ESPN_ALT, "", "adresse 2, sans limit")]
    return V
def _sb(code, dates=None):
    V = _sb_variantes()
    sorte = "plage" if dates and "-" in dates else ("jour" if dates else "simple")
    ordre = list(range(len(V)))
    if SBV["i"] is not None and SBV["i"] < len(V): ordre.remove(SBV["i"]); ordre.insert(0, SBV["i"])
    if time.time() - SBV["ko"].get(sorte, 0) < 300: ordre = ordre[:1]      # tout a ete refuse il y a peu : un seul essai
    prem = None; n = 0
    for k, i in enumerate(ordre):
        base, lim, nom = V[i]; p = {}; n += 1
        if lim: p["limit"] = lim
        if dates: p["dates"] = dates
        try:
            js = getj(base + code + "/scoreboard", p, tries=2 if k == 0 else 1, timeout=20, quiet=True)
        except HttpErr as e:
            SBV["essais"][nom + " · " + SORTES[sorte]] = "HTTP %d" % e.code
            prem = prem or e
            if e.code in REFUS: continue
            break                                    # 404, 500... : changer de forme n'y fera rien
        except Exception as e:
            prem = prem or e
            break                                    # reseau : on reessaiera au prochain tour
        SBV["essais"][nom + " · " + SORTES[sorte]] = "OK"
        if SBV["i"] != i:
            print("ESPN : forme de demande retenue ->", nom); SBV["i"] = i
        SBV["ok_t"] = time.time(); SBV["ko"].pop(sorte, None)
        return js
    if isinstance(prem, HttpErr) and prem.code in REFUS: SBV["ko"][sorte] = time.time()
    net_err(type(prem).__name__ + " " + str(prem) + (" (%d formes essayées)" % n if n > 1 else ""))
    raise prem
def _refus(e):
    return isinstance(e, HttpErr) and e.code in REFUS
def getj_espn(chemin, params=None, v2=False, tries=2, timeout=20):
    """Feuille de match, classement... : adresse 1, puis adresse 2 si la 1re refuse la demande."""
    b1 = ESPN_V2 if v2 else ESPN_SITE
    b2 = (ESPN_ALT.replace("/apis/site/v2/", "/apis/v2/") if v2 else ESPN_ALT) if ESPN_ALT else ""
    if SBV.get("b2") and b2: b1, b2 = b2, b1
    try:
        return getj(b1 + chemin, params, tries=tries, timeout=timeout, quiet=bool(b2))
    except Exception as e:
        if not (b2 and _refus(e)):
            if b2: net_err(type(e).__name__ + " " + str(e))
            raise
    js = getj(b2 + chemin, params, tries=tries, timeout=timeout)
    SBV["b2"] = not SBV.get("b2")
    return js
def calendrier(lg, force=False):
    """Les jours de match de la saison (liste de dates), d'apres ESPN. Garde 6 h."""
    L = E[lg]
    if L.cal is not None and not force and time.time() - L.cal_t < 6 * 3600: return L.cal
    js = _sb(L.code)
    jours = set(); exacts = set()
    def lire(c, prof=0):
        if prof > 4: return
        if isinstance(c, str):
            if re.match(r"^\d{4}-\d{2}-\d{2}", c): jours.add(c[:10]); exacts.add(c[:10])
            return
        if not isinstance(c, dict): return
        for x in c.get("entries") or []: lire(x, prof + 1)
        a = str(c.get("startDate") or c.get("value") or ""); b = str(c.get("endDate") or "")
        if not re.match(r"^\d{4}-\d{2}-\d{2}", a): return
        if re.match(r"^\d{4}-\d{2}-\d{2}", b) and b[:10] > a[:10]:
            if c.get("entries"): return                           # une phase entiere : ses journees suffisent
            d0 = datetime.strptime(a[:10], "%Y-%m-%d")
            for i in range(min(10, (datetime.strptime(b[:10], "%Y-%m-%d") - d0).days + 1)): jours.add((d0 + timedelta(days=i)).strftime("%Y-%m-%d"))
        else:
            jours.add(a[:10]); exacts.add(a[:10])
    for lgj in js.get("leagues") or []:
        for c in lgj.get("calendar") or []: lire(c)
    evs = [x for x in (_event(e) for e in js.get("events") or []) if x]
    if evs:
        _enreg_equipes(lg, [x[1] for x in evs] + [x[2] for x in evs]); _enreg_matchs(lg, [x[0] for x in evs])
    L.cal = sorted(jours); L.cal_x = sorted(exacts); L.cal_t = time.time()
    return L.cal
def recup_periode(lg, debut, fin, code=None, jours_max=None):
    """Tous les matchs entre debut et fin (AAAA-MM-JJ). Essaie d'abord par tranches de 14 jours,
    sinon jour par jour (d'apres le calendrier de la saison). jours_max : en jour par jour,
    on ne remonte pas plus loin que ce nombre de jours (championnats etrangers)."""
    L = E[lg] if lg in E else None
    code = code or L.code
    out = []
    cal = None
    if L is not None:
        try: cal = calendrier(lg)
        except Exception as e: print("calendrier KO", lg, e); cal = None
    mode = L.mode if L is not None else None
    d = datetime.strptime(debut, "%Y-%m-%d"); f = datetime.strptime(fin, "%Y-%m-%d")
    if mode != "jour":
        while d <= f:
            d2 = min(f, d + timedelta(days=13)); a_, b_ = d.strftime("%Y-%m-%d"), d2.strftime("%Y-%m-%d")
            try:
                js = _sb(code, d.strftime("%Y%m%d") + "-" + d2.strftime("%Y%m%d"))
            except Exception as e:
                if not _refus(e): raise
                if L is not None: L.mode = "jour"     # ESPN refuse les plages de dates : jour par jour
                mode = "jour"; break
            evs = [x for x in (_event(e) for e in js.get("events") or []) if x]
            vus = {x[0]["date"] for x in evs}
            attendus = {c for c in ((L.cal_x if L is not None else None) or []) if a_ <= c <= b_}
            if len(attendus) >= 3 and len(vus) <= 1:
                if L is not None: L.mode = "jour"
                mode = "jour"; break           # les tranches ne marchent pas : on passe au jour par jour
            if L is not None and len(vus) >= 2: L.mode = "tranche"
            out.extend(evs); d = d2 + timedelta(days=1)
    if mode == "jour":
        if jours_max:
            d = max(d, f - timedelta(days=jours_max))
        # tous les jours de la periode : le calendrier d'ESPN peut oublier des journees (coupes d'Europe)
        jours = [(d + timedelta(days=i)).strftime("%Y-%m-%d") for i in range((f - d).days + 1)]
        for j in jours:
            js = _sb(code, j.replace("-", ""))
            out.extend(x for x in (_event(e) for e in js.get("events") or []) if x)
    return out

def sync_ligue(lg, debut, fin):
    evs = recup_periode(lg, debut, fin)
    _enreg_equipes(lg, [x[1] for x in evs] + [x[2] for x in evs])
    return _enreg_matchs(lg, [x[0] for x in evs])

def sync_coupes(debut, fin):
    rows = []; n = 0
    for code, nom in COUPES.items():
        try:
            evs = recup_periode(None, debut, fin, code=code)
        except Exception as e:
            print("coupe KO", code, e); continue
        for m, H, A in evs:
            rows.append((m["eid"], code, m["date"], m["utc"], m["h"], m["a"], m["st"]))
    if rows:
        vu = {}
        for r in rows: vu[r[0]] = r
        rows = list(vu.values())
        try:
            DB.many("INSERT INTO ft_cup(eid,comp,date,utc,h,a,st) VALUES", rows, "ON CONFLICT(eid) DO UPDATE SET comp=excluded.comp,date=excluded.date,utc=excluded.utc,h=excluded.h,a=excluded.a,st=excluded.st")
        except Exception as e:
            print("coupes enregistrement KO", e)
        par = {}
        for eid, comp, d, utc, h, a, st in DB.q("SELECT eid,comp,date,utc,h,a,st FROM ft_cup", (), "all") or []:
            if st == "rep" or not utc or comp not in COUPES: continue
            for t in (h, a): par.setdefault(str(t), []).append((utc, comp))
            n += 1
        for t in par: par[t].sort()
        CUP["par"] = par; CUP["n"] = n
        for lg in LG_IDS: E[lg].ver += 1
    CUP["t"] = time.time()
    return len(rows)

# ---------------- championnats des clubs etrangers (resultats seulement) ----------------
FONDM = {"m": {}, "eq": {}, "v": 0, "t": 0.0, "etat": {}, "idx": None}
def charger_fond(deb):
    M = {}
    for eid, comp, d, utc, h, a, bh, ba, st in DB.q("SELECT eid,comp,date,utc,h,a,bh,ba,st FROM ft_fond WHERE date>=?", (deb,), "all") or []:
        if comp in FOND: M.setdefault(comp, {})[str(eid)] = {"eid": str(eid), "date": d, "utc": utc, "h": str(h), "a": str(a), "bh": bh, "ba": ba, "st": st}
    eq = kv_get("eq:fond"); et = kv_get("fond:etat")
    with _LK:
        FONDM["m"] = M; FONDM["eq"] = eq if isinstance(eq, dict) else {}; FONDM["etat"] = et if isinstance(et, dict) else {}
        FONDM["idx"] = None; FONDM["v"] += 1
def _eu_teams():
    s = set()
    for c in LG_EU: s |= set(index(c)["teams"])
    return s
def sync_fond(debut, fin):
    """Resultats des championnats etrangers. Un championnat qui n'a aucun club en Coupe d'Europe n'est relu qu'une fois par jour ;
    un championnat qu'ESPN ne donne pas est reessaye le lendemain."""
    now = time.time(); eu = _eu_teams(); ch = 0; eq_ch = False
    for code, (nom, _ab, _q) in FOND.items():
        et = FONDM["etat"].get(code) or {}
        M0 = FONDM["m"].get(code) or {}
        teams = {m["h"] for m in M0.values()} | {m["a"] for m in M0.values()}
        utile = bool(teams & eu) if eu else True
        if et and now - et.get("t", 0) < 86400 and (et.get("ko") or not et.get("n") or not utile): continue
        d0 = max(debut, jour_plus(et["prog"], -5)) if et.get("prog") and M0 else debut
        try:
            evs = recup_periode(None, d0, fin, code=code, jours_max=45)
        except Exception as e:
            FONDM["etat"][code] = {"ko": 1, "t": now, "err": (type(e).__name__ + " " + str(e))[:120], "n": len(M0), "prog": et.get("prog")}
            continue
        M = dict(M0); rows = []
        for m, H, A in evs:
            if m.get("st") == "rep": continue
            nm = {"eid": m["eid"], "date": m["date"], "utc": m.get("utc"), "h": str(m["h"]), "a": str(m["a"]), "bh": m.get("bh"), "ba": m.get("ba"), "st": m.get("st")}
            if M.get(m["eid"]) != nm:
                M[m["eid"]] = nm; rows.append((nm["eid"], code, nm["date"], nm["utc"], nm["h"], nm["a"], nm["bh"], nm["ba"], nm["st"]))
            for t in (H, A):
                if t and t.get("id") and str(t["id"]) not in FONDM["eq"]:
                    FONDM["eq"][str(t["id"])] = {k: t.get(k) for k in ("ab", "nom", "court", "logo", "coul") if t.get(k)}; eq_ch = True
        if rows:
            try:
                DB.many("INSERT INTO ft_fond(eid,comp,date,utc,h,a,bh,ba,st) VALUES", rows,
                        "ON CONFLICT(eid) DO UPDATE SET comp=excluded.comp,date=excluded.date,utc=excluded.utc,h=excluded.h,a=excluded.a,bh=excluded.bh,ba=excluded.ba,st=excluded.st")
            except Exception as e:
                print("championnat etranger (enregistrement) KO", code, e)
            with _LK:
                MM = dict(FONDM["m"]); MM[code] = M; FONDM["m"] = MM
            ch += len(rows)
        FONDM["etat"][code] = {"ok": 1, "t": now, "n": len(M), "prog": aujourdhui(), "nom": nom}
    if eq_ch: kv_set("eq:fond", FONDM["eq"])
    kv_set("fond:etat", FONDM["etat"])
    if ch:
        with _LK: FONDM["idx"] = None; FONDM["v"] += 1
    return ch

# ---------------- classement officiel ESPN ----------------
NOTE_FR = (("champions", "ldc", "Ligue des champions"), ("europa", "lde", "Ligue Europa"), ("conference", "conf", "Ligue Conférence"),
           ("relegation play", "bar", "Barrage"), ("playoff", "bar", "Barrage"), ("relegat", "rel", "Relégation"))
def zone_de(lg, rk, note=""):
    n = str(note or "").lower()
    if est_eu(lg):
        if n:
            if "round of 16" in n or "1/8" in n: return "q8", "Qualifié pour les 8es"
            if "playoff" in n or "play-off" in n or "knockout" in n: return "kob", "Barrages (16es)"
            if "elimin" in n: return "elim", "Éliminé"
        if rk:
            for a, b, code, lab in LIGUES[lg]["zones"]:
                if a <= rk <= b: return code, lab
        return "", ""
    if n:
        for k, code, lab in NOTE_FR:
            if k in n:
                if code == "ldc" and ("qualif" in n or "play" in n): return "ldcq", "Ligue des champions (qualif.)"
                return code, lab
    for a, b, code, lab in LIGUES[lg]["zones"]:
        if a <= (rk or 99) <= b: return code, lab
    return "", ""
def sync_classement(lg):
    L = E[lg]
    js = getj_espn(L.code + "/standings", v2=True, tries=2, timeout=20)
    entries = []
    def walk(o, prof=0):
        if prof > 6: return
        if isinstance(o, dict):
            st = o.get("standings")
            if isinstance(st, dict) and isinstance(st.get("entries"), list): entries.extend(st["entries"])
            for c in o.get("children") or []: walk(c, prof + 1)
    walk(js)
    out = {}; eqs = []
    for e in entries:
        t = _equipe((e or {}).get("team") or {})
        if not t: continue
        eqs.append(t); S = {}
        for s in e.get("stats") or []:
            k = str(s.get("name") or s.get("type") or "").lower()
            if k: S[k] = s.get("value") if s.get("value") is not None else s.get("displayValue")
        note = (e.get("note") or {}).get("description") or ""
        out[t["id"]] = {"rk": _int(S.get("rank"), 0), "pts": _int(S.get("points")), "mj": _int(S.get("gamesplayed")), "v": _int(S.get("wins")),
                        "n": _int(S.get("ties")), "d": _int(S.get("losses")), "bp": _int(S.get("pointsfor")), "bc": _int(S.get("pointsagainst")), "note": str(note)[:60]}
    if len(out) >= 10:
        _enreg_equipes(lg, eqs)
        L.cl = out; kv_set("cl:" + lg, out)
    L.t_cl = time.time()
    return len(out)

# ---------------- feuilles de match (joueurs) ----------------
def _summ(lg, eid):
    return getj_espn(E[lg].code + "/summary", {"event": eid}, tries=2, timeout=25)
def detail_match(lg, eid):
    """Lit la feuille d'un match TERMINE et garde chaque joueur (minutes, buts, passes, tirs, cartons)."""
    L = E[lg]; m = L.m.get(eid)
    if not m: return False
    js_ = _summ(lg, eid); S = _summary(js_)
    x_ = safe(FC.lire, js_, S["j"], m["h"], m["a"]) if (S["ok"] and nc_ok()) else None
    del js_
    if not S["ok"]:
        _maj_match(lg, eid, det=-1 if int(m.get("det") or 0) >= 0 else int(m.get("det") or 0) - 1)
        return False
    rows = [(eid, r[0], r[1], m["date"], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10]) for r in S["j"]]
    noms = {r[0]: r[11] for r in S["j"]}
    try:
        DB.q("DELETE FROM ft_pm WHERE lg=? AND eid=?", (lg, eid))
        DB.many("INSERT INTO ft_pm(lg,eid,pid,tid,date,st,mins,g,a,sh,sot,yc,rc,pos,nom) VALUES", [(lg,) + r + (noms.get(r[1], ""),) for r in rows])
    except Exception as e:
        print("joueurs enregistrement KO", lg, eid, e); return False
    if x_:
        t_ = _jz(x_)
        try: DB.q("INSERT INTO ft_px(eid,js) VALUES(?,?) ON CONFLICT(eid) DO UPDATE SET js=excluded.js", (eid, t_)); PXM[eid] = t_
        except Exception as e: print("resume des tirs KO", lg, eid, e)
    with _LK:
        P = dict(L.pm); P[eid] = rows; L.pm = P
        PL = dict(L.pl)
        for r in rows:
            o = PL.get(r[1])
            if o is None or m["date"] >= (o.get("d") or ""):
                PL[r[1]] = {"nom": noms.get(r[1]) or (o or {}).get("nom", ""), "pos": r[J_POS] or (o or {}).get("pos", ""), "tid": r[J_TID], "d": m["date"]}
            elif not o.get("pos") and r[J_POS]:
                o = dict(o); o["pos"] = r[J_POS]; PL[r[1]] = o
        L.pl = PL; L.ver += 1
    _maj_match(lg, eid, det=1, evd=S["evd"], stats=S["stats"], form=S["form"], xi=S["xi"])
    return True
DETR = {"t": None}                                     # derniere relance des feuilles illisibles (gardee en base : Render redemarre souvent)
def details_manquants(maxi=60):
    """Lit les feuilles de match qui manquent encore (par paquets, 4 a la fois)."""
    todo = []
    for lg in LG_IDS:
        for m in list(E[lg].m.values()):
            d = int(m.get("det") or 0)
            if m.get("st") == "post" and d != 1 and d > -3: todo.append((lg, m["eid"], m["date"]))
    todo.sort(key=lambda x: x[2], reverse=True)
    if DETR["t"] is None:
        try: DETR["t"] = float(kv_get("detr") or 0)
        except Exception: DETR["t"] = 0.0
    if time.time() - DETR["t"] > 3 * 3600:           # toutes les 3 h : nouvel essai des feuilles illisibles
        DETR["t"] = time.time(); safe(kv_set, "detr", str(int(DETR["t"])))
        for lg in LG_IDS:
            for m in list(E[lg].m.values()):
                if m.get("st") == "post" and int(m.get("det") or 0) <= -3: safe(_maj_match, lg, m["eid"], det=-2)
    if not todo: return 0, 0
    fait = 0
    def un(x):
        try: return bool(detail_match(x[0], x[1]))
        except Exception as e:
            m = E[x[0]].m.get(x[1]) or {}; d = int(m.get("det") or 0)
            safe(_maj_match, x[0], x[1], det=-1 if d >= 0 else d - 1)
            print("feuille KO", x[0], x[1], type(e).__name__, str(e)[:120]); return False
    with ThreadPoolExecutor(max_workers=4) as ex:
        for ok in ex.map(un, todo[:maxi]):
            fait += 1 if ok else 0
    return fait, max(0, len(todo) - maxi)
def compos_proches():
    """Compos officielles (publiees ~1 h avant) et faits des matchs en cours."""
    now = maintenant(); n = 0
    for lg in LG_IDS:
        L = E[lg]
        for m in list(L.m.values()):
            if m.get("st") not in ("pre", "in"): continue
            u = iso_utc(m.get("utc"))
            if not u: continue
            dt = (u - now).total_seconds()
            if m["st"] == "pre" and not (-600 < dt < 100 * 60): continue
            if m["st"] == "pre" and m.get("xi") and len(m["xi"]) == 2: continue
            if time.time() - float(m.get("xit") or 0) < (55 if m["st"] == "in" else 600): continue
            try:
                S = _summary(_summ(lg, m["eid"]))
            except Exception as e:
                _maj_match(lg, m["eid"], xit=time.time()); continue
            kw = {"xit": time.time()}
            if S["xi"]: kw["xi"] = S["xi"]
            if S["evd"]: kw["evd"] = S["evd"]
            if S["stats"]: kw["stats"] = S["stats"]
            if len(SORTIS) > 80: SORTIS.clear()
            SORTIS[m["eid"]] = S["so"]
            _maj_match(lg, m["eid"], **kw); n += 1
            if S["xi"]: L.ver += 1
    return n

# ===================== LE MODELE : forces des equipes, 1 N 2, % des joueurs =====================
# Tout est calcule "a la date D" : seulement avec les matchs joues AVANT ce jour-la.
# C'est ce qui permet de verifier honnetement les pronostics sur toute la saison.
from bisect import bisect_left
_CA = OrderedDict(); _CA_lk = threading.Lock()
def _cache(key, fn, maxn=2500):
    with _CA_lk:
        if key in _CA:
            _CA.move_to_end(key); return _CA[key]
    v = fn()
    with _CA_lk:
        _CA[key] = v
        while len(_CA) > maxn: _CA.popitem(last=False)
    return v

_VU = {}
def _cache_v(nom, key, fn):
    """Comme _cache, mais un visiteur recoit tout de suite la version d'avant pendant que la nouvelle se calcule a cote.
    Renvoie (donnees, 1 si c'est la version d'avant)."""
    with _CA_lk: pret = key in _CA
    if not pret and rapide.en_visite():
        a = _VU.get(nom)
        if a and time.time() - a[1] < 7200:
            rapide.a_cote(("foot",) + nom, lambda: _cache_v(nom, key, fn))
            return a[0], 1
    v = _cache(key, fn); _VU[nom] = (v, time.time())
    if len(_VU) > 60: _VU.pop(min(_VU, key=lambda k: _VU[k][1]), None)
    return v, 0
def _marque(v, vx): return dict(v, vieux=1) if vx and isinstance(v, dict) else v
PRETES = {"tout": False}       # serveur qui vient de demarrer : on repasse toutes les 40 s jusqu'a ce que les 9 competitions soient pretes
def pages_pretes_pas(): return 600 if PRETES["tout"] else 40
def pages_pretes():
    """Calcule a l'avance les pages d'accueil des competitions (appele par le robot) : le premier visiteur ne les attend plus."""
    n = 0
    for lg in LG_IDS:
        if E[lg].sync.get("init"): data_ligue(lg); avenir(lg); n += 1; time.sleep(1)
    accueil(); PRETES["tout"] = n == len(LG_IDS)
def logos_utiles():
    """Les clubs des 9 competitions (pour preparer leurs logos legers), ceux des prochains matchs d'abord."""
    a = aujourdhui(); fin = jour_plus(a, 5); P = []; T = []
    for lg in LG_IDS:
        for m in list(E[lg].m.values()): (P if a <= str(m.get("date") or "") <= fin else T).extend((m["h"], m["a"]))
    return [str(t) for t in dict.fromkeys(P + T)][:320]

def index(lg):
    L = E[lg]; I = L.idx
    if I is not None and I["ver"] == L.ver: return I
    with _LK:
        M = L.m; P = L.pm; ver = L.ver
    fin = sorted((m for m in M.values() if m.get("st") == "post" and m.get("bh") is not None and m.get("ba") is not None),
                 key=lambda m: (m["date"], m.get("utc") or ""))
    par_eq = {}
    for m in fin:
        par_eq.setdefault(m["h"], []).append(m); par_eq.setdefault(m["a"], []).append(m)
    par_j = {}
    for m in fin:
        for r in P.get(m["eid"]) or ():
            par_j.setdefault(r[J_PID], []).append(r)
    teams = set()
    for m in M.values(): teams.add(m["h"]); teams.add(m["a"])      # les equipes de CETTE saison
    I = {"ver": ver, "fin": fin, "eq": par_eq, "j": par_j, "dates": [m["date"] for m in fin], "teams": teams}
    L.idx = I
    return I

# ---------------- plusieurs competitions ----------------
# Les numeros d'equipe et de joueur d'ESPN sont les memes partout : un club de L1 qui joue la Ligue des champions
# a le meme numero dans les deux. On peut donc relier ses matchs de championnat et de Coupe d'Europe.
def vk(lg):
    """Version des donnees dont depend une analyse : la competition + les autres (repos, Coupe d'Europe, niveau du club)."""
    if est_eu(lg): return (E[lg].ver,) + tuple(E[x].ver for x in LG_DOM) + (FONDM["v"],)
    return (E[lg].ver,) + tuple(E[x].ver for x in LG_EU)
_DOM = {"k": None, "m": {}, "c": {}}
def _dom_maj():
    k = tuple(E[x].ver for x in LG_IDS)
    if _DOM["k"] != k:
        M = {}; C = {}
        for d in LG_DOM:
            for t in index(d)["teams"]: M[t] = d
        for c in LG_EU:
            for t in index(c)["teams"]: C.setdefault(t, []).append(c)
        _DOM["m"] = M; _DOM["c"] = C; _DOM["k"] = k
    return _DOM
def dom_de(tid):
    """Le championnat d'un club (parmi les 5), ou None (club etranger)."""
    return _dom_maj()["m"].get(str(tid))
def comps_de(tid):
    """Toutes les competitions d'un club cette saison : son championnat puis ses coupes d'Europe."""
    D_ = _dom_maj(); d = D_["m"].get(str(tid))
    return ([d] if d else []) + list(D_["c"].get(str(tid), []))
# ---------------- championnats des clubs etrangers ----------------
def fond_index():
    I = FONDM.get("idx")
    if I is not None and I["v"] == FONDM["v"]: return I
    with _LK: MM = FONDM["m"]; v = FONDM["v"]
    fin = {}; par = {}; cnt = {}
    for code, M in MM.items():
        Lf = sorted((m for m in M.values() if m.get("st") == "post" and m.get("bh") is not None and m.get("ba") is not None), key=lambda m: (m["date"], m.get("utc") or ""))
        fin[code] = {"fin": Lf, "dates": [m["date"] for m in Lf]}
        for m in Lf:
            par.setdefault(m["h"], []).append((m, code)); par.setdefault(m["a"], []).append((m, code))
        for m in M.values():
            for t in (m["h"], m["a"]): cnt[(t, code)] = cnt.get((t, code), 0) + 1
    de = {}
    for (t, code), n in cnt.items():
        if n > de.get(t, ("", 0))[1]: de[t] = (code, n)
    I = {"v": v, "fin": fin, "eq": par, "de": {t: c for t, (c, _n) in de.items()}}
    FONDM["idx"] = I
    return I
def fond_de(tid):
    """Le championnat etranger d'un club (ex. 'por.1' pour Benfica), ou None."""
    return fond_index()["de"].get(str(tid))
def ratings_fond(code, D):
    I = fond_index(); F = I["fin"].get(code)
    if not F: return {"att": {}, "def": {}, "n": 0, "nt": {}}
    return _cache(("ratf", code, D, I["v"]), lambda: _ratings_fond(F["fin"][:bisect_left(F["dates"], D)], D))
def _ratings_fond(G, D):
    n = len(G)
    mu_h = (sum(m["bh"] for m in G) + 1.45 * 20) / (n + 20.0); mu_a = (sum(m["ba"] for m in G) + 1.15 * 20) / (n + 20.0)
    teams = {m["h"] for m in G} | {m["a"] for m in G}
    if not teams: return {"att": {}, "def": {}, "n": 0, "nt": {}}
    dD = datetime.strptime(D, "%Y-%m-%d")
    W = [0.5 ** (max(0, (dD - datetime.strptime(m["date"], "%Y-%m-%d")).days) / 110.0) for m in G]
    att, de = _fit(G, W, [(m["bh"], m["ba"]) for m in G], mu_h, mu_a, teams, K=4.0)
    nt = {}
    for m in G:
        for t in (m["h"], m["a"]): nt[t] = nt.get(t, 0) + 1
    return {"att": att, "def": de, "n": n, "nt": nt}
def table_fond(code, D):
    """Classement d'un championnat etranger a la date D (recalcule a partir des resultats)."""
    I = fond_index(); F = I["fin"].get(code)
    if not F: return {}
    def go():
        T = {}
        for m in F["fin"][:bisect_left(F["dates"], D)]:
            for tid, gf, ga in ((m["h"], m["bh"], m["ba"]), (m["a"], m["ba"], m["bh"])):
                t = T.setdefault(tid, {"mj": 0, "pts": 0, "bp": 0, "bc": 0})
                t["mj"] += 1; t["bp"] += gf; t["bc"] += ga; t["pts"] += 3 if gf > ga else (1 if gf == ga else 0)
        for i, (tid, t) in enumerate(sorted(T.items(), key=lambda kv: (-kv[1]["pts"], -(kv[1]["bp"] - kv[1]["bc"]), -kv[1]["bp"]))): t["rk"] = i + 1
        return T
    return _cache(("tabf", code, D, I["v"]), go)
def phase_de(lg, m):
    """Phase d'un match de Coupe d'Europe : 'l' phase de ligue, 'bar', 'r16', 'qf', 'sf', 'f', 'q' ; '' en championnat."""
    if not est_eu(lg): return ""
    p = m.get("ph")
    if p: return p
    if est_cn(lg): return "ko"
    mo = _int(str(m.get("date") or "")[5:7], 0)
    return "q" if mo in (7, 8) else ("l" if (mo >= 9 or mo == 1) else "ko")
def phase_lab(lg, m):
    if not est_eu(lg): return ""
    if m.get("phl"): return m["phl"]
    return {"q": "Qualifications", "l": "Phase de ligue", "ko": "Phase finale"}.get(phase_de(lg, m), "")

# ---------------- classement a une date ----------------
def _t0(): return {"mj": 0, "v": 0, "n": 0, "d": 0, "bp": 0, "bc": 0, "pts": 0, "res": [], "dmj": 0, "dpts": 0, "dbp": 0, "dbc": 0, "emj": 0, "epts": 0, "ebp": 0, "ebc": 0}
def table_asof(lg, D):
    I = index(lg)
    return _cache(("tab", lg, D, I["ver"]), lambda: _table(lg, I, D))
def _table(lg, I, D):
    T = {tid: _t0() for tid in I["teams"]}
    eu = est_eu(lg)
    for m in I["fin"][:bisect_left(I["dates"], D)]:
        if eu and not est_cn(lg) and phase_de(lg, m) != "l": continue          # Coupe d'Europe : le classement = la phase de ligue
        for tid, gf, ga, dom in ((m["h"], m["bh"], m["ba"], 1), (m["a"], m["ba"], m["bh"], 0)):
            t = T.setdefault(tid, _t0())
            r = "V" if gf > ga else ("N" if gf == ga else "D"); p = 3 if r == "V" else (1 if r == "N" else 0)
            t["mj"] += 1; t["bp"] += gf; t["bc"] += ga; t["pts"] += p; t[{"V": "v", "N": "n", "D": "d"}[r]] += 1; t["res"].append(r)
            s = "d" if dom else "e"
            t[s + "mj"] += 1; t[s + "pts"] += p; t[s + "bp"] += gf; t[s + "bc"] += ga
    eqn = E[lg].eq
    ordre = sorted(T.items(), key=lambda kv: (-kv[1]["pts"], -(kv[1]["bp"] - kv[1]["bc"]), -kv[1]["bp"], (eqn.get(kv[0]) or {}).get("nom", "")))
    for i, (tid, t) in enumerate(ordre): t["rk"] = i + 1
    return T

# ---------------- forces attaque / defense (avec la force des adversaires) ----------------
def _fit(G, W, V, mu_h, mu_a, teams, K, it=5):
    att = {t: 1.0 for t in teams}; de = {t: 1.0 for t in teams}
    for _ in range(it):
        na = dict.fromkeys(teams, 0.0); da = dict.fromkeys(teams, 0.0)
        for m, w, (gh, ga) in zip(G, W, V):
            na[m["h"]] += w * gh; da[m["h"]] += w * mu_h * de[m["a"]]
            na[m["a"]] += w * ga; da[m["a"]] += w * mu_a * de[m["h"]]
        att = {t: (na[t] + K) / (da[t] + K) for t in teams}
        nd = dict.fromkeys(teams, 0.0); dd = dict.fromkeys(teams, 0.0)
        for m, w, (gh, ga) in zip(G, W, V):
            nd[m["h"]] += w * ga; dd[m["h"]] += w * mu_a * att[m["a"]]
            nd[m["a"]] += w * gh; dd[m["a"]] += w * mu_h * att[m["h"]]
        de = {t: (nd[t] + K) / (dd[t] + K) for t in teams}
        ga_ = math.exp(sum(math.log(v) for v in att.values()) / len(att)); gd_ = math.exp(sum(math.log(v) for v in de.values()) / len(de))
        att = {t: v / ga_ for t, v in att.items()}; de = {t: v / gd_ for t, v in de.items()}
    return att, de
def ratings_asof(lg, D):
    I = index(lg)
    if est_eu(lg): return _cache(("rat", lg, D, vk(lg)), lambda: _ratings_eu(lg, I, D))
    if nc_ok(): return _cache(("rat", lg, D, vk(lg), "nc"), lambda: _ratings_nc(lg, I, D))
    return _cache(("rat", lg, D, I["ver"]), lambda: _ratings(lg, I, D))
def _ratings_nc(lg, I, D):
    with FC.S.lk:
        M = fc_mem(D); t0 = FC.jour_n(D); an = FC.saison(D); mh, ma = M.moyennes(lg); F = {t: M.force(t, t0, an) for t in I["teams"]}
    return {"mu_h": mh, "mu_a": ma, "att": {t: f[0] for t, f in F.items()}, "def": {t: f[1] for t, f in F.items()}, "n": bisect_left(I["dates"], D)}
def _ratings(lg, I, D):
    G = I["fin"][:bisect_left(I["dates"], D)]
    n = len(G)
    mu_h = (sum(m["bh"] for m in G) + 1.50 * 20) / (n + 20.0); mu_a = (sum(m["ba"] for m in G) + 1.20 * 20) / (n + 20.0)
    teams = set(I["teams"]) | {m["h"] for m in G} | {m["a"] for m in G}
    if not teams: return {"mu_h": mu_h, "mu_a": mu_a, "att": {}, "def": {}, "n": 0}
    dD = datetime.strptime(D, "%Y-%m-%d")
    W = [0.5 ** (max(0, (dD - datetime.strptime(m["date"], "%Y-%m-%d")).days) / 110.0) for m in G]
    att, de = _fit(G, W, [(m["bh"], m["ba"]) for m in G], mu_h, mu_a, teams, K=4.0)
    # tirs cadres : moins de hasard que les buts -> melange (si ESPN les donne)
    G2 = []; W2 = []; V2 = []
    for m, w in zip(G, W):
        s = m.get("stats") or {}
        x, y = (s.get(m["h"]) or {}).get("sot"), (s.get(m["a"]) or {}).get("sot")
        if x is not None and y is not None and x + y > 0: G2.append(m); W2.append(w); V2.append((x, y))
    if len(G2) >= max(20, 0.6 * n):
        sh = sum(v[0] for v in V2) / len(V2); sa = sum(v[1] for v in V2) / len(V2)
        att2, de2 = _fit(G2, W2, V2, sh, sa, teams, K=10.0)
        att = {t: (att[t] ** 0.6) * (att2.get(t, 1.0) ** 0.4) for t in teams}
        de = {t: (de[t] ** 0.6) * (de2.get(t, 1.0) ** 0.4) for t in teams}
    return {"mu_h": mu_h, "mu_a": mu_a, "att": att, "def": de, "n": n}

# ---------------- forces en Coupe d'Europe ----------------
# Peu de matchs (6 a 8 par club) et des clubs de pays differents : on part du niveau de chaque club
# dans SON championnat (a la meme date), corrige par le niveau du championnat (q), puis les matchs
# de la Coupe d'Europe deja joues corrigent ce point de depart.
def _prior_eu(lg, D, teams):
    inc = LIGUES[lg].get("inc") or (1.0, 1.0); dm = _dom_maj()["m"]; G = {}
    for t in teams:
        d = dm.get(t)
        if d:
            R = ratings_asof(d, D)
            if t in R["att"] and (R["n"] >= 10 or nc_ok()):
                q = LIGUES[d].get("q", 0.9); G[t] = (R["att"][t] * q, R["def"][t] / q); continue
        f = fond_de(t)
        if f:                                              # club etranger : son niveau dans son propre championnat
            R = ratings_fond(f, D)
            if t in R["att"] and R["nt"].get(t, 0) >= 5:
                q = FOND[f][2]; G[t] = (R["att"][t] * q, R["def"][t] / q); continue
        G[t] = inc
    if not G: return {}
    if est_cn(lg): return G            # Coupe de France : niveaux absolus (1 = moyenne de Premier League), pas ramenes a la moyenne des clubs
    ga = math.exp(sum(math.log(a) for a, _d in G.values()) / len(G)); gd = math.exp(sum(math.log(d) for _a, d in G.values()) / len(G))
    return {t: (a / ga, d / gd) for t, (a, d) in G.items()}
def _fit_p(G, W, V, mu_h, mu_a, teams, prior, K, it=6):
    att = {t: prior[t][0] for t in teams}; de = {t: prior[t][1] for t in teams}
    for _ in range(it):
        na = dict.fromkeys(teams, 0.0); da = dict.fromkeys(teams, 0.0)
        for m, w, (gh, ga) in zip(G, W, V):
            na[m["h"]] += w * gh; da[m["h"]] += w * mu_h * de[m["a"]]
            na[m["a"]] += w * ga; da[m["a"]] += w * mu_a * de[m["h"]]
        att = {t: (na[t] + K * prior[t][0]) / (da[t] + K) for t in teams}
        nd = dict.fromkeys(teams, 0.0); dd = dict.fromkeys(teams, 0.0)
        for m, w, (gh, ga) in zip(G, W, V):
            nd[m["h"]] += w * ga; dd[m["h"]] += w * mu_a * att[m["a"]]
            nd[m["a"]] += w * gh; dd[m["a"]] += w * mu_h * att[m["h"]]
        de = {t: (nd[t] + K * prior[t][1]) / (dd[t] + K) for t in teams}
    return att, de
def _ratings_eu(lg, I, D):
    G = I["fin"][:bisect_left(I["dates"], D)]; n = len(G)
    mu_h = (sum(m["bh"] for m in G) + 1.55 * 15) / (n + 15.0); mu_a = (sum(m["ba"] for m in G) + 1.25 * 15) / (n + 15.0)
    teams = set(I["teams"]) | {m["h"] for m in G} | {m["a"] for m in G}
    if not teams: return {"mu_h": mu_h, "mu_a": mu_a, "att": {}, "def": {}, "n": 0}
    prior = _prior_eu(lg, D, teams)
    if est_cn(lg):        # le petit club recoit : les buts « normaux » se mesurent d'apres le niveau des 2 clubs de chaque match
        eh = sum(prior[m["h"]][0] * prior[m["a"]][1] for m in G); ea = sum(prior[m["a"]][0] * prior[m["h"]][1] for m in G)
        mu_h = (sum(m["bh"] for m in G) + 1.45 * 15) / (eh + 15.0); mu_a = (sum(m["ba"] for m in G) + 1.20 * 15) / (ea + 15.0)
    dD = datetime.strptime(D, "%Y-%m-%d")
    W = [0.5 ** (max(0, (dD - datetime.strptime(m["date"], "%Y-%m-%d")).days) / 110.0) for m in G]
    att, de = _fit_p(G, W, [(m["bh"], m["ba"]) for m in G], mu_h, mu_a, teams, prior, K=6.0)
    return {"mu_h": mu_h, "mu_a": mu_a, "att": att, "def": de, "n": n, "prior": prior}

# ---------------- repos : jours depuis le dernier match (championnat, Coupe d'Europe ET coupes nationales) ----------------
def repos(lg, tid, U):
    """(jours depuis le dernier match, competition, a joue une Coupe d'Europe dans les 5 jours)."""
    best = None; comp = ""; eu = False
    if not U: return None, "", False
    du = iso_utc(U)
    for x in set([lg] + comps_de(tid)):
        for m in index(x)["eq"].get(tid, []):
            u = m.get("utc") or ""
            if u >= U: continue
            if best is None or u > best: best, comp = u, LIGUES[x]["nom"]
            if est_europe(x) and not est_europe(lg) and du:
                dx = iso_utc(u)
                if dx and 0 < (du - dx).total_seconds() <= 5 * 86400: eu = True
    for u, c in CUP["par"].get(tid, []):
        if u < U:
            if best is None or u > best: best, comp = u, COUPES.get(c, c)
    for m, c in fond_index()["eq"].get(tid, []):           # club etranger : son championnat
        u = m.get("utc") or ""
        if u and u < U and (best is None or u > best): best, comp = u, FOND[c][0]
    if not best or not du: return None, "", eu
    db = iso_utc(best)
    return (round((du - db).total_seconds() / 86400.0, 1) if db else None), comp, eu

# ---------------- contexte : classement, enjeux, attaque, defense, forme ----------------
def _zones(lg):
    Z = LIGUES[lg]["zones"]
    eur = max(b for a, b, c, _ in Z if c in ("ldc", "ldcq", "lde", "conf"))
    rel = min(a for a, b, c, _ in Z if c in ("rel", "bar"))
    return eur, rel
def ctx_asof(lg, D):
    I = index(lg)
    if est_cn(lg): return {}            # Coupe de France : pas de classement (un match par tour)
    return _cache(("ctx", lg, D, I["ver"]), lambda: _ctx_eu(lg, D) if est_eu(lg) else _ctx(lg, D))
def _ctx_eu(lg, D):
    """Coupe d'Europe : classement de la phase de ligue et ce qui se joue (top 8, barrages, elimination)."""
    T = table_asof(lg, D)
    ordre = sorted(T.items(), key=lambda kv: kv[1]["rk"]); N = len(ordre)
    if N < 8 or sum(1 for _t, x in ordre if x["mj"] > 0) < 8: return {}
    nbj = LIGUES[lg].get("nbj") or 8
    c1 = max(1, int(round(N * 8 / 36.0))); c2 = max(c1 + 1, min(N - 1, int(round(N * 24 / 36.0))))
    pts = [x["pts"] for _t, x in ordre]; p8 = pts[c1 - 1]; p24 = pts[c2 - 1]; p25 = pts[c2] if N > c2 else -99
    jou = [(t, x) for t, x in ordre if x["mj"] > 0]
    ar = {t: i + 1 for i, (t, x) in enumerate(sorted(jou, key=lambda kv: -kv[1]["bp"] / float(kv[1]["mj"])))}
    dr = {t: i + 1 for i, (t, x) in enumerate(sorted(jou, key=lambda kv: kv[1]["bc"] / float(kv[1]["mj"])))}
    out = {}
    for i, (tid, t) in enumerate(ordre):
        pos = i + 1; mj = t["mj"]; R = 3 * max(0, nbj - mj)
        if mj >= nbj: enj = "ko" if pos <= c2 else "elimine"
        elif mj < 2: enj = "debut"
        elif pos <= c1 or t["pts"] + 3 >= p8: enj = "top8"
        elif pos <= c2: enj = "danger" if t["pts"] - p25 <= 3 else "barrage"
        else: enj = "elimine" if t["pts"] + R < p24 else "danger"
        r5 = t["res"][-5:]
        fo = round(sum(3 if r == "V" else (1 if r == "N" else 0) for r in r5) / (3.0 * len(r5)), 2) if len(r5) >= 3 else None
        out[tid] = {"rk": pos, "n": N, "pts": t["pts"], "mj": mj, "enj": enj, "ect": t["pts"] - p8, "ece": t["pts"] - p24, "ecr": t["pts"] - p25, "eur": c1, "rel": c2 + 1,
                    "ar": ar.get(tid), "dr": dr.get(tid), "fo": fo, "f5": "".join(r5),
                    "bpm": round(t["bp"] / float(mj), 2) if mj else None, "bcm": round(t["bc"] / float(mj), 2) if mj else None, "nul": None}
    return out
def _ctx(lg, D):
    T = table_asof(lg, D)
    ordre = sorted(T.items(), key=lambda kv: kv[1]["rk"])
    N = len(ordre)
    if N < 6 or sum(1 for _t, x in ordre if x["mj"] > 0) < 6: return {}
    pts = [x["pts"] for _t, x in ordre]; M = 2 * (N - 1)
    eur, rel = _zones(lg); eur = min(eur, N - 1); rel = max(2, min(rel, N))
    jou = [(t, x) for t, x in ordre if x["mj"] > 0]
    ar = {t: i + 1 for i, (t, x) in enumerate(sorted(jou, key=lambda kv: -kv[1]["bp"] / float(kv[1]["mj"])))}
    dr = {t: i + 1 for i, (t, x) in enumerate(sorted(jou, key=lambda kv: kv[1]["bc"] / float(kv[1]["mj"])))}
    out = {}
    for i, (tid, t) in enumerate(ordre):
        pos = i + 1; mj = t["mj"]; prog = mj / float(M); R = 3 * max(0, M - mj)
        g = max(3, min(8, int(round(0.12 * R))))
        ect = (pts[0] - pts[1]) if pos == 1 else (t["pts"] - pts[0])
        ece = (t["pts"] - pts[eur]) if pos <= eur else (t["pts"] - pts[eur - 1])
        ecr = (t["pts"] - pts[rel - 1]) if pos < rel else (t["pts"] - pts[rel - 2])
        if mj == 0 or prog < 0.15: enj = "debut"
        elif prog >= 1: enj = "fini"
        elif pos == 1 or (-ect <= g and prog >= 0.25): enj = "titre"
        elif pos >= rel and -ecr > R: enj = "condamne"
        elif pos >= rel or ecr <= g: enj = "maintien"
        elif abs(ece) <= g: enj = "europe"
        elif prog >= 0.55: enj = "ventre"
        else: enj = "normal"
        r5 = t["res"][-5:]
        fo = round(sum(3 if r == "V" else (1 if r == "N" else 0) for r in r5) / (3.0 * len(r5)), 2) if len(r5) >= 3 else None
        out[tid] = {"rk": pos, "n": N, "pts": t["pts"], "mj": mj, "enj": enj, "ect": ect, "ece": ece, "ecr": ecr, "eur": eur, "rel": rel,
                    "ar": ar.get(tid), "dr": dr.get(tid), "fo": fo, "f5": "".join(r5),
                    "bpm": round(t["bp"] / float(mj), 2) if mj else None, "bcm": round(t["bc"] / float(mj), 2) if mj else None,
                    "nul": round(t["n"] / float(mj), 2) if mj >= 6 else None}
    return out

# ---------------- les joueurs d'une equipe a une date ----------------
PRI_G = {"G": 0.003, "D": 0.045, "M": 0.11, "F": 0.30, "": 0.10}
PRI_A = {"G": 0.005, "D": 0.05, "M": 0.10, "F": 0.10, "": 0.08}
POIDS = (1.0, 0.85, 0.7, 0.55, 0.4)
def effectif(lg, tid, D):
    """Les joueurs d'un club avant le jour D. En championnat : ses matchs de championnat.
    En Coupe d'Europe : ses matchs de Coupe d'Europe ET de championnat (bien plus de donnees, meme effectif)."""
    if est_eu(lg):
        srcs = [lg] + [x for x in [dom_de(tid)] if x]
        return _cache(("eff", lg, tid, D, vk(lg)), lambda: _effectif(lg, srcs, tid, D))
    I = index(lg)
    return _cache(("eff", lg, tid, D, I["ver"]), lambda: _effectif(lg, [lg], tid, D))
def _effectif(lg, srcs, tid, D):
    G = sorted(((m, x) for x in srcs for m in index(x)["eq"].get(tid, []) if m["date"] < D), key=lambda z: (z[0]["date"], z[0].get("utc") or ""))
    G = G[-10:][::-1]      # du plus recent au plus ancien
    if not G: return {"j": {}, "n": 0, "tot": 0.0}
    mins = {}; tits = {}; rouge = set(); vu_lg = False
    for i, (m, x) in enumerate(G):
        dern = x == lg and not vu_lg; vu_lg = vu_lg or x == lg     # suspension : rouge au dernier match de CETTE competition
        for r in E[x].pm.get(m["eid"]) or ():
            if r[J_TID] != tid: continue
            mins.setdefault(r[J_PID], [0] * len(G))[i] = r[J_MIN]
            tits.setdefault(r[J_PID], [0] * len(G))[i] = r[J_ST]
            if dern and r[J_RC] > 0: rouge.add(r[J_PID])
    out = {}; tot = 0.0
    for pid, ml in mins.items():
        m5 = ml[:5]; t5 = tits[pid][:5]; k = len(m5)
        if sum(m5) == 0: continue
        w = POIDS[:k]; sw = sum(w)
        emin = sum(a * b for a, b in zip(w, m5)) / sw; ptit = sum(a * b for a, b in zip(w, t5)) / sw
        flag = ""
        if pid in rouge: flag = "susp"
        elif k >= 4 and m5[0] == 0 and m5[1] == 0 and sum(m5[2:5]) / float(len(m5[2:5])) >= 45: flag = "abs"
        rows = [r for x in srcs for r in index(x)["j"].get(pid, ()) if r[J_DATE] < D]
        S = {"mj": 0, "tit": 0, "min": 0, "g": 0, "a": 0, "sh": 0, "sot": 0, "yc": 0, "rc": 0}
        poss = {}
        for r in rows:
            if r[J_MIN] > 0: S["mj"] += 1
            S["tit"] += r[J_ST]; S["min"] += r[J_MIN]; S["g"] += r[J_G]; S["a"] += r[J_A]; S["sh"] += r[J_SH]; S["sot"] += r[J_SOT]; S["yc"] += r[J_YC]; S["rc"] += r[J_RC]
            if r[J_POS]: poss[r[J_POS]] = poss.get(r[J_POS], 0) + 1
        pi = next((E[x].pl[pid] for x in srcs if pid in E[x].pl), None) or {}
        pos = max(poss, key=poss.get) if poss else (pi.get("pos") or "M")
        d_ = [r for r in sorted(rows, key=lambda r: r[J_DATE]) if r[J_MIN] > 0][-5:]      # ses 5 derniers matchs joues : les vrais chiffres
        if len(d_) >= 3: S["f5"] = [len(d_), sum(r[J_G] for r in d_), sum(r[J_A] for r in d_)]
        S.update({"emin": emin, "ptit": ptit, "pj": sum(b for a, b in zip(m5, w) if a > 0) / sw, "flag": flag, "pos": pos, "nom": pi.get("nom") or "?", "d5": m5})
        out[pid] = S; tot += S["g"] + 0.5 * S["a"]
    return {"j": out, "n": len(G), "tot": tot}

def _proba_j(S, emin, fac):
    pos = S.get("pos") or ""; n90 = S["min"] / 90.0; K = 4.0
    g = S["g"]; sot = S["sot"]
    g_obs = 0.5 * g + 0.5 * 0.32 * sot if (sot > 0 and sot >= g) else g
    g90 = (g_obs + PRI_G.get(pos, 0.1) * K) / (n90 + K); a90 = (S["a"] + PRI_A.get(pos, 0.08) * K) / (n90 + K)
    f = emin / 90.0 * fac
    lg_, la_ = g90 * f, a90 * f
    return {"but": 1 - math.exp(-lg_), "passe": 1 - math.exp(-la_), "dec": 1 - math.exp(-(lg_ + la_)), "dbl": 1 - math.exp(-lg_) * (1 + lg_), "lg": lg_,
            "et": (1 - math.exp(-lg_)) * (1 - math.exp(-la_)), "p2": 1 - math.exp(-la_) * (1 + la_)}

# ---------------- 1 N 2 : Poisson corrige (Dixon-Coles) ----------------
RHO = -0.10
def _pois(k, l): return math.exp(-l) * l ** k / math.factorial(k)
def dixon_mat(lh, la, nmax=10):
    ph = [_pois(i, lh) for i in range(nmax + 1)]; pa = [_pois(j, la) for j in range(nmax + 1)]
    P = [[ph[i] * pa[j] for j in range(nmax + 1)] for i in range(nmax + 1)]
    P[0][0] *= max(0.0, 1 - lh * la * RHO); P[0][1] *= max(0.0, 1 + lh * RHO); P[1][0] *= max(0.0, 1 + la * RHO); P[1][1] *= max(0.0, 1 - RHO)
    s = sum(map(sum, P)); return [[v / s for v in row] for row in P]
def dixon(lh, la, nmax=10):
    P = dixon_mat(lh, la, nmax)
    p1 = sum(P[i][j] for i in range(nmax + 1) for j in range(nmax + 1) if i > j)
    pn = sum(P[i][i] for i in range(nmax + 1)); p2 = 1 - p1 - pn
    o25 = sum(P[i][j] for i in range(nmax + 1) for j in range(nmax + 1) if i + j >= 3)
    btts = sum(P[i][j] for i in range(1, nmax + 1) for j in range(1, nmax + 1))
    sc = sorted(((P[i][j], "%d-%d" % (i, j)) for i in range(6) for j in range(6)), reverse=True)[:3]
    return p1, pn, p2, o25, btts, [[s_, round(v * 100)] for v, s_ in sc]
def pct3(a, b, c):
    """3 probas -> 3 entiers qui font 100."""
    v = [a * 100, b * 100, c * 100]; f = [int(x) for x in v]
    for i in sorted(range(3), key=lambda i: -(v[i] - f[i]))[:100 - sum(f)]: f[i] += 1
    return f

# ---------------- matchs aller / retour (Coupe d'Europe) ----------------
def match_aller(lg, m):
    """Pour un match retour : le match aller (memes equipes, lieux inverses, dans les 21 jours avant). Sinon None."""
    if not est_eu(lg) or est_cn(lg) or phase_de(lg, m) in ("l", "f", ""): return None
    if m.get("leg") == 1: return None
    d0 = jour_plus(m["date"], -21)
    for x in reversed(index(lg)["eq"].get(m["h"], [])):
        if x["date"] >= m["date"] or x["eid"] == m["eid"]: continue
        if x["date"] < d0: break
        if x["h"] == m["a"] and x["a"] == m["h"] and x.get("leg") != 2: return x
    return None
def qualif(lg, m, lh, la):
    """Chances de passer le tour (retour : avec le score de l'aller ; finale : prolongation et tirs au but compris)."""
    ph = phase_de(lg, m)
    if not est_eu(lg) or ph in ("l", ""): return None
    P = dixon_mat(lh, la); n = len(P)
    if ph == "f" or est_cn(lg):          # finale, ou Coupe de France (un seul match) : egalite -> (prolongation) tirs au but, 50/50
        p1 = sum(P[i][j] for i in range(n) for j in range(n) if i > j); pn = sum(P[i][i] for i in range(n))
        q = int(round(100 * (p1 + pn / 2)))
        return [q, 100 - q, None] + ([1] if ph != "f" else [])
    al = match_aller(lg, m)
    if not al: return None
    ah, aa = al["ba"], al["bh"]          # buts de l'aller pour l'equipe qui recoit au retour / pour l'autre
    q = sum(P[i][j] * (1.0 if ah + i > aa + j else (0.52 if ah + i == aa + j else 0.0)) for i in range(n) for j in range(n))
    return [int(round(100 * q)), 100 - int(round(100 * q)), [al["h"], al["a"], al["bh"], al["ba"]]]

# ---------------- analyse d'un match ----------------
def _absents(eff, xi_ids=None):
    """Les joueurs importants qui risquent de manquer (suspendu, absent des 2 derniers matchs, hors compo officielle)."""
    L = []; tot = eff.get("tot") or 0.0
    for pid, S in eff["j"].items():
        poids = S["g"] + 0.5 * S["a"]
        if xi_ids is not None:
            if pid in xi_ids: continue
            if S["ptit"] < 0.5: continue
            why = "pas dans la compo officielle"
        elif S["flag"] == "susp": why = "suspendu (carton rouge)"
        elif S["flag"] == "abs": why = "n'a pas joué les 2 derniers matchs"
        else: continue
        L.append({"id": pid, "nom": S["nom"], "pos": S["pos"], "r": why, "g": S["g"], "a": S["a"], "w": poids, "sh": round(poids / tot, 2) if tot > 0 else 0.0})
    L.sort(key=lambda x: (-x["w"], x["nom"]))
    return L
def analyse(lg, m, compo=True):
    """Pronostic complet d'un match, avec seulement ce qui etait connu avant le jour du match."""
    xi = (m.get("xi") or {}) if compo else {}
    key = ("an", lg, m["eid"], vk(lg), m.get("date"), m.get("utc"), str(m.get("oc") or ""), _jz(sorted((xi or {}).keys())) if xi else "")
    return _cache(key, lambda: _analyse(lg, m, xi), maxn=2500)
def _analyse(lg, m, xi):
    D = m["date"]; h, a = m["h"], m["a"]
    R = ratings_asof(lg, D); C = ctx_asof(lg, D)
    lh = R["mu_h"] * R["att"].get(h, 1.0) * R["def"].get(a, 1.0)
    la = R["mu_a"] * R["att"].get(a, 1.0) * R["def"].get(h, 1.0)
    rh, ch_, euh = repos(lg, h, m.get("utc")); ra, ca_, eua = repos(lg, a, m.get("utc"))
    if rh is not None and rh < 3.6: lh *= 0.97; la *= 1.02
    if ra is not None and ra < 3.6: la *= 0.97; lh *= 1.02
    effh, effa = effectif(lg, h, D), effectif(lg, a, D)
    xh_ids = {p[0] for p in ((xi.get(h) or {}).get("xi") or [])} or None
    xa_ids = {p[0] for p in ((xi.get(a) or {}).get("xi") or [])} or None
    absh, absa = _absents(effh, xh_ids), _absents(effa, xa_ids)
    shh = min(0.4, sum(x["sh"] * (0.7 if x["r"].startswith("n'a pas") else 1.0) for x in absh))
    sha = min(0.4, sum(x["sh"] * (0.7 if x["r"].startswith("n'a pas") else 1.0) for x in absa))
    lh *= 1 - 0.5 * shh; la *= 1 - 0.5 * sha
    lh = max(0.2, min(4.0, lh)); la = max(0.2, min(4.0, la)); nc = nc_ok(); oc = _cotes_av(m) if nc and est_europe(lg) else None      # aucune cote dans les championnats
    if nc:
        if est_europe(lg): rc = FC.P.get("rc", 0.5); lh = 1.6 * (lh / 1.6) ** rc; la = 1.25 * (la / 1.25) ** rc
        lh, la = FC.melange(lh, la, oc, False); lh = max(0.2, min(5.0, lh)); la = max(0.2, min(5.0, la))
    jh, ja = lh, la      # buts attendus pour les joueurs ; pour le resultat du match, les favoris sont un peu plus nets
    if nc: lh, la = FC.nette(lh, la, not oc)
    p1, pn, p2, o25, btts, sc = dixon(lh, la)
    P = pct3(p1, pn, p2)
    fav = "1" if P[0] >= P[2] else "2"
    u = iso_utc(m.get("utc"))
    out = {"id": m["eid"], "lg": lg, "date": D, "utc": m.get("utc"), "heure": heure_paris(u), "h": h, "a": a,
           "xh": round(lh, 2), "xa": round(la, 2), "p1": P[0], "pn": P[1], "p2": P[2], "o25": int(round(o25 * 100)), "btts": int(round(btts * 100)), "sc": sc,
           "fav": fav, "pf": P[0] if fav == "1" else P[2], "rh": rh, "ra": ra, "lch": ch_, "lca": ca_, "euh": euh, "eua": eua,
           "absh": [{k: x[k] for k in ("id", "nom", "pos", "r", "g", "a")} for x in absh[:6]],
           "absa": [{k: x[k] for k in ("id", "nom", "pos", "r", "g", "a")} for x in absa[:6]], "ven": m.get("ven", "")}
    moy = (R["mu_h"] + R["mu_a"]) / 2.0
    if nc: out["nc"] = 1; out["mk"] = 1 if oc else 0
    for cote, tid, eff, lam, ids in (("h", h, effh, jh, xh_ids), ("a", a, effa, ja, xa_ids)):
        fac = max(0.6, min(1.6, lam / max(0.3, moy * R["att"].get(tid, 1.0))))
        X = (xi.get(tid) or {}) if xi else {}
        banc = {p[0] for p in X.get("banc") or []}
        L = []; J_ = eff["j"]; PR = {}
        if nc:
            if ids is not None:          # composition officielle : un joueur qui arrive au club (pas encore joue) a aussi ses %
                J_ = dict(J_)
                for z, em_, pt_ in ((X.get("xi") or [], 84.0, 1.0), (X.get("banc") or [], 20.0, 0.0)):
                    for p_ in z:
                        if p_[0] not in J_: J_[p_[0]] = {"mj": 0, "tit": 0, "min": 0, "g": 0, "a": 0, "sh": 0, "sot": 0, "yc": 0, "rc": 0, "emin": em_, "ptit": pt_, "pj": 0.4, "flag": "", "pos": p_[2] or "", "nom": p_[1], "d5": []}
            Lj = []
            for pid, S in J_.items():
                pj = S.get("pj") or 0.0; t_ = None
                if ids is not None:
                    if pid in ids: t_ = 1
                    elif pid in banc: t_ = 0; pj = 0.5
                    else: continue
                elif S["flag"] == "susp": continue
                elif S["flag"] == "abs": pj *= 0.3
                Lj.append({"id": pid, "pos": S["pos"], "tit": t_, "ptit": max(0.02, min(0.98, S["ptit"] / pj if pj > 0 and S["flag"] != "abs" else S["ptit"])), "pj": pj, "ch": 1 if (S.get("f5") or [0, 0])[0] >= 5 and S["f5"][1] >= 3 else 0})
            with FC.S.lk: PR = FC.joueurs(fc_mem(D), FC.jour_n(D), tid, lam, Lj)
        for pid, S in J_.items():
            emin = S["emin"]; ptit = S["ptit"]; off = None
            if ids is not None:
                if pid in ids: emin, ptit, off = (90.0 if S["pos"] == "G" else 84.0), 1.0, 1
                elif pid in banc: emin, ptit, off = min(25.0, max(6.0, S["emin"] * 0.35)), 0.0, 0
                else: continue
            elif S["flag"] == "susp": continue
            elif S["flag"] == "abs": emin *= 0.3
            if S["pos"] == "G" or emin < 8: continue
            p = PR.get(pid) if nc else _proba_j(S, emin, fac)
            if not p: continue
            L.append({"id": pid, "nom": S["nom"], "pos": S["pos"], "but": int(round(p["but"] * 100)), "passe": int(round(p["passe"] * 100)),
                      "dec": int(round(p["dec"] * 100)), "dbl": int(round(p["dbl"] * 100)), "et": int(round(p["et"] * 100)), "p2": int(round(p["p2"] * 100)), "min": int(round(emin)), "tit": 1 if ptit >= 0.6 else (0 if ptit < 0.35 else None),
                      "g": S["g"], "a": S["a"], "mj": S["mj"], "ab": S["flag"] if S["flag"] and ids is None else "", "off": off})
            L[-1]["ts"] = [S["g"], S["sh"], S["mj"], S["a"]]      # sa saison : tous les combien il marque ou fait une passe
            if S.get("f5"): L[-1]["f5"] = S["f5"]
            if nc:          # les memes % que ci-dessus, avec 1 chiffre de plus (pronos) ; « pt » : s'il est titulaire (passeur et decisif sont rembourses sinon), sert seulement a choisir
                T_ = p["t"]; L[-1]["pr"] = {k_: tickets.comme(100 * p[c_], L[-1][c_]) for k_, c_ in (("b", "but"), ("a", "passe"), ("d", "dec"), ("2", "dbl"), ("e", "et"), ("p", "p2"))}
                L[-1]["pt"] = {k_: round(100 * T_[c_], 1) for k_, c_ in (("a", "passe"), ("d", "dec"), ("e", "et"), ("p", "p2"))}
                L[-1]["up"] = [round(v_, 2) for v_ in p["up"]]
                if p["pen"]: L[-1]["pen"] = 1
        L.sort(key=lambda x: (-x["dec"], -x["but"]))
        out["j" + cote] = L[:18]
        # composition : l'officielle si elle est sortie, sinon la plus probable
        if X.get("xi"):
            out["c" + cote] = {"f": X.get("f") or "", "off": 1, "xi": [[p[0], p[1], p[2] or ((eff["j"].get(p[0]) or {}).get("pos") or ""), p[3] if len(p) > 3 else ""] for p in X["xi"]]}
        else:
            cand = [(pid, S) for pid, S in eff["j"].items() if S["flag"] != "susp"]
            cand.sort(key=lambda x: (-(x[1]["ptit"] * (0.3 if x[1]["flag"] == "abs" else 1.0)), -x[1]["emin"]))
            gk = [c for c in cand if c[1]["pos"] == "G"][:1]; rest = [c for c in cand if c[1]["pos"] != "G"][:10]
            xi_ = gk + rest
            fm = ""
            for mm in reversed(index(lg)["eq"].get(tid, [])[-3:]):
                fm = ((mm.get("form") or {}).get(tid) or "")
                if fm: break
            out["c" + cote] = {"f": fm, "off": 0, "xi": [[pid, S["nom"], S["pos"], ""] for pid, S in xi_]} if len(xi_) >= 9 else None
    ch, ca = C.get(h), C.get(a)
    cx = {"n": (ch or {}).get("n") or len(index(lg)["teams"]), "x": [round(lh, 2), round(la, 2)]}
    if ch and ca:
        court = lambda c: {k: c.get(k) for k in ("rk", "pts", "mj", "enj", "ect", "ece", "ecr", "ar", "dr", "fo", "nul") if c.get(k) is not None}
        cx["h"] = court(ch); cx["a"] = court(ca)
    rep = {}
    if rh is not None: rep["h"] = rh
    if ra is not None: rep["a"] = ra
    if rep: cx["rep"] = rep
    if euh or eua: cx["eu"] = {"h": 1 if euh else 0, "a": 1 if eua else 0}
    if shh or sha: cx["abs"] = {"h": round(shh, 2), "a": round(sha, 2)}
    out["cx"] = cx
    out["n_j"] = R["n"]
    if est_eu(lg):
        q = safe(qualif, lg, m, lh, la)
        if q: out["qual"] = q
    return out

# ===================== SUIVI, FIABILITE, RISQUES, PEPITES =====================
# Chaque match est pronostique avec seulement ce qui etait connu AVANT le jour du match :
#  - "avant" : enregistre avant le coup d'envoi (le site etait allume) ;
#  - "recalc" : recalcule apres coup, mais toujours sans rien savoir du match lui-meme.
# Puis on compare a ce qui s'est vraiment passe.
def _qt(vals, q):
    v = sorted(x for x in vals if x is not None)
    return v[min(len(v) - 1, int(q * len(v)))] if v else None
def _bilan(L):
    n = len(L)
    if not n: return {"n": 0}
    att = sum(p for p, _o in L) / n; reel = 100.0 * sum(1 for _p, o in L if o) / n
    var = sum((p / 100.0) * (1 - p / 100.0) for p, _o in L); se = 100.0 * math.sqrt(var) / n if var > 0 else 0
    z = (reel - att) / se if se else 0
    v = "peu" if n < 30 else ("plus" if z >= 2 else ("moins" if z <= -2 else "ok"))
    return {"n": n, "att": round(att, 1), "reel": round(reel, 1), "marge": round(2 * se, 1), "v": v, "ratio": round(reel / att, 2) if att else None}

# ---------------- les situations d'un MATCH (vues du cote du favori) ----------------
RQ_PRIOR = {"fdom": 1.0, "ecart": 1.5, "inv": -2.5, "proche": -1.0, "ffat": -1.0, "ofat": 1.0, "feur": -1.5, "oeur": 1.5,
            "ffo": 0.5, "fmal": -1.5, "ofo": -1.0, "omal": 0.5, "ftitre": 0.5, "fmaint": -0.5, "omaint": -1.5, "oeuro": -0.5,
            "fventre": -1.5, "oventre": 1.0, "debut": -1.0, "fatt": 0.5, "odef": -1.5, "operm": 1.0, "ouvert": 0.5, "ferme": -2.0,
            "fabs": -2.0, "nuls": -2.0}
RQ_BANDES = ((0, 40), (40, 47), (47, 54), (54, 61), (61, 68), (68, 101))
RQ_K = 60.0; RQ_KC = 40.0
def _rq_cles_match(fav, cx):
    k = ["fdom"] if fav == "1" else []          # reference : favori a l'exterieur
    if not cx: return k
    fs, os_ = ("h", "a") if fav == "1" else ("a", "h")
    f = cx.get(fs) or {}; o = cx.get(os_) or {}; n = cx.get("n") or 20
    t3 = max(3.0, n / 3.0); t5 = max(3.0, n / 5.0)
    rf, ro = f.get("rk"), o.get("rk")
    if rf and ro:
        if ro - rf >= t3: k.append("ecart")
        elif rf - ro >= 3: k.append("inv")
        elif abs(rf - ro) <= 2: k.append("proche")
    rep = cx.get("rep") or {}
    if rep.get(fs) is not None and rep[fs] < 3.6: k.append("ffat")
    if rep.get(os_) is not None and rep[os_] < 3.6: k.append("ofat")
    eu = cx.get("eu") or {}
    if eu.get(fs): k.append("feur")
    if eu.get(os_): k.append("oeur")
    ff, of = f.get("fo"), o.get("fo")
    if ff is not None:
        if ff >= 0.67: k.append("ffo")
        elif ff <= 0.27: k.append("fmal")
    if of is not None:
        if of >= 0.67: k.append("ofo")
        elif of <= 0.27: k.append("omal")
    ef, eo = f.get("enj"), o.get("enj")
    if ef == "titre": k.append("ftitre")
    if ef == "maintien": k.append("fmaint")
    if eo == "maintien": k.append("omaint")
    if eo == "europe": k.append("oeuro")
    if ef == "ventre": k.append("fventre")
    if eo in ("ventre", "condamne", "elimine"): k.append("oventre")
    if ef == "debut" or eo == "debut": k.append("debut")
    if f.get("ar") and f["ar"] <= t5: k.append("fatt")
    if o.get("dr"):
        if o["dr"] <= t5: k.append("odef")
        elif o["dr"] > n - t5: k.append("operm")
    x = cx.get("x")
    if isinstance(x, list) and len(x) == 2:
        s = _num(x[0]) + _num(x[1])
        if s >= 3.1: k.append("ouvert")
        elif s <= 2.3: k.append("ferme")
    if ((cx.get("abs") or {}).get(fs) or 0) >= 0.2: k.append("fabs")
    if f.get("nul") is not None and o.get("nul") is not None and f["nul"] >= 0.33 and o["nul"] >= 0.33: k.append("nuls")
    return k

# ---------------- les situations d'un JOUEUR ----------------
PEP_PRIOR = {"perm": 1.08, "ouvert": 1.08, "advfat": 1.05, "tit": 1.04, "inc": 0.90, "solide": 0.93, "ferme": 0.93, "fat": 0.97, "dom": 1.02, "fav": 1.03, "outs": 0.97}
PEP_LAB = {"perm": "défense adverse perméable", "ouvert": "beaucoup de buts attendus pour son équipe", "advfat": "adversaire fatigué",
           "tit": "titulaire probable", "inc": "temps de jeu incertain", "solide": "défense adverse solide", "ferme": "peu de buts attendus pour son équipe",
           "fat": "son équipe est fatiguée", "dom": "à domicile", "fav": "son équipe est favorite", "outs": "son équipe est outsider"}
PEP_T = (("but", 0, "b"), ("passe", 1, "a"), ("dec", 2, "p"))
PEP_BANDE = {0: (5, 22), 1: (5, 18), 2: (10, 32)}
Q_DEF = {"oga": (1.15, 1.55), "xg": (1.1, 1.6)}
def _pep_facteurs(x, Q):
    k = []
    if x.get("dom") == 1: k.append("dom")
    if x.get("tit") == 1: k.append("tit")
    elif x.get("tit") == 0: k.append("inc")
    o, g = x.get("oga"), x.get("xg")
    if o:
        if o >= Q["oga"][1]: k.append("perm")
        elif o <= Q["oga"][0]: k.append("solide")
    if g:
        if g >= Q["xg"][1]: k.append("ouvert")
        elif g <= Q["xg"][0]: k.append("ferme")
    if x.get("orep") == 1: k.append("advfat")
    if x.get("rep") == 1: k.append("fat")
    pw = x.get("pw") if x.get("pw") is not None else 40
    if pw >= 55: k.append("fav")
    elif pw <= 25: k.append("outs")
    return k
RJ_PRIOR = dict(PEP_PRIOR); RJ_PRIOR["dom"] = 1.03
RJ_PRIOR.update({"D": 1.0, "M": 1.0, "attfort": 1.04, "attfaible": 0.96, "advmieux": 0.96, "advmoins": 1.04, "forme": 1.03, "mal": 0.97,
                 "advmal": 1.02, "advmaint": 0.97, "advventre": 1.03, "eur": 0.97})
RJ_BANDES = ((0, 10), (10, 20), (20, 30), (30, 40), (40, 50), (50, 101))
RJ_K = 150.0; RJ_KC = 15.0
def _rq_cles_cx_j(c):
    k = []
    if not c: return k
    n = c.get("n") or 20; t3 = max(3.0, n / 3.0); t5 = max(3.0, n / 5.0)
    ar = c.get("ar")
    if ar:
        if ar <= t5: k.append("attfort")
        elif ar > n - t5: k.append("attfaible")
    rk, ork = c.get("rk"), c.get("ork")
    if rk and ork:
        if rk - ork >= t3: k.append("advmieux")
        elif ork - rk >= t3: k.append("advmoins")
    fo, ofo = c.get("fo"), c.get("ofo")
    if fo is not None:
        if fo >= 0.67: k.append("forme")
        elif fo <= 0.27: k.append("mal")
    if ofo is not None and ofo <= 0.27: k.append("advmal")
    if c.get("oenj") == "maintien": k.append("advmaint")
    if c.get("oenj") in ("ventre", "condamne", "elimine"): k.append("advventre")
    if c.get("eu"): k.append("eur")
    return k
def _cx_j(r, cote):
    C = r.get("cx") or {}; autre = "a" if cote == "h" else "h"
    moi = C.get(cote) or {}; lui = C.get(autre) or {}; rep = C.get("rep") or {}
    return {"n": C.get("n"), "rk": moi.get("rk"), "ork": lui.get("rk"), "enj": moi.get("enj"), "oenj": lui.get("enj"), "ar": moi.get("ar"), "odr": lui.get("dr"),
            "fo": moi.get("fo"), "ofo": lui.get("fo"), "rep": 1 if (rep.get(cote) is not None and rep[cote] < 3.6) else 0,
            "orep": 1 if (rep.get(autre) is not None and rep[autre] < 3.6) else 0, "eu": (C.get("eu") or {}).get(cote, 0)}
def _oga(r, cote):
    """Buts encaisses par match par l'adversaire (a la date du match)."""
    try:
        c = ctx_asof(r["lg"], r["date"]).get(r["a"] if cote == "h" else r["h"]) or {}
        return c.get("bcm")
    except Exception:
        return None

# ---------------- modele des risques (appris sur le suivi) ----------------
def _rq_modele_matchs(lg):
    try: rows = DB.q("SELECT p1,p2,res,cx FROM ft_prev WHERE lg=? AND res IS NOT NULL ORDER BY date DESC LIMIT 3000", (lg,), "all") or []
    except Exception as e:
        print("risques matchs lecture KO", e); rows = []
    L = []
    for p1, p2, res, cx in rows:
        p1, p2 = int(p1 or 0), int(p2 or 0); fav = "1" if p1 >= p2 else "2"; c = _jl(cx)
        L.append((max(p1, p2), res == fav, _rq_cles_match(fav, c), bool(c and c.get("h"))))
    def bande(p):
        for j, (a, b) in enumerate(RQ_BANDES):
            if a <= p < b: return j
        return len(RQ_BANDES) - 1
    bd = [bande(x[0]) for x in L]; obs = [100.0 if x[1] else 0.0 for x in L]
    idx = {}; ib = {}
    for i_, x in enumerate(L):
        ib.setdefault(bd[i_], []).append(i_)
        for k in x[2]:
            if k in RQ_PRIOR: idx.setdefault(k, []).append(i_)
    cal = [0.0] * len(RQ_BANDES); eff = {k: float(p_) for k, p_ in RQ_PRIOR.items()}
    pred = [x[0] + sum(eff.get(k, 0.0) for k in x[2]) for x in L]
    def maj(sub, old, new):
        if new != old:
            for i_ in sub: pred[i_] += new - old
    for _it in range(6):
        for j, sub in ib.items():
            old = cal[j]; new = max(-15.0, min(15.0, sum(obs[i_] - (pred[i_] - old) for i_ in sub) / (len(sub) + RQ_KC)))
            maj(sub, old, new); cal[j] = new
        for k, prior in RQ_PRIOR.items():
            sub = idx.get(k)
            if not sub: continue
            old = eff[k]; new = max(-8.0, min(8.0, (sum(obs[i_] - (pred[i_] - old) for i_ in sub) + RQ_K * prior) / (len(sub) + RQ_K)))
            maj(sub, old, new); eff[k] = new
    bandes = []
    for j, (a, b) in enumerate(RQ_BANDES):
        sub = ib.get(j) or []; n = len(sub)
        if n: bandes.append({"a": a, "b": min(b, 100), "n": n, "att": round(sum(L[i_][0] for i_ in sub) / float(n), 1), "reel": round(sum(obs[i_] for i_ in sub) / n, 1), "d": round(cal[j], 1)})
    F = {}; S = []; N = {}
    for k, prior in RQ_PRIOR.items():
        sub = idx.get(k) or []; n = len(sub); N[k] = n; F[k] = round(eff[k], 2)
        if n:
            ex = [min(97.0, max(3.0, L[i_][0] + cal[bd[i_]])) for i_ in sub]; exp = sum(ex) / n; reel = sum(obs[i_] for i_ in sub) / n
            var = sum((q / 100.0) * (1 - q / 100.0) for q in ex); se = 100.0 * math.sqrt(var) / n if var > 0 else 0; z = eff[k] / se if se else 0
            S.append({"k": k, "n": n, "att": round(sum(L[i_][0] for i_ in sub) / float(n), 1), "exp": round(exp, 1), "reel": round(reel, 1), "brut": round(reel - exp, 1),
                      "eff": round(eff[k], 1), "pri": prior, "sig": "" if n < 30 else ("plus" if z >= 2.5 else ("moins" if z <= -2.5 else ""))})
        else:
            S.append({"k": k, "n": 0, "eff": prior, "pri": prior, "sig": ""})
    S.sort(key=lambda d: -(d.get("eff") or 0))
    return {"n": len(L), "nc": sum(1 for x in L if x[3]), "cal": {a: round(cal[j], 2) for j, (a, _b) in enumerate(RQ_BANDES)}, "bandes": bandes, "F": F, "S": S, "N": N}
def _rq_Q(R):
    if len(R) < 300: return dict(Q_DEF), False
    Q = {}
    for k in ("oga", "xg"):
        a, b = _qt([x[k] for x in R], 1 / 3.0), _qt([x[k] for x in R], 2 / 3.0)
        Q[k] = (a, b) if a is not None and b is not None else Q_DEF[k]
    return Q, True
def _rq_modele_joueurs(lg):
    try: rows = DB.q("SELECT dom,pos,tit,xg,oga,pw,pb,pa,pp,g,a,k FROM ft_pj WHERE lg=? AND jou=1 ORDER BY date DESC LIMIT 20000", (lg,), "all") or []
    except Exception as e:
        print("risques joueurs lecture KO", e); rows = []
    R = []
    for r in rows:
        g, a = int(r[9] or 0), int(r[10] or 0); c = _jl(r[11]) or {}
        R.append({"dom": r[0], "pos": r[1], "tit": r[2], "xg": r[3], "oga": r[4], "pw": r[5], "rep": c.get("rep"), "orep": c.get("orep"),
                  "p": (int(r[6] or 0), int(r[7] or 0), int(r[8] or 0)), "ok": (g > 0, a > 0, g + a > 0), "c": c})
    Q, vrai = _rq_Q(R)
    idx = {}
    for i_, x in enumerate(R):
        x["f"] = [k for k in _pep_facteurs(x, Q) + ([x["pos"]] if x["pos"] in ("D", "M") else []) + _rq_cles_cx_j(x["c"]) if k in RJ_PRIOR]
        for k in x["f"]: idx.setdefault(k, []).append(i_)
    M = {"n": len(R), "nc": sum(1 for x in R if x["c"].get("rk")), "Q": Q if vrai else None, "t": {}}
    def bande(v):
        for j, (a_, b_) in enumerate(RJ_BANDES):
            if a_ <= v < b_: return j
        return len(RJ_BANDES) - 1
    for i in range(3):
        base = [min(0.95, x["p"][i] / 100.0) for x in R]; ok_ = [1 if x["ok"][i] else 0 for x in R]; bd = [bande(x["p"][i]) for x in R]
        ib = {}
        for i_ in range(len(R)): ib.setdefault(bd[i_], []).append(i_)
        cal = [1.0] * len(RJ_BANDES); lf = {k: float(p_) for k, p_ in RJ_PRIOR.items()}; P_ = [1.0] * len(R)
        for i_, x in enumerate(R):
            for k in x["f"]: P_[i_] *= lf[k]
        def maj(sub, old, new):
            if new != old:
                r_ = new / old
                for i_ in sub: P_[i_] *= r_
        for _it in range(3):
            for j, sub in ib.items():
                old = cal[j]; e_ = sum(base[i_] * P_[i_] for i_ in sub) / old; o_ = sum(ok_[i_] for i_ in sub)
                new = max(0.7, min(1.4, (o_ + RJ_KC) / (e_ + RJ_KC))); maj(sub, old, new); cal[j] = new
            for k, prior in RJ_PRIOR.items():
                sub = idx.get(k)
                if not sub: continue
                old = lf[k]; e_ = sum(base[i_] * P_[i_] for i_ in sub) / old; o_ = sum(ok_[i_] for i_ in sub)
                raw = o_ / e_ if e_ else 1.0; new = max(0.7, min(1.5, prior + (raw - prior) * len(sub) / (len(sub) + RJ_K)))
                maj(sub, old, new); lf[k] = new
        F = {}; S = []; N = {}
        for k, prior in RJ_PRIOR.items():
            sub = idx.get(k) or []; n = len(sub); N[k] = n; L_ = lf[k]; F[k] = round(L_, 3)
            if n:
                ex = [min(0.95, base[i_] * cal[bd[i_]]) for i_ in sub]; e_ = sum(ex); o_ = sum(ok_[i_] for i_ in sub)
                qq = [min(0.95, base[i_] * P_[i_]) for i_ in sub]; var = sum(q * (1 - q) for q in qq); se = math.sqrt(var) / sum(qq) if var > 0 and sum(qq) > 0 else 0
                z = (L_ - 1.0) / se if se else 0
                S.append({"k": k, "n": n, "att": round(sum(R[i_]["p"][i] for i_ in sub) / float(n), 1), "exp": round(100.0 * e_ / n, 1), "reel": round(100.0 * o_ / n, 1),
                          "lift": round(L_, 2), "brut": round(o_ / e_, 2) if e_ else None, "pri": prior, "sig": "" if n < 30 else ("plus" if z >= 2.5 else ("moins" if z <= -2.5 else ""))})
            else:
                S.append({"k": k, "n": 0, "lift": prior, "pri": prior, "sig": ""})
        S.sort(key=lambda d: -(d.get("lift") or 0))
        M["t"][i] = {"cal": [round(c_, 3) for c_ in cal], "F": F, "S": S, "N": N}
    return M
_rq_cache = {}; _rq_lk = threading.Lock(); _rq_ver = {lg: 0 for lg in LG_IDS}
def _rq_calc(lg): return {"m": _rq_modele_matchs(lg), "j": _rq_modele_joueurs(lg)}
def risque_modele(lg):
    c = _rq_cache.get(lg)
    if c and time.time() - c[0] < 600: return c[1]
    if c:
        if _rq_lk.acquire(blocking=False):
            def job():
                try:
                    _rq_cache[lg] = (time.time(), _rq_calc(lg)); _rq_ver[lg] += 1
                except Exception as e: print("risques recalcul KO", lg, e)
                finally: _rq_lk.release()
            try: threading.Thread(target=job, daemon=True).start()
            except Exception: _rq_lk.release()
        return c[1]
    M = _rq_calc(lg); _rq_cache[lg] = (time.time(), M); _rq_ver[lg] += 1
    return M
def _rq_cal(mm, p):
    for a, b in RQ_BANDES:
        if a <= p < b: return _num((mm.get("cal") or {}).get(a))
    return 0.0
def risque_joueurs(lg, r, M):
    MJ = M["j"]; T = MJ["t"]; Q = MJ.get("Q") or Q_DEF
    out = {"cal": [T[i]["cal"] for i in range(3)], "ro": {k: [round(T[i]["F"].get(k, RJ_PRIOR.get(k, 1.0)), 3) for i in range(3)] for k in ("tit", "inc", "D", "M")}, "n": MJ.get("n", 0)}
    for cote in ("h", "a"):
        c = _cx_j(r, cote)
        x = {"dom": 1 if cote == "h" else 0, "xg": r.get("xh" if cote == "h" else "xa"), "oga": _oga(r, cote), "rep": c["rep"], "orep": c["orep"],
             "pw": r.get("p1" if cote == "h" else "p2")}
        keys = [k for k in _pep_facteurs(x, Q) + _rq_cles_cx_j(c) if k in RJ_PRIOR]
        m = []
        for i in range(3):
            v = 1.0
            for k in keys: v *= T[i]["F"].get(k, RJ_PRIOR.get(k, 1.0))
            m.append(round(max(0.75, min(1.35, v)), 3))
        F2 = T[2]["F"]
        kk = sorted(keys, key=lambda k: -abs(math.log(max(0.01, F2.get(k, RJ_PRIOR.get(k, 1.0))))))
        out[cote] = {"m": m, "k": [[k, round(F2.get(k, RJ_PRIOR.get(k, 1.0)), 2), T[2]["N"].get(k, 0)] for k in kk]}
    return out
def risque_match(lg, r):
    """% realiste du favori, niveau de risque et raisons (+ les % joueurs)."""
    M = risque_modele(lg); mm = M["m"]
    fav = r["fav"]; p = r["pf"]
    keys = _rq_cles_match(fav, r.get("cx")); F = mm.get("F") or {}; N = mm.get("N") or {}
    f = [(k, F.get(k, RQ_PRIOR.get(k, 0.0))) for k in keys]
    dc = _rq_cal(mm, p); tot = max(-10.0, min(10.0, sum(v for _k, v in f)))
    if r.get("nc"): dc = tot = 0.0          # nouveau calcul : le % est deja juste (verifie sur des matchs rejoues), le meme partout ; les situations restent affichees pour comprendre
    pr = int(round(max(20.0, min(92.0, p + dc + tot)))) if dc or tot else p
    out = {"p": p, "fav": fav, "pr": pr, "nv": 0 if pr >= 62 else (1 if pr >= 50 else 2), "cal": round(dc, 1), "n": mm.get("n", 0),
           "f": [[k, round(v, 1), N.get(k, 0)] for k, v in sorted(f, key=lambda z: -abs(z[1]))]}
    try: out["j"] = risque_joueurs(lg, r, M)
    except Exception as e: print("risques joueurs KO", lg, type(e).__name__, e)
    return out

# ---------------- PEPITES : le petit % qui a une vraie occasion ----------------
_pep_cache = {}
def pep_modele(lg):
    c = _pep_cache.get(lg)
    if c and time.time() - c[0] < 600: return c[1]
    M = {"n": 0, "Q": None, "t": {}}
    try: rows = DB.q("SELECT dom,tit,xg,oga,pw,pb,pa,pp,g,a,pid,k FROM ft_pj WHERE lg=? AND jou=1 ORDER BY date DESC LIMIT 20000", (lg,), "all") or []
    except Exception as e:
        print("pepites lecture KO", e); rows = []
    R = []
    for r in rows:
        c = _jl(r[11]) or {}
        R.append({"dom": r[0], "tit": r[1], "xg": r[2], "oga": r[3], "pw": r[4], "rep": c.get("rep"), "orep": c.get("orep"),
                  "p": (int(r[5] or 0), int(r[6] or 0), int(r[7] or 0)), "ok": ((r[8] or 0) > 0, (r[9] or 0) > 0, (r[8] or 0) + (r[9] or 0) > 0), "pid": str(r[10])})
    M["n"] = len(R)
    Q = Q_DEF
    if len(R) >= 300:
        Q = {k: (_qt([x[k] for x in R], 1 / 3.0), _qt([x[k] for x in R], 2 / 3.0)) for k in ("oga", "xg")}
        if any(v[0] is None for v in Q.values()): Q = Q_DEF
        M["Q"] = Q
    for x in R: x["f"] = _pep_facteurs(x, Q)
    for _nom, i, _c in PEP_T:
        a_, b_ = PEP_BANDE[i]; bas = [x for x in R if a_ <= x["p"][i] < b_]
        att = sum(x["p"][i] for x in bas) / 100.0; ok = sum(1 for x in bas if x["ok"][i])
        k_ = (ok + 20.0) / (att + 20.0) if bas else 1.0
        k_ = max(0.75, min(1.3, k_)); F = {}
        for key, prior in PEP_PRIOR.items():
            sub = [x for x in bas if key in x["f"]]
            if not sub: F[key] = prior; continue
            e_ = sum(x["p"][i] for x in sub) / 100.0 * k_; o_ = sum(1 for x in sub if x["ok"][i])
            lift = o_ / e_ if e_ else 1.0; w = len(sub) / (len(sub) + 150.0)
            F[key] = round(max(0.7, min(1.5, prior + (lift - prior) * w)), 3)
        hab = {}
        for x in bas:
            h = hab.setdefault(x["pid"], [0, 0.0, 0]); h[0] += 1 if x["ok"][i] else 0; h[1] += x["p"][i] / 100.0; h[2] += 1
        M["t"][i] = {"k": round(k_, 3), "F": F, "hab": {p_: h for p_, h in hab.items() if h[2] >= 3}, "n": len(bas)}
    _pep_cache[lg] = (time.time(), M)
    return M
def pepites(r, lg, appris=True):
    """Pour chaque equipe et chaque type (but, passe, decisif) : le petit % qui a la meilleure occasion.
    appris=False : seulement les a priori (pour les matchs recalcules, sans rien savoir de l'avenir)."""
    M = pep_modele(lg) if appris else {"Q": None, "t": {}}
    Q = M.get("Q") or Q_DEF; out = {}
    for cote in ("h", "a"):
        L = r.get("j" + cote) or []; c = _cx_j(r, cote)
        ctx = {"dom": 1 if cote == "h" else 0, "xg": r.get("xh" if cote == "h" else "xa"), "oga": _oga(r, cote), "rep": c["rep"], "orep": c["orep"],
               "pw": r.get("p1" if cote == "h" else "p2")}
        res = {}
        for nom, i, cc in PEP_T:
            T = M["t"].get(i) or {"k": 1.0, "F": PEP_PRIOR, "hab": {}}; a_, b_ = PEP_BANDE[i]
            if r.get("nc"): T = {"k": 1.0, "F": PEP_PRIOR, "hab": {}}
            ok_ = [p for p in L if p.get("id") and p.get(nom) is not None]
            top = {str(p["id"]) for p in sorted(ok_, key=lambda p: -p[nom])[:3]}
            best = None
            for p in ok_:
                v = p[nom]
                if str(p["id"]) in top or not (a_ <= v < b_): continue
                x = dict(ctx); x["tit"] = p.get("tit")
                keys = _pep_facteurs(x, Q); mc = 1.0; mj = 1.0
                for k in keys:
                    if k in ("tit", "inc"): mj *= T["F"].get(k, 1.0)
                    else: mc *= T["F"].get(k, 1.0)
                h = T["hab"].get(str(p["id"])); why = [k for k in sorted(keys, key=lambda k: -T["F"].get(k, 1.0)) if T["F"].get(k, 1.0) >= 1.03][:3]
                if h and h[1] > 0:
                    mh = max(0.85, min(1.35, 1 + (h[0] / h[1] - 1) * h[2] / (h[2] + 12.0))); mj *= mh
                    if mh >= 1.04: why.append("hab")
                m = max(0.6, min(1.8, mc)) * max(0.7, min(1.5, mj)); sc = v * m * T["k"]
                if r.get("nc"): m = (p.get("up") or [1.0, 1.0, 1.0])[i]; sc = v * m
                if best is None or sc > best[0]: best = (sc, m, p, why, h)
            if best and best[1] >= (1.15 if r.get("nc") else 1.08):
                sc, m, p, why, h = best; q = p[nom] if r.get("nc") else min(60.0, 2.0 * p[nom], sc)
                lab = [PEP_LAB[k] for k in why if k in PEP_LAB]
                if r.get("nc"): lab.insert(0, "%d\u00a0%% de chances de plus que dans un match ordinaire" % int(round(100 * (m - 1))))
                if "hab" in why and h: lab.append({"b": "marque souvent quand on ne l'attend pas", "a": "fait souvent la passe décisive quand on ne l'attend pas",
                                                   "p": "est souvent décisif quand on ne l'attend pas"}[cc] + " (%d fois sur %d)" % (h[0], h[2]))
                res[cc] = {"id": p["id"], "nom": p.get("nom"), "v": p[nom], "q": int(round(q)), "why": lab}
        if res: out[cote] = res
    return out or None

# ---------------- l'analyse complete (avec risques et pepites) ----------------
def analyse_complet(lg, m, compo=True, appris=True):
    r = analyse(lg, m, compo)
    key = ("anc", lg, m["eid"], index(lg)["ver"], id(r), _rq_ver.get(lg, 0) if appris else -1, appris)
    def go():
        x = dict(r)
        x["pep"] = safe(pepites, x, lg, appris)
        if appris: x["rq"] = safe(risque_match, lg, x)
        return x
    return _cache(key, go, maxn=2500)

# ---------------- enregistrement des pronostics ----------------
def _ligne_prev(lg, r, mode, res=None, bh=None, ba=None):
    return (lg, r["id"], r["date"], r["h"], r["a"], r["p1"], r["pn"], r["p2"], r["fav"], r["pf"], r["o25"], r["xh"], r["xa"], res, bh, ba, mode, None, _jz(r.get("cx")), int(time.time()))
def _res_joueurs(lg, eid):
    return {r[J_PID]: (r[J_G], r[J_A], 1 if r[J_MIN] > 0 else 0, r[J_MIN]) for r in E[lg].pm.get(eid) or ()}
def _lignes_pj(lg, r, mode, resj=None):
    rows = []; PEP = r.get("pep") or {}; now = int(time.time())
    for cote, tid, opp in (("h", r["h"], r["a"]), ("a", r["a"], r["h"])):
        cxj = _cx_j(r, cote); oga = _oga(r, cote); pw = r["p1"] if cote == "h" else r["p2"]; xg = r["xh"] if cote == "h" else r["xa"]
        pp = PEP.get(cote) or {}
        for p in r.get("j" + cote) or []:
            pep = sum(bit for c_, bit in (("b", 1), ("a", 2), ("p", 4)) if str((pp.get(c_) or {}).get("id")) == str(p["id"]))
            g = a = jou = mins = None
            if resj is not None: g, a, jou, mins = resj.get(p["id"], (0, 0, 0, 0))
            rows.append((lg, r["id"], p["id"], r["date"], (p.get("nom") or "")[:60], tid, opp, 1 if cote == "h" else 0, p.get("pos") or "", p.get("tit"), p.get("min"),
                         xg, oga, pw, p["but"], p["passe"], p["dec"], p["dbl"], g, a, jou, mins, pep or None, _jz(cxj), mode, now))
    return rows
PJ_COLS = "lg,eid,pid,date,nom,tid,opp,dom,pos,tit,mexp,xg,oga,pw,pb,pa,pp,p2,g,a,jou,mins,pep,k,mode,created"
PREV_COLS = "lg,eid,date,h,a,p1,pn,p2,fav,pf,o25,xh,xa,res,bh,ba,mode,k,cx,created"
_avant_sig = {}
SUIVI = {"t": 0.0, "recalc": 0, "avant": 0, "maj": 0, "reste": 0, "err": ""}
def suivi(maxi=300):
    """Garde les pronostics (avant match) et les recalculs honnetes, puis note les resultats."""
    total_recalc = 0; reste = 0; n_av = 0; n_maj = 0; nc = nc_ok()
    if nc and kv_get("vcalc") != NC_V:          # nouveau calcul : les % des matchs de la saison sont tous recalcules (avec ce qui etait connu avant chaque match)
        try:
            for t_ in ("ft_prev", "ft_pj"): DB.q("DELETE FROM " + t_ + " WHERE date>=?", (SAISON.get("deb") or saison_bornes()[0],))
            kv_set("vcalc", NC_V); _avant_sig.clear()
            for c_ in (_rq_cache, _pj_cache, _fb_cache, _pep_cache): c_.clear()
        except Exception as e: print("nouveau calcul foot : remise a zero KO", e)
    for lg in LG_IDS:
        L = E[lg]
        try:
            P = {str(e): (res, mode) for e, res, mode in DB.q("SELECT eid,res,mode FROM ft_prev WHERE lg=?", (lg,), "all") or []}
            J = {str(e): (int(n), int(att or 0)) for e, n, att in DB.q("SELECT eid,COUNT(*),SUM(CASE WHEN jou IS NULL THEN 1 ELSE 0 END) FROM ft_pj WHERE lg=? GROUP BY eid", (lg,), "all") or []}
        except Exception as e:
            SUIVI["err"] = str(e)[:150]; print("suivi lecture KO", lg, e); continue
        now = maintenant(); lim = jour_plus(aujourdhui(), 3)
        prev_av = []; pj_av = []; prev_rc = []; pj_rc = []; maj_prev = []; maj_pj = []
        M = list(L.m.values())
        for m in M:      # 1) a venir : pronostic d'avant match (mis a jour jusqu'au coup d'envoi)
            if m.get("st") != "pre": continue
            u = iso_utc(m.get("utc"))
            if not u or u <= now or m["date"] > lim: continue
            if (P.get(m["eid"]) or (None, None))[0] is not None: continue
            r = safe(analyse_complet, lg, m)
            if not r: continue
            sig = (r["p1"], r["pn"], r["p2"], tuple((p["id"], p["but"], p["passe"]) for p in (r.get("jh") or []) + (r.get("ja") or [])))
            if _avant_sig.get((lg, m["eid"])) == sig and m["eid"] in P: continue
            _avant_sig[(lg, m["eid"])] = sig
            prev_av.append(_ligne_prev(lg, r, "avant")); pj_av.append((m["eid"], _lignes_pj(lg, r, "avant")))
        fin = sorted((m for m in M if m.get("st") == "post" and (int(m.get("det") or 0) == 1 or int(m.get("det") or 0) <= -3) and m.get("bh") is not None),
                     key=lambda m: m["date"], reverse=not nc)
        for m in fin:    # 2) termines
            eid = m["eid"]; bh, ba = m["bh"], m["ba"]; res = "1" if bh > ba else ("N" if bh == ba else "2")
            p = P.get(eid)
            if p is None:
                if int(m.get("det") or 0) != 1: continue     # feuille de match illisible : pas de recalcul
                if total_recalc >= maxi: reste += 1; continue
                r = safe(analyse_complet, lg, m, False, False)
                if not r: continue
                prev_rc.append(_ligne_prev(lg, r, "recalc", res, bh, ba)); pj_rc.extend(_lignes_pj(lg, r, "recalc", _res_joueurs(lg, eid))); total_recalc += 1
            else:
                if p[0] is None: maj_prev.append((res, bh, ba, lg, eid))
                j = J.get(eid)
                if j and j[1] > 0 and int(m.get("det") or 0) == 1: maj_pj.append(eid)
        try:
            if prev_av:
                DB.many("INSERT INTO ft_prev(" + PREV_COLS + ") VALUES", prev_av,
                        "ON CONFLICT(lg,eid) DO UPDATE SET date=excluded.date,p1=excluded.p1,pn=excluded.pn,p2=excluded.p2,fav=excluded.fav,pf=excluded.pf,o25=excluded.o25,xh=excluded.xh,xa=excluded.xa,cx=excluded.cx,created=excluded.created WHERE ft_prev.res IS NULL")
                for eid, rows in pj_av:
                    DB.q("DELETE FROM ft_pj WHERE lg=? AND eid=? AND jou IS NULL", (lg, eid))
                    if rows: DB.many("INSERT INTO ft_pj(" + PJ_COLS + ") VALUES", rows, "ON CONFLICT DO NOTHING")
                n_av += len(prev_av)
            if prev_rc:
                DB.many("INSERT INTO ft_prev(" + PREV_COLS + ") VALUES", prev_rc, "ON CONFLICT DO NOTHING")
                if pj_rc: DB.many("INSERT INTO ft_pj(" + PJ_COLS + ") VALUES", pj_rc, "ON CONFLICT DO NOTHING")
            for x in maj_prev: DB.q("UPDATE ft_prev SET res=?,bh=?,ba=? WHERE lg=? AND eid=?", x)
            for eid in maj_pj:
                rj = _res_joueurs(lg, eid)
                for (pid,) in DB.q("SELECT pid FROM ft_pj WHERE lg=? AND eid=? AND jou IS NULL", (lg, eid), "all") or []:
                    g, a, jou, mins = rj.get(str(pid), (0, 0, 0, 0))
                    DB.q("UPDATE ft_pj SET g=?,a=?,jou=?,mins=? WHERE lg=? AND eid=? AND pid=?", (g, a, jou, mins, lg, eid, pid))
            n_maj += len(maj_prev) + len(maj_pj)
        except Exception as e:
            SUIVI["err"] = str(e)[:150]; print("suivi ecriture KO", lg, type(e).__name__, e)
        if prev_rc or maj_prev or maj_pj:
            _rq_cache.pop(lg, None); _pj_cache.pop(lg, None); _fb_cache.pop(lg, None); _pep_cache.pop(lg, None)
    SUIVI.update({"t": time.time(), "recalc": SUIVI["recalc"] + total_recalc, "avant": SUIVI["avant"] + n_av, "maj": SUIVI["maj"] + n_maj, "reste": reste})
    return total_recalc, reste

# ---------------- fiabilite des pronostics de match ----------------
TRANCHES = ((0, 45), (45, 55), (55, 65), (65, 101))
_fb_cache = {}
def fiabilite(lg):
    c = _fb_cache.get(lg)
    if c and time.time() - c[0] < 300: return c[1]
    try:
        rows = DB.q("SELECT p1,pn,p2,res,o25,bh,ba,mode FROM ft_prev WHERE lg=? AND res IS NOT NULL ORDER BY date DESC LIMIT 2000", (lg,), "all") or []
        att = DB.q("SELECT COUNT(*) FROM ft_prev WHERE lg=? AND res IS NULL", (lg,), "one")
    except Exception as e:
        print("fiabilite KO", e); return None
    L = []; top = 0; nuls = []; o25 = []; av = 0
    for p1, pn, p2, res, o, bh, ba, mode in rows:
        p1, pn, p2 = int(p1 or 0), int(pn or 0), int(p2 or 0)
        fav = "1" if p1 >= p2 else "2"; pf = max(p1, p2)
        L.append((pf, res == fav))
        best = max((p1, "1"), (pn, "N"), (p2, "2"))[1]
        if best == res: top += 1
        nuls.append((pn, res == "N"))
        if o is not None and bh is not None and ba is not None: o25.append((int(o), (bh + ba) >= 3))
        if mode == "avant": av += 1
    out = {"n": len(L), "attente": int((att or [0])[0] or 0), "avant": av, "recalc": len(L) - av}
    if not L:
        _fb_cache[lg] = (time.time(), out); return out
    out["ok"] = sum(1 for _p, b in L if b); out["taux"] = round(100.0 * out["ok"] / out["n"]); out["attendu"] = round(sum(p for p, _b in L) / len(L))
    out["top"] = round(100.0 * top / len(L))
    tr = []
    for a, b in TRANCHES:
        sub = [x for x in L if a <= x[0] < b]
        if len(sub) >= 5:
            tr.append({"a": a, "b": min(b, 100), "n": len(sub), "taux": round(100.0 * sum(1 for _p, ok_ in sub if ok_) / len(sub)), "attendu": round(sum(p for p, _o in sub) / len(sub))})
    out["tranches"] = tr
    out["nul"] = _bilan(nuls); out["nul"]["tr"] = []
    for a, b in ((0, 24), (24, 28), (28, 101)):
        d = _bilan([x for x in nuls if a <= x[0] < b])
        if d["n"] >= 10: d.update({"a": a, "b": min(b, 100)}); out["nul"]["tr"].append(d)
    out["o25"] = _bilan(o25); out["o25"]["tr"] = []
    for a, b in ((0, 45), (45, 55), (55, 65), (65, 101)):
        d = _bilan([x for x in o25 if a <= x[0] < b])
        if d["n"] >= 10: d.update({"a": a, "b": min(b, 100)}); out["o25"]["tr"].append(d)
    try:
        mm = risque_modele(lg)["m"]; out["fac"] = mm["S"]; out["b5"] = mm["bandes"]; out["nc"] = mm["nc"]
    except Exception as e: print("fiabilite facteurs KO", e)
    _fb_cache[lg] = (time.time(), out)
    return out

# ---------------- fiabilite des % joueurs ----------------
TYPES_J = (("b", "Buteur", 0, (15, 30)), ("a", "Passeur", 1, (10, 20)), ("p", "Décisif (but ou passe)", 2, (20, 40)), ("2", "Doublé (2 buts ou +)", 3, (4, 8)))
_pj_cache = {}
def fiab_joueurs(lg):
    c = _pj_cache.get(lg)
    if c and time.time() - c[0] < 600: return c[1]
    try:
        rows = DB.q("SELECT nom,tid,opp,date,dom,pos,tit,xg,oga,pw,pb,pa,pp,p2,g,a,pid,pep,k FROM ft_pj WHERE lg=? AND jou=1 ORDER BY date DESC LIMIT 30000", (lg,), "all") or []
        att = DB.q("SELECT COUNT(*) FROM ft_pj WHERE lg=? AND jou IS NULL", (lg,), "one")
    except Exception as e:
        print("fiabilite joueurs KO", e); return None
    EQ = E[lg].eq
    ab = lambda t: (EQ.get(str(t)) or {}).get("ab") or str(t)
    R = []
    for r in rows:
        g, a = int(r[14] or 0), int(r[15] or 0); c_ = _jl(r[18]) or {}
        R.append({"nom": r[0], "eq": ab(r[1]), "opp": ab(r[2]), "d": r[3], "dom": r[4], "pos": r[5], "tit": r[6], "xg": r[7], "oga": r[8], "pw": r[9],
                  "rep": c_.get("rep"), "orep": c_.get("orep"), "p": (int(r[10] or 0), int(r[11] or 0), int(r[12] or 0), int(r[13] or 0)),
                  "ok": (g > 0, a > 0, g + a > 0, g >= 2), "pid": r[16], "pep": int(r[17] or 0), "ck": _rq_cles_cx_j(c_), "eu": c_.get("eu")})
    out = {"n": len(R), "attente": int((att or [0])[0] or 0), "matchs": len(set((x["d"], x["eq"]) for x in R)) // 2, "types": {}}
    if not R:
        _pj_cache[lg] = (time.time(), out); return out
    Q = {k: (_qt([x[k] for x in R], 1 / 3.0), _qt([x[k] for x in R], 2 / 3.0)) for k in ("oga", "xg")}
    f1 = lambda v: ("%.1f" % v).replace(".", ",") if v is not None else "?"
    FACT = [("À domicile", lambda x: x["dom"] == 1), ("À l'extérieur", lambda x: x["dom"] == 0),
            ("Attaquant", lambda x: x["pos"] == "F"), ("Milieu", lambda x: x["pos"] == "M"), ("Défenseur", lambda x: x["pos"] == "D"),
            ("Titulaire probable", lambda x: x["tit"] == 1), ("Temps de jeu incertain", lambda x: x["tit"] == 0),
            ("Défense adverse perméable (%s buts encaissés/match ou plus)" % f1(Q["oga"][1]), lambda x: x["oga"] is not None and Q["oga"][1] is not None and x["oga"] >= Q["oga"][1]),
            ("Défense adverse solide (%s ou moins)" % f1(Q["oga"][0]), lambda x: x["oga"] is not None and Q["oga"][0] is not None and x["oga"] <= Q["oga"][0]),
            ("Match ouvert (%s buts attendus pour son équipe ou plus)" % f1(Q["xg"][1]), lambda x: x["xg"] is not None and Q["xg"][1] is not None and x["xg"] >= Q["xg"][1]),
            ("Match fermé (%s ou moins)" % f1(Q["xg"][0]), lambda x: x["xg"] is not None and Q["xg"][0] is not None and x["xg"] <= Q["xg"][0]),
            ("Adversaire fatigué (a joué 3 jours avant ou moins)", lambda x: x["orep"] == 1), ("Son équipe fatiguée (a joué 3 jours avant ou moins)", lambda x: x["rep"] == 1),
            ("Son équipe a joué la Coupe d'Europe en semaine", lambda x: bool(x["eu"])),
            ("Son équipe favorite (55 % ou plus)", lambda x: (x["pw"] or 0) >= 55), ("Son équipe outsider (25 % ou moins)", lambda x: x["pw"] is not None and x["pw"] <= 25),
            ("Son équipe a une des meilleures attaques", lambda x: "attfort" in x["ck"]), ("Son équipe a une des attaques les plus faibles", lambda x: "attfaible" in x["ck"]),
            ("Adversaire bien mieux classé", lambda x: "advmieux" in x["ck"]), ("Adversaire bien moins bien classé", lambda x: "advmoins" in x["ck"]),
            ("L'adversaire joue le maintien", lambda x: "advmaint" in x["ck"]), ("L'adversaire n'a plus grand-chose à jouer", lambda x: "advventre" in x["ck"]),
            ("Son équipe en forme (5 derniers matchs)", lambda x: "forme" in x["ck"]), ("Son équipe en difficulté (5 derniers matchs)", lambda x: "mal" in x["ck"])]
    for t, nom_t, i, (lo, hi) in TYPES_J:
        T = {"nom": nom_t, "lo": lo, "hi": hi, "tout": _bilan([(x["p"][i], x["ok"][i]) for x in R]), "cats": [], "tranches": [], "surprises": [], "rates": [], "facteurs": [], "habitues": []}
        if i < 3:
            bit = (1, 2, 4)[i]; pl = [x for x in R if x["pep"] & bit]
            T["pep"] = _bilan([(x["p"][i], x["ok"][i]) for x in pl])
            T["pep"]["der"] = [{"n": x["nom"], "eq": x["eq"], "opp": x["opp"], "v": x["p"][i], "ok": x["ok"][i], "d": x["d"], "pid": x["pid"]} for x in pl[:8]]
        for k, lab, a_, b_ in (("faible", "Faible", 0, lo), ("moyen", "Moyen", lo, hi), ("eleve", "Élevé", hi, 101)):
            d = _bilan([(x["p"][i], x["ok"][i]) for x in R if a_ <= x["p"][i] < b_]); d.update({"k": k, "lab": lab, "a": a_, "b": min(b_, 100)}); T["cats"].append(d)
        pas = 10 if i < 3 else 3
        for a_ in range(0, pas * 6, pas):
            b_ = a_ + pas if a_ < pas * 5 else 101
            d = _bilan([(x["p"][i], x["ok"][i]) for x in R if a_ <= x["p"][i] < b_])
            if d["n"] >= 10: d.update({"a": a_, "b": min(b_, 100)}); T["tranches"].append(d)
        bas = [x for x in R if x["p"][i] < lo]
        T["surprises"] = [{"n": x["nom"], "eq": x["eq"], "opp": x["opp"], "dom": x["dom"], "v": x["p"][i], "d": x["d"], "pid": x["pid"]}
                          for x in sorted([x for x in bas if x["ok"][i]], key=lambda x: (x["d"], -x["p"][i]), reverse=True)[:15]]
        T["rates"] = [{"n": x["nom"], "eq": x["eq"], "opp": x["opp"], "dom": x["dom"], "v": x["p"][i], "d": x["d"], "pid": x["pid"]}
                      for x in sorted([x for x in R if x["p"][i] >= hi and not x["ok"][i]], key=lambda x: (x["d"], x["p"][i]), reverse=True)[:10]]
        if bas:
            gb = _bilan([(x["p"][i], x["ok"][i]) for x in bas]); k_ = (gb["reel"] / gb["att"]) if gb.get("att") and gb.get("reel") else 1.0
            for lab, f in FACT:
                sub = [(x["p"][i], x["ok"][i]) for x in bas if f(x)]
                if len(sub) < 20: continue
                d = _bilan(sub); d["lab"] = lab
                pa_ = [min(.95, p / 100.0 * k_) for p, _o in sub]; att2 = 100.0 * sum(pa_) / len(sub)
                se = 100.0 * math.sqrt(sum(q * (1 - q) for q in pa_)) / len(sub)
                z = (d["reel"] - att2) / se if se else 0
                d["lift"] = round(d["reel"] / att2, 2) if att2 else None
                d["sig"] = "" if len(sub) < 30 else ("plus" if z >= 2 else ("moins" if z <= -2 else ""))
                T["facteurs"].append(d)
            T["facteurs"].sort(key=lambda d: -(d.get("lift") or 0))
            par = {}
            for x in bas: par.setdefault(x["pid"], []).append(x)
            hab = []
            for pid, L_ in par.items():
                ok_ = sum(1 for x in L_ if x["ok"][i])
                if len(L_) >= 3 and ok_ >= 2:
                    attendu = sum(x["p"][i] for x in L_) / 100.0
                    hab.append({"n": L_[0]["nom"], "eq": L_[0]["eq"], "pid": pid, "fois": ok_, "sur": len(L_), "att": round(100 * attendu / len(L_)), "reel": round(100.0 * ok_ / len(L_)), "ratio": round(ok_ / attendu, 2) if attendu else None})
            T["habitues"] = sorted(hab, key=lambda h: (-(h["ratio"] or 0), -h["fois"]))[:6]
        if i < 3:
            try:
                MJ = risque_modele(lg)["j"]; T["rq"] = MJ["t"][i]["S"]; T["rqn"] = MJ.get("nc", 0)
            except Exception as e: print("fiabilite joueurs facteurs KO", e)
        out["types"][t] = T
    _pj_cache[lg] = (time.time(), out)
    return out

# ===================== COMPTES (mots de passe chiffres, sessions) =====================
def pw_hash(p):
    salt = secrets.token_bytes(16)
    return "pbkdf2$%d$%s$%s" % (PW_ITER, salt.hex(), hashlib.pbkdf2_hmac("sha256", p.encode("utf-8"), salt, PW_ITER).hex())
def pw_ok(p, stored):
    try:
        _, it, salt, h = stored.split("$")
        return hmac.compare_digest(hashlib.pbkdf2_hmac("sha256", p.encode("utf-8"), bytes.fromhex(salt), int(it)).hex(), h)
    except Exception:
        return False
_DUMMY = pw_hash("pas-un-vrai-compte")
def tok_h(t): return hashlib.sha256(t.encode("utf-8")).hexdigest()
def device_of(ua):
    u = (ua or "").lower()
    os_ = "Android" if "android" in u else "iPhone" if "iphone" in u else "iPad" if "ipad" in u else "Windows" if "windows" in u else "Mac" if ("macintosh" in u or "mac os" in u) else "Linux" if "linux" in u else "Autre"
    br = "Samsung Internet" if "samsungbrowser" in u else "Edge" if "edg/" in u else "Opera" if "opr/" in u else "Firefox" if "firefox" in u else "Chrome" if ("chrome" in u or "crios" in u) else "Safari" if "safari" in u else "Autre"
    return os_ + " · " + br
# limites anti-abus (en memoire seulement, rien n'est enregistre)
_rl = {}; _rll = threading.Lock()
def rl_count(k, win):
    now = time.time()
    with _rll:
        l = [t for t in _rl.get(k, []) if now - t < win]; _rl[k] = l; return len(l)
def rl_add(k):
    now = time.time()
    with _rll:
        _rl.setdefault(k, []).append(now)
        if len(_rl) > 5000:
            for kk in [kk for kk, l in _rl.items() if not l or now - l[-1] > 3600]: _rl.pop(kk, None)
def rl_clear(k):
    with _rll: _rl.pop(k, None)
def client_ip(h):
    xf = (h.headers.get("X-Forwarded-For") or "").split(",")[0].strip()
    return xf or h.client_address[0]
def new_session(uid):
    t = secrets.token_urlsafe(32); now = int(time.time())
    DB.q("INSERT INTO ft_sessions(token,user_id,created,expires) VALUES(?,?,?,?)", (tok_h(t), uid, now, now + SESS_DAYS * 86400))
    if random.random() < 0.05: DB.q("DELETE FROM ft_sessions WHERE expires<?", (now,))
    return t
def user_from_tok(t):
    if not t or len(t) > 100: return None
    r = DB.q("SELECT u.id,u.uname,u.uname_lc FROM ft_sessions s JOIN ft_users u ON u.id=s.user_id WHERE s.token=? AND s.expires>?", (tok_h(t), int(time.time())), "one")
    return {"id": r[0], "name": r[1], "lc": r[2]} if r else None
def is_admin(u): return bool(u) and ADMIN_USER != "" and u["lc"] == ADMIN_USER
_seen = {}; _seenl = threading.Lock()
def touch_tok(t):
    now = time.time(); k = tok_h(t)
    with _seenl:
        if now - _seen.get(k, 0) < 120: return
        _seen[k] = now
    def go():
        try: DB.q("UPDATE ft_users SET last_seen=? WHERE id=(SELECT user_id FROM ft_sessions WHERE token=? AND expires>?)", (int(now), k, int(now)))
        except Exception: pass
    threading.Thread(target=go, daemon=True).start()
def count_visit():
    try: DB.q("INSERT INTO ft_visits(day,n) VALUES(?,1) ON CONFLICT(day) DO UPDATE SET n=ft_visits.n+1", (aujourdhui(),))
    except Exception: pass

# ===================== CE QUE LA PAGE AFFICHE =====================
def eq_pub(lg, tids=None):
    EQ = E[lg].eq
    if tids is None: tids = list(index(lg)["teams"]) or list(EQ)       # les equipes de cette saison
    return {t: {k: EQ[t].get(k) for k in ("ab", "nom", "court", "logo", "coul")} for t in tids if t in EQ}
def eq_multi(tids, lgs=None):
    """Noms et logos d'equipes de n'importe quelle competition."""
    out = {}
    for t in tids:
        if not t: continue
        for x in (lgs or []) + LG_IDS:
            e = E[x].eq.get(t)
            if e: out[t] = {k: e.get(k) for k in ("ab", "nom", "court", "logo", "coul")}; break
        if t not in out and FONDM["eq"].get(t):                 # adversaire d'un championnat etranger
            out[t] = dict(FONDM["eq"][t])
    return out
def _res(m):
    if m.get("bh") is None or m.get("ba") is None: return None
    return "1" if m["bh"] > m["ba"] else ("N" if m["bh"] == m["ba"] else "2")
def _tous(lg, tid, D=None, fin=True):
    """Les matchs d'un club dans TOUTES ses competitions (termines si fin), avec la competition de chacun."""
    out = []
    for x in dict.fromkeys([lg] + comps_de(tid)):
        if fin: out.extend((m, x) for m in index(x)["eq"].get(tid, []) if D is None or m["date"] < D)
        else: out.extend((m, x) for m in E[x].m.values() if tid in (m["h"], m["a"]) and m.get("st") == "pre")
    if fin:                                                     # club etranger : les resultats de son championnat
        out.extend((m, c) for m, c in fond_index()["eq"].get(tid, []) if D is None or m["date"] < D)
    out.sort(key=lambda z: (z[0]["date"], z[0].get("utc") or ""))
    return out
def _ligne_res(m, x, tid):
    dom = m["h"] == tid; gf, ga = (m["bh"], m["ba"]) if dom else (m["ba"], m["bh"])
    d = {"d": m["date"], "o": m["a"] if dom else m["h"], "dom": 1 if dom else 0, "s": "%d-%d" % (gf, ga), "r": "V" if gf > ga else ("N" if gf == ga else "D"), "id": m["eid"], "lg": x}
    if est_eu(x): d["ph"] = phase_lab(x, m)
    elif est_fond(x): d["fd"] = 1
    if m.get("tab"): d["tab"] = m["tab"]
    return d
def _f5(lg, tid, D):
    """Forme : les 5 derniers matchs, toutes competitions (chacun avec sa competition)."""
    return [_ligne_res(m, x, tid) for m, x in _tous(lg, tid, D)[-5:]]
def carte(lg, m, n_j=5):
    """Un match pour la page : score, 1 N 2, buts attendus, risques, buteurs probables."""
    c = {"id": m["eid"], "lg": lg, "d": m["date"], "u": m.get("utc"), "hr": heure_paris(iso_utc(m.get("utc"))), "st": m.get("st"), "clk": m.get("clk") or "",
         "bh": m.get("bh"), "ba": m.get("ba"), "h": m["h"], "a": m["a"]}
    if est_eu(lg): c["ph"] = phase_lab(lg, m)
    if m.get("ap"): c["ap"] = 1
    if m.get("tab"): c["tab"] = m["tab"]
    if m.get("qw"): c["qw"] = m["qw"]
    if m.get("st") in ("in", "post"):
        c["ev"] = [{k: e.get(k) for k in ("k", "m", "t", "n", "p", "ap", "an") if e.get(k)} for e in evs(m) if e.get("k") in ("but", "pen", "csc", "rouge")][:16]
    if m.get("st") == "rep": return c
    r = safe(analyse_complet, lg, m)
    if not r: return c
    c.update({"p": [r["p1"], r["pn"], r["p2"]], "o25": r["o25"], "btts": r["btts"], "x": [r["xh"], r["xa"]], "sc": r["sc"], "fav": r["fav"], "pf": r["pf"], "pep": r.get("pep")})
    if r.get("qual"): c["qual"] = r["qual"]
    q = r.get("rq")
    if q: c["rq"] = {"p": q["p"], "pr": q["pr"], "nv": q["nv"], "f": q["f"][:5], "n": q["n"]}
    for cote in ("h", "a"):
        c["j" + cote] = [{k: p[k] for k in ("id", "nom", "pos", "but", "passe", "dec", "dbl", "tit", "off", "min", "f5", "ts") if k in p} for p in (r.get("j" + cote) or [])[:n_j]]
    c["off"] = 1 if ((r.get("ch") or {}).get("off") and (r.get("ca") or {}).get("off")) else 0
    c["nab"] = [len(r.get("absh") or []), len(r.get("absa") or [])]
    cx = r.get("cx") or {}
    c["rk"] = [(cx.get("h") or {}).get("rk"), (cx.get("a") or {}).get("rk")]
    c["enj"] = [(cx.get("h") or {}).get("enj"), (cx.get("a") or {}).get("enj")]
    if m.get("st") == "post":
        res = _res(m)
        if res: c["res"] = res; c["ok"] = 1 if res == r["fav"] else 0
    return c
def jours_ligue(lg): return sorted({m["date"] for m in E[lg].m.values() if m.get("st") != "rep"})
def sync_pub(lg):
    s = E[lg].sync
    # deja en base (redemarrage) : le site est utilisable tout de suite, pas de bandeau "chargement 0 %"
    return {"init": bool(s.get("init") or len(E[lg].m) >= 30), "etat": s.get("etat"), "pc": int(100 * s["fait"] / s["total"]) if s.get("total") else 0, "n": len(E[lg].m),
            "det": sum(1 for m in E[lg].m.values() if int(m.get("det") or 0) == 1)}
def _bucket(ms): return int(time.time() // 25) if any(m.get("st") == "in" for m in ms) else 0
TOURS_CN = ("t6", "t7", "t8", "r64", "r32", "r16", "qf", "sf", "f")
TOUR_NOM = {"t6": "6e tour", "t7": "7e tour", "t8": "8e tour", "r64": "32es de finale", "r32": "16es de finale", "r16": "8es de finale",
            "qf": "Quarts de finale", "sf": "Demi-finales", "f": "Finale"}
TOUR_ELIM = {"t6": "au 6e tour", "t7": "au 7e tour", "t8": "au 8e tour", "r64": "en 32es", "r32": "en 16es", "r16": "en 8es", "qf": "en quarts", "sf": "en demies"}
TOUR_QUAL = {"t6": "pour le 7e tour", "t7": "pour le 8e tour", "t8": "pour les 32es", "r64": "pour les 16es", "r32": "pour les 8es", "r16": "pour les quarts",
             "qf": "pour les demies", "sf": "pour la finale"}
def vainqueur(m):
    """Le club qualifie d'un match de coupe termine (tirs au but compris), ou None."""
    if m.get("st") != "post": return None
    if m.get("qw") in (m.get("h"), m.get("a")): return m["qw"]
    bh, ba = m.get("bh"), m.get("ba")
    if bh is None or ba is None: return None
    if bh != ba: return m["h"] if bh > ba else m["a"]
    t = m.get("tab") or []
    if len(t) == 2 and t[0] != t[1]: return m["h"] if t[0] > t[1] else m["a"]
    return None
def tableau_cn(lg):
    """Coupe de France : chaque tour (matchs, qualifies) et ou en est chaque club (en course, qualifie, elimine)."""
    L = E[lg]
    def go():
        par = {}
        for m in list(L.m.values()):
            if m.get("st") != "rep": par.setdefault(phase_de(lg, m), []).append(m)
        ordre = [p for p in TOURS_CN if p in par] + sorted(p for p in par if p not in TOURS_CN)
        tours = []; etat = {}
        for i, p in enumerate(ordre):
            M = sorted(par[p], key=lambda m: (m.get("utc") or "", m["eid"]))
            lab = TOUR_NOM.get(p) or next((m.get("phl") for m in M if m.get("phl")), "") or "Phase finale"
            rows = []
            for m in M:
                w = vainqueur(m)
                r = {"id": m["eid"], "d": m["date"], "hr": heure_paris(iso_utc(m.get("utc"))), "st": m.get("st"), "h": m["h"], "a": m["a"], "bh": m.get("bh"), "ba": m.get("ba")}
                if m.get("tab"): r["tab"] = m["tab"]
                if m.get("ap"): r["ap"] = 1
                if w: r["w"] = w
                rows.append(r)
                for tid in (m["h"], m["a"]):
                    o = etat.get(tid)
                    if o is None or i >= o[0]: etat[tid] = (i, p, m.get("st"), w)
            tours.append({"p": p, "lab": lab, "m": rows, "nf": sum(1 for r in rows if r["st"] == "post"), "n": len(rows)})
        rows = []
        for tid, (i, p, st, w) in etat.items():
            if w and w != tid: z, zl, k = "elim", ("Finaliste" if p == "f" else "Éliminé " + TOUR_ELIM.get(p, "")).strip(), 0
            elif w == tid: z, zl, k = ("win", "Vainqueur de la Coupe de France", 3) if p == "f" else ("qual", "Qualifié " + TOUR_QUAL.get(p, "pour le tour suivant"), 2)
            elif st == "post": z, zl, k = "enc", "En course", 1          # termine mais qualifie inconnu
            else: z, zl, k = "enc", "En course : " + (TOUR_NOM.get(p) or "prochain tour").lower(), 1
            rows.append({"t": tid, "z": z, "zl": zl, "k": k, "i": i, "rk": 0, "pts": 0, "mj": 0, "v": 0, "n": 0, "d": 0, "bp": 0, "bc": 0, "f5": "", "enj": None})
        rows.sort(key=lambda x: (-(x["i"] + (1 if x["k"] >= 1 else 0)), -x["k"], (L.eq.get(x["t"]) or {}).get("nom", "")))
        for j, x in enumerate(rows): x["rk"] = j + 1
        return {"rows": rows, "src": "nous", "zones": [], "tours": tours[::-1], "cn": 1}
    return _cache(("tabcn", lg, L.ver), go, maxn=2500)
def parcours_cn(lg, tid):
    """(code, texte) : ou en est un club en Coupe de France."""
    for x in (tableau_cn(lg) or {}).get("rows") or []:
        if x["t"] == tid: return x["z"], x["zl"]
    return "", ""
def classement(lg):
    if est_cn(lg): return tableau_cn(lg)
    D = jour_plus(aujourdhui(), 1); T = table_asof(lg, D); C = ctx_asof(lg, D); off = E[lg].cl or {}
    n_off = sum(int(x.get("mj") or 0) for x in off.values()); n_nous = sum(t["mj"] for t in T.values())
    src = "espn" if off and n_off >= n_nous and len(off) >= len(T) - 2 else "nous"
    rows = []
    for tid, t in T.items():
        o = off.get(tid) if src == "espn" else None
        x = {"t": tid, "rk": (o or {}).get("rk") or t["rk"], "pts": (o or t)["pts"], "mj": (o or t)["mj"], "v": (o or t)["v"], "n": (o or t)["n"], "d": (o or t)["d"],
             "bp": (o or t)["bp"], "bc": (o or t)["bc"], "f5": "".join(t["res"][-5:]), "enj": (C.get(tid) or {}).get("enj")}
        x["z"], x["zl"] = zone_de(lg, x["rk"], (o or {}).get("note", ""))
        rows.append(x)
    rows.sort(key=lambda x: x["rk"])
    zones = []
    for a, b, code, lab in LIGUES[lg]["zones"]: zones.append([code, lab])
    return {"rows": rows, "src": src, "zones": zones}
def data_ligue(lg, d=None):
    L = E[lg]; J = jours_ligue(lg); today = aujourdhui()
    if not d or d not in J:
        d = next((x for x in J if x >= today), J[-1] if J else today)
    M = sorted([m for m in L.m.values() if m["date"] == d], key=lambda m: (m.get("utc") or "", m["eid"]))
    key = ("data", lg, d, vk(lg), _rq_ver.get(lg, 0), _bucket(M), len(L.eq), L.cl is not None)
    def go():
        i = J.index(d) if d in J else -1
        return {"ok": True, "lg": lg, "eu": est_eu(lg), "d": d, "dl": jour_long(d), "auj": d == today,
                "prev": J[i - 1] if i > 0 else None, "next": J[i + 1] if 0 <= i < len(J) - 1 else None,
                "m": [carte(lg, m) for m in M], "eq": eq_pub(lg), "cl": safe(classement, lg), "sync": sync_pub(lg), "t": int(time.time())}
    return _marque(*_cache_v(("data", lg, d), key, go))
def avenir(lg): return avenir_v(lg)[0]
def avenir_v(lg):
    """(les matchs a venir, 1 si c'est la version d'avant)"""
    L = E[lg]; today = aujourdhui(); J = jours_ligue(lg)
    d0 = next((x for x in J if x >= today), None)
    if not d0: return [], 0
    fin = jour_plus(today, 12)
    M = sorted([m for m in L.m.values() if d0 < m["date"] <= fin and m.get("st") == "pre"], key=lambda m: (m["date"], m.get("utc") or ""))
    key = ("avenir", lg, today, vk(lg), _rq_ver.get(lg, 0))
    def go():
        out = []
        for m in M:
            if not out or out[-1]["d"] != m["date"]: out.append({"d": m["date"], "dl": jour_long(m["date"]), "m": []})
            out[-1]["m"].append(carte(lg, m, 4))
        return out
    return _cache_v(("avenir", lg), key, go)
def _vers(): return tuple(E[lg].ver for lg in LG_IDS) + tuple(_rq_ver.get(lg, 0) for lg in LG_IDS)
def _acc_fen():
    """Les matchs des prochains jours, toutes competitions (aujourd'hui et demain, ou 4 jours s'il y en a peu)."""
    today = aujourdhui(); fin = jour_plus(today, 1); tout = []
    for lg in LG_IDS:
        for m in E[lg].m.values():
            if m.get("st") != "rep" and today <= m["date"] <= fin: tout.append((lg, m))
    if sum(1 for _lg, m in tout if m.get("st") == "pre") < 6:
        fin = jour_plus(today, 4); tout = [(lg, m) for lg in LG_IDS for m in E[lg].m.values() if m.get("st") != "rep" and today <= m["date"] <= fin]
    tout.sort(key=lambda x: (x[1].get("utc") or "", LG_IDS.index(x[0])))
    return today, fin, tout
def _acc_commun():
    prochain = {}
    for lg in LG_IDS:
        J = [x for x in jours_ligue(lg) if x >= aujourdhui()]
        prochain[lg] = J[0] if J else None
    fb = {}
    for lg in LG_IDS:
        f = _fb_cache.get(lg)
        if f and f[1] and f[1].get("n"): fb[lg] = {"n": f[1]["n"], "taux": f[1].get("taux"), "attendu": f[1].get("attendu")}
    return {"next": prochain, "fb": fb, "sync": {lg: sync_pub(lg) for lg in LG_IDS}}
def accueil_lg(lg):
    """Tableau de bord d'UNE competition : sa prochaine journee (au moins 6 matchs a venir, 3 semaines au plus),
    ses derniers resultats, et le nombre de matchs des autres competitions (tuiles du bas)."""
    L = E[lg]; today = aujourdhui()
    vus = [m for m in L.m.values() if m.get("st") != "rep"]
    pre = sorted([m for m in vus if m["date"] >= today and m.get("st") == "pre"], key=lambda m: m.get("utc") or "")
    fin = jour_plus(today, 1)
    if pre and sum(1 for m in pre if m["date"] <= fin) < 6:
        fin = max(fin, min(pre[min(len(pre), 10) - 1]["date"], jour_plus(today, 21)))
    fen = sorted([m for m in vus if today <= m["date"] <= fin], key=lambda m: m.get("utc") or "")
    res = sorted([m for m in vus if m.get("st") == "post" and jour_plus(today, -30) <= m["date"] <= today], key=lambda m: m.get("utc") or "", reverse=True)[:6]
    _t, fin_g, tout = _acc_fen()
    key = ("accl", lg, today, fin, fin_g, _vers(), _bucket(fen + [m for _l, m in tout]))
    def go():
        cartes = [carte(lg, m, 4) for m in fen]
        rs = [dict({"id": m["eid"], "lg": lg, "d": m["date"], "st": "post", "bh": m.get("bh"), "ba": m.get("ba"), "h": m["h"], "a": m["a"]}, **({"tab": m["tab"]} if m.get("tab") else {})) for m in res]
        eqs = {}
        for c in cartes + rs:
            for t in (c["h"], c["a"]): eqs[t] = (L.eq.get(t) or {})
        cnt = {}
        for l2, m in tout:
            x = cnt.setdefault(l2, [0, 0]); x[0] += 1; x[1] += 1 if m.get("st") == "in" else 0
        return dict(_acc_commun(), lg=lg, m=cartes, res=rs, cnt=cnt, fin=fin, dl=jour_long(today), t=int(time.time()),
                    eq={t: {k: v.get(k) for k in ("ab", "nom", "court", "logo", "coul")} for t, v in eqs.items()})
    return _marque(*_cache_v(("accl", lg), key, go))
def accueil(lg=None):
    """Tableau de bord : les matchs des prochains jours dans toutes les competitions (ou dans une seule : lg)."""
    if lg in E: return accueil_lg(lg)
    today, fin, tout = _acc_fen()
    key = ("acc", today, fin, _vers(), _bucket([m for _l, m in tout]))
    def go():
        cartes = [carte(lg, m, 4) for lg, m in tout]
        eqs = {}
        for c in cartes:
            for t in (c["h"], c["a"]): eqs[t] = (E[c["lg"]].eq.get(t) or {})
        return dict(_acc_commun(), m=cartes, fin=fin, dl=jour_long(today), t=int(time.time()),
                    eq={t: {k: v.get(k) for k in ("ab", "nom", "court", "logo", "coul")} for t, v in eqs.items()})
    return _marque(*_cache_v(("acc",), key, go))
LIVE_GARDE = 2.0       # /live.json recalcule au plus toutes les 2 s (partage entre tous les visiteurs)
_LVC = {"t": 0.0, "d": None}
_lk_lvc = threading.Lock()
def live():
    """Les matchs du moment, avec une version : si la page l'a deja, on ne renvoie presque rien."""
    if _LVC["d"] is not None and time.time() - _LVC["t"] < LIVE_GARDE: return _LVC["d"]
    with _lk_lvc:
        if _LVC["d"] is not None and time.time() - _LVC["t"] < LIVE_GARDE: return _LVC["d"]
        d = _live_calc()
        d["v"] = hashlib.md5(json.dumps({"m": d.get("m"), "eq": d.get("eq")}, sort_keys=True, ensure_ascii=True, default=str).encode("utf-8")).hexdigest()[:12]
        _LVC.update(t=time.time(), d=d)
        return d
def _live_calc():
    now = maintenant(); out = []; eqs = {}
    for lg in LG_IDS:
        for m in E[lg].m.values():
            u = iso_utc(m.get("utc"))
            if not u: continue
            dt = (u - now).total_seconds()
            if m.get("st") == "in" or (m.get("st") == "post" and -6 * 3600 < dt <= 0) or (m.get("st") == "pre" and -1800 < dt < 3 * 3600):
                c = {"id": m["eid"], "lg": lg, "u": m.get("utc"), "hr": heure_paris(u), "st": m.get("st"), "clk": m.get("clk") or "", "bh": m.get("bh"), "ba": m.get("ba"), "h": m["h"], "a": m["a"]}
                if est_eu(lg): c["ph"] = phase_lab(lg, m)
                if m.get("ap"): c["ap"] = 1
                if m.get("tab"): c["tab"] = m["tab"]
                c["ev"] = [{k: e.get(k) for k in ("k", "m", "t", "n", "p", "ap", "an") if e.get(k)} for e in evs(m) if e.get("k") in ("but", "pen", "csc", "rouge")][:16]
                s = m.get("stats") or {}
                if s.get(m["h"]) and s.get(m["a"]): c["sx"] = [s[m["h"]], s[m["a"]]]
                if m.get("st") != "post" or dt > -3 * 3600:
                    r = safe(analyse_complet, lg, m)
                    if r:
                        c.update({"p": [r["p1"], r["pn"], r["p2"]], "x": [r["xh"], r["xa"]], "fav": r["fav"]})
                out.append(c)
                for t in (m["h"], m["a"]): eqs[t] = E[lg].eq.get(t) or {}
    out.sort(key=lambda c: (0 if c["st"] == "in" else (1 if c["st"] == "pre" else 2), c["u"] or ""))
    return {"ok": True, "m": out, "eq": {t: {k: v.get(k) for k in ("ab", "nom", "court", "logo")} for t, v in eqs.items()}, "t": int(time.time())}
def detail(lg, eid):
    """Tout sur un match (fiche complete)."""
    L = E[lg]; m = L.m.get(eid)
    if not m: return None
    key = ("det", lg, eid, vk(lg), _rq_ver.get(lg, 0), int(time.time() // 25) if m.get("st") == "in" else 0, _jz(sorted((m.get("xi") or {}).keys())))
    def go():
        c = carte(lg, m, 18)
        r = safe(analyse_complet, lg, m) or {}
        for k in ("ch", "ca", "absh", "absa", "rh", "ra", "lch", "lca", "euh", "eua", "n_j", "cx"):
            if r.get(k) is not None: c[k] = r[k]
        c["ven"] = m.get("ven") or r.get("ven") or ""
        q = r.get("rq")
        if q: c["rq"] = q
        if m.get("stats"): c["stats"] = m["stats"]
        if m.get("evd"): c["evd"] = m["evd"]
        c["f5h"] = _f5(lg, m["h"], m["date"]); c["f5a"] = _f5(lg, m["a"], m["date"])
        c["h2h"] = [{"d": x["date"], "h": x["h"], "a": x["a"], "bh": x["bh"], "ba": x["ba"], "id": x["eid"], "lg": l_}
                    for x, l_ in _tous(lg, m["h"]) if {x["h"], x["a"]} == {m["h"], m["a"]} and x["eid"] != eid][-4:]
        C = ctx_asof(lg, m["date"])
        for cote, tid in (("h", m["h"]), ("a", m["a"])):
            x = C.get(tid) or {}
            c["k" + cote] = {k: x.get(k) for k in ("rk", "pts", "mj", "enj", "ect", "ece", "ecr", "ar", "dr", "fo", "f5", "bpm", "bcm", "n") if x.get(k) is not None}
        c["eq"] = eq_multi([m["h"], m["a"]] + [x["o"] for x in c["f5h"] + c["f5a"]], [lg])
        try:
            row = DB.q("SELECT p1,pn,p2,mode FROM ft_prev WHERE lg=? AND eid=?", (lg, eid), "one")
            if row and row[3] == "avant": c["avant"] = [int(row[0] or 0), int(row[1] or 0), int(row[2] or 0)]
        except Exception: pass
        return c
    return _cache(key, go, maxn=2500)
def _stats(rows, tid=None):
    S = {"mj": 0, "tit": 0, "min": 0, "g": 0, "a": 0, "sh": 0, "sot": 0, "yc": 0, "rc": 0}
    for r in rows:
        if tid is not None and r[J_TID] != tid: continue
        if r[J_MIN] > 0: S["mj"] += 1
        S["tit"] += r[J_ST]; S["min"] += r[J_MIN]; S["g"] += r[J_G]; S["a"] += r[J_A]; S["sh"] += r[J_SH]; S["sot"] += r[J_SOT]; S["yc"] += r[J_YC]; S["rc"] += r[J_RC]
    return S
def equipe(lg, tid):
    L = E[lg]
    if tid not in index(lg)["teams"] and tid not in L.eq: return None
    D = jour_plus(aujourdhui(), 1)
    def go():
        T = table_asof(lg, D); C = ctx_asof(lg, D); R = ratings_asof(lg, D)
        t = T.get(tid) or _t0(); c = C.get(tid) or {}
        der = [_ligne_res(m, x, tid) for m, x in _tous(lg, tid)[-12:][::-1]]          # toutes competitions
        nxt = _tous(lg, tid, fin=False)[:5]
        prochains = []
        for m, x in nxt:
            r = safe(analyse_complet, x, m) or {}; dom = m["h"] == tid
            prochains.append({"d": m["date"], "dl": jour_long(m["date"]), "hr": heure_paris(iso_utc(m.get("utc"))), "o": m["a"] if dom else m["h"], "dom": 1 if dom else 0, "id": m["eid"],
                              "p": [r.get("p1"), r.get("pn"), r.get("p2")] if r else None, "lg": x, "ph": phase_lab(x, m)})
        eff = effectif(lg, tid, D); I = index(lg)
        J = []
        for pid, S in eff["j"].items():
            if est_eu(lg):                                     # Coupe d'Europe : ses stats dans CETTE coupe
                S2 = _stats(I["j"].get(pid, ()), tid)
                if not S2["mj"]: continue
                S = dict(S, **S2)
            J.append({"id": pid, "nom": S["nom"], "pos": S["pos"], "mj": S["mj"], "min": S["min"], "g": S["g"], "a": S["a"], "sot": S["sot"], "yc": S["yc"], "rc": S["rc"], "ab": S["flag"]})
        J.sort(key=lambda x: (-(x["g"] + 0.5 * x["a"]), -x["min"]))
        comps = []
        f = fond_de(tid) if not dom_de(tid) else None
        if f:
            Tf = table_fond(f, D).get(tid) or {}
            comps.append({"lg": f, "fd": 1, "rk": Tf.get("rk"), "n": len(table_fond(f, D)), "pts": Tf.get("pts"), "mj": Tf.get("mj")})
        for x in dict.fromkeys(comps_de(tid) + [lg]):
            if est_cn(x):                      # Coupe de France : ou en est le club (pas de classement)
                z, zl = parcours_cn(x, tid); Tx = table_asof(x, D).get(tid) or {}
                comps.append({"lg": x, "cn": 1, "z": z, "zl": zl, "mj": Tx.get("mj")}); continue
            Cx = ctx_asof(x, D).get(tid) or {}; Tx = table_asof(x, D).get(tid) or {}
            z, zl = zone_de(x, Tx.get("rk"), ((E[x].cl or {}).get(tid) or {}).get("note", ""))
            comps.append({"lg": x, "rk": Tx.get("rk"), "n": len(index(x)["teams"]), "pts": Tx.get("pts"), "mj": Tx.get("mj"), "enj": Cx.get("enj"), "z": z, "zl": zl})
        att = R["att"].get(tid, 1.0); de = R["def"].get(tid, 1.0)
        out = {"t": tid, "rk": t.get("rk"), "pts": t["pts"], "mj": t["mj"], "v": t["v"], "n": t["n"], "d": t["d"], "bp": t["bp"], "bc": t["bc"],
               "dom": [t["dmj"], t["dpts"], t["dbp"], t["dbc"]], "ext": [t["emj"], t["epts"], t["ebp"], t["ebc"]], "f5": "".join(t["res"][-5:]),
               "enj": c.get("enj"), "ar": c.get("ar"), "dr": c.get("dr"), "nb": len(T), "att": round(att, 2), "def": round(de, 2),
               "der": der, "prochains": prochains, "j": J[:30], "comps": comps, "eu": est_eu(lg), "cn": 1 if est_cn(lg) else 0, "dl": dom_de(tid),
               "eq": eq_multi(list({tid} | {x["o"] for x in der} | {x["o"] for x in prochains}), [lg])}
        if est_cn(lg): out["z"], out["zl"] = parcours_cn(lg, tid); out["rk"] = None
        else: out["z"], out["zl"] = zone_de(lg, t.get("rk"), ((L.cl or {}).get(tid) or {}).get("note", ""))
        if nxt:
            r = safe(analyse_complet, nxt[0][1], nxt[0][0]) or {}
            cote = "h" if nxt[0][0]["h"] == tid else "a"
            if r.get("c" + cote): out["xi"] = r["c" + cote]
            out["abs"] = r.get("abs" + cote) or []
        return out
    return _cache(("team", lg, tid, D, vk(lg), tuple(E[x].ver for x in LG_DOM), _rq_ver.get(lg, 0)), go, maxn=2500)
def joueur(lg, pid):
    srcs = [x for x in LG_IDS if index(x)["j"].get(pid)]          # toutes les competitions ou il a joue
    if not srcs: return None
    def go():
        tout = sorted(((r, x) for x in srcs for r in index(x)["j"][pid]), key=lambda z: z[0][J_DATE])
        xd = tout[-1][1]; pi = E[xd].pl.get(pid) or {}; tid = pi.get("tid") or tout[-1][0][J_TID]
        ici = lg in srcs
        S = _stats([r for r, x in tout if x == lg] if ici else [r for r, x in tout])
        par = [dict(_stats(index(x)["j"][pid]), lg=x) for x in srcs] if len(srcs) > 1 else []
        der = []
        for r, x in tout[-12:][::-1]:
            m = E[x].m.get(r[J_EID]) or {}
            dom = m.get("h") == r[J_TID]
            d_ = {"d": r[J_DATE], "o": m.get("a") if dom else m.get("h"), "dom": 1 if dom else 0, "min": r[J_MIN], "g": r[J_G], "a": r[J_A], "sot": r[J_SOT],
                  "yc": r[J_YC], "rc": r[J_RC], "tit": r[J_ST], "s": ("%s-%s" % (m.get("bh"), m.get("ba"))) if m else "", "id": r[J_EID], "lg": x}
            if est_eu(x): d_["ph"] = phase_lab(x, m)
            if m.get("tab"): d_["tab"] = m["tab"]
            der.append(d_)
        out = {"id": pid, "lg": lg if ici else xd, "nom": pi.get("nom") or "?", "pos": pi.get("pos") or "", "t": tid, "photo": PHOTO % pid, "S": S, "der": der, "par": par, "ici": ici}
        manq = []
        for x in dict.fromkeys(srcs + comps_de(tid)):
            ds = [int(m.get("det") or 0) for m in E[x].m.values() if m.get("st") == "post" and tid in (m.get("h"), m.get("a")) and int(m.get("det") or 0) != 1]
            if ds: manq.append({"lg": x, "n": len(ds), "ko": sum(1 for d in ds if d <= -3)})
        if manq: out["manq"] = manq
        nxt = _tous(lg, tid, fin=False)[:1]
        if nxt:
            (m, xn), = nxt; r = safe(analyse_complet, xn, m) or {}; cote = "h" if m["h"] == tid else "a"
            p = next((x for x in r.get("j" + cote) or [] if str(x["id"]) == pid), None)
            out["next"] = {"id": m["eid"], "d": m["date"], "dl": jour_long(m["date"]), "hr": heure_paris(iso_utc(m.get("utc"))), "o": m["a"] if cote == "h" else m["h"], "dom": 1 if cote == "h" else 0,
                           "p": {k: p[k] for k in ("but", "passe", "dec", "dbl", "min", "tit")} if p else None, "lg": xn, "ph": phase_lab(xn, m)}
        try:
            hist = DB.q("SELECT date,opp,pb,pa,pp,p2,g,a,lg FROM ft_pj WHERE pid=? AND jou=1 ORDER BY date DESC LIMIT 15", (pid,), "all") or []
            out["hist"] = [{"d": d, "o": o, "pb": pb, "pa": pa, "pp": pp, "g": g, "a": a, "lg": l_} for d, o, pb, pa, pp, p2, g, a, l_ in hist]
        except Exception: out["hist"] = []
        out["eq"] = eq_multi(list({tid} | {x["o"] for x in der if x["o"]} | {x["o"] for x in out["hist"] if x["o"]} | ({out["next"]["o"]} if out.get("next") else set())), [lg])
        return out
    return _cache(("pl", lg, pid, tuple(E[x].ver for x in LG_IDS), tuple(_rq_ver.get(x, 0) for x in LG_IDS)), go, maxn=2500)
# ---------------- photos des joueurs : Wikipedia (ESPN n'a pas de photos de footballeurs) ----------------
# 1) recherche groupee par titre (10 joueurs par demande, francais puis anglais puis la langue du championnat) ;
# 2) si rien : recherche plein texte « nom + club » (a la demande seulement, plus couteuse pour Wikipedia).
# Wikipedia limite les robots (2026) : il faut un User-Agent avec un contact, peu de demandes a la fois, et respecter Retry-After.
WIKI_BASE = (os.environ.get("WIKI_BASE") or "").strip().rstrip("/")        # ne pas toucher (sert aux tests)
PHO = {}                                       # pid -> (url photo, page wikipedia, quand)
PHO_ST = {"n": 0, "ok": 0, "t": [], "err": "", "pause": {}, "lots": 0, "pf": 0, "pf_t": 0.0, "pf_run": False, "pf_reste": 0}
# ---- photos preparees a l'avance (dossier photos_foot) : libres (Wikimedia Commons), recadrees sur le visage, choisies une par une ----
_PFD = os.path.join(_ICI or ".", "photos_foot")
PF, PF_V, PF_NON, PF_G = {}, "0", set(), set()              # pid -> [fichier Commons, auteur, licence, adresse de la licence] ; PF_NON : aucune photo libre convenable ; PF_G : visage deja pris de tres pres (pas de zoom dans les petits ronds)
def _pf_lire():
    global PF_V
    try:
        with open(os.path.join(_PFD, "credits.json"), encoding="utf-8") as f: d = json.load(f)
        PF.update(d.get("p") or {}); PF_NON.update(str(x) for x in d.get("n") or []); PF_G.update(str(x) for x in d.get("g") or []); PF_V = str(d.get("v") or "0")
    except FileNotFoundError: pass
    except Exception as e: print("photos preparees KO", type(e).__name__, e)
_pf_lire()
def pf_photo(pid):
    """(adresse sur ce site, page de l'original, quand) ; ("", ...) si aucune photo libre ne convient ; None si ce joueur n'est pas dans le dossier."""
    c = PF.get(pid)
    if c: return ("ph/%s.webp?v=%s%s" % (pid, PF_V, "&g=1" if pid in PF_G else ""), "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(c[0].replace(" ", "_")), time.time())
    return ("", PHO_V, time.time()) if pid in PF_NON else None
def pf_credit(pid):
    c = PF.get(str(pid)); return "%s, %s" % (c[1], c[2]) if c else ""
def pf_page():
    """Les auteurs et les licences de toutes les photos (demande par les licences libres)."""
    noms = {str(r[0]): str(r[1]) for r in joueurs_index() or []}; L = []
    for pid, c in PF.items():
        L.append((noms.get(pid) or c[0].rsplit(".", 1)[0], pid, c))
    e = lambda x: _html.escape(str(x or ""), quote=True); L.sort(key=lambda z: _sans_acc(z[0]))
    return ('<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Auteurs des photos</title><style>'
            'body{margin:0;background:#a9d793;color:#12171c;font:17px/1.45 system-ui,sans-serif}main{max-width:720px;margin:0 auto;padding:20px 16px 60px}h1{font-size:28px;line-height:1.1}a{color:#0f1b2d}'
            'ul{margin:0;padding:0;list-style:none}li{padding:10px 12px;margin:6px 0;border-radius:10px;background:#fff;overflow-wrap:anywhere}</style></head><body><main><p><a href="/foot/">← Retour au foot</a></p><h1>Auteurs des photos</h1>'
            '<p>Merci aux photographes de Wikimedia Commons. Chaque photo a été recadrée et réduite pour le site ; elle garde sa licence d’origine.</p><ul>'
            + "".join('<li><b>%s</b> : <a href="%s" rel="noopener">photo</a> de %s, %s</li>' % (e(n), e(pf_photo(p)[1]), e(c[1]), ('<a href="%s" rel="noopener">%s</a>' % (e(c[3]), e(c[2]))) if str(c[3]).startswith("http") else e(c[2])) for n, p, c in L)
            + "</ul></main></body></html>")
PHO_V = "v2"                                   # « pas de photo » note avec cette version ; les plus anciens sont recherches de nouveau
_pho_sem = threading.Semaphore(2)              # au plus 2 demandes a Wikipedia en meme temps
PHO_PAS = float(os.environ.get("PHO_PAS") or 4)
PHO_LOTS = int(os.environ.get("PHO_LOTS") or 6)  # lots par minute (ne pas toucher : sert aux tests)  # secondes entre deux lots preparés a l'avance (ne pas toucher : sert aux tests)
_PH_VAR = {"fr": "footballeur", "en": "footballer", "es": "futbolista", "de": "Fußballspieler", "it": "calciatore"}
_PH_LG = {"liga": "es", "bl": "de", "sa": "it"}
_PH_FOOT = ("football", "soccer", "futbol", "fussball", "calciat")
_PH_ANCIEN = ("ancien footballeur", "ancien joueur", "former professional", "former footballer", "is a retired", "ehemaliger", "ex calciatore",
              "exfutbolista", "fue un futbolista", "etait un footballeur", "was a footballer", "was a professional")
_PH_GEN = set(("fc cf ac as sc rc ss us ud cd sd sv vfb vfl tsg rb bv afc ogc losc aj aja club real city united sporting athletic atletico "
               "olympique stade racing saint calcio deportivo borussia hotspur football futbol association").split())
def _sans_acc(s):
    s = str(s or "").replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s); s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s.lower()).split())
def _wua():
    """User-Agent conforme a la regle de Wikimedia : un nom, une version et un contact (l'adresse publique du site)."""
    u = (os.environ.get("RENDER_EXTERNAL_URL") or "").strip().rstrip("/")
    c = ("+" + u + (PREFIXE or "") + "/") if u.startswith("https://") else "site perso de pronostics foot"
    return {"User-Agent": "FootAnalyzer/1.1 (%s) python-requests/%s" % (c, getattr(requests, "__version__", "2")), "Accept": "application/json"}
def _wk_get(lang, params):
    """Une demande a Wikipedia. Trop de demandes (429/503) : cette langue est mise en pause (Retry-After, 1 a 15 min)."""
    now = time.time()
    if PHO_ST["pause"].get(lang, 0) > now: raise HttpErr(429, "wikipedia %s en pause (trop de demandes)" % lang)
    base = (WIKI_BASE + "/" + lang) if WIKI_BASE else "https://%s.wikipedia.org" % lang
    p = {"action": "query", "format": "json", "formatversion": "2"}; p.update(params)
    r = requests.get(base + "/w/api.php", params=p, headers=_wua(), timeout=10)
    if r.status_code in (429, 503):
        ra = str(r.headers.get("Retry-After") or "").strip()
        PHO_ST["pause"][lang] = time.time() + min(900, max(60, int(ra) if ra.isdigit() else 300))
        raise HttpErr(r.status_code, "HTTP %d sur wikipedia (%s) : pause" % (r.status_code, lang))
    if r.status_code != 200: raise HttpErr(r.status_code, "HTTP %d sur wikipedia (%s)" % (r.status_code, lang))
    j = r.json() or {}
    if j.get("error"): raise HttpErr(503, "wikipedia (%s) : %s" % (lang, str((j["error"] or {}).get("code") or "erreur")[:40]))
    return j, base
def _img_ok(u):
    u = str(u or "")
    return u.startswith("https://upload.wikimedia.org/") or u.startswith("https://thumb.wikimedia.org/")
def _ph_foot(p):
    """Un footballeur, avec une photo libre."""
    d = _sans_acc(p.get("description")) + " " + _sans_acc(str(p.get("extract") or "")[:400])
    return any(m in d for m in _PH_FOOT) and _img_ok((p.get("thumbnail") or {}).get("source"))
def _wiki_bon(p, nom):
    """Meme nom (sans les accents ni la parenthese du titre), un footballeur, et une photo."""
    t = _sans_acc(re.sub(r"\s*\([^)]*\)\s*$", "", str(p.get("title") or ""))); n = _sans_acc(nom)
    if not n or not t: return False
    if t != n:
        tn, nn = t.split(), n.split()
        if len(nn) < 2 or not set(nn) <= set(tn): return False
    return _ph_foot(p)
_PH_ALIAS = {"internazionale": "inter", "olympiacos": "olympiakos", "munchen": "munich", "koln": "cologne"}
_PH_POS = {"G": ("gardien", "goalkeeper", "portero", "torwart", "torhuter", "portiere"),
           "D": ("defenseur", "arriere", "lateral", "defender", "full back", "centre back", "defensa", "verteidiger", "innenverteidiger", "difensore", "terzino"),
           "A": ("milieu", "attaquant", "ailier", "avant centre", "meneur", "midfielder", "forward", "winger", "striker", "centrocampista", "delantero",
                 "extremo", "mittelfeld", "sturmer", "attaccante", "ala ", "trequartista")}
def _club_mots(club):
    L = [w for w in _sans_acc(club).split() if len(w) >= 4 and w not in _PH_GEN]
    return L + ["=" + _PH_ALIAS[w] for w in L if w in _PH_ALIAS]
def _ph_club(p, mots):
    """Le club du joueur est cite au debut de sa page (Barcelona = Barcelone : on compare le debut des mots)."""
    if not mots: return False
    W = (_sans_acc(p.get("description")) + " " + _sans_acc(p.get("extract"))).split()
    return any((m[1:] in W) if m.startswith("=") else any(w.startswith(m[:max(4, len(m) - 2)]) for w in W) for m in mots)
def _ph_poste_ko(p, pos):
    """La page decrit un autre poste (un gardien alors que notre joueur est attaquant...) : sans doute un homonyme."""
    g = {"G": "G", "D": "D", "M": "A", "F": "A"}.get(pos)
    if not g: return False
    x = " " + _sans_acc(str(p.get("extract") or "")[:600]) + " "
    vus = {k for k, mots in _PH_POS.items() if any((" " + m) in x for m in mots)}       # debut de mot (« carriere » n'est pas « arriere »)
    return bool(vus) and g not in vus
_PH_CLUBS = {"t": 0.0, "L": []}
def _ph_clubs():
    """Les clubs connus du site et leurs mots distinctifs (relus toutes les 10 min)."""
    if time.time() - _PH_CLUBS["t"] > 600:
        L = {}
        for lg in LG_IDS:
            for tid, e_ in list(E[lg].eq.items()):
                m = [x for x in _club_mots(e_.get("nom") or "") if not x.startswith("=")]
                if m: L[tid] = m
        _PH_CLUBS.update(t=time.time(), L=list(L.items()))
    return _PH_CLUBS["L"]
def _ph_autre_club(p, tid):
    """La page cite un AUTRE club connu (tous ses mots) : c'est sans doute un homonyme qui joue la-bas."""
    W = (_sans_acc(p.get("description")) + " " + _sans_acc(p.get("extract"))).split()
    for t, mots in _ph_clubs():
        if t != tid and all(any(w.startswith(m[:max(4, len(m) - 2)]) for w in W) for m in mots): return True
    return False
def _ph_choix(pages, mots, pos="", tid=None):
    """Parmi les pages trouvees pour un nom : celle qui cite son club ; sinon la seule page de footballeur en activite,
    au meme poste, qui ne cite pas un autre club connu du site (sinon c'est sans doute un homonyme)."""
    C = [p for p in pages if _ph_foot(p)]
    if not C: return None
    fort = [p for p in C if _ph_club(p, mots)]
    if fort: return fort[0]
    if (len(C) == 1 and not any(m in _sans_acc(C[0].get("extract")) for m in _PH_ANCIEN) and not _ph_poste_ko(C[0], pos)
            and not _ph_autre_club(C[0], tid)): return C[0]
    return None
def _wk_titres(lang, noms):
    """Recherche groupee par titre : « Nom » et « Nom (footballeur) » pour 10 noms, en une seule demande. -> ({nom: [pages]}, base)"""
    var = _PH_VAR.get(lang, "footballer"); T = []
    for n in noms: T += [n, "%s (%s)" % (n, var)]
    j, base = _wk_get(lang, {"titles": "|".join(T), "redirects": "1", "prop": "pageimages|description|extracts", "piprop": "thumbnail",
                             "pithumbsize": "250", "exintro": "1", "explaintext": "1", "exchars": "600", "exlimit": "20"})
    q = j.get("query") or {}
    red = {}
    for x in (q.get("normalized") or []) + (q.get("redirects") or []):
        if isinstance(x, dict) and x.get("from"): red[x["from"]] = x.get("to")
    pages = {p.get("title"): p for p in q.get("pages") or [] if isinstance(p, dict)}
    out = {}
    for n in noms:
        L, vus = [], set()
        for t in (n, "%s (%s)" % (n, var)):
            for _i in range(4):
                if t in red: t = red[t]
                else: break
            p = pages.get(t)
            if p and not p.get("missing") and not p.get("invalid") and p.get("pageid") not in vus:
                vus.add(p.get("pageid")); L.append(p)
        out[n] = L
    return out, base
def _wk_page(base, p):
    return base + "/wiki/" + urllib.parse.quote(str(p.get("title") or "").replace(" ", "_"))
def _ph_info(pid):
    """Nom, club et championnat d'un joueur (le plus recent si plusieurs competitions)."""
    info = None; lg_ = ""
    for x in LG_IDS:
        o = E[x].pl.get(pid)
        if o and (info is None or (o.get("d") or "") > (info.get("d") or "")): info = o; lg_ = x
    if not info or not info.get("nom"): return None
    club = eq_multi([info.get("tid")]).get(info.get("tid")) or {}
    return {"nom": str(info["nom"]).strip(), "club": club.get("nom") or "", "court": club.get("court") or "", "lg": lg_, "pos": info.get("pos") or "",
            "tid": info.get("tid")}
def _ph_nom_ok(n):
    return bool(n) and len(n) <= 80 and not any(c in n for c in "#<>[]{}|_")
def photos_lot(J):
    """J = {pid: info} (10 au plus). Recherche groupee ; renvoie {pid: (url, page)} pour ceux qui ont une photo.
    Une langue en pause (trop de demandes) est sautee : ces joueurs restent « a chercher »."""
    res, reste, bloque = {}, dict(J), False
    for lang in ("fr", "en", "es", "de", "it"):
        R = {pid: i for pid, i in reste.items() if lang in ("fr", "en") or _PH_LG.get(i.get("lg")) == lang}
        if not R: continue
        noms = sorted({i["nom"] for i in R.values()})
        try: P, base = _wk_titres(lang, noms)
        except HttpErr as e:
            PHO_ST["err"] = str(e)[:160]; bloque = True; continue
        PHO_ST["lots"] += 1
        for pid, i in R.items():
            p = _ph_choix(P.get(i["nom"]) or [], _club_mots(i["club"]) + _club_mots(i["court"]), i.get("pos"), i.get("tid"))
            if p:
                res[pid] = (p["thumbnail"]["source"], _wk_page(base, p)); reste.pop(pid, None)
    if not bloque: PHO_ST["err"] = ""                    # tout a repondu : l'ancienne erreur (pause...) n'est plus d'actualite
    return res, bloque
def photo_wiki(nom, club, pos="", tid=None):
    """Recherche plein texte (si la recherche par titre n'a rien donne) : le nom + son club, sinon le nom + footballeur s'il n'y en a qu'un."""
    saute = False
    for lang, mot in (("fr", "footballeur"), ("en", "footballer")):
        if PHO_ST["pause"].get(lang, 0) > time.time(): saute = True; continue
        P = []
        def cherche(q):
            j, base = _wk_get(lang, {"generator": "search", "gsrsearch": q, "gsrlimit": "6", "gsrnamespace": "0",
                                     "prop": "pageimages|description|extracts", "piprop": "thumbnail", "pithumbsize": "250",
                                     "exintro": "1", "explaintext": "1", "exchars": "600", "exlimit": "20"})
            L = sorted([p for p in ((j.get("query") or {}).get("pages") or []) if isinstance(p, dict)], key=lambda p: p.get("index", 99))
            return [p for p in L if _wiki_bon(p, nom)], base
        if club:
            P, base = cherche('"%s" %s' % (nom, club))
        if not P:
            P, base = cherche('"%s" %s' % (nom, mot))
            if len(P) > 1: P = []                      # plusieurs footballeurs de ce nom : on ne devine pas
            P = [p for p in P if not _ph_poste_ko(p, pos) and not any(m in _sans_acc(p.get("extract")) for m in _PH_ANCIEN) and not _ph_autre_club(p, tid)]
        if P:
            return P[0]["thumbnail"]["source"], _wk_page(base, P[0])
    if saute: raise HttpErr(429, "wikipedia en pause : on reessaiera")
    return "", ""
def _ph_memo(pid, u, pg, now, titres_seuls=False):
    if u: PHO_ST["ok"] += 1
    c = PHO[pid] = (u, pg if u else (PHO_V + "t" if titres_seuls else PHO_V), now)
    try: DB.many("INSERT INTO ft_photo(pid,url,page,t) VALUES", [(pid, u, c[1], int(now))], "ON CONFLICT(pid) DO UPDATE SET url=excluded.url,page=excluded.page,t=excluded.t")
    except Exception as e: print("photo enregistrement KO", e)
    return c
def photo_connue(pid):
    """Ce qu'on sait deja (memoire, puis base), sans rien demander a Wikipedia. -> (url, page, quand) ou None"""
    c = pf_photo(str(pid)) or PHO.get(pid)
    if c is None:
        try:
            row = DB.q("SELECT url,page,t FROM ft_photo WHERE pid=?", (pid,), "one")
            if row: c = PHO[pid] = (row[0] or "", row[1] or "", float(row[2] or 0))
        except Exception: pass
    return c
_pho_lu = {"t": 0.0}
def _ph_url(u): return str(u or "") if str(u or "").startswith("ph/") else str(u or "").split("?")[0]          # l'adresse de l'image, sans les mots de suivi de Wikipedia
def photos_pour(ids):
    """{joueur: photo} pour ceux dont la photo est deja trouvee. La table est lue une seule fois, en un bloc : jamais une demande par joueur."""
    if time.time() - _pho_lu["t"] > (1800 if PHO else 60):
        _pho_lu["t"] = time.time()
        try:
            for pid, u, pg, t in DB.q("SELECT pid,url,page,t FROM ft_photo WHERE url<>''", (), "all") or []:
                PHO.setdefault(str(pid), (u or "", pg or "", float(t or 0)))
        except Exception as e: print("photos lecture KO", type(e).__name__)
    out = {}
    for i in ids:
        c = pf_photo(str(i)) or PHO.get(str(i))
        if c and c[0]: out[str(i)] = _ph_url(c[0])
    return out
def _ph_cartes(L):
    """Les joueurs montres sur des cartes de match : probables, pepites, buteurs."""
    ids = set()
    for c in L or []:
        for k in ("jh", "ja"): ids.update(p.get("id") for p in c.get(k) or [])
        for e in c.get("ev") or []: ids.add(e.get("p")); ids.add(e.get("ap"))
        for q in (c.get("pep") or {}).values():
            if isinstance(q, dict): ids.update(x.get("id") for x in q.values() if isinstance(x, dict))
        for q in (c.get("ch"), c.get("ca")):                                       # les compositions (page du match)
            if isinstance(q, dict): ids.update(p[0] for p in q.get("xi") or [] if p)
    ids.discard(None); return ids
def _ph_frais(c, now, demande=False):
    """Encore valable : photo trouvee (60 jours) ; « pas de photo » de la recherche actuelle (14 jours).
    Pour une fiche ouverte (demande=True), « rien par titre » ne suffit pas : on tente aussi la recherche plein texte."""
    if not c: return False
    if c[0]: return now - c[2] < 60 * 86400
    if now - c[2] >= 14 * 86400: return False
    return c[1] == PHO_V or (c[1] == PHO_V + "t" and not demande)
def photo_joueur(pid):
    now = time.time(); c = photo_connue(pid)
    if _ph_frais(c, now, True): return c
    info = _ph_info(pid)
    if not info or not _ph_nom_ok(info["nom"]): return c or ("", "", 0)
    PHO_ST["t"] = [t for t in PHO_ST["t"] if now - t < 600]
    if len(PHO_ST["t"]) >= 40: return c or ("", "", 0)                  # beaucoup de demandes : on attendra
    if not _pho_sem.acquire(timeout=8): return c or ("", "", 0)
    try:
        c2 = PHO.get(pid)
        if c2 is not c and _ph_frais(c2, now, True): return c2
        PHO_ST["t"].append(now); PHO_ST["n"] += 1
        try:
            if not _ph_frais(c, now):                                   # (deja « rien par titre » recemment : directement la recherche plein texte)
                R, bloque = photos_lot({pid: info})
                if pid in R: PHO_ST["err"] = ""; return _ph_memo(pid, R[pid][0], R[pid][1], now)
                if bloque: return c or ("", "", 0)                      # Wikipedia en pause : pas de memo
            u, pg = photo_wiki(info["nom"], info["club"], info.get("pos"), info.get("tid")); PHO_ST["err"] = ""
        except Exception as e:
            PHO_ST["err"] = (type(e).__name__ + " " + str(e))[:160]; return c or ("", "", 0)   # reseau : pas de memo
        return _ph_memo(pid, u, pg, now)
    finally:
        _pho_sem.release()
def _ph_a_chercher():
    """Joueurs a preparer, les plus utiles d'abord : ceux des pronos du jour, puis les plus utilises de chaque competition."""
    vus, L = set(), []
    def add(pid):
        pid = str(pid or "")
        if pid.isdigit() and pid not in vus: vus.add(pid); L.append(pid)
    for x in _fpr_jambes(_fprx.get("d") or {}):
        add(x.get("pid")); add(x.get("p2"))
    M = {}
    for r in joueurs_index() or []: M[str(r[0])] = M.get(str(r[0]), 0) + (r[9] or 0)       # minutes jouees cette saison
    for pid, _m in sorted(M.items(), key=lambda kv: -kv[1]): add(pid)
    return L
def photos_fond(lots_max=None):
    """Tache de fond : prepare les photos par lots de 10 (une demande par langue), au plus 6 lots par minute."""
    now = time.time(); lots_max = lots_max or PHO_LOTS
    try:
        todo = []
        for pid in _ph_a_chercher():
            if not _ph_frais(photo_connue(pid), now): todo.append(pid)
        PHO_ST["pf_reste"] = len(todo)
        n_lots = 0
        while todo and n_lots < lots_max:
            J = {}
            while todo and len(J) < 10:
                pid = todo.pop(0); i = _ph_info(pid)
                if i and _ph_nom_ok(i["nom"]): J[pid] = i
            if not J: continue
            if not _pho_sem.acquire(timeout=30): break
            try: R, bloque = photos_lot(J)
            except Exception as e:
                PHO_ST["err"] = (type(e).__name__ + " " + str(e))[:160]; break
            finally: _pho_sem.release()
            t = time.time()
            for pid in J:
                if pid in R: _ph_memo(pid, R[pid][0], R[pid][1], t); PHO_ST["pf"] += 1
                elif not bloque: _ph_memo(pid, "", "", t, titres_seuls=True)
            n_lots += 1; PHO_ST["pf_reste"] = len(todo)
            if bloque: break
            time.sleep(PHO_PAS)
    finally:
        PHO_ST["pf_run"] = False
def photos_fond_lancer():
    """Depuis le cycle de collecte : lance la preparation des photos a part (le cycle n'attend pas), au plus une fois par minute."""
    now = time.time(); cartes_jour()                     # et la carte du jour de chaque competition
    if PHO_ST["pf_run"] or now - PHO_ST["pf_t"] < 60: return
    if any(PHO_ST["pause"].get(l, 0) > now for l in ("fr", "en")): return
    if not all(E[lg].sync.get("init") for lg in LG_IDS): return
    PHO_ST["pf_run"] = True; PHO_ST["pf_t"] = now
    try: threading.Thread(target=safe, args=(photos_fond,), daemon=True).start()
    except Exception: PHO_ST["pf_run"] = False
def gardiens_de(lg, tid):
    """Les chiffres de chaque gardien d'un club, d'apres les matchs deja connus de cette competition (voir gardiens.py)."""
    def go():
        I = index(lg); PL = E[lg].pl; M = E[lg].m; out = []
        for pid, rows in I["j"].items():
            if (PL.get(pid) or {}).get("pos") != "G": continue
            R = [(M[r[J_EID]], r) for r in rows if r[J_TID] == tid and r[J_MIN] > 0 and r[J_EID] in M]
            if not R: continue
            S = [(m["bh"], m["ba"]) if m["h"] == tid else (m["ba"], m["bh"]) for m, _r in R]; n = len(S)
            C = [s[1] for s, (_m, r) in zip(S, R) if r[J_MIN] >= 60]      # les buts encaisses : seulement les matchs ou il a vraiment garde
            v = sum(1 for a, b in S if a > b)
            out.append({"id": pid, "n": PL[pid].get("nom") or "?", "mj": n, "v": v, "nu": sum(1 for a, b in S if a == b), "d": sum(1 for a, b in S if a < b), "pv": gardiens.ar(100.0 * v / n),
                        "ga": gardiens.ar(sum(C) / len(C), 2) if C else None, "cs": sum(1 for b in C if not b), "g5": gardiens.ar(sum(C[-5:]) / len(C[-5:])) if C else None, "dm": max(m["date"] for m, _r in R)})
        return gardiens.choix(out)
    return _cache(("gard", lg, tid, E[lg].ver), go, maxn=2500)
def joueurs_index():
    """Tous les joueurs (une ligne par joueur ET par competition : classements des buteurs / passeurs de chaque competition)."""
    def go():
        out = []
        for lg in LG_IDS:
            I = index(lg); PL = E[lg].pl; EQ = E[lg].eq
            for pid, rows in I["j"].items():
                mj = sum(1 for r in rows if r[J_MIN] > 0)
                if not mj: continue
                pi = PL.get(pid) or {}; tid = pi.get("tid") or rows[-1][J_TID]
                out.append([pid, pi.get("nom") or "?", lg, tid, (EQ.get(tid) or {}).get("ab", ""), pi.get("pos") or "", sum(r[J_G] for r in rows), sum(r[J_A] for r in rows), mj, sum(r[J_MIN] for r in rows)])
        return out
    return _cache(("pidx", tuple(E[lg].ver for lg in LG_IDS)), go, maxn=2500)

# ===================== PRONOS ENTRE AMIS =====================
def cote_of(p):
    try: p = float(p)
    except Exception: p = 50.0
    p = max(2.0, min(98.0, p))
    return round(max(1.05, min(50.0, 100.0 / p)), 2)
def game_open(m, now):
    u = iso_utc(m.get("utc")); return bool(u and u > now and m.get("st") == "pre")
def nights_index():
    today = aujourdhui(); fin = jour_plus(today, 7); par = {}
    for lg in LG_IDS:
        for m in E[lg].m.values():
            if today <= m["date"] <= fin and m.get("st") != "rep": par.setdefault(m["date"], []).append((lg, m))
    return [{"night": d, "games": sorted(par[d], key=lambda x: (x[1].get("utc") or "", LG_IDS.index(x[0])))} for d in sorted(par)]
def find_game(gid, lg=None):
    s = str(gid)
    for l in ([lg] if lg in E else []) + LG_IDS:
        m = E[l].m.get(s)
        if m: return l, m
    return None, None
def _jeu(lg, m, now):
    r = safe(analyse_complet, lg, m) or {}
    P = [r.get("p1", 40), r.get("pn", 27), r.get("p2", 33)]
    pl = []
    for cote in ("h", "a"):
        for p in (r.get("j" + cote) or [])[:14]:
            pl.append({"id": str(p["id"]), "n": p["nom"], "t": m[cote], "b": p["but"], "c": cote_of(p["but"])})
    pl.sort(key=lambda x: -x["b"])
    return {"id": int(m["eid"]), "lg": lg, "h": m["h"], "a": m["a"], "heure": heure_paris(iso_utc(m.get("utc"))), "open": game_open(m, now),
            "win": [{"sel": s, "p": P[i], "c": cote_of(P[i])} for i, s in enumerate(("1", "N", "2"))], "pl": pl, "st": m.get("st"), "bh": m.get("bh"), "ba": m.get("ba")}
def night_payload(night, games, uid):
    now = maintenant()
    mine = DB.q("SELECT kind,game_id,sel,status,points,cote FROM ft_picks WHERE user_id=? AND night=? AND kind<>'bonus'", (uid, night), "all") or []
    tr = DB.q("SELECT kind,game_id,sel,COUNT(*) FROM ft_picks WHERE night=? AND kind<>'bonus' GROUP BY kind,game_id,sel", (night,), "all") or []
    nb = (DB.q("SELECT COUNT(DISTINCT user_id) FROM ft_picks WHERE night=? AND kind<>'bonus'", (night,), "one") or [0])[0]
    gv = [_jeu(lg, m, now) for lg, m in games]
    eqs = {}
    for lg, m in games:
        for t in (m["h"], m["a"]):
            e = E[lg].eq.get(t) or {}; eqs[t] = {k: e.get(k) for k in ("ab", "court", "nom", "logo")}
    return {"night": night, "dl": jour_long(night), "games": gv, "eq": eqs, "bettors": int(nb or 0),
            "mine": [{"k": k, "g": int(gi), "s": s, "st": st, "pts": int(pts or 0), "c": float(c or 1)} for k, gi, s, st, pts, c in mine],
            "trend": [{"k": k, "g": int(gi), "s": s, "n": int(n)} for k, gi, s, n in tr]}
_lk_settle = threading.Lock(); _last_settle = [0.0]
def settle(force=False):
    """Regle les pronos des matchs termines (resultat : 1 N 2 ; buteur : a marque ? n'a pas joue = rembourse)."""
    if not force and time.time() - _last_settle[0] < 60: return
    if not _lk_settle.acquire(blocking=False): return
    try:
        _last_settle[0] = time.time(); nuits = set()
        for rid, uid, kind, gid, sel, cote, lg, night in DB.q("SELECT id,user_id,kind,game_id,sel,cote,lg,night FROM ft_picks WHERE status='attente' AND kind<>'bonus'", (), "all") or []:
            lg, m = find_game(gid, lg)
            if not m: continue
            st = None
            if m.get("st") == "rep": st = "rembourse"
            elif m.get("st") != "post" or m.get("bh") is None: continue
            elif kind == "resultat": st = "rembourse" if m.get("ap") else ("gagne" if sel == _res(m) else "perdu")     # prolongation : score a 90 min inconnu
            else:
                det = int(m.get("det") or 0); u = iso_utc(m.get("utc"))
                if det == 1:
                    rr = {r[J_PID]: r for r in E[lg].pm.get(m["eid"]) or ()}.get(str(sel))
                    st = "gagne" if (rr and rr[J_G] > 0) else ("rembourse" if (rr is None or rr[J_MIN] == 0) else "perdu")
                elif det <= -3 or (u and (maintenant() - u).total_seconds() > 12 * 3600):
                    st = "gagne" if any(e.get("p") == str(sel) and e.get("k") in ("but", "pen") for e in (m.get("ev") or [])) else "perdu"
                else: continue
            DB.q("UPDATE ft_picks SET status=?,points=? WHERE id=? AND status='attente'", (st, int(round(10 * float(cote or 1))) if st == "gagne" else 0, rid))
            nuits.add(night)
        for night in nuits:
            for uid, n, w, pts, att in DB.q("SELECT user_id,COUNT(*),SUM(CASE WHEN status='gagne' THEN 1 ELSE 0 END),SUM(points),SUM(CASE WHEN status='attente' THEN 1 ELSE 0 END) FROM ft_picks WHERE night=? AND kind='buteur' GROUP BY user_id", (night,), "all") or []:
                if int(n) == MAX_BUT and int(w or 0) == MAX_BUT and int(att or 0) == 0:
                    DB.q("INSERT INTO ft_picks(user_id,night,kind,game_id,sel,label,team,opp,prob,cote,start_utc,status,points,created,lg) VALUES(?,?,'bonus',?,'combine','Carton plein : 3 buteurs sur 3','','',0,2,'','gagne',?,?,'') ON CONFLICT DO NOTHING",
                         (uid, night, int(night.replace("-", "")), int(pts or 0), int(time.time())))
    except Exception as e:
        print("reglement KO", type(e).__name__, e)
    finally:
        _lk_settle.release()
def board_rows():
    rows = DB.q("SELECT u.id,u.uname,COALESCE(SUM(p.points),0),COALESCE(SUM(CASE WHEN p.status='gagne' AND p.kind<>'bonus' THEN 1 ELSE 0 END),0),COALESCE(SUM(CASE WHEN p.status IN ('gagne','perdu') AND p.kind<>'bonus' THEN 1 ELSE 0 END),0),COALESCE(SUM(CASE WHEN p.status='attente' THEN 1 ELSE 0 END),0) FROM ft_users u LEFT JOIN ft_picks p ON p.user_id=u.id GROUP BY u.id,u.uname", (), "all") or []
    L = [{"id": r[0], "n": r[1], "pts": int(r[2]), "w": int(r[3]), "t": int(r[4]), "att": int(r[5])} for r in rows]
    L.sort(key=lambda x: (-x["pts"], -x["w"], x["n"].lower()))
    for i, x in enumerate(L): x["rank"] = L[i - 1]["rank"] if i and L[i - 1]["pts"] == x["pts"] else i + 1
    return L
def me_payload(u):
    if not u: return None
    b = board_rows(); r = next((x for x in b if x["id"] == u["id"]), None)
    return {"name": u["name"], "pts": r["pts"] if r else 0, "rank": r["rank"] if r else None, "nb": len(b), "admin": is_admin(u)}
def ERR(m): return ({"ok": False, "err": m}, 200)
def api_signup(h, u, qs, b):
    name = str(b.get("u") or "").strip(); p = str(b.get("p") or "")
    if not UNAME_RE.match(name): return ERR("Pseudo : 3 à 20 caractères (lettres, chiffres, point, tiret ou _), sans espace.")
    if len(p) < 8 or len(p) > 72: return ERR("Mot de passe : au moins 8 caractères.")
    if rl_count("su:" + client_ip(h), 3600) >= 5: return ERR("Trop de comptes créés depuis cet appareil. Réessaie plus tard.")
    hp = pw_hash(p); now = int(time.time())
    with DB.lk:
        if DB.q("SELECT 1 FROM ft_users WHERE uname_lc=?", (name.lower(),), "one"): return ERR("Ce pseudo est déjà pris.")
        DB.q("INSERT INTO ft_users(uname,uname_lc,pw,created,last_login,last_seen,logins,device) VALUES(?,?,?,?,?,?,1,?)", (name, name.lower(), hp, now, now, now, device_of(h.headers.get("User-Agent"))))
        uid = DB.q("SELECT id FROM ft_users WHERE uname_lc=?", (name.lower(),), "one")[0]
    rl_add("su:" + client_ip(h))
    return ({"ok": True, "user": me_payload({"id": uid, "name": name, "lc": name.lower()})}, 200, new_session(uid))
def api_login(h, u, qs, b):
    name = str(b.get("u") or "").strip(); p = str(b.get("p") or ""); lc = name.lower(); ip = client_ip(h)
    k1 = "lf:" + ip + ":" + lc; k2 = "lfip:" + ip; k3 = "lfu:" + lc
    if rl_count(k1, 900) >= 5 or rl_count(k2, 900) >= 20 or rl_count(k3, 900) >= 30: return ERR("Trop d'essais ratés. Réessaie dans 15 minutes.")
    r = DB.q("SELECT id,uname,pw FROM ft_users WHERE uname_lc=?", (lc,), "one") if UNAME_RE.match(name) else None
    if not pw_ok(p, r[2] if r else _DUMMY) or not r:
        rl_add(k1); rl_add(k2); rl_add(k3); return ERR("Pseudo ou mot de passe incorrect.")
    rl_clear(k1); now = int(time.time())
    DB.q("UPDATE ft_users SET last_login=?,last_seen=?,logins=logins+1,device=? WHERE id=?", (now, now, device_of(h.headers.get("User-Agent")), r[0]))
    return ({"ok": True, "user": me_payload({"id": r[0], "name": r[1], "lc": lc})}, 200, new_session(r[0]))
def api_logout(h, u, qs, b):
    t = h._sid()
    if t: DB.q("DELETE FROM ft_sessions WHERE token=?", (tok_h(t),))
    return ({"ok": True}, 200, "")
def api_me(h, u, qs, b):
    if u: settle()
    return ({"ok": True, "user": me_payload(u)}, 200)
def api_paris(h, u, qs, b):
    settle(); idx = nights_index(); now = maintenant()
    nights = [{"night": n["night"], "dl": jour_long(n["night"]), "n": len(n["games"])} for n in idx]
    want = qs.get("night", "")
    sel = next((n for n in idx if n["night"] == want), None) or next((n for n in idx if any(game_open(m, now) for _lg, m in n["games"])), None) or (idx[0] if idx else None)
    return ({"ok": True, "nights": nights, "data": night_payload(sel["night"], sel["games"], u["id"]) if sel else None, "user": me_payload(u)}, 200)
def api_pick(h, u, qs, b):
    kind = b.get("k"); sel = str(b.get("s") or "")[:20]; add = b.get("add") is not False
    if kind not in ("buteur", "resultat"): return ERR("Type de prono inconnu.")
    try: gid = int(b.get("g"))
    except Exception: return ERR("Match inconnu.")
    lg, m = find_game(gid)
    if not m: return ERR("Ce match n'est plus proposé.")
    night = m["date"]
    if not game_open(m, maintenant()): return ERR("Trop tard : le match a commencé, les pronos sont fermés.")
    if rl_count("pk:%d" % u["id"], 60) >= 40: return ERR("Doucement : trop de clics en une minute.")
    rl_add("pk:%d" % u["id"])
    EQ = E[lg].eq; nm = lambda t: (EQ.get(t) or {}).get("court") or (EQ.get(t) or {}).get("nom") or t
    with DB.lk:
        if not add:
            DB.q("DELETE FROM ft_picks WHERE user_id=? AND kind=? AND game_id=? AND sel=? AND status='attente'", (u["id"], kind, gid, sel))
        else:
            r = safe(analyse_complet, lg, m) or {}
            if kind == "resultat":
                if sel not in ("1", "N", "2"): return ERR("Choix inconnu.")
                prob = {"1": r.get("p1", 40), "N": r.get("pn", 27), "2": r.get("p2", 33)}[sel]
                label = ("Victoire " + nm(m["h"])) if sel == "1" else (("Victoire " + nm(m["a"])) if sel == "2" else "Match nul")
                team = m["h"] if sel == "1" else (m["a"] if sel == "2" else ""); opp = m["a"] if sel == "1" else (m["h"] if sel == "2" else "")
                DB.q("DELETE FROM ft_picks WHERE user_id=? AND kind='resultat' AND game_id=? AND status='attente'", (u["id"], gid))
            else:
                pl = None
                for cote in ("h", "a"):
                    for p in (r.get("j" + cote) or [])[:14]:
                        if str(p.get("id")) == sel: pl = (m[cote], p)
                if not pl: return ERR("Joueur inconnu pour ce match.")
                if DB.q("SELECT 1 FROM ft_picks WHERE user_id=? AND kind='buteur' AND game_id=? AND sel=?", (u["id"], gid, sel), "one"): pass
                elif (DB.q("SELECT COUNT(*) FROM ft_picks WHERE user_id=? AND night=? AND kind='buteur'", (u["id"], night), "one") or [0])[0] >= MAX_BUT:
                    return ERR("Maximum 3 buteurs par journée : retire-en un avant d'en ajouter un autre.")
                prob = pl[1].get("but", 0) or 0; label = pl[1].get("nom", ""); team = pl[0]; opp = m["a"] if pl[0] == m["h"] else m["h"]
            DB.q("INSERT INTO ft_picks(user_id,night,kind,game_id,sel,label,team,opp,prob,cote,start_utc,status,points,created,lg) VALUES(?,?,?,?,?,?,?,?,?,?,?,'attente',0,?,?) ON CONFLICT DO NOTHING",
                 (u["id"], night, kind, gid, sel, label[:60], team, opp, int(prob), cote_of(prob), m.get("utc", ""), int(time.time()), lg))
    games = next((n["games"] for n in nights_index() if n["night"] == night), [])
    return ({"ok": True, "data": night_payload(night, games, u["id"]), "user": me_payload(u)}, 200)
def api_mes(h, u, qs, b):
    out = []; cur = None; eqs = {}
    for nt, k, gid, sel, lab, team, opp, prob, c, st, pts, lg in DB.q("SELECT night,kind,game_id,sel,label,team,opp,prob,cote,status,points,lg FROM ft_picks WHERE user_id=? ORDER BY night DESC,id ASC LIMIT 400", (u["id"],), "all") or []:
        if not cur or cur["night"] != nt: cur = {"night": nt, "dl": jour_long(nt), "pts": 0, "picks": []}; out.append(cur)
        cur["pts"] += int(pts or 0)
        for t in (team, opp):
            if t and lg in E and t in E[lg].eq: eqs[t] = {k_: E[lg].eq[t].get(k_) for k_ in ("ab", "court", "logo")}
        cur["picks"].append({"k": k, "l": lab, "t": team or "", "o": opp or "", "p": int(prob or 0), "c": float(c or 1), "st": st, "pts": int(pts or 0), "lg": lg or ""})
    return ({"ok": True, "nights": out, "eq": eqs, "user": me_payload(u)}, 200)
def api_board(h, u, qs, b):
    settle()
    return ({"ok": True, "rows": [dict({k: x[k] for k in ("n", "pts", "w", "t", "att", "rank")}, me=(x["id"] == u["id"])) for x in board_rows()]}, 200)
def api_password(h, u, qs, b):
    old = str(b.get("old") or ""); new = str(b.get("new") or "")
    if len(new) < 8 or len(new) > 72: return ERR("Nouveau mot de passe : au moins 8 caractères.")
    r = DB.q("SELECT pw FROM ft_users WHERE id=?", (u["id"],), "one")
    if not r or not pw_ok(old, r[0]): return ERR("Mot de passe actuel incorrect.")
    DB.q("UPDATE ft_users SET pw=? WHERE id=?", (pw_hash(new), u["id"])); DB.q("DELETE FROM ft_sessions WHERE user_id=?", (u["id"],))
    return ({"ok": True}, 200, new_session(u["id"]))
def api_admin(h, u, qs, b):
    now = int(time.time())
    rows = DB.q("SELECT u.id,u.uname,u.created,u.last_login,u.logins,u.last_seen,u.device,COUNT(p.id),COALESCE(SUM(p.points),0) FROM ft_users u LEFT JOIN ft_picks p ON p.user_id=u.id GROUP BY u.id,u.uname,u.created,u.last_login,u.logins,u.last_seen,u.device ORDER BY COALESCE(u.last_seen,0) DESC", (), "all") or []
    vis = DB.q("SELECT day,n FROM ft_visits ORDER BY day DESC LIMIT 7", (), "all") or []
    today = aujourdhui()
    us = [{"id": r[0], "n": r[1], "cr": r[2], "ll": r[3], "lg": int(r[4] or 0), "ls": r[5], "dev": r[6] or "", "np": int(r[7]), "pts": int(r[8]), "on": bool(r[5] and now - int(r[5]) < 300), "me": r[0] == u["id"]} for r in rows]
    return ({"ok": True, "robot": robot_mini(), "storage": {"kind": DB.kind, "persistent": DB.persistent}, "visits": {"today": sum(int(n) for d, n in vis if d == today), "week": sum(int(n) for d, n in vis)},
             "online": sum(1 for x in us if x["on"]), "users": us}, 200)
def api_admin_reset(h, u, qs, b):
    try: uid = int(b.get("id"))
    except Exception: return ERR("Compte inconnu.")
    r = DB.q("SELECT uname FROM ft_users WHERE id=?", (uid,), "one")
    if not r: return ERR("Compte inconnu.")
    tmp = "".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(10))
    DB.q("UPDATE ft_users SET pw=? WHERE id=?", (pw_hash(tmp), uid)); DB.q("DELETE FROM ft_sessions WHERE user_id=?", (uid,))
    return ({"ok": True, "name": r[0], "tmp": tmp}, 200)
def api_admin_delete(h, u, qs, b):
    try: uid = int(b.get("id"))
    except Exception: return ERR("Compte inconnu.")
    if uid == u["id"]: return ERR("Tu ne peux pas supprimer ton propre compte admin.")
    with DB.lk:
        DB.q("DELETE FROM ft_picks WHERE user_id=?", (uid,)); DB.q("DELETE FROM ft_sessions WHERE user_id=?", (uid,)); DB.q("DELETE FROM ft_users WHERE id=?", (uid,))
    return ({"ok": True}, 200)
def _nuit_prono(lg, day):
    if lg != FPR_LG: return None
    r = DB.q("SELECT data FROM ft_prono WHERE lg=? AND night=?", (lg, day), "one"); return _jl(r[0]) if r else None
def _res_pari(_lg0, day, mid, pid, k):
    """Un pari qui n'est plus dans les pronos gardes (le site a change ses choix dans la journee) : resultat lu dans la feuille de match."""
    lg = next((l_ for l_ in E if str(mid) in E[l_].m), None)
    if lg is None: return None
    if k in ("v", "dc", "n"): return _fvar_regle_res(lg, mid, {"dom": str(E[lg].m[str(mid)].get("h")) == pid[3:], "k": k})
    R = _fpr_res(lg, mid)
    if R == "rep": return "r"
    if R is None: return None
    L = [R.get(p_) for p_ in pid.split("+")[:2]]; L = [v if v is not None and int(v[2] or 0) > 0 else None for v in L]
    if k == "db": return "g" if any(v and int(v[0] or 0) > 0 for v in L) else ("p" if any(L) else "r")
    v = L[0]
    if v is None or (k in FPR_TIT and not v[3]): return "r"
    return "g" if _fpr_ok(k, int(v[0] or 0), int(v[1] or 0)) else "p"
def api_regle(h, u, qs, b):
    """Les paris du site notes dans le carnet : passes, rates ou rembourses."""
    try: import carnet
    except ImportError: return ({"ok": True, "r": {}}, 200)
    return ({"ok": True, "r": carnet.regle(b.get("k") if isinstance(b.get("k"), list) else [], _nuit_prono, _fpr_jambes, _res_pari)}, 200)
API = {("POST", "/api/regle"): (api_regle, 0), ("POST", "/api/signup"): (api_signup, 0), ("POST", "/api/login"): (api_login, 0), ("POST", "/api/logout"): (api_logout, 0), ("GET", "/api/me"): (api_me, 0),
       ("GET", "/api/paris"): (api_paris, 1), ("POST", "/api/pick"): (api_pick, 1), ("GET", "/api/mes"): (api_mes, 1), ("GET", "/api/board"): (api_board, 1), ("POST", "/api/password"): (api_password, 1),
       ("GET", "/api/admin"): (api_admin, 2), ("POST", "/api/admin/reset"): (api_admin_reset, 2), ("POST", "/api/admin/delete"): (api_admin_delete, 2)}

# ===================== LA COLLECTE (tourne en fond, sans arret) =====================
COL = {"etat": "démarrage", "cycle": 0, "t": 0.0, "err": "", "det_reste": 0, "suivi_t": 0.0, "debut": time.time()}
RATTRAP = "rattrap2:"
def init_saison(lg):
    """Rattrape la saison : du debut (ou de la derniere fois) jusqu'a dans 10 jours."""
    L = E[lg]; deb, fin_s = saison_bornes(); today = aujourdhui()
    prog = kv_get("prog:" + lg)
    if not kv_get(RATTRAP + lg): prog = None        # une fois : on reprend toute la saison (journees oubliees)
    d = deb if not prog else max(deb, jour_plus(prog, -2))
    fin = min(fin_s, jour_plus(today, 10))
    D0 = datetime.strptime(d, "%Y-%m-%d"); tot = max(1, (datetime.strptime(fin, "%Y-%m-%d") - D0).days + 1)
    L.sync.update({"etat": "chargement de la saison", "fait": 0, "total": tot, "err": ""})
    while d <= fin:
        f = min(fin, jour_plus(d, 27))
        sync_ligue(lg, d, f)
        kv_set("prog:" + lg, min(f, today))
        L.sync["fait"] = (datetime.strptime(f, "%Y-%m-%d") - D0).days + 1
        d = jour_plus(f, 1)
    kv_set(RATTRAP + lg, "1")
    L.sync.update({"init": True, "etat": "à jour", "t": time.time()}); L.t_fen = time.time()
def fenetre(lg):
    """Toutes les 10 min : les 3 derniers jours (resultats) et les 10 prochains (calendrier, horaires)."""
    L = E[lg]; today = aujourdhui()
    sync_ligue(lg, jour_plus(today, -3), jour_plus(today, 10))
    kv_set("prog:" + lg, today); L.t_fen = time.time(); L.sync.update({"etat": "à jour", "t": time.time(), "err": ""})
LIVE_PAS = 10          # pendant un match : score ESPN relu toutes les 10 s (40 s autour des matchs)
def live_ligue(lg):
    """Pendant les matchs : le score toutes les 10 s (40 s juste avant un match)."""
    L = E[lg]; now = maintenant(); jours = set(); en = False
    for m in L.m.values():
        if m.get("st") not in ("pre", "in"): continue
        u = iso_utc(m.get("utc"))
        if not u: continue
        dt = (u - now).total_seconds()
        if m["st"] == "in" or -4 * 3600 < dt < 600: jours.add(m["date"])
        if m["st"] == "in": en = True
    if not jours or time.time() - L.t_live < (LIVE_PAS if en else 40): return 0
    L.t_live = time.time(); n = 0
    for j in sorted(jours)[-2:]:
        js = _sb(L.code, j.replace("-", ""))
        evs = [x for x in (_event(e) for e in js.get("events") or []) if x]
        n += _enreg_matchs(lg, [x[0] for x in evs])
    return n
def cycle():
    if SAISON.get("deb") and saison_bornes()[0] != SAISON["deb"]:       # 1er juillet : nouvelle saison
        print("Nouvelle saison : on repart de zero (les anciens matchs restent en base)")
        for lg in LG_IDS: E[lg].sync.update({"init": False, "etat": "nouvelle saison"}); E[lg].cal = None
        charger(); _CA.clear()
    for lg in LG_IDS:
        L = E[lg]
        try:
            if not L.sync.get("init"): init_saison(lg)
            elif time.time() - L.t_fen > 600: fenetre(lg)
        except Exception as e:
            L.sync.update({"etat": "erreur ESPN (nouvel essai bientôt)", "err": (type(e).__name__ + " " + str(e))[:160]}); L.t_fen = time.time() - 420
            print("collecte KO", lg, type(e).__name__, e)
        if time.time() - L.t_cl > 1800 and not est_cn(lg): safe(sync_classement, lg)      # (pas de classement en Coupe de France)
        safe(live_ligue, lg)
    if time.time() - CUP["t"] > 3600:
        deb, _f = saison_bornes(); today = aujourdhui()
        p = kv_get("prog:cup"); d = deb if not p else max(deb, jour_plus(p, -5))
        if safe(sync_coupes, d, jour_plus(today, 10)) is not None: kv_set("prog:cup", today)
        CUP["t"] = time.time()
    if time.time() - FONDM["t"] > 7200 and all(E[x].sync.get("init") for x in LG_EU):   # championnats des clubs etrangers
        deb, _f = saison_bornes()
        safe(sync_fond, deb, aujourdhui()); FONDM["t"] = time.time()
    r = safe(details_manquants, 40) or (0, 0)
    COL["det_reste"] = r[1]
    safe(compos_proches)
    if all(E[lg].sync.get("init") for lg in LG_IDS) and r[1] == 0 and time.time() - COL["suivi_t"] > (20 if SUIVI["reste"] > 0 else 240):
        safe(suivi, 250); COL["suivi_t"] = time.time()
        for lg in LG_IDS: safe(fiabilite, lg)
    settle()
    safe(fpr_fond)        # pronostics du site : figes a l'heure, verifies apres les matchs
    safe(fc_fin_saison)
    safe(photos_fond_lancer)   # photos Wikipedia preparees a l'avance (a part, sans ralentir le cycle)
def collecte():
    time.sleep(1)
    try: charger()
    except Exception as e: print("chargement base KO", e); COL["err"] = str(e)[:160]
    while True:
        t0 = time.time(); COL["etat"] = "en cours"
        try: cycle()
        except Exception as e:
            COL["err"] = (type(e).__name__ + " " + str(e))[:160]; print("cycle KO", type(e).__name__, e)
        COL.update({"cycle": COL["cycle"] + 1, "t": time.time(), "etat": "en pause"})
        _pause(max(3.0, 20.0 - (time.time() - t0)) if COL["det_reste"] == 0 else 2.0)
def _pause(sec):
    """La pause entre deux tours : pendant un match, le score continue d'etre relu (toutes les 10 s)."""
    fin = time.time() + sec
    while True:
        r = fin - time.time()
        if r <= 0: return
        time.sleep(min(r, 2.0))
        for lg in LG_IDS:
            if E[lg].sync.get("init"): safe(live_ligue, lg)

# ---------------- robot anti-veille (OPTIONNEL : variable ROBOT=1) ----------------
# Attention : sur l'offre gratuite de Render, 2 sites eveilles 24 h/24 depassent les 750 h par mois.
ROBOT_ON = (os.environ.get("ROBOT") or "").strip() == "1"
ROB = {"n": 0, "ok": 0, "t": 0.0, "res": ""}
def robot():
    url = (os.environ.get("ROBOT_URL") or os.environ.get("RENDER_EXTERNAL_URL") or "").strip().rstrip("/")
    if not url.startswith("https://"): ROB["res"] = "adresse du site inconnue"; return
    while True:
        time.sleep(600)
        try:
            r = requests.get(url + "/ping", timeout=20); ROB["res"] = "OK" if r.status_code == 200 else "HTTP %d" % r.status_code
            ROB["ok"] += 1 if r.status_code == 200 else 0
        except Exception as e: ROB["res"] = type(e).__name__
        ROB["n"] += 1; ROB["t"] = time.time()
ROBOT_COMMUN = None   # foot branche dans le site hockey : c'est le robot du hockey qui garde tout eveille
def robot_mini():
    if ROBOT_COMMUN is not None:
        try: return ROBOT_COMMUN()
        except Exception as e: return {"ok": False, "txt": "Robot anti-veille du site hockey : état inconnu (" + type(e).__name__ + ")."}
    if not ROBOT_ON: return {"ok": True, "txt": "Robot anti-veille désactivé (normal sur l'offre gratuite) : le site s'endort après 15 min sans visite et rattrape tout au réveil."}
    if ROB["n"] == 0: return {"ok": True, "txt": "Robot anti-veille actif : première visite dans 10 min." + (" (" + ROB["res"] + ")" if ROB["res"] else "")}
    return {"ok": ROB["res"] == "OK", "txt": "Robot anti-veille actif : dernière visite " + ROB["res"] + "."}

# ===================== PRONOSTICS DU SITE (tout le foot) =====================
# Comme pour le hockey : les joueurs a tenter du jour (Buteur, Buteur ou passeur, Passeur decisif, Double,
# Buteur et passeur, 2 passes decisives ou +), une rubrique « Decisif 2 fois ou + », des grosses cotes en simple,
# des tickets prudents ~5 / ~10 / ~15 / ~20 / ~25 (un par cote, peu de joueurs) et des tickets ~30 / ~50 / ~100 / ~250 / ~500
# (un seul joueur par match). Les chances tiennent compte des RESULTATS REELS (ce qui passe vraiment, cas par cas).
# Une seule liste pour tout le foot : les 5 championnats et les 3 coupes d'Europe du jour, melanges.
# Recalcules jusqu'au debut du 1er match du jour, puis figes (ce sont eux qui comptent dans le bilan),
# et verifies tout seuls apres les matchs : passe, rate, ou rembourse (joueur absent ; remplacant pour
# « Buteur ou passeur », « Passeur decisif », « Buteur et passeur » et « 2 passes », comme la regle Unibet « Rembourse si non titulaire »).
# Cotes : les vraies cotes Unibet quand ses paris joueurs sont lus (pages publiques), sinon estimees.
FPR_LG = "foot"
FPR_M = (("b", "but", 0, "Buteur"), ("d", "dec", 2, "Buteur ou passeur"), ("a", "passe", 1, "Passeur décisif"), ("2", "dbl", 3, "Doublé (2 buts)"),
         ("e", "et", 4, "Buteur et passeur"), ("p", "p2", 5, "2 passes décisives ou +"))      # e et p : decisif 2 fois (paris Unibet)
FPR_LAB = {k: l for k, _f, _i, l in FPR_M}
FPR_MIN = {"b": 20, "d": 30, "a": 15, "2": 6, "e": 6, "p": 3}      # % minimum pour etre propose
FPR_TIT = ("d", "a", "e", "p")      # paris rembourses si le joueur n'est pas titulaire (regle Unibet)
FPR_MINS = 55             # minutes prevues : en dessous, sa place de titulaire est trop incertaine
FPR_GAMMA = 0.88          # marge des sites : la chance « cachee » dans la cote = p puissance 0,88
FPR_EVMIN = 0.70          # vraie cote Unibet : chance x cote d'au moins 0,70 (sinon la cote paie bien trop peu pour la chance que voit le site)
FPR_KB = 40.0; FPR_KR = 12.0; FPR_KM = 30.0
FPR_BANDES = ((0, 10), (10, 20), (20, 30), (30, 40), (40, 50), (50, 60), (60, 70), (70, 101))
FPR_CIBLES = (("c5", 5.0), ("c10", 10.0), ("c15", 15.0), ("c20", 20.0), ("c25", 25.0), ("c30", 30.0), ("c50", 50.0), ("c100", 100.0), ("c250", 250.0), ("c500", 500.0))      # les anciens tickets (jusqu'au 23/12/2026) : seulement pour regler et compter ceux deja gardes
FPR_LEGK = ("pid", "n", "eq", "opp", "dom", "mid", "cp", "ph", "h", "utc", "k", "pf", "pe", "p0", "c", "ub", "pep")
FPR_SECTIONS = (("surs", "Les plus sûrs", "de grosses chances, une petite cote : l'idéal pour débuter", lambda x: x["pe"] >= 45 and x["c"] >= 1.25, 4),
                ("buteurs", "Buteurs à tenter", "marque au moins un but pendant le match", lambda x: x["k"] == "b" and x["pe"] >= 28, 4),
                ("dec2", "Décisif 2 fois ou +", "au moins 2 actions décisives : doublé, but + passe, ou 2 passes décisives", lambda x: x["k"] in ("2", "e", "p") and x["pe"] >= 8 and x["c"] <= 15, 3),
                ("pep", "\U0001F48E Pépites", "un petit % mais une vraie occasion aujourd'hui (le joueur 💎 des matchs) : grosse cote, ça passe moins souvent, mais ça paie bien",
                 lambda x: bool(x.get("pep")) and x["c"] >= FPEP_C, 4),
                ("c2", "Cote autour de 2", "un seul pari, cote de 1,75 à 2,40 : ça passe à peu près 1 fois sur 2", lambda x: 1.75 <= x["c"] < 2.45 and x["pe"] >= 33, 3, "≈ 2", 2.0),
                ("c3", "Cote autour de 3", "un seul pari, cote de 2,55 à 3,70 : ça passe à peu près 1 fois sur 3", lambda x: 2.55 <= x["c"] < 3.75 and x["pe"] >= 22, 3, "≈ 3", 3.0),
                ("c4", "Cote 4 et plus", "plus risqué, plus gros gain : ça passe 1 fois sur 4 ou moins", lambda x: 3.75 <= x["c"] <= 12 and x["pe"] >= 9, 3, "4 +", 5.0))
FPR_GROUPE = {"c2": "cotes", "c3": "cotes", "c4": "cotes"}
# -- pepites dans les pronos : le petit % qui a une vraie occasion aujourd'hui (calcule pour les matchs) --
FPEP_ICO = "\U0001F48E"
FPEP_K = {"b": "b", "a": "a", "p": "d"}      # pepite (but, passe, decisif) -> pari (buteur, passeur, buteur ou passeur)
FPEP_C = 2.0          # case pepites : cote d'au moins 2
_fpep_st = [0, 0, 0]  # aujourd'hui : pepites reperees, paris possibles, avec cote Unibet
_fpep_m = {"t": 0.0, "s": ""}
def _fpep_mesure():
    """Ce que le site a deja mesure sur toutes ses pepites (suivi des joueurs, toutes competitions) : une phrase pour la case (gardee 10 min)."""
    if _fpep_m["s"] and time.time() - _fpep_m["t"] < 600: return _fpep_m["s"]
    n = ok = 0; att = 0.0
    try:
        for pb, pa, pp, g, a, pep in DB.q("SELECT pb,pa,pp,g,a,pep FROM ft_pj WHERE jou=1 AND pep>0 ORDER BY date DESC LIMIT 20000", (), "all") or []:
            g, a, pep = int(g or 0), int(a or 0), int(pep or 0)
            for bit, v, o in ((1, pb, g > 0), (2, pa, a > 0), (4, pp, g + a > 0)):
                if pep & bit: n += 1; ok += 1 if o else 0; att += float(v or 0)
    except Exception as e: print("pepites mesure KO", e)
    s_ = (" · le site mesure jour après jour si elles passent plus souvent qu'annoncé" if n < 20 else
          " · déjà mesuré par le site : %d pépites sur %d sont passées (%d\u00a0%%, on annonçait %d\u00a0%%)" % (ok, n, int(round(100.0 * ok / n)), int(round(att / n))))
    _fpep_m.update(t=time.time(), s=s_)
    return s_
FPR_LAMBDA = 0.4
FPR_VERBE = {"b": "a marqué", "d": "but ou passe décisive", "a": "au moins 1 passe décisive", "2": "au moins 2 buts", "e": "but et passe décisive", "p": "au moins 2 passes décisives"}
def _fpr_leg(x): return {k: x[k] for k in FPR_LEGK if k in x}
def _fpr_tks(D):
    """Tous les tickets d'un jour : (sorte, ticket). Aujourd'hui : D["tks"] ; avant le 23/12/2026 : D[ck] puis D["alt"][ck] (gardes pour le reglement et le bilan)."""
    for ck, _T in FPR_CIBLES:
        c = D.get(ck)
        if isinstance(c, dict): yield ck, c
        for t in ((D.get("alt") or {}).get(ck) or []):
            if isinstance(t, dict): yield ck, t
    yield from tickets.tous(D)
def _fpr_bande(v):
    for j, (a_, b_) in enumerate(FPR_BANDES):
        if a_ <= v < b_: return j
    return len(FPR_BANDES) - 1
def fpr_arrondi(c):
    s = 0.01 if c < 2 else (0.05 if c < 4 else (0.1 if c < 10 else (0.5 if c < 20 else 1.0)))
    return round(round(c / s) * s, 2)
def fpr_cote(pb):
    """Cote qu'afficherait a peu pres un site de paris pour une chance pb (entre 0 et 1), marge comprise."""
    q = max(0.012, min(0.97, float(pb))) ** FPR_GAMMA
    return max(1.05, min(50.0, fpr_arrondi(1.0 / q)))
def _fpr_ok(k, g, a):
    if k == "e": return g > 0 and a > 0
    if k == "p": return a >= 2
    return g > 0 if k == "b" else (a > 0 if k == "a" else (g + a > 0 if k == "d" else g >= 2))
def _fpr_avantage(x, T):
    """Chance vue par le site / chance que suppose le site de paris (sans sa marge), moins un petit ecart a la cote visee."""
    return tickets.prudent(x) / max(0.5, float(x.get("pb") or x["pe"])) - FPR_LAMBDA * abs(math.log(max(1.01, x["c"]) / T))
def _fpr_f1(v): return ("%.1f" % v).replace(".", ",")

# -- regularite de la saison : ses matchs joues, toutes competitions suivies par le site --
def fpr_regul(pid, D):
    pid = str(pid); rows = []; vus = set()
    for x in LG_IDS:
        for r in index(x)["j"].get(pid, ()):
            if r[J_DATE] < D and r[J_MIN] > 0 and r[J_EID] not in vus:
                vus.add(r[J_EID]); rows.append(r)
    if not rows: return None
    rows.sort(key=lambda r: r[J_DATE], reverse=True)
    def hits(L): return [sum(1 for r in L if r[J_G] > 0), sum(1 for r in L if r[J_A] > 0), sum(1 for r in L if r[J_G] + r[J_A] > 0), sum(1 for r in L if r[J_G] >= 2),
                         sum(1 for r in L if r[J_G] > 0 and r[J_A] > 0), sum(1 for r in L if r[J_A] >= 2)]
    return {"n": len(rows), "h": hits(rows), "t": [sum(r[J_G] for r in rows), sum(r[J_A] for r in rows)], "n10": min(10, len(rows)), "h10": hits(rows[:10])}
def _fpr_freg(R, i):
    """Regularite : reussites reelles / reussites qu'aurait donnees le hasard avec la meme moyenne (avec prudence)."""
    if not R or (R.get("n") or 0) < 5: return 1.0
    if i >= len(R["h"]): return 1.0
    n = float(R["n"]); g, a = R["t"]; h = R["h"][i]; lg_, la_ = g / n, a / n
    if i == 4: e = n * (1 - math.exp(-lg_)) * (1 - math.exp(-la_))                # but et passe
    else:
        lam = (lg_, la_, lg_ + la_, lg_, 0, la_)[i]
        e = n * ((1 - math.exp(-lam)) if i < 3 else (1 - math.exp(-lam) * (1 + lam)))      # 1 fois ou + / 2 fois ou +
    return max(0.88, min(1.12, (h + FPR_KR) / (e + FPR_KR)))

# -- ce que nos % de chaque tranche ont vraiment donne (suivi des joueurs, tout le foot) --
_fprc = {"t": 0.0, "d": None}
FPR_SQLB = "CASE WHEN {c}<10 THEN 0 WHEN {c}<20 THEN 1 WHEN {c}<30 THEN 2 WHEN {c}<40 THEN 3 WHEN {c}<50 THEN 4 WHEN {c}<60 THEN 5 WHEN {c}<70 THEN 6 ELSE 7 END"
def _sql_hors_petits():
    """Morceau de requete : les cas de Coupe de France des joueurs de clubs hors des 5 grands championnats sont laisses de cote."""
    ids = sorted(t for t in _dom_maj()["m"] if re.match(r"^[0-9]+$", str(t)))
    cn = ",".join("'%s'" % x for x in LG_IDS if est_cn(x))
    if not cn: return ""
    return " AND (lg NOT IN (" + cn + ")" + (" OR tid IN (" + ",".join("'%s'" % t for t in ids) + "))" if ids else ")")
def _fnc_preuve():
    """Nouveau calcul : {pari: {"tr": [[de, a, cas, annonce, arrive], ...]}}, mesure sur les matchs de la saison rejoues sans connaitre le resultat (None : ancien calcul)."""
    return (FC.S.preuve or {}).get("k") if nc_ok() else None
def _saison_txt(d):
    """« 2026-12-21 » -> « 2026-27 »."""
    try: an = int(str(d)[:4]) - (0 if int(str(d)[5:7]) >= 7 else 1); return "%d-%02d" % (an, (an + 1) % 100)
    except Exception: return ""
def _fnc_tranche(k, v):
    """Ligne de la preuve pour ce type de pari et ce % : [de, a, cas, annonce, arrive] ou None."""
    K_ = (_fnc_preuve() or {}).get(k) or {}
    for z in K_.get("tf") or K_.get("tr") or []:
        if z[0] <= v < z[1] or (z[1] >= 100 and v >= z[0]): return z
    return None
def fpr_calib():
    """Par type de pari et par tranche de % : [reussites, chances annoncees (somme), cas].
    Passeur et Buteur ou passeur : seulement les joueurs restes au moins 46 min (presque toujours les titulaires,
    comme la regle Unibet « rembourse si non titulaire »). Buteur et Double : tous ceux qui ont joue."""
    o = _fprc
    if o["d"] is not None and time.time() - o["t"] < 1800: return o["d"]
    C = {k: [[0, 0.0, 0] for _ in FPR_BANDES] for k, _f, _i, _l in FPR_M}
    try:
        debut = jour_plus(aujourdhui(), -400)
        for k, col, ok, xtra in (("b", "pb", "g>0", ""), ("a", "pa", "a>0", " AND mins>=46"), ("d", "pp", "g+a>0", " AND mins>=46"), ("2", "p2", "g>=2", ""),
                                 ("e", "(pb*pa/100.0)", "g>0 AND a>0", " AND mins>=46")):      # 2 passes ou + : pas de % enregistre, pas de correction
            q = ("SELECT " + FPR_SQLB.format(c=col) + " AS bd,SUM(CASE WHEN " + ok + " THEN 1 ELSE 0 END),SUM(" + col + "),COUNT(*) FROM ft_pj "
                 "WHERE jou=1 AND " + col + " IS NOT NULL AND date>=?" + xtra + _sql_hors_petits() + " GROUP BY bd")
            for bd, n_ok, s_p, n in DB.q(q, (debut,), "all") or []:
                j = int(bd or 0)
                if 0 <= j < len(FPR_BANDES): C[k][j] = [int(n_ok or 0), float(s_p or 0) / 100.0, int(n or 0)]
    except Exception as e:
        print("pronostics foot : suivi par tranche KO", e)
        if o["d"] is not None:
            o["t"] = time.time() - 1500; return o["d"]
    o.update(d=C, t=time.time())
    return C
def fpr_tranches():
    """Pour la page : par type de pari, ce que nos % de chaque tranche ont vraiment donne (nouveau calcul : matchs rejoues ; ancien : 30 cas suivis au moins)."""
    K_ = _fnc_preuve()
    if K_: return {k: [[z[0], z[1], z[3], z[4], z[2]] for z in v.get("tr") or []] for k, v in K_.items()}
    C = fpr_calib(); out = {}
    for k, _f, _i, _lab in FPR_M:
        L = []
        for j, (a_, b_) in enumerate(FPR_BANDES):
            o, e, n = C[k][j]
            if n >= 30: L.append([a_, min(b_, 100), round(100.0 * e / n, 1), round(100.0 * o / n, 1), n])
        if L: out[k] = L
    return out
# -- RESULTATS REELS (tout le foot) : ce qui passe vraiment, sans idee toute faite --
# Pour chaque type de pari, on reprend TOUS les cas suivis par le site (chaque joueur, chaque match : le % qu'on annoncait
# avant le match, puis ce qui s'est vraiment passe) et on mesure, situation par situation, si ca passe plus ou moins
# souvent qu'annonce : la tranche de %, le genre de match (defense adverse, buts attendus, favori...), le role du joueur,
# le contexte de son equipe, et le joueur lui-meme (ceux qui passent souvent quand on ne l'attend pas, ceux qui ratent souvent).
# On ne decide pas a l'avance ce qui « devrait » marcher : ce sont les resultats qui parlent.
# Tout est estime ENSEMBLE (deux situations qui vont souvent ensemble ne comptent pas deux fois) et avec prudence :
# peu de cas -> presque pas de correction ; beaucoup de cas -> ce sont les resultats qui decident.
FRR_BANDES = ((0, 5), (5, 10), (10, 15), (15, 20), (20, 25), (25, 30), (30, 35), (35, 40), (40, 50), (50, 60), (60, 70), (70, 101))
FRR_K = {"bd": 25.0, "sit": 30.0, "cx": 30.0, "j": 8.0}      # prudence, en « reussites attendues », par famille
FRR_LIM = {"bd": (0.7, 1.4), "sit": (0.75, 1.35), "cx": (0.8, 1.25), "j": (0.65, 1.5)}
FRR_TOT = (0.6, 1.6)      # toutes les corrections des resultats reels reunies
FRR_IT = 3; FRR_MAXL = 20000
# type de pari -> (colonne du % enregistre, reussi ?, seulement les joueurs restes au moins 46 min ?) ; « but et passe » et « 2 passes » : pas de % enregistre
FRR_T = {"b": (8, lambda g, a: g > 0, False), "a": (9, lambda g, a: a > 0, True), "d": (10, lambda g, a: g + a > 0, True), "2": (11, lambda g, a: g >= 2, False)}
FRR_CX = frozenset(("attfort", "attfaible", "advmieux", "advmoins", "forme", "mal", "advmal", "advmaint", "advventre", "eur"))
# references (pas d'etiquette) : a l'exterieur, titulaire probable, attaquant, match « moyen » -> chaque etiquette se compare a elles
FRR_LAB = {"dom": "à domicile", "inc": "pas sûr d'être titulaire", "D": "défenseur", "M": "milieu",
           "perm": "défense adverse perméable", "solide": "défense adverse solide", "ouvert": "beaucoup de buts attendus pour son équipe",
           "ferme": "peu de buts attendus pour son équipe", "fav": "son équipe favorite", "outs": "son équipe outsider",
           "fat": "son équipe enchaîne les matchs", "advfat": "l'adversaire enchaîne les matchs",
           "attfort": "son équipe a une des meilleures attaques", "attfaible": "son équipe a une des attaques les plus faibles",
           "advmieux": "adversaire bien mieux classé", "advmoins": "adversaire bien moins bien classé", "forme": "son équipe en forme",
           "mal": "son équipe en difficulté", "advmal": "l'adversaire en difficulté", "advmaint": "l'adversaire joue le maintien",
           "advventre": "l'adversaire n'a plus rien à jouer", "eur": "son équipe joue aussi la Coupe d'Europe"}
def _frr_bd(v):
    for j, (a_, b_) in enumerate(FRR_BANDES):
        if a_ <= v < b_: return j
    return len(FRR_BANDES) - 1
def _frr_fam(c): return "j" if c.startswith("j:") else ("bd" if c.startswith("bd") else ("cx" if c in FRR_CX else "sit"))
def _frr_cles(x, Q):
    """Les etiquettes d'un cas (ligne du suivi ou pari du jour) : situation du match, role, contexte de l'equipe, le joueur."""
    k = [c for c in _pep_facteurs(x, Q) if c not in ("tit", "inc")]      # domicile, defense adverse, buts attendus, fatigue, favori/outsider
    if x.get("tit") != 1: k.append("inc")
    if x.get("pos") in ("D", "M"): k.append(x["pos"])
    k += [c for c in (x.get("ck") or []) if c in FRR_CX]
    if x.get("pid"): k.append("j:" + str(x["pid"]))
    return k
def _frr_situ(r, cote):
    """La situation d'une equipe pour ce match, calculee comme dans le suivi des joueurs (_lignes_pj)."""
    try: cxj = _cx_j(r, cote)
    except Exception: cxj = {}
    try: oga = _oga(r, cote)
    except Exception: oga = None
    return {"dom": 1 if cote == "h" else 0, "xg": r.get("xh") if cote == "h" else r.get("xa"), "oga": oga, "pw": r.get("p1") if cote == "h" else r.get("p2"),
            "rep": cxj.get("rep"), "orep": cxj.get("orep"), "ck": _rq_cles_cx_j(cxj)}
def _frr_modele():
    M = {"n": 0, "Q": None, "t": {}}
    debut = jour_plus(aujourdhui(), -400)
    try:
        rows = DB.q("SELECT pid,nom,dom,pos,tit,xg,oga,pw,pb,pa,pp,p2,g,a,mins,k,lg FROM ft_pj WHERE jou=1 AND pb IS NOT NULL AND date>=?" + _sql_hors_petits() + " ORDER BY date DESC LIMIT " + str(FRR_MAXL),
                    (debut,), "all") or []
    except Exception as e:
        print("resultats reels foot lecture KO", e); rows = []
    R = []
    for r in rows:
        c = _jl(r[15]) or {}
        R.append({"pid": str(r[0]), "nom": r[1], "lg": r[16], "dom": r[2], "pos": r[3], "tit": r[4], "xg": r[5], "oga": r[6], "pw": r[7], "rep": c.get("rep"), "orep": c.get("orep"),
                  "ck": _rq_cles_cx_j(c), "r": r})
    M["n"] = len(R)
    if not R: return M
    Q, _vrai = _rq_Q(R); M["Q"] = Q; noms = {}; lgs = {}
    for x in R:
        x["kk"] = _frr_cles(x, Q)
        if x.get("nom") and x["pid"] not in noms: noms[x["pid"]] = str(x["nom"])[:40]; lgs[x["pid"]] = x.get("lg") or ""
    for k, (col, okf, tit46) in FRR_T.items():
        base = []; okl = []; idx = {}
        for x in R:
            r = x["r"]; v = int(r[col] or 0)
            if v <= 0: continue
            if tit46 and int(r[14] or 0) < 46: continue          # rembourse s'il n'est pas titulaire (regle Unibet) : pas compte
            n_ = len(base); base.append(min(0.95, v / 100.0)); okl.append(1 if okf(int(r[12] or 0), int(r[13] or 0)) else 0)
            for c in ["bd%d" % _frr_bd(v)] + x["kk"]: idx.setdefault(c, []).append(n_)
        if not base: continue
        fams = {f_: [c for c in idx if _frr_fam(c) == f_] for f_ in ("bd", "sit", "cx", "j")}
        L = {c: 1.0 for c in idx}; P_ = [1.0] * len(base)
        for _it in range(FRR_IT):
            for f_ in ("bd", "sit", "cx", "j"):
                K = FRR_K[f_]; lo_, hi_ = FRR_LIM[f_]
                for c in fams[f_]:
                    sub = idx[c]; old = L[c]
                    e_ = sum(min(0.97, base[n_] * P_[n_] / old) for n_ in sub); o_ = sum(okl[n_] for n_ in sub)
                    new = max(lo_, min(hi_, (o_ + K) / (e_ + K)))
                    if abs(new - old) > 1e-9:
                        r_ = new / old
                        for n_ in sub: P_[n_] *= r_
                        L[c] = new
        T = {"L": {c: round(l_, 3) for c, l_ in L.items() if abs(l_ - 1) >= 0.005}, "nb": len(base), "plus": [], "moins": [], "surp": [], "rates": [], "J": {}}
        for c in fams["sit"] + fams["cx"]:
            sub = idx[c]; n = len(sub); l_ = L[c]
            if n < 80 or abs(l_ - 1) < 0.04: continue
            o_ = sum(okl[n_] for n_ in sub); att = 100.0 * sum(base[n_] for n_ in sub) / n
            d = {"k": c, "lab": FRR_LAB.get(c, c), "m": round(l_, 3), "n": n, "att": round(att, 1), "reel": round(100.0 * o_ / n, 1)}
            (T["plus"] if l_ > 1 else T["moins"]).append(d)
        T["plus"].sort(key=lambda d: -d["m"]); T["moins"].sort(key=lambda d: d["m"])
        T["plus"] = T["plus"][:4]; T["moins"] = T["moins"][:4]
        for c in fams["j"]:
            l_ = L[c]
            if abs(l_ - 1) < 0.03: continue
            sub = idx[c]; o_ = sum(okl[n_] for n_ in sub); att = sum(base[n_] for n_ in sub); pid = c[2:]
            T["J"][pid] = [o_, len(sub), int(round(100.0 * att / len(sub)))]
            d = {"pid": pid, "n": noms.get(pid, ""), "lg": lgs.get(pid, ""), "o": o_, "sur": len(sub), "att": round(att, 1), "m": round(l_, 3)}
            if l_ >= 1.1 and o_ >= 3 and o_ >= att + 2: T["surp"].append(d)        # passe sans qu'on l'attende (vraiment plus que prevu)
            elif l_ <= 0.85 and att >= 3: T["rates"].append(d)                     # rate souvent (on en attendait au moins 3)
        T["surp"].sort(key=lambda d: (-d["m"], -d["o"])); T["rates"].sort(key=lambda d: (d["m"], -d["sur"]))
        T["surp"] = T["surp"][:4]; T["rates"] = T["rates"][:3]
        M["t"][k] = T
    return M
_frr = {}; _frr_lk = threading.Lock()
def fpr_reel():
    """Le modele des resultats reels (recalcule toutes les 30 min, en arriere-plan une fois le 1er calcul fait)."""
    c = _frr.get("d")
    if c and time.time() - c[0] < 1800: return c[1]
    if c:
        if _frr_lk.acquire(blocking=False):
            def job():
                try: _frr["d"] = (time.time(), _frr_modele())
                except Exception as e: print("resultats reels foot recalcul KO", e)
                finally: _frr_lk.release()
            try: threading.Thread(target=job, daemon=True).start()
            except Exception: _frr_lk.release()
        return c[1]
    try: M = _frr_modele()
    except Exception as e:
        print("resultats reels foot KO", type(e).__name__, e); M = {"n": 0, "Q": None, "t": {}}
    _frr["d"] = (time.time(), M)
    return M
def _frr_app(p, m):
    """Applique la correction m au « rythme » de reussite (comme un nombre de buts attendus multiplie par m) :
    pour un petit % c'est presque p x m ; pour un gros %, ca monte moins vite (un 60 % ne devient jamais 95 %)."""
    p = max(0.0, min(0.97, float(p)))
    return 1.0 - (1.0 - p) ** m if p > 0 else 0.0
def _frr_lift(M, k, v, kk):
    """Par combien les resultats reels multiplient la chance de ce pari, et les etiquettes qui comptent le plus (None : pas de modele pour ce pari)."""
    T = ((M or {}).get("t") or {}).get(k)
    if not T: return None, []
    L = T["L"]; m = 1.0; det = []
    for c in ["bd%d" % _frr_bd(v)] + list(kk):
        l_ = L.get(c)
        if l_ is None: continue
        m *= l_
        if abs(l_ - 1) >= 0.03: det.append((c, l_))
    det.sort(key=lambda z: -abs(math.log(z[1])))
    return max(FRR_TOT[0], min(FRR_TOT[1], m)), det
def _frr_lab(M, k, c):
    if c.startswith("j:"):
        J = ((((M or {}).get("t") or {}).get(k) or {}).get("J") or {}).get(c[2:])
        return "lui-même : %d fois sur %d alors qu'on l'annonçait à %d\u00a0%%" % (J[0], J[1], J[2]) if J else "lui-même"
    if c.startswith("bd"):
        a_, b_ = FRR_BANDES[int(c[2:])]
        return "nos %% de %d à %d\u00a0%%" % (a_, min(b_, 100))
    return FRR_LAB.get(c, c)
def _frr_txt(M, k, m, det):
    """Une phrase simple : ce que disent les resultats reels pour ce pari."""
    if abs(m - 1) < 0.04: return None
    up = m > 1; L = [_frr_lab(M, k, c) for c, l_ in det if (l_ > 1) == up][:2]
    return ("Résultats réels : les cas comme le sien passent %s souvent qu'annoncé (%s%d\u00a0%%)" % ("plus" if up else "moins", "+" if up else "\u2212", int(round(abs(m - 1) * 100)))) + (" : " + ", ".join(L) if L else "")
def fpr_reel_resume():
    """Pour la page : ce qui passe le plus, le moins, et les joueurs qui surprennent (par type de pari)."""
    M = fpr_reel(); out = {"n": M.get("n", 0), "t": {}}
    for k, _f, _i, _l in FPR_M:
        T = (M.get("t") or {}).get(k)
        if not T: continue
        o = {"nb": T["nb"]}
        for z in ("plus", "moins"):
            if T[z]: o[z] = [[d["lab"], int(round((d["m"] - 1) * 100)), d["n"]] for d in T[z][:3]]
        su = [d for d in T["surp"] if d.get("n")][:3]; ra = [d for d in T["rates"] if d.get("n")][:2]      # sans nom connu : on ne l'affiche pas
        if su: o["surp"] = [[d["n"], d["o"], d["sur"], int(round(100 * d["att"] / d["sur"])) if d["sur"] else 0, d["pid"], d.get("lg") or ""] for d in su]
        if ra: o["rates"] = [[d["n"], d["o"], d["sur"], int(round(100 * d["att"] / d["sur"])) if d["sur"] else 0, d["pid"], d.get("lg") or ""] for d in ra]
        if len(o) > 1: out["t"][k] = o
    return out
def fpr_diag_rr():
    """Ligne du diagnostic : ce que disent les resultats reels (tout le foot)."""
    if _fnc_preuve(): return "pas utilisé : avec le nouveau calcul, tout est déjà dans le %"
    c = _frr.get("d")
    if not c: return "pas encore calculé"
    M = c[1]; T = M.get("t") or {}
    if not T: return "%d cas suivis : pas encore assez pour conclure" % M.get("n", 0)
    P = []
    for k, _f, _i, lab in FPR_M:
        t = T.get(k)
        if not t: continue
        s = "%s : %d cas" % (lab, t["nb"])
        if t["plus"]: s += ", passe plus : %s %+d\u00a0%%" % (t["plus"][0]["lab"], int(round((t["plus"][0]["m"] - 1) * 100)))
        if t["moins"]: s += ", passe moins : %s %+d\u00a0%%" % (t["moins"][0]["lab"], int(round((t["moins"][0]["m"] - 1) * 100)))
        if t["surp"]: s += ", %d joueur(s) qui surprennent" % len(t["surp"])
        P.append(s)
    return "%d cas suivis · " % M.get("n", 0) + " · ".join(P)
# -- pourquoi ce joueur (phrases simples) --
def _fmille(n): return "{:,}".format(int(n)).replace(",", "\u202f")
def _fpr_why(p, k, i, R, cb, a_b, xg, pep):
    w = []
    if R and (R.get("n") or 0) >= 5:
        n = R["n"]; h = R["h"][i]
        s = "Cette saison : %s dans %d de ses %d matchs (%d\u00a0%%)" % (FPR_VERBE[k], h, n, int(round(100.0 * h / n)))
        if R.get("n10", 0) >= 5: s += " · %d sur ses %d derniers" % (R["h10"][i], R["n10"])
        w.append(s)
    z = _fnc_tranche(k, float((p.get("pr") or {}).get(k) or 0)) if p.get("pr") else None
    if z and z[2] >= 100:
        w.append("Sur %s cas de matchs rejoués où le site disait %s, c'est passé %d\u00a0%% du temps" % (_fmille(z[2]), "%d\u00a0%% ou plus" % z[0] if z[1] >= 100 else "%d à %d\u00a0%%" % (z[0], z[1]), int(round(z[4]))))
    if cb and cb[2] >= 30:
        w.append("Nos %% de %d à %d\u00a0%% en « %s » ont passé %d\u00a0%% du temps (%d cas suivis)" % (a_b[0], min(a_b[1], 100), FPR_LAB[k], int(round(100.0 * cb[0] / cb[2])), cb[2]))
    if p.get("off") == 1: w.append("Titulaire dans la composition officielle")
    if p.get("pen") and k != "a": w.append("Il tire les penaltys de son équipe")
    if xg is not None and xg >= 1.8: w.append("Son équipe devrait marquer beaucoup (%s buts prévus)" % _fpr_f1(xg))
    if pep: w.append("Pépite du site pour ce match")
    return w[:5]

# ---------- Unibet : les joueurs et les cotes vraiment proposes (foot) ----------
# Pages publiques de unibet.fr, comme un visiteur : la page de chaque competition du jour, puis celle de chaque match.
# (unibet.fr/robots.txt n'interdit que les adresses internes /api/, /lvs-api/... qu'on n'utilise pas.)
# En tache de fond, au plus toutes les 30 minutes, avec une pause entre 2 pages. UNIBET=0 dans Render pour couper.
FUB_ON = (os.environ.get("UNIBET") or "1").strip() != "0"
FUB_BASE = (os.environ.get("UNIBET_BASE") or "https://www.unibet.fr").strip().rstrip("/")      # ne pas toucher (sert aux tests)
FUB_HDR = {"User-Agent": "Mozilla/5.0 (compatible; FootAnalyzer/1.0)", "Accept-Language": "fr-FR,fr;q=0.9"}
FUB_TTL = 1800; FUB_TTL_KO = 600; FUB_MIN = 600; FUB_PAUSE = float(os.environ.get("UNIBET_PAUSE") or 1.5); FUB_GARDE = 3 * 3600; FUB_MAXP = 45
# competition : (page Unibet, page du pays pour la retrouver si son adresse change, forme de son adresse)
FUB_LIGUES = {"l1": ("/paris-football/france/ligue-1-mcdonalds", "/paris-football/france", r"^ligue-1(-|$)"),
              "liga": ("/paris-football/espagne/laliga", "/paris-football/espagne", r"^(la)?liga$"),
              "pl": ("/paris-football/angleterre/premier-league", "/paris-football/angleterre", r"^premier-league$"),
              "bl": ("/paris-football/allemagne/bundesliga-1", "/paris-football/allemagne", r"^bundesliga(-1)?$"),
              "sa": ("/paris-football/italie/serie-a", "/paris-football/italie", r"^serie-a$"),
              "ucl": ("/paris-football/coupes-d-europe/ligue-des-champions", "/paris-football/coupes-d-europe", r"^ligue-des-champions$"),
              "uel": ("/paris-football/coupes-d-europe/ligue-europa", "/paris-football/coupes-d-europe", r"^ligue-europa$"),
              "uecl": ("/paris-football/coupes-d-europe/ligue-conference", "/paris-football/coupes-d-europe", r"conference"),
              "cdf": ("/paris-football/france/coupe-de-france-fff", "/paris-football/france", r"^coupe-de-france")}
# noms francais d'Unibet -> noms d'ESPN (mots), et petits mots sans importance
FUB_ALIAS = (("paris sg", "paris saint germain"), ("psg", "paris saint germain"), ("man utd", "manchester united"), ("man city", "manchester city"),
             ("utd", "united"), ("st", "saint"), ("naples", "napoli"), ("rome", "roma"), ("athenes", "athens"), ("francfort", "frankfurt"), ("cologne", "koln"),
             ("koeln", "koln"), ("mayence", "mainz"), ("fribourg", "freiburg"), ("augsbourg", "augsburg"), ("breme", "bremen"), ("hambourg", "hamburg"),
             ("bologne", "bologna"), ("turin", "torino"), ("parme", "parma"), ("come", "como"), ("venise", "venezia"), ("pise", "pisa"), ("majorque", "mallorca"),
             ("grenade", "granada"), ("barcelone", "barcelona"), ("valence", "valencia"), ("seville", "sevilla"), ("lisbonne", "lisbon"), ("munchen", "munich"),
             ("rennais", "rennes"), ("lyonnais", "lyon"), ("brestois", "brest"), ("glasgow", ""), ("bergame", ""))
FUB_STOP = {"fc", "cf", "ac", "as", "sc", "afc", "ssc", "ss", "us", "sv", "vfb", "vfl", "tsg", "rc", "rcd", "ogc", "osc", "club", "de", "del", "la", "le", "les",
            "the", "calcio", "cd", "ud", "sd", "fk", "sk", "bk", "stade", "olympique", "1", "04", "05", "1846", "1899", "1900", "1907", "1909", "hotspur", "albion",
            "wanderers", "and", "et", "hove"}
_fub = {"t": 0.0, "tok": 0.0, "ev": {}, "veut": None, "run": False, "ok": None, "err": "", "lu": 0, "np": 0, "ne": 0, "nv": 0, "nl": 0, "paths": {}, "sans": []}
def _fub_norm(s): return _sans_acc(s)
def _fub_toks(s):
    s = " " + _fub_norm(s) + " "
    for a_, b_ in FUB_ALIAS: s = s.replace(" " + a_ + " ", " " + b_ + " ")
    return [t for t in s.split() if t not in FUB_STOP]
def _fub_tok_ok(u, e):
    if u == e: return True
    if len(u) == 1: return e.startswith(u)          # initiale : « Nottingham F »
    if len(u) >= 3 and e.startswith(u): return True
    if len(e) >= 3 and u.startswith(e): return True
    n = 0
    while n < min(len(u), len(e)) and u[n] == e[n]: n += 1
    return n >= 3 and n >= 0.75 * min(len(u), len(e))
def _fub_sim(U, Es):
    """Ressemblance entre un nom d'equipe Unibet (mots) et les noms ESPN de l'equipe : 0 a 1."""
    best = 0.0
    for E_ in Es:
        if not U or not E_: continue
        vu = set(); ok = 0
        for u in U:
            for j, e in enumerate(E_):
                if j not in vu and _fub_tok_ok(u, e): vu.add(j); ok += 1; break
        best = max(best, ok / float(max(len(U), len(E_))))
    return best
def _fub_state(h):
    m = re.search(r'<script id="serverApp-state" type="application/json">(.*?)</script>', h or "", re.S)
    if not m: return None
    s = m.group(1)
    for t in (s, s.replace("&q;", '"').replace("&s;", "'").replace("&l;", "<").replace("&g;", ">").replace("&a;", "&")):
        try: return json.loads(t)
        except Exception: pass
    return None
def _fub_garde(g):
    """Les seuls groupes de paris utiles d'une page de match (memes regles que fub_lire_match)."""
    gd = _fub_norm(g.get("description"))
    if gd.startswith(("1 n 2 90 min", "double chance 90 min", "buteurs double chance")): return True
    if any(x in gd for x in ("periode", "mi temps", "double", "triple", "coaching")): return False
    for m in g.get("markets") or []:
        md = _fub_norm(m.get("description"))
        if md in ("buteur", "buteurs", "buteur 2") or md.startswith(("joueur buteur ou passeur decisif", "joueur buteur et passeur decisif", "nbre de passes decisives")): return True
    return False
def _fub_evt(h):
    """Page d'un match Unibet -> le match et ses paris utiles (lu morceau par morceau si menage.py est la : une page de foot pese plusieurs Mo)."""
    if menage is not None: return menage.evenement(h, _fub_garde)
    evs = ((_fub_state(h) or {}).get("EventsDetail") or {}).get("events") or []
    return evs[0] if evs else None
def fub_liste(h, base):
    """Page d'une competition sur Unibet -> {id du match Unibet : (chemin de sa page, mots equipe 1, mots equipe 2)}"""
    out = {}
    for path, eid, slug in re.findall(r'(' + re.escape(base) + r'/(\d+)/([a-z0-9-]+))', h or ""):
        if "-vs-" not in slug or eid in out: continue
        a, b = slug.split("-vs-", 1)
        out[eid] = (path, _fub_toks(a), _fub_toks(b))
    return out
def fub_lire_match(h):
    """Page d'un match Unibet -> paris joueurs : {"start":..., "p":{nom normalise:{"n":nom,"b":cote,"d":...,"a":...,"2":...}}}"""
    ev = _fub_evt(h)
    if not ev: return None
    P = {}; R1 = {}; RDC = {}; DCB = []
    A = (ev.get("opponentA") or {}).get("label") or ""; B = (ev.get("opponentB") or {}).get("label") or ""
    nA, nB = _fub_norm(A), _fub_norm(B)
    def cote_(o):
        try: c_ = float(str(o.get("price") or "").replace(",", "."))
        except ValueError: return None
        return c_ if c_ >= 1.01 and not o.get("hidden") and not o.get("suspended") else None
    def cote_eq(t):           # « Liverpool » -> A, « N » -> N, « Tottenham » -> B
        t = _fub_norm(t)
        return "N" if t in ("n", "nul", "match nul") else ("A" if t and t == nA else ("B" if t and t == nB else None))
    for g in ev.get("groupedMarkets") or []:
        gd = _fub_norm(g.get("description"))
        if gd.startswith("1 n 2 90 min") or gd.startswith("double chance 90 min"):      # resultat du match (90 minutes)
            for m in (g.get("markets") or [])[:1]:
                if m.get("suspended"): continue
                for o in m.get("outcomes") or []:
                    c_ = cote_(o)
                    if not c_: continue
                    if gd.startswith("1 n 2"):
                        k_ = cote_eq(o.get("description"))
                        if k_: R1[k_] = c_
                    else:
                        ps = [cote_eq(x) for x in str(o.get("description") or "").split("/")]
                        if len(ps) == 2 and all(ps) and ps[0] != ps[1]: RDC["".join(sorted(ps, key="ANB".index))] = c_
            continue
        if gd.startswith("buteurs double chance"):        # « A.Isak ou B.Barcola » : il suffit que l'un des deux marque
            for m in g.get("markets") or []:
                if m.get("suspended") or _fub_norm(m.get("description")) != "double chance buteur": continue
                for o in m.get("outcomes") or []:
                    c_ = cote_(o); ps = [x.strip() for x in str(o.get("description") or "").split(" ou ")]
                    if c_ and len(ps) == 2 and all(ps) and len(DCB) < 300: DCB.append((ps[0][:40], ps[1][:40], c_))
            continue
        if any(x in gd for x in ("periode", "mi temps", "double", "triple", "coaching")): continue
        for m in g.get("markets") or []:
            if m.get("suspended"): continue
            md = _fub_norm(m.get("description")); k = None; plus = False
            if md in ("buteur", "buteurs") and gd.startswith("buteurs") and not gd.startswith("buteurs multiples"): k = "b"      # (« Buteurs » en Coupe de France)
            elif md == "buteur 2" and gd.startswith("buteurs multiples"): k = "2"
            elif md.startswith("joueur buteur ou passeur decisif"): k = "d"
            elif md.startswith("joueur buteur et passeur decisif"): k = "e"
            elif md.startswith("nbre de passes decisives") and gd.startswith("nombre de passes decisives"): k = "a"; plus = True
            if not k: continue
            for o in m.get("outcomes") or []:
                if o.get("hidden") or o.get("suspended"): continue
                nom = str(o.get("description") or "").strip(); kk = k
                if plus:
                    mm = re.match(r"^(.*\S)\s+(\d+)\s*\+$", nom)
                    if not mm or mm.group(2) not in ("1", "2"): continue
                    nom = mm.group(1); kk = "a" if mm.group(2) == "1" else "p"      # 1 passe ou + / 2 passes ou +
                kn = _fub_norm(nom)
                if not kn or kn.startswith("pas de but") or kn.startswith("aucun"): continue
                try: c = float(str(o.get("price") or "").replace(",", "."))
                except ValueError: continue
                if c < 1.01: continue
                P.setdefault(kn, {"n": nom[:40]})[kk] = c
    ix = {}; al = {}; ln = {}
    for key, v in P.items():
        fs = [key]
        if "," in v["n"]:        # « Nom, Prenom » : on essaie les 2 sens
            a_, b_ = v["n"].split(",", 1); k2 = _fub_norm(b_ + " " + a_)
            if k2 and k2 != key: al.setdefault(k2, key); fs.append(k2)
        for f_ in fs:
            t = f_.split()
            if len(t) >= 2: ix.setdefault((t[0][0], t[-1]), []).append((t[0], key))
            if t and len(t[-1]) >= 4: ln.setdefault(t[-1], []).append((len(t), key))
    return {"id": ev.get("id"), "start": str(ev.get("parsedStart") or ""), "lab": ("%s - %s" % (A, B))[:60], "p": P, "ix": ix, "al": al, "ln": ln,
            "r": R1 if len(R1) == 3 else {}, "rdc": RDC, "dcb": DCB}
def _fub_court(nom, court):
    """« A.Isak » (initiale + nom, ecrit par Unibet) = « Alexander Isak » ? (nom parfois coupe : « L.Williams-Barnet »)"""
    t = _fub_norm(court).split(); n = _fub_norm(nom).split()
    if len(t) < 2 or len(n) < 2 or len(t[0]) != 1 or n[0][0] != t[0]: return False
    r = " ".join(t[1:]); fam = " ".join(n[1:])
    return fam == r or fam.endswith(" " + r) or (len(r) >= 6 and fam.startswith(r))
def fub_dcb(M, na, nb):
    """Cote Unibet de la double chance buteur « na ou nb » (une seule paire possible, sinon rien)."""
    L = [c for u1, u2, c in (M or {}).get("dcb") or [] if (_fub_court(na, u1) and _fub_court(nb, u2)) or (_fub_court(na, u2) and _fub_court(nb, u1))]
    return L[0] if len(L) == 1 else None
def fub_joueur(M, nom):
    """Le joueur dans les paris Unibet du match : nom exact (sans accents) ; sinon meme nom de famille et prenom qui colle
    (initiale « K. Mbappe », ou debut du prenom « Mo » / « Mohamed ») ; sinon nom de famille seul quand l'un des 2 noms n'a qu'un mot
    (« Thiago » / « Igor Thiago »). Toujours un seul joueur possible : en cas de doute, rien (jamais la cote d'un autre joueur)."""
    if not M: return None
    k = _fub_norm(nom); o = M["p"].get(k) or M["p"].get((M.get("al") or {}).get(k) or "")
    if o: return o
    t = k.split()
    if len(t) >= 2:
        L = {key for p0, key in M["ix"].get((t[0][0], t[-1])) or [] if len(p0) == 1 or len(t[0]) == 1 or p0.startswith(t[0]) or t[0].startswith(p0)}
        if len(L) == 1: return M["p"][L.pop()]
    if t and len(t[-1]) >= 4:
        L = {key for n_, key in (M.get("ln") or {}).get(t[-1]) or [] if n_ == 1 or len(t) == 1}
        if len(L) == 1: return M["p"][L.pop()]
    return None
class _FubDown(Exception): pass          # Unibet ne repond pas du tout : inutile d'essayer les autres pages
def _fub_get(path):
    try: r = requests.get(FUB_BASE + path, headers=FUB_HDR, timeout=20)
    except Exception as e: raise _FubDown("pas de réponse d'Unibet (%s)" % type(e).__name__)
    if r.status_code != 200: raise Exception("HTTP %s sur %s" % (r.status_code, path[:70]))
    return getattr(r, "text", "") or ""
def _fub_noms(tid, lg):
    e = E[lg].eq.get(tid) or {}
    return [x for x in {tuple(_fub_toks(e.get("nom") or "")), tuple(_fub_toks(e.get("court") or ""))} if x]
def _fub_ligue(lg, lu):
    """La page Unibet d'une competition -> (liste des matchs, pages lues, erreur). Si son adresse a change : on la retrouve sur la page du pays."""
    page, pays, forme = FUB_LIGUES[lg]
    essais = [_fub["paths"].get(lg) or page]; err = ""; i = 0
    while i < len(essais) and i < 3:
        p = essais[i]; i += 1
        if lu: time.sleep(FUB_PAUSE)
        try: L = fub_liste(_fub_get(p), p)
        except _FubDown: raise
        except Exception as e: L = {}; err = str(e)[:120]
        lu += 1
        if L:
            _fub["paths"][lg] = p; return L, lu, ""
        if i == 1:          # 1er essai rate : on cherche l'adresse de la competition sur la page du pays
            time.sleep(FUB_PAUSE)
            try:
                h = _fub_get(pays)
                for s_ in re.findall(re.escape(pays) + r'/([a-z0-9-]+)"', h):
                    q = pays + "/" + s_
                    if re.search(forme, s_) and q not in essais: essais.append(q)
            except _FubDown: raise
            except Exception as e: err = str(e)[:120]
            lu += 1
    return {}, lu, err or "aucun match sur la page"
def _fub_maj(veut):
    """Tache de fond : la page Unibet de chaque competition du jour, puis la page de chaque match pas encore commence."""
    ev = {}; lu = 0; err = ""; sans = []; nl = 0; down = False
    try:
        now = maintenant(); par = {}
        for key, lg, eid, h, a, utc in veut:
            u = iso_utc(utc)
            if u and u > now: par.setdefault(lg, []).append((key, eid, h, a, u))
        for lg in [x for x in LG_IDS if x in par]:
            try: L, lu, e_ = _fub_ligue(lg, lu)
            except _FubDown as e:
                err = str(e)[:120]; lu += 1; break          # Unibet ne repond plus : on garde ce qui est deja lu, nouvel essai plus tard
            if not L:
                err = e_; sans.append(lg); continue
            nl += 1
            for key, eid, h, a, u in par[lg]:
                if lu >= FUB_MAXP: break
                Nh, Na = _fub_noms(h, lg), _fub_noms(a, lg); best = None
                for ueid, (path, ta, tb) in L.items():
                    s1, s2 = _fub_sim(ta, Nh), _fub_sim(tb, Na); s3, s4 = _fub_sim(ta, Na), _fub_sim(tb, Nh)
                    sc = max((s1 + s2) if min(s1, s2) >= 0.34 else 0, (s3 + s4) if min(s3, s4) >= 0.34 else 0)
                    if est_cn(lg) and sc < 1.0:      # Coupe de France : un petit club n'a pas toujours le meme nom ; un club ne joue qu'un match par tour (+ heure verifiee)
                        sc = max((s1 + s2) if max(s1, s2) >= 0.99 else 0, (s3 + s4) if max(s3, s4) >= 0.99 else 0)
                    if sc >= 1.0 and (best is None or sc > best[0]): best = (sc, path, (s3 + s4) > (s1 + s2))
                if not best: continue
                time.sleep(FUB_PAUSE)
                try: M = fub_lire_match(_fub_get(best[1])); lu += 1
                except _FubDown as e: err = str(e)[:120]; lu += 1; down = True; break
                except Exception as e: err = str(e)[:120]; lu += 1; continue
                if not M: continue
                t1 = iso_utc(M["start"].replace(".000Z", "Z")) if M["start"] else None
                if t1 and abs((t1 - u).total_seconds()) > 3 * 3600: continue      # memes equipes, un autre jour
                M["t"] = time.time(); M["inv"] = bool(best[2]); ev[key] = M
            if down: break
        if not nl: raise Exception(err or "aucune page Unibet lue")
        old = _fub["ev"]
        for v in veut:            # page d'un match ratee : on garde sa derniere lecture (moins de 3 h)
            o_ = old.get(v[0])
            if v[0] not in ev and o_ and (o_["p"] or o_.get("r") or o_.get("dcb")) and time.time() - o_.get("t", 0) < FUB_GARDE: ev[v[0]] = o_
        _fub.update(ev=ev, ok=True, err=err, tok=time.time(), lu=lu, nl=nl, sans=sans, np=sum(sum(len(v) - 1 for v in M_["p"].values()) for M_ in ev.values()),
                    ne=sum(1 for M_ in ev.values() if M_["p"]), nv=len(veut))
    except Exception as e:
        print("Unibet foot KO", e)
        _fub["ev"] = {k: v for k, v in _fub["ev"].items() if time.time() - v.get("t", 0) < FUB_GARDE}      # plus vieilles que 3 h : oubliees
        _fub.update(ok=False, err=str(e)[:160], lu=lu, nv=len(veut), ne=sum(1 for M_ in _fub["ev"].values() if M_["p"]),
                    np=sum(sum(len(v) - 1 for v in M_["p"].values()) for M_ in _fub["ev"].values()))
    finally:
        _fub.update(t=time.time(), run=False)
        if menage is not None: menage.rendre()
def fub_cotes(J):
    """Les paris Unibet des matchs du jour, lus en tache de fond et gardes 30 minutes. -> {"lg:id": paris}"""
    if not FUB_ON: return {}
    veut = tuple(sorted((lg + ":" + m["eid"], lg, m["eid"], m["h"], m["a"], m.get("utc") or "") for lg, m in J or [] if m.get("st") != "rep"))
    if not veut: return {}
    age = time.time() - _fub["t"]; ttl = FUB_TTL if _fub["ok"] else FUB_TTL_KO
    if not _fub["run"] and ((veut != _fub["veut"] and age > FUB_MIN) or age > ttl or _fub["veut"] is None):
        _fub.update(run=True, veut=veut); threading.Thread(target=_fub_maj, args=(veut,), daemon=True).start()
    ids = {v[0] for v in veut}
    return {k: e for k, e in _fub["ev"].items() if k in ids}
def fub_etat():
    if not FUB_ON: return {"on": False}
    o = {"on": True, "ok": bool(_fub["ev"]), "ne": _fub["ne"], "nv": _fub["nv"], "np": _fub["np"]}
    if _fub["tok"] and _fub["ev"]: o["h"] = datetime.fromtimestamp(_fub["tok"], FUSEAU).strftime("%H:%M")
    if _fub["ok"] is None: o["att"] = 1
    if _fub["ok"] is False: o["ko"] = 1
    return o

# ---------- les paris possibles du jour ----------
_fprub = {"m": False, "hors": [], "nr": [], "nl": []}
_fubt = {"j": "", "d": {}, "t": 0.0, "rt": None}      # toutes les vraies cotes du jour, pour « Mon ticket » ; rt : quels paris paient le mieux
def _fub_table(m, r, M):
    """Les vraies cotes Unibet d'un match : {id du joueur: [but, decisif, passe, double], "eq:<equipe>": [victoire, ne perd pas], "eq:N": [nul]}, 0 = pas propose."""
    T = {}
    for p in [p_ for c_ in ("jh", "ja") for p_ in r.get(c_) or []]:
        o = fub_joueur(M, p.get("nom") or "") if p.get("id") else None
        if o: T[str(p["id"])] = [round(float(o.get(k_) or 0), 2) for k_ in ("b", "d", "a", "2")]
    R1 = M.get("r") or {}; DC = M.get("rdc") or {}; inv = bool(M.get("inv"))
    for tid, s in ((m["h"], "B" if inv else "A"), (m["a"], "A" if inv else "B")):
        z = [round(float(R1.get(s) or 0), 2), round(float(DC.get("AN" if s == "A" else "NB") or 0), 2)]
        if any(z): T["eq:" + str(tid)] = z
    if R1.get("N"): T["eq:N"] = [round(float(R1["N"]), 2)]
    return T
def _fub_paie(m, r, M):
    """Un match : notre chance et la vraie cote de chaque pari, pour les joueurs presque surs de commencer et pour le resultat (victoire, nul, defaite)."""
    R = []
    for p in (r.get("jh") or []) + (r.get("ja") or []):
        if not p.get("id") or not p.get("pr") or p.get("off") == 0 or p.get("ab") or (p.get("off") != 1 and int(p.get("min") or 0) < FPR_MINS): continue
        o = fub_joueur(M, p.get("nom") or "") or {}
        X = dict(p["pr"], **(p.get("pt") or {})); R += [(k, float(X.get(k) or 0) / 100.0, o[k]) for k in ("b", "d", "a", "2") if o.get(k)]
    R1 = M.get("r") or {}; P = [r.get(k) for k in ("p1", "pn", "p2")]
    if None not in P and all(R1.get(s) for s in "ANB"): R += [("v", float(p) / 100.0, R1[s]) for p, s in zip(P, "BNA" if M.get("inv") else "ANB")]
    return R
def fpr_candidats(J, now=None):
    """Tous les paris possibles du jour (matchs pas encore commences), avec chance estimee et cote (Unibet ou estimee)."""
    now = now or maintenant()
    neuf = _fnc_preuve() is not None          # nouveau calcul : le % est deja juste (verifie sur des matchs rejoues), aucune correction a chercher dans le suivi
    C = {k: [[0, 0.0, 0] for _ in FPR_BANDES] for k, _f, _i, _l in FPR_M} if neuf else fpr_calib()
    RM = {} if neuf else fpr_reel(); Qr = RM.get("Q") or dict(Q_DEF)      # resultats reels (ce qui passe vraiment)
    try: MK = fpr_bilan().get("mk") or {}
    except Exception as e:
        print("pronostics foot bilan KO", e); MK = {}
    UBV = fub_cotes(J); ubm = any(M_["p"] for M_ in UBV.values())
    _fprub.update(m=ubm, hors=[], nr=[], nl=[])
    out = []; nm = 0; npp = [0, set(), set()]; UO = {}; PAIE = []
    for lg, m in J:
        if m.get("st") != "pre": continue
        u = iso_utc(m.get("utc"))
        if not u or now >= u - timedelta(minutes=5): continue
        r = safe(analyse_complet, lg, m)
        if not r: continue
        key = lg + ":" + m["eid"]
        M = UBV.get(key) if ubm else None
        T_ = safe(_fub_table, m, r, UBV[key]) if UBV.get(key) else None
        if T_: UO[str(m["eid"])] = T_; PAIE += safe(_fub_paie, m, r, UBV[key]) or []
        if ubm and not (M and M["p"]):
            _fprub["hors"].append(key); continue          # pas (encore) de paris joueurs sur Unibet pour ce match
        nm += 1; vus = set(); PEP = r.get("pep") or {}
        ph = phase_lab(lg, m) if est_eu(lg) else ""
        for cote, tid, opp in (("h", m["h"], m["a"]), ("a", m["a"], m["h"])):
            xg = r.get("xh") if cote == "h" else r.get("xa")
            sx = _frr_situ(r, cote)
            if est_cn(lg) and not dom_de(tid): continue        # Coupe de France : seulement les joueurs des grands championnats (assez de matchs pour un % fiable)
            PEPc = {FPEP_K[k_]: v_ for k_, v_ in (PEP.get(cote) or {}).items() if k_ in FPEP_K and isinstance(v_, dict) and v_.get("id")}
            npp[0] += len(PEPc)
            for p in r.get("j" + cote) or []:
                pid = str(p.get("id") or "")
                if not pid or p.get("off") == 0 or p.get("ab"): continue        # sur le banc (compo officielle) ou absent ces derniers matchs
                if p.get("off") != 1 and int(p.get("min") or 0) < FPR_MINS: continue
                o = fub_joueur(M, p.get("nom") or "") if M else None
                if o: vus.add(_fub_norm(o["n"]))
                if ubm and not o: continue                  # joueur absent des paris Unibet
                pk = {k_: v_ for k_, v_ in PEPc.items() if str(v_.get("id")) == pid}      # la pepite du site pour ce match (but, passe ou decisif)
                PRX = p.get("pr")          # nouveau calcul : les % exacts, sans correction ajoutee apres coup
                if not pk and not any((PRX[k] if PRX else int(p.get(f) or 0)) >= FPR_MIN[k] for k, f, _i, _l in FPR_M): continue
                R = fpr_regul(pid, m["date"])
                kr = _frr_cles(dict(sx, tit=1 if p.get("off") == 1 else p.get("tit"), pos=p.get("pos") or "", pid=pid), Qr)
                for k, f, i, lab in FPR_M:
                    pf = PRX[k] if PRX else int(p.get(f) or 0); ppk = False
                    if pf < FPR_MIN[k]:
                        if k in pk: ppk = True          # la pepite : seulement dans la case pepites et les tickets avec pepite
                        else: continue
                    if o is not None and not o.get(k): continue          # ce pari-la n'est pas propose sur Unibet
                    fr = _fpr_freg(R, i)
                    j = _fpr_bande(pf); cb = C[k][j]; fbd = max(0.8, min(1.2, (cb[0] + FPR_KB) / (cb[1] + FPR_KB)))
                    mk = MK.get(k) or [0, 0.0, 0]; fm = max(0.85, min(1.15, (mk[0] + FPR_KM) / (mk[1] + FPR_KM)))
                    fc = 1.0 if p.get("off") == 1 else (0.93 if est_cn(lg) else 0.97)        # composition officielle connue : un peu plus sur (Coupe de France : les gros clubs font tourner)
                    frr, det = _frr_lift(RM, k, pf, kr)       # resultats reels : tranche de %, situation, role, contexte, le joueur lui-meme
                    if frr is None:          # pas de modele pour ce pari (pas encore assez de cas, ou pas de % enregistre) : correction par tranche seule
                        lo, hi = pf / 100.0 * 0.75, pf / 100.0 * 1.25
                        p0 = min(0.95, max(lo, min(hi, pf / 100.0 * fr * fbd * fc)))
                    else:
                        lo, hi = pf / 100.0 * FRR_TOT[0], pf / 100.0 * FRR_TOT[1]      # ce sont les resultats reels qui decident, dans ces limites
                        p0 = min(0.95, max(lo, min(hi, _frr_app(pf / 100.0 * fr * fc, frr))))
                    pe = min(0.95, max(lo, min(hi, p0 * fm)))
                    if PRX: fr = fbd = 1.0; frr = None; p0 = pe = min(0.95, pf / 100.0)
                    pb = min(0.95, pf / 100.0 * fbd); c = fpr_cote(pb)
                    if o is not None: c = round(float(o[k]), 2); pb = min(0.95, c ** (-1 / FPR_GAMMA))      # vraie cote Unibet
                    pm = (float((p.get("pt") or {}).get(k, pf)) / 100.0 + pb) / 2.0 if PRX and o is not None else pe          # pour CHOISIR seulement : moitie notre %, moitie celui que suppose la cote (jamais affiche)
                    if o is not None and pm * c < FPR_EVMIN: continue          # Unibet y croit bien plus que le site : pas un bon pari
                    x = {"pid": pid, "n": (p.get("nom") or "")[:40], "eq": tid, "opp": opp, "dom": cote == "h", "mid": m["eid"], "cp": lg, "h": r.get("heure") or "",
                         "utc": m.get("utc") or "", "k": k, "pf": pf, "pe": tickets.comme(pe * 100, int(p.get(f) or 0) if PRX else None), "p0": tickets.comme(p0 * 100, int(p.get(f) or 0) if PRX else None), "pb": round(pb * 100, 1), "c": c,
                         "ev": round(pm * c, 3) if o is not None or not PRX else round(pe ** (1 - FPR_GAMMA), 4), "po": p.get("pos") or "", "why": _fpr_why(p, k, i, R, cb, FPR_BANDES[j], xg, bool(pk) and k not in pk)}
                    if ph: x["ph"] = ph
                    if p.get("off") == 1: x["xi"] = 1
                    if R and (R.get("n") or 0) >= 5: x["reg"] = [R["h"][i], R["n"], R["h10"][i], R["n10"]]
                    if abs(fr - 1) >= 0.005: x["fr"] = round(fr, 3)
                    if abs(fbd - 1) >= 0.005: x["fb"] = round(fbd, 3)
                    if frr is not None:
                        tr = _frr_txt(RM, k, frr, det)
                        if tr: x["why"] = x["why"][:1] + [tr] + x["why"][1:4]
                        if abs(frr - 1) >= 0.005: x["rr"] = round(frr, 3)
                    if cb[2] >= 30: x["tb"] = [FPR_BANDES[j][0], min(FPR_BANDES[j][1], 100), round(100.0 * cb[0] / cb[2], 1), cb[2]]
                    z_ = _fnc_tranche(k, pf) if PRX else None
                    if z_: x["tb"] = [z_[0], min(z_[1], 100), z_[4], z_[2]]; x["tbr"] = 1      # tbr : mesure sur des matchs rejoues
                    if o is not None: x["ub"] = 1
                    if k in pk:       # la pepite du site : le petit % qui a une vraie occasion aujourd'hui
                        x["pep"] = 1; npp[1].add((pid, k))
                        if o is not None: npp[2].add((pid, k))
                        pw = [w for w in (pk[k].get("why") or []) if isinstance(w, str)][:3]
                        x["why"] = list(x["why"]) + [FPEP_ICO + " Pépite du site : " + (", ".join(pw) if pw else "une vraie occasion aujourd'hui malgré un petit %")]
                        if ppk: x["spp"] = 1
                    out.append(x)
        if M:      # joueurs Unibet (paris « Buteur ») qu'on n'a pas relies a un joueur du site : pour le diagnostic
            noms = set((_fub_norm(p.get("nom")).split() or [""])[-1] for p in (r.get("jh") or []) + (r.get("ja") or []))
            for kk, v in M["p"].items():
                if "b" not in v or kk in vus: continue
                L_ = _fprub["nr"] if any(t in noms for t in kk.split() if len(t) > 2) else _fprub["nl"]
                if len(L_) < 8 and v["n"] not in L_: L_.append(v["n"])
    _fpep_st[:] = [npp[0], len(npp[1]), len(npp[2])]
    if J: _fubt.update(j=J[0][1].get("date") or "", d=UO, t=time.time(), rt=prix.resume(PAIE, len(UO)))
    return out, nm
# ---------- variantes : d'autres facons de jouer (double chance buteur, resultat d'une equipe, buteur ou passeur) ----------
FVAR_T = "\U0001F500 Variantes"
FVAR_S = "d'autres façons de jouer : 2 buteurs dont un seul doit marquer, le résultat d'une équipe (victoire ou double chance), ou buteur OU passeur"
FVAR_N = {"db": 2, "res": 2, "d": 2}
FVAR_DBMIN = 45      # double chance buteur : au moins 45 % que l'un des deux marque
FVAR_VMIN = 55       # victoire en 90 minutes : au moins 55 % (% realiste du favori)
FVAR_DCMIN = 70      # double chance (victoire ou nul) : au moins 70 %
FVAR_DMIN = 40       # buteur ou passeur : au moins 40 %
FVAR_VEV = 0.85      # vraie cote Unibet d'un resultat : chance x cote d'au moins 0,85
OUT_E = (12, 35)     # equipe outsider (tickets fun) : de 12 a 35 % de chances de gagner en 90 minutes
OUT_J = (tickets.F_PEP, 12.0, 8)      # joueur outsider : pepite a partir de 1,8, sinon cote de 3 a 12, et au moins 8 % de chances
FVAR_RHO = 0.1       # double chance buteur : petite prudence (les matchs fermes, les 2 ratent ensemble)
FVAR_LAB = {"db": "Double chance buteur", "v": "Victoire (90 min)", "dc": "Double chance (victoire ou nul)"}
def _fvar_nom(lg, tid): e = E[lg].eq.get(tid) or {} if lg in E else {}; return str(e.get("nom") or e.get("court") or tid)
def _fvar_pct(v): return ("%d" % round(v)) if v >= 10 else ("%.1f" % v).replace(".", ",")
def _fvar_c(c): return ("%.2f" % c).replace(".", ",")
def _fvar_db(cands, UBV, nmax):
    """Double chance buteur : 2 joueurs du meme match, il suffit que l'un des deux marque.
    Si Unibet a ouvert ce pari pour le match : seulement les paires qu'il propose, avec sa vraie cote."""
    by = {}
    for x in cands:
        if x["k"] == "b" and x["pe"] >= 12: by.setdefault((x["cp"], str(x["mid"])), []).append(x)
    opts = []
    for (lg, mid), L in by.items():
        M = UBV.get(lg + ":" + mid) or {}; uo = bool(M.get("dcb"))
        if uo:          # nom court Unibet (« J.Silva ») qui irait a 2 joueurs du match : paire ignoree (jamais la cote d'un autre joueur)
            noms = {x["pid"]: x["n"] for x in cands if x["cp"] == lg and str(x["mid"]) == mid}
            def seul(u_): return sum(1 for n_ in noms.values() if _fub_court(n_, u_)) == 1
            M = {"dcb": [z for z in M["dcb"] if seul(z[0]) and seul(z[1])]}
        L = sorted(L, key=lambda x: (-x["pe"], x["pid"]))[:6]; best = None
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                a, b = L[i], L[j]
                if a["pid"] == b["pid"]: continue
                pa, pb_ = a["pe"] / 100.0, b["pe"] / 100.0
                pe = 1 - (1 - pa) * (1 - pb_) - FVAR_RHO * pa * pb_
                if uo:
                    c = fub_dcb(M, a["n"], b["n"])
                    if not c: continue                                   # paire pas proposee sur Unibet
                    c = round(float(c), 2); pbu = min(0.95, c ** (-1 / FPR_GAMMA))
                    if (pe + pbu) / 2.0 * c < FPR_EVMIN: continue        # Unibet y croit bien plus que le site
                else:
                    qa, qb = float(a.get("pb") or a["pe"]) / 100.0, float(b.get("pb") or b["pe"]) / 100.0
                    pbu = min(0.95, 1 - (1 - qa) * (1 - qb)); c = fpr_cote(pbu)
                if pe * 100 < FVAR_DBMIN or c < 1.2: continue
                sc = (round(pe * c, 3), pe)
                if best is None or sc > best[0]: best = (sc, a, b, pe, pbu, c, uo)
        if best: opts.append(best)
    opts.sort(key=lambda z: (-z[0][0], -z[0][1], z[1]["pid"]))
    out = []
    for _sc, a, b, pe, pbu, c, uo in opts[:nmax]:
        w = ["Il suffit qu'UN des deux marque : %s (%s %%) ou %s (%s %%) → %s %% de chances ensemble" % (a["n"], _fvar_pct(a["pe"]), b["n"], _fvar_pct(b["pe"]), _fvar_pct(pe * 100)),
             "Plus sûr qu'un seul buteur : cote %s au lieu de %s (%s seul) ou %s (%s seul)" % (_fvar_c(c), _fvar_c(a["c"]), a["n"], _fvar_c(b["c"]), b["n"])]
        for y in (a, b):
            if y.get("why"): w.append("%s : %s" % (y["n"], y["why"][0]))
        w.append("Cote Unibet du pari « Double chance buteur »" if uo else "Cote estimée : sur Unibet, c'est le pari « Buteurs - Double Chance » (si les 2 joueurs y sont proposés ensemble)")
        x = {"pid": a["pid"] + "+" + b["pid"], "p2": [a["pid"], b["pid"]], "n": a["n"] + " ou " + b["n"], "nn": [a["n"], b["n"]], "ee": [a["eq"], b["eq"]], "pp": [a["pe"], b["pe"]], "cc": [a["c"], b["c"]],
             "eq": a["eq"], "opp": a["opp"], "dom": a["dom"], "mid": a["mid"], "cp": a["cp"], "h": a["h"], "utc": a["utc"], "k": "db", "pe": round(pe * 100, 1), "pb": round(pbu * 100, 1), "c": c, "ev": round(pe * c, 3), "why": w}
        if a.get("ph"): x["ph"] = a["ph"]
        if uo: x["ub"] = 1
        out.append(x)
    return out
def _fvar_res(J, UBV, nmax, now=None, outs=False):
    """Resultat d'une equipe en 90 minutes : victoire du favori (% realiste), sinon double chance (victoire ou nul). outs : la victoire de l'outsider."""
    now = now or maintenant(); out = []
    for lg, m in J:
        if m.get("st") != "pre": continue
        u = iso_utc(m.get("utc"))
        if not u or now >= u - timedelta(minutes=5): continue
        r = safe(analyse_complet, lg, m)
        if not r: continue
        rq = r.get("rq") or {}; pf = float(r.get("pf") or 0); pr = float(rq.get("pr") or pf); pn = float(r.get("pn") or 0)
        dom_ = r.get("fav") == "1"; moi, lui = (m["h"], m["a"]) if dom_ else (m["a"], m["h"])
        M = UBV.get(lg + ":" + str(m["eid"])) or {}; side = "A" if dom_ != bool(M.get("inv")) else "B"      # le favori chez Unibet (A = 1re equipe affichee)
        if outs:      # la part du nul bouge a la meme echelle que le % realiste du favori
            dom_ = not dom_; moi, lui = lui, moi; side = "B" if side == "A" else "A"
            k = "v"; pr = max(0.0, 100.0 - pf - pn) * (100.0 - pr) / max(1.0, 100.0 - pf); pe = pr; c = (M.get("r") or {}).get(side)
            if not OUT_E[0] <= pe <= OUT_E[1]: continue
        elif pr >= FVAR_VMIN:
            k = "v"; pe = pr; c = (M.get("r") or {}).get(side)
        else:
            pnr = pn * (100.0 - pr) / max(1.0, 100.0 - pf); pe = min(97.0, pr + pnr); k = "dc"      # le nul, a la meme echelle que le % realiste
            if pe < FVAR_DCMIN: continue
            c = (M.get("rdc") or {}).get("AN" if side == "A" else "NB")
        ub = bool(c)
        if ub:
            c = round(float(c), 2); pbk = min(0.97, c ** (-1 / FPR_GAMMA))
            if pe / 100.0 * c < FVAR_VEV: continue                     # Unibet y croit bien plus que le site
        else: pbk = pe / 100.0; c = fpr_cote(pbk)
        if c < 1.08: continue
        nm, nl = _fvar_nom(lg, moi), _fvar_nom(lg, lui)
        xm, xl = (r.get("xh"), r.get("xa")) if dom_ else (r.get("xa"), r.get("xh"))
        if k == "v": w = ["Le site voit %s gagner contre %s dans %d %% des cas (en 90 minutes)" % (nm, nl, round(pr)), "Match nul : %d %%" % round(pn)]
        else: w = ["%s ne perd pas : victoire (%d %%) ou match nul (%d %%) → %d %% de chances (en 90 minutes)" % (nm, round(pr), round(pnr), round(pe)),
                   "Plus sûr que la victoire seule : le match nul suffit"]
        if isinstance(xm, (int, float)) and isinstance(xl, (int, float)): w.append(("Buts attendus : %s %.1f – %.1f %s" % (nm, xm, xl, nl)).replace(".", ","))
        nv = rq.get("nv") if k == "v" and not outs else None          # le niveau de risque parle de la victoire seule : pas pour la double chance
        if nv in (0, 1, 2): w.append("Risque %s" % ("faible", "moyen", "élevé")[nv])
        w.append(("Cote Unibet du pari « %s »" % ("1 N 2" if k == "v" else "Double chance")) if ub else
                 "Cote estimée : sur Unibet, c'est le pari « %s »" % ("1 N 2 - 90 Mins" if k == "v" else "Double Chance - 90 Mins » (" + nm + " / N)"))
        x = {"pid": "eq:" + str(moi), "n": nm, "eq": moi, "opp": lui, "dom": dom_, "mid": m["eid"], "cp": lg, "h": r.get("heure") or "", "utc": m.get("utc") or "", "k": k,
             "pe": round(pe, 1), "pb": round(pbk * 100, 1), "c": c, "ev": round(pe / 100.0 * c, 3), "why": w}
        if est_eu(lg):
            ph = phase_lab(lg, m)
            if ph: x["ph"] = ph
        if nv in (0, 1, 2): x["nv"] = nv
        if ub: x["ub"] = 1
        out.append(x)
    out.sort(key=lambda x: (-x["ev"], -x["pe"], str(x["mid"])))
    return out[:nmax]
def _fvar_d(cands, sec, nmax):
    """Buteur ou passeur : d'abord la variante plus sure des buteurs proposes plus haut."""
    dejad = {y.get("pid") for s in sec for y in s.get("p") or [] if y.get("k") == "d"}
    butp = {y.get("pid") for s in sec for y in s.get("p") or [] if y.get("k") in ("b", "2")}
    L = sorted([x for x in cands if x["k"] == "d" and x["pid"] not in dejad and x["pe"] >= FVAR_DMIN], key=lambda x: (0 if x["pid"] in butp else 1, -x["ev"], -x["pe"], x["pid"]))
    out = []; pm = set()
    for x in L:
        if (x["cp"], x["mid"]) in pm: continue
        pm.add((x["cp"], x["mid"]))
        t = ("Variante plus sûre : %s est proposé plus haut pour marquer, ici un but OU une passe décisive suffit" % x["n"]) if x["pid"] in butp else "Un but ou une passe décisive suffit"
        out.append(dict(x, why=[t] + list(x.get("why") or [])))
        if len(out) >= nmax: break
    return out
def fpr_variantes(J, cands, sec):
    UBV = fub_cotes(J) if FUB_ON else {}
    V = []
    for k_, f_ in (("db", lambda: _fvar_db(cands, UBV, FVAR_N["db"])), ("res", lambda: _fvar_res(J, UBV, FVAR_N["res"])), ("d", lambda: _fvar_d(cands, sec, FVAR_N["d"]))):
        try: V += f_()
        except Exception as e: print("variantes foot KO", k_, type(e).__name__, e)
    return V
def _fvar_90(m):
    """Score apres 90 minutes (prolongation : recompte avec les buts du match ; None si on ne peut pas etre sur)."""
    bh, ba = m.get("bh"), m.get("ba")
    if bh is None or ba is None: return None
    if not m.get("ap"): return int(bh), int(ba)
    h = a = n = 0
    for e in m.get("ev") or []:
        if e.get("k") not in ("but", "pen", "csc"): continue
        mm = re.match(r"\s*(\d+)", str(e.get("m") or ""))
        if e.get("k") == "csc" or not mm: return None
        n += 1
        if int(mm.group(1)) <= 90:
            if str(e.get("t")) == str(m["h"]): h += 1
            elif str(e.get("t")) == str(m["a"]): a += 1
            else: return None
    return (h, a) if n == int(bh) + int(ba) else None
def _fvar_regle_res(lg, eid, x):
    m = E[lg].m.get(str(eid)) if lg in E else None
    if not m: return None
    if m.get("st") == "rep": return "r"
    if m.get("st") != "post": return None
    s = _fvar_90(m)
    if s is None: return None
    if x.get("k") == "n": return "g" if s[0] == s[1] else "p"          # match nul (panier virtuel)
    moi, lui = (s[0], s[1]) if x.get("dom") else (s[1], s[0])
    return "g" if (moi > lui or (x.get("k") == "dc" and moi == lui)) else "p"
def _fpr_choisir(cands, flt, nmax, deja, par_match=2, cle=None):
    out = []; pm = {}
    for x in sorted([x for x in cands if flt(x)], key=cle or (lambda x: (-x["pe"], -x["ev"]))):      # le % du site d'abord : la cote ne choisit pas les joueurs
        if x["pid"] in deja or pm.get(x["mid"], 0) >= par_match: continue
        out.append(x); deja.add(x["pid"]); pm[x["mid"]] = pm.get(x["mid"], 0) + 1
        if len(out) >= nmax: break
    return out
def fpr_tickets(J, cands, cn):
    """Les tickets securite et fun, 3 par cote (voir tickets.py)."""
    try: UBV = fub_cotes(J) if FUB_ON else {}; fav = _fvar_res(J, UBV, 99); out = _fvar_res(J, UBV, 99, outs=True)
    except Exception as e:
        fav = out = []; print("tickets equipes foot KO", type(e).__name__, e)
    joueurs = [x for x in cands if x["pe"] >= OUT_J[2] and (OUT_J[0] if x.get("pep") else 3.0) <= x["c"] <= OUT_J[1]]
    return tickets.faire(cn + fav, joueurs, out, _fpr_leg)
def _fpr_t0(J):
    t0 = None
    for _lg, m in J:
        if m.get("st") == "rep": continue
        u = iso_utc(m.get("utc"))
        if u and (t0 is None or u < t0): t0 = u
    return t0
def fpr_calcul(day, J):
    cands, nm = fpr_candidats(J)
    cn = [x for x in cands if not x.get("spp")]      # « spp » : pepite sous le % minimum -> seulement dans la case pepites et les tickets avec pepite
    sec = []; deja = set()
    for S_ in FPR_SECTIONS:
        key, titre, sous, flt, nmax = S_[:5]
        if key in FPR_GROUPE:
            T_ = S_[6]; L = _fpr_choisir(cn, flt, nmax, deja, cle=lambda x, T_=T_: (-_fpr_avantage(x, T_), -x["pe"]))
            o = {"k": key, "t": titre, "s": sous, "p": [dict(x, va=round(_fpr_avantage(x, T_), 3)) for x in L], "g": FPR_GROUPE[key], "b": S_[5], "T": T_}
        else:
            if key == "dec2":      # « decisif 2 fois » : souvent les memes joueurs que les buteurs (autre pari, plus risque) -> autorise
                d2 = set(); L = _fpr_choisir(cn, flt, nmax, d2); deja |= d2
            elif key == "pep":     # pepites : un joueur deja propose plus haut sur un AUTRE pari peut revenir (jamais 2 fois le meme pari)
                vu = {(y["pid"], y["k"]) for s0 in sec for y in s0["p"]}
                L = _fpr_choisir([x for x in cands if (x["pid"], x["k"]) not in vu], flt, nmax, set()); deja |= {x["pid"] for x in L}
                sous = sous + _fpep_mesure()
                L = [dict(x, why=[w for w in x["why"] if w[:1] == FPEP_ICO] + [w for w in x["why"] if w[:1] != FPEP_ICO]) for x in L]      # la pepite en 1re raison
            elif key == "surs": L = _fpr_choisir(cn, flt, nmax, deja, cle=lambda x: (-x["pe"], -x["ev"]))      # les plus grosses chances d'abord
            else: L = _fpr_choisir(cn, flt, nmax, deja)
            o = {"k": key, "t": titre, "s": sous, "p": [dict(x) for x in L]}
        sec.append(o)
    V = fpr_variantes(J, cn, sec)      # variantes : choisies une fois les autres rubriques connues, affichees avant les grosses cotes
    i_ = next((j_ for j_, s0 in enumerate(sec) if s0.get("g") == "cotes"), len(sec))
    sec.insert(i_, {"k": "var", "t": FVAR_T, "s": FVAR_S, "p": V})
    out = {"night": day, "maj": datetime.now(FUSEAU).strftime("%d/%m %H:%M"), "sec": sec, "nm": nm, "nc": len(cn), "att": 0, "lg": FPR_LG, "pu": 1, "pps": list(_fpep_st),
           "cps": sorted({lg for lg, _m in J}, key=LG_IDS.index), "njour": sum(1 for _lg, m in J if m.get("st") != "rep")}
    if nc_ok(): out["vc"] = NC_V          # pronos faits avec le nouveau calcul (bilan compte a part)
    if FUB_ON: out["ub"] = dict(fub_etat(), m=1 if _fprub["m"] else 0, hors=len(_fprub["hors"]))
    out["tks"] = fpr_tickets(J, cands, cn)
    t0 = _fpr_t0(J)
    if t0: out["t0"] = t0.strftime("%Y-%m-%dT%H:%M:%SZ"); out["h0"] = heure_paris(t0)
    return out

# ---------- enregistrement (fige au debut du 1er match du jour), reglement et bilan ----------
_fprx = {"t": 0.0, "k": None, "d": None}; _fpr_lk = threading.Lock(); _fpr_sv = {"k": None, "h": None, "t": 0.0}
FPR_ST = {"t": 0.0, "err": "", "regle": 0, "regle_t": 0.0}
def _fpr_ecrit(day, res, fige):
    js = json.dumps(res, separators=(",", ":"), ensure_ascii=True); now = int(time.time())
    n = DB.q("UPDATE ft_prono SET data=?,fige=?,maj=? WHERE lg=? AND night=? AND fige=0", (js, int(fige), now, FPR_LG, day))
    if not n: DB.q("INSERT INTO ft_prono(lg,night,data,fige,regle,created,maj) VALUES(?,?,?,?,0,?,?) ON CONFLICT DO NOTHING", (FPR_LG, day, js, int(fige), now, now))
def _fpr_reste(J, now):
    """Vrai s'il reste au moins un match pas encore commence (dans plus de 5 minutes)."""
    for _lg, m in J:
        if m.get("st") != "pre": continue
        u = iso_utc(m.get("utc"))
        if u and now < u - timedelta(minutes=5): return True
    return False
def _fpr_jour():
    """Le jour des pronos : aujourd'hui tant qu'un de ses matchs n'a pas commence, sinon le prochain jour de matchs (15 jours au plus)."""
    now = maintenant(); today = aujourdhui(); fin = jour_plus(today, 15); par = {}
    for lg in LG_IDS:
        for m in list(E[lg].m.values()):
            d = m.get("date") or ""
            if today <= d <= fin and m.get("st") != "rep": par.setdefault(d, []).append((lg, m))
    for d in sorted(par):
        if _fpr_reste(par[d], now):
            return d, sorted(par[d], key=lambda z: (z[1].get("utc") or "", LG_IDS.index(z[0])))
    return None, []
def _fpr_pret():
    """Pret quand la saison est chargee : les matchs de chaque competition, et au moins 90 % des feuilles des matchs termines lues
    (sinon les % des joueurs seraient faux : pas de pronos plutot que de mauvais pronos)."""
    if not all(E[lg].sync.get("init") or len(E[lg].m) >= 30 for lg in LG_IDS): return False
    fin = lu = 0
    for lg in LG_IDS:
        for m in list(E[lg].m.values()):
            if m.get("st") == "post":
                fin += 1; d = int(m.get("det") or 0)
                if d == 1 or d <= -3: lu += 1
    return fin == 0 or lu >= 0.9 * fin
FPR_UB_ATT = 900      # serveur demarre alors que le 1er match du jour a commence : on attend la 1re lecture Unibet (15 min au plus) avant de figer
_fpr_dem = time.time()
def _fpr_ub_attente():
    """Vrai tant que la 1re lecture Unibet depuis le demarrage n'est pas finie (15 min au plus) : on ne fige pas des pronos sans les vraies cotes."""
    return FUB_ON and _fub["ok"] is None and time.time() - _fpr_dem < FPR_UB_ATT
def _fpr_actuel(J):
    """Le % d'un pari sur la page du match (None si l'analyse manque)."""
    I = {str(m["eid"]): (lg, m) for lg, m in J}; A = {}
    def val(x):
        e = str(x.get("mid")); k = str(x.get("k")); pid = str(x.get("pid"))
        if e not in I: return None
        if e not in A: A[e] = safe(analyse_complet, *I[e])
        r = A[e]; m = I[e][1]
        if not r or not r.get("nc"): return None
        if pid.startswith("eq:"):
            p = {str(m["h"]): r["p1"], str(m["a"]): r["p2"]}.get(pid[3:])
            return None if p is None or k not in ("v", "dc") else p + (r["pn"] if k == "dc" else 0)
        p = next((p for c in ("jh", "ja") for p in r.get(c) or [] if str(p.get("id")) == pid), None)
        return None if not p or not p.get("pr") or p.get("ab") else float(p["pr"].get(k) or 0)
    return val
def fpr_du_jour():
    """Les pronos du jour : recalcules (au plus toutes les 4 min) jusqu'au debut du 1er match, puis figes."""
    day, J = _fpr_jour()
    if not day: return {"night": "", "sec": [], "nm": 0, "nc": 0, "lg": FPR_LG, "vide": 1}
    k = (day, _fub.get("tok"), _fub.get("ok"), int(time.time() // 240)); X = _fprx; SV = _fpr_sv
    if X["k"] == k and time.time() - X["t"] < 240: return X["d"]
    if rapide.en_visite() and X["d"] and X["k"] and X["k"][0] == day and time.time() - X["t"] < 1800:      # un visiteur n'attend pas le recalcul : il se fait a cote, la page redemande juste apres
        rapide.a_cote("pronos foot", fpr_du_jour); return dict(X["d"], vieux=1)
    if rapide.en_visite() and X["d"] is None:      # serveur qui vient de redemarrer : ceux enregistres avant l'arret, en attendant
        try: row = DB.q("SELECT data,fige FROM ft_prono WHERE lg=? AND night=?", (FPR_LG, day), "one"); g = tickets.un(_jl(row[0])) if row else None
        except Exception: g = None
        if g:
            if int(row[1] or 0) == 1: g["fige"] = 1
            rapide.a_cote("pronos foot", fpr_du_jour); return dict(g, vieux=1)
    with _fpr_lk:
        if X["k"] == k and time.time() - X["t"] < 240: return X["d"]
        try: DB.q("UPDATE ft_prono SET fige=1 WHERE lg=? AND night<? AND fige=0", (FPR_LG, day))      # les jours d'avant ont commence : figes
        except Exception as e: print("pronostics foot fige KO", e)
        try: row = DB.q("SELECT data,fige FROM ft_prono WHERE lg=? AND night=?", (FPR_LG, day), "one")
        except Exception as e:
            print("pronostics foot lecture KO", e); row = None
        t0 = _fpr_t0(J); now = maintenant()
        commence = t0 is not None and now >= t0 - timedelta(minutes=5)
        res = None
        if row and int(row[1] or 0) == 1:
            res = tickets.un(_jl(row[0])) or None
            if res: res["fige"] = 1
        elif commence and row:
            res = tickets.un(_jl(row[0])) or None
            if res:
                res["fige"] = 1
                try: DB.q("UPDATE ft_prono SET fige=1 WHERE lg=? AND night=?", (FPR_LG, day))
                except Exception as e: print("pronostics foot fige KO", e)
        if res is None and not _fpr_pret():
            X.update(k=None, d=None, t=0.0); return None           # saison en cours de chargement : pas encore de pronos
        if res is None:
            res = fpr_calcul(day, J)
            ubw = commence and _fpr_ub_attente()
            if commence:
                res["tard"] = 1      # publies apres le debut du 1er match : seulement les matchs pas encore commences
                if ubw: res["ubw"] = 1          # pas encore figes : on attend les vraies cotes Unibet (ni enregistres, ni comptes)
                else: res["fige"] = 1
            h = hashlib.sha256(json.dumps([res.get("sec"), res.get("tks")], sort_keys=True).encode("utf-8")).hexdigest()
            if not ubw and ((res["sec"] and any(s["p"] for s in res["sec"])) or any(True for _t in _fpr_tks(res))):
                if commence or SV["k"] != day or SV["h"] != h or time.time() - SV["t"] > 600:
                    try:
                        _fpr_ecrit(day, res, 1 if commence else 0); SV.update(k=day, h=h, t=time.time())
                    except Exception as e:
                        FPR_ST["err"] = str(e)[:150]; print("pronostics foot enregistrement KO", e)
        FPR_ST["t"] = time.time()
        if res.get("fige"): tickets.suit(res, _fpr_actuel(J))
        X.update(k=k, d=res, t=time.time())
        return res
def _fpr_jambes(D):
    L = []
    for s in D.get("sec") or []: L += [x for x in s.get("p") or [] if isinstance(x, dict)]
    for _ck, c in _fpr_tks(D): L += [x for x in c.get("legs") or [] if isinstance(x, dict)]
    return list({id(x): x for x in L}.values())          # un meme pari peut servir a plusieurs tickets : une seule fois
def _fpr_res(lg, eid):
    """Resultat des joueurs d'un match termine : {joueur: (buts, passes, minutes, titulaire)}, ou None si pas encore lisible."""
    m = E[lg].m.get(str(eid)) if lg in E else None
    if not m: return None
    if m.get("st") == "rep": return "rep"
    if m.get("st") != "post" or int(m.get("det") or 0) != 1: return None
    return {r[J_PID]: (r[J_G], r[J_A], r[J_MIN], r[J_ST]) for r in E[lg].pm.get(str(eid)) or ()}
def fpr_regle():
    """Apres les matchs : chaque prono passe (g), rate (p) ou rembourse (r). Lu dans les feuilles de match."""
    today = aujourdhui(); debut = jour_plus(today, -10); abandon = jour_plus(today, -6)
    try: rows = DB.q("SELECT night,data,fige FROM ft_prono WHERE lg=? AND regle=0 AND night>=?", (FPR_LG, debut), "all") or []
    except Exception as e:
        print("pronostics foot reglement lecture KO", e); return 0
    fait = 0
    for night, js, fige in rows:
        D = _jl(js)
        if not D: continue
        fige = fige0 = int(fige or 0)
        if not fige:
            if night < today: fige = 1
            else: continue
        change = False; att = 0; RES = {}
        for x in _fpr_jambes(D):
            if x.get("r"): continue
            lg = x.get("cp"); eid = str(x.get("mid")); fk = (lg, eid)
            if x.get("k") in ("v", "dc"):          # resultat d'une equipe : score apres 90 minutes
                r_ = _fvar_regle_res(lg, eid, x)
                if r_ is None: att += 1
                else: x["r"] = r_; change = True
                continue
            if fk not in RES: RES[fk] = _fpr_res(lg, eid)
            R = RES[fk]
            if R == "rep": x["r"] = "r"; change = True; continue      # match reporte : rembourse
            if R is None: att += 1; continue
            if x.get("k") == "db":                # double chance buteur : gagne si l'un des deux marque ; rembourse si aucun des deux n'a joue
                jou = [v for v in (R.get(str(p_)) for p_ in x.get("p2") or []) if v is not None and int(v[2] or 0) > 0]
                x["r"] = "g" if any(int(v[0] or 0) > 0 for v in jou) else ("r" if not jou else "p"); change = True
                continue
            rr = R.get(str(x.get("pid")))
            if rr is None or int(rr[2] or 0) <= 0: x["r"] = "r"                       # n'a pas joue : rembourse
            elif x.get("k") in FPR_TIT and not rr[3]: x["r"] = "r"                    # remplacant : rembourse (regle Unibet)
            else: x["r"] = "g" if _fpr_ok(x.get("k"), int(rr[0] or 0), int(rr[1] or 0)) else "p"
            change = True
        for _ck, c in _fpr_tks(D):
            if c.get("r"): continue
            R_ = [x.get("r") for x in c.get("legs") or []]
            if "p" in R_: c["r"] = "p"; change = True
            elif R_ and all(R_):
                cr = 1.0
                for x in c["legs"]:
                    if x.get("r") == "g": cr *= float(x.get("c") or 1)
                c["cr"] = round(cr, 2); c["r"] = "r" if all(z == "r" for z in R_) else "g"; change = True
        regle = 1 if att == 0 or night < abandon else 0      # au bout de 6 jours sans resultat : on laisse tomber
        if change or regle or fige != fige0:
            try:
                DB.q("UPDATE ft_prono SET data=?,fige=?,regle=?,maj=? WHERE lg=? AND night=?", (json.dumps(D, separators=(",", ":"), ensure_ascii=True), fige, regle, int(time.time()), FPR_LG, night))
                fait += 1
            except Exception as e: print("pronostics foot reglement ecriture KO", e)
    if fait:
        _fprb["t"] = 0.0; _fprx["k"] = None
    FPR_ST.update(regle=FPR_ST["regle"] + fait, regle_t=time.time())
    return fait
_fprb = {"t": 0.0, "d": None}
def fpr_bilan():
    """Bilan honnete des pronos du site (mise fictive de 1 EUR par prono, avec les cotes affichees au moment du prono)."""
    PB = _fprb
    if PB["d"] is not None and time.time() - PB["t"] < 600: return PB["d"]
    B = {"nuits": 0, "s": {"n": 0, "g": 0, "r": 0, "att": 0.0, "gain": 0.0}, "sec": {}, "mk": {}, "der": []}
    for ck, _T in FPR_CIBLES: B[ck] = {"n": 0, "g": 0, "gain": 0.0}
    for ck in ("tpp", "ts", "tf"): B[ck] = {"n": 0, "g": 0, "gain": 0.0}      # anciens tickets avec pepite, tickets securite, tickets fun
    try: rows = DB.q("SELECT night,data FROM ft_prono WHERE lg=? AND fige=1 ORDER BY night DESC LIMIT 120", (FPR_LG,), "all") or []
    except Exception as e:
        print("pronostics foot bilan KO", e)
        if PB["d"] is not None:
            PB["t"] = time.time() - 500; return PB["d"]
        rows = []
    if nc_ok():          # le bilan du nouveau calcul ; celui de l'ancien reste affiche, a part (tant qu'aucun jour du nouveau n'est termine, c'est lui qu'on montre)
        J_ = [(n_, _jl(j_)) for n_, j_ in rows]; J_ = [z for z in J_ if z[1]]
        an_ = [z for z in J_ if z[1].get("vc") != NC_V]; nv_ = [z for z in J_ if z[1].get("vc") == NC_V]
        if any(x.get("r") in ("g", "p") for z in nv_ for x in _fpr_jambes(z[1])):
            L_ = [x for z in an_ for s in z[1].get("sec") or [] for x in s.get("p") or [] if x.get("r") in ("g", "p")]
            if L_: B["anc"] = {"n": len(L_), "g": sum(1 for x in L_ if x["r"] == "g"), "att": round(sum(float(x.get("pe") or 0) for x in L_) / len(L_), 1), "nuits": len(an_)}
            rows = nv_
        else:
            rows = an_
            if an_: B["vieux"] = 1
    for night, js in rows:
        D = js if isinstance(js, dict) else _jl(js)
        if not D: continue
        vus = set(); ln = {"d": night, "g": 0, "n": 0}; joue = False
        for s in D.get("sec") or []:
            S_ = B["sec"].setdefault(s.get("k"), {"t": s.get("t"), "n": 0, "g": 0, "gain": 0.0})
            for x in s.get("p") or []:
                r = x.get("r")
                if r == "r": B["s"]["r"] += 1; continue
                if r not in ("g", "p"): continue
                joue = True; ok = r == "g"; c = float(x.get("c") or 1)
                B["s"]["n"] += 1; B["s"]["g"] += 1 if ok else 0; B["s"]["att"] += float(x.get("pe") or 0); B["s"]["gain"] += (c - 1) if ok else -1
                S_["n"] += 1; S_["g"] += 1 if ok else 0; S_["gain"] += (c - 1) if ok else -1
                if s.get("k") == "var":
                    V_ = B.setdefault("vk", {}).setdefault(str(x.get("k")), {"n": 0, "g": 0, "gain": 0.0}); V_["n"] += 1; V_["g"] += 1 if ok else 0; V_["gain"] += (c - 1) if ok else -1
                ln["n"] += 1; ln["g"] += 1 if ok else 0
        for x in _fpr_jambes(D):
            if x.get("r") not in ("g", "p") or x.get("k") not in FPR_LAB: continue
            kk = (str(x.get("mid")), str(x.get("pid")), x.get("k"))
            if kk in vus: continue
            vus.add(kk); m_ = B["mk"].setdefault(x.get("k"), [0, 0.0, 0])
            m_[0] += 1 if x["r"] == "g" else 0; m_[1] += float(x.get("p0") or x.get("pe") or 0) / 100.0; m_[2] += 1
        tk = [0, 0, 0]
        for ck, c in _fpr_tks(D):
            tk[2] += 1
            if c.get("r") in ("g", "p"):
                joue = True; Bc = B["tpp"] if c.get("pep") else B[ck]; Bc["n"] += 1; tk[1] += 1
                tickets.compte(B, ck, c)
                if c["r"] == "g": Bc["g"] += 1; tk[0] += 1; Bc["gain"] += float(c.get("cr") or c.get("c") or 1) - 1
                else: Bc["gain"] -= 1
        if tk[2]: ln["tk"] = tk
        if joue:
            B["nuits"] += 1
            if len(B["der"]) < 10: B["der"].append(ln)
    B["s"]["att"] = round(B["s"]["att"] / B["s"]["n"], 1) if B["s"]["n"] else 0
    for o in [B["s"], B["tpp"], B["ts"], B["tf"]] + [B[ck] for ck, _T in FPR_CIBLES] + list(B["sec"].values()) + list((B.get("vk") or {}).values()): o["gain"] = round(o["gain"], 2)
    PB.update(d=B, t=time.time())
    return B
def fpr_payload():
    res = fpr_du_jour()
    try: B = fpr_bilan()
    except Exception as e:
        print("pronostics foot bilan KO", e); B = None
    out = {"ok": res is not None, "lg": FPR_LG, "bil": {k: v for k, v in (B or {}).items() if k != "mk"}, "tb": safe(fpr_tranches) or {}, "lab": FPR_LAB}
    if _fnc_preuve(): out["tbr"] = int(FC.S.preuve.get("nm") or 1); out["tbs"] = _saison_txt(FC.S.preuve.get("jusq"))      # tranches mesurees sur ce nombre de matchs rejoues ; pas de « resultats reels » a part : tout est deja dans le %
    else: out["rr"] = safe(fpr_reel_resume) or {"n": 0, "t": {}}
    if res is None: out["charge"] = 1
    if res:
        out.update({k: v for k, v in res.items()})
        if FUB_ON and _fubt["j"] == res.get("night") and time.time() - _fubt["t"] < 12 * 3600:
            out["uo"] = _fubt["d"]
            if _fubt["rt"]: out["rt"] = _fubt["rt"]
        tids = set()
        for x in _fpr_jambes(res): tids.add(str(x.get("eq"))); tids.add(str(x.get("opp")))
        out["eq"] = eq_multi(sorted(t for t in tids if t and t != "None"))
    return out
def identite(pid):
    """Age, taille, poids, pays et numero d'un joueur (ESPN) : lu seulement quand on le demande dans la barre de recherche."""
    a = (getj(_EB + "/apis/common/v3/sports/soccer/athletes/%d" % int(pid), tries=1, timeout=4, quiet=True) or {}).get("athlete") or {}
    b = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", str(a.get("displayDOB") or "")); h = re.match(r"^(\d)' (\d{1,2})", str(a.get("displayHeight") or "")); k = re.match(r"^(\d{2,3}) lbs", str(a.get("displayWeight") or ""))
    return {"age": a.get("age"), "bd": "%s-%02d-%02d" % (b.group(3), int(b.group(2)), int(b.group(1))) if b else "", "cm": round((int(h.group(1)) * 12 + int(h.group(2))) * 2.54) if h else None,
            "kg": round(int(k.group(1)) * .4536) if k else None, "c": a.get("citizenship") or "", "no": a.get("jersey") or ""} if a else None
def rp_uo():
    """Les vraies cotes du jour, pour la barre de recherche (reponses.py) : les memes que dans les pages."""
    r = fpr_du_jour() if FUB_ON else None
    return _fubt["d"] if r and _fubt["j"] == r.get("night") and time.time() - _fubt["t"] < 12 * 3600 else {}
def fpr_fond():
    """Tache de fond (cycle de collecte) : pronos du jour (pour les figer a l'heure) et verification des jours passes."""
    if _fpr_pret(): safe(fpr_du_jour)
    if time.time() - FPR_ST["regle_t"] > 300: safe(fpr_regle)
def fpr_diag():
    """Lignes du diagnostic : pronos du site et lecture Unibet."""
    P = _fprx.get("d") or {}; B = _fprb.get("d") or {}
    tk = tickets.ligne(P)
    npk = sum(len(s.get("p") or []) for s in P.get("sec") or []); ngc = sum(len(s.get("p") or []) for s in P.get("sec") or [] if s.get("g") == "cotes")
    j = P.get("night") or ""
    l1 = ("%d pronos (dont %d grosses cotes) · %s · jour du %s%s · %d match(s) du jour, %d compétition(s) · bilan : %d jour(s)%s" % (
        npk, ngc, tk, (j[8:10] + "/" + j[5:7]) if j else "?", " (figés)" if P.get("fige") else "", P.get("njour") or 0, len(P.get("cps") or []),
        B.get("nuits", 0), (" · erreur : " + FPR_ST["err"]) if FPR_ST["err"] else "")) if P else "pas encore calculés (saison en cours de chargement ?)"
    V = [x for s in P.get("sec") or [] if s.get("k") == "var" for x in s.get("p") or []]
    if P and not any(s.get("k") == "var" for s in P.get("sec") or []): l1 += " · variantes : pronos figés avant la mise à jour"
    elif P:
        vk = B.get("vk") or {}
        l1 += " · variantes : %d double chance buteur (%d cote(s) Unibet), %d résultat(s) d'équipe (%d cote(s) Unibet), %d buteur ou passeur" % (
            sum(1 for x in V if x.get("k") == "db"), sum(1 for x in V if x.get("k") == "db" and x.get("ub")), sum(1 for x in V if x.get("k") in ("v", "dc")),
            sum(1 for x in V if x.get("k") in ("v", "dc") and x.get("ub")), sum(1 for x in V if x.get("k") == "d"))
        if any(o.get("n") for o in vk.values()):
            l1 += " (bilan " + ", ".join("%s %d/%d" % ({"db": "double chance", "v": "victoires", "dc": "victoire ou nul", "d": "buteur ou passeur"}.get(k, k), o["g"], o["n"]) for k, o in sorted(vk.items()) if o.get("n")) + ")"
    if P and "pps" not in P: l1 += " · pépites : pronos figés avant la mise à jour"
    elif P:
        st_ = list(P.get("pps") or [0, 0, 0]) + [0, 0, 0]; bs_ = (B.get("sec") or {}).get("pep") or {}; bt_ = B.get("tpp") or {}
        l1 += " · pépites : %d repérée(s), %d pari(s) possible(s) (%d cote(s) Unibet), %d dans la case 💎, %d ticket(s) avec pépite" % (
            st_[0], st_[1], st_[2], sum(len(s.get("p") or []) for s in P.get("sec") or [] if s.get("k") == "pep"), sum(1 for _ck, c in _fpr_tks(P) if any(x.get("pep") for x in c.get("legs") or [])))
        if bs_.get("n") or bt_.get("n"): l1 += " (bilan : case %d/%d, tickets %d/%d)" % (bs_.get("g", 0), bs_.get("n", 0), bt_.get("g", 0), bt_.get("n", 0))
    if not FUB_ON: l2 = "coupé (UNIBET=0) : cotes estimées"
    elif _fub["ok"] is None: l2 = "première lecture en cours…"
    else:
        h = datetime.fromtimestamp(_fub["tok"], FUSEAU).strftime("%d/%m %H:%M") if _fub["tok"] else "jamais"
        l2 = "%d match(s) sur %d avec des paris joueurs · %d paris joueurs · relevé le %s · %d page(s) demandée(s)%s%s%s%s" % (
            _fub["ne"], _fub["nv"], _fub["np"], h, _fub["lu"],
            (" · compétitions introuvables : " + ", ".join(LIGUES[x]["nom"] for x in _fub["sans"])) if _fub["sans"] else "",
            (" · noms pas reconnus : " + ", ".join(_fprub["nr"][:6])) if _fprub["nr"] else "",
            (" · " + str(len(_fprub["hors"])) + " match(s) sans paris joueurs") if _fprub["hors"] else "",
            (" · dernière erreur : " + _fub["err"]) if _fub["err"] else "")
    return l1, l2

# ===================== PAGE DE DIAGNOSTIC (/diag) =====================
# A ouvrir si quelque chose ne marche pas : une capture d'ecran suffit pour comprendre.
_diag_test = {"t": 0.0, "res": None}
def diag_test():
    """Essaie ESPN pour de vrai (1 fois par minute au plus) et montre ce qui revient."""
    if time.time() - _diag_test["t"] < 60 and _diag_test["res"]: return _diag_test["res"]
    out = []
    for lg in LG_IDS:
        code = LIGUES[lg]["espn"]; t0 = time.time()
        try:
            js = _sb(code); evs = js.get("events") or []
            cal = sum(len(x.get("calendar") or []) for x in js.get("leagues") or [])
            ok = [x for x in (_event(e) for e in evs) if x]
            out.append((LIGUES[lg]["nom"], "OK", "%d matchs lus sur %d, %d jours au calendrier (%.1f s)" % (len(ok), len(evs), cal, time.time() - t0)))
        except Exception as e:
            out.append((LIGUES[lg]["nom"], "KO", (type(e).__name__ + " " + str(e))[:150]))
    lg = next((l for l in LG_IDS if any(m.get("st") == "post" for m in E[l].m.values())), None)
    if lg:
        m = max((m for m in E[lg].m.values() if m.get("st") == "post"), key=lambda m: m.get("utc") or "")
        try:
            S = _summary(_summ(lg, m["eid"]))
            out.append(("Feuille de match", "OK" if S["ok"] else "VIDE", "%d joueurs, %d buts/cartons, stats %s, compos %s" % (len(S["j"]), len(S["evd"]), "oui" if S["stats"] else "non", "oui" if S["xi"] else "non")))
        except Exception as e:
            out.append(("Feuille de match", "KO", (type(e).__name__ + " " + str(e))[:150]))
    try:
        n = sync_classement(LG_DEF); out.append(("Classement " + LIGUES[LG_DEF]["nom"], "OK" if n >= 10 else "VIDE", "%d équipes" % n))
    except Exception as e:
        out.append(("Classement", "KO", (type(e).__name__ + " " + str(e))[:150]))
    _diag_test.update({"t": time.time(), "res": out})
    return out
def diag_espn():
    """Chaque forme de demande essayee une fois, telle quelle : on voit exactement ce qu'ESPN accepte."""
    code = LIGUES[LG_DEF]["espn"]; auj = aujourdhui()
    a = jour_plus(auj, -7).replace("-", ""); b = auj.replace("-", ""); j1 = jour_plus(auj, -1).replace("-", "")
    P = [("Matchs, sans paramètre", ESPN_SITE + code + "/scoreboard", {}),
         ("Matchs, limit=500", ESPN_SITE + code + "/scoreboard", {"limit": "500"}),
         ("Matchs, limit=100", ESPN_SITE + code + "/scoreboard", {"limit": "100"}),
         ("Matchs d'un jour", ESPN_SITE + code + "/scoreboard", {"dates": j1}),
         ("Matchs sur 7 jours", ESPN_SITE + code + "/scoreboard", {"dates": a + "-" + b}),
         ("Matchs sur 7 jours, limit=500", ESPN_SITE + code + "/scoreboard", {"dates": a + "-" + b, "limit": "500"})]
    if ESPN_ALT:
        P += [("Adresse 2, sur 7 jours", ESPN_ALT + code + "/scoreboard", {"dates": a + "-" + b}),
              ("Adresse 2, sans paramètre", ESPN_ALT + code + "/scoreboard", {})]
    P += [("Matchs, en-têtes de navigateur", ESPN_SITE + code + "/scoreboard", {"_nav": "1"}),
          ("Classement", ESPN_V2 + code + "/standings", {}), ("Liste des équipes", ESPN_SITE + code + "/teams", {}),
          ("Contrôle : hockey NHL", _EB + "/apis/site/v2/sports/hockey/nhl/scoreboard", {})]
    out = []
    for nom, url, p in P:
        t0 = time.time()
        try:
            nav = p.pop("_nav", None)
            hd = {"User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36",
                  "Accept": "*/*", "Accept-Language": "fr-FR,fr;q=0.9"} if nav else UA
            r = reseau.get(url, params=p, headers=hd, timeout=15)
            txt = "%d ms" % ((time.time() - t0) * 1000)
            if r.status_code == 200:
                try:
                    js = r.json(); ev = js.get("events") if isinstance(js, dict) else None
                    if isinstance(ev, list): txt += ", %d matchs" % len(ev)
                except Exception: txt += ", réponse illisible"
            else:
                txt += " : " + " ".join(str(getattr(r, "text", "") or "").split())[:120]
            out.append((nom, "HTTP %d" % r.status_code, r.status_code == 200, txt, url.split("//", 1)[-1] + _qs(p)))
        except Exception as e:
            out.append((nom, "KO", False, (type(e).__name__ + " " + str(e))[:120], url.split("//", 1)[-1] + _qs(p)))
    return out
def _err_base():
    """Erreur de la base pour le diag : seulement une cause en clair, jamais l'adresse, l'IP ni le mot de passe."""
    if not DB.err: return "aucune"
    try:
        import econome
        return "oui : cause probable : " + econome.cause(DB.err)
    except ImportError:
        return "oui (détail masqué)"
def _eco_txt():
    if DB.eco is None: return "non (chaque page lit directement la base)" if DB.kind == "postgres" else "non (base locale)"
    try:
        import econome
        return econome.texte("foot")
    except Exception as ex:
        return "état illisible (" + type(ex).__name__ + ")"
def diag_page(test=False):
    e = _html.escape
    def ago(t): return "jamais" if not t else ("il y a %d s" % (time.time() - t) if time.time() - t < 120 else "il y a %d min" % ((time.time() - t) / 60))
    L = ["<!doctype html><html lang='fr'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><title>Diagnostic</title>",
         "<style>body{font-family:system-ui,sans-serif;background:#0a0e14;color:#e6edf3;padding:14px;max-width:760px;margin:auto;font-size:14px}h2{font-size:18px}h3{font-size:15px;margin-top:22px;color:#7ee0a1}"
         "table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #223;padding:6px 4px;text-align:left;vertical-align:top}.tw{overflow-x:auto;margin:0 -4px;padding:0 4px}td small{overflow-wrap:anywhere}.ok{color:#7ee0a1}.ko{color:#ff7b72}a{color:#79c0ff}small{color:#8b949e}</style></head><body>",
         "<h2>Diagnostic du site foot</h2><p><a href='./'>&larr; Retour au site</a> &middot; <a href='diag?test=1'>Tester ESPN maintenant</a></p>"]
    L.append("<h3>Base de données</h3><table><tr><td>Type</td><td>%s</td></tr><tr><td>Conservée après redémarrage</td><td class='%s'>%s</td></tr><tr><td>Mode économe</td><td>%s</td></tr><tr><td>Erreur</td><td>%s</td></tr></table>" % (
        e(DB.kind), "ok" if DB.persistent else "ko", "oui" if DB.persistent else "NON : ajoute DATABASE_URL sur Render", e(_eco_txt()), e(_err_base())))
    L.append("<h3>Collecte des données (ESPN)</h3><table><tr><td>Appels réussis / ratés</td><td>%d / %d</td></tr><tr><td>Dernière réussite</td><td>%s</td></tr><tr><td>Tour de collecte</td><td>n°%d (%s), %s</td></tr><tr><td>Feuilles de match à lire</td><td>%d</td></tr><tr><td>Coupes nationales (fatigue)</td><td>%d matchs, %s</td></tr><tr><td>Suivi des pronostics</td><td>%d recalculés, %d avant match, %d mis à jour, reste %d %s</td></tr><tr><td>Démarré</td><td>%s</td></tr><tr><td>Robot</td><td>%s</td></tr></table>" % (
        NET["ok"], NET["ko"], ago(NET["t"]), COL["cycle"], e(COL["etat"]), ago(COL["t"]), COL["det_reste"], CUP.get("n", 0), ago(CUP.get("t")),
        SUIVI["recalc"], SUIVI["avant"], SUIVI["maj"], SUIVI["reste"], ("<span class='ko'>" + e(SUIVI["err"]) + "</span>") if SUIVI["err"] else "", ago(COL["debut"]), e(robot_mini()["txt"])))
    V = _sb_variantes()
    L.append("<p><small>Forme de demande des matchs : <b>%s</b>%s</small></p>" % (
        e(V[SBV["i"]][2]) if SBV["i"] is not None and SBV["i"] < len(V) else "pas encore trouvée",
        (" &middot; essais : " + e(", ".join("%s → %s" % kv for kv in SBV["essais"].items()))) if SBV["essais"] else ""))
    if NET["err"]: L.append("<p><small>Dernières erreurs : <br>" + "<br>".join(e(x) for x in NET["err"][-6:]) + "</small></p>")
    if COL["err"]: L.append("<p class='ko'>Erreur collecte : " + e(COL["err"]) + "</p>")
    L.append("<h3>Les 5 championnats, les 3 coupes d'Europe et la Coupe de France</h3><p><small>« Depuis » : date du 1er match reçu. « Jours » : nombre de jours de match reçus (pour vérifier qu'aucune journée ne manque).</small></p>"
             "<table><tr><th>Ligue</th><th>État</th><th>Matchs</th><th>Joués</th><th>Depuis</th><th>Jours</th><th>Feuilles lues</th><th>Équipes</th><th>Joueurs</th><th>Mode</th></tr>")
    for lg in LG_IDS:
        Lg = E[lg]; s = Lg.sync; M = list(Lg.m.values())
        fini = sum(1 for m in M if m.get("st") == "post"); det = sum(1 for m in M if int(m.get("det") or 0) == 1); bad = sum(1 for m in M if int(m.get("det") or 0) < 0)
        etat = e(s.get("etat") or "") + (" %d %%" % int(100 * s["fait"] / s["total"]) if s.get("total") and not s.get("init") else "")
        dts = sorted({m.get("date") for m in M if m.get("st") == "post" and m.get("date")})
        L.append("<tr><td>%s</td><td class='%s'>%s%s</td><td>%d</td><td>%d</td><td>%s</td><td>%d</td><td>%d%s</td><td>%d</td><td>%d</td><td>%s</td></tr>" % (
            e(LIGUES[lg]["nom"]), "ko" if s.get("err") else "ok", etat, ("<br><small>" + e(s["err"]) + "</small>") if s.get("err") else "", len(M), fini,
            e(dts[0][8:10] + "/" + dts[0][5:7]) if dts else "-", len(dts), det,
            (" <small>(%d illisibles)</small>" % bad) if bad else "", len(Lg.eq), len(Lg.pl), e(Lg.mode or "?")))
    L.append("</table>")
    for lg in [x for x in LG_IDS if est_cn(x)]:
        try:
            Tb = tableau_cn(lg); dm_ = _dom_maj()["m"]; fi_ = fond_index()["de"]
            eqs = {r["t"] for r in Tb["rows"]}
            n1 = sum(1 for x in eqs if dm_.get(x)); n2 = sum(1 for x in eqs if not dm_.get(x) and fi_.get(x) == "fra.2"); na = len(eqs) - n1 - n2
            L.append("<p><small>%s : %s &middot; clubs : %d de Ligue 1, %d de Ligue 2, %d amateurs (niveau supposé) &middot; encore en course : %d</small></p>" % (
                e(LIGUES[lg]["nom"]), e(", ".join("%s %d/%d joués" % (x["lab"], x["nf"], x["n"]) for x in Tb["tours"][::-1])) or "aucun tour reçu",
                n1, n2, na, sum(1 for r in Tb["rows"] if r["z"] in ("enc", "qual", "win"))))
        except Exception as e_:
            L.append("<p class='ko'>Coupe de France : " + e(str(e_)[:120]) + "</p>")
    try:
        if nc_ok(): L.append("<p class='ok'><small>Nouveau calcul (tirs, passes, temps de jeu) : actif &middot; %d matchs avec le détail des tirs (%d lus par le site) &middot; %d match(s) à venir avec cotes d'avant-match &middot; mémoire partie du %s</small></p>" % (
            len(set(PXM) | set(FC.S.fx)), len(PXM), sum(1 for lg in LG_IDS for m in E[lg].m.values() if m.get("st") == "pre" and m.get("oc")), e(FC.S.deb)))
        else: L.append("<p class='ko'>Nouveau calcul absent : l'ancien calcul est utilisé" + (" (" + e(FC.S.err) + ")" if FC is not None and FC.S.err else "") + "</p>")
    except Exception as e_: L.append("<p class='ko'>Nouveau calcul : " + e(str(e_)[:120]) + "</p>")
    try: n_ph = DB.q("SELECT COUNT(*),SUM(CASE WHEN url<>'' THEN 1 ELSE 0 END) FROM ft_photo", (), "one") or (0, 0)
    except Exception: n_ph = (0, 0)
    pz = [l for l, t in PHO_ST["pause"].items() if t > time.time()]
    L.append("<p><small>Photos des joueurs (Wikipédia) : %d joueur(s) avec photo sur %d vérifié(s) &middot; préparées à l'avance : %d (encore %d à vérifier) &middot; "
             "%d demande(s) groupée(s), %d recherche(s) à la demande%s%s</small></p>" % (
        int(n_ph[1] or 0), int(n_ph[0] or 0), PHO_ST["pf"], PHO_ST["pf_reste"], PHO_ST["lots"], PHO_ST["n"],
        (" &middot; en pause (trop de demandes) : " + e(", ".join(sorted(pz)))) if pz else "",
        (" &middot; <span class='ko'>" + e(PHO_ST["err"]) + "</span>") if PHO_ST["err"] else ""))
    L.append("<h3>Championnats des clubs étrangers (résultats seulement)</h3><p><small>Servent à mesurer le niveau, la forme et la fatigue des clubs étrangers en Coupe d'Europe (et des clubs de Ligue 2 en Coupe de France). "
             "Un championnat absent chez ESPN est ignoré (nouvel essai chaque jour).</small></p><table><tr><th>Championnat</th><th>État</th><th>Matchs</th><th>Clubs en coupe</th></tr>")
    try: eut = _eu_teams()
    except Exception: eut = set()
    for code, (nom, _ab, _q) in FOND.items():
        et = FONDM["etat"].get(code) or {}; M = FONDM["m"].get(code) or {}
        teams = {m["h"] for m in M.values()} | {m["a"] for m in M.values()}
        clubs = sorted(((FONDM["eq"].get(t) or {}).get("nom") or t) for t in teams & eut)
        if et.get("ko"): st = "<span class='ko'>indisponible chez ESPN</span><br><small>" + e(et.get("err") or "") + "</small>"
        elif et.get("ok") and not M: st = "<span class='ko'>aucun match reçu</span> <small>" + ago(et.get("t")) + "</small>"
        elif et.get("ok"): st = "<span class='ok'>OK</span> <small>" + ago(et.get("t")) + "</small>"
        else: st = "en attente"
        L.append("<tr><td>%s</td><td>%s</td><td>%d</td><td>%s</td></tr>" % (e(nom), st, len(M), e(", ".join(clubs)) or "-"))
    L.append("</table>")
    try:
        L.append("<h3>Pronostics vérifiés</h3><table><tr><th>Ligue</th><th>Matchs</th><th>Favori gagne</th><th>Joueurs suivis</th></tr>")
        for lg in LG_IDS:
            f = fiabilite(lg) or {}; n = (DB.q("SELECT COUNT(*) FROM ft_pj WHERE lg=? AND jou IS NOT NULL", (lg,), "one") or [0])[0]
            L.append("<tr><td>%s</td><td>%d</td><td>%s</td><td>%d</td></tr>" % (e(LIGUES[lg]["nom"]), f.get("n", 0), ("%s %% (attendu %s %%)" % (f.get("taux"), f.get("attendu"))) if f.get("n") else "-", int(n or 0)))
        L.append("</table>")
    except Exception as ex:
        L.append("<p class='ko'>" + e(str(ex)[:200]) + "</p>")
    try:
        l1, l2 = fpr_diag()
        L.append("<h3>Pronostics du site</h3><table><tr><td>Pronostics du site</td><td>%s</td></tr><tr><td>Unibet paris joueurs</td><td>%s</td></tr><tr><td>Pronos : résultats réels</td><td>%s</td></tr></table>" % (e(l1), e(l2), e(fpr_diag_rr())))
    except Exception as ex:
        L.append("<p class='ko'>Pronostics du site : " + e(str(ex)[:200]) + "</p>")
    if test:
        L.append("<h3>Test ESPN en direct</h3><table>")
        for nom, st, txt in diag_test(): L.append("<tr><td>%s</td><td class='%s'>%s</td><td>%s</td></tr>" % (e(nom), "ok" if st == "OK" else "ko", e(st), e(txt)))
        L.append("</table>")
        L.append("<h3>Ce qu'ESPN accepte (%s)</h3><p><small>Chaque forme de demande essayée une fois. Fais une capture de ce tableau si le site n'arrive pas à charger les matchs.</small></p><table>" % e(LIGUES[LG_DEF]["nom"]))
        for nom, st, ok, txt, u in diag_espn():
            L.append("<tr><td>%s<br><small>%s</small></td><td class='%s'>%s</td><td><small>%s</small></td></tr>" % (e(nom), e(u[:110]), "ok" if ok else "ko", e(st), e(txt)))
        L.append("</table>")
    L.append("<p><small>Heure du serveur (Paris) : %s</small></p></body></html>" % e(datetime.now(FUSEAU).strftime("%d/%m/%Y %H:%M:%S")))
    return "".join(L).replace("<table>", "<div class='tw'><table>").replace("</table>", "</table></div>")   # tableaux larges : defilement dans leur cadre

# ===================== LE SERVEUR WEB =====================
import socket
COOKIE = "fsid"     # nom du cookie de connexion (different de celui du site hockey)
PREFIXE = ""        # "/foot" quand le foot est branche dans le site hockey
try:
    from foot_page import page as page_html, CSS as _CSS_TXT, JS as _JS_TXT, VCSS as _VCSS, VJS as _VJS
except Exception as _e:
    print("foot_page.py introuvable ou en erreur :", _e); page_html = None
SEC_HEADERS = (("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "strict-origin-when-cross-origin"), ("X-Frame-Options", "DENY"),
               ("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=(), usb=()"), ("Cross-Origin-Opener-Policy", "same-origin"))
CSP_BASE = "base-uri 'none'; object-src 'none'; frame-ancestors 'none'"
CSP_PAGE = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; "
            "connect-src 'self'; font-src 'self'; form-action 'self'; " + CSP_BASE)
_ASSETS = {}
def asset(nom):
    a = _ASSETS.get(nom)
    if a is None and page_html is not None:
        txt = _CSS_TXT if nom == "css" else _JS_TXT; b = txt.encode("utf-8")
        a = {"b": b, "gz": gzip.compress(b, 9), "v": _VCSS if nom == "css" else _VJS, "ct": "text/css; charset=utf-8" if nom == "css" else "text/javascript; charset=utf-8"}
        _ASSETS[nom] = a
    return a
def _lg(qs):
    v = qs.get("lg", "")
    return v if v in LIGUES else LG_DEF
def _digits(v, n=12): return "".join(ch for ch in str(v or "")[:n] if ch.isdigit())
def premiere_page():
    acc = safe(accueil) or {"m": [], "eq": {}}
    return {"lgs": [{"id": lg, "nom": LIGUES[lg]["nom"], "court": LIGUES[lg]["court"], "pays": LIGUES[lg]["pays"], "eu": 1 if est_eu(lg) else 0, "cn": 1 if est_cn(lg) else 0} for lg in LG_IDS], "def": LG_DEF,
            "fonds": [{"id": c, "nom": v[0], "court": v[1]} for c, v in FOND.items()],
            "cj": cartes_jour(), "acc": acc, "ph": photos_pour(_ph_cartes(acc.get("m"))), "today": aujourdhui(), "hk": "/" if PREFIXE else ""}
# ---- la carte du jour (cartes.py) : un joueur different chaque matin dans chaque competition, avec sa photo Wikipedia ----
def cartes_jour(L=None):
    if cartes is None: return {}
    out = {}
    for lg in (L or LG_IDS):
        c = cartes.carte(lg)
        if not c: continue
        f = pf_photo(str(c.get("id") or ""))                               # la photo preparee passe devant celle gardee ce matin
        out[lg] = dict(c, ph=[f[0]], pg=f[1], cr=pf_credit(c.get("id"))) if f and f[0] else c
    return out
def cj_joueurs(lg, j):
    """Les candidats : les plus fortes chances de marquer des prochains matchs, sinon les meilleurs buteurs de la saison."""
    if not E[lg].sync.get("init"): return []
    eqi = lambda t: {k: (E[lg].eq.get(t) or {}).get(k) for k in ("ab", "nom", "court", "logo", "coul") if (E[lg].eq.get(t) or {}).get(k)}
    L = {}
    for c in sorted(accueil_lg(lg)["m"], key=lambda c: c.get("u") or ""):
        if c.get("st") != "pre": continue
        for a, b in (("h", "a"), ("a", "h")):
            for p in c.get("j" + a) or []:
                if p.get("id") and str(p["id"]) not in L:
                    L[str(p["id"])] = {"id": str(p["id"]), "n": p["nom"], "eq": c[a], "opp": c[b], "dom": a == "h", "d": c["d"], "hr": c["hr"], "p": {k: p.get(k) for k in ("but", "passe", "dec", "dbl")}, "ei": eqi(c[a]), "oi": eqi(c[b])}
    if L: return sorted(L.values(), key=lambda x: -(x["p"]["but"] or 0))[:60]
    return [{"id": str(p[0]), "n": p[1], "eq": p[3], "g": p[6], "ei": eqi(p[3])} for p in sorted((x for x in joueurs_index() if x[2] == lg), key=lambda x: -x[6])[:40]]
def cj_photo(lg, L):
    """Le premier qui a deja sa photo ; sinon on la demande pour les trois meilleurs."""
    for x in L:
        c = photo_connue(x["id"])
        if c and c[0]: x["ph"] = [_ph_url(c[0])]; x["pg"] = c[1]; x["cr"] = pf_credit(x["id"]); return x
    for x in L[:3]:
        c = safe(photo_joueur, x["id"])
        if c and c[0]: x["ph"] = [_ph_url(c[0])]; x["pg"] = c[1]; return x
    return None
if cartes is not None: cartes.init(LG_IDS, fuseau=FUSEAU, kv_get=kv_get, kv_set=kv_set, joueurs=cj_joueurs, photo=cj_photo)
_GET = {}
def route(p):
    def deco(f): _GET[p] = f; return f
    return deco
@route("/data.json")
def r_data(qs):
    d = qs.get("d", ""); x = data_ligue(_lg(qs), d if NIGHT_RE.match(d) else None)
    return dict(x, ph=photos_pour(_ph_cartes(x.get("m")))) if isinstance(x, dict) else x
def pepites_foot():
    """Toutes les pepites du foot et leur resultat. « avant » : gardees avant le match ; « recalc » : match rejoue avec ce qui etait connu avant."""
    L = DB.q("SELECT lg,date,pid,nom,tid,opp,dom,pb,pa,pp,g,a,jou,pep,mode FROM ft_pj WHERE pep>0 ORDER BY date DESC LIMIT 30000", (), "all") or []
    nom = lambda lg, t: ((E[lg].eq.get(str(t)) or {}) if lg in E else {}).get("court") or str(t)
    a_ = aujourdhui()
    return recap_pep.bilan([tuple(r[:14]) + (r[14] == "avant",) for r in L if r[12] is not None or r[1] <= jour_plus(a_, 2)], [(i, LIGUES[i]["court"]) for i in LG_IDS], None, jour_plus(a_, -recap_pep.JOURS), a_, nom, "f")
@route("/pepites.json")
def r_pepites(qs):
    if recap_pep is None: return {"ok": False}
    d = recap_pep.servir("f", pepites_foot, qs.get("r") == "1")
    return dict(d, ph=photos_pour({str(z[0]) for x in (d.get("l") or {}).values() for z in x.get("w") or []})) if qs.get("r") == "1" else d
@route("/accueil.json")
def r_acc(qs):
    lg = qs.get("lg", "")
    a = accueil(lg if lg in E else None)
    return dict(a, ok=True, cj=cartes_jour([lg]) if lg in E else cartes_jour(), ph=photos_pour(_ph_cartes(a.get("m"))))
@route("/avenir.json")
def r_avenir(qs):
    J, vx = avenir_v(_lg(qs))
    return {"ok": True, "vieux": vx, "lg": _lg(qs), "days": J, "eq": eq_pub(_lg(qs)), "ph": photos_pour(_ph_cartes([c for j in J or [] for c in j.get("m") or []]))}
@route("/live.json")
def r_live(qs):
    d = live(); v = str(qs.get("v") or "")[:20]
    return {"ok": True, "same": 1, "v": d["v"], "t": d.get("t")} if v and v == d.get("v") else dict(d, ph=photos_pour(_ph_cartes(d.get("m"))))
@route("/match.json")
def r_match(qs):
    x = detail(_lg(qs), _digits(qs.get("id"))); return {"ok": x is not None, "m": x, "ph": photos_pour(_ph_cartes([x])) if x else {}}
@route("/team.json")
def r_team(qs):
    x = equipe(_lg(qs), _digits(qs.get("id"))); return {"ok": x is not None, "t": x}
def _tirs_foot(k):
    lg, eid = k.split(":", 1)
    return tirs.foot(_summ(lg, eid)) if lg in E and eid in E[lg].m else None
tirs.init(foot=_tirs_foot)
@route("/tirs.json")
def r_tirs(qs):
    """Les tirs d'un match : combien, a quelle mi-temps, et qui."""
    return tirs.payload("foot", _lg(qs) + ":" + _digits(qs.get("id")), str(qs.get("v") or "")[:12])
@route("/gardiens.json")
def r_gardiens(qs):
    """Les gardiens d'un ou deux clubs, dans cette competition."""
    lg = _lg(qs); D = {t: gardiens_de(lg, t) for t in [_digits(x) for x in str(qs.get("eq") or "")[:30].split(",")][:2] if t and t in E[lg].eq}
    P = photos_pour([g["id"] for L in D.values() for g in L]) if D else {}
    return {"ok": bool(D), "E": {t: [dict(g, ph=P.get(g["id"]) or "") for g in L] for t, L in D.items()}}
@route("/player.json")
def r_player(qs):
    x = joueur(_lg(qs), _digits(qs.get("id")))
    if x:
        c = photo_connue(str(x.get("id") or ""))
        if c and c[0]: x = dict(x, photo=_ph_url(c[0]), phpg=c[1], phc=pf_credit(x.get("id")))          # photo Wikipedia deja trouvee : affichee tout de suite
    return {"ok": x is not None, "p": x}
@route("/photo.json")
def r_photo(qs):
    pid = _digits(qs.get("id"))
    if not pid: return {"ok": False}
    u, pg, _t = photo_joueur(pid)
    return {"ok": True, "u": _ph_url(u), "pg": pg if u else "", "c": pf_credit(pid) if u else ""}
@route("/photos.json")
def r_photos(qs):
    """Les photos deja trouvees des joueurs affiches dans une liste (60 au plus) ; vide si rien n'est connu : la page ne redemande pas."""
    ids = [i for i in (_digits(x) for x in str(qs.get("ids") or "")[:900].split(",")[:60]) if i]
    d = photos_pour(ids); return {"ok": True, "ph": {i: d.get(i, "") for i in ids}}
@route("/players.json")
def r_players(qs): return {"ok": True, "p": joueurs_index(), "eq": {lg: eq_pub(lg) for lg in LG_IDS}}
@route("/fiabilite.json")
def r_fiab(qs):
    f = fiabilite(_lg(qs)); return {"ok": f is not None, "f": f}
@route("/fiabj.json")
def r_fiabj(qs):
    f = fiab_joueurs(_lg(qs)); return {"ok": f is not None, "f": f, "pv": FC.S.preuve if nc_ok() else None}
@route("/pronos.json")
def r_pronos(qs):
    d = fpr_payload(); ids = set()
    for x in _fpr_jambes(d): ids.add(x.get("pid")); ids.update(x["p2"] if isinstance(x.get("p2"), (list, tuple)) else ())
    return dict(d, ph=photos_pour(i for i in ids if i))
class H(http.server.BaseHTTPRequestHandler):
    timeout = 30
    server_version = "Analyzer"; sys_version = ""
    _csp = None
    def log_message(self, *a): pass
    def end_headers(self):
        for k, v in SEC_HEADERS: self.send_header(k, v)
        self.send_header("Content-Security-Policy", self._csp or CSP_BASE)
        if (self.headers.get("X-Forwarded-Proto") or "").lower() == "https": self.send_header("Strict-Transport-Security", "max-age=31536000")
        super().end_headers()
    def _out(self, b, ct, code=200, cache="no-store", extra=()):
        if isinstance(b, str): b = b.encode("utf-8")
        gz = len(b) > 1200 and "gzip" in (self.headers.get("Accept-Encoding") or "").lower()
        if gz: b = rapide.gz(b)
        self.send_response(code); self.send_header("Content-Type", ct)
        if cache: self.send_header("Cache-Control", cache)
        self.send_header("Vary", "Accept-Encoding")
        if gz: self.send_header("Content-Encoding", "gzip")
        for k, v in extra: self.send_header(k, v)
        self.send_header("Content-Length", str(len(b))); self.end_headers()
        if self.command != "HEAD":
            try: self.wfile.write(b)
            except (BrokenPipeError, ConnectionResetError): self.close_connection = True          # le visiteur est parti
    def _asset(self, nom):
        a = asset(nom)
        if a is None:
            self.send_response(404); self.send_header("Content-Length", "0"); self.end_headers(); return
        qs = urllib.parse.parse_qs(self.path.split("?", 1)[1]) if "?" in self.path else {}
        bon = qs.get("v", [""])[0] == a["v"]; etag = '"' + a["v"] + '"'
        if self.headers.get("If-None-Match") == etag:
            self.send_response(304); self.send_header("ETag", etag); self.end_headers(); return
        gz = "gzip" in (self.headers.get("Accept-Encoding") or "").lower(); b = a["gz"] if gz else a["b"]
        self.send_response(200); self.send_header("Content-Type", a["ct"]); self.send_header("ETag", etag); self.send_header("Vary", "Accept-Encoding")
        self.send_header("Cache-Control", "public, max-age=31536000, immutable" if bon else "no-cache")
        if gz: self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Length", str(len(b))); self.end_headers()
        if self.command != "HEAD": self.wfile.write(b)
    def _photo(self, nom):
        """Une photo preparee : le numero du joueur seulement, jamais un chemin."""
        pid = nom[:-5] if nom.endswith(".webp") else ""; b = None
        if pid.isdigit() and pid in PF:
            try:
                with open(os.path.join(_PFD, pid + ".webp"), "rb") as f: b = f.read()
            except OSError: pass
        if b is None:
            self.send_response(404); self.send_header("Content-Length", "0"); self.end_headers(); return
        self.send_response(200); self.send_header("Content-Type", "image/webp"); self.send_header("Cache-Control", "public, max-age=31536000, immutable" if "v=" + PF_V in self.path else "public, max-age=3600")
        self.send_header("Content-Length", str(len(b))); self.end_headers()
        if self.command != "HEAD": self.wfile.write(b)
    def _sid(self):
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == COOKIE: return v.strip()
        return ""
    def _cookie(self, tok):
        sec = "; Secure" if (self.headers.get("X-Forwarded-Proto") or "").lower() == "https" else ""
        chemin = PREFIXE or "/"
        if not tok: return COOKIE + "=; Path=" + chemin + "; Max-Age=0; HttpOnly; SameSite=Lax" + sec
        return COOKIE + "=" + tok + "; Path=" + chemin + "; Max-Age=" + str(SESS_DAYS * 86400) + "; HttpOnly; SameSite=Lax" + sec
    def _send_json(self, obj, code=200, tok=None):
        self._out(json.dumps(obj, ensure_ascii=True), "application/json; charset=utf-8", code, extra=(("Set-Cookie", self._cookie(tok)),) if tok is not None else ())
    def _qs(self):
        qs = {}
        if "?" in self.path:
            for k, v in urllib.parse.parse_qs(self.path.split("?", 1)[1]).items(): qs[k] = v[0][:40]
        return qs
    def _api(self, method):
        path = self.path.split("?", 1)[0]; qs = self._qs()
        ent = API.get((method, path))
        if not ent: return self._send_json({"ok": False, "err": "Route inconnue."}, 404)
        b = {}
        if method == "POST":
            if (self.headers.get("Content-Type") or "").split(";")[0].strip().lower() != "application/json": return self._send_json({"ok": False, "err": "Format invalide."}, 415)
            try: n = int(self.headers.get("Content-Length") or 0)
            except Exception: n = 0
            if n > 8192: return self._send_json({"ok": False, "err": "Requête trop grosse."}, 413)
            try: b = json.loads(self.rfile.read(n).decode("utf-8") or "{}") if n > 0 else {}
            except Exception: return self._send_json({"ok": False, "err": "Requête illisible."}, 400)
            if not isinstance(b, dict): return self._send_json({"ok": False, "err": "Requête illisible."}, 400)
        fn, need = ent
        try:
            u = user_from_tok(self._sid()) if (need or path == "/api/me") else None
            if need and not u: return self._send_json({"ok": False, "err": "Connecte-toi d'abord.", "auth": False}, 401)
            if need == 2 and not is_admin(u): return self._send_json({"ok": False, "err": "Accès réservé à l'administrateur."}, 403)
            r = fn(self, u, qs, b)
        except Exception as e:
            print("API KO", path, type(e).__name__, e)
            r = ({"ok": False, "err": "Base de données indisponible pour le moment. Réessaie dans un instant."}, 200)
        self._send_json(r[0], r[1], r[2] if len(r) > 2 else None)
    def do_POST(self):
        if self.path.startswith("/api/"): return self._api("POST")
        self.send_response(404); self.send_header("Content-Length", "0"); self.end_headers()
    def do_HEAD(self):
        self.send_response(200); self.send_header("Content-Type", "text/plain"); self.send_header("Content-Length", "0"); self.end_headers()
    def do_GET(self):
        rapide.visite()
        path = self.path.split("?", 1)[0]
        if path.startswith("/vig/"): return rapide.repond(self, path)
        if path == "/ping":
            self.send_response(200); self.send_header("Content-Type", "text/plain"); self.send_header("Cache-Control", "no-store"); self.send_header("Content-Length", "2"); self.end_headers(); self.wfile.write(b"ok"); return
        if path == "/app.css": return self._asset("css")
        if path == "/app.js": return self._asset("js")
        if path.startswith("/ph/"): return self._photo(path[4:])
        if path == "/photos": return self._out(pf_page(), "text/html; charset=utf-8", cache="public, max-age=3600")
        if path.startswith("/api/"): return self._api("GET")
        if path in _GET:
            try: obj = _GET[path](self._qs())
            except Exception as e:
                print("route KO", path, type(e).__name__, e); obj = {"ok": False, "err": "Erreur passagère, réessaie dans un instant."}
            return self._out(json.dumps(obj, ensure_ascii=True), "application/json; charset=utf-8")
        if path == "/diag":
            test = "test=1" in self.path and rl_count("diag:" + client_ip(self), 60) < 3
            if test: rl_add("diag:" + client_ip(self))
            try: b = diag_page(test)
            except Exception as ex: b = "<h2>Erreur</h2><p>" + _html.escape(str(ex)[:300]) + "</p>"
            return self._out(b, "text/html; charset=utf-8")
        if path != "/":
            self.send_response(404); self.send_header("Content-Type", "text/plain; charset=utf-8"); self.send_header("Content-Length", "9"); self.end_headers(); self.wfile.write(b"Not found"); return
        t = self._sid()
        if t: touch_tok(t)
        threading.Thread(target=count_visit, daemon=True).start()
        try:
            if page_html is None: raise Exception("foot_page.py manquant")
            html = page_html(premiere_page()); self._csp = CSP_PAGE
            i = urllib.parse.parse_qs(self.path.split("?", 1)[1]).get("t", [""])[0][:12] if envoi.H and "?" in self.path else ""      # la page d'un ticket envoye, rechargee
            if i: html = envoi.habille(html, i, envoi.base_de(self))
        except Exception as ex:
            print("page KO", type(ex).__name__, ex)
            html = "<!doctype html><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><h2>Chargement impossible pour le moment</h2><p>Réessaie dans un instant. (" + _html.escape(str(ex)[:120]) + ")</p>"
        self._out(html, "text/html; charset=utf-8")

def lancer():
    PORT = int(os.environ.get("PORT", "8091"))
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    socketserver.ThreadingTCPServer.daemon_threads = True
    print("Base :", DB.kind, "(conservée)" if DB.persistent else "(TEMPORAIRE : ajoute DATABASE_URL)", "| admin :", ADMIN_USER or "aucun (ajoute ADMIN_USER)")
    if (os.environ.get("COLLECTE") or "1") != "0": threading.Thread(target=collecte, daemon=True).start()
    else: safe(charger)
    if ROBOT_ON: threading.Thread(target=robot, daemon=True).start()
    print("Serveur foot lancé sur le port", PORT)
    try:
        import econome
        econome.installer_arret()
    except ImportError: pass
    with socketserver.ThreadingTCPServer(("0.0.0.0", PORT), H) as s:
        s.serve_forever()
# ===================== FOOT BRANCHE DANS LE SITE HOCKEY =====================
# serveur.py (hockey) fait : FOOT.demarrer_commun("/foot", robot_mini) puis utilise FOOT.aiguilleur(H).
# Toutes les adresses qui commencent par /foot vont au foot, le reste au hockey. Un seul service Render.
def demarrer_commun(prefixe="/foot", robot=None):
    global PREFIXE, ROBOT_COMMUN
    PREFIXE = "/" + prefixe.strip("/"); ROBOT_COMMUN = robot
    print("Foot : base", DB.kind, "(conservée)" if DB.persistent else "(TEMPORAIRE)", "| admin :", ADMIN_USER or "aucun", "| adresse :", PREFIXE + "/")
    if (os.environ.get("COLLECTE") or "1") != "0": threading.Thread(target=collecte, daemon=True).start()
    else: safe(charger)
def _h_prefixe():
    class HP(H):
        _redir = None
        def parse_request(self):
            ok = super().parse_request()
            if ok:
                p = self.path
                if p == PREFIXE or p.startswith(PREFIXE + "?"): self._redir = PREFIXE + "/" + p[len(PREFIXE):]
                self.path = p[len(PREFIXE):] or "/"
                if not self.path.startswith("/"): self.path = "/" + self.path
            return ok
        def do_GET(self):
            if self._redir:
                self.send_response(301); self.send_header("Location", self._redir); self.send_header("Content-Length", "0"); self.end_headers(); return
            return H.do_GET(self)
    return HP
# ---- alertes : buts et absences des joueurs suivis (appele par alertes.py) ----
def _al_txt(lg, m):
    n = lambda t: (E[lg].eq.get(t) or {}).get("court") or (E[lg].eq.get(t) or {}).get("nom") or "?"
    return "%s %s - %s %s" % (n(m["h"]), m.get("bh") or 0, m.get("ba") or 0, n(m["a"])) + (" · match terminé" if m.get("st") == "post" else (" · " + str(m["clk"]) if m.get("clk") else ""))
def evs(m):
    """Les buts et les cartons d'un match : la feuille detaillee (avec les passes, relue toutes les minutes), plus un but tout juste marque, deja dans le direct (relu toutes les 10 secondes)."""
    D, V = m.get("evd") or [], m.get("ev") or []; B = ("but", "pen", "csc")
    if not D or not V: return D or V
    n = {}; out = list(D); reste = int(m.get("bh") or 0) + int(m.get("ba") or 0) - sum(1 for e in D if e.get("k") in B)
    for e in D:
        if e.get("k") in B: n[str(e.get("p") or "")] = n.get(str(e.get("p") or ""), 0) + 1
    for e in V:
        if e.get("k") not in B: continue
        p = str(e.get("p") or "")
        if n.get(p, 0) > 0: n[p] -= 1
        elif reste > 0: out.append(e); reste -= 1
    return out
def al_buts():
    out = []; d0 = jour_plus(aujourdhui(), -1); d1 = jour_plus(d0, 2)
    for lg in LG_IDS:
        for m in list(E[lg].m.values()):
            if not d0 <= str(m.get("date") or "") <= d1 or m.get("st") not in ("pre", "in", "post"): continue
            n = {}; pas = {}; fait = {}; fin = m.get("st") == "post"
            for e in m.get("evd") or []:          # les passes sont dans la feuille detaillee (relue toutes les minutes)
                if e.get("k") in ("but", "pen") and e.get("ap"): pas[str(e["ap"])] = pas.get(str(e["ap"]), 0) + 1; fait[str(e["ap"])] = veille.but_de(str(e.get("n") or "").split(" ", 1)[-1])
            for e in m.get("ev") or m.get("evd") or []:          # les buts, dans le direct (relu toutes les 10 secondes)
                if e.get("k") in ("but", "pen") and e.get("p"): n[str(e["p"])] = n.get(str(e["p"]), 0) + 1; fait[str(e["p"])] = "But"
            # le resultat se juge apres 90 minutes : en cas de prolongation, on attend le controle officiel (« Mes tickets »)
            net = fin and not m.get("ap") and not m.get("tab") and m.get("bh") is not None and m.get("ba") is not None
            out.append({"cle": "foot:" + str(m["eid"]), "s": "f", "lg": lg, "buts": n, "txt": _al_txt(lg, m), "pas": pas, "fait": fait, "mid": str(m["eid"]), "fin": fin,
                        "gagne": (str(m["h"]) if m["bh"] > m["ba"] else str(m["a"]) if m["bh"] < m["ba"] else "N") if net else None})
    return out
def al_en_cours(): return any(m.get("st") == "in" for lg in LG_IDS for m in list(E[lg].m.values()))
_ALP = {"t": 0.0, "L": []}
def _al_proches():
    """Les matchs qui commencent dans les 12 heures (liste refaite toutes les 30 secondes)."""
    if time.time() - _ALP["t"] > 30:
        now = maintenant(); L = []
        for lg in LG_IDS:
            for i, m in list(E[lg].m.items()):
                u = iso_utc(m.get("utc")) if m.get("st") in ("pre", "in") else None
                if u and -300 < (u - now).total_seconds() < 12 * 3600: L.append((lg, i, u))
        _ALP["L"], _ALP["t"] = L, time.time()
    return _ALP["L"]
def al_absent(f):
    """Ce joueur est-il titulaire, remplacant, hors du groupe ou suspendu pour son match du jour ? None si on ne sait pas encore."""
    now = maintenant()
    for lg, i, u in _al_proches():
        m = E[lg].m.get(i) or {}
        if m.get("st") not in ("pre", "in") or f["eq"] not in (m.get("h"), m.get("a")) or not -300 < (u - now).total_seconds() < 12 * 3600: continue
        qui = _al_txt(lg, {"h": m["h"], "a": m["a"]}).replace(" 0 - 0 ", " - ") + " à " + heure_paris(u); X = (m.get("xi") or {}).get(f["eq"])
        if X and X.get("xi"):
            if f["id"] in {str(p[0]) for p in X["xi"]}: return ("joue", "")
            if f["id"] in {str(p[0]) for p in X.get("banc") or []}: return ("banc", "Il commence sur le banc (" + qui + ").")
            return ("abs", "Il n'est pas dans le groupe officiel (" + qui + ").") if X.get("banc") else None
        S = ((safe(effectif, lg, f["eq"], m["date"]) or {}).get("j") or {}).get(f["id"])
        if S and S.get("flag") == "susp": return ("susp", "Il a pris un carton rouge (" + qui + ").")
        return None
    return None
# ---- aujourd'hui, tous les sports (jour.py) ----
def jr_pronos():
    """Les pronos deja prets, sans rien recalculer. Juste apres un demarrage : ceux enregistres avant l'arret."""
    if _fprx["d"]: return [_fprx["d"]]
    if not all(E[lg].sync.get("init") or len(E[lg].m) >= 30 for lg in LG_IDS): return []
    return [d for d in (_jl(r[0]) for r in DB.q("SELECT data FROM ft_prono WHERE lg=? AND night>=? ORDER BY night LIMIT 2", (FPR_LG, aujourdhui()), "all") or []) if d]
def jr_liste():
    """Tous les clubs et tous les joueurs, une seule fois chacun (leur championnat d'abord, sinon leur coupe), pour la recherche partout. En dernier : le numero du club."""
    vu = set(); J = {}
    for lg in LG_DOM + LG_EU:
        for t in index(lg)["teams"] or E[lg].eq:
            e = E[lg].eq.get(t)
            if not e or t in vu: continue
            vu.add(t); yield ("foot", lg, "t", str(t), e.get("nom") or e.get("court") or "?", "Club, " + LIGUES[lg]["nom"], "", e.get("logo") or "", _ev_coul(e.get("coul")), 0.95 if lg in ("l1", "liga", "pl", "bl", "sa") else 0.5, str(t))
    for r in joueurs_index():
        a = J.get(r[0]); c = (0 if r[2] in LG_DOM else 1, -r[8])
        if a is None or c < a[0]: J[r[0]] = (c, r)
    for c, r in J.values():
        e = E[r[2]].eq.get(r[3]) or {}
        yield ("foot", r[2], "p", str(r[0]), r[1], (e.get("nom") or r[4] or "?") + ", " + LIGUES[r[2]]["nom"], "", e.get("logo") or "", _ev_coul(e.get("coul")), min(0.9, (r[6] + r[7]) / 20.0), str(r[3]))
# ---- envoyer un ticket a un pote (envoi.py) ----
def _ev_coul(c):
    """La couleur du club, comme dans les pages (fonction doux de cartes.py)."""
    c = "#" + str(c or "2b2a55").lower()
    if not re.match(r"^#[0-9a-f]{6}$", c): return "#33414f"
    if re.match(r"^#f.f.f.$", c): return "#eceff3"
    if re.match(r"^#0.[0-3].[ef].$", c): return "#0a55b5"
    return "#cf1f2b" if re.match(r"^#[ef].[0-3].[0-3].$", c) else c
def ev_connu(lg, d, mid, pid):
    """Les vrais noms d'un pari (match, club, joueur). None si le site ne les connait pas."""
    m = E[lg].m.get(mid) if lg in E else None
    if not m: return None
    q = lambda t: E[lg].eq.get(t) or {}
    court = lambda t: q(t).get("court") or q(t).get("nom") or q(t).get("ab") or "?"
    b = {"A": court(m["h"]), "B": court(m["a"]), "m": "%s|%s|%s" % (lg, mid, m["date"]), "h": heure_paris(iso_utc(m.get("utc"))), "u": m.get("utc") or ""}
    if pid == "eq:N": return dict(b, n="Match nul")
    t = nom = None; ph = ""
    if pid[:3] == "eq:":
        if pid[3:] not in (m["h"], m["a"]): return None
        t = pid[3:]; nom = q(t).get("nom") or court(t)
    else:
        c = safe(detail, lg, mid) or {}
        for k, z in (("jh", m["h"]), ("ja", m["a"])):
            for p in c.get(k) or []:
                if str(p.get("id")) == pid: t, nom = z, p.get("nom")
        if not nom:          # match deja passe : le suivi garde le nom de chaque joueur
            r = DB.q("SELECT nom,tid FROM ft_pj WHERE lg=? AND eid=? AND pid=?", (lg, mid, pid), "one")
            if r: nom, t = r[0], str(r[1])
        if not nom or t not in (m["h"], m["a"]): return None
        ph = photos_pour([pid]).get(pid) or ""
        if ph.startswith("ph/"): ph = PREFIXE + "/" + ph
    return dict(b, n=nom, eq=t, sg=q(t).get("ab") or "", lo=q(t).get("logo") or "", co=_ev_coul(q(t).get("coul")), ph=ph)
def ev_photo(pid):
    """La photo libre d'un joueur (dossier photos_foot), pour l'image d'un ticket envoye."""
    if not str(pid).isdigit() or str(pid) not in PF: return None
    with open(os.path.join(_PFD, str(pid) + ".webp"), "rb") as f: return f.read()
def aiguilleur(AutreH):
    """Choisit le site (foot ou hockey) en lisant la 1re ligne de la requete sans la consommer."""
    HP = _h_prefixe()
    def choisir(request, client_address, server):
        cls = AutreH
        try:
            request.settimeout(20); buf = b""
            for _ in range(40):
                buf = request.recv(2048, socket.MSG_PEEK)
                if not buf or b"\n" in buf: break
                time.sleep(0.05)
            mots = buf.split(b"\n", 1)[0].split(b" ")
            if len(mots) >= 2:
                c = mots[1].decode("latin-1")
                if c == PREFIXE or c.startswith(PREFIXE + "/") or c.startswith(PREFIXE + "?"): cls = HP
        except Exception:
            pass
        return cls(request, client_address, server)
    return choisir
if __name__ == "__main__":
    lancer()
