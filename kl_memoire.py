# -*- coding: utf-8 -*-
"""La memoire KHL, Liiga et Ligue Magnus du site (meme idee que nhl_memoire.py).
1) au demarrage : on reprend la memoire la plus recente (celle du depot, kl_depart.json, ou celle gardee en base) ;
2) le lendemain des matchs : on lit les feuilles des matchs termines, une par une, avec une pause, et on met la memoire a jour ;
3) les matchs du jour ne sont jamais lus avant le lendemain : les % d'avant match ne bougent donc plus une fois le match commence."""
import copy, json, os, threading, time
from datetime import datetime, timedelta, timezone
import kl_calcul as K
ICI=os.path.dirname(os.path.abspath(__file__)); LGS=("khl","liiga","magnus"); NOM={"khl":"KHL","liiga":"Liiga","magnus":"Ligue Magnus"}
UA={"User-Agent":"Mozilla/5.0 (compatible; HockeyAnalyzer/1.0)","Accept":"application/json"}
KHL_FEUILLE="https://khl.api.webcaster.pro/api/khl_mobile/event_v2.json"
PAUSE=0.7; ABANDON_J=3; PANNE_J=12      # secondes entre deux feuilles ; jours apres lesquels un match est compte sans ses joueurs (feuille vide ; source qui ne repond plus)
M={lg:{"E":None,"P":None,"src":"","ok":False,"err":"","t":0.0,"pas_avant":0.0,"lus":0,"sans":0,"note":""} for lg in LGS}
_lk={lg:threading.Lock() for lg in LGS}; _lkc=threading.Lock(); _dep={}
_o={"req":None,"kv_get":None,"kv_set":None,"apres":None,"jeux":{},"feuille":{},"dormir":time.sleep}
def init(**kw): _o.update(kw)
def _log(lg,*a): print("memoire",NOM[lg],":",*a)
def _cle(d): return (d.get("date") or "",d.get("nb") or 0)
def charge(lg):
    """Charge la memoire et la preuve d'une ligue (une seule fois). -> True si le nouveau calcul peut servir."""
    m=M[lg]
    if m["ok"]: return True
    with _lkc:
        if m["ok"]: return True
        if m["err"] and time.time()-m["t"]<60: return False
        try:
            if not _dep:
                with open(os.path.join(ICI,"kl_depart.json"),encoding="utf-8") as f: _dep.update(json.load(f))
            d=K.decompresse(_dep[lg]["etat"]); m["P"]=_dep[lg].get("preuve"); m["src"]="depot"; b=_base(lg)
            if b and _cle(b)>_cle(d): b.update(C=d["C"],P=d["P"],L=d["L"],A=d.get("A")); b.setdefault("S",d.get("S")); d=b; m["src"]="base"      # reglages : ceux du depot ; niveaux : les plus recents
            m["E"]=K.Memoire.importe(d); m["ok"]=True; m["err"]=""; _dep.pop(lg,None)
            _log(lg,"prete (%s), %d matchs etudies, a jour jusqu'au %s"%(m["src"],m["E"].nb,m["E"].date))
        except Exception as e: m["err"]=(type(e).__name__+" "+str(e))[:200]; m["t"]=time.time(); _log(lg,"illisible",m["err"])
        return m["ok"]
def _base(lg):
    if not _o["kv_get"]: return None
    try:
        kv=_o["kv_get"]("kl:"+lg)
        if kv and isinstance(kv[0],dict) and kv[0].get("v")==K.VER: return K.decompresse(kv[0]["e"])
    except Exception as e: _log(lg,"copie en base illisible",type(e).__name__,str(e)[:80])
    return None
def _relit_base(lg):
    """La base n'etait peut-etre pas joignable au tout debut : on la relit une fois avant d'aller lire les feuilles."""
    m=M[lg]
    if m["src"]!="depot" or m.get("relu"): return
    m["relu"]=1; b=_base(lg); E=m["E"]
    if b and _cle(b)>(E.date,E.nb): b.update(C=E.C,P=E.P,L=E.L,A=E.A); b.setdefault("S",E.S); m["E"]=K.Memoire.importe(b); m["src"]="base"; _log(lg,"copie en base reprise : %d matchs, a jour jusqu'au %s"%(b["nb"],b["date"]))
def sauve(lg):
    E=M[lg]["E"]
    if E and _o["kv_set"]: _o["kv_set"]("kl:"+lg,{"v":K.VER,"date":E.date,"nb":E.nb,"e":K.compresse(dict(E.export(),A=None))})      # les arbres viennent toujours du depot
# ---------------------------------------------------------------- lire une feuille
class PasPret(Exception): pass
def lit_khl(j):
    """Feuille KHL -> [(0 si domicile sinon 1, numero, D, buts, passes, tirs, minutes, nom)]"""
    e=j.get("event",j); no={}; L=[]; B={}; A={}; ids={}
    for c,k in ((0,"team_a"),(1,"team_b")):
        t=e.get(k) or {}; ids[str(t.get("id"))]=c
        for p in t.get("players") or []:
            p=p.get("player",p); m={x.get("id"):x.get("val") for x in p.get("match_stats") or []}; no[(c,str(p.get("shirt_number")))]=p.get("id"); L.append((c,p.get("id"),(p.get("role_key") or "?")[0],m.get("shots") or 0,float(m.get("toi") or 0),p.get("name") or ""))
    for g in e.get("goals") or []:
        a=g.get("author") or {}
        if (g.get("status_abbr") or "")=="SO" or g.get("period") is None: continue      # tirs au but
        c=ids.get(str(a.get("team_id")),1); q=no.get((c,str(a.get("shirt_number")))); B[q]=B.get(q,0)+1
        for x in g.get("assistants") or []: q=no.get((c,str(x.get("shirt_number")))); A[q]=A.get(q,0)+1
    return [(c,p,1 if r=="d" else 0,B.get(p,0),A.get(p,0),sh,round(tl,2),nom) for c,p,r,sh,tl,nom in L if r!="g" and tl>0 and p]
