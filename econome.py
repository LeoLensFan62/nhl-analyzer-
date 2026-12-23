# =====================================================================
#  MODE ECONOME DE LA BASE NEON  -  NHL/KHL Analyzer by xLeo62
#
#  A mettre sur GitHub a cote de serveur.py (meme dossier).
#
#  Sans ce fichier, le site lit et ecrit dans Neon a chaque instant :
#  Neon ne dort jamais et le transfert explose (limites du plan gratuit).
#  Avec ce fichier :
#   - au demarrage, le site telecharge UNE copie compressee de la base ;
#   - il travaille ensuite sur cette copie locale (rapide et gratuit) ;
#   - toutes les heures, s'il y a du nouveau, il renvoie une copie a Neon ;
#   - compte cree, pari joue : copie envoyee sous 2 minutes ;
#   - juste avant chaque arret (mise en ligne, redemarrage), il envoie
#     une derniere copie : rien n'est perdu.
#  Neon dort donc presque tout le temps.
#
#  Pour revenir a l'ancien fonctionnement : variable DB_ECO = 0 sur Render.
#  Etat : page Diagnostic du site (ligne « Base de données »).
# =====================================================================
import os, sys, re, time, json, zlib, hashlib, threading, secrets, signal, sqlite3

DB_URL = (os.environ.get("DATABASE_URL") or "").strip()
def _env_f(k, d):
    try: return float(os.environ.get(k) or d)
    except ValueError: return d
PERIODE = max(120.0, _env_f("ECO_MINUTES", 60) * 60)   # sauvegarde normale, seulement s'il y a du nouveau
URGENT_DELAI = 90.0       # compte cree, pari joue : sauvegarde 1 min 30 apres
URGENT_ECART = 600.0      # ... mais au plus une sauvegarde urgente toutes les 10 min
RELEVE_S = 600.0          # apres le chargement : 10 min a guetter la derniere copie de l'ancien serveur
RELEVE_PAS = 15.0
REESSAI = 300.0           # envoi rate : nouvel essai 5 min plus tard
GARDER = 3                # copies gardees dans Neon pour chaque base
MORCEAU = 4 << 20         # la copie compressee est envoyee en morceaux de 4 Mo
ARRET_MAX = 25.0          # Render coupe le serveur 30 s apres le signal d'arret
NIVEAU, NIVEAU_ARRET = 6, 1
INST = secrets.token_hex(4)   # nom de ce serveur (change a chaque demarrage)
COPIES = {}
_LK = threading.RLock()       # une seule operation Neon (sauvegarde, releve) a la fois
_FIL = {"lance": False, "releve_t": 0.0, "err": "", "schema": False}
_ARRET = {"en_cours": False, "installe": False}

def actif():
    """Mode econome : par defaut des que DATABASE_URL est une base Postgres (sauf DB_ECO=0)."""
    if (os.environ.get("DB_ECO") or "1").strip().lower() in ("0", "non", "off", "false"): return False
    if not DB_URL.startswith(("postgres://", "postgresql://")): return False
    try:
        import psycopg2  # noqa: F401
    except Exception:
        return False
    return True

# ---------------- causes d'erreur en clair (jamais l'adresse ni le mot de passe) ----------------
CAUSES = (("exceeded the", "limite du plan gratuit de Neon atteinte (quota dépassé) : attendre la remise à zéro du mois ou changer de projet"),
          ("quota", "limite du plan gratuit de Neon atteinte (quota dépassé) : attendre la remise à zéro du mois ou changer de projet"),
          ("no module named", "module psycopg2 absent : requirements.txt doit contenir psycopg2-binary"),
          ("modulenotfound", "module psycopg2 absent : requirements.txt doit contenir psycopg2-binary"),
          ("import of psycopg2", "module psycopg2 absent : requirements.txt doit contenir psycopg2-binary"),
          ("could not translate host name", "adresse de la base introuvable : base Postgres supprimée ou expirée ?"),
          ("name or service not known", "adresse de la base introuvable : base Postgres supprimée ou expirée ?"),
          ("nodename nor servname", "adresse de la base introuvable : base Postgres supprimée ou expirée ?"),
          ("password authentication failed", "mot de passe refusé : DATABASE_URL n'est plus à jour"),
          ("no pg_hba.conf entry", "connexion refusée par la base"),
          ("does not exist", "base ou utilisateur introuvable : DATABASE_URL n'est plus à jour"),
          ("timeout", "la base ne répond pas (délai dépassé)"),
          ("timed out", "la base ne répond pas (délai dépassé)"),
          ("connection refused", "connexion refusée : base Postgres arrêtée ou suspendue ?"),
          ("suspend", "base Postgres suspendue"),
          ("expire", "base Postgres expirée"),
          ("too many connections", "trop de connexions ouvertes sur la base"),
          ("ssl", "connexion sécurisée refusée"),
          ("invalid dsn", "DATABASE_URL mal écrite"),
          ("missing \"=\"", "DATABASE_URL mal écrite"),
          ("copie abîmée", "copie Neon abîmée (une copie plus ancienne est essayée)"),
          ("copie incomplète", "copie Neon incomplète (une copie plus ancienne est essayée)"),
          ("no space left", "disque du serveur plein"),
          ("database is locked", "copie locale occupée"),
          ("disk i/o", "erreur de lecture/écriture du disque du serveur"))
