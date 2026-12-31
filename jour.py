# -*- coding: utf-8 -*-
# =====================================================================
#  AUJOURD'HUI : TOUS LES SPORTS SUR UNE PAGE  -  hockey, basket et foot
#
#  1. La page « Tous » : le joueur le plus sur de chaque sport, le ticket du
#     jour, et combien de paris du site sont passes hier. Rien n'est calcule
#     ici : ce sont les pronos deja prets de chaque sport, mis ensemble.
#  2. La recherche partout : un joueur ou une equipe, dans tous les sports.
#  Un visiteur n'attend jamais : il recoit la derniere version, la suivante
#  se prepare a cote.
#  Ce fichier est utilise par serveur.py, page.py et foot_page.py.
# =====================================================================
import json, re, threading, time, unicodedata
from datetime import datetime, timedelta

import rapide

H = {}                 # outils donnes par serveur.py : pronos, bilan, pari, sec, fuseau, liste, photos, kv_get, kv_set
SPORTS = ("nhl", "nba", "foot", "tennis", "magnus", "khl", "liiga")
JOURS = ("lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim.")
_J = {"d": None, "t": 0.0, "lu": 0, "ecrit": 0.0, "tk": ""}
_lk = threading.Lock()
_T0 = time.time()

def init(**k): H.update(k)
def _debut():
    """Le site vient de demarrer : les sports arrivent un par un."""
    return time.time() - _T0 < 420

# ---------------- 1. la page ----------------
def _jour(t):
    """Le jour d'une heure. La nuit (jusqu'a 5 h) compte avec la veille : un match a 3 h du matin est un match de ce soir."""
    return (datetime.fromtimestamp(t, H["fuseau"]) - timedelta(hours=5)).date()

def _quand(t, now):
    """« » (aujourd'hui ou cette nuit), « demain », ou « sam. »."""
    n = (_jour(t) - _jour(now)).days
    return "" if n <= 0 else ("demain" if n == 1 else JOURS[_jour(t).weekday()])

def _seul(s, pid):
    """Un pari sur un joueur ? (au tennis, chaque joueur est ecrit comme une equipe : « eq:numero »)"""
    pid = str(pid or ""); return (pid[3:] if s == "tennis" and pid[:3] == "eq:" else pid).isdigit()
def _paris(D, s=""):
    """Tous les paris simples sur un joueur, du plus probable au moins probable."""
    L = [x for z in D.get("sec") or [] for x in z.get("p") or [] if isinstance(x, dict) and _seul(s, x.get("pid")) and str(x.get("mid") or "").isdigit()]
    return sorted(L, key=lambda x: -(x.get("pe") or 0))

def _complet(s, D, x):
    """Un pari pret a afficher, et a mettre dans « Mon ticket » : le meme % partout, celui du tableau."""
    p = next((x[k] for k in ("p0", "pe") if x.get(k) is not None), 0)
    f = H["pari"]([x.get("cp") or s, D.get("night"), str(x["mid"]), str(x["pid"]), str(x.get("k")), max(1, min(99, round(p))), x.get("c") or 1.01, 1 if x.get("ub") else 0])
    if not f: return None
    f.update(s=s, pe=round(x.get("pe") or 0, 1), r=x.get("r") or "")
    if not f["u"]: f["u"] = x.get("utc") or ""
    if not f["h"]: f["h"] = x.get("h") or ""
    return f

def _plus_sur(s, D, now):
    """Le joueur qui a le plus de chances, dans un match pas encore commence. Tous commences : celui du jour, avec son resultat."""
    L = _paris(D, s); heure = lambda x: H["sec"](x.get("utc"))
    for V in ([x for x in L if heure(x) > now + 60], [x for x in L if 0 < heure(x) <= now + 60 and _jour(heure(x)) == _jour(now)]):
        for x in V[:12]:
            f = _complet(s, D, x)
            if f: return dict(f, why=[str(w)[:220] for w in x.get("why") or []][:7])
    return None

def _tickets(s, D):
    """Les tickets securite les plus prudents (cote autour de 2)."""
    K = D.get("tks") or {}; b = K.get("b") or []
    for t in K.get("s") or []:
        if t.get("T") != 2: continue
        L = [b[i] for i in t.get("l") or [] if 0 <= i < len(b)]
        if len(L) > 1 and len(L) == len(t.get("l") or []): yield t, L

