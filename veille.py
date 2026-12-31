# -*- coding: utf-8 -*-
# =====================================================================
#  TON TICKET TE PREVIENT  -  hockey, basket et foot (utilise par alertes.py)
#
#  Quand les alertes sont activees, le telephone donne au site la liste des
#  paris de ses tickets en cours (joueurs et matchs : ni nom, ni e-mail).
#  Le site les suit jusqu'au bout :
#   - avant le match : un joueur ne joue pas (le ticket peut encore changer),
#     ou « Tes 3 joueurs sont la » quand les compositions officielles le disent ;
#   - pendant : « Marner, c'est bon : 1 sur 3 », « Il ne manque plus que Hughes » ;
#   - a la fin : ticket passe, rate ou rembourse.
#  Un pari est dit « passe » d'apres le direct ; il n'est dit « rate » ou
#  « rembourse » que par le controle officiel, le meme que dans « Mes tickets ».
# =====================================================================
import re, time

MAX_TK, MAX_PARIS, MAX_TOTAL = 8, 60, 120      # tickets par telephone, paris par ticket, paris par telephone
HOCKEY = {"nhl", "khl", "liiga", "magnus"}
H = {}                  # outils donnes par serveur.py : pari (verifie un pari et donne ses vrais noms), res (resultats officiels), nba (pari de basket)
_RES = {}               # {pari: resultat officiel}
_RT = {"t": 0.0, "i": 0}
def init(**k): H.update(k)

def _cle(x): return (x["lg"], x["d"], x["mid"], x["pid"], x["k"])
def _lg(lg): return lg if lg in HOCKEY or lg in ("nba", "tennis") else "foot"
def _nb(v, a, b, d):
    try: v = float(v)
    except (TypeError, ValueError): return d
    return min(b, max(a, v)) if v == v else d
def _court(x):
    """Marner, van Riemsdyk, Canadiens : le nom court d'un joueur ou d'une equipe."""
    n = x["n"]
    if x["pid"] == "eq:N" and x["lg"] == "tennis": return n
    if x["pid"][:3] == "eq:": return next((c for c in (x["A"], x["B"]) if c and c in n), n) if x["k"] != "n" else "Match nul"
    return (n.split() or ["?"])[0] if x["lg"] == "khl" else n.split(" ", 1)[-1]

# ---------------- ce que le telephone envoie ----------------
def recoit(v, L):
    """Ses tickets en cours : ceux que le site suivait deja gardent leur etat, les nouveaux sont verifies. Un pari inconnu : ticket pas suivi."""
    vieux = {t["i"]: t for t in v.get("tk") or []}; finis = set(v.get("tf") or []); out = []; tot = 0; now = time.time()
    for b in (L if isinstance(L, list) else [])[:20]:
        P = b.get("L") if isinstance(b, dict) else None; i = str(b.get("i") or "") if P else ""
        if len(out) >= MAX_TK or not isinstance(P, list) or not 0 < len(P) <= MAX_PARIS or tot + len(P) > MAX_TOTAL: continue
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,24}", i) or i in finis or any(t["i"] == i for t in out): continue
        t = vieux.get(i)
        if t is None:
            J = [H["pari"]([*z[:5], 50, 2, 0]) if isinstance(z, list) and len(z) >= 5 else None for z in P]
            if None in J or len({_cle(x) for x in J}) != len(J): continue
            t = {"i": i, "m": round(_nb(b.get("m"), .01, 1e5, 5), 2), "c": round(_nb(b.get("c"), 1, 1e13, 1), 2), "L": []}
            for x in J:
                u = int(H["sec"](x["u"]) or 0)
                # s : ce que le telephone sait deja (None : match commence avant qu'on le suive, on regarde sans rien dire)
                t["L"].append({"lg": x["lg"], "d": x["d"], "mid": x["mid"], "pid": x["pid"], "k": x["k"], "n": _court(x)[:40], "nn": x["n"][:50], "eq": x["eq"], "AB": (x["A"] + " – " + x["B"])[:60], "h": x["h"][:5], "u": u, "s": "" if u > now else None})
        out.append(t); tot += len(t["L"])
    return out

