# -*- coding: utf-8 -*-
# =====================================================================
#  LE RENDEZ-VOUS DU SOIR  -  hockey, basket et foot (utilise par alertes.py)
#
#  Deux messages par jour, pas plus, et seulement si la personne le demande :
#   - le soir, a l'heure choisie : le pari le plus sur et la pepite ;
#   - le matin, a 8 h 30 : combien de pepites sont passees, et si le plus sur
#     est passe. Quand tout a rate, il le dit aussi.
#  Rien n'est calcule ici : ce sont les pronos deja prets, les memes que sur
#  les pages, et le meme controle des resultats que pour les tickets.
#  Pas de match : pas de message.
# =====================================================================
import threading, time
from datetime import datetime, timedelta

import veille

SPORTS = ("nhl", "magnus", "khl", "liiga", "nba", "tennis", "foot")
EN = {"nhl": "En NHL", "khl": "En KHL", "liiga": "En Liiga", "magnus": "En Ligue Magnus", "nba": "En NBA", "tennis": "Au tennis", "foot": "Au foot"}
HEURES = (12, 23); DEFAUT = 19                          # l'heure du message : de midi a 23 h
RETARD, PATIENCE = 2 * 3600, 20 * 60                    # site arrete a l'heure dite : le message part encore pendant 2 h ; un sport pas encore lu est attendu 20 minutes
MATIN, FORCE, MATIN_FIN = (8, 30), (10, 15), (10, 30)   # le matin : des que tous les resultats sont la ; a 10 h 15, avec ceux qui sont connus
LONG = 240                                              # longueur du texte d'une alerte, au plus (alertes.py)
NUIT = {"nhl", "nba"}                                   # ces matchs se jouent la nuit, en France
H = {}                                                  # outils : pronos (deja prets), garde (pronos gardes d'un jour), res (resultats), complet, sec, fuseau, pret
R = None                                                # reponses.py : les matchs des jours suivants
_C = {}; _lk = threading.Lock()

def init(r=None, **k):
    global R; R = r; H.update(k)

# ---------------- les reglages ----------------
def propre(o):
    """Les reglages recus du telephone. Rien si la personne n'a pas demande le rendez-vous."""
    if o.get("rv") != 1: return {}
    try: h = int(o.get("rh"))
    except (TypeError, ValueError, OverflowError): h = DEFAUT
    L = o.get("rs") if isinstance(o.get("rs"), list) else []
    return {"rv": 1, "rh": min(HEURES[1], max(HEURES[0], h)), "rs": [s for s in SPORTS if s in L] or ["nhl"]}

def reprend(v, o):
    """Les messages deja envoyes : changer l'heure n'en donne pas un de plus. Le tout premier est celui du soir, jamais celui du matin."""
    r = dict(v.get("rd") or {})
    if o.get("rv") and not (v.get("opt") or {}).get("rv"): r["m"] = str(_loc(time.time()).date())
    return r

def bienvenue(o): return "Ton rendez-vous arrive chaque jour à %d h, et le matin pour les résultats." % o["rh"] if o.get("rv") else ""

# ---------------- les mots ----------------
_MOT = {"h": {"p": "au moins un point", "b": "un but", "a": "une passe", "2": "2 points ou plus"},
        "f": {"d": "un but ou une passe", "b": "un but", "a": "une passe", "2": "2 buts ou plus"}}
_FAIT = {"h": {"p": "a eu un point", "b": "a marqué", "a": "a fait une passe", "2": "a eu 2 points"},
         "f": {"d": "a marqué ou fait une passe", "b": "a marqué", "a": "a fait une passe", "2": "a marqué 2 buts"}}
_NBA = {"p": ("point", "points", "a marqué"), "b": ("rebond", "rebonds", "a pris"), "a": ("passe", "passes", "a fait"), "2": ("panier à 3 points", "paniers à 3 points", "a mis")}
def _nba(k): return (int(k[1:]),) + _NBA[k[0]] if k[:1] in _NBA and k[1:].isdigit() else None
def mot(s, k):
    """« au moins un point ». Vide : ce n'est pas un pari simple sur un joueur."""
    if s == "tennis": return veille.H["ten"].mot(k)
    if s == "nba": z = _nba(k); return "" if not z else "%d %s ou plus" % (z[0], z[2] if z[0] > 1 else z[1])
    return _MOT["f" if s == "foot" else "h"].get(k, "")
