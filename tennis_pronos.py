# -*- coding: utf-8 -*-
"""TENNIS : les pronos du site et la lecture des cotes Unibet (pages publiques).
Un pari : pid = « eq:numero du joueur » (« eq:N » pour un pari sur le match entier), et k :
    v gagne · t1 gagne au moins un set · t0 gagne sans perdre un set · tu gagne le 1er set · td / tn un set decisif, oui ou non · g21.5 / h21.5 plus ou moins de 21,5 jeux.
Un seul pari par match dans un ticket : tout depend du meme score. Tout le reste (tickets, bilan) passe par le meme moteur que les autres sports."""
import json, math, re, threading, time
from datetime import datetime, timedelta, timezone
import tennis, tennis_calcul as K, tennis_match as TM, tennis_memoire as MEM, prix, tickets
H = {}
def init(**kw): H.update(kw)
CLES = ("v", "t1", "t0", "tu", "td", "tn"); KJ = re.compile(r"^[gh]\d{1,2}\.5$")
def est(k): return str(k) in CLES or bool(KJ.match(str(k)))
def virg(k): return str(k)[1:].replace(".", ",")
def texte(k, bo=3):
    k = str(k); n = 3 if bo == 5 else 2
    return {"v": "gagne le match", "t1": "gagne au moins un set", "t0": "gagne sans perdre un set (%d-0)" % n, "tu": "gagne le 1er set", "td": "il y aura un set décisif", "tn": "pas de set décisif"}.get(k) or ("plus de %s jeux" if k[0] == "g" else "moins de %s jeux") % virg(k)
def pid_ok(pid, k):
    """« eq:numero » pour un joueur, « eq:N » pour un pari sur le match."""
    pid = str(pid); return est(k) and pid[:3] == "eq:" and (pid == "eq:N" if str(k) in ("td", "tn") or KJ.match(str(k)) else pid[3:].isdigit())
MOT = {"v": "victoire", "t1": "au moins un set", "t0": "victoire sans perdre un set", "tu": "1er set gagné"}
FAIT = {"v": "a gagné", "t1": "a gagné un set", "t0": "a gagné sans perdre un set", "tu": "a gagné le 1er set"}
NON = {"v": "n'a pas gagné", "t1": "n'a pas gagné de set", "t0": "a perdu un set", "tu": "n'a pas gagné le 1er set", "td": ": pas de set décisif", "tn": ": il y a eu un set décisif"}
def mot(k): return MOT.get(str(k), "")
def fait(k): return FAIT.get(str(k), "est passé")
def non(k): k = str(k); return NON.get(k) or (": %s de %s jeux" % ("moins" if k[0] == "g" else "plus", virg(k)))
def _deb(a): return tennis._dt(a.get("utc"))
def _v(v, d=1): return (("%%.%df" % d) % v).replace(".", ",")
# ------------------------------------------------------------------ Unibet : une page par match, lue doucement, seulement pour les matchs qui approchent
PAGE = "/paris-tennis"; TTL, TTL_KO, GARDE, MAXP = 3600, 1200, 4 * 3600, 26
U = {"t": 0.0, "tok": 0.0, "ev": {}, "veut": None, "run": False, "ok": None, "err": "", "lu": 0, "np": 0, "ne": 0, "nv": 0}
def liste(h):
    """{numero: (adresse, « nom-a », « nom-b »)}"""
    out = {}
    for path, eid, slug in re.findall(r"(/paris-tennis/[a-z0-9-]+/[a-z0-9-]+/(\d+)/([a-z0-9-]+-vs-[a-z0-9-]+))", h or ""):
        if eid not in out and "/double" not in path: a, b = slug.split("-vs-", 1); out[eid] = (path, a, b)
    return out
def _nm(s): return tennis._no(s).split()
def _meme(slug, nom):
    """« a-fils » ou « arthur-fils » est-il Arthur Fils ?"""
    s, n = _nm(slug.replace("-", " ")), _nm(nom)
    if not s or not n: return False
    lo = [x for x in s if len(x) > 1]; F = set(n[1:]) or set(n)
    return bool(lo) and all(x in n for x in lo) and any(x in F for x in lo) and all(any(y.startswith(x) for y in n) for x in s if len(x) == 1)