def lignes(tels): return [x for v in tels.values() if v["opt"].get("tk", 1) for t in v.get("tk") or [] for x in t["L"]]

# ---------------- ou en est un pari ----------------
def _direct(x, m):
    """« g » passe, « p » rate (equipes seulement), "" pas encore, None si le match n'est pas lu. Et ce qui s'est passe."""
    if not m: return None, ""
    p, k = x["pid"], x["k"]
    if x["lg"] == "tennis": return H["ten"].decide(x)
    if p[:3] == "eq:":
        w = m.get("gagne")
        if not m.get("fin") or not w: return "", ""
        ok = w == "N" if k == "n" else w == p[3:] or (k == "dc" and w == "N"); return ("g", "" if k == "n" else "Match nul" if w == "N" else "Victoire") if ok else ("p", "")
    if x["lg"] == "nba": ok, t = H["nba"](k, (m.get("J") or {}).get(p)); return ("g" if ok else ""), t
    g, a = (m.get("buts") or {}).get(p, 0), (m.get("pas") or {}).get(p, 0)
    ok = g > 0 if k == "b" else a > 0 if k == "a" else (g + a > 1 if x["lg"] in HOCKEY else g > 1) if k == "2" else g + a > 0
    return ("g" if ok else ""), ("%d points" % (g + a) if x["lg"] in HOCKEY else "%d buts" % g) if k == "2" else str((m.get("fait") or {}).get(p) or "")

def _officiel(tels, MM):
    """Les resultats des matchs finis, par le meme controle que « Mes tickets » : 60 paris au plus, toutes les 2 minutes."""
    now = time.time()
    if now - _RT["t"] < 120: return
    D = {}
    for x in lignes(tels):
        m = MM.get((_lg(x["lg"]), x["mid"]))
        if _cle(x) not in _RES and now - x["u"] > 5400 and ((m and m.get("fin")) or now - x["u"] > 3 * 3600): D[_cle(x)] = x
    if not D: return
    _RT["t"] = now; K = list(D.values()); i = _RT["i"] % len(K); K = (K[i:] + K[:i])[:60]; _RT["i"] += 60
    if len(_RES) > 3000: _RES.clear()
    for x, r in zip(K, H["res"](K) or []):
        if r in ("g", "p", "r"): _RES[_cle(x)] = r

# ---------------- les mots ----------------
_NON = {"h": {"b": "n'a pas marqué", "a": "n'a pas fait de passe", "p": "n'a pas fait de point", "2": "n'a pas fait 2 points", "v": "n'a pas gagné"},
        "f": {"b": "n'a pas marqué", "a": "n'a pas fait de passe décisive", "d": "n'a ni marqué ni fait de passe", "2": "n'a pas marqué 2 buts", "v": "n'a pas gagné", "dc": "a perdu", "n": "n'a pas eu lieu"}}
def _non(x):
    if x["lg"] == "tennis": return x["n"] + " " + H["ten"].non(x["k"])
    if x["lg"] != "nba": return x["n"] + " " + _NON["h" if x["lg"] in HOCKEY else "f"].get(x["k"], "n'est pas passé")
    if x["k"] == "v": return x["n"] + " n'a pas gagné"
    n = int(x["k"][1:]); return "%s n'a pas %s %d %s" % ((x["n"],) + {"p": ("marqué", n, "points"), "b": ("pris", n, "rebonds"), "a": ("fait", n, "passes"), "2": ("mis", n, "paniers à 3 points")}[x["k"][0]])
def _et(N, mx=3):
    N = list(dict.fromkeys(N)); return N[0] if len(N) == 1 else ", ".join(N[:-1]) + " et " + N[-1] if len(N) <= mx else "%d paris" % len(N)
