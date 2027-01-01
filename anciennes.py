# -*- coding: utf-8 -*-
"""Une seule fois : remet dans la base du site les donnees de l'ancienne base Neon (4 au 20 decembre 2026).

Les vieilles lignes attendent dans la table « anc_import » de Neon. Le site travaille sur une copie locale (econome.py) :
c'est donc lui qui les reprend, et elles partent ensuite avec ses sauvegardes habituelles.
- Rien n'est ecrase : un match, une soiree, un jour ou un compte deja la reste tel quel.
- Ces % viennent de l'ancien calcul : version 0 (« vc »), jamais melangee aux chiffres ni aux apprentissages du calcul actuel.
  Ils servent aux pepites passees, a la regularite des joueurs, aux face-a-face et a la ligne « ancien calcul » du bilan.
- On attend 11 minutes apres le demarrage : pendant les 10 premieres, econome.py peut encore reprendre la copie de l'ancien serveur.
- Le repere « anc:1 » est dans la base elle-meme : si une copie plus recente (l'ancien serveur, pendant une mise en ligne)
  remplace la notre, le repere part avec les lignes et l'import se refait."""
import json, os, threading, time

CLE = "anc:1"; ATTENTE = float(os.environ.get("ANC_ATTENTE") or 660); PAS = float(os.environ.get("ANC_PAS") or 300)
ETAT = {"txt": ""}

def deja(cx):
    r = cx.execute("SELECT v FROM kv WHERE k=?", (CLE,)).fetchone()
    return r[0] if r else None

def lire(pg):
    """Les lignes en attente dans Neon : {table: (colonnes, lignes)} ; {} s'il n'y a rien."""
    cur = pg.cursor()
    cur.execute("SELECT to_regclass('public.anc_import')")
    if not (cur.fetchone() or [None])[0]: return {}
    cur.execute("SELECT js FROM anc_import ORDER BY n"); D = {}
    for (js,) in cur.fetchall():
        x = js if isinstance(js, dict) else json.loads(js)
        t = D.setdefault(x["t"], (list(x["c"]), []))
        if t[0] != list(x["c"]): raise ValueError("colonnes differentes : " + x["t"])
        t[1].extend(x["l"])
    return D

def _mettre(cx, t, cols, lignes):
    ok = [r[1] for r in cx.execute("PRAGMA table_info(%s)" % t).fetchall()]
    ix = [i for i, c in enumerate(cols) if c in ok]
    if not ix or not lignes: return 0
    n = cx.total_changes
    cx.executemany("INSERT OR IGNORE INTO %s(%s) VALUES(%s)" % (t, ",".join(cols[i] for i in ix), ",".join("?" * len(ix))),
                   [tuple(l[i] for i in ix) for l in lignes])
    return cx.total_changes - n

def _fixe(cols, lignes, **v):
    """Les memes lignes, avec quelques colonnes imposees."""
    cols = list(cols); L = [list(l) for l in lignes]
    for c, val in v.items():
        if c not in cols:
            cols.append(c)
            for l in L: l.append(None)
        i = cols.index(c)
        for l in L: l[i] = val(l[i]) if callable(val) else val
    return cols, L

def importer(cx, D, admin="", now=None):
    """Tout ou rien, dans une seule transaction. Renvoie le compte rendu (des nombres, jamais un nom)."""
    now = int(now or time.time()); R = {}
    cx.execute("BEGIN IMMEDIATE")
    try:
        if deja(cx):
            cx.execute("ROLLBACK"); return None
        if "pj" in D:
            c, L = D["pj"]; a, b, j = c.index("lg"), c.index("gid"), c.index("jou")
            la = {(x[0], x[1]) for x in cx.execute("SELECT DISTINCT lg,gid FROM pj").fetchall()}      # un match deja suivi n'est pas complete : pas de melange de deux calculs
            L = [l for l in L if l[j] is not None and (l[a], l[b]) not in la]
            c, L = _fixe(c, L, vc=0, cx=lambda v: v or "{}"); R["pj"] = _mettre(cx, "pj", c, L)
        if "prev" in D:
            c, L = D["prev"]; i = c.index("res"); L = [l for l in L if l[i] is not None]
            c, L = _fixe(c, L, vc=0, cx=lambda v: v or "{}"); R["prev"] = _mettre(cx, "prev", c, L)
        if "prono" in D:
            c, L = D["prono"]; i = c.index("fige"); R["prono"] = _mettre(cx, "prono", c, [l for l in L if l[i]])      # seulement les soirees figees (annoncees avant les matchs)
        if "visits" in D: R["visits"] = _mettre(cx, "visits", *D["visits"])
        if "users" in D:
            c, L = D["users"]; i_, n_ = c.index("id"), c.index("uname_lc"); R["comptes_la"] = R["comptes_remis"] = R["comptes_laisses"] = 0; par = {}
            for l in L:
                x = cx.execute("SELECT id FROM users WHERE uname_lc=?", (l[n_],)).fetchone()
                if x: par[l[i_]] = x[0]; R["comptes_la"] += 1; continue      # meme pseudo recree depuis : on garde le recent (et son mot de passe)
                if admin and l[n_] == admin: R["comptes_laisses"] += 1; continue      # jamais de compte administrateur remis tout seul
                cc = [k for k in c if k != "id"]
                cur = cx.execute("INSERT INTO users(%s) VALUES(%s)" % (",".join(cc), ",".join("?" * len(cc))), [l[c.index(k)] for k in cc])
                par[l[i_]] = cur.lastrowid; R["comptes_remis"] += 1
            if "picks" in D:
                c, L = D["picks"]; u = c.index("user_id"); cc = [k for k in c if k != "id"]
                L = [[par[l[u]] if k == "user_id" else l[c.index(k)] for k in cc] for l in L if l[u] in par]
                R["picks"] = _mettre(cx, "picks", cc, L)
        cx.execute("INSERT INTO kv(k,v,t) VALUES(?,?,?)", (CLE, json.dumps(R), now))
        cx.execute("COMMIT")
    except Exception:
        try: cx.execute("ROLLBACK")
        except Exception: pass
        raise
    return R

def passe(DB, admin="", apres=None, pg=None):
    """Un essai. True : plus rien a faire."""
    eco = DB.eco
    if eco is None or not eco.pret: return False
    with DB.lk:
        if DB.cx is None: DB._connect()
        v = deja(DB.cx)
    if v is not None:
        ETAT["txt"] = v; return eco.n_ok > 0 or eco.origine == "neon" and not ETAT.get("moi")      # garde dans Neon : fini
    if pg is None:
        import econome; pg = econome._pg
    c = pg()
    try: D = lire(c)
    finally:
        try: c.close()
        except Exception: pass
    if not D: return True
    with DB.lk:
        if DB.cx is None: DB._connect()
        R = importer(DB.cx, D, admin)
    if R is None: return False
    ETAT["moi"] = 1; ETAT["txt"] = json.dumps(R); print("Anciennes donnees remises :", ETAT["txt"])
    if apres:
        try: apres(D)
        except Exception as e: print("anciennes donnees, suite KO", type(e).__name__, e)
    return False

def boucle(DB, admin="", apres=None, attente=ATTENTE, pas=PAS):
    def go():
        time.sleep(attente)
        for _ in range(60):
            try:
                if passe(DB, admin, apres): return
            except Exception as e: print("anciennes donnees KO", type(e).__name__)      # (jamais le detail : il peut contenir l'adresse de la base)
            time.sleep(pas)
    threading.Thread(target=go, daemon=True).start()
