# -*- coding: utf-8 -*-
# =====================================================================
#  LES TIRS  -  NHL, KHL, Liiga, Ligue Magnus et foot
#
#  « 1re periode : 7 tirs / 2 Caufield, 2 Suzuki... » : combien de tirs, a
#  quel moment du match, et qui les a faits. Pendant le match et apres.
#    - hockey : les tirs cadres (au but), comme le compte officiel ;
#    - foot : tous les tirs, et parmi eux les tirs cadres.
#  NHL, Liiga, Ligue Magnus, foot : chaque tir est lu un par un. KHL : la ligue
#  donne les tirs de chaque periode et ceux de chaque joueur sur le match, mais
#  pas les tirs d'un joueur periode par periode.
#  Les seances de tirs au but ne comptent jamais.
#  Rien n'est lu tant que personne n'ouvre la page du match ; ensuite une
#  lecture toutes les 20 s au plus par match, partagee entre tous les visiteurs.
#  Ce fichier est utilise par serveur.py, foot_serveur.py, page.py et foot_page.py.
# =====================================================================
import hashlib, json, re, threading, time

H = {}                 # outils donnes par les serveurs : nhl, khl, liiga, magnus, foot -> fonction(numero du match)
_C = {}                # (ligue, match) -> {"t": heure, "r": reponse, "ko": heure du dernier echec}
_lk = {}; _lkg = threading.Lock(); _neufs = []
TTL, TTL_KO, MAXI, NEUFS = 20, 30, 40, 60      # 40 matchs gardes ; au plus 60 matchs jamais lus par tranche de 10 min
NUM = {"nhl": re.compile(r"^20\d\d0[1-4]\d{4}$"), "khl": re.compile(r"^\d{4,9}$"), "liiga": re.compile(r"^\d{3,9}$"), "magnus": re.compile(r"^\d{3,9}$"), "foot": re.compile(r"^[a-z0-9]{1,8}:\d{4,12}$")}

def init(**k): H.update(k)
def _i(v, d=0):
    try: return int(float(v))
    except (TypeError, ValueError): return d
def _txt(v): return str((v.get("default") if isinstance(v, dict) else v) or "").strip()


class Compte:
    """Range les tirs : par equipe (0 a l'exterieur, 1 a domicile au hockey ; 0 a domicile au foot), par periode, par joueur."""
    def __init__(s, cadres=False): s.c = cadres; s.P = ({}, {}); s.N = {}
    def nom(s, i, court, long_=""): s.N[str(i)] = (str(court or long_ or "?"), str(long_ or court or "?"))
    def tir(s, cote, per, i, cadre=True, n=1):
        p = s.P[cote].setdefault(int(per), {}); v = p.setdefault(str(i or ""), [0, 0]); v[0] += n; v[1] += n if cadre else 0
    def noms(s, L):
        """Le nom de famille ; avec l'initiale du prenom si deux joueurs de l'equipe ont le meme."""
        o = {}; vu = {}
        for i in L: vu.setdefault(s.N.get(i, ("?", "?"))[0].lower(), []).append(i)
        for L_ in vu.values():
            for i in L_:
                a, b = s.N.get(i, ("?", "?")); o[i] = a if len(L_) < 2 or b == a else b[:1] + ". " + a
        return o
    def cote(s, k):
        """{"n": tirs, "c": cadres, "J": [[numero, nom, tirs, cadres]...] du plus au moins, "P": [[periode, tirs, cadres, [[place dans J, tirs, cadres]...]]...]}"""
        T = {}
        for p in s.P[k].values():
            for i, v in p.items(): z = T.setdefault(i, [0, 0]); z[0] += v[0]; z[1] += v[1]
        L = sorted(T, key=lambda i: (-T[i][0], -T[i][1], s.N.get(i, ("?",))[0])); M = s.noms(L); ou = {i: n for n, i in enumerate(L)}; q = lambda v: v if s.c else v[:1]
        return {"n": sum(v[0] for v in T.values()), **({"c": sum(v[1] for v in T.values())} if s.c else {}), "J": [[i, M[i]] + q(T[i]) for i in L],
                "P": [[n, sum(v[0] for v in p.values()), sum(v[1] for v in p.values()) if s.c else 0, [[ou[i]] + q(v) for i, v in sorted(p.items(), key=lambda z: (-z[1][0], -z[1][1], ou[z[0]]))]] for n, p in sorted(s.P[k].items())]}


