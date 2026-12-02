import http.server, socketserver, requests, math, json, time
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
def club_skaters(team):
    try:
        d=requests.get("https://api-web.nhle.com/v1/club-stats/"+team+"/now",timeout=25).json()
        out=[]
        for s in d.get("skaters",[]):
            gp=s.get("gamesPlayed",0)
            if gp<=0: continue
            g=s.get("goals",0); a=s.get("assists",0)
            out.append({"nom":(txt(s.get("firstName"),"")+" "+txt(s.get("lastName"),"")).strip(),"pts":s.get("points",0),"but":round((1-math.exp(-(g/gp)))*100),"passe":round((1-math.exp(-(a/gp)))*100),"point":round((1-math.exp(-(s.get("points",0)/gp)))*100),"pos":s.get("positionCode","")})
        fwd=[p for p in out if p.get("pos")!="D"]; dfn=[p for p in out if p.get("pos")=="D"]
        fwd.sort(key=lambda z:z["pts"],reverse=True); dfn.sort(key=lambda z:z["pts"],reverse=True)
        tr=["1er trio","2e trio","3e trio","4e trio","-"]; pa=["1re paire","2e paire","3e paire","-"]
        res=[]
        for i,p in enumerate(fwd[:12]): p["poste"]="Att, "+tr[min(i//3,4)]; res.append(p)
        for i,p in enumerate(dfn[:6]): p["poste"]="Def, "+pa[min(i//2,3)]; res.append(p)
        gl=None
        for go in d.get("goalies",[]):
            if gl is None or go.get("gamesPlayed",0)>gl.get("gamesPlayed",0): gl=go
        gg=None
        if gl is not None:
            gg={"nom":(txt(gl.get("firstName"),"")+" "+txt(gl.get("lastName"),"")).strip(),"arret":gl.get("savePercentage") or gl.get("savePctg") or 0,"gaa":gl.get("goalsAgainstAverage") or gl.get("goalsAgainstAvg") or 0}
        return {"sk":res,"g":gg}
    except Exception:
        return {"sk":[],"g":None}
def get_scores():
    try:
        gs=requests.get("https://api-web.nhle.com/v1/score/now",timeout=30).json().get("games",[])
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
        eq[ab]={"nom":txt(e.get("teamName"),ab),"logo":logo,"gp":gp,"v":e.get("wins",0),"d":e.get("losses",0),"dp":e.get("otLosses",0),"pts":e.get("points",0),"bpm":(e.get("goalFor",0)/gp) if gp>0 else 0,"bcm":(e.get("goalAgainst",0)/gp) if gp>0 else 0,"l10v":e.get("l10Wins",0),"l10d":e.get("l10Losses",0),"l10dp":e.get("l10OtLosses",0),"serie":(e.get("streakCode","") or "")+str(e.get("streakCount",""))}
    games=[]
    for j in sc:
        if j.get("games"): games=j["games"]; break
    an=[]
    for g in games:
        dom=(g.get("homeTeam") or {}).get("abbrev"); ext=(g.get("awayTeam") or {}).get("abbrev")
        if dom not in eq or ext not in eq: continue
        d=eq[dom]; x=eq[ext]; iso=g.get("startTimeUTC",""); heure=iso
        try: heure=datetime.fromisoformat(iso.replace("Z","+00:00")).astimezone(FUSEAU).strftime("%H:%M")
        except Exception: pass
        ff=lambda t:1+(((t["l10v"]*2+t.get("l10dp",0))/20.0)-0.5)*0.3
        xd=round(((d["bpm"]+x["bcm"])/2+0.3)*ff(d),1); xe=round(((x["bpm"]+d["bcm"])/2)*ff(x),1)
        an.append({"dom":dom,"ext":ext,"heure":heure,"pd":proba(xd,xe),"xd":xd,"xe":xe})
    teams=set()
    for a in an: teams.add(a["dom"]); teams.add(a["ext"])
    sk={}
    if teams:
        with ThreadPoolExecutor(max_workers=8) as exe:
            fu={t:exe.submit(club_skaters,t) for t in teams}
            for t in fu: sk[t]=fu[t].result()
    for a in an:
        a["jd"]=sk.get(a["dom"],{}).get("sk",[]); a["je"]=sk.get(a["ext"],{}).get("sk",[])
        gd=sk.get(a["dom"],{}).get("g"); ge=sk.get(a["ext"],{}).get("g"); a["gd"]=gd; a["ge"]=ge
        d=eq[a["dom"]]; x=eq[a["ext"]]
        fd=1+(((d["l10v"]*2+d.get("l10dp",0))/20.0)-0.5)*0.3; fx=1+(((x["l10v"]*2+x.get("l10dp",0))/20.0)-0.5)*0.3
        a["xd"]=round(((d["bpm"]+x["bcm"])/2+0.3)*fd*gfactor(ge),1); a["xe"]=round(((x["bpm"]+d["bcm"])/2)*fx*gfactor(gd),1); a["pd"]=proba(a["xd"],a["xe"])
    def lead(c): return [{"nom":txt(p.get("lastName"),"?"),"prenom":txt(p.get("firstName"),""),"eq":txt(p.get("teamAbbrev"),""),"val":p.get("value",0),"photo":p.get("headshot","")} for p in ld.get(c,[])]
    return {"eq":eq,"an":an,"but":lead("goals"),"pas":lead("assists"),"live":get_scores(),"maj":datetime.now(FUSEAU).strftime("%d/%m %H:%M")}

_cache={"t":0.0,"d":None}
def get_data_cached():
    if _cache["d"] is not None and time.time()-_cache["t"]<60:
        return _cache["d"]
    _cache["d"]=get_data(); _cache["t"]=time.time()
    return _cache["d"]

PAGE = r'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>NHL Analyzer</title><style>
:root{--bg:#0b1020;--panel:#161d33;--panel2:#1e2744;--fg:#e8ecf5;--muted:#8a93a8;--line:#222b45;--accent:#3e63dd;--accent2:#e5484d}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font-family:-apple-system,Roboto,Arial,sans-serif;-webkit-text-size-adjust:100%}
.wrap{max-width:640px;margin:0 auto;padding:16px}header{display:flex;align-items:center;justify-content:space-between;gap:10px}
h1{font-size:21px;margin:0}h1 .p{color:var(--accent)}.sub{color:var(--muted);font-size:12px;margin:4px 0 14px}
.refresh{background:var(--accent);color:#fff;border:0;border-radius:10px;padding:10px 12px;font-size:13px;font-weight:600}
.search{display:flex;gap:8px;margin-bottom:12px}.search input{flex:1;min-width:0;padding:12px;border-radius:10px;border:1px solid #2a3454;background:#0f1630;color:var(--fg);font-size:15px}
.search .ask{padding:12px 16px;border:0;border-radius:10px;background:var(--accent);color:#fff;font-weight:600}
#rep{background:var(--panel);border-radius:12px;padding:12px;margin-bottom:16px;font-size:14px;line-height:1.5}#rep:empty{display:none}
#rep table{width:100%;border-collapse:collapse}#rep td,#rep th{padding:5px 8px;border-bottom:1px solid var(--line);text-align:left;font-size:13px}#rep hr{border:0;border-top:1px solid #2a3454;margin:8px 0}
.tabs{display:flex;gap:6px;margin-bottom:12px}.tabs button{flex:1;padding:9px;border:1px solid var(--line);background:var(--panel);color:var(--fg);border-radius:10px;font-size:13px}.tabs button.on{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600}
h2{font-size:12px;margin:18px 0 8px;letter-spacing:.5px;text-transform:uppercase;color:var(--muted)}
.card{background:var(--panel);border-radius:14px;padding:14px;margin-bottom:12px}.teams{display:flex;align-items:center;justify-content:space-between}.team{flex:1;text-align:center;min-width:0}
.logo{width:50px;height:50px;margin:0 auto 6px;background:#fff;border-radius:50%;display:flex;align-items:center;justify-content:center}.logo img{width:36px;height:36px}
.tn{font-size:13px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.tr{font-size:12px;color:var(--muted)}.vs{color:var(--muted);padding:0 6px}
.time{text-align:center;color:#9fb0ff;font-size:12px;margin:10px 0 6px}.bar{display:flex;height:12px;border-radius:6px;overflow:hidden}.bar .e{background:var(--accent2)}.bar .d{background:var(--accent)}
.probs{display:flex;justify-content:space-between;font-size:13px;margin-top:5px;font-weight:600}
.prow{display:flex;align-items:center;gap:10px;padding:7px 2px;border-bottom:1px solid var(--line)}.prow .rk{width:18px;color:var(--muted);font-size:13px;text-align:center}
.prow img{width:34px;height:34px;border-radius:50%;background:var(--panel2);object-fit:cover}.prow .nm{flex:1;min-width:0;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.prow .tm{color:var(--muted);font-size:12px}.prow .vl{font-weight:700;font-size:15px;min-width:26px;text-align:right}
table.stand{width:100%;border-collapse:collapse;font-size:13px}table.stand th,table.stand td{padding:6px 5px;border-bottom:1px solid var(--line);text-align:center}table.stand th{color:var(--muted);font-size:11px;text-transform:uppercase}table.stand td.t{text-align:left}table.stand .mini{width:18px;height:18px;vertical-align:middle;margin-right:6px}
.status{color:var(--muted);text-align:center;padding:16px;font-size:13px}.foot{color:var(--muted);font-size:11px;text-align:center;margin:18px 0 6px}
</style></head><body><div class="wrap">
<header><h1>&#127954; NHL <span class="p">Analyzer</span></h1><button class="refresh" id="refresh">&#8635; Rafraichir</button></header>
<div class="sub" id="sub"></div>
<div class="search"><input id="q" placeholder="Pose ta question (buteurs, serre, Oilers...)"><button class="ask" id="ask">OK</button></div>
<div class="chips" id="chips" style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px"></div><div id="rep"></div>
<div class="tabs"><button data-v="matchs" class="on">Matchs</button><button data-v="joueurs">Joueurs</button><button data-v="live">Live</button><button data-v="classement">Classement</button></div>
<div id="content"></div>
<div class="foot">Estimations statistiques, le sport reste imprevisible. Donnees : NHL.</div>
</div><script>
var S=__DATA__, vue='matchs';
function norm(s){s=s.toLowerCase();var m={'à':'a','â':'a','ä':'a','é':'e','è':'e','ê':'e','ë':'e','î':'i','ï':'i','ô':'o','ö':'o','û':'u','ù':'u','ü':'u','ç':'c'};var o='';for(var i=0;i<s.length;i++)o+=(m[s[i]]||s[i]);return o;}
function rMatchs(){if(!S.an.length)return '<div class="status">Aucun match aujourd hui.</div>';var h='';S.an.forEach(function(a){var d=S.eq[a.dom],x=S.eq[a.ext];var pd=Math.round(a.pd),pe=100-pd;h+=`<div class="card"><div class="teams"><div class="team"><div class="logo"><img src="${x.logo}"></div><div class="tn">${x.nom}</div><div class="tr">${x.v}-${x.d}-${x.dp}</div></div><div class="vs">@</div><div class="team"><div class="logo"><img src="${d.logo}"></div><div class="tn">${d.nom}</div><div class="tr">${d.v}-${d.d}-${d.dp}</div></div></div><div class="time">${a.heure} (ton heure)</div><div style="display:flex;justify-content:space-between;align-items:center;margin:2px 0 6px"><span style="font-size:17px;font-weight:700">${a.xe}</span><span style="font-size:10px;color:var(--muted);letter-spacing:.5px">BUTS PREVUS</span><span style="font-size:17px;font-weight:700">${a.xd}</span></div><div class="bar"><span class="e" style="width:${pe}%"></span><span class="d" style="width:${pd}%"></span></div><div class="probs"><span>${a.ext} ${pe}%</span><span>${a.dom} ${pd}%</span></div><div style="text-align:center;font-size:11px;color:var(--muted);margin-top:7px">G: ${a.ge?a.ge.nom:'?'}${a.ge&&a.ge.arret?' '+Math.round(a.ge.arret*100)+'%':''} &middot; ${a.gd?a.gd.nom:'?'}${a.gd&&a.gd.arret?' '+Math.round(a.gd.arret*100)+'%':''}</div></div>`;});return h;}
function teamBlock(ab,list){var nm=S.eq[ab]?S.eq[ab].nom:ab;var h='<div style="font-weight:600;font-size:13px;margin:8px 0 4px">'+nm+'</div>';if(!list||!list.length)return h+'<div class="status" style="padding:4px;text-align:left">Donnees joueurs indisponibles</div>';list.forEach(function(p){h+='<div style="padding:5px 2px;border-bottom:1px solid var(--line)"><div style="display:flex;justify-content:space-between;font-size:13px"><span>'+p.nom+'</span><span style="color:var(--muted);font-size:11px">'+(p.poste||'')+'</span></div><div style="font-size:12px;color:var(--muted);margin-top:2px"><span style="color:var(--accent2)">But '+p.but+'%</span> &middot; <span style="color:var(--accent)">Passe '+p.passe+'%</span> &middot; <span style="color:#30a46c">Point '+p.point+'%</span></div></div>';});return h;}
function rJoueurs(){var h='<h2>Chances des joueurs (matchs du soir)</h2>';if(!S.an.length)h+='<div class="status">Aucun match aujourd hui.</div>';S.an.forEach(function(a){h+='<div class="card"><div style="text-align:center;color:var(--muted);font-size:12px;margin-bottom:2px">'+a.ext+' @ '+a.dom+' ('+a.heure+')</div>'+teamBlock(a.ext,a.je)+teamBlock(a.dom,a.jd)+'</div>';});if(S.but&&S.but.length){function t(ti,li){var hh='<h2>'+ti+'</h2>';li.slice(0,10).forEach(function(p,i){hh+='<div class="prow"><div class="rk">'+(i+1)+'</div><img src="'+p.photo+'"><div class="nm">'+p.prenom+' '+p.nom+' <span class="tm">'+p.eq+'</span></div><div class="vl">'+p.val+'</div></div>';});return hh;}h+=t('Meilleurs buteurs (ligue)',S.but)+t('Meilleurs passeurs (ligue)',S.pas);}return h;}
function rClass(){var a=Object.keys(S.eq).map(function(k){return S.eq[k];}).sort(function(x,y){return y.pts-x.pts;});if(!a.length)return '<div class="status">Classement indisponible.</div>';var h='<table class="stand"><tr><th class="t">Equipe</th><th>MJ</th><th>V</th><th>D</th><th>DP</th><th>PTS</th></tr>';a.forEach(function(t){h+=`<tr><td class="t"><img class="mini" src="${t.logo}">${t.nom}</td><td>${t.gp}</td><td>${t.v}</td><td>${t.d}</td><td>${t.dp}</td><td><b>${t.pts}</b></td></tr>`;});return h+'</table>';}
function rLive(){if(!S.live||!S.live.length)return '<div class="status">Aucun match aujourd hui.</div>';var h='';S.live.forEach(function(m){var et=m.etat,lbl,col;if(et==='LIVE'||et==='CRIT'){lbl='EN DIRECT - P'+m.per+(m.clock?' '+m.clock:'');col='#e5484d';}else if(et==='FINAL'||et==='OFF'){lbl='TERMINE';col='var(--muted)';}else{lbl='A venir';col='#9fb0ff';}h+='<div class="card"><div style="display:flex;justify-content:space-between;align-items:center"><div style="font-weight:700;font-size:16px">'+m.ext+' '+m.se+' - '+m.sd+' '+m.dom+'</div><div style="font-size:11px;color:'+col+';font-weight:600">'+lbl+'</div></div>';if(m.goals&&m.goals.length){h+='<div style="margin-top:8px">';m.goals.forEach(function(g){var pa=g.a&&g.a.length?' ('+g.a.join(', ')+')':'';h+='<div style="font-size:12px;color:var(--muted);padding:2px 0">&#127954; P'+g.per+' '+g.t+' <b style="color:var(--fg)">'+g.j+'</b> ['+g.eq+']'+pa+'</div>';});h+='</div>';}else if(et!=='FUT'&&et!=='PRE'){h+='<div style="font-size:12px;color:var(--muted);margin-top:6px">Pas encore de but</div>';}h+='</div>';});return h;}
function render(){document.getElementById('content').innerHTML=vue==='matchs'?rMatchs():vue==='joueurs'?rJoueurs():vue==='live'?rLive():rClass();}
function cites(qn){var t=[];for(var ab in S.eq){norm(S.eq[ab].nom).split(' ').forEach(function(w){if(w.length>=4&&qn.indexOf(w)>=0&&t.indexOf(ab)<0)t.push(ab);});}return t;}
function carte(ab){var t=S.eq[ab],a=null;S.an.forEach(function(x){if(x.dom===ab||x.ext===ab)a=x;});if(!a)return `<b>${t.nom}</b> ne joue pas aujourd hui.`;var p,adv,li;if(a.dom===ab){p=Math.round(a.pd);adv=S.eq[a.ext].nom;li='domicile';}else{p=Math.round(100-a.pd);adv=S.eq[a.dom].nom;li='exterieur';}return `<b>${t.nom}</b> (${li} vs ${adv}, ${a.heure})<br>Forme 10 der : ${t.l10v}V-${t.l10d}D, serie ${t.serie}<br>Attaque ${t.bpm.toFixed(2)} | Defense ${t.bcm.toFixed(2)}<br><b>Proba victoire : ${p}%</b>`;}
function repondre(q){var qn=norm(q);if(qn.indexOf('aide')>=0||qn.trim()==='')return "Essaie : buteurs, passeurs, chance de marquer, match serre, favori, en forme, meilleure attaque/defense, une equipe (Oilers), resume.";var ej=[];S.an.forEach(function(a){[a.dom,a.ext].forEach(function(ab){if(ej.indexOf(ab)<0)ej.push(ab);});});function T(h,r){return '<table>'+h+r+'</table>';}
if(qn.indexOf('chance')>=0||qn.indexOf('possibilite')>=0||qn.indexOf('peut marquer')>=0){var r='';S.but.slice(0,8).forEach(function(p,i){var e=S.eq[p.eq];var pr='?';if(e&&e.gp>0)pr=Math.round((1-Math.exp(-(p.val/e.gp)))*100)+'%';r+=`<tr><td>${i+1}</td><td>${p.nom}</td><td>${p.eq}</td><td>${pr}</td></tr>`;});return T('<tr><th>#</th><th>Joueur</th><th>Eq</th><th>Prob</th></tr>',r);}
if(qn.indexOf('buteur')>=0||qn.indexOf('marqueur')>=0||qn.indexOf('marque')>=0){var r='';S.but.slice(0,10).forEach(function(p,i){r+=`<tr><td>${i+1}</td><td>${p.nom}</td><td>${p.eq}</td><td>${p.val}</td></tr>`;});return T('<tr><th>#</th><th>Joueur</th><th>Eq</th><th>Buts</th></tr>',r);}
if(qn.indexOf('passeur')>=0||qn.indexOf('passe')>=0||qn.indexOf('assist')>=0){var r='';S.pas.slice(0,10).forEach(function(p,i){r+=`<tr><td>${i+1}</td><td>${p.nom}</td><td>${p.eq}</td><td>${p.val}</td></tr>`;});return T('<tr><th>#</th><th>Joueur</th><th>Eq</th><th>PD</th></tr>',r);}
var c=cites(qn);if(c.length)return c.slice(0,3).map(carte).join('<hr>');
if(qn.indexOf('serre')>=0||qn.indexOf('equilibre')>=0||qn.indexOf('proche')>=0){var m=S.an[0];S.an.forEach(function(a){if(Math.abs(a.pd-50)<Math.abs(m.pd-50))m=a;});return `Match le plus serre : ${S.eq[m.ext].nom} @ ${S.eq[m.dom].nom} -> ${Math.round(m.pd)}% / ${Math.round(100-m.pd)}%`;}
if(qn.indexOf('favori')>=0||qn.indexOf('parier')>=0||qn.indexOf('pari')>=0||qn.indexOf('certain')>=0){var m=S.an[0];S.an.forEach(function(a){if(Math.max(a.pd,100-a.pd)>Math.max(m.pd,100-m.pd))m=a;});var fav,p;if(m.pd>=50){fav=S.eq[m.dom].nom;p=Math.round(m.pd);}else{fav=S.eq[m.ext].nom;p=Math.round(100-m.pd);}return `Favori le plus net : ${fav} a ${p}%`;}
if(qn.indexOf('forme')>=0||qn.indexOf('chaud')>=0){if(qn.indexOf('froid')>=0||qn.indexOf('pire')>=0||qn.indexOf('moins')>=0){var w=ej[0];ej.forEach(function(ab){if(S.eq[ab].l10v<S.eq[w].l10v)w=ab;});var t=S.eq[w];return `La moins en forme : ${t.nom} (10 der ${t.l10v}V-${t.l10d}D)`;}var b=ej[0];ej.forEach(function(ab){if(S.eq[ab].l10v>S.eq[b].l10v)b=ab;});var t=S.eq[b];return `La plus en forme : ${t.nom} (10 der ${t.l10v}V-${t.l10d}D, serie ${t.serie})`;}
if(qn.indexOf('attaque')>=0||qn.indexOf('offensif')>=0){var b=ej[0];ej.forEach(function(ab){if(S.eq[ab].bpm>S.eq[b].bpm)b=ab;});return `Meilleure attaque : ${S.eq[b].nom} (${S.eq[b].bpm.toFixed(2)} buts/match)`;}
if(qn.indexOf('defense')>=0||qn.indexOf('encaisse')>=0||qn.indexOf('solide')>=0){var b=ej[0];ej.forEach(function(ab){if(S.eq[ab].bcm<S.eq[b].bcm)b=ab;});return `Meilleure defense : ${S.eq[b].nom} (${S.eq[b].bcm.toFixed(2)} encaisses/match)`;}
if(qn.indexOf('resume')>=0||qn.indexOf('liste')>=0||qn.indexOf('match')>=0||qn.indexOf('soir')>=0){var r='';S.an.forEach(function(a){var fav=a.pd>=50?`${a.dom} ${Math.round(a.pd)}%`:`${a.ext} ${Math.round(100-a.pd)}%`;r+=`<tr><td>${a.ext}</td><td>${a.dom}</td><td>${a.heure}</td><td>${fav}</td></tr>`;});return T('<tr><th>Ext</th><th>Dom</th><th>H</th><th>Favori</th></tr>',r);}
return "Pas compris. Essaie 'aide', une equipe, 'buteurs' ou 'resume'.";}
function go(){document.getElementById('rep').innerHTML=repondre(document.getElementById('q').value);}
document.getElementById('sub').textContent='Mis a jour : '+(S.maj||'');
document.getElementById('ask').onclick=go;
document.getElementById('q').addEventListener('keydown',function(e){if(e.key==='Enter')go();});
document.getElementById('refresh').onclick=function(){location.reload();};
document.querySelectorAll('.tabs button').forEach(function(b){b.onclick=function(){vue=b.dataset.v;document.querySelectorAll('.tabs button').forEach(function(x){x.classList.remove('on');});b.classList.add('on');render();};});
(function(){var pr=[["Match serre","match le plus serre"],["Favori","favori"],["En forme","la plus en forme"],["Buteurs","buteurs"],["Passeurs","passeurs"],["Resume","resume"]];var tms=[];S.an.forEach(function(a){[a.dom,a.ext].forEach(function(ab){if(tms.indexOf(ab)<0)tms.push(ab);});});var h="";pr.forEach(function(p){h+='<button class="ch" data-q="'+p[1]+'">'+p[0]+'</button>';});tms.forEach(function(ab){var nm=S.eq[ab]?S.eq[ab].nom:ab;h+='<button class="ch" data-q="'+nm+'">'+nm+'</button>';});var box=document.getElementById("chips");if(box){box.innerHTML=h;var bs=box.getElementsByClassName("ch");for(var i=0;i<bs.length;i++){bs[i].setAttribute("style","background:var(--panel2);color:var(--fg);border:1px solid var(--line);border-radius:16px;padding:6px 12px;font-size:12px");bs[i].onclick=function(){document.getElementById("q").value=this.getAttribute("data-q");go();};}}})();
(function(){var inp=document.getElementById("q"),cb=document.getElementById("chips");if(inp&&cb){cb.style.display="none";inp.addEventListener("focus",function(){cb.style.display="flex";});inp.addEventListener("blur",function(){setTimeout(function(){cb.style.display="none";},200);});}})();
setInterval(function(){fetch("data.json?t="+Date.now()).then(function(r){return r.json();}).then(function(nd){S=nd;var sb=document.getElementById("sub");if(sb)sb.textContent="Mis a jour : "+(S.maj||"");render();}).catch(function(){});},60000);
render();
</script></body></html>'''

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_GET(self):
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
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Length",str(len(b)))
        self.end_headers()
        self.wfile.write(b)

import sys
if len(sys.argv)>1 and sys.argv[1]=="export":
    open("partage.html","w",encoding="utf-8").write(PAGE.replace("__DATA__",json.dumps(get_data(),ensure_ascii=True)))
    print("partage.html cree !"); sys.exit()
import os
PORT=int(os.environ.get("PORT","8090"))
socketserver.TCPServer.allow_reuse_address=True
print("Serveur lance sur le port",PORT)
with socketserver.TCPServer(("0.0.0.0",PORT),H) as s:
    s.serve_forever()