def _ticket(T, now):
    """Le ticket du jour : le plus probable parmi les plus prudents de chaque sport. T : [(sport, pronos)]."""
    V = []; W = []
    for s, D in T:
        for t, L in _tickets(s, D):
            h = [H["sec"](x.get("utc")) for x in L]
            if min(h) > now + 60:
                if _jour(min(h)) <= _jour(now) + timedelta(days=1): V.append((float(t.get("pe") or 0) + (2 if s == _J["tk"] else 0), s, D, t, L))      # a chances presque egales, on garde le meme sport : le ticket ne change pas sans cesse
            elif _jour(max(h)) == _jour(now): W.append((float(t.get("pe") or 0), s, D, t, L))
    for A in (V, W):
        for _p, s, D, t, L in sorted(A, key=lambda z: -z[0])[:4]:
            J = [_complet(s, D, x) for x in L]
            if all(J):
                _J["tk"] = s
                return {"s": s, "c": t.get("c"), "p": round(float(t.get("pe") or 0) / 100, 4), "r": t.get("r") or "", "L": J}
    return None

def _hier(T, now):
    """Les paris du site passes hier, sport par sport. Rien hier : le dernier jour connu."""
    A = _jour(now); h = str(A - timedelta(days=1)); N = {}
    for s, B in T:
        for z in (B or {}).get("der") or []:
            if z.get("n") and str(z.get("d")) < str(A): N.setdefault(str(z["d"]), []).append([s, z["g"], z["n"]])
    if not N: return None
    d = h if h in N else max(N)
    return {"d": d, "h": 1 if d == h else 0, "g": sum(z[1] for z in N[d]), "n": sum(z[2] for z in N[d]), "L": sorted(N[d], key=lambda z: -z[2])}

def calcule():
    """Met ensemble les pronos deja prets de chaque sport. Un sport pas encore lu (serveur qui vient de demarrer) garde son dernier pari connu."""
    if not _lk.acquire(blocking=False): return _J["d"]
    try:
        rapide.visite(); now = time.time(); a = _jour(now); avant = {x["s"]: x for x in (_vieux() or {}).get("p") or []}; P = []; Z = []; T = []; B = []; lus = set()
        for s in SPORTS:
            x = None
            try:
                for D in H["pronos"](s) or []:
                    lus.add(s)
                    x = _plus_sur(s, D, now)
                    if x: T.append((s, D)); break
            except Exception as e: print("aujourd'hui KO", s, type(e).__name__, e)
            if x is None and H["sec"]((avant.get(s) or {}).get("u")) > now + 60: x = avant[s]
            if x:
                t = H["sec"](x["u"])
                if (_jour(t) - a).days > 1: Z.append([s, str(_jour(t))])
                else: P.append(dict(x, q=_quand(t, now)))
            try: B.append((s, H["bilan"](s)))
            except Exception as e: print("aujourd'hui bilan KO", s, type(e).__name__, e)
        tk = hi = None
        try: tk = _ticket(T, now)
        except Exception as e: print("ticket du jour KO", type(e).__name__, e)
        try: hi = _hier(B, now)
        except Exception as e: print("bilan d'hier KO", type(e).__name__, e)
        V = _vieux() or {}; v = V.get("tk")      # le ticket d'un sport pas encore relu reste, s'il est meilleur
        if v and v["s"] not in [s for s, D in T] and all(H["sec"](x["u"]) > now + 60 for x in v["L"]) and (tk is None or v["p"] > tk["p"]): tk = v
        P.sort(key=lambda x: (x["u"], SPORTS.index(x["s"])))
        d = {"ok": True, "j": str(a), "t": int(now), "lus": len(lus), "p": P, "z": Z, "tk": tk, "hi": hi or (V.get("hi") if V.get("j") == str(a) else None)}
        if not (P or Z or tk or d["hi"]):      # rien de lu : la version du jour reste, celle d'hier s'en va
            if V.get("j") != str(a): _J["d"] = None
            return _J["d"]
        neuf = json.dumps([P, tk, d["hi"]], sort_keys=True) != json.dumps([(_J["d"] or {}).get(k) for k in ("p", "tk", "hi")], sort_keys=True)
        _J["d"] = d; _J["t"] = now
        if T and (now - _J["ecrit"] > 3000 or (neuf and now - _J["ecrit"] > 600)): _J["ecrit"] = now; H["kv_set"]("jr:p", d)
        return d
    finally: _lk.release()

