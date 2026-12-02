import http.server, socketserver, requests, math, json, time, sys, os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
try:
    from zoneinfo import ZoneInfo
    FUSEAU = ZoneInfo("Europe/Paris")
except Exception:
    FUSEAU = timezone.utc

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
def game_detail(gid, team):
    try:
        L=requests.get("https://api-web.nhle.com/v1/gamecenter/"+str(gid)+"/landing",timeout=25).json()
    except Exception:
        return None
    at=L.get("awayTeam",{}) or {}; ht=L.get("homeTeam",{}) or {}
    aAb=txt(at.get("abbrev"),"?"); hAb=txt(ht.get("abbrev"),"?")
    home=(hAb==team)
    tS=(ht.get("score",0) if home else at.get("score",0))
    oS=(at.get("score",0) if home else ht.get("score",0))
    opp=(aAb if home else hAb)
    sm=L.get("summary",{}) or {}
    goals=[]
    for per in (sm.get("scoring",[]) or []):
        pn=(per.get("periodDescriptor",{}) or {}).get("number","")
        for g in (per.get("goals",[]) or []):
            nm=txt(g.get("name")) if g.get("name") else (txt(g.get("firstName"),"")+" "+txt(g.get("lastName"),"")).strip()
            asl=[]
            for a in (g.get("assists",[]) or []):
                an=txt(a.get("name")) if a.get("name") else (txt(a.get("firstName"),"")+" "+txt(a.get("lastName"),"")).strip()
                if an and an!="?": asl.append(an)
            goals.append({"eq":txt(g.get("teamAbbrev"),""),"j":nm,"a":asl,"per":pn,"t":g.get("timeInPeriod","")})
    pens=[]
    for per in (sm.get("penalties",[]) or []):
        pn=(per.get("periodDescriptor",{}) or {}).get("number","")
        for p in (per.get("penalties",[]) or []):
            who=txt(p.get("committedByPlayer")) if p.get("committedByPlayer") else txt(p.get("playerName"),"")
            pens.append({"eq":txt(p.get("teamAbbrev"),""),"j":who,"type":(p.get("descKey") or p.get("type") or ""),"min":p.get("duration",""),"per":pn,"t":p.get("timeInPeriod","")})
    shots=None; pp=None
    for s in (sm.get("teamGameStats",[]) or []):
        cat=s.get("category","")
        av=s.get("awayValue"); hv=s.get("homeValue")
        if cat=="sog": shots={"t":(hv if home else av),"o":(av if home else hv)}
        elif cat in ("powerPlay","powerPlayConversion"): pp={"t":(hv if home else av),"o":(av if home else hv)}
    return {"date":L.get("gameDate",""),"opp":opp,"home":home,"tS":tS,"oS":oS,"win":tS>oS,"goals":goals,"pens":pens,"shots":shots,"pp":pp}
def team_detail(team):
    try:
        sch=requests.get("https://api-web.nhle.com/v1/club-schedule-season/"+team+"/now",timeout=25).json().get("games",[])
    except Exception:
        return []
    fin=[g for g in sch if g.get("gameState") in ("OFF","FINAL")]
    fin.sort(key=lambda g:g.get("gameDate",""))
    ids=[g.get("id") for g in fin[-10:] if g.get("id")]
    res=[]
    if ids:
        with ThreadPoolExecutor(max_workers=6) as exe:
            fu=[exe.submit(game_detail,gid,team) for gid in ids]
            for f in fu:
                r=f.result()
                if r: res.append(r)
    res.sort(key=lambda r:r.get("date",""),reverse=True)
    return res
_td={}
def team_detail_cached(team):
    now=time.time()
    c=_td.get(team)
    if c and now-c[0]<300: return c[1]
    d=team_detail(team); _td[team]=(now,d); return d
def get_scores():
    try:
        gs=requests.get("https://api-web.nhle.com/v1/score/now",timeout=25).json().get("games",[])
    except Exception:
        return []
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

_sc={"t":0.0,"d":None}
def get_scores_cached():
    if _sc["d"] is not None and time.time()-_sc["t"]<10: return _sc["d"]
    _sc["d"]=get_scores(); _sc["t"]=time.time(); return _sc["d"]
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
def get_data_cached():
    if _cache["d"] is not None and time.time()-_cache["t"]<120: return _cache["d"]
    _cache["d"]=get_data(); _cache["t"]=time.time(); return _cache["d"]