DEB = ("face a face", "le joueur remportera", "score exact match", "plus moins jeux", "nombre de sets dans le match")
def garde(g): d = H["norm"](g.get("description")); return any(d.startswith(k) for k in DEB) and not d.endswith("joueur") and not re.search(r"\d(?:er|e|eme) set$", d)
def _nb(s): z = re.search(r"(\d+)[,.]5", str(s)); return z and z.group(1) + ".5"
def lire_match(h, na, nb):
    """-> {"start", "p": {(joueur 0 ou 1, ou 2 pour le match, pari): cote}}"""
    ev = H["evenement"](h, garde)
    if not ev: return None
    P = {}; N = H["norm"]; qui = lambda s: 0 if _meme(str(s).replace(".", " "), na) else 1 if _meme(str(s).replace(".", " "), nb) else None; un = qui((ev.get("opponentA") or {}).get("label"))      # « 2 - 0 » : le score est ecrit pour le joueur A de la page
    for g in ev.get("groupedMarkets") or []:
        d = N(g.get("description"))
        for m in (g.get("markets") or [])[:14]:
            if m.get("suspended"): continue
            md, per = str(m.get("description") or ""), N(m.get("period"))
            for o in m.get("outcomes") or []:
                if o.get("hidden") or o.get("suspended"): continue
                try: v = float(str(o.get("price") or "0").replace(",", "."))
                except ValueError: continue
                if not 1.01 <= v <= 60: continue
                t = str(o.get("description") or "").strip(); nt = N(t)
                if d == "face a face match" and per in ("", "match"):
                    i = qui(t)
                    if i is not None: P[(i, "v")] = v
                elif d == "face a face set" and per == "1er set":
                    i = qui(t)
                    if i is not None: P[(i, "tu")] = v
                elif d.startswith("le joueur remportera") and nt == "oui":
                    i = qui(md.split(" - ")[-1])
                    if i is not None: P[(i, "t1")] = v
                elif d.startswith("nombre de sets dans le match"):
                    z = re.search(r"\d", nt)
                    if z: P[(2, "s" + z.group(0))] = v
                elif d == "score exact match" and un is not None:
                    z = re.match(r"^(\d) (\d)$", nt)
                    if z and "0" in z.groups(): P[(un if z.group(2) == "0" else 1 - un, "t0")] = v
                elif d == "plus moins jeux" and nt[:4] in ("plus", "moin") and _nb(t): P[(2, ("g" if nt[0] == "p" else "h") + _nb(t))] = v
    return {"start": str(ev.get("parsedStart") or ""), "p": P}
def _maj(veut):
    ev = {}; lu = 0; err = ""
    try:
        L = liste(H["ub_get"](PAGE)); lu = 1
        if not L: raise Exception("aucun match de tennis sur la page Unibet")
        for mid, na, nb, utc in veut:
            t0 = H["ub_dt"](utc); z = next(((p, 0) for p, a, b in L.values() if _meme(a, na) and _meme(b, nb)), None) or next(((p, 1) for p, a, b in L.values() if _meme(a, nb) and _meme(b, na)), None)
            if not z: continue
            if lu > MAXP: break
            time.sleep(H["ub_pause"])
            try: M = lire_match(H["ub_get"](z[0]), na, nb); lu += 1
            except Exception as e: err = str(e)[:120]; continue
            t1 = H["ub_dt"](M["start"]) if M else None
            if M and M["p"] and not (t0 and t1 and abs((t1 - t0).total_seconds()) > 30 * 3600): ev[mid] = M["p"]
        old = U["ev"] if time.time() - U["tok"] < GARDE else {}
        for v in veut:
            if v[0] not in ev and v[0] in old: ev[v[0]] = old[v[0]]
        U.update(ev=ev, ok=True, err=err, tok=time.time(), lu=lu, np=sum(len(p) for p in ev.values()), ne=len(ev), nv=len(veut))
    except Exception as e:
        print("Unibet tennis KO", e); U.update(ok=False, err=str(e)[:160], lu=lu)
        if time.time() - U["tok"] >= GARDE: U["ev"] = {}
    finally:
        U.update(t=time.time(), run=False)
        if H.get("rendre"): H["rendre"]()