def _eur(v):
    if v >= 1e6: return ("%.1f" % (v / (1e9 if v >= 1e9 else 1e6))).replace(".", ",").replace(",0", "") + (" milliards" if v >= 1e9 else " millions") + " d'€"
    s = "%.2f" % v if v < 1000 else "%d" % round(v)
    if v >= 1000: s = s[:-3] + " " + s[-3:]
    return s.replace(".00", "").replace(".", ",") + " €"
def _cote(c): return ("%.2f" % c if c < 100 else "%d" % round(c)).replace(".", ",")
def _voy(n): return n[:1].upper() in "AEIOUÀÁÂÄÅÆÉÈÊËÍÎÏÓÔÖØÚÛÜ" and n[:1] != ""
def _que(n): return ("qu'" if _voy(n) else "que ") + n
def but_de(n): return "Passe sur le but " + ("d'" if _voy(n) else "de ") + n if n and n != "?" else "Passe"
def _manque(R): return "" if not R else "Il ne manque plus %s." % _que(R[0]["n"]) if len(R) == 1 else ("Il manque %s." % _et([x["n"] for x in R]) if len(R) <= 3 else "Il en manque encore %d." % len(R))
def _gain(t, R): return "" if R else "%s donnaient %s." % (_eur(t["m"]), _eur(t["m"] * t["c"]))      # un pari rembourse change la cote : on ne donne pas de montant faux

def _etat(t):
    S = {k: [x for x in t["L"] if x["s"] == k] for k in ("g", "p", "r")}; S["reste"] = [x for x in t["L"] if not x["s"]]; S["n"] = len(t["L"]) - len(S["r"])
    S["fin"] = "p" if S["p"] else "" if S["reste"] else "g" if S["g"] else "r"; return S

def _un(t, N, matin):
    """(titre, texte) quand un seul ticket a bouge. N : {"g": [...], "p": [...], "r": [...], "non": [...]} ce qui vient de changer."""
    S = _etat(t); sur = "%d sur %d" % (len(S["g"]), S["n"]); nuit = "Cette nuit : " if matin else ""; faits = [x for x in N["g"] if x.get("f")]; f = faits[-1] if faits else None
    if S["fin"] == "p":
        P = S["p"]; return (nuit + "ticket raté" if nuit else "Ticket raté"), ("" if len(t["L"]) == 1 else sur + ". ") + ((_non(P[0]) if len(P) == 1 and P[0]["k"] != "n" else "Pas de match nul" if len(P) == 1 else "Il manquait " + _et([x["n"] for x in P])) + ".")
    if S["fin"] == "g":
        d = (_et([x["n"] for x in N["g"]]) + (" : " + f["f"][0].lower() + f["f"][1:] if f and len(N["g"]) == 1 else " aussi") + ". ") if N["g"] and not matin and len(t["L"]) > 1 else (f["n"] + " : " + f["f"][0].lower() + f["f"][1:] + ". " if f and len(t["L"]) == 1 else "")
        return (nuit + "ticket passé !" if nuit else "Ticket passé !"), d + ("" if len(t["L"]) == 1 else sur + ". ") + (_gain(t, S["r"]) or _et([x["n"] for x in S["r"]]) + " : remboursé.")
    if S["fin"] == "r": return "Ticket remboursé", ("Match pas joué ou arrêté" if all(x["lg"] == "tennis" for x in t["L"]) else "Personne n'a joué" if len(t["L"]) > 1 else t["L"][0]["n"] + " n'a pas joué") + " : ta mise est rendue."
    if N["g"]:
        q = _et([x["n"] for x in N["g"]])
        if matin: return nuit + sur, q + (" : c'est bon. " if q[-5:] == "paris" else ", c'est bon. ") + _manque(S["reste"])
        return (q + " passés" if q[-5:] == "paris" else q + ", c'est bon") + " : " + sur, (f["f"] + ". " if f and len(N["g"]) == 1 else "") + _manque(S["reste"]) + (" " + f["x"] if f and f.get("x") else "")
    if N["non"]: return _et([x["n"] for x in N["non"]]) + " : finalement non", "Le but ou la passe a été retiré, ou donné à un autre joueur. " + sur + "."
    if N["r"]: return _et([x["n"] for x in N["r"]]) + (" : match pas joué ou arrêté" if all(x["lg"] == "tennis" for x in N["r"]) else " n'a pas joué" if len(N["r"]) == 1 else " n'ont pas joué"), ("Pari remboursé. " if len(N["r"]) == 1 else "Paris remboursés. ") + _manque(S["reste"])
    return "", ""