def fait(s, k):
    if s == "tennis": return veille.H["ten"].fait(k)
    if s == "nba": z = _nba(k); return "est passé" if not z else "%s %d %s ou plus" % (z[3], z[0], z[2] if z[0] > 1 else z[1])
    return _FAIT["f" if s == "foot" else "h"].get(k, "est passé")
def _maj(t): return t[:1].upper() + t[1:]
def _et(L): return L[0] if len(L) == 1 else ", ".join(L[:-1]) + " et " + L[-1]
def _pc(x): return "%d\u00a0%%" % max(1, min(99, round(float(x.get("pe") or 0))))
def _cote(c): return ("%.2f" % c if c < 100 else "%d" % round(c)).replace(".", ",")
def _nom(x): return veille._court(dict(x, pid=str(x["pid"]), A=x.get("A") or "", B=x.get("B") or ""))[:30]
def _seul(s, pid): pid = str(pid or ""); return (pid[3:] if s == "tennis" and pid[:3] == "eq:" else pid).isdigit()          # au tennis, un joueur est ecrit « eq:numero »
def _ligne(s, d, mid, pid, k): return {"lg": s, "d": str(d), "mid": str(mid), "pid": str(pid), "k": str(k)}

# ---------------- l'heure ----------------
def _loc(t): return datetime.fromtimestamp(t, H["fuseau"])
def _jour(t):
    """Le jour d'une heure : la nuit, jusqu'a 5 h, compte avec la veille (comme dans jour.py)."""
    return (_loc(t) - timedelta(hours=5)).date()
def _quand(u, now):
    if _jour(u) > _jour(now): return "Demain"
    h = _loc(u).hour; return "Ce soir" if h >= 17 or h < 5 else "Aujourd'hui"

def _garde(cle, fn, rate, duree=150):
    """Le meme calcul sert a tous les telephones. Une panne dans un sport ne bloque pas les autres."""
    now = time.time(); z = _C.get(cle)
    if z and now - z[0] < duree: return z[1]
    try: v = fn()
    except Exception as e: print("rendez-vous KO", cle[:3], type(e).__name__, str(e)[:120]); v = rate
    with _lk:
        if len(_C) > 400: _C.clear()
        _C[cle] = (now, v)
    return v

# ---------------- le soir ----------------
def _paris(s, now):
    """Les paris simples des pronos deja prets, matchs des 24 heures qui viennent : [(heure, pepite ?, pari, pronos du jour)]."""
    V = []
    for D in H["pronos"](s) or []:
        for S in D.get("sec") or []:
            for x in S.get("p") or []:
                if not isinstance(x, dict) or not _seul(s, x.get("pid")) or not str(x.get("mid") or "").isdigit() or not mot(s, str(x.get("k"))): continue
                u = H["sec"](x.get("utc")) or 0
                if now + 60 < u <= now + 86400: V.append((u, S.get("k") == "pep", x, D))
    return V

def _suite(s, now):
    """Les pronos sont encore ceux d'aujourd'hui (matchs commences) : les matchs de demain, avec le % de leur page."""
    if R is None or s in ("foot", "tennis"): return None
    import mieux
    MM = [M for M in R.matchs(s) if now + 60 < M["t"] <= now + 86400 and R.ouverts(M)]
    if not MM: return None
    a = min(_jour(M["t"]) for M in MM); MM = [M for M in MM if _jour(M["t"]) == a]
    V = [x for M in MM for x in mieux._du_match(M, "p")]
    if not V: return None
    P = []
    for M in MM:
        for Q in ((M["a"].get("pep") or {}).get(q) or {} for q in ("d", "e")):
            for k, z in Q.items():
                if s != "nba" and isinstance(z, dict) and z.get("id") and mot(s, k): P.append((float(z.get("q") or 0), M, str(z["id"]), k))
    sur = max(V, key=lambda x: x["pe"]); pep = None
    for q, M, i, k in sorted(P, key=lambda z: -z[0])[:4]:
        pep = R.pari(M, i, k, q)
        if pep and (pep["mid"], pep["pid"]) != (sur["mid"], sur["pid"]): break
        pep = None
    return {"s": s, "sur": sur, "pep": pep}