def cotes(d):
    """Les cotes des matchs qui commencent dans les 36 heures, lues en tache de fond."""
    if not H.get("ub_on"): return {}
    now = datetime.now(timezone.utc); A = [a for a in tous(d) if a.get("nc") and a.get("et") == "FUT" and _deb(a) and now < _deb(a) < now + timedelta(hours=36)]; E = (d or {}).get("eq") or {}
    A.sort(key=lambda a: (-(((d or {}).get("to") or {}).get(a["to"]) or {}).get("po", 0), min((E.get(c) or {}).get("rg") or 999 for c in (a["ext"], a["dom"])), a["id"])); veut = tuple((a["id"], E[a["ext"]]["nom"], E[a["dom"]]["nom"], a["utc"]) for a in A[:MAXP] if a["ext"] in E and a["dom"] in E)
    if veut and not U["run"] and time.time() - U["t"] > (TTL if U["ok"] else TTL_KO if U["ok"] is False else 0): U.update(run=True, veut=veut); threading.Thread(target=_maj, args=(veut,), daemon=True).start()
    return U["ev"]
def cote(UBV, a, code, k):
    """La vraie cote d'un pari, si Unibet la donne."""
    p = UBV.get(a["id"]) or {}; i = 0 if str(code) == str(a["ext"]) else 1
    if k in ("v", "t1", "t0", "tu"): return p.get((i, k))
    if k == "td": return p.get((2, "s%d" % a["bo"]))
    if k == "tn" and a["bo"] == 3: return p.get((2, "s2"))
    return p.get((2, k))
def etat_ub():
    if not H.get("ub_on"): return {"on": False}
    o = {"on": True, "ok": bool(U["ev"]), "ne": U["ne"], "nv": U["nv"], "np": U["np"]}
    if U["tok"] and U["ev"]: o["h"] = datetime.fromtimestamp(U["tok"], H["FUSEAU"]).strftime("%H:%M")
    if U["ok"] is None: o["att"] = 1
    if U["ok"] is False: o["ko"] = 1
    return o
# ------------------------------------------------------------------ les paris possibles
def tous(d): return list((d or {}).get("an") or []) + [g for x in ((d or {}).get("av") or [])[:1] for g in x["games"]]
SEC = (("surs", "Les plus sûrs", "de grosses chances, une petite cote : l'idéal pour débuter", lambda x: x["pe"] >= 66 and x["c"] >= 1.12 and x["k"] in ("v", "t1"), 4),
       ("net", "Gagne sans perdre un set", "un match à sens unique : tous les sets pour le même joueur", lambda x: x["k"] == "t0" and 42 <= x["pe"] < 85, 4),
       ("set", "Au moins un set", "un joueur moins favori, mais il suffit qu'il gagne un set", lambda x: x["k"] == "t1" and x["pv"] < 50 and 48 <= x["pe"] < 82 and x["c"] >= 1.2, 4),
       ("s1", "Gagne le 1er set", "réponse rapide : le pari est joué au bout d'un set", lambda x: x["k"] == "tu" and 58 <= x["pe"] < 88, 3),
       ("pep", "\U0001F48E Pépites", "un outsider : le site lui donne bien plus de chances que son classement mondial. Grosse cote, ça passe moins souvent, mais ça paie bien", lambda x: bool(x.get("pep")) and x["k"] == "v", 4),
       ("jeux", "Match long ou match court", "le nombre de jeux du match, ou un set décisif", lambda x: x["pid"] == "eq:N" and 52 <= x["pe"] < 80 and x["c"] >= 1.2, 3),
       ("c2", "Cote autour de 2", "un seul pari, cote de 1,75 à 2,40 : ça passe à peu près 1 fois sur 2", lambda x: 1.75 <= x["c"] < 2.45 and x["pe"] >= 33, 3, "≈ 2", 2.0),
       ("c3", "Cote autour de 3", "un seul pari, cote de 2,55 à 3,70 : ça passe à peu près 1 fois sur 3", lambda x: 2.55 <= x["c"] < 3.75 and x["pe"] >= 22, 3, "≈ 3", 3.0),
       ("c4", "Cote 4 et plus", "plus risqué, plus gros gain : ça passe 1 fois sur 4 ou moins", lambda x: 3.75 <= x["c"] <= 10 and x["pe"] >= 9, 3, "4 +", 5.0))