def cause(txt):
    t = str(txt or "").lower()
    return next((m for k, m in CAUSES if k in t), "autre erreur")

# ---------------- petits outils ----------------
def _pg():
    import psycopg2
    cx = psycopg2.connect(DB_URL, connect_timeout=15, application_name="econome")
    cx.autocommit = True
    if not _FIL["schema"]:
        cur = cx.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS eco_copie(id BIGSERIAL PRIMARY KEY,nom TEXT NOT NULL,inst TEXT NOT NULL,t BIGINT NOT NULL,"
                    "final INTEGER NOT NULL DEFAULT 0,brut BIGINT NOT NULL,taille BIGINT NOT NULL,nb INTEGER NOT NULL,sha TEXT NOT NULL)")
        cur.execute("CREATE TABLE IF NOT EXISTS eco_morceau(copie BIGINT NOT NULL,n INTEGER NOT NULL,data BYTEA NOT NULL,PRIMARY KEY(copie,n))")
        cur.close(); _FIL["schema"] = True
    return cx
_COLS = ("id", "inst", "t", "final", "brut", "taille", "nb", "sha")
def _metas(cur, nom, n=GARDER):
    cur.execute("SELECT " + ",".join(_COLS) + " FROM eco_copie WHERE nom=%s ORDER BY id DESC LIMIT %s", (nom, int(n)))
    return [dict(zip(_COLS, r)) for r in cur.fetchall()]
def _effacer(p):
    try: os.remove(p)
    except OSError: pass
def _effacer_base(p):
    for x in (p, p + "-journal", p + "-wal", p + "-shm"): _effacer(x)
def _mo(n):
    return ("%.1f Mo" % (n / 1e6)).replace(".", ",") if n >= 1e5 else "%d ko" % max(1, round(n / 1e3))
def _ilya(t):
    s = max(0, time.time() - t)
    if s < 90: return "il y a %d s" % s
    if s < 5400: return "il y a %d min" % round(s / 60)
    return "il y a %.1f h" % (s / 3600)
def _quand(t):
    try:
        import datetime as _d
        try:
            from zoneinfo import ZoneInfo
            z = ZoneInfo("Europe/Paris")
        except Exception:
            z = _d.timezone.utc
        return _d.datetime.fromtimestamp(t, z).strftime("%d/%m %H:%M")
    except Exception:
        return "?"
def _log(*a):
    try: print("Mode économe :", *a, flush=True)
    except Exception: pass