def un_sport(s, now):
    """Le plus sur et la pepite d'un sport : ce soir d'abord, sinon demain. None : pas de match. « attend » : sport pas encore lu."""
    if not H["pret"](s): return "attend"
    V = _paris(s, now)
    if V:
        a = min(_jour(z[0]) for z in V); V = [z for z in V if _jour(z[0]) == a]
        def bon(L):
            for _u, _p, x, D in sorted(L, key=lambda z: -(z[2].get("pe") or 0))[:8]:
                f = H["complet"](s, D, x)
                if f: return f
        sur = bon(V); pep = bon([z for z in V if z[1] and (str(z[2]["mid"]), str(z[2]["pid"])) != (str(sur["mid"]), str(sur["pid"]))]) if sur else None
        if sur: return {"s": s, "sur": sur, "pep": pep}
    return _suite(s, now)

def soir(rs, now=None, fin=False):
    """{t, b, u, x} : titre, texte, page a ouvrir, paris annonces. None : pas de match. « attend » : un sport n'est pas encore lu (fin : on fait sans lui)."""
    now = now or time.time(); L = [_garde(("s", s), lambda s=s: un_sport(s, now), None) for s in rs]
    if "attend" in L and not fin: return "attend"
    L = [z for z in L if isinstance(z, dict)]
    if not L: return None
    q = lambda z: _quand(H["sec"](z["sur"]["u"]), now)
    T = max(L, key=lambda z: (q(z) != "Demain", z["sur"]["pe"])); x = T["sur"]; b = _maj(mot(T["s"], x["k"])) + " : c'est le pari le plus sûr."; dit = [T]          # un match de ce soir passe avant un match de demain
    for z in L:
        if z is T: continue
        c = " %s%s : %s, %s, %s." % (EN[z["s"]], ", demain" if q(z) == "Demain" and q(T) != "Demain" else "", _nom(z["sur"]), mot(z["s"], z["sur"]["k"]), _pc(z["sur"]))
        if len(b + c) <= LONG: b += c; dit.append(z)
    P = [z for z in dit if z["pep"]]
    while P:          # les pepites, tant qu'il y a la place
        c = " La pépite : %s, %s, %s." % (_nom(P[0]["pep"]), mot(P[0]["s"], P[0]["pep"]["k"]), _pc(P[0]["pep"])) if len(P) == 1 else " Les pépites : " + _et(["%s (%s, %s)" % (_nom(z["pep"]), mot(z["s"], z["pep"]["k"]), _pc(z["pep"])) for z in P]) + "."
        if len(b + c) <= LONG: b += c; break
        P.pop()
    s = L[0]["s"]; return {"t": "%s : %s, %s" % (q(T), _nom(x), _pc(x)), "b": b, "u": "/#tous" if len(L) > 1 else "/foot/#tips" if s == "foot" else "/#tips-" + s,
                           "x": [[z["s"], z["sur"]["d"], str(z["sur"]["mid"]), str(z["sur"]["pid"]), z["sur"]["k"], _nom(z["sur"])] for z in dit]}

# ---------------- le matin ----------------
def _pepites(s, d):
    """Les pepites des pronos de ce jour-la : [(pari, resultat)]. Le resultat : g, p, r (n'a pas joue) ou "" (pas encore connu)."""
    D = H["garde"](s, d) or {}; L = [x for S in D.get("sec") or [] if S.get("k") == "pep" for x in S.get("p") or [] if isinstance(x, dict) and _seul(s, x.get("pid"))]
    M = [x for x in L if x.get("r") not in ("g", "p", "r")]; r = dict(zip(map(id, M), H["res"]([_ligne(s, d, x["mid"], x["pid"], x["k"]) for x in M]) or [])) if M else {}
    return [(x, x["r"] if x.get("r") in ("g", "p", "r") else r.get(id(x)) or "") for x in L]