def candidats(d, now=None):
    """Tous les paris des matchs de la journee pas encore commences, avec leur chance et leur cote. (Seulement la journee montree : un pari du lendemain serait compte deux fois dans le bilan.)"""
    now = now or datetime.now(timezone.utc); UBV = cotes(d); out = []; nm = 0; R = []; E = (d or {}).get("eq") or {}; g_ = H["gamma"]
    for a in (d or {}).get("an") or []:
        t = _deb(a)
        if not a.get("nc") or a.get("et") != "FUT" or not t or not now + timedelta(minutes=5) < t < now + timedelta(hours=36): continue
        nm += 1; L = [(c, k) for c in (a["ext"], a["dom"]) for k in ("v", "t1", "t0", "tu")] + [("N", k) for k in ["td", "tn"] + [z + l for l in a["P"]["g"] for z in "gh"]]
        for c, k in L:
            pe = TM.pct(a, c, k); ct = cote(UBV, a, c, k); ub = bool(ct); lui = a["dom"] if c == a["ext"] else a["ext"]
            if pe is None or not 6 <= pe <= 97: continue
            p0 = pe / 100
            if ub: pb = min(.97, ct ** (-1 / g_)); ev = (p0 + pb) / 2 * ct; R.append((k if k in ("v", "t1", "t0", "tu", "td", "tn") else k[0], p0, ct))
            else: ct = H["cote"](p0); pb = p0; ev = p0 ** (1 - g_)
            if ub and ev < H["evmin"]: continue
            x = {"pid": "eq:" + c, "n": E[c]["nom"] if c != "N" else E[a["ext"]]["nc"] + " – " + E[a["dom"]]["nc"], "eq": c if c != "N" else a["ext"], "opp": lui if c != "N" else a["dom"], "on": E[lui]["nc"] if c != "N" else "", "dom": c == a["dom"], "mid": a["id"], "h": a.get("heure") or "", "utc": a["utc"], "k": k, "pe": pe, "p0": pe, "pb": round(100 * pb, 1), "c": round(ct, 2), "ev": round(ev, 4), "pf": tickets.ent(pe), "pv": TM.pct(a, c, "v") if c != "N" else 0, "cf": 1 if a.get("pc") else 2, "bo": a["bo"], "_": a}
            if ub: x["ub"] = 1
            if c != "N" and (a.get("pep") or {}).get("id") == c: x["pep"] = 1
            if c != "N" and k == "v": x["nv"] = (a.get("rq") or {}).get("nv", 1)
            out.append(x)
    if R: U.update(rt=prix.resume(R, nm), rtn=(d or {}).get("night"), rtt=time.time())
    return out, nm