PAGE = r'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>NHL Analyzer</title>
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{--bg:#060b18;--panel:#0d1630;--panel2:#13203f;--fg:#eef4ff;--muted:#8291b5;--line:#1b2b50;--ice:#38c6f4;--red:#ff3b47}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font-family:-apple-system,Roboto,Arial,sans-serif;-webkit-text-size-adjust:100%;background-image:radial-gradient(900px 360px at 50% -120px,rgba(56,198,244,.16),transparent 70%)}
.wrap{max-width:660px;margin:0 auto;padding:16px}
header{display:flex;align-items:center;justify-content:space-between;gap:10px;padding-bottom:12px;border-bottom:2px solid var(--line);position:relative}
header::after{content:"";position:absolute;left:0;bottom:-2px;width:120px;height:2px;background:var(--ice);box-shadow:0 0 12px var(--ice)}
h1{font-family:'Oswald',sans-serif;font-weight:700;font-size:26px;margin:0;text-transform:uppercase;letter-spacing:1px}
h1 .p{color:var(--ice)}
.refresh{background:transparent;color:var(--ice);border:1px solid var(--ice);border-radius:8px;padding:9px 12px;font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.5px}
.sub{color:var(--muted);font-size:12px;margin:10px 0 14px;font-family:'Oswald',sans-serif;letter-spacing:.5px}
.search{display:flex;gap:8px;margin-bottom:10px}
.search input{flex:1;min-width:0;padding:12px;border-radius:10px;border:1px solid var(--line);background:#0a1024;color:var(--fg);font-size:15px}
.search .ask{padding:12px 16px;border:0;border-radius:10px;background:var(--ice);color:#021018;font-weight:700}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px}
.ch{background:var(--panel2);color:var(--fg);border:1px solid var(--line);border-radius:16px;padding:6px 12px;font-size:12px}
#rep{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px;margin-bottom:16px;font-size:14px;line-height:1.5}#rep:empty{display:none}
#rep table{width:100%;border-collapse:collapse}#rep td,#rep th{padding:5px 8px;border-bottom:1px solid var(--line);text-align:left;font-size:13px}#rep hr{border:0;border-top:1px solid var(--line);margin:8px 0}
.tabs{display:flex;gap:6px;margin-bottom:14px}
.tabs button{flex:1;padding:10px 2px;border:1px solid var(--line);background:var(--panel);color:var(--muted);border-radius:10px;font-size:13px;font-family:'Oswald',sans-serif;text-transform:uppercase;letter-spacing:.5px}
.tabs button.on{background:var(--ice);border-color:var(--ice);color:#021018;font-weight:700}
h2{font-family:'Oswald',sans-serif;font-size:14px;margin:20px 0 10px;letter-spacing:1px;text-transform:uppercase;color:var(--ice)}
.card{background:linear-gradient(180deg,var(--panel),#0a1228);border:1px solid var(--line);border-radius:14px;padding:14px;margin-bottom:12px;position:relative;overflow:hidden}
.card::before{content:"";position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg,var(--ice),transparent)}
.flash{animation:flash 2.6s ease-out}
@keyframes flash{0%{box-shadow:0 0 0 2px var(--red),0 0 28px rgba(255,59,71,.75)}100%{box-shadow:none}}
.teams{display:flex;align-items:center;justify-content:space-between}.team{flex:1;text-align:center;min-width:0}
.logo{width:52px;height:52px;margin:0 auto 6px;background:#fff;border-radius:50%;display:flex;align-items:center;justify-content:center}.logo img{width:38px;height:38px}
.tn{font-size:13px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.tr{font-size:12px;color:var(--muted)}.vs{color:var(--muted);padding:0 6px;font-family:'Oswald',sans-serif}
.time{text-align:center;color:var(--ice);font-size:12px;margin:10px 0 6px;font-family:'Oswald',sans-serif;letter-spacing:.5px}
.xg{display:flex;justify-content:space-between;align-items:center;margin:4px 0 8px;font-family:'Oswald',sans-serif}
.xg .n{font-size:28px;font-weight:700}.xg .l{font-size:10px;color:var(--muted);letter-spacing:1px}
.bar{display:flex;height:12px;border-radius:6px;overflow:hidden;background:var(--line)}.bar .e{background:var(--red)}.bar .d{background:var(--ice)}
.probs{display:flex;justify-content:space-between;font-size:14px;margin-top:5px;font-weight:600;font-family:'Oswald',sans-serif}
.goalies{text-align:center;font-size:11px;color:var(--muted);margin-top:8px;padding-top:8px;border-top:1px dashed var(--line)}
.prow{display:flex;align-items:center;gap:10px;padding:7px 2px;border-bottom:1px solid var(--line)}.prow .rk{width:18px;color:var(--ice);font-size:13px;text-align:center;font-family:'Oswald',sans-serif}
.prow img{width:34px;height:34px;border-radius:50%;background:var(--panel2);object-fit:cover}.prow .nm{flex:1;min-width:0;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.prow .tm{color:var(--muted);font-size:12px}.prow .vl{font-weight:700;font-size:17px;min-width:26px;text-align:right;font-family:'Oswald',sans-serif;color:var(--ice)}
table.stand{width:100%;border-collapse:collapse;font-size:13px}table.stand th,table.stand td{padding:6px 5px;border-bottom:1px solid var(--line);text-align:center}table.stand th{color:var(--muted);font-size:11px;text-transform:uppercase;font-family:'Oswald',sans-serif}table.stand td.t{text-align:left}table.stand .mini{width:18px;height:18px;vertical-align:middle;margin-right:6px}
.score{font-family:'Oswald',sans-serif;font-weight:700;font-size:24px}
.live{display:inline-block;background:var(--red);color:#fff;font-size:10px;font-weight:700;padding:3px 8px;border-radius:5px;letter-spacing:1px;font-family:'Oswald',sans-serif;animation:pulse 1.3s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.4}}
.g5{display:flex;gap:4px;margin-top:6px}.g5 .r{width:22px;height:22px;border-radius:5px;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;color:#fff;font-family:'Oswald',sans-serif}.g5 .W{background:#2fae6b}.g5 .L{background:var(--red)}
.gl{display:flex;align-items:center;gap:7px;padding:4px 0;font-size:13px}.gl img{width:20px;height:20px;background:#fff;border-radius:50%;padding:1px;flex:0 0 auto}.gl .tm{font-family:'Oswald',sans-serif;color:var(--muted);font-size:11px;white-space:nowrap}.gl .sc{font-weight:600;color:var(--fg)}.gl .as{color:var(--muted);font-size:11px;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.status{color:var(--muted);text-align:center;padding:18px;font-size:13px}.foot{color:var(--muted);font-size:11px;text-align:center;margin:18px 0 6px}
@keyframes fadein{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
#content.anim{animation:fadein .35s ease}
.bar span{transition:width .7s ease}
.card,.ch,.tabs button,.refresh,.search .ask{transition:transform .08s ease}
.card:active,.ch:active,.tabs button:active,.refresh:active,.search .ask:active{transform:scale(.985)}
.butbanner{position:absolute;top:0;left:0;right:0;background:var(--red);color:#fff;font-family:'Oswald',sans-serif;font-weight:700;text-align:center;padding:4px 0;letter-spacing:2px;font-size:13px;z-index:2;animation:butb 2.6s ease forwards}
@keyframes butb{0%{transform:translateY(-110%)}10%{transform:translateY(0)}80%{transform:translateY(0)}100%{transform:translateY(-110%)}}
header::after{animation:glow 2.8s ease-in-out infinite}
@keyframes glow{0%,100%{box-shadow:0 0 8px var(--ice);opacity:.7}50%{box-shadow:0 0 18px var(--ice);opacity:1}}
</style></head><body><div class="wrap">
<header><h1>NHL <span class="p">ANALYZER</span></h1><button class="refresh" id="refresh">&#8635; Live</button></header>
<div class="sub" id="sub"></div>
<div class="search"><input id="q" placeholder="Recherche (buteurs, serre, Oilers...)"><button class="ask" id="ask">OK</button></div>
<div class="chips" id="chips"></div>
<div id="rep"></div>
<div class="tabs"><button data-v="matchs" class="on">Matchs</button><button data-v="joueurs">Joueurs</button><button data-v="live">Live</button><button data-v="classement">Classt</button></div>
<div id="content"></div>
<div class="foot">Estimations - gardien probable, pas confirme. Donnees : NHL.</div>
</div><script>
var S=__DATA__, vue='matchs', prevGoals={}, flashSet={};
function norm(s){s=s.toLowerCase();var m={'à':'a','â':'a','ä':'a','é':'e','è':'e','ê':'e','ë':'e','î':'i','ï':'i','ô':'o','ö':'o','û':'u','ù':'u','ü':'u','ç':'c'};var o='';for(var i=0;i<s.length;i++)o+=(m[s[i]]||s[i]);return o;}
function liveOf(a){if(!S.live)return null;for(var i=0;i<S.live.length;i++){var m=S.live[i];if(m.ext===a.ext&&m.dom===a.dom)return m;}return null;}
function liveProba(a,lv){var per=lv.per||1;var cr=20;if(lv.clock){var pp=(''+lv.clock).split(':');if(pp.length===2)cr=(parseInt(pp[0],10)||0)+(parseInt(pp[1],10)||0)/60;}var rem;if(lv.etat==='FUT'||lv.etat==='PRE')rem=60;else if(lv.etat==='FINAL'||lv.etat==='OFF')rem=0;else{if(per>3)rem=Math.max(0,cr);else rem=Math.max(0,60-((per-1)*20+(20-cr)));}var dr=(a.xd/60)*rem,er=(a.xe/60)*rem;function po(k,l){if(l<=0)return k===0?1:0;var f=1;for(var i=2;i<=k;i++)f*=i;return Math.pow(l,k)*Math.exp(-l)/f;}var sd=lv.sd||0,se=lv.se||0,pDom=0,pTie=0;for(var i=0;i<=10;i++){for(var j=0;j<=10;j++){var p=po(i,dr)*po(j,er);var fd=sd+i,fe=se+j;if(fd>fe)pDom+=p;else if(fd===fe)pTie+=p;}}return Math.round((pDom+pTie*0.5)*100);}
function rMatchs(){if(!S.an.length)return '<div class="status">Aucun match aujourd hui.</div>';var h='';S.an.forEach(function(a){var d=S.eq[a.dom],x=S.eq[a.ext];var lv=liveOf(a);var pd=lv?liveProba(a,lv):Math.round(a.pd);var pe=100-pd;var fl=(lv&&flashSet[lv.ext+"@"+lv.dom])?' flash':'';var ban='';if(lv&&(lv.etat==='LIVE'||lv.etat==='CRIT')){ban='<div style="text-align:center;margin:0 0 8px"><span class="score">'+lv.ext+' <span style="color:var(--ice)">'+lv.se+'</span> - <span style="color:var(--ice)">'+lv.sd+'</span> '+lv.dom+'</span> <span class="live">LIVE P'+lv.per+(lv.clock?' '+lv.clock:'')+'</span></div>';}else if(lv&&(lv.etat==='FINAL'||lv.etat==='OFF')){ban='<div style="text-align:center;margin:0 0 8px;color:var(--muted);font-family:Oswald,sans-serif"><span class="score" style="color:var(--fg)">'+lv.ext+' '+lv.se+' - '+lv.sd+' '+lv.dom+'</span>  FINAL</div>';}h+='<div class="card'+fl+'">'+(fl?'<div class="butbanner">&#9889; BUT !</div>':'')+ban+'<div class="teams"><div class="team"><div class="logo"><img src="'+x.logo+'"></div><div class="tn">'+x.nom+'</div><div class="tr">'+x.v+'-'+x.d+'-'+x.dp+'</div></div><div class="vs">@</div><div class="team"><div class="logo"><img src="'+d.logo+'"></div><div class="tn">'+d.nom+'</div><div class="tr">'+d.v+'-'+d.d+'-'+d.dp+'</div></div></div><div class="time">'+a.heure+' (ton heure)</div><div class="xg"><span class="n cnt" data-v="'+a.xe+'">'+a.xe+'</span><span class="l">BUTS PREVUS</span><span class="n cnt" data-v="'+a.xd+'">'+a.xd+'</span></div><div class="bar"><span class="e" style="width:'+pe+'%"></span><span class="d" style="width:'+pd+'%"></span></div><div class="probs"><span>'+a.ext+' '+pe+'%</span><span>'+a.dom+' '+pd+'%</span></div><div class="goalies">G: '+(a.ge?a.ge.nom:'?')+(a.ge&&a.ge.arret?' '+Math.round(a.ge.arret*100)+'%':'')+' &middot; '+(a.gd?a.gd.nom:'?')+(a.gd&&a.gd.arret?' '+Math.round(a.gd.arret*100)+'%':'')+'</div></div>';});return h;}
function teamBlock(ab,list){var nm=S.eq[ab]?S.eq[ab].nom:ab;var h='<div style="font-weight:600;font-size:13px;margin:8px 0 4px">'+nm+'</div>';if(!list||!list.length)return h+'<div class="status" style="padding:4px;text-align:left">Donnees joueurs indisponibles</div>';list.forEach(function(p){h+='<div style="padding:5px 2px;border-bottom:1px solid var(--line)"><div style="display:flex;justify-content:space-between;font-size:13px"><span>'+p.nom+'</span><span style="color:var(--muted);font-size:11px">'+(p.poste||'')+'</span></div><div style="font-size:12px;color:var(--muted);margin-top:2px"><span style="color:var(--red)">But '+p.but+'%</span> &middot; <span style="color:var(--ice)">Passe '+p.passe+'%</span> &middot; <span style="color:#2fae6b">Point '+p.point+'%</span></div></div>';});return h;}
function rJoueurs(){var h='<h2>Chances des joueurs (ce soir)</h2>';if(!S.an.length)h+='<div class="status">Aucun match aujourd hui.</div>';S.an.forEach(function(a){h+='<div class="card"><div style="text-align:center;color:var(--muted);font-size:12px;margin-bottom:2px">'+a.ext+' @ '+a.dom+' ('+a.heure+')</div>'+teamBlock(a.ext,a.je)+teamBlock(a.dom,a.jd)+'</div>';});if(S.but&&S.but.length){function t(ti,li){var hh='<h2>'+ti+'</h2>';li.slice(0,10).forEach(function(p,i){hh+='<div class="prow"><div class="rk">'+(i+1)+'</div><img src="'+p.photo+'"><div class="nm">'+p.prenom+' '+p.nom+' <span class="tm">'+p.eq+'</span></div><div class="vl">'+p.val+'</div></div>';});return hh;}h+=t('Meilleurs buteurs (ligue)',S.but)+t('Meilleurs passeurs (ligue)',S.pas);}return h;}
function rClass(){var a=Object.keys(S.eq).map(function(k){return S.eq[k];}).sort(function(x,y){return y.pts-x.pts;});if(!a.length)return '<div class="status">Classement indisponible.</div>';var h='<table class="stand"><tr><th class="t">Equipe</th><th>MJ</th><th>V</th><th>D</th><th>DP</th><th>PTS</th></tr>';a.forEach(function(t){h+='<tr><td class="t"><img class="mini" src="'+t.logo+'">'+t.nom+'</td><td>'+t.gp+'</td><td>'+t.v+'</td><td>'+t.d+'</td><td>'+t.dp+'</td><td><b style="color:var(--ice)">'+t.pts+'</b></td></tr>';});return h+'</table>';}
function ticker(){if(!S.live)return '';var all=[];S.live.forEach(function(m){(m.goals||[]).forEach(function(g){all.push(g);});});if(!all.length)return '';all.sort(function(a,b){if(a.per!==b.per)return b.per-a.per;return (''+(b.t||'')).localeCompare(''+(a.t||''));});var h='<div style="background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin-bottom:12px;font-size:12px"><div style="color:var(--red);font-family:Oswald,sans-serif;font-size:11px;letter-spacing:1px;margin-bottom:4px">DERNIERS BUTS</div>';all.slice(0,6).forEach(function(g){var lg=(S.eq[g.eq]&&S.eq[g.eq].logo)?S.eq[g.eq].logo:'';h+='<div class="gl" style="padding:2px 0"><img src="'+lg+'"><span class="tm">P'+g.per+' '+g.t+'</span><span class="sc">'+g.j+'</span><span class="as">['+g.eq+']</span></div>';});return h+'</div>';}
function rLive(){if(!S.live||!S.live.length)return '<div class="status">Aucun match aujourd hui.</div>';var h=ticker();S.live.forEach(function(m){var k=m.ext+"@"+m.dom;var fl=flashSet[k]?' flash':'';var et=m.etat,lbl;if(et==='LIVE'||et==='CRIT'){lbl='<span class="live">LIVE P'+m.per+(m.clock?' '+m.clock:'')+'</span>';}else if(et==='FINAL'||et==='OFF'){lbl='<span style="color:var(--muted);font-size:11px;font-family:Oswald,sans-serif">TERMINE</span>';}else{lbl='<span style="color:var(--ice);font-size:11px;font-family:Oswald,sans-serif">A VENIR</span>';}h+='<div class="card'+fl+'">'+(fl?'<div class="butbanner">&#9889; BUT !</div>':'')+'<div style="display:flex;justify-content:space-between;align-items:center"><div class="score">'+m.ext+' <span style="color:var(--ice)">'+m.se+'</span> - <span style="color:var(--ice)">'+m.sd+'</span> '+m.dom+'</div>'+lbl+'</div>';if(m.goals&&m.goals.length){h+='<div style="margin-top:10px">';m.goals.forEach(function(g){var lg=(S.eq[g.eq]&&S.eq[g.eq].logo)?S.eq[g.eq].logo:'';h+='<div class="gl"><img src="'+lg+'"><span class="tm">P'+g.per+' '+g.t+'</span><span class="sc">'+g.j+'</span><span class="as">'+(g.a&&g.a.length?g.a.join(', '):'')+'</span></div>';});h+='</div>';}else if(et!=='FUT'&&et!=='PRE'){h+='<div style="font-size:12px;color:var(--muted);margin-top:6px">Pas encore de but</div>';}h+='</div>';});return h;}
function liveDot(){var any=false;(S.live||[]).forEach(function(m){if(m.etat==='LIVE'||m.etat==='CRIT')any=true;});var btn=document.querySelector('.tabs button[data-v="live"]');if(btn)btn.innerHTML='Live'+(any?' <span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--red);vertical-align:middle;animation:pulse 1.3s infinite"></span>':'');}
function animNumbers(c){var els=c.querySelectorAll('.cnt');for(var i=0;i<els.length;i++){(function(el){var raw=el.getAttribute('data-v');var tgt=parseFloat(raw);if(isNaN(tgt))return;var dec=raw.indexOf('.')>=0?1:0;var t0=Date.now();function st(){var p=Math.min(1,(Date.now()-t0)/550);var v=tgt*p;el.textContent=dec?v.toFixed(1):Math.round(v);if(p<1)requestAnimationFrame(st);}st();})(els[i]);}}
function render(anim){liveDot();var c=document.getElementById('content');c.innerHTML=vue==='matchs'?rMatchs():vue==='joueurs'?rJoueurs():vue==='live'?rLive():rClass();if(anim){c.classList.remove('anim');void c.offsetWidth;c.classList.add('anim');animNumbers(c);var bs=c.querySelectorAll('.bar span');for(var i=0;i<bs.length;i++){var b=bs[i],w=b.style.width;b.style.transition='none';b.style.width='0';void b.offsetWidth;b.style.transition='width .7s ease';b.style.width=w;}}}
function cites(qn){var t=[];for(var ab in S.eq){norm(S.eq[ab].nom).split(' ').forEach(function(w){if(w.length>=4&&qn.indexOf(w)>=0&&t.indexOf(ab)<0)t.push(ab);});}return t;}
function carte(ab){var t=S.eq[ab],a=null;S.an.forEach(function(x){if(x.dom===ab||x.ext===ab)a=x;});var h='<b>'+t.nom+'</b>';if(a){var p,adv,li;if(a.dom===ab){p=Math.round(a.pd);adv=S.eq[a.ext].nom;li='domicile';}else{p=Math.round(100-a.pd);adv=S.eq[a.dom].nom;li='exterieur';}h+=' ('+li+' vs '+adv+', '+a.heure+')<br>Forme 10 der : '+t.l10v+'V-'+t.l10d+'D, serie '+t.serie+'<br>Attaque '+t.bpm.toFixed(2)+' | Defense '+t.bcm.toFixed(2)+'<br><b style="color:var(--ice)">Proba victoire : '+p+'%</b>';}else{h+=' ne joue pas aujourd hui.';}if(t.last5&&t.last5.length){h+='<div style="margin-top:8px;font-size:12px;color:var(--muted)">5 derniers matchs :</div><div class="g5">';t.last5.forEach(function(r){h+='<div class="r '+(r.win?'W':'L')+'" title="'+r.ts+'-'+r.os+' vs '+r.opp+'">'+(r.win?'V':'D')+'</div>';});h+='</div><div style="font-size:11px;color:var(--muted);margin-top:4px">';var pp=[];t.last5.forEach(function(r){pp.push((r.win?'V':'D')+' '+r.ts+'-'+r.os+' '+r.opp);});h+=pp.join(' &middot; ')+'</div>';}return h;}
function repondre(q){var qn=norm(q);if(qn.indexOf('aide')>=0||qn.trim()==='')return "Utilise les boutons, ou tape : buteurs, passeurs, chance de marquer, match serre, favori, en forme, meilleure attaque/defense, une equipe, resume.";var ej=[];S.an.forEach(function(a){[a.dom,a.ext].forEach(function(ab){if(ej.indexOf(ab)<0)ej.push(ab);});});function T(h,r){return '<table>'+h+r+'</table>';}
if(qn.indexOf('chance')>=0||qn.indexOf('possibilite')>=0||qn.indexOf('peut marquer')>=0){var r='';S.but.slice(0,8).forEach(function(p,i){var e=S.eq[p.eq];var pr='?';if(e&&e.gp>0)pr=Math.round((1-Math.exp(-(p.val/e.gp)))*100)+'%';r+='<tr><td>'+(i+1)+'</td><td>'+p.nom+'</td><td>'+p.eq+'</td><td>'+pr+'</td></tr>';});return T('<tr><th>#</th><th>Joueur</th><th>Eq</th><th>Prob</th></tr>',r);}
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
function renderTeamDetail(ab,games){if(!games||!games.length)return '<div style="color:var(--muted);font-size:13px;margin-top:10px">Pas de matchs recents trouves pour cette equipe.</div>';var h='<div style="font-family:Oswald,sans-serif;font-size:18px;font-weight:700;letter-spacing:1px;margin:16px 0 8px">10 DERNIERS MATCHS</div>';games.forEach(function(g){var res=g.win?'<span style="color:#2fae6b">V</span>':'<span style="color:var(--red)">D</span>';var extra=[];if(g.shots&&g.shots.t!=null)extra.push('Tirs '+g.shots.t+'-'+g.shots.o);if(g.pp&&g.pp.t!=null)extra.push('Avantage num. '+g.pp.t);h+='<div class="card" style="padding:12px;margin-bottom:10px"><div style="display:flex;justify-content:space-between;align-items:center"><div style="font-family:Oswald,sans-serif;font-size:17px;font-weight:700">'+res+' '+g.tS+'-'+g.oS+' <span style="color:var(--muted);font-size:13px;font-weight:400">'+(g.home?'vs':'@')+' '+g.opp+'</span></div><div style="color:var(--muted);font-size:11px">'+(g.date||'')+'</div></div>';if(extra.length)h+='<div style="color:var(--ice);font-size:11px;margin-top:4px">'+extra.join(' &middot; ')+'</div>';if(g.goals&&g.goals.length){h+='<div style="margin-top:8px;font-size:10px;color:var(--ice);font-family:Oswald,sans-serif;letter-spacing:1px">BUTS</div>';g.goals.forEach(function(x){h+='<div style="font-size:12px;color:var(--muted);padding:1px 0">&#127954; P'+x.per+' '+x.t+' <b style="color:var(--fg)">'+x.j+'</b> <span style="font-size:10px">['+x.eq+']</span>'+(x.a&&x.a.length?' <span style="font-size:11px">('+x.a.join(', ')+')</span>':'')+'</div>';});}if(g.pens&&g.pens.length){h+='<div style="margin-top:8px;font-size:10px;color:var(--red);font-family:Oswald,sans-serif;letter-spacing:1px">PENALITES</div>';g.pens.forEach(function(x){h+='<div style="font-size:12px;color:var(--muted);padding:1px 0">P'+x.per+' '+x.t+' '+x.j+' <span style="font-size:10px">['+x.eq+']</span> '+x.type+' '+x.min+'min</div>';});}h+='</div>';});return h;}
function loadTeamDetail(ab){var td=document.getElementById("td");if(!td)return;td.innerHTML='<div style="color:var(--muted);font-size:13px;margin-top:10px">Chargement des 10 derniers matchs (buts, passes, penalites, tirs, avantages num.)...</div>';fetch("team?ab="+ab+"&t="+Date.now()).then(function(r){return r.json();}).then(function(games){var t=document.getElementById("td");if(t)t.innerHTML=renderTeamDetail(ab,games);}).catch(function(){var t=document.getElementById("td");if(t)t.innerHTML='<div style="color:var(--muted);font-size:13px;margin-top:10px">Detail indisponible pour le moment.</div>';});}
function go(){var qv=document.getElementById('q').value;document.getElementById('rep').innerHTML=repondre(qv);var cc=cites(norm(qv));if(cc.length===1)loadTeamDetail(cc[0]);}
function initChips(){var pr=[["Match serre","match le plus serre"],["Favori","favori"],["En forme","la plus en forme"],["Buteurs","buteurs"],["Passeurs","passeurs"],["Resume","resume"]];var tms=[];S.an.forEach(function(a){[a.dom,a.ext].forEach(function(ab){if(tms.indexOf(ab)<0)tms.push(ab);});});var h="";pr.forEach(function(p){h+='<button class="ch" data-q="'+p[1]+'">'+p[0]+'</button>';});tms.forEach(function(ab){var nm=S.eq[ab]?S.eq[ab].nom:ab;h+='<button class="ch" data-q="'+nm+'">'+nm+'</button>';});var box=document.getElementById("chips");box.innerHTML=h;var bs=box.getElementsByClassName("ch");for(var i=0;i<bs.length;i++){bs[i].onclick=function(){document.getElementById("q").value=this.getAttribute("data-q");go();};}box.style.display="none";}
function majScores(live){live=live||[];if(live.length===0&&S.live&&S.live.length>0){var m0=document.getElementById("majt");if(m0)m0.textContent=new Date().toLocaleTimeString();return;}var ng=false;live.forEach(function(m){var k=m.ext+"@"+m.dom;var nn=(m.goals||[]).length;if(prevGoals[k]!==undefined&&nn>prevGoals[k]){flashSet[k]=1;ng=true;}prevGoals[k]=nn;});S.live=live;render();if(ng&&navigator.vibrate){try{navigator.vibrate([120,60,120]);}catch(e){}}flashSet={};var mt=document.getElementById("majt");if(mt)mt.textContent=new Date().toLocaleTimeString();}
(S.live||[]).forEach(function(m){prevGoals[m.ext+"@"+m.dom]=(m.goals||[]).length;});
document.getElementById("sub").innerHTML='<span style="color:#2fae6b;display:inline-block;animation:pulse 1.6s infinite">&#9679;</span> EN DIRECT &middot; maj <span id="majt">'+(S.maj||'')+'</span>';
document.getElementById("ask").onclick=go;
var qi=document.getElementById("q");
qi.addEventListener("keydown",function(e){if(e.key==="Enter")go();});
qi.addEventListener("focus",function(){var cb=document.getElementById("chips");if(cb)cb.style.display="flex";});
qi.addEventListener("blur",function(){setTimeout(function(){var cb=document.getElementById("chips");if(cb)cb.style.display="none";},200);});
document.getElementById("refresh").onclick=function(){location.reload();};
document.querySelectorAll(".tabs button").forEach(function(b){b.onclick=function(){vue=b.dataset.v;document.querySelectorAll(".tabs button").forEach(function(x){x.classList.remove("on");});b.classList.add("on");render(true);};});
function pullScores(){fetch("scores.json?t="+Date.now()).then(function(r){return r.json();}).then(function(live){majScores(live);}).catch(function(){});}
function pullStandings(){fetch("standings.json?t="+Date.now()).then(function(r){return r.json();}).then(function(arr){if(arr&&arr.length){arr.forEach(function(t){var e=S.eq[t.ab];if(e){e.v=t.v;e.d=t.d;e.dp=t.dp;e.pts=t.pts;}});render();}}).catch(function(){});}
setInterval(pullScores,15000);
setInterval(pullStandings,45000);
setInterval(function(){fetch("data.json?t="+Date.now()).then(function(r){return r.json();}).then(function(nd){var cur=S.live;S=nd;if(cur&&cur.length)S.live=cur;render();}).catch(function(){});},120000);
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
            dd=json.dumps(team_detail_cached(ab) if ab else [], ensure_ascii=True).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(dd))); self.end_headers(); self.wfile.write(dd); return
        if self.path.startswith("/standings.json"):
            dd=json.dumps(get_standings_cached(), ensure_ascii=True).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(dd))); self.end_headers(); self.wfile.write(dd); return
        if self.path.startswith("/scores.json"):
            dd=json.dumps(get_scores_cached(), ensure_ascii=True).encode("utf-8")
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
socketserver.TCPServer.allow_reuse_address=True
print("Serveur lance sur le port",PORT)
with socketserver.TCPServer(("0.0.0.0",PORT),H) as s:
    s.serve_forever()
