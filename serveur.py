import http.server, socketserver, requests, math, json, time, sys, os, threading, re, hashlib, hmac, secrets, random, urllib.parse, urllib.parse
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
            gl.append((dom,ext,heure,jour,iso,g.get("id")))
        gl.sort(key=lambda z:z[4])
        plan.append(((day.get("date") or "")[:10],gl))
    teams=sorted({t for _,gl in plan for z in gl for t in z[:2]})
    cl={}
    if teams:
        with ThreadPoolExecutor(max_workers=6) as exe:
            for t,r in zip(teams,list(exe.map(club_cached,teams))): cl[t]=r
    return [{"date":dt_,"games":[analyse_match(dom,ext,heure,eq,cl,{"jour":jour,"id":gid,"utc":iso,"night":dt_}) for dom,ext,heure,jour,iso,gid in gl]} for dt_,gl in plan]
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
            pa=[]; pid=[]
            for a in go.get("assists",[]) or []:
                an=txt(a.get("name")) if a.get("name") else (txt(a.get("firstName"),"")+" "+txt(a.get("lastName"),"")).strip()
                if an and an!="?": pa.append(an); pid.append(a.get("playerId"))
            buts.append({"eq":txt(go.get("teamAbbrev"),""),"j":nm,"a":pa,"per":go.get("period",""),"t":go.get("timeInPeriod",""),"id":go.get("playerId"),"aid":pid})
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
    games=[]; night=""
    for j in sc:
        if j.get("games"): games=j["games"]; night=(j.get("date") or "")[:10]; break
    base=[]
    for g in games:
        dom=(g.get("homeTeam") or {}).get("abbrev"); ext=(g.get("awayTeam") or {}).get("abbrev")
        if dom not in eq or ext not in eq: continue
        iso=g.get("startTimeUTC",""); heure=iso
        try: heure=datetime.fromisoformat(iso.replace("Z","+00:00")).astimezone(FUSEAU).strftime("%H:%M")
        except Exception: pass
        base.append((dom,ext,heure,g.get("id"),iso))
    teams=set()
    for dom,ext,h,gid,iso in base: teams.add(dom); teams.add(ext)
    cl={}
    if teams:
        with ThreadPoolExecutor(max_workers=8) as exe:
            fu={t:exe.submit(club_cached,t) for t in teams}
            for t in fu: cl[t]=fu[t].result()
    for ab in cl:
        if ab in eq: eq[ab]["last5"]=cl[ab].get("last5",[])
    an=[analyse_match(dom,ext,heure,eq,cl,{"id":gid,"utc":iso,"night":night}) for dom,ext,heure,gid,iso in base]
    def lead(c): return [{"nom":txt(p.get("lastName"),"?"),"prenom":txt(p.get("firstName"),""),"eq":txt(p.get("teamAbbrev"),""),"val":p.get("value",0),"photo":p.get("headshot",""),"id":p.get("id")} for p in ld.get(c,[])]
    return {"night":night,"eq":eq,"an":an,"but":lead("goals"),"pas":lead("assists"),"live":get_scores_cached(),"maj":datetime.now(FUSEAU).strftime("%d/%m %H:%M")}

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
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;600;700&family=Playfair+Display:ital,wght@0,700;1,600&display=swap" rel="stylesheet">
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
body.khl .bar .e{background:linear-gradient(90deg,#3d5a96,#1b2f5e)}body.khl .bar .d{background:linear-gradient(90deg,#b5132e,#dc3450)}
body.khl .live,body.khl .butbanner{background:#d81f3c}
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
#kc.anim{animation:fadein .35s ease}
img.kflag,.prow img.kflag{width:18px;height:18px;border-radius:50%;border:1px solid var(--line);object-fit:cover;vertical-align:middle;background:#fff}
table.stand tr.kcut td{border-bottom:2px solid var(--ice)}
.tbtn img{object-fit:contain}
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
.hbtns{display:flex;gap:8px;align-items:center;position:relative;z-index:2}
.accb{width:42px;height:42px;border-radius:50%;border:1px solid var(--line);background:#fff;font-size:19px;position:relative;box-shadow:0 3px 10px rgba(11,34,56,.08);padding:0}
.accb.on::after{content:"";position:absolute;right:1px;top:1px;width:11px;height:11px;border-radius:50%;background:#17875a;border:2px solid #fff}
.seg{display:flex;gap:4px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:4px;margin-bottom:12px}
.seg button{flex:1;border:0;background:transparent;border-radius:9px;padding:9px 3px;font-size:12px;font-weight:700;color:var(--muted)}
.seg button.on{background:var(--fg);color:#fff}
.authf input{width:100%;padding:13px;border-radius:12px;border:1px solid var(--line);font-size:16px;margin-bottom:8px;background:#fff;color:var(--fg)}
.authf .ask{width:100%;padding:13px;border:0;border-radius:12px;background:var(--ice);color:#fff;font-weight:700;font-size:15px}
.aerr{color:var(--red);font-size:13px;margin-top:8px}
.pzt{font-family:'Oswald',sans-serif;font-size:21px;font-weight:700;margin-bottom:6px}
.accbar{display:flex;justify-content:space-between;align-items:center;gap:8px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin-bottom:10px;box-shadow:0 3px 10px rgba(11,34,56,.05)}
.accn{font-weight:700;font-size:15px;display:flex;flex-direction:column;min-width:0}.accn span{font-weight:600;font-size:12px;color:var(--ice);margin-top:1px}
.acca{display:flex;gap:2px;flex-wrap:wrap;justify-content:flex-end}
.lnk{border:0;background:transparent;color:var(--muted);font-size:12px;text-decoration:underline;padding:4px}
.lnk.danger{color:var(--red)}
.acts{display:flex;gap:10px;justify-content:flex-end;margin-top:8px}
.pzmsg{background:#fdeced;border:1px solid #f3c2c6;color:#a3141f;border-radius:10px;padding:10px 12px;font-size:13px;margin-bottom:10px;line-height:1.45}
.pzok{background:#e8f6ef;border:1px solid #b9e2cc;color:#0f6b45;border-radius:10px;padding:10px 12px;font-size:13px;margin-bottom:10px;line-height:1.45}
.pzh{display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin-bottom:8px}.pzh b{font-family:'Oswald',sans-serif;font-size:17px;display:flex;align-items:center}.pzh span{font-size:11px;color:var(--muted);text-align:right}
.pzl{font-size:11px;color:var(--muted);margin:0 0 6px}
.wins{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.wbtn{background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 9px;text-align:left;display:flex;flex-direction:column;gap:3px;color:var(--fg);font-family:inherit}
.wbtn.on{border:2px solid var(--ice);background:#eef6fd;padding:9px 8px}
.wbtn:disabled{opacity:.55}
.wt{display:flex;align-items:center;gap:6px;font-weight:700;font-size:13px;line-height:1.2}.wt img{width:20px;height:20px;flex:0 0 auto}
.cote{font-family:'Oswald',sans-serif;font-weight:700;color:var(--ice);font-size:16px}
.wp{font-size:10.5px;color:var(--muted);line-height:1.35}
.addb{width:36px;height:32px;border-radius:8px;border:1px solid var(--ice);background:#fff;color:var(--ice);font-weight:700;font-size:17px;padding:0}
.addb.on{background:var(--ice);color:#fff}
.addb:disabled{opacity:.35}
.stb{display:inline-block;border-radius:6px;padding:2px 7px;font-size:11px;font-weight:700;font-family:'Oswald',sans-serif;letter-spacing:.3px;white-space:nowrap}
.stb.ok{background:#17875a;color:#fff}.stb.ko{background:#f6dcde;color:#a3141f}.stb.rb{background:var(--panel2);color:var(--muted);border:1px solid var(--line)}
.cprow{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:7px 0;border-bottom:1px solid var(--line);font-size:13px}
.cprow:last-of-type{border-bottom:0}.cpr{display:flex;gap:6px;align-items:center;flex:0 0 auto}
.card.coupon::before{background:linear-gradient(180deg,var(--red),rgba(210,35,47,.25))}
.urow .infos{grid-template-columns:1fr 1fr}
#pzm{position:sticky;top:8px;z-index:6}#pzm .pzmsg,#pzm .pzok{box-shadow:0 6px 18px rgba(11,34,56,.18)}
.ot{font-size:10px;background:var(--panel2);border:1px solid var(--line);color:var(--muted);border-radius:4px;padding:1px 5px;vertical-align:middle;letter-spacing:.5px;font-weight:600}
.ppb{font-size:9px;background:var(--ice);color:#fff;border-radius:3px;padding:1px 4px;margin-left:4px;font-family:'Oswald',sans-serif;vertical-align:middle;letter-spacing:.5px}
#td .card,#td2 .card{background:linear-gradient(180deg,#f8fcfe,#edf5fc);box-shadow:none}
body.thD #td .card,body.thD #td2 .card,body.thD #ktd .card{background:var(--panel2)}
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

/* ================= D : CARTE DE COLLECTION RETRO ================= */
body.thD{--bg:#ece2cc;--panel:#fbf5e6;--panel2:#f3e9d2;--fg:#2b2217;--muted:#7c6b54;--line:#d6c4a0;--ice:#1d4b78;--red:#b3302e;font-family:Georgia,"Times New Roman",serif}
body.thD.khl{--ice:#7d1d23;--red:#2f5a3c;--bg:#eadfca}
body.thD::before{background:repeating-linear-gradient(45deg,rgba(120,90,40,.035) 0 2px,transparent 2px 6px),radial-gradient(1200px 800px at 50% 0%,rgba(255,250,235,.85),transparent 70%),radial-gradient(circle at 50% 50%,transparent 55%,rgba(90,60,20,.2) 100%)}
body.thD header{background:var(--ice);border:0;border-radius:6px;box-shadow:0 0 0 4px var(--bg),0 0 0 6px var(--ice),0 12px 22px rgba(60,40,10,.25)}
body.thD header::before{border-color:rgba(251,245,230,.22)}body.thD header::after{background:rgba(251,245,230,.25)}body.thD .bl{background:rgba(251,245,230,.16)}
body.thD h1{color:#fbf5e6;letter-spacing:2px}body.thD h1 .p{color:#f0c96a}body.thD h1 small{color:#f0e3c2;font-family:Georgia,serif;font-style:italic;letter-spacing:.5px;text-transform:none}
body.thD:not(.khl) h1 .lgk,body.thD.khl h1 .lgn,body.thD h1 .sl{color:rgba(251,245,230,.45)}
body.thD .refresh{background:#f0c96a;color:#2b2217;border-radius:4px;box-shadow:0 2px 0 rgba(60,40,10,.3)}
body.thD .card,body.thD .tbtn,body.thD .tile,body.thD .status,body.thD .dchip,body.thD .legbtn,body.thD .leg,body.thD #rep,body.thD .back,body.thD table.stand,body.thD table.gl10,body.thD .lsw,body.thD .tabs,body.thD .search input,body.thD .ch{background:var(--panel);border:1px solid var(--line);border-radius:6px;box-shadow:0 2px 0 rgba(90,60,20,.12)}
body.thD .card{padding:18px;box-shadow:inset 0 0 0 6px var(--panel),inset 0 0 0 7px var(--line),0 3px 0 rgba(90,60,20,.14),0 12px 22px rgba(90,60,20,.12)}
body.thD .card::before{display:none}
body.thD .tabs button,body.thD .lsw button{border-radius:4px}
body.thD .tabs button.on,body.thD .dchip.on{background:var(--ice);color:#fbf5e6;box-shadow:none}
body.thD .lsw button[data-lg="nhl"].on{background:#1d4b78;box-shadow:none}body.thD .lsw button[data-lg="khl"].on{background:#7d1d23;box-shadow:none}
body.thD .search .ask{background:var(--ice);border-radius:4px}
body.thD h2{color:var(--red);font-family:Georgia,serif;font-style:italic;text-transform:none;letter-spacing:0;font-size:19px}
body.thD h2::after{background:repeating-linear-gradient(90deg,var(--line) 0 6px,transparent 6px 10px);height:2px}
body.thD .logo{background:#fffaf0;border:2px solid var(--line);box-shadow:0 2px 0 rgba(90,60,20,.15)}
body.thD .xg{background:var(--panel2);border:1px dashed var(--line);border-radius:4px}
body.thD .bar{background:#e3d6b8;border-radius:3px;height:11px}body.thD .bar .e{background:var(--red)}body.thD .bar .d{background:var(--ice)}
body.thD .live,body.thD.khl .live{background:#c62828;border-radius:3px}body.thD .butbanner{border-radius:0}
body.thD .time{color:var(--red);font-style:italic;font-family:Georgia,serif;text-transform:none;letter-spacing:0}
body.thD table.gl10 th,body.thD table.stand th{background:var(--panel2)}
body.thD table.stand tr:nth-child(even) td{background:rgba(214,196,160,.15)}
body.thD .pbtn{background:var(--panel2);border:1px solid var(--line);border-radius:4px}
body.thD .goalies{border-top:1px dashed var(--line);font-style:italic}
.pzok{background:#e6efdc;border:1px solid #b9cf9f;color:#2f5a2c;border-radius:6px;padding:10px 12px;font-size:13px;line-height:1.45}
.pzmsg{background:#f6e1dc;border:1px solid #e3b5ab;color:#8a2a1f;border-radius:6px;padding:10px 12px;font-size:13px;line-height:1.45}
.hsnow,.hpuck{display:none}
body.thD{--motif:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='170' height='170' viewBox='0 0 170 170'><g fill='none' stroke='%231d4b78' stroke-width='3' stroke-linecap='round' stroke-linejoin='round' opacity='.075'><path d='M20 18 L60 84 Q63 90 72 90 L84 90'/><path d='M84 18 L44 84 Q41 90 32 90 L20 90'/><ellipse cx='126' cy='130' rx='15' ry='6'/><path d='M111 130 v6 q15 9 30 0 v-6'/><path d='M128 30 l4 9 10 1 -8 6 3 10 -9 -6 -9 6 3 -10 -8 -6 10 -1z'/></g></svg>")}
body.thD.khl{--motif:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='170' height='170' viewBox='0 0 170 170'><g fill='none' stroke='%237d1d23' stroke-width='3' stroke-linecap='round' stroke-linejoin='round' opacity='.075'><path d='M20 18 L60 84 Q63 90 72 90 L84 90'/><path d='M84 18 L44 84 Q41 90 32 90 L20 90'/><ellipse cx='126' cy='130' rx='15' ry='6'/><path d='M111 130 v6 q15 9 30 0 v-6'/><path d='M128 30 l4 9 10 1 -8 6 3 10 -9 -6 -9 6 3 -10 -8 -6 10 -1z'/></g></svg>")}
body.thD::before{background:var(--motif) 0 0/170px 170px,repeating-linear-gradient(45deg,rgba(120,90,40,.035) 0 2px,transparent 2px 6px),radial-gradient(1200px 800px at 50% 0%,rgba(255,250,235,.85),transparent 70%),radial-gradient(circle at 50% 50%,transparent 55%,rgba(90,60,20,.2) 100%)}
body.thD h2::before{content:"";flex:0 0 auto;width:17px;height:8px;border-radius:50%;background:radial-gradient(ellipse at 50% 30%,#4a4036,#1a1510 70%);box-shadow:0 2px 0 #000}
body.thD .tabs button.on,body.thD .dchip.on{background-image:repeating-linear-gradient(135deg,rgba(255,255,255,.1) 0 6px,transparent 6px 12px)}
body.thD .card:has(.teams)::after{content:"";position:absolute;right:-46px;top:-46px;width:150px;height:150px;border-radius:50%;border:3px solid rgba(179,48,46,.11);background:radial-gradient(circle,rgba(179,48,46,.13) 0 7px,transparent 8px);pointer-events:none}
body.thD.khl .card:has(.teams)::after{border-color:rgba(47,90,60,.13);background:radial-gradient(circle,rgba(47,90,60,.15) 0 7px,transparent 8px)}
body.thD .hsnow{display:block;position:absolute;left:0;right:0;top:-130px;height:calc(100% + 130px);pointer-events:none;z-index:1;opacity:.9;background-image:radial-gradient(2px 2px at 14px 18px,rgba(255,255,255,.95),transparent),radial-gradient(1.5px 1.5px at 52px 70px,rgba(255,255,255,.8),transparent),radial-gradient(2.4px 2.4px at 96px 34px,rgba(255,255,255,.9),transparent),radial-gradient(1.6px 1.6px at 130px 100px,rgba(255,255,255,.75),transparent),radial-gradient(2.2px 2.2px at 160px 58px,rgba(255,255,255,.85),transparent),radial-gradient(1.4px 1.4px at 74px 118px,rgba(255,255,255,.7),transparent),radial-gradient(1.8px 1.8px at 30px 92px,rgba(255,255,255,.8),transparent);background-size:180px 130px;animation:hsnow 7s linear infinite;will-change:transform}
@keyframes hsnow{to{transform:translateY(130px)}}
body.thD .hpuck{display:block;position:absolute;bottom:7px;left:-40px;width:22px;height:9px;border-radius:50%;background:radial-gradient(ellipse at 50% 30%,#6a6a6a,#111 70%);box-shadow:0 0 0 1.5px rgba(255,255,255,.6),0 2px 0 #000,-22px 0 16px -4px rgba(200,235,255,.7);z-index:1;animation:hpuck 7s cubic-bezier(.35,.1,.45,.95) infinite}
@keyframes hpuck{0%,12%{left:-40px}62%,100%{left:calc(100% + 30px)}}
body.thD .butbanner{background:#c62828;box-shadow:0 0 26px rgba(255,70,40,.85);animation:butb 2.6s ease forwards,lamp .45s ease-in-out 6 alternate}
@keyframes lamp{from{background:#c62828}to{background:#ff4a2e}}
body.thD .status{font-style:italic}
.status.ld::before{content:"";display:block;width:30px;height:12px;margin:2px auto 12px;border-radius:50%;background:radial-gradient(ellipse at 50% 30%,#555,#111 70%);box-shadow:0 3px 0 #000;animation:pslide 1.1s ease-in-out infinite}
@keyframes pslide{0%,100%{transform:translateX(-28px) rotate(-8deg)}50%{transform:translateX(28px) rotate(8deg)}}
.vcard{perspective:1400px;margin:0 0 16px;cursor:pointer;-webkit-tap-highlight-color:transparent;outline:none}
.vc-inner{display:grid;transition:transform .8s cubic-bezier(.2,.75,.25,1);transform-style:preserve-3d}
.vcard.flip .vc-inner{transform:rotateY(180deg)}
.vc-face{grid-area:1/1;-webkit-backface-visibility:hidden;backface-visibility:hidden;border-radius:14px;padding:9px;background:#fbf5e6;box-shadow:0 14px 28px rgba(60,40,10,.28),0 3px 0 rgba(60,40,10,.18)}
.vc-back{transform:rotateY(180deg);background:#e6d6b4}
.vc-frame{position:relative;height:100%;border:2px solid var(--ice);border-radius:9px;padding:12px 12px 10px;overflow:hidden;background:linear-gradient(180deg,rgba(0,0,0,.035),transparent 35%)}
.vc-top{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}
.vc-lg{width:48px;height:48px;border-radius:50%;background:var(--ice);color:#f0c96a;border:3px double #f0c96a;display:flex;align-items:center;justify-content:center;font-family:'Oswald',sans-serif;font-weight:700;font-size:14px;letter-spacing:1px;transform:rotate(-12deg);box-shadow:0 2px 0 rgba(60,40,10,.25)}
.vc-no{font-family:'Oswald',sans-serif;font-weight:700;font-size:32px;color:var(--red);line-height:1;text-shadow:2px 2px 0 rgba(240,201,106,.7)}
.vc-photo{position:relative;height:236px;border-radius:8px;overflow:hidden;border:3px solid #fbf5e6;box-shadow:0 0 0 2px var(--ice);background-color:var(--ice);background-image:radial-gradient(rgba(255,255,255,.17) 1.2px,transparent 1.7px),radial-gradient(circle at 50% 28%,rgba(255,255,255,.38),transparent 62%);background-size:7px 7px,100% 100%}
.vc-photo img{position:absolute;inset:0;height:100%;width:100%;object-fit:contain;object-position:bottom;filter:saturate(.9) contrast(1.05)}
.vc-photo.cover img{object-fit:cover;object-position:top}
.vc-shine{position:absolute;inset:0;background:linear-gradient(115deg,transparent 32%,rgba(255,255,255,.5) 45%,rgba(255,232,170,.3) 51%,transparent 62%);transform:translateX(-130%);animation:vcshine 5s ease-in-out infinite;pointer-events:none}
@keyframes vcshine{0%,55%{transform:translateX(-130%)}85%,100%{transform:translateX(130%)}}
.vc-ribbon{position:relative;z-index:1;margin:-17px -4px 10px;padding:9px 30px;background:linear-gradient(180deg,#f6d887,#e3b44a);color:#2b2217;font-family:'Oswald',sans-serif;font-size:22px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;text-align:center;line-height:1.15;clip-path:polygon(0 0,100% 0,95% 50%,100% 100%,0 100%,5% 50%)}
.vc-team{display:flex;align-items:center;justify-content:center;gap:8px;font-weight:700;font-size:14px;color:var(--fg);flex-wrap:wrap}
.vc-team img{width:30px;height:30px;object-fit:contain}
.vc-team em{font-style:normal;font-family:'Oswald',sans-serif;font-size:11px;letter-spacing:1px;text-transform:uppercase;background:var(--red);color:#fbf5e6;border-radius:3px;padding:2px 7px}
.vc-line{text-align:center;font-style:italic;color:var(--muted);font-size:13px;margin-top:6px}
.vc-hint{text-align:center;font-size:10.5px;color:var(--muted);margin-top:9px;font-style:italic;letter-spacing:.3px}
.vc-back .vc-frame{border-color:var(--red);background:repeating-linear-gradient(0deg,rgba(255,255,255,.2) 0 1px,transparent 1px 22px)}
.vc-btitle{display:flex;justify-content:space-between;align-items:baseline;gap:8px;border-bottom:3px double var(--red);padding-bottom:6px;margin-bottom:9px}
.vc-btitle span{font-family:'Oswald',sans-serif;font-size:19px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:var(--ice);line-height:1.15}
.vc-btitle em{font-family:'Oswald',sans-serif;font-style:normal;color:var(--red);font-weight:700;font-size:13px;white-space:nowrap}
.vc-binfo{display:grid;grid-template-columns:1fr 1fr;gap:8px 12px}
.vc-binfo div{display:flex;flex-direction:column;border-bottom:1px dotted rgba(90,60,20,.35);padding-bottom:4px;min-width:0}
.vc-binfo span{font-size:10.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.6px;font-family:'Oswald',sans-serif}
.vc-binfo b{font-size:14px;color:var(--fg)}
.vc-bstat{margin-top:11px;background:var(--ice);color:#fbf5e6;border-radius:6px;padding:8px 6px}
.vc-bst{text-align:center;font-family:'Oswald',sans-serif;font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:#f0c96a;margin-bottom:5px}
.vc-bgrid{display:grid;grid-template-columns:repeat(5,1fr);text-align:center}
.vc-bgrid div{display:flex;flex-direction:column}.vc-bgrid b{font-family:'Oswald',sans-serif;font-size:20px;line-height:1.1}.vc-bgrid span{font-size:10px;opacity:.85}
.vc-fact{margin-top:10px;background:#f4d47e;color:#2b2217;border-radius:6px;padding:8px 10px;font-size:12.5px;font-style:italic;line-height:1.4}
@media (prefers-reduced-motion:reduce){body.thD .hsnow,body.thD .hpuck,.vc-shine{display:none!important}.status.ld::before,body.thD .butbanner{animation:none}.vc-inner{transition:none}}
body.thD h2,body.thD .time,body.thD h1 small{font-family:"Playfair Display",Georgia,serif}
body.thD{--sticks:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 110 70'><g fill='none' stroke='%231d4b78' stroke-width='4' stroke-linecap='round' stroke-linejoin='round' opacity='.6'><path d='M14 6 L50 58 Q53 63 61 63 L72 63'/><path d='M96 6 L60 58 Q57 63 49 63 L38 63'/></g><ellipse cx='55' cy='30' rx='9' ry='4' fill='%23241c14' opacity='.75'/></svg>")}
body.thD.khl{--sticks:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 110 70'><g fill='none' stroke='%237d1d23' stroke-width='4' stroke-linecap='round' stroke-linejoin='round' opacity='.6'><path d='M14 6 L50 58 Q53 63 61 63 L72 63'/><path d='M96 6 L60 58 Q57 63 49 63 L38 63'/></g><ellipse cx='55' cy='30' rx='9' ry='4' fill='%23241c14' opacity='.75'/></svg>")}
@keyframes deal{from{opacity:0;transform:translateY(26px) rotate(-1.5deg) scale(.97)}to{opacity:1;transform:none}}
body.thD .deal>.card,body.thD .grid>.tbtn,body.thD #td>.card,body.thD #td2>.card,body.thD #ktd>.card{animation:deal .55s cubic-bezier(.2,.8,.25,1) backwards}
body.thD .deal>.card:nth-child(2),body.thD #td2>.card:nth-child(2),body.thD #ktd>.card:nth-child(2),body.thD #td>.card:nth-child(2){animation-delay:.07s}
body.thD .deal>.card:nth-child(3),body.thD #td2>.card:nth-child(3),body.thD #ktd>.card:nth-child(3),body.thD #td>.card:nth-child(3){animation-delay:.14s}
body.thD .deal>.card:nth-child(4),body.thD #td2>.card:nth-child(4),body.thD #ktd>.card:nth-child(4),body.thD #td>.card:nth-child(4){animation-delay:.21s}
body.thD .deal>.card:nth-child(n+5),body.thD #td2>.card:nth-child(n+5),body.thD #ktd>.card:nth-child(n+5),body.thD #td>.card:nth-child(n+5){animation-delay:.28s}
body.thD .grid>.tbtn:nth-child(3n+2){animation-delay:.05s}body.thD .grid>.tbtn:nth-child(3n){animation-delay:.1s}
body.thD .grid>.tbtn:nth-child(n+4){animation-delay:.15s}body.thD .grid>.tbtn:nth-child(n+10){animation-delay:.22s}body.thD .grid>.tbtn:nth-child(n+16){animation-delay:.3s}
body.thD .card:has(.teams){padding-top:16px}
body.thD .card .time{position:relative;margin:12px -18px 10px;padding:9px 18px;border-top:2px dashed var(--line);border-bottom:2px dashed var(--line);background:rgba(240,201,106,.13)}
body.thD .card .time::before,body.thD .card .time::after{content:"";position:absolute;top:50%;width:22px;height:22px;margin-top:-11px;border-radius:50%;background:var(--bg);box-shadow:inset 0 0 0 1px var(--line)}
body.thD .card .time::before{left:-11px}body.thD .card .time::after{right:-11px}
body.thD .teams .logo{border:3px double #c9a14a;background:#fffaf0}
body.thD .xg .l{background:var(--ice);color:#f0c96a;padding:3px 12px;font-weight:700;letter-spacing:1.5px;clip-path:polygon(0 0,100% 0,92% 50%,100% 100%,0 100%,8% 50%)}
body.thD .bar{position:relative}
body.thD .bar::after{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 calc(10% - 1px),rgba(251,245,230,.6) calc(10% - 1px) 10%);pointer-events:none}
@keyframes livecard{from{box-shadow:inset 0 0 0 6px var(--panel),inset 0 0 0 7px var(--line),0 0 0 rgba(198,40,40,0)}to{box-shadow:inset 0 0 0 6px var(--panel),inset 0 0 0 7px #c62828,0 0 24px rgba(198,40,40,.4)}}
body.thD .card:has(.live){animation:livecard 1.8s ease-in-out infinite alternate}
body.thD .deal>.card:has(.live){animation:deal .55s cubic-bezier(.2,.8,.25,1) backwards,livecard 1.8s ease-in-out .6s infinite alternate}
.flap{display:inline-block;min-width:.95em;text-align:center}
body.thD .flap{position:relative;background:linear-gradient(180deg,#30271d 0 50%,#1d1712 50% 100%);color:#f4d47e;border-radius:5px;padding:1px 7px;margin:0 2px;box-shadow:0 2px 0 #000,inset 0 1px 0 rgba(255,255,255,.14)}
body.thD .flap::after{content:"";position:absolute;left:0;right:0;top:50%;height:1px;background:rgba(0,0,0,.75)}
body.thD .flap.chg{animation:flapflip .75s cubic-bezier(.3,.7,.3,1)}
@keyframes flapflip{0%{transform:perspective(220px) rotateX(0)}40%{transform:perspective(220px) rotateX(-90deg)}41%{transform:perspective(220px) rotateX(90deg)}100%{transform:perspective(220px) rotateX(0)}}
body.thD .ticker{position:relative;background:repeating-linear-gradient(0deg,#fbf5e6 0 21px,rgba(214,196,160,.55) 21px 22px)!important;border:1px solid var(--line)!important;border-radius:4px!important;padding-left:24px!important;box-shadow:0 3px 0 rgba(90,60,20,.12)!important}
body.thD .ticker::before{content:"";position:absolute;left:7px;top:8px;bottom:8px;width:7px;background:radial-gradient(circle,var(--bg) 2.6px,rgba(0,0,0,.18) 3px,transparent 3.4px) 0 0/7px 15px}
body.thD .tbtn{position:relative;padding:12px 6px 10px;border-radius:6px;box-shadow:inset 0 0 0 4px var(--panel),inset 0 0 0 5px var(--line),0 3px 0 rgba(90,60,20,.14)}
body.thD .tbtn:nth-child(odd){rotate:-.8deg}body.thD .tbtn:nth-child(even){rotate:.7deg}
body.thD .tbtn img{border-radius:50%;background:#fffaf0;padding:3px;border:3px double #c9a14a;width:48px;height:48px;object-fit:contain}
body.thD .tbtn .n{font-family:'Oswald',sans-serif;text-transform:uppercase;letter-spacing:.5px;font-size:11px;font-weight:700;background:linear-gradient(180deg,#f6d887,#e3b44a);color:#2b2217;padding:3px 10px;width:100%;clip-path:polygon(0 0,100% 0,94% 50%,100% 100%,0 100%,6% 50%)}
body.thD .teamhead{background:var(--ice)!important;color:#fbf5e6;clip-path:polygon(0 0,100% 0,87% 50%,100% 100%,0 100%);padding:16px 19% 16px 16px!important;box-shadow:none!important;border:0!important;outline:2px dashed rgba(251,245,230,.4);outline-offset:-8px;transform-origin:left center;animation:pennant 5s ease-in-out infinite}
body.thD .deal>.card.teamhead{animation:deal .55s cubic-bezier(.2,.8,.25,1) backwards,pennant 5s ease-in-out .6s infinite}
@keyframes pennant{0%,100%{transform:skewY(0)}50%{transform:skewY(-1.3deg)}}
body.thD .teamhead .thn{color:#fbf5e6}body.thD .teamhead .thr{color:#f0c96a}body.thD .teamhead .thf{color:rgba(251,245,230,.88)}
body.thD .teamhead .logo.big{background:#fffaf0;border:3px double #f0c96a}
body.thD table.stand{border:0!important;box-shadow:none!important;background:transparent!important;border-top:4px double var(--fg)!important;border-bottom:4px double var(--fg)!important;border-radius:0!important}
body.thD table.stand th{background:transparent!important;border-bottom:1px solid var(--fg);color:var(--fg)}
body.thD table.stand td{border-bottom:1px dotted rgba(90,60,20,.4)}
.rkm{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:50%;font-family:'Oswald',sans-serif;font-weight:700;font-size:12px;background:var(--panel2);border:1px solid var(--line)}
@keyframes medal{0%,100%{filter:brightness(1)}50%{filter:brightness(1.22)}}
body.thD table.stand tr:nth-child(2) .rkm,body.thD .prow:nth-child(1) .rk{background:radial-gradient(circle at 35% 30%,#fff3c4,#d4a72c 60%,#9c7414);color:#3b2a06;border:0;box-shadow:0 2px 0 rgba(0,0,0,.25);animation:medal 2.6s ease-in-out infinite}
body.thD table.stand tr:nth-child(3) .rkm,body.thD .prow:nth-child(2) .rk{background:radial-gradient(circle at 35% 30%,#ffffff,#c3c8cd 60%,#868d94);color:#2a2e33;border:0;box-shadow:0 2px 0 rgba(0,0,0,.25);animation:medal 2.6s ease-in-out .4s infinite}
body.thD table.stand tr:nth-child(4) .rkm,body.thD .prow:nth-child(3) .rk{background:radial-gradient(circle at 35% 30%,#ffe2c4,#c67c3b 60%,#86491b);color:#2f1806;border:0;box-shadow:0 2px 0 rgba(0,0,0,.25);animation:medal 2.6s ease-in-out .8s infinite}
body.thD .prow .rk{width:24px;height:24px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:var(--panel2);border:1px solid var(--line);font-size:12px;flex:0 0 auto}
body.thD .prow img{border-radius:3px;background:#fff;padding:2px;outline:2px dotted #c3ad80;outline-offset:1px;filter:sepia(.12)}
body.thD .prow img.kflag{outline:0;padding:0;filter:none;border-radius:50%}
body.thD .dchip{position:relative;border:2px dashed var(--line)!important;border-radius:4px!important}
body.thD .dchip::before,body.thD .dchip::after{content:"";position:absolute;top:50%;width:14px;height:14px;margin-top:-7px;border-radius:50%;background:var(--bg)}
body.thD .dchip::before{left:-9px}body.thD .dchip::after{right:-9px}
body.thD .dchip.on{border-style:solid!important;border-color:var(--ice)!important}
body.thD .legbtn{position:relative;padding-left:36px}
body.thD .legbtn::before{content:"";position:absolute;left:13px;top:50%;width:11px;height:11px;margin-top:-5.5px;border-radius:50%;background:var(--bg);box-shadow:inset 0 0 0 2px var(--line)}
body.thD .leg{background:repeating-linear-gradient(0deg,#fbf5e6 0 25px,rgba(29,75,120,.08) 25px 26px)!important}
body.thD .search input,body.thD #kpq,body.thD #pq{font-family:"Courier New",Courier,monospace;letter-spacing:.3px}
body.thD .search .ask{font-family:'Oswald',sans-serif;letter-spacing:1px;box-shadow:0 3px 0 rgba(0,0,0,.25)}
body.thD #rep{position:relative;rotate:-.5deg;background:#fffbe8!important;box-shadow:0 8px 18px rgba(90,60,20,.2)!important}
body.thD #rep::before{content:"";position:absolute;top:-8px;left:50%;width:16px;height:16px;margin-left:-8px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#ff8a7a,#b3302e 60%,#6e1a18);box-shadow:0 3px 4px rgba(0,0,0,.3)}
body.thD .pbox{animation:fadein .35s ease}
body.thD table.gl10 th{border-bottom:3px double var(--line)}
body.thD table.gl10 td.hl{color:var(--red)}
body.thD .foot{font-style:italic}
body.thD .foot::before{content:"";display:block;width:64px;height:40px;margin:0 auto 8px;background:var(--sticks) center/contain no-repeat}
@media (prefers-reduced-motion:reduce){body.thD .deal>.card,body.thD .grid>.tbtn,body.thD #td2>.card,body.thD #ktd>.card,body.thD #td>.card,body.thD .card:has(.live),body.thD .teamhead,body.thD .rkm,body.thD .prow .rk,body.thD .flap.chg,body.thD .pbox{animation:none!important}}
.pl[data-pid]{cursor:pointer;text-decoration:underline dotted;text-decoration-thickness:1px;text-underline-offset:3px}
.pch{display:inline-block;margin:0 0 0 4px;font-family:'Oswald',sans-serif;font-size:10px;font-weight:700;color:#2b2217;background:#f4d47e;border-radius:3px;padding:0 4px;line-height:15px;vertical-align:1px;font-style:normal}
.pch.pa{background:#e9dfc6;color:#5c4d38}
.gl{flex-wrap:wrap;row-gap:2px}.gl .as{white-space:normal;overflow:visible}
.slogo{width:30px;height:30px;object-fit:contain;vertical-align:middle;margin:0 6px 0 0}
.slogo.r{margin:0 0 0 6px}
.lvp .slogo{width:20px;height:20px;margin:0 4px 0 0;padding:1px;border-width:1px}
body.thD .slogo{background:#fffaf0;border-radius:50%;padding:2px;border:2px double #c9a14a;box-sizing:border-box;width:34px;height:34px}
body.thD .lvp .slogo{width:22px;height:22px;padding:1px;border-width:1px}
.arw{display:inline-block;font-family:'Oswald',sans-serif;font-size:11px;font-weight:700;margin-left:5px;vertical-align:1px}
.arw.up{color:#2f7d32}.arw.dn{color:#b3302e}
.arw.chg{animation:bump .9s ease}
@keyframes bump{0%,100%{transform:scale(1)}30%{transform:scale(1.7)}}
.ppre{font-size:11px;color:var(--muted);text-align:center;margin-top:4px;font-style:italic}
.verd{text-align:center;margin-top:8px}
.stamp{display:inline-block;font-family:'Oswald',sans-serif;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;font-size:13px;padding:3px 11px;border:2px solid currentColor;border-radius:4px;transform:rotate(-4deg);color:var(--muted);box-shadow:inset 0 0 0 1px currentColor}
.stamp.ok{color:#2f7d32}.stamp.ko{color:#b3302e}
.deal .stamp{animation:stampin .55s cubic-bezier(.2,1.6,.4,1) .45s backwards}
@keyframes stampin{from{transform:rotate(-4deg) scale(1.9);opacity:0}to{transform:rotate(-4deg) scale(1);opacity:1}}
.lvp{margin-top:10px;padding-top:8px;border-top:1px dashed var(--line);font-size:14px;display:flex;flex-wrap:wrap;gap:4px 16px;align-items:center;justify-content:center;font-family:'Oswald',sans-serif}
.lvp .lt{font-size:10px;letter-spacing:1px;text-transform:uppercase;color:var(--muted);width:100%;text-align:center}
.lvp .lpre{font-family:inherit;font-size:11px;color:var(--muted);font-style:italic;width:100%;text-align:center}
.lvp b{font-size:16px}
@media (prefers-reduced-motion:reduce){.arw.chg,.deal .stamp{animation:none}}

.bcard{perspective:1200px;margin-top:14px;cursor:pointer;-webkit-tap-highlight-color:transparent;outline:none}
.bc-inner{display:grid;transition:transform .8s cubic-bezier(.2,.75,.25,1);transform-style:preserve-3d}
.bc-face{grid-area:1/1;-webkit-backface-visibility:hidden;backface-visibility:hidden;border-radius:12px;padding:6px;box-shadow:0 8px 18px rgba(60,40,10,.22),0 2px 0 rgba(60,40,10,.15)}
.bc-face.k-dos{background:var(--ice)}
.bc-face.k-but,.bc-face.k-pas{background:#e6d6b4}
.bc-face.bc-b{transform:rotateY(180deg)}
.bc-frame{position:relative;height:100%;border-radius:8px;overflow:hidden}
.k-dos .bc-frame{border:2px solid #f0c96a;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:12px 10px;text-align:center;color:#fbf5e6;background:repeating-linear-gradient(45deg,rgba(255,255,255,.055) 0 9px,transparent 9px 18px),radial-gradient(circle at 50% 42%,rgba(240,201,106,.24),transparent 66%)}
.k-dos .bc-frame::before{content:"";position:absolute;inset:5px;border:1px dashed rgba(240,201,106,.55);border-radius:5px;pointer-events:none}
.bc-logos{display:flex;align-items:center;gap:10px;font-family:'Oswald',sans-serif;font-weight:700;color:#f0c96a;font-size:13px;letter-spacing:2px}
.bc-logos .slogo,.bc-th .slogo{margin:0!important}
.bc-title{font-family:'Oswald',sans-serif;font-size:23px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#f0c96a;text-shadow:2px 2px 0 rgba(0,0,0,.35);line-height:1.15;margin-top:4px}
.bc-sub{font-style:italic;font-size:12.5px;opacity:.92}
.bc-hint{font-size:10.5px;font-style:italic;opacity:.78;margin-top:5px;letter-spacing:.3px}
.bc-badge{position:absolute;top:11px;right:12px;background:#2e7d4f;color:#fff;font-family:'Oswald',sans-serif;font-weight:700;border-radius:10px;padding:1px 8px;transform:rotate(5deg);box-shadow:0 2px 0 rgba(0,0,0,.25)}
.bc-shine{position:absolute;inset:0;background:linear-gradient(115deg,transparent 32%,rgba(255,255,255,.26) 45%,rgba(255,232,170,.2) 51%,transparent 62%);transform:translateX(-130%);animation:vcshine 5s ease-in-out infinite;pointer-events:none}
.k-but .bc-frame,.k-pas .bc-frame{border:2px solid var(--red);padding:9px 10px 8px;background:repeating-linear-gradient(0deg,rgba(255,255,255,.2) 0 1px,transparent 1px 22px)}
.bc-bt{display:flex;justify-content:space-between;align-items:baseline;gap:6px;border-bottom:3px double var(--red);padding-bottom:4px;margin-bottom:6px}
.bc-bt span{font-family:'Oswald',sans-serif;font-size:15px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:var(--ice)}
.bc-bt em{font-family:'Oswald',sans-serif;font-style:normal;color:var(--red);font-weight:700;font-size:11px;white-space:nowrap}
.bc-cols{display:grid;grid-template-columns:1fr 1fr;gap:0 8px}
.bc-col{min-width:0}
.bc-th{display:flex;align-items:center;gap:6px;font-family:'Oswald',sans-serif;font-size:13px;color:var(--fg);margin-bottom:2px}
.bc-th .slogo{width:22px!important;height:22px!important}
.bc-r{display:flex;align-items:center;gap:2px;padding:4px 2px;border-bottom:1px dotted rgba(90,60,20,.35);font-size:12.5px;min-width:0;border-radius:3px}
.bc-n{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bc-r .pch{margin:0}
.bc-r.hit{background:linear-gradient(90deg,rgba(46,125,79,.2),transparent);font-weight:700}
.bc-ok{font-family:'Oswald',sans-serif;font-weight:700;color:#fff;background:#2e7d4f;border-radius:3px;padding:0 4px;font-size:10.5px;line-height:15px;white-space:nowrap}
.bc-foot{margin-top:7px;text-align:center;font-style:italic;font-size:12px;color:var(--muted)}
.bc-foot b{color:var(--fg);font-style:normal}
.k-pas .bc-frame{border-color:var(--ice)}
.k-pas .bc-bt{border-bottom-color:var(--ice)}
.k-pas .bc-bt span{color:var(--red)}
.k-pas .bc-bt em{color:var(--ice)}
.bc-r .pch.pt{background:transparent;border:1px solid rgba(90,60,20,.4);color:var(--muted);font-size:9.5px;line-height:14px;padding:0 3px;letter-spacing:0}
.k-pas .bc-r,.k-pas .bc-n{font-size:11.5px}
.k-pas .bc-bt span{font-size:14px}
.k-pas .bc-ok{padding:0 2px;font-size:9.5px}
.k-pas .bc-r .pch.pt{border:0;background:rgba(90,60,20,.08);padding:0 2px}
.k-pas .bc-r .pch{font-size:9.5px;padding:0 3px}
.bc-dots{display:flex;gap:5px;justify-content:center;margin-top:7px}
.bc-dots i{width:6px;height:6px;border-radius:50%;background:currentColor;opacity:.3}
.bc-dots i.on{opacity:1;transform:scale(1.25)}
.k-dos .bc-dots{color:#f0c96a;margin-top:6px}
.k-but .bc-dots,.k-pas .bc-dots{color:var(--muted)}
.bc-badge{font-size:10px;letter-spacing:.2px;max-width:58%;text-align:center;line-height:1.35}
@media (prefers-reduced-motion:reduce){.bc-inner{transition:none}.bc-shine{display:none}}

body.thD .hbtns{gap:7px}
body.thD .accb{background:#fbf5e6;border:2px solid #f0c96a;box-shadow:0 2px 0 rgba(60,40,10,.3);width:40px;height:40px;font-size:18px}
body.thD .accb.on::after{background:#2e7d4f;border-color:#fbf5e6}
body.thD .tabs button{letter-spacing:.2px;padding-left:0;padding-right:0}
body.thD .tabs button[data-v="paris"]{position:relative}
body.thD .tabs button[data-v="paris"]:not(.on){color:var(--red);font-weight:700}
body.thD .seg{background:var(--panel2);border:1px solid var(--line);border-radius:6px}
body.thD .seg button{border-radius:4px;font-family:'Oswald',sans-serif;text-transform:uppercase;letter-spacing:.6px;font-weight:500}
body.thD .seg button.on{background:var(--ice);color:#fbf5e6;background-image:repeating-linear-gradient(135deg,rgba(255,255,255,.1) 0 6px,transparent 6px 12px)}
body.thD .pzt{font-family:"Playfair Display",Georgia,serif;font-size:23px;color:var(--ice)}
body.thD .authf input{background:#fffaf0;border:1px solid var(--line);border-radius:4px;font-family:Georgia,serif;box-shadow:inset 0 2px 3px rgba(60,40,10,.08)}
body.thD .authf .ask{background:var(--ice);color:#fbf5e6;border-radius:4px;font-family:'Oswald',sans-serif;text-transform:uppercase;letter-spacing:1.5px;box-shadow:0 3px 0 rgba(60,40,10,.3)}
body.thD .accbar{background:var(--ice);color:#fbf5e6;border:0;border-radius:6px;box-shadow:0 0 0 3px var(--bg),0 0 0 5px var(--ice)}
body.thD .accn{font-family:'Oswald',sans-serif;letter-spacing:.5px}
body.thD .accn span{color:#f0c96a}
body.thD .accbar .lnk{color:#f3e9d2}
body.thD .wbtn{background:#fffaf0;border:1px solid var(--line);border-radius:6px;box-shadow:0 2px 0 rgba(60,40,10,.12)}
body.thD .wbtn.on{background:#f4e6c0;border:2px solid var(--ice)}
body.thD .cote{color:var(--red)}
body.thD .addb{background:#fffaf0;border:2px solid var(--ice);color:var(--ice);border-radius:50%;width:34px;height:34px}
body.thD .addb.on{background:var(--ice);color:#f0c96a}
body.thD .card.coupon{background:#fffaf0;border:2px dashed var(--red);border-radius:4px;background-image:repeating-linear-gradient(0deg,transparent 0 23px,rgba(179,48,46,.08) 23px 24px)}
body.thD .card.coupon::before{display:none}
body.thD .card.coupon .pbt{font-family:"Playfair Display",Georgia,serif;font-size:18px;color:var(--red);border-bottom:3px double var(--red);padding-bottom:5px;margin-bottom:6px}
body.thD .stb{border-radius:3px;border:2px solid currentColor;background:transparent;transform:rotate(-3deg);letter-spacing:1px;text-transform:uppercase;box-shadow:inset 0 0 0 1px currentColor}
body.thD .stb.ok{color:#2e7d4f;background:rgba(46,125,79,.08)}
body.thD .stb.ko{color:var(--red);background:rgba(179,48,46,.06)}
body.thD .stb.rb{color:var(--muted);background:transparent;border-color:currentColor}
body.thD .pzok{background:#e9f1df;border:1px solid #b9cfa3;color:#2e5d22;border-radius:4px}
body.thD .pzmsg{background:#f8e3d8;border:1px solid #e3b9a6;color:#8f2a22;border-radius:4px}
body.thD .card.pzg{border-left:4px solid var(--ice)}
</style></head><body class="thD"><div class="wrap">
<header><span class="bl a"></span><span class="bl b"></span><span class="hsnow"></span><span class="hpuck"></span><h1><span class="lgn">NHL</span><span class="sl">/</span><span class="lgk">KHL</span> <span class="p">ANALYZER</span><small>by xLeo62</small></h1><div class="hbtns"><button class="accb" id="accb" aria-label="Mon compte" title="Connexion">&#128100;</button><button class="refresh" id="refresh">&#8635; Live</button></div></header>
<div class="lsw"><button data-lg="nhl" class="on">NHL<small>Amérique du Nord</small></button><button data-lg="khl">KHL<small>Europe de l&#39;Est et Asie</small></button></div>
<div class="sub nhlonly" id="sub"></div>
<div class="search nhlonly"><input id="q" placeholder="Une équipe (ex : Canadiens)"><button class="ask" id="ask">OK</button></div>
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
<div class="tabs nhlonly"><button data-v="matchs" class="on">Matchs</button><button data-v="avenir">À venir</button><button data-v="paris">Pronos</button><button data-v="live">Live</button><button data-v="equipes">Equipes</button><button data-v="fiches">Joueurs</button><button data-v="classement">Classt</button></div>
<div id="content" class="nhlonly"></div>
<div id="khlv"></div>
<div class="foot nhlonly">Estimations &middot; gardien probable, pas confirme &middot; Donnees : NHL.</div>
</div><script>
var S=__DATA__, vue='matchs', prevGoals={}, flashSet={}, selTeam=null, eqKey=null, tdCache={};
function norm(s){s=s.toLowerCase();var m={'à':'a','â':'a','ä':'a','é':'e','è':'e','ê':'e','ë':'e','î':'i','ï':'i','ô':'o','ö':'o','û':'u','ù':'u','ü':'u','ç':'c'};var o='';for(var i=0;i<s.length;i++)o+=(m[s[i]]||s[i]);return o;}
function liveOf(a){if(!S.live)return null;for(var i=0;i<S.live.length;i++){var m=S.live[i];if(m.ext===a.ext&&m.dom===a.dom)return m;}return null;}
function liveProba(a,lv){var per=lv.per||1;var cr=20;if(lv.clock){var pp=(''+lv.clock).split(':');if(pp.length===2)cr=(parseInt(pp[0],10)||0)+(parseInt(pp[1],10)||0)/60;}var rem;if(lv.etat==='FUT'||lv.etat==='PRE')rem=60;else if(lv.etat==='FINAL'||lv.etat==='OFF')rem=0;else{if(per>3)rem=Math.max(0,cr);else rem=Math.max(0,60-((per-1)*20+(20-cr)));}var dr=((a.xd||0)/60)*rem,er=((a.xe||0)/60)*rem;function po(k,l){if(l<=0)return k===0?1:0;var f=1;for(var i=2;i<=k;i++)f*=i;return Math.pow(l,k)*Math.exp(-l)/f;}var sd=lv.sd||0,se=lv.se||0,pDom=0,pTie=0;for(var i=0;i<=10;i++){for(var j=0;j<=10;j++){var p=po(i,dr)*po(j,er);var fd=sd+i,fe=se+j;if(fd>fe)pDom+=p;else if(fd===fe)pTie+=p;}}return Math.round((pDom+pTie*0.5)*100);}
var pctPrev={};
function anaOf(m){var L=S.an||[];for(var i=0;i<L.length;i++){if(L[i].ext===m.ext&&L[i].dom===m.dom)return L[i];}return null;}
function pchance(a,id,k){if(!a||!k||id==null||id==='')return null;var L=(a.je||[]).concat(a.jd||[]);for(var i=0;i<L.length;i++){if(String(L[i].id)===String(id))return L[i][k];}return null;}
function plink(n,id,a,k){var c=pchance(a,id,k),ok=id!=null&&id!=='';return '<span class="pl"'+(ok?' data-pid="'+esc(String(id))+'"':'')+'>'+esc(n)+'</span>'+(c!=null?'<span class="pch'+(k==='passe'?' pa':'')+'" title="'+(k==='but'?'Chance de marquer':'Chance de faire une passe')+' avant le match">'+c+'%</span>':'');}
function tlogo(ab,r){var t=S.eq[ab];return t&&t.logo?'<img class="slogo'+(r?' r':'')+'" src="'+t.logo+'" alt="">':'';}
function arr(now,pre,key){var d=Math.round(now-pre),x=String(now),c=(pctPrev[key]!==undefined&&pctPrev[key]!==x)?' chg':'';pctPrev[key]=x;if(d>=1)return '<span class="arw up'+c+'" title="par rapport à avant le match">&#9650;+'+d+'</span>';if(d<=-1)return '<span class="arw dn'+c+'" title="par rapport à avant le match">&#9660;'+d+'</span>';return '';}
function verdict(pre,w){if(!w)return '';var p=pre>50?'d':(pre<50?'e':'');if(!p)return '<div class="verd"><span class="stamp">Annoncé à 50/50</span></div>';return '<div class="verd"><span class="stamp '+(p===w?'ok':'ko')+'">'+(p===w?'&#10003; Pronostic réussi':'&#10007; Surprise !')+'</span></div>';}
function liveProbLine(m){var A=anaOf(m);if(!A)return '';var pre=Math.round(A.pd||0),et=m.etat,key=(S.kp||'')+'L'+m.ext+m.dom;
if(et==='LIVE'||et==='CRIT'){var pd=liveProba(A,m);if(isNaN(pd))pd=pre;var pe=100-pd;return '<div class="lvp"><span class="lt">Chances de victoire en direct<sup class="m">**</sup></span><span>'+tlogo(m.ext)+m.ext+' <b>'+pe+'%</b>'+arr(pe,100-pre,key+'e')+'</span><span>'+tlogo(m.dom)+m.dom+' <b>'+pd+'%</b>'+arr(pd,pre,key+'d')+'</span><span class="lpre">avant le match : '+m.ext+' '+(100-pre)+'% &middot; '+m.dom+' '+pre+'%</span></div>';}
if(et==='FINAL'||et==='OFF'){var w=m.sd>m.se?'d':(m.se>m.sd?'e':'');return '<div class="lvp"><span class="lt">Pronostic d&#39;avant match<sup class="m">**</sup></span><span>'+tlogo(m.ext)+m.ext+' <b>'+(100-pre)+'%</b></span><span>'+tlogo(m.dom)+m.dom+' <b>'+pre+'%</b></span></div>'+verdict(pre,w);}
return '<div class="lvp"><span class="lt">Pronostic<sup class="m">**</sup></span><span>'+tlogo(m.ext)+m.ext+' <b>'+(100-pre)+'%</b></span><span>'+tlogo(m.dom)+m.dom+' <b>'+pre+'%</b></span></div>';}
var flipStep={},bData={};
function shortN(n){n=String(n||'');var p=n.split(' ');if(p.length<2)return n;if(S.kp)return p[0]+' '+p[1].charAt(0)+'.';return p[0].charAt(0)+'. '+p.slice(1).join(' ');}
function bKind(i){return i===0?'dos':(i===1?'but':'pas');}
function bCount(m,k){var o={};(m.goals||[]).forEach(function(g){if(k==='but'){if(g.id!=null&&g.id!=='')o[String(g.id)]=(o[String(g.id)]||0)+1;}else{(g.aid||[]).forEach(function(x){if(x!=null&&x!=='')o[String(x)]=(o[String(x)]||0)+1;});}});return o;}
function bTop(L,k){return (L||[]).filter(function(p){return p.id!=null&&p[k]!=null;}).slice().sort(function(a,b){return b[k]-a[k];}).slice(0,3);}
function bDots(i){var h='<div class="bc-dots">';for(var j=0;j<3;j++)h+='<i'+(j===i?' class="on"':'')+'></i>';return h+'</div>';}
function bFoot(m,hit,tot,quoi){var et=m.etat,fin=et==='FINAL'||et==='OFF',st=fin||et==='LIVE'||et==='CRIT';
if(!st)return 'Le match n&#39;a pas encore commencé';
if(!hit)return fin?'Bilan : aucun des favoris n&#39;'+(quoi==='but'?'a marqué':'a fait de passe'):'Aucun favori n&#39;'+(quoi==='but'?'a encore marqué':'a encore fait de passe');
return (fin?'Bilan : ':'En direct : ')+'<b>'+hit+' sur '+tot+'</b> '+(hit>1?'ont':'a')+(fin?'':' déjà')+(quoi==='but'?' marqué':' fait une passe');}
function bFaceHtml(m,i){var A=anaOf(m);if(!A)return '';var et=m.etat,st=et==='FINAL'||et==='OFF'||et==='LIVE'||et==='CRIT';
if(i===0){var gc=bCount(m,'but'),ac=bCount(m,'pas'),nb=0,na=0;
bTop(A.je,'but').concat(bTop(A.jd,'but')).forEach(function(p){if(gc[String(p.id)])nb++;});
bTop(A.je,'passe').concat(bTop(A.jd,'passe')).forEach(function(p){if(ac[String(p.id)])na++;});
var bg=st&&(nb||na)?'<div class="bc-badge">'+(nb?nb+' &#10003; but'+(nb>1?'s':''):'')+(nb&&na?' &middot; ':'')+(na?na+' &#10003; passe'+(na>1?'s':''):'')+'</div>':'';
return '<div class="bc-frame"><div class="bc-shine"></div><div class="bc-logos">'+tlogo(m.ext)+'<span>VS</span>'+tlogo(m.dom,1)+'</div><div class="bc-title">Buteurs &amp; passeurs</div><div class="bc-sub">Les 3 favoris de chaque équipe</div>'+bg+'<div class="bc-hint">&#8635; Touche : les buteurs, puis les passeurs</div>'+bDots(0)+'</div>';}
var but=i===1,key=but?'but':'passe',cnt=bCount(m,but?'but':'pas'),hit=0,tot=0;
function col(ab,L){var t=bTop(L,key),r='<div class="bc-col"><div class="bc-th">'+tlogo(ab)+'<b>'+esc(ab)+'</b></div>';
t.forEach(function(p){tot++;var n=cnt[String(p.id)]||0;if(n)hit++;
r+='<div class="bc-r'+(n?' hit':'')+'"><span class="bc-n"><span class="pl" data-pid="'+esc(String(p.id))+'" title="'+esc(p.nom)+'">'+esc(shortN(p.nom))+'</span></span><span class="pch'+(but?'':' pa')+'">'+p[key]+'%</span>'+(but?'':'<span class="pch pt" title="Chance de marquer un point (but ou passe) avant le match">'+(p.point!=null?p.point:'-')+'</span>')+(n?'<span class="bc-ok" title="'+(but?'a marqué':'a fait une passe')+'">&#10003;'+(n>1?' x'+n:'')+'</span>':'')+'</div>';});
if(!t.length)r+='<div class="bc-r"><span class="bc-n">&mdash;</span></div>';return r+'</div>';}
var cols=col(m.ext,A.je)+col(m.dom,A.jd);
return '<div class="bc-frame"><div class="bc-bt"><span>'+(but?'Qui devait marquer ?':'Qui devait faire une passe ?')+'</span><em>'+(but?'% avant match':'% passe &middot; point')+'</em></div><div class="bc-cols">'+cols+'</div><div class="bc-foot">'+bFoot(m,hit,tot,but?'but':'pas')+'</div>'+bDots(i)+'</div>';}
function bFace(m,i,b){return '<div class="bc-face k-'+bKind(i)+(b?' bc-b':'')+'">'+bFaceHtml(m,i)+'</div>';}
function bcard(m){var A=anaOf(m);if(!A)return '';var k=(S.kp||'')+'B'+m.ext+m.dom,st=flipStep[k]||0;bData[k]={m:m,kp:S.kp||''};
var pair=st%2===0,cur=st%3,nxt=(st+1)%3;
return '<div class="bcard" data-flip="'+k+'" tabindex="0" role="button" aria-label="Retourner la carte : buteurs puis passeurs probables"><div class="bc-inner" style="transform:rotateY(-'+(st*180)+'deg)">'+bFace(m,pair?cur:nxt,0)+bFace(m,pair?nxt:cur,1)+'</div></div>';}
function bflip(c){var k=c.getAttribute('data-flip'),e=bData[k];if(!e)return;var st=(flipStep[k]||0)+1;flipStep[k]=st;
var inner=c.querySelector('.bc-inner'),fs=c.querySelectorAll('.bc-face');if(!inner||fs.length<2)return;
var pair=st%2===0,cur=st%3,tgt=pair?fs[0]:fs[1];
tgt.className='bc-face k-'+bKind(cur)+(pair?'':' bc-b');
tgt.innerHTML=e.kp==='k'?withK(function(){return bFaceHtml(e.m,cur);}):bFaceHtml(e.m,cur);
inner.style.transform='rotateY(-'+(st*180)+'deg)';}
var flapPrev={};
function flap(v,k){var x=String(v),c=(flapPrev[k]!==undefined&&flapPrev[k]!==x)?' chg':'';flapPrev[k]=x;return '<span class="flap'+c+'">'+x+'</span>';}
function REC(t){return S.recf?S.recf(t):t.v+'-'+t.d+'-'+t.dp;}
function gameCard(a,key,o){o=o||{};var nz={nom:'?',logo:'',v:'?',d:'?',dp:'?'};var d=S.eq[a.dom]||nz,x=S.eq[a.ext]||nz;var pd=o.pd!=null?o.pd:Math.round(a.pd||0);if(isNaN(pd))pd=50;var pe=100-pd;
var h='<div class="card'+(o.fl||'')+'">'+(o.fl?'<div class="butbanner">&#9889; BUT !</div>':'')+(o.ban||'');
h+='<div class="teams"><div class="team"><div class="logo"><img src="'+x.logo+'"></div><div class="tn">'+x.nom+'</div><div class="tr">'+REC(x)+'</div></div><div class="vs">@</div><div class="team"><div class="logo"><img src="'+d.logo+'"></div><div class="tn">'+d.nom+'</div><div class="tr">'+REC(d)+'</div></div></div>';
h+='<div class="time">'+(a.jour?a.jour+' &middot; ':'')+a.heure+' (ton heure)</div>';
h+='<div class="xg"><span class="n cnt" data-v="'+a.xe+'">'+a.xe+'</span><span class="l">BUTS PREVUS</span><span class="n cnt" data-v="'+a.xd+'">'+a.xd+'</span></div><div class="bar"><span class="e" style="width:'+pe+'%"></span><span class="d" style="width:'+pd+'%"></span></div><div class="probs"><span>'+a.ext+' '+pe+'%<sup class="m">**</sup>'+(o.md==='live'?arr(pe,100-o.pre,(S.kp||'')+'G'+a.ext+a.dom+'e'):'')+'</span><span>'+a.dom+' '+pd+'%<sup class="m">**</sup>'+(o.md==='live'?arr(pd,o.pre,(S.kp||'')+'G'+a.ext+a.dom+'d'):'')+'</span></div>'+(o.md==='live'?'<div class="ppre">avant le match : '+a.ext+' '+(100-o.pre)+'% &middot; '+a.dom+' '+o.pre+'%</div>':'')+(o.md==='final'?'<div class="ppre">pronostic d&#39;avant match</div>'+verdict(o.pre,o.win):'')+'';
h+='<div class="goalies">Gardiens probables : '+(a.ge?esc(a.ge.nom):'?')+(a.ge&&a.ge.arret?' ('+Math.round(a.ge.arret*100)+'%)':'')+' &middot; '+(a.gd?esc(a.gd.nom):'?')+(a.gd&&a.gd.arret?' ('+Math.round(a.gd.arret*100)+'%)':'')+'</div>';
return h+pbox(a,key)+'</div>';}
function rMatchs(){if(!S.an.length)return '<div class="status">Aucun match aujourd&#39;hui. Regarde l&#39;onglet À venir.</div>';var h='<div class="plcount">Matchs du jour &middot; heures de Paris</div>';S.an.forEach(function(a){var lv=liveOf(a);var pre=Math.round(a.pd||0),et=lv?lv.etat:'',md=(et==='LIVE'||et==='CRIT')?'live':((et==='FINAL'||et==='OFF')?'final':'pre');var pd=md==='live'?liveProba(a,lv):pre;if(isNaN(pd))pd=50;var fl=(lv&&flashSet[lv.ext+"@"+lv.dom])?' flash':'';var ban='';if(lv&&(lv.etat==='LIVE'||lv.etat==='CRIT')){ban='<div style="text-align:center;margin:0 0 8px"><span class="score">'+lv.ext+' '+flap(lv.se,(S.kp||'')+'m'+lv.ext+lv.dom+'e')+' - '+flap(lv.sd,(S.kp||'')+'m'+lv.ext+lv.dom+'d')+' '+lv.dom+'</span> <span class="live">LIVE P'+lv.per+(lv.clock?' '+lv.clock:'')+'</span></div>';}else if(lv&&(lv.etat==='FINAL'||lv.etat==='OFF')){ban='<div style="text-align:center;margin:0 0 8px;color:var(--muted);font-family:Oswald,sans-serif"><span class="score" style="color:var(--fg)">'+lv.ext+' '+flap(lv.se,(S.kp||'')+'m'+lv.ext+lv.dom+'e')+' - '+flap(lv.sd,(S.kp||'')+'m'+lv.ext+lv.dom+'d')+' '+lv.dom+'</span>  FINAL</div>';}h+=gameCard(a,(S.kp||'')+'m'+a.ext+a.dom,{pd:pd,ban:ban,fl:fl,md:md,pre:pre,win:md==='final'?(lv.sd>lv.se?'d':(lv.se>lv.sd?'e':'')):''});});return h;}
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
function loadAvenir(){if(avLoading)return;avLoading=true;jget('avenir.json?t='+Date.now(),60000).then(function(d){avLoading=false;if(d&&d.ok&&d.days){AV=d.days;avT=Date.now();}if(!AV)throw new Error('ko');drawAvenir();}).catch(function(){avLoading=false;if(AV)return;var c=document.getElementById('avc');if(!c)return;c.innerHTML='<div class="status">Matchs à venir indisponibles pour le moment.<br><button class="back" style="margin:10px 0 0">&#8635; Réessayer</button></div>';var bt=c.getElementsByTagName('button')[0];if(bt)bt.onclick=function(){c.innerHTML='<div class="status ld">Chargement...</div>';loadAvenir();};});}
function drawAvenir(){var c=document.getElementById('avc');if(!c)return;if(!AV){c.innerHTML='<div class="status ld">Calcul des pronostics des prochains matchs...<br><span style="font-size:11px">(quelques secondes la première fois)</span></div>';return;}if(!AV.length){c.innerHTML='<div class="status">Aucun match prévu dans les prochains jours.</div>';return;}if(avDay>=AV.length)avDay=0;
var h='<div class="daychips">'+AV.map(function(d,i){var n=d.games.length;return '<button class="dchip'+(i===avDay?' on':'')+'" data-day="'+i+'">'+dlabel(d.date)+'<span>'+n+' match'+(n>1?'s':'')+'</span></button>';}).join('')+'</div>';
var D=AV[avDay];h+='<div class="plcount">Soirée NHL du '+dlong(D.date)+' &middot; heures de Paris (souvent dans la nuit qui suit)</div>';
if(!D.games.length)h+='<div class="status">Aucun match ce jour-là.</div>';D.games.forEach(function(a){h+=gameCard(a,'a'+D.date+a.ext+a.dom,null);});
c.innerHTML=h;var bs=c.querySelectorAll('[data-day]');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){avDay=+this.getAttribute('data-day');drawAvenir();};}
function leadersBox(){if(!S.but||!S.but.length)return '';function t(ti,li){var hh='<div class="pbt">'+ti+'</div><div class="card" style="padding:2px 12px">';li.slice(0,5).forEach(function(p,i){hh+='<div class="prow" data-pid="'+esc(p.id||'')+'"><div class="rk">'+(i+1)+'</div><img src="'+esc(p.photo)+'" loading="lazy" alt=""><div class="nm">'+esc((p.prenom||'')+' '+(p.nom||''))+' <span class="tm">'+esc(p.eq)+'</span></div><div class="vl">'+esc(p.val)+'</div></div>';});return hh+'</div>';}return '<h2>Meilleurs de la ligue</h2>'+t('Buteurs',S.but)+t('Passeurs',S.pas||[]);}
function rJoueurs(){var h='<h2>Chances des joueurs (ce soir)</h2>';if(!S.an.length)h+='<div class="status">Aucun match aujourd hui.</div>';S.an.forEach(function(a){h+='<div class="card"><div style="text-align:center;color:var(--muted);font-size:12px;margin-bottom:2px">'+a.ext+' @ '+a.dom+' ('+a.heure+')</div>'+teamBlock(a.ext,a.je)+teamBlock(a.dom,a.jd)+'</div>';});if(S.but&&S.but.length){function t(ti,li){var hh='<h2>'+ti+'</h2><div class="card" style="padding:2px 12px">';li.slice(0,10).forEach(function(p,i){hh+='<div class="prow" data-pid="'+(p.id||'')+'"><div class="rk">'+(i+1)+'</div><img src="'+p.photo+'"><div class="nm">'+p.prenom+' '+p.nom+' <span class="tm">'+p.eq+'</span></div><div class="vl">'+p.val+'</div></div>';});return hh+'</div>';}h+=t('Meilleurs buteurs (ligue)',S.but)+t('Meilleurs passeurs (ligue)',S.pas);}return h;}
function rClass(){var a=Object.keys(S.eq).map(function(k){return S.eq[k];}).sort(function(x,y){return y.pts-x.pts;});if(!a.length)return '<div class="status">Classement indisponible.</div>';var h='<h2>Classement de la ligue</h2><table class="stand"><tr><th>#</th><th class="t">Équipe</th><th>MJ</th><th>V</th><th>D</th><th>DP</th><th>PTS</th></tr>';a.forEach(function(t,i){h+='<tr><td><span class="rkm">'+(i+1)+'</span></td><td class="t"><img class="mini" src="'+t.logo+'">'+t.nom+'</td><td>'+t.gp+'</td><td>'+t.v+'</td><td>'+t.d+'</td><td>'+t.dp+'</td><td><b style="color:var(--ice)">'+t.pts+'</b></td></tr>';});return h+'</table>';}
function ticker(){if(!S.live)return '';var all=[];S.live.forEach(function(m){(m.goals||[]).forEach(function(g){all.push(g);});});if(!all.length)return '';all.sort(function(a,b){if(a.per!==b.per)return b.per-a.per;return (''+(b.t||'')).localeCompare(''+(a.t||''));});var h='<div class="ticker" style="background:#fff;border:1px solid var(--line);border-left:4px solid var(--red);border-radius:12px;padding:10px 12px;margin-bottom:12px;font-size:12px;box-shadow:0 4px 14px rgba(11,34,56,.07)"><div style="color:var(--red);font-family:Oswald,sans-serif;font-size:11px;letter-spacing:1px;margin-bottom:4px">DERNIERS BUTS</div>';all.slice(0,6).forEach(function(g){var lg=(S.eq[g.eq]&&S.eq[g.eq].logo)?S.eq[g.eq].logo:'';h+='<div class="gl" style="padding:2px 0"><img src="'+lg+'"><span class="tm">P'+g.per+' '+g.t+'</span><span class="sc">'+plink(g.j,g.id,null,'')+'</span><span class="as">['+g.eq+']</span></div>';});return h+'</div>';}
function rLive(){if(!S.live||!S.live.length)return '<div class="status">Aucun match aujourd hui.</div>';var h=ticker();S.live.forEach(function(m){var k=m.ext+"@"+m.dom;var fl=flashSet[k]?' flash':'';var et=m.etat,lbl;if(et==='LIVE'||et==='CRIT'){lbl='<span class="live">LIVE P'+m.per+(m.clock?' '+m.clock:'')+'</span>';}else if(et==='FINAL'||et==='OFF'){lbl='<span style="color:var(--muted);font-size:11px;font-family:Oswald,sans-serif">TERMINE</span>';}else{lbl='<span style="color:var(--ice);font-size:11px;font-family:Oswald,sans-serif">A VENIR</span>';}h+='<div class="card'+fl+'">'+(fl?'<div class="butbanner">&#9889; BUT !</div>':'')+'<div style="display:flex;justify-content:space-between;align-items:center"><div class="score">'+tlogo(m.ext)+m.ext+' '+flap(m.se,(S.kp||'')+'l'+m.ext+m.dom+'e')+' - '+flap(m.sd,(S.kp||'')+'l'+m.ext+m.dom+'d')+' '+m.dom+tlogo(m.dom,1)+'</div>'+lbl+'</div>'+liveProbLine(m);if(m.goals&&m.goals.length){h+='<div style="margin-top:10px">';var A=anaOf(m);m.goals.forEach(function(g){var lg=(S.eq[g.eq]&&S.eq[g.eq].logo)?S.eq[g.eq].logo:'';var asl=(g.a||[]).map(function(n,i){return plink(n,(g.aid||[])[i],A,'passe');}).join(', ');h+='<div class="gl"><img src="'+lg+'"><span class="tm">P'+g.per+' '+g.t+'</span><span class="sc">'+plink(g.j,g.id,A,'but')+'</span>'+(asl?'<span class="as">'+asl+'</span>':'')+'</div>';});h+='</div>';}else if(et!=='FUT'&&et!=='PRE'){h+='<div style="font-size:12px;color:var(--muted);margin-top:6px">Pas encore de but</div>';}h+=bcard(m)+'</div>';});return h;}
function liveDot(){var any=false;(S.live||[]).forEach(function(m){if(m.etat==='LIVE'||m.etat==='CRIT')any=true;});var btn=document.querySelector('.tabs button[data-v="live"]');if(btn)btn.innerHTML='Live'+(any?' <span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--red);vertical-align:middle;animation:pulse 1.3s infinite"></span>':'');}
function animNumbers(c){var els=c.querySelectorAll('.cnt');for(var i=0;i<els.length;i++){(function(el){var raw=el.getAttribute('data-v');var tgt=parseFloat(raw);if(isNaN(tgt))return;var dec=raw.indexOf('.')>=0?1:0;var t0=Date.now();function st(){var p=Math.min(1,(Date.now()-t0)/550);var v=tgt*p;el.textContent=dec?v.toFixed(1):Math.round(v);if(p<1)requestAnimationFrame(st);}st();})(els[i]);}}
function render(anim){try{render0(anim);}catch(e){var ec=document.getElementById('content');if(ec&&!ec.innerHTML.length)ec.innerHTML='<div class="status ld">Chargement des donnees...</div>';}}
function render0(anim){liveDot();var c=document.getElementById('content');if(vue==='equipes'){var ek='E'+selTeam;if(!anim&&eqKey===ek)return;eqKey=ek;}else{eqKey=null;}if(vue==='fiches'){var fk='F'+selPlayer;if(!anim&&fiKey===fk)return;fiKey=fk;}else{fiKey=null;}if(vue==='avenir'){if(!anim&&avKey==='A')return;avKey='A';}else{avKey=null;}if(vue==='paris'){if(!anim&&pzKey==='P')return;pzKey='P';}else{pzKey=null;}c.classList.toggle('deal',!!anim);c.innerHTML=vue==='matchs'?rMatchs():vue==='joueurs'?rJoueurs():vue==='live'?rLive():vue==='equipes'?rEquipes():vue==='fiches'?rFiches():vue==='avenir'?rAvenir():vue==='paris'?rParis():rClass();if(vue==='equipes')wireEq();if(vue==='fiches')wireFiches();if(vue==='avenir')wireAvenir();if(vue==='paris')wireParis();if(anim){c.classList.remove('anim');void c.offsetWidth;c.classList.add('anim');animNumbers(c);var bs=c.querySelectorAll('.bar span');for(var i=0;i<bs.length;i++){var b=bs[i],w=b.style.width;b.style.transition='none';b.style.width='0';void b.offsetWidth;b.style.transition='width .7s ease';b.style.width=w;}}}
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
function loadTeamDetail(ab,tid,tries){tid=tid||"td";tries=tries||0;var td=document.getElementById(tid);if(!td)return;td.setAttribute("data-ab",ab);var cc=tdCache[ab];if(cc&&Date.now()-cc.t<300000){td.innerHTML=renderTeamDetail(ab,cc.g);return;}td.innerHTML='<div class="status ld" style="margin-top:10px">Chargement des 10 derniers matchs...<br><span style="font-size:11px">(jusqu&#39;a 30 s si le serveur se reveille)</span></div>';jget("team?ab="+ab+"&t="+Date.now(),45000).then(function(d){var t=document.getElementById(tid);if(!t||t.getAttribute("data-ab")!==ab)return;var games=(d&&d.games)?d.games:(Object.prototype.toString.call(d)==="[object Array]"?d:null);if((d&&d.ok===false)||!games)throw new Error("ko");tdCache[ab]={t:Date.now(),g:games};t.innerHTML=renderTeamDetail(ab,games);}).catch(function(){var t=document.getElementById(tid);if(!t||t.getAttribute("data-ab")!==ab)return;if(tries<1){t.innerHTML='<div class="status" style="margin-top:10px">Serveur occupe, nouvel essai...</div>';setTimeout(function(){loadTeamDetail(ab,tid,tries+1);},4000);return;}t.innerHTML='<div class="status" style="margin-top:10px">Impossible de recuperer les matchs pour le moment (NHL et ESPN injoignables).<br><button class="back" style="margin:10px 0 0">&#8635; Reessayer</button></div>';var bt=t.getElementsByTagName("button")[0];if(bt)bt.onclick=function(){loadTeamDetail(ab,tid,0);};});}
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
function rFiches(){if(selPlayer)return '<button class="back" id="backpl">&#8592; '+(plBack?'Retour':'Retour à la liste')+'</button><div id="pd"></div>';return '<h2>Fiches joueurs</h2><div class="search" style="margin-bottom:12px"><input id="pq" placeholder="Nom d&#39;un joueur (ex : Suzuki)" value="'+esc(plQ)+'" autocomplete="off"></div><div id="plist"></div>';}
function wireFiches(){if(selPlayer){var b=document.getElementById('backpl');if(b)b.onclick=function(){selPlayer=null;if(plBack){var v=plBack,y=plScroll;plBack=null;plFromLink=false;vue=v;setTab(v);render(true);try{window.scrollTo(0,y);}catch(e){}}else{render(true);}};loadPlayer(selPlayer);return;}var q=document.getElementById('pq');if(q)q.oninput=function(){plQ=this.value;drawPlist();};drawPlist();if(!PIDX||Date.now()-pidxT>3600000)loadPidx();}
function loadPidx(){if(pidxLoading)return;pidxLoading=true;jget('players.json?t='+Date.now(),60000).then(function(d){pidxLoading=false;if(d&&d.ok&&d.p&&d.p.length){PIDX=d.p;pidxPart=(d.teams_ok<d.teams)?(d.teams_ok+'/'+d.teams):'';pidxT=pidxPart?Date.now()-3300000:Date.now();}if(!PIDX)throw new Error('ko');drawPlist();}).catch(function(){pidxLoading=false;if(PIDX)return;var pl=document.getElementById('plist');if(!pl)return;pl.innerHTML='<div class="status">Liste des joueurs indisponible pour le moment.<br><button class="back" style="margin:10px 0 0">&#8635; Réessayer</button></div>';var bt=pl.getElementsByTagName('button')[0];if(bt)bt.onclick=function(){pl.innerHTML='<div class="status ld">Chargement...</div>';loadPidx();};});}
function prow2(p){return '<div class="prow plrow" data-id="'+esc(p.id)+'"><img src="'+esc(p.ph)+'" loading="lazy" alt=""><div class="nm">'+esc(p.n)+' <span class="tm">'+(p.no!=null?'#'+esc(p.no)+' &middot; ':'')+posfr(p.p)+(plTeam?'':' &middot; '+esc(p.t))+'</span></div><div class="pmeta">'+flag(p.c)+' '+age(p.b)+'</div></div>';}
function wirePl(c){var rs=c.querySelectorAll('.plrow');for(var i=0;i<rs.length;i++)rs[i].onclick=function(){selPlayer=this.getAttribute('data-id');plBack=null;plFromLink=false;render(true);try{window.scrollTo(0,0);}catch(e){}};}
function drawPlist(){var pl=document.getElementById('plist');if(!pl)return;if(!PIDX){pl.innerHTML='<div class="status ld">Chargement de tous les joueurs NHL...<br><span style="font-size:11px">(quelques secondes la première fois)</span></div>';return;}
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
function loadPlayer(id,tries){tries=tries||0;var pd=document.getElementById('pd');if(!pd)return;pd.setAttribute('data-id',id);var c=pdCache[id];if(c&&Date.now()-c.t<1800000){pd.innerHTML=renderPlayer(c.p);wireHist(pd);return;}pd.innerHTML='<div class="status ld">Chargement de la fiche...</div>';
jget('player?id='+id+'&t='+Date.now(),45000).then(function(d){var t=document.getElementById('pd');if(!t||t.getAttribute('data-id')!==String(id))return;if(!d||!d.ok||!d.p)throw new Error('ko');pdCache[id]={t:Date.now(),p:d.p};t.innerHTML=renderPlayer(d.p);wireHist(t);}).catch(function(){var t=document.getElementById('pd');if(!t||t.getAttribute('data-id')!==String(id))return;if(tries<1){t.innerHTML='<div class="status">Serveur occupé, nouvel essai...</div>';setTimeout(function(){loadPlayer(id,tries+1);},4000);return;}t.innerHTML='<div class="status">Fiche indisponible pour le moment.<br><button class="back" style="margin:10px 0 0">&#8635; Réessayer</button></div>';var bt=t.getElementsByTagName('button')[0];if(bt)bt.onclick=function(){loadPlayer(id,0);};});}
function wireHist(t){var b=t.querySelector('#morehist');if(b)b.onclick=function(){var o=document.getElementById('othhist');if(!o)return;var sh=o.style.display==='none';o.style.display=sh?'block':'none';this.textContent=sh?'Masquer les autres ligues':'Voir aussi juniors et autres ligues';};}
function tiles(st,G){if(!st)return '<div class="status">Pas encore de match joué.</div>';var t=G?[['Matchs',nv(st.gamesPlayed)],['Victoires',nv(st.wins)],['Moyenne',nv(st.goalsAgainstAvg,2)],['% arrêts',svf(st.savePctg)],['Blanchiss.',nv(st.shutouts)]]:[['Matchs',nv(st.gamesPlayed)],['Buts',nv(st.goals)],['Passes',nv(st.assists)],['Points',nv(st.points)],['+/-',pmf(st.plusMinus)]];return '<div class="tiles">'+t.map(function(x){return '<div class="tile"><div class="tv">'+x[1]+'</div><div class="tl">'+x[0]+'</div></div>';}).join('')+'</div>';}
function htab(rows,lg,G){var h='<table class="gl10"><tr><th class="l">Saison</th><th class="l">Équipe</th>'+(lg?'<th>Ligue</th>':'')+(G?'<th>MJ</th><th>V</th><th>Moy.</th><th>% arr.</th>':'<th>MJ</th><th>B</th><th>A</th><th>Pts</th>')+'</tr>';rows.forEach(function(x){h+='<tr><td class="l">'+sfmt(x.s)+'</td><td class="l w">'+esc(x.tm)+'</td>'+(lg?'<td>'+esc(x.lg)+'</td>':'')+(G?'<td>'+nv(x.gp)+'</td><td>'+nv(x.w)+'</td><td>'+nv(x.gaa,2)+'</td><td>'+svf(x.sv)+'</td>':'<td>'+nv(x.gp)+'</td><td>'+nv(x.g)+'</td><td>'+nv(x.a)+'</td><td class="hl">'+nv(x.p)+'</td>')+'</tr>';});return h+'</table>';}
function renderPlayer(p){var G=p.pos==='G',L=p.last||[];
var h='';
var lieu=[p.city,p.prov].filter(function(x){return x;}).join(', ');
var inf=[['Âge',age(p.bd)||'–'],['Né le',dfr(p.bd)||'–'],['Taille',p.cm?p.cm+' cm':'–'],['Poids',p.kg?p.kg+' kg':'–'],['Pays de naissance',(flag(p.c)?flag(p.c)+' ':'')+esc(paysN(p.c))],['Ville natale',esc(lieu)||'–'],[G?'Attrape':'Tire',p.sh==='L'?'de la gauche':(p.sh==='R'?'de la droite':'–')],['Repêchage',p.draft?(esc(p.draft.y)+' &middot; '+esc(p.draft.r)+(p.draft.r==1?'re':'e')+' ronde, '+esc(p.draft.o)+(p.draft.o==1?'er':'e')+' choix ('+esc(p.draft.t)+')'):'Non repêché']];
var cs=p.cur||{},sl=G?[['MJ',nv(cs.gamesPlayed)],['V',nv(cs.wins)],['Moy.',nv(cs.goalsAgainstAvg,2)],['% arr.',svf(cs.savePctg)],['BL',nv(cs.shutouts)]]:[['MJ',nv(cs.gamesPlayed)],['B',nv(cs.goals)],['A',nv(cs.assists)],['PTS',nv(cs.points)],['+/-',pmf(cs.plusMinus)]];
var fact='';if(L.length){if(G){var nw=L.filter(function(x){return x.dec==='W';}).length;fact='<b>'+nw+' victoire'+(nw>1?'s':'')+'</b> sur ses '+L.length+' derniers matchs';}else{var bg=L.reduce(function(m,x){return (+x.p||0)>(+m.p||0)?x:m;},L[0]);if(+bg.p>0)fact='Meilleur match récent : <b>'+bg.p+' point'+(bg.p>1?'s':'')+'</b> contre '+esc(bg.o)+' le '+fdate(bg.d);}}
h+=vcardHtml({lg:'NHL',no:p.no,ph:p.ph,name:p.n,team:p.tn||p.t,logo:p.logo,pos:posfr(p.pos,1),line:[age(p.bd),p.cm?p.cm+' cm':'',(flag(p.c)?flag(p.c)+' ':'')+esc(paysN(p.c))].filter(function(x){return x;}).join(' &middot; '),infos:inf,stats:p.cur?sl:null,season:'Cette saison',fact:fact});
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
var K=null,kLoading=false,kErr='',kvue='matchs',kAvDay=0,kSelTeam=null,kTdC={},kPI=null,kPIload=false,kSelPl=null,kPlTeam=null,kPlQ='',kPdC={},kKey=null,kBack=null,kLiveT=0,kDataT=0;
function withK(fn){var s0=S;S=K;try{return fn();}finally{S=s0;}}
function setLeague(l){LG=l;try{localStorage.setItem('lg',l);}catch(e){}document.body.classList.toggle('khl',l==='khl');var bs=document.querySelectorAll('.lsw button');for(var i=0;i<bs.length;i++)bs[i].classList.toggle('on',bs[i].getAttribute('data-lg')===l);if(l==='khl'){if(!K&&!kLoading)loadK();drawKhl(true);}else render(true);try{window.scrollTo(0,0);}catch(e){}}
(function(){var bs=document.querySelectorAll('.lsw button');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){setLeague(this.getAttribute('data-lg'));};})();
function kprep(d){K=d;K.kp='k';K.recf=function(t){return t.pts+' pts &middot; '+t.gp+' MJ';};kDataT=Date.now();}
function loadK(){if(kLoading)return;kLoading=true;if(LG==='khl')drawKhl(true);jget('khl/data.json?t='+Date.now(),120000).then(function(d){kLoading=false;if(d&&d.ok&&d.K){kprep(d.K);kErr='';}else{kErr=(d&&d.err)||'Données KHL indisponibles pour le moment.';}if(LG==='khl')drawKhl(true);if(K)pullKLive();}).catch(function(){kLoading=false;kErr='Le serveur ne répond pas pour le moment.';if(LG==='khl')drawKhl(true);});}
function pullKLive(){if(!K)return;jget('khl/live.json?t='+Date.now(),40000).then(function(d){if(d&&d.ok&&d.live){K.live=d.live;kLiveT=Date.now();if(LG==='khl'){kSub();if(kvue==='matchs'||kvue==='live')kView(false);}}}).catch(function(){});}
setInterval(function(){if(LG!=='khl'||document.hidden||!K)return;var any=(K.live||[]).some(function(m){return m.etat==='LIVE';});if(Date.now()-kLiveT>(any?30000:120000))pullKLive();if(Date.now()-kDataT>900000&&!kLoading){jget('khl/data.json?t='+Date.now(),120000).then(function(d){if(d&&d.ok&&d.K){var lv=K.live;kprep(d.K);if(lv&&lv.length)K.live=lv;kKey=null;if(LG==='khl')kView(false);}}).catch(function(){});}},10000);
function kSub(){var s=document.getElementById('ksub');if(!s||!K)return;var any=(K.live||[]).some(function(m){return m.etat==='LIVE';});s.innerHTML='<span class="dot '+(any?'bad':'ok')+'"></span> KHL &middot; '+esc(K.saison||'')+(any?' &middot; <b>match en cours</b>':'')+' &middot; maj '+(kLiveT?new Date(kLiveT).toLocaleTimeString():esc(K.maj||''));}
function kTabsHtml(){var T=[['matchs','Matchs'],['avenir','À venir'],['live','Live'],['equipes','Équipes'],['joueurs','Joueurs'],['class','Classt']];return '<div class="tabs ktabs">'+T.map(function(t){return '<button data-kv="'+t[0]+'"'+(kvue===t[0]?' class="on"':'')+'>'+t[1]+(t[0]==='live'&&K&&(K.live||[]).some(function(m){return m.etat==='LIVE';})?' <span class="dot bad" style="margin:0 0 0 2px;width:7px;height:7px"></span>':'')+'</button>';}).join('')+'</div>';}
function drawKhl(anim){var c=document.getElementById('khlv');if(!c)return;
if(kvue==='diag'){c.innerHTML=(K?kTabsHtml():'')+'<div id="kc"></div>';wireKTabs();drawKdiag();return;}
if(!K){c.innerHTML=(kLoading?'<div class="status ld">Chargement de la KHL...<br><span style="font-size:11px">(jusqu&#39;à 30 s la première fois : 22 équipes et tous leurs joueurs)</span></div>':'<div class="status">'+esc(kErr||'Données KHL indisponibles.')+'<br><button class="back" style="margin:10px 0 0" id="kretry">&#8635; Réessayer</button></div>')+kDiagLink();var r=document.getElementById('kretry');if(r)r.onclick=loadK;wireDiagLink();return;}
if(anim||!document.getElementById('kc')){c.innerHTML='<div class="sub" id="ksub"></div>'+kTabsHtml()+'<div id="kc"></div>'+kDiagLink();wireKTabs();wireDiagLink();}
kSub();kView(anim);}
function wireKTabs(){var bs=document.querySelectorAll('.ktabs button');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){var v=this.getAttribute('data-kv');if(v==='equipes'&&kvue==='equipes')kSelTeam=null;if(v==='joueurs'&&kvue==='joueurs'){if(kSelPl){kSelPl=null;}else{kPlTeam=null;kPlQ='';}}if(v!=='joueurs')kBack=null;kvue=v;kKey=null;drawKhl(true);};}
function kDiagLink(){return '<div class="small" style="text-align:center;margin:18px 0 4px"><a href="#" id="kdiag" style="color:var(--muted)">&#128295; Test de connexion KHL</a></div>';}
function wireDiagLink(){var a=document.getElementById('kdiag');if(a)a.onclick=function(e){e.preventDefault();kvue='diag';drawKhl(true);try{window.scrollTo(0,0);}catch(err){}};}
function kNote(){return '<div class="small" style="margin-top:4px">Mêmes calculs que pour la NHL : % de victoire<sup class="m">**</sup>, buts prévus et chances des joueurs (But<sup class="m">*</sup>, Passe<sup class="m">***</sup>, Point), adaptés aux stats KHL. Sous les équipes : points et matchs joués.</div>';}
function kView(anim){var kc=document.getElementById('kc');if(!kc||!K)return;var key=kvue+'|'+kSelTeam+'|'+kSelPl+'|'+kPlTeam+'|'+kAvDay;
if(!anim&&kvue!=='matchs'&&kvue!=='live'&&kKey===key)return;kKey=key;
var h=kvue==='matchs'?withK(rMatchs)+kNote():kvue==='avenir'?kAvenirHtml():kvue==='live'?withK(rLive):kvue==='equipes'?kEquipesHtml():kvue==='joueurs'?kJoueursHtml():kClassHtml();
kc.classList.toggle('deal',!!anim);kc.innerHTML=h;
if(kvue==='avenir'){var ds=kc.querySelectorAll('[data-kday]');for(var i=0;i<ds.length;i++)ds[i].onclick=function(){kAvDay=+this.getAttribute('data-kday');kView(true);};}
if(kvue==='equipes')wireKEq();if(kvue==='joueurs')wireKPl();
if(anim){kc.classList.remove('anim');void kc.offsetWidth;kc.classList.add('anim');withK(function(){animNumbers(kc);});}}
function kAvenirHtml(){if(!K.av||!K.av.length)return '<div class="status">Aucun match KHL prévu dans les prochains jours.</div>';if(kAvDay>=K.av.length)kAvDay=0;var D=K.av[kAvDay];
var h='<div class="daychips">'+K.av.map(function(d,i){var n=d.games.length;return '<button class="dchip'+(i===kAvDay?' on':'')+'" data-kday="'+i+'">'+dlabel(d.date)+'<span>'+n+' match'+(n>1?'s':'')+'</span></button>';}).join('')+'</div><div class="plcount">Journée KHL du '+dlong(D.date)+' &middot; heures de Paris</div>';
return h+withK(function(){return D.games.length?D.games.map(function(a){return gameCard(a,'ka'+D.date.split('-').join('')+a.ext+a.dom,null);}).join(''):'<div class="status">Aucun match ce jour-là.</div>';})+kNote();}
function kConfName(c){return c==='West'?'Conférence Ouest':c==='East'?'Conférence Est':(c?'Conférence '+esc(c):'KHL');}
function kClassHtml(){var cf={};Object.keys(K.eq).forEach(function(k){var t=K.eq[k];t.code=k;var c=t.conf||'';(cf[c]=cf[c]||[]).push(t);});var order=Object.keys(cf).sort(function(a,b){var r={West:0,East:1};return (r[a]!=null?r[a]:2)-(r[b]!=null?r[b]:2);});
var h='';order.forEach(function(c){var L=cf[c].sort(function(a,b){return (b.pts-a.pts)||(a.gp-b.gp)||((b.gf-b.ga)-(a.gf-a.ga));});h+='<h2>'+kConfName(c)+'</h2><table class="stand"><tr><th>#</th><th class="t">Équipe</th><th>MJ</th><th>V</th><th>D</th><th>Prol.</th><th>PTS</th><th>Diff</th></tr>';L.forEach(function(t,i){var df=t.gf-t.ga;h+='<tr'+(i===7?' class="kcut"':'')+'><td><span class="rkm">'+(i+1)+'</span></td><td class="t"><img class="mini" src="'+esc(t.logo)+'" alt="">'+esc(t.nom)+'</td><td>'+t.gp+'</td><td>'+t.v+'</td><td>'+t.d+'</td><td>'+t.dp+'</td><td><b style="color:var(--ice)">'+t.pts+'</b></td><td>'+(df>0?'+':'')+df+'</td></tr>';});h+='</table>';});
return h+'<div class="small">V et D = victoires et défaites dans le temps réglementaire. Prol. = matchs décidés en prolongation ou aux tirs au but (victoire 2 pts, défaite 1 pt). Les 8 premiers de chaque conférence vont en séries (trait de couleur).</div>';}
function kEquipesHtml(){if(kSelTeam){var t=K.eq[kSelTeam];if(!t){kSelTeam=null;return kEquipesHtml();}
return '<button class="back" id="kbacktm">&#8592; Toutes les équipes</button><div class="card teamhead"><div class="logo big"><img src="'+esc(t.logo)+'" alt=""></div><div><div class="thn">'+esc(t.nom)+'</div><div class="thr">'+t.pts+' PTS &middot; '+t.gp+' MJ</div><div class="thf">'+esc(t.ville)+(t.conf?' &middot; '+kConfName(t.conf):'')+'</div><div class="thf">'+t.v+' V &middot; '+t.d+' D &middot; '+t.dp+' prol. &middot; forme 10 der : '+t.l10v+'V-'+(t.l10d+t.l10dp)+'D</div><div class="thf">Attaque '+(t.bpm||0).toFixed(2)+' &middot; Défense '+(t.bcm||0).toFixed(2)+' (buts/match)'+(t.coach?' &middot; entraîneur : '+esc(t.coach):'')+'</div></div></div><div id="ktd"></div>';}
var ks=Object.keys(K.eq).sort(function(a,b){return K.eq[a].nom<K.eq[b].nom?-1:1;});return '<h2>Choisis une équipe</h2><div class="grid">'+ks.map(function(k){var t=K.eq[k];return '<button class="tbtn" data-kt="'+k+'"><img src="'+esc(t.logo)+'" alt=""><span class="n">'+esc(t.nom)+'</span><span class="r">'+t.pts+' pts</span></button>';}).join('')+'</div>';}
function wireKEq(){var kc=document.getElementById('kc');if(kSelTeam){document.getElementById('kbacktm').onclick=function(){kSelTeam=null;kView(true);};loadKTeam(kSelTeam,0);return;}var bs=kc.querySelectorAll('[data-kt]');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){kSelTeam=this.getAttribute('data-kt');kView(true);try{window.scrollTo(0,0);}catch(e){}};}
function loadKTeam(code,tries){var td=document.getElementById('ktd');if(!td)return;td.setAttribute('data-ab',code);var c=kTdC[code];if(c&&Date.now()-c.t<300000){td.innerHTML=renderTeamDetail(code,c.g);return;}td.innerHTML='<div class="status ld" style="margin-top:10px">Chargement des 10 derniers matchs...</div>';
jget('khl/team?ab='+encodeURIComponent(code)+'&t='+Date.now(),60000).then(function(d){var t=document.getElementById('ktd');if(!t||t.getAttribute('data-ab')!==code)return;if(!d||!d.ok)throw new Error('ko');kTdC[code]={t:Date.now(),g:d.games};t.innerHTML=renderTeamDetail(code,d.games);}).catch(function(){var t=document.getElementById('ktd');if(!t||t.getAttribute('data-ab')!==code)return;if(!tries){setTimeout(function(){loadKTeam(code,1);},4000);t.innerHTML='<div class="status" style="margin-top:10px">Serveur occupé, nouvel essai...</div>';return;}t.innerHTML='<div class="status" style="margin-top:10px">Matchs indisponibles pour le moment.</div>';});}
var KPOS={F:'Att',D:'Déf',G:'Gardien'},KPOSL={F:'Attaquant',D:'Défenseur',G:'Gardien'};
function kprow(p){return '<div class="prow plrow" data-kp="'+esc(p.id)+'"><img src="'+esc(p.ph)+'" loading="lazy" alt=""><div class="nm">'+esc(p.n)+' <span class="tm">'+(p.no!=null?'#'+esc(p.no)+' &middot; ':'')+KPOS[p.pos]+(kPlTeam?'':' &middot; '+esc(p.t))+'</span></div><div class="pmeta">'+(p.flag?'<img class="kflag" src="'+esc(p.flag)+'" alt="">':'')+(p.age?' '+esc(p.age)+' ans':'')+'</div></div>';}
function kJoueursHtml(){if(kSelPl)return '<button class="back" id="kbackpl">&#8592; '+(kBack&&kBack.v!=='joueurs'?'Retour':'Retour à la liste')+'</button><div id="kpd"></div>';return '<h2>Fiches joueurs KHL</h2><div class="search" style="margin-bottom:12px"><input id="kpq" placeholder="Nom d&#39;un joueur (ex : Kuzmin)" value="'+esc(kPlQ)+'" autocomplete="off"></div><div id="kplist"></div>';}
function wireKPl(){if(kSelPl){document.getElementById('kbackpl').onclick=function(){kSelPl=null;if(kBack&&kBack.v!=='joueurs'){var b=kBack;kBack=null;kvue=b.v;kKey=null;drawKhl(true);try{window.scrollTo(0,b.y);}catch(e){}}else{kBack=null;kView(true);}};loadKPlayer(kSelPl,0);return;}
var q=document.getElementById('kpq');if(q)q.oninput=function(){kPlQ=this.value;kDrawPl();};kDrawPl();if(!kPI)loadKPI();}
function loadKPI(){if(kPIload)return;kPIload=true;jget('khl/players.json?t='+Date.now(),60000).then(function(d){kPIload=false;if(d&&d.ok&&d.p){kPI=d.p;kDrawPl();}else throw new Error('ko');}).catch(function(){kPIload=false;var pl=document.getElementById('kplist');if(pl&&!kPI)pl.innerHTML='<div class="status">Liste des joueurs indisponible pour le moment.</div>';});}
function kLeaders(){function t(ti,li){if(!li||!li.length)return '';return '<div class="pbt">'+ti+'</div><div class="card" style="padding:2px 12px">'+li.slice(0,5).map(function(p,i){return '<div class="prow" data-pid="'+esc(p.id)+'"><div class="rk">'+(i+1)+'</div><img src="'+esc(p.photo)+'" loading="lazy" alt=""><div class="nm">'+esc(p.nom)+' <span class="tm">'+esc(p.eq)+'</span></div><div class="vl">'+p.val+'</div></div>';}).join('')+'</div>';}return '<h2>Meilleurs de la KHL</h2>'+t('Buteurs',K.but)+t('Passeurs',K.pas);}
function kDrawPl(){var pl=document.getElementById('kplist');if(!pl)return;if(!kPI){pl.innerHTML='<div class="status ld">Chargement des joueurs KHL...</div>';return;}var q=nrmK(kPlQ.trim());
if(q.length>=2){var r=kPI.filter(function(p){return nrmK(p.n).indexOf(q)>=0;}).sort(function(a,b){return (nrmK(a.n).indexOf(q)-nrmK(b.n).indexOf(q))||(a.n<b.n?-1:1);});pl.innerHTML=r.length?'<div class="plcount">'+r.length+' joueur'+(r.length>1?'s':'')+(r.length>50?' (50 premiers)':'')+'</div><div class="card" style="padding:2px 12px">'+r.slice(0,50).map(kprow).join('')+'</div>':'<div class="status">Aucun joueur KHL ne correspond.</div>';kWireRows(pl);return;}
if(kPlTeam){var t=K.eq[kPlTeam]||{nom:kPlTeam,logo:''},L=kPI.filter(function(p){return p.t===kPlTeam;}),h='<button class="back" id="kpltback">&#8592; Toutes les équipes</button><div class="card teamhead" style="padding:12px 14px"><div class="logo big"><img src="'+esc(t.logo)+'" alt=""></div><div><div class="thn">'+esc(t.nom)+'</div><div class="thf">'+L.length+' joueurs dans l&#39;effectif</div></div></div>';
[['F','Attaquants'],['D','Défenseurs'],['G','Gardiens']].forEach(function(gr){var M=L.filter(function(p){return p.pos===gr[0];}).sort(function(a,b){return (a.no||99)-(b.no||99);});if(M.length)h+='<h2>'+gr[1]+' ('+M.length+')</h2><div class="card" style="padding:2px 12px">'+M.map(kprow).join('')+'</div>';});
pl.innerHTML=h;document.getElementById('kpltback').onclick=function(){kPlTeam=null;kDrawPl();};kWireRows(pl);return;}
var cnt={};kPI.forEach(function(p){cnt[p.t]=(cnt[p.t]||0)+1;});var ks=Object.keys(cnt).sort(function(a,b){return ((K.eq[a]||{}).nom||a)<((K.eq[b]||{}).nom||b)?-1:1;});
pl.innerHTML=kLeaders()+'<div class="plcount" style="margin-top:14px">'+kPI.length+' joueurs dans les effectifs KHL &middot; choisis une équipe ou tape un nom</div><div class="grid">'+ks.map(function(k){var t=K.eq[k]||{nom:k,logo:''};return '<button class="tbtn" data-kpt="'+k+'"><img src="'+esc(t.logo)+'" alt=""><span class="n">'+esc(t.nom)+'</span><span class="r">'+cnt[k]+' joueurs</span></button>';}).join('')+'</div>';
var bs=pl.querySelectorAll('[data-kpt]');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){kPlTeam=this.getAttribute('data-kpt');kDrawPl();try{window.scrollTo(0,0);}catch(e){}};kWireRows(pl);}
function kWireRows(c){var rs=c.querySelectorAll('[data-kp]');for(var i=0;i<rs.length;i++)rs[i].onclick=function(){kSelPl=this.getAttribute('data-kp');kBack=null;kView(true);try{window.scrollTo(0,0);}catch(e){}};}
function nrmK(s){return nrm(String(s||''));}
var KST={gp:'Matchs joués',g:'Buts',a:'Passes décisives',pts:'Points',pm:'+/-',pim:'Minutes de pénalité',pim_avg:'Pénalités par match (min)',toi_avg:'Temps de glace par match (min)',sft_avg:'Présences par match',fow:'Mises au jeu gagnées',sds:'Tirs au but décisifs',top_speed:'Vitesse max (km/h)',time_on_ice:'Temps de glace total (h)',distance_travelled:'Distance parcourue (km)',w:'Victoires',l:'Défaites',ga:'Buts encaissés',sv:'Arrêts',so:'Blanchissages',sop:'Tirs au but joués',gf:'Buts',pima:'Pénalités provoquées (min)',sv_pct:'% d&#39;arrêts',gaa:'Moyenne de buts encaissés',shots:'Tirs'};
function kfmt(v){if(v==null||v==='')return '–';var f=parseFloat(v);if(isNaN(f))return esc(v);return Math.round(f)===f?String(f):f.toFixed(f<1?3:1);}
function kSt(p,id){for(var i=0;i<(p.stats||[]).length;i++)if(p.stats[i].id===id)return p.stats[i].v;return null;}
function loadKPlayer(id,tries){var pd=document.getElementById('kpd');if(!pd)return;pd.setAttribute('data-id',id);var c=kPdC[id];if(c&&Date.now()-c.t<600000){pd.innerHTML=kRenderPlayer(c.p);return;}pd.innerHTML='<div class="status ld">Chargement de la fiche...</div>';
jget('khl/player?id='+encodeURIComponent(id)+'&t='+Date.now(),60000).then(function(d){var t=document.getElementById('kpd');if(!t||t.getAttribute('data-id')!==String(id))return;if(!d||!d.ok||!d.p)throw new Error('ko');kPdC[id]={t:Date.now(),p:d.p};t.innerHTML=kRenderPlayer(d.p);}).catch(function(){var t=document.getElementById('kpd');if(!t||t.getAttribute('data-id')!==String(id))return;if(!tries){setTimeout(function(){loadKPlayer(id,1);},4000);t.innerHTML='<div class="status">Serveur occupé, nouvel essai...</div>';return;}t.innerHTML='<div class="status">Fiche indisponible pour le moment.</div>';});}
function kRenderPlayer(p){var G=p.pos==='G',L=p.games||[];var bd=p.bd?new Date((+p.bd>1e12?+p.bd:+p.bd*1000)):null;
var h='';
var inf=[['Âge',p.age?esc(p.age)+' ans':'–'],['Né le',bd&&!isNaN(bd)?('0'+bd.getUTCDate()).slice(-2)+'/'+('0'+(bd.getUTCMonth()+1)).slice(-2)+'/'+bd.getUTCFullYear():'–'],['Taille',p.cm?esc(p.cm)+' cm':'–'],['Poids',p.kg?esc(p.kg)+' kg':'–'],['Pays',(p.flag?'<img class="kflag" src="'+esc(p.flag)+'" alt=""> ':'')+esc(p.c||'–')],[G?'Attrape':'Tire',p.stick==='l'?'de la gauche':(p.stick==='r'?'de la droite':'–')],['Saisons en KHL',p.nk!=null?esc(p.nk):'–'],['Club actuel',esc(p.teamn||p.t)]];
var ksv=kSt(p,'sv_pct');if(ksv==null&&kSt(p,'sv')!=null&&kSt(p,'ga')!=null){var ka=+kSt(p,'sv'),kb=+kSt(p,'ga');if(ka+kb>0)ksv=ka/(ka+kb);}
var ksl=G?[['MJ',kfmt(kSt(p,'gp'))],['V',kfmt(kSt(p,'w'))],['% arr.',ksv!=null?svf(ksv):'–'],['Moy.',kfmt(kSt(p,'gaa'))],['BL',kfmt(kSt(p,'so'))]]:[['MJ',kfmt(kSt(p,'gp'))],['B',kfmt(kSt(p,'g'))],['A',kfmt(kSt(p,'a'))],['PTS',kfmt(kSt(p,'pts'))],['+/-',kSt(p,'pm')!=null?pmf(kSt(p,'pm')):'–']];
var kfact='';if(L.length){if(G){var kw=L.filter(function(x){return x.res==='V';}).length;kfact='Son équipe a gagné <b>'+kw+' de ses '+L.length+'</b> derniers matchs avec lui';}else{var kbg=L.reduce(function(m,x){return (+x.p||0)>(+m.p||0)?x:m;},L[0]);if(+kbg.p>0)kfact='Meilleur match récent : <b>'+kbg.p+' point'+(kbg.p>1?'s':'')+'</b> contre '+esc(kbg.o)+' le '+fdate(kbg.d);}}
h+=vcardHtml({lg:'KHL',no:p.no,ph:p.ph,name:p.n,team:p.teamn||p.t,logo:p.teamlogo,pos:KPOSL[p.pos],line:[p.age?esc(p.age)+' ans':'',p.cm?esc(p.cm)+' cm':'',(p.flag?'<img class="kflag" src="'+esc(p.flag)+'" alt=""> ':'')+esc(p.c||'')].filter(function(x){return x;}).join(' &middot; '),infos:inf,stats:(p.stats||[]).length?ksl:null,season:(K&&K.saison)||'Cette saison',fact:kfact,cover:true});
var sv=kSt(p,'sv_pct');if(sv==null&&kSt(p,'sv')!=null&&kSt(p,'ga')!=null){var a=+kSt(p,'sv'),b=+kSt(p,'ga');if(a+b>0)sv=a/(a+b);}
var tl=G?[['Matchs',kSt(p,'gp')],['Victoires',kSt(p,'w')],['% arrêts',sv!=null?svf(sv):null],['Moyenne',kSt(p,'gaa')],['Blanchiss.',kSt(p,'so')]]:[['Matchs',kSt(p,'gp')],['Buts',kSt(p,'g')],['Passes',kSt(p,'a')],['Points',kSt(p,'pts')],['+/-',kSt(p,'pm')!=null?pmf(kSt(p,'pm')):null]];
h+='<h2>Cette saison</h2><div class="tiles">'+tl.map(function(x){return '<div class="tile"><div class="tv">'+(x[1]==null?'–':(typeof x[1]==='string'?x[1]:kfmt(x[1])))+'</div><div class="tl">'+x[0]+'</div></div>';}).join('')+'</div>';
h+='<h2>'+(L.length?L.length+' derniers matchs':'Derniers matchs')+'</h2>';
if(!L.length)h+='<div class="status">Pas de match récent trouvé pour ce joueur.</div>';
else if(G){h+='<table class="gl10"><tr><th class="l">Date</th><th>Adv.</th><th>Rés.</th><th>Score</th><th>TdG</th></tr>'+L.map(function(x){return '<tr><td class="l">'+fdate(x.d)+'</td><td>'+(x.h?'':'@')+esc(x.o)+'</td><td'+(x.res==='V'?' class="hl"':'')+'>'+x.res+(x.fin?' <span class="tm">'+(x.fin==='SO'?'TB':'prol.')+'</span>':'')+'</td><td>'+esc(x.sc)+'</td><td>'+esc(x.toi||'–')+'</td></tr>';}).join('')+'</table>';}
else{var tg=0,ta=0,ts=0;L.forEach(function(x){tg+=x.g;ta+=x.a;ts+=(+x.s||0);});h+='<div class="sumline">Sur ces '+L.length+' matchs : <b>'+tg+' but'+(tg>1?'s':'')+'</b>, '+ta+' passe'+(ta>1?'s':'')+', <b>'+(tg+ta)+' point'+(tg+ta>1?'s':'')+'</b></div><table class="gl10"><tr><th class="l">Date</th><th>Adv.</th><th>Rés.</th><th>B</th><th>A</th><th>Pts</th><th>Tirs</th><th>TdG</th></tr>'+L.map(function(x){return '<tr><td class="l">'+fdate(x.d)+'</td><td>'+(x.h?'':'@')+esc(x.o)+'</td><td>'+x.res+'</td><td'+(x.g>0?' class="hl"':'')+'>'+x.g+'</td><td'+(x.a>0?' class="hl"':'')+'>'+x.a+'</td><td'+(x.p>0?' class="hl"':'')+'>'+x.p+'</td><td>'+(x.s!=null?kfmt(x.s):'–')+'</td><td>'+esc(x.toi||'–')+'</td></tr>';}).join('')+'<tr class="tot"><td class="l">Total</td><td></td><td></td><td>'+tg+'</td><td>'+ta+'</td><td>'+(tg+ta)+'</td><td>'+(ts||'–')+'</td><td></td></tr></table>';}
if(L.length)h+='<div class="small">@ = à l&#39;extérieur &middot; Rés. = résultat de son équipe &middot; TdG = temps de glace &middot; seulement les matchs qu&#39;il a joués parmi les 10 derniers de son équipe.</div>';
if((p.stats||[]).length)h+='<h2>Toutes ses stats de la saison</h2><table class="gl10">'+p.stats.map(function(s){return '<tr><td class="l w">'+(KST[s.id]||esc(s.t||s.id))+'</td><td class="hl">'+kfmt(s.v)+'</td></tr>';}).join('')+'</table>';
if((p.clubs||[]).length)h+='<h2>Clubs en KHL</h2><div class="card" style="padding:2px 12px">'+p.clubs.map(function(c){return '<div class="prow" style="cursor:default"><img src="'+esc(c.img)+'" alt="" style="border-radius:8px;background:#fff"><div class="nm">'+esc(c.n)+' <span class="tm">'+esc(c.ville)+'</span><div class="tm" style="white-space:normal">'+esc(String(c.s||'').split(',').join(', '))+'</div></div></div>';}).join('')+'</div>';
return h;}
document.getElementById('khlv').addEventListener('click',function(e){var el=e.target;while(el&&el!==this&&!(el.getAttribute&&(el.getAttribute('data-tog')||el.getAttribute('data-pid'))))el=el.parentNode;if(!el||el===this)return;
if(el.getAttribute('data-tog')){var k=el.getAttribute('data-tog'),bx=document.getElementById('pb_'+k);if(!bx)return;var op=bx.style.display==='none';bx.style.display=op?'block':'none';if(op)openBox[k]=1;else delete openBox[k];el.innerHTML=pbLabel(op);return;}
var pid=el.getAttribute('data-pid');if(!pid)return;kBack={v:kvue,y:window.pageYOffset||0};kSelPl=pid;kvue='joueurs';kKey=null;drawKhl(true);try{window.scrollTo(0,0);}catch(err){}});
function kts(v){if(v==null||v==='')return '';var n=+v;if(isNaN(n))return esc(v);var d=new Date(n>1e12?n:n*1000);return ['dim.','lun.','mar.','mer.','jeu.','ven.','sam.'][d.getDay()]+' '+('0'+d.getDate()).slice(-2)+'/'+('0'+(d.getMonth()+1)).slice(-2)+' &middot; '+('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2);}
function loadKdiag(force){if(kdLoading)return;kdLoading=true;drawKdiag();jget('khl/diag.json?t='+Date.now()+(force?'&force=1':''),110000).then(function(d){kdLoading=false;KD=d;drawKdiag();}).catch(function(){kdLoading=false;KD={err:1};drawKdiag();});}
function drawKdiag(){var c=document.getElementById('kc');if(!c)return;
var h='<div class="card"><div class="pzt" style="font-family:Oswald,sans-serif;font-size:21px;font-weight:700">Test de connexion KHL</div><div class="small" style="margin-top:2px">Vérifie que ton serveur reçoit bien les données de l&#39;application mobile de la KHL, et prépare un rapport à envoyer à Claude en cas de problème.</div>';
if(kdLoading){c.innerHTML=h+'<div class="status ld" style="margin-top:12px">Test en cours... (jusqu&#39;à 1 minute)</div></div>';return;}
if(!KD){c.innerHTML=h+'<button class="kbtn" id="krun">Lancer le test</button></div>';document.getElementById('krun').onclick=function(){loadKdiag(false);};return;}
if(KD.err||!KD.rep){c.innerHTML=h+'<div class="pzmsg" style="margin-top:12px">Ton serveur n&#39;a pas répondu au test. Réessaie dans un instant.</div><button class="kbtn" id="krun">Relancer</button></div>';document.getElementById('krun').onclick=function(){loadKdiag(true);};return;}
var R=KD.rep,allok=R.ok===R.total&&R.total>0;
h+=(allok?'<div class="pzok" style="margin-top:12px">&#9989; <b>Connexion KHL réussie</b> : '+R.ok+'/'+R.total+' étapes OK.</div>':'<div class="pzmsg" style="margin-top:12px">&#9888;&#65039; '+R.ok+'/'+R.total+' étapes OK. Envoie le rapport à Claude.</div>')+'<button class="kbtn" id="kcopy">&#128203; Copier le rapport pour Claude</button><button class="kbtn alt" id="kre">&#8635; Relancer le test</button><textarea id="khltxt" readonly></textarea></div>';
h+='<div class="card" style="padding:4px 14px">'+R.etapes.map(function(x){return '<div class="kstep"><div>'+(x.ok?'&#9989;':'&#10060;')+' '+esc(x.nom)+(x.n!=null?' <span>('+x.n+')</span>':'')+(x.erreur?'<div class="small" style="margin-top:2px">'+esc(x.erreur)+'</div>':'')+'</div><span>'+(x.http!=null?'HTTP '+x.http+' &middot; ':'')+(x.ms!=null?x.ms+' ms':'')+'</span></div>';}).join('')+'</div>';
c.innerHTML=h;document.getElementById('kre').onclick=function(){loadKdiag(true);};
document.getElementById('kcopy').onclick=function(){var b=this,t=KD.text||'',ta=document.getElementById('khltxt');function ok(){b.innerHTML='&#9989; Copié ! Colle-le dans la conversation avec Claude';}function manual(){ta.style.display='block';ta.value=t;try{ta.focus();ta.select();if(document.execCommand('copy')){ok();return;}}catch(e){}b.textContent='Copie le texte ci-dessous (appui long, Tout sélectionner, Copier)';}try{if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,manual);return;}}catch(e){}manual();};}
function vcardHtml(o){var st=(o.stats||[]).map(function(x){return '<div><b>'+x[1]+'</b><span>'+x[0]+'</span></div>';}).join('');
return '<div class="vcard" role="button" tabindex="0" aria-label="Carte de '+esc(o.name)+' : touche pour la retourner"><div class="vc-inner">'
+'<div class="vc-face vc-front"><div class="vc-frame"><div class="vc-top"><span class="vc-lg">'+o.lg+'</span><span class="vc-no">'+(o.no!=null?'#'+esc(o.no):'')+'</span></div>'
+'<div class="vc-photo'+(o.cover?' cover':'')+'"><img src="'+esc(o.ph)+'" alt=""><span class="vc-shine"></span></div>'
+'<div class="vc-ribbon">'+esc(o.name)+'</div><div class="vc-team">'+(o.logo?'<img src="'+esc(o.logo)+'" alt="">':'')+'<span>'+esc(o.team)+'</span><em>'+esc(o.pos)+'</em></div>'
+(o.line?'<div class="vc-line">'+o.line+'</div>':'')+'<div class="vc-hint">&#8635; Touche la carte pour la retourner</div></div></div>'
+'<div class="vc-face vc-back"><div class="vc-frame"><div class="vc-btitle"><span>'+esc(o.name)+'</span><em>'+o.lg+(o.no!=null?' &middot; #'+esc(o.no):'')+'</em></div>'
+'<div class="vc-binfo">'+(o.infos||[]).map(function(x){return '<div><span>'+x[0]+'</span><b>'+x[1]+'</b></div>';}).join('')+'</div>'
+(st?'<div class="vc-bstat"><div class="vc-bst">'+esc(o.season||'Cette saison')+'</div><div class="vc-bgrid">'+st+'</div></div>':'')
+(o.fact?'<div class="vc-fact">&#9733; '+o.fact+'</div>':'')+'<div class="vc-hint">&#8635; Touche pour revenir au recto</div></div></div></div></div>';}
document.addEventListener('click',function(e){var c=e.target&&e.target.closest?e.target.closest('.vcard'):null;if(c)c.classList.toggle('flip');});
document.addEventListener('keydown',function(e){var t=e.target;if((e.key==='Enter'||e.key===' ')&&t&&t.classList&&t.classList.contains('vcard')){e.preventDefault();t.classList.toggle('flip');}});
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest||t.closest('[data-pid]'))return;var c=t.closest('.bcard');if(c)bflip(c);});
document.addEventListener('keydown',function(e){var t=e.target;if((e.key==='Enter'||e.key===' ')&&t&&t.classList&&t.classList.contains('bcard')){e.preventDefault();bflip(t);}});
var ME=null,meLoaded=false,meLoading=false,pzView='parier',PZ=null,pzMsg='',pzMsgOk=false,authMode='login',pzKey=null,pzOpen={},pzBusy=false;
function api(path,body){return new Promise(function(ok,ko){var ctl=null;try{ctl=new AbortController();}catch(e){}var to=setTimeout(function(){try{if(ctl)ctl.abort();}catch(e){}ko(new Error('timeout'));},45000);var o={credentials:'same-origin',headers:{}};if(ctl)o.signal=ctl.signal;if(body!==undefined){o.method='POST';o.headers['Content-Type']='application/json';o.body=JSON.stringify(body);}fetch(path,o).then(function(r){clearTimeout(to);return r.json();}).then(ok,ko).catch(function(e){clearTimeout(to);ko(e);});});}
function accBtn(){var b=document.getElementById('accb');if(b){b.className='accb'+(ME?' on':'');b.title=ME?ME.name:'Connexion';}}
function loadMe(){if(meLoading)return;meLoading=true;api('api/me').then(function(d){meLoading=false;meLoaded=true;if(d&&d.ok){ME=d.user||null;}else{ME=null;pzMsg=(d&&d.err)||'Serveur indisponible.';}accBtn();if(vue==='paris')drawParis();}).catch(function(){meLoading=false;meLoaded=true;ME=null;pzMsg='Serveur injoignable pour le moment.';if(vue==='paris')drawParis();});}
function rParis(){return '<div id="pz"></div>';}
function wireParis(){drawParis();if(!meLoaded)loadMe();}
function say2(m,ok){pzMsg=m||'';pzMsgOk=!!ok;var z=document.getElementById('pzm');if(!z)return;z.innerHTML=pzMsg?'<div class="'+(pzMsgOk?'pzok':'pzmsg')+'">'+esc(pzMsg)+'</div>':'';if(pzMsg){var mm=pzMsg;setTimeout(function(){if(pzMsg===mm)say2('');},6000);}}
function rankTxt(r){return r?(r+(r===1?'er':'e')):'';}
function drawParis(){var c=document.getElementById('pz');if(!c)return;
if(!meLoaded){c.innerHTML='<div class="status">Chargement...</div>';return;}
if(!ME){c.innerHTML=authHtml();wireAuth();return;}
var tabs=[['parier','Parier'],['mes','Mes paris'],['board','Classement']];if(ME.admin)tabs.push(['admin','Admin']);
c.innerHTML='<div class="accbar"><div class="accn">&#128100; '+esc(ME.name)+'<span>'+ME.pts+' pts'+(ME.rank?' &middot; '+rankTxt(ME.rank)+' sur '+ME.nb:'')+'</span></div><div class="acca"><button class="lnk" id="pwb">Mot de passe</button><button class="lnk" id="lob">Déconnexion</button></div></div><div class="seg">'+tabs.map(function(t){return '<button data-pv="'+t[0]+'"'+(pzView===t[0]?' class="on"':'')+'>'+t[1]+'</button>';}).join('')+'</div><div id="pzm"></div><div id="pzc"></div>';
var sb=c.querySelectorAll('[data-pv]');for(var i=0;i<sb.length;i++)sb[i].onclick=function(){pzView=this.getAttribute('data-pv');drawParis();};
document.getElementById('lob').onclick=function(){api('api/logout',{}).then(function(){ME=null;PZ=null;pzView='parier';authMode='login';pzMsg='';accBtn();drawParis();}).catch(function(){say2('Déconnexion impossible pour le moment.');});};
document.getElementById('pwb').onclick=function(){pzView='pw';drawParis();};
say2(pzMsg,pzMsgOk);
if(pzView==='parier')loadParier();else if(pzView==='mes')loadMes();else if(pzView==='board')loadBoard();else if(pzView==='admin'&&ME.admin)loadAdmin();else if(pzView==='pw')pwForm();else{pzView='parier';loadParier();}}
function authHtml(){var su=authMode==='signup';return '<div class="card"><div class="pzt">&#127919; Le jeu des pronos</div><div class="small" style="margin:0 0 12px">Parie <b>sans argent</b> avec tes amis sur les matchs <b>NHL</b> : choisis jusqu&#39;à <b>3 buteurs</b> par soirée et le <b>vainqueur</b> des matchs. Plus ton pari est improbable, plus il rapporte de points. Un classement compare tout le monde.</div><div class="seg"><button data-am="login"'+(su?'':' class="on"')+'>Se connecter</button><button data-am="signup"'+(su?' class="on"':'')+'>Créer un compte</button></div><form class="authf" id="authf" autocomplete="on"><input id="au" name="username" placeholder="Pseudo" autocomplete="username" maxlength="20" autocapitalize="off" spellcheck="false"><input id="ap" name="password" type="password" placeholder="Mot de passe'+(su?' (8 caractères minimum)':'')+'" autocomplete="'+(su?'new-password':'current-password')+'" maxlength="72">'+(su?'<input id="ap2" type="password" placeholder="Confirme le mot de passe" autocomplete="new-password" maxlength="72">':'')+'<button class="ask" type="submit">'+(su?'Créer mon compte':'Se connecter')+'</button><div class="aerr" id="aerr">'+esc(pzMsg)+'</div></form><div class="small" style="margin-top:10px">'+(su?'Pas d&#39;e-mail demandé. ':'')+'Ton pseudo et ton activité sur le jeu (connexions, type d&#39;appareil, paris) sont visibles par l&#39;administrateur du site. Mot de passe oublié ? Demande-lui de t&#39;en créer un nouveau.</div></div>';}
function wireAuth(){var bs=document.querySelectorAll('[data-am]');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){authMode=this.getAttribute('data-am');pzMsg='';drawParis();};
document.getElementById('authf').onsubmit=function(e){e.preventDefault();if(pzBusy)return;var u=document.getElementById('au').value.trim(),p=document.getElementById('ap').value,er=document.getElementById('aerr'),su=authMode==='signup';
if(su){var p2=document.getElementById('ap2').value;if(p!==p2){er.textContent='Les deux mots de passe ne sont pas identiques.';return;}if(p.length<8){er.textContent='Mot de passe : au moins 8 caractères.';return;}}
if(!u||!p){er.textContent='Remplis le pseudo et le mot de passe.';return;}
pzBusy=true;er.textContent=su?'Création du compte...':'Connexion...';
api(su?'api/signup':'api/login',{u:u,p:p}).then(function(d){pzBusy=false;if(d&&d.ok){ME=d.user;pzMsg='';PZ=null;pzView='parier';authMode='login';accBtn();drawParis();if(su)say2('Compte créé, bienvenue '+ME.name+' !',true);}else{er.textContent=(d&&d.err)||'Erreur.';}}).catch(function(){pzBusy=false;er.textContent='Serveur injoignable, réessaie dans un instant.';});};}
function stBadge(m){if(!m||m.st==='attente')return '';if(m.st==='gagne')return '<span class="stb ok">+'+m.pts+' pts</span>';if(m.st==='rembourse')return '<span class="stb rb">Remboursé</span>';return '<span class="stb ko">Perdu</span>';}
function findPl(D,gid,pid){for(var i=0;i<D.games.length;i++){if(D.games[i].id===gid){var L=D.games[i].pl||[];for(var j=0;j<L.length;j++)if(L[j].id===pid)return L[j];}}return null;}
function loadParier(night){var c=document.getElementById('pzc');if(!c)return;if(PZ&&PZ.data&&(!night||PZ.data.night===night))drawParier();else c.innerHTML='<div class="status">Chargement des cotes...<br><span style="font-size:11px">(quelques secondes la première fois)</span></div>';
api('api/paris'+(night?'?night='+encodeURIComponent(night):(PZ&&PZ.data?'?night='+encodeURIComponent(PZ.data.night):''))).then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'Erreur');PZ=d;if(d.user)ME=d.user;if(vue==='paris'&&pzView==='parier')drawParier();}).catch(function(e){var c2=document.getElementById('pzc');if(c2&&!PZ)c2.innerHTML='<div class="status">'+esc(e.message==='timeout'?'Le serveur met trop de temps à répondre.':e.message)+'</div>';else say2(e.message);});}
function pzGame(g,mine,tr){var lock=!g.open,tw=(tr['vainqueur|'+g.id+'|'+g.ext]||0)+(tr['vainqueur|'+g.id+'|'+g.dom]||0);
var h='<div class="card pzg"><div class="pzh"><b>'+g.ext+' @ '+g.dom+'</b><span>'+(g.jour?g.jour+' &middot; ':'')+g.heure+(lock?' &middot; &#128274; paris fermés':'')+'</span></div><div class="pzl">Vainqueur du match</div><div class="wins">';
g.win.forEach(function(w){var k='vainqueur|'+g.id+'|'+w.sel,m=mine[k],n=tr[k]||0,te=S.eq[w.sel];h+='<button class="wbtn'+(m?' on':'')+'" data-pk="vainqueur" data-g="'+g.id+'" data-s="'+w.sel+'"'+(lock?' disabled':'')+'><span class="wt">'+(te&&te.logo?'<img src="'+te.logo+'" alt="">':'')+esc(te?te.nom:w.sel)+'</span><span class="cote">&times;'+Number(w.c).toFixed(2)+'</span><span class="wp">'+w.p+'% selon l&#39;IA'+(tw?'<br>'+Math.round(100*n/tw)+'% des parieurs':'')+'</span>'+(m?stBadge(m):'')+'</button>';});
h+='</div>';var myb=(g.pl||[]).filter(function(p){return mine['buteur|'+g.id+'|'+p.id];}).length,op=!!pzOpen[g.id];
h+='<button class="pbtn" data-po="'+g.id+'"><b>'+(op?'&#9662;':'&#9656;')+' Buteurs'+(myb?' ('+myb+' choisi'+(myb>1?'s':'')+')':'')+'</b><span>une cote par joueur</span></button>';
if(op){h+='<table class="gl10 ptab"><tr><th class="l">Joueur</th><th>But<sup class="m">*</sup></th><th>Cote</th><th></th></tr>';(g.pl||[]).forEach(function(p){var k='buteur|'+g.id+'|'+p.id,m=mine[k],n=tr[k]||0;h+='<tr><td class="l w">'+esc(p.n)+' <span class="tm">'+p.t+(n?' &middot; &#128293; '+n:'')+'</span></td><td>'+p.b+'%</td><td class="hl">&times;'+Number(p.c).toFixed(2)+'</td><td>'+(m&&m.st!=='attente'?stBadge(m):'<button class="addb'+(m?' on':'')+'" data-pk="buteur" data-g="'+g.id+'" data-s="'+p.id+'"'+(lock?' disabled':'')+' aria-label="'+(m?'Retirer':'Choisir')+' '+esc(p.n)+'">'+(m?'&#10003;':'+')+'</button>')+'</td></tr>';});h+='</table>';}
return h+'</div>';}
function drawParier(){var c=document.getElementById('pzc');if(!c||!PZ)return;var D=PZ.data;if(!D||!PZ.nights||!PZ.nights.length){c.innerHTML='<div class="status">Aucun match ouvert aux paris pour le moment.</div>';return;}
var mine={},tr={};(D.mine||[]).forEach(function(m){mine[m.k+'|'+m.g+'|'+m.s]=m;});(D.trend||[]).forEach(function(t){tr[t.k+'|'+t.g+'|'+t.s]=t.n;});
var h='<div class="daychips">'+PZ.nights.map(function(n){return '<button class="dchip'+(n.night===D.night?' on':'')+'" data-nt="'+n.night+'">'+(n.night===S.night?'Ce soir':dlabel(n.night))+'<span>'+n.n+' match'+(n.n>1?'s':'')+'</span></button>';}).join('')+'</div>';
var bs=(D.mine||[]).filter(function(m){return m.k==='buteur';}),gain=0;bs.forEach(function(m){gain+=Math.round(10*m.c);});
h+='<div class="card coupon"><div class="pbt">Ton coupon buteurs : '+bs.length+'/3</div>';
if(!bs.length)h+='<div class="small" style="margin-top:0">Ouvre « Buteurs » sous un match et touche + pour choisir jusqu&#39;à 3 joueurs qui vont marquer.</div>';
else{h+=bs.map(function(m){var p=findPl(D,m.g,m.s);return '<div class="cprow"><span>'+esc(p?p.n:'Joueur')+' <span class="tm">'+(p?p.t:'')+'</span></span><span class="cpr"><span class="cote">&times;'+Number(m.c).toFixed(2)+'</span>'+stBadge(m)+'</span></div>';}).join('');h+='<div class="small">Gain possible : <b>'+gain+' pts</b>'+(bs.length===3?', et <b>'+(gain*2)+' pts</b> si les 3 marquent (carton plein).':'.')+'</div>';}
h+='</div>';
var top=(D.trend||[]).filter(function(t){return t.k==='buteur';}).sort(function(a,b){return b.n-a.n;}).slice(0,4);
h+='<div class="plcount">'+D.bettors+' parieur'+(D.bettors>1?'s':'')+' sur cette soirée'+(top.length?' &middot; les plus joués : '+top.map(function(t){var p=findPl(D,t.g,t.s);return esc(p?p.n:'?')+' ('+t.n+')';}).join(', '):'')+'</div>';
if(!D.games.length)h+='<div class="status">Aucun match ce soir-là.</div>';D.games.forEach(function(g){h+=pzGame(g,mine,tr);});
h+='<div class="small" style="margin-top:12px">Règles : points gagnés = 10 &times; la cote. Les paris ferment au début de chaque match. Joueur absent du match = pari remboursé. Les tirs au but ne comptent pas comme des buts. Aucun argent en jeu.</div>';
c.innerHTML=h;}
function pzClick(e){var el=e.target;while(el&&el.id!=='pzc'&&!(el.getAttribute&&(el.getAttribute('data-nt')||el.getAttribute('data-pk')||el.getAttribute('data-po'))))el=el.parentNode;if(!el||el.id==='pzc')return;
if(el.getAttribute('data-nt')){loadParier(el.getAttribute('data-nt'));return;}
if(el.getAttribute('data-po')){var gi=el.getAttribute('data-po');if(pzOpen[gi])delete pzOpen[gi];else pzOpen[gi]=1;drawParier();return;}
if(el.disabled||pzBusy)return;var add=!el.classList.contains('on');pzBusy=true;el.style.opacity='.5';
api('api/pick',{k:el.getAttribute('data-pk'),g:+el.getAttribute('data-g'),s:el.getAttribute('data-s'),add:add}).then(function(d){pzBusy=false;if(d&&d.ok){PZ.data=d.data;if(d.user)ME=d.user;drawParier();}else{el.style.opacity='';say2((d&&d.err)||'Erreur.');}}).catch(function(){pzBusy=false;el.style.opacity='';say2('Serveur injoignable, pari non enregistré.');});}
function ago(ts){if(!ts)return 'jamais';var s=Math.floor(Date.now()/1000)-ts;if(s<90)return 'à l&#39;instant';if(s<3600)return 'il y a '+Math.round(s/60)+' min';if(s<86400)return 'il y a '+Math.round(s/3600)+' h';return 'il y a '+Math.round(s/86400)+' j';}
function dts(ts){if(!ts)return '–';var d=new Date(ts*1000);return ('0'+d.getDate()).slice(-2)+'/'+('0'+(d.getMonth()+1)).slice(-2)+'/'+d.getFullYear();}
function loadMes(){var c=document.getElementById('pzc');c.innerHTML='<div class="status">Chargement...</div>';api('api/mes').then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'Erreur');if(d.user)ME=d.user;var c2=document.getElementById('pzc');if(!c2||pzView!=='mes')return;if(!d.nights.length){c2.innerHTML='<div class="status">Tu n&#39;as encore rien parié. Va dans « Parier » !</div>';return;}
var w=0,t=0;d.nights.forEach(function(n){n.picks.forEach(function(p){if(p.k!=='bonus'&&(p.st==='gagne'||p.st==='perdu')){t++;if(p.st==='gagne')w++;}});});
var h='<div class="plcount">'+ME.pts+' points au total &middot; '+w+' pari'+(w>1?'s':'')+' gagné'+(w>1?'s':'')+' sur '+t+' terminé'+(t>1?'s':'')+'</div>';
d.nights.forEach(function(n){h+='<div class="card"><div class="pzh"><b>'+(n.night===S.night?'Ce soir':dlabel(n.night))+'</b><span>'+n.pts+' pts</span></div>';n.picks.forEach(function(p){var ic=p.k==='buteur'?'&#127954;':(p.k==='vainqueur'?'&#127942;':'&#11088;');var what=p.k==='buteur'?esc(p.l)+' marque <span class="tm">('+p.t+' contre '+p.o+')</span>':(p.k==='vainqueur'?esc(p.l)+' gagne <span class="tm">(contre '+p.o+')</span>':esc(p.l));h+='<div class="cprow"><span>'+ic+' '+what+'</span><span class="cpr">'+(p.k!=='bonus'?'<span class="cote">&times;'+Number(p.c).toFixed(2)+'</span>':'')+(p.st==='attente'?'<span class="stb rb">En attente</span>':stBadge(p))+'</span></div>';});h+='</div>';});
c2.innerHTML=h;}).catch(function(e){var c3=document.getElementById('pzc');if(c3)c3.innerHTML='<div class="status">'+esc(e.message)+'</div>';});}
function loadBoard(){var c=document.getElementById('pzc');c.innerHTML='<div class="status">Chargement...</div>';api('api/board').then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'Erreur');var c2=document.getElementById('pzc');if(!c2||pzView!=='board')return;
var h='<table class="gl10"><tr><th>#</th><th class="l">Joueur</th><th>Points</th><th>Réussis</th><th>En cours</th></tr>';d.rows.forEach(function(r){h+='<tr'+(r.me?' class="tot"':'')+'><td>'+r.rank+'</td><td class="l w">'+esc(r.n)+(r.me?' (toi)':'')+'</td><td class="hl">'+r.pts+'</td><td>'+r.w+'/'+r.t+'</td><td>'+r.att+'</td></tr>';});
c2.innerHTML=h+'</table><div class="small">Réussis = paris gagnés sur les paris terminés. Le classement se met à jour quand les matchs sont finis.</div>';}).catch(function(e){var c3=document.getElementById('pzc');if(c3)c3.innerHTML='<div class="status">'+esc(e.message)+'</div>';});}
function loadAdmin(){var c=document.getElementById('pzc');c.innerHTML='<div class="status">Chargement...</div>';api('api/admin').then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'Accès réservé à l&#39;administrateur.');var c2=document.getElementById('pzc');if(!c2||pzView!=='admin')return;
var h=d.storage.persistent?'<div class="pzok">&#9989; Base de données '+(d.storage.kind==='postgres'?'PostgreSQL':'fichier')+' : les comptes et les paris sont conservés.</div>':'<div class="pzmsg">&#9888;&#65039; <b>Stockage temporaire</b> : les comptes et les paris sont effacés à chaque redémarrage du serveur (Render l&#39;endort après 15 min sans visite). Ajoute une base de données (DATABASE_URL) avant d&#39;inviter tes amis.</div>';
if(d.robot)h+='<div class="'+(d.robot.ok?'pzok':'pzmsg')+'">&#129302; '+esc(d.robot.txt)+' <a href="robot" style="color:inherit;font-weight:700">Voir</a></div>';h+='<div class="tiles" style="grid-template-columns:repeat(3,1fr);margin-bottom:12px"><div class="tile"><div class="tv">'+d.users.length+'</div><div class="tl">Comptes</div></div><div class="tile"><div class="tv">'+d.online+'</div><div class="tl">En ligne</div></div><div class="tile"><div class="tv">'+d.visits.today+'</div><div class="tl">Pages vues auj.</div></div></div><div class="plcount">'+d.visits.week+' pages vues sur les 7 derniers jours (tous visiteurs, connectés ou non)</div>';
d.users.forEach(function(u){h+='<div class="card urow"><div class="pzh"><b>'+(u.on?'<span class="dot ok"></span>':'')+esc(u.n)+(u.me?' (toi)':'')+'</b><span>'+u.pts+' pts &middot; '+u.np+' pari'+(u.np>1?'s':'')+'</span></div><div class="infos" style="margin-top:6px;padding-top:8px"><div><div class="k">Inscrit le</div><div class="v">'+dts(u.cr)+'</div></div><div><div class="k">Dernière connexion</div><div class="v">'+ago(u.ll)+'</div></div><div><div class="k">Vu pour la dernière fois</div><div class="v">'+(u.on?'en ligne':ago(u.ls))+'</div></div><div><div class="k">Connexions</div><div class="v">'+u.lg+'</div></div><div><div class="k">Appareil</div><div class="v">'+esc(u.dev||'–')+'</div></div></div>'+(u.me?'':'<div class="acts"><button class="lnk" data-rs="'+u.id+'" data-nm="'+esc(u.n)+'">Nouveau mot de passe</button><button class="lnk danger" data-dl="'+u.id+'" data-nm="'+esc(u.n)+'">Supprimer le compte</button></div>')+'</div>';});
c2.innerHTML=h;var r=c2.querySelectorAll('[data-rs]');for(var i=0;i<r.length;i++)r[i].onclick=function(){var nm=this.getAttribute('data-nm');if(!confirm('Créer un nouveau mot de passe pour '+nm+' ? L&#39;ancien ne marchera plus.'.replace('&#39;',String.fromCharCode(39))))return;api('api/admin/reset',{id:+this.getAttribute('data-rs')}).then(function(x){if(x&&x.ok)say2('Nouveau mot de passe de '+x.name+' : '+x.tmp+' (donne-le-lui, il pourra le changer ensuite)',true);else say2((x&&x.err)||'Erreur.');});};
var dl=c2.querySelectorAll('[data-dl]');for(var j=0;j<dl.length;j++)dl[j].onclick=function(){var nm=this.getAttribute('data-nm');if(!confirm('Supprimer définitivement le compte '+nm+' et tous ses paris ?'))return;api('api/admin/delete',{id:+this.getAttribute('data-dl')}).then(function(x){if(x&&x.ok){say2('Compte '+nm+' supprimé.',true);loadAdmin();}else say2((x&&x.err)||'Erreur.');});};
}).catch(function(e){var c3=document.getElementById('pzc');if(c3)c3.innerHTML='<div class="status">'+e.message+'</div>';});}
function pwForm(){var c=document.getElementById('pzc');c.innerHTML='<div class="card"><div class="pbt" style="margin-top:0">Changer de mot de passe</div><form class="authf" id="pwf"><input id="po" type="password" placeholder="Mot de passe actuel" autocomplete="current-password" maxlength="72"><input id="pn" type="password" placeholder="Nouveau mot de passe (8 caractères min.)" autocomplete="new-password" maxlength="72"><input id="pn2" type="password" placeholder="Confirme le nouveau" autocomplete="new-password" maxlength="72"><button class="ask" type="submit">Enregistrer</button><div class="aerr" id="perr"></div></form></div>';
document.getElementById('pwf').onsubmit=function(e){e.preventDefault();var o=document.getElementById('po').value,n=document.getElementById('pn').value,n2=document.getElementById('pn2').value,er=document.getElementById('perr');if(n!==n2){er.textContent='Les deux nouveaux mots de passe ne sont pas identiques.';return;}if(n.length<8){er.textContent='Au moins 8 caractères.';return;}er.textContent='Enregistrement...';api('api/password',{old:o,new:n}).then(function(d){if(d&&d.ok){pzView='parier';drawParis();say2('Mot de passe changé.',true);}else er.textContent=(d&&d.err)||'Erreur.';}).catch(function(){er.textContent='Serveur injoignable.';});};}
document.getElementById('content').addEventListener('click',function(e){var z=document.getElementById('pzc');if(z&&z.contains(e.target))pzClick(e);});
document.getElementById('accb').onclick=function(){vue='paris';setTab('paris');if(typeof LG!=='undefined'&&LG==='khl'){setLeague('nhl');return;}render(true);try{window.scrollTo(0,0);}catch(e){}};
loadMe();setInterval(function(){if(ME&&!document.hidden)api('api/me').then(function(d){if(d&&d.ok&&d.user){ME=d.user;}}).catch(function(){});},180000);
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
        r=requests.get(LIIGA+path,params=params,headers=LIIGA_UA,timeout=25)
        st["http"]=r.status_code; st["ms"]=int((time.time()-t)*1000); st["ko"]=len(r.content)//1024
        try: j=r.json()
        except Exception:
            st["ok"]=False; st["texte"]=(getattr(r,"text","") or "")[:200]; return st,None
        st["ok"]=(r.status_code==200 and j is not None); return st,j
    except Exception as e:
        st["ok"]=False; st["ms"]=int((time.time()-t)*1000); st["erreur"]=(type(e).__name__+": "+str(e))[:220]; return st,None
def liiga_diag_page(rep):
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
    for k,v in (("Saison",rep.get("saison")),("Equipes",R.get("equipes")),("Matchs",R.get("matchs")),("Joueurs",R.get("joueurs")),("Buts sur la feuille",(R.get("feuille") or {}).get("buts"))):
        if v is not None: res+="<tr><td>"+k+"</td><td><b>"+e(v)+"</b></td></tr>"
    j=json.dumps(rep,ensure_ascii=False,indent=1)
    return ("<!doctype html><html lang='fr'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>"
     "<title>Diagnostic Liiga</title><style>*{box-sizing:border-box}body{margin:0;padding:14px;background:#0b1b2b;color:#eaf2fa;font-family:-apple-system,Segoe UI,Roboto,sans-serif;overflow-wrap:break-word}"
     ".c{max-width:600px;margin:0 auto}h1{font-size:21px;margin:0 0 10px}p{line-height:1.5}.ok{color:#5ed08a}.ko{color:#ff8e8e}.wait{color:#b9c8d8}"
     "table{width:100%;table-layout:fixed;border-collapse:collapse;margin:10px 0;font-size:14px}td{padding:7px 5px;border-bottom:1px solid #1e3245;vertical-align:top;word-break:break-word}"
     "td:last-child{text-align:right;color:#b9c8d8;width:40%}small{color:#8ea3b8}"
     "button{width:100%;padding:15px;font-size:16px;font-weight:700;border:0;border-radius:10px;background:#2f6fd0;color:#fff;margin:6px 0}"
     "textarea{width:100%;height:150px;background:#07121d;color:#9fd6b4;border:1px solid #244;border-radius:8px;font-family:monospace;font-size:10px;padding:8px}"
     "a{color:#7fb8ff}</style></head><body><div class='c'><h1>Diagnostic Liiga</h1>"+tete+
     "<table>"+li+"</table>"+("<table>"+res+"</table>" if res else "")+
     "<button id='b'>&#128203; Tout copier</button>"
     "<p><small>Touche le bouton, puis colle le resultat dans la conversation avec Claude.</small></p>"
     "<textarea id='j' readonly>"+e(j)+"</textarea>"
     "<p><a href='/'>&larr; Retour au site</a> &middot; <a href='/liiga/diag?force=1'>Relancer</a></p>"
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
            r=requests.get(KHL_API+path,params=params,headers=KHL_UA,timeout=timeout)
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
def k_ev(e,codes):
    a=e.get("team_a") or {}; b=e.get("team_b") or {}; sc=kscore(e.get("score")); st=e.get("game_state_key") or ""
    return {"id":e.get("id"),"dom":codes.get(str(a.get("id")),str(a.get("name"))),"ext":codes.get(str(b.get("id")),str(b.get("name"))),"sd":sc[0] if sc else 0,"se":sc[1] if sc else 0,"st":st,"per":e.get("period"),"t":kstart(e),"fin":kfin(e) if st=="finished" else ""}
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
    def pbatch(td):
        ids=[x.get("id") for x in (td or {}).get("players",[]) if x.get("id")]
        if not ids: return None
        try:
            q=dict(P); q["q[id_in][]"]=ids; L=kl(kget("/players_v2.json",q,timeout=30))
            for p in L: p.pop("quotes",None)
            return L
        except Exception as e:
            print("joueurs KHL KO",e); return None
    with ThreadPoolExecutor(max_workers=6) as ex:
        pls=list(ex.map(pbatch,dets))
    now=time.time()
    evs=k_events(stage,now-35*86400,now+9*86400)
    return {"stage":stage,"sinfo":sinfo,"teams":teams,"dets":[x or {} for x in dets],"pls":[x or [] for x in pls],"evs":evs,"full":all(x is not None for x in dets) and all(x is not None for x in pls)}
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
               "l10v":l10v,"l10d":l10d,"l10dp":l10dp,"serie":serie,"last5":last[-5:][::-1],"coach":td.get("coach"),"arena":td.get("arena")}
        det={str(p.get("id")):p for p in pl}; sk=[]; gk=None
        for r in td.get("players") or []:
            pid=str(r.get("id")); p=det.get(pid) or {}; P_=k_player(r,p,c); players[pid]=P_
            pst=kstat(p.get("stats")); pgp=knum(pst.get("gp")) or float(gp)
            if P_["pos"]=="G":
                if pgp>0 and (gk is None or pgp>gk["gp"]): gk={"nom":P_["n"],"arret":k_svpct(pst),"gp":pgp,"id":pid}
                continue
            g_=knum(pst.get("g"),knum(r.get("g"))); a_=knum(pst.get("a"),knum(r.get("a")))
            if pgp<=0: continue
            sk.append({"nom":P_["n"],"pts":g_+a_,"pos":P_["pos"],"but":round((1-math.exp(-(g_/pgp)))*100),"passe":round((1-math.exp(-(a_/pgp)))*100),"point":round((1-math.exp(-((g_+a_)/pgp)))*100),"rg":g_/pgp,"ra":a_/pgp,"rp":(g_+a_)/pgp,"id":pid})
        fw=sorted([x for x in sk if x["pos"]=="F"],key=lambda z:-z["pts"])[:12]; df=sorted([x for x in sk if x["pos"]=="D"],key=lambda z:-z["pts"])[:6]
        tr=["1er trio","2e trio","3e trio","4e trio"]; pa=["1re paire","2e paire","3e paire"]
        for i,x in enumerate(fw): x["poste"]="Att, "+tr[min(i//3,3)]
        for i,x in enumerate(df): x["poste"]="Def, "+pa[min(i//2,2)]
        cl[c]={"sk":fw+df,"g":gk}
    today=datetime.now(MSK).strftime("%Y-%m-%d"); days={}
    for g in games: days.setdefault(kday(g["t"]),[]).append(g)
    def ana(g,jour):
        dt=datetime.fromtimestamp(g["t"],FUSEAU)
        ex={"id":g["id"],"utc":datetime.fromtimestamp(g["t"],timezone.utc).isoformat(),"night":kday(g["t"])}
        if jour: ex["jour"]=JOURS[dt.weekday()]+" "+dt.strftime("%d/%m")
        return analyse_match(g["dom"],g["ext"],dt.strftime("%H:%M"),eq,cl,ex)
    an=[ana(g,False) for g in days.get(today,[]) if g["dom"] in eq and g["ext"] in eq]
    av=[{"date":d_,"games":[ana(g,True) for g in days[d_] if g["dom"] in eq and g["ext"] in eq]} for d_ in sorted(x for x in days if x>today)[:2]]
    live=[{"id":g["id"],"ext":g["ext"],"dom":g["dom"],"se":g["se"],"sd":g["sd"],"etat":{"in_progress":"LIVE","finished":"FINAL"}.get(g["st"],"FUT"),"per":g["per"] if (g["per"] or 0)>0 else 0,"clock":"","goals":[]} for g in days.get(today,[])]
    sk_all=[p for p in players.values() if p["pos"]!="G"]
    def lead(k): return [{"prenom":"","nom":p["n"],"eq":p["t"],"val":int(knum(p.get(k))),"photo":p["ph"],"id":p["id"]} for p in sorted(sk_all,key=lambda p:-knum(p.get(k)))[:10]]
    s_=core["sinfo"] or {}
    K={"night":today,"saison":(("Saison régulière" if s_.get("type")=="regular" else "Séries" if s_.get("type")=="playoff" else (s_.get("title") or ""))+" "+(s_.get("season") or "")).strip(),
       "eq":eq,"an":an,"av":av,"live":live,"but":lead("g"),"pas":lead("a"),"maj":datetime.now(FUSEAU).strftime("%H:%M")}
    return {"K":K,"players":players,"games":games,"codes":codes,"tid":tid,"stage":core["stage"]}
_kc={"t":0.0,"d":None,"ttl":900,"fail":0.0,"err":""}; _lk_kc=threading.Lock()
def k_cached():
    c=_kc
    if c["d"] is not None and time.time()-c["t"]<c["ttl"]: return c["d"]
    if c["d"] is None and time.time()-c["fail"]<20: return None
    if not _lk_kc.acquire(blocking=(c["d"] is None)): return c["d"]
    try:
        if c["d"] is not None and time.time()-c["t"]<c["ttl"]: return c["d"]
        try:
            core=k_core(); c["d"]=k_build(core); c["t"]=time.time(); c["ttl"]=900 if core["full"] else 180; c["err"]=""
        except Exception as e:
            print("KHL KO:",type(e).__name__,e); c["fail"]=time.time(); c["err"]=(type(e).__name__+": "+str(e))[:200]
            if c["d"] is not None: c["t"]=time.time()-c["ttl"]+60
        return c["d"]
    finally:
        _lk_kc.release()
# ---- feuilles de match KHL (resume compact garde en memoire une fois le match fini) ----
_kev={}; _lk_kev=threading.Lock()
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
    return {"goals":goals,"pens":pens,"players":pl,"shots":{"a":a.get("shots"),"b":b.get("shots")},"ppg":{"a":a.get("ppg"),"b":b.get("ppg")},"ppc":{"a":a.get("ppc"),"b":b.get("ppc")}}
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
def k_live():
    if _klv["d"] is not None and time.time()-_klv["t"]<25: return _klv["d"]
    with _lk_klv:
        if _klv["d"] is not None and time.time()-_klv["t"]<25: return _klv["d"]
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
            out.append({"id":g["id"],"ext":g["ext"],"dom":g["dom"],"se":g["se"],"sd":g["sd"],"etat":{"in_progress":"LIVE","finished":"FINAL"}.get(g["st"],"FUT"),"per":g["per"] if (g["per"] or 0)>0 else 0,"clock":"","fin":g["fin"],
                        "goals":[{"eq":x["eq"],"j":x["j"],"a":x["a"],"per":x["per"],"t":x["t"],"id":x.get("id"),"aid":x.get("aid") or []} for x in (dg["goals"] if dg else [])]})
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
        gl=sum(1 for x in dg["goals"] if x["side"]==sd and ((no is not None and x["no"]==no) or (no is None and x["j"]==P["n"])))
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
class Store:
    def __init__(self):
        self.lk=threading.RLock(); self.cx=None; self.ready=False; self.fail_t=0.0; self.err=""
        self.kind="postgres" if DB_URL.startswith(("postgres://","postgresql://")) else "sqlite"
        self.persistent=(self.kind=="postgres") or bool(os.environ.get("DB_PATH"))
    def _connect(self):
        if time.time()-self.fail_t<20: raise Exception("base injoignable, nouvel essai dans quelques secondes")
        try:
            if self.kind=="postgres":
                import psycopg2
                cx=psycopg2.connect(DB_URL,connect_timeout=10); cx.autocommit=True
            else:
                import sqlite3
                cx=sqlite3.connect(os.environ.get("DB_PATH") or "nhl_paris.db",check_same_thread=False,timeout=10); cx.isolation_level=None
            self.cx=cx
            if not self.ready:
                pk="SERIAL PRIMARY KEY" if self.kind=="postgres" else "INTEGER PRIMARY KEY AUTOINCREMENT"
                for q in ("CREATE TABLE IF NOT EXISTS users(id "+pk+",uname TEXT NOT NULL,uname_lc TEXT NOT NULL UNIQUE,pw TEXT NOT NULL,created BIGINT NOT NULL,last_login BIGINT,last_seen BIGINT,logins INTEGER NOT NULL DEFAULT 0,device TEXT)",
                          "CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,user_id INTEGER NOT NULL,created BIGINT NOT NULL,expires BIGINT NOT NULL)",
                          "CREATE TABLE IF NOT EXISTS picks(id "+pk+",user_id INTEGER NOT NULL,night TEXT NOT NULL,kind TEXT NOT NULL,game_id BIGINT NOT NULL,sel TEXT NOT NULL,label TEXT NOT NULL,team TEXT,opp TEXT,prob INTEGER,cote REAL,start_utc TEXT,status TEXT NOT NULL DEFAULT 'attente',points INTEGER NOT NULL DEFAULT 0,created BIGINT NOT NULL,UNIQUE(user_id,kind,game_id,sel))",
                          "CREATE INDEX IF NOT EXISTS picks_night ON picks(night)",
                          "CREATE TABLE IF NOT EXISTS visits(day TEXT PRIMARY KEY,n INTEGER NOT NULL DEFAULT 0)"):
                    self._run(q)
                self.ready=True
            self.err=""
        except Exception as e:
            self.cx=None; self.fail_t=time.time(); self.err=str(e)[:200]
            print("base de donnees KO:",self.err); raise
    def _run(self,q,args=(),fetch=None):
        if self.kind=="postgres": q=q.replace("?","%s")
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
                    return self._run(q,args,fetch)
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
    with _rll: _rl.setdefault(k,[]).append(time.time())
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
        if n: out.append({"night":n,"games":[g for g in d["an"] if g.get("id")]})
    for day in (avenir_cached() or []):
        if day.get("date") and day["date"] not in [o["night"] for o in out]:
            out.append({"night":day["date"],"games":[g for g in day.get("games") or [] if g.get("id")]})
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
        gv.append({"id":g["id"],"ext":g["ext"],"dom":g["dom"],"heure":g.get("heure",""),"jour":g.get("jour",""),"open":game_open(g,now),"win":[{"sel":g["ext"],"p":pe,"c":cote_of(pe)},{"sel":g["dom"],"p":pd,"c":cote_of(pd)}],"pl":pl})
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
    k1="lf:"+ip+":"+lc; k2="lfip:"+ip
    if rl_count(k1,900)>=5 or rl_count(k2,900)>=20: return E("Trop d'essais ratés. Réessaie dans 15 minutes.")
    r=DB.q("SELECT id,uname,pw FROM users WHERE uname_lc=?",(lc,),"one") if UNAME_RE.match(name) else None
    if not pw_ok(p,r[2] if r else _DUMMY) or not r:
        rl_add(k1); rl_add(k2); return E("Pseudo ou mot de passe incorrect.")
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
        DB.q("DELETE FROM picks WHERE user_id=?",(uid,)); DB.q("DELETE FROM sessions WHERE user_id=?",(uid,)); DB.q("DELETE FROM users WHERE id=?",(uid,))
    return ({"ok":True},200)
API={("POST","/api/signup"):(api_signup,0),("POST","/api/login"):(api_login,0),("POST","/api/logout"):(api_logout,0),("GET","/api/me"):(api_me,0),
     ("GET","/api/paris"):(api_paris,1),("POST","/api/pick"):(api_pick,1),("GET","/api/mes"):(api_mes,1),("GET","/api/board"):(api_board,1),("POST","/api/password"):(api_password,1),
     ("GET","/api/admin"):(api_admin,2),("POST","/api/admin/reset"):(api_admin_reset,2),("POST","/api/admin/delete"):(api_admin_delete,2)}

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a): pass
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
        b=json.dumps(obj,ensure_ascii=True).encode("utf-8")
        self.send_response(code); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Cache-Control","no-store"); self.send_header("Content-Length",str(len(b)))
        if tok is not None: self.send_header("Set-Cookie",self._cookie(tok))
        self.end_headers(); self.wfile.write(b)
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
            if n>8192: return self._send_json({"ok":False,"err":"Requête trop grosse."},413)
            try: b=json.loads(self.rfile.read(n).decode("utf-8") or "{}") if n>0 else {}
            except Exception: return self._send_json({"ok":False,"err":"Requête illisible."},400)
            if not isinstance(b,dict): return self._send_json({"ok":False,"err":"Requête illisible."},400)
        fn,need=ent
        try:
            u=user_from_tok(self._sid()) if (need or path=="/api/me") else None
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
        self.send_response(200); self.send_header("Content-Type",("application/json" if js else "text/html")+"; charset=utf-8"); self.send_header("Cache-Control","no-store"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith("/ping"):
            self.send_response(200); self.send_header("Content-Type","text/plain"); self.send_header("Cache-Control","no-store"); self.send_header("Content-Length","2"); self.end_headers(); self.wfile.write(b"ok"); return
        if self.path.split("?",1)[0] in ("/robot","/robot.json"): return self._robot()
        if self.path.startswith("/api/"): return self._api("GET")
        _t=self._sid()
        if _t: touch_tok(_t)
        if self.path.startswith("/khl/") and not self.path.startswith("/khl/diag.json"):
            pth=self.path.split("?",1)[0]; qs=urllib.parse.parse_qs(self.path.split("?",1)[1]) if "?" in self.path else {}
            try:
                if pth=="/khl/data.json":
                    kc=k_cached(); obj={"ok":kc is not None,"K":kc["K"] if kc else None,"err":None if kc else "Données KHL indisponibles pour le moment"+(" ("+_kc["err"]+")" if _kc.get("err") else "")+"."}
                elif pth=="/khl/live.json":
                    lv=k_live(); obj={"ok":lv is not None,"live":lv or []}
                elif pth=="/khl/team":
                    ab="".join(ch for ch in qs.get("ab",[""])[0][:6].upper() if ch.isalnum()); rows=k_team(ab) if ab else None; obj={"ok":rows is not None,"games":rows or []}
                elif pth=="/khl/players.json":
                    ix=k_players_index(); obj={"ok":ix is not None,"p":ix or []}
                elif pth=="/khl/player":
                    pid="".join(ch for ch in qs.get("id",[""])[0][:10] if ch.isdigit()); pdd=k_player_detail(pid) if pid else None; obj={"ok":pdd is not None,"p":pdd}
                else:
                    obj={"ok":False,"err":"route inconnue"}
            except Exception as e:
                print("KHL route KO",pth,type(e).__name__,e); obj={"ok":False,"err":"Erreur KHL, réessaie dans un instant."}
            dd=json.dumps(obj, ensure_ascii=True).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Cache-Control","no-store"); self.send_header("Content-Length",str(len(dd))); self.end_headers(); self.wfile.write(dd); return
        if self.path.split("?",1)[0]=="/liiga/diag":
            try: b=liiga_diag_page(liiga_diag_cached("force=1" in self.path)).encode("utf-8")
            except Exception as ex: b=("<h2>Erreur</h2><p>"+str(ex)[:300]+"</p>").encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.send_header("Cache-Control","no-store"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b); return
        if self.path.startswith("/liiga/diag.json"):
            dd=json.dumps(liiga_diag_cached("force=1" in self.path), ensure_ascii=False, indent=1).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Cache-Control","no-store"); self.send_header("Content-Length",str(len(dd))); self.end_headers(); self.wfile.write(dd); return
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
        threading.Thread(target=count_visit,daemon=True).start()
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
threading.Thread(target=settle_loop,daemon=True).start()
print("Comptes :",DB.kind,"(conserves)" if DB.persistent else "(TEMPORAIRE : ajoute DATABASE_URL)","| admin :",ADMIN_USER or "aucun (ajoute ADMIN_USER)")
# ===================== ROBOT ANTI-VEILLE (fichier robot.py a cote de serveur.py) =====================
def _nhl_live(): return any(isinstance(g,dict) and g.get("etat") in ("LIVE","CRIT") for g in (_sc.get("d") or []))
def _khl_live(): return any(isinstance(g,dict) and g.get("etat")=="LIVE" for g in (_klv.get("d") or []))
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
        ("Matchs NHL du jour et analyses",get_data_cached,150,3),
        ("Classement NHL",get_standings_cached,120,8),
        ("Matchs NHL à venir",avenir_cached,600,25),
        ("Données KHL",k_cached,240,45),
        ("Scores KHL en direct",k_live,lambda: 27 if _khl_live() else 120,70),
        ("Fiches joueurs NHL",players_index,1800,100),
        ("Fiches joueurs KHL",k_players_index,1800,140),
    ])
except ImportError:
    ROBOT=None; ROBOT_ERR="Le fichier robot.py n'est pas sur GitHub à côté de serveur.py : ajoute-le pour que le site ne s'endorme plus."
    print("Robot anti-veille : absent (ajoute robot.py a cote de serveur.py)")
except Exception as e:
    ROBOT=None; ROBOT_ERR="Le robot n'a pas pu démarrer : "+str(e)[:200]
    print("Robot anti-veille KO:",type(e).__name__,e)
print("Serveur lance sur le port",PORT,"(multi-connexions)")
with socketserver.ThreadingTCPServer(("0.0.0.0",PORT),H) as s:
    s.serve_forever()