def paie(night): return U.get("rt") if night and U.get("rtn") == night and time.time() - U["rtt"] < 12 * 3600 else None
def _vd(z): return "%d victoire%s et %d défaite%s" % (z[0], "s" if z[0] > 1 else "", z[1], "s" if z[1] > 1 else "")
def pourquoi(x, d):
    """Les raisons, en clair (calculees seulement pour les paris choisis)."""
    a = x["_"]; E = d["eq"]; A, B = E[a["ext"]], E[a["dom"]]; w = []; k = x["k"]; su = K.NOM_SURF[a["su"]]
    if x["pid"] == "eq:N":
        w.append("On attend %s jeux dans ce match, et un set décisif dans %d %% des cas" % (_v(a["P"]["j"]), tickets.ent(a["P"]["td"]))); m, l = (A, B) if a["P"]["v"][0] >= 50 else (B, A)
        w.append("%s est favori à %d %% : %s" % (m["nom"], tickets.ent(max(a["P"]["v"])), "plus un match est serré, plus il est long" if max(a["P"]["v"]) < 64 else "un grand favori fait souvent un match plus court"))
    else:
        m, l = (A, B) if x["eq"] == a["ext"] else (B, A)
        if x.get("pep"): pp = a["pep"]; w.append("\U0001F48E Pépite : le site lui donne %d %% de chances de gagner, son classement mondial seul n'en laisserait que %d %%" % (pp["q"], pp["v"]))
        w.append("%s est n° %d mondial, %s n° %d" % (m["nom"], m["rg"], l["nom"], l["rg"]))
        q = (m.get("su") or {}).get(a["su"])
        if q and sum(q) >= 3: w.append("Sur %s depuis un an : %s" % (su, _vd(q)))
        s = m.get("serie") or ""
        if s and int(s[1:]) >= 3: w.append("%s : %s %s de suite" % ("En forme" if s[0] == "V" else "Attention", s[1:], "victoires" if s[0] == "V" else "défaites"))
        i = 0 if x["eq"] == a["ext"] else 1; dt = a.get("dt") or [0, 0]
        if sum(dt): w.append("Leurs duels : %d à %d %s" % (max(dt), min(dt), "pour " + (m["nom"] if dt[i] > dt[1 - i] else l["nom"]) if dt[0] != dt[1] else "(égalité)"))
        if k != "v": w.append("Il lui faut %s ; %s dans %d %% des cas" % ({"t1": "gagner un seul set", "t0": "gagner tous les sets", "tu": "gagner le 1er set"}[k], "victoire du match", tickets.ent(x["pv"])))
    if x.get("ub"): w.append("Notre calcul dit %d %% ; la cote Unibet (%s) en suppose %d %%" % (tickets.ent(x["p0"]), _v(x["c"], 2), round(x["pb"])))
    z = H["tranche"](k[0] if KJ.match(k) else k, x["p0"], "tennis")
    if z: x["tb"] = [z[0], min(z[1], 100), z[4], z[2]]; x["tbr"] = 1
    return w
def calcul(d):
    """Les pronos de la journee (meme forme que serveur.pr_calcul)."""
    C, nm = candidats(d); avant, GR = H["avantage"], H["groupes"]; sec = []; deja = set(); sm = set(); ubm = any(x.get("ub") for x in C)
    def fin(x): y = dict(x); y["why"] = x.get("why") or pourquoi(y, d); y.pop("_", None); y.pop("pv", None); return y
    def un(L, n):      # un seul pari par match dans une rubrique
        o = []; v = set()
        for x in L:
            if x["mid"] not in v: v.add(x["mid"]); o.append(x)
            if len(o) >= n: break
        return o
    for S in SEC:
        k, titre, sous, f, nmax = S[:5]; V = [x for x in C if f(x) and (x["mid"], x["pid"], x["k"]) not in sm]
        if k in GR: V.sort(key=lambda x: (-avant(x, S[6]), -x["pe"])); o = {"g": GR[k], "b": S[5], "T": S[6]}; L = [dict(x, va=round(avant(x, S[6]), 3)) for x in un(V, nmax)]
        else:
            if k == "pep": sous += H["mesure"]("tennis")
            cle = {"surs": lambda x: (-x["pe"], -x["ev"]), "pep": lambda x: (-(x["pe"] - x["_"]["pep"]["v"]), -x["pe"]), "jeux": lambda x: (-x["ev"], -x["pe"])}.get(k) or (lambda x: (-tickets.prudent(x), -x["ev"])); V.sort(key=cle); L = un(V, nmax); o = {}
        sm |= {(x["mid"], x["pid"], x["k"]) for x in L}; sec.append(dict({"k": k, "t": titre, "s": sous, "p": [fin(x) for x in L]}, **o))
    out = {"night": d.get("night") or "", "maj": datetime.now(H["FUSEAU"]).strftime("%d/%m %H:%M"), "sec": sec, "nm": nm, "nc": len(C), "att": 0, "lg": "tennis", "pps": [sum(1 for a in d.get("an") or [] if a.get("pep")), 0, 0], "vc": H["vc"]}
    if H.get("ub_on"): out["ub"] = dict(etat_ub(), m=1 if ubm else 0, hors=0)
    S_ = [x for x in C if x["pe"] >= tickets.S_PE and x["pid"] != "eq:N" or x["pid"] == "eq:N" and x["pe"] >= 55]; J = [x for x in C if x["pe"] >= 8 and x["k"] in ("v", "t0") and (tickets.F_PEP if x.get("pep") else 2.6) <= x["c"] <= 10]
    out["tks"] = tickets.faire([dict(x, _=0) for x in S_], [dict(x, _=0) for x in J], [], H["leg"])
    for t in out["tks"].get("f") or []: t["t"] = {"Équipes surprises": "Outsiders", "Équipes et joueurs surprises": "Outsiders et surprises", "Joueurs surprises": "Victoires nettes"}.get(t.get("t"), t.get("t"))
    return out