def matin(rs, dits=(), now=None, fin=False):
    """{t, b, u} : ce qui est passe la veille et cette nuit. dits : les plus surs annonces la veille.
    None : rien a dire. « attend » : des resultats manquent (fin : on fait avec ceux qui sont connus)."""
    now = now or time.time(); d = str(_jour(now) - timedelta(days=1)); G = []; sp = []
    for s in rs:
        L = _garde(("m", s, d), lambda s=s: _pepites(s, d), [], 60)
        if L: sp.append(s); G += [(s, x, r) for x, r in L]
    D = [(z, _garde(("r",) + tuple(z[:5]), lambda z=z: (H["res"]([_ligne(*z[:5])]) or [None])[0], None, 60)) for z in dits or [] if z[1] == d and z[0] in rs]
    if not fin and (any(not r for _s, _x, r in G) or any(not r for _z, r in D)): return "attend"
    G = [z for z in G if z[2] in ("g", "p")]; n = len(G); W = sorted((z for z in G if z[2] == "g"), key=lambda z: -float(z[1].get("c") or 0)); g = len(W); b = []
    J = [(z, r) for z, r in D if r in ("g", "p")]; ok = [z[5] for z, r in J if r == "g"]; non = [z[5] for z, r in J if r == "p"]
    if not n and not J: return None
    S = set(sp) or {z[0] for z, _r in J}; q = "cette nuit" if S <= NUIT else "depuis hier" if S & NUIT else "hier"
    if W:
        s, x, _r = W[0]; b.append("%s %s (cote %s)." % (x["n"], fait(s, x["k"]), _cote(float(x.get("c") or 1)))); N = list(dict.fromkeys(_nom(dict(z[1], lg=z[0])) for z in W[1:]))
        if N: b.append((_et(N) if len(N) < 5 else "%d autres" % len(N)) + (" est passé aussi." if len(N) == 1 else " sont passés aussi."))
    elif n: b.append("Ça arrive : une pépite rate plus souvent qu'elle ne passe.")
    if n and len(J) == 1: b.append("Le plus sûr, %s, %s." % (J[0][0][5], "est passé" if ok else "n'est pas passé"))
    elif n and J: b.append("Les plus sûrs : %s." % ("tous passés" if not non else "aucun n'est passé" if not ok else "%d sur %d" % (len(ok), len(J))))
    elif ok: b.append("%s %s." % ("Passé :" if len(ok) == 1 else "Passés :", _et(ok)) + (" Raté : %s." % _et(non) if non else ""))
    elif J: b.append("Raté : %s. Même le plus sûr n'est jamais certain." % _et(non))
    t = "%d pépite%s sur %d %s" % (g, "s" if g > 1 else "", n, q) if n else ("Le plus sûr est passé" if ok else "Le plus sûr n'est pas passé") if len(J) == 1 else "Les plus sûrs : %d sur %d %s" % (len(ok), len(J), q)
    return {"t": t, "b": " ".join(b), "u": "/#tous" if len(rs) > 1 else "/foot/#bilan" if rs[0] == "foot" else "/#bilan-" + rs[0]}

# ---------------- un passage ----------------
def passage(T, dire, now=None):
    """T : {telephone: ses reglages}. -> (telephones a reveiller, telephones a sauvegarder)"""
    env = set(); gard = set(); T = {ep: v for ep, v in T.items() if (v.get("opt") or {}).get("rv")}
    if not T: return env, gard
    now = now or time.time(); L = _loc(now); auj = str(L.date()); h = (L.hour, L.minute)
    for ep, v in T.items():
        o = v["opt"]; rh = o.get("rh") or DEFAUT; rs = o.get("rs") or ["nhl"]; r = v.get("rd") or {}; m = q = None
        t = (L.hour - rh) * 3600 + L.minute * 60          # secondes depuis l'heure choisie
        try:
            if 0 <= t < RETARD and r.get("s") != auj: q = "s"; m = soir(rs, now, t >= PATIENCE)
            elif MATIN <= h < MATIN_FIN and r.get("m") != auj: q = "m"; m = matin(rs, r.get("x"), now, h >= FORCE)
        except Exception as e: print("rendez-vous KO", type(e).__name__, str(e)[:120])
        if not isinstance(m, dict): continue
        v["rd"] = r = dict(r, **{q: auj})
        if q == "s": N = {(z[0], z[1]) for z in m["x"]}; r["x"] = ([z for z in r.get("x") or [] if z[1] >= str(_jour(now)) and (z[0], z[1]) not in N] + m["x"])[-10:]
        gard.add(ep); env.add(ep); dire(ep, m["t"], m["b"], m["u"], "soir" if q == "s" else "matin")
    return env, gard

