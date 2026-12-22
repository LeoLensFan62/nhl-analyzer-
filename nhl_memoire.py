# -*- coding: utf-8 -*-
"""La memoire NHL du site.
1) au demarrage : on reprend la memoire la plus recente (celle du depot, nhl_depart.json, ou celle gardee en base) ;
2) chaque nuit : quand tous les matchs d'une date sont finis, on lit les statistiques publiques de la NHL et on met la memoire a jour ;
3) avant un match : nhl_calcul.py s'en sert pour donner les chances.
Lecture douce : une seule date a la fois, des pauses entre les pages, et rien du tout quand il n'y a rien de nouveau."""
import copy, json, os, threading, time
from datetime import datetime, timedelta, timezone
import nhl_calcul as N
ICI=os.path.dirname(os.path.abspath(__file__))
STATS="https://api.nhle.com/stats/rest/en/"; WEB="https://api-web.nhle.com/v1"
CLE="nc:etat"; VER=2
PAUSE=0.5                 # secondes entre deux pages lues
ATTENTE=20*60             # statistiques pas encore publiees : nouvel essai 20 min plus tard
SECOURS_H=18; ABANDON_H=60   # heures apres le debut du match : feuille de match de secours, puis on passe
FINI=("OFF","FINAL"); ANNULE=("PPD","CNCL","SUSP")
AB={"ARI":"UTA"}
CO_K=3000.0               # correction automatique : prudence (en buts attendus)
SERIES_J,SERIES_E=0.95,0.975   # series eliminatoires : on marque un peu moins (mesure sur 4 saisons de series)
M={"E":None,"R":None,"P":None,"src":"","ok":False,"err":"","t_maj":0.0,"d":None,"pas_avant":0.0,"lus":0,"essais":{},"note":"","dern":[]}
_lk=threading.Lock(); _lkc=threading.Lock()
_o={"getj":None,"kv_get":None,"kv_set":None,"apres":None,"dormir":time.sleep}
def init(**kw): _o.update(kw)
def _log(*a): print("memoire NHL :",*a)
def _ymd(s): return int(str(s)[:10].replace("-",""))
def _iso(n): n=int(n); return "%04d-%02d-%02d"%(n//10000,n//100%100,n%100)
def _ici_ny():
    """Date du jour en Amerique du Nord (les soirees NHL sont datees la-bas)."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("America/New_York")).date().isoformat()
    except Exception: return (datetime.now(timezone.utc)-timedelta(hours=5)).date().isoformat()
# ---------------------------------------------------------------- reprise au demarrage
def _plus_recent(a,b):
    """Des deux copies de la memoire, la plus avancee."""
    if not a: return b
    if not b: return a
    ka=(a.get("date") or 0,a.get("nb") or 0); kb=(b.get("date") or 0,b.get("nb") or 0)
    return a if ka>=kb else b
def charge():
    """Charge reglages, preuve et memoire (une seule fois). -> True si le nouveau calcul peut servir."""
    if M["ok"]: return True
    with _lkc:
        if M["ok"]: return True
        if M["err"] and time.time()-M["t_maj"]<60: return False
        try:
            with open(os.path.join(ICI,"nhl_depart.json"),encoding="utf-8") as f: D=json.load(f)
            dep=N.decompresse(D["etat"]); base=None; M["R"]=D["reglages"]; M["P"]=D.get("preuve")
            try:
                kv=_o["kv_get"](CLE) if _o["kv_get"] else None
                if kv and isinstance(kv[0],dict) and kv[0].get("v")==VER: base=N.decompresse(kv[0]["e"])
            except Exception as e: _log("copie en base illisible",type(e).__name__,str(e)[:80])
            d=_plus_recent(base,dep); M["E"]=N.Etat.importe(d); M["src"]="base" if d is base else "depot"; M["ok"]=True; M["err"]=""
            _log("prete (%s), %d matchs etudies, a jour jusqu'au %s"%(M["src"],M["E"].nb,_iso(M["E"].date)))
        except Exception as e:
            M["err"]=(type(e).__name__+" "+str(e))[:200]; M["t_maj"]=time.time(); _log("illisible",M["err"])
        return M["ok"]
def _relit_base():
    """La base n'etait peut-etre pas joignable au tout debut : on la relit une fois avant d'aller lire la NHL (rien a relire si elle a deja servi)."""
    if M["src"]!="depot" or M.get("relu") or not _o["kv_get"]: return
    M["relu"]=1
    try:
        kv=_o["kv_get"](CLE)
        if kv and isinstance(kv[0],dict) and kv[0].get("v")==VER and (kv[0].get("date") or 0,kv[0].get("nb") or 0)>(M["E"].date,M["E"].nb):
            M["E"]=N.Etat.importe(N.decompresse(kv[0]["e"])); M["src"]="base"; _log("copie en base reprise : %d matchs, a jour jusqu'au %s"%(M["E"].nb,_iso(M["E"].date)))
    except Exception as e: _log("copie en base illisible",type(e).__name__,str(e)[:80])
def sauve():
    E=M["E"]
    if not E or not _o["kv_set"]: return
    an=E.an or 0; _o["kv_set"](CLE,{"v":VER,"date":E.date,"nb":E.nb,"e":N.compresse(E.export((an-1)*10000+901))})
# ---------------------------------------------------------------- lecture des matchs termines
class PasPret(Exception): pass
def _stats(rapport,jour,gt,tri):
    """Un rapport officiel de la NHL pour une date (toutes les pages de 100 lignes)."""
    out=[]; deb=0
    import urllib.parse as U
    while True:
        q=U.urlencode({"isAggregate":"false","isGame":"true","start":deb,"limit":100,"sort":json.dumps([{"property":"gameId","direction":"ASC"},{"property":tri,"direction":"ASC"}],separators=(",",":")),
                       "cayenneExp":'gameDate<="%s 23:59:59" and gameDate>="%s" and gameTypeId=%d'%(jour,jour,gt)})
        j=_o["getj"](STATS+rapport+"?"+q,tries=3,timeout=25); L=j.get("data") or []; out+=L; deb+=len(L); _o["dormir"](PAUSE)
        if not L or deb>=int(j.get("total") or 0) or deb>=3000: return out
def _nom(x):
    if isinstance(x,dict): return str(x.get("default") or "")
    return str(x or "")
def _noms_deroule(j):
    return {r.get("playerId"):((_nom(r.get("firstName"))+" "+_nom(r.get("lastName"))).strip(),r.get("positionCode") or "") for r in j.get("rosterSpots") or [] if r.get("playerId")}
def _ab(t): t=_nom(t).upper(); return AB.get(t,t)
def _equipes(j):
    h,a=j["homeTeam"],j["awayTeam"]; return _ab(h.get("abbrev")),_ab(a.get("abbrev"))
def prepare(g,j,TI,PP,GO):
    """Un match : ce que la memoire attend. g : ligne du programme ; j : deroule ; TI/PP/GO : lignes officielles de ce match (temps de jeu, avantage numerique, gardiens)."""
    W=M["R"]["xg"]; Jx,Ex,Gx=N.lit_deroule(j,W); T=N.totaux(j); noms=_noms_deroule(j); dom,ext=_equipes(j); pt={}
    for x in PP: pt[1 if x.get("homeRoad")=="H" else 0]=float(x.get("ppTimeOnIcePerGame") or 0)
    eqs={}
    for cote,(t,o) in ((1,(dom,ext)),(0,(ext,dom))):
        v=Ex[cote]; eqs[t]=(o,cote,v[3]+v[4]+v[5],v[0]+v[1]+v[2],pt.get(cote,0.0),v[1],v[4])
    jous=[]; tot={}
    for x in TI:
        p=x["playerId"]; e=Jx.get(p) or [0.0]*10; t=T.get(p) or [0,0,0]; pos=x.get("positionCode") or noms.get(p,("",""))[1] or "C"
        if pos=="G": continue
        te,tp,ts=float(x.get("evTimeOnIce") or 0),float(x.get("ppTimeOnIce") or 0),float(x.get("shTimeOnIce") or 0)
        jous.append((p,dom if x.get("homeRoad")=="H" else ext,pos,te,tp,e[0]+e[2],e[1],e[3]+e[5],e[4],e[8],e[9],e[6],e[7]))
        tot[p]=(t[0],t[1],t[2],float(x.get("timeOnIce") or te+tp+ts),x.get("skaterFullName") or noms.get(p,("",))[0])
    gars=[]
    for x in GO:
        q=Gx.get(x["playerId"]) or [0.0,0]; gars.append((x["playerId"],dom if x.get("homeRoad")=="H" else ext,1 if x.get("gamesStarted") else 0,q[0],q[1],x.get("goalieFullName") or noms.get(x["playerId"],("",))[0]))
    return eqs,jous,gars,tot
def _mmss(t):
    try: m,s=str(t).split(":"); return int(m)*60+int(s)
    except Exception: return 0
def secours(b):
    """Statistiques detaillees introuvables : la feuille de match donne le temps de jeu total ; on le partage comme d'habitude pour chaque joueur."""
    TI,GO,PP=[],[],[]; E=M["E"]; S=b.get("playerByGameStats") or {}
    for cle,hr in (("homeTeam","H"),("awayTeam","R")):
        eq=S.get(cle) or {}; s=0.0
        for grp in ("forwards","defense"):
            for x in eq.get(grp) or []:
                t=_mmss(x.get("toi"))
                if t<=0: continue
                p=E.J.get(x["playerId"]); l=p["l"] if p else None; part=0.10
                if l and l[0]>0 and l[1]>0: pp_=l[2]/l[0]*300.0; part=min(0.45,pp_/(pp_+l[1]/l[0]))
                TI.append({"playerId":x["playerId"],"positionCode":x.get("position"),"homeRoad":hr,"evTimeOnIce":t*(1-part)*0.93,"ppTimeOnIce":t*part,"shTimeOnIce":t*(1-part)*0.07,"timeOnIce":t,"skaterFullName":""}); s+=t*part
        PP.append({"homeRoad":hr,"ppTimeOnIcePerGame":s/5.0})
        L=[x for x in eq.get("goalies") or [] if _mmss(x.get("toi"))>0]
        for x in L: GO.append({"playerId":x["playerId"],"homeRoad":hr,"gamesStarted":1 if (x.get("starter") if x.get("starter") is not None else x is max(L,key=lambda z:_mmss(z.get("toi")))) else 0,"goalieFullName":""})
    return TI,PP,GO
def corrige(E):
    """Correction automatique : si, sur toute la saison, on marque un peu plus (ou moins) que prevu -> (buts, passes)."""
    c=E.c; f=lambda e,o: max(0.9,min(1.1,(o+CO_K)/(e+CO_K))); return f(c[0],c[1]),f(c[2],c[3])
def applique(E,g,eqs,jous,gars,tot,R):
    """Ajoute un match a la memoire (et note au passage la justesse de ce que l'on prevoyait)."""
    d=_ymd(g["date"]); an=int(str(g["id"])[:4]); E.saison(an); serie=g.get("gt")==3
    if not serie and len(eqs)==2:
        try:
            C={t:N.contexte(E,t,v[0],v[1],d,R) for t,v in eqs.items()}
            for x in jous:
                lb,la,_i=N.joueur(E,x[0],x[2],C[x[1]],R); z=tot.get(x[0]) or (0,0); c=E.c; c[0]+=lb; c[1]+=z[0]; c[2]+=la; c[3]+=z[1]
        except Exception as e: _log("bilan du match impossible",type(e).__name__,e)
    E.maj(an,d,eqs,jous,gars,R,int(g["id"]),tot)
def programme(jour):
    """Les matchs officiels d'une date -> (liste, prochaine date avec des matchs)."""
    j=_o["getj"](WEB+"/score/"+jour,tries=3,timeout=20); L=[]
    for g in j.get("games") or []:
        if g.get("gameType") not in (2,3) or not g.get("id"): continue
        L.append({"id":int(g["id"]),"gt":int(g["gameType"]),"etat":g.get("gameState") or "","ps":g.get("gameScheduleState") or "OK","utc":g.get("startTimeUTC") or "","date":jour,"dom":_ab((g.get("homeTeam") or {}).get("abbrev")),"ext":_ab((g.get("awayTeam") or {}).get("abbrev"))})
    return L,(j.get("nextDate") or "")[:10]
def _age_h(g):
    try: return (datetime.now(timezone.utc)-datetime.fromisoformat(g["utc"].replace("Z","+00:00"))).total_seconds()/3600.0
    except Exception: return 0.0
def lit_date(jour,L):
    """Lit tous les matchs d'une date (deja tous finis) et les ajoute a une COPIE de la memoire, remise en place seulement si tout va bien."""
    E=M["E"]; R=M["R"]; deja=set(E.vus); L=[g for g in L if g["id"] not in deja]
    if not L: return 0
    TI,PP,GO={},{},{}; gts=sorted({g["gt"] for g in L})
    def lit(D,rap,tri):
        for gt in gts:
            for x in _stats(rap,jour,gt,tri): D.setdefault(int(x["gameId"]),[]).append(x)
    lit(PP,"team/powerplay","teamId")      # une seule petite page : si les chiffres ne sont pas encore publies, on n'ouvre pas les autres
    tot=sum(1 for g in L if len(PP.get(g["id"]) or [])<2 and _age_h(g)<SECOURS_H)
    if tot: raise PasPret("%d match%s du %s pas encore publie%s"%(tot,"s" if tot>1 else "",jour,"s" if tot>1 else ""))
    lit(GO,"goalie/summary","playerId"); lit(TI,"skater/timeonice","playerId")
    lots=[]; attend=0
    for g in sorted(L,key=lambda g:g["id"]):
        i=g["id"]; ti,pp,go=TI.get(i) or [],PP.get(i) or [],GO.get(i) or []; age=_age_h(g)
        if len(ti)<34 or len(pp)<2 or len(go)<2:
            if age<SECOURS_H: attend+=1; continue
            try: ti,pp,go=secours(_o["getj"](WEB+"/gamecenter/%d/boxscore"%i,tries=2,timeout=20)); _log("feuille de match de secours",i)
            except Exception as e:
                if age<ABANDON_H: attend+=1; continue
                _log("match laisse de cote",i,type(e).__name__); continue
            if len(ti)<30 or len(go)<2:
                if age<ABANDON_H: attend+=1
                continue
        lots.append((g,ti,pp,go))
    if attend: raise PasPret("%d match%s du %s pas encore publie%s"%(attend,"s" if attend>1 else "",jour,"s" if attend>1 else ""))
    E2=copy.deepcopy(E); n=0
    for g,ti,pp,go in lots:
        try:
            j=_o["getj"](WEB+"/gamecenter/%d/play-by-play"%g["id"],tries=3,timeout=25); _o["dormir"](PAUSE); x=prepare(g,j,ti,pp,go); j=None
        except Exception as e:
            if _age_h(g)<ABANDON_H: raise PasPret("deroule du match %d illisible (%s)"%(g["id"],type(e).__name__))
            _log("deroule laisse de cote",g["id"],type(e).__name__); continue
        applique(E2,g,x[0],x[1],x[2],x[3],R); n+=1
    M["E"]=E2; M["lus"]+=n; M["dern"]=[jour,n]; return n
def maj():
    """Appelee toutes les 10 min par le robot : avance d'une date a la fois ; ne lit rien s'il n'y a rien a faire."""
    if not charge() or time.time()<M["pas_avant"]: return
    if not _lk.acquire(blocking=False): return
    try:
        _relit_base(); auj=_ici_ny(); neuf=0
        if M["d"] is None: M["d"]=(datetime.fromisoformat(_iso(M["E"].date))-timedelta(days=2)).date().isoformat()     # (les 2 derniers jours sont revus : un match a pu manquer)
        for _tour in range(40):
            jour=M["d"]
            if jour>auj: M["pas_avant"]=time.time()+1800; M["note"]="a jour"; break
            L,suite=programme(jour); _o["dormir"](PAUSE); vrais=[g for g in L if g["ps"] not in ANNULE]; reste=[g for g in vrais if g["etat"] not in FINI and _age_h(g)<ABANDON_H]
            if reste:      # soiree pas finie : on revient plus tard (sans rien lire entre-temps)
                deb=min(_age_h(g) for g in reste); M["pas_avant"]=time.time()+(max(600,min(7200,(2.4-deb)*3600)) if deb<2.4 else 600); M["note"]="attend la fin des matchs du "+jour; break
            finis=[g for g in vrais if g["etat"] in FINI]
            try: n=lit_date(jour,finis)
            except PasPret as e: M["pas_avant"]=time.time()+ATTENTE; M["note"]=str(e); break
            if n: neuf+=n; _log("%s : %d match%s lu%s"%(jour,n,"s" if n>1 else "","s" if n>1 else "")); M["t_maj"]=time.time(); sauve()
            if not suite or suite<=jour: M["pas_avant"]=time.time()+6*3600; M["note"]="pas de prochain match annonce"; break
            M["d"]=suite
        M["err"]=""
        if neuf and _o["apres"]:
            try: _o["apres"]()
            except Exception as e: _log("apres mise a jour",type(e).__name__,e)
    except Exception as e:
        M["err"]=(type(e).__name__+" "+str(e))[:200]; M["pas_avant"]=time.time()+900; _log("mise a jour reportee",M["err"])
    finally: _lk.release()
def etat():
    """Pour le diagnostic."""
    E=M["E"]
    return {"ok":M["ok"],"source":M["src"],"matchs":E.nb if E else 0,"jusqu_au":_iso(E.date) if E and E.date else "","joueurs":len(E.J) if E else 0,"lus_depuis_demarrage":M["lus"],"attend":M["note"],"erreur":M["err"],
            "correction":[round(x,3) for x in corrige(E)] if E else None,"prochaine_lecture_min":max(0,int((M["pas_avant"]-time.time())/60)) if M["pas_avant"] else 0}