def _plusieurs(C, matin):
    """(titre, texte) quand le meme but fait bouger plusieurs tickets : un seul message."""
    E = [(t, N, _etat(t)) for t, N in C]; pas = [t for t, N, S in E if S["fin"] == "g"]; rat = [t for t, N, S in E if S["fin"] == "p"]; neufs = [x["n"] for t, N, S in E for x in N["g"]]
    def un(t, S): return "Cote %s : " % _cote(t["c"]) + ({"g": "passé", "p": "raté", "r": "remboursé"}.get(S["fin"]) or "%d sur %d" % (len(S["g"]), S["n"])) + (", " + _gain(t, S["r"])[:-1] if S["fin"] == "g" and not S["r"] else "")
    E.sort(key=lambda z: {"g": 0, "": 1, "p": 2, "r": 3}[z[2]["fin"]]); txt = ". ".join(un(t, S) for t, N, S in E[:4]) + (". Et %d de plus" % (len(E) - 4) if len(E) > 4 else "") + "."
    n = len(pas); nuit = "Cette nuit : " if matin else ""
    if n: return nuit + ("ticket passé !" if n == 1 and nuit else "Ticket passé !" if n == 1 else "%d tickets passés !" % n), txt
    if neufs: q = _et(neufs); return (nuit + q if nuit else q) + (" passés" if q[-5:] == "paris" else ", c'est bon"), txt
    if len(rat) > 1: return nuit + "%d tickets ratés" % len(rat), txt
    return nuit + "tes tickets" if nuit else "Tes tickets", txt

def lien(t): return ("/foot/" if t and all(_lg(x["lg"]) == "foot" for x in t["L"]) else "/") + "#t=" + (t["i"] if t else "")

# ---------------- un passage ----------------
def passage(tels, M, absent, dire, dort):
    """tels : les telephones ; M : les matchs lus par alertes.py ; absent(f) : joue, absent ou inconnu ; dire(ep, titre, texte, lien, etiquette) ; dort(v) : silence de nuit.
    -> telephones a reveiller, telephones a sauvegarder, tickets finis {tel: [...]}, buts deja annonces {(tel, ligue, joueur)}, absences deja dites {(tel, joueur)}"""
    MM = {(_lg(m["lg"]), str(m.get("mid"))): m for m in M}; now = time.time(); env, gard, finis, dits, dabs = set(), set(), {}, set(), set()
    try: _officiel(tels, MM)
    except Exception as e: print("tickets : resultats KO", type(e).__name__, str(e)[:80])
    for ep, v in tels.items():
        T = v.get("tk") or []
        if not T or not v["opt"].get("tk", 1): continue
        if dort(v):          # la nuit on ne dit rien ; au reveil, tout ce qui a change tient en un message
            if any(x["u"] < now and not x["s"] for t in T for x in t["L"]): v["nt"] = 1
            continue
        matin = bool(v.pop("nt", 0)); C = []
        for t in T:
            N = {"g": [], "p": [], "r": [], "non": []}
            for x in t["L"]:
                s = x["s"]; m = MM.get((_lg(x["lg"]), x["mid"])); r, f = _direct(x, m); r = _RES.get(_cle(x)) or r
                if s is None: x["s"] = r or ""; gard.add(ep); continue          # commence avant qu'on le suive : on prend note, sans message
                if s == "g" and r == "":          # le but n'est plus la : on verifie 3 fois avant de le dire
                    x["z"] = x.get("z", 0) + 1
                    if x["z"] < 3: continue
                x.pop("z", None)
                if r is None or r == s: continue
                x["s"] = r; gard.add(ep); N[r or "non"].append(x)
                if r == "g": x["f"] = f; x["x"] = str((m or {}).get("txt") or "")
            S = _etat(t)
            if any(N.values()): C.append((t, N))
            for x in N["g"] + N["non"]: dits.add((ep, _lg(x["lg"]), x["pid"]))
            if S["fin"] or now - max(x["u"] for x in t["L"]) > 5 * 86400: finis.setdefault(ep, []).append(t["i"]); gard.add(ep)
            else:
                note, dit = _avant(ep, t, now, absent, dire, dabs, v)
                if note: gard.add(ep)
                if dit: env.add(ep)
        if C:
            if len(C) == 1: t = C[0][0]; a, b = _un(t, C[0][1], matin); u, tag = lien(t), "tk:" + t["i"]
            else: a, b = _plusieurs(C, matin); L = {lien(dict(t, i="")) for t, _ in C}; u, tag = L.pop() if len(L) == 1 else "/#t=", "tk"
            if a: dire(ep, a, b, u, tag); env.add(ep)
            for t, _ in C:
                for x in t["L"]: x.pop("f", None); x.pop("x", None)
    return env, gard, finis, dits, dabs