def compo_liiga(j):
    """Composition d'un match Liiga : [(0 si domicile sinon 1, numero, D, ligne, nom)]"""
    return [(c,p.get("id"),1 if "DEFENSEMAN" in (p.get("role") or "") else 0,int(p["line"]),p.get("lastName") or "") for c,k in ((0,"homeTeamPlayers"),(1,"awayTeamPlayers")) for p in j.get(k) or []
            if p.get("id") and p.get("line") and p.get("role") and p.get("role")!="GOALIE" and not (p.get("injured") or p.get("suspended") or p.get("removed"))]
def lit_liiga(j,g):
    """Feuille Liiga (qui jouait, dans quelle ligne) + ligne du programme (qui a marque)."""
    B={}; A={}
    for k in ("homeTeam","awayTeam"):
        for e in (g.get(k) or {}).get("goalEvents") or []:
            T=e.get("goalTypes") or []
            if "VL" in T or "RL0" in T: continue      # tirs au but
            q=e.get("scorerPlayerId"); B[q]=B.get(q,0)+1
            for q in e.get("assistantPlayerIds") or []: A[q]=A.get(q,0)+1
    return [(c,p,D,B.get(p,0),A.get(p,0),None,l,nom) for c,p,D,l,nom in compo_liiga(j)]
def _feuille(lg,g):
    f=_o["feuille"].get(lg)
    if f: j=f(g)
    else:
        r=_o["req"].get(KHL_FEUILLE,params={"id":g["id"],"locale":"en"},headers=UA,timeout=30)
        if r.status_code!=200: raise PasPret("HTTP %d"%r.status_code)
        j=r.json()
    if lg=="magnus": return j      # deja dans la bonne forme (magnus.lit)
    return lit_khl(j) if lg=="khl" else lit_liiga(j,g["brut"])
# ---------------------------------------------------------------- mise a jour
def maj(lg):
    """Appelee toutes les 15 min par le robot : lit les matchs des jours passes qui manquent ; ne lit rien s'il n'y a rien de nouveau."""
    m=M[lg]
    if not charge(lg) or time.time()<m["pas_avant"]: return 0
    if not _lk[lg].acquire(blocking=False): return 0
    try:
        _relit_base(lg); J=_o["jeux"][lg]()
        if not J: m["pas_avant"]=time.time()+600; m["note"]="programme pas encore lu"; return 0
        auj=J["auj"]; E=m["E"]; vus={str(x) for x in E.vus}; deb=(datetime.fromisoformat(E.date)-timedelta(days=4)).date().isoformat() if E.date else "2000"
        L=sorted([g for g in J["L"] if deb<=g["jour"]<auj and str(g["id"]) not in vus and (g["fini"] or g["jour"]>=(datetime.fromisoformat(auj)-timedelta(days=ABANDON_J)).date().isoformat())],key=lambda g:(g["jour"],g["t"] or 0))
        n=0; E2=None
        for g in L:
            if not g["fini"]:      # match reporte ou source en retard : on n'attend pas plus d'un jour
                if g["jour"]>=(datetime.fromisoformat(auj)-timedelta(days=1)).date().isoformat(): m["note"]="attend la fin d'un match du "+g["jour"]; m["pas_avant"]=time.time()+1800; break
                continue
            try: P=_feuille(lg,g)
            except Exception as e: P=None; err=type(e).__name__+" "+str(e)[:60]; lim=PANNE_J
            else: err="feuille incomplete"; lim=ABANDON_J
            if not P or len(P)<30:
                if K.jours(auj,g["jour"])<lim: m["note"]="feuille du match %s pas prete (%s)"%(g["id"],err); m["pas_avant"]=time.time()+1200; break
                P=None; m["sans"]+=1; _log(lg,"match compte sans ses joueurs",g["id"],err)
            if E2 is None: E2=copy.deepcopy(E)
            E2.ajoute(g["an"],g["jour"],g["id"],g["h"],g["a"],g["gh"],g["ga"],P,g.get("xh"),g.get("xa")); n+=1; _o["dormir"](PAUSE)
        else: m["note"]="a jour"; m["pas_avant"]=time.time()+1500
        if n:
            m["E"]=E2; m["lus"]+=n; m["t"]=time.time(); _log(lg,"%d match%s lu%s, a jour jusqu'au %s"%(n,"s" if n>1 else "","s" if n>1 else "",E2.date)); sauve(lg)
            if _o["apres"]: _o["apres"](lg)
        m["err"]=""; return n
    except Exception as e: m["err"]=(type(e).__name__+" "+str(e))[:200]; m["pas_avant"]=time.time()+900; _log(lg,"mise a jour reportee",m["err"]); return 0
    finally: _lk[lg].release()
def tour():
    for lg in LGS: maj(lg)
def etat(lg):
    """Pour le diagnostic."""
    m=M[lg]; E=m["E"]
    return {"ok":m["ok"],"source":m["src"],"matchs":E.nb if E else 0,"jusqu_au":E.date if E else "","joueurs":len(E.J) if E else 0,"lus_depuis_demarrage":m["lus"],"sans_joueurs":m["sans"],"attend":m["note"],"erreur":m["err"]}