# ---------------------------------------------------------------- les ligues
def nhl(d):
    """Le fil du match de la NHL : chaque tir au but, avec le tireur."""
    h, a = (d.get("homeTeam") or {}).get("id"), (d.get("awayTeam") or {}).get("id"); C = Compte()
    for p in d.get("rosterSpots") or []:
        n = _txt(p.get("lastName")); C.nom(p.get("playerId"), n, (_txt(p.get("firstName")) + " " + n).strip())
    for e in d.get("plays") or []:
        y = e.get("typeDescKey")
        if y not in ("shot-on-goal", "goal"): continue
        pe = e.get("periodDescriptor") or {}; x = e.get("details") or {}
        if pe.get("periodType") == "SO" or x.get("eventOwnerTeamId") not in (h, a): continue
        C.tir(1 if x["eventOwnerTeamId"] == h else 0, _i(pe.get("number"), 1), x.get("scoringPlayerId") if y == "goal" else x.get("shootingPlayerId"))
    pe = d.get("periodDescriptor") or {}; st = d.get("gameState") or ""
    return {"E": [C.cote(0), C.cote(1)], "per": 0 if pe.get("periodType") == "SO" else _i(pe.get("number")), "fin": st in ("OFF", "FINAL", "OVER"), "pa": 1 if (d.get("clock") or {}).get("inIntermission") else 0, "ok": bool(d.get("plays")), "sur": st in ("OFF", "FINAL")}

PER_KHL = re.compile("Статистика\\s+(\\d)-го\\s+периода.*?Броски\\s+в\\s+створ:\\s*(\\d+)\\s*-\\s*(\\d+)", re.S)
OT_KHL = re.compile("Статистика\\s+(?:овертайма|(\\d)-го\\s+овертайма).*?Броски\\s+в\\s+створ:\\s*(\\d+)\\s*-\\s*(\\d+)", re.S)
def khl(d):
    """KHL : les tirs de chaque joueur sur le match, et ceux de chaque periode (la ligue les publie a la fin de la periode)."""
    E = []; st = d.get("game_state_key") or ""; per = max(0, _i(d.get("period"), 0)); R = {}
    for x in d.get("text_events") or []:
        x = (x.get("text_event") or x) if isinstance(x, dict) else {}; t = str(x.get("text") or ""); m = PER_KHL.search(t)
        if m: R[int(m.group(1))] = (int(m.group(2)), int(m.group(3))); continue
        m = OT_KHL.search(t)
        if m: R[3 + _i(m.group(1), 1)] = (int(m.group(2)), int(m.group(3)))
    for k, c in ((1, "team_b"), (0, "team_a")):      # team_a : a domicile
        t = d.get(c) or {}; L = []; C = Compte()
        for p in t.get("players") or []:
            p = (p.get("player") or p) if isinstance(p, dict) else {}; s = p.get("match_stats"); s = s if isinstance(s, list) else []
            n = next((_i(x.get("val")) for x in s if isinstance(x, dict) and x.get("id") == "shots"), 0); nm = str(p.get("name") or "?").strip()
            if n > 0 and p.get("role_key") not in ("goaltender", "goalie"):
                C.nom(p.get("id"), nm.split(" ")[0], " ".join(nm.split(" ")[1:] + nm.split(" ")[:1])); C.tir(0, 1, p.get("id"), True, n)
        z = C.cote(0); n = _i(t.get("shots"), z["n"]); P = [[q, R[q][k], 0, None] for q in sorted(R)]; f = sum(x[1] for x in P)
        if st != "finished" and per and per not in R and R and n >= f: P.append([per, n - f, 0, None])      # la periode en cours : ce qui reste
        E.append({"n": n, "J": z["J"], "P": P})
    fin = st == "finished"; return {"E": E, "per": per, "fin": fin, "ok": any(x["n"] for x in E) or not fin, "sur": fin}