def _avant(ep, t, now, absent, dire, dabs, v):
    """Avant le match : un joueur ne joue pas, ou tout le monde est la. -> (a sauvegarder, message envoye)"""
    J = [x for x in t["L"] if x["pid"][:3] != "eq:"]; Q = {}; note = dit = False; libre = all(x["u"] > now for x in t["L"])
    for x in J:
        if x["s"] or not -300 < x["u"] - now < 12 * 3600: continue
        s = "f" if _lg(x["lg"]) == "foot" else "h"; f = {"s": s, "lg": x["lg"], "id": x["pid"], "n": x["nn"], "eq": x["eq"]}; r = Q[x["pid"]] = absent(f)
        if not r: continue
        if r[0] == "joue":
            if x.pop("a", None): note = True          # il joue finalement : une nouvelle absence serait redite
            continue
        if x.get("a") == r[0]: continue
        x["a"] = r[0]; note = True; i = s + ":" + x["lg"] + ":" + x["pid"]
        su = any(q == r[0] and k[:2] == s + ":" and k.rsplit(":", 1)[-1] == x["pid"] and (s == "f" or k == i) for k, q in (v.get("abs") or {}).items())
        if su or (ep, i) in dabs: continue          # deja dit : c'est aussi un joueur suivi, ou il est dans un autre ticket
        dabs.add((ep, i)); dit = True
        dire(ep, x["n"] + {"banc": " est remplaçant", "susp": " est sans doute suspendu"}.get(r[0], " ne joue pas"), r[1] + (" Tu peux encore changer ton ticket." if libre else " Il est dans ton ticket."), lien(t), "abs:" + i)
    # les compositions officielles sont connues (NHL et foot) et personne ne manque
    if J and not t.get("la") and libre and all((x["lg"] == "nhl" or _lg(x["lg"]) == "foot") and (Q.get(x["pid"]) or [""])[0] == "joue" for x in J):
        A = list(dict.fromkeys(x["AB"] for x in t["L"])); h = min(t["L"], key=lambda x: x["u"])["h"]; t["la"] = 1; note = dit = True
        dire(ep, J[0]["n"] + " est là" if len(J) == 1 else "Tes %d joueurs sont là" % len(J), (A[0] if len(A) == 1 else "%d matchs, le premier" % len(A)) + (" à " + h if h else "") + ". Aucun absent.", lien(t), "la:" + t["i"])
    return note, dit
