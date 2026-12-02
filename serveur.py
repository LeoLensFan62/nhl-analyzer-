import http.server, socketserver, requests, math, json, time, sys, os, threading, re, urllib.parse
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
def club_data(team):
    res={"sk":[],"g":None,"last5":[]}
    try:
        d=requests.get("https://api-web.nhle.com/v1/club-stats/"+team+"/now",timeout=25).json()
        out=[]
        for s in d.get("skaters",[]):
            gp=s.get("gamesPlayed",0)
            if gp<=0: continue
            g=s.get("goals",0); a=s.get("assists",0); pts=s.get("points",0)
            out.append({"nom":(txt(s.get("firstName"),"")+" "+txt(s.get("lastName"),"")).strip(),"pts":pts,"pos":s.get("positionCode",""),"but":round((1-math.exp(-(g/gp)))*100),"passe":round((1-math.exp(-(a/gp)))*100),"point":round((1-math.exp(-(pts/gp)))*100),"rg":g/gp,"ra":a/gp,"rp":pts/gp,"id":s.get("playerId") or s.get("id")})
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
                    try: return roster(t)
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
# ---- donnees d'equipe gardees 10 min (partagees par "Matchs" et "A venir") ----
_clc={}; _clcl={}; _clcg=threading.Lock()
def club_cached(team):
    c=_clc.get(team)
    if c and time.time()-c[0]<600: return c[1]
    with _clcg:
        lk=_clcl.setdefault(team,threading.Lock())
    with lk:
        c=_clc.get(team)
        if c and time.time()-c[0]<600: return c[1]
        r=club_data(team)
        if r.get("sk") or r.get("g") or r.get("last5"):
            _clc[team]=(time.time(),r); return r
        return c[1] if c else r
def ff(t): return 1+(((t.get("l10v",0)*2+t.get("l10dp",0))/20.0)-0.5)*0.3
# chances d'un joueur DANS ce match : son rythme de la saison x (buts attendus de son equipe ce soir / sa moyenne)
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
        for k in ("rg","ra","rp","pos","pts"): q.pop(k,None)
        out.append(q)
    return out
def analyse_match(dom,ext,heure,eq,cl,extra=None):
    d=eq[dom]; x=eq[ext]
    gd=cl.get(dom,{}).get("g"); ge=cl.get(ext,{}).get("g")
    xd=round(((d["bpm"]+x["bcm"])/2+0.3)*ff(d)*gfactor(ge),1)
    xe=round(((x["bpm"]+d["bcm"])/2)*ff(x)*gfactor(gd),1)
    r={"dom":dom,"ext":ext,"heure":heure,"pd":proba(xd,xe),"xd":xd,"xe":xe,"jd":adj_players(cl.get(dom,{}).get("sk",[]),xd,d["bpm"]),"je":adj_players(cl.get(ext,{}).get("sk",[]),xe,x["bpm"]),"gd":gd,"ge":ge}
    if extra: r.update(extra)
    return r
# ---- les 2 prochaines soirees de matchs (apres celle de l'onglet Matchs) ----
JOURS=["lun.","mar.","mer.","jeu.","ven.","sam.","dim."]
def avenir_data():
    sc=getj(NHL+"/schedule/now").get("gameWeek",[]) or []
    days=[d for d in sc if d.get("games")]
    if len(days)<3 and sc:
        try:
            nd=(datetime.fromisoformat((sc[-1].get("date") or "")[:10])+timedelta(days=1)).strftime("%Y-%m-%d")
            seen={d.get("date") for d in days}
            for d in getj(NHL+"/schedule/"+nd).get("gameWeek",[]) or []:
                if d.get("games") and d.get("date") not in seen: days.append(d)
        except Exception as e:
            print("semaine suivante KO",e)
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
            gl.append((dom,ext,heure,jour,iso))
        gl.sort(key=lambda z:z[4])
        plan.append(((day.get("date") or "")[:10],gl))
    teams=sorted({t for _,gl in plan for z in gl for t in z[:2]})
    cl={}
    if teams:
        with ThreadPoolExecutor(max_workers=6) as exe:
            for t,r in zip(teams,list(exe.map(club_cached,teams))): cl[t]=r
    return [{"date":dt_,"games":[analyse_match(dom,ext,heure,eq,cl,{"jour":jour}) for dom,ext,heure,jour,iso in gl]} for dt_,gl in plan]
_av={"t":0.0,"d":None,"ttl":1800}; _lk_av=threading.Lock()
def avenir_cached():
    if _av["d"] is not None and time.time()-_av["t"]<_av["ttl"]: return _av["d"]
    with _lk_av:
        if _av["d"] is not None and time.time()-_av["t"]<_av["ttl"]: return _av["d"]
        try: d=avenir_data()
        except Exception as e:
            print("matchs a venir KO",e); d=None
        if d is None: return _av["d"]
        full=all(g["je"] and g["jd"] for day in d for g in day["games"])
        _av["d"]=d; _av["t"]=time.time(); _av["ttl"]=1800 if full else 180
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
            fu={t:exe.submit(club_cached,t) for t in teams}
            for t in fu: cl[t]=fu[t].result()
    for ab in cl:
        if ab in eq: eq[ab]["last5"]=cl[ab].get("last5",[])
    an=[analyse_match(dom,ext,heure,eq,cl) for dom,ext,heure in base]
    def lead(c): return [{"nom":txt(p.get("lastName"),"?"),"prenom":txt(p.get("firstName"),""),"eq":txt(p.get("teamAbbrev"),""),"val":p.get("value",0),"photo":p.get("headshot",""),"id":p.get("id")} for p in ld.get(c,[])]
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

