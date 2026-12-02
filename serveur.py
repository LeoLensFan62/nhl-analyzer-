import http.server, socketserver, requests, math, json, time, sys, os, threading, re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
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
def club_data(team):
    res={"sk":[],"g":None,"last5":[]}
    try:
        d=requests.get("https://api-web.nhle.com/v1/club-stats/"+team+"/now",timeout=25).json()
        out=[]
        for s in d.get("skaters",[]):
            gp=s.get("gamesPlayed",0)
            if gp<=0: continue
            g=s.get("goals",0); a=s.get("assists",0); pts=s.get("points",0)
            out.append({"nom":(txt(s.get("firstName"),"")+" "+txt(s.get("lastName"),"")).strip(),"pts":pts,"pos":s.get("positionCode",""),"but":round((1-math.exp(-(g/gp)))*100),"passe":round((1-math.exp(-(a/gp)))*100),"point":round((1-math.exp(-(pts/gp)))*100)})
        fwd=[p for p in out if p["pos"]!="D"]; dfn=[p for p in out if p["pos"]=="D"]
        fwd.sort(key=lambda z:z["pts"],reverse=True); dfn.sort(key=lambda z:z["pts"],reverse=True)
        tr=["1er trio","2e trio","3e trio","4e trio","-"]; pa=["1re paire","2e paire","3e paire","-"]
        sk=[]
        for i,p in enumerate(fwd[:12]): p["poste"]="Att, "+tr[min(i//3,4)]; sk.append(p)
        for i,p in enumerate(dfn[:6]): p["poste"]="Def, "+pa[min(i//2,3)]; sk.append(p)
        res["sk"]=sk
        gl=None
        for go in d.get("goalies",[]):
            if gl is None or go.get("gamesPlayed",0)>gl.get("gamesPlayed",0): gl=go
        if gl is not None:
            res["g"]={"nom":(txt(gl.get("firstName"),"")+" "+txt(gl.get("lastName"),"")).strip(),"arret":gl.get("savePercentage") or gl.get("savePctg") or 0,"gaa":gl.get("goalsAgainstAverage") or gl.get("goalsAgainstAvg") or 0}
    except Exception:
        pass
    try:
        sch=requests.get("https://api-web.nhle.com/v1/club-schedule-season/"+team+"/now",timeout=25).json().get("games",[])
        fin=[g for g in sch if g.get("gameState") in ("OFF","FINAL")]
        fin.sort(key=lambda g:g.get("gameDate",""))
        for g in fin[-5:]:
            ht=g.get("homeTeam",{}) or {}; at=g.get("awayTeam",{}) or {}
            if txt(ht.get("abbrev"))==team:
                ts=ht.get("score",0); osc=at.get("score",0); opp=txt(at.get("abbrev"),"?")
            else:
                ts=at.get("score",0); osc=ht.get("score",0); opp=txt(ht.get("abbrev"),"?")
            res["last5"].append({"opp":opp,"ts":ts,"os":osc,"win":ts>osc})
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
            r=requests.get(url,timeout=timeout,headers=UA)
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
    fin.sort(key=lambda g:(g.get("gameDate",""),g.get("startTimeUTC","")))
    out=[]
    for g in fin[-10:]:
        ht=g.get("homeTeam") or {}; at=g.get("awayTeam") or {}
        home=(pname(ht.get("abbrev"))==team)
        me,op=(ht,at) if home else (at,ht)
        tS=me.get("score",0) or 0; oS=op.get("score",0) or 0
        lpt=((g.get("gameOutcome") or {}).get("lastPeriodType") or "")
        out.append({"id":g.get("id"),"eid":None,"date":(g.get("gameDate") or "")[:10],"opp":pname(op.get("abbrev")) or "?","home":home,"tS":tS,"oS":oS,"win":tS>oS,"fin":lpt if lpt in ("OT","SO") else "","goals":[],"pens":[],"shots":None,"pp":None,"det":False,"dsrc":""})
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
        me=None; op=None
        for c in comp.get("competitors") or []:
            if e2n((c.get("team") or {}).get("abbreviation"))==team: me=c
            else: op=c
        if not me or not op: continue
        tS=escore(me); oS=escore(op)
        lab=((st.get("shortDetail") or "")+" "+(st.get("detail") or "")).upper()
        w=me.get("winner")
        out.append({"id":None,"eid":str(ev.get("id") or comp.get("id") or ""),"date":espn_date(ev.get("date") or comp.get("date")),"opp":e2n((op.get("team") or {}).get("abbreviation")) or "?","home":me.get("homeAway")=="home","tS":tS,"oS":oS,"win":bool(w) if w is not None else tS>oS,"fin":"SO" if "SO" in lab else ("OT" if "OT" in lab else ""),"goals":[],"pens":[],"shots":None,"pp":None,"det":False,"dsrc":""})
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
def get_scores():
    gs=requests.get("https://api-web.nhle.com/v1/score/now",timeout=20).json().get("games",[])
    out=[]
    for m in gs:
        at=m.get("awayTeam",{}) or {}; ht=m.get("homeTeam",{}) or {}
        buts=[]
        for go in m.get("goals",[]) or []:
            nm=txt(go.get("name")) if go.get("name") else (txt(go.get("firstName"),"")+" "+txt(go.get("lastName"),"")).strip()
            pa=[]
            for a in go.get("assists",[]) or []:
                an=txt(a.get("name")) if a.get("name") else (txt(a.get("firstName"),"")+" "+txt(a.get("lastName"),"")).strip()
                if an and an!="?": pa.append(an)
            buts.append({"eq":txt(go.get("teamAbbrev"),""),"j":nm,"a":pa,"per":go.get("period",""),"t":go.get("timeInPeriod","")})
        out.append({"ext":txt(at.get("abbrev"),"?"),"dom":txt(ht.get("abbrev"),"?"),"se":at.get("score",0),"sd":ht.get("score",0),"etat":m.get("gameState",""),"per":m.get("period",0),"clock":((m.get("clock") or {}).get("timeRemaining","")),"goals":buts})
    return out
def get_data():
    st=requests.get("https://api-web.nhle.com/v1/standings/now",timeout=30).json().get("standings",[])
    sc=requests.get("https://api-web.nhle.com/v1/schedule/now",timeout=30).json().get("gameWeek",[])
    try: ld=requests.get("https://api-web.nhle.com/v1/skater-stats-leaders/current?categories=goals,assists&limit=12",timeout=30).json()
    except Exception: ld={}
    eq={}
    for e in st:
        ab=txt(e.get("teamAbbrev"),"?"); gp=e.get("gamesPlayed",0)
        logo=e.get("teamLogo","") or ("https://assets.nhle.com/logos/nhl/svg/"+ab+"_light.svg")
        eq[ab]={"nom":txt(e.get("teamName"),ab),"logo":logo,"gp":gp,"v":e.get("wins",0),"d":e.get("losses",0),"dp":e.get("otLosses",0),"pts":e.get("points",0),"bpm":(e.get("goalFor",0)/gp) if gp>0 else 0,"bcm":(e.get("goalAgainst",0)/gp) if gp>0 else 0,"l10v":e.get("l10Wins",0),"l10d":e.get("l10Losses",0),"l10dp":e.get("l10OtLosses",0),"serie":(e.get("streakCode","") or "")+str(e.get("streakCount","")),"last5":[]}
    games=[]
    for j in sc:
        if j.get("games"): games=j["games"]; break
    base=[]
    for g in games:
        dom=(g.get("homeTeam") or {}).get("abbrev"); ext=(g.get("awayTeam") or {}).get("abbrev")
        if dom not in eq or ext not in eq: continue
        iso=g.get("startTimeUTC",""); heure=iso
        try: heure=datetime.fromisoformat(iso.replace("Z","+00:00")).astimezone(FUSEAU).strftime("%H:%M")
        except Exception: pass
        base.append((dom,ext,heure))
    teams=set()
    for dom,ext,h in base: teams.add(dom); teams.add(ext)
    cl={}
    if teams:
        with ThreadPoolExecutor(max_workers=8) as exe:
            fu={t:exe.submit(club_data,t) for t in teams}
            for t in fu: cl[t]=fu[t].result()
    for ab in cl:
        if ab in eq: eq[ab]["last5"]=cl[ab].get("last5",[])
    def ff(t): return 1+(((t["l10v"]*2+t.get("l10dp",0))/20.0)-0.5)*0.3
    an=[]
    for dom,ext,heure in base:
        d=eq[dom]; x=eq[ext]
        gd=cl.get(dom,{}).get("g"); ge=cl.get(ext,{}).get("g")
        xd=round(((d["bpm"]+x["bcm"])/2+0.3)*ff(d)*gfactor(ge),1)
        xe=round(((x["bpm"]+d["bcm"])/2)*ff(x)*gfactor(gd),1)
        an.append({"dom":dom,"ext":ext,"heure":heure,"pd":proba(xd,xe),"xd":xd,"xe":xe,"jd":cl.get(dom,{}).get("sk",[]),"je":cl.get(ext,{}).get("sk",[]),"gd":gd,"ge":ge})
    def lead(c): return [{"nom":txt(p.get("lastName"),"?"),"prenom":txt(p.get("firstName"),""),"eq":txt(p.get("teamAbbrev"),""),"val":p.get("value",0),"photo":p.get("headshot","")} for p in ld.get(c,[])]
    return {"eq":eq,"an":an,"but":lead("goals"),"pas":lead("assists"),"live":get_scores_cached(),"maj":datetime.now(FUSEAU).strftime("%d/%m %H:%M")}

_sc={"t":0.0,"d":None,"ok":True}
_lk_sc=threading.Lock()
def get_scores_cached():
    if _sc["d"] is not None and time.time()-_sc["t"]<10: return _sc["d"]
    if not _lk_sc.acquire(blocking=(_sc["d"] is None)): return _sc["d"]
    try:
        if _sc["d"] is not None and time.time()-_sc["t"]<10: return _sc["d"]
        try:
            _sc["d"]=get_scores(); _sc["t"]=time.time(); _sc["ok"]=True
        except Exception as e:
            print("scores KO:",e)
            _sc["ok"]=False; _sc["t"]=time.time()-7
            if _sc["d"] is None: _sc["d"]=[]
        return _sc["d"]
    finally:
        _lk_sc.release()
def get_standings_light():
    try:
        st=requests.get("https://api-web.nhle.com/v1/standings/now",timeout=20).json().get("standings",[])
    except Exception:
        return []
    return [{"ab":txt(e.get("teamAbbrev"),"?"),"v":e.get("wins",0),"d":e.get("losses",0),"dp":e.get("otLosses",0),"pts":e.get("points",0)} for e in st]
_stc={"t":0.0,"d":None}
def get_standings_cached():
    if _stc["d"] is not None and time.time()-_stc["t"]<30: return _stc["d"]
    _stc["d"]=get_standings_light(); _stc["t"]=time.time(); return _stc["d"]
_cache={"t":0.0,"d":None}
_lk_data=threading.Lock()
def get_data_cached():
    if _cache["d"] is not None and time.time()-_cache["t"]<120: return _cache["d"]
    if not _lk_data.acquire(blocking=(_cache["d"] is None)): return _cache["d"]
    try:
        if _cache["d"] is not None and time.time()-_cache["t"]<120: return _cache["d"]
        try:
            _cache["d"]=get_data(); _cache["t"]=time.time()
        except Exception as e:
            print("get_data a echoue, on ressert le cache:",e)
            if _cache["d"] is None:
                _cache["d"]={"eq":{},"an":[],"but":[],"pas":[],"live":[],"maj":""}
            _cache["t"]=time.time()-100
        return _cache["d"]
    finally:
        _lk_data.release()

PAGE = r'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>NHL Analyzer by xLeo62</title>
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{--bg:#e8f1f9;--panel:#ffffff;--panel2:#f2f8fd;--fg:#0b2238;--muted:#5d7694;--line:#d4e4f1;--ice:#0a6cb4;--red:#d2232f}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font-family:-apple-system,Roboto,Arial,sans-serif;-webkit-text-size-adjust:100%}
body::before{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;background:repeating-linear-gradient(115deg,rgba(255,255,255,.5) 0 2px,transparent 2px 10px),radial-gradient(760px 440px at 50% -70px,#ffffff,transparent 72%)}
.wrap{max-width:660px;margin:0 auto;padding:14px;position:relative;z-index:1}
header{position:relative;background:linear-gradient(180deg,#fcfeff,#e9f3fb);border:1px solid var(--line);border-radius:18px;padding:16px;overflow:hidden;box-shadow:0 8px 22px rgba(11,34,56,.09);display:flex;align-items:center;justify-content:space-between;gap:10px}
header::before{content:"";position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:134px;height:134px;border:3px solid rgba(10,108,180,.14);border-radius:50%}
header::after{content:"";position:absolute;top:0;bottom:0;left:50%;width:3px;margin-left:-1.5px;background:rgba(210,35,47,.25)}
.bl{position:absolute;top:0;bottom:0;width:3px;background:rgba(10,108,180,.2)}.bl.a{left:24%}.bl.b{right:24%}
h1{font-family:'Oswald',sans-serif;font-weight:700;font-size:26px;margin:0;text-transform:uppercase;letter-spacing:.5px;position:relative;z-index:2;line-height:1.05}
h1 .p{color:var(--ice)}
h1 small{display:block;font-size:12px;letter-spacing:1.5px;color:var(--ice);font-weight:600;margin-top:3px;text-transform:none}
.refresh{position:relative;z-index:2;background:var(--ice);color:#fff;border:0;border-radius:10px;padding:10px 13px;font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;box-shadow:0 3px 10px rgba(10,108,180,.3)}
.sub{color:var(--muted);font-size:12px;margin:12px 0;font-family:'Oswald',sans-serif;letter-spacing:.5px;text-align:center}
.search{display:flex;gap:8px;margin-bottom:10px}
.search input{flex:1;min-width:0;padding:13px;border-radius:12px;border:1px solid var(--line);background:#fff;color:var(--fg);font-size:15px;box-shadow:0 2px 8px rgba(11,34,56,.05)}
.search input::placeholder{color:#9bb0c6}
.search .ask{padding:13px 17px;border:0;border-radius:12px;background:var(--fg);color:#fff;font-weight:700}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px}
.ch{background:#fff;color:var(--ice);border:1px solid var(--line);border-radius:18px;padding:7px 13px;font-size:12px;font-weight:600}
#rep{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--ice);border-radius:12px;padding:13px;margin-bottom:14px;font-size:14px;line-height:1.55;box-shadow:0 3px 12px rgba(11,34,56,.06)}#rep:empty{display:none}
#rep table{width:100%;border-collapse:collapse}#rep td,#rep th{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left;font-size:13px}#rep th{color:var(--muted);font-size:11px;text-transform:uppercase;font-family:'Oswald',sans-serif}#rep hr{border:0;border-top:1px solid var(--line);margin:9px 0}
.tabs{display:flex;gap:6px;margin-bottom:14px;background:#fff;border:1px solid var(--line);border-radius:14px;padding:5px;box-shadow:0 3px 12px rgba(11,34,56,.06)}
.tabs button{flex:1;padding:10px 1px;border:0;background:transparent;color:var(--muted);border-radius:9px;font-size:11px;font-family:'Oswald',sans-serif;text-transform:uppercase;letter-spacing:.5px;font-weight:500}
.tabs button.on{background:var(--ice);color:#fff;font-weight:700;box-shadow:0 3px 10px rgba(10,108,180,.28)}
h2{font-family:'Oswald',sans-serif;font-size:13px;margin:20px 0 10px;letter-spacing:1.5px;text-transform:uppercase;color:var(--ice);display:flex;align-items:center;gap:8px}
h2::after{content:"";flex:1;height:2px;background:linear-gradient(90deg,rgba(10,108,180,.3),transparent)}
.card{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:14px;margin-bottom:12px;position:relative;overflow:hidden;box-shadow:0 4px 14px rgba(11,34,56,.07)}
.card::before{content:"";position:absolute;top:0;left:0;bottom:0;width:4px;background:linear-gradient(180deg,var(--ice),rgba(10,108,180,.25))}
.flash{animation:flash 2.6s ease-out}
@keyframes flash{0%{box-shadow:0 0 0 3px var(--red),0 0 30px rgba(210,35,47,.45)}100%{box-shadow:0 4px 14px rgba(11,34,56,.07)}}
.teams{display:flex;align-items:center;justify-content:space-between}.team{flex:1;text-align:center;min-width:0}
.logo{width:54px;height:54px;margin:0 auto 6px;background:linear-gradient(180deg,#fff,#eaf3fb);border:1px solid var(--line);border-radius:50%;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 8px rgba(11,34,56,.08)}.logo img{width:38px;height:38px}
.tn{font-size:13px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.tr{font-size:12px;color:var(--muted)}.vs{color:var(--muted);padding:0 6px;font-family:'Oswald',sans-serif;font-size:13px}
.time{text-align:center;color:var(--ice);font-size:12px;margin:10px 0 6px;font-family:'Oswald',sans-serif;letter-spacing:.5px;font-weight:600}
.xg{display:flex;justify-content:space-between;align-items:center;margin:4px 0 8px;font-family:'Oswald',sans-serif;background:var(--panel2);border-radius:10px;padding:6px 12px}
.xg .n{font-size:27px;font-weight:700;color:var(--fg)}.xg .l{font-size:10px;color:var(--muted);letter-spacing:1.5px;text-align:center}
.bar{display:flex;height:13px;border-radius:7px;overflow:hidden;background:#dfeaf4}.bar .e{background:linear-gradient(90deg,#e4545e,var(--red))}.bar .d{background:linear-gradient(90deg,var(--ice),#0d86da)}
.probs{display:flex;justify-content:space-between;font-size:14px;margin-top:6px;font-weight:700;font-family:'Oswald',sans-serif}
.goalies{text-align:center;font-size:11px;color:var(--muted);margin-top:9px;padding-top:8px;border-top:1px dashed var(--line)}
.prow{display:flex;align-items:center;gap:10px;padding:8px 2px;border-bottom:1px solid var(--line)}.prow .rk{width:20px;color:var(--ice);font-size:13px;text-align:center;font-family:'Oswald',sans-serif;font-weight:700}
.prow img{width:34px;height:34px;border-radius:50%;background:var(--panel2);border:1px solid var(--line);object-fit:cover}.prow .nm{flex:1;min-width:0;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.prow .tm{color:var(--muted);font-size:12px}.prow .vl{font-weight:700;font-size:17px;min-width:26px;text-align:right;font-family:'Oswald',sans-serif;color:var(--ice)}
table.stand{width:100%;border-collapse:collapse;font-size:13px;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 4px 14px rgba(11,34,56,.07)}table.stand th,table.stand td{padding:7px 5px;border-bottom:1px solid var(--line);text-align:center}table.stand th{color:var(--muted);font-size:11px;text-transform:uppercase;font-family:'Oswald',sans-serif;background:var(--panel2)}table.stand td.t{text-align:left}table.stand .mini{width:18px;height:18px;vertical-align:middle;margin-right:6px}table.stand tr:nth-child(even) td{background:#fafcfe}
.score{font-family:'Oswald',sans-serif;font-weight:700;font-size:23px;color:var(--fg)}
.live{display:inline-block;background:var(--red);color:#fff;font-size:10px;font-weight:700;padding:4px 8px;border-radius:6px;letter-spacing:1px;font-family:'Oswald',sans-serif;animation:pulse 1.3s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.4}}
.g5{display:flex;gap:4px;margin-top:6px}.g5 .r{width:23px;height:23px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;color:#fff;font-family:'Oswald',sans-serif}.g5 .W{background:#17875a}.g5 .L{background:var(--red)}
.gl{display:flex;align-items:center;gap:7px;padding:5px 0;font-size:13px;border-bottom:1px solid #eef5fa}.gl img{width:21px;height:21px;background:#fff;border:1px solid var(--line);border-radius:50%;padding:1px;flex:0 0 auto}.gl .tm{font-family:'Oswald',sans-serif;color:var(--muted);font-size:11px;white-space:nowrap}.gl .sc{font-weight:700;color:var(--fg)}.gl .as{color:var(--muted);font-size:11px;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.status{color:var(--muted);text-align:center;padding:20px;font-size:13px;background:#fff;border:1px dashed var(--line);border-radius:14px}
.foot{color:var(--muted);font-size:11px;text-align:center;margin:18px 0 6px;line-height:1.5}
@keyframes fadein{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
#content.anim{animation:fadein .35s ease}
.bar span{transition:width .7s ease}
.card,.ch,.tabs button,.refresh,.search .ask,.legbtn{transition:transform .08s ease}
.card:active,.ch:active,.tabs button:active,.refresh:active,.search .ask:active,.legbtn:active{transform:scale(.985)}
.butbanner{position:absolute;top:0;left:0;right:0;background:var(--red);color:#fff;font-family:'Oswald',sans-serif;font-weight:700;text-align:center;padding:5px 0;letter-spacing:2px;font-size:13px;z-index:3;animation:butb 2.6s ease forwards}
@keyframes butb{0%{transform:translateY(-110%)}10%{transform:translateY(0)}80%{transform:translateY(0)}100%{transform:translateY(-110%)}}
.legbtn{width:100%;background:#fff;border:1px solid var(--line);border-left:4px solid var(--red);border-radius:12px;padding:12px 13px;font-size:13px;font-weight:700;color:var(--fg);text-align:left;margin-bottom:12px;box-shadow:0 3px 12px rgba(11,34,56,.06);display:flex;justify-content:space-between;align-items:center}
.legbtn .ar{color:var(--ice);font-size:17px;font-family:'Oswald',sans-serif}
.leg{background:#fff;border:1px solid var(--line);border-radius:12px;padding:4px 14px 13px;margin:-4px 0 14px;box-shadow:0 3px 12px rgba(11,34,56,.06);font-size:13px;animation:fadein .3s ease}
.leg.hide{display:none}
.leg dl{margin:0}.leg dt{font-family:'Oswald',sans-serif;letter-spacing:1px;text-transform:uppercase;font-size:11px;margin-top:13px;color:var(--ice)}.leg dd{margin:5px 0 0;color:var(--muted);font-size:12.5px;line-height:1.55}
.leg .k{display:inline-block;background:var(--panel2);border:1px solid var(--line);border-radius:5px;padding:1px 6px;font-family:'Oswald',sans-serif;font-weight:700;color:var(--fg);font-size:12px}
.leg b{color:var(--fg)}
sup.m{color:var(--red);font-weight:700;font-size:10px;margin-left:1px}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;vertical-align:middle;margin-right:5px}
.dot.ok{background:#17875a;animation:pulse 1.6s infinite}
.dot.warn{background:#e8961e;animation:pulse .9s infinite}
.dot.bad{background:var(--red);animation:pulse .7s infinite}
.ot{font-size:10px;background:var(--panel2);border:1px solid var(--line);color:var(--muted);border-radius:4px;padding:1px 5px;vertical-align:middle;letter-spacing:.5px;font-weight:600}
.ppb{font-size:9px;background:var(--ice);color:#fff;border-radius:3px;padding:1px 4px;margin-left:4px;font-family:'Oswald',sans-serif;vertical-align:middle;letter-spacing:.5px}
#td .card,#td2 .card{background:linear-gradient(180deg,#f8fcfe,#edf5fc);box-shadow:none}
#td h2,#td2 h2{margin-top:16px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.tbtn{background:#fff;border:1px solid var(--line);border-radius:14px;padding:11px 5px;display:flex;flex-direction:column;align-items:center;gap:5px;box-shadow:0 3px 12px rgba(11,34,56,.06);transition:transform .08s ease}
.tbtn:active{transform:scale(.95)}
.tbtn img{width:40px;height:40px}
.tbtn .n{font-size:11px;font-weight:700;color:var(--fg);text-align:center;line-height:1.2}
.tbtn .r{font-size:10px;color:var(--muted);font-family:'Oswald',sans-serif;letter-spacing:.5px}
.back{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 14px;font-size:12px;font-weight:700;color:var(--ice);margin-bottom:12px;box-shadow:0 3px 12px rgba(11,34,56,.06)}
.teamhead{display:flex;align-items:center;gap:14px}
.logo.big{width:64px;height:64px;margin:0;flex:0 0 auto}.logo.big img{width:46px;height:46px}
.thn{font-family:'Oswald',sans-serif;font-size:20px;font-weight:700;line-height:1.1}
.thr{font-family:'Oswald',sans-serif;color:var(--ice);font-size:13px;font-weight:700;margin-top:3px;letter-spacing:.5px}
.thf{font-size:11.5px;color:var(--muted);margin-top:2px}
</style></head><body><div class="wrap">
<header><span class="bl a"></span><span class="bl b"></span><h1>NHL <span class="p">ANALYZER</span><small>by xLeo62</small></h1><button class="refresh" id="refresh">&#8635; Live</button></header>
<div class="sub" id="sub"></div>
<div class="search"><input id="q" placeholder="Cherche une equipe (Canadiens, Oilers...)"><button class="ask" id="ask">OK</button></div>
<div class="chips" id="chips"></div>
<div id="rep"></div>
<button class="legbtn" id="legbtn"><span>&#9432; Legende : que veulent dire les %</span><span class="ar" id="legar">+</span></button>
<div class="leg hide" id="leg"><dl>
<dt>Les pourcentages</dt>
<dd><span class="k">72%<sup class="m">**</sup></span> = <b>probabilite de victoire</b> de l equipe (la barre bleue / rouge). Elle bouge en direct avec le score et le temps restant.</dd>
<dd><span class="k">But 14%<sup class="m">*</sup></span> = chance que ce <b>joueur marque</b> au moins un but ce soir.</dd>
<dd><span class="k">Passe 22%<sup class="m">***</sup></span> = chance qu il donne au moins une <b>passe decisive</b>.</dd>
<dd><span class="k">Point 31%</span> = chance qu il fasse un <b>point</b> (un but OU une passe decisive).</dd>
<dt>Les autres chiffres</dt>
<dd><span class="k">BUTS PREVUS</span> = nombre de buts <b>estime</b> pour chaque equipe dans le match.</dd>
<dd><span class="k">G 91%</span> = pourcentage d <b>arrets du gardien</b> probable. Plus c est haut, mieux il garde.</dd>
<dd><span class="k">24-11-3</span> = <b>victoires - defaites - defaites en prolongation</b>.</dd>
<dd><span class="k">Forme 10 der</span> = bilan sur les <b>10 derniers matchs</b>. <span class="k">Serie</span> = serie en cours (V = victoires, D = defaites).</dd>
<dd><span class="k">Tirs 32-28</span> = <b>tirs cadres</b> (les tirs vers le but). <span class="k">Avantage num.</span> = buts marques en <b>superiorite</b> numerique (power play).</dd>
<dt>A retenir</dt>
<dd>Tout est une <b>estimation</b> calculee a partir des stats NHL, pas une certitude. Le gardien affiche est le gardien <b>probable</b>, pas confirme.</dd>
</dl></div>
<div class="tabs"><button data-v="matchs" class="on">Matchs</button><button data-v="joueurs">Joueurs</button><button data-v="live">Live</button><button data-v="equipes">Equipes</button><button data-v="classement">Classt</button></div>
<div id="content"></div>
<div class="foot">Estimations &middot; gardien probable, pas confirme &middot; Donnees : NHL.</div>
</div><script>
var S=__DATA__, vue='matchs', prevGoals={}, flashSet={}, selTeam=null, eqKey=null, tdCache={};
function norm(s){s=s.toLowerCase();var m={'à':'a','â':'a','ä':'a','é':'e','è':'e','ê':'e','ë':'e','î':'i','ï':'i','ô':'o','ö':'o','û':'u','ù':'u','ü':'u','ç':'c'};var o='';for(var i=0;i<s.length;i++)o+=(m[s[i]]||s[i]);return o;}
function liveOf(a){if(!S.live)return null;for(var i=0;i<S.live.length;i++){var m=S.live[i];if(m.ext===a.ext&&m.dom===a.dom)return m;}return null;}
function liveProba(a,lv){var per=lv.per||1;var cr=20;if(lv.clock){var pp=(''+lv.clock).split(':');if(pp.length===2)cr=(parseInt(pp[0],10)||0)+(parseInt(pp[1],10)||0)/60;}var rem;if(lv.etat==='FUT'||lv.etat==='PRE')rem=60;else if(lv.etat==='FINAL'||lv.etat==='OFF')rem=0;else{if(per>3)rem=Math.max(0,cr);else rem=Math.max(0,60-((per-1)*20+(20-cr)));}var dr=((a.xd||0)/60)*rem,er=((a.xe||0)/60)*rem;function po(k,l){if(l<=0)return k===0?1:0;var f=1;for(var i=2;i<=k;i++)f*=i;return Math.pow(l,k)*Math.exp(-l)/f;}var sd=lv.sd||0,se=lv.se||0,pDom=0,pTie=0;for(var i=0;i<=10;i++){for(var j=0;j<=10;j++){var p=po(i,dr)*po(j,er);var fd=sd+i,fe=se+j;if(fd>fe)pDom+=p;else if(fd===fe)pTie+=p;}}return Math.round((pDom+pTie*0.5)*100);}
function rMatchs(){if(!S.an.length)return '<div class="status">Aucun match aujourd hui.</div>';var h='';S.an.forEach(function(a){var d=S.eq[a.dom],x=S.eq[a.ext];var lv=liveOf(a);var pd=lv?liveProba(a,lv):Math.round(a.pd||0);if(isNaN(pd))pd=50;var pe=100-pd;var fl=(lv&&flashSet[lv.ext+"@"+lv.dom])?' flash':'';var ban='';if(lv&&(lv.etat==='LIVE'||lv.etat==='CRIT')){ban='<div style="text-align:center;margin:0 0 8px"><span class="score">'+lv.ext+' <span style="color:var(--ice)">'+lv.se+'</span> - <span style="color:var(--ice)">'+lv.sd+'</span> '+lv.dom+'</span> <span class="live">LIVE P'+lv.per+(lv.clock?' '+lv.clock:'')+'</span></div>';}else if(lv&&(lv.etat==='FINAL'||lv.etat==='OFF')){ban='<div style="text-align:center;margin:0 0 8px;color:var(--muted);font-family:Oswald,sans-serif"><span class="score" style="color:var(--fg)">'+lv.ext+' '+lv.se+' - '+lv.sd+' '+lv.dom+'</span>  FINAL</div>';}h+='<div class="card'+fl+'">'+(fl?'<div class="butbanner">&#9889; BUT !</div>':'')+ban+'<div class="teams"><div class="team"><div class="logo"><img src="'+x.logo+'"></div><div class="tn">'+x.nom+'</div><div class="tr">'+x.v+'-'+x.d+'-'+x.dp+'</div></div><div class="vs">@</div><div class="team"><div class="logo"><img src="'+d.logo+'"></div><div class="tn">'+d.nom+'</div><div class="tr">'+d.v+'-'+d.d+'-'+d.dp+'</div></div></div><div class="time">'+a.heure+' (ton heure)</div><div class="xg"><span class="n cnt" data-v="'+a.xe+'">'+a.xe+'</span><span class="l">BUTS PREVUS</span><span class="n cnt" data-v="'+a.xd+'">'+a.xd+'</span></div><div class="bar"><span class="e" style="width:'+pe+'%"></span><span class="d" style="width:'+pd+'%"></span></div><div class="probs"><span>'+a.ext+' '+pe+'%<sup class="m">**</sup></span><span>'+a.dom+' '+pd+'%<sup class="m">**</sup></span></div><div class="goalies">G: '+(a.ge?a.ge.nom:'?')+(a.ge&&a.ge.arret?' '+Math.round(a.ge.arret*100)+'%':'')+' &middot; '+(a.gd?a.gd.nom:'?')+(a.gd&&a.gd.arret?' '+Math.round(a.gd.arret*100)+'%':'')+'</div></div>';});return h;}
function teamBlock(ab,list){var nm=S.eq[ab]?S.eq[ab].nom:ab;var h='<div style="font-weight:600;font-size:13px;margin:8px 0 4px">'+nm+'</div>';if(!list||!list.length)return h+'<div class="status" style="padding:4px;text-align:left">Donnees joueurs indisponibles</div>';list.forEach(function(p){h+='<div style="padding:5px 2px;border-bottom:1px solid var(--line)"><div style="display:flex;justify-content:space-between;font-size:13px"><span>'+p.nom+'</span><span style="color:var(--muted);font-size:11px">'+(p.poste||'')+'</span></div><div style="font-size:12px;color:var(--muted);margin-top:2px"><span style="color:var(--red)">But '+p.but+'%<sup class="m">*</sup></span> &middot; <span style="color:var(--ice)">Passe '+p.passe+'%<sup class="m">***</sup></span> &middot; <span style="color:#17875a">Point '+p.point+'%</span></div></div>';});return h;}
function rJoueurs(){var h='<h2>Chances des joueurs (ce soir)</h2>';if(!S.an.length)h+='<div class="status">Aucun match aujourd hui.</div>';S.an.forEach(function(a){h+='<div class="card"><div style="text-align:center;color:var(--muted);font-size:12px;margin-bottom:2px">'+a.ext+' @ '+a.dom+' ('+a.heure+')</div>'+teamBlock(a.ext,a.je)+teamBlock(a.dom,a.jd)+'</div>';});if(S.but&&S.but.length){function t(ti,li){var hh='<h2>'+ti+'</h2><div class="card" style="padding:2px 12px">';li.slice(0,10).forEach(function(p,i){hh+='<div class="prow"><div class="rk">'+(i+1)+'</div><img src="'+p.photo+'"><div class="nm">'+p.prenom+' '+p.nom+' <span class="tm">'+p.eq+'</span></div><div class="vl">'+p.val+'</div></div>';});return hh+'</div>';}h+=t('Meilleurs buteurs (ligue)',S.but)+t('Meilleurs passeurs (ligue)',S.pas);}return h;}
function rClass(){var a=Object.keys(S.eq).map(function(k){return S.eq[k];}).sort(function(x,y){return y.pts-x.pts;});if(!a.length)return '<div class="status">Classement indisponible.</div>';var h='<table class="stand"><tr><th class="t">Equipe</th><th>MJ</th><th>V</th><th>D</th><th>DP</th><th>PTS</th></tr>';a.forEach(function(t){h+='<tr><td class="t"><img class="mini" src="'+t.logo+'">'+t.nom+'</td><td>'+t.gp+'</td><td>'+t.v+'</td><td>'+t.d+'</td><td>'+t.dp+'</td><td><b style="color:var(--ice)">'+t.pts+'</b></td></tr>';});return h+'</table>';}
function ticker(){if(!S.live)return '';var all=[];S.live.forEach(function(m){(m.goals||[]).forEach(function(g){all.push(g);});});if(!all.length)return '';all.sort(function(a,b){if(a.per!==b.per)return b.per-a.per;return (''+(b.t||'')).localeCompare(''+(a.t||''));});var h='<div style="background:#fff;border:1px solid var(--line);border-left:4px solid var(--red);border-radius:12px;padding:10px 12px;margin-bottom:12px;font-size:12px;box-shadow:0 4px 14px rgba(11,34,56,.07)"><div style="color:var(--red);font-family:Oswald,sans-serif;font-size:11px;letter-spacing:1px;margin-bottom:4px">DERNIERS BUTS</div>';all.slice(0,6).forEach(function(g){var lg=(S.eq[g.eq]&&S.eq[g.eq].logo)?S.eq[g.eq].logo:'';h+='<div class="gl" style="padding:2px 0"><img src="'+lg+'"><span class="tm">P'+g.per+' '+g.t+'</span><span class="sc">'+g.j+'</span><span class="as">['+g.eq+']</span></div>';});return h+'</div>';}
function rLive(){if(!S.live||!S.live.length)return '<div class="status">Aucun match aujourd hui.</div>';var h=ticker();S.live.forEach(function(m){var k=m.ext+"@"+m.dom;var fl=flashSet[k]?' flash':'';var et=m.etat,lbl;if(et==='LIVE'||et==='CRIT'){lbl='<span class="live">LIVE P'+m.per+(m.clock?' '+m.clock:'')+'</span>';}else if(et==='FINAL'||et==='OFF'){lbl='<span style="color:var(--muted);font-size:11px;font-family:Oswald,sans-serif">TERMINE</span>';}else{lbl='<span style="color:var(--ice);font-size:11px;font-family:Oswald,sans-serif">A VENIR</span>';}h+='<div class="card'+fl+'">'+(fl?'<div class="butbanner">&#9889; BUT !</div>':'')+'<div style="display:flex;justify-content:space-between;align-items:center"><div class="score">'+m.ext+' <span style="color:var(--ice)">'+m.se+'</span> - <span style="color:var(--ice)">'+m.sd+'</span> '+m.dom+'</div>'+lbl+'</div>';if(m.goals&&m.goals.length){h+='<div style="margin-top:10px">';m.goals.forEach(function(g){var lg=(S.eq[g.eq]&&S.eq[g.eq].logo)?S.eq[g.eq].logo:'';h+='<div class="gl"><img src="'+lg+'"><span class="tm">P'+g.per+' '+g.t+'</span><span class="sc">'+g.j+'</span><span class="as">'+(g.a&&g.a.length?g.a.join(', '):'')+'</span></div>';});h+='</div>';}else if(et!=='FUT'&&et!=='PRE'){h+='<div style="font-size:12px;color:var(--muted);margin-top:6px">Pas encore de but</div>';}h+='</div>';});return h;}
function liveDot(){var any=false;(S.live||[]).forEach(function(m){if(m.etat==='LIVE'||m.etat==='CRIT')any=true;});var btn=document.querySelector('.tabs button[data-v="live"]');if(btn)btn.innerHTML='Live'+(any?' <span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--red);vertical-align:middle;animation:pulse 1.3s infinite"></span>':'');}
function animNumbers(c){var els=c.querySelectorAll('.cnt');for(var i=0;i<els.length;i++){(function(el){var raw=el.getAttribute('data-v');var tgt=parseFloat(raw);if(isNaN(tgt))return;var dec=raw.indexOf('.')>=0?1:0;var t0=Date.now();function st(){var p=Math.min(1,(Date.now()-t0)/550);var v=tgt*p;el.textContent=dec?v.toFixed(1):Math.round(v);if(p<1)requestAnimationFrame(st);}st();})(els[i]);}}
function render(anim){try{render0(anim);}catch(e){var ec=document.getElementById('content');if(ec&&!ec.innerHTML.length)ec.innerHTML='<div class="status">Chargement des donnees...</div>';}}
function render0(anim){liveDot();var c=document.getElementById('content');if(vue==='equipes'){var ek='E'+selTeam;if(!anim&&eqKey===ek)return;eqKey=ek;}else{eqKey=null;}c.innerHTML=vue==='matchs'?rMatchs():vue==='joueurs'?rJoueurs():vue==='live'?rLive():vue==='equipes'?rEquipes():rClass();if(vue==='equipes')wireEq();if(anim){c.classList.remove('anim');void c.offsetWidth;c.classList.add('anim');animNumbers(c);var bs=c.querySelectorAll('.bar span');for(var i=0;i<bs.length;i++){var b=bs[i],w=b.style.width;b.style.transition='none';b.style.width='0';void b.offsetWidth;b.style.transition='width .7s ease';b.style.width=w;}}}
function cites(qn){var t=[];for(var ab in S.eq){norm(S.eq[ab].nom).split(' ').forEach(function(w){if(w.length>=4&&qn.indexOf(w)>=0&&t.indexOf(ab)<0)t.push(ab);});}return t;}
function carte(ab){var t=S.eq[ab],a=null;S.an.forEach(function(x){if(x.dom===ab||x.ext===ab)a=x;});var h='<b>'+t.nom+'</b>';if(a){var p,adv,li;if(a.dom===ab){p=Math.round(a.pd);adv=S.eq[a.ext].nom;li='domicile';}else{p=Math.round(100-a.pd);adv=S.eq[a.dom].nom;li='exterieur';}h+=' ('+li+' vs '+adv+', '+a.heure+')<br>Forme 10 der : '+t.l10v+'V-'+t.l10d+'D, serie '+t.serie+'<br>Attaque '+(t.bpm||0).toFixed(2)+' | Defense '+(t.bcm||0).toFixed(2)+'<br><b style="color:var(--ice)">Proba victoire : '+p+'%<sup class="m">**</sup></b>';}else{h+=' ne joue pas aujourd hui.';}if(t.last5&&t.last5.length){h+='<div style="margin-top:8px;font-size:12px;color:var(--muted)">5 derniers matchs :</div><div class="g5">';t.last5.forEach(function(r){h+='<div class="r '+(r.win?'W':'L')+'" title="'+r.ts+'-'+r.os+' vs '+r.opp+'">'+(r.win?'V':'D')+'</div>';});h+='</div><div style="font-size:11px;color:var(--muted);margin-top:4px">';var pp=[];t.last5.forEach(function(r){pp.push((r.win?'V':'D')+' '+r.ts+'-'+r.os+' '+r.opp);});h+=pp.join(' &middot; ')+'</div>';}return h;}
function repondre(q){var qn=norm(q);if(qn.indexOf('aide')>=0||qn.trim()==='')return "Utilise les boutons, ou tape : buteurs, passeurs, chance de marquer, match serre, favori, en forme, meilleure attaque/defense, une equipe, resume.";var ej=[];S.an.forEach(function(a){[a.dom,a.ext].forEach(function(ab){if(ej.indexOf(ab)<0)ej.push(ab);});});function T(h,r){return '<table>'+h+r+'</table>';}
if(qn.indexOf('chance')>=0||qn.indexOf('possibilite')>=0||qn.indexOf('peut marquer')>=0){var r='';S.but.slice(0,8).forEach(function(p,i){var e=S.eq[p.eq];var pr='?';if(e&&e.gp>0)pr=Math.round((1-Math.exp(-(p.val/e.gp)))*100)+'%';r+='<tr><td>'+(i+1)+'</td><td>'+p.nom+'</td><td>'+p.eq+'</td><td>'+pr+'</td></tr>';});return T('<tr><th>#</th><th>Joueur</th><th>Eq</th><th>Prob but *</th></tr>',r);}
if(qn.indexOf('buteur')>=0||qn.indexOf('marqueur')>=0||qn.indexOf('marque')>=0){var r='';S.but.slice(0,10).forEach(function(p,i){r+='<tr><td>'+(i+1)+'</td><td>'+p.nom+'</td><td>'+p.eq+'</td><td>'+p.val+'</td></tr>';});return T('<tr><th>#</th><th>Joueur</th><th>Eq</th><th>Buts</th></tr>',r);}
if(qn.indexOf('passeur')>=0||qn.indexOf('passe')>=0||qn.indexOf('assist')>=0){var r='';S.pas.slice(0,10).forEach(function(p,i){r+='<tr><td>'+(i+1)+'</td><td>'+p.nom+'</td><td>'+p.eq+'</td><td>'+p.val+'</td></tr>';});return T('<tr><th>#</th><th>Joueur</th><th>Eq</th><th>PD</th></tr>',r);}
var c=cites(qn);if(c.length===1)return carte(c[0])+'<div id="td"></div>';if(c.length>1)return c.slice(0,3).map(carte).join('<hr>');
if(qn.indexOf('serre')>=0||qn.indexOf('equilibre')>=0||qn.indexOf('proche')>=0){var m=S.an[0];S.an.forEach(function(a){if(Math.abs(a.pd-50)<Math.abs(m.pd-50))m=a;});return 'Match le plus serre : '+S.eq[m.ext].nom+' @ '+S.eq[m.dom].nom+' -> '+Math.round(m.pd)+'% / '+Math.round(100-m.pd)+'%';}
if(qn.indexOf('favori')>=0||qn.indexOf('parier')>=0||qn.indexOf('pari')>=0||qn.indexOf('certain')>=0){var m=S.an[0];S.an.forEach(function(a){if(Math.max(a.pd,100-a.pd)>Math.max(m.pd,100-m.pd))m=a;});var fav,p;if(m.pd>=50){fav=S.eq[m.dom].nom;p=Math.round(m.pd);}else{fav=S.eq[m.ext].nom;p=Math.round(100-m.pd);}return 'Favori le plus net : '+fav+' a '+p+'%';}
if(qn.indexOf('forme')>=0||qn.indexOf('chaud')>=0){if(qn.indexOf('froid')>=0||qn.indexOf('pire')>=0||qn.indexOf('moins')>=0){var w=ej[0];ej.forEach(function(ab){if(S.eq[ab].l10v<S.eq[w].l10v)w=ab;});var t=S.eq[w];return 'La moins en forme : '+t.nom+' (10 der '+t.l10v+'V-'+t.l10d+'D)';}var b=ej[0];ej.forEach(function(ab){if(S.eq[ab].l10v>S.eq[b].l10v)b=ab;});var t=S.eq[b];return 'La plus en forme : '+t.nom+' (10 der '+t.l10v+'V-'+t.l10d+'D, serie '+t.serie+')';}
if(qn.indexOf('attaque')>=0||qn.indexOf('offensif')>=0){var b=ej[0];ej.forEach(function(ab){if(S.eq[ab].bpm>S.eq[b].bpm)b=ab;});return 'Meilleure attaque : '+S.eq[b].nom+' ('+S.eq[b].bpm.toFixed(2)+' buts/match)';}
if(qn.indexOf('defense')>=0||qn.indexOf('encaisse')>=0||qn.indexOf('solide')>=0){var b=ej[0];ej.forEach(function(ab){if(S.eq[ab].bcm<S.eq[b].bcm)b=ab;});return 'Meilleure defense : '+S.eq[b].nom+' ('+S.eq[b].bcm.toFixed(2)+' encaisses/match)';}
if(qn.indexOf('resume')>=0||qn.indexOf('liste')>=0||qn.indexOf('match')>=0||qn.indexOf('soir')>=0){var r='';S.an.forEach(function(a){var fav=a.pd>=50?(a.dom+' '+Math.round(a.pd)+'%'):(a.ext+' '+Math.round(100-a.pd)+'%');r+='<tr><td>'+a.ext+'</td><td>'+a.dom+'</td><td>'+a.heure+'</td><td>'+fav+'</td></tr>';});return T('<tr><th>Ext</th><th>Dom</th><th>H</th><th>Favori</th></tr>',r);}
return "Pas compris. Utilise les boutons, cite une equipe, ou tape 'buteurs' / 'resume'.";}
function fdate(d){if(!d||d.length<10)return d||'';return d.slice(8,10)+'/'+d.slice(5,7);}
function renderTeamDetail(ab,games){if(!games||!games.length)return '<div class="status" style="margin-top:10px">Aucun match termine cette saison pour le moment.</div>';var w=0,l=0,src={};games.forEach(function(g){if(g.win)w++;else l++;if(g.dsrc)src[g.dsrc]=1;});var sl=Object.keys(src);var h='<h2>10 derniers matchs</h2><div style="font-size:12px;color:var(--muted);margin:-4px 0 10px">Bilan : <b style="color:#17875a">'+w+' V</b> &middot; <b style="color:var(--red)">'+l+' D</b>'+(sl.length?' &middot; source : '+sl.join(' + '):'')+'</div>';games.forEach(function(g){var res=g.win?'<span style="color:#17875a">V</span>':'<span style="color:var(--red)">D</span>';var fin=g.fin==='OT'?' <span class="ot">PROL.</span>':(g.fin==='SO'?' <span class="ot">T.B.</span>':'');var ex=[];if(g.shots&&g.shots.t!=null)ex.push('Tirs '+g.shots.t+'-'+(g.shots.o!=null?g.shots.o:'?'));if(g.pp){if(g.pp.c)ex.push('Av. num. '+g.pp.c);else if(g.det)ex.push('Buts en av. num. '+g.pp.t+' (adv. '+g.pp.o+')');}h+='<div class="card" style="padding:13px 14px;margin-bottom:10px"><div style="display:flex;justify-content:space-between;align-items:center"><div style="font-family:Oswald,sans-serif;font-size:17px;font-weight:700">'+res+' '+g.tS+'-'+g.oS+fin+' <span style="color:var(--muted);font-size:13px;font-weight:400">'+(g.home?'vs':'@')+' '+g.opp+'</span></div><div style="color:var(--muted);font-size:11px">'+fdate(g.date)+'</div></div>';if(ex.length)h+='<div style="color:var(--ice);font-size:11px;margin-top:4px">'+ex.join(' &middot; ')+'</div>';if(!g.det){h+='<div style="font-size:11px;color:var(--muted);margin-top:6px;font-style:italic">Feuille de match (buts, penalites) pas encore disponible pour ce match.</div>';}if(g.goals&&g.goals.length){h+='<div style="margin-top:8px;font-size:10px;color:var(--ice);font-family:Oswald,sans-serif;letter-spacing:1px">BUTS</div>';g.goals.forEach(function(x){h+='<div style="font-size:12px;color:var(--muted);padding:1px 0">&#127954; P'+x.per+' '+x.t+' <b style="color:var(--fg)">'+x.j+'</b> <span style="font-size:10px">['+x.eq+']</span>'+(x.str==='pp'?'<span class="ppb">AN</span>':'')+(x.a&&x.a.length?' <span style="font-size:11px">('+x.a.join(', ')+')</span>':'')+'</div>';});}if(g.pens&&g.pens.length){h+='<div style="margin-top:8px;font-size:10px;color:var(--red);font-family:Oswald,sans-serif;letter-spacing:1px">PENALITES</div>';g.pens.forEach(function(x){h+='<div style="font-size:12px;color:var(--muted);padding:1px 0">P'+x.per+' '+x.t+' '+x.j+' <span style="font-size:10px">['+x.eq+']</span> '+x.type+(x.min!==''&&x.min!=null?' '+x.min+' min':'')+'</div>';});}if(g.det&&g.dsrc==='ESPN')h+='<div style="font-size:10px;color:var(--muted);margin-top:6px">Feuille de match : ESPN</div>';h+='</div>';});return h;}
function loadTeamDetail(ab,tid,tries){tid=tid||"td";tries=tries||0;var td=document.getElementById(tid);if(!td)return;td.setAttribute("data-ab",ab);var cc=tdCache[ab];if(cc&&Date.now()-cc.t<300000){td.innerHTML=renderTeamDetail(ab,cc.g);return;}td.innerHTML='<div class="status" style="margin-top:10px">Chargement des 10 derniers matchs...<br><span style="font-size:11px">(jusqu&#39;a 30 s si le serveur se reveille)</span></div>';jget("team?ab="+ab+"&t="+Date.now(),45000).then(function(d){var t=document.getElementById(tid);if(!t||t.getAttribute("data-ab")!==ab)return;var games=(d&&d.games)?d.games:(Object.prototype.toString.call(d)==="[object Array]"?d:null);if((d&&d.ok===false)||!games)throw new Error("ko");tdCache[ab]={t:Date.now(),g:games};t.innerHTML=renderTeamDetail(ab,games);}).catch(function(){var t=document.getElementById(tid);if(!t||t.getAttribute("data-ab")!==ab)return;if(tries<1){t.innerHTML='<div class="status" style="margin-top:10px">Serveur occupe, nouvel essai...</div>';setTimeout(function(){loadTeamDetail(ab,tid,tries+1);},4000);return;}t.innerHTML='<div class="status" style="margin-top:10px">Impossible de recuperer les matchs pour le moment (NHL et ESPN injoignables).<br><button class="back" style="margin:10px 0 0">&#8635; Reessayer</button></div>';var bt=t.getElementsByTagName("button")[0];if(bt)bt.onclick=function(){loadTeamDetail(ab,tid,0);};});}
function rEquipes(){if(selTeam){var t=S.eq[selTeam];if(!t){selTeam=null;return rEquipes();}var h='<button class="back" id="backeq">&#8592; Toutes les equipes</button>';h+='<div class="card teamhead"><div class="logo big"><img src="'+t.logo+'"></div><div><div class="thn">'+t.nom+'</div>'+'<div class="thr">'+t.v+'-'+t.d+'-'+t.dp+' &middot; '+t.pts+' PTS'+'</div>'+'<div class="thf">Forme 10 der : '+t.l10v+'V-'+t.l10d+'D &middot; serie '+t.serie+'</div>'+'<div class="thf">Attaque '+(t.bpm||0).toFixed(2)+' &middot; Defense '+(t.bcm||0).toFixed(2)+' (buts/match)</div></div></div>';return h+'<div id="td2"></div>';}var ks=Object.keys(S.eq);if(!ks.length)return '<div class="status">Equipes indisponibles pour le moment.</div>';ks.sort(function(a,b){return S.eq[a].nom<S.eq[b].nom?-1:1;});var h='<h2>Choisis une equipe</h2><div class="grid">';ks.forEach(function(ab){var t=S.eq[ab];h+='<button class="tbtn" data-ab="'+ab+'"><img src="'+t.logo+'"><span class="n">'+t.nom+'</span><span class="r">'+t.v+'-'+t.d+'-'+t.dp+'</span></button>';});return h+'</div>';}
function wireEq(){var c=document.getElementById("content");if(selTeam){var bk=document.getElementById("backeq");if(bk)bk.onclick=function(){selTeam=null;render(true);};loadTeamDetail(selTeam,"td2");}else{var bs=c.getElementsByClassName("tbtn");for(var i=0;i<bs.length;i++){bs[i].onclick=function(){selTeam=this.getAttribute("data-ab");render(true);try{window.scrollTo(0,0);}catch(e){}};}}}
function go(){var qv=document.getElementById('q').value;document.getElementById('rep').innerHTML=repondre(qv);var cc=cites(norm(qv));if(cc.length===1)loadTeamDetail(cc[0]);}
function initChips(){var pr=[["Match serre","match le plus serre"],["Favori","favori"],["En forme","la plus en forme"],["Buteurs","buteurs"],["Passeurs","passeurs"],["Resume","resume"]];var tms=[];S.an.forEach(function(a){[a.dom,a.ext].forEach(function(ab){if(tms.indexOf(ab)<0)tms.push(ab);});});var h="";pr.forEach(function(p){h+='<button class="ch" data-q="'+p[1]+'">'+p[0]+'</button>';});tms.forEach(function(ab){var nm=S.eq[ab]?S.eq[ab].nom:ab;h+='<button class="ch" data-q="'+nm+'">'+nm+'</button>';});var box=document.getElementById("chips");box.innerHTML=h;var bs=box.getElementsByClassName("ch");for(var i=0;i<bs.length;i++){bs[i].onclick=function(){document.getElementById("q").value=this.getAttribute("data-q");go();};}box.style.display="none";}
function majScores(live){live=live||[];if(live.length===0&&S.live&&S.live.length>0)return;var ng=false;live.forEach(function(m){var k=m.ext+"@"+m.dom;var nn=(m.goals||[]).length;if(prevGoals[k]!==undefined&&nn>prevGoals[k]){flashSet[k]=1;ng=true;}prevGoals[k]=nn;});S.live=live;render();if(ng&&navigator.vibrate){try{navigator.vibrate([120,60,120]);}catch(e){}}flashSet={};}
(S.live||[]).forEach(function(m){prevGoals[m.ext+"@"+m.dom]=(m.goals||[]).length;});
setStatus();
document.getElementById("ask").onclick=go;
document.getElementById("legbtn").onclick=function(){var l=document.getElementById("leg");l.classList.toggle("hide");document.getElementById("legar").textContent=l.classList.contains("hide")?"+":"-";};
var qi=document.getElementById("q");
qi.addEventListener("keydown",function(e){if(e.key==="Enter")go();});
qi.addEventListener("focus",function(){var cb=document.getElementById("chips");if(cb)cb.style.display="flex";});
qi.addEventListener("blur",function(){setTimeout(function(){var cb=document.getElementById("chips");if(cb)cb.style.display="none";},200);});
document.getElementById("refresh").onclick=function(){location.reload();};
document.querySelectorAll(".tabs button").forEach(function(b){b.onclick=function(){vue=b.dataset.v;document.querySelectorAll(".tabs button").forEach(function(x){x.classList.remove("on");});b.classList.add("on");render(true);};});
var netFail=0,lastOk=0,pulling=false,scoreTimer=null;
function setStatus(){var sb=document.getElementById("sub");if(!sb)return;var h;if(netFail===0){h='<span class="dot ok"></span> EN DIRECT &middot; maj '+(lastOk?new Date(lastOk).toLocaleTimeString():(S.maj||""));}else if(netFail<3){h='<span class="dot warn"></span> Reconnexion...'+(lastOk?' &middot; dernier contact '+new Date(lastOk).toLocaleTimeString():"");}else{h='<span class="dot bad"></span> Serveur en veille, reveil en cours (30-60s)...';}sb.innerHTML=h;}
function jget(u,ms){return new Promise(function(ok,ko){var ctl=null;try{ctl=new AbortController();}catch(e){}var to=setTimeout(function(){try{if(ctl)ctl.abort();}catch(e){}ko(new Error("timeout"));},ms||12000);fetch(u,ctl?{signal:ctl.signal}:{}).then(function(r){clearTimeout(to);if(!r.ok){ko(new Error("http"));return;}r.json().then(ok,ko);}).catch(function(e){clearTimeout(to);ko(e);});});}
function anyLive(){var a=false;(S.live||[]).forEach(function(m){if(m.etat==="LIVE"||m.etat==="CRIT")a=true;});return a;}
function planScores(ms){if(scoreTimer)clearTimeout(scoreTimer);scoreTimer=setTimeout(pullScores,ms);}
function pullScores(){if(pulling){planScores(5000);return;}pulling=true;jget("scores.json?t="+Date.now(),12000).then(function(d){pulling=false;var g=(d&&d.games)?d.games:(Object.prototype.toString.call(d)==="[object Array]"?d:null);if(d&&d.ok===false){netFail++;setStatus();planScores(netFail<3?4000:12000);return;}netFail=0;lastOk=Date.now();if(g)majScores(g);setStatus();planScores(anyLive()?15000:45000);}).catch(function(){pulling=false;netFail++;setStatus();planScores(netFail===1?3000:(netFail<4?6000:15000));});}
function pullStandings(){jget("standings.json?t="+Date.now(),12000).then(function(arr){if(arr&&arr.length){arr.forEach(function(t){var e=S.eq[t.ab];if(e){e.v=t.v;e.d=t.d;e.dp=t.dp;e.pts=t.pts;}});render();}}).catch(function(){});}
setInterval(pullStandings,45000);
setInterval(function(){fetch("data.json?t="+Date.now()).then(function(r){return r.json();}).then(function(nd){if(!nd||!nd.eq||!nd.an)return;var cur=S.live;S=nd;if(cur&&cur.length)S.live=cur;render();}).catch(function(){});},120000);
initChips();render(true);pullScores();pullStandings();
document.addEventListener("visibilitychange",function(){if(!document.hidden){pullScores();pullStandings();}});
window.addEventListener("focus",function(){pullScores();});
window.addEventListener("online",function(){pullScores();pullStandings();});
</script></body></html>'''

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_GET(self):
        if self.path.startswith("/team"):
            ab=""
            if "ab=" in self.path:
                ab="".join([ch for ch in self.path.split("ab=",1)[1].split("&")[0][:4].upper() if ch.isalpha()])
            tdd=team_detail_cached(ab) if ab else None
            dd=json.dumps({"ok":tdd is not None,"games":tdd or []}, ensure_ascii=True).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(dd))); self.end_headers(); self.wfile.write(dd); return
        if self.path.startswith("/standings.json"):
            dd=json.dumps(get_standings_cached(), ensure_ascii=True).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(dd))); self.end_headers(); self.wfile.write(dd); return
        if self.path.startswith("/scores.json"):
            gl=get_scores_cached()
            dd=json.dumps({"ok":_sc["ok"],"games":gl}, ensure_ascii=True).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(dd))); self.end_headers(); self.wfile.write(dd); return
        if self.path.startswith("/data.json"):
            dd=json.dumps(get_data_cached(), ensure_ascii=True).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(dd))); self.end_headers(); self.wfile.write(dd); return
        if self.path.startswith("/favicon"):
            self.send_response(404); self.end_headers(); return
        try:
            html=PAGE.replace("__DATA__", json.dumps(get_data_cached(), ensure_ascii=True))
        except Exception as ex:
            html="<h2>Erreur chargement NHL</h2><p>"+str(ex)+"</p>"
        b=html.encode("utf-8")
        self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)

if len(sys.argv)>1 and sys.argv[1]=="export":
    open("partage.html","w",encoding="utf-8").write(PAGE.replace("__DATA__",json.dumps(get_data(),ensure_ascii=True)))
    print("partage.html cree !"); sys.exit()
PORT=int(os.environ.get("PORT","8090"))
socketserver.ThreadingTCPServer.allow_reuse_address=True
socketserver.ThreadingTCPServer.daemon_threads=True
print("Serveur lance sur le port",PORT,"(multi-connexions)")
with socketserver.ThreadingTCPServer(("0.0.0.0",PORT),H) as s:
    s.serve_forever()