def _compresser(src, dst, niveau):
    co = zlib.compressobj(niveau); h = hashlib.sha256(); brut = taille = 0
    with open(src, "rb") as f, open(dst, "wb") as g:
        while True:
            b = f.read(1 << 20)
            if not b: break
            brut += len(b); z = co.compress(b)
            if z: h.update(z); g.write(z); taille += len(z)
            time.sleep(0)
        z = co.flush(); h.update(z); g.write(z); taille += len(z)
    return brut, taille, h.hexdigest(), max(1, -(-taille // MORCEAU))
def _envoyer(cx, nom, zp, brut, taille, sha, nb, final):
    import psycopg2
    cx.autocommit = False
    try:
        cur = cx.cursor()
        cur.execute("INSERT INTO eco_copie(nom,inst,t,final,brut,taille,nb,sha) VALUES(%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id",
                    (nom, INST, int(time.time()), 1 if final else 0, brut, taille, nb, sha))
        cid = cur.fetchone()[0]
        with open(zp, "rb") as f:
            for n in range(nb):
                cur.execute("INSERT INTO eco_morceau(copie,n,data) VALUES(%s,%s,%s)", (cid, n, psycopg2.Binary(f.read(MORCEAU))))
        cx.commit()          # tout ou rien : une copie coupee en route n'existe pas
    except Exception:
        try: cx.rollback()
        except Exception: pass
        raise
    finally:
        try: cx.autocommit = True
        except Exception: pass
    try:                     # menage : on garde les GARDER dernieres copies
        cur = cx.cursor()
        cur.execute("SELECT id FROM eco_copie WHERE nom=%s ORDER BY id DESC OFFSET %s", (nom, GARDER))
        vieux = [r[0] for r in cur.fetchall()]
        if vieux:
            cur.execute("DELETE FROM eco_morceau WHERE copie = ANY(%s)", (vieux,))
            cur.execute("DELETE FROM eco_copie WHERE id = ANY(%s)", (vieux,))
        cur.execute("DELETE FROM eco_morceau WHERE copie NOT IN (SELECT id FROM eco_copie)")
    except Exception as e:
        _log("ménage des vieilles copies raté :", cause(e))
    return cid
def _valeur(v):
    if isinstance(v, memoryview): return bytes(v)
    n = type(v).__name__
    if n == "Decimal": return float(v)
    if n in ("datetime", "date", "time"): return v.isoformat()
    return v

class Copie:
    """La copie locale d'une base (hockey ou foot) et ses sauvegardes vers Neon."""
    def __init__(self, nom, chemin, tables, store):
        self.nom = nom; self.chemin = os.path.abspath(chemin); self.tables = tuple(tables); self.st = store
        self.pret = False; self.fichier_ok = False; self.origine = ""
        self.ref = 0                  # n° de la copie Neon sur laquelle ce serveur est base
        self.ref_t = 0.0; self.charge_t = 0.0; self.charge_meta = None
        self.base = None              # compteur de changements sqlite a la derniere copie
        self.force = False            # sauvegarde a faire meme sans changement
        self.urgent_t = None; self.dern_urgent = 0.0
        self.sauve = None; self.err = ""; self.err_t = 0.0; self.reessai_t = 0.0
        self.n_ok = 0; self.n_ko = 0; self.recharges = 0; self.migres = 0
        COPIES[nom] = self
    # ----- demarrage -----
    def _info(self):
        try:
            with open(self.chemin + ".info") as f: return json.load(f)
        except Exception: return {}
    def _ecrire_info(self, cid):
        try:
            with open(self.chemin + ".info", "w") as f: json.dump({"nom": self.nom, "id": cid, "inst": INST, "t": int(time.time())}, f)
        except Exception: pass
    def preparer(self):
        """Appele par la base au moment de s'ouvrir. Renvoie True si le fichier local vient d'etre remplace."""
        if self.fichier_ok: return False
        info = self._info()
        cx = _pg()
        try:
            cur = cx.cursor(); ms = _metas(cur, self.nom)
            if ms and info.get("nom") == self.nom and info.get("id") == ms[0]["id"] and os.path.exists(self.chemin):
                self.origine = "locale"; self.charge_meta = ms[0]          # meme disque, rien de plus recent dans Neon
            elif ms:
                err = None
                for m in ms:                                                # la plus recente, sinon la precedente
                    try:
                        tmp = self._telecharger(cur, m)
                        _effacer_base(self.chemin); os.replace(tmp, self.chemin)
                        self.origine = "neon"; self.charge_meta = m; err = None; break
                    except Exception as e:
                        err = e; _log("copie n°%s illisible :" % m["id"], cause(e))
                        _effacer(self.chemin + ".charge")
                if err is not None: raise err
            else:
                _effacer_base(self.chemin); _effacer(self.chemin + ".info")
                self.origine = "vide"; self.charge_meta = None              # 1re fois : on reprendra les tables de Neon
            self.ref = ms[0]["id"] if ms else 0
        finally:
            try: cx.close()
            except Exception: pass
        self.fichier_ok = True
        return self.origine != "locale"
    def apres_schema(self):
        """Appele par la base une fois les tables creees dans la copie locale (verrou de la base tenu)."""
        if self.pret: return
        try:
            if self.origine == "vide":
                self.migres = self._migrer()
                self.force = True; self.urgent_t = time.time() + URGENT_DELAI
                _log("« %s » : 1re mise en route, %d ligne(s) reprises des tables Neon" % (self.nom, self.migres))
            elif self.origine == "neon":
                _log("« %s » : copie n°%s chargée (%s)" % (self.nom, self.charge_meta["id"], _mo(self.charge_meta["taille"])))
            else:
                self.force = True        # copie locale reprise : elle peut contenir du nouveau pas encore envoye
            self._ecrire_info(self.ref)
            self.base = self.st.cx.total_changes
            self.charge_t = self.ref_t = time.time(); self.pret = True; self.err = ""
        except Exception:
            self.fichier_ok = False      # on recommencera de zero au prochain essai
            raise
        _lancer_fil()
    def _migrer(self):
        """Une seule fois : recopie les tables Postgres actuelles dans la copie locale."""
        lite = self.st.cx; n = 0
        pg = _pg(); pg.autocommit = False
        try:
            cur = pg.cursor()
            cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")
            exist = {r[0] for r in cur.fetchall()}
            for t in self.tables:
                if t not in exist: continue
                cl = [r[1] for r in lite.execute("PRAGMA table_info(%s)" % t).fetchall()]
                cur.execute("SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name=%s", (t,))
                cp = {r[0] for r in cur.fetchall()}
                cols = [c for c in cl if c in cp]
                if not cols: continue
                sc = pg.cursor(name="eco_" + t); sc.itersize = 2000
                sc.execute("SELECT " + ",".join('"%s"' % c for c in cols) + " FROM " + t)
                ins = "INSERT OR IGNORE INTO %s(%s) VALUES(%s)" % (t, ",".join(cols), ",".join("?" * len(cols)))
                lite.execute("BEGIN")
                try:
                    while True:
                        rows = sc.fetchmany(2000)
                        if not rows: break
                        lite.executemany(ins, [tuple(_valeur(v) for v in r) for r in rows]); n += len(rows)
                    lite.execute("COMMIT")
                except Exception:
                    lite.execute("ROLLBACK"); raise
                sc.close()
            pg.commit()
        finally:
            try: pg.close()
            except Exception: pass
        return n
    def _telecharger(self, cur, m):
        tmp = self.chemin + ".charge"
        do = zlib.decompressobj(); h = hashlib.sha256()
        with open(tmp, "wb") as f:
            for n in range(int(m["nb"])):
                cur.execute("SELECT data FROM eco_morceau WHERE copie=%s AND n=%s", (m["id"], n))
                r = cur.fetchone()
                if not r: raise Exception("copie incomplète (morceau %d manquant)" % n)
                b = bytes(r[0]); h.update(b)
                try:
                    while b:
                        f.write(do.decompress(b, 1 << 22)); b = do.unconsumed_tail
                except zlib.error: raise Exception("copie abîmée (décompression impossible)")
            try: f.write(do.flush())
            except zlib.error: raise Exception("copie abîmée (fin illisible)")
        if h.hexdigest() != m["sha"] or not do.eof: raise Exception("copie abîmée")
        c = sqlite3.connect(tmp)
        try: c.execute("SELECT COUNT(*) FROM sqlite_master").fetchone()
        finally: c.close()
        return tmp
    # ----- pendant que le site tourne -----
    def note(self, q):
        """La base signale une ecriture : compte, pari, connexion = sauvegarde rapide."""
        if _URG.match(q) and "expires<" not in q:
            if self.urgent_t is None: self.urgent_t = max(time.time() + URGENT_DELAI, self.dern_urgent + URGENT_ECART)
    def dirty(self):
        if self.force: return True
        cx = self.st.cx
        return cx is not None and self.base is not None and cx.total_changes != self.base
    def due(self, now):
        if not self.pret or not self.dirty() or now < self.reessai_t: return False
        return now - self.ref_t >= PERIODE or (self.urgent_t is not None and now >= self.urgent_t)
    def _copier(self, dst):
        st = self.st
        with st.lk:
            if st.cx is None: st._connect()
            n = st.cx.total_changes
            d = sqlite3.connect(dst)
            try: st.cx.backup(d)
            finally: d.close()
        return n
    def _recharger(self, cur, m):
        """Un autre serveur (l'ancien, pendant une mise en ligne) a envoye une copie plus recente : on la reprend."""
        tmp = self._telecharger(cur, m); st = self.st
        try:
            with st.lk:
                if st.cx is None: st._connect()
                src = sqlite3.connect(tmp)
                try: src.backup(st.cx)
                finally: src.close()
                st._schema()                     # colonnes ajoutees par une version plus recente du site
                self.base = st.cx.total_changes; self.force = False
        finally:
            _effacer(tmp)
        self.ref = m["id"]; self.ref_t = time.time(); self.charge_meta = m; self.urgent_t = None; self.recharges += 1
        self._ecrire_info(self.ref)
        _log("« %s » : copie n°%s de l'ancien serveur reprise (%s)" % (self.nom, m["id"], _mo(m["taille"])))
    def _sauver1(self, cx, final):
        t0 = time.time()
        if not final:
            ms = _metas(cx.cursor(), self.nom, 1)
            if ms and ms[0]["id"] > self.ref and ms[0]["inst"] != INST:
                self._recharger(cx.cursor(), ms[0]); return "reprise"
        tmp = self.chemin + ".copie"; zp = self.chemin + ".z"
        urg = self.urgent_t is not None and time.time() >= self.urgent_t
        try:
            n = self._copier(tmp)
            brut, taille, sha, nb = _compresser(tmp, zp, NIVEAU_ARRET if final else NIVEAU)
            _effacer(tmp)
            cid = _envoyer(cx, self.nom, zp, brut, taille, sha, nb, final)
        finally:
            _effacer(tmp); _effacer(zp)
        self.base = n; self.force = False; self.ref = cid; self.ref_t = time.time(); self.urgent_t = None
        if urg: self.dern_urgent = time.time()
        self.sauve = {"t": time.time(), "brut": brut, "taille": taille, "duree": time.time() - t0, "final": final, "id": cid}
        self.n_ok += 1; self.err = ""; self.reessai_t = 0.0
        self._ecrire_info(cid)
        return "ok"

_URG = re.compile(r"^\s*(?:INSERT\s+INTO|DELETE\s+FROM)\s+(?:ft_)?(?:users|picks|sessions|carnet|alertes|demandes)\b|^\s*UPDATE\s+(?:ft_)?users\s+SET\s+(?:pw|last_login)\b", re.I)

def copie(nom, chemin, tables, store):
    return COPIES.get(nom) or Copie(nom, chemin, tables, store)

def sauver(lot, final=False):
    """Envoie les copies du lot a Neon, avec une seule connexion (Neon ne se reveille qu'une fois)."""
    if not lot: return {}
    res = {}
    with _LK:
        try:
            cx = _pg()
        except Exception as e:
            for c in lot:
                c.err = str(e)[:300]; c.err_t = time.time(); c.n_ko += 1; c.reessai_t = time.time() + REESSAI; res[c.nom] = "ko"
            _log("Neon injoignable :", cause(e)); return res
        try:
            for c in lot:
                try:
                    res[c.nom] = c._sauver1(cx, final)
                    if res[c.nom] == "ok":
                        _log("copie « %s » envoyée%s (%s, %.0f s)" % (c.nom, " avant l'arrêt" if final else "", _mo(c.sauve["taille"]), c.sauve["duree"]))
                except Exception as e:
                    c.err = str(e)[:300]; c.err_t = time.time(); c.n_ko += 1; c.reessai_t = time.time() + REESSAI; res[c.nom] = "ko"
                    _log("envoi de « %s » raté :" % c.nom, cause(e))
                    try: cx.rollback()
                    except Exception: pass
        finally:
            try: cx.close()
            except Exception: pass
    return res

def vite():
    """Memoire du serveur trop haute (menage.py) : tout ce qui est nouveau part vers Neon dans les 5 secondes, au cas ou Render couperait le site."""
    for c in COPIES.values():
        if c.pret and c.dirty(): c.urgent_t = time.time(); c.reessai_t = 0.0

def _releve():
    """Pendant 10 min apres le chargement : l'ancien serveur envoie sa derniere copie en s'arretant, on la reprend."""
    now = time.time()
    guet = [c for c in COPIES.values() if c.pret and now - c.charge_t < RELEVE_S]
    if not guet or now - _FIL["releve_t"] < RELEVE_PAS: return
    _FIL["releve_t"] = now
    with _LK:
        cx = _pg()
        try:
            for c in guet:
                ms = _metas(cx.cursor(), c.nom, 1)
                if ms and ms[0]["id"] > c.ref and ms[0]["inst"] != INST:
                    try: c._recharger(cx.cursor(), ms[0])
                    except Exception as e: _log("reprise de la copie de l'ancien serveur ratée :", cause(e))
        finally:
            try: cx.close()
            except Exception: pass

def _tour():
    try: _releve()
    except Exception as e: _FIL["err"] = cause(e)
    now = time.time(); cs = [c for c in COPIES.values() if c.pret]
    if any(c.due(now) for c in cs):
        sauver([c for c in cs if c.dirty() and now >= c.reessai_t])   # Neon est reveille : on envoie tout ce qui a change

def _fil():
    while True:
        time.sleep(5)
        try: _tour()
        except Exception as e:
            _FIL["err"] = cause(e); _log("erreur :", type(e).__name__)

def _lancer_fil():
    with _LK:
        if _FIL["lance"]: return
        _FIL["lance"] = True
    threading.Thread(target=_fil, daemon=True, name="econome").start()

# ---------------- arret du serveur (mise en ligne, redemarrage) ----------------
def _sur_arret(signum, frame):
    if _ARRET["en_cours"]: return
    _ARRET["en_cours"] = True
    t = threading.Timer(ARRET_MAX, lambda: os._exit(0)); t.daemon = True; t.start()
    try:
        lot = [c for c in COPIES.values() if c.pret and c.dirty()]
        if lot:
            _log("arrêt du serveur : envoi de la dernière copie à Neon…")
            sauver(lot, final=True)
        else:
            _log("arrêt du serveur : rien de nouveau depuis la dernière copie")
    except Exception as e:
        _log("dernière copie ratée :", cause(e))
    finally:
        try: sys.stdout.flush()
        except Exception: pass
        os._exit(0)

def installer_arret():
    """A appeler depuis le fil principal, juste avant de lancer le serveur web."""
    if _ARRET["installe"] or not COPIES: return False
    try:
        signal.signal(signal.SIGTERM, _sur_arret)
        signal.signal(signal.SIGINT, _sur_arret)
        _ARRET["installe"] = True
        return True
    except (ValueError, OSError):
        return False

# ---------------- pour le diagnostic ----------------
def texte(nom):
    c = COPIES.get(nom)
    if c is None: return ""
    if not c.pret:
        return "mode économe : copie locale pas encore chargée" + ((" · cause probable : " + cause(c.err)) if c.err else "")
    now = time.time(); p = ["mode économe ✓ (le site travaille sur une copie locale, Neon dort)"]
    m = c.charge_meta
    if c.origine == "neon": p.append("copie chargée au démarrage : n°%s du %s, %s" % (m["id"], _quand(m["t"]), _mo(m["taille"])))
    elif c.origine == "locale": p.append("copie locale reprise telle quelle (identique à la copie Neon n°%s)" % c.ref)
    else: p.append("1re mise en route : %d ligne(s) reprises des tables Neon" % c.migres)
    if c.recharges: p.append("copie de l'ancien serveur reprise ✓")
    if c.sauve:
        p.append("dernière sauvegarde vers Neon %s (%s, %.0f s)" % (_ilya(c.sauve["t"]), _mo(c.sauve["taille"]), c.sauve["duree"]))
    else:
        p.append("pas encore de sauvegarde depuis le démarrage")
    if c.err and c.err_t > (c.sauve or {}).get("t", 0):
        p.append("dernier envoi RATÉ %s : cause probable : %s (nouvel essai automatique)" % (_ilya(c.err_t), cause(c.err)))
    if c.dirty():
        nx = c.ref_t + PERIODE
        if c.urgent_t is not None: nx = min(nx, c.urgent_t)
        nx = max(nx, c.reessai_t)
        p.append("prochaine sauvegarde dans ~%d min" % max(1, round((nx - now) / 60)))
    else:
        p.append("rien de nouveau à sauvegarder")
    return " · ".join(p)