def liiga(M, g, pl):
    """M : la carte des tirs ; g : le match ; pl : les joueurs (domicile, exterieur). Cadres = arretes par le gardien ou buts."""
    n = lambda t: str((t or {}).get("teamId") or "").split(":")[0]; c = {n(g.get("awayTeam")): 0, n(g.get("homeTeam")): 1}; C = Compte()
    for p in pl:
        b = str(p.get("lastName") or "").strip(); C.nom(p.get("id"), b, (str(p.get("firstName") or "") + " " + b).strip())
    for x in M if isinstance(M, list) else []:
        k = c.get(str(x.get("shootingTeamId")))
        if k is not None and x.get("eventType") in ("GOALIE_BLOCKED", "GOAL"): C.tir(k, _i(x.get("period"), 1), x.get("shooterId"))
    fin = bool(g.get("ended")); return {"E": [C.cote(0), C.cote(1)], "per": _i(g.get("currentPeriod")), "fin": fin, "ok": bool(M) or not fin, "sur": fin}

def magnus(F, per=0):
    """F : la feuille de magnus.py ; F["T"] = [[periode, cote, joueur]...] (0 : domicile, 1 : exterieur)."""
    C = Compte()
    for j in F["J"]: C.nom(j[0], " ".join(str(j[4]).split(" ")[1:]) or j[4], j[4])
    for p, k, i in F.get("T") or []: C.tir(1 - k, p, i)
    fin = F["et"] == "FINAL"; return {"E": [C.cote(0), C.cote(1)], "per": per, "fin": fin, "ok": bool(F.get("T")) or not fin, "sur": fin}

CADRE = ("shot-on-target", "goal", "penalty---scored", "penalty---saved")
def _court(a):
    """« Calvert-Lewin » ; « Vinícius Júnior » reste entier."""
    d, l = str(a.get("displayName") or "").strip(), str(a.get("lastName") or "").strip()
    return l if len(l) > 2 and d.endswith(l) and l.lower().strip(".") not in ("júnior", "junior", "filho", "neto") else d