# ------------------------------------------------------------------ le reglement : tout se lit dans le score final
def juge(x, r=None):
    """-> "g", "p", "r" (rembourse) ou None (match pas fini). x : {pid, k, mid} ; r : resultat (tennis.resultat)."""
    r = r or tennis.resultat(x.get("mid")); k = str(x.get("k")); c = str(x.get("pid"))[3:]
    if not r or not est(k): return None
    a = [0, 0]; S = r["s"]; F = [K.fini(p, q) for p, q in S]
    for (p, q), f in zip(S, F):
        if f: a[0 if p > q else 1] += 1
    i = 0 if c == str(r["a"]) else 1 if c == str(r["b"]) else None
    if c != "N" and i is None or x.get("eq") and x.get("opp") and {str(x["eq"]), str(x["opp"])} != {str(r["a"]), str(r["b"])}: return "r"      # un des deux joueurs a ete remplace avant le match : rembourse
    if r["st"] == "W": return "r"      # forfait avant le match : tous les paris sont rembourses
    if k == "tu": return "r" if not S or not F[0] else "g" if (S[0][0] > S[0][1]) == (i == 0) else "p"
    if k == "t1" and a[i]: return "g"
    if r["st"] != "F":      # abandon : un pari deja joue compte, le reste est rembourse
        if k == "t0" and a[1 - i]: return "p"
        if k[0] == "g" and KJ.match(k) and sum(p + q for p, q in S) > float(k[1:]): return "g"
        if k[0] == "h" and KJ.match(k) and sum(p + q for p, q in S) > float(k[1:]): return "p"
        return "r"
    if k == "v": return "g" if r["w"] == i else "p"
    if k == "t1": return "p"
    if k == "t0": return "g" if r["w"] == i and not a[1 - i] else "p"
    if k in ("td", "tn"): d = min(a) == max(a) - 1; return "g" if d == (k == "td") else "p"
    n = sum(p + q for p, q in S); return "g" if (n > float(k[1:])) == (k[0] == "g") else "p"
def _direct(mid): return next((g for g in tennis.live() or [] if g["id"] == str(mid)), None)
def en_jeu(mid, pid, k, p0):
    """Ou en est un pari, pour « Mon ticket » : e (« » pas commence, L en cours, F fini), p sa chance, r g, p ou r (rembourse)."""
    x = {"mid": str(mid), "pid": str(pid), "k": str(k)}; j = juge(x)
    if j: return {"e": "F", "p": 0 if j == "p" else 100, "r": j}
    g = _direct(mid)
    if not g or g["etat"] != "LIVE": return {"e": "", "p": p0}
    j = juge(x, {"s": g["s"], "w": None, "st": "R", "a": g["ext"], "b": g["dom"]})      # comme si le match s'arretait la : un pari deja joue compte
    if j in ("g", "p"): return {"e": "L", "p": 100 if j == "g" else 0, "r": j}
    p = TM.pct(g, str(pid)[3:], k, g.get("p")); return {"e": "L", "p": p0 if p is None else max(0.0, min(99.9, p))}
def _score(g, i=0): return " ".join("%d-%d" % ((s[0], s[1]) if not i else (s[1], s[0])) for s in g.get("s") or [])
def decide(x):
    """Pour les alertes des tickets : (« g », « p », « r » ou « », le score)."""
    j = en_jeu(x["mid"], x["pid"], x["k"], 50); g = _direct(x["mid"]); i = 1 if g and str(x["pid"])[3:] == str(g["dom"]) else 0
    return j.get("r") or "", "Score : " + _score(g, i) if g and g.get("s") else ""