def exemple(L):
    """Pour la page : les deux messages, tels qu'ils seraient envoyes maintenant."""
    rs = propre({"rv": 1, "rs": L})["rs"]; now = time.time(); s = soir(rs, now); m = matin(rs, (), now, True); out = {"ok": True}
    if s == "attend": s = soir(rs, now, True) or s
    if isinstance(s, dict): out["s"] = [s["t"], s["b"]]
    elif s: out["att"] = 1
    if isinstance(m, dict): out["m"] = [m["t"], m["b"]]
    return out

# ---------------- cote page (hockey et foot) ----------------
JS = r"""
/* ===== le rendez-vous du soir : deux messages par jour, a l'heure choisie ===== */
var RV={e:null,k:'',t:0,m:''},RVS=[['nhl','NHL'],['magnus','Ligue Magnus'],['khl','KHL'],['liiga','Liiga'],['nba','NBA'],['tennis','Tennis'],['foot','Foot']];
/* les reglages ; sans choix : le sport regarde en dernier */
function rvOpt(o){var h=parseInt(o.rh,10),N=['nhl','magnus','khl','liiga','nba','tennis','foot'],L=Array.isArray(o.rs)?N.filter(function(s){return o.rs.indexOf(s)>=0;}):[],d='';if(!L.length){try{d=localStorage.getItem('lg');}catch(e){}L=[FAS==='f'?'foot':(N.indexOf(d)>=0?d:'nhl')];}return {rv:o.rv===1?1:0,rh:h>=12&&h<=23?h:19,rs:L};}
function rvOn(){return !!FA.on&&FA.opt.rv===1;}
/* les deux messages, avec les vrais chiffres du moment */
function rvLit(){var k=FA.opt.rs.join();if(RV.k===k&&Date.now()-RV.t<300000)return;RV.k=k;RV.t=Date.now();api('/api/alertes',{q:'rv',rs:FA.opt.rs}).then(function(d){if(RV.k!==k)return;RV.e=d&&d.ok?d:{};if(d&&d.att)RV.t=Date.now()-285000;faRe();}).catch(function(){if(RV.k===k)RV.t=Date.now()-285000;});}
function rvNf(m,h,cl){return '<li'+(cl||'')+'><img src="/icone-192.png?v=3" alt=""><div><b>'+esc(m[0])+'</b><small>'+h+'</small></div><p>'+esc(m[1])+'</p></li>';}
function rRdv(){var T='<h1>Le rendez-vous du soir</h1>';if(typeof RV==='undefined'||!RV||typeof FA==='undefined'||!FA||!FA.opt.rs)return T+'<div class="status">Chargement…</div>';rvLit();
var o=FA.opt,on=rvOn(),E=RV.e,h=T+'<p class="rv-p">'+(on?'C’est réglé. Prochain message '+(new Date().getHours()<o.rh?'aujourd’hui':'demain')+' à '+o.rh+':00, s’il y a des matchs.':'Ton téléphone te donne l’essentiel, à l’heure que tu choisis. Deux messages par jour, pas plus.')+'</p>';
h+='<ul class="rv-n">'+(!E?'<li class="v"></li><li class="v"></li>':(E.s?rvNf(E.s,o.rh+':00'):(E.att?'<li class="v"></li>':rvNf(['Pas de match','Sans match, pas de message.'],o.rh+':00')))+(E.m?rvNf(E.m,'8:30',' class="j"'):''))+'</ul>'+(E&&(E.s||E.m)?'<p class="rv-e">Voilà ce que tu recevrais en ce moment. Quand ça rate, il le dit aussi.</p>':'<p class="rv-e"></p>');
h+='<div class="rv-h"><span>À quelle heure ?</span><span class="rv-c"><button data-rvh="-1" aria-label="Une heure plus tôt"'+(o.rh<=12?' disabled':'')+'>&minus;</button><b aria-live="polite">'+o.rh+':00</b><button data-rvh="1" aria-label="Une heure plus tard"'+(o.rh>=23?' disabled':'')+'>+</button></span></div>';
h+='<div class="rv-s" role="group" aria-label="Les sports">'+RVS.map(function(z){var a=o.rs.indexOf(z[0])>=0;return '<button data-rvs="'+z[0]+'" class="'+(a?'on':'')+'" aria-pressed="'+a+'">'+z[1]+'</button>';}).join('')+'</div>'+(RV.m?'<p class="rv-p" role="status">'+esc(RV.m)+'</p>':'');
if(!FA.on&&FA.aide)return h+'<div class="card">'+faAl()+'</div>';
return h+(FA.msg?'<div class="fa-m'+(FA.ok?' ok':'')+'" role="status">'+esc(FA.msg)+'</div>':'')+(on?'<button class="mbt" data-rva="0">Arrêter le rendez-vous</button>':'<button class="mbt p" data-rva="1"'+(FA.run?' disabled':'')+'>'+(FA.run?'Un instant…':'Recevoir le rendez-vous')+'</button>');}
/* sa ligne dans les menus */
function rvLi(){return vLi('data-vv="rdv"','','Le rendez-vous du soir',typeof FA!=='undefined'&&FA&&rvOn()?'Chaque jour à '+FA.opt.rh+':00':'Le plus sûr et la pépite, sur ton téléphone');}
function rvGarde(){faSet('alertes_opt',FA.opt);RV.m='';FA.msg='';faRe();if(rvOn())faMaj();}
document.addEventListener('click',function(e){var t=e.target,b,o=FA.opt,s,i;if(!t||!t.closest)return;
if((b=t.closest('[data-rvh]'))){o.rh=Math.max(12,Math.min(23,o.rh+ +b.getAttribute('data-rvh')));rvGarde();}
else if((b=t.closest('[data-rvs]'))){s=b.getAttribute('data-rvs');i=o.rs.indexOf(s);if(i>=0&&o.rs.length===1){RV.m='Il faut au moins un sport.';faRe();}else{if(i>=0)o.rs.splice(i,1);else o.rs.push(s);o.rs=rvOpt(o).rs;rvGarde();}}
else if((b=t.closest('[data-rva]'))){RV.m='';if(b.getAttribute('data-rva')==='1'){o.rv=1;if(!FA.on)o.but=o.abs=o.tk=0;faSet('alertes_opt',o);if(FA.on){FA.msg='';faRe();faMaj();}else faOn();}
else{o.rv=0;faSet('alertes_opt',o);if(faVit()){faFin('Rendez-vous arrêté.',1);faMaj();}else faOff('Rendez-vous arrêté.');}}
else return;e.stopPropagation();e.preventDefault();},true);
"""