def foot(d):
    """La feuille de match ESPN : chaque tir du commentaire, avec le tireur. Sans commentaire : les totaux de chaque joueur."""
    hd = ((d.get("header") or {}).get("competitions") or [{}])[0] or {}; eq = {}; ids = {}; C = Compte(True); T = Compte(True); nb = [0, 0]
    for c in hd.get("competitors") or []:
        k = 0 if c.get("homeAway") == "home" else 1; t = c.get("team") or {}; eq[str(t.get("id"))] = k
        for n in ("displayName", "name", "shortDisplayName"):
            if t.get(n): eq.setdefault(t[n], k)
    par = ({}, {}); off = {}; con = {}
    for r in d.get("rosters") or []:
        t = r.get("team") or {}; k = eq.get(str(t.get("id")), eq.get(t.get("displayName"), 0 if r.get("homeAway") == "home" else 1))
        for p in r.get("roster") or []:
            a = p.get("athlete") or {}; i = str(a.get("id") or "")
            if not i: continue
            for X in (C, T): X.nom(i, _court(a), a.get("displayName"))
            par[k][str(a.get("displayName") or "").lower()] = i; s = {x.get("name"): x.get("value") for x in p.get("stats") or [] if isinstance(x, dict)}
            n, o = _i(s.get("totalShots")), _i(s.get("shotsOnTarget"))
            off[(k, i)] = o
            if n > 0:
                T.tir(k, 1, i, True, min(n, o)) if o else None
                T.tir(k, 1, i, False, n - o) if n > o else None
    for c in d.get("commentary") or []:
        p = c.get("play") or {}; y = str((p.get("type") or {}).get("type") or ""); per = _i((p.get("period") or {}).get("number"), 1)
        if not (y.startswith("shot-") or y.startswith("goal") or y.startswith("penalty---")) or per > 4: continue      # 5 : la seance de tirs au but
        k = eq.get((p.get("team") or {}).get("displayName"))
        if k is None: continue
        a = ((p.get("participants") or [{}])[0] or {}).get("athlete") or {}; n = str(a.get("displayName") or ""); i = str(a.get("id") or "") or par[k].get(n.lower()) or n
        if i not in C.N: C.nom(i, n)
        C.tir(k, per, i, y.startswith("goal") or y in CADRE); nb[k] += 1
        if y == "shot-blocked": con.setdefault((k, i), []).append(per)
    for (k, i), L in con.items():                               # contre sur la ligne de but : le compte officiel dit « cadre »
        m = min(len(L), off.get((k, i), 0) - sum(p[i][1] for p in C.P[k].values() if i in p))
        for per in sorted(L)[len(L) - m:] if m > 0 else []: C.P[k][per][i][1] += 1
    st = ((hd.get("status") or {}).get("type") or {}); fin = st.get("state") == "post"; E = [C.cote(0), C.cote(1)]; O = [T.cote(0), T.cote(1)]; n = O[0]["n"] + O[1]["n"]
    if n > sum(nb) + max(3, n // 4):                            # match pas raconte en entier (Coupe de France : seulement les buts) : les totaux officiels
        E = O
        for x in E: x["P"] = []
    return {"E": E, "per": min(4, _i((hd.get("status") or {}).get("period"))), "fin": fin, "pa": 1 if "HALFTIME" in str(st.get("name")) or "END_OF" in str(st.get("name")) else 0, "ok": bool(E[0]["n"] + E[1]["n"]) or not fin and bool(d.get("rosters")), "sur": fin}


# ---------------------------------------------------------------- la reponse
def _lit(lg, mid):
    f = H.get("foot" if lg == "foot" else lg)
    if not f: return None
    r = f(mid)
    if r: r["v"] = hashlib.md5(json.dumps(r, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:8]
    return r
def tirs(lg, mid):
    """Les tirs d'un match, relus toutes les 20 s au plus (une seule fois quand il est fini). None : on ne sait pas."""
    k = (lg, mid); now = time.time(); c = _C.get(k)
    def bon(c): return c and (c["r"] and (c["r"]["sur"] and c["t"] - c["p"] > 600 or time.time() - c["t"] < (600 if c["r"]["sur"] else TTL)) or time.time() - c["ko"] < TTL_KO)
    if bon(c): return c["r"]
    with _lkg:
        if not c:
            _neufs[:] = [t for t in _neufs if now - t < 600]
            if len(_neufs) >= NEUFS: return None
            _neufs.append(now)
        lk = _lk.setdefault(k, threading.Lock())
    with lk:
        c = _C.get(k)
        if bon(c): return c["r"]
        o = c or {"t": 0, "r": None, "ko": 0, "p": time.time()}
        try:
            r = _lit(lg, mid)
            if r is None: raise ValueError("vide")
            c = {"t": time.time(), "r": r, "ko": 0, "p": o["p"] if r["sur"] and o["r"] and o["r"]["sur"] else time.time()}      # p : la premiere fois qu'on l'a vu fini (relu une fois 10 min apres : la ligue corrige parfois)
        except Exception as e:
            print("tirs KO", lg, mid, type(e).__name__, str(e)[:80]); c = dict(o, ko=time.time())
        with _lkg:
            _C[k] = c
            if len(_C) > MAXI:
                for v in sorted(_C, key=lambda x: max(_C[x]["t"], _C[x]["ko"]))[:10]: _C.pop(v, None); _lk.pop(v, None)
        return c["r"]
def payload(lg, mid, v=""):
    """lg : nhl, khl, liiga, magnus ou foot (« pl:401879182 »). v : ce que la page a deja."""
    mid = str(mid or "")[:24]
    if lg not in NUM or not NUM[lg].match(mid): return {"ok": False}
    r = tirs(lg, mid)
    if not r or not r["ok"]: return {"ok": False, **({"fin": 1} if r and r["fin"] else {})}
    if v and v == r["v"]: return {"ok": True, "same": 1, "v": v}
    return {"ok": True, "v": r["v"], "fin": 1 if r["sur"] else 0, "per": r["per"], **({"pa": 1} if r.get("pa") else {}), "E": r["E"]}


JS = r'''
/* ===== les tirs du match : combien, quand, et qui ===== */
var TI={},TIZ={},TIV={};
function tiOn(){return XF||LG==='nhl'||LG==='khl'||LG==='liiga'||LG==='magnus';}
function tiLit(k){var o=TI[k]||(TI[k]={t:0}),z=TIZ[k];if(!z||o.w||o.fin||Date.now()-o.t<(o.ko?30000:z.e==='F'&&o.r?60000:20000))return;o.w=1;o.t=Date.now();
var fin=function(d){o.w=0;if(d&&d.same){o.ko=0;return;}if(d&&d.ok&&d.E){o.r=d;o.ko=0;o.fin=d.fin;}else{o.ko=1;if(d&&d.fin)o.fin=1;}tiPeint(k);};
jget('tirs.json?lg='+z.lg+'&id='+encodeURIComponent(z.id)+(o.r?'&v='+o.r.v:''),30000).then(fin,function(){fin();});}
function tiPeint(k){Array.prototype.forEach.call(document.querySelectorAll('[data-tiz]'),function(d){var q=d.getAttribute('data-tiz'),z=TIZ[q];if(z&&(!k||q===k))withLg(z.lg,function(){d.innerHTML=typo(tiIn(q));});});}
/* tant que la page du match est ouverte, et seulement la */
setInterval(function(){if(document.hidden)return;var d=document.querySelector('[data-tiz]');if(d)tiLit(d.getAttribute('data-tiz'));},5000);
/* E : les deux equipes, dans l'ordre de la page. e : L ou F. s : un match de series (prolongations de 20 min) */
function tiBloc(id,E,e,s){if(!tiOn()||e!=='L'&&e!=='F'||id==null||id==='')return '';var k=LG+'|'+id;TIZ[k]={lg:LG,id:String(id),E:E,e:e,s:s};tiLit(k);return '<h2>Les tirs</h2><div class="ti-b" data-tiz="'+esc(k)+'">'+tiIn(k)+'</div>';}
function tiPer(n,s){return XF?(n<3?(n===1?'1re':'2e')+' mi-temps':(n===3?'1re':'2e')+' prolongation'):s&&n>4?(n-3)+'e prolongation':vPer(n,s)||'Période '+n;}
function tiNb(n){return n?n+' tir'+(n>1?'s':''):'Aucun tir';}
function tiCad(c){return c?c+' cadré'+(c>1?'s':''):'';}
/* « 2 Caufield », « 2 Suzuki », puis « 1 tir : Evans, Dach » */
function tiJs(L){var at=function(x){return ' data-pid="'+esc(String(x[0]))+'"'+(XF?' data-plg="'+esc(LG)+'"':'');},G=L.filter(function(x){return x[2]>1;}),U=L.filter(function(x){return x[2]===1;});
return (G.length?'<div class="ti-l">'+G.map(function(x){return '<button class="ti-j'+(x[2]>2?' f':'')+'"'+at(x)+'><b>'+x[2]+'</b><span>'+esc(x[1])+(x[3]?'<small>'+tiCad(x[3])+'</small>':'')+'</span></button>';}).join('')+'</div>':'')+
(U.length?'<p class="ti-u"><b>1 tir'+(U.length>1?' chacun':'')+'&nbsp;:</b> '+U.map(function(x,i){return '<button'+at(x)+'>'+esc(x[1])+(x[3]?' <small>(cadré)</small>':'')+(i<U.length-1?',':'')+'</button>';}).join(' ')+'</p>':'');}
function tiIn(k){var z=TIZ[k],o=TI[k]||{},r=o.r,h='';if(!r)return o.ko?'<p class="mg">'+(z.e==='L'?'Les tirs ne sont pas encore donnés pour ce match.':'Les tirs ne sont pas donnés pour ce match.')+'</p>':'<p class="mg ld">Chargement des tirs…</p>';
var M={},lim=0,vif=z.e==='L'&&!r.fin,der=0,det=r.E.some(function(x){return x.P.some(function(p){return p[3]&&p[3].length;});}),av=r.E.some(function(x){return x.P.length;}),n,c;
r.E.forEach(function(x,i){x.P.forEach(function(p){(M[p[0]]=M[p[0]]||[])[i]=p;if(p[0]>lim)lim=p[0];if(p[1]&&p[0]>der)der=p[0];});});if(av)lim=Math.max(lim,vif?r.per:XF?2:3);
/* au depart : la periode en cours pendant le match, tout le match ensuite */
c=det?TIV[k]||(vif&&der?String(der):'m'):'m';if(c!=='m'&&+c>lim)c='m';
var court=function(n){return XF?(n<3?(n===1?'1re':'2e')+(lim<3?' mi-temps':''):'Prol. '+(n-2)):n<4?(n===1?'1re':n+'e'):'Prol.'+(z.s&&lim>4?' '+(n-3):'');},nb=function(n){return r.E.map(function(x,i){return n==='m'?x.n:((M[n]||[])[i]||[0,0])[1];}).join(lim>3?'-':' - ');};
h+='<p class="x-sub">'+(XF?'« Cadré » : le tir allait dans le but.':'Les tirs au but, comme le compte officiel.')+'</p>';
if(av){var T=[];for(n=1;n<=lim;n++)T.push([String(n),court(n)]);T.push(['m','Match']);h+='<div class="mseg ti-s'+(det?'':' ti-x')+(lim>3?' ti-5':'')+'">'+T.map(function(t){var s=t[1]+'<small>'+nb(t[0])+'</small>';return det?'<button data-tiv="'+t[0]+'" class="'+(t[0]===c?'on':'')+'" aria-pressed="'+(t[0]===c)+'">'+s+'</button>':'<span>'+s+'</span>';}).join('')+'</div>';}
h+='<p class="ti-t"><b>'+(c==='m'?'Sur tout le match':tiPer(+c,z.s))+'</b>'+(vif&&(c==='m'||+c===r.per)?(c!=='m'&&r.pa?'<i class="f">terminée</i>':'<i>en cours</i>'):'')+'</p>';if(!det&&av)h+='<p class="mg ti-k">La KHL ne dit pas qui a tiré à chaque période, seulement le total de chaque joueur.</p>';
return h+'<div class="card ti-c">'+r.E.map(function(x,i){var p=(M[c]||[])[i]||[0,0,0,[]],n=c==='m'?x.n:p[1],q=c==='m'?x.c:XF?p[2]:null,L=c==='m'?x.J:(p[3]||[]).map(function(y){var j=x.J[y[0]];return [j[0],j[1],y[1],y[2]];});
return '<div class="ti-q"><div class="ti-h">'+vCar(z.E[i])+'<b>'+esc(vCourt(z.E[i]))+'</b><span><b>'+n+'</b><small>tir'+(n>1?'s':'')+(q!=null?'<br>'+(q?tiCad(q):'0 cadré'):'')+'</small></span></div>'+tiJs(L)+'</div>';}).join('')+'</div>';}
/* la fiche rapide d'un joueur, pendant ou apres le match : « 3 tirs : 2 en 1re periode, 1 en 2e periode » */
function tiJou(mid,id){var k=LG+'|'+mid,z=TIZ[k],r=(TI[k]||{}).r,h='';if(!r||!z)return '';r.E.forEach(function(x){x.J.forEach(function(j,i){if(String(j[0])!==String(id))return;var D=[];x.P.forEach(function(p){(p[3]||[]).forEach(function(q){if(q[0]===i)D.push(q[1]+' en '+tiPer(p[0],z.s));});});
h='<p><b>'+tiNb(j[2])+'</b>'+(j[3]?', dont '+tiCad(j[3]):'')+(D.length?' : '+D.join(', '):'')+'.</p>';});});return h;}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-tiv]');if(!b)return;var k=b.closest('[data-tiz]').getAttribute('data-tiz');TIV[k]=b.getAttribute('data-tiv');tiPeint(k);e.stopPropagation();e.preventDefault();},true);
'''

CSS = r'''
/* ---------- les tirs du match ---------- */
.ti-b .x-sub{margin:0 0 12px}.mseg.ti-s{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:7px;margin:0}.mseg.ti-s>*{display:block;width:auto;min-width:0;padding:8px 2px 9px;font-size:16px;line-height:1.15;text-align:center;white-space:nowrap}.ti-s small{display:block;margin-top:2px;font-size:18px;font-weight:800;font-variant-numeric:tabular-nums}
.mseg.ti-5{gap:5px}.ti-5 small{font-size:16px;letter-spacing:-.4px}.ti-t i.f{background:#56627a}.ti-x span{border-radius:14px;background:var(--panel);font-weight:600}.ti-t{display:flex;align-items:center;gap:9px;margin:15px 0 9px;font-size:19px}.ti-t i{padding:2px 10px;border-radius:99px;background:#d92d3a;color:#fff;font-size:16px;font-style:normal;font-weight:700}.ti-k{margin:-3px 0 10px}
.ti-c{padding:4px 16px}.ti-q{padding:13px 0 14px}.ti-q+.ti-q{border-top:1px solid var(--line)}.ti-h{display:flex;align-items:center;gap:12px}.ti-h>b{flex:1;min-width:0;font:900 25px/1 var(--ft);overflow-wrap:anywhere}.ti-h>span{display:flex;align-items:center;gap:8px;flex:none}.ti-h>span b{font:900 40px/.9 var(--ft);font-variant-numeric:tabular-nums}.ti-h small{font-size:16px;line-height:1.1;color:var(--muted)}
.ti-l{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.ti-j{display:inline-flex;align-items:center;gap:8px;min-height:44px;max-width:100%;padding:4px 13px 4px 5px;border:0;border-radius:99px;background:var(--panel2);color:var(--fg);font:inherit;font-size:17px;font-weight:600;line-height:1.12;text-align:left;cursor:pointer}
.ti-j>b{display:grid;place-items:center;flex:none;min-width:34px;height:34px;padding:0 6px;border-radius:99px;background:#fff;font:900 21px/1 var(--ft);font-variant-numeric:tabular-nums}.ti-j.f>b{background:#0a5c34;color:#fff}.ti-j span{min-width:0;overflow-wrap:anywhere}.ti-j small{display:block;margin-top:1px;font-size:16px;font-weight:500;color:var(--muted)}
.ti-u{margin:10px 0 0;font-size:17px;line-height:1.5}.ti-u button{display:inline-block;padding:3px 0;line-height:1.35;border:0;background:none;color:var(--fg);font:inherit;text-align:left;cursor:pointer}.ti-u small{font-size:16px;color:var(--muted)}
'''