def alertes():
    """Les matchs du jour, pour prevenir ceux qui suivent un joueur : une alerte a la fin de son match."""
    out = []; E = (tennis._lc["d"] or {}).get("eq") or {}
    for g in tennis.live() or []:
        fin = g["etat"] == "FINAL" and g.get("w") is not None; c = (g["ext"], g["dom"]); n = [(E.get(i) or {}).get("nc") or "?" for i in c]; st = {"W": ", forfait", "R": ", abandon"}.get(g.get("st"), "")
        out.append({"cle": "tennis:" + g["id"], "s": "h", "lg": "tennis", "mid": g["id"], "fin": fin, "gagne": c[g["w"]] if fin else None, "mots": "tennis", "buts": {i: 1 for i in c} if fin else {},
                    "dit": {i: "a gagné" if q == g["w"] else "a perdu" for q, i in enumerate(c)} if fin else {}, "scores": {i: ("%s contre %s%s." % (_score(g, q) or "Match", n[1 - q], st)) for q, i in enumerate(c)}, "txt": ""})
    return out
def meilleurs(d, k):
    """Pour « Ameliore mon ticket » : les paris les plus probables d'un jour, un par match : [(rang du genre, match, pid, pari, %, cote, vraie cote ?)]."""
    k = k if k in ("v", "t1", "t0", "tu") else "v"; now = datetime.now(timezone.utc) + timedelta(minutes=1); L = []; T = table() if H.get("ub_on") else {}
    for z, g in enumerate([k] + ([] if k == "t1" else ["v" if k == "t0" else "t1"])):
        for a in tennis._tous():
            if a["night"] != d or not a.get("P") or a.get("et") != "FUT" or not _deb(a) or _deb(a) <= now: continue
            p, c = max((TM.pct(a, c, g) or 0, c) for c in (a["ext"], a["dom"])); ct = ((T.get(a["id"]) or {}).get("eq:" + c) or {}).get(g); L.append((z, a, "eq:" + c, g, p, ct or H["cote"](p / 100), 1 if ct else 0))
    return sorted(L, key=lambda x: (x[0], -x[4]))
def table():
    """Toutes les vraies cotes lues, pour Mon ticket, le juste prix et la barre de recherche : {match: {pari sur un joueur ou « eq:N »: {pari: cote}}}"""
    if U.get("tk") == U["tok"] and "tb" in U: return U["tb"]
    out = {}; A = {a["id"]: a for a in tennis._tous()}
    for mid, P in U["ev"].items():
        a = A.get(mid)
        if not a: continue
        o = out[mid] = {}
        for (i, k), v in P.items():
            if i < 2: o.setdefault("eq:" + (a["ext"], a["dom"])[i], {})[k] = v
            elif k[0] == "s":
                if k == "s%d" % a["bo"]: o.setdefault("eq:N", {})["td"] = v
                elif k == "s2" and a["bo"] == 3: o.setdefault("eq:N", {})["tn"] = v
            else: o.setdefault("eq:N", {})[k] = v
    if U["ev"] and not out: return {}      # la journee n'est pas encore lue : on refera
    U.update(tk=U["tok"], tb=out); return out
def pep_lignes(DB):
    """Les pepites du tennis, gardees avant les matchs avec le suivi, au format de pepites.bilan."""
    out = []; h = MEM.M["h"]; nom = lambda i: h.nom[h.ix[i]] if h and i in h.ix else "?"
    for night, gid, dom, ext, res, cx in DB.q("SELECT night,gid,dom,ext,res,cx FROM prev WHERE lg='tennis' AND cx IS NOT NULL ORDER BY night DESC LIMIT 3000", (), "all") or []:
        try: p = json.loads(cx).get("pep")
        except (TypeError, ValueError, AttributeError): p = None
        if not p or str(p.get("id")) not in (dom, ext): continue
        i = str(p["id"]); r = tennis.resultat(gid[2:]) if res else None; ok = {"p": res == ("d" if i == dom else "e")}
        out.append(("tennis", night, i, nom(i), i, ext if i == dom else dom, i == dom, 0, 0, p.get("q") or 0, 0, 0, 1 if res else None, 4, True,
                    {"ok": ok, "w": {"p": "gagne le match"}, "f": " ".join("%d-%d" % tuple(s if i == r["a"] else s[::-1]) for s in r["s"]) if r and r["s"] else ""}))
    return out