CSS = r"""
/* ---------- le rendez-vous du soir ---------- */
.rv-p{margin:0 0 14px;font-size:17px;line-height:1.35;text-wrap:pretty}.rv-e{min-height:22px;margin:10px 2px 18px;font-size:16px;line-height:1.35;color:var(--fg2);text-wrap:pretty}
.rv-n{display:grid;gap:9px;margin:0;padding:0;list-style:none}.rv-n li{display:grid;grid-template-columns:42px minmax(0,1fr);gap:0 11px;padding:11px 13px 12px 11px;border-radius:18px;background:#fff;box-shadow:0 3px 9px #0f1b2d1f}.rv-n .v{min-height:112px;opacity:.6}
.rv-n img{grid-row:1/3;width:42px;height:42px;border-radius:11px}.rv-n div{display:flex;gap:8px;align-items:baseline}.rv-n b{flex:1;font-size:18px;line-height:1.2}.rv-n small{flex:none;font-size:16px;color:var(--fg2)}.rv-n p{grid-column:2;margin:2px 0 0;font-size:16.5px;line-height:1.32;color:var(--fg2);text-wrap:pretty}
.rv-n .j{background:#f7c62f}.rv-n .j p,.rv-n .j small{color:var(--fg)}
.rv-h{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 9px 8px 15px;border-radius:16px;background:#fff;font-size:17px;font-weight:700;line-height:1.2}
.rv-c{display:flex;align-items:center;gap:5px}.rv-c b{min-width:80px;font:900 27px/46px var(--ft);text-align:center}.rv-c button{flex:none;width:46px;height:46px;padding:0;border:0;border-radius:50%;background:var(--panel2);color:var(--fg);font:700 27px/1 var(--f);cursor:pointer}.rv-c button:active{background:#f7c62f}.rv-c button[disabled]{opacity:.35}
.rv-s{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 16px}.rv-s button{min-height:46px;padding:8px 16px;border:0;border-radius:23px;background:#fff;color:var(--fg);font:700 17px/1.2 var(--f);cursor:pointer}.rv-s button.on{background:var(--enc);color:#fff}
@media (max-width:370px){.rv-h{padding-left:12px}.rv-c b{min-width:70px;font-size:25px}.rv-s button{padding:8px 13px}}
"""