def _vieux():
    """La derniere version ; apres un redemarrage, celle gardee avant l'arret."""
    if _J["d"] is None and not _J["lu"]:
        _J["lu"] = 1; d = H["kv_get"]("jr:p") if H.get("kv_get") else None
        if isinstance(d, dict) and d.get("ok") and time.time() - (d.get("t") or 0) < 86400: _J["d"] = d
    return _J["d"]

def _manque(d): return _debut() and (d or {}).get("lus", 0) < len(SPORTS)
def _vide(d):
    """Rien a montrer pour le moment (des sports ne sont pas encore lus) : surtout ne pas dire « pas de match »."""
    return not d or (not d["p"] and _manque(d))

def tour():
    """Pour le robot : la page est toujours prete."""
    rapide.a_cote("aujourd'hui", calcule)
def pas(): return 20 if _manque(_J["d"]) else 150

def payload():
    d = _vieux(); a = time.time() - _J["t"]
    if a > (8 if _manque(d) else 45): rapide.a_cote("aujourd'hui", calcule, 2.5 if _vide(d) else 0); d = _J["d"]
    if _vide(d): return {"ok": False}
    return dict(d, vieux=1) if a > 150 or _manque(d) else d

def bloc():
    """Les memes donnees, glissees dans la page : elle s'affiche tout de suite."""
    d = _vieux()
    if _vide(d): return ""
    t = json.dumps(d, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return '<script id="j0" type="application/json">' + t + "</script>"

# ---------------- 2. la recherche partout ----------------
_I = {"L": [], "t": 0.0, "n": 0}          # [(nom sans accents, sport, ligue, p ou t, numero, nom, ligne du dessous, photo, logo, couleur, importance, equipe)]
MAX_R = 12
_SPE = str.maketrans({"ø": "o", "ł": "l", "đ": "d", "ð": "d", "ß": "ss", "æ": "ae", "œ": "oe", "ı": "i", "þ": "th"})
def nu(s):
    """« Dembélé » -> « dembele »."""
    s = unicodedata.normalize("NFD", str(s or "").lower().translate(_SPE))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if not unicodedata.combining(c))).split())

def _liste():
    L = []; t = time.time()
    for z in H["liste"]():
        n = nu(z[4])
        if n: L.append((" " + n + " ",) + tuple(z))
    if L: _I["L"] = L; _I["n"] = len({z[1] for z in L if z[3] == "p"} & ({z[1] for z in L if z[3] == "t"} | {"tennis"}))      # combien de sports ont leurs joueurs ET leurs equipes (lues un peu apres)
    _I["t"] = t

def liste_prete(s=2.5):
    """La liste des noms est-elle lue ? Elle se refait toute seule, a cote."""
    if time.time() - _I["t"] > (600 if _I["n"] == len(SPORTS) else (6 if _debut() else 90)): rapide.a_cote("recherche partout", _liste, 0 if _I["L"] else s)
    return bool(_I["L"])

def cherche(q, sauf=""):
    """Les joueurs et les equipes dont le nom correspond, dans tous les sports sauf un (celui que la page montre deja)."""
    M = nu(str(q or "")[:60]).split()[:5]
    if len("".join(M)) < 2: return {"ok": True, "r": [], "n": 0}
    liste_prete()
    att = {"att": 1} if not _I["L"] or (_debut() and _I["n"] < len(SPORTS)) else {}      # il manque des sports : la page montre ce qu'elle a, et redemande
    R = []
    for z in _I["L"]:
        if z[1] == sauf: continue
        sc = 0
        for m in M:
            i = z[0].find(" " + m)
            if i < 0:
                if len(m) < 3 or m not in z[0]: sc = -1; break
                sc += 3
            elif i: sc += 0.1
        if sc >= 0: R.append((sc - z[10], z[5], z))
    R.sort(key=lambda r: r[:2]); n = len(R); R = [r[2] for r in R[:MAX_R]]
    try: ph = H["photos"]([z for z in R if z[3] == "p"])
    except Exception as e: print("recherche photos KO", type(e).__name__); ph = {}
    return {"ok": True, **att, "n": n, "r": [{"s": z[1], "lg": z[2], "t": z[3], "id": z[4], "n": z[5], "m": z[6], "ph": ph.get((z[2], z[4])) or z[7], "lo": z[8], "co": z[9]} for z in R]}

