import http.server, socketserver, requests, reseau, math, json, time, sys, os, threading, re
import hashlib, hmac, secrets, random, urllib.parse, gzip, base64, html as _html
try: _ICI = os.path.dirname(os.path.abspath(__file__))
except NameError: _ICI = os.getcwd()
sys.path.insert(0, _ICI or ".")
try: sys.stdout.reconfigure(line_buffering=True)      # le journal est lisible tout de suite
except Exception: pass
try:
    import menage; menage.regler()      # memoire du serveur rendue apres chaque grosse lecture (fichier menage.py ; a regler avant de lancer les fils)
except Exception: menage = None
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
try:
    from zoneinfo import ZoneInfo
    FUSEAU = ZoneInfo("Europe/Paris")
except Exception:
    FUSEAU = timezone.utc
try:
    ET = ZoneInfo("America/New_York")
except Exception:
    ET = timezone.utc

def txt(v,d="?"):
    if isinstance(v,dict): return v.get("default",d)
    return d if v is None else v
def poisson(k,l):
    f=1
    for i in range(2,k+1): f*=i
    return (l**k)*math.exp(-l)/f
def proba(xd,xe):
    pd=0.0;pn=0.0
    for i in range(11):
        for j in range(11):
            p=poisson(i,xd)*poisson(j,xe)
            if i>j: pd+=p
            elif i==j: pn+=p
    return round((pd+pn/2)*100,1)
def gfactor(g):
    if not g: return 1.0
    a=g.get("arret",0)
    if not a or a<=0: return 1.0
    return max(0.7,min(1.3,(1-a)/0.100))
def _n(v):
    try: return float(v or 0)
    except Exception: return 0.0
def club_data(team):
    """Stats des joueurs + gardien + 5 derniers matchs d'une equipe NHL. res["ok"] dit si les joueurs ont bien ete lus."""
    res={"sk":[],"g":None,"last5":[],"ok":False}
    try:
        d=getj("https://api-web.nhle.com/v1/club-stats/"+team+"/now",tries=3,timeout=15)
        if gtype(d)==3 and d.get("season"):   # en series : % calcules sur toute la saison reguliere (plus fiable que 3 matchs)
            try:
                d2=getj("https://api-web.nhle.com/v1/club-stats/"+team+"/"+str(d.get("season"))+"/2",tries=2,timeout=15)
                if d2.get("skaters"): d=d2
            except Exception as e: print("stats saison reguliere KO",team,e)
        out=[]
        for s in d.get("skaters") or []:
            try:   # un joueur mal rempli ne doit pas faire disparaitre toute l'equipe
                gp=_n(s.get("gamesPlayed"))
                if gp<=0: continue
                g=_n(s.get("goals")); a=_n(s.get("assists")); pts=_n(s.get("points")) or g+a
                q_={"nom":(txt(s.get("firstName"),"")+" "+txt(s.get("lastName"),"")).strip(),"pts":pts,"pos":s.get("positionCode","") or "","but":round((1-math.exp(-(g/gp)))*100),"passe":round((1-math.exp(-(a/gp)))*100),"point":round((1-math.exp(-(pts/gp)))*100),"rg":g/gp,"ra":a/gp,"rp":pts/gp,"id":s.get("playerId") or s.get("id")}
                # donnees brutes pour le % final (tirs, supériorite numerique, temps de jeu) : absentes -> ignorees
                q_["_gp"]=gp; q_["_g"]=g; q_["_a"]=a
                sh_=_n(s.get("shots")); ppg_=_n(s.get("powerPlayGoals")); toi_=_n(_sv(s,"avgTimeOnIcePerGame","avgToi","timeOnIcePerGame"))
                if sh_>0: q_["_sh"]=sh_
                if s.get("powerPlayGoals") is not None: q_["_ppg"]=ppg_
                if toi_>0: q_["_toi"]=toi_ if toi_>100 else toi_*60.0   # en secondes (parfois donne en minutes)
                out.append(q_)
            except Exception:
                continue
        fwd=[p for p in out if p["pos"]!="D"]; dfn=[p for p in out if p["pos"]=="D"]
        fwd.sort(key=lambda z:z["pts"],reverse=True); dfn.sort(key=lambda z:z["pts"],reverse=True)
        tr=["1er trio","2e trio","3e trio","4e trio","-"]; pa=["1re paire","2e paire","3e paire","-"]
        sk=[]
        for i,p in enumerate(fwd[:12]): p["poste"]="Att, "+tr[min(i//3,4)]; sk.append(p)
        for i,p in enumerate(dfn[:6]): p["poste"]="Def, "+pa[min(i//2,3)]; sk.append(p)
        res["sk"]=sk; res["ok"]=bool(sk)
        res["sx"]=[{"nom":p["nom"],"id":p.get("id"),"pos":p.get("pos") or "","pts":p.get("pts"),"rg":p.get("rg"),"ra":p.get("ra"),"rp":p.get("rp"),"mj":int(p.get("_gp") or 0)}
                   for p in fwd[12:]+dfn[6:] if p.get("id") and p.get("rg") is not None]      # les autres : un % quand meme (affichage seulement)
        gl=None
        for go in d.get("goalies") or []:
            if gl is None or _n(go.get("gamesPlayed"))>_n(gl.get("gamesPlayed")): gl=go
        if gl is not None:
            res["g"]={"nom":(txt(gl.get("firstName"),"")+" "+txt(gl.get("lastName"),"")).strip(),"arret":gl.get("savePercentage") or gl.get("savePctg") or 0,"gaa":gl.get("goalsAgainstAverage") or gl.get("goalsAgainstAvg") or 0}
        gk=[]     # tous les gardiens (sert a deviner le titulaire du soir : % final NHL)
        for go in d.get("goalies") or []:
            try:
                gp=_n(go.get("gamesPlayed"))
                if gp<=0: continue
                gs_=_n(go.get("gamesStarted")) if go.get("gamesStarted") is not None else gp
                sa=_n(go.get("shotsAgainst")); svs=_n(go.get("saves")); pc=_n(go.get("savePercentage") or go.get("savePctg"))
                if pc>1: pc=pc/100.0
                if sa<=0 and 0.5<pc<1: sa=gp*27.0; svs=pc*sa      # tirs inconnus : estimation (27 tirs par match)
                elif sa>0 and svs<=0 and 0.5<pc<1: svs=pc*sa
                if sa<=0 or not (0<svs<=sa): continue
                gk.append({"id":go.get("playerId") or go.get("id"),"nom":(txt(go.get("firstName"),"")+" "+txt(go.get("lastName"),"")).strip(),"gp":int(gp),"gs":int(gs_),"sa":int(round(sa)),"sv":int(round(svs)),
                           "w":go.get("wins"),"l":go.get("losses"),"ot":go.get("overtimeLosses"),"ga":go.get("goalsAgainst"),"so":go.get("shutouts"),"toi":go.get("timeOnIce")})      # pour le tableau des gardiens
            except Exception:
                continue
        gk.sort(key=lambda z:(-z["gs"],-z["gp"])); res["gk"]=gk[:4]
    except Exception as e:
        print("stats equipe KO",team,type(e).__name__,str(e)[:120])
    try:
        sch=getj("https://api-web.nhle.com/v1/club-schedule-season/"+team+"/now",tries=2,timeout=15).get("games",[])
        fin=[g for g in sch if g.get("gameState") in ("OFF","FINAL") and officiel(g)]   # pas de pre-saison ni de match special
        fin.sort(key=lambda g:g.get("gameDate",""))
        for g in fin[-5:]:
            ht=g.get("homeTeam",{}) or {}; at=g.get("awayTeam",{}) or {}
            if txt(ht.get("abbrev"))==team:
                ts=ht.get("score",0); osc=at.get("score",0); opp=txt(at.get("abbrev"),"?")
            else:
                ts=at.get("score",0); osc=ht.get("score",0); opp=txt(ht.get("abbrev"),"?")
            res["last5"].append({"opp":opp,"ts":ts,"os":osc,"win":ts>osc,"gt":gtype(g),"d":(g.get("gameDate") or "")[:10]})
    except Exception:
        pass
    return res
UA={"User-Agent":"Mozilla/5.0 (compatible; NHL-Analyzer/1.0)","Accept":"application/json"}
NHL="https://api-web.nhle.com/v1"
ESPN="https://site.api.espn.com/apis/site/v2/sports/hockey/nhl"
NHL2ESPN={"LAK":"LA","NJD":"NJ","SJS":"SJ","TBL":"TB","UTA":"UTAH"}
ESPN2NHL={v:k for k,v in NHL2ESPN.items()}
def e2n(a):
    a=(a or "").upper(); return ESPN2NHL.get(a,a)
def getj(url,tries=2,timeout=12):
    err=None
    for i in range(tries):
        try:
            r=reseau.get(url,timeout=timeout,headers=UA)
            if r.status_code==200: return r.json()
            err=Exception("HTTP "+str(r.status_code)+" sur "+url)
            if r.status_code==404: break
        except Exception as e:
            err=e
        if i<tries-1: time.sleep(0.8*(i+1))
    raise err
def pname(v):
    if v is None: return ""
    if isinstance(v,str): return v
    if isinstance(v,dict):
        if "default" in v: return str(v.get("default") or "")
        nm=(pname(v.get("firstName"))+" "+pname(v.get("lastName"))).strip()
        return nm or pname(v.get("name"))
    return str(v)
# ---- type de match NHL : 1 = pre-saison, 2 = saison reguliere, 3 = series, autre = match special (All-Star, tournoi...) ----
TOURS={1:"1er tour",2:"2e tour",3:"Finale d'association",4:"Finale de la Coupe Stanley"}
TOURS_AB={"R1":1,"R2":2,"ECF":3,"WCF":3,"CF":3,"SCF":4}
def gtype(g):
    v=g.get("gameType") if isinstance(g,dict) else None
    if v is None and isinstance(g,dict): v=g.get("gameTypeId")
    try: return int(v) if v not in (None,"") else 2
    except Exception: return 2
def officiel(g): return gtype(g) in (2,3)
def gt_info(g):
    """Ce qu'on affiche sur la carte : rien pour la saison reguliere, sinon le type (et l'etat de la serie en series)."""
    t=gtype(g)
    if t==2: return {}
    if t==1: return {"gt":1,"gtl":"Pré-saison"}
    if t!=3: return {"gt":t,"gtl":"Match spécial"}
    out={"gt":3,"gtl":"Séries"}
    ss=g.get("seriesStatus") if isinstance(g.get("seriesStatus"),dict) else {}
    try: rd=int(ss.get("round") or 0)
    except Exception: rd=0
    rd=rd or TOURS_AB.get(str(ss.get("seriesAbbrev") or "").upper(),0)
    if rd in TOURS: out["gtl"]="Séries · "+TOURS[rd]
    try:
        n=int(ss.get("gameNumberOfSeries") or 0)
        if n: out["gtl"]+=" · match "+str(n)
    except Exception: pass
    try:
        a=pname(ss.get("topSeedTeamAbbrev")); b=pname(ss.get("bottomSeedTeamAbbrev"))
        wa=int(ss.get("topSeedWins") or 0); wb=int(ss.get("bottomSeedWins") or 0)
        if a and b and (wa or wb):
            out["gts"]=("Égalité %d-%d" % (wa,wb)) if wa==wb else ("%s mène %d-%d" % (a,wa,wb) if wa>wb else "%s mène %d-%d" % (b,wb,wa))
            if max(wa,wb)>=int(ss.get("neededToWin") or 4): out["gts"]=out["gts"].replace("mène","gagne la série")
    except Exception: pass
    return out
PEN_FR={"tripping":"croc-en-jambe","hooking":"accrochage","slashing":"coup de baton","roughing":"rudesse","holding":"retenue","interference":"obstruction","high-sticking":"baton eleve","high-sticking-double-minor":"baton eleve (double)","cross-checking":"double-echec","fighting":"bagarre","delay-of-game":"retard de jeu","delaying-game-puck-over-glass":"retard de jeu (rondelle hors jeu)","too-many-men-on-the-ice":"trop de joueurs","unsportsmanlike-conduct":"conduite antisportive","boarding":"mise en echec contre la bande","elbowing":"coup de coude","charging":"charge","holding-the-stick":"retenir le baton","misconduct":"inconduite","game-misconduct":"inconduite de match","embellishment":"embellissement","goaltender-interference":"obstruction sur le gardien","interference-on-goalkeeper":"obstruction sur le gardien","kneeing":"coup de genou","instigator":"instigateur","illegal-check-to-head":"coup a la tete","clipping":"coup bas"}
def pen_fr(k):
    k=(k or "").strip().lower()
    return PEN_FR.get(k,k.replace("-"," "))
def ddiff(a,b):
    try: return abs((datetime.fromisoformat(a[:10])-datetime.fromisoformat(b[:10])).days)
    except Exception: return 99
def safe(f,*a):
    try: f(*a)
    except Exception as e: print("detail KO:",f.__name__,e)
def espn_date(iso):
    try:
        d=datetime.fromisoformat((iso or "").replace("Z","+00:00"))
        if d.tzinfo is None: d=d.replace(tzinfo=timezone.utc)
        return d.astimezone(ET).strftime("%Y-%m-%d")
    except Exception:
        return (iso or "")[:10]
def escore(c):
    v=c.get("score")
    if isinstance(v,dict): v=v.get("value") if v.get("value") is not None else v.get("displayValue")
    try: return int(float(v))
    except Exception: return 0
# couche 1 : calendrier NHL -> scores et V/D (1 seul appel, le plus fiable)
def nhl_base(team):
    sch=getj(NHL+"/club-schedule-season/"+team+"/now").get("games",[]) or []
    fin=[g for g in sch if g.get("gameState") in ("OFF","FINAL")]
    fin=[g for g in fin if officiel(g)] or [g for g in fin if gtype(g)==1]   # jamais de match special ; pre-saison seulement en tout debut
    fin.sort(key=lambda g:(g.get("gameDate",""),g.get("startTimeUTC","")))
    out=[]
    for g in fin[-10:]:
        ht=g.get("homeTeam") or {}; at=g.get("awayTeam") or {}
        home=(pname(ht.get("abbrev"))==team)
        me,op=(ht,at) if home else (at,ht)
        tS=me.get("score",0) or 0; oS=op.get("score",0) or 0
        lpt=((g.get("gameOutcome") or {}).get("lastPeriodType") or "")
        out.append({"id":g.get("id"),"eid":None,"date":(g.get("gameDate") or "")[:10],"opp":pname(op.get("abbrev")) or "?","home":home,"tS":tS,"oS":oS,"win":tS>oS,"fin":lpt if lpt in ("OT","SO") else "","goals":[],"pens":[],"shots":None,"pp":None,"det":False,"dsrc":"","gt":gtype(g)})
    return out
# couche 2 : feuille de match NHL -> buts, passes, penalites, tirs, avantages num.
def nhl_enrich(g,team):
    if not g.get("id"): return
    L=getj(NHL+"/gamecenter/"+str(g["id"])+"/landing")
    sm=L.get("summary")
    if not isinstance(sm,dict): return
    goals=[]
    for per in sm.get("scoring") or []:
        pn=(per.get("periodDescriptor") or {}).get("number","")
        for x in per.get("goals") or []:
            nm=pname(x.get("name")) or pname({"firstName":x.get("firstName"),"lastName":x.get("lastName")})
            asl=[]
            for a in x.get("assists") or []:
                an=pname(a.get("name")) or pname({"firstName":a.get("firstName"),"lastName":a.get("lastName")})
                if an: asl.append(an)
            goals.append({"eq":pname(x.get("teamAbbrev")),"j":nm or "?","a":asl,"per":pn,"t":x.get("timeInPeriod",""),"str":(x.get("strength") or "").lower()})
    if (g["tS"]+g["oS"])>0 and not goals and g["fin"]!="SO": return
    pens=[]
    for per in sm.get("penalties") or []:
        pn=(per.get("periodDescriptor") or {}).get("number","")
        for p in per.get("penalties") or []:
            who=pname(p.get("committedByPlayer")) or pname(p.get("servedBy"))
            pens.append({"eq":pname(p.get("teamAbbrev")),"j":who or "Equipe","type":pen_fr(p.get("descKey") or p.get("type")),"min":p.get("duration",""),"per":pn,"t":p.get("timeInPeriod","")})
    ht=L.get("homeTeam") or {}; at=L.get("awayTeam") or {}
    me,op=(ht,at) if g["home"] else (at,ht)
    if me.get("sog") is not None: g["shots"]={"t":me.get("sog"),"o":op.get("sog")}
    ppc=None
    for st in sm.get("teamGameStats") or []:
        cat=st.get("category","")
        mv=st.get("homeValue") if g["home"] else st.get("awayValue")
        ov=st.get("awayValue") if g["home"] else st.get("homeValue")
        if cat=="sog" and g["shots"] is None: g["shots"]={"t":mv,"o":ov}
        if cat=="powerPlay" and mv not in (None,""): ppc=str(mv)
    g["pp"]={"t":len([x for x in goals if x["str"]=="pp" and x["eq"]==team]),"o":len([x for x in goals if x["str"]=="pp" and x["eq"]==g["opp"]]),"c":ppc}
    g["goals"]=goals; g["pens"]=pens; g["det"]=True; g["dsrc"]="NHL"
# couche 3 : ESPN, la source de secours
def espn_events(team):
    d=getj(ESPN+"/teams/"+NHL2ESPN.get(team,team).lower()+"/schedule")
    out=[]
    for ev in d.get("events") or []:
        comp=(ev.get("competitions") or [{}])[0] or {}
        st=((comp.get("status") or ev.get("status") or {}).get("type") or {})
        if not st.get("completed"): continue
        try: est=int(((ev.get("seasonType") or {}).get("type")) or 2)
        except Exception: est=2
        if est not in (2,3): continue
        me=None; op=None
        for c in comp.get("competitors") or []:
            if e2n((c.get("team") or {}).get("abbreviation"))==team: me=c
            else: op=c
        if not me or not op: continue
        tS=escore(me); oS=escore(op)
        lab=((st.get("shortDetail") or "")+" "+(st.get("detail") or "")).upper()
        w=me.get("winner")
        out.append({"id":None,"eid":str(ev.get("id") or comp.get("id") or ""),"date":espn_date(ev.get("date") or comp.get("date")),"opp":e2n((op.get("team") or {}).get("abbreviation")) or "?","home":me.get("homeAway")=="home","tS":tS,"oS":oS,"win":bool(w) if w is not None else tS>oS,"fin":"SO" if "SO" in lab else ("OT" if "OT" in lab else ""),"goals":[],"pens":[],"shots":None,"pp":None,"det":False,"dsrc":"","gt":est})
    out.sort(key=lambda e:e["date"])
    return out
GOALRE=re.compile(r"\s*\(\d+\)")
def espn_enrich(g,team):
    if not g.get("eid"): return
    S=getj(ESPN+"/summary?event="+g["eid"])
    idab={}
    hdr=((S.get("header") or {}).get("competitions") or [{}])[0] or {}
    for c in hdr.get("competitors") or []:
        t=c.get("team") or {}
        idab[str(t.get("id") or c.get("id"))]=e2n(t.get("abbreviation"))
    bx=(S.get("boxscore") or {}).get("teams") or []
    for t in bx:
        tt=t.get("team") or {}
        if tt.get("id") is not None: idab.setdefault(str(tt.get("id")),e2n(tt.get("abbreviation")))
    def tab(p):
        t=p.get("team") or {}
        return e2n(t.get("abbreviation")) or idab.get(str(t.get("id")),"")
    stats={}
    for t in bx:
        m={}
        for x in t.get("statistics") or []:
            v=x.get("displayValue") if x.get("displayValue") is not None else x.get("value")
            for k in (x.get("name"),x.get("label"),x.get("abbreviation")):
                if k: m[k.lower()]=v
        stats[e2n((t.get("team") or {}).get("abbreviation"))]=m
    def pick(m,keys):
        for k in keys:
            if m.get(k) not in (None,""): return m.get(k)
        return None
    ms=stats.get(team,{}); mo=stats.get(g["opp"],{})
    sk=["shotstotal","shots","shotsongoal","sog"]
    if pick(ms,sk) is not None: g["shots"]={"t":pick(ms,sk),"o":pick(mo,sk)}
    plays=S.get("plays") or []
    sp=S.get("scoringPlays") or [p for p in plays if p.get("scoringPlay")]
    goals=[]
    for p in sp:
        tx=p.get("text") or ""
        parts=[(x.get("athlete") or {}).get("displayName") for x in (p.get("participants") or [])]
        parts=[x for x in parts if x]
        if parts:
            sc=parts[0]; asl=parts[1:]
        else:
            sc=GOALRE.split(tx,1)[0].strip(); asl=[]
            mm=re.search(r"assists?:\s*(.*)$",tx,re.I)
            if mm:
                for a in mm.group(1).split(","):
                    a=GOALRE.sub("",a).strip()
                    if a and "unassisted" not in a.lower(): asl.append(a)
        blob=(tx+" "+json.dumps(p.get("strength") or "")+" "+json.dumps(p.get("type") or "")).lower()
        goals.append({"eq":tab(p),"j":sc or "?","a":asl,"per":(p.get("period") or {}).get("number",""),"t":(p.get("clock") or {}).get("displayValue",""),"str":"pp" if ("power play" in blob or "powerplay" in blob or "ppg" in blob) else ""})
    pens=[]
    for p in plays:
        if "penalty" not in (((p.get("type") or {}).get("text")) or "").lower(): continue
        tx=p.get("text") or ""
        parts=[(x.get("athlete") or {}).get("displayName") for x in (p.get("participants") or [])]
        who=next((x for x in parts if x),"")
        mm=re.search(r"(\d+)\s*min",tx,re.I)
        desc=tx.replace(who,"",1).strip(" ,.-") if who else tx
        inf=re.split(r"\s+against\s+|\s*\(",desc,maxsplit=1,flags=re.I)[0].strip(" ,.-")
        desc=PEN_FR.get(inf.lower().replace(" ","-")) or inf or desc
        pens.append({"eq":tab(p),"j":who,"type":desc[:60],"min":mm.group(1) if mm else "","per":(p.get("period") or {}).get("number",""),"t":(p.get("clock") or {}).get("displayValue","")})
    goals.sort(key=lambda x:int(x["per"]) if str(x["per"]).isdigit() else 9)
    if (g["tS"]+g["oS"])>0 and not goals and g["fin"]!="SO": return
    ppg=pick(ms,["powerplaygoals","ppg"]); ppo=pick(ms,["powerplayopportunities","ppo"])
    g["pp"]={"t":ppg if ppg is not None else len([x for x in goals if x["str"]=="pp" and x["eq"]==team]),"o":len([x for x in goals if x["str"]=="pp" and x["eq"]==g["opp"]]),"c":(str(ppg)+"/"+str(ppo)) if (ppg is not None and ppo is not None) else None}
    g["goals"]=goals; g["pens"]=pens; g["det"]=True; g["dsrc"]="ESPN"
def team_detail(team):
    games=[]; ev=None
    try: games=nhl_base(team)
    except Exception as e: print("calendrier NHL KO",team,e)
    if not games:
        try:
            ev=espn_events(team); games=ev[-10:]
        except Exception as e: print("calendrier ESPN KO",team,e)
    if not games: return None
    nhl=[g for g in games if g.get("id")]
    if nhl:
        with ThreadPoolExecutor(max_workers=4) as exe:
            list(exe.map(lambda g: safe(nhl_enrich,g,team), nhl))
    miss=[g for g in games if not g["det"]]
    if miss:
        try:
            if ev is None: ev=espn_events(team)
            for g in miss:
                if g.get("eid"): continue
                for e in ev:
                    if e["opp"]==g["opp"] and e["home"]==g["home"] and ddiff(e["date"],g["date"])<=1:
                        g["eid"]=e["eid"]; break
            todo=[g for g in miss if g.get("eid")]
            if todo:
                with ThreadPoolExecutor(max_workers=4) as exe:
                    list(exe.map(lambda g: safe(espn_enrich,g,team), todo))
        except Exception as e:
            print("secours ESPN KO",team,e)
    games.sort(key=lambda r:r.get("date",""),reverse=True)
    return games
_td={}; _tdl={}; _tdg=threading.Lock()
def team_detail_cached(team):
    c=_td.get(team)
    if c and time.time()-c[0]<c[2]: return c[1]
    with _tdg:
        lk=_tdl.setdefault(team,threading.Lock())
    with lk:
        c=_td.get(team)
        if c and time.time()-c[0]<c[2]: return c[1]
        d=team_detail(team)
        if d is None:
            return c[1] if c else None
        _td[team]=(time.time(),d,600 if all(g["det"] for g in d) else 90)
        return d
ALL_TEAMS=["ANA","BOS","BUF","CGY","CAR","CHI","COL","CBJ","DAL","DET","EDM","FLA","LAK","MIN","MTL","NSH","NJD","NYI","NYR","OTT","PHI","PIT","SJS","SEA","STL","TBL","TOR","UTA","VAN","VGK","WSH","WPG"]
# effectif actuel d'une equipe = uniquement les joueurs en NHL en ce moment
def roster(team):
    d=getj(NHL+"/roster/"+team+"/current")
    out=[]
    for grp,dp in (("forwards","C"),("defensemen","D"),("goalies","G")):
        for x in d.get(grp) or []:
            if not x.get("id"): continue
            out.append({"id":x.get("id"),"n":(pname(x.get("firstName"))+" "+pname(x.get("lastName"))).strip(),"t":team,"p":x.get("positionCode") or dp,"no":x.get("sweaterNumber"),"ph":x.get("headshot") or "","c":x.get("birthCountry") or "","b":x.get("birthDate") or ""})
    return out
# Un joueur blesse pour longtemps (ou suspendu) sort de l'effectif actif : sans cette liste, la recherche ne le trouve plus. Il vient des stats de son equipe (5 matchs ou plus cette saison).
_hors={}
def hors_de(team,ici):
    d=getj("https://api-web.nhle.com/v1/club-stats/"+team+"/now"); out=[]; vu={x["id"] for x in ici}
    for grp,dp in (("skaters","C"),("goalies","G")):
        for x in d.get(grp) or []:
            i=x.get("playerId")
            if i and i not in vu and _n(x.get("gamesPlayed"))>=(5 if dp!="G" else 3): out.append({"id":i,"n":(pname(x.get("firstName"))+" "+pname(x.get("lastName"))).strip(),"t":team,"p":x.get("positionCode") or dp,"no":None,"ph":x.get("headshot") or "","c":"","b":"","h":1})
    return out
def hors_effectif():
    """Les joueurs qui ont joue cette saison mais ne sont dans aucun effectif actif en ce moment (un joueur echange est deja dans sa nouvelle equipe)."""
    vu={x["id"] for v in list(_ros.values()) for x in v[1]}; out=[]
    for L in list(_hors.values()):
        for x in L:
            if x["id"] not in vu: vu.add(x["id"]); out.append(x)
    return out
_ros={}; _lk_ros=threading.Lock()
def players_index():
    eqk=list((((_cache.get("d") or {}).get("eq")) or {}).keys())
    teams=sorted(set(eqk)) if len(eqk)>=30 else ALL_TEAMS
    def stale(t): return t not in _ros or time.time()-_ros[t][0]>_ros[t][2]
    if any(stale(t) for t in teams):
        with _lk_ros:
            todo=[t for t in teams if stale(t)]
            if todo:
                def one(t):
                    try:
                        r=roster(t)
                        try: _hors[t]=hors_de(t,r)
                        except Exception as e: print("hors effectif KO",t,type(e).__name__)
                        return r
                    except Exception as e:
                        print("effectif KO",t,e); return None
                with ThreadPoolExecutor(max_workers=6) as exe:
                    res=list(exe.map(one,todo))
                for t,r in zip(todo,res):
                    if r: _ros[t]=(time.time(),r,6*3600)
                    else: _ros[t]=(time.time(),_ros[t][1] if t in _ros else [],90)
    out=[]; ok=0
    for t in teams:
        if t in _ros and _ros[t][1]:
            out.extend(_ros[t][1]); ok+=1
    return out,ok,len(teams)
SK_KEYS=["gamesPlayed","goals","assists","points","plusMinus","pim","shots","powerPlayGoals","gameWinningGoals"]
GK_KEYS=["gamesPlayed","wins","losses","otLosses","goalsAgainstAvg","savePctg","shutouts"]
def player_detail(pid):
    L=getj(NHL+"/player/"+pid+"/landing")
    if not isinstance(L,dict) or not (L.get("playerId") or L.get("firstName")): return None
    pos=L.get("position") or ""
    gl=None
    try:
        gl=getj(NHL+"/player/"+pid+"/game-log/now").get("gameLog")
    except Exception as e:
        print("journal de matchs KO",pid,e)
    src="log"
    if not gl:
        gl=L.get("last5Games") or []; src="last5" if gl else ""
    gl=sorted([x for x in gl if isinstance(x,dict)],key=lambda x:x.get("gameDate",""),reverse=True)[:10]
    last=[{"d":x.get("gameDate",""),"o":pname(x.get("opponentAbbrev")),"h":x.get("homeRoadFlag")=="H","g":x.get("goals"),"a":x.get("assists"),"p":x.get("points"),"pm":x.get("plusMinus"),"s":x.get("shots"),"toi":x.get("toi") or "","dec":x.get("decision") or "","sa":x.get("shotsAgainst"),"ga":x.get("goalsAgainst"),"sv":x.get("savePctg")} for x in gl]
    keys=GK_KEYS if pos=="G" else SK_KEYS
    def stat(d):
        return {k:d.get(k) for k in keys} if isinstance(d,dict) and d else None
    fs=L.get("featuredStats") or {}
    cur=(fs.get("regularSeason") or {}).get("subSeason")
    car=((L.get("careerTotals") or {}).get("regularSeason")) or ((fs.get("regularSeason") or {}).get("career"))
    hist=[]
    for x in L.get("seasonTotals") or []:
        if x.get("gameTypeId")!=2: continue
        hist.append({"s":x.get("season"),"lg":x.get("leagueAbbrev") or "","tm":pname(x.get("teamName")) or pname(x.get("teamCommonName")),"gp":x.get("gamesPlayed"),"g":x.get("goals"),"a":x.get("assists"),"p":x.get("points"),"w":x.get("wins"),"gaa":x.get("goalsAgainstAvg"),"sv":x.get("savePctg")})
    dr=L.get("draftDetails") or {}
    return {"id":pid,"n":(pname(L.get("firstName"))+" "+pname(L.get("lastName"))).strip(),"t":pname(L.get("currentTeamAbbrev")),"tn":pname(L.get("fullTeamName")) or pname(L.get("teamCommonName")),"logo":L.get("teamLogo") or "","no":L.get("sweaterNumber"),"pos":pos,"ph":L.get("headshot") or "","cm":L.get("heightInCentimeters"),"kg":L.get("weightInKilograms"),"bd":L.get("birthDate") or "","city":pname(L.get("birthCity")),"prov":pname(L.get("birthStateProvince")),"c":L.get("birthCountry") or "","sh":L.get("shootsCatches") or "","draft":{"y":dr.get("year"),"t":pname(dr.get("teamAbbrev")),"r":dr.get("round"),"o":dr.get("overallPick")} if dr.get("year") else None,"cur":stat(cur),"car":stat(car),"hist":hist,"last":last,"lsrc":src}
_pl={}; _pll={}; _plg=threading.Lock()
def player_cached(pid):
    c=_pl.get(pid)
    if c and time.time()-c[0]<1800: return c[1]
    with _plg:
        lk=_pll.setdefault(pid,threading.Lock())
    with lk:
        c=_pl.get(pid)
        if c and time.time()-c[0]<1800: return c[1]
        try: d=player_detail(pid)
        except Exception as e:
            print("fiche joueur KO",pid,e); d=None
        if d is None: return c[1] if c else None
        _pl[pid]=(time.time(),d)
        if len(_pl)>400:
            try:
                for k,_v in sorted(list(_pl.items()),key=lambda kv:kv[1][0])[:100]: _pl.pop(k,None)
            except Exception: pass
        return d
# ---- face-a-face : un joueur contre l'adversaire du soir (saison en cours + 3 precedentes, saison et series) ----
DUEL_SAISONS=4
_GL_KEYS=("gameId","gameDate","opponentAbbrev","homeRoadFlag","teamAbbrev","toi","goals","assists","points","shots","plusMinus","powerPlayGoals","gameWinningGoals","decision","shotsAgainst","goalsAgainst","savePctg","shutouts","gamesStarted")
_glc={}; _scc={}; _duc={}; _dul={}; _dug=threading.Lock(); _du_sem=threading.Semaphore(3)
def _purge(store,n=600,k=150):
    if len(store)>n:
        try:
            for kk,_v in sorted(list(store.items()),key=lambda kv:kv[1][0])[:k]: store.pop(kk,None)
        except Exception: pass
def _glog(pid,season,gt):
    """Journal de matchs d'un joueur pour une saison et un type (2 = saison, 3 = series). Garde 1 h (saison en cours) ou 7 jours."""
    k=(pid,season,gt); ttl=3600 if season==_saison_nhl() else 7*86400
    c=_glc.get(k)
    if c and time.time()-c[0]<c[2]: return c[1]
    try:
        j=getj(NHL+"/player/"+pid+"/game-log/"+season+"/"+str(gt),tries=2,timeout=12)
        j=j if isinstance(j,dict) else {}
        v=([{k_:x.get(k_) for k_ in _GL_KEYS if x.get(k_) is not None} for x in (j.get("gameLog") or []) if isinstance(x,dict)],j.get("playerStatsSeasons") if isinstance(j.get("playerStatsSeasons"),list) else None)
        _glc[k]=(time.time(),v,ttl)
    except Exception as e:
        v=([],None); _glc[k]=(time.time(),v,ttl if "HTTP 404" in str(e) else 300)
        if "HTTP 404" not in str(e): print("journal saison KO",pid,season,gt,e)
    _purge(_glc,700,180)
    return v
def _sched_scores(team,season):
    """Scores des matchs termines d'une equipe pour une saison : {id ou 'd:date': {h,a,hs,as,lpt,d,gt}}."""
    k=(team,season); ttl=1800 if season==_saison_nhl() else 7*86400
    c=_scc.get(k)
    if c and time.time()-c[0]<c[2]: return c[1]
    out={}; ok=True
    try:
        G=(getj(NHL+"/club-schedule-season/"+team+"/"+season,tries=2,timeout=15) or {}).get("games") or []
        for g in G:
            if not isinstance(g,dict) or g.get("gameState") not in ("OFF","FINAL"): continue
            ht=g.get("homeTeam") or {}; at=g.get("awayTeam") or {}
            if ht.get("score") is None or at.get("score") is None: continue
            rec={"h":txt(ht.get("abbrev"),""),"a":txt(at.get("abbrev"),""),"hs":ht.get("score"),"as":at.get("score"),
                 "lpt":(g.get("gameOutcome") or {}).get("lastPeriodType") or "","d":(g.get("gameDate") or "")[:10],"gt":gtype(g)}
            if g.get("id"): out[str(g.get("id"))]=rec
            if rec["d"]: out.setdefault("d:"+rec["d"],rec)
    except Exception as e:
        ok=False; print("calendrier saison KO",team,season,e)
    _scc[k]=(time.time(),out,ttl if ok else 300)
    _purge(_scc,160,50)
    return out
def _toi_s(v):
    try:
        m,s=str(v).split(":")[:2]; return int(m)*60+int(s)
    except Exception: return 0
def _i(v):
    try: return int(v or 0)
    except Exception:
        try: return int(float(v))
        except Exception: return 0
def duel(pid,opp):
    P=player_cached(pid)
    if not P: return None
    G_=P.get("pos")=="G"; cur=_saison_nhl()
    L0,ps=_glog(pid,cur,2)
    todo=[]
    if ps:
        for x in ps:
            try: s_=str(int(x.get("season")))
            except Exception: continue
            for t_ in (x.get("gameTypes") or [2]):
                if t_ in (2,3): todo.append((s_,int(t_)))
    else:
        ss={cur}
        for h in P.get("hist") or []:
            if h.get("lg")=="NHL" and h.get("s"): ss.add(str(h.get("s")))
        todo=[(s_,t_) for s_ in ss for t_ in (2,3)]
    seas=sorted({s_ for s_,_t in todo if s_<=cur},reverse=True)[:DUEL_SAISONS]
    todo=[x for x in todo if x[0] in seas and x!=(cur,2)]
    res={(cur,2):(L0,ps)}
    if todo:
        with ThreadPoolExecutor(max_workers=4) as exe:
            for k,v in zip(todo,exe.map(lambda st:_glog(pid,st[0],st[1]),todo)): res[k]=v
    rows=[]
    for (s_,t_),(L,_ps) in res.items():
        for x in L:
            if pname(x.get("opponentAbbrev")).upper()!=opp: continue
            rows.append((s_,t_,x))
    seen={s_ for s_,_t,_x in rows}
    SC={}
    if seen:
        with ThreadPoolExecutor(max_workers=4) as exe:
            for s_,v in zip(sorted(seen),exe.map(lambda s_:_sched_scores(opp,s_),sorted(seen))): SC[s_]=v
    M=[]
    for s_,t_,x in rows:
        d=(x.get("gameDate") or "")[:10]; sc=SC.get(s_) or {}
        rec=sc.get(str(x.get("gameId") or "")) or sc.get("d:"+d)
        home=x.get("homeRoadFlag")=="H"; tm=pname(x.get("teamAbbrev")); rs=""; sco=""; lpt=""
        if rec and rec.get("hs") is not None and rec.get("as") is not None:
            if rec["h"]==opp: home=False; ms,os_=_i(rec["as"]),_i(rec["hs"]); tm=tm or rec["a"]
            else: home=True; ms,os_=_i(rec["hs"]),_i(rec["as"]); tm=tm or rec["h"]
            lpt=rec.get("lpt") or ""
            rs="V" if ms>os_ else ("DP" if lpt in ("OT","SO") else "D"); sco="%d-%d"%(ms,os_)
        m={"d":d,"s":int(s_) if s_.isdigit() else s_,"gt":t_,"h":home,"tm":tm,"res":rs,"sc":sco,"lpt":lpt,"toi":x.get("toi") or ""}
        if G_:
            sa=_i(x.get("shotsAgainst")); ga=_i(x.get("goalsAgainst")); dec=x.get("decision") or ""
            if not rs and dec in ("W","L","O"): m["res"]={"W":"V","L":"D","O":"DP"}[dec]
            st=x.get("gamesStarted")
            m.update({"sa":sa,"ga":ga,"sv":max(0,sa-ga),"dec":dec,"so":_i(x.get("shutouts")),"st":_i(st) if st is not None else (1 if _toi_s(x.get("toi"))>=1800 else 0)})
        else:
            m.update({"g":_i(x.get("goals")),"a":_i(x.get("assists")),"p":_i(x.get("points")) if x.get("points") is not None else _i(x.get("goals"))+_i(x.get("assists")),
                      "sh":_i(x.get("shots")),"pm":_i(x.get("plusMinus")),"ppg":_i(x.get("powerPlayGoals")),"gwg":_i(x.get("gameWinningGoals"))})
        M.append(m)
    M.sort(key=lambda m:m["d"],reverse=True)
    T={"gp":len(M),"w":sum(1 for m in M if m["res"]=="V"),"l":sum(1 for m in M if m["res"]=="D"),"otl":sum(1 for m in M if m["res"]=="DP"),"toi":sum(_toi_s(m["toi"]) for m in M)}
    if G_:
        D_=[m for m in M if m.get("dec") in ("W","L","O")]
        T.update({"dw":sum(1 for m in D_ if m["dec"]=="W"),"dl":sum(1 for m in D_ if m["dec"]=="L"),"dot":sum(1 for m in D_ if m["dec"]=="O"),"nd":len(D_),
                  "gs":sum(m["st"] for m in M),"sa":sum(m["sa"] for m in M),"ga":sum(m["ga"] for m in M),"so":sum(m["so"] for m in M)})
    else:
        for k_ in ("g","a","p","sh","ppg","gwg"): T[k_]=sum(m[k_] for m in M)
        T.update({"ng":sum(1 for m in M if m["g"]>0),"np":sum(1 for m in M if m["p"]>0),"n2":sum(1 for m in M if m["p"]>=2)})
    # reference pour comparer : cette saison (10 matchs ou +), sinon la carriere
    cs=P.get("cur") or {}; ca=P.get("car") or {}
    ref=None
    for lab,st in (("cette saison",cs),("en carrière",ca)):
        if _i(st.get("gamesPlayed"))>=10 or (lab=="en carrière" and _i(st.get("gamesPlayed"))>0):
            ref={"lab":lab,"gp":_i(st.get("gamesPlayed"))}
            if G_: ref.update({"svp":st.get("savePctg"),"gaa":st.get("goalsAgainstAvg"),"w":_i(st.get("wins"))})
            else: ref.update({"g":_i(st.get("goals")),"a":_i(st.get("assists")),"p":_i(st.get("points"))})
            break
    return {"ok":True,"p":{"id":pid,"n":P.get("n"),"pos":P.get("pos"),"ph":P.get("ph"),"t":P.get("t")},"opp":opp,"G":G_,
            "saisons":[int(s_) if s_.isdigit() else s_ for s_ in seas],"m":M[:24],"t":T,"ref":ref}
def duel_cached(pid,opp):
    k=(pid,opp); c=_duc.get(k)
    if c and time.time()-c[0]<1800: return c[1]
    with _dug:
        lk=_dul.setdefault(k,threading.Lock())
    with lk:
        c=_duc.get(k)
        if c and time.time()-c[0]<1800: return c[1]
        if not _du_sem.acquire(timeout=25): return c[1] if c else None
        try: d=duel(pid,opp)
        except Exception as e:
            print("face-a-face KO",pid,opp,e); d=None
        finally: _du_sem.release()
        if d is None: return c[1] if c else None
        _duc[k]=(time.time(),d); _purge(_duc,400,100)
        if len(_dul)>800:
            with _dug: _dul.clear()
        return d
# ---- donnees d'equipe gardees 10 min (partagees par "Matchs" et "A venir") ----
_clc={}; _clcl={}; _clcg=threading.Lock()
def _kv_get(k):
    try:
        r=DB.q("SELECT v,t FROM kv WHERE k=?",(k,),"one")
        return (json.loads(r[0]),int(r[1])) if r else None
    except Exception: return None
def _kv_set(k,v):
    try: DB.q("INSERT INTO kv(k,v,t) VALUES(?,?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v,t=excluded.t",(k,json.dumps(v,ensure_ascii=False),int(time.time())))
    except Exception as e: print("sauvegarde KO",k,e)
_clsave={}
def club_cached(team):
    """Bon resultat : garde 10 min (et une copie en base, utile au reveil du serveur).
    Echec : on reprend les derniers joueurs connus et on reessaie dans 1 min (au lieu de rester vide 10 min)."""
    c=_clc.get(team)
    if c and time.time()<c[0]: return c[1]
    with _clcg:
        lk=_clcl.setdefault(team,threading.Lock())
    with lk:
        c=_clc.get(team)
        if c and time.time()<c[0]: return c[1]
        r=club_data(team)
        if r.get("ok"):
            _clc[team]=(time.time()+600,r)
            if time.time()-_clsave.get(team,0)>1800:
                _clsave[team]=time.time(); _kv_set("club:"+team,{"sk":r["sk"],"g":r["g"],"last5":r["last5"],"gk":r.get("gk") or [],"sx":r.get("sx") or []})
            return r
        old=c[1] if c and c[1].get("sk") else None
        if old is None:
            kv=_kv_get("club:"+team)
            if kv and time.time()-kv[1]<4*86400: old=kv[0]
        if old:
            r=dict(r); r["sk"]=old.get("sk") or []; r["g"]=r.get("g") or old.get("g"); r["last5"]=r.get("last5") or old.get("last5") or []; r["gk"]=r.get("gk") or old.get("gk") or []; r["sx"]=r.get("sx") or old.get("sx") or []; r["vieux"]=True
            print("stats equipe",team,": derniers joueurs connus repris en attendant")
        _clc[team]=(time.time()+60,r)
        return r
MOYL=3.05  # buts par equipe et par match : repere quand une equipe a peu joue
def _rate(b,m,ref,poids):
    """Moyenne regressee : avec peu de matchs on reste proche de la reference."""
    try: m=float(m or 0); b=float(b or 0)
    except Exception: return ref
    if m<=0: return ref
    return (b+ref*poids)/(m+poids)
def ha(t,home):
    """Buts marques et encaisses par match, du cote ou se joue la rencontre.
    Un bilan a domicile ne porte que sur une demi-saison : on le ramene vers
    la moyenne globale de l'equipe pour ne pas surreagir."""
    f=t.get("bpm") or MOYL; c=t.get("bcm") or MOYL
    pr="h" if home else "a"
    gp=t.get(pr+"gp")
    if not gp: return f,c
    return _rate(t.get(pr+"gf"),gp,f,8.0),_rate(t.get(pr+"ga"),gp,c,8.0)
def repos(j):
    """Fraicheur -> (attaque, defense) selon les jours depuis le dernier match."""
    if j is None: return 1.0,1.0
    if j<=1: return 0.94,1.07   # deuxieme match en deux soirs
    if j==2: return 0.99,1.01
    return 1.0,1.0
def scores_probables(xd,xe,n=3):
    """Les scores les plus probables, tires de la meme grille que le pourcentage."""
    out=[]
    for i in range(9):
        pi=poisson(i,xd)
        for j in range(9): out.append((pi*poisson(j,xe),i,j))
    out.sort(key=lambda z:-z[0])
    return [{"d":i,"e":j,"p":round(pp*100,1)} for pp,i,j in out[:n]]
def repos_map(matchs):
    """matchs : [(jour AAAA-MM-JJ, dom, ext)] -> {(equipe,jour): jours de repos}"""
    par={}
    for j,a,b in matchs:
        if not j: continue
        for t in (a,b):
            if t: par.setdefault(t,set()).add(j)
    out={}
    for t,js in par.items():
        L=sorted(js)
        for i,j in enumerate(L):
            if i==0: continue
            try: out[(t,j)]=(datetime.fromisoformat(j)-datetime.fromisoformat(L[i-1])).days
            except Exception: pass
    return out
_rec={"t":0.0,"d":None}; _lk_rec=threading.Lock()
def nhl_recents():
    """Les matchs des 3 derniers jours : sert a reperer les seconds matchs en deux soirs."""
    if _rec["d"] is not None and time.time()-_rec["t"]<1800: return _rec["d"]
    with _lk_rec:
        if _rec["d"] is not None and time.time()-_rec["t"]<1800: return _rec["d"]
        out=[]
        auj=datetime.now(ET).date()
        for k in (1,2,3):
            j=(auj-timedelta(days=k)).isoformat()
            try:
                for g in getj(NHL+"/score/"+j).get("games",[]) or []:
                    if not officiel(g): continue
                    out.append((j,pname((g.get("homeTeam") or {}).get("abbrev")),pname((g.get("awayTeam") or {}).get("abbrev"))))
            except Exception as e:
                print("matchs recents KO",j,e)
        _rec["d"]=out; _rec["t"]=time.time(); return out
def _sv(e,*ks):
    """La NHL n'ecrit pas toujours ces champs pareil : on essaie les variantes."""
    for k in ks:
        if e.get(k) is not None: return e.get(k)
    return None
def ff(t): return 1+(((t.get("l10v",0)*2+t.get("l10dp",0))/20.0)-0.5)*0.3
# chances d'un joueur DANS ce match : son rythme de la saison x (buts attendus de son equipe ce soir / sa moyenne)
RAW_K=("_gp","_g","_a","_sh","_ppg","_toi")
def adj_players(sk,xg,bpm):
    f=(xg/bpm) if bpm and bpm>0 else 1.0
    f=max(0.6,min(1.6,f))
    out=[]
    for p in sk or []:
        q=dict(p)
        if "rg" in p:
            q["but"]=round((1-math.exp(-p["rg"]*f))*100)
            q["passe"]=round((1-math.exp(-p["ra"]*f))*100)
            q["point"]=round((1-math.exp(-p["rp"]*f))*100)
            lam=p["rp"]*f
            q["p2"]=round((1-math.exp(-lam)*(1+lam))*100)   # 2 points ou plus dans le match (loi de Poisson)
            if p.get("_gp"):   # NHL : de quoi calculer le % final (retire avant l'envoi au telephone)
                q["_r"]=dict({k[1:]:p[k] for k in RAW_K if p.get(k) is not None},pos=p.get("pos") or "",p=p.get("pts") or 0,f=f)
        for k in ("rg","ra","rp","pos","pts")+RAW_K: q.pop(k,None)
        out.append(q)
    return out
HX_K=10.0      # peu de matchs : poids (en matchs) du % des joueurs les moins utilises de l'equipe
_hx_ros={"t":0.0}
def _hors18(c,xg,bpm,team=None):
    """Joueurs hors des 18 habituels (moins utilises, rappeles, defenseurs peu offensifs) : un % quand meme, pour l'affichage
    (but ou passe en direct, tableau des chances). Ils ne servent ni aux pronos, ni aux pepites, ni aux cartes, ni au suivi.
    Peu de matchs : % rapproche de celui des joueurs les moins utilises de son equipe (1 but en 2 matchs ne fait pas 40 %)."""
    c=c or {}; sx=c.get("sx") or []
    if not sx: return []
    sk=[p for p in (c.get("sk") or []) if p.get("rg") is not None]
    ids=None
    if team:      # NHL : seulement les joueurs encore dans l'effectif (pas ceux echanges ou envoyes en ligue mineure)
        R_=_ros.get(team)
        if R_ and R_[1]: ids={str(x.get("id")) for x in R_[1]}
        elif time.time()-_hx_ros["t"]>600:
            _hx_ros["t"]=time.time(); threading.Thread(target=lambda: safe(players_index),daemon=True).start()
    out=[]
    for d_ in (False,True):
        base=[p for p in sk if (p.get("pos")=="D")==d_][-2 if d_ else -3:]
        pg=sum(p["rg"] for p in base)/len(base) if base else None
        pa=sum(p.get("ra") or 0.0 for p in base)/len(base) if base else None
        for p in sx:
            if (p.get("pos")=="D")!=d_ or not p.get("id") or p.get("rg") is None: continue
            if ids is not None and str(p["id"]) not in ids: continue
            n=max(1.0,float(p.get("mj") or 1)); rg=float(p["rg"]); ra=float(p.get("ra") or 0.0)
            if pg is not None: rg=(rg*n+pg*HX_K)/(n+HX_K); ra=(ra*n+pa*HX_K)/(n+HX_K)
            out.append({"nom":p.get("nom"),"id":p["id"],"poste":"Def" if d_ else "Att","mj":int(n),"rg":rg,"ra":ra,"rp":rg+ra,"pts":p.get("pts")})
    out=adj_players(out,xg,bpm)
    for q in out: q["rs"]=1
    out.sort(key=lambda q:-(q.get("point") or 0))
    return out[:20]
# ===================== NHL : LE NOUVEAU CALCUL (appris sur les saisons passees, voir nhl_match.py) =====================
NC_V=2            # version du calcul notee avec chaque pronostic suivi (vide ou 1 : ancien calcul)
_nc_t={"utc":{},"eff":0.0,"co":{},"re":{}}
def nc_ok():
    """Le nouveau calcul est-il pret ? (la memoire est lue au 1er appel)"""
    try: return nhl_match is not None and nhl_memoire.charge() and nhl_match.pret()
    except Exception as e:
        print("nouveau calcul NHL KO",type(e).__name__,e); return False
def _vc(lg):
    """Version du calcul en service : on n'apprend (et on ne juge) que sur les pronostics faits avec elle."""
    return NC_V if (nc_ok() if lg=="nhl" else nba_ok() if lg=="nba" else ten_ok() if lg=="tennis" else kl_ok(lg)) else 1
def nba_ok():
    """La NBA est-elle prete ? (la memoire est lue au 1er appel)"""
    try: return nba_memoire is not None and nba_memoire.charge()
    except Exception as e: print("NBA KO",type(e).__name__,e); return False
def ten_ok():
    """Le tennis est-il pret ? (la memoire est lue au 1er appel)"""
    try: return tennis_memoire is not None and tennis_memoire.charge()
    except Exception as e: print("tennis KO",type(e).__name__,e); return False
def kl_ok(lg):
    """Le nouveau calcul KHL ou Liiga est-il pret ? (la memoire est lue au 1er appel)"""
    try: return kl_memoire is not None and lg in kl_memoire.LGS and kl_memoire.charge(lg)
    except Exception as e:
        print("nouveau calcul KO",lg,type(e).__name__,e); return False
def nc_effectif(t):
    """Effectif officiel d'une equipe (fiches joueurs, relues toutes les 6 h) : {id: {n, p}}, ou None s'il n'est pas encore lu."""
    R_=_ros.get(t)
    if R_ and R_[1]: return {int(x["id"]):{"n":x.get("n") or "?","p":x.get("p") or "C"} for x in R_[1] if x.get("id")}
    if time.time()-_nc_t["eff"]>300:
        _nc_t["eff"]=time.time(); threading.Thread(target=lambda: safe(players_index),daemon=True).start()
    return None
NC_COMPO_AV=40*60      # composition officielle : demandee a la NHL seulement dans les 40 minutes avant le match
def _nc_debut(gid):
    """Heure de debut (en secondes) d'un match NHL deja analyse, ou None."""
    try: return datetime.fromisoformat(str(_nc_t["utc"].get(str(gid)) or "").replace("Z","+00:00")).timestamp()
    except Exception: return None
def nc_compo(gid):
    """Composition officielle (les 20 joueurs annonces par equipe) : {equipe: {ids}}, ou None tant que la NHL ne l'a pas publiee."""
    k=str(gid); c=_nc_t["co"].get(k); now=time.time(); deb=_nc_debut(k)
    if c and (c[1] is not None or now-c[0]<(40 if deb and 0<=deb-now<=900 else 170)): return c[1]      # redemandee toutes les 40 s dans le dernier quart d'heure
    if not deb or not deb-NC_COMPO_AV<=now<=deb+4*3600: return None
    r=None
    try: r=nhl_match.composition(getj(NHL+"/gamecenter/"+k+"/play-by-play",tries=1,timeout=8))
    except Exception as e: print("composition NHL KO",k,type(e).__name__,str(e)[:80])
    _nc_t["co"][k]=(now,r)
    if len(_nc_t["co"])>200: _nc_t["co"]={x:v for x,v in _nc_t["co"].items() if now-v[0]<86400}
    return r
def _nc_off(a):
    """Les % de ce match sont-ils faits avec les 2 compositions officielles ?"""
    nx=a.get("nx") or {}; return all((nx.get(c_) or {}).get("of")==1 for c_ in "de")
def _nc_bientot(k):
    d_=_nc_debut(k); return bool(d_) and 0<d_-time.time()<=NC_COMPO_AV
def _nc_attend():
    """Matchs qui commencent dans moins de 40 minutes sans composition officielle connue : [(secondes avant le debut, numero)]."""
    now=time.time(); return sorted((_nc_debut(k)-now,k) for k in list(_nc_t["utc"]) if _nc_bientot(k) and not (_nc_t["co"].get(k) or (0,None))[1])
def nc_veille():
    """Guette les compositions officielles : des qu'une sort (parfois 3 minutes avant le match), les % sont refaits avec les joueurs qui jouent
    vraiment, et ce sont ces % qui sont suivis dans la fiabilite."""
    if not nc_ok(): return 0
    for _,k in _nc_attend(): nc_compo(k)
    def pretes(): return [a for a in (get_data_cached() or {}).get("an") or [] if a.get("nc") and _nc_bientot(a.get("id")) and (_nc_t["co"].get(str(a.get("id"))) or (0,None))[1]]
    V=pretes(); F=[a for a in V if not _nc_off(a) and _nc_t["re"].get(str(a["id"]),0)<3]
    if F:      # composition connue, mais % faits juste avant : on les refait tout de suite (3 fois au plus par match)
        if len(_nc_t["re"])>300: _nc_t["re"].clear()
        for a in F: _nc_t["re"][str(a["id"])]=_nc_t["re"].get(str(a["id"]),0)+1
        _cache["t"]=0.0; V=pretes()
    if any(_nc_off(a) and a.get("gt") in (None,3) and _pj_etape.get(_clef(a),-1)<3 for a in V): suivi_nhl()
    return len(V)
def nc_veille_pas():
    """Secondes avant le prochain passage : 45 s dans le dernier quart d'heure, sinon plus tranquille."""
    L=_nc_attend(); return 240 if not L else (45 if L[0][0]<=960 else 120)
def nc_apres():
    """La memoire vient de lire de nouveaux matchs : les analyses sont refaites au prochain passage."""
    _cache["t"]=0.0; _av["t"]=0.0
def nc_vide(cle):
    """Oublie les pronostics figes des vieilles soirees (cles « nf:AAAA-MM-JJ » avant celle-ci)."""
    try: DB.q("DELETE FROM kv WHERE k>='nf:' AND k<?",(cle,))
    except Exception as e: print("nettoyage KO",type(e).__name__)
def nhl_neuf(dom,ext,heure,cl,extra=None,cal=None):
    """Analyse d'un match NHL avec le nouveau calcul, ou None (l'ancien calcul prend alors le relais)."""
    x=extra or {}
    if not x.get("id") or not x.get("night") or not nc_ok(): return None
    _nc_t["utc"][str(x["id"])]=x.get("utc") or ""
    if len(_nc_t["utc"])>400: _nc_t["utc"]={str(x["id"]):x.get("utc") or ""}
    r=nhl_match.match(dom,ext,x["id"],x["night"],x.get("gt") or 2,x.get("utc"),cl,cal,_blesses_nhl())
    if not r: return None
    r["heure"]=heure; r.update(x); return r
def nc_preuve(quoi=None,lg="nhl"):
    """Ce que le nouveau calcul a donne sur des matchs rejoues, jamais vus pendant l'apprentissage (tableaux de l'onglet Fiabilite)."""
    if _vc(lg)!=NC_V: return None
    m_=nhl_memoire.M if lg=="nhl" else nba_memoire.M if lg=="nba" else tennis_memoire.M if lg=="tennis" else kl_memoire.M[lg]; P=m_.get("P")
    if not isinstance(P,dict): return None
    if quoi: return P.get(quoi)
    if lg=="tennis": return dict(P,lg=lg,etu=m_["h"].n,jusq=tennis_memoire.jour_iso(m_["jour"]))
    return dict(P,lg=lg,etu=m_["E"].nb,jusq=nhl_memoire._iso(m_["E"].date) if lg=="nhl" else m_["E"].date)
def _nc_tranche(k,v,lg="nhl"):
    """Ligne de la preuve (matchs rejoues) pour ce type de pari et ce % : [de, a, cas, annonce, arrive] ou None."""
    K_=(nc_preuve("k",lg) or {}).get(k) or {}
    for z in K_.get("tf") or K_.get("tr") or []:
        if z[0]<=v<z[1] or (z[1]>=100 and v>=z[0]): return z
    return None
def kl_neuf(lg,dom,ext,heure,eq,cl,extra=None,ctx=None):
    """Analyse d'un match KHL ou Liiga avec le nouveau calcul, ou None (l'ancien calcul prend alors le relais)."""
    x=extra or {}; ctx=ctx or {}; j_=str(x.get("night") or "")[:10]
    if not x.get("id") or len(j_)<10 or not kl_ok(lg): return None
    num=lambda c: str((eq.get(c) or {}).get("id") or "").split(":")[0]
    noms={t:{str(p["id"]):(p.get("nom") or "?",1 if p.get("pos")=="D" else 0) for k in ("sk","sx") for p in (cl.get(t) or {}).get(k) or [] if p.get("id") and p.get("pos")} for t in (dom,ext)}
    off=None
    if lg=="liiga" and liiga is not None:
        o=liiga.composition(x["id"],x.get("utc"))      # publiee un peu avant le match : les joueurs annonces, et leur ligne
        if o: off={dom:o[0],ext:o[1]}
    if lg=="magnus" and magnus is not None:
        o=magnus.composition(x["id"],x.get("utc"))      # la feuille officielle, remplie peu avant le match : les joueurs annonces
        if o: off={dom:o[0],ext:o[1]}
    r=kl_match.analyse(kl_memoire.M[lg]["E"],dom,ext,num(dom),num(ext),j_,int(j_[:4])+(1 if int(j_[5:7])>=7 else 0),ctx.get("rd"),ctx.get("re"),noms,off,scores_probables)
    if not r: return None
    for k,c in (("gd",dom),("ge",ext)): r[k]=(cl.get(c) or {}).get("g")
    r["heure"]=heure; r.update(x); return r
def _kl_khl():
    """Les matchs KHL lus par le site (35 derniers jours), pour la memoire du nouveau calcul."""
    d=_kc.get("d")
    if not d: return None
    L=[]; T=d.get("tid") or {}
    for g in d.get("games") or []:
        h,a=T.get(g["dom"]),T.get(g["ext"]); j_=kday(g["t"])
        if not h or not a: continue
        gh,ga=int(g["sd"] or 0),int(g["se"] or 0)
        if g.get("fin")=="SO": gh,ga=(gh-1,ga) if gh>ga else (gh,ga-1)      # but des tirs au but : ne compte pas
        L.append({"id":g["id"],"t":g["t"],"jour":j_,"an":int(j_[:4])+(1 if int(j_[5:7])>=7 else 0),"h":h,"a":a,"gh":gh,"ga":ga,"fini":g["st"]=="finished"})
    return {"auj":kday(time.time()),"L":L}
def kl_apres(lg):
    """La memoire vient de lire de nouveaux matchs : les analyses sont refaites au prochain passage."""
    if lg=="khl": _kc["t"]=min(_kc["t"],time.time()-_kc["ttl"]+20)
    elif _mod(lg) is not None: _mod(lg)._lc["t"]=0.0
def analyse_match(dom,ext,heure,eq,cl,extra=None,ctx=None,lg="nhl"):
    if lg!="nhl":
        try: r=kl_neuf(lg,dom,ext,heure,eq,cl,extra,ctx)
        except Exception as e:
            r=None; print("nouveau calcul KO",lg,dom,ext,type(e).__name__,e)
        if r: return r
    if lg=="nhl":
        try: r=nhl_neuf(dom,ext,heure,cl,extra,(ctx or {}).get("cal"))
        except Exception as e:
            r=None; print("nouveau calcul NHL KO",dom,ext,type(e).__name__,e)
        if r: return r
    d=eq[dom]; x=eq[ext]
    gd=cl.get(dom,{}).get("g"); ge=cl.get(ext,{}).get("g")
    ctx=ctx or {}
    fd,cd=ha(d,True); fx,cx=ha(x,False)
    # l'avantage du terrain est deja contenu dans les moyennes a domicile
    av=0.12 if d.get("hgp") else 0.30
    ad,dd=repos(ctx.get("rd")); ax,dx=repos(ctx.get("re"))
    xd=round(((fd+cx)/2+av)*ff(d)*gfactor(ge)*ad*dx,1)
    xe=round(((fx+cd)/2)*ff(x)*gfactor(gd)*ax*dd,1)
    r={"dom":dom,"ext":ext,"heure":heure,"pd":proba(xd,xe),"xd":xd,"xe":xe,"jd":adj_players(cl.get(dom,{}).get("sk",[]),xd,d["bpm"]),"je":adj_players(cl.get(ext,{}).get("sk",[]),xe,x["bpm"]),"gd":gd,"ge":ge,
       "sc":scores_probables(xd,xe),"rd":ctx.get("rd"),"re":ctx.get("re"),"ha":bool(d.get("hgp") and x.get("agp"))}
    if extra: r.update(extra)
    try:
        rq_=risque_match(lg,r,eq)
        if rq_: r["rq"]=rq_
    except Exception as e:
        print("risques KO",lg,type(e).__name__,e)
    if lg=="nhl":
        try: nhl_final(r,eq,cl)      # NHL : un seul % par joueur, qui reunit tous les autres calculs
        except Exception as e: print("% final KO",type(e).__name__,e)
    for p in r["jd"]+r["je"]: p.pop("_r",None)
    try:      # les autres joueurs de chaque equipe (hors des 18 habituels) : un % pour l'affichage seulement
        for k_,t_,xg_,e_ in (("jxd",dom,xd,d),("jxe",ext,xe,x)):
            L_=_hors18(cl.get(t_),xg_,e_.get("bpm"),t_ if lg=="nhl" else None)
            if L_: r[k_]=L_
    except Exception as e:
        print("autres joueurs KO",lg,type(e).__name__,e)
    try:
        pp_=pepites(r,lg,eq)
        if pp_: r["pep"]=pp_
    except Exception as e:
        print("pepites KO",lg,type(e).__name__,e)
    return r
# ---- les 2 prochaines soirees de matchs (apres celle de l'onglet Matchs) ----
JOURS=["lun.","mar.","mer.","jeu.","ven.","sam.","dim."]
H_SOIR=10      # la NHL garde la nuit passee jusque vers 18 h chez nous ; le site, lui, passe aux matchs du soir des 10 h
_nuit_nhl={"n":""}      # la soiree choisie par le site, quand la NHL affiche encore celle d'avant
def _soirees(sc,now=None):
    """Les journees du programme qui ont des matchs, a partir de celle a afficher. Des 10 h du matin, si tous ses matchs sont finis,
    la nuit passee laisse la place a la soiree suivante (ses resultats restent dans « Hier »)."""
    days=[d for d in sc or [] if d.get("games")]; h=(now or datetime.now(FUSEAU)).strftime("%Y-%m-%d %H:%M")
    while len(days)>1:
        try: fin=(datetime.fromisoformat(str(days[0].get("date"))[:10])+timedelta(days=1,hours=H_SOIR)).strftime("%Y-%m-%d %H:%M")
        except Exception: break
        if h<fin or not all(g.get("gameState") in ("FINAL","OFF") or g.get("gameScheduleState") in ("PPD","CNCL") for g in days[0]["games"]): break
        days=days[1:]
    return days
SEM={}          # les matchs plus lointains, sans calcul : {ligue: [(domicile, exterieur, heure)]} (« quand joue le Wild ? »)
def avenir_data():
    sc=getj(NHL+"/schedule/now").get("gameWeek",[]) or []
    days=_soirees(sc)
    if len(days)<3 and sc:
        try:
            nd=(datetime.fromisoformat((sc[-1].get("date") or "")[:10])+timedelta(days=1)).strftime("%Y-%m-%d")
            seen={d.get("date") for d in days}
            for d in getj(NHL+"/schedule/"+nd).get("gameWeek",[]) or []:
                if d.get("games") and d.get("date") not in seen: days.append(d)
        except Exception as e:
            print("semaine suivante KO",e)
    SEM["nhl"]=[(pname((g.get("homeTeam") or {}).get("abbrev")),pname((g.get("awayTeam") or {}).get("abbrev")),g.get("startTimeUTC") or "") for d in days[3:] for g in d.get("games") or [] if g.get("gameScheduleState") not in ("PPD","CNCL")]
    eq=(get_data_cached() or {}).get("eq") or {}
    if not eq: return None
    plan=[]
    for day in days[1:3]:
        gl=[]
        for g in day.get("games") or []:
            if g.get("gameScheduleState") in ("PPD","CNCL"): continue
            dom=pname((g.get("homeTeam") or {}).get("abbrev")); ext=pname((g.get("awayTeam") or {}).get("abbrev"))
            if dom not in eq or ext not in eq: continue
            iso=g.get("startTimeUTC","") or ""; heure=iso; jour=""
            try:
                dt=datetime.fromisoformat(iso.replace("Z","+00:00")).astimezone(FUSEAU)
                heure=dt.strftime("%H:%M"); jour=JOURS[dt.weekday()]+" "+dt.strftime("%d/%m")
            except Exception: pass
            gl.append((dom,ext,heure,jour,iso,g.get("id"),gt_info(g)))
        gl.sort(key=lambda z:z[4])
        plan.append(((day.get("date") or "")[:10],gl))
    teams=sorted({t for _,gl in plan for z in gl for t in z[:2]})
    cl={}
    if teams:
        with ThreadPoolExecutor(max_workers=6) as exe:
            for t,r in zip(teams,list(exe.map(club_cached,teams))): cl[t]=r
    tous=list(nhl_recents())
    for d_ in days:
        j_=(d_.get("date") or "")[:10]
        for g_ in d_.get("games") or []:
            if not officiel(g_): continue
            tous.append((j_,pname((g_.get("homeTeam") or {}).get("abbrev")),pname((g_.get("awayTeam") or {}).get("abbrev"))))
    try: rm=repos_map(tous)
    except Exception: rm={}
    return [{"date":dt_,"games":[analyse_match(dom,ext,heure,eq,cl,dict({"jour":jour,"id":gid,"utc":iso,"night":dt_},**gi),
                                               {"rd":rm.get((dom,dt_)),"re":rm.get((ext,dt_)),"cal":tous}) for dom,ext,heure,jour,iso,gid,gi in gl]} for dt_,gl in plan]
_av={"t":0.0,"d":None,"ttl":1800}; _lk_av=threading.Lock()
def avenir_cached():
    if _av["d"] is not None and time.time()-_av["t"]<_av["ttl"]: return _av["d"]
    if _av["d"] is not None and rapide.en_visite(): rapide.a_cote("avenir",avenir_cached); return _av["d"]      # un visiteur n'attend pas
    with _lk_av:
        if _av["d"] is not None and time.time()-_av["t"]<_av["ttl"]: return _av["d"]
        try: d=avenir_data()
        except Exception as e:
            print("matchs a venir KO",e); d=None
        if d is None: return _av["d"]
        full=all(g["je"] and g["jd"] and not g.get("fz") for day in d for g in day["games"])
        _av["d"]=d; _av["t"]=time.time(); _av["ttl"]=1800 if full else 180
        return d
def _clk_info(m):
    """Chrono NHL precis (secondes restantes, chrono en marche, entracte) : la page le fait defiler seconde par seconde."""
    c=m.get("clock") if isinstance(m.get("clock"),dict) else {}
    o={}; sr=c.get("secondsRemaining")
    if isinstance(sr,(int,float)) and not isinstance(sr,bool) and 0<=sr<=3600: o["sec"]=int(sr)
    if c.get("running") is True: o["run"]=1
    if c.get("inIntermission") is True: o["inter"]=1
    return o
def get_scores(jour="now"):
    gs=reseau.get("https://api-web.nhle.com/v1/score/"+jour,timeout=20).json().get("games",[])
    out=[]
    for m in gs:
        at=m.get("awayTeam",{}) or {}; ht=m.get("homeTeam",{}) or {}
        buts=[]
        for go in m.get("goals",[]) or []:
            nm=txt(go.get("name")) if go.get("name") else (txt(go.get("firstName"),"")+" "+txt(go.get("lastName"),"")).strip()
            pa=[]; pid=[]
            for a in go.get("assists",[]) or []:
                an=txt(a.get("name")) if a.get("name") else (txt(a.get("firstName"),"")+" "+txt(a.get("lastName"),"")).strip()
                if an and an!="?": pa.append(an); pid.append(a.get("playerId"))
            buts.append({"eq":txt(go.get("teamAbbrev"),""),"j":nm,"a":pa,"per":go.get("period",""),"t":go.get("timeInPeriod",""),"id":go.get("playerId"),"aid":pid,**({"so":1} if str((go.get("periodDescriptor") or {}).get("periodType") or "").upper()=="SO" else {})})      # so : tir au but, il ne compte pour aucun joueur
        out.append({"id":m.get("id"),"ext":txt(at.get("abbrev"),"?"),"dom":txt(ht.get("abbrev"),"?"),"se":at.get("score",0),"sd":ht.get("score",0),"etat":m.get("gameState",""),"per":m.get("period",0),"clock":"00:00" if (m.get("clock") or {}).get("inIntermission") is True else ((m.get("clock") or {}).get("timeRemaining","")),**_clk_info(m),"goals":buts,**gt_info(m)})
    return out
def _nhl_eq_ligne(e):
    """Une equipe du classement NHL -> le format du site (avec conference et division)."""
    ab=txt(e.get("teamAbbrev"),"?"); gp=e.get("gamesPlayed",0)
    logo=(e.get("teamLogo","") or ("https://assets.nhle.com/logos/nhl/svg/"+ab+"_light.svg"))      # version pour fond clair (la page prend « _dark » sur une couleur foncee)
    t={"nom":txt(e.get("teamName"),ab),"logo":logo,"gp":gp,"v":e.get("wins",0),"d":e.get("losses",0),"dp":e.get("otLosses",0),"pts":e.get("points",0),"bpm":(e.get("goalFor",0)/gp) if gp>0 else 0,"bcm":(e.get("goalAgainst",0)/gp) if gp>0 else 0,"l10v":e.get("l10Wins",0),"l10d":e.get("l10Losses",0),"l10dp":e.get("l10OtLosses",0),"serie":(e.get("streakCode","") or "")+str(e.get("streakCount","")),"last5":[],"hgp":_sv(e,"homeGamesPlayed","homeGP"),"hgf":_sv(e,"homeGoalsFor","homeGoalFor"),"hga":_sv(e,"homeGoalsAgainst","homeGoalAgainst"),"agp":_sv(e,"roadGamesPlayed","awayGamesPlayed","roadGP"),"agf":_sv(e,"roadGoalsFor","roadGoalFor","awayGoalsFor"),"aga":_sv(e,"roadGoalsAgainst","roadGoalAgainst","awayGoalsAgainst")}
    t["conf"]=str(txt(e.get("conferenceAbbrev"),"") or ""); t["div"]=str(txt(e.get("divisionAbbrev"),"") or "")
    if e.get("homeWins") is not None and e.get("roadWins") is not None: t["hv"]=[int(e["homeWins"]),int(e.get("homeLosses") or 0)+int(e.get("homeOtLosses") or 0)]; t["av"]=[int(e["roadWins"]),int(e.get("roadLosses") or 0)+int(e.get("roadOtLosses") or 0)]      # [victoires, defaites] a domicile, puis a l'exterieur
    return t
def get_data():
    st=reseau.get("https://api-web.nhle.com/v1/standings/now",timeout=30).json().get("standings",[])
    sc=reseau.get("https://api-web.nhle.com/v1/schedule/now",timeout=30).json().get("gameWeek",[])
    try: ld=reseau.get("https://api-web.nhle.com/v1/skater-stats-leaders/current?categories=goals,assists,points&limit=40",timeout=30).json()
    except Exception: ld={}
    eq={}
    for e in st:
        ab=txt(e.get("teamAbbrev"),"?")
        eq[ab]=_nhl_eq_ligne(e)
    try: ctx_ligue("nhl",eq)
    except Exception as e: print("contexte equipes KO",e)
    jours=_soirees(sc); games=jours[0]["games"] if jours else []; night=(jours[0].get("date") or "")[:10] if jours else ""
    n_=night if night and night!=next((str(j.get("date") or "")[:10] for j in sc if j.get("games")),"") else ""
    if _nuit_nhl["n"]!=n_: _nuit_nhl["n"]=n_; _sc["t"]=0.0      # les scores suivent la meme soiree
    try:     # numero NHL de chaque equipe -> abreviation (sert a lire la superiorite numerique)
        for j in sc:
            for g in j.get("games") or []:
                for t_ in (g.get("homeTeam"),g.get("awayTeam")):
                    if isinstance(t_,dict) and t_.get("id") and t_.get("abbrev"): _nhl_ids[t_["id"]]=pname(t_.get("abbrev"))
    except Exception: pass
    base=[]
    for g in games:
        dom=(g.get("homeTeam") or {}).get("abbrev"); ext=(g.get("awayTeam") or {}).get("abbrev")
        if dom not in eq or ext not in eq: continue
        iso=g.get("startTimeUTC",""); heure=iso
        try: heure=datetime.fromisoformat(iso.replace("Z","+00:00")).astimezone(FUSEAU).strftime("%H:%M")
        except Exception: pass
        base.append((dom,ext,heure,g.get("id"),iso,gt_info(g)))
    teams=set()
    for dom,ext,h,gid,iso,_gi in base: teams.add(dom); teams.add(ext)
    cl={}
    if teams:
        with ThreadPoolExecutor(max_workers=8) as exe:
            fu={t:exe.submit(club_cached,t) for t in teams}
            for t in fu: cl[t]=fu[t].result()
    for ab in cl:
        if ab in eq: eq[ab]["last5"]=cl[ab].get("last5",[])
    cal_=[]
    try:
        cal_=nhl_recents()+[(night,dom,ext) for dom,ext,_h,_g,_i,gi in base if gi.get("gt") in (None,3)]; rm=repos_map(cal_)
    except Exception as e:
        print("repos KO",e); rm={}
    an=[analyse_match(dom,ext,heure,eq,cl,dict({"id":gid,"utc":iso,"night":night},**gi),
                      {"rd":rm.get((dom,night)),"re":rm.get((ext,night)),"cal":cal_}) for dom,ext,heure,gid,iso,gi in base]
    def lead(c): return [{"nom":txt(p.get("lastName"),"?"),"prenom":txt(p.get("firstName"),""),"eq":txt(p.get("teamAbbrev"),""),"val":p.get("value",0),"photo":p.get("headshot",""),"id":p.get("id")} for p in ld.get(c,[])[:12]]
    poi=lead("points"); vb,va=[{p.get("id"):p.get("value") for p in ld.get(c,[])} for c in ("goals","assists")]
    for p in poi:      # le detail : buts + passes = points, l'un des deux suffit donc
        b,a=vb.get(p["id"]),va.get(p["id"])
        if b is None and a is not None: b=p["val"]-a
        if b is not None: p["b"],p["a"]=b,p["val"]-b
    return {"night":night,"eq":eq,"an":an,"but":lead("goals"),"pas":lead("assists"),"poi":poi,"live":get_scores_cached(),"maj":datetime.now(FUSEAU).strftime("%d/%m %H:%M")}

_sc={"t":0.0,"d":None,"ok":True,"at":0.0,"n":0}
_lk_sc=threading.Lock()
SC_TTL_DIRECT=4      # pendant un match : scores NHL relus toutes les 4 s (10 s sinon)
def _sc_ttl():
    return SC_TTL_DIRECT if any(isinstance(g,dict) and g.get("etat") in ("LIVE","CRIT") for g in (_sc["d"] or [])) else 10
def get_scores_cached():
    if _sc["d"] is not None and time.time()-_sc["t"]<_sc_ttl(): return _sc["d"]
    if _sc["d"] is not None and rapide.en_visite(): rapide.a_cote("scores",get_scores_cached,0.7 if time.time()-_sc["t"]>25 else 0); return _sc["d"]
    if not _lk_sc.acquire(blocking=(_sc["d"] is None)): return _sc["d"]
    try:
        if _sc["d"] is not None and time.time()-_sc["t"]<_sc_ttl(): return _sc["d"]
        try:
            _sc["d"]=get_scores(_nuit_nhl["n"] or "now"); _sc["t"]=time.time(); _sc["ok"]=True; _sc["at"]=_sc["t"]; _sc["n"]+=1
        except Exception as e:
            print("scores KO:",e)
            _sc["ok"]=False; _sc["t"]=time.time()-_sc_ttl()+5      # nouvel essai dans 5 s
            if _sc["d"] is None: _sc["d"]=[]
        return _sc["d"]
    finally:
        _lk_sc.release()
_scv={"d":None,"v":"","ck":{}}
def _version(obj):
    return hashlib.md5(json.dumps(obj,sort_keys=True,ensure_ascii=True,default=str).encode("utf-8")).hexdigest()[:12]
def sc_payload(gl,v=""):
    """/scores.json : si la page a deja ces scores (meme version), on n'envoie que le chrono (quelques octets)."""
    if _scv["d"] is not gl:
        base=[{k:x for k,x in g.items() if k not in ("clock","sec","run","inter")} for g in (gl or []) if isinstance(g,dict)]
        ck={}
        for g in gl or []:
            if isinstance(g,dict) and g.get("etat") in ("LIVE","CRIT"):
                ck[str(g.get("ext",""))+"@"+str(g.get("dom",""))]=[g.get("per",0),g.get("sec"),1 if g.get("run") else 0,1 if g.get("inter") else 0,g.get("clock","")]
        _scv.update(d=gl,v=_version(base),ck=ck)
    o={"ok":_sc["ok"],"v":_scv["v"],"ck":_scv["ck"],"age":round(max(0.0,time.time()-_sc["at"]),1) if _sc["at"] else 0}
    if v and v==_scv["v"]: o["same"]=1
    else: o["games"]=gl
    return o
_lvv={}
def lv_payload(lg,lv,v=""):
    """/khl/live.json et /liiga/live.json : rien a renvoyer si la page a deja la meme version."""
    if lv is None: return {"ok":False,"live":[]}
    x={"vieux":1} if rapide.vieux((_klv if lg=="khl" else nba._lv if lg=="nba" else tennis._lv if lg=="tennis" else _mod(lg)._lv)["t"],60) else {}
    c=_lvv.get(lg)
    if not c or c[0] is not lv: c=(lv,_version(lv)); _lvv[lg]=c
    return dict({"ok":True,"v":c[1],"same":1} if (v and v==c[1]) else {"ok":True,"v":c[1],"live":lv},**x)
def get_standings_light():
    try:
        st=reseau.get("https://api-web.nhle.com/v1/standings/now",timeout=20).json().get("standings",[])
    except Exception:
        return []
    return [{"ab":txt(e.get("teamAbbrev"),"?"),"v":e.get("wins",0),"d":e.get("losses",0),"dp":e.get("otLosses",0),"pts":e.get("points",0)} for e in st]
_stc={"t":0.0,"d":None}
def get_standings_cached():
    if _stc["d"] is not None and time.time()-_stc["t"]<30: return _stc["d"]
    if _stc["d"] and rapide.en_visite(): rapide.a_cote("classement",get_standings_cached); return _stc["d"]
    _stc["d"]=get_standings_light() or _stc["d"] or []; _stc["t"]=time.time(); return _stc["d"]
_cache={"t":0.0,"d":None}
_lk_data=threading.Lock()
def get_data_cached():
    if _cache["d"] is not None and time.time()-_cache["t"]<120: return _cache["d"]
    if _cache["d"] is not None and rapide.en_visite(): rapide.a_cote("donnees nhl",get_data_cached); return _cache["d"]      # avant : 6 secondes d'attente
    if not _lk_data.acquire(blocking=(_cache["d"] is None)): return _cache["d"]
    try:
        if _cache["d"] is not None and time.time()-_cache["t"]<120: return _cache["d"]
        try:
            _cache["d"]=get_data(); _cache["t"]=time.time()
        except Exception as e:
            print("get_data a echoue, on ressert le cache:",e)
            if _cache["d"] is None:
                _cache["d"]={"eq":{},"an":[],"but":[],"pas":[],"poi":[],"live":[],"maj":""}
            _cache["t"]=time.time()-100
        return _cache["d"]
    finally:
        _lk_data.release()

from page import PAGE
try:   # nouvelle page : style et script servis a part (mis en cache par le telephone)
    from page import page as page_html, CSS as _CSS_TXT, JS as _JS_TXT, VCSS as _VCSS, VJS as _VJS
except ImportError:   # ancien page.py : on reste compatible
    page_html=None
# ---- securite : en-tetes envoyes avec chaque reponse ----
SEC_HEADERS=(("X-Content-Type-Options","nosniff"),("Referrer-Policy","strict-origin-when-cross-origin"),("X-Frame-Options","DENY"),
             ("Permissions-Policy","camera=(), microphone=(), geolocation=(), payment=(), usb=()"),("Cross-Origin-Opener-Policy","same-origin"))
CSP_BASE="base-uri 'none'; object-src 'none'; frame-ancestors 'none'"
CSP_PAGE=("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https: http:; "
          "connect-src 'self'; font-src 'self'; form-action 'self'; "+CSP_BASE)
_ASSETS={}
def asset(nom):
    """/app.css et /app.js : prepares une seule fois (et deja compresses)."""
    a=_ASSETS.get(nom)
    if a is None and page_html is not None:
        txt=_CSS_TXT if nom=="css" else _JS_TXT; b=txt.encode("utf-8")
        a={"b":b,"gz":gzip.compress(b,9),"v":_VCSS if nom=="css" else _VJS,"ct":"text/css; charset=utf-8" if nom=="css" else "text/javascript; charset=utf-8"}
        _ASSETS[nom]=a
    return a
_force_t={}
def force_ok(nom,delai=30):
    """Un diagnostic 'force' relance beaucoup d'appels : au plus une fois toutes les 30 s."""
    now=time.time()
    if now-_force_t.get(nom,0)<delai: return False
    _force_t[nom]=now; return True
try:
    import liiga
except Exception as _e:
    liiga = None
    print("Liiga indisponible (fichier liiga.py absent ?) :", _e)
try:
    import magnus      # Ligue Magnus (France) : magnus.py, magnus_depart.json
except Exception as _e:
    magnus = None
    print("Ligue Magnus indisponible (fichier magnus.py absent ?) :", _e)
def _mod(lg):
    """Le fichier qui lit cette ligue : la Liiga et la Ligue Magnus sont faites pareil (None si le fichier manque)."""
    return {"liiga":liiga,"magnus":magnus}.get(lg)
try:
    import compos
except Exception as _e:
    compos = None
    print("Compositions indisponibles (fichier compos.py absent ?) :", _e)
try:      # NHL : calcul appris sur les saisons passees (nhl_calcul.py, nhl_memoire.py, nhl_match.py, nhl_depart.json). Sans eux, l'ancien calcul continue.
    import nhl_calcul, nhl_memoire, nhl_match
except Exception as _e:
    nhl_calcul = nhl_memoire = nhl_match = None
    print("Nouveau calcul NHL indisponible (fichiers nhl_*.py absents ?) :", type(_e).__name__, _e)
try:      # KHL et Liiga : meme chose (kl_calcul.py, kl_memoire.py, kl_match.py, kl_depart.json)
    import kl_calcul, kl_memoire, kl_match
except Exception as _e:
    kl_calcul = kl_memoire = kl_match = None
    print("Nouveau calcul KHL et Liiga indisponible (fichiers kl_*.py absents ?) :", type(_e).__name__, _e)
try:      # NBA : donnees (nba.py), calcul, memoire, analyse et pronos (nba_*.py, nba_depart.json)
    import nba, nba_calcul, nba_memoire, nba_match, nba_pronos
except Exception as _e:
    nba = nba_calcul = nba_memoire = nba_match = nba_pronos = None
    print("NBA indisponible (fichiers nba*.py absents ?) :", type(_e).__name__, _e)
try:      # tennis : donnees (tennis.py), calcul, memoire, analyse et pronos (tennis_*.py, tennis_depart.json, tennis_tournois.json)
    import tennis, tennis_calcul, tennis_memoire, tennis_match, tennis_pronos
except Exception as _e:
    tennis = tennis_calcul = tennis_memoire = tennis_match = tennis_pronos = None
    print("Tennis indisponible (fichiers tennis*.py absents ?) :", type(_e).__name__, _e)
LGS_H=("nhl","khl","liiga","magnus","nba","tennis")      # les ligues de la page d'accueil ; toutes les autres sont celles du foot

# ===================== KHL : etape 1 = test de connexion a l'API de l'appli mobile KHL =====================
KHL_API="https://khl.api.webcaster.pro/api/khl_mobile"
KHL_UA={"User-Agent":"KHL/4.11.2 (iPhone; iOS 16.3; Scale/2.00)","Accept":"application/json","Accept-Language":"en"}
KHL_HIDE=("remote_ip","mqtt_broker","test_event","mastercard_api","geo_error","balance_payment_services")
def khl_unwrap(x):
    if isinstance(x,list): return [khl_unwrap(i) for i in x]
    if isinstance(x,dict):
        for k in ("events","teams","players","items","stages","data"):
            if isinstance(x.get(k),list) and len(x)<=3: return [khl_unwrap(i) for i in x[k]]
        if len(x)==1:
            v=next(iter(x.values()))
            if isinstance(v,dict): return v
    return x
def khl_shape(x,d=0):
    if isinstance(x,dict):
        if d>=2: return "{"+",".join(list(x.keys())[:30])+"}"
        return {k:khl_shape(v,d+1) for k,v in list(x.items())[:45] if k not in KHL_HIDE}
    if isinstance(x,list): return [khl_shape(x[0],d+1)] if x else []
    return type(x).__name__
def khl_probe(name,path,params):
    t=time.time(); st={"nom":name,"url":path+("?"+urllib.parse.urlencode(params) if params else "")}
    try:
        r=reseau.get(KHL_API+path,params=params,headers=KHL_UA,timeout=15)
        st["http"]=r.status_code; st["ms"]=int((time.time()-t)*1000)
        try: j=r.json()
        except Exception:
            st["ok"]=False; st["texte"]=(getattr(r,"text","") or "")[:300]; return st,None
        st["ok"]=(r.status_code==200 and j is not None); return st,j
    except Exception as e:
        st["ok"]=False; st["ms"]=int((time.time()-t)*1000); st["erreur"]=(type(e).__name__+": "+str(e))[:220]; return st,None
def khl_diag():
    now=int(time.time()); rep={"etapes":[],"resume":{}}; R=rep["resume"]
    def add(st,j):
        u=khl_unwrap(j) if j is not None else None
        first=u[0] if isinstance(u,list) and u else u
        if isinstance(first,dict): first={k:v for k,v in first.items() if k not in KHL_HIDE}
        st["n"]=len(u) if isinstance(u,list) else None
        st["forme"]=khl_shape(first) if first is not None else None
        st["exemple"]=json.dumps(first,ensure_ascii=False,default=str)[:1300] if first is not None else None
        rep["etapes"].append(st); return u
    st,j=khl_probe("Infos générales (saison en cours)","/data.json",{"locale":"en"}); d=add(st,j)
    stage=None
    if isinstance(d,dict):
        stage=d.get("current_stage_id"); R["stage_id"]=stage
        for x in d.get("stages_v2") or []:
            x=khl_unwrap(x)
            if isinstance(x,dict) and x.get("id")==stage: R["saison"]=x.get("title") or x.get("season")
    P={"locale":"en"}
    if stage: P["stage_id"]=stage
    st,j=khl_probe("Équipes","/teams_v2.json",dict(P)); teams=add(st,j)
    if isinstance(teams,list):
        T=[t for t in teams if isinstance(t,dict)]
        R["equipes"]=len(T); R["logos"]=[{"n":t.get("name"),"img":t.get("image"),"ville":t.get("location"),"conf":t.get("conference")} for t in T[:30]]
    q=dict(P); q.update({"q[start_at_gt_time_from_unixtime]":now-4*86400,"q[start_at_lt_time_from_unixtime]":now+3*86400,"order_direction":"asc"})
    st,j=khl_probe("Matchs (4 jours avant, 3 jours après)","/events_v2.json",q); ev=add(st,j)
    fin=None; nxt=None
    if isinstance(ev,list):
        G=[e for e in ev if isinstance(e,dict) and isinstance(e.get("team_a"),dict) and isinstance(e.get("team_b"),dict)]
        R["matchs"]=len(G); et={}
        for e in G:
            k=e.get("game_state_key") or "?"; et[k]=et.get(k,0)+1
            if k=="finished": fin=e
            elif nxt is None: nxt=e
        R["etats"]=et
        def gs(e): return {"dom":(e.get("team_a") or {}).get("name"),"ext":(e.get("team_b") or {}).get("name"),"score":e.get("score"),"debut":e.get("start_at"),"etat":e.get("game_state_key"),"id":e.get("id")}
        if nxt: R["prochain"]=gs(nxt)
        if fin: R["dernier"]=gs(fin)
    if fin and fin.get("id"):
        st,j=khl_probe("Feuille d'un match terminé","/event_v2.json",{"id":fin.get("id"),"locale":"en"}); det=add(st,j)
        if isinstance(det,dict):
            gl=det.get("goals") or []; vi=det.get("violations") or []; g0=gl[0] if gl and isinstance(gl[0],dict) else None
            R["feuille"]={"buts":len(gl),"penalites":len(vi),"tirs_dom":(det.get("team_a") or {}).get("shots"),"tirs_ext":(det.get("team_b") or {}).get("shots"),
                          "premier_but":{"buteur":(g0.get("author") or {}).get("name"),"passeurs":[a.get("name") for a in (g0.get("assistants") or []) if isinstance(a,dict)],"periode":g0.get("period"),"temps":g0.get("time")} if g0 else None}
    tid=None
    if isinstance(teams,list):
        for t in teams:
            if isinstance(t,dict) and t.get("id"): tid=t["id"]; break
    pid=None
    if tid:
        q=dict(P); q["id"]=tid
        st,j=khl_probe("Fiche équipe et effectif","/team_v2.json",q); tm=add(st,j)
        if isinstance(tm,dict):
            pl=[khl_unwrap(x) for x in (tm.get("players") or [])]
            R["effectif"]={"equipe":tm.get("name"),"joueurs":len(pl),"stats":[[x.get("id"),x.get("val")] for x in (tm.get("stats") or []) if isinstance(x,dict)][:12]}
            for x in pl:
                if isinstance(x,dict) and x.get("id"): pid=x["id"]; break
    if pid:
        q=dict(P); q["q[id_in][]"]=pid
        st,j=khl_probe("Fiche joueur","/players_v2.json",q); pls=add(st,j)
        p0=pls[0] if isinstance(pls,list) and pls else (pls if isinstance(pls,dict) else None)
        if isinstance(p0,dict):
            R["joueur"]={"nom":p0.get("name"),"photo":p0.get("image"),"age":p0.get("age"),"taille":p0.get("height"),"poids":p0.get("weight"),"naissance":p0.get("birthday"),"pays":p0.get("country"),"poste":p0.get("role_key") or p0.get("role"),"numero":p0.get("shirt_number"),
                         "stats":[[x.get("id"),x.get("val")] for x in (p0.get("stats") or []) if isinstance(x,dict)][:14]}
    rep["ok"]=sum(1 for x in rep["etapes"] if x.get("ok")); rep["total"]=len(rep["etapes"])
    return rep
def khl_text(rep):
    L=["RAPPORT KHL - PépiStat - "+datetime.now(FUSEAU).strftime("%d/%m/%Y %H:%M")+" - "+str(rep.get("ok"))+"/"+str(rep.get("total"))+" etapes OK"]
    for x in rep["etapes"]:
        L.append("== "+x["nom"]+" | "+x["url"]+" | http "+str(x.get("http"))+" | "+str(x.get("ms"))+" ms | "+("OK" if x.get("ok") else "ECHEC"))
        for k in ("erreur","texte"):
            if x.get(k): L.append(k+": "+x[k])
        if x.get("n") is not None: L.append("elements: "+str(x["n"]))
        if x.get("forme") is not None: L.append("forme: "+json.dumps(x["forme"],ensure_ascii=False)[:1600])
        if x.get("exemple"): L.append("exemple: "+x["exemple"])
    r=dict(rep.get("resume") or {}); r.pop("logos",None)
    L.append("resume: "+json.dumps(r,ensure_ascii=False,default=str)[:2500])
    return "\n".join(L)[:15000]
_kd={"t":0.0,"d":None}; _lk_kd=threading.Lock()
# ===================== DIAGNOSTIC LIIGA (hockey finlandais) =====================
LIIGA="https://liiga.fi/api/v2"
LIIGA_UA={"User-Agent":"hockey-analyzer/1.0 (+site perso)","Accept":"application/json"}
def liiga_season(d=None):
    d=d or datetime.now(FUSEAU)
    return d.year+1 if d.month>=7 else d.year
def liiga_probe(name,path,params=None,essai=False):
    t=time.time(); st={"nom":name,"url":path+("?"+urllib.parse.urlencode(params) if params else "")}
    if essai: st["essai"]=True
    try:
        r=reseau.get(LIIGA+path,params=params,headers=LIIGA_UA,timeout=25)
        st["http"]=r.status_code; st["ms"]=int((time.time()-t)*1000); st["ko"]=len(r.content)//1024
        try: j=r.json()
        except Exception:
            st["ok"]=False; st["texte"]=(getattr(r,"text","") or "")[:200]; return st,None
        st["ok"]=(r.status_code==200 and j is not None); return st,j
    except Exception as e:
        st["ok"]=False; st["ms"]=int((time.time()-t)*1000); st["erreur"]=(type(e).__name__+": "+str(e))[:220]; return st,None
def liiga_diag_page(rep,titre="Diagnostic Liiga",relance="/liiga/diag?force=1"):
    def e(x): return str(x).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    R=rep.get("resume") or {}; et=rep.get("etapes") or []
    ko=[x for x in et if not x.get("ok") and not x.get("essai")]
    if rep.get("erreur"): tete="<p class='ko'><b>Le diagnostic n&#39;a pas pu tourner :</b> "+e(rep["erreur"])+"</p>"
    elif not et: tete="<p class='ko'><b>Aucune reponse de liiga.fi.</b></p>"
    elif ko: tete="<p class='ko'><b>"+str(rep.get("ok",0))+" etape(s) sur "+str(rep.get("total",0))+" ont fonctionne.</b> Bloque sur : "+e(ko[0].get("nom",""))+" ("+e(ko[0].get("erreur") or ("HTTP "+str(ko[0].get("http"))))+")</p>"
    else: tete="<p class='ok'><b>&#10003; Tout fonctionne : "+str(rep.get("ok",0))+" etapes sur "+str(rep.get("total",0))+".</b></p>"
    li=""
    for x in et:
        mk="&#10003;" if x.get("ok") else "&#9888;"
        cl="ok" if x.get("ok") else ("wait" if x.get("essai") else "ko")
        info=str(x.get("ms","?"))+" ms"+((" &middot; "+str(x.get("ko"))+" Ko") if x.get("ko") else "")
        li+="<tr><td class='"+cl+"'>"+mk+" "+e(x.get("nom",""))+(" <small>(essai)</small>" if x.get("essai") else "")+"</td><td>"+(("HTTP "+str(x.get("http"))) if x.get("http") else e(x.get("erreur","")[:40]))+"<br><small>"+info+"</small></td></tr>"
    res=""
    for k,v in list(rep.get("lignes") or [])+[("Saison",rep.get("saison")),("Equipes",R.get("equipes")),("Matchs",R.get("matchs")),("Joueurs",R.get("joueurs")),("Matchs des séries",R.get("matchs_series")),("Buts sur la feuille",(R.get("feuille") or {}).get("buts"))]:
        if v is not None: res+="<tr><td>"+k+"</td><td><b>"+e(v)+"</b></td></tr>"
    j=json.dumps(rep,ensure_ascii=False,indent=1)
    return ("<!doctype html><html lang='fr'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>"
     "<title>"+titre+"</title><style>*{box-sizing:border-box}body{margin:0;padding:14px;background:#0b1b2b;color:#eaf2fa;font-family:-apple-system,Segoe UI,Roboto,sans-serif;overflow-wrap:break-word}"
     ".c{max-width:600px;margin:0 auto}h1{font-size:21px;margin:0 0 10px}p{line-height:1.5}.ok{color:#5ed08a}.ko{color:#ff8e8e}.wait{color:#b9c8d8}"
     "table{width:100%;table-layout:fixed;border-collapse:collapse;margin:10px 0;font-size:14px}td{padding:7px 5px;border-bottom:1px solid #1e3245;vertical-align:top;word-break:break-word}"
     "td:last-child{text-align:right;color:#b9c8d8;width:40%}small{color:#8ea3b8}"
     "button{width:100%;padding:15px;font-size:16px;font-weight:700;border:0;border-radius:10px;background:#2f6fd0;color:#fff;margin:6px 0}"
     "textarea{width:100%;height:150px;background:#07121d;color:#9fd6b4;border:1px solid #244;border-radius:8px;font-family:monospace;font-size:10px;padding:8px}"
     "a{color:#7fb8ff}</style></head><body><div class='c'><h1>"+titre+"</h1>"+tete+
     "<table>"+li+"</table>"+("<table>"+res+"</table>" if res else "")+("<p><small>"+e(rep["note"])+"</small></p>" if rep.get("note") else "")+
     "<button id='b'>&#128203; Tout copier</button>"
     "<p><small>Touche le bouton, puis colle le resultat dans la conversation avec Claude.</small></p>"
     "<textarea id='j' readonly>"+e(j)+"</textarea>"
     "<p><a href='/'>&larr; Retour au site</a> &middot; <a href='"+relance+"'>Relancer</a></p>"
     "<script>document.getElementById('b').onclick=function(){var t=document.getElementById('j');t.select();t.setSelectionRange(0,999999);"
     "var o=document.getElementById('b');var f=function(){try{document.execCommand('copy');o.textContent='Copie !';}catch(e){o.textContent='Selectionne le texte en dessous et copie-le';}};try{navigator.clipboard.writeText(t.value).then(function(){o.textContent='Copie !';},f);}catch(e){f();}"
     "};</script></div></body></html>")
def liiga_diag():
    S_=liiga_season(); rep={"saison":S_,"etapes":[],"resume":{}}; R=rep["resume"]
    def add(st,j,n=900):
        first=j
        if isinstance(j,list): st["n"]=len(j); first=j[0] if j else None
        elif isinstance(j,dict): st["cles"]=list(j.keys())[:25]
        st["forme"]=khl_shape(first) if first is not None else None
        st["exemple"]=json.dumps(first,ensure_ascii=False,default=str)[:n] if first is not None else None
        rep["etapes"].append(st); return j
    st,j=liiga_probe("Classement","/standings/",{"season":S_}); sta=add(st,j)
    rows=None
    if isinstance(sta,dict):
        for k in ("season","runkosarja","standings","teams"):
            if isinstance(sta.get(k),list) and sta[k]: rows=sta[k]; R["cle_classement"]=k; break
    elif isinstance(sta,list): rows=sta; R["cle_classement"]="(racine)"
    if rows:
        R["equipes"]=len(rows)
        R["exemple_equipes"]=[{"id":t.get("teamId"),"nom":t.get("teamName"),"rang":t.get("ranking"),"mj":t.get("games"),"v":t.get("wins"),
                               "vp":t.get("overtimeWins"),"dp":t.get("overtimeLosses"),"d":t.get("losses"),"bp":t.get("goals"),
                               "bc":t.get("goalsAgainst"),"pts":t.get("points"),"logo":(t.get("teamLogos") or {}).get("darkBg") if isinstance(t.get("teamLogos"),dict) else t.get("teamLogos")}
                              for t in rows[:16] if isinstance(t,dict)]
    st,j=liiga_probe("Matchs de la saison","/games",{"tournament":"runkosarja","season":S_}); gms=add(st,j,700)
    st,j=liiga_probe("Matchs des séries (playoffs, de mi-mars à mai)","/games",{"tournament":"playoffs","season":S_},essai=True); gps=add(st,j,300)
    GS=[g for g in gps if isinstance(g,dict)] if isinstance(gps,list) else []
    R["matchs_series"]=len(GS)
    if GS:
        tr={}
        for g in GS: tr["tour "+str(g.get("playOffPhase") or "?")]=tr.get("tour "+str(g.get("playOffPhase") or "?"),0)+1
        R["series_par_tour"]=tr; R["series_termines"]=sum(1 for g in GS if g.get("ended"))
    L=[g for g in gms if isinstance(g,dict)] if isinstance(gms,list) else []
    fin=None; live=None; nxt=None
    if L:
        R["matchs"]=len(L); series={}
        for g in L:
            series[g.get("serie") or "?"]=series.get(g.get("serie") or "?",0)+1
            if g.get("ended"): fin=g
            elif g.get("started"): live=live or g
            elif nxt is None: nxt=g
        R["series"]=series
        def gs(g):
            h=g.get("homeTeam") or {}; a=g.get("awayTeam") or {}
            return {"id":g.get("id"),"saison":g.get("season"),"dom":h.get("teamName"),"ext":a.get("teamName"),
                    "score":str(h.get("goals"))+"-"+str(a.get("goals")),"debut":g.get("start"),"commence":g.get("started"),
                    "fini":g.get("ended"),"type_fin":g.get("finishedType"),"patinoire":(g.get("iceRink") or {}).get("name") if isinstance(g.get("iceRink"),dict) else g.get("iceRink")}
        if fin: R["dernier_termine"]=gs(fin)
        if live: R["en_cours"]=gs(live)
        if nxt: R["prochain"]=gs(nxt)
    ref=live or fin
    if ref and ref.get("id") is not None:
        sid=ref.get("season") or S_
        st,j=liiga_probe("Feuille d'un match","/games/"+str(sid)+"/"+str(ref["id"])); det=add(st,j,1200)
        if isinstance(det,dict):
            g=det.get("game") if isinstance(det.get("game"),dict) else det
            h=g.get("homeTeam") or {}; a=g.get("awayTeam") or {}
            gl=[x for x in (h.get("goalEvents") or [])+(a.get("goalEvents") or []) if isinstance(x,dict)]
            pe=[x for x in (h.get("penaltyEvents") or [])+(a.get("penaltyEvents") or []) if isinstance(x,dict)]
            pl=(det.get("homeTeamPlayers") or [])+(det.get("awayTeamPlayers") or [])
            g0=gl[0] if gl else None
            def nom(p): return ((p or {}).get("firstName") or "")+" "+((p or {}).get("lastName") or "")
            R["feuille"]={"periode":g.get("currentPeriod"),"periodes":len(g.get("periods") or []),"buts":len(gl),"penalites":len(pe),
                          "joueurs_listes":len(pl),"tirs_au_but":len(g.get("winningShotCompetitionEvents") or []),
                          "pp_dom":h.get("powerplayInstances"),"ppb_dom":h.get("powerplayGoals"),
                          "premier_but":{"buteur":nom(g0.get("scorerPlayer")),"id_buteur":g0.get("scorerPlayerId"),
                                         "passeurs":[nom(x) for x in (g0.get("assistantPlayers") or []) if isinstance(x,dict)],
                                         "ids_passeurs":[x.get("playerId") or x.get("id") for x in (g0.get("assistantPlayers") or []) if isinstance(x,dict)],
                                         "periode":g0.get("period"),"temps":g0.get("gameTime"),"types":g0.get("goalTypes")} if g0 else None,
                          "exemple_joueur":{k:v for k,v in (pl[0] or {}).items() if k in ("id","firstName","lastName","jersey","role","picture","image","dateOfBirth","nationality","height","weight")} if pl and isinstance(pl[0],dict) else None}
        st,j=liiga_probe("Statistiques d'un match","/games/stats/"+str(sid)+"/"+str(ref["id"]),None,True); add(st,j,500)
    st,j=liiga_probe("Statistiques des joueurs","/players/stats/summed/"+str(S_)+"/"+str(S_)+"/runkosarja/true",{"dataType":"basicStats"}); ps=add(st,j,900)
    P=[p for p in ps if isinstance(p,dict)] if isinstance(ps,list) else (ps.get("players") if isinstance(ps,dict) and isinstance(ps.get("players"),list) else [])
    if P:
        R["joueurs"]=len(P); R["gardiens"]=sum(1 for p in P if p.get("goalkeeper"))
        top=sorted([p for p in P if not p.get("goalkeeper")],key=lambda p:-(p.get("points") or 0))[:5]
        R["meilleurs"]=[{"id":p.get("playerId"),"nom":(p.get("firstName") or "")+" "+(p.get("lastName") or ""),"eq":p.get("teamShortName") or p.get("teamId"),
                         "mj":p.get("games"),"b":p.get("goals"),"pa":p.get("assists"),"pts":p.get("points"),"tirs":p.get("shots"),"pm":p.get("plusMinus"),
                         "photo":p.get("picture") or p.get("image") or p.get("playerImage")} for p in top]
        R["champs_joueur"]=sorted(list(P[0].keys()))[:60]
        pid=(top[0].get("playerId") or top[0].get("id")) if top else None
        if pid:
            for nm,pa,pr in (("Essai fiche joueur 1","/players/info",{"playerId":pid}),("Essai fiche joueur 2","/players/"+str(pid),None)):
                st,j=liiga_probe(nm,pa,pr,True); add(st,j,500)
    rep["ok"]=sum(1 for e in rep["etapes"] if e.get("ok") and not e.get("essai"))
    rep["total"]=sum(1 for e in rep["etapes"] if not e.get("essai"))
    return rep
_ld={"t":0.0,"d":None}; _lk_ld=threading.Lock()
def liiga_diag_cached(force=False):
    if not force and _ld["d"] is not None and time.time()-_ld["t"]<600: return _ld["d"]
    with _lk_ld:
        if not force and _ld["d"] is not None and time.time()-_ld["t"]<600: return _ld["d"]
        try: _ld["d"]=liiga_diag()
        except Exception as e:
            _ld["d"]={"erreur":(type(e).__name__+": "+str(e))[:300],"etapes":[],"resume":{}}
        _ld["t"]=time.time(); return _ld["d"]
def khl_diag_cached(force=False):
    if not force and _kd["d"] is not None and time.time()-_kd["t"]<600: return _kd["d"]
    with _lk_kd:
        if not force and _kd["d"] is not None and time.time()-_kd["t"]<600: return _kd["d"]
        try: rp=khl_diag()
        except Exception as e: rp={"etapes":[{"nom":"Test","url":"","ok":False,"erreur":(type(e).__name__+": "+str(e))[:220]}],"resume":{},"ok":0,"total":1}
        out={"ok":True,"rep":rp,"text":khl_text(rp)}; _kd["d"]=out; _kd["t"]=time.time(); return out

# ===================== KHL : menus complets (donnees de l'appli mobile officielle) =====================
try:
    MSK=ZoneInfo("Europe/Moscow")
except Exception:
    MSK=timezone(timedelta(hours=3))
def kget(path,params,timeout=15,tries=2):
    err=None
    for i in range(tries):
        try:
            r=reseau.get(KHL_API+path,params=params,headers=KHL_UA,timeout=timeout)
            if r.status_code==200: return r.json()
            err=Exception("HTTP "+str(r.status_code)+" sur "+path)
            if r.status_code in (400,404): break
        except Exception as e:
            err=e
        if i<tries-1: time.sleep(0.8)
    raise err
def kl(x):
    u=khl_unwrap(x)
    return [i for i in u if isinstance(i,dict)] if isinstance(u,list) else []
def kd(x):
    u=khl_unwrap(x); return u if isinstance(u,dict) else {}
def kstat(lst):
    if isinstance(lst,dict): return {str(k):(v.get("val") if isinstance(v,dict) else v) for k,v in lst.items()}
    out={}
    for x in lst or []:
        x=khl_unwrap(x)
        if isinstance(x,dict) and x.get("id") is not None: out[str(x["id"])]=x.get("val")
    return out
def kstat_list(lst):
    out=[]
    if isinstance(lst,dict): return [{"id":k,"t":"","v":v} for k,v in kstat(lst).items()]
    for x in lst or []:
        x=khl_unwrap(x)
        if isinstance(x,dict) and x.get("id") is not None: out.append({"id":str(x["id"]),"t":x.get("title") or "","v":x.get("val")})
    return out
def knum(v,d=0.0):
    try: return float(v)
    except Exception: return d
def kscore(sc):
    try:
        a,b=str(sc).split(":"); return int(a),int(b)
    except Exception:
        return None
def kfin(e):
    s_=e.get("scores") or {}
    b=kscore(s_.get("bullitt")); o=kscore(s_.get("overtime"))
    if b and sum(b)>0: return "SO"
    if o and sum(o)>0: return "OT"
    return ""
def kclock(per,t):
    try: per=int(per); t=int(knum(t))
    except Exception: return ""
    x=t-(per-1)*1200 if 1<=per<=4 else t-3600-(per-4)*1200
    if x<0 or x>1200: x=t%1200
    return "%02d:%02d"%(x//60,x%60)
def ktoi(v):
    v=knum(v,-1)
    if v<=0: return ""
    s=int(v) if v>=200 else int(round(v*60))
    return "%d:%02d"%(s//60,s%60)
def kstart(e):
    v=knum(e.get("start_at")) or knum(e.get("event_start_at"))
    return v/1000.0 if v>1e12 else v
def kday(t): return datetime.fromtimestamp(t,MSK).strftime("%Y-%m-%d")
def kcodes(teams):
    codes={}; used=set()
    for t in teams:
        nm=t.get("name") or "?"; w=nm.split()
        base=w[0].upper() if (len(w)==1 and len(w[0])<=4) else "".join(ch for ch in nm.upper() if ch.isalpha())[:3]
        base=base or "KHL"; c=base; i=2
        while c in used: c=base[:3]+str(i); i+=1
        used.add(c); codes[str(t.get("id"))]=c
    return codes
def k_per(e):
    """(tiers-temps, pause) : pendant une pause la KHL ecrit 10 ; le dernier tiers-temps joue est celui qui a deja un score."""
    p=e.get("period")
    if not isinstance(p,int) or p<6: return p,0
    s=e.get("scores") or {}; return max(1,sum(1 for k in ("first_period","second_period","third_period","overtime") if s.get(k) is not None)),1
def k_ev(e,codes):
    a=e.get("team_a") or {}; b=e.get("team_b") or {}; sc=kscore(e.get("score")); st=e.get("game_state_key") or ""; per,pz=k_per(e)
    return {"id":e.get("id"),"dom":codes.get(str(a.get("id")),str(a.get("name"))),"ext":codes.get(str(b.get("id")),str(b.get("name"))),"sd":sc[0] if sc else 0,"se":sc[1] if sc else 0,"st":st,"per":per,"pz":pz,"t":kstart(e),"fin":kfin(e) if st=="finished" else ""}
def k_events(stage,t0,t1):
    out=[]; seen=set(); page=1
    def one(pg):
        P={"locale":"en","q[start_at_gt_time_from_unixtime]":int(t0),"q[start_at_lt_time_from_unixtime]":int(t1),"order_direction":"asc","page":pg}
        if stage: P["stage_id"]=stage
        return kl(kget("/events_v2.json",P))
    while page<=24:
        with ThreadPoolExecutor(max_workers=4) as ex:
            res=list(ex.map(one,range(page,page+4)))
        stop=False; new=0
        for L in res:
            for e in L:
                if isinstance(e.get("team_a"),dict) and isinstance(e.get("team_b"),dict) and e.get("id") not in seen:
                    seen.add(e.get("id")); out.append(e); new+=1
            if len(L)<16: stop=True
        if stop or new==0: break
        page+=4
    out.sort(key=kstart)
    return out
def k_svpct(st):
    for k in ("sv_pct","svp","save_pct"):
        if st.get(k) not in (None,""):
            v=knum(st.get(k)); return v/100.0 if v>1 else v
    sv=knum(st.get("sv")); ga=knum(st.get("ga"))
    return sv/(sv+ga) if sv+ga>0 else None
# les chiffres de saison des joueurs : une grosse demande par equipe, que la source met du temps a donner.
# On garde la derniere reponse de chaque joueur (en memoire et en base) ; on ne la redemande que si son equipe a rejoue.
_KPL={"d":None,"sv":0.0,"lot":8}; _lk_kpl=threading.Lock()
def _kpl_lire():
    with _lk_kpl:
        if _KPL["d"] is None:
            _KPL["d"]={}; ouvre=lambda z: json.loads(gzip.decompress(base64.b64decode(z)).decode())
            try:                                   # au tout premier demarrage : les chiffres livres avec le site
                with open(os.path.join(_ICI or ".","khl_depart.json"),encoding="utf-8") as f: _KPL["d"]=ouvre(json.load(f)["z"])
            except Exception as e: print("khl_depart.json KO",type(e).__name__)
            try:
                v=_kv_get("khl:pj"); z=v[0].get("z") if v and isinstance(v[0],dict) else None
                for i,x in (ouvre(z) if z else {}).items():
                    if x["t"]>(_KPL["d"].get(i) or {"t":0})["t"]: _KPL["d"][i]=x
            except Exception as e: print("chiffres KHL gardes KO",type(e).__name__,e)
        return _KPL["d"]
def _kpl_garder():
    try:
        with _lk_kpl: d=dict((k,v) for k,v in _KPL["d"].items() if time.time()-v["t"]<40*86400)
        _kv_set("khl:pj",{"z":base64.b64encode(gzip.compress(json.dumps(d,separators=(",",":"),ensure_ascii=False).encode(),6)).decode()}); _KPL["sv"]=time.time()
    except Exception as e: print("chiffres KHL a garder KO",type(e).__name__,e)
def _kpl_leger(p):
    """une fiche joueur sans les textes inutiles (articles, titres des statistiques)"""
    sc=p.get("seasons_count") if isinstance(p.get("seasons_count"),dict) else {}
    return {"id":p.get("id"),"role_key":p.get("role_key"),"age":p.get("age"),"birthday":p.get("birthday"),"height":p.get("height"),"weight":p.get("weight"),"stick":p.get("stick") or "",
            "stats":{k:v for k,v in kstat(p.get("stats")).items() if k not in ("top_speed","time_on_ice","distance_travelled","sft_avg","sds","pim_avg")},"seasons_count":{"khl":sc.get("khl")},"teams":[{k:x.get(k) for k in ("name","location","seasons","image")} for x in kl(p.get("teams"))][:8]}
def k_core():
    d=kd(kget("/data.json",{"locale":"en"}))
    stage=d.get("current_stage_id"); sinfo={}
    for x in d.get("stages_v2") or []:
        x=khl_unwrap(x)
        if isinstance(x,dict) and x.get("id")==stage: sinfo=x
    P={"locale":"en"}
    if stage: P["stage_id"]=stage
    teams=kl(kget("/teams_v2.json",dict(P)))
    if not teams: raise Exception("aucune equipe KHL recue")
    def tdet(t):
        try:
            q=dict(P); q["id"]=t["id"]; x=kd(kget("/team_v2.json",q))
            return {"stats":x.get("stats") or [],"players":kl(x.get("players")),"coach":((x.get("head_coach") or {}).get("name") if isinstance(x.get("head_coach"),dict) else None),"arena":((x.get("arena") or {}).get("name") if isinstance(x.get("arena"),dict) else None)}
        except Exception as e:
            print("equipe KHL KO",t.get("name"),e); return None
    with ThreadPoolExecutor(max_workers=6) as ex:
        dets=list(ex.map(tdet,teams))
    now=time.time()
    evs=k_events(stage,now-35*86400,now+9*86400)
    ordre={}                                      # les equipes qui jouent bientot d'abord
    for e in sorted((x for x in evs if knum(kstart(x))>now-21600),key=lambda x:knum(kstart(x))):
        for z in ("team_a","team_b"): ordre.setdefault(str((e.get(z) or {}).get("id")),len(ordre))
    G=_kpl_lire(); lim=time.time()+(150 if _kc["d"] is not None else 25); neuf=[0]      # premiere visite : on ne la fait pas attendre
    def pbatch(z):
        """les fiches des joueurs d'une equipe, par petits paquets (la source n'en donne jamais plus de 16 a la fois ; lente : on en demande moins)"""
        t,td=z; ids=[str(x.get("id")) for x in (td or {}).get("players",[]) if x.get("id")]
        if not ids: return None,False
        sg=str(stage)+"|"+str(kstat((td or {}).get("stats")).get("gp")); ok=True
        vieux=[i for i in ids if (G.get(i) or {}).get("s")!=sg or time.time()-G[i]["t"]>43200]
        while vieux:
            if time.time()>lim: ok=False; break          # trop long : la suite au prochain passage
            lot=vieux[:_KPL["lot"]]; vieux=vieux[len(lot):]; t0=time.time()
            try:
                q=dict(P); q["q[id_in][]"]=lot; L={str(p.get("id")):_kpl_leger(p) for p in kl(kget("/players_v2.json",q,timeout=30,tries=1))}
                if not L: raise Exception("reponse vide")
                with _lk_kpl:
                    for i in lot: G[i]={"t":time.time(),"s":sg,"p":L.get(i)}
                neuf[0]+=1; dt=time.time()-t0
                if dt<5: _KPL["lot"]=min(15,_KPL["lot"]+2)
                elif dt>14: _KPL["lot"]=max(3,_KPL["lot"]-2)
            except Exception as e:
                print("joueurs KHL KO",t.get("name"),len(lot),type(e).__name__); ok=False; _KPL["lot"]=max(3,_KPL["lot"]//2)
        # une autre saison : ces chiffres ne valent plus
        return [G[i]["p"] for i in ids if i in G and G[i].get("p") and G[i]["s"].split("|")[0]==str(stage)],ok
    Z=sorted(zip(teams,dets),key=lambda z:ordre.get(str(z[0].get("id")),99))
    with ThreadPoolExecutor(max_workers=2) as ex:
        R_={str(z[0].get("id")):r for z,r in zip(Z,ex.map(pbatch,Z))}
    pls=[R_[str(t.get("id"))][0] for t in teams]; fini=all(r[1] for r in R_.values())
    if neuf[0] and (fini or time.time()-_KPL["sv"]>300): _kpl_garder()
    return {"stage":stage,"sinfo":sinfo,"teams":teams,"dets":[x or {} for x in dets],"pls":[x or [] for x in pls],"evs":evs,"full":all(x is not None for x in dets) and fini}
def k_player(r,p,code):
    role=(p.get("role_key") or r.get("role_key") or "")
    sc=p.get("seasons_count") if isinstance(p.get("seasons_count"),dict) else {}
    return {"id":str(r.get("id") or p.get("id")),"n":p.get("name") or r.get("name") or "?","t":code,"pos":"G" if role.startswith("goal") else ("D" if role.startswith("def") else "F"),
            "no":p.get("shirt_number") if p.get("shirt_number") is not None else r.get("shirt_number"),"ph":p.get("image") or r.get("image") or "","flag":p.get("flag_image_url") or r.get("flag_image_url") or "",
            "c":p.get("country") or r.get("country") or "","age":p.get("age"),"bd":p.get("birthday"),"cm":p.get("height"),"kg":p.get("weight"),"stick":p.get("stick") or "",
            "stats":kstat_list(p.get("stats")),"g":r.get("g"),"a":r.get("a"),"nk":sc.get("khl"),
            "clubs":[{"n":x.get("name") or "","ville":x.get("location") or "","s":x.get("seasons") or "","img":x.get("image") or ""} for x in kl(p.get("teams"))]}
def k_build(core):
    teams=core["teams"]; codes=kcodes(teams)
    games=[k_ev(e,codes) for e in core["evs"]]; fin=[g for g in games if g["st"]=="finished"]
    hd={}; ad={}
    for g in fin:
        for box,c_,pour,contre in ((hd,g["dom"],g["sd"],g["se"]),(ad,g["ext"],g["se"],g["sd"])):
            b=box.setdefault(c_,[0,0,0]); b[0]+=1; b[1]+=pour; b[2]+=contre
    try: rmk=repos_map([(kday(g["t"]),g["dom"],g["ext"]) for g in games])
    except Exception: rmk={}
    eq={}; cl={}; players={}; tid={}
    for t,td,pl in zip(teams,core["dets"],core["pls"]):
        c=codes[str(t.get("id"))]; tid[c]=str(t.get("id")); st=kstat(td.get("stats"))
        gp=int(knum(st.get("gp"))); w=int(knum(st.get("w"))); l=int(knum(st.get("l"))); gf=int(knum(st.get("gf"))); ga=int(knum(st.get("ga")))
        mine=[g for g in fin if c in (g["dom"],g["ext"])][-10:]; l10v=l10d=l10dp=0; last=[]
        for g in mine:
            ts,os_=(g["sd"],g["se"]) if g["dom"]==c else (g["se"],g["sd"])
            if ts>os_: l10v+=1
            elif g["fin"]: l10dp+=1
            else: l10d+=1
            last.append({"win":ts>os_,"ts":ts,"os":os_,"opp":g["ext"] if g["dom"]==c else g["dom"]})
        serie=""
        if last:
            k=0; wv=last[-1]["win"]
            for x in reversed(last):
                if x["win"]!=wv: break
                k+=1
            serie=("V" if wv else "D")+str(k)
        eq[c]={"id":str(t.get("id")),"nom":t.get("name") or c,"ville":t.get("location") or "","logo":t.get("image") or "","conf":t.get("conference") or "","div":t.get("division") or "",
               "gp":gp,"v":w,"d":l,"dp":max(0,gp-w-l),"pts":int(knum(st.get("pts"))),"gf":gf,"ga":ga,"bpm":gf/gp if gp else 0,"bcm":ga/gp if gp else 0,
               "l10v":l10v,"l10d":l10d,"l10dp":l10dp,"serie":serie,"last5":last[-5:][::-1],"coach":td.get("coach"),"arena":td.get("arena"),"hgp":hd.get(c,[0])[0] or None,"hgf":hd.get(c,[0,0,0])[1],"hga":hd.get(c,[0,0,0])[2],"agp":ad.get(c,[0])[0] or None,"agf":ad.get(c,[0,0,0])[1],"aga":ad.get(c,[0,0,0])[2]}
        det={str(p.get("id")):p for p in pl}; sk=[]; gk=None
        for r in td.get("players") or []:
            pid=str(r.get("id")); p=det.get(pid) or {}; P_=k_player(r,p,c); players[pid]=P_
            pst=kstat(p.get("stats")); pgp=knum(pst.get("gp")) or float(gp)
            if P_["pos"]=="G":
                pgp=knum(pst.get("gp"))      # un gardien qui n'a pas joue (3e gardien) n'est pas le titulaire
                if pgp>0 and (gk is None or pgp>gk["gp"]): gk={"nom":P_["n"],"arret":k_svpct(pst),"gp":pgp,"id":pid}
                continue
            g_=knum(pst.get("g"),knum(r.get("g"))); a_=knum(pst.get("a"),knum(r.get("a")))
            if pgp<=0: continue
            sk.append({"nom":P_["n"],"pts":g_+a_,"pos":P_["pos"],"but":round((1-math.exp(-(g_/pgp)))*100),"passe":round((1-math.exp(-(a_/pgp)))*100),"point":round((1-math.exp(-((g_+a_)/pgp)))*100),"rg":g_/pgp,"ra":a_/pgp,"rp":(g_+a_)/pgp,"id":pid,"mj":int(pgp)})
        fwa=sorted([x for x in sk if x["pos"]=="F"],key=lambda z:-z["pts"]); dfa=sorted([x for x in sk if x["pos"]=="D"],key=lambda z:-z["pts"])
        fw=fwa[:12]; df=dfa[:6]
        for x in fw+df: x.pop("mj",None)
        tr=["1er trio","2e trio","3e trio","4e trio"]; pa=["1re paire","2e paire","3e paire"]
        for i,x in enumerate(fw): x["poste"]="Att, "+tr[min(i//3,3)]
        for i,x in enumerate(df): x["poste"]="Def, "+pa[min(i//2,2)]
        cl[c]={"sk":fw+df,"g":gk,"sx":fwa[12:]+dfa[6:]}      # les autres joueurs : un % quand meme (affichage seulement)
    today=datetime.now(MSK).strftime("%Y-%m-%d"); days={}
    for g in games: days.setdefault(kday(g["t"]),[]).append(g)
    def ana(g,jour):
        dt=datetime.fromtimestamp(g["t"],FUSEAU)
        ex={"id":g["id"],"utc":datetime.fromtimestamp(g["t"],timezone.utc).isoformat(),"night":kday(g["t"])}
        if jour: ex["jour"]=JOURS[dt.weekday()]+" "+dt.strftime("%d/%m")
        j_=kday(g["t"])
        return analyse_match(g["dom"],g["ext"],dt.strftime("%H:%M"),eq,cl,ex,{"rd":rmk.get((g["dom"],j_)),"re":rmk.get((g["ext"],j_))},lg="khl")
    an=[ana(g,False) for g in days.get(today,[]) if g["dom"] in eq and g["ext"] in eq]
    av=[{"date":d_,"games":[ana(g,True) for g in days[d_] if g["dom"] in eq and g["ext"] in eq]} for d_ in sorted(x for x in days if x>today)[:2]]
    SEM["khl"]=[(g["dom"],g["ext"],datetime.fromtimestamp(g["t"],timezone.utc).isoformat()) for d_ in sorted(x for x in days if x>today)[2:12] for g in days[d_]]
    live=[{"id":g["id"],"ext":g["ext"],"dom":g["dom"],"se":g["se"],"sd":g["sd"],"etat":{"in_progress":"LIVE","finished":"FINAL"}.get(g["st"],"FUT"),"per":g["per"] if (g["per"] or 0)>0 else 0,"clock":"","goals":[]} for g in days.get(today,[])]
    sk_all=[p for p in players.values() if p["pos"]!="G"]
    def lead(k): return [{"prenom":"","nom":p["n"],"eq":p["t"],"val":int(knum(p.get(k))),"photo":p["ph"],"id":p["id"]} for p in sorted(sk_all,key=lambda p:-knum(p.get(k)))[:10]]
    poi=[{"prenom":"","nom":p["n"],"eq":p["t"],"val":int(knum(p.get("g"))+knum(p.get("a"))),"b":int(knum(p.get("g"))),"a":int(knum(p.get("a"))),"photo":p["ph"],"id":p["id"]}
         for p in sorted(sk_all,key=lambda p:(-knum(p.get("g"))-knum(p.get("a")),-knum(p.get("g"))))[:10]]
    s_=core["sinfo"] or {}
    if s_.get("type")=="playoff":
        for a_ in an+[g_ for d_ in av for g_ in d_["games"]]: a_["gt"]=3; a_["gtl"]="Séries"
    K={"night":today,"saison":(("Saison régulière" if s_.get("type")=="regular" else "Séries" if s_.get("type")=="playoff" else (s_.get("title") or ""))+" "+(s_.get("season") or "")).strip(),
       "eq":eq,"an":an,"av":av,"live":live,"but":lead("g"),"pas":lead("a"),"poi":poi,"maj":datetime.now(FUSEAU).strftime("%H:%M")}
    return {"K":K,"players":players,"games":games,"codes":codes,"tid":tid,"stage":core["stage"]}
_kc={"t":0.0,"d":None,"ttl":900,"fail":0.0,"err":""}; _lk_kc=threading.Lock()
# la derniere lecture complete du jour, gardee en base : apres un redemarrage la KHL est la tout de suite, meme si sa source est en panne
_kc_sv={"t":0.0}
def _kc_garder(d):
    if time.time()-_kc_sv["t"]<10800: return
    try:
        _kv_set("khl:der",{"n":d["K"]["night"],"z":base64.b64encode(gzip.compress(json.dumps(d,separators=(",",":"),ensure_ascii=False).encode(),6)).decode()}); _kc_sv["t"]=time.time()
    except Exception as e: print("KHL a garder KO",type(e).__name__,e)
def _kc_reprendre():
    try:
        v=_kv_get("khl:der")
        if not v or not isinstance(v[0],dict) or v[0].get("n")!=kday(time.time()): return      # un autre jour : les matchs ne seraient plus les bons
        d=json.loads(gzip.decompress(base64.b64decode(v[0]["z"])).decode())
        if _kc["d"] is None and d["K"]["eq"]: _kc["t"]=float(v[1]); _kc["d"]=d; _kc_sv["t"]=float(v[1]); print("KHL : reprise de la lecture de",d["K"].get("maj"))
    except Exception as e: print("KHL gardee KO",type(e).__name__,e)
def k_cached():
    c=_kc
    if c["d"] is None: _kc_reprendre()
    if c["d"] is not None and time.time()-c["t"]<c["ttl"]: return c["d"]
    if c["d"] is None and time.time()-c["fail"]<20: return None
    if c["d"] is not None:                        # deja des donnees : on les montre, et la suite se lit a cote (cela peut prendre une minute)
        if _lk_kc.acquire(blocking=False):
            try: threading.Thread(target=_k_lire,daemon=True).start()
            except Exception: _lk_kc.release()
        return c["d"]
    if rapide.en_visite(): rapide.a_cote("donnees khl",k_cached,5); return c["d"]      # au demarrage : 5 s au plus, puis la page redemande toute seule
    _lk_kc.acquire()
    if c["d"] is not None or time.time()-c["fail"]<20: _lk_kc.release(); return c["d"]
    _k_lire(); return c["d"]
def _k_suite():
    if _lk_kc.acquire(blocking=False): _k_lire()
def _k_lire():
    """lit la KHL ; le verrou est deja pris, on le rend a la fin"""
    c=_kc; fini=False
    try:
        core=k_core(); d=k_build(core); fini=core["full"]; c["ttl"]=900 if fini else 60; c["t"]=time.time(); c["d"]=d; c["err"]=""
    except Exception as e:
        print("KHL KO:",type(e).__name__,e); c["fail"]=time.time(); c["err"]=(type(e).__name__+": "+str(e))[:200]
        if c["d"] is not None: c["t"]=time.time()-c["ttl"]+60
    finally: _lk_kc.release()
    if fini: _kc_garder(c["d"])
    c["n"]=0 if fini else c.get("n",0)+1
    if not fini and c["n"]<=15:                   # il manque des joueurs : on continue tout seul, sans attendre une visite
        w=threading.Timer(21,_k_suite); w.daemon=True; w.start()
# ---- feuilles de match KHL (resume compact garde en memoire une fois le match fini) ----
_kev={}; _lk_kev=threading.Lock()
def k_reperes(det):
    """Les buts et penalites dont on connait l'heure reelle et le temps de jeu : [tiers-temps, minutes jouees, heure Unix] ; et le tiers-temps dont la derniere minute est annoncee."""
    L=[]
    for x in (det.get("goals") or [])+(det.get("violations") or []):
        if not isinstance(x,dict): continue
        try: L.append([int(x.get("period")),float(knum(x.get("time")))/60.0,float(knum((x.get("quote") or {}).get("start_ts")) or 0)/1000.0])
        except Exception: continue
    d=0
    for x in det.get("text_events") or []:
        if isinstance(x,dict) and x.get("type")=="info" and "\u043e\u0441\u043b\u0435\u0434\u043d\u044f\u044f \u043c\u0438\u043d\u0443\u0442\u0430" in str(x.get("text") or ""): d=max(d,int(x.get("period") or 0))
    return {"L":sorted(L,key=lambda z:z[1])[-8:],"d":d}
_kmn={}; K_RYTHME=1.85      # KHL : une minute de jeu dure 1,85 minute (mesure sur 235 paires de buts et penalites, 16 matchs)
def k_minute(g,dg,now=None):
    """KHL : la ligue ne publie pas de chrono. Les minutes jouees sont estimees depuis le dernier repere sur (debut du tiers-temps, but, penalite)."""
    now=now or time.time(); per=max(1,int(g.get("per") or 1)); fin=per*20.0 if per<4 else 65.0
    if g.get("pz"): _kmn[g["id"]]=(per+.5,None); return fin
    o=_kmn.get(g["id"])
    if not o or o[0]!=per:
        o=(per,now if o else None); _kmn[g["id"]]=o          # le debut du tiers-temps est connu si on suivait deja ce match
        if len(_kmn)>60: _kmn.pop(next(iter(_kmn)),None)
    deb=(per-1)*20.0 if per<5 else 65.0; rep=(dg or {}).get("rep") or {}; L=[z for z in rep.get("L") or [] if z[0]==per]; bas=max([deb]+[z[1] for z in L])
    A=[(o[1],deb)] if o[1] else ([(g["t"]+60,0.0)] if per==1 and g.get("t") else [])
    A+=[(z[2],z[1]) for z in L if z[2]>1e9 and z[2]<=now+60]; A=[z for z in A if z]
    if A: h,m=max(A); v=m+max(0.0,now-h)/60.0/K_RYTHME
    else: v=deb+(10.0 if per<4 else 2.5)
    if rep.get("d")==per: bas=max(bas,fin-1)
    return round(2*max(bas,min(v,fin-.5)))/2.0
def k_digest(det,codes):
    a=det.get("team_a") or {}; b=det.get("team_b") or {}; ia=str(a.get("id")); ib=str(b.get("id"))
    ca=codes.get(ia,a.get("name") or "?"); cb=codes.get(ib,b.get("name") or "?")
    def side_of(tid):
        tid=str(tid) if tid is not None else ""
        return "a" if tid==ia else ("b" if tid==ib else None)
    goals=[]; prev=(0,0)
    for g in det.get("goals") or []:
        if not isinstance(g,dict): continue
        au=g.get("author") or {}; sc=kscore(g.get("score")); sd=side_of(au.get("team_id"))
        if sd is None and sc: sd="a" if sc[0]>prev[0] else "b"
        if sc: prev=sc
        asl=[x for x in (g.get("assistants") or []) if isinstance(x,dict)]
        goals.append({"side":sd,"eq":ca if sd=="a" else cb,"j":au.get("name") or "?","no":au.get("shirt_number"),"a":[x.get("name") for x in asl if x.get("name")],"ano":[x.get("shirt_number") for x in asl],"per":g.get("period") or "","t":kclock(g.get("period"),g.get("time")),"str":str(g.get("status_abbr") or "").lower()})
    pens=[]
    for v in det.get("violations") or []:
        if not isinstance(v,dict): continue
        vi=v.get("violator") or {}; sd=side_of(vi.get("team_id") if vi.get("team_id") is not None else (vi.get("team") or {}).get("id"))
        pens.append({"eq":ca if sd=="a" else (cb if sd=="b" else ""),"j":vi.get("name") or "","type":str(v.get("penalty_reason") or "").lower(),"min":v.get("penalty_time") if v.get("penalty_time") is not None else "","per":v.get("period") or "","t":kclock(v.get("period"),v.get("time"))})
    pl={}
    for sd,tm in (("a",a),("b",b)):
        for p in tm.get("players") or []:
            p=khl_unwrap(p)
            if isinstance(p,dict) and p.get("id") is not None: pl[str(p["id"])]={"s":sd,"no":p.get("shirt_number"),"ms":kstat(p.get("match_stats"))}
    def pid_of(sd,no):
        if no is None: return None
        return next((k for k,v in pl.items() if v["s"]==sd and v["no"]==no),None)
    for g_ in goals:
        g_["id"]=pid_of(g_["side"],g_["no"]); g_["aid"]=[pid_of(g_["side"],n) for n in g_["ano"]]
    return {"goals":goals,"pens":pens,"players":pl,"rep":k_reperes(det),"shots":{"a":a.get("shots"),"b":b.get("shots")},"ppg":{"a":a.get("ppg"),"b":b.get("ppg")},"ppc":{"a":a.get("ppc"),"b":b.get("ppc")}}
def k_detail(eid,codes,keep):
    with _lk_kev:
        if eid in _kev: return _kev[eid]
    dg=k_digest(kd(kget("/event_v2.json",{"id":eid,"locale":"en"})),codes)
    if keep:
        with _lk_kev:
            _kev[eid]=dg
            if len(_kev)>800:
                for k in list(_kev.keys())[:200]: _kev.pop(k,None)
    return dg
def k_details(games,codes):
    def one(g):
        try: return k_detail(g["id"],codes,g["st"]=="finished")
        except Exception as e:
            print("feuille KHL KO",g["id"],e); return None
    with ThreadPoolExecutor(max_workers=4) as ex:
        return list(ex.map(one,games))
_klv={"t":0.0,"d":None}; _lk_klv=threading.Lock()
K_TTL_DIRECT=10     # pendant un match KHL : relu toutes les 10 s (25 s sinon)
def _klv_ttl():
    return K_TTL_DIRECT if any(g.get("etat")=="LIVE" for g in (_klv["d"] or [])) else 25
def k_live():
    if _klv["d"] is not None and time.time()-_klv["t"]<_klv_ttl(): return _klv["d"]
    if rapide.en_visite() and (_klv["d"] is not None or _kc["d"] is not None):
        rapide.a_cote("direct khl",k_live,0.7 if time.time()-_klv["t"]>60 else 0)
        return _klv["d"] if _klv["d"] is not None else _kc["d"]["K"].get("live")
    with _lk_klv:
        if _klv["d"] is not None and time.time()-_klv["t"]<_klv_ttl(): return _klv["d"]
        kc=k_cached()
        if not kc: return None
        n=datetime.now(MSK); d0=datetime(n.year,n.month,n.day,tzinfo=MSK).timestamp()
        try: evs=[k_ev(e,kc["codes"]) for e in k_events(kc["stage"],d0-60,d0+86400)]
        except Exception as e:
            print("live KHL KO",e); return _klv["d"]
        evs=[g for g in evs if kday(g["t"])==kc["K"]["night"]] or evs
        played=[g for g in evs if g["st"] in ("in_progress","finished")]
        digs=dict(zip([g["id"] for g in played],k_details(played,kc["codes"])))
        out=[]
        for g in evs:
            dg=digs.get(g["id"])
            out.append({"id":g["id"],"ext":g["ext"],"dom":g["dom"],"se":g["se"],"sd":g["sd"],"etat":{"in_progress":"LIVE","finished":"FINAL"}.get(g["st"],"FUT"),"per":g["per"] if (g["per"] or 0)>0 else 0,"clock":"00:00" if g.get("pz") and g["st"]=="in_progress" else "","fin":g["fin"],**({"em":k_minute(g,dg)} if g["st"]=="in_progress" else {}),**({"inter":1} if g.get("pz") and g["st"]=="in_progress" else {}),
                        "goals":[{"eq":x["eq"],"j":x["j"],"a":x["a"],"per":x["per"],"t":x["t"],"id":x.get("id"),"aid":x.get("aid") or [],**({"so":1} if x.get("str")=="so" else {})} for x in (dg["goals"] if dg else [])]})
        _klv["d"]=out; _klv["t"]=time.time(); return out
def k_last_games(kc,code,n=10):
    return [g for g in kc["games"] if g["st"]=="finished" and code in (g["dom"],g["ext"])][-n:]
_ktd={}
def k_team(code):
    c=_ktd.get(code)
    if c and time.time()-c[0]<300: return c[1]
    kc=k_cached()
    if not kc or code not in kc["K"]["eq"]: return None
    games=k_last_games(kc,code); digs=k_details(games,kc["codes"]); rows=[]
    for g,dg in zip(games,digs):
        home=g["dom"]==code; me="a" if home else "b"; op="b" if home else "a"; ts,os_=(g["sd"],g["se"]) if home else (g["se"],g["sd"])
        row={"date":kday(g["t"]),"opp":g["ext"] if home else g["dom"],"home":home,"tS":ts,"oS":os_,"win":ts>os_,"fin":g["fin"],"goals":[],"pens":[],"shots":None,"pp":None,"det":False,"dsrc":"KHL"}
        if dg:
            row["goals"]=[{"eq":x["eq"],"j":x["j"],"a":x["a"],"per":x["per"],"t":x["t"],"str":"pp" if "pp" in x["str"] else ""} for x in dg["goals"]]
            row["pens"]=dg["pens"]
            if dg["shots"][me] is not None: row["shots"]={"t":dg["shots"][me],"o":dg["shots"][op]}
            pg=dg["ppg"]; pc=dg["ppc"]
            row["pp"]={"t":pg[me] or 0,"o":pg[op] or 0,"c":(str(pg[me])+"/"+str(pc[me])) if (pg[me] is not None and pc[me] is not None) else None}
            row["det"]=True
        rows.append(row)
    rows.reverse(); _ktd[code]=(time.time(),rows); return rows
def k_players_index():
    kc=k_cached()
    if not kc: return None
    return [{"id":p["id"],"n":p["n"],"t":p["t"],"pos":p["pos"],"no":p["no"],"ph":p["ph"],"flag":p["flag"],"c":p["c"],"age":p["age"]} for p in kc["players"].values()]
_kpd={}
def k_player_detail(pid):
    c=_kpd.get(pid)
    if c and time.time()-c[0]<600: return c[1]
    kc=k_cached()
    if not kc or pid not in kc["players"]: return None
    P=dict(kc["players"][pid]); code=P["t"]; games=k_last_games(kc,code); digs=k_details(games,kc["codes"]); rows=[]
    for g,dg in zip(games,digs):
        if not dg or pid not in dg["players"]: continue
        me=dg["players"][pid]; sd=me["s"]; no=me["no"] if me["no"] is not None else P["no"]; ms=me["ms"]
        gl=sum(1 for x in dg["goals"] if x["side"]==sd and x.get("str")!="so" and ((no is not None and x["no"]==no) or (no is None and x["j"]==P["n"])))
        asg=sum(1 for x in dg["goals"] if x["side"]==sd and ((no is not None and no in x["ano"]) or P["n"] in x["a"]))
        home=g["dom"]==code; ts,os_=(g["sd"],g["se"]) if home else (g["se"],g["sd"])
        rows.append({"d":kday(g["t"]),"o":g["ext"] if home else g["dom"],"h":home,"g":gl,"a":asg,"p":gl+asg,"s":ms.get("shots"),"toi":ktoi(ms.get("toi")),"res":"V" if ts>os_ else "D","sc":"%d-%d"%(ts,os_),"fin":g["fin"]})
    rows.reverse(); P["games"]=rows; P["teamn"]=kc["K"]["eq"].get(code,{}).get("nom",code); P["teamlogo"]=kc["K"]["eq"].get(code,{}).get("logo","")
    _kpd[pid]=(time.time(),P); return P

# ===================== COMPTES ET JEU DES PRONOS (aucun argent en jeu) =====================
DB_URL=(os.environ.get("DATABASE_URL") or "").strip()
ADMIN_USER=(os.environ.get("ADMIN_USER") or "").strip().lower()
UNAME_RE=re.compile(r"^[A-Za-z0-9_.-]{3,20}$")
NIGHT_RE=re.compile(r"^\d{4}-\d{2}-\d{2}$")
SESS_DAYS=30; MAX_BUT=3; PW_ITER=200000
def utcnow(): return datetime.now(timezone.utc)
import rapide          # la vitesse : reponse immediate aux visiteurs, photos legeres
try: import carnet          # le carnet des vrais paris
except ImportError: carnet=None
try: import alertes         # mes joueurs et les alertes sur le telephone
except ImportError: alertes=None
try: import mentions        # bas de page et page /mentions (textes legaux)
except ImportError: mentions=None
try: import demandes        # « Demande a l'admin » : le chat avec l'admin
except ImportError: demandes=None
try: import pepites as recap_pep      # les pepites qui passent : recapitulatif et % de reussite
except ImportError: recap_pep=None
try: import jour            # aujourd'hui : tous les sports sur une page, et la recherche partout
except Exception as _e:
    jour=None; print("Page Aujourd'hui indisponible (jour.py) :",_e)
try: import envoi           # envoyer un ticket a un pote : lien court, apercu, page du pote
except ImportError: envoi=None
try: import reponses        # la barre de recherche qui repond aux questions (avec questions.py et lexique.py)
except Exception as _e:
    reponses=None; print("Recherche intelligente indisponible (reponses.py) :",_e)
try: import cartes          # le style « les cartes » : polices, couleurs des equipes, carte du jour
except ImportError: cartes=None
import tickets         # les tickets securite et fun, 3 par cote (hockey, NBA et foot)
import prix            # le juste prix, et quels paris paient le mieux (hockey, NBA et foot)
import gardiens        # les gardiens, cote a cote (NHL, KHL et foot)
import tirs            # les tirs du match : combien, quand, et qui (hockey et foot)
import mieux           # ameliore mon ticket : qui mettre a la place du pari le plus risque
import arret           # j'arrete mon ticket ou pas ? la chance de chaque pari en direct, et le juste prix
_ca_lk=threading.Lock()
HOCKEY_TABLES=("users","sessions","picks","visits","prev","pj","kv","prono","carnet","alertes","demandes","envois")
class Store:
    def __init__(self):
        self.lk=threading.RLock(); self.cx=None; self.ready=False; self.fail_t=0.0; self.err=""
        self.kind="postgres" if DB_URL.startswith(("postgres://","postgresql://")) else "sqlite"
        self.persistent=(self.kind=="postgres") or bool(os.environ.get("DB_PATH"))
        self.eco=None
        if self.kind=="postgres":     # MODE ECONOME (fichier econome.py) : copie locale, Neon lu au demarrage, sauvegarde toutes les heures
            try:
                import econome
                if econome.actif(): self.eco=econome.copie("hockey",os.path.join(os.environ.get("ECO_DOSSIER") or ".","eco_hockey.db"),HOCKEY_TABLES,self)
            except ImportError: pass
            except Exception as e: print("mode econome indisponible :",type(e).__name__)
        self.pg=(self.kind=="postgres" and self.eco is None)    # True : chaque requete part directement vers Postgres
    def _connect(self):
        if time.time()-self.fail_t<20: raise Exception("base injoignable, nouvel essai dans quelques secondes")
        try:
            if self.pg:
                import psycopg2
                cx=psycopg2.connect(DB_URL,connect_timeout=10); cx.autocommit=True
            else:
                import sqlite3
                if self.eco is not None and self.eco.preparer(): self.ready=False     # copie telechargee depuis Neon
                cx=sqlite3.connect(self.eco.chemin if self.eco is not None else (os.environ.get("DB_PATH") or "nhl_paris.db"),check_same_thread=False,timeout=10); cx.isolation_level=None
            self.cx=cx
            if not self.ready:
                self._schema(); self.ready=True
            if self.eco is not None: self.eco.apres_schema()
            self.err=""
        except Exception as e:
            if self.cx is not None:
                try: self.cx.close()
                except Exception: pass
            self.cx=None; self.fail_t=time.time(); self.err=str(e)[:200]
            print("base de donnees KO:",self.err); raise
    def _schema(self):
        pk="SERIAL PRIMARY KEY" if self.pg else "INTEGER PRIMARY KEY AUTOINCREMENT"
        for q in ("CREATE TABLE IF NOT EXISTS users(id "+pk+",uname TEXT NOT NULL,uname_lc TEXT NOT NULL UNIQUE,pw TEXT NOT NULL,created BIGINT NOT NULL,last_login BIGINT,last_seen BIGINT,logins INTEGER NOT NULL DEFAULT 0,device TEXT)",
                  "CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,user_id INTEGER NOT NULL,created BIGINT NOT NULL,expires BIGINT NOT NULL)",
                  "CREATE TABLE IF NOT EXISTS picks(id "+pk+",user_id INTEGER NOT NULL,night TEXT NOT NULL,kind TEXT NOT NULL,game_id BIGINT NOT NULL,sel TEXT NOT NULL,label TEXT NOT NULL,team TEXT,opp TEXT,prob INTEGER,cote REAL,start_utc TEXT,status TEXT NOT NULL DEFAULT 'attente',points INTEGER NOT NULL DEFAULT 0,created BIGINT NOT NULL,UNIQUE(user_id,kind,game_id,sel))",
                  "CREATE INDEX IF NOT EXISTS picks_night ON picks(night)",
                  "CREATE TABLE IF NOT EXISTS visits(day TEXT PRIMARY KEY,n INTEGER NOT NULL DEFAULT 0)",
                  "CREATE TABLE IF NOT EXISTS prev(lg TEXT NOT NULL,gid TEXT NOT NULL,night TEXT NOT NULL,dom TEXT,ext TEXT,pd INTEGER NOT NULL,res TEXT,created BIGINT NOT NULL,PRIMARY KEY(lg,gid))",
                  "CREATE INDEX IF NOT EXISTS prev_night ON prev(night)",
                  "CREATE TABLE IF NOT EXISTS pj(lg TEXT NOT NULL,gid TEXT NOT NULL,pid TEXT NOT NULL,night TEXT NOT NULL,mid TEXT,nom TEXT,eq TEXT,opp TEXT,dom INTEGER,pos TEXT,ln INTEGER,xg REAL,obcm REAL,osv REAL,rep INTEGER,orep INTEGER,pw INTEGER,pb INTEGER,pa INTEGER,pp INTEGER,g INTEGER,a INTEGER,jou INTEGER,created BIGINT NOT NULL,PRIMARY KEY(lg,gid,pid))",
                  "CREATE INDEX IF NOT EXISTS pj_att ON pj(jou,night)",
                  "CREATE TABLE IF NOT EXISTS carnet(user_id INTEGER PRIMARY KEY,js TEXT NOT NULL,maj BIGINT NOT NULL)",      # carnet des vrais paris (carnet.py)
                  "CREATE TABLE IF NOT EXISTS alertes(ep TEXT PRIMARY KEY,js TEXT NOT NULL,maj BIGINT NOT NULL)",      # telephones qui veulent des alertes (alertes.py)
                  *((demandes.TABLE,) if demandes is not None else ()),
                  *((envoi.TABLE,) if envoi is not None else ()),
                  "CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY,v TEXT NOT NULL,t BIGINT NOT NULL)",
                  "CREATE TABLE IF NOT EXISTS prono(lg TEXT NOT NULL,night TEXT NOT NULL,data TEXT NOT NULL,fige INTEGER NOT NULL DEFAULT 0,regle INTEGER NOT NULL DEFAULT 0,created BIGINT NOT NULL,maj BIGINT NOT NULL,PRIMARY KEY(lg,night))"):
            self._run(q)
        for c_ in ("pep","fb","fa","fp","cb","ca","cp"):     # cb, ca, cp : % final avant la correction automatique     # fb, fa, fp : % final NHL (but, passe, point) affiche sur les cartes
            try: self._run("ALTER TABLE pj ADD COLUMN IF NOT EXISTS "+c_+" INTEGER" if self.pg else "ALTER TABLE pj ADD COLUMN "+c_+" INTEGER")
            except Exception: pass   # deja la
        for t_ in ("prev","pj"):
            try: self._run("ALTER TABLE "+t_+" ADD COLUMN IF NOT EXISTS cx TEXT" if self.pg else "ALTER TABLE "+t_+" ADD COLUMN cx TEXT")
            except Exception: pass   # deja la
        for t_,c_,ty_ in (("prev","vc","INTEGER"),("pj","vc","INTEGER"),("pj","ct","TEXT"),("pj","nx","TEXT")):     # vc : version du calcul ; ct : cotes Unibet du joueur juste avant le match ; nx : NBA, paliers annonces (« 20 points ou plus ») puis resultats
            try: self._run("ALTER TABLE "+t_+" ADD COLUMN "+("IF NOT EXISTS " if self.pg else "")+c_+" "+ty_)
            except Exception: pass   # deja la
    def _run(self,q,args=(),fetch=None):
        if self.pg: q=q.replace("?","%s")
        cur=self.cx.cursor()
        try:
            cur.execute(q,tuple(args))
            if fetch=="one": return cur.fetchone()
            if fetch=="all": return cur.fetchall()
            return cur.rowcount
        finally:
            cur.close()
    def q(self,q,args=(),fetch=None):
        with self.lk:
            for attempt in (0,1):
                if self.cx is None: self._connect()
                try:
                    r=self._run(q,args,fetch)
                    if self.eco is not None and q.lstrip()[:6].upper() in ("INSERT","DELETE","UPDATE"): self.eco.note(q)
                    return r
                except Exception as e:
                    if type(e).__name__ not in ("OperationalError","InterfaceError") or attempt==1: raise
                    try: self.cx.close()
                    except Exception: pass
                    self.cx=None
DB=Store()
# ---- mots de passe : jamais stockes en clair ----
def pw_hash(p):
    salt=secrets.token_bytes(16)
    return "pbkdf2$%d$%s$%s"%(PW_ITER,salt.hex(),hashlib.pbkdf2_hmac("sha256",p.encode("utf-8"),salt,PW_ITER).hex())
def pw_ok(p,stored):
    try:
        _,it,salt,h=stored.split("$")
        return hmac.compare_digest(hashlib.pbkdf2_hmac("sha256",p.encode("utf-8"),bytes.fromhex(salt),int(it)).hex(),h)
    except Exception:
        return False
_DUMMY=pw_hash("pas-un-vrai-compte")
def tok_h(t): return hashlib.sha256(t.encode("utf-8")).hexdigest()
def device_of(ua):
    u=(ua or "").lower()
    os_="Android" if "android" in u else "iPhone" if "iphone" in u else "iPad" if "ipad" in u else "Windows" if "windows" in u else "Mac" if ("macintosh" in u or "mac os" in u) else "Linux" if "linux" in u else "Autre"
    br="Samsung Internet" if "samsungbrowser" in u else "Edge" if "edg/" in u else "Opera" if "opr/" in u else "Firefox" if "firefox" in u else "Chrome" if ("chrome" in u or "crios" in u) else "Safari" if "safari" in u else "Autre"
    return os_+" · "+br
# ---- limites anti-abus (en memoire seulement, rien n'est enregistre) ----
_rl={}; _rll=threading.Lock()
def rl_count(k,win):
    now=time.time()
    with _rll:
        l=[t for t in _rl.get(k,[]) if now-t<win]; _rl[k]=l; return len(l)
def rl_add(k):
    now=time.time()
    with _rll:
        _rl.setdefault(k,[]).append(now)
        if len(_rl)>5000:   # menage : on oublie les vieux essais
            for kk in [kk for kk,l in _rl.items() if not l or now-l[-1]>3600]: _rl.pop(kk,None)
def rl_clear(k):
    with _rll: _rl.pop(k,None)
def client_ip(h):
    xf=(h.headers.get("X-Forwarded-For") or "").split(",")[0].strip()
    return xf or h.client_address[0]
# ---- sessions ----
def new_session(uid):
    t=secrets.token_urlsafe(32); now=int(time.time())
    DB.q("INSERT INTO sessions(token,user_id,created,expires) VALUES(?,?,?,?)",(tok_h(t),uid,now,now+SESS_DAYS*86400))
    if random.random()<0.05: DB.q("DELETE FROM sessions WHERE expires<?",(now,))
    return t
def user_from_tok(t):
    if not t or len(t)>100: return None
    r=DB.q("SELECT u.id,u.uname,u.uname_lc FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token=? AND s.expires>?",(tok_h(t),int(time.time())),"one")
    return {"id":r[0],"name":r[1],"lc":r[2]} if r else None
def is_admin(u): return bool(u) and ADMIN_USER!="" and u["lc"]==ADMIN_USER
_seen={}; _seenl=threading.Lock()
def touch_tok(t):
    now=time.time(); k=tok_h(t)
    with _seenl:
        if now-_seen.get(k,0)<120: return
        _seen[k]=now
    def go():
        try: DB.q("UPDATE users SET last_seen=? WHERE id=(SELECT user_id FROM sessions WHERE token=? AND expires>?)",(int(now),k,int(now)))
        except Exception: pass
    threading.Thread(target=go,daemon=True).start()
def count_visit():
    try: DB.q("INSERT INTO visits(day,n) VALUES(?,1) ON CONFLICT(day) DO UPDATE SET n=visits.n+1",(datetime.now(FUSEAU).strftime("%Y-%m-%d"),))
    except Exception: pass
# ---- cotes et soirees ouvertes aux paris ----
def cote_of(p):
    try: p=float(p)
    except Exception: p=50.0
    p=max(2.0,min(98.0,p))
    return round(max(1.05,min(50.0,100.0/p)),2)
def game_open(g,now):
    try: return datetime.fromisoformat((g.get("utc") or "").replace("Z","+00:00"))>now
    except Exception: return False
def nights_index():
    out=[]; d=get_data_cached() or {}
    if d.get("an"):
        n=d.get("night") or (d["an"][0].get("night") or "")
        if n: out.append({"night":n,"games":[g for g in d["an"] if g.get("id") and g.get("gt") in (None,3)]})
    for day in (avenir_cached() or []):
        if day.get("date") and day["date"] not in [o["night"] for o in out]:
            out.append({"night":day["date"],"games":[g for g in day.get("games") or [] if g.get("id") and g.get("gt") in (None,3)]})
    return out
def find_game(gid):
    for n in nights_index():
        for g in n["games"]:
            if g.get("id")==gid: return n["night"],g
    return None,None
def night_payload(night,games,uid):
    now=utcnow()
    mine=DB.q("SELECT kind,game_id,sel,status,points,cote FROM picks WHERE user_id=? AND night=? AND kind<>'bonus'",(uid,night),"all")
    tr=DB.q("SELECT kind,game_id,sel,COUNT(*) FROM picks WHERE night=? AND kind<>'bonus' GROUP BY kind,game_id,sel",(night,),"all")
    nb=DB.q("SELECT COUNT(DISTINCT user_id) FROM picks WHERE night=? AND kind<>'bonus'",(night,),"one")[0]
    gv=[]
    for g in games:
        pd=int(round(g.get("pd") or 50)); pe=100-pd; pl=[]
        for side,lst in ((g["ext"],g.get("je") or []),(g["dom"],g.get("jd") or [])):
            for p in lst:
                if p.get("id"): pl.append({"id":str(p["id"]),"n":p.get("nom",""),"t":side,"b":p.get("but",0) or 0,"c":cote_of(p.get("but",0))})
        pl.sort(key=lambda x:-x["b"])
        gv.append({"id":g["id"],"ext":g["ext"],"dom":g["dom"],"heure":g.get("heure",""),"jour":g.get("jour",""),"open":game_open(g,now),"gt":g.get("gt"),"gtl":g.get("gtl",""),"gts":g.get("gts",""),"win":[{"sel":g["ext"],"p":pe,"c":cote_of(pe)},{"sel":g["dom"],"p":pd,"c":cote_of(pd)}],"pl":pl})
    return {"night":night,"games":gv,"bettors":int(nb or 0),
            "mine":[{"k":k,"g":int(gi),"s":s,"st":st,"pts":int(pts or 0),"c":float(c or 1)} for k,gi,s,st,pts,c in mine],
            "trend":[{"k":k,"g":int(gi),"s":s,"n":int(n)} for k,gi,s,n in tr]}
# ---- reglement des paris quand les matchs sont termines ----
_box={}
def played_ids(gid):
    if gid in _box: return _box[gid]
    try:
        pb=getj(NHL+"/gamecenter/"+str(gid)+"/boxscore").get("playerByGameStats") or {}
        s=set()
        for side in ("awayTeam","homeTeam"):
            for grp in ("forwards","defense","goalies"):
                for p in (pb.get(side) or {}).get(grp) or []:
                    if p.get("playerId"): s.add(str(p["playerId"]))
        if s: _box[gid]=s; return s
    except Exception as e:
        print("feuille de match KO",gid,e)
    return None
def scorer_ids(gid,g):
    ids=set(); seen=False
    for x in g.get("goals") or []:
        if ((x.get("periodDescriptor") or {}).get("periodType") or "").upper()=="SO": continue
        seen=True
        if x.get("playerId"): ids.add(str(x["playerId"]))
    if seen and not ids:
        try:
            for per in (getj(NHL+"/gamecenter/"+str(gid)+"/landing").get("summary") or {}).get("scoring") or []:
                if ((per.get("periodDescriptor") or {}).get("periodType") or "").upper()=="SO": continue
                for x in per.get("goals") or []:
                    if x.get("playerId"): ids.add(str(x["playerId"]))
        except Exception as e:
            print("buteurs KO",gid,e)
    return ids
_lk_settle=threading.Lock(); _last_settle=[0.0]
def settle(force=False):
    if not force and time.time()-_last_settle[0]<60: return
    if not _lk_settle.acquire(blocking=False): return
    try:
        _last_settle[0]=time.time()
        for (night,) in DB.q("SELECT DISTINCT night FROM picks WHERE status='attente'",(),"all"):
            if not NIGHT_RE.match(night or ""): continue
            try: sc=getj(NHL+"/score/"+night).get("games",[]) or []
            except Exception as e:
                print("resultats KO",night,e); continue
            G={int(g["id"]):g for g in sc if g.get("id") and g.get("gameState") in ("OFF","FINAL")}
            if not G: continue
            for rid,uid,kind,gid,sel,cote in DB.q("SELECT id,user_id,kind,game_id,sel,cote FROM picks WHERE night=? AND status='attente' AND kind<>'bonus'",(night,),"all"):
                g=G.get(int(gid))
                if not g: continue
                ht=g.get("homeTeam") or {}; at=g.get("awayTeam") or {}
                hs=ht.get("score",0) or 0; as_=at.get("score",0) or 0
                if kind=="vainqueur":
                    st="gagne" if ((sel==pname(ht.get("abbrev")) and hs>as_) or (sel==pname(at.get("abbrev")) and as_>hs)) else "perdu"
                elif sel in scorer_ids(int(gid),g): st="gagne"
                else:
                    pl=played_ids(int(gid)); st="rembourse" if (pl is not None and sel not in pl) else "perdu"
                DB.q("UPDATE picks SET status=?,points=? WHERE id=? AND status='attente'",(st,int(round(10*float(cote or 1))) if st=="gagne" else 0,rid))
            for uid,n,w,pts in DB.q("SELECT user_id,COUNT(*),SUM(CASE WHEN status='gagne' THEN 1 ELSE 0 END),SUM(points) FROM picks WHERE night=? AND kind='buteur' GROUP BY user_id",(night,),"all"):
                if int(n)==MAX_BUT and int(w or 0)==MAX_BUT:
                    DB.q("INSERT INTO picks(user_id,night,kind,game_id,sel,label,team,opp,prob,cote,start_utc,status,points,created) VALUES(?,?,'bonus',?,'combine','Carton plein : 3 buteurs sur 3','','',0,2,'','gagne',?,?) ON CONFLICT DO NOTHING",(uid,night,int(night.replace("-","")),int(pts or 0),int(time.time())))
    except Exception as e:
        print("reglement KO",e)
    finally:
        _lk_settle.release()
# ---- suivi des pronostics : on garde le % d'avant match, puis le resultat ----
def _clef(m): return (m.get("night") or "")+"|"+(m.get("ext") or "")+"@"+(m.get("dom") or "")
_pv_vu={}
def _debut_utc(a):
    """Heure de debut d'un match (UTC), ou None."""
    try:
        d=datetime.fromisoformat(str((a or {}).get("utc") or "").replace("Z","+00:00"))
        return d if d.tzinfo is not None else d.replace(tzinfo=timezone.utc)
    except Exception: return None
def _commence(a):
    d=_debut_utc(a); return d is None or datetime.now(timezone.utc)>=d
def suivi_une(lg,an,live,nuit,eq=None):
    """Enregistre les pronostics du jour (avec le contexte : classement, enjeux, forme...), puis note qui a gagne."""
    n_ins=n_maj=0
    an=[a for a in an or [] if a.get("gt") in (None,3)]   # pre-saison et matchs speciaux : pas comptes dans la fiabilite
    try: C=ctx_ligue(lg,eq) if eq else {}
    except Exception as e:
        print("suivi contexte KO",lg,e); C={}
    for a in an or []:
        gid=_clef({"night":a.get("night") or nuit,"ext":a.get("ext"),"dom":a.get("dom")})
        if a.get("ap"): continue      # calcule apres le debut du match : ce n'est pas un vrai pronostic
        cx=_jz(_cx_match(C,a.get("dom"),a.get("ext"),a.get("rd"),a.get("re"),a.get("xd"),a.get("xe"))); neuf=NC_V if a.get("nc") else None; pd_=int(round(a.get("pd") or 50))
        try:
            DB.q("INSERT INTO prev(lg,gid,night,dom,ext,pd,res,created,cx,vc) VALUES(?,?,?,?,?,?,NULL,?,?,?) ON CONFLICT DO NOTHING",
                 (lg,gid,a.get("night") or nuit,a.get("dom"),a.get("ext"),pd_,int(time.time()),cx,neuf))
            if neuf and not _commence(a):      # NHL : le % peut encore bouger avant le match (absent, gardien annonce) -> c'est le dernier qui compte
                if _pv_vu.get(gid)!=pd_:
                    DB.q("UPDATE prev SET pd=?,vc=? WHERE lg=? AND gid=? AND res IS NULL AND (pd<>? OR COALESCE(vc,1)<>?)",(pd_,neuf,lg,gid,pd_,neuf)); _pv_vu[gid]=pd_
                    if len(_pv_vu)>500: _pv_vu.clear()
            if cx: DB.q("UPDATE prev SET cx=? WHERE lg=? AND gid=? AND cx IS NULL AND res IS NULL",(cx,lg,gid))
            n_ins+=1
        except Exception as e:
            print("suivi insert KO",lg,e); return 0,0
    for m in live or []:
        if (m.get("etat") or "") not in ("FINAL","OFF"): continue
        sd=m.get("sd") or 0; se=m.get("se") or 0
        if sd==se: continue
        gid=_clef({"night":nuit,"ext":m.get("ext"),"dom":m.get("dom")})
        try:
            n_maj+=DB.q("UPDATE prev SET res=? WHERE lg=? AND gid=? AND res IS NULL",("d" if sd>se else "e",lg,gid)) or 0
        except Exception as e:
            print("suivi maj KO",lg,e)
    return n_ins,n_maj
_lk_sn=threading.Lock(); _rat_nhl={}
def suivi_nhl():
    with _lk_sn:      # (le suivi regulier et la veille des compositions ne s'ecrivent jamais dessus)
        try:
            d=get_data_cached() or {}
            nuit=d.get("night") or datetime.now(FUSEAU).strftime("%Y-%m-%d")
            an_=[a for a in d.get("an") or [] if a.get("gt") in (None,3)]
            suivi_une("nhl",an_,get_scores_cached(),nuit,d.get("eq"))
            pj_enregistre("nhl",an_,d.get("eq"),nuit)
            for d_ in (1,2,3):      # matchs finis pendant que le site etait arrete, ou juste avant le changement de soiree (au plus un essai par heure)
                j_=(datetime.strptime(nuit,"%Y-%m-%d")-timedelta(days=d_)).strftime("%Y-%m-%d")
                if time.time()-_rat_nhl.get(j_,0)>3600 and DB.q("SELECT 1 FROM prev WHERE lg='nhl' AND night=? AND res IS NULL LIMIT 1",(j_,),"one"):
                    if len(_rat_nhl)>20: _rat_nhl.clear()
                    _rat_nhl[j_]=time.time(); suivi_une("nhl",[],get_scores(j_),j_)
        except Exception as e: print("suivi NHL KO",e)
        if nc_ok():
            try: nhl_match.garde()      # les pronostics d'avant match (figes au coup d'envoi) survivent a un redemarrage du site
            except Exception as e: print("pronostics figes KO",type(e).__name__,e)
def suivi_tennis():
    """Tennis : le % de chaque match, garde avant le 1er point, puis le gagnant. Un match peut etre reporte (pluie) : il est suivi par son numero. Forfait ou abandon : pas compte (les paris sont rembourses)."""
    D=tennis.cached() if tennis is not None else None
    if not D: return
    for a in tennis._tous():
        if not a.get("nc") or a.get("et")!="FUT" or _commence(a): continue
        gid="t|"+str(a["id"]); pd_=tickets.ent(a["pd"]); px=_jz({"pep":a["pep"]}) if a.get("pep") else None
        if _pv_vu.get(gid)==(pd_,px,a["night"]): continue
        DB.q("INSERT INTO prev(lg,gid,night,dom,ext,pd,res,created,cx,vc) VALUES('tennis',?,?,?,?,?,NULL,?,?,?) ON CONFLICT DO NOTHING",(gid,a["night"],a["dom"],a["ext"],pd_,int(time.time()),px,NC_V))
        DB.q("UPDATE prev SET pd=?,night=?,dom=?,ext=?,cx=? WHERE lg='tennis' AND gid=? AND res IS NULL",(pd_,a["night"],a["dom"],a["ext"],px,gid))
        if len(_pv_vu)>500: _pv_vu.clear()
        _pv_vu[gid]=(pd_,px,a["night"])
    vieux=(datetime.now(FUSEAU)-timedelta(days=10)).strftime("%Y-%m-%d"); auj=(datetime.now(FUSEAU)+timedelta(days=1)).strftime("%Y-%m-%d")
    for gid,night,dom,ext in DB.q("SELECT gid,night,dom,ext FROM prev WHERE lg='tennis' AND res IS NULL AND night<=?",(auj,),"all") or []:
        z=tennis.resultat(gid[2:])
        if z and z["st"]=="F" and {z["a"],z["b"]}=={dom,ext}: DB.q("UPDATE prev SET res=? WHERE lg='tennis' AND gid=? AND res IS NULL",("d" if (z["b"] if z["w"] else z["a"])==dom else "e",gid))
        elif z or night<vieux: DB.q("DELETE FROM prev WHERE lg='tennis' AND gid=? AND res IS NULL",(gid,))
def suivi():
    """Appele regulierement par le robot, pour toutes les ligues."""
    suivi_nhl()
    try:
        kc=k_cached()
        if kc and kc.get("K"):
            suivi_une("khl",kc["K"].get("an"),k_live(),kc["K"].get("night"),kc["K"].get("eq"))
            pj_enregistre("khl",kc["K"].get("an"),kc["K"].get("eq"),kc["K"].get("night"))
    except Exception as e: print("suivi KHL KO",e)
    for lg_ in ("liiga","magnus"):
        try:
            lc=_mod(lg_).cached() if _mod(lg_) is not None else None
            if lc:
                suivi_une(lg_,lc.get("an"),_mod(lg_).live(),lc.get("night"),lc.get("eq"))
                pj_enregistre(lg_,lc.get("an"),lc.get("eq"),lc.get("night"))
        except Exception as e: print("suivi",lg_,"KO",e)
    try:
        nb=nba.cached() if nba is not None else None
        if nb:      # la soiree, et les matchs des 14 prochaines heures (le dimanche, le 1er match commence a 18 h chez nous, juste quand la page change de soiree)
            lim_=(datetime.now(timezone.utc)+timedelta(hours=14)).isoformat(); L_=list(nb.get("an") or [])+[g for d_ in nb.get("av") or [] for g in d_["games"] if str(g.get("utc") or "9")<lim_]
            suivi_une("nba",L_,nba.live(),nb.get("night")); pj_enregistre("nba",L_,nb.get("eq"),nb.get("night"))
            for d_ in (1,2):      # matchs finis apres le changement de soiree
                j_=(datetime.strptime(nb["night"],"%Y-%m-%d")-timedelta(days=d_)).strftime("%Y-%m-%d")
                if DB.q("SELECT 1 FROM prev WHERE lg='nba' AND night=? AND res IS NULL LIMIT 1",(j_,),"one"): suivi_une("nba",[],nba.jour(j_,1800),j_)
    except Exception as e: print("suivi NBA KO",type(e).__name__,e)
    try: suivi_tennis()
    except Exception as e: print("suivi tennis KO",type(e).__name__,e)
    try: pj_regle()
    except Exception as e: print("suivi joueurs KO",e)
    for lg_ in PR_LGS:      # pronos du site : enregistres avant le 1er match, regles apres
        if (lg_ in ("liiga","magnus") and _mod(lg_) is None) or (lg_=="nba" and nba is None) or (lg_=="tennis" and tennis is None): continue
        try: pr_du_soir(lg_); pr_regle(lg_)
        except Exception as e: print("pronostics du site KO",lg_,type(e).__name__,e)
    try: cx_rattrapage()
    except Exception as e: print("rattrapage KO",e)
TRANCHES=((50,60),(60,70),(70,80),(80,101))
def fiabilite(lg=None,n=300):
    """Taux de reussite reel du favori annonce, en tout et par tranche de confiance."""
    try:
        if lg: rows=DB.q("SELECT pd,res FROM prev WHERE res IS NOT NULL AND lg=? AND COALESCE(vc,1)=? ORDER BY night DESC,created DESC LIMIT ?",(lg,_vc(lg),n),"all")
        else: rows=DB.q("SELECT pd,res FROM prev WHERE res IS NOT NULL AND ((lg='nhl' AND COALESCE(vc,1)=?) OR (lg='khl' AND COALESCE(vc,1)=?) OR (lg='liiga' AND COALESCE(vc,1)=?) OR (lg='magnus' AND COALESCE(vc,1)=?)) ORDER BY night DESC,created DESC LIMIT ?",(_vc("nhl"),_vc("khl"),_vc("liiga"),_vc("magnus"),n),"all")
    except Exception as e:
        print("fiabilite KO",e); return None
    L=[]
    for pd_,res in rows or []:
        pd_=int(pd_); p=max(pd_,100-pd_)
        bon=(res=="d" and pd_>=50) or (res=="e" and pd_<50)
        L.append((p,bon))
    if not L: return {"n":0,"tranches":[]}
    out={"n":len(L),"ok":sum(1 for _p,b in L if b)}
    out["taux"]=round(100.0*out["ok"]/out["n"])
    out["attendu"]=round(sum(p for p,_b in L)/len(L))
    tr=[]
    for a,b in TRANCHES:
        sub=[x for x in L if a<=x[0]<b]
        if len(sub)>=5:
            tr.append({"a":a,"b":min(b,100),"n":len(sub),"taux":round(100.0*sum(1 for _p,ok_ in sub if ok_)/len(sub)),
                       "attendu":round(sum(p for p,_o in sub)/len(sub))})
    out["tranches"]=tr
    if lg and _vc(lg)==1:      # (NHL, nouveau calcul : les effets sont mesures sur les saisons passees, voir nc_preuve)
        try:
            mm=risque_modele(lg)["m"]; out["fac"]=mm["S"]; out["b5"]=mm["bandes"]; out["nc"]=mm["nc"]
        except Exception as e: print("fiabilite facteurs KO",e)
    return out
# ---- « Hier » : les matchs de la derniere journee terminee, avec le % annonce avant et les joueurs suivis ----
_hier={}; _lk_hier={x:threading.Lock() for x in ("nhl","khl","liiga","magnus","nba")}
def _hier_nuit(lg):
    """Le jour affiche en ce moment par le site pour cette ligue."""
    if lg=="nhl": return (get_data_cached() or {}).get("night") or ""
    if lg=="khl": return ((k_cached() or {}).get("K") or {}).get("night") or ""
    if lg=="nba": return (nba.cached() or {}).get("night") or ""
    return ((_mod(lg).cached() or {}).get("night") or "") if _mod(lg) is not None else ""
def _hier_matchs(lg,cour):
    """(jour, matchs termines) de la derniere journee avant celle affichee."""
    min_=(datetime.strptime(cour,"%Y-%m-%d")-timedelta(days=4)).strftime("%Y-%m-%d")
    if lg=="nhl":
        for n in range(1,5):      # la derniere soiree avec des matchs (la NHL s'arrete parfois plusieurs jours)
            j=(datetime.strptime(cour,"%Y-%m-%d")-timedelta(days=n)).strftime("%Y-%m-%d"); L=[g for g in get_scores(j) if g.get("etat") in ("FINAL","OFF")]
            if L: return j,L
        return "",[]
    if lg=="nba":
        for n in range(1,6):
            j=(datetime.strptime(cour,"%Y-%m-%d")-timedelta(days=n)).strftime("%Y-%m-%d"); L=[nba.leger(m) for m in nba.jour(j,3600) if m["etat"]=="FINAL"]
            if L: return j,L
        return "",[]
    if lg=="khl":
        kc=k_cached() or {}; L=[g for g in kc.get("games") or [] if g["st"]=="finished" and min_<=kday(g["t"])<cour]
        if not L: return "",[]
        j=max(kday(g["t"]) for g in L); L=[g for g in L if kday(g["t"])==j]
        return j,[{"id":g["id"],"ext":g["ext"],"dom":g["dom"],"se":g["se"],"sd":g["sd"],"etat":"FINAL","per":g["per"] if (g["per"] or 0)>0 else 0,"fin":g["fin"],
                   "goals":[{"eq":x["eq"],"j":x["j"],"a":x["a"],"per":x["per"],"t":x["t"],"id":x.get("id"),"aid":x.get("aid") or [],**({"so":1} if x.get("str")=="so" else {})} for x in (d["goals"] if d else [])]} for g,d in zip(L,k_details(L,kc["codes"]))]
    if lg=="magnus": return magnus.hier(cour,(datetime.strptime(cour,"%Y-%m-%d")-timedelta(days=12)).strftime("%Y-%m-%d"))      # souvent une semaine entre deux journees
    c=liiga.cached() or {}; S_=c.get("S"); cod=c.get("codes") or {}; L=[(liiga._match(g,cod),g) for g in liiga.tous(S_) or []]
    L=[(m,g) for m,g in L if m["etat"]=="FINAL" and min_<=str(m["jour"] or "")<cour]
    if not L: return "",[]
    j=max(m["jour"] for m,_g in L)
    return j,[{"id":m["id"],"ext":m["ext"],"dom":m["dom"],"se":m["se"],"sd":m["sd"],"etat":"FINAL","per":m["per"],"fin":m["fin"],"goals":liiga._buts(g,cod)} for m,g in L if m["jour"]==j]
def hier(lg):
    """/hier.json : lu une seule fois par journee (relu plus tard seulement si des joueurs ne sont pas encore verifies)."""
    if lg=="tennis": return tennis.hier() if tennis is not None else None
    if (lg in ("liiga","magnus") and _mod(lg) is None) or (lg=="nba" and nba is None): return None
    cour=_hier_nuit(lg); c=_hier.get(lg)
    if not cour: return None
    if c and c[0]==cour and time.time()<c[2]: return c[1]
    if not _lk_hier[lg].acquire(blocking=(c is None)): return c[1]
    try:
        c=_hier.get(lg)
        if c and c[0]==cour and time.time()<c[2]: return c[1]
        try: j,L=_hier_matchs(lg,cour)
        except Exception as e:
            print("hier KO",lg,type(e).__name__,e); j,L="",None
        out={"ok":L is not None,"night":j,"games":[]}; att=False
        for m in L or []:
            gid=_clef({"night":j,"ext":m["ext"],"dom":m["dom"]}); pv=DB.q("SELECT pd FROM prev WHERE lg=? AND gid=?",(lg,gid),"one")
            g={"id":m["id"],"ext":m["ext"],"dom":m["dom"],"night":j,"pd":int(pv[0]) if pv else None,"lv":m,"je":[],"jd":[],"h":1}
            if m.get("gtl"): g["gtl"]=m["gtl"]
            if lg=="nba":      # paliers annonces et resultats : colonne nx
                m["j"]={}
                for pid,nom,dom_,jou,pep,pos,nx in DB.q("SELECT pid,nom,dom,jou,pep,pos,nx FROM pj WHERE lg='nba' AND gid=?",(gid,),"all") or []:
                    o_=_jl(nx) or {}; x_=[int(round(v)) for v in o_.get("x") or []]; r_=o_.get("r")
                    if jou is None: att=True
                    if len(x_)<4 or not o_.get("s"): continue
                    if r_: m["j"][pid]=[1,r_[2],r_[0],r_[1],r_[3]]
                    g["jd" if dom_ else "je"].append({"id":pid,"nom":nom,"but":x_[0],"passe":x_[1],"point":x_[2],"p2":x_[3],"sl":o_["s"],"mu":o_.get("m"),"jou":jou,"pep":pep or 0,"pq":o_.get("q")})
                for z_ in ("je","jd"): g[z_].sort(key=lambda p:-((p.get("mu") or [0,0,0])[2]))
                out["games"].append(g); continue
            for pid,nom,dom_,b,a,p,gg,aa,jou,pep,pos in DB.q("SELECT pid,nom,dom,COALESCE(fb,pb),COALESCE(fa,pa),COALESCE(fp,pp),g,a,jou,pep,pos FROM pj WHERE lg=? AND gid=?",(lg,gid),"all") or []:
                if jou is None: att=True
                g["jd" if dom_ else "je"].append({"id":pid,"nom":nom,"but":b,"passe":a,"point":p,"p2":_p2(p),"g":gg,"a":aa,"jou":jou,"pep":pep or 0,"poste":"Def" if pos=="D" else "Att"})
            out["games"].append(g)
        _hier[lg]=(cour,out,time.time()+(120 if L is None else 180 if not L else 900 if att else 6*3600))      # rien trouve : la source a pu couper, on reessaie vite
        return out
    finally: _lk_hier[lg].release()
# ---- suivi des % JOUEURS (buteur, passeur, point) : le % d'avant match, puis ce qui s'est passe ----
_pj_vu=set(); _pj_essai={}; _pj_cache={}; _pj_etape={}
PJ_MAJ=("ON CONFLICT(lg,gid,pid) DO UPDATE SET "+",".join("%s=excluded.%s"%(c_,c_) for c_ in "night mid nom eq opp dom pos ln xg obcm osv rep orep pw pb pa pp created pep fb fa fp cb ca cp vc ct".split())+
        " WHERE pj.jou IS NULL")
def _ub_cotes_match(mid):
    """Paris joueurs Unibet deja lus pour ce match ({} si rien) : gardes avec le suivi, pour mesurer un jour qui du site ou des cotes voit le plus juste."""
    try:
        M=(_ub.get("ev") or {}).get(mid)
        return M if M and M.get("p") else {}
    except Exception: return {}
def _ub_cotes_joueur(M,nom):
    try:
        o=_ub_joueur(M,nom or ""); d={k_:round(float(o[k_]),2) for k_ in ("b","a","p","2") if o and o.get(k_)}
        return json.dumps(d,separators=(",",":")) if d else None
    except Exception: return None
def _ligne(poste):
    m=re.search(r"(\d)",poste or "")
    return int(m.group(1)) if m else None
def _sv01(g):
    try: v=float((g or {}).get("arret") or 0)
    except Exception: return None
    if v>1: v=v/100.0
    return v if 0.5<v<1 else None
def pj_enregistre(lg,an,eq,nuit):
    """Garde le % de chaque joueur la premiere fois qu'on voit le match (donc avant le match)."""
    eq=eq or {}
    for a in an or []:
        mid=a.get("id")
        if not mid: continue
        gid=_clef({"night":a.get("night") or nuit,"ext":a.get("ext"),"dom":a.get("dom")}); neuf=bool(a.get("nc"))
        if a.get("ap") or ((lg,gid) in _pj_vu and not neuf): continue
        try:
            dep=datetime.fromisoformat(str(a.get("utc") or "").replace("Z","+00:00"))
            if dep.tzinfo is None: dep=dep.replace(tzinfo=timezone.utc)
            if neuf:      # NHL : garde a la 1re vue, puis remplace par les derniers % d'avant match (45 puis 15 minutes avant)
                av_=(dep-datetime.now(timezone.utc)).total_seconds()/60.0; et_=2 if av_<=15 else (1 if av_<=45 else 0)
                if av_<=45 and _nc_off(a): et_=3      # compositions officielles connues : ce sont les % definitifs
                if av_<=0 or _pj_etape.get(gid if lg=="nhl" else lg+gid,-1)>=et_: continue
            if datetime.now(timezone.utc)>dep+timedelta(minutes=5): continue   # deja commence : trop tard pour un vrai pronostic
            if a.get("fz") and datetime.now(timezone.utc)<dep-timedelta(minutes=45): continue   # % final pas encore complet : on attend un peu
        except Exception:
            continue
        pd_=a.get("pd") or 50; n=0; PEP=a.get("pep") or {}; t_=int(time.time()); CT=_ub_cotes_match(mid) if neuf and lg=="nhl" else {}
        try: C=ctx_ligue(lg,eq) if lg!="nba" else {}
        except Exception: C={}
        for cote,L in (("d",a.get("jd")),("e",a.get("je"))):
            moi,lui=(a.get("dom"),a.get("ext")) if cote=="d" else (a.get("ext"),a.get("dom"))
            rep,orep=(a.get("rd"),a.get("re")) if cote=="d" else (a.get("re"),a.get("rd"))
            xg=a.get("xd") if cote=="d" else a.get("xe")
            gadv=a.get("ge") if cote=="d" else a.get("gd")
            for p in L or []:
                if not p.get("id"): continue
                poste=p.get("poste") or ""
                pep_=sum(bit for c_,bit in (("b",1),("a",2),("p",4)) if str(((PEP.get(cote) or {}).get(c_) or {}).get("id"))==str(p["id"]))
                try:
                    b0=p.get("b0") if isinstance(p.get("b0"),list) and len(p.get("b0"))>=3 else None   # NHL : % de base + % final affiche
                    bs=(b0[0],b0[1],b0[2]) if b0 else (p.get("but"),p.get("passe"),p.get("point"))
                    fi=(int(p.get("but") or 0),int(p.get("passe") or 0),int(p.get("point") or 0)) if b0 else (None,None,None)
                    c0=p.get("c0") if b0 and isinstance(p.get("c0"),list) and len(p.get("c0"))>=3 else fi
                    DB.q("INSERT INTO pj(lg,gid,pid,night,mid,nom,eq,opp,dom,pos,ln,xg,obcm,osv,rep,orep,pw,pb,pa,pp,g,a,jou,created,pep,fb,fa,fp,cb,ca,cp,vc,ct) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,NULL,NULL,NULL,?,?,?,?,?,?,?,?,?,?) "+(PJ_MAJ if neuf else "ON CONFLICT DO NOTHING"),
                         (lg,gid,str(p["id"]),a.get("night") or nuit,str(mid),(p.get("nom") or "")[:60],moi,lui,1 if cote=="d" else 0,"D" if poste.startswith("Def") else "F",_ligne(poste),
                          float(xg or 0),float((eq.get(lui) or {}).get("bcm") or 0),_sv01(gadv),rep if isinstance(rep,int) else None,orep if isinstance(orep,int) else None,
                          int(round(pd_ if cote=="d" else 100-pd_)),int(bs[0] or 0),int(bs[1] or 0),int(bs[2] or 0),t_,pep_ or None,fi[0],fi[1],fi[2],
                          None if c0[0] is None else int(c0[0]),None if c0[1] is None else int(c0[1]),None if c0[2] is None else int(c0[2]),NC_V if neuf else None,_ub_cotes_joueur(CT,p.get("nom")) if CT else None))
                    if lg=="nba" and p.get("sl"): DB.q("UPDATE pj SET nx=?,pos=? WHERE lg='nba' AND gid=? AND pid=? AND jou IS NULL",(nba_pronos.note(p,a,cote),poste[:14],gid,str(p["id"])))
                    n+=1
                except Exception as e:
                    print("suivi joueurs KO",lg,e); return
            cxj=_jz(_cx_joueur(C,moi,lui))
            if cxj and L:
                try: DB.q("UPDATE pj SET cx=? WHERE lg=? AND gid=? AND eq=? AND cx IS NULL",(cxj,lg,gid,moi))
                except Exception as e: print("suivi joueurs contexte KO",lg,e)
        if neuf and n>=(14 if lg=="nba" else 20):      # les joueurs sortis de la liste depuis la 1re vue (forfait, remplacant) ne sont plus des pronostics
            _pj_etape[gid if lg=="nhl" else lg+gid]=et_
            try: DB.q("DELETE FROM pj WHERE lg=? AND gid=? AND jou IS NULL AND created<?",(lg,gid,t_))
            except Exception as e: print("suivi joueurs menage KO",type(e).__name__)
            if len(_pj_etape)>500: _pj_etape.clear()
        if n: _pj_vu.add((lg,gid))
        if len(_pj_vu)>3000: _pj_vu.clear()
def pj_resultat(lg,mid):
    """{joueur: (buts, passes)} pour un match TERMINE (tous ceux qui ont joue), sinon None."""
    if lg=="nhl":
        bx=getj(NHL+"/gamecenter/"+str(mid)+"/boxscore")
        if (bx.get("gameState") or "") not in ("OFF","FINAL"): return None
        pb=bx.get("playerByGameStats") or {}; out={}
        for side in ("awayTeam","homeTeam"):
            for grp in ("forwards","defense","goalies"):
                for p in (pb.get(side) or {}).get(grp) or []:
                    if p.get("playerId"): out[str(p["playerId"])]=(int(p.get("goals") or 0),int(p.get("assists") or 0))
        return out or None
    if lg=="khl":
        kc=k_cached() or {}
        g=next((x for x in kc.get("games") or [] if str(x.get("id"))==str(mid)),None)
        if not g or g.get("st")!="finished": return None
        dg=k_detail(str(mid),kc.get("codes") or {},True)
        out={k:[0,0] for k in (dg.get("players") or {})}
        for b in dg.get("goals") or []:
            if b.get("str")=="so": continue          # le tir au but gagnant ne compte pour aucun joueur
            if b.get("id") in out: out[b["id"]][0]+=1
            for x in b.get("aid") or []:
                if x in out: out[x][1]+=1
        return {k:tuple(v) for k,v in out.items()} or None
    if lg=="magnus": return magnus.resultat(mid) if magnus is not None else None
    if lg=="liiga" and liiga is not None:
        S=liiga.saison()
        g=next((x for x in liiga.tous(S) or [] if str(x.get("id"))==str(mid)),None)
        if not g or liiga._etat(g)!="FINAL": return None
        f=liiga.feuille(S,mid,86400) or {}
        out={}
        for k in ("homeTeamPlayers","awayTeamPlayers"):
            for p in f.get(k) or []:
                if isinstance(p,dict) and p.get("id") is not None and not (p.get("injured") or p.get("suspended") or p.get("removed")): out[str(p["id"])]=[0,0]
        for cote in ("homeTeam","awayTeam"):
            for b in (g.get(cote) or {}).get("goalEvents") or []:
                if not isinstance(b,dict) or "VL" in [str(x).upper() for x in (b.get("goalTypes") or [])]: continue
                s=str(b.get("scorerPlayerId"))
                if s in out: out[s][0]+=1
                for x in b.get("assistantPlayerIds") or []:
                    if str(x) in out: out[str(x)][1]+=1
        return {k:tuple(v) for k,v in out.items()} or None
    return None
def pj_regle(maxi=8):
    """Note, pour les matchs termines, qui a marque / fait une passe. Ceux qui n'ont pas joue sont mis de cote."""
    debut=(datetime.now(FUSEAU)-timedelta(days=5)).strftime("%Y-%m-%d")
    try: rows=DB.q("SELECT DISTINCT lg,mid FROM pj WHERE jou IS NULL AND night>=? AND created<?",(debut,int(time.time())-2*3600),"all") or []
    except Exception as e:
        print("suivi joueurs lecture KO",e); return 0
    fait=0
    for lg,mid in rows:
        if fait>=maxi: break
        if time.time()-_pj_essai.get((lg,mid),0)<600: continue
        _pj_essai[(lg,mid)]=time.time(); fait+=1
        try: res=nba_pronos.resultat(mid) if lg=="nba" and nba is not None else pj_resultat(lg,mid)
        except Exception as e:
            print("resultat joueurs KO",lg,mid,type(e).__name__,e); continue
        if not res: continue
        if lg=="nba": nba_pronos.regle(DB,mid,res); _pj_cache.clear(); continue
        for (pid,) in DB.q("SELECT pid FROM pj WHERE lg=? AND mid=? AND jou IS NULL",(lg,mid),"all") or []:
            r=res.get(str(pid))
            if r is None: DB.q("UPDATE pj SET jou=0 WHERE lg=? AND mid=? AND pid=?",(lg,mid,pid))
            else: DB.q("UPDATE pj SET g=?,a=?,jou=1 WHERE lg=? AND mid=? AND pid=?",(int(r[0]),int(r[1]),lg,mid,pid))
        _pj_cache.clear()
    return fait
CATS=(("faible","Faible",0,20),("moyen","Moyen",20,40),("eleve","Élevé",40,101))
TYPES=(("b","Buteur",0),("a","Passeur",1),("p","Point",2),("2","2 points ou +",3))
def _p2(pp):
    """% de 2 points ou + retrouve a partir du % de point (meme calcul que sur le site)."""
    pp=max(0,min(99,int(pp or 0)))
    lam=-math.log(1-pp/100.0) if pp else 0.0
    return int(round((1-math.exp(-lam)*(1+lam))*100))
def _bilan(L):
    """L : [(p en %, passe True/False)] -> annonce moyen, reel, et verdict honnete (marge d'erreur comprise)."""
    n=len(L)
    if not n: return {"n":0}
    att=sum(p for p,_o in L)/n; reel=100.0*sum(1 for _p,o in L if o)/n
    var=sum((p/100.0)*(1-p/100.0) for p,_o in L); se=100.0*math.sqrt(var)/n if var>0 else 0
    z=(reel-att)/se if se else 0
    v="peu" if n<30 else ("plus" if z>=2 else ("moins" if z<=-2 else "ok"))
    return {"n":n,"att":round(att,1),"reel":round(reel,1),"marge":round(2*se,1),"v":v,"ratio":round(reel/att,2) if att else None}
def _qt(vals,q):
    v=sorted(x for x in vals if x is not None)
    return v[min(len(v)-1,int(q*len(v)))] if v else None
def _fin_bilan(FN,i):
    """NHL : le % final (cartes) face au % de base, sur les memes joueurs. Erreur = ecart au carre moyen (plus bas = plus juste)."""
    n=len(FN); ok=[1.0 if x["ok"][i] else 0.0 for x in FN]
    pf=[min(0.99,x["f"][i]/100.0) for x in FN]; pb=[min(0.99,x["p"][i]/100.0) for x in FN]
    ef=sum((pf[k]-ok[k])**2 for k in range(n))/n; eb=sum((pb[k]-ok[k])**2 for k in range(n))/n
    d=[(pb[k]-ok[k])**2-(pf[k]-ok[k])**2 for k in range(n)]; md=sum(d)/n
    sd=math.sqrt(sum((x-md)**2 for x in d)/(n-1)) if n>1 else 0.0; z=md/(sd/math.sqrt(n)) if sd>0 else 0.0
    out={"n":n,"f":_bilan([(x["f"][i],x["ok"][i]) for x in FN]),"b":_bilan([(x["p"][i],x["ok"][i]) for x in FN]),
         "ef":round(ef*100,2),"eb":round(eb*100,2),"gain":round(100.0*(eb-ef)/eb,1) if eb>0 else 0.0,
         "v":"peu" if n<200 else ("mieux" if z>=2 else ("moins" if z<=-2 else "egal")),"tr":[]}
    for a_ in range(0,60,10):
        b_=a_+10 if a_<50 else 101
        dd=_bilan([(x["f"][i],x["ok"][i]) for x in FN if a_<=x["f"][i]<b_])
        if dd["n"]>=10: dd.update({"a":a_,"b":min(b_,100)}); out["tr"].append(dd)
    return out
def pepites_hockey():
    """Toutes les pepites gardees avant les matchs (NHL, KHL, Liiga, Ligue Magnus, NBA) et leur resultat, + la mesure faite sur les matchs rejoues."""
    L=DB.q("SELECT lg,night,pid,nom,eq,opp,dom,COALESCE(fb,pb),COALESCE(fa,pa),COALESCE(fp,pp),g,a,jou,pep FROM pj WHERE pep>0 AND lg<>'nba' ORDER BY night DESC LIMIT 20000",(),"all") or []
    L=[tuple(z)+(True,) for z in L]
    if nba is not None: L=sorted(L+nba_pronos.pep_lignes(DB),key=lambda z:z[1],reverse=True)
    if tennis is not None: L=sorted(L+tennis_pronos.pep_lignes(DB),key=lambda z:z[1],reverse=True)
    PV={lg_:{k:(z[0],z[2],z[3]) for k,z in (nc_preuve("pep",lg_) or {}).items() if z and z[0]} for lg_ in LGS_H if lg_!="tennis"}; z_=[z for z in (nc_preuve("pep","tennis") or {}).values() if z and z[0]] if tennis is not None else []; n_=sum(z[0] for z in z_)
    if n_: PV["tennis"]={"p":(n_,sum(z[0]*z[2] for z in z_)/n_,sum(z[0]*z[3] for z in z_)/n_)}      # hommes et femmes ensemble
    PV={k:v for k,v in PV.items() if v}; j_=datetime.now(FUSEAU)
    return recap_pep.bilan(L,(("nhl","NHL"),("khl","KHL"),("liiga","Liiga"),("magnus","Ligue Magnus"),("nba","NBA"),("tennis","Tennis")),PV or None,
                         (j_-timedelta(days=recap_pep.JOURS)).strftime("%Y-%m-%d"),(j_-timedelta(days=1)).strftime("%Y-%m-%d"),sport="h")
def fiab_joueurs(lg):
    c=_pj_cache.get(lg)
    if c and time.time()-c[0]<600: return c[1]
    try:
        neuf=_vc(lg)==NC_V
        rows=DB.q("SELECT nom,eq,opp,night,dom,pos,ln,xg,obcm,osv,rep,orep,pw,"+("fb,fa,fp" if neuf else "pb,pa,pp")+",g,a,pid,pep,cx,"+("NULL,NULL,NULL" if neuf else "fb,fa,fp")+" FROM pj WHERE lg=? AND jou=1 AND COALESCE(vc,1)=? ORDER BY night DESC LIMIT 30000",(lg,_vc(lg)),"all") or []
        att=DB.q("SELECT COUNT(*) FROM pj WHERE lg=? AND jou IS NULL AND COALESCE(vc,1)=?",(lg,_vc(lg)),"one")
    except Exception as e:
        print("fiabilite joueurs KO",e); return None
    R=[{"nom":r[0],"eq":r[1],"opp":r[2],"night":r[3],"dom":r[4],"pos":r[5],"ln":r[6],"xg":r[7],"obcm":r[8],"osv":r[9],"rep":r[10],"orep":r[11],"pw":r[12],
        "p":(int(r[13] or 0),int(r[14] or 0),int(r[15] or 0),_p2(r[15])),"ok":((r[16] or 0)>0,(r[17] or 0)>0,(r[16] or 0)+(r[17] or 0)>0,(r[16] or 0)+(r[17] or 0)>=2),"pid":r[18],"pep":int(r[19] or 0),"ck":_rq_cles_cx_j(_jl(r[20])),
        "f":(int(r[21]),int(r[22]),int(r[23]),_p2(r[23])) if r[21] is not None and r[22] is not None and r[23] is not None else None} for r in rows]
    if lg=="nba" and nba is not None:      # chaque joueur a son palier : % annonce de l'atteindre, puis oui ou non
        R=[{"nom":r_[0],"eq":r_[1],"opp":r_[2],"night":r_[3],"dom":r_[4],"pos":"","ln":None,"xg":None,"obcm":None,"osv":None,"rep":r_[5],"orep":r_[6],"pw":r_[7],"p":x_,"ok":k_,"pid":r_[8],"pep":0,"ck":(),"f":None,"sl":o_["s"],"q":o_.get("q") or {},"r":o_["r"]} for r_,x_,k_,o_ in nba_pronos.lignes(DB)]
    out={"n":len(R),"attente":int((att or [0])[0] or 0),"matchs":len(set((x["night"],x["eq"]) for x in R))//2,"types":{}}
    if not R:
        _pj_cache[lg]=(time.time(),out); return out
    q={k:(_qt([x[k] for x in R],1/3.0),_qt([x[k] for x in R],2/3.0)) for k in ("obcm","osv","xg")}
    f1=lambda v:("%.1f"%v).replace(".",",") if v is not None else "?"
    FACT=[("À domicile",lambda x:x["dom"]==1),("À l'extérieur",lambda x:x["dom"]==0),
          ("Attaquant",lambda x:x["pos"]=="F"),("Défenseur",lambda x:x["pos"]=="D"),
          ("1er trio / 1re paire",lambda x:x["ln"]==1),("2e trio / 2e paire",lambda x:x["ln"]==2),("3e-4e trio, 3e paire",lambda x:(x["ln"] or 0)>=3),
          ("Défense adverse perméable (%s buts encaissés/match ou plus)"%f1(q["obcm"][1]),lambda x:x["obcm"] is not None and q["obcm"][1] is not None and x["obcm"]>=q["obcm"][1]),
          ("Défense adverse solide (%s ou moins)"%f1(q["obcm"][0]),lambda x:x["obcm"] is not None and q["obcm"][0] is not None and x["obcm"]<=q["obcm"][0]),
          ("Gardien adverse en difficulté",lambda x:x["osv"] is not None and q["osv"][0] is not None and x["osv"]<=q["osv"][0]),
          ("Gardien adverse solide",lambda x:x["osv"] is not None and q["osv"][1] is not None and x["osv"]>=q["osv"][1]),
          ("Match ouvert (%s buts attendus pour son équipe ou plus)"%f1(q["xg"][1]),lambda x:x["xg"] is not None and q["xg"][1] is not None and x["xg"]>=q["xg"][1]),
          ("Match fermé (%s ou moins)"%f1(q["xg"][0]),lambda x:x["xg"] is not None and q["xg"][0] is not None and x["xg"]<=q["xg"][0]),
          ("Adversaire fatigué (2e match en 2 soirs)",lambda x:x["orep"]==1),("Son équipe fatiguée (2e match en 2 soirs)",lambda x:x["rep"]==1),
          ("Son équipe favorite (60 % ou plus)",lambda x:(x["pw"] or 0)>=60),("Son équipe outsider (40 % ou moins)",lambda x:(x["pw"] or 0)<=40),
          ("Son équipe a une des meilleures attaques",lambda x:"attfort" in x["ck"]),("Son équipe a une des attaques les plus faibles",lambda x:"attfaible" in x["ck"]),
          ("Adversaire bien mieux classé",lambda x:"advmieux" in x["ck"]),("Adversaire bien moins bien classé",lambda x:"advmoins" in x["ck"]),
          ("Son équipe joue sa place en séries",lambda x:"course" in x["ck"]),("L'adversaire n'a presque plus rien à jouer",lambda x:"advloin" in x["ck"]),
          ("Son équipe en forme (10 derniers matchs)",lambda x:"forme" in x["ck"]),("Son équipe en difficulté (10 derniers matchs)",lambda x:"mal" in x["ck"])]
    FN=[x for x in R if x["f"]]
    TY=TYPES if lg!="nba" else tuple((c_,l_,i_) for i_,(c_,l_) in enumerate((("b","Rebonds"),("a","Passes"),("p","Points"),("2","Paniers à 3 points"))))
    if lg=="nba": FACT=[f_ for f_ in FACT if f_[0][:3] in ("À d","À l","Adv","Son") and "attaque" not in f_[0] and "forme" not in f_[0] and "difficulté" not in f_[0] and "séries" not in f_[0] and "classé" not in f_[0]]
    for t,nom_t,i in TY:
        T={"nom":nom_t,"tout":_bilan([(x["p"][i],x["ok"][i]) for x in R]),"cats":[],"tranches":[],"surprises":[],"rates":[],"facteurs":[],"habitues":[]}
        if FN: T["fin"]=_fin_bilan(FN,i)
        if i<3:
            bit=(1,2,4)[i]; pl=[x for x in R if x["pep"]&bit]
            if lg=="nba": pl=[dict(x,p=[x["q"][t][1]]*4,ok=[x["r"][i]>=x["q"][t][0]]*4) for x in R if x["q"].get(t)]      # une pepite a son propre palier
            T["pep"]=_bilan([(x["p"][i],x["ok"][i]) for x in pl])
            T["pep"]["der"]=[{"n":x["nom"],"eq":x["eq"],"opp":x["opp"],"v":x["p"][i],"ok":x["ok"][i],"d":x["night"],"pid":x["pid"]} for x in sorted(pl,key=lambda x:x["night"],reverse=True)[:8]]
        for k,lab,a_,b_ in CATS:
            d=_bilan([(x["p"][i],x["ok"][i]) for x in R if a_<=x["p"][i]<b_]); d.update({"k":k,"lab":lab,"a":a_,"b":min(b_,100)}); T["cats"].append(d)
        for a_ in range(0,60,10):
            b_=a_+10 if a_<50 else 101
            d=_bilan([(x["p"][i],x["ok"][i]) for x in R if a_<=x["p"][i]<b_])
            if d["n"]>=10: d.update({"a":a_,"b":min(b_,100)}); T["tranches"].append(d)
        bas=[x for x in R if x["p"][i]<20]
        T["surprises"]=[{"n":x["nom"],"eq":x["eq"],"opp":x["opp"],"dom":x["dom"],"v":x["p"][i],"d":x["night"],"pid":x["pid"]} for x in sorted([x for x in bas if x["ok"][i]],key=lambda x:(x["night"],-x["p"][i]),reverse=True)[:15]]
        T["rates"]=[{"n":x["nom"],"eq":x["eq"],"opp":x["opp"],"dom":x["dom"],"v":x["p"][i],"d":x["night"],"pid":x["pid"]} for x in sorted([x for x in R if x["p"][i]>=40 and not x["ok"][i]],key=lambda x:(x["night"],x["p"][i]),reverse=True)[:10]]
        if bas:
            # chaque situation est comparee aux AUTRES petits % (pas au % annonce) :
            # si tous les petits % passent un peu plus que prevu, ce n'est pas la situation qui l'explique
            gb=_bilan([(x["p"][i],x["ok"][i]) for x in bas]); k_=(gb["reel"]/gb["att"]) if gb.get("att") and gb.get("reel") else 1.0
            for lab,f in FACT:
                sub=[(x["p"][i],x["ok"][i]) for x in bas if f(x)]
                if len(sub)<20: continue
                d=_bilan(sub); d["lab"]=lab
                pa_=[min(.95,p/100.0*k_) for p,_o in sub]; att2=100.0*sum(pa_)/len(sub)
                se=100.0*math.sqrt(sum(q*(1-q) for q in pa_))/len(sub)
                z=(d["reel"]-att2)/se if se else 0
                d["lift"]=round(d["reel"]/att2,2) if att2 else None
                d["sig"]="" if len(sub)<30 else ("plus" if z>=2 else ("moins" if z<=-2 else ""))
                T["facteurs"].append(d)
            T["facteurs"].sort(key=lambda d:-(d.get("lift") or 0))
            par={}
            for x in bas: par.setdefault(x["pid"],[]).append(x)
            hab=[]
            for pid,L in par.items():
                ok_=sum(1 for x in L if x["ok"][i])
                if len(L)>=3 and ok_>=2:
                    attendu=sum(x["p"][i] for x in L)/100.0
                    hab.append({"n":L[0]["nom"],"eq":L[0]["eq"],"pid":pid,"fois":ok_,"sur":len(L),"att":round(100*attendu/len(L)),"reel":round(100.0*ok_/len(L)),"ratio":round(ok_/attendu,2) if attendu else None})
            T["habitues"]=sorted(hab,key=lambda h:(-(h["ratio"] or 0),-h["fois"]))[:6]
        if i<3 and not neuf:
            try:
                MJ=risque_modele(lg)["j"]; T["rq"]=MJ["t"][i]["S"]; T["rqn"]=MJ.get("nc",0)
            except Exception as e: print("fiabilite joueurs facteurs KO",e)
        out["types"][t]=T
    _pj_cache[lg]=(time.time(),out)
    return out
# ---- PEPITES : un petit % qui a une vraie occasion ce soir ----
# Le % de base tient deja compte de l'adversaire (buts attendus, gardien). La pepite ajoute ce que le SUIVI
# a appris : les situations ou les petits % passent plus souvent que prevu. Au debut (peu de matchs suivis),
# on part d'a priori prudents ; plus le suivi grossit, plus ce sont les vrais resultats qui decident.
PEP_T=(("but",0,"b"),("passe",1,"a"),("point",2,"p"))
PEP_BANDE={0:(6,20),1:(6,20),2:(10,30)}
PEP_PRIOR={"gfaible":1.10,"perm":1.08,"ouvert":1.08,"advfat":1.05,"l1":1.06,"l2":1.02,"l34":0.94,"gsolide":0.92,"solide":0.93,"ferme":0.93,"fat":0.97,"dom":1.02,"fav":1.03,"outs":0.97}
PEP_LAB={"gfaible":"gardien adverse en difficulté","perm":"défense adverse perméable","ouvert":"match ouvert","advfat":"adversaire fatigué","l1":"1re ligne","l2":"2e ligne","l34":"bas de l'alignement","gsolide":"gardien adverse solide","solide":"défense adverse solide","ferme":"match fermé","fat":"son équipe est fatiguée","dom":"à domicile","fav":"son équipe est favorite","outs":"son équipe est outsider"}
PEP_SV={"nhl":(0.895,0.912),"khl":(0.910,0.925),"liiga":(0.905,0.920),"magnus":(0.900,0.915)}
_pep_cache={}
def _pep_facteurs(x,Q):
    """Les situations qui s'appliquent a une ligne x (meme format que la table pj)."""
    k=[]
    if x.get("dom")==1: k.append("dom")
    ln=x.get("ln")
    if ln==1: k.append("l1")
    elif ln==2: k.append("l2")
    elif (ln or 0)>=3: k.append("l34")
    o,s_,g=x.get("obcm"),x.get("osv"),x.get("xg")
    if o:
        if o>=Q["obcm"][1]: k.append("perm")
        elif o<=Q["obcm"][0]: k.append("solide")
    if s_:
        if s_<=Q["osv"][0]: k.append("gfaible")
        elif s_>=Q["osv"][1]: k.append("gsolide")
    if g:
        if g>=Q["xg"][1]: k.append("ouvert")
        elif g<=Q["xg"][0]: k.append("ferme")
    if x.get("orep")==1: k.append("advfat")
    if x.get("rep")==1: k.append("fat")
    pw=x.get("pw") or 50
    if pw>=60: k.append("fav")
    elif pw<=40: k.append("outs")
    return k
def _pep_Q_ligue(lg,eq):
    """Seuils (bas, haut) quand le suivi est encore trop petit : on se cale sur la ligue de ce soir."""
    bc=[t.get("bcm") for t in (eq or {}).values() if t.get("bcm")]; bp=[t.get("bpm") for t in (eq or {}).values() if t.get("bpm")]
    q=lambda v,d:(_qt(v,1/3.0),_qt(v,2/3.0)) if len(v)>=6 else d
    return {"obcm":q(bc,(2.8,3.2)),"xg":q(bp,(2.8,3.2)),"osv":PEP_SV.get(lg,PEP_SV["nhl"])}
def pep_modele(lg):
    c=_pep_cache.get(lg)
    if c and time.time()-c[0]<600: return c[1]
    M={"n":0,"Q":None,"t":{}}
    try:
        rows=DB.q("SELECT dom,ln,xg,obcm,osv,rep,orep,pw,pb,pa,pp,g,a,pid,gid,eq FROM pj WHERE lg=? AND jou=1 AND COALESCE(vc,1)=1 ORDER BY night DESC LIMIT 20000",(lg,),"all") or []
    except Exception as e:
        print("pepites lecture KO",e); rows=[]
    R=[{"dom":r[0],"ln":r[1],"xg":r[2],"obcm":r[3],"osv":r[4],"rep":r[5],"orep":r[6],"pw":r[7],"p":(int(r[8] or 0),int(r[9] or 0),int(r[10] or 0)),
        "ok":((r[11] or 0)>0,(r[12] or 0)>0,(r[11] or 0)+(r[12] or 0)>0),"pid":str(r[13]),"tg":_tg(r[14],r[15],r[0])} for r in rows]
    M["n"]=len(R)
    if len(R)>=300:
        M["Q"]={k:(_qt([x[k] for x in R],1/3.0),_qt([x[k] for x in R],2/3.0)) for k in ("obcm","osv","xg")}
        for x in R: x["f"]=_pep_facteurs(x,M["Q"])
    for _nom,i,_c in PEP_T:
        a_,b_=PEP_BANDE[i]; bas=[x for x in R if a_<=x["p"][i]<b_]
        att=sum(x["p"][i] for x in bas)/100.0; ok=sum(1 for x in bas if x["ok"][i])
        k_=_appris(ok,att,20.0,len(set(x["tg"] for x in bas)),JM_KB) if bas else 1.0     # tous les petits % passent-ils plus (ou moins) que prevu ? (prudent)
        k_=max(0.75,min(1.3,k_)); F={}
        for key,prior in PEP_PRIOR.items():
            sub=[x for x in bas if key in (x.get("f") or ())]
            if not sub: F[key]=prior; continue
            e_=sum(x["p"][i] for x in sub)/100.0*k_; o_=sum(1 for x in sub if x["ok"][i])
            lift=o_/e_ if e_ else 1.0; w=_w_matchs(len(sub)/(len(sub)+150.0),len(set(x["tg"] for x in sub)),JM_K)
            F[key]=round(max(0.7,min(1.5,prior+(lift-prior)*w)),3)
        hab={}
        for x in bas: h=hab.setdefault(x["pid"],[0,0.0,0]); h[0]+=1 if x["ok"][i] else 0; h[1]+=x["p"][i]/100.0; h[2]+=1
        M["t"][i]={"k":round(k_,3),"F":F,"hab":{p_:h for p_,h in hab.items() if h[2]>=3},"n":len(bas)}
    _pep_cache[lg]=(time.time(),M)
    return M
def pepites(r,lg,eq):
    """Pour chaque equipe et chaque type (but, passe, point) : le petit % qui a la meilleure occasion ce soir."""
    M=pep_modele(lg); Q=_pep_Q_ligue(lg,eq); out={}
    for k,v in (M["Q"] or {}).items():           # une mesure absente du suivi (gardiens KHL, longtemps sans chiffres) : on garde les reperes de la ligue
        if v[0] is not None and v[1] is not None: Q[k]=v
    for cote in ("d","e"):
        dom_=cote=="d"; L=r.get("jd" if dom_ else "je") or []; lui=r["ext"] if dom_ else r["dom"]
        pd_=r.get("pd") or 50
        ctx={"dom":1 if dom_ else 0,"xg":r.get("xd" if dom_ else "xe"),"obcm":(eq.get(lui) or {}).get("bcm"),"osv":_sv01(r.get("ge" if dom_ else "gd")),
             "rep":r.get("rd" if dom_ else "re"),"orep":r.get("re" if dom_ else "rd"),"pw":round(pd_ if dom_ else 100-pd_)}
        ctx["rep"]=ctx["rep"] if isinstance(ctx["rep"],int) else None; ctx["orep"]=ctx["orep"] if isinstance(ctx["orep"],int) else None
        res={}
        for nom,i,c in PEP_T:
            T=M["t"].get(i) or {"k":1.0,"F":PEP_PRIOR,"hab":{}}; a_,b_=PEP_BANDE[i]
            nf=any(p.get("b0") for p in L)     # NHL : % final (p[nom]) et % de base (b0)
            ok_=[p for p in L if p.get("id") and p.get(nom) is not None and not p.get("ab")]
            top={str(p["id"]) for p in sorted(ok_,key=lambda p:-p[nom])[:4 if nf else 3]}
            best=None
            for p in ok_:
                v=p["b0"][i] if nf and p.get("b0") else p[nom]
                if str(p["id"]) in top or not (a_<=v<b_): continue
                if nf and p.get("b0") and p[nom]<v+1: continue      # le % final doit confirmer l'occasion
                x=dict(ctx); x["ln"]=_ligne(p.get("poste") or "")
                keys=_pep_facteurs(x,Q); mc=1.0; mj=1.0
                for k in keys:
                    if k in ("l1","l2","l34"): mj*=T["F"].get(k,1.0)    # ce qui tient au joueur
                    else: mc*=T["F"].get(k,1.0)                       # ce qui tient au match
                h=T["hab"].get(str(p["id"])); why=[k for k in sorted(keys,key=lambda k:-T["F"].get(k,1.0)) if T["F"].get(k,1.0)>=1.03][:3]
                if h and h[1]>0:
                    mh=max(0.85,min(1.35,1+(h[0]/h[1]-1)*h[2]/(h[2]+12.0))); mj*=mh
                    if mh>=1.04: why.append("hab")
                m=max(0.6,min(1.8,mc))*max(0.7,min(1.5,mj)); sc=v*m*T["k"]
                if best is None or sc>best[0]: best=(sc,m,p,why,h,v)
            if best and best[1]>=1.08:
                sc,m,p,why,h,v=best; q=p[nom] if nf and p.get("b0") else min(60.0,2.0*v,sc)   # estimation prudente : jamais plus du double
                lab=[PEP_LAB[k] for k in why if k in PEP_LAB]
                if "hab" in why and h: lab.append("passe souvent quand on ne l'attend pas (%d sur %d)"%(h[0],h[2]))
                res[c]={"id":p["id"],"nom":p.get("nom"),"v":v,"q":int(round(q)),"why":lab}
        if res: out[cote]=res
    return out or None
# ===================== RISQUES : ce qui fait passer (ou rater) les % =====================
# 1) Le contexte de chaque equipe d'apres le classement : rang, course aux series, attaque, defense, forme.
# 2) Il est enregistre avec chaque pronostic (match et joueurs), avant le match.
# 3) Apres les matchs, on mesure situation par situation si les % passent plus ou moins souvent que prevu.
# 4) Pour les prochains matchs : un % realiste, un niveau de risque et les raisons.
# Tant que le suivi est petit, on part d'estimations prudentes (a priori) ; plus il grossit, plus les vrais resultats decident.
SAISON_MJ={"nhl":82,"khl":68,"liiga":60,"magnus":44}
SERIES_N={"nhl":8,"khl":8,"liiga":10,"magnus":8}      # places qualificatives par conference (Liiga et Ligue Magnus : ligue entiere)
SERIES_R={"nhl":4,"khl":4,"liiga":5,"magnus":5}       # ecart (en points) sous lequel une equipe est "dans la course"
RQ_XG={"nhl":(5.6,6.6),"khl":(4.6,5.6),"liiga":(4.9,5.9),"magnus":(5.6,6.7)}
_ctxq={}
def _num(v,d=0.0):
    try: return float(v)
    except Exception: return d
def ctx_calc(lg,eq):
    """{equipe: contexte} : ce que le classement dit de chaque equipe (sans cache)."""
    T=[(ab,t) for ab,t in (eq or {}).items() if isinstance(t,dict) and _num(t.get("gp"))>0]
    out={}
    if len(T)<4: return out
    n=len(T); M=SAISON_MJ.get(lg,82); R_=SERIES_R.get(lg,4)
    ordre=lambda L:sorted(L,key=lambda x:(-_num(x[1].get("pts")),_num(x[1].get("gp")),-_num(x[1].get("v"))))
    rk={ab:i+1 for i,(ab,_t) in enumerate(ordre(T))}
    ar={ab:i+1 for i,(ab,_t) in enumerate(sorted(T,key=lambda x:-_num(x[1].get("bpm"))))}
    dr={ab:i+1 for i,(ab,_t) in enumerate(sorted(T,key=lambda x:_num(x[1].get("bcm"))))}
    N=SERIES_N.get(lg,8); grp={}
    if lg not in ("liiga","magnus"):
        for ab,t in T: grp.setdefault(str(t.get("conf") or "").strip(),[]).append((ab,t))
    if len(grp)<2 or "" in grp or any(len(L)<=N for L in grp.values()):
        grp={"":T}; N=N if lg in ("liiga","magnus") else 2*N
    for g_,L in grp.items():
        o=ordre(L); Ng=max(1,min(N,len(o)-1))
        for i,(ab,t) in enumerate(o):
            pos=i+1; pts=_num(t.get("pts")); prog=_num(t.get("gp"))/float(M)
            ec=pts-_num(o[Ng][1].get("pts")) if pos<=Ng else pts-_num(o[Ng-1][1].get("pts"))
            if prog>=1.0: enj="series"
            elif prog<0.2: enj="debut"
            elif abs(ec)<=R_: enj="course"
            elif pos<=Ng and ec>=3*R_ and prog>=0.5: enj="confort"
            elif pos>Ng and ec<=-3*R_ and prog>=0.5: enj="loin"
            else: enj="normal"
            n10=_num(t.get("l10v"))+_num(t.get("l10d"))+_num(t.get("l10dp"))
            fo=round((2*_num(t.get("l10v"))+_num(t.get("l10dp")))/(2.0*n10),2) if n10>=5 else None
            c={"rk":rk[ab],"n":n,"pos":pos,"N":Ng,"ng":len(o),"ec":int(round(ec)),"enj":enj,"ar":ar[ab],"dr":dr[ab],"fo":fo,
               "bpm":round(_num(t.get("bpm")),2),"bcm":round(_num(t.get("bcm")),2)}
            if g_: c["grp"]=g_
            if t.get("div"): c["div"]=str(t.get("div"))
            out[ab]=c
    return out
def ctx_ligue(lg,eq):
    """Comme ctx_calc, avec un petit cache ; ajoute aussi eq[equipe]["cx"] (affiche sur le site)."""
    eq=eq if isinstance(eq,dict) else {}
    sig=(id(eq),len(eq),sum(_num((t or {}).get("pts")) for t in eq.values() if isinstance(t,dict)),sum(_num((t or {}).get("gp")) for t in eq.values() if isinstance(t,dict)))
    c=_ctxq.get(lg)
    if c and c[0]==sig and time.time()-c[1]<300: out=c[2]
    else:
        out=ctx_calc(lg,eq); _ctxq[lg]=(sig,time.time(),out)
    for ab,cx in out.items():
        if isinstance(eq.get(ab),dict): eq[ab]["cx"]=cx
    return out
def _cx_court(c): return {k:c.get(k) for k in ("rk","pos","N","ec","enj","ar","dr","fo") if c.get(k) is not None}
def _cx_match(C,dom,ext,rd=None,re_=None,xd=None,xe=None):
    """Contexte d'un match, garde avec le pronostic (petit JSON)."""
    d=(C or {}).get(dom); e=(C or {}).get(ext)
    if not d or not e: return None
    out={"n":d.get("n"),"d":_cx_court(d),"e":_cx_court(e)}
    if d.get("div") and d.get("div")==e.get("div"): out["riv"]=1
    rep={}
    if isinstance(rd,int) and not isinstance(rd,bool): rep["d"]=rd
    if isinstance(re_,int) and not isinstance(re_,bool): rep["e"]=re_
    if rep: out["rep"]=rep
    try:
        if xd is not None and xe is not None: out["x"]=[round(float(xd),2),round(float(xe),2)]
    except Exception: pass
    return out
def _cx_joueur(C,moi,lui):
    a=(C or {}).get(moi); b=(C or {}).get(lui)
    if not a or not b: return None
    return {"n":a.get("n"),"rk":a.get("rk"),"ork":b.get("rk"),"enj":a.get("enj"),"oenj":b.get("enj"),"ar":a.get("ar"),"odr":b.get("dr"),"fo":a.get("fo"),"ofo":b.get("fo")}
def _jz(o): return json.dumps(o,separators=(",",":"),ensure_ascii=True) if o else None
def _jl(s):
    try: return json.loads(s) if s else None
    except Exception: return None
# ---- les situations d'un MATCH, vues du cote du favori annonce ----
RQ_PRIOR={"fdom":1.0,"ecart":1.5,"inv":-2.5,"proche":-1.0,"ffat":-1.5,"ofat":1.0,"ffo":0.5,"fmal":-1.5,"ofo":-1.0,"omal":0.5,
          "ocourse":-1.5,"fcourse":0.5,"fconf":-1.0,"oloin":1.0,"floin":-1.5,"debut":-1.5,"series":-1.0,"riv":-1.0,
          "fatt":0.5,"odef":-1.0,"operm":1.0,"ouvert":0.0,"ferme":-1.0}
RQ_BANDES=((50,55),(55,60),(60,65),(65,70),(70,101))
RQ_K=60.0     # nombre de matchs a partir duquel le suivi pese autant que l'a priori
def _rq_cles_match(fav,cx,lg="nhl"):
    k=["fdom"] if fav=="d" else []      # reference : favori a l'exterieur
    if not cx: return k
    adv="e" if fav=="d" else "d"
    f=cx.get(fav) or {}; o=cx.get(adv) or {}; n=cx.get("n") or 0; t3=max(3.0,n/3.0)
    rf,ro=f.get("rk"),o.get("rk")
    if rf and ro:
        if ro-rf>=t3: k.append("ecart")
        elif rf-ro>=3: k.append("inv")
        elif abs(rf-ro)<=3: k.append("proche")
    rep=cx.get("rep") or {}
    if rep.get(fav)==1: k.append("ffat")
    if rep.get(adv)==1: k.append("ofat")
    ff,of=f.get("fo"),o.get("fo")
    if ff is not None:
        if ff>=0.65: k.append("ffo")
        elif ff<=0.35: k.append("fmal")
    if of is not None:
        if of>=0.65: k.append("ofo")
        elif of<=0.35: k.append("omal")
    ef,eo=f.get("enj"),o.get("enj")
    if eo=="course": k.append("ocourse")
    if ef=="course": k.append("fcourse")
    if ef=="confort": k.append("fconf")
    if eo=="loin": k.append("oloin")
    if ef=="loin": k.append("floin")
    if ef=="debut" or eo=="debut": k.append("debut")
    if ef=="series" and eo=="series": k.append("series")
    if cx.get("riv"): k.append("riv")
    if f.get("ar") and f["ar"]<=t3: k.append("fatt")
    if o.get("dr"):
        if o["dr"]<=t3: k.append("odef")
        elif o["dr"]>n-t3: k.append("operm")
    x=cx.get("x")
    if isinstance(x,list) and len(x)==2:
        s=_num(x[0])+_num(x[1]); lo,hi=RQ_XG.get(lg,RQ_XG["nhl"])
        if s>=hi: k.append("ouvert")
        elif s<=lo: k.append("ferme")
    return k
# ---- les situations d'un JOUEUR (en plus de celles des pepites) ----
RJ_PRIOR=dict(PEP_PRIOR); RJ_PRIOR.pop("l2",None); RJ_PRIOR["dom"]=1.03; RJ_PRIOR["l1"]=1.05; RJ_PRIOR["l34"]=0.93   # references : 2e ligne, a l'exterieur
RJ_PRIOR.update({"D":1.0,"attfort":1.04,"attfaible":0.96,"advmieux":0.96,"advmoins":1.04,"course":1.0,"confort":0.99,
                                         "advcourse":0.98,"advloin":1.03,"forme":1.03,"mal":0.97,"advmal":1.02})
RJ_BANDES=((0,10),(10,20),(20,30),(30,40),(40,50),(50,101))
RJ_K=150.0
JM_K=80.0     # matchs d'equipe differents avant qu'une SITUATION (favori, gardien faible...) pese autant que l'a priori
JM_KB=60.0    # idem pour le niveau par tranche de % (tous les % d une tranche bougent ensemble un soir de buts)
def _tg(gid,eq,dom):
    """Le match d'equipe d'une ligne du suivi : les 18 joueurs d'une equipe dans un match = une seule preuve (ils montent ou baissent ensemble)."""
    return (str(gid),str(eq) if eq is not None else str(dom))
def _w_matchs(w,nm,K):
    """Poids du suivi : jamais plus que ce que permet le nombre de matchs d'equipe differents."""
    return min(w,nm/(nm+K)) if nm>0 else 0.0
def _appris(o,e,K,nm,KM,prior=1.0):
    """o reussites pour e attendues -> multiplicateur appris, prudent tant qu'il y a peu de reussites attendues (K) OU peu de matchs (KM)."""
    if e<=0: return prior
    return prior+(o/e-prior)*_w_matchs(e/(e+K),nm,KM)
def _rq_cles_cx_j(c):
    k=[]
    if not c: return k
    n=c.get("n") or 0; t3=max(3.0,n/3.0)
    ar=c.get("ar")
    if ar:
        if ar<=t3: k.append("attfort")
        elif ar>n-t3: k.append("attfaible")
    rk,ork=c.get("rk"),c.get("ork")
    if rk and ork:
        if rk-ork>=t3: k.append("advmieux")
        elif ork-rk>=t3: k.append("advmoins")
    if c.get("enj")=="course": k.append("course")
    if c.get("enj")=="confort": k.append("confort")
    if c.get("oenj")=="course": k.append("advcourse")
    if c.get("oenj")=="loin": k.append("advloin")
    fo,ofo=c.get("fo"),c.get("ofo")
    if fo is not None:
        if fo>=0.65: k.append("forme")
        elif fo<=0.35: k.append("mal")
    if ofo is not None and ofo<=0.35: k.append("advmal")
    return k
def _rq_Q(R,lg):
    D=_pep_Q_ligue(lg,None)
    if len(R)<300: return D,False
    Q={}
    for k in ("obcm","osv","xg"):
        a,b=_qt([x[k] for x in R],1/3.0),_qt([x[k] for x in R],2/3.0)
        Q[k]=(a,b) if a is not None and b is not None else D[k]
    return Q,True
def _rq_modele_matchs(lg):
    try: rows=DB.q("SELECT pd,res,cx FROM prev WHERE lg=? AND res IS NOT NULL AND COALESCE(vc,1)=1 ORDER BY night DESC,created DESC LIMIT 2000",(lg,),"all") or []
    except Exception as e:
        print("risques matchs lecture KO",e); rows=[]
    L=[]
    for pd_,res,cx in rows:
        pd_=int(pd_ or 50); fav="d" if pd_>=50 else "e"; p=max(pd_,100-pd_); c=_jl(cx)
        L.append((p,(res=="d")==(fav=="d"),_rq_cles_match(fav,c,lg),bool(c)))
    def bande(p):
        for j,(a,b) in enumerate(RQ_BANDES):
            if a<=p<b: return j
        return len(RQ_BANDES)-1
    bd=[bande(x[0]) for x in L]; obs=[100.0 if x[1] else 0.0 for x in L]
    idx={}; ib={}
    for i_,x in enumerate(L):
        ib.setdefault(bd[i_],[]).append(i_)
        for k in x[2]:
            if k in RQ_PRIOR: idx.setdefault(k,[]).append(i_)
    # tout est estime ENSEMBLE : la tranche de % (le niveau de base) et chaque situation,
    # mesuree une fois les autres prises en compte (deux situations qui vont souvent ensemble ne comptent pas deux fois)
    cal=[0.0]*len(RQ_BANDES); eff={k:float(p_) for k,p_ in RQ_PRIOR.items()}
    pred=[x[0]+sum(eff.get(k,0.0) for k in x[2]) for x in L]
    def maj(sub,old,new):
        if new!=old:
            for i_ in sub: pred[i_]+=new-old
    for _it in range(6):
        for j,sub in ib.items():
            old=cal[j]; new=max(-15.0,min(15.0,sum(obs[i_]-(pred[i_]-old) for i_ in sub)/(len(sub)+40.0)))
            maj(sub,old,new); cal[j]=new
        for k,prior in RQ_PRIOR.items():
            sub=idx.get(k)
            if not sub: continue
            old=eff[k]; new=max(-8.0,min(8.0,(sum(obs[i_]-(pred[i_]-old) for i_ in sub)+RQ_K*prior)/(len(sub)+RQ_K)))
            maj(sub,old,new); eff[k]=new
    bandes=[]
    for j,(a,b) in enumerate(RQ_BANDES):
        sub=ib.get(j) or []; n=len(sub)
        if n: bandes.append({"a":a,"b":min(b,100),"n":n,"att":round(sum(L[i_][0] for i_ in sub)/float(n),1),"reel":round(sum(obs[i_] for i_ in sub)/n,1),"d":round(cal[j],1)})
    F={}; S=[]; N={}
    for k,prior in RQ_PRIOR.items():
        sub=idx.get(k) or []; n=len(sub); N[k]=n; F[k]=round(eff[k],2)
        if n:
            ex=[min(97.0,max(3.0,L[i_][0]+cal[bd[i_]])) for i_ in sub]; exp=sum(ex)/n; reel=sum(obs[i_] for i_ in sub)/n
            var=sum((q/100.0)*(1-q/100.0) for q in ex); se=100.0*math.sqrt(var)/n if var>0 else 0; z=eff[k]/se if se else 0   # l'effet PROPRE est-il plus grand que le hasard ?
            S.append({"k":k,"n":n,"att":round(sum(L[i_][0] for i_ in sub)/float(n),1),"exp":round(exp,1),"reel":round(reel,1),"brut":round(reel-exp,1),
                      "eff":round(eff[k],1),"pri":prior,"sig":"" if n<30 else ("plus" if z>=2.5 else ("moins" if z<=-2.5 else ""))})
        else:
            S.append({"k":k,"n":0,"eff":prior,"pri":prior,"sig":""})
    S.sort(key=lambda d:-(d.get("eff") or 0))
    return {"n":len(L),"nc":sum(1 for x in L if x[3]),"cal":{a:round(cal[j],2) for j,(a,_b) in enumerate(RQ_BANDES)},"bandes":bandes,"F":F,"S":S,"N":N}
def _rq_modele_joueurs(lg):
    try: rows=DB.q("SELECT dom,pos,ln,xg,obcm,osv,rep,orep,pw,pb,pa,pp,g,a,cx,gid,eq FROM pj WHERE lg=? AND jou=1 AND COALESCE(vc,1)=1 ORDER BY night DESC LIMIT 15000",(lg,),"all") or []
    except Exception as e:
        print("risques joueurs lecture KO",e); rows=[]
    R=[]
    for r in rows:
        g,a=int(r[12] or 0),int(r[13] or 0)
        R.append({"dom":r[0],"pos":r[1],"ln":r[2],"xg":r[3],"obcm":r[4],"osv":r[5],"rep":r[6],"orep":r[7],"pw":r[8],
                  "p":(int(r[9] or 0),int(r[10] or 0),int(r[11] or 0)),"ok":(g>0,a>0,g+a>0),"c":_jl(r[14]),"tg":_tg(r[15],r[16],r[0])})
    Q,vrai=_rq_Q(R,lg)
    idx={}
    for i_,x in enumerate(R):
        x["f"]=[k for k in _pep_facteurs(x,Q)+(["D"] if x["pos"]=="D" else [])+_rq_cles_cx_j(x["c"]) if k in RJ_PRIOR]
        for k in x["f"]: idx.setdefault(k,[]).append(i_)
    NMK={k:len(set(R[i_]["tg"] for i_ in s_)) for k,s_ in idx.items()}      # matchs d'equipe differents par situation
    M={"n":len(R),"nm":len(set(x["tg"] for x in R)),"nc":sum(1 for x in R if x["c"]),"Q":Q if vrai else None,"t":{}}
    def bande(v):
        for j,(a_,b_) in enumerate(RJ_BANDES):
            if a_<=v<b_: return j
        return len(RJ_BANDES)-1
    for i in range(3):
        base=[min(0.95,x["p"][i]/100.0) for x in R]; ok_=[1 if x["ok"][i] else 0 for x in R]; bd=[bande(x["p"][i]) for x in R]
        ib={}
        for i_ in range(len(R)): ib.setdefault(bd[i_],[]).append(i_)
        NMB={j:len(set(R[i_]["tg"] for i_ in s_)) for j,s_ in ib.items()}
        cal=[1.0]*len(RJ_BANDES); lf={k:float(p_) for k,p_ in RJ_PRIOR.items()}; P_=[1.0]*len(R)
        for i_,x in enumerate(R):
            for k in x["f"]: P_[i_]*=lf[k]
        def maj(sub,old,new):
            if new!=old:
                r_=new/old
                for i_ in sub: P_[i_]*=r_
        for _it in range(3):      # niveau de base par tranche de %, puis chaque situation une fois les autres prises en compte
            for j,sub in ib.items():
                old=cal[j]; e_=sum(base[i_]*P_[i_] for i_ in sub)/old; o_=sum(ok_[i_] for i_ in sub)
                new=max(0.7,min(1.4,_appris(o_,e_,15.0,NMB[j],JM_KB))); maj(sub,old,new); cal[j]=new
            for k,prior in RJ_PRIOR.items():
                sub=idx.get(k)
                if not sub: continue
                old=lf[k]; e_=sum(base[i_]*P_[i_] for i_ in sub)/old; o_=sum(ok_[i_] for i_ in sub)
                raw=o_/e_ if e_ else 1.0; new=max(0.7,min(1.5,prior+(raw-prior)*_w_matchs(len(sub)/(len(sub)+RJ_K),NMK.get(k,0),JM_K)))
                maj(sub,old,new); lf[k]=new
        F={}; S=[]; N={}; NM={}
        for k,prior in RJ_PRIOR.items():
            sub=idx.get(k) or []; n=len(sub); N[k]=n; nm=NMK.get(k,0); NM[k]=nm; L_=lf[k]; F[k]=round(L_,3)
            if n:
                ex=[min(0.95,base[i_]*cal[bd[i_]]) for i_ in sub]; e_=sum(ex); o_=sum(ok_[i_] for i_ in sub)
                qq=[min(0.95,base[i_]*P_[i_]) for i_ in sub]; var=sum(q*(1-q) for q in qq); se=math.sqrt(var)/sum(qq) if var>0 and sum(qq)>0 else 0
                se*=math.sqrt(max(1.0,n/float(max(1,nm))))      # les joueurs d'un meme match bougent ensemble : moins de preuves qu'il n'y parait
                z=(L_-1.0)/se if se else 0      # l'effet PROPRE est-il plus grand que le hasard ?
                S.append({"k":k,"n":n,"att":round(sum(R[i_]["p"][i] for i_ in sub)/float(n),1),"exp":round(100.0*e_/n,1),"reel":round(100.0*o_/n,1),
                          "lift":round(L_,2),"brut":round(o_/e_,2) if e_ else None,"pri":prior,"nm":nm,"sig":"" if nm<30 else ("plus" if z>=2.5 else ("moins" if z<=-2.5 else ""))})
            else:
                S.append({"k":k,"n":0,"lift":prior,"pri":prior,"sig":""})
        S.sort(key=lambda d:-(d.get("lift") or 0))
        M["t"][i]={"cal":[round(c_,3) for c_ in cal],"F":F,"S":S,"N":N,"NM":NM}
    return M
_rq_cache={}; _rq_lk=threading.Lock()
def _rq_calc(lg): return {"m":_rq_modele_matchs(lg),"j":_rq_modele_joueurs(lg)}
def risque_modele(lg):
    c=_rq_cache.get(lg)
    if c and time.time()-c[0]<600: return c[1]
    if c:
        # perime : on ressert l'ancien tout de suite et on recalcule en arriere-plan
        if _rq_lk.acquire(blocking=False):
            def job():
                try: _rq_cache[lg]=(time.time(),_rq_calc(lg))
                except Exception as e: print("risques recalcul KO",lg,e)
                finally: _rq_lk.release()
            try: threading.Thread(target=job,daemon=True).start()
            except Exception: _rq_lk.release()
        return c[1]
    M=_rq_calc(lg); _rq_cache[lg]=(time.time(),M)
    return M
def _rq_cal(mm,p):
    for a,b in RQ_BANDES:
        if a<=p<b: return _num((mm.get("cal") or {}).get(a))
    return 0.0
def risque_joueurs(lg,r,eq,C,M):
    """Pour chaque equipe : par combien multiplier les % buteur / passeur / point ce soir, et pourquoi."""
    MJ=M["j"]; T=MJ["t"]; Q=MJ.get("Q") or _pep_Q_ligue(lg,eq)
    out={"cal":[T[i]["cal"] for i in range(3)],"ln":{k:[round(T[i]["F"].get(k,RJ_PRIOR.get(k,1.0)),3) for i in range(3)] for k in ("l1","l34","D")},"n":MJ.get("n",0)}
    pd_=r.get("pd") or 50
    for cote in ("d","e"):
        dom_=cote=="d"; moi,lui=(r.get("dom"),r.get("ext")) if dom_ else (r.get("ext"),r.get("dom"))
        rep=r.get("rd" if dom_ else "re"); orep=r.get("re" if dom_ else "rd")
        x={"dom":1 if dom_ else 0,"xg":r.get("xd" if dom_ else "xe"),"obcm":(eq.get(lui) or {}).get("bcm"),"osv":_sv01(r.get("ge" if dom_ else "gd")),
           "rep":rep if isinstance(rep,int) else None,"orep":orep if isinstance(orep,int) else None,"pw":round(pd_ if dom_ else 100-pd_)}
        keys=[k for k in _pep_facteurs(x,Q)+_rq_cles_cx_j(_cx_joueur(C,moi,lui)) if k in RJ_PRIOR]
        m=[]
        for i in range(3):
            v=1.0
            for k in keys: v*=T[i]["F"].get(k,RJ_PRIOR.get(k,1.0))
            m.append(round(max(0.75,min(1.35,v)),3))
        F2=T[2]["F"]
        kk=sorted(keys,key=lambda k:-abs(math.log(max(0.01,F2.get(k,RJ_PRIOR.get(k,1.0))))))
        out[cote]={"m":m,"k":[[k,round(F2.get(k,RJ_PRIOR.get(k,1.0)),2),(T[2].get("NM") or T[2]["N"]).get(k,0)] for k in kk]}
        gk_=[1.0,1.0,1.0]
        for i in range(3):
            for k in keys:
                if k in ("gfaible","gsolide"): gk_[i]*=T[i]["F"].get(k,RJ_PRIOR.get(k,1.0))
        if any(abs(v-1)>=0.005 for v in gk_): out[cote]["gk"]=[round(v,3) for v in gk_]
    return out
def risque_match(lg,r,eq):
    """% realiste du favori, niveau de risque et raisons (+ les % joueurs)."""
    C=ctx_ligue(lg,eq); M=risque_modele(lg); mm=M["m"]
    pd_=int(round(r.get("pd") or 50)); fav="d" if pd_>=50 else "e"; p=max(pd_,100-pd_)
    cx=_cx_match(C,r.get("dom"),r.get("ext"),r.get("rd"),r.get("re"),r.get("xd"),r.get("xe"))
    keys=_rq_cles_match(fav,cx,lg); F=mm.get("F") or {}; N=mm.get("N") or {}
    f=[(k,F.get(k,RQ_PRIOR.get(k,0.0))) for k in keys]
    dc=_rq_cal(mm,p); tot=max(-10.0,min(10.0,sum(v for _k,v in f)))
    pr=int(round(max(45.0,min(92.0,p+dc+tot))))
    out={"p":p,"fav":fav,"pr":pr,"nv":0 if pr>=68 else (1 if pr>=58 else 2),"cal":round(dc,1),"n":mm.get("n",0),
         "f":[[k,round(v,1),N.get(k,0)] for k,v in sorted(f,key=lambda z:-abs(z[1]))]}
    try: out["j"]=risque_joueurs(lg,r,eq,C,M)
    except Exception as e: print("risques joueurs KO",lg,type(e).__name__,e)
    return out
# ===================== % FINAL NHL : un seul % par joueur, qui reunit tous les calculs =====================
# Comme les pepites, mais pour tous les joueurs. On part du % de base (rythme de la saison x buts attendus de son
# equipe ce soir) et on le corrige par tout ce que le site sait :
#  1) son vrai talent : peu de matchs joues -> prudence ; beaucoup de buts sur peu de tirs -> ca ne dure pas
#  2) la superiorite numerique : ses buts en avantage numerique face a une inferiorite adverse faible ou solide
#  3) son temps de jeu et sa forme sur ses 5 derniers matchs (promu sur le 1er trio, ou mis de cote)
#  4) les blesses connus et les matchs qu'il vient de manquer
#  5) ce que le SUIVI a appris : contexte du match, place dans l'alignement, fiabilite de ce niveau de %
#  6) ses propres resultats face a nos % (certains passent plus souvent que prevu, d'autres moins)
# Chaque correction est bornee, et le total aussi : jamais moins de la moitie du % de base, jamais beaucoup plus.
import unicodedata
FIN_PRI={"F":(0.22,0.30,0.52),"D":(0.07,0.26,0.33)}   # rythme moyen par match (buts, passes, points)
FIN_SH={"F":0.105,"D":0.05}                            # reussite au tir moyenne
FIN_ABS=("absent","reserve des blesses","reserve longue duree","suspendu","out","injured reserve","suspension")
FIN_DOUTE={"incertain":0.75,"peu probable":0.35,"probable":0.95}
NHLS="https://api.nhle.com/stats/rest/en/team/summary"
_nhl_ids={}
_st={"t":0.0,"d":None,"essai":0.0,"err":"","n":0,"via":"","msg":[]}
def _nom_cle(s):
    s=unicodedata.normalize("NFD",str(s or "")); s="".join(c for c in s if not unicodedata.combining(c)).lower()
    return " ".join("".join(c if c.isalnum() else " " for c in s).split())
def _saison_nhl():
    d=datetime.now(ET).date(); y=d.year if d.month>=8 else d.year-1
    return "%d%d"%(y,y+1)
def _nhls_urls(s_):
    """Plusieurs facons de demander le meme tableau a la NHL : si l'une est refusee, on essaie la suivante."""
    q="%20and%20"
    return [("adresse 1 (simple)",NHLS+"?cayenneExp=seasonId="+s_+q+"gameTypeId=2"),
            ("adresse 2 (comme NHL.com)",NHLS+"?isAggregate=false&isGame=false&sort=%5B%7B%22property%22:%22points%22,%22direction%22:%22DESC%22%7D%5D&start=0&limit=50&factCayenneExp=gamesPlayed%3E=1&cayenneExp=gameTypeId=2"+q+"seasonId%3C="+s_+q+"seasonId%3E="+s_),
            ("adresse 3 (sans tri)",NHLS+"?isAggregate=false&isGame=false&start=0&limit=50&cayenneExp=gameTypeId=2"+q+"seasonId="+s_)]
def _get_msg(url,timeout=15):
    """GET JSON. En cas de refus, renvoie aussi le message d'erreur de la NHL (pour le diagnostic)."""
    r=reseau.get(url,timeout=timeout,headers=UA)
    code=getattr(r,"status_code",0); j=None
    try: j=r.json()
    except Exception: j=None
    msg=""
    if code!=200:
        if isinstance(j,dict):
            for k_ in ("message","error","errors","detail"):
                if j.get(k_): msg=str(j.get(k_)); break
        if not msg:
            try: msg=str(getattr(r,"text","") or "")
            except Exception: msg=""
        msg=" ".join(re.sub(r"<[^>]*>"," ",msg).split())[:180]
    return code,j,msg
def _st_lire(j,eq):
    noms={_nom_cle(t.get("nom")):ab for ab,t in (eq or {}).items() if isinstance(t,dict) and t.get("nom")}
    out={}
    L_=j.get("data") if isinstance(j,dict) else None
    for x in L_ if isinstance(L_,list) else []:
        if not isinstance(x,dict): continue
        ab=_nhl_ids.get(x.get("teamId")) or noms.get(_nom_cle(x.get("teamFullName")))
        pp,pk=x.get("powerPlayPct"),x.get("penaltyKillPct")
        if not ab or not isinstance(pp,(int,float)) or not isinstance(pk,(int,float)): continue
        if pk>1: pp,pk=pp/100.0,pk/100.0        # parfois donne en %
        if 0<pk<1: out[ab]={"pp":float(pp),"pk":float(pk),"n":int(_n(x.get("gamesPlayed")))}
    return out
# ---- secours : % de superiorite / inferiorite numerique lus chez ESPN (quand la NHL refuse la saison) ----
ESPN_CORE="https://sports.core.api.espn.com/v2/sports/hockey/leagues/nhl"
_esid={"t":0.0,"d":{}}
def _espn_ids():
    """{abreviation NHL: numero d'equipe ESPN} (garde 24 h)."""
    if _esid["d"] and time.time()-_esid["t"]<86400: return _esid["d"]
    out={}
    try:
        j=getj(ESPN+"/teams",tries=2,timeout=15)
        for sp in (j or {}).get("sports") or []:
            for lg in (sp or {}).get("leagues") or []:
                for t in (lg or {}).get("teams") or []:
                    tm=t.get("team") if isinstance(t,dict) else None
                    if isinstance(tm,dict) and tm.get("id") and tm.get("abbreviation"):
                        out[e2n(tm["abbreviation"])]=str(tm["id"])
    except Exception as e:
        print("ESPN liste des equipes KO",e)
    if len(out)>=16: _esid.update(t=time.time(),d=out)
    return out or _esid["d"]
def _stats_plat(j):
    """Toutes les stats {nom en minuscules: valeur} trouvees dans une reponse ESPN, quelle que soit sa forme."""
    out={}
    def val(x):
        v=x.get("value")
        if isinstance(v,(int,float)) and not isinstance(v,bool): return float(v)
        try: return float(str(x.get("displayValue","")).replace("%","").replace(",",".").strip())
        except Exception: return None
    def walk(o,d=0):
        if d>14: return
        if isinstance(o,dict):
            nm=o.get("name")
            if isinstance(nm,str) and ("value" in o or "displayValue" in o):
                v=val(o)
                if v is not None: out.setdefault(nm.lower(),v)
            for v in o.values():
                if isinstance(v,(dict,list)): walk(v,d+1)
        elif isinstance(o,list):
            for v in o: walk(v,d+1)
    walk(j); return out
_PP_N=("powerplaypct","powerplaypercentage","powerplaypctg")
_PK_N=("penaltykillpct","penaltykillpercentage","penaltykillpctg")
def _espn_pp(st,gp0=0):
    def pc(v): return None if v is None else (v/100.0 if v>1 else v)
    pp=next((pc(st[k]) for k in _PP_N if st.get(k) is not None),None)
    pk=next((pc(st[k]) for k in _PK_N if st.get(k) is not None),None)
    if pp is None and st.get("powerplaygoals") is not None and st.get("powerplayopportunities"):
        pp=st["powerplaygoals"]/st["powerplayopportunities"]
    if pk is None:
        ga=next((st[k] for k in ("powerplaygoalsagainst","ppgoalsagainst") if st.get(k) is not None),None)
        n=next((st[k] for k in ("timesshorthanded","penaltykillopportunities","shorthandedopportunities") if st.get(k)),None)
        if ga is not None and n: pk=1-ga/n
    if pp is None or pk is None or not (0.03<pp<0.5) or not (0.5<pk<0.98): return None
    gp=next((st[k] for k in ("gamesplayed","games") if st.get(k)),0) or gp0
    return {"pp":float(pp),"pk":float(pk),"n":int(gp or 0)}
def _espn_team_pp(ab,eid,gp0):
    urls=[("ESPN",ESPN+"/teams/"+(eid or NHL2ESPN.get(ab,ab).lower())+"/statistics")]
    if eid: urls.append(("ESPN (core)",ESPN_CORE+"/seasons/"+_saison_nhl()[4:]+"/types/2/teams/"+eid+"/statistics"))
    vus=set(); der=[]
    for nom,u in urls:
        try:
            code,j,msg=_get_msg(u)
            if code!=200:
                der.append("%s : HTTP %d%s"%(nom,code,(" « "+msg+" »") if msg else "")); continue
            st=_stats_plat(j); vus|=set(st)
            r=_espn_pp(st,gp0)
            if r: return r,vus,"",nom
            der.append(nom+" : pas de % trouvé")
        except Exception as e:
            der.append(nom+" : "+(type(e).__name__+" "+str(e))[:90])
    return None,vus," / ".join(der),""
def st_espn(eq):
    ids=_espn_ids(); teams=[ab for ab,t in (eq or {}).items() if isinstance(t,dict)] or list(ALL_TEAMS)
    with ThreadPoolExecutor(max_workers=6) as exe:
        res=list(exe.map(lambda ab:_espn_team_pp(ab,ids.get(ab),_n(((eq or {}).get(ab) or {}).get("gp"))),teams))
    out={}; vus=set(); errs=[]; src={}
    for ab,(r,v,er,nom) in zip(teams,res):
        vus|=v
        if r: out[ab]=r; src[nom]=src.get(nom,0)+1
        elif er: errs.append(er)
    return out,vus,errs,src
def st_equipes(eq):
    """Superiorite / inferiorite numerique de chaque equipe : {abreviation: {"pp","pk","n"}} (gardees 6 h)."""
    if _st["d"] is not None and time.time()-_st["t"]<6*3600: return _st["d"]
    if time.time()-_st["essai"]<1800: return _st["d"]
    _st["essai"]=time.time()
    neq=len([1 for t in (eq or {}).values() if isinstance(t,dict)]) or 32
    besoin=min(16,max(4,int(0.7*neq))); notes=[]
    for nom,url in _nhls_urls(_saison_nhl()):
        try:
            code,j,msg=_get_msg(url)
            if code!=200:
                notes.append("%s : refusée (HTTP %d)%s"%(nom,code,(" « "+msg+" »") if msg else "")); continue
            out=_st_lire(j,eq)
            if len(out)>=besoin:
                _st.update(d=out,t=time.time(),err="",n=len(out),via=nom,msg=notes)
                if notes: print("superiorite numerique : lue par",nom,"apres",notes)
                return _st["d"]
            notes.append("%s : %d équipe(s) reconnue(s) seulement"%(nom,len(out)))
        except Exception as e:
            notes.append("%s : %s"%(nom,(type(e).__name__+" "+str(e))[:120]))
    try:      # secours ESPN
        out,vus,errs,src=st_espn(eq)
        if len(out)>=besoin:
            nom="ESPN"+(" (core)" if src.get("ESPN (core)",0)>src.get("ESPN",0) else "")
            _st.update(d=out,t=time.time(),err="",n=len(out),via=nom,msg=notes)
            print("superiorite numerique : lue chez",nom,len(out),"equipes")
            return _st["d"]
        pp_vus=sorted(k for k in vus if "power" in k or "penalty" in k or "short" in k)
        notes.append("ESPN : %d équipe(s) lue(s)"%len(out)+((" · "+errs[0]) if errs else "")+((" · stats vues : "+", ".join(pp_vus[:12])) if pp_vus else (" · aucune stat de supériorité vue" if vus else "")))
    except Exception as e:
        notes.append("ESPN : "+(type(e).__name__+" "+str(e))[:120])
    _st["err"]=" | ".join(notes)[:700]; _st["msg"]=notes; print("superiorite numerique KO",_st["err"])
    return _st["d"]
# ---- forme : les 5 derniers matchs des joueurs du haut de l'alignement, lus en arriere-plan (gardes 6 h) ----
_fo={}; _foq=[]; _fo_lk=threading.Lock(); _fo_st={"th":None,"ok":0,"ko":0}
def _toi_s(v):
    try:
        if isinstance(v,(int,float)): return float(v)
        m_,s_=str(v).split(":")[:2]; return int(m_)*60+int(s_)
    except Exception: return None
def forme_joueur(pid,lire=True):
    pid=str(pid); c=_fo.get(pid)
    if c and time.time()-c[0]<6*3600: return c[1]
    if lire:
        with _fo_lk:
            if pid not in _foq and len(_foq)<600: _foq.append(pid)
            th=_fo_st["th"]
            if th is None or not th.is_alive():
                th=threading.Thread(target=_fo_worker,daemon=True); _fo_st["th"]=th; th.start()
    return c[1] if c else None
def _fo_worker():
    while True:
        with _fo_lk:
            if not _foq:
                _fo_st["th"]=None; return
            pid=_foq.pop(0)
        c=_fo.get(pid)
        if c and time.time()-c[0]<6*3600: continue
        try:
            L=getj(NHL+"/player/"+pid+"/landing",tries=2,timeout=12)
            g5=[]
            for x in (L or {}).get("last5Games") or []:
                if isinstance(x,dict) and x.get("gameDate"):
                    g5.append({"d":str(x.get("gameDate"))[:10],"g":int(_n(x.get("goals"))),"a":int(_n(x.get("assists"))),"p":int(_n(x.get("points"))),
                               "s":int(_n(x.get("shots"))),"toi":_toi_s(x.get("toi")),
                               "st":int(_n(x.get("gamesStarted"))) if x.get("gamesStarted") is not None else (1 if (_toi_s(x.get("toi")) or 0)>=1800 else 0)})
            g5.sort(key=lambda x:x["d"],reverse=True)
            _fo[pid]=(time.time(),{"g5":g5[:5],"fd":datetime.now(ET).date().isoformat()}); _fo_st["ok"]+=1
        except Exception as e:
            _fo_st["ko"]+=1; print("forme joueur KO",pid,type(e).__name__,str(e)[:80])
            _fo[pid]=(time.time()-5*3600,c[1] if c else None)     # nouvel essai dans 1 h
        if len(_fo)>1500:
            try:
                for k,_v in sorted(list(_fo.items()),key=lambda kv:kv[1][0])[:300]: _fo.pop(k,None)
            except Exception: pass
        time.sleep(0.6)
# ---- les resultats passes de chaque joueur face a nos % (d'apres le suivi, garde 15 min) ----
_ph={}
def pj_hist(lg):
    c=_ph.get(lg)
    if c and time.time()-c[0]<900: return c[1]
    H={}
    try:
        debut=(datetime.now(FUSEAU)-timedelta(days=400)).strftime("%Y-%m-%d")
        for pid,pb,pa,pp,g,a in DB.q("SELECT pid,pb,pa,pp,g,a FROM pj WHERE lg=? AND jou=1 AND COALESCE(vc,1)=1 AND night>=?",(lg,debut),"all") or []:
            h=H.setdefault(str(pid),[[0,0.0],[0,0.0],[0,0.0],0]); g,a=int(g or 0),int(a or 0)
            for i,(v,ok) in enumerate(((pb,g>0),(pa,a>0),(pp,g+a>0))):
                h[i][0]+=1 if ok else 0; h[i][1]+=min(0.95,_n(v)/100.0)
            h[3]+=1
    except Exception as e:
        print("historique joueurs KO",e)
        if c:
            _ph[lg]=(time.time()-600,c[1]); return c[1]
    _ph[lg]=(time.time(),H)
    return H
# ---- les blesses deja lus (liste ESPN, rafraichie par le robot) : sans jamais attendre ----
_blz={"t":0.0,"src":None,"d":None,"lance":0.0}
def _blesses_nhl():
    if compos is None: return None
    c=None
    try: c=compos._cache.get("nhl_blesses")
    except Exception: pass
    if (not c or time.time()-c[0]>1500) and time.time()-_blz["lance"]>900:
        _blz["lance"]=time.time()
        try: threading.Thread(target=lambda: safe(compos.nhl_blesses),daemon=True).start()
        except Exception: pass
    if not c or time.time()-c[0]>6*3600 or not isinstance(c[1],dict): return None
    if _blz["src"] is not c:
        _blz["d"]={ab:{_nom_cle(b.get("n")):b for b in (L or []) if isinstance(b,dict) and b.get("n")} for ab,L in c[1].items()}
        _blz["src"]=c
    return _blz["d"]
def _bless_de(bl,nom):
    if not bl: return None
    k=_nom_cle(nom); b=bl.get(k)
    if b is not None or not k: return b
    w=k.split()
    for k2,b2 in bl.items():      # meme nom de famille et meme initiale (Alex / Alexander...)
        w2=k2.split()
        if w2 and w and w2[-1]==w[-1] and w2[0][:1]==w[0][:1]: return b2
    return None
def _fin_ln(poste):
    m=re.search(r"(\d)",poste or ""); n=int(m.group(1)) if m else 0
    return "l1" if n==1 else ("l2" if n==2 else ("l34" if n>=3 else ""))
def _bande_j(v):
    for j,(a_,b_) in enumerate(RJ_BANDES):
        if a_<=v<b_: return j
    return len(RJ_BANDES)-1
def _lst3(x,d=1.0):
    try:
        L=[float(v) for v in x][:3]
        return L if len(L)==3 else [d,d,d]
    except Exception: return [d,d,d]
# ---- gardien adverse probable : titulaire ou remplacant, 2e match en 2 soirs, % d'arrets ramene vers la normale ----
GK_SV=0.902      # % d'arrets moyen de la ligue (repere)
GK_K=1000.0      # il faut environ 1000 tirs recus pour vraiment croire au % d'arrets d'un gardien
def _sv_reg(g): return (g["sv"]+GK_SV*GK_K)/(g["sa"]+GK_K)
def gardien_soir(team,cl,rep,BL,nuit=None):
    """Le gardien probable d'une equipe pour ce match : nom, p (chance qu'il joue, en %), sv (son % d'arrets ramene vers
    la normale), esv (% d'arrets attendu en tenant compte des 2 gardiens possibles), rp (1 = pas le n°1), b2b (2e soir de suite)."""
    C=cl.get(team) or {}; G=[g for g in (C.get("gk") or []) if isinstance(g,dict) and g.get("id") and g.get("sa")]
    if not G: return None
    bl=(BL or {}).get(team) or {}
    G2=[]
    for g in G[:3]:
        b=_bless_de(bl,g.get("nom"))
        if b and any(_nom_cle(b.get("s")).startswith(x) for x in FIN_ABS): continue     # gardien blesse : il ne jouera pas
        G2.append(g)
    if not G2: return None
    dts=sorted(x.get("d") for x in (C.get("last5") or []) if isinstance(x,dict) and x.get("d"))
    rec={}
    for g in G2:
        Fo=forme_joueur(g["id"],True)
        rec[str(g["id"])]=None if Fo is None else set(x.get("d") for x in (Fo.get("g5") or []) if x.get("st"))
    connu=bool(dts) and all(v is not None for v in rec.values())
    tot=sum(g["gs"] for g in G2); w={}
    for g in G2:
        s_=(g["gs"]+1.0)/(tot+len(G2))                    # sa part des departs sur la saison
        if connu:                                          # et sur les 5 derniers matchs de l'equipe
            n_=sum(1 for d_ in dts if d_ in rec[str(g["id"])])
            s_=0.5*s_+0.5*(n_+0.5)/(len(dts)+0.5*len(G2))
        w[str(g["id"])]=s_
    b2b=1 if rep==1 else 0
    if b2b:                                                # 2e match en 2 soirs : celui qui a joue la veille se repose souvent
        try: hier=(datetime.fromisoformat(str(nuit)[:10])-timedelta(days=1)).date().isoformat() if nuit else (dts[-1] if dts else None)
        except Exception: hier=dts[-1] if dts else None
        qui=[str(g["id"]) for g in G2 if connu and hier in dts and hier in rec[str(g["id"])]]
        if not qui: qui=[str(G2[0]["id"])]                # inconnu : le n°1 joue en general le premier des deux
        for k in qui: w[k]*=0.3
    t_=sum(w.values()) or 1.0
    for k in w: w[k]/=t_
    esv=sum(w[str(g["id"])]*_sv_reg(g) for g in G2)
    best=max(G2,key=lambda g:w[str(g["id"])])
    return {"nom":best.get("nom") or "","id":best["id"],"p":int(round(100*w[str(best["id"])])),"sv":round(_sv_reg(best),3),"esv":esv,
            "rp":0 if str(best["id"])==str(G[0]["id"]) else 1,"b2b":b2b,"sur":1 if connu else 0}
def _lam_m(v,k):
    """Multiplie le rythme d'un joueur par k (et pas directement son %) : reste juste pour les gros %."""
    v=max(0.0,min(0.95,v/100.0))
    return ((1-(1-v)**k)/v) if v>0 else 1.0
# ---- correction automatique : chaque soir, le suivi compare nos % finals aux resultats, tranche par tranche ----
AUTO_K=25.0      # en "reussites attendues" : il faut de vrais volumes avant que la correction s'eloigne de 1
_fau={"t":0.0,"d":None}
def fin_auto():
    if _fau["d"] is not None and time.time()-_fau["t"]<1800: return _fau["d"]
    o=[[0.0]*6 for _ in range(3)]; e=[[0.0]*6 for _ in range(3)]; nb=[[0]*6 for _ in range(3)]; n=0; tm=[[set() for _ in range(6)] for _ in range(3)]
    try:
        debut=(datetime.now(FUSEAU)-timedelta(days=400)).strftime("%Y-%m-%d")
        for cb,ca,cp,g,a,gid,eq,dom in DB.q("SELECT cb,ca,cp,g,a,gid,eq,dom FROM pj WHERE lg=? AND jou=1 AND COALESCE(vc,1)=1 AND cp IS NOT NULL AND night>=? LIMIT 60000",("nhl",debut),"all") or []:
            if cb is None or ca is None: continue
            g,a=int(g or 0),int(a or 0); n+=1
            for i,(v,ok) in enumerate(((cb,g>0),(ca,a>0),(cp,g+a>0))):
                j=_bande_j(_n(v)); o[i][j]+=1 if ok else 0; e[i][j]+=min(0.95,_n(v)/100.0); nb[i][j]+=1; tm[i][j].add(_tg(gid,eq,dom))
    except Exception as ex:
        print("correction automatique KO",ex)
        if _fau["d"] is not None:
            _fau["t"]=time.time()-1500; return _fau["d"]
    A=[[round(max(0.8,min(1.2,_appris(o[i][j],e[i][j],AUTO_K,len(tm[i][j]),JM_KB))),3) for j in range(6)] for i in range(3)]
    _fau.update(d={"A":A,"n":n,"nb":nb},t=time.time())
    return _fau["d"]
def _proche(r,h=30):
    try:
        dep=datetime.fromisoformat(str(r.get("utc") or "").replace("Z","+00:00"))
        if dep.tzinfo is None: dep=dep.replace(tzinfo=timezone.utc)
        return dep-datetime.now(timezone.utc)<timedelta(hours=h)
    except Exception: return True
def nhl_final(r,eq,cl):
    """Remplace les % but / passe / point / 2+ de chaque joueur par le % final. Garde le % de base dans b0, les raisons dans fx,
    la confiance du calcul dans cf (2 elevee, 1 moyenne, 0 faible) et de quoi l'expliquer simplement (f5, tm, ts, ppg, nx)."""
    J=(r.get("rq") or {}).get("j") or {}
    try: ST=st_equipes(eq)
    except Exception as e:
        print("superiorite numerique KO",e); ST=None
    BL=_blesses_nhl(); H=pj_hist("nhl")
    try: AU=fin_auto()
    except Exception as e:
        print("correction automatique KO",e); AU=None
    pk_lg=(sum(x["pk"] for x in ST.values())/len(ST)) if ST else None
    GS={}
    for t_,rep_ in ((r["dom"],r.get("rd")),(r["ext"],r.get("re"))):
        try: GS[t_]=gardien_soir(t_,cl,rep_,BL,r.get("night"))
        except Exception as e:
            print("gardien probable KO",t_,type(e).__name__,e); GS[t_]=None
    tous=_proche(r)      # match proche : on lit la forme de tous les joueurs (sinon le haut de l'alignement seulement)
    NX={}; attente=tot=0
    for cote in ("d","e"):
        moi,lui=(r["dom"],r["ext"]) if cote=="d" else (r["ext"],r["dom"])
        X=J.get(cote) or {}; L=r.get("jd" if cote=="d" else "je") or []
        dts=sorted(x.get("d") for x in ((cl.get(moi) or {}).get("last5") or []) if isinstance(x,dict) and x.get("d"))
        rpk=None; nx={}
        if ST and pk_lg and ST.get(lui):
            o=ST[lui]; n_=o.get("n") or 0; pk=(o["pk"]*n_+pk_lg*10.0)/(n_+10.0)      # prudence en debut de saison
            rpk=max(0.75,min(1.35,(1-pk)/max(0.05,1-pk_lg)))
            nx["pk"]=round(o["pk"]*100,1); nx["pkl"]=round(pk_lg*100,1)
        gar=None; G_=GS.get(lui)
        if G_:
            # Le % de base compte le gardien adverse 2 fois : dans les buts encaisses par son equipe (cx) ET par le % d'arrets
            # brut du n°1 (gfactor). Ici : gardiennage attendu ce soir (titulaire probable, % ramene vers la normale)
            # rapporte au gardiennage habituel de l'equipe (celui qui a produit ses buts encaisses).
            Gt=(cl.get(lui) or {}).get("gk") or []; tsa=sum(_n(g.get("sa")) for g in Gt); tsv=sum(_n(g.get("sv")) for g in Gt)
            svt=(tsv/tsa) if tsa>0 else GK_SV
            gf_new=(1-G_["esv"])/max(0.04,1-svt)
            gar=max(0.8,min(1.25,gf_new/gfactor(r.get("ge" if cote=="d" else "gd"))))
            nx["g"]={k:G_[k] for k in ("nom","p","sv","rp","b2b","sur")}; nx["g"]["k"]=round(gar,3)
        if nx: NX[cote]=nx
        bl=(BL or {}).get(moi) or {}
        top8={str(p.get("id")) for p in sorted([p for p in L if p.get("_r")],key=lambda p:-(p.get("point") or 0))[:8]}
        for p in L:
            R=p.get("_r")
            if not R: continue
            pid=str(p.get("id") or ""); poste=p.get("poste") or ""; ln=_fin_ln(poste)
            base=[int(p.get("but") or 0),int(p.get("passe") or 0),int(p.get("point") or 0)]
            M={}; cfm=3.0; cfr=[]
            pos="D" if R.get("pos")=="D" or poste.startswith("Def") else "F"; gp=max(1.0,_n(R.get("gp"))); f=_n(R.get("f")) or 1.0
            g_,a_,pts_=_n(R.get("g")),_n(R.get("a")),_n(R.get("p"))
            if gp<10: cfm-=1.0; cfr.append("gp")
            elif gp<20: cfm-=0.5; cfr.append("gp")
            # 1) talent : prudence sur peu de matchs, reussite au tir ramenee vers la normale
            pg,pa,pp_=FIN_PRI[pos]; K=4.0
            rg=(g_+pg*K)/(gp+K); ra=(a_+pa*K)/(gp+K); rp=(pts_+pp_*K)/(gp+K); sh=_n(R.get("sh"))
            if sh>0:
                rg2=0.5*rg+0.5*((g_+FIN_SH[pos]*80.0)/(sh+80.0))*sh/gp
                rp+=rg2-rg; rg=rg2
                p["ts"]=[int(g_),int(sh),int(gp)]
            rp=max(rp,rg,ra)
            p0=[100.0*(1-math.exp(-x*f)) for x in (rg,ra,rp)]
            M["tal"]=[min(3.0,p0[i]/base[i]) if base[i]>0 else 1.0 for i in range(3)]
            # 2) superiorite numerique face a l'inferiorite adverse
            if rpk is not None:
                sg=min(0.6,_n(R.get("ppg"))/(g_+2.0)) if R.get("ppg") is not None else 0.0
                sp=0.18 if ln in ("l1","l2") else 0.06
                M["pp"]=[1+sg*(rpk-1),1+sp*(rpk-1),1+max(sp,sg*0.6)*(rpk-1)]
                if R.get("ppg") is not None: p["ppg"]=int(_n(R.get("ppg")))
            # 2b) le gardien adverse probable (titulaire, remplacant, 2e soir de suite)
            if gar is not None:
                M["gar"]=[_lam_m(base[i],gar) for i in range(3)]
                if G_.get("p",100)<65: cfm-=0.5; cfr.append("gar")
            # 3) temps de jeu et forme sur les 5 derniers matchs
            Fo=forme_joueur(pid,tous or pid in top8) if pid else None
            if pid in top8:
                tot+=1
                if Fo is None: attente+=1
            g5=(Fo or {}).get("g5") or []
            if len(g5)>=3:
                n5=len(g5); toi5=[x["toi"] for x in g5 if x.get("toi")]; tS=_n(R.get("toi"))
                if tS>0 and len(toi5)>=3:
                    rr=max(0.85,min(1.2,((sum(toi5)/len(toi5))/tS)**0.6)); M["role"]=[rr,rr,rr]
                    p["tm"]=[int(round(sum(toi5)/len(toi5))),int(round(tS))]
                    if abs(rr-1)>=0.1: cfm-=0.5; cfr.append("role")
                def fm(obs,rate):
                    return max(0.9,min(1.12,((obs+rate*10.0)/(n5+10.0))/rate)) if rate>0 else 1.0
                fg=fm(sum(x["s"] for x in g5),sh/gp) if sh>0 else fm(sum(x["g"] for x in g5),g_/gp)
                M["forme"]=[fg,fm(sum(x["a"] for x in g5),a_/gp),fm(sum(x["p"] for x in g5),pts_/gp)]
                p["f5"]=[n5,sum(x["g"] for x in g5),sum(x["a"] for x in g5),sum(x["p"] for x in g5),sum(x["s"] for x in g5)]
            elif pid:
                cfm-=0.5; cfr.append("fo")
            if g5 and dts:
                der=g5[0]["d"]; fd=(Fo or {}).get("fd") or ""
                mq=sum(1 for d_ in dts if der<d_<fd)
                if mq>=2: M["mq"]=[0.4,0.4,0.4]; p["mq"]=mq
                elif mq==1: M["mq"]=[0.85,0.85,0.85]; p["mq"]=1
                if mq>=1: cfm-=1.0; cfr.append("mq")
            # 4) blesses connus
            b=_bless_de(bl,p.get("nom"))
            if b:
                stt=_nom_cle(b.get("s")); p["bl"]=(str(b.get("s") or "")+(" ("+str(b.get("lieu"))+")" if b.get("lieu") else ""))[:80]
                if any(stt.startswith(x) for x in FIN_ABS): M["bl"]=[0.0,0.0,0.0]; p["ab"]=1
                else:
                    m_=FIN_DOUTE.get(stt,0.75); M["bl"]=[m_,m_,m_]
                    if m_<0.9: cfm-=1.0; cfr.append("bl")
            # 5) ce que le suivi a appris (memes chiffres que l'analyse des risques)
            if J and X:
                CAL=J.get("cal") or []
                M["niv"]=[_n((list(CAL[i])+[1.0]*6)[_bande_j(base[i])]) or 1.0 if i<len(CAL) and isinstance(CAL[i],list) else 1.0 for i in range(3)]
                M["sit"]=_lst3(X.get("m"))
                if gar is not None and X.get("gk"):      # le gardien est deja traite ci-dessus : on retire sa part du contexte appris
                    gk3=_lst3(X.get("gk")); M["sit"]=[M["sit"][i]/max(0.5,gk3[i]) for i in range(3)]
                LN=J.get("ln") or {}; ml=[1.0,1.0,1.0]
                if ln in ("l1","l34"): ml=[ml[i]*_lst3(LN.get(ln))[i] for i in range(3)]
                if poste.startswith("Def"): ml=[ml[i]*_lst3(LN.get("D"))[i] for i in range(3)]
                M["ligne"]=ml
            # 6) ses resultats passes face a nos %
            h=H.get(pid)
            if h and h[3]>=5: M["hist"]=[max(0.8,min(1.25,(h[i][0]+3.0)/(h[i][1]+3.0))) for i in range(3)]
            fin=[]; ec=0.0
            for i in range(3):
                v=base[i]; x=p0[i]
                for k,m in M.items():
                    if k not in ("tal","mq","bl"): x*=m[i]
                x=max(v*0.5,min(min(95.0,max(v*1.8,v+8.0)),x))
                if v>=5: ec=max(ec,abs(x/(v*(M["gar"][i] if "gar" in M else 1.0))-1))   # (le gardien corrige un biais connu : pas un doute)
                for k in ("mq","bl"):
                    if k in M: x*=M[k][i]
                fin.append(x)
            if ec>=0.35: cfm-=0.5; cfr.append("ecart")       # les calculs se contredisent beaucoup : moins sur
            # 7) correction automatique (le suivi compare nos % finals aux resultats, tranche par tranche)
            c0=list(fin)
            if AU and isinstance(AU.get("A"),list) and len(AU["A"])>=3:
                am=[]
                for i in range(3):
                    a_=_n((list(AU["A"][i])+[1.0]*6)[_bande_j(fin[i])]) or 1.0
                    fin[i]=min(95.0,fin[i]*a_); am.append(a_)
                M["auto"]=am
            b_,a2,pt=fin; pt=min(max(pt,b_,a2),b_+a2,95.0)
            fb,fa,fp=int(round(b_)),int(round(a2)),int(round(pt)); fp=max(fb,fa,min(fp,fb+fa))   # les arrondis restent coherents
            lam=-math.log(1-fp/100.0) if fp>0 else 0.0
            p["b0"]=base+[int(p.get("p2") or 0)]
            p["but"],p["passe"],p["point"]=fb,fa,fp; p["p2"]=int(round((1-math.exp(-lam)*(1+lam))*100))
            if any(abs(c0[i]-fin[i])>=0.5 for i in range(3)):    # % avant la correction automatique (garde par le suivi)
                cb_,ca_=int(round(c0[0])),int(round(c0[1])); cp_=int(round(min(max(c0[2],c0[0],c0[1]),c0[0]+c0[1],95.0)))
                p["c0"]=[cb_,ca_,max(cb_,ca_,min(cp_,cb_+ca_))]
            p["cf"]=2 if cfm>=2.5 else (1 if cfm>=1.5 else 0)
            if cfr: p["cfr"]=cfr
            fx=[]
            for k,m in M.items():
                mm=[round(min(3.0,max(0.0,x)),2) for x in m]
                if max(abs(x-1) for x in mm)>=0.03: fx.append([k]+mm)
            fx.sort(key=lambda z:-max(abs(z[1]-1),abs(z[3]-1)))
            if fx: p["fx"]=fx
    r["nf"]=1
    if NX: r["nx"]=NX
    if tot and attente>tot*0.3: r["fz"]=1      # formes pas encore toutes lues : le suivi attend un peu
# ---- PRONOSTICS DU SITE (NHL) : les joueurs a tenter ce soir + un combine autour de la cote 50 et un autour de 100 ----
# Le choix ne se fait PAS seulement sur le % le plus haut. Pour chaque pari possible (buteur, 1 point ou +, 1 passe ou +,
# 2 points ou +), la « chance estimee » part du % final du joueur puis tient compte de :
#  1) sa REGULARITE cette saison : sur ses matchs, combien de fois il a vraiment marque / fait un point..., compare a ce
#     que donnerait le hasard avec la meme moyenne (un joueur regulier passe plus souvent qu'un joueur « tout ou rien ») ;
#  2) le SUIVI : ce que nos % de la meme tranche ont vraiment donne, pour ce type de pari ;
#  3) le BILAN des pronos du site eux-memes, type de pari par type de pari ;
#  4) la confiance du calcul (absents, retour de blessure, matchs manques, donnees faibles : ecartes).
# Les cotes sont ESTIMEES comme sur un site de paris francais (marge du site comprise) : a verifier sur son site.
PR_M=(("b","but",0,"Buteur"),("p","point",2,"1 point ou +"),("a","passe",1,"1 passe ou +"),("2","p2",3,"2 points ou +"))
PR_LAB={k:l for k,_f,_i,l in PR_M}
PR_MIN={"b":18,"p":35,"a":22,"2":10}      # % final minimum pour etre propose
PR_GAMMA=0.88     # marge des sites : la chance « cachee » dans la cote = p puissance 0,88 (plus forte sur les petites chances, comme en vrai)
PR_EVMIN=0.70     # vraie cote Unibet : chance x cote d'au moins 0,70 (sinon la cote paie bien trop peu pour la chance que voit le site)
PR_BK=0.25        # un site de paris voit presque tout ce que voit le % final (gardien, forme...) : sa chance = 1/4 % de base, 3/4 % final
PR_KB=40.0        # suivi par tranche : il faut ~40 reussites attendues avant de beaucoup corriger
PR_KR=12.0        # regularite : prudence sur peu de matchs
PR_KM=30.0        # bilan des pronos par type de pari
PR_BANDES=((0,10),(10,20),(20,30),(30,40),(40,50),(50,60),(60,70),(70,101))
PR_CIBLES=(("c5",5.0),("c10",10.0),("c15",15.0),("c20",20.0),("c25",25.0),("c30",30.0),("c50",50.0),("c100",100.0),("c250",250.0),("c500",500.0))      # les anciens tickets (jusqu'au 23/12/2026) : seulement pour regler et compter ceux deja gardes
PR_LEGK=("pid","n","eq","opp","dom","mid","h","utc","k","pf","pe","p0","c","cf","ub","pep")
def _pr_leg(x): return {k:x[k] for k in PR_LEGK if k in x}
def _pr_tks(D):
    """Tous les tickets d'une soiree : (sorte, ticket). Aujourd'hui : D["tks"] ; avant le 23/12/2026 : D[ck] puis D["alt"][ck] (gardes pour le reglement et le bilan)."""
    for ck,_T in PR_CIBLES:
        c=D.get(ck)
        if isinstance(c,dict): yield ck,c
        for t in ((D.get("alt") or {}).get(ck) or []):
            if isinstance(t,dict): yield ck,t
    yield from tickets.tous(D)
PR_SECTIONS=(("surs","Les plus sûrs","de grosses chances, une petite cote : l'idéal pour débuter",lambda x:x["pe"]>=55 and x["c"]>=1.25,4),
             ("buteurs","Buteurs à tenter","marque un but pendant le match",lambda x:x["k"]=="b" and x["pe"]>=28,4),
             ("dec2","Décisif 2 fois ou +","2 points ou + : au moins 2 buts ou passes décisives dans le match",lambda x:x["k"]=="2" and x["pe"]>=20,3),
             ("serie","\U0001F525 En série contre l'adversaire","au moins 1 point lors de ses 2 derniers matchs (ou +) contre l'équipe de ce soir : la « flamme » du face-à-face, un coup à tenter",
              lambda x:x["k"]=="p" and (x.get("fl") or [0])[0]>=H2_SERIE,5),
             ("pep","\U0001F48E Pépites","un petit % mais une vraie occasion ce soir (le joueur 💎 des cartes) : grosse cote, ça passe moins souvent, mais ça paie bien",
              lambda x:bool(x.get("pep")) and x["c"]>=PEP_PR_C,4),
             # grosses cotes en simple (1 seul pari, pas de combine) : dans chaque palier, les joueurs ou le site voit le plus de chances
             # par rapport a ce que suppose la cote (avantage), au plus pres de la cote visee
             ("c2","Cote autour de 2","un seul pari, cote de 1,75 à 2,40 : ça passe à peu près 1 fois sur 2",lambda x:1.75<=x["c"]<2.45 and x["pe"]>=33,3,"≈ 2",2.0),
             ("c3","Cote autour de 3","un seul pari, cote de 2,55 à 3,70 : ça passe à peu près 1 fois sur 3",lambda x:2.55<=x["c"]<3.75 and x["pe"]>=22,3,"≈ 3",3.0),
             ("c4","Cote 4 et plus","plus risqué, plus gros gain : ça passe 1 fois sur 4 ou moins",lambda x:3.75<=x["c"]<=10 and x["pe"]>=10,3,"4 +",5.0))
PR_GROUPE={"c2":"cotes","c3":"cotes","c4":"cotes"}
# -- pepites dans les pronos : le petit % qui a une vraie occasion ce soir (calcule pour les cartes des matchs) --
PEP_ICO="\U0001F48E"
PEP_PR_K={"b":"b","a":"a","p":"p"}      # pepite (but, passe, point) -> pari
PEP_PR_C=2.0          # case pepites : cote d'au moins 2
_pep_st={lg_:(0,0,0) for lg_ in LGS_H}      # ce soir : pepites reperees, paris possibles, avec cote Unibet
def _mille(n): return "{:,}".format(int(n)).replace(",","\u202f")
def _pep_mesure(lg):
    """Ce que le site a deja mesure sur toutes ses pepites (suivi des joueurs) : une phrase pour la case."""
    if _vc(lg)==NC_V:
        L_=[z for z in (nc_preuve("pep",lg) or {}).values() if z and z[0]]; n=sum(z[0] for z in L_)
        if n: return " · mesuré sur %s pépites de matchs rejoués : %d\u00a0%% sont passées, on annonçait %d\u00a0%%"%(_mille(n),int(round(sum(z[0]*z[3] for z in L_)/n)),int(round(sum(z[0]*z[2] for z in L_)/n)))
    try: F=fiab_joueurs(lg) or {}
    except Exception: F={}
    n=0; ok=0.0; att=0.0
    for T in (F.get("types") or {}).values():
        P_=(T.get("pep") if isinstance(T,dict) else None) or {}
        if P_.get("n"): n+=P_["n"]; ok+=float(P_.get("reel") or 0)*P_["n"]/100.0; att+=float(P_.get("att") or 0)*P_["n"]
    if n<20: return " · le site mesure soir après soir si elles passent plus souvent qu'annoncé"
    return " · déjà mesuré par le site : %d pépites sur %d sont passées (%d\u00a0%%, on annonçait %d\u00a0%%)"%(int(round(ok)),n,int(round(100.0*ok/n)),int(round(att/n)))
PR_LAMBDA=0.4     # grosses cotes : petite preference pour la cote visee (2, 3 ou 5)
def _pr_avantage(x,T):
    """Chance vue par le site / chance que suppose le site de paris (sans sa marge), moins un petit ecart a la cote visee."""
    return tickets.prudent(x)/max(0.5,float(x.get("pb") or x["pe"]))-PR_LAMBDA*abs(math.log(max(1.01,x["c"])/T))
PR_VERBE={"b":"a marqué","p":"au moins 1 point","a":"au moins 1 passe","2":"2 points ou +"}
def _pr_bande(v):
    for j,(a_,b_) in enumerate(PR_BANDES):
        if a_<=v<b_: return j
    return len(PR_BANDES)-1
def pr_arrondi(c):
    s=0.01 if c<2 else (0.05 if c<4 else (0.1 if c<10 else (0.5 if c<20 else 1.0)))
    return round(round(c/s)*s,2)
def pr_cote(pb):
    """Cote qu'afficherait a peu pres un site de paris pour une chance pb (entre 0 et 1), marge comprise."""
    q=max(0.012,min(0.97,float(pb)))**PR_GAMMA
    return max(1.05,min(50.0,pr_arrondi(1.0/q)))
def _pr_ok(k,g,a):
    return g>0 if k=="b" else (a>0 if k=="a" else (g+a>0 if k=="p" else g+a>=2))
# -- regularite de la saison (journal de matchs, lu en arriere-plan, garde 6 h) --
_prg={}; _prg_q=[]; _prg_lk=threading.Lock(); _prg_st={"th":None,"ok":0,"ko":0}
def pr_regul(pid,lire=True):
    pid=str(pid); c=_prg.get(pid)
    if c and time.time()-c[0]<6*3600: return c[1]
    if lire:
        with _prg_lk:
            if pid not in _prg_q and len(_prg_q)<700: _prg_q.append(pid)
            th=_prg_st["th"]
            if th is None or not th.is_alive():
                th=threading.Thread(target=_prg_worker,daemon=True); _prg_st["th"]=th; th.start()
    return c[1] if c else None
def _prg_calc(L):
    G=sorted([x for x in L or [] if isinstance(x,dict) and x.get("gameDate")],key=lambda x:str(x.get("gameDate")),reverse=True)
    def v(x,k): return int(_n(x.get(k)))
    def hits(S_): return [sum(1 for x in S_ if v(x,"goals")>0),sum(1 for x in S_ if v(x,"assists")>0),sum(1 for x in S_ if v(x,"points")>0),sum(1 for x in S_ if v(x,"points")>=2)]
    return {"n":len(G),"h":hits(G),"t":[sum(v(x,"goals") for x in G),sum(v(x,"assists") for x in G),sum(v(x,"points") for x in G)],"n10":min(10,len(G)),"h10":hits(G[:10])}
def _prg_worker():
    while True:
        with _prg_lk:
            if not _prg_q:
                _prg_st["th"]=None; return
            pid=_prg_q.pop(0)
        c=_prg.get(pid)
        if c and time.time()-c[0]<6*3600: continue
        try:
            L,_ps=_glog(pid,_saison_nhl(),2)
            r=_prg_calc(L); r["vs"]=_h2_index(L); r["ps"]=_h2_ps(_ps)      # series face-a-face : matchs de cette saison contre chaque equipe
            if r["n"]: _prg[pid]=(time.time(),r); _prg_st["ok"]+=1
            else:
                _prg[pid]=(time.time()-5*3600,c[1] if c else None); _prg_st["ko"]+=1     # nouvel essai dans 1 h
        except Exception as e:
            _prg_st["ko"]+=1; print("regularite joueur KO",pid,type(e).__name__,str(e)[:80])
            _prg[pid]=(time.time()-5*3600,c[1] if c else None)
        _purge(_prg,1500,300)
        time.sleep(0.4)
def _pr_freg(R,i):
    """Regularite : reussites reelles / reussites qu'aurait donnees le hasard avec la meme moyenne (avec prudence)."""
    if not R or (R.get("n") or 0)<5: return 1.0
    n=float(R["n"]); h=R["h"][i]; t=R["t"]
    lam=(t[0],t[1],t[2],t[2])[i]/n
    e=n*((1-math.exp(-lam)) if i<3 else (1-math.exp(-lam)*(1+lam)))
    return max(0.88,min(1.12,(h+PR_KR)/(e+PR_KR)))
# -- series face-a-face : les derniers matchs d'un joueur contre l'equipe de ce soir (la « flamme » de la case face-a-face) --
# NHL : journaux de matchs officiels (cette saison : lue avec la regularite ; saisons passees : lues une seule fois, gardees en base)
# KHL et Liiga : matchs suivis par le site
H2_SAISONS=4                      # comme la case face-a-face : cette saison + les 3 precedentes (saison reguliere et series)
H2_SERIE=2                        # en serie = au moins 2 matchs de suite decisif contre l'adversaire
H2_MIN={"p":25}                   # « 1 point ou + » : % final minimum d'un joueur propose QUE grace a sa serie (sinon PR_MIN : 35)
H2_GARDE=12                       # matchs gardes par adversaire pour les saisons passees
H2_ICO=("🔥","🎯")    # debut des phrases « en serie » (flamme, cible)
_h2p={}; _h2po={}; _h2_ess={}; _h2_q=[]; _h2_lk=threading.Lock(); _h2_st={"th":None,"ok":0,"ko":0,"req":0,"lg":{}}; _h2s={}
def _h2_d(v):
    d="".join(ch for ch in str(v or "")[:10] if ch.isdigit())
    return int(d) if len(d)==8 else 0
def _h2_index(L):
    """{adversaire: [[AAAAMMJJ, buts, passes], ...]} du plus recent au plus ancien, d'apres un journal de matchs NHL."""
    out={}
    for x in L or []:
        if not isinstance(x,dict): continue
        o=pname(x.get("opponentAbbrev")).upper(); d=_h2_d(x.get("gameDate"))
        if o and d: out.setdefault(o,[]).append([d,_i(x.get("goals")),_i(x.get("assists"))])
    for v in out.values(): v.sort(key=lambda z:-z[0])
    return out
def _h2_ps(ps):
    """playerStatsSeasons -> [[saison, [types]]] (None si absent)."""
    if not isinstance(ps,list): return None
    out=[]
    for x in ps:
        try: out.append([str(int(x.get("season"))),[int(t_) for t_ in (x.get("gameTypes") or [2]) if int(t_) in (2,3)]])
        except Exception: continue
    return out
def _h2_saisons(cur,ps):
    """Les saisons passees a lire (les memes que la case face-a-face) : [(saison, type)]."""
    if ps is not None: todo=[(s_,t_) for s_,T_ in ps if s_<cur for t_ in T_]
    else:
        try: y=int(str(cur)[:4])
        except Exception: return []
        todo=[("%d%d"%(y-j,y-j+1),2) for j in (1,2,3)]
    seas=sorted({s_ for s_,_t in todo},reverse=True)[:H2_SAISONS-1]
    return sorted([x for x in todo if x[0] in seas],reverse=True)
def _h2_passe(pid):
    """Matchs des saisons passees contre chaque equipe (gardes en base : ils ne changent plus). None = pas encore lus."""
    cur=_saison_nhl(); c=_h2p.get(pid)
    if c and c[1]==cur and (c[2] is not None or time.time()-c[0]<600): return c[2]
    v=_kv_get("h2:"+pid); m=None
    if v and isinstance(v[0],dict) and v[0].get("s")==cur and isinstance(v[0].get("m"),dict): m=v[0]["m"]
    _h2p[pid]=(time.time(),cur,m); _purge(_h2p,3000,600)
    return m
def h2_demande(pid,ps,po=False):
    """Lecture en arriere-plan des saisons passees d'un joueur (et de ses matchs de series cette saison)."""
    with _h2_lk:
        if len(_h2_q)<800 and not any(q[0]==pid for q in _h2_q): _h2_q.append((pid,ps,po))
        th=_h2_st["th"]
        if th is None or not th.is_alive():
            th=threading.Thread(target=_h2_worker,daemon=True); _h2_st["th"]=th; th.start()
def _h2_worker():
    while True:
        with _h2_lk:
            if not _h2_q:
                _h2_st["th"]=None; return
            pid,ps,po=_h2_q.pop(0)
        if time.time()-_h2_ess.get((pid,po),0)<600: continue        # deja essaye il y a moins de 10 min
        _h2_ess[(pid,po)]=time.time()
        if len(_h2_ess)>4000: _h2_ess.clear()
        cur=_saison_nhl()
        try:
            if po:
                c=_h2po.get(pid)
                if c is None or time.time()-c[0]>3*3600:
                    L,_ps=_glog(pid,cur,3); _h2po[pid]=(time.time(),_h2_index(L)); _purge(_h2po,800,200); time.sleep(0.5)
            if _h2_passe(pid) is None:
                m={}; ok=True
                for s_,t_ in _h2_saisons(cur,ps):
                    try:
                        _h2_st["req"]+=1
                        j=getj(NHL+"/player/"+pid+"/game-log/"+s_+"/"+str(t_),tries=2,timeout=12)
                        for o,L in _h2_index((j if isinstance(j,dict) else {}).get("gameLog")).items(): m.setdefault(o,[]).extend(L)
                    except Exception as e:
                        if "HTTP 404" not in str(e):
                            ok=False; print("series face-a-face KO",pid,s_,t_,type(e).__name__,str(e)[:80]); break
                    time.sleep(0.5)
                if ok:
                    for v in m.values():
                        v.sort(key=lambda z:-z[0]); del v[H2_GARDE:]
                    _kv_set("h2:"+pid,{"s":cur,"m":m}); _h2p[pid]=(time.time(),cur,m); _h2_st["ok"]+=1
                else:
                    _h2_st["ko"]+=1; _h2p[pid]=(time.time(),cur,None)          # nouvel essai dans 10 min
        except Exception as e:
            _h2_st["ko"]+=1; print("series face-a-face KO",pid,type(e).__name__,str(e)[:80])
def _h2_serie(L):
    """L : [[date, buts, passes], ...] du plus recent au plus ancien -> [serie avec point, serie avec but, matchs, matchs avec point]."""
    sp=0
    for z in L:
        if z[1]+z[2]>0: sp+=1
        else: break
    sg=0
    for z in L:
        if z[1]>0: sg+=1
        else: break
    return [sp,sg,len(L),sum(1 for z in L if z[1]+z[2]>0)]
def h2_nhl(pid,opp,R,po=False):
    """Serie du joueur contre opp (journaux NHL) : ([serie point, serie but, matchs, avec point], complet).
    Pas complet = saisons passees pas encore lues alors que la serie de cette saison n'est pas cassee (c'est alors un minimum)."""
    L=list(((R or {}).get("vs") or {}).get(opp) or [])
    c=_h2po.get(pid) if po else None
    if c: L=list(c[1].get(opp) or [])+L
    po_ok=not po or (c is not None and time.time()-c[0]<3*3600)
    vu=set(); L2=[]
    for z in sorted(L,key=lambda z:-z[0]):
        if z[0] not in vu: vu.add(z[0]); L2.append(z)
    s=_h2_serie(L2)
    if s[0]<len(L2) and s[1]<len(L2): return s,po_ok        # les deux series sont deja cassees cette saison : le passe n'y change rien
    P=_h2_passe(pid)
    if P is None: return s,False
    for z in sorted(P.get(opp) or [],key=lambda z:-z[0]):
        if z[0] not in vu: vu.add(z[0]); L2.append(z)
    return _h2_serie(L2),po_ok
def h2_suivi(lg):
    """{joueur: {adversaire: [(AAAAMMJJ, buts, passes), ...]}} d'apres les matchs suivis par le site (garde 1 h)."""
    if lg=="magnus": return magnus.contre() if magnus is not None else {}      # toutes les feuilles de la saison sont deja lues
    o=_h2s.get(lg)
    if o and time.time()-o[0]<3600: return o[1]
    H={}
    try:
        debut=(datetime.now(FUSEAU)-timedelta(days=3*365)).strftime("%Y-%m-%d")
        for pid,opp,night,g,a in DB.q("SELECT pid,opp,night,g,a FROM pj WHERE lg=? AND jou=1 AND night>=? ORDER BY night DESC LIMIT 200000",(lg,debut),"all") or []:
            d=_h2_d(night)
            if opp and d: H.setdefault(str(pid),{}).setdefault(str(opp),[]).append((d,int(g or 0),int(a or 0)))
    except Exception as e:
        print("series face-a-face (suivi) KO",lg,e)
        if o:
            _h2s[lg]=(time.time()-3000,o[1]); return o[1]
    _h2s[lg]=(time.time(),H); return H
def _h2_txt(fl,k,opp):
    sp,sg=fl[0],fl[1]
    if k=="b" and sg>=H2_SERIE or sp<H2_SERIE: return "\U0001F3AF A marqué lors de ses %d derniers matchs contre %s"%(sg,opp)
    return "\U0001F525 %d matchs de suite avec au moins 1 point contre %s"%(sp,opp)+(" (et un but lors des %d derniers)"%sg if sg>=H2_SERIE else "")
def _h2_mesure(lg):
    """Ce que le site a deja mesure sur les joueurs en serie (pari « 1 point ou + ») : une phrase pour la section."""
    if _vc(lg)==NC_V:
        z=(nc_preuve("cro",lg) or {}).get("flamme")
        if z: return " · mesuré sur %s cas de matchs rejoués : ils passent %d\u00a0%% du temps, et notre %% annonçait déjà %d\u00a0%%. La série est donc déjà comptée dans leur niveau : elle n'ajoute presque rien"%(_mille(z[0]),int(round(z[2])),int(round(z[1])))
    try: f=(((pr_reel(lg).get("t") or {}).get("p") or {}).get("fl") or {}).get("flp")
    except Exception: f=None
    if not f or f[0]<20: return " · le site mesure match après match si ces séries passent vraiment plus souvent"
    return " · déjà mesuré par le site : %d sur %d sont passés (%d\u00a0%%, on annonçait %d\u00a0%%)"%(f[1],f[0],int(round(100.0*f[1]/f[0])),int(round(f[2])))
# -- KHL et Liiga : pas de journal de matchs officiel -> la regularite vient des matchs suivis par le site cette saison --
_prj={}
def pr_regul_suivi(lg):
    """{joueur: regularite} (meme forme que pr_regul) d'apres le suivi du site : a-t-il marque, fait une passe, un point, 2 points ?"""
    if lg=="magnus": return magnus.regularite() if magnus is not None else {}      # toutes les feuilles de la saison sont deja lues
    o=_prj.get(lg)
    if o and time.time()-o[0]<3600: return o[1]
    out={}
    try:
        n_=datetime.now(FUSEAU); debut="%d-08-01"%(n_.year if n_.month>=8 else n_.year-1)      # cette saison (aout -> juin)
        par={}
        for pid,night,g,a in DB.q("SELECT pid,night,g,a FROM pj WHERE lg=? AND jou=1 AND night>=? ORDER BY night DESC LIMIT 80000",(lg,debut),"all") or []:
            par.setdefault(str(pid),[]).append((int(g or 0),int(a or 0)))
        def hits(S_): return [sum(1 for g,a in S_ if g>0),sum(1 for g,a in S_ if a>0),sum(1 for g,a in S_ if g+a>0),sum(1 for g,a in S_ if g+a>=2)]
        for pid,L in par.items():
            out[pid]={"n":len(L),"h":hits(L),"t":[sum(g for g,a in L),sum(a for g,a in L),sum(g+a for g,a in L)],"n10":min(10,len(L)),"h10":hits(L[:10]),"suivi":1}
    except Exception as e:
        print("pronostics regularite (suivi) KO",lg,e)
        if o:
            _prj[lg]=(time.time()-3000,o[1]); return o[1]
    _prj[lg]=(time.time(),out); return out
# -- ce que nos % finals de chaque tranche ont vraiment donne (par type de pari) --
PR_LGS=("nhl","khl","liiga")+(("magnus",) if magnus is not None else ())+(("nba",) if nba is not None else ())+(("tennis",) if tennis is not None else ())
_prc={}
def pr_calib(lg="nhl"):
    """Par type de pari et par tranche de % : [reussites, chances annoncees (somme), cas]. NHL : % final ; KHL et Liiga : % affiche."""
    o=_prc.get(lg)
    if o and o["d"] is not None and time.time()-o["t"]<1800: return o["d"]
    C={k:[[0,0.0,0] for _ in PR_BANDES] for k,_f,_i,_l in PR_M}
    try:
        debut=(datetime.now(FUSEAU)-timedelta(days=400)).strftime("%Y-%m-%d")
        if lg=="nhl": sql="SELECT fb,fa,fp,g,a FROM pj WHERE lg=? AND jou=1 AND COALESCE(vc,1)=%d AND fb IS NOT NULL AND fa IS NOT NULL AND fp IS NOT NULL AND night>=? LIMIT 60000"%_vc(lg)
        else: sql="SELECT pb,pa,pp,g,a FROM pj WHERE lg=? AND jou=1 AND pb IS NOT NULL AND pa IS NOT NULL AND pp IS NOT NULL AND night>=? LIMIT 60000"
        for fb,fa,fp,g,a in DB.q(sql,(lg,debut),"all") or []:
            g,a=int(g or 0),int(a or 0)
            for k,v,ok in (("b",fb,g>0),("a",fa,a>0),("p",fp,g+a>0),("2",_p2(fp),g+a>=2)):
                v=int(v or 0); c=C[k][_pr_bande(v)]; c[0]+=1 if ok else 0; c[1]+=min(0.97,v/100.0); c[2]+=1
    except Exception as e:
        print("pronostics : suivi par tranche KO",lg,e)
        if o and o["d"] is not None:
            o["t"]=time.time()-1500; return o["d"]
    _prc[lg]={"d":C,"t":time.time()}; return C
def pr_tranches(lg="nhl"):
    """Pour la page : par type de pari, ce que nos % de chaque tranche ont vraiment donne (30 cas suivis au moins). NHL, nouveau calcul : matchs rejoues."""
    if _vc(lg)==NC_V: return {k:[[z[0],z[1],z[3],z[4],z[2]] for z in v.get("tr") or []] for k,v in (nc_preuve("k",lg) or {}).items()}
    C=pr_calib(lg); out={}
    for k,_f,_i,lab in PR_M:
        L=[]
        for j,(a_,b_) in enumerate(PR_BANDES):
            o,e,n=C[k][j]
            if n>=30: L.append([a_,min(b_,100),round(100.0*e/n,1),round(100.0*o/n,1),n])
        if L: out[k]=L
    return out
# ---- RESULTATS REELS : ce qui passe vraiment, sans idee toute faite ----
# Pour chaque type de pari, on reprend TOUS les cas suivis par le site (chaque joueur, chaque match : le % qu'on annoncait
# avant le match, puis ce qui s'est vraiment passe) et on mesure, situation par situation, si ca passe plus ou moins
# souvent qu'annonce : la tranche de %, le genre de match (gardien, defense, match ouvert...), le role du joueur, le contexte
# de son equipe, et le joueur lui-meme (ceux qui passent souvent quand on ne l'attend pas, ceux qui ratent souvent).
# On ne decide pas a l'avance ce qui « devrait » marcher : ce sont les resultats qui parlent.
# Tout est estime ENSEMBLE (deux situations qui vont souvent ensemble ne comptent pas deux fois) et avec prudence :
# peu de cas -> presque pas de correction ; beaucoup de cas -> ce sont les resultats qui decident.
RR_BANDES=((0,5),(5,10),(10,15),(15,20),(20,25),(25,30),(30,35),(35,40),(40,50),(50,60),(60,70),(70,101))
RR_K={"bd":25.0,"sit":30.0,"cx":30.0,"j":8.0}     # prudence, en « reussites attendues », par famille
RR_LIM={"bd":(0.7,1.4),"sit":(0.75,1.35),"cx":(0.8,1.25),"j":(0.65,1.5)}
RR_TOT=(0.6,1.6)  # toutes les corrections des resultats reels reunies
RR_IT=3; RR_MAXL=15000
RR_CX=frozenset(("attfort","attfaible","advmieux","advmoins","course","confort","advcourse","advloin","forme","mal","advmal","flp","flb"))
# references (pas d'etiquette) : a l'exterieur, 2e ligne, attaquant, match « moyen » -> chaque etiquette se compare a elles
RR_LAB={"dom":"à domicile","l1":"1re ligne ou 1re paire","l34":"bas de l'alignement (3e-4e ligne, 3e paire)","D":"défenseur",
        "perm":"défense adverse perméable","solide":"défense adverse solide","gfaible":"gardien adverse en difficulté","gsolide":"gardien adverse solide",
        "ouvert":"match ouvert (beaucoup de buts attendus)","ferme":"match fermé (peu de buts attendus)","fav":"son équipe favorite","outs":"son équipe outsider",
        "fat":"son équipe joue son 2e match en 2 soirs","advfat":"l'adversaire joue son 2e match en 2 soirs",
        "attfort":"son équipe a une des meilleures attaques","attfaible":"son équipe a une des attaques les plus faibles",
        "advmieux":"adversaire bien mieux classé","advmoins":"adversaire bien moins bien classé","course":"son équipe joue sa place en séries",
        "confort":"son équipe est déjà presque qualifiée","advcourse":"l'adversaire joue sa place en séries","advloin":"l'adversaire n'a presque plus rien à jouer",
        "forme":"son équipe en forme","mal":"son équipe en difficulté","advmal":"l'adversaire en difficulté",
        "flp":"en série : au moins 1 point lors de ses 2 derniers matchs (ou +) contre cet adversaire","flb":"en série : un but lors de ses 2 derniers matchs (ou +) contre cet adversaire"}
def _rr_bd(v):
    for j,(a_,b_) in enumerate(RR_BANDES):
        if a_<=v<b_: return j
    return len(RR_BANDES)-1
def _rr_fam(c): return "j" if c.startswith("j:") else ("bd" if c.startswith("bd") else ("cx" if c in RR_CX else "sit"))
def _rr_cles(x,Q):
    """Les etiquettes d'un cas (ligne du suivi ou pari de ce soir) : situation du match, role, contexte de l'equipe, le joueur."""
    k=[c for c in _pep_facteurs(x,Q) if c!="l2"]      # dom, l1, l34, defense, gardien, match ouvert/ferme, fatigue, favori/outsider
    if x.get("pos")=="D": k.append("D")
    k+=[c for c in (x.get("ck") or []) if c in RR_CX]
    if x.get("pid"): k.append("j:"+str(x["pid"]))
    return k
def _rr_situ(a,cote,eq,C):
    """La situation d'une equipe ce soir, calculee comme dans le suivi des joueurs (pj_enregistre)."""
    dom_=cote=="d"; moi,lui=(a.get("dom"),a.get("ext")) if dom_ else (a.get("ext"),a.get("dom"))
    rep,orep=(a.get("rd"),a.get("re")) if dom_ else (a.get("re"),a.get("rd"))
    pd_=a.get("pd") or 50
    try: ck=_rq_cles_cx_j(_cx_joueur(C,moi,lui)) if C else []
    except Exception: ck=[]
    return {"dom":1 if dom_ else 0,"xg":a.get("xd") if dom_ else a.get("xe"),"obcm":((eq or {}).get(lui) or {}).get("bcm"),
            "osv":_sv01(a.get("ge") if dom_ else a.get("gd")),"rep":rep if isinstance(rep,int) else None,"orep":orep if isinstance(orep,int) else None,
            "pw":int(round(pd_ if dom_ else 100-pd_)),"ck":ck}
def _rr_modele(lg):
    nhl=lg=="nhl"; M={"n":0,"Q":None,"t":{}}
    debut=(datetime.now(FUSEAU)-timedelta(days=400)).strftime("%Y-%m-%d")
    c3=("fb","fa","fp") if nhl else ("pb","pa","pp")      # NHL : le % final (celui des pronos) ; KHL et Liiga : le % affiche
    try:
        rows=DB.q("SELECT pid,dom,pos,ln,xg,obcm,osv,rep,orep,pw,"+",".join(c3)+",g,a,cx,nom,opp,night,gid,eq FROM pj WHERE lg=? AND jou=1 AND COALESCE(vc,1)=1 AND "+" AND ".join(c_+" IS NOT NULL" for c_ in c3)+
                  " AND night>=? ORDER BY night DESC LIMIT "+str(RR_MAXL),(lg,debut),"all") or []
    except Exception as e:
        print("resultats reels lecture KO",lg,e); rows=[]
    R=[]
    for r in rows:
        g,a=int(r[13] or 0),int(r[14] or 0); vp=int(r[12] or 0)
        R.append({"pid":str(r[0]),"dom":r[1],"pos":r[2],"ln":r[3],"xg":r[4],"obcm":r[5],"osv":r[6],"rep":r[7],"orep":r[8],"pw":r[9],
                  "v":(int(r[10] or 0),int(r[11] or 0),vp,_p2(vp)),"ok":(g>0,a>0,g+a>0,g+a>=2),"ck":_rq_cles_cx_j(_jl(r[15])),"nom":r[16],"opp":r[17],"night":r[18],"tg":_tg(r[19],r[20],r[1])})
    M["n"]=len(R)
    if not R: return M
    Q,_vrai=_rq_Q(R,lg); M["Q"]=Q; noms={}
    try: H2=h2_suivi(lg)
    except Exception as e:
        print("resultats reels series KO",lg,e); H2={}
    for x in R:
        x["kk"]=_rr_cles(x,Q)
        L2=(H2.get(x["pid"]) or {}).get(str(x.get("opp") or ""))       # etait-il en serie contre cet adversaire AVANT ce match ?
        if L2:
            dn=_h2_d(x.get("night")); s2=_h2_serie([z for z in L2 if z[0]<dn])
            if s2[0]>=H2_SERIE: x["kk"].append("flp")
            if s2[1]>=H2_SERIE: x["kk"].append("flb")
        if x.get("nom") and x["pid"] not in noms: noms[x["pid"]]=str(x["nom"])[:40]
    for k,_f,i,_l in PR_M:
        base=[]; okl=[]; idx={}; tgl=[]
        for x in R:
            v=x["v"][i]
            if v<=0: continue
            n_=len(base); base.append(min(0.95,v/100.0)); okl.append(1 if x["ok"][i] else 0); tgl.append(x["tg"])
            for c in ["bd%d"%_rr_bd(v)]+x["kk"]: idx.setdefault(c,[]).append(n_)
        fams={f_:[c for c in idx if _rr_fam(c)==f_] for f_ in ("bd","sit","cx","j")}
        L={c:1.0 for c in idx}; P_=[1.0]*len(base); NMC={c:len(set(tgl[n_] for n_ in s_)) for c,s_ in idx.items()}
        for _it in range(RR_IT):
            for f_ in ("bd","sit","cx","j"):
                K=RR_K[f_]; lo_,hi_=RR_LIM[f_]
                for c in fams[f_]:
                    sub=idx[c]; old=L[c]
                    e_=sum(min(0.97,base[n_]*P_[n_]/old) for n_ in sub); o_=sum(okl[n_] for n_ in sub)
                    new=max(lo_,min(hi_,(o_+K)/(e_+K) if f_=="j" else _appris(o_,e_,K,NMC[c],JM_KB if f_=="bd" else JM_K)))   # un joueur : chaque ligne est deja un match different
                    if abs(new-old)>1e-9:
                        r_=new/old
                        for n_ in sub: P_[n_]*=r_
                        L[c]=new
        T={"L":{c:round(l_,3) for c,l_ in L.items() if abs(l_-1)>=0.005},"nb":len(base),"plus":[],"moins":[],"surp":[],"rates":[],"J":{}}
        for c in fams["sit"]+fams["cx"]:
            sub=idx[c]; n=len(sub); l_=L[c]
            if n<80 or abs(l_-1)<0.04: continue
            o_=sum(okl[n_] for n_ in sub); att=100.0*sum(base[n_] for n_ in sub)/n
            d={"k":c,"lab":RR_LAB.get(c,c),"m":round(l_,3),"n":n,"att":round(att,1),"reel":round(100.0*o_/n,1)}
            (T["plus"] if l_>1 else T["moins"]).append(d)
        T["fl"]={}
        for c in ("flp","flb"):       # joueurs en serie contre l'adversaire : cas, reussites, % annonce en moyenne
            sub=idx.get(c) or []
            if sub: T["fl"][c]=[len(sub),sum(okl[n_] for n_ in sub),round(100.0*sum(base[n_] for n_ in sub)/len(sub),1)]
        T["plus"].sort(key=lambda d:-d["m"]); T["moins"].sort(key=lambda d:d["m"])
        T["plus"]=T["plus"][:4]; T["moins"]=T["moins"][:4]
        for c in fams["j"]:
            l_=L[c]
            if abs(l_-1)<0.03: continue
            sub=idx[c]; o_=sum(okl[n_] for n_ in sub); att=sum(base[n_] for n_ in sub); pid=c[2:]
            T["J"][pid]=[o_,len(sub),int(round(100.0*att/len(sub)))]
            d={"pid":pid,"n":noms.get(pid,""),"o":o_,"sur":len(sub),"att":round(att,1),"m":round(l_,3)}
            if l_>=1.1 and o_>=3 and o_>=att+2: T["surp"].append(d)        # passe sans qu'on l'attende (vraiment plus que prevu)
            elif l_<=0.85 and att>=3: T["rates"].append(d)                 # rate souvent (on en attendait au moins 3)
        T["surp"].sort(key=lambda d:(-d["m"],-d["o"])); T["rates"].sort(key=lambda d:(d["m"],-d["sur"]))
        T["surp"]=T["surp"][:4]; T["rates"]=T["rates"][:3]
        M["t"][k]=T
    return M
_rr={}; _rr_lk=threading.Lock()
def pr_reel(lg="nhl"):
    """Le modele des resultats reels (recalcule toutes les 30 min, en arriere-plan une fois le 1er calcul fait)."""
    c=_rr.get(lg)
    if c and time.time()-c[0]<1800: return c[1]
    if c:
        if _rr_lk.acquire(blocking=False):
            def job():
                try: _rr[lg]=(time.time(),_rr_modele(lg))
                except Exception as e: print("resultats reels recalcul KO",lg,e)
                finally: _rr_lk.release()
            try: threading.Thread(target=job,daemon=True).start()
            except Exception: _rr_lk.release()
        return c[1]
    try: M=_rr_modele(lg)
    except Exception as e:
        print("resultats reels KO",lg,type(e).__name__,e); M={"n":0,"Q":None,"t":{}}
    _rr[lg]=(time.time(),M)
    return M
def _rr_app(p,m):
    """Applique la correction m au « rythme » de reussite (comme un nombre de buts attendus multiplie par m) :
    pour un petit % c'est presque p x m ; pour un gros %, ca monte moins vite (un 60 % ne devient jamais 95 %)."""
    p=max(0.0,min(0.97,float(p)))
    return 1.0-(1.0-p)**m if p>0 else 0.0
def _rr_lift(M,k,v,kk):
    """Par combien les resultats reels multiplient la chance de ce pari, et les etiquettes qui comptent le plus."""
    T=((M or {}).get("t") or {}).get(k)
    if not T: return 1.0,[]
    L=T["L"]; m=1.0; det=[]
    for c in ["bd%d"%_rr_bd(v)]+list(kk):
        l_=L.get(c)
        if l_ is None: continue
        m*=l_
        if abs(l_-1)>=0.03: det.append((c,l_))
    det.sort(key=lambda z:-abs(math.log(z[1])))
    return max(RR_TOT[0],min(RR_TOT[1],m)),det
def _rr_lab(M,k,c):
    if c.startswith("j:"):
        J=((((M or {}).get("t") or {}).get(k) or {}).get("J") or {}).get(c[2:])
        return "lui-même : %d fois sur %d alors qu'on l'annonçait à %d\u00a0%%"%(J[0],J[1],J[2]) if J else "lui-même"
    if c.startswith("bd"):
        a_,b_=RR_BANDES[int(c[2:])]
        return "nos %% de %d à %d\u00a0%%"%(a_,min(b_,100))
    return RR_LAB.get(c,c)
def _rr_txt(M,k,m,det):
    """Une phrase simple : ce que disent les resultats reels pour ce pari."""
    if abs(m-1)<0.04: return None
    up=m>1; L=[_rr_lab(M,k,c) for c,l_ in det if (l_>1)==up][:2]
    return ("Résultats réels : les cas comme le sien passent %s souvent qu'annoncé (%s%d\u00a0%%)"%("plus" if up else "moins","+" if up else "\u2212",int(round(abs(m-1)*100))))+(" : "+", ".join(L) if L else "")
def pr_reel_resume(lg="nhl"):
    """Pour la page : ce qui passe le plus, le moins, et les joueurs qui surprennent (par type de pari)."""
    M=pr_reel(lg); out={"n":M.get("n",0),"t":{}}
    for k,_f,_i,_l in PR_M:
        T=(M.get("t") or {}).get(k)
        if not T: continue
        o={"nb":T["nb"]}
        for z in ("plus","moins"):
            if T[z]: o[z]=[[d["lab"],int(round((d["m"]-1)*100)),d["n"]] for d in T[z][:3]]
        su=[d for d in T["surp"] if d.get("n")][:3]; ra=[d for d in T["rates"] if d.get("n")][:2]     # sans nom connu : on ne l'affiche pas
        if su: o["surp"]=[[d["n"],d["o"],d["sur"],int(round(100*d["att"]/d["sur"])) if d["sur"] else 0,d["pid"]] for d in su]
        if ra: o["rates"]=[[d["n"],d["o"],d["sur"],int(round(100*d["att"]/d["sur"])) if d["sur"] else 0,d["pid"]] for d in ra]
        if len(o)>1: out["t"][k]=o
    return out
# -- pourquoi ce joueur (phrases simples) --
def _pr_why(p,k,i,R,cb,a_b):
    w=[]
    if R and (R.get("n") or 0)>=5:
        n=R["n"]; h=R["h"][i]
        s=("Cette saison (matchs suivis par le site) : %s dans %d de ses %d matchs (%d\u00a0%%)" if R.get("suivi") else "Cette saison : %s dans %d de ses %d matchs (%d\u00a0%%)")%(PR_VERBE[k],h,n,int(round(100.0*h/n)))
        if R.get("n10",0)>=5: s+=" · %d sur ses %d derniers"%(R["h10"][i],R["n10"])
        w.append(s)
    if cb and cb[2]>=30:
        w.append("Nos %% de %d à %d\u00a0%% en « %s » ont passé %d\u00a0%% du temps (%d cas suivis)"%(a_b[0],min(a_b[1],100),PR_LAB[k],int(round(100.0*cb[0]/cb[2])),cb[2]))
    j_=min(i,2); FX={z[0]:z[1:] for z in (p.get("fx") or []) if isinstance(z,list) and len(z)>=4}
    for key,seuil,txt_ in (("gar",1.05,"Gardien adverse prenable ce soir"),("pp",1.04,"Bon jeu de puissance face à une équipe qui encaisse en infériorité"),
                           ("forme",1.04,"En forme sur ses derniers matchs"),("role",1.05,"Temps de jeu en hausse"),("sit",1.05,"Le contexte du match l'avantage"),
                           ("hist",1.05,"Fait souvent mieux que nos % (suivi)")):
        try:
            if key in FX and float(FX[key][j_])>=seuil: w.append(txt_)
        except Exception: pass
    if p.get("cf")==2: w.append("Calcul très fiable (confiance élevée)")
    return w[:5]
NC_WHY=(("role","joue plus que d'habitude en ce moment"),("def","{adv} concède plus d'occasions que la moyenne"),("eq","son équipe se crée beaucoup d'occasions"),("fat","{adv} a déjà joué hier soir"),("dom","il joue à domicile"),("tal",""))
NC_WHYM=(("fat","son équipe a déjà joué hier soir"),("def","{adv} concède peu d'occasions"),("role","joue moins que d'habitude en ce moment"),("dom","il joue à l'extérieur"))
# KHL et Liiga : on connait les buts, pas les occasions ; Liiga : la ligne du joueur, pas ses minutes
KL_WHY={"def":"{adv} encaisse plus de buts que la moyenne","eq":"son équipe marque beaucoup"}; KL_WHYM={"def":"{adv} encaisse peu de buts"}
MG_WHY=dict(KL_WHY,role="il est souvent sur la glace quand son équipe marque"); MG_WHYM=dict(KL_WHYM,role="il est moins souvent sur la glace quand son équipe marque")
LI_WHY=dict(KL_WHY,role="il joue dans une meilleure ligne que d'habitude"); LI_WHYM=dict(KL_WHYM,role="il joue dans une moins bonne ligne que d'habitude")
def _nc_tal(p,i):
    """Pourquoi il vaut mieux que ses stats de la saison : des occasions pas converties, sinon son vrai niveau (occasions, passes, saisons passees)."""
    ts=p.get("ts") or []; oc=p.get("oc")
    if i==0 and len(ts)==3 and isinstance(oc,(int,float)) and oc>=ts[0]+2: return "ses occasions valaient %d buts cette saison et il n'en a marqué que %d"%(int(round(oc)),ts[0])
    return "son vrai niveau est meilleur que ses stats de la saison"
def _nc_pct(v): return ("%d"%round(v)) if v>=10 else ("%.1f"%v).replace(".",",")
def _nc_why(p,k,i,R,pn,pb,c,ub,lui,lg="nhl"):
    """Nouveau calcul : les raisons du prono, en phrases simples et chiffrees."""
    w=[]
    if R and (R.get("n") or 0)>=5:
        n=R["n"]; h=R["h"][i]; s="Cette saison%s : %s dans %d de ses %d matchs (%d\u00a0%%)"%(" (matchs suivis par le site)" if R.get("suivi") else "",PR_VERBE[k],h,n,int(round(100.0*h/n)))
        if R.get("n10",0)>=5: s+=" · %d sur ses %d derniers"%(R["h10"][i],R["n10"])
        w.append(s)
    if ub: w.append("Notre calcul dit %s\u00a0%% ; la cote Unibet (%s) en suppose %s\u00a0%%"%(_nc_pct(100*pn),("%.2f"%c).replace(".",","),_nc_pct(100*pb)))
    j_=min(i,2); FX={z[0]:z[1+j_] for z in (p.get("fx") or []) if isinstance(z,list) and len(z)>=4}
    T1,T2={"khl":(KL_WHY,KL_WHYM),"liiga":(LI_WHY,LI_WHYM),"magnus":(MG_WHY,MG_WHYM)}.get(lg,({},{})); P_=sorted([(FX[q],T1.get(q,t)) for q,t in NC_WHY if FX.get(q,1)>=1.03],key=lambda z:-z[0])[:3]; M_=sorted([(FX[q],T2.get(q,t)) for q,t in NC_WHYM if FX.get(q,1)<=0.95],key=lambda z:z[0])[:1]
    if P_: w.append("Ce qui fait monter ses chances : "+", ".join(("%s (+%d\u00a0%%)"%(t.replace("{adv}",str(lui)),int(round((v-1)*100))) if t else _nc_tal(p,i)) for v,t in P_))
    if M_: w.append("Ce qui le freine : %s (\u2212%d\u00a0%%)"%(M_[0][1].replace("{adv}",str(lui)),int(round((1-M_[0][0])*100))))
    z=_nc_tranche(k,100*pn,lg)
    if z and z[2]>=100: w.append("Sur %s cas de matchs rejoués où le site disait %s, c'est passé %d\u00a0%% du temps"%(_mille(z[2]),"%d\u00a0%% ou plus"%z[0] if z[1]>=100 else "%d à %d\u00a0%%"%(z[0],z[1]),int(round(z[4]))))
    if p.get("cf")==2: w.append("Calcul très fiable (confiance élevée)")
    return w[:6]
# ---------- Unibet : les joueurs et les cotes vraiment proposes ----------
# On lit les pages publiques de unibet.fr (la page NHL, puis la page de chaque match du soir), comme un visiteur.
# Ces pages sont permises aux robots (unibet.fr/robots.txt n'interdit que les adresses internes /api/, /lvs-api/... qu'on n'utilise pas).
# Lecture en tache de fond, au plus toutes les 30 minutes, avec une pause entre 2 pages. UNIBET=0 dans Render pour couper.
UB_ON=(os.environ.get("UNIBET") or "1").strip()!="0"
UB_BASE=(os.environ.get("UNIBET_BASE") or "https://www.unibet.fr").strip().rstrip("/")      # ne pas toucher (sert aux tests)
UB_PAGES=("/paris-hockey-sur-glace/etats-unis/nhl","/paris-hockey-sur-glace")
UB_HDR={"User-Agent":"Mozilla/5.0 (compatible; HockeyAnalyzer/1.0)","Accept-Language":"fr-FR,fr;q=0.9"}
UB_TTL=1800; UB_TTL_KO=600; UB_PAUSE=float(os.environ.get("UNIBET_PAUSE") or 1.5); UB_GARDE=3*3600
UB_EQ=(("jackets","CBJ"),("goldenknights","VGK"),("gknights","VGK"),("knights","VGK"),("mapleleafs","TOR"),("leafs","TOR"),("redwings","DET"),
       ("blackhawks","CHI"),("hurricanes","CAR"),("avalanche","COL"),("lightning","TBL"),("canadiens","MTL"),("predators","NSH"),("islanders","NYI"),
       ("rangers","NYR"),("senators","OTT"),("penguins","PIT"),("panthers","FLA"),("capitals","WSH"),("canucks","VAN"),("mammoth","UTA"),("hockeyclub","UTA"),
       ("utah","UTA"),("kraken","SEA"),("sharks","SJS"),("flyers","PHI"),("devils","NJD"),("flames","CGY"),("oilers","EDM"),("sabres","BUF"),("bruins","BOS"),
       ("ducks","ANA"),("kings","LAK"),("blues","STL"),("stars","DAL"),("wild","MIN"),("jets","WPG"),("wings","DET"))
UB_MK=(("nombre de buts joueur",{1:"b"}),("nombre de passes decisives joueur",{1:"a"}),("nombre de points joueur",{1:"p",2:"2"}))
_ub={"t":0.0,"tok":0.0,"ev":{},"veut":None,"run":False,"ok":None,"err":"","lu":0,"np":0,"ne":0,"nv":0}
def _ub_norm(s):
    s=unicodedata.normalize("NFKD",str(s or "")); s="".join(c for c in s if not unicodedata.combining(c)).lower()
    return " ".join(re.sub(r"[^a-z0-9 ]+"," ",s.replace("-"," ").replace("'","")).split())
def _ub_eq(s):
    s=_ub_norm(s).replace(" ","")
    for k,ab in UB_EQ:
        if k in s: return ab
    return None
def _ub_state(h):
    m=re.search(r'<script id="serverApp-state" type="application/json">(.*?)</script>',h or "",re.S)
    if not m: return None
    s=m.group(1)
    for t in (s,s.replace("&q;",'"').replace("&s;","'").replace("&l;","<").replace("&g;",">").replace("&a;","&")):
        try: return json.loads(t)
        except Exception: pass
    return None
def _ub_garde(g):
    """Les seuls groupes de paris utiles d'une page de match : le vainqueur et les joueurs."""
    gd=_ub_norm(g.get("description"))
    return gd.startswith("face a face") or ("joueur" in gd and "tiers" not in gd)
def _ub_ev(h):
    """Page d'un match Unibet -> le match et ses paris (lu morceau par morceau si menage.py est la : ces pages sont tres lourdes)."""
    if menage is not None: return menage.evenement(h,_ub_garde)
    evs=((_ub_state(h) or {}).get("EventsDetail") or {}).get("events") or []
    return evs[0] if evs else None
def ub_liste(h):
    """Page NHL d'Unibet -> {id du match : (chemin de sa page, paire d'equipes)}"""
    out={}
    for path,eid,slug in re.findall(r'(/paris-hockey-sur-glace/[a-z0-9-]+/nhl/(\d+)/([a-z0-9-]+))',h or ""):
        if "-vs-" not in slug or eid in out: continue
        a,b=slug.split("-vs-",1); ea,eb=_ub_eq(a),_ub_eq(b)
        if ea and eb and ea!=eb: out[eid]=(path,frozenset((ea,eb)))
    return out
def ub_lire_match(h):
    """Page d'un match Unibet -> paris joueurs : {"start":..., "eq":(A,B), "p":{nom normalise:{"n":nom,"b":cote,"a":...,"p":...,"2":...}}}"""
    ev=_ub_ev(h)
    if not ev: return None
    P={}; FA={}
    for g in ev.get("groupedMarkets") or []:
        gd=_ub_norm(g.get("description"))
        if gd.startswith("face a face") and gd.endswith(" match") and "handicap" not in gd:      # vainqueur du match (prolongation et tirs au but compris)
            for m in (g.get("markets") or [])[:1]:
                if m.get("suspended"): continue
                for o in m.get("outcomes") or []:
                    if o.get("hidden") or o.get("suspended"): continue
                    ab=_ub_eq(o.get("description") or "")
                    try: c=float(str(o.get("price") or "").replace(",","."))
                    except ValueError: continue
                    if ab and c>=1.01: FA[ab]=c
            continue
        if "tiers" in gd or "joueur" not in gd: continue
        km=next((m_ for k_,m_ in UB_MK if gd.startswith(k_)),None)
        if not km: continue
        for m in g.get("markets") or []:
            if m.get("suspended"): continue
            for o in m.get("outcomes") or []:
                if o.get("hidden") or o.get("suspended"): continue
                mm=re.match(r"^(.*\S)\s+(\d+)\s*\+$",str(o.get("description") or "").strip())
                if not mm or int(mm.group(2)) not in km: continue
                try: c=float(str(o.get("price") or "").replace(",","."))
                except ValueError: continue
                if c<1.01: continue
                P.setdefault(_ub_norm(mm.group(1)),{"n":mm.group(1)[:40]})[km[int(mm.group(2))]]=c
    ix={}; al={}
    for key,v in P.items():
        fs=[key]
        if "," in v["n"]:        # Unibet ecrit parfois « Miller, J.T. » (nom, prenom), parfois « Sam, Carrick » : on essaie les 2 sens
            a_,b_=v["n"].split(",",1); k2=_ub_norm(b_+" "+a_)
            if k2 and k2!=key: al.setdefault(k2,key); fs.append(k2)
        for f_ in fs:
            t=f_.split()
            if len(t)>=2 and key not in ix.get((t[0][0],t[-1]),[]): ix.setdefault((t[0][0],t[-1]),[]).append(key)
    A=(ev.get("opponentA") or {}).get("label") or ""; B=(ev.get("opponentB") or {}).get("label") or ""
    return {"id":ev.get("id"),"start":str(ev.get("parsedStart") or ""),"eq":(_ub_eq(A),_ub_eq(B)),"lab":("%s - %s"%(A,B))[:60],"p":P,"ix":ix,"al":al,"fa":FA if len(FA)==2 else {}}
def _ub_joueur(M,nom):
    """Le joueur dans les paris Unibet du match : nom exact (sans accents), sinon initiale du prenom + nom de famille s'il n'y en a qu'un."""
    k=_ub_norm(nom); o=M["p"].get(k) or M["p"].get((M.get("al") or {}).get(k) or "")
    if o: return o
    t=k.split()
    if len(t)>=2:
        L=M["ix"].get((t[0][0],t[-1]))
        if L and len(L)==1: return M["p"][L[0]]
    return None
def _ub_dt(s):
    try:
        x=datetime.fromisoformat(str(s).replace("Z","+00:00"))
        return x if x.tzinfo else x.replace(tzinfo=timezone.utc)
    except Exception: return None
def _ub_get(path):
    try: r=requests.get(UB_BASE+path,headers=UB_HDR,timeout=20)
    except Exception as e: raise Exception("pas de réponse d'Unibet (%s)"%type(e).__name__)
    if r.status_code!=200: raise Exception("HTTP %s sur %s"%(r.status_code,path[:60]))
    return getattr(r,"text","") or ""
def _ub_maj(veut):
    """Tache de fond : la page NHL d'Unibet, puis la page de chaque match de la soiree (une pause entre 2 pages)."""
    ev={}; lu=0; err=""
    try:
        L={}
        for pg in UB_PAGES:
            try: L=ub_liste(_ub_get(pg)); lu+=1
            except Exception as e: err=str(e)[:120]
            if L: break
        if not L: raise Exception(err or "aucun match NHL sur la page Unibet")
        err=""
        for mid,dom,ext,utc in veut:
            paire=frozenset((dom,ext)); t0=_ub_dt(utc)
            for eid,(path,pr) in L.items():
                if pr!=paire: continue
                if lu: time.sleep(UB_PAUSE)
                try: M=ub_lire_match(_ub_get(path)); lu+=1
                except Exception as e: err=str(e)[:120]; lu+=1; continue
                if not M: continue
                t1=_ub_dt(M["start"])
                if t0 and t1 and abs((t1-t0).total_seconds())>8*3600: continue     # meme affiche un autre soir
                ev[mid]=M; break
        old=_ub["ev"] if time.time()-_ub["tok"]<UB_GARDE else {}
        for mid in [v[0] for v in veut]:          # page d'un match ratee : on garde sa derniere lecture (moins de 3 h)
            if mid not in ev and mid in old and (old[mid]["p"] or old[mid].get("fa")): ev[mid]=old[mid]
        _ub.update(ev=ev,ok=True,err=err,tok=time.time(),lu=lu,np=sum(sum(len(v)-1 for v in M_["p"].values()) for M_ in ev.values()),
                   ne=sum(1 for M_ in ev.values() if M_["p"]),nv=len(veut))
    except Exception as e:
        print("Unibet KO",e); _ub.update(ok=False,err=str(e)[:160],lu=lu)
        if time.time()-_ub["tok"]>=UB_GARDE: _ub["ev"]={}
    finally:
        _ub.update(t=time.time(),run=False)
        if menage is not None: menage.rendre()
def ub_cotes(an):
    """Les paris Unibet des matchs de la soiree, lus en tache de fond et gardes 30 minutes. -> {id du match NHL: paris}"""
    if not UB_ON: return {}
    veut=tuple(sorted((a.get("id"),a.get("dom"),a.get("ext"),a.get("utc") or "") for a in an or [] if a.get("id") and a.get("gt") in (None,3)))
    if not veut: return {}
    age=time.time()-_ub["t"]; ttl=UB_TTL if _ub["ok"] else UB_TTL_KO
    if not _ub["run"] and (veut!=_ub["veut"] or age>ttl):
        _ub.update(run=True,veut=veut); threading.Thread(target=_ub_maj,args=(veut,),daemon=True).start()
    ids={v[0] for v in veut}
    return {m:e for m,e in _ub["ev"].items() if m in ids}
_ubt={"k":None,"d":{},"rt":None}
def ub_table(d):
    """Toutes les vraies cotes deja lues pour les matchs de la soiree, pour « Mon ticket » (le site ne montre que les paris qu'il retient) :
    {id du match: {id du joueur: [but, passe, point, 2 points], "eq:XXX": [victoire]}}, 0 = pas propose. Ne lance aucune lecture."""
    ev=_ub["ev"]; an=(d or {}).get("an") or []
    if not UB_ON or not ev or not an or time.time()-_ub["tok"]>8*3600: return {}
    k=(_ub["tok"],(d or {}).get("night"),tuple(a.get("id") for a in an),int(time.time()//300))
    if _ubt["k"]==k: return _ubt["d"]
    out={}; R=[]      # R : (genre de pari, notre chance, vraie cote), pour « Quels paris paient le mieux ? »
    for a in an:
        M=ev.get(a.get("id")); T={}
        if not M: continue
        for p in [p_ for c_ in ("jd","je","jxd","jxe") for p_ in a.get(c_) or []]:
            o=_ub_joueur(M,p.get("nom") or "") if p.get("id") else None
            if o: T[str(p["id"])]=[round(float(o.get(k_) or 0),2) for k_ in ("b","a","p","2")]
        for ab,c in (M.get("fa") or {}).items(): T["eq:"+ab]=[round(float(c),2)]
        if T: out[str(a["id"])]=T
        try: R+=_ub_paie(a,M)
        except Exception as e: print("cotes payees KO",a.get("id"),type(e).__name__,e)
    _ubt.update(k=k,d=out,rt=prix.resume(R,len(out)))
    return out
def _ub_paie(a,M):
    """Un match : notre chance et la vraie cote de chaque pari, pour les joueurs presque surs de jouer et pour les 2 equipes."""
    R=[]
    for p in (a.get("jd") or [])+(a.get("je") or []):
        if not p.get("cf") or p.get("ab") or p.get("mq") or p.get("bl") or int(p.get("pj") or 0)<80: continue
        o=_ub_joueur(M,p.get("nom") or "") or {}; X=p.get("x") if isinstance(p.get("x"),list) and len(p["x"])>=4 else None
        R+=[(k,float(X[i] if X else p.get(f) or 0)/100.0,o[k]) for k,f,i,_l in PR_M if o.get(k)]
    if a.get("pd") is not None:
        for ab,c in (M.get("fa") or {}).items():
            if ab in (a.get("dom"),a.get("ext")): R.append(("v",(float(a["pd"]) if ab==a.get("dom") else 100-float(a["pd"]))/100.0,c))
    return R
def ub_etat(nt=None):
    """Resume pour la page et le diagnostic."""
    if not UB_ON: return {"on":False}
    o={"on":True,"ok":bool(_ub["ev"]),"ne":_ub["ne"],"nv":_ub["nv"],"np":_ub["np"]}
    if _ub["tok"] and _ub["ev"]: o["h"]=datetime.fromtimestamp(_ub["tok"],FUSEAU).strftime("%H:%M")
    if _ub["ok"] is None: o["att"]=1          # 1re lecture en cours
    if _ub["ok"] is False: o["ko"]=1          # derniere lecture ratee (on garde la precedente moins de 3 h)
    return o
_prub={"m":False,"hors":[],"nr":[],"nl":[]}
def pr_candidats(d,now=None,lg="nhl"):
    """Tous les paris possibles ce soir (matchs pas encore commences), avec chance estimee et cote estimee."""
    now=now or datetime.now(timezone.utc); nhl=lg=="nhl"; neuf=_vc(lg)==NC_V      # neuf : le % est deja juste (verifie sur des matchs rejoues), aucune correction a ajouter
    C=pr_calib(lg) if not neuf else {k_:[[0,0.0,0] for _ in PR_BANDES] for k_,_f,_i,_l in PR_M}; MK={}      # (neuf : tableau neutre, pour un match que seul l'ancien calcul sait traiter)
    if not neuf:
        try: MK=pr_bilan(lg).get("mk") or {}
        except Exception as e:
            print("pronostics bilan KO",lg,e); MK={}
    out=[]; nm=0; att=0
    RM=pr_reel(lg) if not neuf else {}; Qr=RM.get("Q") or _pep_Q_ligue(lg,None)      # resultats reels (ce qui passe vraiment)
    eqd=(d or {}).get("eq") or (_pr_donnees(lg) or {}).get("eq") or {}
    try: CXd=ctx_ligue(lg,eqd)
    except Exception as e:
        print("pronostics contexte KO",lg,e); CXd={}
    # Unibet : seulement les paris vraiment proposes, avec leur vraie cote (si la liste Unibet est lue ; sinon cotes estimees)
    # KHL et Liiga : Unibet ne propose pas de paris sur les joueurs -> cotes estimees ; regularite = matchs suivis par le site
    if nhl:
        UBV=ub_cotes((d or {}).get("an")); ubm=any(M_["p"] for M_ in UBV.values())
        _prub.update(m=ubm,hors=[],nr=[],nl=[])
    else:
        UBV={}; ubm=False; RS=pr_regul_suivi(lg)
    try: H2S=h2_suivi(lg) if not nhl else {}
    except Exception as e:
        print("pronostics series KO",lg,e); H2S={}
    vfl=set(); vsx=set(); npp=[0,set(),set()]
    for a in (d or {}).get("an") or []:
        if a.get("gt") not in (None,3) or not a.get("id"): continue
        try:
            dep=datetime.fromisoformat(str(a.get("utc") or "").replace("Z","+00:00"))
            if dep.tzinfo is None: dep=dep.replace(tzinfo=timezone.utc)
        except Exception: continue
        if now>=dep-timedelta(minutes=5): continue
        M=UBV.get(a.get("id")) if ubm else None
        if ubm and not (M and M["p"]):
            _prub["hors"].append("%s-%s"%(a.get("ext"),a.get("dom"))); continue      # pas (encore) de paris joueurs sur Unibet pour ce match
        nm+=1; vus=set(); PEPa=a.get("pep") if isinstance(a.get("pep"),dict) else {}
        for cote,L in (("d",a.get("jd")),("e",a.get("je"))):
            moi,lui=(a.get("dom"),a.get("ext")) if cote=="d" else (a.get("ext"),a.get("dom"))
            neuf_=neuf and bool(a.get("nc")); sx=_rr_situ(a,cote,eqd,CXd) if not neuf_ else {}
            PEPc={PEP_PR_K[k_]:v_ for k_,v_ in (PEPa.get(cote) or {}).items() if k_ in PEP_PR_K and isinstance(v_,dict) and v_.get("id")}
            npp[0]+=len(PEPc)
            for p in L or []:
                pid=str(p.get("id") or "")
                o=_ub_joueur(M,p.get("nom") or "") if M else None
                if o: vus.add(_ub_norm(o["n"]))
                if ubm and not o: continue                                  # joueur absent des paris Unibet
                if not pid: continue
                if (nhl or neuf_) and (p.get("cf") is None or p.get("cf")==0 or p.get("ab") or p.get("mq") or p.get("bl")): continue
                if neuf_ and int(p.get("pj") or 0)<80: continue      # pas assez sur qu'il joue ce soir
                nrm=any(int(p.get(f) or 0)>=PR_MIN[k] for k,f,_i,_l in PR_M)
                pk={k_:v_ for k_,v_ in PEPc.items() if str(v_.get("id"))==pid}      # la pepite du site pour ce match (but, passe ou point)
                if not nrm and not pk and not any(int(p.get(f) or 0)>=H2_MIN[k] for k,f,_i,_l in PR_M if k in H2_MIN): continue
                fl=None
                if nhl:
                    R=pr_regul(pid)
                    if R is None:
                        if nrm or pk: att+=1
                    else:      # serie contre l'adversaire de ce soir (journaux NHL)
                        po=a.get("gt")==3; fl,comp=h2_nhl(pid,str(lui or "").upper(),R,po)
                        if not comp: h2_demande(pid,R.get("ps"),po)
                else:
                    R=RS.get(pid); fl=_h2_serie((H2S.get(pid) or {}).get(str(lui or "")) or [])
                if not nrm and not pk and not (fl and fl[0]>=H2_SERIE): continue      # % trop bas : seulement s'il est en serie contre l'adversaire (ou la pepite du match)
                b0=p.get("b0") if isinstance(p.get("b0"),list) and len(p.get("b0"))>=4 else None
                kr=_rr_cles(dict(sx,pos="D" if str(p.get("poste") or "").startswith("Def") else "F",ln=_ligne(p.get("poste") or ""),pid=pid),Qr) if not neuf_ else []
                if fl and fl[0]>=H2_SERIE: kr.append("flp")
                if fl and fl[1]>=H2_SERIE: kr.append("flb")
                for k,f,i,lab in PR_M:
                    pf=int(p.get(f) or 0); sxk=False; ppk=False
                    if pf<PR_MIN[k]:      # en serie contre l'adversaire : garde avec un % plus bas (seulement dans la section « en serie »)
                        if fl and k in H2_MIN and pf>=H2_MIN[k] and fl[0]>=H2_SERIE: sxk=True
                        elif k in pk: ppk=True          # la pepite : seulement dans la case pepites et les tickets avec pepite
                        else: continue
                    if o is not None and not o.get(k): continue                   # ce pari-la n'est pas propose sur Unibet
                    pbase=int(_n(b0[i])) if b0 else pf
                    if neuf_:      # nouveau calcul : notre % tel quel, le meme que dans le tableau ; la vraie cote ne le change pas
                        X_=p.get("x") if isinstance(p.get("x"),list) and len(p["x"])>=4 else None; p0=min(0.95,max(0.005,(float(X_[i]) if X_ else float(pf))/100.0))
                        pe=pb=p0; c=pr_cote(pb); fr=fbd=frr=1.0; det=[]; cb=[0,0.0,0]; j=_pr_bande(pf)
                        if o is not None: c=round(float(o[k]),2); pb=min(0.95,c**(-1/PR_GAMMA))
                    else:
                        fr=_pr_freg(R,i)
                        j=_pr_bande(pf); cb=C[k][j]; fbd=max(0.8,min(1.2,(cb[0]+PR_KB)/(cb[1]+PR_KB)))
                        frr,det=_rr_lift(RM,k,pf,kr)       # resultats reels : tranche de %, situation, role, contexte, le joueur lui-meme
                        mk=MK.get(k) or [0,0.0,0]; fm=max(0.85,min(1.15,(mk[0]+PR_KM)/(mk[1]+PR_KM)))
                        fc=1.0 if p.get("cf")==2 else 0.97
                        lo,hi=pf/100.0*RR_TOT[0],pf/100.0*RR_TOT[1]          # ce sont les resultats reels qui decident, dans ces limites
                        p0=min(0.95,max(lo,min(hi,_rr_app(pf/100.0*fr*fc,frr))))
                        pe=min(0.95,max(lo,min(hi,p0*fm)))
                        # le site de paris connait aussi les vraies chances (la correction du suivi s'applique a sa cote) ;
                        # la regularite du joueur et le bilan de nos pronos restent l'avantage propre du site
                        pb=min(0.95,(PR_BK*pbase+(1-PR_BK)*pf)/100.0*fbd); c=pr_cote(pb)
                        if o is not None: c=round(float(o[k]),2); pb=min(0.95,c**(-1/0.88))      # vraie cote Unibet (et la chance qu'elle suppose)
                    pm=(pe+pb)/2.0 if neuf_ and o is not None else pe          # pour CHOISIR seulement : moitie notre %, moitie celui que suppose la cote (jamais affiche)
                    if o is not None and pm*c<PR_EVMIN: continue              # Unibet y croit bien plus que le site : pas un bon pari
                    x={"pid":pid,"n":(p.get("nom") or "")[:40],"eq":moi,"opp":lui,"dom":cote=="d","mid":a.get("id"),"h":a.get("heure") or "","utc":a.get("utc") or "",
                       "k":k,"pf":pf,"pe":tickets.comme(pe*100,pf if neuf_ else None),"p0":tickets.comme(p0*100,pf if neuf_ else None),"pb":round(pb*100,1),"c":c,"ev":round(pm*c,3) if o is not None or not neuf_ else round(pe**(1-PR_GAMMA),4),"cf":p.get("cf"),"po":"D" if str(p.get("poste") or "").startswith("Def") else "F",
                       "why":_nc_why(p,k,i,R,p0,pb,c,o is not None,lui,lg) if neuf_ else _pr_why(p,k,i,R,cb,PR_BANDES[j])}
                    if neuf_:
                        z_=_nc_tranche(k,100*p0,lg)
                        if z_: x["tb"]=[z_[0],min(z_[1],100),z_[4],z_[2]]; x["tbr"]=1      # tbr : mesure sur des matchs rejoues
                    tr=_rr_txt(RM,k,frr,det)
                    if tr: x["why"]=x["why"][:1]+[tr]+x["why"][1:4]
                    if abs(frr-1)>=0.005: x["rr"]=round(frr,3)
                    if fl and max(fl[0],fl[1])>=H2_SERIE:       # la « flamme » : en serie contre l'adversaire de ce soir
                        x["fl"]=list(fl[:4]); vfl.add(pid); j_=2 if tr else 1         # apres la saison et les resultats reels (en tete dans la section « en serie »)
                        x["why"]=x["why"][:j_]+[_h2_txt(fl,k,lui)]+x["why"][j_:]
                    if sxk: x["sx"]=1; vsx.add(pid)
                    if not nhl: x.pop("cf",None)
                    if R and (R.get("n") or 0)>=5: x["reg"]=[R["h"][i],R["n"],R["h10"][i],R["n10"]]
                    if abs(fr-1)>=0.005: x["fr"]=round(fr,3)
                    if abs(fbd-1)>=0.005: x["fb"]=round(fbd,3)
                    if cb[2]>=30: x["tb"]=[PR_BANDES[j][0],min(PR_BANDES[j][1],100),round(100.0*cb[0]/cb[2],1),cb[2]]
                    if o is not None: x["ub"]=1
                    if k in pk:       # la pepite du site : le petit % qui a une vraie occasion ce soir (le 💎 des cartes)
                        x["pep"]=1; npp[1].add((pid,k))
                        if o is not None: npp[2].add((pid,k))
                        pw=[w for w in (pk[k].get("why") or []) if isinstance(w,str)][:3]
                        x["why"]=list(x["why"])+[PEP_ICO+" Pépite du site : "+(", ".join(pw) if pw else "une vraie occasion ce soir malgré un petit %")]
                        if ppk: x["spp"]=1
                    out.append(x)
        if M:      # joueurs Unibet (avec paris points) qu'on n'a pas relies a un joueur du site : pour le diagnostic
            noms=set((_ub_norm(p.get("nom")).split() or [""])[-1] for p in (a.get("jd") or [])+(a.get("je") or []))
            for key,v in M["p"].items():
                if "p" not in v or key in vus: continue
                L_=_prub["nr"] if any(t in noms for t in key.split() if len(t)>2) else _prub["nl"]     # nom proche d'un joueur suivi : ecrit autrement
                if len(L_)<8 and v["n"] not in L_: L_.append(v["n"])
    _h2_st["lg"][lg]=(len(vfl),len(vsx)); _pep_st[lg]=(npp[0],len(npp[1]),len(npp[2]))
    return out,nm,att
# -- variantes : d'autres facons de jouer (double chance buteur, victoire d'une equipe, point d'un joueur) --
VAR_T="\U0001F500 Variantes"
VAR_S="d'autres façons de jouer : 2 buteurs dont un seul doit marquer, la victoire d'une équipe, ou un point (un but ou une passe suffit)"
VAR_N={"db":2,"v":2,"p":2}       # paris proposes pour chaque type
VAR_DBMIN=45                     # double chance buteur : au moins 45 % que l'un des deux marque
VAR_VMIN=55                      # victoire : au moins 55 % (% realiste du favori)
VAR_PMIN=45                      # point du joueur : au moins 45 %
VAR_VEV=0.85                     # vraie cote Unibet d'une victoire : chance x cote d'au moins 0,85 (les sites de paris se trompent peu sur le vainqueur)
OUT_E=(20,44)                    # equipe outsider (tickets fun) : de 20 a 44 % de chances de gagner
OUT_J=(tickets.F_PEP,10.0,8)     # joueur outsider : pepite a partir de 1,8, sinon cote de 3 a 10, et au moins 8 % de chances
VAR_RHO=0.1                      # double chance : petite prudence (les soirs sans buts, les 2 buteurs ratent ensemble)
VAR_LAB={"db":"Double chance buteur","v":"Victoire (prolongation comprise)"}
RQ_TXT={"fdom":"favori à domicile","fext":"favori à l'extérieur","ecart":"gros écart au classement en sa faveur","inv":"favori moins bien classé que son adversaire",
        "proche":"équipes proches au classement","ffat":"favori fatigué (2e match en 2 soirs)","ofat":"adversaire fatigué (2e match en 2 soirs)",
        "ffo":"favori en forme","fmal":"favori en difficulté","ofo":"adversaire en forme","omal":"adversaire en difficulté",
        "ocourse":"l'adversaire joue sa place en séries","fcourse":"le favori joue sa place en séries","fconf":"favori déjà bien placé pour les séries",
        "oloin":"adversaire presque hors course","floin":"favori presque hors course","debut":"début de saison","series":"fin de saison / séries",
        "riv":"match de division","fatt":"une des meilleures attaques","odef":"l'adversaire a une des meilleures défenses",
        "operm":"l'adversaire a une défense perméable","ouvert":"match ouvert","ferme":"match fermé",
        "nniv":"niveau des deux équipes","ndom":"terrain","ngar":"gardiens","nfat":"fatigue","nabs":"joueurs présents ce soir"}
_varf={}
def _var_fiab(lg):
    """Ce qu'ont vraiment donne les favoris du site, par tranche de % (gardé 30 min). NHL, nouveau calcul : les matchs rejoues."""
    if _vc(lg)==NC_V: return {z[0]:[int(round(z[2]*z[4]/100.0)),z[2],z[1]] for z in ((nc_preuve("vic",lg) or {}).get("tr") or [])}
    c=_varf.get(lg)
    if c and time.time()-c[0]<1800: return c[1]
    T={}
    try:
        for pd_,res in DB.q("SELECT pd,res FROM prev WHERE res IS NOT NULL AND lg=? AND COALESCE(vc,1)=1 ORDER BY night DESC,created DESC LIMIT 600",(lg,),"all") or []:
            pd_=int(pd_); p=max(pd_,100-pd_); ok=(res=="d")==(pd_>=50)
            for a_,b_ in RQ_BANDES:
                if a_<=p<b_: t=T.setdefault(a_,[0,0,b_]); t[0]+=1 if ok else 0; t[1]+=1
    except Exception as e: print("variantes fiabilite KO",lg,e)
    _varf[lg]=(time.time(),T); return T
def _var_pct(v): return ("%d"%round(v)) if v>=10 else ("%.1f"%v).replace(".",",")
def _var_db(cn,nmax):
    """Double chance buteur : 2 joueurs du meme match, il suffit que l'un des deux marque."""
    by={}
    for x in cn:
        if x["k"]=="b" and x["pe"]>=12: by.setdefault(x["mid"],[]).append(x)
    opts=[]
    for L in by.values():
        L=sorted(L,key=lambda x:(-x["pe"],x["pid"]))[:5]; best=None
        for i in range(len(L)):
            for j in range(i+1,len(L)):
                a,b=L[i],L[j]
                if a["pid"]==b["pid"]: continue
                pa,pb_=a["pe"]/100.0,b["pe"]/100.0
                pe=1-(1-pa)*(1-pb_)-VAR_RHO*pa*pb_
                qa,qb=float(a.get("pb") or a["pe"])/100.0,float(b.get("pb") or b["pe"])/100.0
                pbu=min(0.95,1-(1-qa)*(1-qb)); c=pr_cote(pbu)
                if pe*100<VAR_DBMIN or c<1.2: continue
                sc=(round(pe*c,3),pe)
                if best is None or sc>best[0]: best=(sc,a,b,pe,pbu,c)
        if best: opts.append(best)
    opts.sort(key=lambda z:(-z[0][0],-z[0][1],z[1]["pid"]))
    out=[]
    for _sc,a,b,pe,pbu,c in opts[:nmax]:
        ub=a.get("ub") and b.get("ub")
        w=["Il suffit qu'UN des deux marque : %s (%s %%) ou %s (%s %%) → %s %% de chances ensemble"%(a["n"],_var_pct(a["pe"]),b["n"],_var_pct(b["pe"]),_var_pct(pe*100)),
           "Plus sûr qu'un seul buteur : cote %s au lieu de %s (%s seul) ou %s (%s seul)"%(("%.2f"%c).replace(".",","),("%.2f"%a["c"]).replace(".",","),a["n"],("%.2f"%b["c"]).replace(".",","),b["n"])]
        for y in (a,b):
            if y.get("why"): w.append("%s : %s"%(y["n"],y["why"][0]))
        w.append(("Cote estimée à partir des vraies cotes Unibet de chaque buteur" if ub else "Cote estimée")+" : ce pari n'existe pas sur tous les sites (vérifie qu'il est proposé, sinon joue les 2 buteurs séparément)")
        out.append({"pid":a["pid"]+"+"+b["pid"],"p2":[a["pid"],b["pid"]],"n":a["n"]+" ou "+b["n"],"nn":[a["n"],b["n"]],"ee":[a["eq"],b["eq"]],"pp":[a["pe"],b["pe"]],"cc":[a["c"],b["c"]],
                    "eq":a["eq"],"opp":a["opp"],"dom":a["dom"],"mid":a["mid"],"h":a["h"],"utc":a["utc"],"k":"db","pe":round(pe*100,1),"pb":round(pbu*100,1),"c":c,"ev":round(pe*c,3),"why":w})
    return out
def _var_v(d,lg,nmax,now=None,outs=False):
    """Victoire d'une equipe (prolongation et tirs au but compris) : le favori du site, avec son % realiste (outs : l'autre equipe, l'outsider)."""
    now=now or datetime.now(timezone.utc)
    UBV=ub_cotes((d or {}).get("an")) if lg=="nhl" else {}
    F=_var_fiab(lg); out=[]; neuf=_vc(lg)==NC_V
    for a in (d or {}).get("an") or []:
        if a.get("gt") not in (None,3) or not a.get("id"): continue
        try:
            dep=datetime.fromisoformat(str(a.get("utc") or "").replace("Z","+00:00"))
            if dep.tzinfo is None: dep=dep.replace(tzinfo=timezone.utc)
        except Exception: continue
        if now>=dep-timedelta(minutes=5): continue
        rq=a.get("rq") or {}; pd_=float(a.get("pd") or 50)
        fav=rq.get("fav") or ("d" if pd_>=50 else "e"); p_brut=rq.get("p") or round(max(pd_,100-pd_))
        pr=float(rq.get("pr") or p_brut)
        if a.get("nc"): pr=float(tickets.equipe(pd_,fav=="d"))      # le meme nombre que sur la carte du match
        if outs:
            fav="e" if fav=="d" else "d"; pr=100-pr
            if not OUT_E[0]<=pr<=OUT_E[1]: continue
        elif pr<VAR_VMIN: continue
        moi,lui=(a.get("dom"),a.get("ext")) if fav=="d" else (a.get("ext"),a.get("dom"))
        pe=pr/100.0; fa=(UBV.get(a.get("id")) or {}).get("fa") or {}; c=fa.get(str(moi or "").upper())
        if c:
            c=round(float(c),2); pbk=min(0.97,c**(-1/0.88))
            pm=(pe+pbk)/2.0 if neuf and a.get("nc") else pe      # pour CHOISIR seulement (2 avis valent mieux qu'un) ; le % affiche est celui de la page du match
            if pm*c<VAR_VEV: continue                 # Unibet y croit bien plus que le site : pas un bon pari
        else: pbk=pm=pe; c=pr_cote(pe)
        if c<1.08: continue
        xm,xl=(a.get("xd"),a.get("xe")) if fav=="d" else (a.get("xe"),a.get("xd"))
        w=["Le site voit %s gagner contre %s dans %d %% des cas (prolongation et tirs au but compris)"%(moi,lui,round(pr))+((" ; la cote Unibet (%s) en suppose %d %%"%(("%.2f"%c).replace(".",","),round(100*pbk))) if neuf and a.get("nc") and fa.get(str(moi or "").upper()) else "")]
        if isinstance(xm,(int,float)) and isinstance(xl,(int,float)): w.append(("Buts attendus : %s %.1f – %.1f %s"%(moi,xm,xl,lui)).replace(".",","))
        nv=rq.get("nv")
        if nv in (0,1,2):
            f_=[z for z in rq.get("f") or [] if isinstance(z,list) and len(z)>=2 and abs(float(z[1] or 0))>=0.5][:3]
            w.append("Risque %s"%("faible","moyen","élevé")[nv]+(" : "+", ".join("%s (%s%s)"%(RQ_TXT.get(z[0],z[0]),"+" if z[1]>0 else "−",("%.1f pt"%abs(z[1])).replace(".",",")) for z in f_) if f_ else ""))
        for a_,(ok_,n_,b_) in sorted(F.items()):
            if a_<=p_brut<b_ and n_>=20:
                w.append("Les favoris du site à %d–%d %% ont vraiment gagné %d %% du temps (%d matchs %s)"%(a_,min(b_,100),round(100.0*ok_/n_),n_,"rejoués" if neuf else "suivis")); break
        w.append("Cote Unibet du pari « Face à Face » (prolongation comprise)" if fa.get(str(moi or "").upper()) else "Cote estimée : sur Unibet, c'est le pari « Face à Face » (prolongation et tirs au but compris)")
        x={"pid":"eq:"+str(moi),"n":str(moi),"eq":moi,"opp":lui,"dom":fav=="d","mid":a.get("id"),"h":a.get("heure") or "","utc":a.get("utc") or "","k":"v",
           "pe":round(pe*100,1),"p0":round(pr,1),"pb":round(pbk*100,1),"c":c,"ev":round(pm*c,3),"why":w}
        if nv in (0,1,2) and not outs: x["nv"]=nv
        if fa.get(str(moi or "").upper()): x["ub"]=1
        out.append(x)
    out.sort(key=lambda x:(-x["ev"],-x["pe"],str(x["mid"])))
    return out[:nmax]
def _var_p(cn,sec,nmax):
    """Point du joueur : un but ou une passe suffit. D'abord la variante plus sure des buteurs proposes plus haut."""
    dejap={y.get("pid") for s in sec for y in s.get("p") or [] if y.get("k")=="p"}
    butp={y.get("pid") for s in sec for y in s.get("p") or [] if y.get("k") in ("b","2")}
    L=sorted([x for x in cn if x["k"]=="p" and x["pid"] not in dejap and x["pe"]>=VAR_PMIN],key=lambda x:(0 if x["pid"] in butp else 1,-x["ev"],-x["pe"],x["pid"]))
    out=[]; pm={}
    for x in L:
        if pm.get(x["mid"]): continue
        pm[x["mid"]]=1
        t=("Variante plus sûre : %s est proposé plus haut pour marquer, ici un but OU une passe suffit"%x["n"]) if x["pid"] in butp else "Un but ou une passe décisive suffit"
        out.append(dict(x,why=[t]+list(x.get("why") or [])))
        if len(out)>=nmax: break
    return out
def pr_variantes(d,cn,sec,lg="nhl"):
    V=[]
    for k_,f_ in (("db",lambda:_var_db(cn,VAR_N["db"])),("v",lambda:_var_v(d,lg,VAR_N["v"])),("p",lambda:_var_p(cn,sec,VAR_N["p"]))):
        try: V+=f_()
        except Exception as e: print("variantes KO",lg,k_,type(e).__name__,e)
    return V
def _pr_feuille(lg,mid):
    """Feuille de match (gardee 30 min) : {joueur: (buts, passes)} ou None."""
    fk=(lg,mid)
    if fk not in _pr_fe or time.time()-_pr_fe[fk][0]>1800:
        try: _pr_fe[fk]=(time.time(),pj_resultat(lg,mid))
        except Exception as e: _pr_fe[fk]=(time.time(),None); print("pronostics feuille KO",lg,mid,e)
    return _pr_fe[fk][1]
def _var_vainqueur(lg,night,x):
    """Vainqueur du match (prolongation et tirs au but compris), d'apres le suivi des matchs ; None si pas encore connu."""
    dom,ext=(x.get("eq"),x.get("opp")) if x.get("dom") else (x.get("opp"),x.get("eq"))
    try:
        j=datetime.fromisoformat(str(night)[:10]); n0=(j-timedelta(days=1)).strftime("%Y-%m-%d"); n1=(j+timedelta(days=1)).strftime("%Y-%m-%d")
        rows=DB.q("SELECT night,res FROM prev WHERE lg=? AND dom=? AND ext=? AND res IS NOT NULL AND night>=? AND night<=?",(lg,dom,ext,n0,n1),"all") or []
    except Exception as e:
        print("variantes vainqueur KO",lg,e); return None
    if not rows: return None
    rows=sorted(rows,key=lambda r:(0 if str(r[0])==str(night)[:10] else 1))
    return dom if rows[0][1]=="d" else (ext if rows[0][1]=="e" else None)
def _pr_choisir(cands,flt,nmax,deja,par_match=2,cle=None):
    out=[]; pm={}
    for x in sorted([x for x in cands if flt(x)],key=cle or (lambda x:(-x["pe"],-x["ev"]))):      # le % du site d'abord : la cote ne choisit pas les joueurs
        if x["pid"] in deja or pm.get(x["mid"],0)>=par_match: continue
        out.append(x); deja.add(x["pid"]); pm[x["mid"]]=pm.get(x["mid"],0)+1
        if len(out)>=nmax: break
    return out
def pr_tickets(d,cands,cn,lg):
    """Les tickets securite et fun, 3 par cote (voir tickets.py)."""
    try: fav=_var_v(d,lg,99); out=_var_v(d,lg,99,outs=True)
    except Exception as e:
        fav=out=[]; print("tickets equipes KO",lg,type(e).__name__,e)
    joueurs=[x for x in cands if not x.get("sx") and x["pe"]>=OUT_J[2] and (OUT_J[0] if x.get("pep") else 3.0)<=x["c"]<=OUT_J[1]]
    return tickets.faire(cn+fav,joueurs,out,_pr_leg)
def _pr_t0(d):
    t0=None
    for a in (d or {}).get("an") or []:
        if a.get("gt") not in (None,3): continue
        try:
            dep=datetime.fromisoformat(str(a.get("utc") or "").replace("Z","+00:00"))
            if dep.tzinfo is None: dep=dep.replace(tzinfo=timezone.utc)
        except Exception: continue
        if t0 is None or dep<t0: t0=dep
    return t0
def pr_calcul(d,lg="nhl"):
    if lg in ("nba","tennis"):
        out=(nba_pronos if lg=="nba" else tennis_pronos).calcul(d); t0=_pr_t0(d); out["pu"]=1
        if t0: out["t0"]=t0.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"); out["h0"]=t0.astimezone(FUSEAU).strftime("%H:%M")
        return out
    cands,nm,att=pr_candidats(d,lg=lg)
    cn=[x for x in cands if not x.get("sx") and not x.get("spp")]      # « sx » : propose seulement grace a sa serie -> uniquement dans la section « en serie » ; « spp » : pepite sous le % minimum -> case et tickets pepites
    sec=[]; deja=set()
    for S_ in PR_SECTIONS:
        key,titre,sous,flt,nmax=S_[:5]
        if key in PR_GROUPE:
            T_=S_[6]; L=_pr_choisir(cn,flt,nmax,deja,cle=lambda x,T_=T_:(-_pr_avantage(x,T_),-x["pe"]))
            o={"k":key,"t":titre,"s":sous,"p":[dict(x,va=round(_pr_avantage(x,T_),3)) for x in L],"g":PR_GROUPE[key],"b":S_[5],"T":T_}
        else:
            if key=="dec2":      # « decisif 2 fois » : souvent les memes joueurs que « les plus surs » (autre pari, plus risque) -> autorise
                d2=set(); L=_pr_choisir(cn,flt,nmax,d2); deja|=d2
            elif key=="serie":   # en serie : les plus longues series d'abord ; un joueur deja propose plus haut sur un AUTRE pari peut revenir (jamais 2 fois le meme pari)
                d2={y["pid"] for s0 in sec for y in s0["p"] if y["k"]=="p"}
                L=_pr_choisir(cands,flt,nmax,d2,cle=lambda x:(-min(x["fl"][0],5),-x["pe"])); deja|={x["pid"] for x in L}
                sous=sous+_h2_mesure(lg)
                L=[dict(x,why=[w for w in x["why"] if w[:1] in H2_ICO]+[w for w in x["why"] if w[:1] not in H2_ICO]) for x in L]      # la serie en 1re raison
            elif key=="pep":     # pepites : un joueur deja propose plus haut sur un AUTRE pari peut revenir (jamais 2 fois le meme pari)
                vu={(y["pid"],y["k"]) for s0 in sec for y in s0["p"]}
                L=_pr_choisir([x for x in cands if (x["pid"],x["k"]) not in vu],flt,nmax,set()); deja|={x["pid"] for x in L}
                sous=sous+_pep_mesure(lg)
                L=[dict(x,why=[w for w in x["why"] if w[:1]==PEP_ICO]+[w for w in x["why"] if w[:1]!=PEP_ICO]) for x in L]      # la pepite en 1re raison
            elif key=="surs": L=_pr_choisir(cn,flt,nmax,deja,cle=lambda x:(-x["pe"],-x["ev"]))      # les plus grosses chances d'abord
            else: L=_pr_choisir(cn,flt,nmax,deja)
            o={"k":key,"t":titre,"s":sous,"p":[dict(x) for x in L]}
        sec.append(o)
    V=pr_variantes(d,cn,sec,lg)      # variantes : choisies une fois les autres rubriques connues (jamais 2 fois le meme pari), affichees avant les grosses cotes
    i_=next((j_ for j_,s0 in enumerate(sec) if s0.get("g")=="cotes"),len(sec))
    sec.insert(i_,{"k":"var","t":VAR_T,"s":VAR_S,"p":V})
    out={"night":d.get("night") or "","maj":datetime.now(FUSEAU).strftime("%d/%m %H:%M"),"sec":sec,"nm":nm,"nc":len(cn),"att":att,"lg":lg,"pu":1,"pps":list(_pep_st.get(lg) or (0,0,0))}      # pu : un seul % par pari (tickets.un)
    if _vc(lg)==NC_V: out["vc"]=NC_V      # pronos faits avec le nouveau calcul (bilan compte a part)
    if lg!="nhl": out["ubna"]=1          # Unibet ne propose pas de paris sur les joueurs dans cette ligue : cotes estimees
    elif UB_ON: out["ub"]=dict(ub_etat(),m=1 if _prub["m"] else 0,hors=len(_prub["hors"]))
    out["tks"]=pr_tickets(d,cands,cn,lg)
    t0=_pr_t0(d)
    if t0: out["t0"]=t0.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"); out["h0"]=t0.astimezone(FUSEAU).strftime("%H:%M")
    return out
# -- enregistrement (fige au debut du 1er match), reglement et bilan --
_prx={lg_:{"t":0.0,"k":None,"d":None} for lg_ in PR_LGS}; _pr_lk=threading.Lock(); _pr_sv={lg_:{"k":None,"h":None,"t":0.0} for lg_ in PR_LGS}
def _pr_ecrit(night,res,fige,lg="nhl"):
    js=json.dumps(res,separators=(",",":"),ensure_ascii=True); now=int(time.time())
    n=DB.q("UPDATE prono SET data=?,fige=?,maj=? WHERE lg=? AND night=? AND fige=0",(js,int(fige),now,lg,night))
    if not n: DB.q("INSERT INTO prono(lg,night,data,fige,regle,created,maj) VALUES(?,?,?,?,0,?,?) ON CONFLICT DO NOTHING",(lg,night,js,int(fige),now,now))
def _pr_reste(an,now):
    """Vrai s'il reste au moins un match officiel qui ne commence pas dans les 5 minutes."""
    for a in an or []:
        if a.get("gt") not in (None,3) or not a.get("id"): continue
        try:
            dep=datetime.fromisoformat(str(a.get("utc") or "").replace("Z","+00:00"))
            if dep.tzinfo is None: dep=dep.replace(tzinfo=timezone.utc)
        except Exception: continue
        if now<dep-timedelta(minutes=5): return True
    return False
_pr_av={"t":0.0,"d":None}
def _pr_donnees(lg):
    """Les matchs du jour de la ligue (onglet Matchs) et ceux des prochains jours (onglet A venir, KHL et Liiga)."""
    if lg=="khl": return ((k_cached() or {}).get("K") or {})
    if lg in ("liiga","magnus"): return ((_mod(lg).cached() if _mod(lg) is not None else None) or {})
    if lg=="nba": return (nba.cached() or {})
    if lg=="tennis": return (tennis.cached() or {}) if tennis is not None else {}
    return get_data_cached() or {}
def _pr_soiree(lg="nhl"):
    """La soiree des pronos : celle de l'onglet Matchs tant qu'un de ses matchs n'a pas commence.
    Sinon (le matin et l'apres-midi en France, la NHL garde encore la nuit passee) : la prochaine soiree du programme,
    deja analysee pour l'onglet A venir, pour avoir les pronos toute la journee. KHL et Liiga : le prochain jour de matchs."""
    d=_pr_donnees(lg)
    now=datetime.now(timezone.utc)
    if _pr_reste(d.get("an"),now): return d
    if lg!="nhl": av=d.get("av") or []
    elif time.time()-_pr_av["t"]<120: av=_pr_av["d"] or []      # lu il y a moins de 2 min (meme en cas d'echec : pas de relance a chaque visite)
    else:
        try: av=avenir_cached() or []
        except Exception as e:
            print("pronostics soiree suivante KO",e); av=[]
        _pr_av.update(t=time.time(),d=av)
    cur=d.get("night") or ""
    for i_,day in enumerate(av):
        n=str(day.get("date") or "")
        if NIGHT_RE.match(n) and n>cur and _pr_reste(day.get("games"),now):
            if lg=="tennis": return dict(d,night=n,an=day.get("games") or [],av=av[i_+1:],suiv=1,avant=cur)      # (les fiches des joueurs et les tournois servent aussi)
            return {"night":n,"an":day.get("games") or [],"suiv":1,"avant":cur}
    return d
def _pr_cle(lg,night):
    """Ce qui change les pronos : les donnees de la ligue (et pour la NHL, A venir et la lecture Unibet)."""
    if lg=="khl": return (night,_kc.get("t"))
    if lg in ("liiga","magnus"): return (night,_mod(lg)._lc.get("t") if _mod(lg) is not None else 0)
    if lg=="nba": return (night,nba._lc.get("t"),nba_pronos.U["tok"],nba_pronos.U["ok"])
    if lg=="tennis": return (night,tennis._lc.get("t"),tennis_pronos.U["tok"],tennis_pronos.U["ok"])
    return (night,_cache.get("t"),_av.get("t"),_ub.get("tok"),_ub.get("ok"))
PR_UB_ATT=900      # serveur demarre alors que le 1er match NHL a commence : on attend la 1re lecture Unibet (15 min au plus) avant de figer
_pr_dem=time.time()
def _pr_ub_attente(lg):
    """Vrai tant que la 1re lecture Unibet depuis le demarrage n'est pas finie (15 min au plus) : on ne fige pas des pronos sans les vraies cotes."""
    return UB_ON and ((lg=="nhl" and _ub["ok"] is None) or (lg=="nba" and nba_pronos.U["ok"] is None) or (lg=="tennis" and tennis_pronos.U["ok"] is None)) and time.time()-_pr_dem<PR_UB_ATT
def _pr_actuel(d,lg):
    """Le % d'un pari sur la page du match (None si le match n'y est plus)."""
    M={str(a.get("id")):(a,{str(p.get("id")):p for p in (a.get("jd") or [])+(a.get("je") or [])}) for a in (d or {}).get("an") or [] if a.get("nc")}
    I={k:(f,i) for k,f,i,_l in PR_M}
    def val(x):
        a,J=M.get(str(x.get("mid"))) or (None,None)
        if not a: return None
        k=str(x.get("k")); pid=str(x.get("pid"))
        if lg=="tennis": return tennis_match.pct(a,pid[3:],k)
        if pid.startswith("eq:"): return None if k!="v" or a.get("pd") is None else tickets.equipe(a["pd"],pid[3:]==a.get("dom"))
        p=J.get(pid)
        if not p or p.get("ab") or (p.get("mq") and lg!="nba"): return None      # NBA : les pronos prennent aussi un joueur qui a manque le match d'avant
        if lg=="nba": return tickets.comme(nba_pronos.pct(p,k))
        if k not in I: return None
        f,i=I[k]; X=p.get("x"); n=int(p.get(f) or 0); return tickets.comme(X[i] if isinstance(X,list) and len(X)>=4 else n,n)
    return val
def pr_du_soir(lg="nhl"):
    """Les pronos de la soiree : recalcules jusqu'au debut du 1er match, puis figes (ce sont eux qui comptent dans le bilan)."""
    d=_pr_soiree(lg)
    night=d.get("night") or ""
    if not NIGHT_RE.match(night): return None
    k=_pr_cle(lg,night); X=_prx[lg]; SV=_pr_sv[lg]
    if X["k"]==k and time.time()-X["t"]<120: return X["d"]
    if rapide.en_visite() and X["d"] and X["k"] and X["k"][0]==night and time.time()-X["t"]<1800:      # un visiteur n'attend pas le recalcul : il se fait a cote, la page redemande juste apres
        rapide.a_cote("pronos "+lg,lambda: pr_du_soir(lg)); return dict(X["d"],vieux=1)
    if rapide.en_visite() and X["d"] is None:      # serveur qui vient de redemarrer : ceux enregistres avant l'arret, en attendant
        try: row=DB.q("SELECT data,fige FROM prono WHERE lg=? AND night=?",(lg,night),"one"); g=tickets.un(_jl(row[0])) if row else None
        except Exception: g=None
        if g:
            if int(row[1] or 0)==1: g["fige"]=1
            rapide.a_cote("pronos "+lg,lambda: pr_du_soir(lg)); return dict(g,vieux=1)
    with _pr_lk:
        if X["k"]==k and time.time()-X["t"]<120: return X["d"]
        if d.get("suiv") and NIGHT_RE.match(d.get("avant") or ""):
            try: DB.q("UPDATE prono SET fige=1 WHERE lg=? AND night=? AND fige=0",(lg,d["avant"]))   # la nuit en cours a commence : figee
            except Exception as e: print("pronostics fige KO",lg,e)
        try: row=DB.q("SELECT data,fige FROM prono WHERE lg=? AND night=?",(lg,night),"one")
        except Exception as e:
            print("pronostics lecture KO",e); row=None
        t0=_pr_t0(d); now=datetime.now(timezone.utc)
        commence=t0 is not None and now>=t0-timedelta(minutes=5)
        res=None
        if row and int(row[1] or 0)==1:
            res=tickets.un(_jl(row[0])) or None
            if res: res["fige"]=1
        elif commence and row:
            res=tickets.un(_jl(row[0])) or None
            if res:
                res["fige"]=1
                try: DB.q("UPDATE prono SET fige=1 WHERE lg=? AND night=?",(lg,night))
                except Exception as e: print("pronostics fige KO",lg,e)
        if res is None:
            res=pr_calcul(d,lg)
            ubw=commence and _pr_ub_attente(lg)
            if commence:
                res["tard"]=1      # publies apres le debut du 1er match : seulement les matchs pas encore commences
                if ubw: res["ubw"]=1          # pas encore figes : on attend les vraies cotes Unibet (ni enregistres, ni comptes)
                else: res["fige"]=1
            h=hashlib.sha256(json.dumps([res.get("sec"),res.get("tks")],sort_keys=True).encode("utf-8")).hexdigest()
            if not ubw and ((res["sec"] and any(s["p"] for s in res["sec"])) or any(True for _t in _pr_tks(res))):
                if commence or SV["k"]!=night or SV["h"]!=h or time.time()-SV["t"]>600:
                    try:
                        _pr_ecrit(night,res,1 if commence else 0,lg); SV.update(k=night,h=h,t=time.time())
                    except Exception as e: print("pronostics enregistrement KO",lg,e)
        if res.get("fige"): tickets.suit(res,_pr_actuel(d,lg))
        X.update(k=k,d=res,t=time.time())
        return res
def _pr_jambes(D):
    L=[]
    for s in D.get("sec") or []: L+=[x for x in s.get("p") or [] if isinstance(x,dict)]
    for _ck,c in _pr_tks(D): L+=[x for x in c.get("legs") or [] if isinstance(x,dict)]
    return list({id(x):x for x in L}.values())          # un meme pari peut servir a plusieurs tickets : une seule fois
_pr_fe={}
def _pr_nuit_cour(lg):
    """La soiree affichee dans l'onglet Matchs de la ligue (sans relancer de lecture)."""
    if lg=="khl": return (((_kc.get("d") or {}).get("K") or {}).get("night")) or ""
    if lg in ("liiga","magnus"): return ((_mod(lg)._lc.get("d") or {}).get("night") or "") if _mod(lg) is not None else ""
    if lg=="nba": return (nba._lc.get("d") or {}).get("night") or ""
    if lg=="tennis": return (tennis._lc.get("d") or {}).get("night") or ""
    return ((_cache.get("d") or {}).get("night")) or ""
def pr_regle(lg="nhl",depuis=None):
    """Apres les matchs : chaque prono passe (g), rate (p) ou rembourse (r : le joueur n'a pas joue). Lu dans le suivi des joueurs."""
    J=datetime.now(FUSEAU); debut=depuis or (J-timedelta(days=8)).strftime("%Y-%m-%d"); vieux=(J-timedelta(days=2)).strftime("%Y-%m-%d"); abandon=(J-timedelta(days=6)).strftime("%Y-%m-%d")
    try: rows=DB.q("SELECT night,data,fige FROM prono WHERE lg=? AND regle=0 AND night>=?",(lg,debut),"all") or []
    except Exception as e:
        print("pronostics reglement lecture KO",lg,e); return 0
    cur=_pr_nuit_cour(lg); fait=0
    for night,js,fige in rows:
        D=_jl(js)
        if not D: continue
        fige=fige0=int(fige or 0)
        if not fige:
            if cur and night<cur: fige=1
            else: continue
        legs=_pr_jambes(D); RES={}; NB={}; change=False; att=0
        for mid in {str(x.get("mid")) for x in legs}:
            try:
                if lg=="nba": NB[mid]=nba_pronos.lus(DB,mid); continue
                if lg=="tennis": continue
                for pid,g,a,jou in DB.q("SELECT pid,g,a,jou FROM pj WHERE lg=? AND mid=?",(lg,mid),"all") or []: RES[(mid,str(pid))]=(g,a,jou)
            except Exception as e: print("pronostics reglement KO",e)
        for x in legs:
            if x.get("r"): continue
            mid=str(x.get("mid"))
            if lg=="tennis":              # tennis : tout se lit dans le score final ; match annule ou joueur remplace : rembourse
                r=tennis_pronos.juge(x)
                if r is None and night<=vieux and tennis.annule(mid): r="r"
                if r is None: att+=1
                else: x["r"]=r; change=True
                continue
            if x.get("k")=="v":           # victoire d'une equipe : le vainqueur note par le suivi des matchs
                w_=_var_vainqueur(lg,night,x)
                if w_ is None: att+=1
                else: x["r"]="g" if w_==x.get("eq") else "p"; change=True
                continue
            if lg=="nba":                 # NBA : le palier du pari (20 points ou plus...) face au resultat
                r=nba_pronos.juge(x,NB.get(mid) or {})
                if r is None and night<=vieux:
                    try: fe=nba_pronos.resultat(mid)
                    except Exception as e: fe=None; print("NBA feuille KO",type(e).__name__)
                    if fe: r=nba_pronos.juge(x,NB.get(mid) or {},fe)
                if r is None: att+=1
                else: x["r"]=r; change=True
                continue
            if x.get("k")=="db":          # double chance buteur : gagne si l'un des deux marque ; rembourse si aucun des deux n'a joue
                rr=[]
                for pid_ in x.get("p2") or []:
                    r=RES.get((mid,str(pid_)))
                    if r and r[2] is not None: rr.append(None if int(r[2])==0 else int(r[0] or 0))
                    elif night<=vieux and not r:
                        fe=_pr_feuille(lg,mid)
                        if fe: gg=fe.get(str(pid_)); rr.append(None if gg is None else int(gg[0]))
                        else: rr.append("?")
                    else: rr.append("?")
                if any(isinstance(v,int) and v>0 for v in rr): x["r"]="g"; change=True
                elif not rr or "?" in rr: att+=1
                else: x["r"]="r" if all(v is None for v in rr) else "p"; change=True
                continue
            r=RES.get((mid,str(x.get("pid"))))
            if r and r[2] is not None:
                x["r"]="r" if int(r[2])==0 else ("g" if _pr_ok(x.get("k"),int(r[0] or 0),int(r[1] or 0)) else "p"); change=True
            elif night<=vieux and not r:          # pas dans le suivi (rare) : on lit la feuille de match
                fe=_pr_feuille(lg,mid)
                if fe:
                    gg=fe.get(str(x.get("pid"))); x["r"]="r" if gg is None else ("g" if _pr_ok(x.get("k"),int(gg[0]),int(gg[1])) else "p"); change=True
                else: att+=1
            else: att+=1
        for _ck,c in _pr_tks(D):
            if c.get("r"): continue
            R_=[x.get("r") for x in c.get("legs") or []]
            if "p" in R_: c["r"]="p"; change=True
            elif R_ and all(R_):
                cr=1.0
                for x in c["legs"]:
                    if x.get("r")=="g": cr*=float(x.get("c") or 1)
                c["cr"]=round(cr,2); c["r"]="r" if all(z=="r" for z in R_) else "g"; change=True
        regle=1 if att==0 or night<abandon else 0      # au bout de 6 jours sans resultat (match reporte...) : on laisse tomber
        if change or regle or fige!=fige0:
            try:
                DB.q("UPDATE prono SET data=?,fige=?,regle=?,maj=? WHERE lg=? AND night=?",(json.dumps(D,separators=(",",":"),ensure_ascii=True),fige,regle,int(time.time()),lg,night))
                fait+=1
            except Exception as e: print("pronostics reglement ecriture KO",lg,e)
    if fait:
        _prb[lg]["t"]=0.0; _prx[lg]["k"]=None
    return fait
_prb={lg_:{"t":0.0,"d":None} for lg_ in PR_LGS}
def pr_bilan(lg="nhl"):
    """Bilan honnete des pronos du site (cotes estimees, mise fictive de 1 EUR par prono)."""
    PB=_prb[lg]
    if PB["d"] is not None and time.time()-PB["t"]<600: return PB["d"]
    B={"nuits":0,"s":{"n":0,"g":0,"r":0,"att":0.0,"gain":0.0},"sec":{},"mk":{},"der":[]}
    for ck,_T in PR_CIBLES: B[ck]={"n":0,"g":0,"gain":0.0}
    for ck in ("tpp","ts","tf"): B[ck]={"n":0,"g":0,"gain":0.0}      # anciens tickets avec pepite, tickets securite, tickets fun
    try: rows=DB.q("SELECT night,data FROM prono WHERE lg=? AND fige=1 ORDER BY night DESC LIMIT 120",(lg,),"all") or []
    except Exception as e:
        print("pronostics bilan KO",lg,e)
        if PB["d"] is not None:
            PB["t"]=time.time()-500; return PB["d"]
        rows=[]
    neuf=_vc(lg)==NC_V
    if neuf:      # NHL : le bilan du nouveau calcul ; celui de l'ancien reste affiche, a part (tant qu'aucune soiree du nouveau n'est terminee : c'est lui qu'on montre)
        J_=[(night,_jl(js)) for night,js in rows]; J_=[z for z in J_ if z[1]]; fini=lambda D_: any(x.get("r") in ("g","p") for x in _pr_jambes(D_))
        an_=[z for z in J_ if z[1].get("vc")!=NC_V]; nv_=[z for z in J_ if z[1].get("vc")==NC_V]
        if any(fini(z[1]) for z in nv_):
            o_=[0,0,0.0,0]
            for _n0,D in an_:
                L_=[x for s in D.get("sec") or [] for x in s.get("p") or [] if x.get("r") in ("g","p")]
                if L_: o_[0]+=len(L_); o_[1]+=sum(1 for x in L_ if x["r"]=="g"); o_[2]+=sum(float(x.get("pe") or 0) for x in L_); o_[3]+=1
            if o_[0]: B["anc"]={"n":o_[0],"g":o_[1],"att":round(o_[2]/o_[0],1),"nuits":o_[3]}
            rows=[(z[0],z[1]) for z in nv_]
        elif an_: B["vieux"]=1
    for night,js in rows:
        D=js if isinstance(js,dict) else _jl(js)
        if not D: continue
        vus=set(); ln={"d":night,"g":0,"n":0}; joue=False
        for s in D.get("sec") or []:
            S_=B["sec"].setdefault(s.get("k"),{"t":s.get("t"),"n":0,"g":0,"gain":0.0})
            for x in s.get("p") or []:
                r=x.get("r")
                if r=="r": B["s"]["r"]+=1; continue
                if r not in ("g","p"): continue
                joue=True; ok=r=="g"; c=float(x.get("c") or 1)
                B["s"]["n"]+=1; B["s"]["g"]+=1 if ok else 0; B["s"]["att"]+=float(x.get("pe") or 0); B["s"]["gain"]+=(c-1) if ok else -1
                S_["n"]+=1; S_["g"]+=1 if ok else 0; S_["gain"]+=(c-1) if ok else -1
                if s.get("k")=="var":
                    k_=str(x.get("k")); V_=B.setdefault("vk",{}).setdefault("db" if k_[:2]=="db" else "v" if k_=="v" else "p",{"n":0,"g":0,"gain":0.0}); V_["n"]+=1; V_["g"]+=1 if ok else 0; V_["gain"]+=(c-1) if ok else -1
                ln["n"]+=1; ln["g"]+=1 if ok else 0
        for x in _pr_jambes(D):
            if x.get("r") not in ("g","p") or x.get("k") not in PR_LAB: continue
            kk=(str(x.get("mid")),str(x.get("pid")),x.get("k"))
            if kk in vus: continue
            vus.add(kk); m=B["mk"].setdefault(x.get("k"),[0,0.0,0])
            m[0]+=1 if x["r"]=="g" else 0; m[1]+=float(x.get("p0") or x.get("pe") or 0)/100.0; m[2]+=1
        for ck,_T in PR_CIBLES:
            c=D.get(ck)
            if isinstance(c,dict): ln[ck]=[c.get("c"),c.get("r") or ""]
        tk=[0,0,0]       # tickets de la soiree : gagnes, regles, proposes
        for ck,c in _pr_tks(D):
            tk[2]+=1
            if c.get("r") in ("g","p"):
                joue=True; Bc=B["tpp"] if c.get("pep") else B[ck]; Bc["n"]+=1; tk[1]+=1
                tickets.compte(B,ck,c)
                if c["r"]=="g": Bc["g"]+=1; tk[0]+=1; Bc["gain"]+=float(c.get("cr") or c.get("c") or 1)-1
                else: Bc["gain"]-=1
        if tk[2]: ln["tk"]=tk
        if joue:
            B["nuits"]+=1
            if len(B["der"])<10: B["der"].append(ln)
    B["s"]["att"]=round(B["s"]["att"]/B["s"]["n"],1) if B["s"]["n"] else 0
    for o in [B["s"],B["tpp"],B["ts"],B["tf"]]+[B[ck] for ck,_T in PR_CIBLES]+list(B["sec"].values())+list((B.get("vk") or {}).values()): o["gain"]=round(o["gain"],2)
    PB.update(d=B,t=time.time())
    return B
def pr_payload(lg="nhl"):
    if lg not in PR_LGS: lg="nhl"
    res=pr_du_soir(lg)
    try: B=pr_bilan(lg)
    except Exception as e:
        print("pronostics bilan KO",lg,e); B=None
    out={"ok":res is not None,"lg":lg,"bil":{k:v for k,v in (B or {}).items() if k!="mk"},"tb":pr_tranches(lg),"lab":PR_LAB}
    if _vc(lg)==NC_V: out["tbr"]=1      # tranches mesurees sur des matchs rejoues ; pas de « resultats reels » a part : tout est deja dans le %
    else:
        try: out["rr"]=pr_reel_resume(lg)
        except Exception as e: print("resultats reels resume KO",lg,e)
    if res: out.update({k:v for k,v in res.items()})
    if lg=="nhl":
        try:
            out["uo"]=ub_table(_pr_soiree(lg))
            if out["uo"] and _ubt["rt"]: out["rt"]=_ubt["rt"]
        except Exception as e: print("cotes Unibet table KO",e)
    if lg=="nba" and nba is not None:
        r_=nba_pronos.paie(out.get("night"))
        if r_: out["rt"]=r_
    if lg=="tennis" and tennis is not None:
        r_=tennis_pronos.paie(out.get("night")); u_=tennis_pronos.table()
        if r_: out["rt"]=r_
        if u_: out["uo"]=u_
    return out
# ---- rattrapage : les anciennes soirees NHL n'avaient pas de contexte -> classement de la veille ----
_rattr={"t":0.0,"vu":set()}
def cx_rattrapage(maxi=2):
    if time.time()-_rattr["t"]<60: return 0
    _rattr["t"]=time.time()
    try:
        n1=DB.q("SELECT DISTINCT night FROM prev WHERE lg='nhl' AND cx IS NULL AND res IS NOT NULL",(),"all") or []
        n2=DB.q("SELECT DISTINCT night FROM pj WHERE lg='nhl' AND cx IS NULL AND jou=1",(),"all") or []
    except Exception as e:
        print("rattrapage lecture KO",e); return 0
    nuits=sorted({str(r[0]) for r in list(n1)+list(n2) if NIGHT_RE.match(str(r[0] or ""))}-_rattr["vu"],reverse=True)[:maxi]
    fait=0
    for nuit in nuits:
        _rattr["vu"].add(nuit)
        try:
            veille=(datetime.fromisoformat(nuit)-timedelta(days=1)).strftime("%Y-%m-%d")
            st=getj(NHL+"/standings/"+veille).get("standings") or []
        except Exception as e:
            print("rattrapage classement KO",nuit,e); _rattr["vu"].discard(nuit); continue
        eq2={}
        for e in st:
            try: eq2[txt(e.get("teamAbbrev"),"?")]=_nhl_eq_ligne(e)
            except Exception: pass
        C=ctx_calc("nhl",eq2)
        try:
            for dom,ext,gid in DB.q("SELECT dom,ext,gid FROM prev WHERE lg='nhl' AND night=? AND cx IS NULL",(nuit,),"all") or []:
                DB.q("UPDATE prev SET cx=? WHERE lg='nhl' AND gid=? AND cx IS NULL",(_jz(_cx_match(C,dom,ext)) or "{}",gid))
            for eqa,opp in DB.q("SELECT DISTINCT eq,opp FROM pj WHERE lg='nhl' AND night=? AND cx IS NULL",(nuit,),"all") or []:
                DB.q("UPDATE pj SET cx=? WHERE lg='nhl' AND night=? AND eq=? AND opp=? AND cx IS NULL",(_jz(_cx_joueur(C,eqa,opp)) or "{}",nuit,eqa,opp))
            fait+=1
        except Exception as e:
            print("rattrapage ecriture KO",nuit,e)
    if fait:
        _rq_cache.pop("nhl",None); _pj_cache.pop("nhl",None)
    if len(_rattr["vu"])>2000: _rattr["vu"].clear()
    return fait
def settle_loop():
    time.sleep(30)
    while True:
        try:
            if DB.q("SELECT 1 FROM picks WHERE status='attente' LIMIT 1",(),"one"): settle(True)
        except Exception: pass
        time.sleep(300)
# ---- classement ----
def board_rows():
    rows=DB.q("SELECT u.id,u.uname,COALESCE(SUM(p.points),0),COALESCE(SUM(CASE WHEN p.status='gagne' AND p.kind<>'bonus' THEN 1 ELSE 0 END),0),COALESCE(SUM(CASE WHEN p.status IN ('gagne','perdu') AND p.kind<>'bonus' THEN 1 ELSE 0 END),0),COALESCE(SUM(CASE WHEN p.status='attente' THEN 1 ELSE 0 END),0) FROM users u LEFT JOIN picks p ON p.user_id=u.id GROUP BY u.id,u.uname",(),"all")
    L=[{"id":r[0],"n":r[1],"pts":int(r[2]),"w":int(r[3]),"t":int(r[4]),"att":int(r[5])} for r in rows]
    L.sort(key=lambda x:(-x["pts"],-x["w"],x["n"].lower()))
    for i,x in enumerate(L): x["rank"]=L[i-1]["rank"] if i and L[i-1]["pts"]==x["pts"] else i+1
    return L
def me_payload(u):
    if not u: return None
    b=board_rows(); r=next((x for x in b if x["id"]==u["id"]),None)
    return {"name":u["name"],"pts":r["pts"] if r else 0,"rank":r["rank"] if r else None,"nb":len(b),"admin":is_admin(u)}
# ---- les routes /api ----
def E(m): return ({"ok":False,"err":m},200)
def api_signup(h,u,qs,b):
    name=str(b.get("u") or "").strip(); p=str(b.get("p") or "")
    if not UNAME_RE.match(name): return E("Pseudo : 3 à 20 caractères (lettres, chiffres, point, tiret ou _), sans espace.")
    if len(p)<8 or len(p)>72: return E("Mot de passe : au moins 8 caractères.")
    if rl_count("su:"+client_ip(h),3600)>=5: return E("Trop de comptes créés depuis cet appareil. Réessaie plus tard.")
    hp=pw_hash(p); now=int(time.time())
    with DB.lk:
        if DB.q("SELECT 1 FROM users WHERE uname_lc=?",(name.lower(),),"one"): return E("Ce pseudo est déjà pris.")
        DB.q("INSERT INTO users(uname,uname_lc,pw,created,last_login,last_seen,logins,device) VALUES(?,?,?,?,?,?,1,?)",(name,name.lower(),hp,now,now,now,device_of(h.headers.get("User-Agent"))))
        uid=DB.q("SELECT id FROM users WHERE uname_lc=?",(name.lower(),),"one")[0]
    rl_add("su:"+client_ip(h))
    return ({"ok":True,"user":me_payload({"id":uid,"name":name,"lc":name.lower()})},200,new_session(uid))
def api_login(h,u,qs,b):
    name=str(b.get("u") or "").strip(); p=str(b.get("p") or ""); lc=name.lower(); ip=client_ip(h)
    k1="lf:"+ip+":"+lc; k2="lfip:"+ip; k3="lfu:"+lc
    if rl_count(k1,900)>=5 or rl_count(k2,900)>=20 or rl_count(k3,900)>=30: return E("Trop d'essais ratés. Réessaie dans 15 minutes.")
    r=DB.q("SELECT id,uname,pw FROM users WHERE uname_lc=?",(lc,),"one") if UNAME_RE.match(name) else None
    if not pw_ok(p,r[2] if r else _DUMMY) or not r:
        rl_add(k1); rl_add(k2); rl_add(k3); return E("Pseudo ou mot de passe incorrect.")
    rl_clear(k1); now=int(time.time())
    DB.q("UPDATE users SET last_login=?,last_seen=?,logins=logins+1,device=? WHERE id=?",(now,now,device_of(h.headers.get("User-Agent")),r[0]))
    return ({"ok":True,"user":me_payload({"id":r[0],"name":r[1],"lc":lc})},200,new_session(r[0]))
def api_logout(h,u,qs,b):
    t=h._sid()
    if t: DB.q("DELETE FROM sessions WHERE token=?",(tok_h(t),))
    return ({"ok":True},200,"")
def api_me(h,u,qs,b):
    if u: settle()
    return ({"ok":True,"user":me_payload(u)},200)
def api_paris(h,u,qs,b):
    settle(); idx=nights_index()
    nights=[{"night":n["night"],"n":len(n["games"])} for n in idx]
    want=qs.get("night","")
    now=utcnow()
    sel=next((n for n in idx if n["night"]==want),None) or next((n for n in idx if any(game_open(g,now) for g in n["games"])),None) or (idx[0] if idx else None)
    return ({"ok":True,"nights":nights,"data":night_payload(sel["night"],sel["games"],u["id"]) if sel else None,"user":me_payload(u)},200)
def api_pick(h,u,qs,b):
    kind=b.get("k"); sel=str(b.get("s") or "")[:20]; add=b.get("add") is not False
    if kind not in ("buteur","vainqueur"): return E("Type de pari inconnu.")
    try: gid=int(b.get("g"))
    except Exception: return E("Match inconnu.")
    night,g=find_game(gid)
    if not g: return E("Ce match n'est plus proposé.")
    if not game_open(g,utcnow()): return E("Trop tard : le match a commencé, les paris sont fermés.")
    with DB.lk:
        if not add:
            DB.q("DELETE FROM picks WHERE user_id=? AND kind=? AND game_id=? AND sel=? AND status='attente'",(u["id"],kind,gid,sel))
        else:
            if kind=="vainqueur":
                if sel not in (g["ext"],g["dom"]): return E("Équipe inconnue.")
                pd=int(round(g.get("pd") or 50)); prob=pd if sel==g["dom"] else 100-pd
                label=(get_data_cached().get("eq",{}).get(sel) or {}).get("nom",sel); team=sel; opp=g["ext"] if sel==g["dom"] else g["dom"]
                DB.q("DELETE FROM picks WHERE user_id=? AND kind='vainqueur' AND game_id=? AND status='attente'",(u["id"],gid))
            else:
                pl=None
                for side,lst in ((g["ext"],g.get("je") or []),(g["dom"],g.get("jd") or [])):
                    for p in lst:
                        if str(p.get("id"))==sel: pl=(side,p)
                if not pl: return E("Joueur inconnu pour ce match.")
                if DB.q("SELECT 1 FROM picks WHERE user_id=? AND kind='buteur' AND game_id=? AND sel=?",(u["id"],gid,sel),"one"): pass
                elif DB.q("SELECT COUNT(*) FROM picks WHERE user_id=? AND night=? AND kind='buteur'",(u["id"],night),"one")[0]>=MAX_BUT:
                    return E("Maximum 3 buteurs par soirée : retires-en un avant d'en ajouter un autre.")
                prob=pl[1].get("but",0) or 0; label=pl[1].get("nom",""); team=pl[0]; opp=g["dom"] if pl[0]==g["ext"] else g["ext"]
            DB.q("INSERT INTO picks(user_id,night,kind,game_id,sel,label,team,opp,prob,cote,start_utc,status,points,created) VALUES(?,?,?,?,?,?,?,?,?,?,?,'attente',0,?) ON CONFLICT DO NOTHING",(u["id"],night,kind,gid,sel,label,team,opp,int(prob),cote_of(prob),g.get("utc",""),int(time.time())))
    games=next((n["games"] for n in nights_index() if n["night"]==night),[])
    return ({"ok":True,"data":night_payload(night,games,u["id"]),"user":me_payload(u)},200)
def api_mes(h,u,qs,b):
    out=[]; cur=None
    for nt,k,gid,sel,lab,team,opp,prob,c,st,pts in DB.q("SELECT night,kind,game_id,sel,label,team,opp,prob,cote,status,points FROM picks WHERE user_id=? ORDER BY night DESC,id ASC LIMIT 400",(u["id"],),"all"):
        if not cur or cur["night"]!=nt: cur={"night":nt,"pts":0,"picks":[]}; out.append(cur)
        cur["pts"]+=int(pts or 0)
        cur["picks"].append({"k":k,"l":lab,"t":team or "","o":opp or "","p":int(prob or 0),"c":float(c or 1),"st":st,"pts":int(pts or 0)})
    return ({"ok":True,"nights":out,"user":me_payload(u)},200)
def api_board(h,u,qs,b):
    settle()
    return ({"ok":True,"rows":[dict({k:x[k] for k in ("n","pts","w","t","att","rank")},me=(x["id"]==u["id"])) for x in board_rows()]},200)
def api_password(h,u,qs,b):
    old=str(b.get("old") or ""); new=str(b.get("new") or "")
    if len(new)<8 or len(new)>72: return E("Nouveau mot de passe : au moins 8 caractères.")
    r=DB.q("SELECT pw FROM users WHERE id=?",(u["id"],),"one")
    if not r or not pw_ok(old,r[0]): return E("Mot de passe actuel incorrect.")
    DB.q("UPDATE users SET pw=? WHERE id=?",(pw_hash(new),u["id"])); DB.q("DELETE FROM sessions WHERE user_id=?",(u["id"],))
    return ({"ok":True},200,new_session(u["id"]))
def api_admin(h,u,qs,b):
    now=int(time.time())
    rows=DB.q("SELECT u.id,u.uname,u.created,u.last_login,u.logins,u.last_seen,u.device,COUNT(p.id),COALESCE(SUM(p.points),0) FROM users u LEFT JOIN picks p ON p.user_id=u.id GROUP BY u.id,u.uname,u.created,u.last_login,u.logins,u.last_seen,u.device ORDER BY COALESCE(u.last_seen,0) DESC",(),"all")
    vis=DB.q("SELECT day,n FROM visits ORDER BY day DESC LIMIT 7",(),"all")
    today=datetime.now(FUSEAU).strftime("%Y-%m-%d")
    us=[{"id":r[0],"n":r[1],"cr":r[2],"ll":r[3],"lg":int(r[4] or 0),"ls":r[5],"dev":r[6] or "","np":int(r[7]),"pts":int(r[8]),"on":bool(r[5] and now-int(r[5])<300),"me":r[0]==u["id"]} for r in rows]
    return ({"ok":True,"robot":robot_mini(),"storage":{"kind":DB.kind,"persistent":DB.persistent},"visits":{"today":sum(int(n) for d,n in vis if d==today),"week":sum(int(n) for d,n in vis)},"online":sum(1 for x in us if x["on"]),"users":us},200)
def api_admin_reset(h,u,qs,b):
    try: uid=int(b.get("id"))
    except Exception: return E("Compte inconnu.")
    r=DB.q("SELECT uname FROM users WHERE id=?",(uid,),"one")
    if not r: return E("Compte inconnu.")
    tmp="".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(10))
    DB.q("UPDATE users SET pw=? WHERE id=?",(pw_hash(tmp),uid)); DB.q("DELETE FROM sessions WHERE user_id=?",(uid,))
    return ({"ok":True,"name":r[0],"tmp":tmp},200)
def api_admin_delete(h,u,qs,b):
    try: uid=int(b.get("id"))
    except Exception: return E("Compte inconnu.")
    if uid==u["id"]: return E("Tu ne peux pas supprimer ton propre compte admin.")
    with DB.lk:
        DB.q("DELETE FROM carnet WHERE user_id=?",(uid,))
        if demandes is not None: demandes.oublier_compte(uid)
        DB.q("DELETE FROM picks WHERE user_id=?",(uid,)); DB.q("DELETE FROM sessions WHERE user_id=?",(uid,)); DB.q("DELETE FROM users WHERE id=?",(uid,))
    return ({"ok":True},200)
def api_carnet(h,u,qs,b):
    if carnet is None: return ({"ok":False,"err":"Carnet indisponible."},200)
    if "b" not in b: return ({"ok":True,"b":carnet.lire(DB,u["id"])},200)
    L=b.get("b") if isinstance(b.get("b"),list) else []
    with _ca_lk: n=len(carnet.ecrire(DB,u["id"],L[:60]))
    return ({"ok":True,"n":n},200)
def _nuit_prono(lg,night):
    if lg not in LGS_H: return None
    r=DB.q("SELECT data FROM prono WHERE lg=? AND night=?",(lg,night),"one"); return _jl(r[0]) if r else None
def _res_pari(lg,night,mid,pid,k):
    """Un pari qui n'est plus dans les pronos gardes (le site a change ses choix dans la journee) : resultat lu dans le suivi."""
    if lg not in LGS_H: return None
    if lg=="tennis": return tennis_pronos.juge({"k":k,"pid":pid,"mid":mid}) if tennis is not None and str(mid).isdigit() else None
    if k=="v":
        eq=pid[3:]; r=DB.q("SELECT dom,res FROM prev WHERE lg=? AND night=? AND res IS NOT NULL AND (dom=? OR ext=?)",(lg,night,eq,eq),"one")
        return ("g" if (r[1]=="d")==(r[0]==eq) else "p") if r and r[1] in ("d","e") else None
    if lg=="nba" and nba is not None:
        if not nba_pronos.lit_k(k[1:].replace("b","p",1) if k[:2]=="db" else k) or not str(mid).isdigit(): return None
        x={"k":k,"pid":pid,"p2":pid.split("+")[:2] if "+" in pid else None}; R=nba_pronos.lus(DB,mid); r=nba_pronos.juge(x,R)
        if r is None:
            F=nba_pronos.resultat(mid)      # joueur hors du suivi : la feuille du match, s'il est termine
            if F: r=nba_pronos.juge(x,R,F)
        return r
    if k not in ("b","a","p","2","db"): return None
    R=[]
    for p_ in pid.split("+")[:2]:
        r=DB.q("SELECT g,a,jou FROM pj WHERE lg=? AND mid=? AND pid=?",(lg,mid,p_),"one"); R.append(r if r and r[2] is not None else None)
    if k=="db":          # double chance buteur : l'un des deux marque
        if any(r and int(r[2]) and int(r[0] or 0)>0 for r in R): return "g"
        return None if None in R else ("p" if any(int(r[2]) for r in R) else "r")
    r=R[0]
    return None if r is None else ("r" if not int(r[2]) else ("g" if _pr_ok(k,int(r[0] or 0),int(r[1] or 0)) else "p"))
def api_regle(h,u,qs,b):
    k=b.get("k") if isinstance(b.get("k"),list) else []
    return ({"ok":True,"r":carnet.regle(k,_nuit_prono,_pr_jambes,_res_pari) if carnet is not None else {}},200)
def api_alertes(h,u,qs,b):
    if alertes is None: return ({"ok":False,"err":"Alertes indisponibles."},200)
    if b.get("q") in ("abo","qui","rv"):
        k=("al:" if b.get("q")=="abo" else "alq:")+client_ip(h)
        if rl_count(k,3600)>=(80 if b.get("q")=="abo" else 150): return ({"ok":False,"err":"Trop de changements d'un coup. Réessaie plus tard."},200)
        rl_add(k)
    return (alertes.api(h,b),200)
def api_demande(h,u,qs,b):
    if demandes is None: return ({"ok":False,"err":"Les demandes sont indisponibles."},200)
    return (demandes.api(h,u,b),200)
def api_envoi(h,u,qs,b):
    if envoi is None: return ({"ok":False,"err":"L'envoi est indisponible."},200)
    return (envoi.api(h,b),200)
def api_direct(h,u,qs,b):
    k="dir:"+client_ip(h)
    if rl_count(k,600)>=240: return ({"ok":False},200)      # une page demande toutes les 15 secondes : 40 fois en 10 minutes
    rl_add(k); return (arret.direct(b),200)
def api_question(h,u,qs,b):
    if reponses is None: return ({"ok":False,"err":"La recherche est indisponible."},200)
    return (reponses.api(h,b),200)
API={("POST","/api/question"):(api_question,0),("POST","/api/direct"):(api_direct,0),("POST","/api/envoi"):(api_envoi,0),("POST","/api/alertes"):(api_alertes,0),("POST","/api/demande"):(api_demande,0),("GET","/api/carnet"):(api_carnet,1),("POST","/api/carnet"):(api_carnet,1),("POST","/api/regle"):(api_regle,0),
     ("POST","/api/signup"):(api_signup,0),("POST","/api/login"):(api_login,0),("POST","/api/logout"):(api_logout,0),("GET","/api/me"):(api_me,0),
     ("GET","/api/paris"):(api_paris,1),("POST","/api/pick"):(api_pick,1),("GET","/api/mes"):(api_mes,1),("GET","/api/board"):(api_board,1),("POST","/api/password"):(api_password,1),
     ("GET","/api/admin"):(api_admin,2),("POST","/api/admin/reset"):(api_admin_reset,2),("POST","/api/admin/delete"):(api_admin_delete,2)}

if liiga is not None:
    liiga.init(req=reseau, FUSEAU=FUSEAU, JOURS=JOURS, analyse=lambda *a_,**k_: analyse_match(*a_,lg="liiga",**k_))
if magnus is not None:
    magnus.init(req=reseau, FUSEAU=FUSEAU, JOURS=JOURS, kv_get=_kv_get, kv_set=_kv_set, analyse=lambda *a_,**k_: analyse_match(*a_,lg="magnus",**k_))

# ===================== NBA =====================
def _nba_analyse(m,ex,eq,E,bl): return nba_match.analyse(E,m,ex,eq,bl,nba.NUM,{c:nba.effectif(c,attendre=False) for c in (m["dom"],m["ext"])})
def _nba_evenement(h,garde):
    if menage is not None: return menage.evenement(h,garde)
    evs=((_ub_state(h) or {}).get("EventsDetail") or {}).get("events") or []; return evs[0] if evs else None
if nba is not None:
    nba.init(req=reseau,FUSEAU=FUSEAU,JOURS=JOURS,kv_get=_kv_get,kv_set=_kv_set,memoire=nba_memoire.pour,analyse=_nba_analyse,tetes=lambda E: nba_match.tetes(E,nba.NUM,nba.PHOTO) if E else {},lois=nba_match.lois)
    nba_memoire.init(kv_get=_kv_get,kv_set=_kv_set,apres=nba.perime)
    nba_pronos.init(norm=_ub_norm,evenement=_nba_evenement,ub_get=_ub_get,ub_dt=_ub_dt,ub_pause=UB_PAUSE,ub_on=UB_ON,rendre=menage.rendre if menage is not None else None,FUSEAU=FUSEAU,gamma=PR_GAMMA,cote=pr_cote,evmin=PR_EVMIN,choisir=_pr_choisir,
                    avantage=_pr_avantage,groupes=PR_GROUPE,mesure=_pep_mesure,tranche=_nc_tranche,preuve=nc_preuve,vc=NC_V,tickets=tickets,leg=_pr_leg)
# ===================== TENNIS =====================
if tennis is not None:
    tennis.init(req=reseau,FUSEAU=FUSEAU,JOURS=JOURS,kv_get=_kv_get,kv_set=_kv_set,analyse=tennis_match.analyse,chances=tennis_match.chances)
    tennis_memoire.init(kv_get=_kv_get,kv_set=_kv_set,apres=tennis.perime)
    tennis_pronos.init(norm=_ub_norm,evenement=_nba_evenement,ub_get=_ub_get,ub_dt=_ub_dt,ub_pause=UB_PAUSE,ub_on=UB_ON,rendre=menage.rendre if menage is not None else None,FUSEAU=FUSEAU,gamma=PR_GAMMA,cote=pr_cote,evmin=PR_EVMIN,
                       avantage=_pr_avantage,groupes=PR_GROUPE,mesure=_pep_mesure,tranche=_nc_tranche,vc=NC_V,leg=_pr_leg)

# ===================== DIAGNOSTIC BLESSES ET COMPOSITIONS =====================
# Sert a preparer l'etape suivante : on regarde ce que chaque source publie vraiment.
ESPN_UA={"User-Agent":"Mozilla/5.0 (compatible; hockey-analyzer/1.0)","Accept":"application/json"}
def _pu(nom,url,params=None,headers=None,essai=False):
    t=time.time(); st={"nom":nom,"url":url.split("//",1)[-1][:110]+(("?"+urllib.parse.urlencode(params)) if params else "")}
    if essai: st["essai"]=True
    try:
        r=reseau.get(url,params=params,headers=headers or ESPN_UA,timeout=25)
        st["http"]=getattr(r,"status_code",0); st["ms"]=int((time.time()-t)*1000)
        st["ko"]=len(getattr(r,"content",b"") or (getattr(r,"text","") or "").encode())//1024
        try: j=r.json()
        except Exception:
            st["ok"]=False; st["texte"]=(getattr(r,"text","") or "")[:200]; return st,None
        st["ok"]=(st["http"]==200 and j is not None); return st,j
    except Exception as e:
        st["ok"]=False; st["ms"]=int((time.time()-t)*1000); st["erreur"]=(type(e).__name__+": "+str(e))[:200]; return st,None
def compos_diag():
    rep={"etapes":[],"resume":{}}; R=rep["resume"]
    def add(st,j,n=900):
        first=j
        if isinstance(j,list): st["n"]=len(j); first=j[0] if j else None
        elif isinstance(j,dict): st["cles"]=list(j.keys())[:30]
        st["forme"]=khl_shape(first) if first is not None else None
        st["exemple"]=json.dumps(first,ensure_ascii=False,default=str)[:n] if first is not None else None
        rep["etapes"].append(st); return j
    # ---------- NHL : blesses (ESPN) ----------
    st,j=_pu("NHL blesses (ESPN, toute la ligue)","https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/injuries"); inj=add(st,j,1500)
    try:
        eqs=(inj or {}).get("injuries") or []
        tot=0; ex=[]
        for e in eqs:
            L=e.get("injuries") or []
            tot+=len(L)
            for x in L[:2]:
                a=x.get("athlete") or {}
                ex.append({"equipe":e.get("displayName") or (e.get("team") or {}).get("abbreviation"),"joueur":a.get("displayName"),
                           "poste":(a.get("position") or {}).get("abbreviation") if isinstance(a.get("position"),dict) else a.get("position"),
                           "statut":x.get("status"),"type":(x.get("type") or {}).get("description") if isinstance(x.get("type"),dict) else x.get("type"),
                           "detail":(x.get("details") or {}) if isinstance(x.get("details"),dict) else x.get("details"),
                           "commentaire":(x.get("shortComment") or x.get("longComment") or "")[:160],"date":x.get("date")})
        R["nhl_blesses"]={"equipes":len(eqs),"total":tot,"exemples":ex[:6]}
    except Exception as e: R["nhl_blesses"]={"erreur":str(e)[:150]}
    # ---------- NHL : feuille officielle et duel de gardiens ----------
    ids=[]
    try:
        d=get_data_cached() or {}
        ids=[(a.get("id"),"aujourd'hui "+str(a.get("ext"))+"@"+str(a.get("dom"))) for a in (d.get("an") or []) if a.get("id")]
    except Exception: pass
    try:
        hier=(datetime.now(ET).date()-timedelta(days=1)).isoformat()
        gs=getj(NHL+"/score/"+hier).get("games") or []
        if gs: ids.append((gs[0].get("id"),"hier (termine)"))
    except Exception as e: R["nhl_hier"]=str(e)[:120]
    R["nhl_matchs_testes"]=[x[1] for x in ids[:2]]
    for gid,lab in ids[:2]:
        st,j=_pu("NHL feuille de match ("+lab+")",NHL+"/gamecenter/"+str(gid)+"/play-by-play",headers=UA); pbp=add(st,j,300)
        if isinstance(pbp,dict):
            rs=pbp.get("rosterSpots") or []
            R.setdefault("nhl_feuille",[]).append({"match":lab,"etat":pbp.get("gameState"),"joueurs_inscrits":len(rs),
                "exemple":{k:v for k,v in (rs[0] if rs else {}).items() if k in ("playerId","teamId","sweaterNumber","positionCode","firstName","lastName","headshot")}})
        st,j=_pu("NHL avant-match ("+lab+")",NHL+"/gamecenter/"+str(gid)+"/landing",headers=UA); ld=add(st,j,300)
        if isinstance(ld,dict):
            mu=ld.get("matchup") or {}
            gc=mu.get("goalieComparison") or {}
            R.setdefault("nhl_avant_match",[]).append({"match":lab,"cles_matchup":list(mu.keys())[:20],
                "gardiens_dom":[(g.get("name") or {}).get("default") if isinstance(g.get("name"),dict) else g.get("name") for g in ((gc.get("homeTeam") or {}).get("leaders") or [])][:3],
                "cles_gardiens":list(gc.keys())[:10]})
        st,j=_pu("NHL colonne laterale ("+lab+")",NHL+"/gamecenter/"+str(gid)+"/right-rail",headers=UA,essai=True); add(st,j,300)
    # ---------- KHL : composition d'un match ----------
    try:
        kc=k_cached()
        K_=(kc or {}).get("K") or {}
        kid=None; klab=""
        for a in K_.get("an") or []:
            if a.get("id"): kid=a["id"]; klab=str(a.get("ext"))+"@"+str(a.get("dom")); break
        if kid:
            st,j=khl_probe("KHL feuille de match ("+klab+")","/event_v2.json",{"id":kid,"locale":"en"}); kd=add(st,khl_unwrap(j) if j is not None else None,400)
            if isinstance(kd,dict):
                ta=kd.get("team_a") or {}
                R["khl"]={"match":klab,"etat":kd.get("game_state_key"),"cles_equipe":list(ta.keys())[:40],
                          "start_fives":json.dumps(ta.get("start_fives"),ensure_ascii=False,default=str)[:500],
                          "joueurs":len(ta.get("players") or []),
                          "exemple_joueur":json.dumps((ta.get("players") or [None])[0],ensure_ascii=False,default=str)[:400]}
    except Exception as e: R["khl"]={"erreur":str(e)[:150]}
    # ---------- Liiga : composition avant le match et blesses ----------
    try:
        if liiga is not None:
            lc=liiga.cached() or {}
            nxt=None
            for a in lc.get("an") or []:
                if a.get("id"): nxt=(a["id"],"aujourd'hui "+str(a.get("ext"))+"@"+str(a.get("dom")))
            for d_ in lc.get("av") or []:
                for a in d_.get("games") or []:
                    if a.get("id") and not nxt: nxt=(a["id"],"a venir "+str(a.get("ext"))+"@"+str(a.get("dom")))
            S_=lc.get("S") or liiga.saison()
            if nxt:
                st,j=_pu("Liiga feuille ("+nxt[1]+")",liiga.API+"/games/"+str(S_)+"/"+str(nxt[0]),headers=liiga.UA); ld=add(st,j,300)
                if isinstance(ld,dict):
                    hp=ld.get("homeTeamPlayers") or []
                    R["liiga_compo"]={"match":nxt[1],"commence":(ld.get("game") or {}).get("started"),"joueurs_listes":len(hp)+len(ld.get("awayTeamPlayers") or []),
                        "lignes":sorted(set(str(p.get("line")) for p in hp if isinstance(p,dict)))[:10],
                        "blesses_dans_la_feuille":sum(1 for p in hp if isinstance(p,dict) and p.get("injured")),
                        "exemple":{k:v for k,v in (hp[0] if hp else {}).items() if k in ("firstName","lastName","line","role","roleCode","jersey","injured","suspended","removed","captain")}}
            ps=liiga.stats_joueurs(S_)
            R["liiga_blesses_saison"]={"joueurs":len(ps),"blesses":sum(1 for p in ps if p.get("injured")),
                "exemples":[(p.get("firstName") or "")+" "+(p.get("lastName") or "")+" ("+str(p.get("teamShortName"))+")" for p in ps if p.get("injured")][:8]}
    except Exception as e: R["liiga"]={"erreur":str(e)[:150]}
    rep["ok"]=sum(1 for e in rep["etapes"] if e.get("ok") and not e.get("essai"))
    rep["total"]=sum(1 for e in rep["etapes"] if not e.get("essai"))
    return rep
_cd={"t":0.0,"d":None}; _lk_cd=threading.Lock()
# ===================== NHL : controle des types de match reellement recus =====================
GT_NOM={1:"Pré-saison",2:"Saison régulière",3:"Séries"}
DB_CAUSES=(("exceeded the","limite du plan gratuit de Neon atteinte (quota dépassé) : attendre la remise à zéro du mois ou changer de projet"),
           ("quota","limite du plan gratuit de Neon atteinte (quota dépassé) : attendre la remise à zéro du mois ou changer de projet"),
           ("no module named","module psycopg2 absent : requirements.txt doit contenir psycopg2-binary"),
           ("modulenotfound","module psycopg2 absent : requirements.txt doit contenir psycopg2-binary"),
           ("import of psycopg2","module psycopg2 absent : requirements.txt doit contenir psycopg2-binary"),
           ("could not translate host name","adresse de la base introuvable : base Postgres supprimée ou expirée ?"),
           ("name or service not known","adresse de la base introuvable : base Postgres supprimée ou expirée ?"),
           ("nodename nor servname","adresse de la base introuvable : base Postgres supprimée ou expirée ?"),
           ("password authentication failed","mot de passe refusé : DATABASE_URL n'est plus à jour"),
           ("no pg_hba.conf entry","connexion refusée par la base"),
           ("does not exist","base ou utilisateur introuvable : DATABASE_URL n'est plus à jour"),
           ("timeout","la base ne répond pas (délai dépassé)"),
           ("timed out","la base ne répond pas (délai dépassé)"),
           ("connection refused","connexion refusée : base Postgres arrêtée ou suspendue ?"),
           ("suspend","base Postgres suspendue"),
           ("expire","base Postgres expirée"),
           ("too many connections","trop de connexions ouvertes sur la base"),
           ("ssl","connexion sécurisée refusée"),
           ("invalid dsn","DATABASE_URL mal écrite"),
           ("missing \"=\"","DATABASE_URL mal écrite"))
def db_etat():
    """Pour le diag : quelle base, conservee ou pas, et si elle repond. Jamais l'adresse ni le mot de passe (seulement une cause en clair)."""
    nat=DB.kind+(" (conservée)" if DB.persistent else " (TEMPORAIRE : tout est effacé à chaque mise en ligne)")+(" · DATABASE_URL présente" if DB_URL else " · DATABASE_URL absente")
    if DB.eco is not None:
        try:
            import econome
            nat+=" · "+econome.texte("hockey")
        except Exception: pass
    try:
        n_=DB.q("SELECT COUNT(*),SUM(CASE WHEN jou IS NOT NULL THEN 1 ELSE 0 END),MIN(night),MAX(night) FROM pj",(),"one") or (0,0,None,None)
        np_=(DB.q("SELECT COUNT(*) FROM prono WHERE regle=1",(),"one") or (0,))[0]
        nv_=(DB.q("SELECT COUNT(*) FROM prev WHERE res IS NOT NULL",(),"one") or (0,))[0]
    except Exception as e:
        brut=((DB.err or "")+" "+type(e).__name__+" "+str(e)).lower()
        cause=next((m for k,m in DB_CAUSES if k in brut),"autre erreur")
        return "KO : la base ne répond pas · cause probable : "+cause+" ("+type(e).__name__+") · "+nat
    def jj(d): return (d[8:10]+"/"+d[5:7]+"/"+d[:4]) if d and len(d)>=10 else "?"
    t_=nat+" · répond ✓ · suivi des joueurs : %d ligne(s), dont %d avec résultat"%(int(n_[0] or 0),int(n_[1] or 0))
    if n_[2]: t_+=", du "+jj(n_[2])+" au "+jj(n_[3])
    return t_+" · pronos réglés : %d soirée(s) · matchs suivis (vainqueur) : %d"%(int(np_ or 0),int(nv_ or 0))
def nhl_diag():
    rep={"etapes":[],"resume":{},"lignes":[]}; R=rep["resume"]
    try: rep["lignes"].append(("Base de données",db_etat()))
    except Exception as e: rep["lignes"].append(("Base de données","vérification KO : "+type(e).__name__))
    if menage is not None: rep["lignes"].append(("Mémoire du serveur",menage.texte()))
    def add(st,j,n=600):
        st["cles"]=list(j.keys())[:25] if isinstance(j,dict) else None
        rep["etapes"].append(st); return j
    def cpt(L):
        c={}
        for g in L:
            if not isinstance(g,dict): continue
            k="%s (%s)"%(GT_NOM.get(gtype(g),"Match spécial"),g.get("gameType",g.get("gameTypeId","absent")))
            c[k]=c.get(k,0)+1
        return c
    def txt(L):
        c={}
        for g in L:
            if not isinstance(g,dict): continue
            k={1:"pré-saison",2:"saison",3:"séries"}.get(gtype(g),"spécial"); c[k]=c.get(k,0)+1
        return " · ".join("%d %s"%(c[k],k) for k in ("saison","séries","pré-saison","spécial") if k in c) or "aucun"
    def court(g):
        a=g.get("awayTeam") or {}; h=g.get("homeTeam") or {}
        x={"date":str(g.get("gameDate") or g.get("startTimeUTC") or "")[:10],"match":pname(a.get("abbrev"))+" @ "+pname(h.get("abbrev")),
           "gameType":g.get("gameType",g.get("gameTypeId")),"affiche":gt_info(g).get("gtl","(rien : saison régulière)")}
        gi=gt_info(g)
        if gi.get("gts"): x["serie"]=gi["gts"]
        if isinstance(g.get("seriesStatus"),dict): x["seriesStatus"]={k:v for k,v in g["seriesStatus"].items() if k in ("round","seriesAbbrev","gameNumberOfSeries","topSeedTeamAbbrev","topSeedWins","bottomSeedTeamAbbrev","bottomSeedWins","neededToWin")}
        return x
    st,j=_pu("Calendrier de la semaine (schedule/now)",NHL+"/schedule/now",headers=UA); sc=add(st,j)
    sem=[g for d in ((sc or {}).get("gameWeek") or []) if isinstance(d,dict) for g in (d.get("games") or [])]
    R["semaine"]=cpt(sem); rep["lignes"].append(("Matchs de la semaine",txt(sem)))
    st,j=_pu("Scores du jour (score/now)",NHL+"/score/now",headers=UA); sn=add(st,j)
    jr=[g for g in ((sn or {}).get("games") or []) if isinstance(g,dict)]
    R["aujourdhui"]=cpt(jr); R["aujourdhui_affiche"]=[court(g) for g in jr[:16]]
    rep["lignes"].append(("Matchs du jour",txt(jr)))
    eq=None
    for g in sem+jr:
        eq=pname((g.get("homeTeam") or {}).get("abbrev"))
        if eq: break
    eq=eq or "MTL"
    st,j=_pu("Calendrier complet d'une équipe ("+eq+")",NHL+"/club-schedule-season/"+eq+"/now",headers=UA); cs=add(st,j)
    sa=[g for g in ((cs or {}).get("games") or []) if isinstance(g,dict)]
    R["equipe"]=eq; R["saison_equipe"]=cpt(sa)
    rep["lignes"].append(("Saison de "+eq,txt(sa)))
    autres=[g for g in sa+sem+jr if gtype(g)!=2]
    vus=set(); ex=[]
    for g in autres:
        k=g.get("id") or id(g)
        if k in vus: continue
        vus.add(k); ex.append(court(g))
        if len(ex)>=8: break
    R["exemples_hors_saison_reguliere"]=ex
    st,j=_pu("Stats d'équipe ("+eq+", club-stats/now)",NHL+"/club-stats/"+eq+"/now",headers=UA,essai=True); cst=add(st,j)
    if isinstance(cst,dict):
        R["club_stats_gameType"]=cst.get("gameType")
        gc=cst.get("gameType")
        rep["lignes"].append(("Stats d'équipe reçues",("%s (%s)"%(GT_NOM.get(gc,"Match spécial"),gc) if gc is not None else "type non précisé")+(" → le site reprend celles de la saison régulière" if gc==3 else "")))
        sk0=[x for x in (cst.get("skaters") or []) if isinstance(x,dict)]
        CH=[("tirs","shots"),("buts en supériorité","powerPlayGoals"),("temps de jeu","avgTimeOnIcePerGame")]
        vus_=[lab for lab,k in CH if any(x.get(k) is not None for x in sk0)]; manq_=[lab for lab,k in CH if lab not in vus_]
        rep["lignes"].append(("% final : données joueurs",("lues : "+", ".join(vus_) if vus_ else "aucune")+(" · absentes : "+", ".join(manq_)+" (simplement ignorées)" if manq_ else "")))
        gk0=[x for x in (cst.get("goalies") or []) if isinstance(x,dict)]
        CHg=[("titularisations","gamesStarted"),("tirs reçus","shotsAgainst"),("arrêts","saves")]
        vg_=[lab for lab,k in CHg if any(x.get(k) is not None for x in gk0)]; mg_=[lab for lab,k in CHg if lab not in vg_]
        rep["lignes"].append(("% final : gardiens",("%d gardien(s) · lus : "%len(gk0)+", ".join(vg_) if vg_ else "aucune donnée gardien")+(" · absents : "+", ".join(mg_)+" (estimés)" if mg_ else "")))
    try:
        st,j=_pu("Supériorité numérique (stats NHL)",NHLS+"?cayenneExp=seasonId="+_saison_nhl()+"%20and%20gameTypeId=2",headers=UA,essai=True); add(st,j)
        STq=st_equipes((get_data_cached() or {}).get("eq") or {})
        rep["lignes"].append(("% final : supériorité numérique",(("%d équipes lues"%len(STq))+((" · source : "+_st["via"]+" (refusé avant : "+" | ".join(_st.get("msg") or [])+")") if _st.get("via") and _st.get("msg") else "")) if STq else ("indisponible — "+(_st["err"] or "pas encore essayé")+" — ce réglage est simplement ignoré")))
        rep["lignes"].append(("% final : forme des joueurs","%d joueurs lus · %d en attente · %d échec(s)"%(sum(1 for v in list(_fo.values()) if v[1] is not None),len(_foq),_fo_st["ko"])))
        blz=_blesses_nhl()
        rep["lignes"].append(("% final : blessés",("%d joueurs dans la liste"%sum(len(v) for v in blz.values())) if blz else "liste pas encore lue (nouvel essai automatique)"))
        try:
            if nhl_match is None: rep["lignes"].append(("Nouveau calcul NHL","absent : ajoute nhl_calcul.py, nhl_memoire.py, nhl_match.py et nhl_depart.json à côté de serveur.py (l'ancien calcul est utilisé)"))
            else:
                z_=nhl_memoire.etat() if nc_ok() else {"ok":False,"erreur":nhl_memoire.M.get("err")}; an_=(get_data_cached() or {}).get("an") or []; R["calcul"]=z_
                rep["lignes"].append(("Nouveau calcul NHL",("actif : %s matchs étudiés, à jour jusqu'au %s · %d joueurs connus · matchs du soir calculés avec lui : %d sur %d%s%s%s"%(_mille(z_["matchs"]),z_["jusqu_au"],z_["joueurs"],sum(1 for a in an_ if a.get("nc")),len(an_),
                    " · compositions officielles lues : %d"%sum(1 for v in _nc_t["co"].values() if v[1]) if _nc_t["co"] else ""," · "+z_["attend"] if z_.get("attend") else ""," · dernière erreur : "+z_["erreur"] if z_.get("erreur") else "")) if z_.get("ok") else "en panne ("+str(z_.get("erreur"))+") : l'ancien calcul est utilisé"))
        except Exception as e: rep["lignes"].append(("Nouveau calcul NHL",("vérification KO : "+type(e).__name__+" "+str(e))[:160]))
        if magnus is not None: R["magnus"]=magnus.etat(); rep["lignes"].append(("Ligue Magnus : feuilles de match","%(feuilles)d lues, %(joueurs)d joueurs, %(manquantes)d à lire"%R["magnus"]+(" · "+R["magnus"]["note"] if R["magnus"]["note"] else "")+(" · dernière erreur : "+R["magnus"]["err"] if R["magnus"]["err"] else "")))
        for lg_,nom_ in (("khl","KHL"),("liiga","Liiga"),("magnus","Ligue Magnus")):
            try:
                if kl_memoire is None: rep["lignes"].append(("Nouveau calcul "+nom_,"absent : ajoute kl_calcul.py, kl_memoire.py, kl_match.py et kl_depart.json à côté de serveur.py (l'ancien calcul est utilisé)")); continue
                ok_=kl_ok(lg_); z_=kl_memoire.etat(lg_); D_=((_kc.get("d") or {}).get("K") if lg_=="khl" else (_mod(lg_)._lc.get("d") if _mod(lg_) is not None else None)) or {}; an_=list(D_.get("an") or [])+[g_ for d_ in D_.get("av") or [] for g_ in d_["games"]]; R["calcul_"+lg_]=z_
                rep["lignes"].append(("Nouveau calcul "+nom_,("actif : %s matchs étudiés, à jour jusqu'au %s · %d joueurs connus · matchs calculés avec lui : %d sur %d%s%s"%(_mille(z_["matchs"]),z_["jusqu_au"],z_["joueurs"],sum(1 for a in an_ if a.get("nc")),len(an_)," · "+z_["attend"] if z_.get("attend") else ""," · dernière erreur : "+z_["erreur"] if z_.get("erreur") else "")) if ok_ else "en panne ("+str(z_.get("erreur"))+") : l'ancien calcul est utilisé"))
            except Exception as e: rep["lignes"].append(("Nouveau calcul "+nom_,("vérification KO : "+type(e).__name__+" "+str(e))[:160]))
        try:
            if nba is None: rep["lignes"].append(("NBA","absente : ajoute nba.py, nba_calcul.py, nba_memoire.py, nba_match.py, nba_pronos.py et nba_depart.json à côté de serveur.py"))
            else:
                ok_=nba_ok(); z_=nba_memoire.etat(); D_=nba._lc.get("d") or {}; an_=list(D_.get("an") or [])+[g_ for d_ in D_.get("av") or [] for g_ in d_["games"]]; R["calcul_nba"]=z_; U_=nba_pronos.U
                rep["lignes"].append(("NBA",("active : %s matchs étudiés, à jour jusqu'au %s · matchs calculés : %d sur %d · effectifs lus : %d sur 30 · Unibet : %s%s"%(_mille(z_["nb"]),z_["date"],sum(1 for a in an_ if a.get("nc")),len(an_),len(nba._ro),("%d matchs, %d paris lus"%(U_["ne"],U_["np"]) if U_["ok"] else "en attente" if U_["ok"] is None else "en panne ("+str(U_["err"])+")") if UB_ON else "coupé"," · "+z_["note"] if z_.get("note") else "")) if ok_ else "en panne ("+str(z_.get("err"))+")"))
                if nba._lc.get("err"): rep["lignes"].append(("NBA : dernière erreur de lecture",nba._lc["err"]))
        except Exception as e: rep["lignes"].append(("NBA",("vérification KO : "+type(e).__name__+" "+str(e))[:160]))
        try:
            if tennis is None: rep["lignes"].append(("Tennis","absent : ajoute les fichiers tennis*.py et tennis*.json à côté de serveur.py"))
            else:
                ok_=ten_ok(); z_=tennis.etat() if ok_ else {}; R["calcul_tennis"]=z_; U_=tennis_pronos.U
                rep["lignes"].append(("Tennis",("actif : %s matchs étudiés, %s joueurs, à jour jusqu'au %s · journée du %s : %d match(s), puis %d · classements ATP du %s et WTA du %s · Unibet : %s%s"%(_mille(z_["nb"]),_mille(z_["joueurs"]),z_["date"],z_.get("night") or "?",z_["an"],z_["av"],z_["cl"]["m"][0],z_["cl"]["w"][0],("%d matchs, %d paris lus"%(U_["ne"],U_["np"]) if U_["ok"] else "en attente" if U_["ok"] is None else "en panne ("+str(U_["err"])+")") if UB_ON else "coupé"," · "+z_["note"] if z_.get("note") else "")) if ok_ else "en panne ("+str(tennis_memoire.M["err"])+")"))
                for q_ in ("err2","clerr"):
                    if z_.get(q_): rep["lignes"].append(("Tennis : dernière erreur de lecture",z_[q_]))
        except Exception as e: rep["lignes"].append(("Tennis",("vérification KO : "+type(e).__name__+" "+str(e))[:160]))
        AUq=fin_auto() or {}; nA=AUq.get("n",0)
        dev=max([abs(x-1) for L_ in (AUq.get("A") or []) for x in L_] or [0])
        rep["lignes"].append(("% final : correction automatique",("%d cas suivis"%nA)+(" · en apprentissage (pas encore de correction)" if dev<0.03 else " · active (jusqu'à %d %% de correction)"%int(round(dev*100)))))
    except Exception as e:
        rep["lignes"].append(("% final",("vérification KO : "+type(e).__name__+" "+str(e))[:160]))
    try:      # face-a-face : journal d'une saison passee + calendrier de cette saison (scores)
        cur_=_saison_nhl(); prv=str(int(cur_[:4])-1)+cur_[:4]
        pid_=None
        for x in ((cst or {}).get("skaters") or []) if isinstance(cst,dict) else []:
            if isinstance(x,dict) and x.get("playerId"): pid_=str(x.get("playerId")); break
        if pid_:
            st,j=_pu("Face-à-face : journal d'une saison passée (joueur "+pid_+", "+prv+")",NHL+"/player/"+pid_+"/game-log/"+prv+"/2",headers=UA,essai=True); gl_=add(st,j,300)
            L_=[x for x in ((gl_ or {}).get("gameLog") or []) if isinstance(x,dict)] if isinstance(gl_,dict) else []
            st,j=_pu("Face-à-face : calendrier d'une saison passée ("+eq+", "+prv+")",NHL+"/club-schedule-season/"+eq+"/"+prv,headers=UA,essai=True); cp_=add(st,j,300)
            G_=[g for g in ((cp_ or {}).get("games") or []) if isinstance(g,dict) and (g.get("homeTeam") or {}).get("score") is not None] if isinstance(cp_,dict) else []
            rep["lignes"].append(("Face-à-face (anciens matchs)",("%d matchs lus en %s-%s"%(len(L_),prv[:4],prv[4:]))+(" (adversaire ✓"+(", numéro ✓" if any(x.get("gameId") for x in L_) else ", numéro absent → date")+")" if any(x.get("opponentAbbrev") for x in L_) else (" (adversaire absent !)" if L_ else ""))+" · scores : %d matchs de %s"%(len(G_),eq)))
        else:
            rep["lignes"].append(("Face-à-face (anciens matchs)","pas de joueur pour tester"))
    except Exception as e:
        rep["lignes"].append(("Face-à-face (anciens matchs)",("vérification KO : "+type(e).__name__+" "+str(e))[:160]))
    try:      # pronostics du site : ce soir, regularite des joueurs, bilan
        pr_=_prx["nhl"].get("d") or {}; B_=_prb["nhl"].get("d") or {}
        npk=sum(len(x.get("p") or []) for x in pr_.get("sec") or [])
        ngc=sum(len(x.get("p") or []) for x in pr_.get("sec") or [] if x.get("g")=="cotes")
        cc=tickets.ligne(pr_)
        rep["lignes"].append(("Pronostics du site",(("ce soir : %d pronos (dont %d grosses cotes en simple) · %s%s%s"%(npk,ngc,cc," · figés" if pr_.get("fige") else "",
                                  (" · nuit du %s/%s"%(str(pr_.get("night"))[8:10],str(pr_.get("night"))[5:7])) if NIGHT_RE.match(str(pr_.get("night") or "")) else "")) if pr_ else "pas encore calculés (ouvre l'onglet Pronostics)")+
                              " · régularité des joueurs : %d lue(s), %d ratée(s), %d en attente"%(_prg_st["ok"],_prg_st["ko"],len(_prg_q))+" · bilan : %d soirée(s)"%int(B_.get("nuits") or 0)))
    except Exception as e:
        rep["lignes"].append(("Pronostics du site",("vérification KO : "+type(e).__name__+" "+str(e))[:160]))
    try:      # series face-a-face (la « flamme ») : joueurs en serie ce soir, lecture des saisons passees
        pr_=_prx["nhl"].get("d") or {}
        nfl=sum(len(s.get("p") or []) for s in pr_.get("sec") or [] if s.get("k")=="serie")
        rep["lignes"].append(("Séries face-à-face",("ce soir : %d joueur(s) en série vu(s), dont %d proposé(s) seulement grâce à leur série · %d dans la section 🔥"%(tuple(_h2_st["lg"].get("nhl") or (0,0))+(nfl,)) if pr_ else "pronos pas encore calculés")+
                              " · saisons passées : %d joueur(s) lu(s), %d raté(s), %d en attente, %d lecture(s) NHL · %d en mémoire"%(_h2_st["ok"],_h2_st["ko"],len(_h2_q),_h2_st["req"],sum(1 for v in list(_h2p.values()) if v[2] is not None))))
    except Exception as e:
        rep["lignes"].append(("Séries face-à-face",("vérification KO : "+type(e).__name__+" "+str(e))[:160]))
    try:      # variantes : double chance buteur, victoire d'une equipe, point d'un joueur (3 ligues)
        z_=[]
        for lg_ in PR_LGS:
            pr_=_prx[lg_].get("d") or {}; B_=_prb[lg_].get("d") or {}
            V_=[x for s in pr_.get("sec") or [] if s.get("k")=="var" for x in s.get("p") or []]
            if not pr_: z_.append("%s : pas encore calculés"%lg_.upper()); continue
            if not any(s.get("k")=="var" for s in pr_.get("sec") or []): z_.append("%s : pronos figés avant la mise à jour"%lg_.upper()); continue
            vk_=B_.get("vk") or {}
            z_.append("%s : %d double chance buteur, %d victoire(s)%s, %d point(s)"%(lg_.upper(),sum(1 for x in V_ if x.get("k")=="db"),sum(1 for x in V_ if x.get("k")=="v"),
                      (" (%d cote(s) Unibet)"%sum(1 for x in V_ if x.get("k")=="v" and x.get("ub"))) if lg_=="nhl" else "",sum(1 for x in V_ if x.get("k")=="p"))+
                      ((" · bilan "+", ".join("%s %d/%d"%({"db":"double chance","v":"victoires","p":"points"}.get(k,k),o["g"],o["n"]) for k,o in sorted(vk_.items()) if o.get("n"))) if any(o.get("n") for o in vk_.values()) else ""))
        rep["lignes"].append(("Variantes"," · ".join(z_)))
    except Exception as e:
        rep["lignes"].append(("Variantes",("vérification KO : "+type(e).__name__+" "+str(e))[:160]))
    try:      # pepites dans les pronos : la case 💎 et les tickets avec pepite (3 ligues)
        z_=[]
        for lg_ in PR_LGS:
            pr_=_prx[lg_].get("d") or {}; B_=_prb[lg_].get("d") or {}
            if not pr_: z_.append("%s : pas encore calculés"%lg_.upper()); continue
            if "pps" not in pr_: z_.append("%s : pronos figés avant la mise à jour"%lg_.upper()); continue
            st_=list(pr_.get("pps") or [0,0,0])+[0,0,0]
            npc=sum(len(s.get("p") or []) for s in pr_.get("sec") or [] if s.get("k")=="pep"); ntp=sum(1 for _ck,c in _pr_tks(pr_) if any(x.get("pep") for x in c.get("legs") or []))
            bs_=(B_.get("sec") or {}).get("pep") or {}; bt_=B_.get("tpp") or {}
            z_.append("%s : %d pépite(s) repérée(s), %d pari(s) possible(s)%s · %d dans la case 💎 · %d ticket(s) avec pépite"%(lg_.upper(),st_[0],st_[1],(" (%d cote(s) Unibet)"%st_[2]) if lg_=="nhl" else "",npc,ntp)+
                      ((" · bilan : case %d/%d, tickets %d/%d"%(bs_.get("g",0),bs_.get("n",0),bt_.get("g",0),bt_.get("n",0))) if (bs_.get("n") or bt_.get("n")) else ""))
        rep["lignes"].append(("Pépites (pronos)"," · ".join(z_)))
    except Exception as e:
        rep["lignes"].append(("Pépites (pronos)",("vérification KO : "+type(e).__name__+" "+str(e))[:160]))
    try:      # pronostics : ce que les resultats reels ont appris (3 ligues)
        z_=[]
        for lg_ in PR_LGS:
            c_=_rr.get(lg_)
            if not c_: z_.append("%s : pas encore calculé"%lg_.upper()); continue
            M_=c_[1]; T_=(M_.get("t") or {}).get("p") or {}
            pl_=(T_.get("plus") or [{}])[0]; mo_=(T_.get("moins") or [{}])[0]
            z_.append("%s : %d cas"%(lg_.upper(),int(M_.get("n") or 0))+(" (1 point ou + : %d joueurs qui surprennent"%len(T_.get("surp") or [])+
                      ((", passe plus : %s %+d %%"%(pl_["lab"],int(round((pl_["m"]-1)*100)))) if pl_ else "")+((", passe moins : %s %+d %%"%(mo_["lab"],int(round((mo_["m"]-1)*100)))) if mo_ else "")+")" if T_ else ""))
        rep["lignes"].append(("Pronos : résultats réels"," · ".join(z_)))
    except Exception as e:
        rep["lignes"].append(("Pronos : résultats réels",("vérification KO : "+type(e).__name__+" "+str(e))[:160]))
    for lg_,nom_ in (("khl","KHL"),("liiga","Liiga"))+((("magnus","Ligue Magnus"),) if magnus is not None else ())+((("nba","NBA"),) if nba is not None else ())+((("tennis","Tennis"),) if tennis is not None else ()):      # KHL et Liiga : memes pronos, cotes estimees (pas de paris joueurs sur Unibet)
        try:
            pr_=_prx[lg_].get("d") or {}; B_=_prb[lg_].get("d") or {}
            npk=sum(len(x.get("p") or []) for x in pr_.get("sec") or [])
            ngc=sum(len(x.get("p") or []) for x in pr_.get("sec") or [] if x.get("g")=="cotes")
            cc=tickets.ligne(pr_)
            RS_=_prj.get(lg_)
            rep["lignes"].append(("Pronostics du site (%s)"%nom_,(("%d pronos (dont %d grosses cotes) · %s%s · jour du %s"%(npk,ngc,cc," · figés" if pr_.get("fige") else "",
                                  "%s/%s"%(str(pr_.get("night"))[8:10],str(pr_.get("night"))[5:7]) if NIGHT_RE.match(str(pr_.get("night") or "")) else "?")) if pr_ else "pas encore calculés")+
                                  " · régularité (matchs suivis) : %d joueurs"%(len(RS_[1]) if RS_ else 0)+" · bilan : %d jour(s)"%int(B_.get("nuits") or 0)+(" · cotes estimées (pas de paris joueurs sur Unibet)" if lg_ in ("khl","liiga","magnus") else "")))
        except Exception as e:
            rep["lignes"].append(("Pronostics du site (%s)"%nom_,("vérification KO : "+type(e).__name__+" "+str(e))[:160]))
    try:      # Unibet : joueurs et cotes vraiment proposes
        if not UB_ON: t_="coupé (UNIBET=0 dans Render) : cotes estimées"
        elif _ub["ok"] is None: t_="en cours de lecture" if _ub["run"] else "pas encore lu (ouvre l'onglet Pronostics)"
        else:
            h_=datetime.fromtimestamp(_ub["tok"],FUSEAU).strftime("%d/%m %H:%M") if _ub["tok"] else ""
            if _ub["ok"]: t_="%d match(s) sur %d lus · %d paris joueurs · relevé le %s · %d page(s) lue(s)"%(_ub["ne"],_ub["nv"],_ub["np"],h_,_ub["lu"])
            else: t_="KO : %s"%_ub["err"]+(" · on garde la lecture du %s"%h_ if _ub["ev"] else " · cotes estimées en attendant")
            if _ub["ok"] and _ub["err"]: t_+=" · une page ratée : "+_ub["err"]
            if _prub["m"] and _prub["hors"]: t_+=" · pas encore de paris joueurs sur Unibet : "+", ".join(_prub["hors"][:6])
            if _prub["nr"]: t_+=" · noms écrits autrement : "+", ".join(_prub["nr"])
            if _prub["nl"]: t_+=" · pas parmi les 18 joueurs suivis par équipe : "+", ".join(_prub["nl"])
        rep["lignes"].append(("Unibet (joueurs et cotes)",t_[:400]))
    except Exception as e:
        rep["lignes"].append(("Unibet (joueurs et cotes)",("vérification KO : "+type(e).__name__+" "+str(e))[:160]))
    rep["note"]="Ce que fait le site : la pré-saison et les matchs spéciaux sont affichés avec une étiquette, mais ne comptent jamais dans la forme, les % ni les pronos. Les séries comptent, avec le tour et le score de la série."
    rep["ok"]=sum(1 for e in rep["etapes"] if e.get("ok") and not e.get("essai"))
    rep["total"]=sum(1 for e in rep["etapes"] if not e.get("essai"))
    return rep
_nd={"t":0.0,"d":None}; _lk_nd=threading.Lock()
def nhl_diag_cached(force=False):
    if not force and _nd["d"] is not None and time.time()-_nd["t"]<300: return _nd["d"]
    with _lk_nd:
        if not force and _nd["d"] is not None and time.time()-_nd["t"]<300: return _nd["d"]
        try: _nd["d"]=nhl_diag()
        except Exception as e: _nd["d"]={"erreur":(type(e).__name__+": "+str(e))[:300],"etapes":[],"resume":{}}
        _nd["t"]=time.time(); return _nd["d"]
def compos_diag_cached(force=False):
    if not force and _cd["d"] is not None and time.time()-_cd["t"]<300: return _cd["d"]
    with _lk_cd:
        if not force and _cd["d"] is not None and time.time()-_cd["t"]<300: return _cd["d"]
        try: _cd["d"]=compos_diag()
        except Exception as e: _cd["d"]={"erreur":(type(e).__name__+": "+str(e))[:300],"etapes":[],"resume":{}}
        _cd["t"]=time.time(); return _cd["d"]

if compos is not None:
    compos.init(req=reseau, UA=ESPN_UA, FUSEAU=FUSEAU, getj=getj, NHL=NHL,
                eq_nhl=lambda: (get_data_cached() or {}).get("eq"), roster_nhl=lambda: players_index()[0],
                kd=kd, kget=kget, k_cached=k_cached, khl_unwrap=khl_unwrap, liiga=liiga, magnus=magnus)
if kl_memoire is not None:
    kl_memoire.init(req=reseau,kv_get=_kv_get,kv_set=_kv_set,apres=kl_apres,jeux={"khl":_kl_khl,"liiga":(liiga.pour_memoire if liiga is not None else (lambda: None)),"magnus":(magnus.pour_memoire if magnus is not None else (lambda: None))},
                    feuille={"liiga":(lambda g: liiga.feuille(g["S"],g["id"],86400)),"magnus":(lambda g: magnus.lit(magnus.pour_calcul(g)))})
if nhl_match is not None:
    nhl_memoire.init(getj=getj,kv_get=_kv_get,kv_set=_kv_set,apres=nc_apres)
    nhl_match.init(effectif=nc_effectif,bless_de=_bless_de,cle=_nom_cle,absent=FIN_ABS,doute=FIN_DOUTE,compo=nc_compo,scores=scores_probables,kv_get=_kv_get,kv_set=_kv_set,kv_vide=nc_vide)
def _match_de(lg,gid):
    """Retrouve un match (du jour ou a venir) par son identifiant, dans la bonne ligue."""
    if lg=="nhl": d=get_data_cached() or {}; av=avenir_cached() or []
    elif lg=="khl": d=((k_cached() or {}).get("K")) or {}; av=d.get("av") or []
    elif _mod(lg) is not None: d=_mod(lg).cached() or {}; av=d.get("av") or []
    elif lg=="nba" and nba is not None: d=nba.cached() or {}; av=d.get("av") or []
    elif lg=="tennis" and tennis is not None: d=tennis.cached() or {}; av=d.get("av") or []
    else: return None
    for a in (d.get("an") or [])+[g for j in av for g in (j.get("games") or [])]:
        if str(a.get("id"))==str(gid): return a
    return None
def compos_json(lg,gid):
    if compos is None: return {"ok":False,"err":"Le fichier compos.py est absent du serveur."}
    a=_match_de(lg,gid)
    if not a: return {"ok":False,"err":"Match introuvable."}
    try:
        if lg=="nhl":
            g={a["dom"]:(a.get("gd") or {}).get("nom"),a["ext"]:(a.get("ge") or {}).get("nom")}
            r=compos.nhl_compo(gid,a["dom"],a["ext"],g)
        elif lg=="khl": r=compos.khl_compo(gid,a["dom"],a["ext"])
        elif lg=="nba": return {"ok":False,"err":"La NBA donne le cinq de départ au coup d'envoi."}
        elif lg=="magnus": r=compos.magnus_compo(gid,a["dom"],a["ext"])
        else: r=compos.liiga_compo(gid,a["dom"],a["ext"])
    except Exception as e:
        print("compos KO",lg,gid,type(e).__name__,e); return {"ok":False,"err":"Compositions indisponibles pour le moment."}
    r=dict(r); r["ok"]=True; r["maj"]=datetime.now(FUSEAU).strftime("%H:%M"); return r

# ---- les textes les plus demandes, ecrits (et compresses) une seule fois tant que leurs donnees n'ont pas change ----
def _refs(D,vx):
    """Ce qui fait changer un texte : la lecture elle-meme, la carte du jour, les photos."""
    return tuple(v for k,v in D.items() if k!="cj")+(json.dumps(D.get("cj"),ensure_ascii=True,default=str),vx)
def donnees_texte(lg,D,vx=0):
    """data.json d'une ligue."""
    def go():
        o=dict(D) if lg=="nhl" else {"ok":True,"K":D,"err":None}
        if vx: o["vieux"]=1
        return json.dumps(o,ensure_ascii=True).encode("utf-8")
    return rapide.pret("data "+lg,_refs(D,vx),go)
def page_texte(D,vx=0):
    return rapide.pret("page nhl",_refs(D,vx),lambda: page_html(dict(D,vieux=1) if vx else D,plus=jour.bloc() if jour is not None else "").encode("utf-8"))
def lire_et_ecrire(lg,lire):
    """Pour le robot : lit les donnees d'une ligue, puis prepare les textes. Le visiteur suivant n'attend ni l'un ni l'autre."""
    def go():
        r=lire()
        try:
            D={"nhl":lambda: _cache["d"],"khl":lambda: (_kc["d"] or {}).get("K"),"liiga":lambda: liiga._lc["d"] if liiga is not None else None,"magnus":lambda: magnus._lc["d"] if magnus is not None else None,"nba":lambda: nba._lc["d"] if nba is not None else None,"tennis":lambda: tennis._lc["d"] if tennis is not None else None}[lg]()
            if D:
                D=avec_carte(lg,D); rapide.gz(donnees_texte(lg,D))
                if lg=="nhl" and page_html is not None: rapide.gz(page_texte(D))
        except Exception as e: print("textes prets",lg,type(e).__name__,e)
        return r
    return go
class H(http.server.BaseHTTPRequestHandler):
    timeout=30                      # une connexion qui traine est coupee (anti-blocage)
    server_version="Analyzer"; sys_version=""   # on ne montre pas les versions du serveur
    _csp=None
    def log_message(self,*a): pass
    def end_headers(self):
        for k,v in SEC_HEADERS: self.send_header(k,v)
        self.send_header("Content-Security-Policy",self._csp or CSP_BASE)
        if (self.headers.get("X-Forwarded-Proto") or "").lower()=="https": self.send_header("Strict-Transport-Security","max-age=31536000")
        super().end_headers()
    def _out(self,b,ct,code=200,cache="no-store",extra=(),gz_ok=True):
        """Envoie une reponse, compressee (gzip) si le navigateur sait la lire : 3 a 6 fois plus legere."""
        if isinstance(b,str): b=b.encode("utf-8")
        gz=gz_ok and len(b)>1200 and "gzip" in (self.headers.get("Accept-Encoding") or "").lower()
        if gz: b=rapide.gz(b)
        self.send_response(code); self.send_header("Content-Type",ct)
        if cache: self.send_header("Cache-Control",cache)
        self.send_header("Vary","Accept-Encoding")
        if gz: self.send_header("Content-Encoding","gzip")
        for k,v in extra: self.send_header(k,v)
        self.send_header("Content-Length",str(len(b))); self.end_headers()
        if self.command!="HEAD":
            try: self.wfile.write(b)
            except (BrokenPipeError,ConnectionResetError): self.close_connection=True          # le visiteur est parti
    def _asset(self,nom):
        a=asset(nom)
        if a is None:
            self.send_response(404); self.send_header("Content-Length","0"); self.end_headers(); return
        qs=urllib.parse.parse_qs(self.path.split("?",1)[1]) if "?" in self.path else {}
        bon=qs.get("v",[""])[0]==a["v"]
        etag='"'+a["v"]+'"'
        if self.headers.get("If-None-Match")==etag:
            self.send_response(304); self.send_header("ETag",etag); self.end_headers(); return
        gz="gzip" in (self.headers.get("Accept-Encoding") or "").lower()
        b=a["gz"] if gz else a["b"]
        self.send_response(200); self.send_header("Content-Type",a["ct"]); self.send_header("ETag",etag); self.send_header("Vary","Accept-Encoding")
        self.send_header("Cache-Control","public, max-age=31536000, immutable" if bon else "no-cache")
        if gz: self.send_header("Content-Encoding","gzip")
        self.send_header("Content-Length",str(len(b))); self.end_headers()
        if self.command!="HEAD": self.wfile.write(b)
    def _sid(self):
        for part in (self.headers.get("Cookie") or "").split(";"):
            k,_,v=part.strip().partition("=")
            if k=="sid": return v.strip()
        return ""
    def _cookie(self,tok):
        sec="; Secure" if (self.headers.get("X-Forwarded-Proto") or "").lower()=="https" else ""
        if not tok: return "sid=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax"+sec
        return "sid="+tok+"; Path=/; Max-Age="+str(SESS_DAYS*86400)+"; HttpOnly; SameSite=Lax"+sec
    def _send_json(self,obj,code=200,tok=None):
        self._out(json.dumps(obj,ensure_ascii=True),"application/json; charset=utf-8",code,extra=(("Set-Cookie",self._cookie(tok)),) if tok is not None else ())
    def _api(self,method):
        path=self.path.split("?",1)[0]; qs={}
        if "?" in self.path:
            for k,v in urllib.parse.parse_qs(self.path.split("?",1)[1]).items(): qs[k]=v[0][:40]
        ent=API.get((method,path))
        if not ent: return self._send_json({"ok":False,"err":"Route inconnue."},404)
        b={}
        if method=="POST":
            if (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()!="application/json": return self._send_json({"ok":False,"err":"Format invalide."},415)
            try: n=int(self.headers.get("Content-Length") or 0)
            except Exception: n=0
            if n>(16384 if path in ("/api/envoi","/api/alertes") else 8192): return self._send_json({"ok":False,"err":"Requête trop grosse."},413)
            try: b=json.loads(self.rfile.read(n).decode("utf-8") or "{}") if n>0 else {}
            except Exception: return self._send_json({"ok":False,"err":"Requête illisible."},400)
            if not isinstance(b,dict): return self._send_json({"ok":False,"err":"Requête illisible."},400)
        fn,need=ent
        try:
            u=user_from_tok(self._sid()) if (need or path in ("/api/me","/api/demande")) else None
            if need and not u: return self._send_json({"ok":False,"err":"Connecte-toi d'abord.","auth":False},401)
            if need==2 and not is_admin(u): return self._send_json({"ok":False,"err":"Accès réservé à l'administrateur."},403)
            r=fn(self,u,qs,b)
        except Exception as e:
            print("API KO",path,type(e).__name__,e)
            r=({"ok":False,"err":"Base de données indisponible pour le moment. Réessaie dans un instant."},200)
        self._send_json(r[0],r[1],r[2] if len(r)>2 else None)
    def do_POST(self):
        if self.path.startswith("/api/"): return self._api("POST")
        self.send_response(404); self.send_header("Content-Length","0"); self.end_headers()
    def do_HEAD(self):
        self.send_response(200); self.send_header("Content-Type","text/plain"); self.send_header("Content-Length","0"); self.end_headers()
    def _robot(self):
        js=self.path.split("?",1)[0]=="/robot.json"
        if ROBOT is None:
            b=(json.dumps({"actif":False,"err":ROBOT_ERR},ensure_ascii=True) if js else "<!doctype html><html lang='fr'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><title>Robot anti-veille</title></head><body style='font-family:Georgia,serif;background:#ece2cc;color:#2b2217;padding:20px'><h2>Robot anti-veille absent</h2><p>"+ROBOT_ERR+"</p><p><a href='/'>Retour au site</a></p></body></html>").encode("utf-8")
        else:
            b=(json.dumps(ROBOT.etat_json(),ensure_ascii=True) if js else ROBOT.page_etat()).encode("utf-8")
        self._out(b,("application/json" if js else "text/html")+"; charset=utf-8")
    def _ticket(self):
        """/t/<lien> : le ticket envoye par un pote, dans la page du site ; /t/<lien>.jpg : son image pour WhatsApp, les SMS..."""
        p=self.path.split("?",1)[0]; img=p.endswith(".jpg"); i=(p[3:-4] if img else p[3:])[:12]
        if img:
            b,s=envoi.image("" if p=="/apercu.jpg" else i)
            return self._out(b or "",("image/jpeg" if b else "text/plain"),200 if b else 404,"public, max-age=%d"%s if b else "no-store",gz_ok=False)
        if envoi.du_foot(envoi.ticket(i)) and FOOT is not None and FOOT.page_html is not None:
            html=FOOT.page_html(FOOT.premiere_page()).replace('href="app.css','href="/foot/app.css').replace('src="app.js','src="/foot/app.js')
        else: html=page_texte(avec_carte("nhl",get_data_cached()),rapide.vieux(_cache["t"],180)).decode("utf-8")
        threading.Thread(target=count_visit,daemon=True).start(); self._csp=CSP_PAGE
        self._out(envoi.habille(html,i,envoi.base_de(self)),"text/html; charset=utf-8")
    def do_GET(self):
        rapide.visite()
        if self.path.startswith("/ping"):
            self.send_response(200); self.send_header("Content-Type","text/plain"); self.send_header("Cache-Control","no-store"); self.send_header("Content-Length","2"); self.end_headers(); self.wfile.write(b"ok"); return
        if self.path.split("?",1)[0] in ("/robot","/robot.json"): return self._robot()
        if self.path.split("?",1)[0]=="/app.css": return self._asset("css")
        if self.path.split("?",1)[0]=="/app.js": return self._asset("js")
        if self.path.startswith("/vig/"): return rapide.repond(self,self.path.split("?",1)[0])
        if self.path.startswith("/api/"): return self._api("GET")
        if envoi is not None and (self.path.startswith("/t/") or self.path.split("?",1)[0]=="/apercu.jpg"): return self._ticket()
        f_=alertes.fichier(self.path.split("?",1)[0]) if alertes is not None else None      # application sur le telephone : icones, /sw.js, /app.webmanifest
        if not f_ and cartes is not None: f_=cartes.fichier(self.path.split("?",1)[0])      # les polices du site
        if f_: return self._out(f_[0],f_[1],cache=f_[2])
        f_=demandes.fichier(self.path.split("?",1)[0],self.path.endswith("?foot")) if demandes is not None else None      # le chat avec l'admin
        if not f_ and recap_pep is not None: f_=recap_pep.fichier(self.path.split("?",1)[0],self.path.endswith("?foot"))
        if f_:
            self._csp=CSP_PAGE
            return self._out(f_[0],f_[1],cache=f_[2])
        if mentions is not None and self.path.split("?",1)[0].rstrip("/")=="/mentions":
            self._csp=CSP_PAGE
            return self._out(mentions.page(foot=self.path.endswith("?foot"),ia=reponses is not None and reponses.ia is not None and reponses.ia.voulu()),"text/html; charset=utf-8",cache="public, max-age=600")
        _t=self._sid()
        if _t: touch_tok(_t)
        if self.path.startswith(("/liiga/","/magnus/")) and not self.path.startswith("/liiga/diag"):
            pth=self.path.split("?",1)[0]; lg_=pth.split("/")[1]; mod=_mod(lg_); nom_={"liiga":"Liiga","magnus":"Ligue Magnus"}[lg_]; pth=pth[len(lg_)+1:]; qs=urllib.parse.parse_qs(self.path.split("?",1)[1]) if "?" in self.path else {}
            try:
                if mod is None:
                    obj={"ok":False,"err":"Le fichier "+lg_+".py est absent du serveur."}
                elif pth=="/data.json":
                    lc=mod.cached()
                    if lc: return self._out(donnees_texte(lg_,avec_carte(lg_,lc),rapide.vieux(mod._lc["t"],600)),"application/json; charset=utf-8")
                    obj={"ok":False,"K":None,"attends":1 if rapide.en_cours("donnees "+lg_) else 0,"err":None if lc else "Données "+nom_+" indisponibles pour le moment"+((" ("+mod._lc["err"]+")") if mod._lc.get("err") else "")+"."}
                elif pth=="/live.json":
                    obj=lv_payload(lg_,mod.live(),qs.get("v",[""])[0][:20])
                elif pth=="/team":
                    ab="".join(ch for ch in qs.get("ab",[""])[0][:6].upper() if ch.isalnum()); rows=mod.equipe(ab) if ab else None; obj={"ok":rows is not None,"games":rows or []}
                elif pth=="/players.json":
                    ix=mod.joueurs(); obj={"ok":ix is not None,"p":ix or []}
                elif pth=="/player":
                    pid="".join(ch for ch in qs.get("id",[""])[0][:12] if ch.isdigit()); pdd=mod.joueur(pid) if pid else None; obj={"ok":pdd is not None,"p":pdd}
                elif pth=="/pronos.json":
                    obj=pr_payload(lg_)
                else:
                    obj={"ok":False,"err":"route inconnue"}
            except Exception as e:
                print(nom_,"route KO",pth,type(e).__name__,e); obj={"ok":False,"err":"Erreur "+nom_+", réessaie dans un instant."}
            dd=json.dumps(obj, ensure_ascii=True).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.startswith("/nba/"):
            pth=self.path.split("?",1)[0]; qs=urllib.parse.parse_qs(self.path.split("?",1)[1]) if "?" in self.path else {}
            try:
                if nba is None: obj={"ok":False,"err":"Les fichiers nba*.py sont absents du serveur."}
                elif pth=="/nba/data.json":
                    lc=nba.cached()
                    if lc: return self._out(donnees_texte("nba",avec_carte("nba",lc),rapide.vieux(nba._lc["t"],900)),"application/json; charset=utf-8")
                    obj={"ok":False,"K":None,"attends":1 if rapide.en_cours("donnees nba") else 0,"err":"Données NBA indisponibles pour le moment"+(" ("+nba._lc["err"]+")" if nba._lc.get("err") else "")+"."}
                elif pth=="/nba/live.json": obj=lv_payload("nba",nba.live(),qs.get("v",[""])[0][:20])
                elif pth=="/nba/team":
                    ab="".join(ch for ch in qs.get("ab",[""])[0][:5].upper() if ch.isalpha()); rows=nba.equipe(ab) if ab else None; obj={"ok":rows is not None,"games":rows or []}
                elif pth=="/nba/players.json": ix=nba.joueurs(); obj={"ok":ix is not None,"p":ix or []}
                elif pth=="/nba/player":
                    pid="".join(ch for ch in qs.get("id",[""])[0][:10] if ch.isdigit()); pdd=nba.joueur(pid) if pid else None; obj={"ok":pdd is not None,"p":pdd}
                elif pth=="/nba/pronos.json": obj=pr_payload("nba")
                else: obj={"ok":False,"err":"route inconnue"}
            except Exception as e:
                print("NBA route KO",pth,type(e).__name__,e); obj={"ok":False,"err":"Erreur NBA, réessaie dans un instant."}
            self._out(json.dumps(obj,ensure_ascii=True).encode("utf-8"),"application/json; charset=utf-8"); return
        if self.path.startswith("/tennis/"):
            pth=self.path.split("?",1)[0]; qs=urllib.parse.parse_qs(self.path.split("?",1)[1]) if "?" in self.path else {}
            try:
                if tennis is None: obj={"ok":False,"err":"Les fichiers tennis*.py sont absents du serveur."}
                elif pth=="/tennis/data.json":
                    lc=tennis.cached()
                    if lc: return self._out(donnees_texte("tennis",avec_carte("tennis",lc),rapide.vieux(tennis._lc["t"],1200)),"application/json; charset=utf-8")
                    obj={"ok":False,"K":None,"attends":1 if rapide.en_cours("donnees tennis") else 0,"err":"Données tennis indisponibles pour le moment"+(" ("+tennis._lc["err"]+")" if tennis._lc.get("err") else "")+"."}
                elif pth=="/tennis/live.json": obj=lv_payload("tennis",tennis.live(),qs.get("v",[""])[0][:20])
                elif pth=="/tennis/players.json": ix=tennis.joueurs(); obj={"ok":ix is not None,"p":ix or []}
                elif pth=="/tennis/player":
                    pid="".join(ch for ch in qs.get("id",[""])[0][:10] if ch.isdigit()); pdd=tennis.joueur(pid) if pid else None; obj={"ok":pdd is not None,"p":pdd}
                elif pth=="/tennis/classement.json": c_=tennis.classement(); obj=dict(c_,ok=True) if c_ else {"ok":False}
                elif pth=="/tennis/pronos.json": obj=pr_payload("tennis")
                else: obj={"ok":False,"err":"route inconnue"}
            except Exception as e:
                print("tennis route KO",pth,type(e).__name__,e); obj={"ok":False,"err":"Erreur tennis, réessaie dans un instant."}
            self._out(json.dumps(obj,ensure_ascii=True).encode("utf-8"),"application/json; charset=utf-8"); return
        if self.path.startswith("/khl/") and not self.path.startswith("/khl/diag.json"):
            pth=self.path.split("?",1)[0]; qs=urllib.parse.parse_qs(self.path.split("?",1)[1]) if "?" in self.path else {}
            try:
                if pth=="/khl/data.json":
                    kc=k_cached()
                    if kc: return self._out(donnees_texte("khl",avec_carte("khl",kc["K"]),rapide.vieux(_kc["t"],1200)),"application/json; charset=utf-8")
                    obj={"ok":False,"K":None,"attends":1 if rapide.en_cours("donnees khl") else 0,"err":None if kc else "Données KHL indisponibles pour le moment"+(" ("+_kc["err"]+")" if _kc.get("err") else "")+"."}
                elif pth=="/khl/live.json":
                    obj=lv_payload("khl",k_live(),qs.get("v",[""])[0][:20])
                elif pth=="/khl/team":
                    ab="".join(ch for ch in qs.get("ab",[""])[0][:6].upper() if ch.isalnum()); rows=k_team(ab) if ab else None; obj={"ok":rows is not None,"games":rows or []}
                elif pth=="/khl/players.json":
                    ix=k_players_index(); obj={"ok":ix is not None,"p":ix or []}
                elif pth=="/khl/player":
                    pid="".join(ch for ch in qs.get("id",[""])[0][:10] if ch.isdigit()); pdd=k_player_detail(pid) if pid else None; obj={"ok":pdd is not None,"p":pdd}
                elif pth=="/khl/pronos.json":
                    obj=pr_payload("khl")
                else:
                    obj={"ok":False,"err":"route inconnue"}
            except Exception as e:
                print("KHL route KO",pth,type(e).__name__,e); obj={"ok":False,"err":"Erreur KHL, réessaie dans un instant."}
            dd=json.dumps(obj, ensure_ascii=True).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.split("?",1)[0]=="/diag-compos":
            try: b=liiga_diag_page(compos_diag_cached("force=1" in self.path and force_ok("compos")),"Diagnostic blessés et compositions","/diag-compos?force=1").encode("utf-8")
            except Exception as ex: b=("<h2>Erreur</h2><p>"+_html.escape(str(ex)[:300])+"</p>").encode("utf-8")
            self._out(b,"text/html; charset=utf-8"); return
        if self.path.split("?",1)[0]=="/nhl/diag":
            try: b=liiga_diag_page(nhl_diag_cached("force=1" in self.path and force_ok("nhl")),"Contrôle NHL : types de match","/nhl/diag?force=1").encode("utf-8")
            except Exception as ex: b=("<h2>Erreur</h2><p>"+_html.escape(str(ex)[:300])+"</p>").encode("utf-8")
            self._out(b,"text/html; charset=utf-8"); return
        if self.path.startswith("/nhl/diag.json"):
            d_=nhl_diag_cached("force=1" in self.path and force_ok("nhl"))
            if isinstance(d_,dict) and alertes is not None: d_=dict(d_,alertes=alertes.diag())      # seulement des nombres : ni adresse de telephone, ni nom
            if isinstance(d_,dict) and reponses is not None and reponses.ia is not None: d_=dict(d_,ia=reponses.ia.etat())
            dd=json.dumps(d_, ensure_ascii=False, indent=1).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.split("?",1)[0]=="/liiga/diag":
            try: b=liiga_diag_page(liiga_diag_cached("force=1" in self.path and force_ok("liiga"))).encode("utf-8")
            except Exception as ex: b=("<h2>Erreur</h2><p>"+_html.escape(str(ex)[:300])+"</p>").encode("utf-8")
            self._out(b,"text/html; charset=utf-8"); return
        if self.path.startswith("/liiga/diag.json"):
            dd=json.dumps(liiga_diag_cached("force=1" in self.path and force_ok("liiga")), ensure_ascii=False, indent=1).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.startswith("/khl/diag.json"):
            dd=json.dumps(khl_diag_cached("force=1" in self.path and force_ok("khl")), ensure_ascii=True).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.split("?",1)[0]=="/jour.json":      # tous les sports sur une page
            return self._out(json.dumps(jour.payload() if jour is not None else {"ok":False},ensure_ascii=True,separators=(",",":")),"application/json; charset=utf-8")
        if self.path.split("?",1)[0]=="/cherche.json":   # un joueur ou une equipe, dans tous les sports
            q_=urllib.parse.parse_qs(self.path.split("?",1)[1]) if "?" in self.path else {}
            r_=jour.cherche(q_.get("q",[""])[0],q_.get("sauf",[""])[0]) if jour is not None else {"ok":False}
            return self._out(json.dumps(r_,ensure_ascii=True,separators=(",",":")),"application/json; charset=utf-8",cache="no-store" if r_.get("att") or not r_.get("ok") else "private, max-age=300")
        if self.path.split("?",1)[0]=="/gardiens.json":  # les gardiens d'une ou deux equipes
            q_=urllib.parse.parse_qs(self.path.split("?",1)[1]) if "?" in self.path else {}
            r_=gardiens.payload(q_.get("lg",[""])[0],q_.get("eq",[""])[0])
            return self._out(json.dumps(r_,ensure_ascii=True,separators=(",",":")),"application/json; charset=utf-8",cache="private, max-age=300" if r_.get("ok") else "no-store")
        if self.path.split("?",1)[0]=="/tirs.json":      # les tirs d'un match, par periode et par joueur
            q_=urllib.parse.parse_qs(self.path.split("?",1)[1]) if "?" in self.path else {}
            r_=tirs.payload(q_.get("lg",[""])[0] if q_.get("lg",[""])[0]!="foot" else "",q_.get("id",[""])[0],q_.get("v",[""])[0][:12])
            return self._out(json.dumps(r_,ensure_ascii=True,separators=(",",":")),"application/json; charset=utf-8",cache="private, max-age=600" if r_.get("ok") and r_.get("fin") else "no-store")
        if self.path.split("?",1)[0]=="/mieux.json":     # ameliore mon ticket : les meilleurs du soir pour un genre de pari
            q_=urllib.parse.parse_qs(self.path.split("?",1)[1]) if "?" in self.path else {}
            r_=mieux.payload(*[q_.get(c_,[""])[0] for c_ in ("lg","d","k")])
            return self._out(json.dumps(r_,ensure_ascii=True,separators=(",",":")),"application/json; charset=utf-8",cache="private, max-age=60" if r_.get("ok") else "no-store")
        if self.path.startswith("/avenir.json"):
            avd=avenir_cached(); vx=rapide.vieux(_av["t"],_av["ttl"])
            dd=rapide.pret("avenir",(avd,vx),lambda: json.dumps(dict({"ok":avd is not None,"days":avd or []},**({"vieux":1} if vx else {})), ensure_ascii=True).encode("utf-8"))
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.split("?",1)[0]=="/hier.json":
            lg="".join(ch for ch in self.path.split("lg=",1)[1].split("&")[0][:6] if ch.isalpha()) if "lg=" in self.path else "nhl"
            try: obj=hier(lg) if lg in LGS_H else None
            except Exception as e: print("hier KO",lg,type(e).__name__,e); obj=None
            self._out(json.dumps(obj or {"ok":False},ensure_ascii=True).encode("utf-8"),"application/json; charset=utf-8"); return
        if self.path.startswith("/players.json"):
            try: lst,okt,nt=players_index()
            except Exception as e:
                print("index joueurs KO",e); lst,okt,nt=[],0,32
            dd=json.dumps({"ok":len(lst)>0,"p":lst+hors_effectif(),"teams_ok":okt,"teams":nt}, ensure_ascii=True).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.startswith("/player?"):
            pid=""
            if "id=" in self.path:
                pid="".join([ch for ch in self.path.split("id=",1)[1].split("&")[0][:9] if ch.isdigit()])
            pdd=player_cached(pid) if len(pid)>=6 else None
            dd=json.dumps({"ok":pdd is not None,"p":pdd}, ensure_ascii=True).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.startswith("/duel.json"):
            qs=urllib.parse.parse_qs(self.path.split("?",1)[1]) if "?" in self.path else {}
            pid="".join(ch for ch in qs.get("id",[""])[0][:9] if ch.isdigit())
            opp="".join(ch for ch in qs.get("opp",[""])[0][:4].upper() if ch.isalpha())
            okq=len(pid)>=6 and (opp in ALL_TEAMS or opp in (((_cache.get("d") or {}).get("eq")) or {}))
            ddu=duel_cached(pid,opp) if okq else None
            dd=json.dumps(ddu or {"ok":False}, ensure_ascii=True).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.startswith("/team"):
            ab=""
            if "ab=" in self.path:
                ab="".join([ch for ch in self.path.split("ab=",1)[1].split("&")[0][:4].upper() if ch.isalpha()])
            tdd=team_detail_cached(ab) if ab else None
            dd=json.dumps({"ok":tdd is not None,"games":tdd or []}, ensure_ascii=True).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.startswith("/compos.json") or self.path.startswith("/blesses.json"):
            qs=urllib.parse.parse_qs(self.path.split("?",1)[1]) if "?" in self.path else {}
            lg="".join(ch for ch in qs.get("lg",[""])[0][:6] if ch.isalpha())
            if self.path.startswith("/compos.json"):
                gid="".join(ch for ch in qs.get("id",[""])[0][:14] if ch.isdigit())
                obj=compos_json(lg,gid) if gid else {"ok":False,"err":"Match manquant."}
            else:
                ab="".join(ch for ch in qs.get("ab",[""])[0][:6].upper() if ch.isalnum())
                try: L=[] if lg=="tennis" else nba.blesses_equipe(ab) if lg=="nba" and nba is not None else compos.blesses_equipe(lg,ab) if compos is not None else None
                except Exception as e: print("blesses KO",e); L=None
                obj={"ok":L is not None,"b":L or [],"publie":lg!="khl"}
            dd=json.dumps(obj, ensure_ascii=True).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.startswith("/pronos.json"):
            try: obj=pr_payload()
            except Exception as e:
                print("pronostics KO",type(e).__name__,e); obj={"ok":False}
            dd=json.dumps(obj, ensure_ascii=True).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.split("?",1)[0]=="/pepites.json":
            try: obj=recap_pep.servir("h",pepites_hockey,self.path.endswith("?r=1")) if recap_pep is not None else {"ok":False}
            except Exception as e: print("pepites recap KO",type(e).__name__,e); obj={"ok":False}
            self._out(json.dumps(obj,ensure_ascii=True,separators=(",",":")).encode("utf-8"),"application/json; charset=utf-8"); return
        if self.path.startswith("/fiabj.json"):
            lg=""
            if "lg=" in self.path: lg="".join(ch for ch in self.path.split("lg=",1)[1].split("&")[0][:6] if ch.isalpha())
            if lg not in LGS_H: lg="nhl"
            fb=fiab_joueurs(lg) if lg!="tennis" else {"n":0,"types":{}}
            dd=json.dumps({"ok":fb is not None,"f":fb,"pv":nc_preuve(None,lg)}, ensure_ascii=True).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.startswith("/fiabilite.json"):
            lg=""
            if "lg=" in self.path: lg="".join(ch for ch in self.path.split("lg=",1)[1].split("&")[0][:6] if ch.isalpha())
            fb=fiabilite(lg or None); pv_=nc_preuve(None,lg) if lg else None
            dd=json.dumps({"ok":fb is not None,"f":fb,"pv":dict({k_:pv_.get(k_) for k_ in ("vic","nm","etu","jusq","test","nc","lg")},ptop=((pv_.get("k") or {}).get("p") or {}).get("top")) if pv_ else None}, ensure_ascii=True).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.startswith("/standings.json"):
            dd=json.dumps(get_standings_cached(), ensure_ascii=True).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.startswith("/scores.json"):
            gl=get_scores_cached()
            qv=urllib.parse.parse_qs(self.path.split("?",1)[1]).get("v",[""])[0][:20] if "?" in self.path else ""
            dd=json.dumps(sc_payload(gl,qv), ensure_ascii=True).encode("utf-8")
            self._out(dd,"application/json; charset=utf-8"); return
        if self.path.startswith("/data.json"):
            return self._out(donnees_texte("nhl",avec_carte("nhl",get_data_cached()),rapide.vieux(_cache["t"],180)),"application/json; charset=utf-8")
        if self.path.startswith("/favicon"):
            self.send_response(404); self.end_headers(); return
        threading.Thread(target=count_visit,daemon=True).start()
        try:
            if page_html is not None:
                html=page_texte(avec_carte("nhl",get_data_cached()),rapide.vieux(_cache["t"],180)); self._csp=CSP_PAGE
                i_=urllib.parse.parse_qs(self.path.split("?",1)[1]).get("t",[""])[0][:12] if envoi is not None and "?" in self.path else ""      # la page d'un ticket envoye, rechargee
                if i_: html=envoi.habille(html.decode("utf-8"),i_,envoi.base_de(self))
            else:
                html=PAGE.replace("__DATA__", json.dumps(get_data_cached(), ensure_ascii=True).replace("<","\\u003c"))
        except Exception as ex:
            print("page KO",type(ex).__name__,ex)
            html="<!doctype html><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><h2>Chargement impossible pour le moment</h2><p>Réessaie dans un instant.</p>"
        self._out(html,"text/html; charset=utf-8")

if len(sys.argv)>1 and sys.argv[1]=="export":
    open("partage.html","w",encoding="utf-8").write(page_html(get_data(),inline=True) if page_html else PAGE.replace("__DATA__",json.dumps(get_data(),ensure_ascii=True)))
    print("partage.html cree !"); sys.exit()
PORT=int(os.environ.get("PORT","8090"))
socketserver.ThreadingTCPServer.allow_reuse_address=True
socketserver.ThreadingTCPServer.daemon_threads=True
threading.Thread(target=settle_loop,daemon=True).start()
print("Comptes :",DB.kind,"(conserves)" if DB.persistent else "(TEMPORAIRE : ajoute DATABASE_URL)","| mode econome (copie locale + sauvegardes Neon)" if DB.eco is not None else "","| admin :",ADMIN_USER or "aucun (ajoute ADMIN_USER)")
# ===================== ROBOT ANTI-VEILLE (fichier robot.py a cote de serveur.py) =====================
def _nhl_live(): return any(isinstance(g,dict) and g.get("etat") in ("LIVE","CRIT") for g in (_sc.get("d") or []))
def _khl_live(): return any(isinstance(g,dict) and g.get("etat")=="LIVE" for g in (_klv.get("d") or []))
def _liiga_live():
    try: return any(isinstance(g,dict) and g.get("etat")=="LIVE" for g in (liiga._lv.get("d") or []))
    except Exception: return False
def _mag_live(): return magnus is not None and any(isinstance(g,dict) and g.get("etat")=="LIVE" for g in (magnus._lv.get("d") or []))
def _nba_live(): return nba is not None and any(isinstance(g,dict) and g.get("etat")=="LIVE" for g in (nba._lv.get("d") or []))
def _ten_live(): return tennis is not None and any(isinstance(g,dict) and g.get("etat")=="LIVE" for g in (tennis._lv.get("d") or []))
# ---- alertes : ce que le site sait deja sur les buts et les absences ----
_AL_PER={1:"1re période",2:"2e période",3:"3e période"}
def _al_match(lg,g):
    n={}; pas={}; fait={}
    for x in g.get("goals") or []:
        if x.get("so"): continue
        nom=str(x.get("j") or ""); nom=(nom.split() or [""])[0] if lg=="khl" else nom.split(" ",1)[-1]
        for i in x.get("aid") or []:
            if i: pas[str(i)]=pas.get(str(i),0)+1; fait[str(i)]=alertes.veille.but_de(nom)
        if x.get("id"): n[str(x["id"])]=n.get(str(x["id"]),0)+1; fait[str(x["id"])]="But"
    p=g.get("per") or 0; fin=g.get("etat") in ("FINAL","OFF"); se,sd=int(g.get("se") or 0),int(g.get("sd") or 0)
    return {"cle":lg+":"+str(g.get("id") or (str(g.get("ext"))+"@"+str(g.get("dom")))),"s":"h","lg":lg,"buts":n,"pas":pas,"fait":fait,"mid":str(g.get("id") or ""),"fin":fin,"gagne":(g.get("dom") if sd>se else g.get("ext")) if fin and sd!=se else None,
            "txt":str(g.get("ext"))+" "+str(g.get("se") or 0)+" - "+str(g.get("sd") or 0)+" "+str(g.get("dom"))+(" · match terminé" if fin else (" · "+_AL_PER.get(p,"prolongation") if p else ""))}
def al_buts_hockey(lgs):
    out=[]
    for lg,fn in (("nhl",get_scores_cached),("khl",k_live),("liiga",liiga.live if liiga else None),("magnus",magnus.live if magnus else None)):
        if lg in lgs and fn: out+=[_al_match(lg,g) for g in fn() or [] if isinstance(g,dict)]
    if "tennis" in lgs and tennis is not None: out+=tennis_pronos.alertes()      # tennis : la fin du match
    if "nba" in lgs and nba is not None:      # NBA : pas une alerte par panier, mais une tous les 10 points
        for g in nba.live() or []:
            p_=g.get("per") or 0; fin=g.get("etat")=="FINAL"
            out.append({"cle":"nba:"+str(g["id"]),"s":"h","lg":"nba","buts":{i:z[1]//10 for i,z in (g.get("j") or {}).items() if z[1]>=10},"mots":"points",
                        "mid":str(g["id"]),"fin":fin,"gagne":(g["dom"] if g["sd"]>g["se"] else g["ext"]) if fin and g["sd"]!=g["se"] else None,"J":{i:(z[2],z[3],z[1],z[4]) for i,z in (g.get("j") or {}).items()},      # J : rebonds, passes, points, 3 points
                        "txt":"%s %d - %d %s"%(g["ext"],g["se"],g["sd"],g["dom"])+(" · match terminé" if fin else " · mi-temps" if g.get("mi") else " · "+("%de quart-temps"%p_ if 1<p_<5 else "1er quart-temps" if p_==1 else "prolongation") if p_ else "")})
    return out
def al_buts_foot(): return FOOT.al_buts() if FOOT is not None else []
def al_nba(k,z):
    """Un pari de basket est-il deja passe ? (oui ou non, « 21 points »)"""
    q=nba_pronos.lit_k(k) if nba is not None else None
    if not q or not z: return False,""
    v=int(z[nba_pronos.Q[q[0]]] or 0); m=nba_pronos.MOT[q[0]]; return v>=q[1],"%d %s"%(v,m[1] if v>1 else m[0])
def al_absent(f):
    """Ce joueur NHL ou NBA joue-t-il ce soir ? (« joue », «») / (« abs », raison) / None si on ne sait pas encore."""
    if f["lg"]=="nba": return nba.al_absent(f) if nba is not None else None
    if f["lg"]!="nhl" or not f["id"].isdigit(): return None
    pid=int(f["id"]); now=time.time()
    for a in list((_cache.get("d") or {}).get("an") or [])+[g for j in _av["d"] or [] for g in j.get("games") or []]:      # le matin, la soiree qui vient est encore dans « a venir »
        gid=str(a.get("id")); deb=_nc_debut(gid)
        if not deb or not -300<deb-now<12*3600: continue
        t=next((x for x in (a["dom"],a["ext"]) if pid in (nc_effectif(x) or {})),None) or (f["eq"] if f["eq"] in (a["dom"],a["ext"]) else None)
        if not t: continue
        quand=str(a.get("ext"))+" @ "+str(a.get("dom"))+" à "+str(a.get("heure") or ""); co=(_nc_t["co"].get(gid) or (0,None))[1]
        if co:
            if any(pid in v for v in co.values()): return ("joue","")
            return ("abs","Il n'est pas dans la composition officielle ("+quand+").") if t in co else None
        b=_bless_de((_blesses_nhl() or {}).get(t),f["n"])
        if b and any(_nom_cle(b.get("s")).startswith(x) for x in FIN_ABS): return ("abs","Annoncé absent"+(" ("+str(b["lieu"])+")" if b.get("lieu") else "")+" pour "+quand+".")
        return None
    return None
FOOT=None
# ---- envoyer un ticket a un pote (envoi.py) : les vrais noms d'un pari, et la photo du joueur pour l'image ----
def ev_connu(lg,d,mid,pid):
    """Match, equipe, joueur d'apres les donnees du site. None s'ils sont inconnus : rien n'est cru sur parole."""
    if lg not in LGS_H: return FOOT.ev_connu(lg,d,mid,pid) if FOOT is not None else None
    if lg=="tennis": return tennis.connu(d,mid,pid) if tennis is not None else None
    D={"nhl":get_data_cached,"khl":lambda: (k_cached() or {}).get("K"),"liiga":lambda: liiga.cached() if liiga is not None else None,"magnus":lambda: magnus.cached() if magnus is not None else None,"nba":lambda: nba.cached() if nba is not None else None}[lg]() or {}
    a=_match_de(lg,mid); eq=nom=None; h=u=""; E_=lambda c:(D.get("eq") or {}).get(c) or {}
    if a:
        ext,dom,h,u=a["ext"],a["dom"],a.get("heure") or "",a.get("utc") or ""
        if pid[3:] in (ext,dom) and pid[:3]=="eq:": eq=pid[3:]
        for k,c in (("je",ext),("jd",dom),("jxe",ext),("jxd",dom)):
            for p in a.get(k) or []:
                if str(p.get("id"))==pid: eq,nom=c,p.get("nom")
    if not eq:          # match deja passe : le suivi garde les equipes et le nom de chaque joueur
        if pid[:3]=="eq:":
            r=DB.q("SELECT dom,ext FROM prev WHERE lg=? AND night=? AND (dom=? OR ext=?)",(lg,d,pid[3:],pid[3:]),"one")
            if r: dom,ext,eq=r[0],r[1],pid[3:]
        else:
            r=DB.q("SELECT nom,eq,opp,dom FROM pj WHERE lg=? AND mid=? AND pid=?",(lg,mid,pid),"one")
            if r: nom,eq=r[0],r[1]; dom,ext=(r[1],r[2]) if r[3] else (r[2],r[1])
    if not eq: return None
    def court(c):
        m=str(E_(c).get("nom") or c).split(" ")
        return m[-1] if lg=="nba" else " ".join(m if lg!="nhl" else m[-2:] if len(m)>1 and m[-2] in ("Maple","Blue","Red","Golden") else m[-1:])
    ph="" if pid[:3]=="eq:" else CJ_VISAGE%pid if lg=="nhl" else "https://a.espncdn.com/i/headshots/nba/players/full/%s.png"%pid if lg=="nba" else str((fiches_ligue(lg).get(pid) or {}).get("ph") or "")
    return {"n":nom or E_(eq).get("nom") or eq,"eq":eq,"sg":eq,"A":court(ext),"B":court(dom),"m":d+"|"+ext+"@"+dom,"h":h,"u":u,"lo":E_(eq).get("logo") or "","co":((cartes.COUL if cartes is not None else {}).get(lg) or {}).get(eq) or "#2b2a55","ph":ph if ph.startswith("https://") else ""}
def ev_tete(x,s=0.0):
    """La photo (ou le logo d'un club de foot) pour l'image d'un ticket, attendue s secondes au plus : seulement les petites images que le site sert deja."""
    lg,pid=x["lg"],x["pid"]; foot=lg not in LGS_H
    if lg=="tennis": return tennis.tete(pid[3:],x.get("sg"),s) if tennis is not None else None
    if pid[:3]=="eq:": return rapide.octets("espn.fc",pid[3:],s) if foot and pid!="eq:N" else None
    if foot: return FOOT.ev_photo(pid) if FOOT is not None else None
    if lg=="liiga": m=re.search(r"/(\d{4,12})\.png$",x["ph"]); return rapide.octets("liiga",m.group(1),s) if m else None
    return rapide.octets({"nhl":"nhle.com","nba":"espn.nba"}[lg],pid,s) if lg in ("nhl","nba") else None
def ev_res(L):
    """Les paris d'un ticket envoye : g (passe), p (rate), r (rembourse) ou None. Le meme controle que le carnet."""
    if carnet is None: return []
    H_=[x["lg"] in LGS_H for x in L]; C=["|".join((x["lg"] if h else "foot",x["d"],x["mid"],x["pid"],x["k"])) for x,h in zip(L,H_)]
    R=carnet.regle([c for c,h in zip(C,H_) if h],_nuit_prono,_pr_jambes,_res_pari)
    if FOOT is not None and not all(H_): R.update(carnet.regle([c for c,h in zip(C,H_) if not h],FOOT._nuit_prono,FOOT._fpr_jambes,FOOT._res_pari))
    return [R.get(c) for c in C]
if envoi is not None: envoi.init(ten=tennis_pronos,db=DB,connu=ev_connu,tete=ev_tete,res=ev_res,limite=rl_count,ajoute=rl_add,ip=client_ip)
# ---- aujourd'hui, tous les sports sur une page (jour.py) : les pronos deja prets, et la liste des joueurs pour chercher partout ----
def jr_pronos(lg):
    """Les pronos deja prets d'un sport, sans rien recalculer. Juste apres un demarrage : ceux enregistres avant l'arret."""
    if lg=="foot": return FOOT.jr_pronos() if FOOT is not None else []
    if {"nhl":lambda: _cache["d"],"khl":lambda: _kc["d"],"liiga":lambda: liiga is not None and liiga._lc["d"],"magnus":lambda: magnus is not None and magnus._lc["d"],"nba":lambda: nba is not None and nba._lc["d"],"tennis":lambda: tennis is not None and tennis._lc["d"]}[lg]() in (None,False): return []      # donnees de la ligue pas encore lues : on ne saurait pas nommer les joueurs
    if _prx[lg]["d"]: return [_prx[lg]["d"]]
    j=(datetime.now(FUSEAU)-timedelta(hours=5)).strftime("%Y-%m-%d")
    return [d for d in (_jl(r[0]) for r in DB.q("SELECT data FROM prono WHERE lg=? AND night>=? ORDER BY night LIMIT 2",(lg,j),"all") or []) if d]
_jrb={}
def jr_bilan(lg):
    """Le bilan d'un sport, relu au plus tous les quarts d'heure (il relit toutes les soirees gardees)."""
    if lg=="foot" and FOOT is None: return None
    v=_jrb.get(lg)
    if v and time.time()-v[0]<900: return v[1]
    d=FOOT.fpr_bilan() if lg=="foot" else pr_bilan(lg); _jrb[lg]=(time.time(),d); return d
def jr_poids(lg,D):
    """Les joueurs qui comptent le plus dans leur equipe (0 a 0,85) : ils passent en premier dans la recherche."""
    P=[p for v in list(_clc.values()) for z in ("sk","sx") for p in v[1].get(z) or []] if lg=="nhl" else [p for a in list(D.get("an") or [])+[g for d_ in D.get("av") or [] for g in d_.get("games") or []] for z in ("jd","je","jxd","jxe") for p in a.get(z) or []]
    if lg=="nba":          # la moyenne de points de la saison (un joueur blesse compte aussi)
        for i,x in list(getattr(nba._mem("9999"),"J",{}).items()):
            v=((x["s"][2]/float(x["n"])-8)/28.0) if x.get("n") else 0
            if v>0: yield str(i),round(min(0.85,v),2)
    for p in P:
        v=((p["mu"][2]-8)/28.0 if p.get("mu") else ((p.get("point") or 0)-20)/70.0) if p.get("id") else 0
        if v>0: yield str(p["id"]),round(min(0.85,v),2)
def jr_liste():
    """Toutes les equipes et tous les joueurs deja connus du site : (sport, ligue, p ou t, numero, nom, ligne du dessous, photo, logo, couleur, importance, equipe)."""
    for lg,nom in (("nhl","NHL"),("khl","KHL"),("liiga","Liiga"),("magnus","Ligue Magnus"),("nba","NBA")):
        D={"nhl":lambda: _cache["d"],"khl":lambda: (_kc["d"] or {}).get("K"),"liiga":lambda: liiga._lc["d"] if liiga is not None else None,"magnus":lambda: magnus._lc["d"] if magnus is not None else None,"nba":lambda: nba._lc["d"] if nba is not None else None}[lg]() or {}
        E=D.get("eq") or {}; C=(cartes.COUL if cartes is not None else {}).get(lg) or {}; top={}
        for k in ("poi","but","pas"):
            for i,p in enumerate((D.get(k) or [])[:20]): top[str(p.get("id"))]=max(top.get(str(p.get("id")),0),0.9-i*0.02)
        for i,v in jr_poids(lg,D): top[i]=max(top.get(i,0),v)
        for c,t in E.items(): yield (lg,lg,"t",str(c),t.get("nom") or str(c),"Équipe de "+nom,"",t.get("logo") or "",C.get(c) or "#2b2a55",0.95,str(c))
        for p in ([p for v in list(_ros.values()) for p in v[1]]+hors_effectif() if lg=="nhl" else list(fiches_ligue(lg).values())):
            i=str(p.get("id") or ""); c=p.get("t"); t=E.get(c) or {}
            if i and p.get("n"): yield (lg,lg,"p",i,p["n"],(t.get("nom") or str(c or ""))+", "+nom,CJ_VISAGE%i if lg=="nhl" else str(p.get("ph") or ""),t.get("logo") or "",C.get(c) or "#2b2a55",top.get(i,0),str(c or ""))
    if tennis is not None and tennis._lc["d"]: yield from tennis.pour_recherche()
    if FOOT is not None: yield from FOOT.jr_liste()
def jr_photos(L):
    """Les photos des joueurs de foot trouves (les autres sont deja dans la liste)."""
    F=[z for z in L if z[1]=="foot"]
    if not F or FOOT is None: return {}
    P=FOOT.photos_pour([z[4] for z in F]); return {(z[2],z[4]):("/foot/"+P[z[4]] if P[z[4]].startswith("ph/") else P[z[4]]) for z in F if P.get(z[4])}
if jour is not None: jour.init(pronos=jr_pronos,bilan=jr_bilan,pari=envoi._pari if envoi is not None else (lambda z: None),sec=envoi._sec if envoi is not None else (lambda u: 0),fuseau=FUSEAU,liste=jr_liste,photos=jr_photos,kv_get=lambda k:(_kv_get(k) or (None,))[0],kv_set=_kv_set)
gardiens.init(club=club_cached,journal=lambda i: _glog(i,_saison_nhl(),2)[0],effectif=lambda c: (_ros.get(c) or (0,[]))[1],khl=k_cached,magnus=magnus,equipes=lambda lg: ((_cache["d"] if lg=="nhl" else (magnus._lc["d"] if magnus is not None else None) if lg=="magnus" else (_kc["d"] or {}).get("K")) or {}).get("eq"))
def _tirs_liiga(i):
    S=liiga._lc["d"]["S"]; d=liiga.feuille(S,i,15); return tirs.liiga(liiga._get("/shotmap/%s/%s"%(S,i)),d.get("game") or {},(d.get("homeTeamPlayers") or [])+(d.get("awayTeamPlayers") or []))
def _tirs_magnus(i):
    m=(magnus._pg["d"] or {}).get(str(i)) or {}; F=magnus.detail(i,86400 if m.get("etat")=="FINAL" and (magnus._det.get(str(i)) or [0,{}])[1].get("et")=="FINAL" else 15)
    return tirs.magnus(F,magnus._chrono(F,1200 if m.get("gt")==3 else 300)[0] if F["et"]=="LIVE" else 0)
tirs.init(nhl=lambda i: tirs.nhl(getj(NHL+"/gamecenter/"+i+"/play-by-play",tries=1,timeout=10)),khl=lambda i: tirs.khl(kd(kget("/event_v2.json",{"id":i,"locale":"en"}))),
    liiga=_tirs_liiga if liiga is not None else None,magnus=_tirs_magnus if magnus is not None else None)
# ---- la barre de recherche qui repond (reponses.py) : les memes donnees que les pages, rien de plus ----
def rp_pret(s):
    """Ce sport est-il deja lu ? (apres un demarrage, ils arrivent un par un)"""
    return {"nhl":lambda: _cache["d"],"khl":lambda: _kc["d"],"liiga":lambda: liiga is not None and liiga._lc["d"],"magnus":lambda: magnus is not None and magnus._lc["d"],"nba":lambda: nba is not None and nba._lc["d"],"tennis":lambda: tennis is not None and tennis._lc["d"],"foot":lambda: FOOT is not None and any(FOOT.E[x].m for x in FOOT.LG_DOM)}[s]() not in (None,False)
def rp_donnees(s): return _pr_donnees(s) if s!="foot" and rp_pret(s) else {}
def rp_avenir(s):
    if s!="nhl": return rp_donnees(s).get("av") or []
    if _av["d"] is None: rapide.a_cote("avenir",avenir_cached)
    return _av["d"] or []
def rp_loin(s):
    """Les matchs d'apres les journees calculees : [(domicile, exterieur, heure)], du plus tot au plus tard."""
    return (SEM.get(s) if s in ("nhl","khl") else {"liiga":liiga,"magnus":magnus,"nba":nba}[s].SEM if {"liiga":liiga,"magnus":magnus,"nba":nba}.get(s) is not None else None) or [] if s!="tennis" else []
def rp_live(s):
    f={"nhl":get_scores_cached,"khl":k_live,"liiga":liiga.live if liiga is not None else None,"magnus":magnus.live if magnus is not None else None,"nba":nba.live if nba is not None else None,"tennis":tennis.live if tennis is not None else None}.get(s)
    return (f() or []) if f and rp_pret(s) else []
def rp_uo(s):
    """Les vraies cotes lues ce jour-la : {match: {joueur ou equipe: [cotes]}}"""
    if s=="nhl": return ub_table(_pr_soiree("nhl")) or {}
    if s=="tennis": return tennis_pronos.table() if tennis is not None else {}
    if s!="foot" or FOOT is None: return {}
    return FOOT.rp_uo() or {}
def rp_fiche(s,lg,pid):
    if s=="foot": return FOOT.joueur(lg,pid) if FOOT is not None else None
    f={"nhl":player_cached,"khl":k_player_detail,"liiga":liiga.joueur if liiga is not None else None,"magnus":magnus.joueur if magnus is not None else None,"nba":nba.joueur if nba is not None else None,"tennis":tennis.joueur if tennis is not None else None}[s]
    return f(pid) if f else None
def rp_coach(s,eq,mid=""):
    """L'entraineur d'une equipe : NHL (la page de son match) et NBA (l'effectif). Au foot, la source n'est pas a jour : on ne le donne pas."""
    if s=="nba": return (nba.effectif(eq,attendre=False) or {}).get("coach") if nba is not None else None
    if s!="nhl" or not re.match(r"^20\d{8}$",str(mid)): return None
    g=(getj(NHL+"/gamecenter/"+str(mid)+"/right-rail",tries=1,timeout=4) or {}).get("gameInfo") or {}; L=[M for M in reponses.matchs("nhl") if M["id"]==str(mid)]
    return pname((g.get("awayTeam" if L[0]["A"]["c"]==eq else "homeTeam") or {}).get("headCoach")) if L else None
def rp_tops_gardiens(s):
    """Les meilleurs gardiens au % d'arrets : [{id,n,c,pa,ph}]. NHL : le classement officiel (seulement ceux qui jouent assez) ; KHL : les effectifs deja lus."""
    if s=="nhl":
        j=getj(NHL+"/goalie-stats-leaders/current?categories=savePctg&limit=5",tries=1,timeout=5) or {}
        return [{"id":x["id"],"n":(pname(x.get("firstName"))+" "+pname(x.get("lastName"))).strip(),"c":x.get("teamAbbrev") or "","pa":round(100*float(x["value"]),1),"ph":x.get("headshot") or ""} for x in j.get("savePctg") or [] if x.get("id") and x.get("value")]
    if s not in ("khl","magnus") or not rp_pret(s): return []
    L=[g for c in (_pr_donnees(s).get("eq") or {}) for g in [dict(g,c=c) for g in gardiens.equipe(s,c) or []] if g.get("pa")]; m=max([g["mj"] for g in L] or [0])
    return sorted((g for g in L if g["mj"]>=m*0.4),key=lambda g:-g["pa"])[:5]
def rp_tops_club(s,lg,c,k):
    """Les meilleurs d'une equipe depuis le debut de la saison : [(numero, nom, total, matchs)], k : b buts, a passes, p points."""
    if s=="nhl": i={"b":"_g","a":"_a"}.get(k,"pts"); L=[(p["id"],p.get("nom") or "?",int(p.get(i) or 0),int(p.get("_gp") or 0)) for p in (club_cached(c) or {}).get("sk") or [] if p.get("id")]
    elif s=="foot": F=FOOT; i=7 if k=="a" else 6; L=[(r[0],r[1],r[i] if k!="p" else r[6]+r[7],r[8]) for r in F.joueurs_index() if r[2]==lg and str(r[3])==c]
    elif s=="liiga": n={v:x for x,v in {t.split(":")[0]:v for t,v in (liiga.cached() or {}).get("codes",{}).items()}.items()}.get(c); L=[(p.get("playerId"),liiga._nom(p),int(p.get("goals") or 0) if k=="b" else int(p.get("assists") or 0) if k=="a" else int(p.get("goals") or 0)+int(p.get("assists") or 0),int(p.get("playedGames") or p.get("games") or 0)) for p in liiga.stats_joueurs(liiga.cached()["S"]) if n and str(p.get("teamId"))==n and not p.get("goalkeeper")]
    elif s=="magnus": L=magnus.tops_club(c,k) if magnus is not None else []
    elif s=="nba": i={"r":3,"a":4,"3":5}.get(k,2); L=[(q,x["nm"],round(x["s"][i]/float(x["n"]),1),x["n"]) for q,x in list(getattr(nba._mem("9999"),"J",{}).items()) if nba.CODE.get(x.get("eq"))==c and (x.get("n") or 0)>3]
    elif s=="khl": L=[(p["id"],p.get("n") or "?",int(p.get("g") or 0) if k=="b" else int(p.get("a") or 0) if k=="a" else int(p.get("g") or 0)+int(p.get("a") or 0),next((int(x.get("v") or 0) for x in p.get("stats") or [] if x.get("id")=="gp"),0)) for p in ((_kc["d"] or {}).get("players") or {}).values() if p.get("t")==c and p.get("pos")!="G"]
    else: return []
    return sorted(((str(a),b,v,g) for a,b,v,g in L if v),key=lambda z:(-z[2],z[3]))[:5]
def rp_blesses(s,eq):
    if s=="nba": return nba.blesses_equipe(eq) if nba is not None else []
    return compos.blesses_equipe(s,eq) if compos is not None and s in ("nhl","liiga") else []
def rp_pepites():
    if recap_pep is None: return {}
    return {"h":recap_pep.servir("h",pepites_hockey),"f":recap_pep.servir("f",FOOT.pepites_foot) if FOOT is not None else None}
if reponses is not None and reponses.ia is not None: reponses.ia.init(kv_get=_kv_get,kv_set=_kv_set,limite=rl_count,ajoute=rl_add)      # le bot IA : eteint sans cle
if reponses is not None and jour is not None and envoi is not None:
    reponses.init(ten=tennis_pronos,cinq=lambda c: (club_cached(c) or {}).get("last5"),coach=rp_coach,tops_gardiens=rp_tops_gardiens if gardiens is not None else None,tops_club=rp_tops_club,identite=lambda pid: FOOT.identite(pid) if FOOT is not None else None,loin=rp_loin,pret=rp_pret,donnees=rp_donnees,avenir=rp_avenir,live=rp_live,uo=rp_uo,fiche=rp_fiche,blesses=rp_blesses,pepites=rp_pepites,hier=lambda s: hier(s) if s!="foot" and rp_pret(s) else None,pronos=jr_pronos,bilan=jr_bilan,
                  absent=lambda f: FOOT.al_absent(f) if f["lg"] not in LGS_H and FOOT is not None else al_absent(f),buts=lambda s: al_buts_foot() if s=="foot" else al_buts_hockey((s,)),
                  gardiens=lambda s,lg,c: (FOOT.gardiens_de(lg,c) if FOOT is not None else []) if s=="foot" else gardiens.equipe(lg,c),foot=lambda: FOOT,photos=jr_photos,pari=envoi._pari,sec=envoi._sec,fuseau=FUSEAU,
                  nba_pct=nba_pronos.pct if nba is not None else None,limite=rl_count,ajoute=rl_add,ip=client_ip)
    mieux.init(reponses,tennis_pronos); arret.init(reponses,tennis_pronos)
else: reponses=None
def al_en_cours(): return _nhl_live() or _khl_live() or _liiga_live() or _mag_live() or _nba_live() or _ten_live() or (FOOT is not None and FOOT.al_en_cours())
if alertes is not None:
    alertes.veille.init(ten=tennis_pronos,pari=envoi._pari if envoi is not None else (lambda z: None),res=ev_res,nba=al_nba,sec=envoi._sec if envoi is not None else (lambda u: 0))
    alertes.init(db=DB,kv_get=_kv_get,kv_set=_kv_set,post=lambda *a,**k: requests.post(*a,**k),fuseau=FUSEAU,buts_hockey=al_buts_hockey,buts_foot=al_buts_foot,absent_hockey=al_absent,absent_foot=lambda f: FOOT.al_absent(f) if FOOT is not None else None,en_cours=al_en_cours)
    alertes.rdv.init(reponses,pronos=jr_pronos,garde=lambda s,d: _nuit_prono(s,d) if s!="foot" else FOOT._nuit_prono("foot",d) if FOOT is not None else None,res=ev_res,complet=jour._complet if jour is not None else (lambda s,D,x: None),sec=envoi._sec if envoi is not None else (lambda u: 0),fuseau=FUSEAU,pret=rp_pret)
if demandes is not None:
    demandes.init(db=DB,kv_get=_kv_get,kv_set=_kv_set,alertes=alertes,admin=is_admin,limite=rl_count,ajoute=rl_add,ip=client_ip)
# ---- la carte du jour (cartes.py) : un joueur different chaque matin, avec une vraie photo ----
# joueurs qui viennent de changer d'equipe : la NHL met une photo d'arena vide a la place (une par equipe), on les reconnait
CJ_ARENE={"5357ba97","2511c6f8","2998288c","0ffeda09","b1e06d78","d044b10b","08c0e98d","9fb394d4","6269e2a9","257ba056","eaec14f1","baf36abb","aa7908da","ee7966a1","7ab09bc9","4f3575e0"}
CJ_CADRE={"8478402":"100%","8483515":"19%","8481540":"26%","8478398":"31%","8476460":"29%","8479314":"76%","8477934":"66%","8477956":"56%"}      # photos ou le joueur n'est pas au milieu
CJ_ACT="https://assets.nhle.com/mugs/actionshots/1296x729/%s.jpg"; CJ_VISAGE="https://assets.nhle.com/mugs/nhl/latest/%s.png"
def avec_carte(lg,D):
    """Les donnees de la ligue + sa carte du jour (sans toucher aux donnees gardees en memoire)."""
    if cartes is None or not isinstance(D,dict): return D
    c=cartes.carte(lg); p=photos_ligue(lg,D) if lg in ("khl","liiga") else None
    if not c and not p: return D
    D=dict(D)
    if c: D["cj"]=dict(c,op=CJ_CADRE[str(c.get("id"))]) if lg=="nhl" and not c.get("op") and str(c.get("id")) in CJ_CADRE else c
    if p: D["ph"]=p
    return D
_phl={}
def photos_ligue(lg,D):
    """KHL et Liiga : la photo de chaque joueur des matchs affiches, {b: debut commun des adresses, m: {joueur: fin}} (en NHL l'adresse se deduit du numero du joueur)."""
    try:
        k=(id(D),D.get("maj")); c=_phl.get(lg)
        if c and c[0]==k: return c[1]
        U=fiches_ligue(lg); ids={str(p.get("id")) for a in list(D.get("an") or [])+[g for d_ in D.get("av") or [] for g in d_.get("games") or []] for z in ("jd","je","jxd","jxe") for p in a.get(z) or []}
        M={i:str((U.get(i) or {}).get("ph") or "") for i in ids}; M={i:u for i,u in M.items() if u.startswith("https://")}
        b=os.path.commonprefix(list(M.values())) if len(M)>1 else ""
        if lg=="liiga": rapide.liiga_photos((p or {}).get("ph") for p in U.values())
        r={"b":b,"m":{i:u[len(b):] for i,u in M.items()}} if M else None
        _phl[lg]=(k,r); return r
    except Exception as e: print("photos",lg,type(e).__name__,e); return None
def photos_legeres():
    """Prepare a l'avance les petites photos des pages d'accueil (les autres se font quand quelqu'un les regarde)."""
    L=[]; N=_cache.get("d") or {}; LI=(liiga._lc.get("d") if liiga is not None else None) or {}
    if LI: rapide.liiga_photos((p or {}).get("ph") for p in fiches_ligue("liiga").values())
    def matchs(D,av): return list(D.get("an") or [])+[g for d_ in (av or [])[:2] for g in d_.get("games") or []]
    for src,D,av in (("nhle.com",N,_av.get("d")),("liiga",LI,LI.get("av"))):
        num=(lambda p: re.sub(r"^.*/(\d+)\.png$",r"\1",str(p.get("photo") or p.get("ph") or ""))) if src=="liiga" else (lambda p: str(p.get("id") or ""))
        F=fiches_ligue("liiga") if src=="liiga" else {}
        for k in ("poi","but","pas"): L+=[(src,num(p)) for p in (D.get(k) or [])[:10]]
        J=[a.get(z) or [] for a in matchs(D,av) for z in ("jd","je")]
        for i in range(8): L+=[(src,num(F.get(str(j[i].get("id"))) or {} if F else j[i])) for j in J if len(j)>i]
    NB=(nba._lc.get("d") if nba is not None else None) or {}
    for k in ("poi","but","pas","tro"): L+=[("espn.nba",str(p["id"])) for p in (NB.get(k) or [])[:10]]
    J=[a.get(z) or [] for a in matchs(NB,NB.get("av")) for z in ("jd","je")]; L+=[("espn.nba",str(j[i]["id"])) for i in range(5) for j in J if len(j)>i]
    if magnus is not None: L+=[("magnus",x) for x in magnus.CLUBS]
    try: L+=[("espn.fc",x) for x in FOOT.logos_utiles()]
    except Exception as e: print("logos foot",type(e).__name__)
    return rapide.prepare(list(dict.fromkeys(L))[:680])
def fiches_ligue(lg):
    """KHL et Liiga : {joueur: {ph, no}}."""
    if lg=="khl": return {str(k):p for k,p in ((_kc.get("d") or {}).get("players") or {}).items()}
    if lg=="nba": return {str(p["id"]):p for p in nba.joueurs() or []} if nba is not None and nba._lc.get("d") is not None else {}
    m=_mod(lg)
    return {str(p.get("id")):p for p in m.joueurs() or []} if m is not None and m._lc.get("d") is not None else {}
def cj_joueurs(lg,j):
    """Les candidats : les plus fortes chances de point de la journee, sinon les meilleurs buteurs de la saison."""
    if lg=="nhl": D=_cache.get("d"); av=(avenir_cached() or []) if D else []; fiche={}
    elif lg=="khl":
        kc=_kc.get("d"); D=kc["K"] if kc else None; av=(D or {}).get("av") or []; fiche=fiches_ligue(lg) if D else {}
    elif lg=="nba": D=nba._lc.get("d") if nba is not None else None; av=(D or {}).get("av") or []; fiche=fiches_ligue(lg) if D else {}
    else:
        D=liiga.cached() if liiga is not None and liiga._lc.get("d") is not None else None; av=(D or {}).get("av") or []; fiche=fiches_ligue(lg) if D else {}
    if not D: return []
    G=[a for a in D.get("an") or [] if (a.get("night") or D.get("night"))==j]+[a for d_ in av if d_.get("date")==j for a in d_.get("games") or []]
    L={}
    for a in G:
        for k,eq,opp,dom in (("jd",a["dom"],a["ext"],1),("je",a["ext"],a["dom"],0)):
            for p in a.get(k) or []:
                if p.get("id") and p.get("point") is not None and not p.get("ab"):
                    L[str(p["id"])]={"id":p["id"],"n":p["nom"],"eq":eq,"opp":opp,"dom":dom,"pt":p["point"],"h":a.get("heure"),"j":j}
                    if lg=="nba": L[str(p["id"])].update(sl=p["sl"][2],mu=p["mu"][2])      # « 25 points ou plus : 58 % »
    L=sorted(L.values(),key=lambda x:-(x.get("mu") or x["pt"]))[:40]; cb_="poi" if lg=="nba" else "but"
    B={str(b["id"]):b.get("val") for b in D.get(cb_) or [] if b.get("id")}
    for x in L: x["but"]=B.get(str(x["id"]))
    if not L: L=[{"id":b["id"],"n":(str(b.get("prenom") or "")+" "+str(b.get("nom") or "")).strip(),"eq":b.get("eq"),"but":b.get("val")} for b in D.get(cb_) or [] if b.get("id")]
    for x in L:
        f=fiche.get(str(x["id"])) or {}; u=f.get("ph")
        if lg!="nhl": x["ph"]=[u] if str(u or "").startswith("https://") else []; x["no"]=f.get("no")
    return L
def cj_photo(lg,L):
    """NHL : la photo de match de la NHL. Liiga : celle de la ligue. KHL : une photo libre de Wikipedia si elle existe (une seule demande par jour)."""
    if lg=="nhl":
        for x in L[:8]:
            try: r=reseau.head(CJ_ACT%x["id"],headers={"User-Agent":"Mozilla/5.0 (compatible; HockeyAnalyzer/1.0)"},timeout=8,allow_redirects=False); ok=r.status_code==200 and str(r.headers.get("etag") or "").strip('W/"')[:8] not in CJ_ARENE
            except Exception: ok=False
            if ok: x["ph"]=[CJ_ACT%x["id"],CJ_VISAGE%x["id"]]; x["op"]=CJ_CADRE.get(str(x["id"])); break
        else: x=L[0]; x["ph"]=[CJ_VISAGE%x["id"]]
        try: x["no"]=next((p["no"] for p in roster(x["eq"]) if str(p["id"])==str(x["id"])),None)      # le numero du maillot, en grand dans les tribunes
        except Exception: pass
        return x
    if lg in ("liiga","nba"): return next((x for x in L if x["ph"]),None)
    if FOOT is None: return None
    noms={" ".join(x["n"].split()[1:]+x["n"].split()[:1]):x for x in L[:40]}      # « Bailey Justin » -> « Justin Bailey »
    try: q,base=FOOT._wk_get("en",{"titles":"|".join(noms),"redirects":"1","prop":"pageimages|description","piprop":"thumbnail","pithumbsize":"500","pilimit":"50"}); q=q.get("query") or {}
    except Exception as e: print("carte du jour KHL : pas de photo",str(e)[:80]); return None
    vers={}
    for k in ("normalized","redirects"):
        for z in q.get(k) or []: vers[z.get("from")]=z.get("to")
    P={p.get("title"):p for p in q.get("pages") or [] if isinstance(p,dict)}
    for n,x in noms.items():
        t=vers.get(n,n); p=P.get(vers.get(t,t)) or {}; u=(p.get("thumbnail") or {}).get("source")
        if u and FOOT._img_ok(u) and "ice hockey" in str(p.get("description") or "").lower(): x["ph"]=[u]+x["ph"]; x["pg"]=FOOT._wk_page(base,p); return x
    return None
if cartes is not None: cartes.init(("nhl","khl","liiga","nba"),fuseau=FUSEAU,kv_get=lambda k:(_kv_get(k) or (None,))[0],kv_set=_kv_set,joueurs=cj_joueurs,photo=cj_photo)
def robot_mini():
    if ROBOT is None: return {"ok":False,"txt":"Robot anti-veille absent : ajoute robot.py sur GitHub à côté de serveur.py."}
    e=ROBOT.etat_json(); p=e["ping"]
    if not e["url"]: return {"ok":False,"txt":"Robot actif, mais l'adresse publique du site est inconnue (normal en local)."}
    if p["n"]==0: return {"ok":True,"txt":"Robot anti-veille actif : première visite dans moins d'une minute."}
    if p["res"]=="OK": return {"ok":True,"txt":"Robot anti-veille actif : le site reste éveillé (dernière visite "+ROBOT._ilya(p["t"])+")."}
    return {"ok":False,"txt":"Robot anti-veille : dernière visite ratée ("+str(p["res"])[:60]+"), nouvel essai sous 1 min."}
ROBOT=None; ROBOT_ERR=""
try:
    try: _ici=os.path.dirname(os.path.abspath(__file__))
    except NameError: _ici=os.getcwd()
    if _ici not in sys.path: sys.path.insert(0,_ici)
    import robot as ROBOT
    ROBOT.demarrer([
        ("Scores NHL en direct",get_scores_cached,lambda: 12 if _nhl_live() else 60,0),
        ("Matchs NHL du jour et analyses",lire_et_ecrire("nhl",get_data_cached),150,3),
        ("Classement NHL",get_standings_cached,120,8),
        ("Matchs NHL à venir",avenir_cached,600,25),
        ("Données KHL",lire_et_ecrire("khl",k_cached),240,45),
        ("Scores KHL en direct",k_live,lambda: 27 if _khl_live() else 120,70),
        ("Données Liiga",lire_et_ecrire("liiga",liiga.cached if liiga else (lambda: None)),300,55),
        ("Scores Liiga en direct",(liiga.live if liiga else (lambda: None)),lambda: 25 if _liiga_live() else 150,80),
        ("Données Ligue Magnus",lire_et_ecrire("magnus",magnus.cached if magnus else (lambda: None)),300,58),
        ("Scores Ligue Magnus en direct",(magnus.live if magnus else (lambda: None)),lambda: 25 if _mag_live() else 150,83),
        ("Feuilles de match Ligue Magnus",(magnus.tour if magnus else (lambda: None)),1200,105),
        ("Suivi des pronostics",suivi,420,130),
        ("Données NBA",(lire_et_ecrire("nba",nba.cached) if nba is not None else (lambda: None)),300,60),
        ("Scores NBA en direct",(nba.live if nba is not None else (lambda: None)),lambda: 14 if _nba_live() else 90,85),
        ("Effectifs NBA",(nba.effectifs_tour if nba is not None else (lambda: None)),420,95),
        ("Mémoire NBA (matchs terminés)",(nba_memoire.tour if nba is not None else (lambda: None)),900,230),
        ("Données tennis",(lire_et_ecrire("tennis",tennis.cached) if tennis is not None else (lambda: None)),300,65),
        ("Scores tennis en direct",(tennis.live if tennis is not None else (lambda: None)),lambda: 13 if _ten_live() else 60,90),
        ("Classements mondiaux du tennis",(tennis.robot if tennis is not None else (lambda: None)),10800,240),
        ("Compositions officielles NHL",nc_veille,nc_veille_pas,100),
        ("Blessés NHL",(compos.nhl_blesses if compos else (lambda: None)),1200,160),
        ("Fiches joueurs NHL",players_index,1800,12 if nhl_match is not None else 100),
        ("Mémoire NHL (matchs terminés)",(nhl_memoire.maj if nhl_match is not None else (lambda: None)),600,75),
        ("Mémoire KHL, Liiga et Ligue Magnus (matchs terminés)",(kl_memoire.tour if kl_memoire is not None else (lambda: None)),900,200),
        ("Fiches joueurs KHL",k_players_index,1800,140),
        ("Photos légères",photos_legeres,600,35),
        ("Pages foot prêtes",lambda: FOOT.pages_pretes(),lambda: FOOT.pages_pretes_pas(),40),
        ("Carte du jour",(lambda: [cartes.carte(x) for x in ("nhl","khl","liiga","nba")] if cartes is not None else None),240,170),
        ("Page Aujourd'hui (tous les sports)",(jour.tour if jour is not None else (lambda: None)),(jour.pas if jour is not None else 3600),30),
        ("Alertes des joueurs suivis",(alertes.tour if alertes is not None else (lambda: None)),(alertes.pas if alertes is not None else 3600),110),
    ])
except ImportError:
    ROBOT=None; ROBOT_ERR="Le fichier robot.py n'est pas sur GitHub à côté de serveur.py : ajoute-le pour que le site ne s'endorme plus."
    print("Robot anti-veille : absent (ajoute robot.py a cote de serveur.py)")
except Exception as e:
    ROBOT=None; ROBOT_ERR="Le robot n'a pas pu démarrer : "+str(e)[:200]
    print("Robot anti-veille KO:",type(e).__name__,e)
# ===================== SITE FOOT (fichiers foot_*.py a cote de serveur.py) =====================
# Le foot s'ouvre a l'adresse /foot/ de ce meme site : un seul service Render pour les deux sports.
H_SITE=H
try:
    import foot_serveur as FOOT
    FOOT.demarrer_commun("/foot",robot_mini)
    H_SITE=FOOT.aiguilleur(H)
    print("Site foot : branche sur /foot/")
except ImportError as e:
    print("Site foot : absent (ajoute foot_serveur.py, foot_page.py et foot_design.py a cote de serveur.py)",e)
except Exception as e:
    print("Site foot KO :",type(e).__name__,e)
print("Serveur lance sur le port",PORT,"(multi-connexions)")
try:
    import econome     # a l'arret (mise en ligne, redemarrage) : derniere copie envoyee a Neon
    if econome.installer_arret(): print("Mode econome : derniere copie envoyee a Neon a chaque arret")
except ImportError: econome=None
try:
    import anciennes     # une seule fois : les donnees de l'ancienne base (4 au 20 decembre 2026), sans rien ecraser
    def _anc_suite(D):
        """Les soirees remises mais jamais jugees le sont tout de suite ; les resumes gardes en memoire sont refaits."""
        for lg_ in ("nhl","khl","liiga"): safe(pr_regle,lg_,"2026-12-01")
        for c_ in (_h2s,_prj,_pj_cache): c_.clear()
        for z in _prb.values(): z["t"]=0.0
        if recap_pep is not None: recap_pep._c.clear()
    anciennes.boucle(DB,ADMIN_USER,_anc_suite)
except ImportError: pass
if menage is not None: menage.surveiller(getattr(econome,"vite",None))      # memoire trop haute : menage, puis sauvegarde de precaution
with socketserver.ThreadingTCPServer(("0.0.0.0",PORT),H_SITE) as s:
    s.serve_forever()