PAGE = r'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>NHL/KHL Analyzer by xLeo62</title>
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
.tabs button{flex:1;min-width:0;padding:10px 1px;border:0;background:transparent;color:var(--muted);border-radius:9px;font-size:11px;font-family:'Oswald',sans-serif;text-transform:uppercase;letter-spacing:.5px;font-weight:500}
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
.prow[data-pid]:not([data-pid=""]),.plrow{cursor:pointer}
.pmeta{font-size:12px;color:var(--muted);white-space:nowrap;text-align:right}
.plcount{font-size:12px;color:var(--muted);margin:-4px 0 10px}
.phead{display:flex;align-items:center;gap:14px}
.phead .ph{width:88px;height:88px;border-radius:50%;background:linear-gradient(180deg,#fff,#eaf3fb);border:1px solid var(--line);object-fit:cover;flex:0 0 auto}
.phead .pn{font-family:'Oswald',sans-serif;font-size:23px;font-weight:700;line-height:1.1}
.phead .ps{font-size:13px;color:var(--ice);font-weight:700;margin-top:3px;font-family:'Oswald',sans-serif;letter-spacing:.5px}
.phead .pt{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--muted);margin-top:4px}
.phead .pt img{width:22px;height:22px}
.infos{display:grid;grid-template-columns:1fr 1fr;gap:11px 14px;margin-top:14px;padding-top:12px;border-top:1px dashed var(--line)}
.infos .k{font-size:11px;color:var(--muted)}
.infos .v{font-size:14px;font-weight:600;color:var(--fg);margin-top:1px}
.tiles{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}
.tile{background:#fff;border:1px solid var(--line);border-radius:12px;padding:9px 2px;text-align:center;box-shadow:0 3px 10px rgba(11,34,56,.05);min-width:0}
.tile .tv{font-family:'Oswald',sans-serif;font-size:21px;font-weight:600;color:var(--fg);line-height:1.1}
.tile .tl{font-size:10px;color:var(--muted);margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
table.gl10{width:100%;border-collapse:collapse;font-size:12px;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 4px 14px rgba(11,34,56,.07)}
table.gl10 th,table.gl10 td{padding:7px 3px;border-bottom:1px solid var(--line);text-align:center;white-space:nowrap}
table.gl10 th{color:var(--muted);font-size:10px;text-transform:uppercase;font-family:'Oswald',sans-serif;background:var(--panel2);letter-spacing:.5px}
table.gl10 .l{text-align:left;padding-left:9px}
table.gl10 td.w{white-space:normal}
table.gl10 tr.tot td{font-weight:700;background:var(--panel2)}
table.gl10 td.hl{color:var(--fg);font-weight:700}
.small{font-size:11px;color:var(--muted);margin-top:6px;line-height:1.5}
.sumline{font-size:13px;color:var(--fg);margin:-2px 0 10px}
.moreh{width:100%;margin-top:10px}
h1 .sl{color:var(--muted);margin:0 1px;font-weight:500}
body:not(.khl) h1 .lgk,body.khl h1 .lgn{color:#9aaabb}
.lsw{display:flex;gap:6px;margin:12px 0 2px;background:#fff;border:1px solid var(--line);border-radius:14px;padding:5px;box-shadow:0 3px 12px rgba(11,34,56,.06)}
.lsw button{flex:1;border:0;border-radius:10px;padding:9px 4px 8px;font-family:'Oswald',sans-serif;font-size:19px;font-weight:700;letter-spacing:1.5px;color:var(--muted);background:transparent;line-height:1.1}
.lsw button small{display:block;font-family:-apple-system,Roboto,Arial,sans-serif;font-size:10px;font-weight:500;letter-spacing:0;margin-top:2px;opacity:.8}
.lsw button[data-lg="nhl"].on{background:#0a6cb4;color:#fff;box-shadow:0 3px 10px rgba(10,108,180,.3)}
.lsw button[data-lg="khl"].on{background:#b5132e;color:#fff;box-shadow:0 3px 10px rgba(181,19,46,.3)}
body.khl{--bg:#f5eeeb;--panel:#ffffff;--panel2:#fbf4f1;--fg:#1d1418;--muted:#77666b;--line:#ecdcd6;--ice:#b5132e;--red:#1b2f5e}
body.khl::before{background:repeating-linear-gradient(115deg,rgba(255,255,255,.55) 0 2px,transparent 2px 10px),radial-gradient(760px 440px at 50% -70px,#fff,transparent 72%)}
body.khl header{background:linear-gradient(180deg,#fffdfc,#f8ebe7)}
body.khl header::before{border-color:rgba(181,19,46,.15)}
body.khl header::after{background:rgba(27,47,94,.3)}
body.khl .bl{background:rgba(181,19,46,.2)}
body.khl .refresh{box-shadow:0 3px 10px rgba(181,19,46,.3)}
body.khl .nhlonly{display:none !important}
body.khl h2::after{background:linear-gradient(90deg,rgba(181,19,46,.3),transparent)}
body.khl .card::before{background:linear-gradient(180deg,var(--ice),rgba(181,19,46,.22))}
body:not(.khl) #khlv{display:none}
#khlv{margin-top:12px}
.kbtn{width:100%;padding:13px;border:0;border-radius:12px;background:var(--ice);color:#fff;font-weight:700;font-size:15px;margin-top:10px}
.kbtn.alt{background:#fff;color:var(--ice);border:1px solid var(--line)}
.kstep{display:flex;justify-content:space-between;gap:8px;padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
.kstep:last-child{border-bottom:0}.kstep span{color:var(--muted);font-size:11px;white-space:nowrap}
.klogos{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;margin-top:8px}
.klogos div{background:#fff;border:1px solid var(--line);border-radius:10px;aspect-ratio:1;display:flex;align-items:center;justify-content:center;padding:4px}
.klogos img{max-width:100%;max-height:100%}
.kplayer{display:flex;gap:12px;align-items:center}
.kplayer img{width:70px;height:70px;border-radius:50%;object-fit:cover;background:var(--panel2);border:1px solid var(--line)}
#khltxt{width:100%;height:160px;margin-top:10px;font-family:monospace;font-size:11px;border:1px solid var(--line);border-radius:10px;padding:8px;display:none}
.pbtn{width:100%;margin-top:11px;background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:10px 12px;font-size:12px;color:var(--ice);text-align:left;display:flex;justify-content:space-between;align-items:center;gap:8px}
.pbtn b{font-weight:700}.pbtn span{font-weight:500;color:var(--muted);font-size:11px;white-space:nowrap}
.pbox{margin-top:4px}
.pbt{display:flex;align-items:center;gap:7px;font-family:'Oswald',sans-serif;font-weight:700;font-size:14px;margin:12px 0 6px;letter-spacing:.3px}
.pbt img{width:22px;height:22px}
table.ptab{box-shadow:none;border:1px solid var(--line)}
table.ptab td{padding:6px 3px}
table.ptab tr[data-pid]{cursor:pointer}
.daychips{display:flex;gap:8px;margin-bottom:12px}
.dchip{flex:1;background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 6px;font-family:'Oswald',sans-serif;font-size:16px;font-weight:700;color:var(--fg);text-transform:uppercase;letter-spacing:.5px;box-shadow:0 3px 10px rgba(11,34,56,.05);display:flex;flex-direction:column;align-items:center;gap:2px}
.dchip span{font-family:-apple-system,Roboto,Arial,sans-serif;font-size:11px;font-weight:500;color:var(--muted);text-transform:none;letter-spacing:0}
.dchip.on{background:var(--ice);border-color:var(--ice);color:#fff;box-shadow:0 3px 10px rgba(10,108,180,.28)}
.dchip.on span{color:#dbeeff}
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
<header><span class="bl a"></span><span class="bl b"></span><h1><span class="lgn">NHL</span><span class="sl">/</span><span class="lgk">KHL</span> <span class="p">ANALYZER</span><small>by xLeo62</small></h1><button class="refresh" id="refresh">&#8635; Live</button></header>
<div class="lsw"><button data-lg="nhl" class="on">NHL<small>Amérique du Nord</small></button><button data-lg="khl">KHL<small>Europe de l&#39;Est et Asie</small></button></div>
<div class="sub nhlonly" id="sub"></div>
<div class="search nhlonly"><input id="q" placeholder="Cherche une equipe (Canadiens, Oilers...)"><button class="ask" id="ask">OK</button></div>
<div class="chips nhlonly" id="chips"></div>
<div id="rep" class="nhlonly"></div>
<button class="legbtn nhlonly" id="legbtn"><span>&#9432; Legende : que veulent dire les %</span><span class="ar" id="legar">+</span></button>
<div class="leg hide nhlonly" id="leg"><dl>
<dt>Les pourcentages</dt>
<dd><span class="k">72%<sup class="m">**</sup></span> = <b>probabilite de victoire</b> de l equipe (la barre bleue / rouge). Elle bouge en direct avec le score et le temps restant.</dd>
<dd><span class="k">But 14%<sup class="m">*</sup></span> = chance que ce <b>joueur marque</b> au moins un but <b>dans le match</b>, selon ses stats de la saison, l adversaire et son gardien (onglets Matchs et A venir, case &laquo; Chances des joueurs &raquo;).</dd>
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
<div class="tabs nhlonly"><button data-v="matchs" class="on">Matchs</button><button data-v="avenir">À venir</button><button data-v="live">Live</button><button data-v="equipes">Equipes</button><button data-v="fiches">Joueurs</button><button data-v="classement">Classt</button></div>
<div id="content" class="nhlonly"></div>
<div id="khlv"></div>
<div class="foot nhlonly">Estimations &middot; gardien probable, pas confirme &middot; Donnees : NHL.</div>
</div><script>
var S=__DATA__, vue='matchs', prevGoals={}, flashSet={}, selTeam=null, eqKey=null, tdCache={};
function norm(s){s=s.toLowerCase();var m={'à':'a','â':'a','ä':'a','é':'e','è':'e','ê':'e','ë':'e','î':'i','ï':'i','ô':'o','ö':'o','û':'u','ù':'u','ü':'u','ç':'c'};var o='';for(var i=0;i<s.length;i++)o+=(m[s[i]]||s[i]);return o;}
function liveOf(a){if(!S.live)return null;for(var i=0;i<S.live.length;i++){var m=S.live[i];if(m.ext===a.ext&&m.dom===a.dom)return m;}return null;}
function liveProba(a,lv){var per=lv.per||1;var cr=20;if(lv.clock){var pp=(''+lv.clock).split(':');if(pp.length===2)cr=(parseInt(pp[0],10)||0)+(parseInt(pp[1],10)||0)/60;}var rem;if(lv.etat==='FUT'||lv.etat==='PRE')rem=60;else if(lv.etat==='FINAL'||lv.etat==='OFF')rem=0;else{if(per>3)rem=Math.max(0,cr);else rem=Math.max(0,60-((per-1)*20+(20-cr)));}var dr=((a.xd||0)/60)*rem,er=((a.xe||0)/60)*rem;function po(k,l){if(l<=0)return k===0?1:0;var f=1;for(var i=2;i<=k;i++)f*=i;return Math.pow(l,k)*Math.exp(-l)/f;}var sd=lv.sd||0,se=lv.se||0,pDom=0,pTie=0;for(var i=0;i<=10;i++){for(var j=0;j<=10;j++){var p=po(i,dr)*po(j,er);var fd=sd+i,fe=se+j;if(fd>fe)pDom+=p;else if(fd===fe)pTie+=p;}}return Math.round((pDom+pTie*0.5)*100);}
function gameCard(a,key,o){o=o||{};var nz={nom:'?',logo:'',v:'?',d:'?',dp:'?'};var d=S.eq[a.dom]||nz,x=S.eq[a.ext]||nz;var pd=o.pd!=null?o.pd:Math.round(a.pd||0);if(isNaN(pd))pd=50;var pe=100-pd;
var h='<div class="card'+(o.fl||'')+'">'+(o.fl?'<div class="butbanner">&#9889; BUT !</div>':'')+(o.ban||'');
h+='<div class="teams"><div class="team"><div class="logo"><img src="'+x.logo+'"></div><div class="tn">'+x.nom+'</div><div class="tr">'+x.v+'-'+x.d+'-'+x.dp+'</div></div><div class="vs">@</div><div class="team"><div class="logo"><img src="'+d.logo+'"></div><div class="tn">'+d.nom+'</div><div class="tr">'+d.v+'-'+d.d+'-'+d.dp+'</div></div></div>';
h+='<div class="time">'+(a.jour?a.jour+' &middot; ':'')+a.heure+' (ton heure)</div>';
h+='<div class="xg"><span class="n cnt" data-v="'+a.xe+'">'+a.xe+'</span><span class="l">BUTS PREVUS</span><span class="n cnt" data-v="'+a.xd+'">'+a.xd+'</span></div><div class="bar"><span class="e" style="width:'+pe+'%"></span><span class="d" style="width:'+pd+'%"></span></div><div class="probs"><span>'+a.ext+' '+pe+'%<sup class="m">**</sup></span><span>'+a.dom+' '+pd+'%<sup class="m">**</sup></span></div>';
h+='<div class="goalies">Gardiens probables : '+(a.ge?esc(a.ge.nom):'?')+(a.ge&&a.ge.arret?' ('+Math.round(a.ge.arret*100)+'%)':'')+' &middot; '+(a.gd?esc(a.gd.nom):'?')+(a.gd&&a.gd.arret?' ('+Math.round(a.gd.arret*100)+'%)':'')+'</div>';
return h+pbox(a,key)+'</div>';}
function rMatchs(){if(!S.an.length)return '<div class="status">Aucun match aujourd&#39;hui. Regarde l&#39;onglet À venir.</div>';var h='<div class="plcount">Matchs du jour &middot; heures de Paris</div>';S.an.forEach(function(a){var lv=liveOf(a);var pd=lv?liveProba(a,lv):Math.round(a.pd||0);if(isNaN(pd))pd=50;var fl=(lv&&flashSet[lv.ext+"@"+lv.dom])?' flash':'';var ban='';if(lv&&(lv.etat==='LIVE'||lv.etat==='CRIT')){ban='<div style="text-align:center;margin:0 0 8px"><span class="score">'+lv.ext+' <span style="color:var(--ice)">'+lv.se+'</span> - <span style="color:var(--ice)">'+lv.sd+'</span> '+lv.dom+'</span> <span class="live">LIVE P'+lv.per+(lv.clock?' '+lv.clock:'')+'</span></div>';}else if(lv&&(lv.etat==='FINAL'||lv.etat==='OFF')){ban='<div style="text-align:center;margin:0 0 8px;color:var(--muted);font-family:Oswald,sans-serif"><span class="score" style="color:var(--fg)">'+lv.ext+' '+lv.se+' - '+lv.sd+' '+lv.dom+'</span>  FINAL</div>';}h+=gameCard(a,'m'+a.ext+a.dom,{pd:pd,ban:ban,fl:fl});});return h;}
function pct(v){return v==null||v===''?'–':v+'%';}
function teamBlock(ab,list){var te=S.eq[ab];var h='<div class="pbt">'+(te&&te.logo?'<img src="'+te.logo+'" alt="">':'')+esc(te?te.nom:ab)+'</div>';if(!list||!list.length)return h+'<div class="small">Données joueurs indisponibles pour le moment.</div>';var L=list.slice().sort(function(p,q){return (q.point||0)-(p.point||0);});h+='<table class="gl10 ptab"><tr><th class="l">Joueur</th><th>But<sup class="m">*</sup></th><th>Passe<sup class="m">***</sup></th><th>Point</th></tr>';L.forEach(function(p){h+='<tr'+(p.id?' data-pid="'+esc(p.id)+'"':'')+'><td class="l w">'+esc(p.nom)+' <span class="tm">'+esc(p.poste||'')+'</span></td><td'+(p.but>=40?' class="hl"':'')+'>'+pct(p.but)+'</td><td'+(p.passe>=40?' class="hl"':'')+'>'+pct(p.passe)+'</td><td'+(p.point>=50?' class="hl"':'')+'>'+pct(p.point)+'</td></tr>';});return h+'</table>';}
var openBox={};
function pbLabel(op){return '<b>'+(op?'&#9662;':'&#9656;')+' Chances des joueurs</b><span>But<sup class="m">*</sup> &middot; Passe<sup class="m">***</sup> &middot; Point</span>';}
function pbox(a,key){var op=!!openBox[key];return '<button class="pbtn" data-tog="'+key+'">'+pbLabel(op)+'</button><div class="pbox" id="pb_'+key+'" style="display:'+(op?'block':'none')+'">'+teamBlock(a.ext,a.je)+teamBlock(a.dom,a.jd)+'<div class="small">Chance que le joueur marque au moins 1 but (*), donne au moins 1 passe décisive (***) ou fasse au moins 1 point <b>dans ce match</b> : ses stats de la saison, ajustées selon l&#39;adversaire, son gardien et le lieu du match. Touche un joueur pour ouvrir sa fiche.</div></div>';}
document.getElementById('content').addEventListener('click',function(e){var el=e.target;while(el&&el!==this&&!(el.getAttribute&&el.getAttribute('data-tog')))el=el.parentNode;if(!el||el===this)return;var k=el.getAttribute('data-tog'),bx=document.getElementById('pb_'+k);if(!bx)return;var op=bx.style.display==='none';bx.style.display=op?'block':'none';if(op)openBox[k]=1;else delete openBox[k];el.innerHTML=pbLabel(op);});
var AV=null,avT=0,avLoading=false,avDay=0,avKey=null;
function dlabel(d){if(!d||d.length<10)return d||'';var x=new Date(d.slice(0,10)+'T12:00:00');return ['dim.','lun.','mar.','mer.','jeu.','ven.','sam.'][x.getDay()]+' '+d.slice(8,10)+'/'+d.slice(5,7);}
function dlong(d){if(!d||d.length<10)return d||'';var x=new Date(d.slice(0,10)+'T12:00:00');return ['dimanche','lundi','mardi','mercredi','jeudi','vendredi','samedi'][x.getDay()]+' '+x.getDate()+' '+['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'][x.getMonth()];}
function rAvenir(){return '<div id="avc"></div>';}
function wireAvenir(){drawAvenir();if(!AV||Date.now()-avT>1800000)loadAvenir();}
function loadAvenir(){if(avLoading)return;avLoading=true;jget('avenir.json?t='+Date.now(),60000).then(function(d){avLoading=false;if(d&&d.ok&&d.days){AV=d.days;avT=Date.now();}if(!AV)throw new Error('ko');drawAvenir();}).catch(function(){avLoading=false;if(AV)return;var c=document.getElementById('avc');if(!c)return;c.innerHTML='<div class="status">Matchs à venir indisponibles pour le moment.<br><button class="back" style="margin:10px 0 0">&#8635; Réessayer</button></div>';var bt=c.getElementsByTagName('button')[0];if(bt)bt.onclick=function(){c.innerHTML='<div class="status">Chargement...</div>';loadAvenir();};});}
function drawAvenir(){var c=document.getElementById('avc');if(!c)return;if(!AV){c.innerHTML='<div class="status">Calcul des pronostics des prochains matchs...<br><span style="font-size:11px">(quelques secondes la première fois)</span></div>';return;}if(!AV.length){c.innerHTML='<div class="status">Aucun match prévu dans les prochains jours.</div>';return;}if(avDay>=AV.length)avDay=0;
var h='<div class="daychips">'+AV.map(function(d,i){var n=d.games.length;return '<button class="dchip'+(i===avDay?' on':'')+'" data-day="'+i+'">'+dlabel(d.date)+'<span>'+n+' match'+(n>1?'s':'')+'</span></button>';}).join('')+'</div>';
var D=AV[avDay];h+='<div class="plcount">Soirée NHL du '+dlong(D.date)+' &middot; heures de Paris (souvent dans la nuit qui suit)</div>';
if(!D.games.length)h+='<div class="status">Aucun match ce jour-là.</div>';D.games.forEach(function(a){h+=gameCard(a,'a'+D.date+a.ext+a.dom,null);});
c.innerHTML=h;var bs=c.querySelectorAll('[data-day]');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){avDay=+this.getAttribute('data-day');drawAvenir();};}
function leadersBox(){if(!S.but||!S.but.length)return '';function t(ti,li){var hh='<div class="pbt">'+ti+'</div><div class="card" style="padding:2px 12px">';li.slice(0,5).forEach(function(p,i){hh+='<div class="prow" data-pid="'+esc(p.id||'')+'"><div class="rk">'+(i+1)+'</div><img src="'+esc(p.photo)+'" loading="lazy" alt=""><div class="nm">'+esc((p.prenom||'')+' '+(p.nom||''))+' <span class="tm">'+esc(p.eq)+'</span></div><div class="vl">'+esc(p.val)+'</div></div>';});return hh+'</div>';}return '<h2>Meilleurs de la ligue</h2>'+t('Buteurs',S.but)+t('Passeurs',S.pas||[]);}
function rJoueurs(){var h='<h2>Chances des joueurs (ce soir)</h2>';if(!S.an.length)h+='<div class="status">Aucun match aujourd hui.</div>';S.an.forEach(function(a){h+='<div class="card"><div style="text-align:center;color:var(--muted);font-size:12px;margin-bottom:2px">'+a.ext+' @ '+a.dom+' ('+a.heure+')</div>'+teamBlock(a.ext,a.je)+teamBlock(a.dom,a.jd)+'</div>';});if(S.but&&S.but.length){function t(ti,li){var hh='<h2>'+ti+'</h2><div class="card" style="padding:2px 12px">';li.slice(0,10).forEach(function(p,i){hh+='<div class="prow" data-pid="'+(p.id||'')+'"><div class="rk">'+(i+1)+'</div><img src="'+p.photo+'"><div class="nm">'+p.prenom+' '+p.nom+' <span class="tm">'+p.eq+'</span></div><div class="vl">'+p.val+'</div></div>';});return hh+'</div>';}h+=t('Meilleurs buteurs (ligue)',S.but)+t('Meilleurs passeurs (ligue)',S.pas);}return h;}
function rClass(){var a=Object.keys(S.eq).map(function(k){return S.eq[k];}).sort(function(x,y){return y.pts-x.pts;});if(!a.length)return '<div class="status">Classement indisponible.</div>';var h='<table class="stand"><tr><th class="t">Equipe</th><th>MJ</th><th>V</th><th>D</th><th>DP</th><th>PTS</th></tr>';a.forEach(function(t){h+='<tr><td class="t"><img class="mini" src="'+t.logo+'">'+t.nom+'</td><td>'+t.gp+'</td><td>'+t.v+'</td><td>'+t.d+'</td><td>'+t.dp+'</td><td><b style="color:var(--ice)">'+t.pts+'</b></td></tr>';});return h+'</table>';}
function ticker(){if(!S.live)return '';var all=[];S.live.forEach(function(m){(m.goals||[]).forEach(function(g){all.push(g);});});if(!all.length)return '';all.sort(function(a,b){if(a.per!==b.per)return b.per-a.per;return (''+(b.t||'')).localeCompare(''+(a.t||''));});var h='<div style="background:#fff;border:1px solid var(--line);border-left:4px solid var(--red);border-radius:12px;padding:10px 12px;margin-bottom:12px;font-size:12px;box-shadow:0 4px 14px rgba(11,34,56,.07)"><div style="color:var(--red);font-family:Oswald,sans-serif;font-size:11px;letter-spacing:1px;margin-bottom:4px">DERNIERS BUTS</div>';all.slice(0,6).forEach(function(g){var lg=(S.eq[g.eq]&&S.eq[g.eq].logo)?S.eq[g.eq].logo:'';h+='<div class="gl" style="padding:2px 0"><img src="'+lg+'"><span class="tm">P'+g.per+' '+g.t+'</span><span class="sc">'+g.j+'</span><span class="as">['+g.eq+']</span></div>';});return h+'</div>';}
function rLive(){if(!S.live||!S.live.length)return '<div class="status">Aucun match aujourd hui.</div>';var h=ticker();S.live.forEach(function(m){var k=m.ext+"@"+m.dom;var fl=flashSet[k]?' flash':'';var et=m.etat,lbl;if(et==='LIVE'||et==='CRIT'){lbl='<span class="live">LIVE P'+m.per+(m.clock?' '+m.clock:'')+'</span>';}else if(et==='FINAL'||et==='OFF'){lbl='<span style="color:var(--muted);font-size:11px;font-family:Oswald,sans-serif">TERMINE</span>';}else{lbl='<span style="color:var(--ice);font-size:11px;font-family:Oswald,sans-serif">A VENIR</span>';}h+='<div class="card'+fl+'">'+(fl?'<div class="butbanner">&#9889; BUT !</div>':'')+'<div style="display:flex;justify-content:space-between;align-items:center"><div class="score">'+m.ext+' <span style="color:var(--ice)">'+m.se+'</span> - <span style="color:var(--ice)">'+m.sd+'</span> '+m.dom+'</div>'+lbl+'</div>';if(m.goals&&m.goals.length){h+='<div style="margin-top:10px">';m.goals.forEach(function(g){var lg=(S.eq[g.eq]&&S.eq[g.eq].logo)?S.eq[g.eq].logo:'';h+='<div class="gl"><img src="'+lg+'"><span class="tm">P'+g.per+' '+g.t+'</span><span class="sc">'+g.j+'</span><span class="as">'+(g.a&&g.a.length?g.a.join(', '):'')+'</span></div>';});h+='</div>';}else if(et!=='FUT'&&et!=='PRE'){h+='<div style="font-size:12px;color:var(--muted);margin-top:6px">Pas encore de but</div>';}h+='</div>';});return h;}
function liveDot(){var any=false;(S.live||[]).forEach(function(m){if(m.etat==='LIVE'||m.etat==='CRIT')any=true;});var btn=document.querySelector('.tabs button[data-v="live"]');if(btn)btn.innerHTML='Live'+(any?' <span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--red);vertical-align:middle;animation:pulse 1.3s infinite"></span>':'');}
function animNumbers(c){var els=c.querySelectorAll('.cnt');for(var i=0;i<els.length;i++){(function(el){var raw=el.getAttribute('data-v');var tgt=parseFloat(raw);if(isNaN(tgt))return;var dec=raw.indexOf('.')>=0?1:0;var t0=Date.now();function st(){var p=Math.min(1,(Date.now()-t0)/550);var v=tgt*p;el.textContent=dec?v.toFixed(1):Math.round(v);if(p<1)requestAnimationFrame(st);}st();})(els[i]);}}
function render(anim){try{render0(anim);}catch(e){var ec=document.getElementById('content');if(ec&&!ec.innerHTML.length)ec.innerHTML='<div class="status">Chargement des donnees...</div>';}}
function render0(anim){liveDot();var c=document.getElementById('content');if(vue==='equipes'){var ek='E'+selTeam;if(!anim&&eqKey===ek)return;eqKey=ek;}else{eqKey=null;}if(vue==='fiches'){var fk='F'+selPlayer;if(!anim&&fiKey===fk)return;fiKey=fk;}else{fiKey=null;}if(vue==='avenir'){if(!anim&&avKey==='A')return;avKey='A';}else{avKey=null;}c.innerHTML=vue==='matchs'?rMatchs():vue==='joueurs'?rJoueurs():vue==='live'?rLive():vue==='equipes'?rEquipes():vue==='fiches'?rFiches():vue==='avenir'?rAvenir():rClass();if(vue==='equipes')wireEq();if(vue==='fiches')wireFiches();if(vue==='avenir')wireAvenir();if(anim){c.classList.remove('anim');void c.offsetWidth;c.classList.add('anim');animNumbers(c);var bs=c.querySelectorAll('.bar span');for(var i=0;i<bs.length;i++){var b=bs[i],w=b.style.width;b.style.transition='none';b.style.width='0';void b.offsetWidth;b.style.transition='width .7s ease';b.style.width=w;}}}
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
document.querySelectorAll(".tabs button").forEach(function(b){b.onclick=function(){if(b.dataset.v==='fiches'){if(vue==='fiches'&&!selPlayer){plTeam=null;plQ='';}if(vue==='fiches'||plFromLink){selPlayer=null;plBack=null;plFromLink=false;}}vue=b.dataset.v;document.querySelectorAll(".tabs button").forEach(function(x){x.classList.remove("on");});b.classList.add("on");render(true);};});
var netFail=0,lastOk=0,pulling=false,scoreTimer=null;
function setStatus(){var sb=document.getElementById("sub");if(!sb)return;var h;if(netFail===0){h='<span class="dot ok"></span> EN DIRECT &middot; maj '+(lastOk?new Date(lastOk).toLocaleTimeString():(S.maj||""));}else if(netFail<3){h='<span class="dot warn"></span> Reconnexion...'+(lastOk?' &middot; dernier contact '+new Date(lastOk).toLocaleTimeString():"");}else{h='<span class="dot bad"></span> Serveur en veille, reveil en cours (30-60s)...';}sb.innerHTML=h;}
function jget(u,ms){return new Promise(function(ok,ko){var ctl=null;try{ctl=new AbortController();}catch(e){}var to=setTimeout(function(){try{if(ctl)ctl.abort();}catch(e){}ko(new Error("timeout"));},ms||12000);fetch(u,ctl?{signal:ctl.signal}:{}).then(function(r){clearTimeout(to);if(!r.ok){ko(new Error("http"));return;}r.json().then(ok,ko);}).catch(function(e){clearTimeout(to);ko(e);});});}
function anyLive(){var a=false;(S.live||[]).forEach(function(m){if(m.etat==="LIVE"||m.etat==="CRIT")a=true;});return a;}
function planScores(ms){if(scoreTimer)clearTimeout(scoreTimer);scoreTimer=setTimeout(pullScores,ms);}
function pullScores(){if(pulling){planScores(5000);return;}pulling=true;jget("scores.json?t="+Date.now(),12000).then(function(d){pulling=false;var g=(d&&d.games)?d.games:(Object.prototype.toString.call(d)==="[object Array]"?d:null);if(d&&d.ok===false){netFail++;setStatus();planScores(netFail<3?4000:12000);return;}netFail=0;lastOk=Date.now();if(g)majScores(g);setStatus();planScores(anyLive()?15000:45000);}).catch(function(){pulling=false;netFail++;setStatus();planScores(netFail===1?3000:(netFail<4?6000:15000));});}
function pullStandings(){jget("standings.json?t="+Date.now(),12000).then(function(arr){if(arr&&arr.length){arr.forEach(function(t){var e=S.eq[t.ab];if(e){e.v=t.v;e.d=t.d;e.dp=t.dp;e.pts=t.pts;}});render();}}).catch(function(){});}
setInterval(pullStandings,45000);
setInterval(function(){fetch("data.json?t="+Date.now()).then(function(r){return r.json();}).then(function(nd){if(!nd||!nd.eq||!nd.an)return;var cur=S.live;S=nd;if(cur&&cur.length)S.live=cur;render();}).catch(function(){});},120000);
var plBack=null,plFromLink=false,plScroll=0;
function setTab(v){document.querySelectorAll('.tabs button').forEach(function(x){x.classList.toggle('on',x.getAttribute('data-v')===v);});}
var PIDX=null,pidxT=0,pidxPart='',pidxLoading=false,plTeam=null,plQ='',selPlayer=null,pdCache={},fiKey=null;
var DIA=new RegExp('['+String.fromCharCode(768)+'-'+String.fromCharCode(879)+']','g');
function nrm(s){s=String(s||'');try{s=s.normalize('NFD').replace(DIA,'');}catch(e){}return norm(s);}
var PAYS={CAN:['CA','Canada'],USA:['US','États-Unis'],SWE:['SE','Suède'],FIN:['FI','Finlande'],RUS:['RU','Russie'],CZE:['CZ','Tchéquie'],SVK:['SK','Slovaquie'],CHE:['CH','Suisse'],DEU:['DE','Allemagne'],AUT:['AT','Autriche'],LVA:['LV','Lettonie'],DNK:['DK','Danemark'],NOR:['NO','Norvège'],FRA:['FR','France'],SVN:['SI','Slovénie'],BLR:['BY','Biélorussie'],UKR:['UA','Ukraine'],KAZ:['KZ','Kazakhstan'],GBR:['GB','Royaume-Uni'],AUS:['AU','Australie'],NLD:['NL','Pays-Bas'],ITA:['IT','Italie'],POL:['PL','Pologne'],JPN:['JP','Japon'],KOR:['KR','Corée du Sud'],HUN:['HU','Hongrie'],EST:['EE','Estonie'],LTU:['LT','Lituanie'],BHS:['BS','Bahamas'],JAM:['JM','Jamaïque'],NGA:['NG','Nigeria'],CHN:['CN','Chine'],TWN:['TW','Taïwan'],HRV:['HR','Croatie'],BEL:['BE','Belgique'],ZAF:['ZA','Afrique du Sud'],BRA:['BR','Brésil'],SRB:['RS','Serbie'],ROU:['RO','Roumanie'],BRN:['BN','Brunei'],VEN:['VE','Venezuela'],ISR:['IL','Israël'],ESP:['ES','Espagne'],IRL:['IE','Irlande'],NZL:['NZ','Nouvelle-Zélande'],MEX:['MX','Mexique'],UZB:['UZ','Ouzbékistan'],GEO:['GE','Géorgie'],LUX:['LU','Luxembourg'],BGR:['BG','Bulgarie'],GRC:['GR','Grèce'],PRT:['PT','Portugal'],HKG:['HK','Hong Kong'],SGP:['SG','Singapour'],PHL:['PH','Philippines'],IND:['IN','Inde'],TUR:['TR','Turquie']};
function flag(c){var x=PAYS[c];if(!x)return '';try{return String.fromCodePoint(127462+x[0].charCodeAt(0)-65,127462+x[0].charCodeAt(1)-65);}catch(e){return '';}}
function paysN(c){var x=PAYS[c];return x?x[1]:(c||'–');}
function age(bd){if(!bd||bd.length<10)return '';var b=new Date(bd.slice(0,10)+'T12:00:00'),n=new Date(),a=n.getFullYear()-b.getFullYear();if(n.getMonth()<b.getMonth()||(n.getMonth()===b.getMonth()&&n.getDate()<b.getDate()))a--;return isNaN(a)?'':a+' ans';}
function dfr(d){return d&&d.length>=10?d.slice(8,10)+'/'+d.slice(5,7)+'/'+d.slice(0,4):(d||'');}
function sfmt(x){x=String(x||'');return x.length===8?x.slice(0,4)+'-'+x.slice(6,8):x;}
function posfr(p,lg){var m={C:['C','Centre'],L:['AG','Ailier gauche'],R:['AD','Ailier droit'],D:['D','Défenseur'],G:['G','Gardien']};var x=m[p];return x?(lg?x[1]:x[0]):(p||'');}
function grp(p){return p==='G'?'G':(p==='D'?'D':'F');}
function esc(x){return String(x==null?'':x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function nv(v,dec){if(v==null||v==='')return '–';if(dec!=null){var f=parseFloat(v);return isNaN(f)?'–':f.toFixed(dec);}return esc(v);}
function pmf(v){if(v==null||v==='')return '–';v=parseInt(v,10);return isNaN(v)?'–':(v>0?'+'+v:String(v));}
function svf(v){if(v==null||v==='')return '–';var f=parseFloat(v);if(isNaN(f))return '–';return f<=1?f.toFixed(3).replace(/^0/,''):f.toFixed(1);}
function rFiches(){if(selPlayer)return '<button class="back" id="backpl">&#8592; '+(plBack?'Retour':'Retour à la liste')+'</button><div id="pd"></div>';return '<h2>Fiches joueurs</h2><div class="search" style="margin-bottom:12px"><input id="pq" placeholder="Nom d&#39;un joueur (ex : Suzuki, McDavid)" value="'+esc(plQ)+'" autocomplete="off"></div><div id="plist"></div>';}
function wireFiches(){if(selPlayer){var b=document.getElementById('backpl');if(b)b.onclick=function(){selPlayer=null;if(plBack){var v=plBack,y=plScroll;plBack=null;plFromLink=false;vue=v;setTab(v);render(true);try{window.scrollTo(0,y);}catch(e){}}else{render(true);}};loadPlayer(selPlayer);return;}var q=document.getElementById('pq');if(q)q.oninput=function(){plQ=this.value;drawPlist();};drawPlist();if(!PIDX||Date.now()-pidxT>3600000)loadPidx();}
function loadPidx(){if(pidxLoading)return;pidxLoading=true;jget('players.json?t='+Date.now(),60000).then(function(d){pidxLoading=false;if(d&&d.ok&&d.p&&d.p.length){PIDX=d.p;pidxPart=(d.teams_ok<d.teams)?(d.teams_ok+'/'+d.teams):'';pidxT=pidxPart?Date.now()-3300000:Date.now();}if(!PIDX)throw new Error('ko');drawPlist();}).catch(function(){pidxLoading=false;if(PIDX)return;var pl=document.getElementById('plist');if(!pl)return;pl.innerHTML='<div class="status">Liste des joueurs indisponible pour le moment.<br><button class="back" style="margin:10px 0 0">&#8635; Réessayer</button></div>';var bt=pl.getElementsByTagName('button')[0];if(bt)bt.onclick=function(){pl.innerHTML='<div class="status">Chargement...</div>';loadPidx();};});}
function prow2(p){return '<div class="prow plrow" data-id="'+esc(p.id)+'"><img src="'+esc(p.ph)+'" loading="lazy" alt=""><div class="nm">'+esc(p.n)+' <span class="tm">'+(p.no!=null?'#'+esc(p.no)+' &middot; ':'')+posfr(p.p)+(plTeam?'':' &middot; '+esc(p.t))+'</span></div><div class="pmeta">'+flag(p.c)+' '+age(p.b)+'</div></div>';}
function wirePl(c){var rs=c.querySelectorAll('.plrow');for(var i=0;i<rs.length;i++)rs[i].onclick=function(){selPlayer=this.getAttribute('data-id');plBack=null;plFromLink=false;render(true);try{window.scrollTo(0,0);}catch(e){}};}
function drawPlist(){var pl=document.getElementById('plist');if(!pl)return;if(!PIDX){pl.innerHTML='<div class="status">Chargement de tous les joueurs NHL...<br><span style="font-size:11px">(quelques secondes la première fois)</span></div>';return;}
var part=pidxPart?'<div class="small" style="margin:-4px 0 10px">Liste incomplète ('+pidxPart+' équipes chargées), elle se complète toute seule.</div>':'';
var q=nrm(plQ.trim());
if(q.length>=2){var r=PIDX.filter(function(p){return nrm(p.n).indexOf(q)>=0;});r.sort(function(a,b){return (nrm(a.n).indexOf(q)-nrm(b.n).indexOf(q))||(a.n<b.n?-1:1);});pl.innerHTML=part+(r.length?'<div class="plcount">'+r.length+' joueur'+(r.length>1?'s':'')+(r.length>50?' (50 premiers affichés)':'')+'</div><div class="card" style="padding:2px 12px">'+r.slice(0,50).map(prow2).join('')+'</div>':'<div class="status">Aucun joueur actuel de la NHL ne correspond à « '+esc(plQ)+' ».</div>');wirePl(pl);return;}
if(plTeam){var list=PIDX.filter(function(p){return p.t===plTeam;}),te=S.eq[plTeam];var h='<button class="back" id="pltback">&#8592; Toutes les équipes</button><div class="card teamhead" style="padding:12px 14px">'+(te&&te.logo?'<div class="logo big"><img src="'+te.logo+'"></div>':'')+'<div><div class="thn">'+esc(te?te.nom:plTeam)+'</div><div class="thf">'+list.length+' joueurs dans l&#39;effectif actuel</div></div></div>';
[['F','Attaquants'],['D','Défenseurs'],['G','Gardiens']].forEach(function(gr){var L=list.filter(function(p){return grp(p.p)===gr[0];});L.sort(function(a,b){return (a.no||99)-(b.no||99);});if(L.length)h+='<h2>'+gr[1]+' ('+L.length+')</h2><div class="card" style="padding:2px 12px">'+L.map(prow2).join('')+'</div>';});
pl.innerHTML=part+h;document.getElementById('pltback').onclick=function(){plTeam=null;drawPlist();};wirePl(pl);return;}
var cnt={};PIDX.forEach(function(p){cnt[p.t]=(cnt[p.t]||0)+1;});var ks=Object.keys(cnt).sort(function(a,b){var na=S.eq[a]?S.eq[a].nom:a,nb=S.eq[b]?S.eq[b].nom:b;return na<nb?-1:1;});
var h=leadersBox()+'<div class="plcount">'+PIDX.length+' joueurs actuellement en NHL &middot; choisis une équipe ou tape un nom</div>'+part+'<div class="grid">';
ks.forEach(function(ab){var t=S.eq[ab];h+='<button class="tbtn" data-pt="'+ab+'">'+(t&&t.logo?'<img src="'+t.logo+'">':'<span style="font-family:Oswald,sans-serif;font-weight:700;font-size:18px;color:var(--ice);height:40px;line-height:40px">'+ab+'</span>')+'<span class="n">'+esc(t?t.nom:ab)+'</span><span class="r">'+cnt[ab]+' joueurs</span></button>';});
pl.innerHTML=h+'</div>';var bs=pl.querySelectorAll('[data-pt]');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){plTeam=this.getAttribute('data-pt');drawPlist();try{window.scrollTo(0,0);}catch(e){}};}
function loadPlayer(id,tries){tries=tries||0;var pd=document.getElementById('pd');if(!pd)return;pd.setAttribute('data-id',id);var c=pdCache[id];if(c&&Date.now()-c.t<1800000){pd.innerHTML=renderPlayer(c.p);wireHist(pd);return;}pd.innerHTML='<div class="status">Chargement de la fiche...</div>';
jget('player?id='+id+'&t='+Date.now(),45000).then(function(d){var t=document.getElementById('pd');if(!t||t.getAttribute('data-id')!==String(id))return;if(!d||!d.ok||!d.p)throw new Error('ko');pdCache[id]={t:Date.now(),p:d.p};t.innerHTML=renderPlayer(d.p);wireHist(t);}).catch(function(){var t=document.getElementById('pd');if(!t||t.getAttribute('data-id')!==String(id))return;if(tries<1){t.innerHTML='<div class="status">Serveur occupé, nouvel essai...</div>';setTimeout(function(){loadPlayer(id,tries+1);},4000);return;}t.innerHTML='<div class="status">Fiche indisponible pour le moment.<br><button class="back" style="margin:10px 0 0">&#8635; Réessayer</button></div>';var bt=t.getElementsByTagName('button')[0];if(bt)bt.onclick=function(){loadPlayer(id,0);};});}
function wireHist(t){var b=t.querySelector('#morehist');if(b)b.onclick=function(){var o=document.getElementById('othhist');if(!o)return;var sh=o.style.display==='none';o.style.display=sh?'block':'none';this.textContent=sh?'Masquer les autres ligues':'Voir aussi juniors et autres ligues';};}
function tiles(st,G){if(!st)return '<div class="status">Pas encore de match joué.</div>';var t=G?[['Matchs',nv(st.gamesPlayed)],['Victoires',nv(st.wins)],['Moyenne',nv(st.goalsAgainstAvg,2)],['% arrêts',svf(st.savePctg)],['Blanchiss.',nv(st.shutouts)]]:[['Matchs',nv(st.gamesPlayed)],['Buts',nv(st.goals)],['Passes',nv(st.assists)],['Points',nv(st.points)],['+/-',pmf(st.plusMinus)]];return '<div class="tiles">'+t.map(function(x){return '<div class="tile"><div class="tv">'+x[1]+'</div><div class="tl">'+x[0]+'</div></div>';}).join('')+'</div>';}
function htab(rows,lg,G){var h='<table class="gl10"><tr><th class="l">Saison</th><th class="l">Équipe</th>'+(lg?'<th>Ligue</th>':'')+(G?'<th>MJ</th><th>V</th><th>Moy.</th><th>% arr.</th>':'<th>MJ</th><th>B</th><th>A</th><th>Pts</th>')+'</tr>';rows.forEach(function(x){h+='<tr><td class="l">'+sfmt(x.s)+'</td><td class="l w">'+esc(x.tm)+'</td>'+(lg?'<td>'+esc(x.lg)+'</td>':'')+(G?'<td>'+nv(x.gp)+'</td><td>'+nv(x.w)+'</td><td>'+nv(x.gaa,2)+'</td><td>'+svf(x.sv)+'</td>':'<td>'+nv(x.gp)+'</td><td>'+nv(x.g)+'</td><td>'+nv(x.a)+'</td><td class="hl">'+nv(x.p)+'</td>')+'</tr>';});return h+'</table>';}
function renderPlayer(p){var G=p.pos==='G',L=p.last||[];
var h='<div class="card"><div class="phead"><img class="ph" src="'+esc(p.ph)+'" alt=""><div style="min-width:0"><div class="pn">'+esc(p.n)+'</div><div class="ps">'+(p.no!=null?'#'+esc(p.no)+' &middot; ':'')+posfr(p.pos,1)+'</div><div class="pt">'+(p.logo?'<img src="'+esc(p.logo)+'" alt="">':'')+'<span>'+esc(p.tn||p.t)+'</span></div></div></div>';
var lieu=[p.city,p.prov].filter(function(x){return x;}).join(', ');
var inf=[['Âge',age(p.bd)||'–'],['Né le',dfr(p.bd)||'–'],['Taille',p.cm?p.cm+' cm':'–'],['Poids',p.kg?p.kg+' kg':'–'],['Pays de naissance',(flag(p.c)?flag(p.c)+' ':'')+esc(paysN(p.c))],['Ville natale',esc(lieu)||'–'],[G?'Attrape':'Tire',p.sh==='L'?'de la gauche':(p.sh==='R'?'de la droite':'–')],['Repêchage',p.draft?(esc(p.draft.y)+' &middot; '+esc(p.draft.r)+(p.draft.r==1?'re':'e')+' ronde, '+esc(p.draft.o)+(p.draft.o==1?'er':'e')+' choix ('+esc(p.draft.t)+')'):'Non repêché']];
h+='<div class="infos">'+inf.map(function(x){return '<div><div class="k">'+x[0]+'</div><div class="v">'+x[1]+'</div></div>';}).join('')+'</div></div>';
h+='<h2>Cette saison</h2>'+tiles(p.cur,G);
h+='<h2>'+(L.length?L.length+' derniers matchs':'Derniers matchs')+'</h2>';
if(!L.length){h+='<div class="status">Aucun match joué cette saison pour le moment.</div>';}
else if(G){var w=0,l=0,o=0,sa=0,ga=0;var rows=L.map(function(x){if(x.dec==='W')w++;else if(x.dec==='L')l++;else if(x.dec==='O')o++;sa+=(+x.sa||0);ga+=(+x.ga||0);var dc={W:'V',L:'D',O:'DP'}[x.dec]||'–';return '<tr><td class="l">'+fdate(x.d)+'</td><td>'+(x.h?'':'@')+esc(x.o)+'</td><td'+(x.dec==='W'?' class="hl"':'')+'>'+dc+'</td><td>'+nv(x.sa)+'</td><td>'+nv(x.ga)+'</td><td>'+svf(x.sv)+'</td><td>'+esc(x.toi||'–')+'</td></tr>';}).join('');
h+='<div class="sumline">Bilan : <b>'+w+' V</b> &middot; '+l+' D &middot; '+o+' DP &middot; '+(sa?svf(1-ga/sa):'–')+' d&#39;arrêts</div><table class="gl10"><tr><th class="l">Date</th><th>Adv.</th><th>Déc.</th><th>Tirs</th><th>BC</th><th>% arr.</th><th>TdG</th></tr>'+rows+'<tr class="tot"><td class="l">Total</td><td></td><td>'+w+'-'+l+'-'+o+'</td><td>'+sa+'</td><td>'+ga+'</td><td>'+(sa?svf(1-ga/sa):'–')+'</td><td></td></tr></table><div class="small">@ = à l&#39;extérieur &middot; Déc. = décision (V, D, DP = défaite en prolongation) &middot; BC = buts contre &middot; TdG = temps de glace</div>';}
else{var tg=0,ta=0,tp=0,tpm=0,ts=0;var rows=L.map(function(x){tg+=(+x.g||0);ta+=(+x.a||0);tp+=(+x.p||0);tpm+=(+x.pm||0);ts+=(+x.s||0);return '<tr><td class="l">'+fdate(x.d)+'</td><td>'+(x.h?'':'@')+esc(x.o)+'</td><td'+(x.g>0?' class="hl"':'')+'>'+nv(x.g)+'</td><td'+(x.a>0?' class="hl"':'')+'>'+nv(x.a)+'</td><td'+(x.p>0?' class="hl"':'')+'>'+nv(x.p)+'</td><td>'+pmf(x.pm)+'</td><td>'+nv(x.s)+'</td><td>'+esc(x.toi||'–')+'</td></tr>';}).join('');
h+='<div class="sumline">Sur ces '+L.length+' matchs : <b>'+tg+' but'+(tg>1?'s':'')+'</b>, '+ta+' passe'+(ta>1?'s':'')+', <b>'+tp+' point'+(tp>1?'s':'')+'</b> ('+(tp/L.length).toFixed(1).replace('.',',')+' par match)</div><table class="gl10"><tr><th class="l">Date</th><th>Adv.</th><th>B</th><th>A</th><th>Pts</th><th>+/-</th><th>Tirs</th><th>TdG</th></tr>'+rows+'<tr class="tot"><td class="l">Total</td><td></td><td>'+tg+'</td><td>'+ta+'</td><td>'+tp+'</td><td>'+pmf(tpm)+'</td><td>'+ts+'</td><td></td></tr></table><div class="small">@ = à l&#39;extérieur &middot; B = buts &middot; A = passes décisives &middot; TdG = temps de glace</div>';}
if(p.lsrc==='last5')h+='<div class="small">Seuls les 5 derniers matchs sont disponibles pour le moment.</div>';
h+='<h2>Carrière NHL (saison régulière)</h2>'+tiles(p.car,G);
var hn=(p.hist||[]).filter(function(x){return x.lg==='NHL';}).reverse(),ho=(p.hist||[]).filter(function(x){return x.lg!=='NHL';}).reverse();
h+='<h2>Historique</h2>'+(hn.length?htab(hn,false,G):'<div class="status">Pas encore de saison en NHL.</div>');
if(ho.length)h+='<button class="back moreh" id="morehist">Voir aussi juniors et autres ligues ('+ho.length+')</button><div id="othhist" style="display:none;margin-top:10px">'+htab(ho,true,G)+'</div>';
return h;}
document.getElementById('content').addEventListener('click',function(e){var el=e.target;while(el&&el!==this&&!(el.getAttribute&&el.getAttribute('data-pid')))el=el.parentNode;if(!el||el===this)return;var from=vue;selPlayer=el.getAttribute('data-pid');if(from!=='fiches'){plBack=from;plFromLink=true;plScroll=window.pageYOffset||0;}else{plBack=null;plFromLink=false;}vue='fiches';setTab('fiches');render(true);try{window.scrollTo(0,0);}catch(err){}});
var LG='nhl';try{if(localStorage.getItem('lg')==='khl')LG='khl';}catch(e){}
var KD=null,kdLoading=false;
function setLeague(l){LG=l;try{localStorage.setItem('lg',l);}catch(e){}document.body.classList.toggle('khl',l==='khl');var bs=document.querySelectorAll('.lsw button');for(var i=0;i<bs.length;i++)bs[i].classList.toggle('on',bs[i].getAttribute('data-lg')===l);if(l==='khl')drawKhl();else render(true);try{window.scrollTo(0,0);}catch(e){}}
(function(){var bs=document.querySelectorAll('.lsw button');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){setLeague(this.getAttribute('data-lg'));};})();
function kts(v){if(v==null||v==='')return '';var n=+v;if(isNaN(n))return esc(v);var d=new Date(n>1e12?n:n*1000);return ['dim.','lun.','mar.','mer.','jeu.','ven.','sam.'][d.getDay()]+' '+('0'+d.getDate()).slice(-2)+'/'+('0'+(d.getMonth()+1)).slice(-2)+' &middot; '+('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2);}
function loadKhl(force){if(kdLoading)return;kdLoading=true;drawKhl();jget('khl/diag.json?t='+Date.now()+(force?'&force=1':''),110000).then(function(d){kdLoading=false;KD=d;drawKhl();}).catch(function(){kdLoading=false;KD={err:1};drawKhl();});}
function drawKhl(){var c=document.getElementById('khlv');if(!c)return;
var h='<div class="card"><div class="pzt" style="font-family:Oswald,sans-serif;font-size:21px;font-weight:700">KHL &middot; section en construction</div><div class="small" style="margin-top:2px">La KHL n&#39;a pas d&#39;API publique officielle : le site utilise celle de son <b>application mobile</b>. Avant de construire les menus (matchs, live, classement, équipes, joueurs), ce test vérifie que ton serveur y a bien accès et montre la forme exacte des données.</div>';
if(kdLoading){h+='<div class="status" style="margin-top:12px">Test en cours... (jusqu&#39;à 1 minute)</div></div>';c.innerHTML=h;return;}
if(!KD){h+='<button class="kbtn" id="krun">Lancer le test de connexion KHL</button></div>';c.innerHTML=h;document.getElementById('krun').onclick=function(){loadKhl(false);};return;}
if(KD.err||!KD.rep){h+='<div class="pzmsg" style="margin-top:12px">Ton serveur n&#39;a pas répondu au test. Réessaie dans un instant.</div><button class="kbtn" id="krun">Relancer</button></div>';c.innerHTML=h;document.getElementById('krun').onclick=function(){loadKhl(true);};return;}
var R=KD.rep,S2=R.resume||{},allok=R.ok===R.total&&R.total>0;
h+=(allok?'<div class="pzok" style="margin-top:12px">&#9989; <b>Connexion KHL réussie</b> : '+R.ok+'/'+R.total+' étapes OK. Envoie le rapport à Claude pour qu&#39;il construise les menus.</div>':(R.ok?'<div class="pzmsg" style="margin-top:12px">&#9888;&#65039; Connexion partielle : '+R.ok+'/'+R.total+' étapes OK. Envoie le rapport à Claude.</div>':'<div class="pzmsg" style="margin-top:12px">&#10060; <b>Le serveur n&#39;arrive pas à joindre la KHL</b> (0/'+R.total+'). Envoie le rapport à Claude.</div>'));
h+='<button class="kbtn" id="kcopy">&#128203; Copier le rapport pour Claude</button><button class="kbtn alt" id="kre">&#8635; Relancer le test</button><textarea id="khltxt" readonly></textarea></div>';
h+='<h2>Étapes du test</h2><div class="card" style="padding:4px 14px">'+R.etapes.map(function(x){return '<div class="kstep"><div>'+(x.ok?'&#9989;':'&#10060;')+' '+esc(x.nom)+(x.n!=null?' <span>('+x.n+')</span>':'')+(x.erreur?'<div class="small" style="margin-top:2px">'+esc(x.erreur)+'</div>':'')+'</div><span>'+(x.http!=null?'HTTP '+x.http+' &middot; ':'')+(x.ms!=null?x.ms+' ms':'')+'</span></div>';}).join('')+'</div>';
var info=[];if(S2.saison)info.push(['Saison en cours',esc(S2.saison)]);if(S2.equipes!=null)info.push(['Équipes',S2.equipes]);if(S2.matchs!=null)info.push(['Matchs sur 7 jours',S2.matchs]);
if(S2.prochain)info.push(['Prochain match',esc(S2.prochain.dom||'?')+' &ndash; '+esc(S2.prochain.ext||'?')+'<br><span class="tm">'+kts(S2.prochain.debut)+' (ton heure)</span>']);
if(S2.dernier)info.push(['Dernier résultat',esc(S2.dernier.dom||'?')+' <b>'+esc(S2.dernier.score||'')+'</b> '+esc(S2.dernier.ext||'?')]);
if(S2.feuille)info.push(['Feuille de ce match',S2.feuille.buts+' buts, '+S2.feuille.penalites+' pénalités'+(S2.feuille.tirs_dom!=null?', tirs '+esc(S2.feuille.tirs_dom)+'-'+esc(S2.feuille.tirs_ext):'')+(S2.feuille.premier_but&&S2.feuille.premier_but.buteur?'<br><span class="tm">1er but : '+esc(S2.feuille.premier_but.buteur)+(S2.feuille.premier_but.passeurs&&S2.feuille.premier_but.passeurs.length?' ('+esc(S2.feuille.premier_but.passeurs.join(', '))+')':'')+'</span>':'')]);
if(S2.effectif)info.push(['Effectif',esc(S2.effectif.equipe||'')+' : '+S2.effectif.joueurs+' joueurs']);
if(info.length)h+='<h2>Ce que ton serveur reçoit</h2><div class="card">'+info.map(function(x){return '<div class="kstep"><div style="color:var(--muted);font-size:12px">'+x[0]+'</div><div style="text-align:right;font-size:13px">'+x[1]+'</div></div>';}).join('')+'</div>';
if(S2.joueur){var j=S2.joueur;h+='<div class="card"><div class="kplayer">'+(j.photo?'<img src="'+esc(j.photo)+'" alt="">':'')+'<div><div style="font-family:Oswald,sans-serif;font-size:18px;font-weight:700">'+esc(j.nom||'?')+(j.numero!=null?' <span class="tm">#'+esc(j.numero)+'</span>':'')+'</div><div class="small" style="margin-top:2px">'+[j.age?esc(j.age)+' ans':'',j.taille?esc(j.taille)+' cm':'',j.poids?esc(j.poids)+' kg':'',j.pays?esc(j.pays):'',j.poste?esc(j.poste):''].filter(function(x){return x;}).join(' &middot; ')+'</div><div class="small">Exemple de fiche joueur reçue</div></div></div></div>';}
if(S2.logos&&S2.logos.length)h+='<h2>Équipes reçues</h2><div class="klogos">'+S2.logos.map(function(t){return '<div title="'+esc(t.n||'')+'">'+(t.img?'<img src="'+esc(t.img)+'" alt="'+esc(t.n||'')+'" loading="lazy">':'<span class="tm">'+esc(t.n||'?')+'</span>')+'</div>';}).join('')+'</div>';
c.innerHTML=h;
document.getElementById('kre').onclick=function(){loadKhl(true);};
document.getElementById('kcopy').onclick=function(){var b=this,t=KD.text||'',ta=document.getElementById('khltxt');function ok(){b.innerHTML='&#9989; Copié ! Colle-le dans la conversation avec Claude';}function manual(){ta.style.display='block';ta.value=t;try{ta.focus();ta.select();if(document.execCommand('copy')){ok();return;}}catch(e){}b.textContent='Copie le texte ci-dessous (appui long, Tout sélectionner, Copier)';}try{if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,manual);return;}}catch(e){}manual();};}
initChips();render(true);pullScores();pullStandings();if(LG==='khl')setLeague('khl');
document.addEventListener("visibilitychange",function(){if(!document.hidden){pullScores();pullStandings();}});
window.addEventListener("focus",function(){pullScores();});
window.addEventListener("online",function(){pullScores();pullStandings();});
</script></body></html>'''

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
        r=requests.get(KHL_API+path,params=params,headers=KHL_UA,timeout=15)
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
    L=["RAPPORT KHL - NHL/KHL Analyzer - "+datetime.now(FUSEAU).strftime("%d/%m/%Y %H:%M")+" - "+str(rep.get("ok"))+"/"+str(rep.get("total"))+" etapes OK"]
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
def khl_diag_cached(force=False):
    if not force and _kd["d"] is not None and time.time()-_kd["t"]<600: return _kd["d"]
    with _lk_kd:
        if not force and _kd["d"] is not None and time.time()-_kd["t"]<600: return _kd["d"]
        try: rp=khl_diag()
        except Exception as e: rp={"etapes":[{"nom":"Test","url":"","ok":False,"erreur":(type(e).__name__+": "+str(e))[:220]}],"resume":{},"ok":0,"total":1}
        out={"ok":True,"rep":rp,"text":khl_text(rp)}; _kd["d"]=out; _kd["t"]=time.time(); return out

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_GET(self):
        if self.path.startswith("/khl/diag.json"):
            dd=json.dumps(khl_diag_cached("force=1" in self.path), ensure_ascii=True).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Cache-Control","no-store"); self.send_header("Content-Length",str(len(dd))); self.end_headers(); self.wfile.write(dd); return
        if self.path.startswith("/avenir.json"):
            avd=avenir_cached()
            dd=json.dumps({"ok":avd is not None,"days":avd or []}, ensure_ascii=True).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(dd))); self.end_headers(); self.wfile.write(dd); return
        if self.path.startswith("/players.json"):
            try: lst,okt,nt=players_index()
            except Exception as e:
                print("index joueurs KO",e); lst,okt,nt=[],0,32
            dd=json.dumps({"ok":len(lst)>0,"p":lst,"teams_ok":okt,"teams":nt}, ensure_ascii=True).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(dd))); self.end_headers(); self.wfile.write(dd); return
        if self.path.startswith("/player?"):
            pid=""
            if "id=" in self.path:
                pid="".join([ch for ch in self.path.split("id=",1)[1].split("&")[0][:9] if ch.isdigit()])
            pdd=player_cached(pid) if len(pid)>=6 else None
            dd=json.dumps({"ok":pdd is not None,"p":pdd}, ensure_ascii=True).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(dd))); self.end_headers(); self.wfile.write(dd); return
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