# ---------------- dans les pages ----------------
JS = r'''
/* ===== AUJOURD'HUI : tous les sports sur une page, et la recherche dans tous les sports ===== */
var JR=null,JRT=0,JRB=0,JRQ={},JRW=0,JRN={nhl:'NHL',khl:'KHL',liiga:'Liiga',magnus:'Ligue Magnus',nba:'NBA',tennis:'Tennis',foot:'Foot'};
try{JR=JSON.parse(document.getElementById('j0').textContent);}catch(e){}
var JRL='<svg class="jr-s" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>';
/* le site s'ouvre sur « Tous » ; ensuite, sur le dernier choix : « Tous » ou une ligue */
function jrDebut(){if(XF)return false;if(location.hash==='#tous')return true;try{return localStorage.getItem('tous')!=='0';}catch(e){return true;}}
function jrChoix(v){try{localStorage.setItem('tous',v?'1':'0');}catch(e){}}
function jrTous(){jrChoix(1);if(XF)location.href='/#tous';else navTo('jour');}
function jrLit(f){if(XF||JRB||(!f&&Date.now()-JRT<55000))return;JRB=1;jget('/jour.json?t='+Date.now(),30000).then(function(d){JRB=0;JRT=Date.now();var o=d&&d.ok;if(o){JR=d;if(NV.v==='jour')prRe();}if(!o||d.vieux)setTimeout(function(){if(NV.v==='jour'&&!document.hidden)jrLit(1);},o?9000:3500);},function(){JRB=0;JRT=Date.now()-45000;});}
setInterval(function(){if(!document.hidden&&NV.v==='jour')jrLit();},15000);
document.addEventListener('visibilitychange',function(){if(!document.hidden&&NV.v==='jour')jrLit();});

/* ---------- la page ---------- */
/* « Mon ticket » garde une copie avec seulement l'utile (s : un prono du site) */
function jrId(x){x.id=[x.lg,x.d,x.mid,x.pid,x.k].join('|');var y={s:1};['id','lg','d','mid','pid','k','w','n','eq','A','B','m','h','u','p','c','ub','ph','lo','co'].forEach(function(k){y[k]=x[k];});PNX[x.id]=y;return x;}
/* le nom court : « MacKinnon » (en KHL, le nom de famille est ecrit en premier) */
function jrNom(x){var n=String(x.n||''),i=n.indexOf(' ');return (x.lg==='tennis'?x.pid==='eq:N':/^eq:/.test(x.pid))||i<0?n:(x.lg==='khl'?n.slice(0,i):n.slice(i+1));}
function jrParti(x){var t=Date.parse(x.u||'');return !!x.r||t<=Date.now();}
function jrPc(p){return Math.round(p)+'<i>%</i>';}
function jrMq(r){return '<i class="tk-r '+r+'">'+(r==='g'?'&#10003;':(r==='p'?'&#10007;':'&#8634;'))+'</i>';}
/* les 7 premiers mots suffisent : la ligue, l'heure, qui, quoi, combien */
function jrLi(x,i){jrId(x);return '<li><button class="mli" data-jri="'+i+'">'+xAv(x.ph?[x.ph]:[],x.lo,x.co)+'<span class="mtx"><em>'+JRN[x.s]+', '+(x.r?'terminé':(jrParti(x)?'en cours':(x.q?x.q+' ':'')+esc(x.h)))+'</em><b>'+esc(x.n)+'</b><small>'+esc(x.w)+(pnA(x.id)?', <span class="mok">dans ton ticket</span>':'')+'</small></span>'+(x.r?jrMq(x.r):'<span class="jr-p">'+jrPc(x.pe)+'</span>')+'</button></li>';}
function jrTk(T){return '<button class="jr-k'+(T.r?' res-'+T.r:'')+'" data-jrk="1"><span class="jr-c"><small>cote</small><b>'+pnC(T.c)+'</b></span><span class="jr-d">'+T.L.map(function(x){jrId(x);return '<b>'+esc(jrNom(x)+' '+x.w)+(x.r?' '+jrMq(x.r):'')+'</b>';}).join('')+'<small>'+(T.r?(T.r==='g'?'Ticket passé !':(T.r==='r'?'Remboursé':'Ticket raté')):pnPh(T.p)+'&nbsp;% de chances'+(T.L.some(jrParti)?', en cours':''))+'</small></span></button>';}
function jrJour(d){var j=dlong(d);return j?j+' '+(+d.slice(0,4)===new Date().getFullYear()?'':d.slice(0,4)):'';}
function rJour(){jrLit();var h='<h1>Aujourd’hui</h1><p class="x-sub">'+jrJour((JR&&JR.j)||caJour())+'</p>';
if(!JR||!PNX)return h+'<p class="mvide">Je rassemble tous les sports… Ça arrive tout seul.</p>';
var P=JR.p||[],T=JR.tk,I=JR.hi;
h+=P.length?'<h2 class="jr-t">Le joueur le plus sûr de chaque sport</h2><ul class="mul">'+P.map(jrLi).join('')+'</ul>':'<p class="mvide">Pas de match aujourd’hui ni demain.</p>';
if((JR.z||[]).length)h+='<p class="mg jr-z">'+JR.z.map(function(z){return JRN[z[0]]+' : prochain match '+jrJour(z[1])+'.';}).join('<br>')+'</p>';
if(P.length&&!rvOn())h+='<button class="mbt jr-rv" data-vv="rdv">Les recevoir chaque soir</button>';
if(T)h+='<h2 class="jr-t">Le ticket du jour</h2>'+jrTk(T);
if(I)h+='<h2 class="jr-t">'+(I.h?'Hier soir':vMaj(jrJour(I.d)))+'</h2><button class="jr-h" data-jrh="1"><span><b>Paris passés</b><strong>'+I.g+' sur '+I.n+'</strong></span>'+jrBar(I)+'</button>';
return h+VJEU;}
function jrBar(z){return '<span class="jr-b"><i style="width:'+Math.round(1000*z.g/Math.max(1,z.n))/10+'%"></i></span>';}

/* ---------- ce qui s'ouvre au doigt ---------- */
function jrPlus(id){return '<button class="mbt pn-mb jr-a'+(pnA(id)?' on':'')+'" data-pn="'+esc(id)+'" aria-pressed="'+pnA(id)+'"><span>'+PNIC+'Ajouter à mon ticket</span><span>&#10003; Dans mon ticket</span></button>';}
function jrFiche(i){var x=JR.p[i],a;if(!x)return;jrId(x);a=jrParti(x);feu(vHd(esc(x.n),JRN[x.s]+', '+esc(x.w),xAv(x.ph?[x.ph]:[],x.lo,x.co))+'<p class="mg">'+pnOu(x)+'</p><div class="mq d"><div><b>'+Math.round(x.pe)+'&nbsp;%</b><small>de chances</small></div><div><b>'+prC(x.c)+'</b><small>'+prCt(x)+'</small></div></div>'+(x.r?'<p>'+vRes(x.r)+'</p>':'')+smProno(x)+(a?'':jrPlus(x.id))+smPourquoi(x)+
'<div class="mac"><button class="mbt" data-jrj="'+esc(x.lg+'-'+String(x.pid).replace('eq:',''))+'">Voir toutes ses chances</button><button class="mbt" data-jrl="'+x.s+'">Tous les pronos '+JRN[x.s]+'</button></div>',x.n);}
/* tous les paris du ticket du jour d'un coup */
function jrDedans(T){return T.L.every(function(x){return pnA(x.id);});}
function jrTicket(){var T=JR.tk;if(!T)return;var W=T.L.map(function(x){jrId(x);return x.r?{r:x.r}:{p:x.pe,e:jrParti(x)?'L':''};}),a=T.L.some(jrParti);
feu(vHd('Le ticket du jour',JRN[T.s]+', '+pnN(T.L.length))+(T.r?'<p>'+vRes(T.r)+'</p>':pnGros(T.p))+pnParM(T.L).map(function(I){return '<section class="pn-gm">'+pnTm(T.L,I)+'<ul class="mul">'+I.map(function(i){return pnLi(T.L[i],W[i],W[i].r?jrMq(W[i].r):'');}).join('')+'</ul></section>';}).join('')+
'<div class="pn-m jr-m"><div><small>Cote</small><b>'+pnC(T.c)+'</b></div><div><small>5&nbsp;€ donnent</small><b>'+pnEu(5*T.c)+'</b></div></div>'+
(a?'<p class="mg">Un match a commencé : ce ticket ne peut plus être pris.</p>':'<button class="mbt pn-mb jr-a'+(jrDedans(T)?' on':'')+'" data-jrt="1"><span>'+PNIC+'Ajouter à mon ticket</span><span>&#10003; Dans mon ticket</span></button>')+
'<p class="mg">Un seul raté et le ticket est perdu.</p><div class="mac"><button class="mbt" data-jrl="'+T.s+'">Tous les pronos '+JRN[T.s]+'</button></div>','Le ticket du jour');}
function jrHier(){var I=JR.hi;if(!I)return;feu(vHd(I.h?'Hier soir':vMaj(jrJour(I.d)),I.g+' paris passés sur '+I.n)+'<ul class="jr-hl">'+I.L.map(function(z){return '<li><button data-jrb="'+z[0]+'"><span><b>'+JRN[z[0]]+'</b><strong>'+z[1]+' sur '+z[2]+'</strong></span>'+jrBar({g:z[1],n:z[2]})+'</button></li>';}).join('')+'</ul><p class="mg">Tous les paris proposés par le site, même les plus risqués. Touche un sport pour voir son bilan.</p>','Hier soir');}
/* la page d'un sport : sur cette page (hockey, NBA) ou sur l'autre (foot) */
function jrVa(s,v){if(s==='foot'){if(XF)navTo(v);else location.href='/foot/#'+v;}else if(XF)location.href='/#'+v+'-'+s;else navTo(v,null,s);}
/* un joueur (p) ou une equipe (t) de n'importe quel sport */
function jrOuvre(t,lg,id){var f=!/^(nhl|khl|liiga|magnus|nba|tennis)$/.test(lg);if(f===!!XF){if(t==='t')navGo(lg,'equipes','t',id);else faVa(XF?'f':'h',lg,id);}else location.href=(f?'/foot/':'/')+'#'+(t==='t'?'e':'j')+'='+lg+'-'+id;}
document.addEventListener('click',function(e){var t=e.target,b;if(!t||!t.closest)return;
if((b=t.closest('[data-jri]')))jrFiche(+b.getAttribute('data-jri'));
else if(t.closest('[data-jrk]'))jrTicket();
else if(t.closest('[data-jrh]'))jrHier();
else if(t.closest('[data-jrq]'))sxOuvre();
else if((b=t.closest('[data-jrt]'))){var L=JR.tk.L,o=jrDedans(JR.tk);L.forEach(function(x){jrId(x);if(pnA(x.id)===o)pnTouche(x.id);});b.classList.toggle('on',jrDedans(JR.tk));}
else if((b=t.closest('[data-jrj]'))){var z=b.getAttribute('data-jrj').split('-');jrOuvre('p',z[0],z[1]);}
else if((b=t.closest('[data-jrl]')))jrVa(b.getAttribute('data-jrl'),'tips');
else if((b=t.closest('[data-jrb]')))jrVa(b.getAttribute('data-jrb'),'bilan');
else if(t.closest('[data-tous]'))jrTous();
else return;e.preventDefault();});

/* ---------- la recherche partout ---------- */
/* les resultats du serveur pour ce mot, ou null tant qu'ils ne sont pas la (la recherche se redessine toute seule) */
function jrCh(q,sauf){q=q.trim().toLowerCase();if(q.replace(/\s/g,'').length<2)return {r:[],n:0};var k=sauf+'|'+q,o=JRQ[k];if(o)return o.r?o:null;clearTimeout(JRW);JRW=setTimeout(function(){if(!JRQ[k])jrDem(k,q,sauf,0);},220);return null;}
/* le site vient de demarrer (att) : on montre ce qu'il a deja, et on redemande toutes les 3 s tant que ce mot est a l'ecran */
function jrDem(k,q,sauf,n){JRQ[k]=JRQ[k]||{};jget('/cherche.json?q='+encodeURIComponent(q)+'&sauf='+sauf,15000).then(function(d){var att=d&&d.att&&n<10;JRQ[k]=d&&d.ok?(att&&!d.r.length?{}:d):{r:[],n:0};
if(att)setTimeout(function(){var i=document.getElementById('q'),b=document.getElementById('sx');if(i&&b&&!b.hidden&&i.value.trim().toLowerCase()===q)jrDem(k,q,sauf,n+1);else delete JRQ[k];},3000);sxRefresh();},function(){JRQ[k]={r:[],n:0,ko:1};sxRefresh();setTimeout(function(){delete JRQ[k];},4000);});}
function jrCle(x){return x.t+'|'+x.lg+'|'+x.id;}
function jrSx(x,q){return '<button class="sx-i" data-sx="j" data-v="'+esc(jrCle(x))+'">'+xAv(x.ph?[x.ph]:[],x.lo,x.co)+'<span class="sx-tx"><span class="sx-n">'+(q?jrGras(x.n,q):esc(x.n))+'</span><span class="sx-m">'+esc(x.m)+'</span></span><span class="sx-go">&#8250;</span></button>';}
/* le debut du mot cherche, en gras */
function jrNu(s){s=String(s||'').toLowerCase();try{s=s.normalize('NFD').replace(/[\u0300-\u036f]/g,'');}catch(e){}return s;}
function jrGras(n,q){n=String(n||'');var t=jrNu(q).split(/[^a-z0-9]+/).filter(Boolean)[0],s=jrNu(n),i=t&&s.length===n.length?s.indexOf(t):-1;return i<0?esc(n):esc(n.slice(0,i))+'<b>'+esc(n.slice(i,i+t.length))+'</b>'+esc(n.slice(i+t.length));}
/* sous les resultats de la ligue : les autres sports. vide = rien trouve dans la ligue */
function jrAutres(q,vide){if(jrNu(q).replace(/[^a-z0-9]/g,'').length<2)return '';var d=jrCh(q,XF?'foot':LG);if(!d)return vide?'<div class="sx-e ld">Je cherche dans tous les sports…</div>':'';return d.r.length?'<div class="sx-h">Dans les autres sports</div>'+d.r.slice(0,8).map(function(x){return jrSx(x,q);}).join(''):'';}
function jrVu(){try{var L=JSON.parse(localStorage.getItem('sxr_tous')||'[]');return Array.isArray(L)?L:[];}catch(e){return [];}}
function jrNote(v){var z=null,k;for(k in JRQ)(JRQ[k].r||[]).forEach(function(x){if(jrCle(x)===v)z=x;});if(!z)return;try{localStorage.setItem('sxr_tous',JSON.stringify([z].concat(jrVu().filter(function(x){return jrCle(x)!==v;})).slice(0,6)));}catch(e){}}
/* la recherche de la page « Aujourd'hui » : tous les sports a la fois */
function jrRes(q){var V=jrVu(),d,h;if(jrNu(q).replace(/[^a-z0-9]/g,'').length<2)return V.length?'<div class="sx-h">Récemment consultés</div>'+V.map(function(x){return jrSx(x);}).join(''):'<div class="sx-e">Tape un nom : hockey, basket, tennis ou foot, le site cherche partout.</div>';
d=jrCh(q,'');if(!d)return jrRes.h||'<div class="sx-e ld">Je cherche dans tous les sports…</div>';
h=d.r.length?'<div class="sx-res">'+d.r.map(function(x){return jrSx(x,q);}).join('')+(d.n>d.r.length?'<div class="sx-e">Continue à taper pour affiner…</div>':'')+'</div>':'<div class="sx-e">'+(d.ko?'Le site ne répond pas pour le moment.':d.att?'Rien trouvé pour le moment. Le site vient de redémarrer : réessaie dans une minute.':'Aucun joueur ni aucune équipe ne correspond à « '+esc(q)+' ».')+'</div>';return jrRes.h=h;}
/* un resultat touche : « p|pl|253989 » */
function jrPick(v){jrNote(v);var z=String(v).split('|');jrOuvre(z[0],z[1],z[2]);}
/* les liens d'une page a l'autre : #tous, #tips, #bilan-nba, #class-pl, #e=nhl-CAR, #m=nhl~2026-12-29|SJS@CGY */
function jrLien(){var h=location.hash,m=/^#(tous|(?:matchs|tips|bilan|class|fiab|joueurs|equipes)(?:-([a-z0-9]{2,8}))?)$/.exec(h),e=/^#e=([a-z0-9]{2,8})-(\w{1,12})$/.exec(h),x=/^#m=([a-z0-9]{2,8})~([\w|@%-]{5,60})$/.exec(h),ici=function(l){return XF?!!LGN[l]:/^(nhl|khl|liiga|magnus|nba|tennis)$/.test(l);};if(!m&&!e&&!x)return false;try{history.replaceState(history.state,'',location.pathname);}catch(er){}
if(e){if(ici(e[1]))jrOuvre('t',e[1],e[2]);}else if(x){if(ici(x[1]))navTo('match',{m:decodeURIComponent(x[2])},x[1]);}else if(m[1]==='tous')jrTous();else navTo(m[1].split('-')[0],null,m[2]&&ici(m[2])?m[2]:null);return true;}
'''
CSS = r'''
/* ---------- aujourd'hui, tous les sports ---------- */
.jour{--bg:#e3edf4;--gl:var(--gl0);--gls:480px 480px}.bnav.sans::after,.bnav.sans::before{opacity:0}
button.mrq{min-height:44px;padding:0;border:0;background:none;font:inherit;text-align:left;text-decoration:none;cursor:pointer}
.jr-q{display:flex;align-items:center;gap:10px;width:100%;min-height:50px;margin:14px 0 0;padding:0 15px;border:0;border-radius:14px;background:#fff;color:var(--muted);font-size:17px;text-align:left}.jr-s{flex:none;width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2.3;stroke-linecap:round}
.jr-rv{margin:10px 0 0}h2.jr-t{margin:24px 0 10px;font:800 19px/1.2 var(--f);text-transform:none}
.jour .mul em{display:block;color:var(--acc2);font-size:16px;font-style:normal;font-weight:800;line-height:1.2}.jr-p{flex:none;font:900 32px/1 var(--ft)}.jr-p i{margin-left:1px;font-size:19px;font-style:normal}.jr-z{margin:12px 2px 0}
.jr-k{display:grid;grid-template-columns:96px minmax(0,1fr);width:100%;padding:0;overflow:hidden;border:0;border-radius:16px;background:#fff;color:var(--fg);text-align:left;-webkit-mask:radial-gradient(circle 9px at 96px 0,#0000 97%,#000) 0 0/100% 51% no-repeat,radial-gradient(circle 9px at 96px 100%,#0000 97%,#000) 0 100%/100% 51% no-repeat;mask:radial-gradient(circle 9px at 96px 0,#0000 97%,#000) 0 0/100% 51% no-repeat,radial-gradient(circle 9px at 96px 100%,#0000 97%,#000) 0 100%/100% 51% no-repeat}
.jr-c{display:grid;align-content:center;justify-items:center;gap:3px;border-right:2px dashed #fff;background:var(--c1);color:#fff}.jr-c small{font-size:17px;font-weight:700;color:inherit}.jr-c b{font:900 37px/.9 var(--ft)}.jr-k.res-g .jr-c{background:var(--ok)}.jr-k.res-p .jr-c{background:#5b6677}
.jr-d{display:block;min-width:0;padding:14px 12px 15px 18px}.jr-d b{display:block;font-size:18px;font-weight:700;line-height:1.3}.jr-d small{display:block;margin-top:4px;font-size:17px;color:var(--fg2)}.jr-d .tk-r{display:inline-grid;vertical-align:-3px}
.jr-h,.jr-hl button{display:block;width:100%;padding:14px 16px 16px;border:0;border-radius:16px;background:#fff;color:var(--fg);font-size:17px;text-align:left}.jr-h>span:first-child,.jr-hl span:first-child{display:flex;align-items:baseline;justify-content:space-between;gap:10px}.jr-h strong,.jr-hl strong{font:900 28px/1 var(--ft);white-space:nowrap}
.jr-b{display:block;height:11px;margin-top:10px;border-radius:9px;background:var(--panel3);overflow:hidden}.jr-b i{display:block;height:100%;border-radius:9px;background:var(--c1)}.jr-hl{display:grid;gap:10px;margin:14px 0;padding:0;list-style:none}.jr-hl button{background:var(--panel2)}.jr-hl strong{font-size:25px}
.jr-a>span{display:flex;align-items:center;justify-content:center;gap:10px}.jr-a>span+span,.jr-a.on>span{display:none}.jr-a.on>span+span{display:flex}.mfeu .mbt.jr-a{margin:14px 0 4px;background:var(--jau)}.mfeu .mbt.jr-a.on{background:#d9f0df;color:var(--ok)}.jr-m{grid-template-columns:1fr 1fr}
.sx-i .x-av{width:46px;height:46px}.mlgs .jr-to{grid-column:1/-1}
.jr-q:active,.jr-k:active,.jr-h:active{transform:scale(.985)}
.anim .jr-k,.anim .jr-h{animation:dist .28s .1s cubic-bezier(.2,1.35,.4,1) backwards}.anim .jr-b i{transform-origin:0;animation:jrb .7s .15s cubic-bezier(.2,.8,.3,1) backwards}@keyframes jrb{from{transform:scaleX(0)}}
@media (max-width:389px){.jr-k{grid-template-columns:82px minmax(0,1fr);-webkit-mask:none;mask:none}.jr-c b{font-size:31px}.jr-d{padding:12px 10px 13px 13px}h2.jr-t{font-size:18px}.jr-p{font-size:29px}}
@media (prefers-reduced-motion:reduce){.anim .jr-k,.anim .jr-h,.anim .jr-b i{animation:none}}.calme .jr-k,.calme .jr-h,.calme .jr-b i{animation:none!important}
'''
