# -*- coding: utf-8 -*-
"""Analyse d'un match NHL avec la memoire (nhl_memoire.py) et le calcul appris (nhl_calcul.py) :
qui va jouer, le gardien probable, les chances de chaque joueur, la chance de victoire, les pepites, les risques,
et le calcul explique etape par etape. Les chances d'un joueur sont donnees « s'il joue »."""
import copy, json, math, threading, time
from datetime import datetime, timedelta, timezone
import nhl_calcul as N, nhl_memoire as MM
# outils passes par serveur.py : effectif(equipe) -> {id:{n,p}} ou None ; blesses() -> {equipe:{...}} ; bless_de(liste,nom) ; compo(match) -> {equipe:set(ids)} ou None ; scores(xd,xe) ; kv_get, kv_set, kv_vide
_h={"effectif":None,"blesses":None,"bless_de":None,"cle":None,"absent":(),"doute":{},"compo":None,"scores":None,"kv_get":None,"kv_set":None,"kv_vide":None}
def init(**kw): _h.update(kw)
JOUE=(0.94,0.29,0.20,0.18,0.15,0.11,0.06)      # chance de jouer selon le nombre de matchs de son equipe manques (mesure sur 2 saisons)
ECHANGE=0.80                                    # joueur qui vient de changer d'equipe
TRIO=("1er trio","2e trio","3e trio","4e trio"); PAIRE=("1re paire","2e paire","3e paire")
NOMS=("but","passe","point","p2")
def _r1(v): return round(float(v),1)
def _p(l): return 100.0*(1.0-math.exp(-l))
def _p2(l): return 100.0*(1.0-math.exp(-l)*(1.0+l))
def pret(): return bool(MM.M["ok"] and MM.M["E"] is not None)
# ---------------------------------------------------------------- la memoire a la bonne saison
_sais={"k":None,"E":None}; _lks=threading.Lock()
def memoire(an):
    """La memoire, avec l'oubli partiel de la saison passee si ce match ouvre une nouvelle saison."""
    E=MM.M["E"]
    if E.an is None or an is None or an<=E.an: return E
    k=(id(E),E.nb,an)
    with _lks:
        if _sais["k"]!=k: E2=copy.deepcopy(E); E2.saison(an); _sais.update(k=k,E=E2)
        return _sais["E"]
# ---------------------------------------------------------------- composition officielle
def composition(j):
    """Deroule officiel d'un match -> {equipe: {joueurs}} quand la feuille de match est deposee (20 joueurs par equipe), sinon None.
    (Avant, la NHL donne tout l'effectif : 22 ou 23 noms par equipe, ce n'est pas encore la composition.)"""
    T={(j.get(c) or {}).get("id"):MM._ab((j.get(c) or {}).get("abbrev")) for c in ("homeTeam","awayTeam")}; S={}
    for s in j.get("rosterSpots") or []:
        if s.get("teamId") in T and s.get("playerId"): S.setdefault(T[s["teamId"]],set()).add(int(s["playerId"]))
    return S if len(S)==2 and all(17<=len(v)<=20 for v in S.values()) else None
# ---------------------------------------------------------------- qui va jouer ?
def _statut(BL,eq,nom):
    """Blessure connue -> (absent, chance de jouer, texte)."""
    b=_h["bless_de"]((BL or {}).get(eq) or {},nom) if BL and _h["bless_de"] and nom else None
    if not b: return False,1.0,""
    s=_h["cle"](b.get("s")) if _h["cle"] else str(b.get("s") or "").lower(); t=(str(b.get("s") or "")+(" ("+str(b.get("lieu"))+")" if b.get("lieu") else ""))[:80]
    if any(s.startswith(x) for x in _h["absent"]): return True,0.0,t
    return False,_h["doute"].get(s,0.75),t
def effectif(E,eq,D,BL=None,ROS=None,OFF=None):
    """Tous les joueurs de champ qui peuvent jouer pour cette equipe, avec leur chance de jouer."""
    dts=sorted({d for d,_g in E.eqp(eq)["g"]}); debut=(E.an or D//10000)*10000+901; neuf=not any(d>=debut for d in dts); L=[]; vus=set()
    def ajoute(pid,p,nom,pos,ech):
        ab,dou,txt=_statut(BL,eq,nom); mq=sum(1 for d in dts if d>(p["d"] if p else 0)); 
        if OFF is not None: pj=0.98 if pid in OFF else 0.02; ab=False if pid in OFF else ab
        elif ab: pj=0.0
        elif ech: pj=ECHANGE*dou if p and p["d"] and N.jours(D,p["d"])<=14 else (0.38*dou if neuf else 0.10)
        elif not p: pj=0.05
        elif neuf: pj=(0.94 if mq==0 else 0.38)*dou
        else: pj=JOUE[min(mq,6)]*(dou if mq==0 else 1.0)
        L.append({"id":pid,"p":p,"nom":nom,"pos":pos,"D":1 if pos=="D" else 0,"pj":pj,"mq":mq if not ech else 0,"ab":ab,"bl":txt,"dou":dou,"ech":ech}); vus.add(pid)
    for pid,p in list(E.J.items()):
        if p["e"]!=eq or N.jours(D,p["d"])>420: continue
        r=(ROS or {}).get(pid)
        if ROS is not None and r is None and not (OFF and pid in OFF): continue      # plus dans l'effectif : echange, ligue mineure...
        ajoute(pid,p,(r or {}).get("n") or p.get("nm") or "?",p["p"],False)
    for pid,r in (ROS or {}).items():
        if pid in vus or str(r.get("p") or "")=="G": continue
        p=E.J.get(pid)
        if not p and not (OFF and pid in OFF): continue                               # jamais vu en NHL : rien a dire de lui
        ajoute(pid,p,r.get("n") or (p or {}).get("nm") or "?",(p or {}).get("p") or r.get("p") or "C",True)
    return L
def alignement(L,min_=14):
    """Les 18 joueurs les plus probables (12 attaquants et 6 defenseurs en general, 11 et 7 parfois)."""
    k=lambda x:-(x["pj"]*(max(4.0,x["mi"])/15.0)**0.3); F=sorted([x for x in L if not x["D"] and x["pj"]>0],key=k); D=sorted([x for x in L if x["D"] and x["pj"]>0],key=k); f,d=F[:12],D[:6]
    if len(D)>6 and len(F)>=12 and D[6]["pj"]>=0.9 and F[11]["pj"]<0.6: f,d=F[:11],D[:7]
    elif len(D)>=6 and len(F)>12 and F[12]["pj"]>=0.9 and D[5]["pj"]<0.6: f,d=F[:13],D[:5]
    return f,d
# ---------------------------------------------------------------- gardien probable
def gardien(E,eq,D,R,BL=None,ROS=None,OFF=None,entre=()):
    """[(gardien, chance de commencer)]. entre : dates des matchs que l'equipe joue avant celui-ci et qu'on n'a pas encore vus."""
    q=[list(z) for z in E.eqp(eq)["g"]]; sc=[(1.0,q)]
    for j in sorted(entre)[:3]:      # le titulaire de demain depend de celui de ce soir : on suit les 2 possibilites
        nv=[]
        for w,q_ in sc:
            for p,v in N.titulaires(E,eq,j,R,q_)[:2]: nv.append((w*v,(q_+[[j,p]])[-14:]))
        s=sum(w for w,_q in nv); sc=[(w/s,q_) for w,q_ in nv] if s>0 else sc
    T={}
    for w,q_ in sc:
        for p,v in N.titulaires(E,eq,D,R,q_): T[p]=T.get(p,0.0)+w*v
    def libre(p):
        if OFF is not None and any(x in OFF for x in T): return p in OFF
        if ROS is not None and p not in ROS and any(x in ROS for x in T): return False
        return not _statut(BL,eq,(E.G.get(p) or [0,0,0,""])[3])[0]
    ok={p:v for p,v in T.items() if libre(p)} or T; s=sum(ok.values())
    return sorted(((p,v/s) for p,v in ok.items()),key=lambda z:-z[1]) if s>0 else []
def _fiche_gardien(E,eq,T,cl,b2b):
    if not T: return None
    p,v=T[0]; g=E.G.get(p) or [0,0,0,""]; q=E.eqp(eq)["g"]; nb={}
    for _d,x in q: nb[x]=nb.get(x,0)+1
    s=next((x for x in (cl or {}).get("gk") or [] if str(x.get("id"))==str(p)),None); un=(cl or {}).get("g") or {}
    n1=max(nb,key=nb.get) if nb else p; o={"nom":g[3] or (s or {}).get("nom") or "?","id":p,"p":int(round(100*v)),"q":_r1(100*(E.gk(p)-1)),"rp":1 if n1!=p and nb.get(p,0)*2<=nb.get(n1,0) else 0,"b2b":1 if b2b else 0,"sur":1}
    if s and s.get("sa"): o["arret"]=round(float(s["sv"])/float(s["sa"]),4)
    elif un and un.get("nom") and _h["cle"] and _h["cle"](un["nom"])==_h["cle"](o["nom"]): o["arret"]=un.get("arret"); o["gaa"]=un.get("gaa")
    return o
# ---------------------------------------------------------------- un joueur : ses chances, et le calcul etape par etape
ETAPES=(("tal","niv"),("role","role"),("eq","eq"),("def","def"),("gar","gard"),("dom","lieu"),("fat","fat"))
def joueur(x,C,R,serie,cp=False):
    """x : ligne de effectif() deja completee (lb, la, I). -> le dictionnaire envoye a la page."""
    p=x["p"]; I=x["I"]; lb,la=x["lb"],x["la"]; t=p["t"] if p else [0]*6; m=t[0]; v=[_p(lb),_p(la),_p(lb+la),_p2(lb+la)]
    fb,fa,fp=int(round(v[0])),int(round(v[1])),int(round(v[2])); fp=max(fb,fa,min(fp,fb+fa)); o={"nom":x["nom"],"id":x["id"],"poste":x["poste"],"but":fb,"passe":fa,"point":fp,"p2":int(round(v[3])),"x":[_r1(z) for z in v]}
    # son depart : sa moyenne de la saison (ce que tout le monde voit), puis chaque etape du calcul
    if m>0: mb,ma=t[1]/m,t[2]/m; o["b0"]=[int(round(_p(mb))),int(round(_p(ma))),int(round(_p(mb+ma))),int(round(_p2(mb+ma)))]
    else: mb,ma=None,None; o["b0"]=[fb,fa,fp,o["p2"]]
    eb,ea=N.effets(I,C,R["but"]),N.effets(I,C,R["passe"]); fx=[]; a=[_p(mb),_p(ma),_p(mb+ma)] if m>0 else None; b_,a_=1.0,1.0
    for k,z in ETAPES:
        b_*=eb[z]; a_*=ea[z]; n_=[_p(b_),_p(a_),_p(b_+a_)]
        if a is not None:
            r=[round(min(9.0,n_[i]/a[i]),3) if a[i]>0.5 else 1.0 for i in range(3)]
            if max(abs(z_-1) for z_ in r)>=0.01: fx.append([k]+r)
        a=n_
    r=[round(v[i]/a[i],3) if a[i]>0.5 else 1.0 for i in range(3)]
    if max(abs(z_-1) for z_ in r)>=0.01: fx.append(["ser" if serie else "auto"]+r)
    o["fx"]=fx
    # confiance du calcul
    cf=3.0; w=[]; n=p["n"] if p else 0
    if n<10: cf-=1.5; w.append("gp")
    elif n<25: cf-=1.0; w.append("gp")
    if x["mq"]>=1 and not cp: cf-=1.0; w.append("mq"); o["mq"]=x["mq"]
    if x["bl"] and not x["ab"]: o["bl"]=x["bl"]; cf-=1.0 if x["dou"]<0.9 and not cp else 0.0; w+=["bl"] if x["dou"]<0.9 and not cp else []
    if x["ech"]: cf-=0.5; w.append("eq")
    if abs(math.log(max(0.2,eb["role"]*0.4+ea["role"]*0.6)))>=0.12: cf-=0.5; w.append("role")
    o["cf"]=2 if cf>=2.5 else (1 if cf>=1.5 else 0)
    if w: o["cfr"]=w
    # de quoi l'expliquer
    o["pj"]=int(round(100*x["pj"])); o["n"]=n; o["ro"]=[_r1(I["te"]),_r1(I["teL"]),_r1(I["sh"]*C["tp"]),_r1(I["shL"]*C["tp"])]      # minutes attendues ce soir : egalite (et d'habitude), avantage numerique (et d'habitude)
    if p and m>0:
        o["ts"]=[t[1],t[3],m,t[2]]; o["oc"]=_r1(t[5]); h=p["h"]
        if len(h)>=3:
            o["f5"]=[len(h),sum(z[1] for z in h),sum(z[2] for z in h),sum(z[1]+z[2] for z in h),sum(z[3] for z in h)]
            if m>=5: o["tm"]=[int(round(sum(z[4] for z in h)/len(h))),int(round(t[4]/m))]
    return o
def _autre(x):
    """Joueur hors des 18 probables : un % quand meme (s'il jouait), pour l'affichage."""
    lb,la=x["lb"],x["la"]; v=[_p(lb),_p(la),_p(lb+la),_p2(lb+la)]; fb,fa,fp=int(round(v[0])),int(round(v[1])),int(round(v[2])); t=x["p"]["t"] if x["p"] else [0]
    o={"nom":x["nom"],"id":x["id"],"poste":"Def" if x["D"] else "Att","mj":int(t[0]),"but":fb,"passe":fa,"point":max(fb,fa,min(fp,fb+fa)),"p2":int(round(v[3])),"rs":1,"pj":int(round(100*x["pj"]))}
    if x["ab"]: o["ab"]=1; o["bl"]=x["bl"]; o["si"]=[o[k] for k in NOMS]; o.update(but=None,passe=None,point=None,p2=None)
    elif x["bl"]: o["bl"]=x["bl"]
    if x["mq"]: o["mq"]=x["mq"]
    return o
# ---------------------------------------------------------------- pepites : petite moyenne de saison, mais chance nettement plus haute ce soir
PEP_B={0:(5.0,20.0),1:(8.0,25.0),2:(12.0,35.0)}; PEP_X,PEP_P=1.25,3.0
PEP_L={"tal":"mieux que ses stats de la saison","role":"joue plus que d'habitude","eq":"son équipe crée beaucoup d'occasions","def":"défense adverse perméable","gar":"gardien adverse battable","dom":"à domicile","fat":"adversaire fatigué"}
def pepites(L):
    out={}
    for i,(nom,c) in enumerate((("but","b"),("passe","a"),("point","p"))):
        top={x["id"] for x in sorted(L,key=lambda x:-x["x"][i])[:4]}; lo,hi=PEP_B[i]; best=None
        for x in L:
            m=(x.get("ts") or [0,0,0])[2]
            if m<8 or x["id"] in top or x.get("ab"): continue
            b=x["_b"][i]; v=x["x"][i]
            if lo<=b<hi and v>=b*PEP_X and v>=b+PEP_P and (best is None or v>best[0]): best=(v,b,x)
        if best:
            v,b,x=best; z=sorted([f for f in x["fx"] if f[1+i]>=1.03 and f[0] in PEP_L],key=lambda f:-f[1+i])[:3]
            out[c]={"id":x["id"],"nom":x["nom"],"v":int(round(b)),"q":x[nom],"why":[PEP_L[f[0]] for f in z]}
    return out or None
# ---------------------------------------------------------------- le match complet
def _buts_neutres(C): return dict(C,gk=0.0,b2b=0.0,b2bo=0.0)
def _calendrier(E,eq,D,cal):
    """Les matchs officiels de l'equipe entre la memoire et ce soir (pas encore lus) et le nombre de jours depuis le dernier."""
    d1=E.eqp(eq)["d1"]; js=sorted({MM._ymd(j) for j,a,b in cal or () if j and eq in (a,b)}); js=[j for j in js if d1<j<D]; der=max([d1]+js); return js,(N.jours(D,der) if der else 9)
def analyse(dom,ext,gid,nuit,gt,cl=None,cal=None,BL=None):
    """-> dictionnaire du match (memes cles que l'ancien calcul), ou None si on ne peut pas."""
    if not pret(): return None
    an=int(str(gid)[:4]); E=memoire(an); R=MM.M["R"]; D=MM._ymd(nuit); cl=cl or {}; serie=gt==3; h=_h
    if dom not in E.E or ext not in E.E: return None
    OFFS=h["compo"](gid) if h["compo"] else None; ROS={t:(h["effectif"](t) if h["effectif"] else None) for t in (dom,ext)}; OF={t:(OFFS or {}).get(t) for t in (dom,ext)}
    js,rep={},{}
    for t in (dom,ext): js[t],rep[t]=_calendrier(E,t,D,cal)
    G={t:gardien(E,t,D,R,BL,ROS[t],OF[t],js[t]) for t in (dom,ext)}
    C={dom:N.contexte(E,dom,ext,1,D,R,G[ext],rep[dom],rep[ext]),ext:N.contexte(E,ext,dom,0,D,R,G[dom],rep[ext],rep[dom])}
    cb,ca=MM.corrige(E); f=MM.SERIES_J if serie else 1.0; co=(cb*f,ca*f); S={}; pre={}; manque=0
    for t in (dom,ext):
        L=effectif(E,t,D,BL,ROS[t],OF[t])
        for x in L: lb,la,I=N.joueur(E,x["id"],x["pos"],C[t],R); x.update(lb=lb*co[0],la=la*co[1],I=I,mi=I["te"]+I["sh"]*C[t]["tp"])
        fw,df=alignement(L); fw.sort(key=lambda x:-x["mi"]); df.sort(key=lambda x:-x["mi"])
        for i,x in enumerate(fw): x["poste"]="Att, "+TRIO[min(i//3,3)]
        for i,x in enumerate(df): x["poste"]="Def, "+PAIRE[min(i//2,2)]
        S[t]=(fw+df,L); pre[t]=N.presence(E,t,[x["id"] for x in fw+df],R) if len(fw+df)>=15 else 0.0
        if len(fw+df)<15: return None                     # trop peu de joueurs connus : l'ancien calcul prend le relais
        if ROS[t] is None and OF[t] is None: manque=1
    # victoire, puis ce que chaque chose lui apporte (en points de %)
    w=(E,R); xd,xe,p=N.equipes(E,dom,ext,D,R,C[dom],C[ext],pre[dom],pre[ext]); c0d,c0e=_buts_neutres(C[dom]),_buts_neutres(C[ext]); pas=[]; q=N.victoire(N.buts(*w,c0d,c0e,0,0,0.0),R); pas.append(("nniv",q-0.5)); av=q
    for k,(a,b,fd,fe,ho) in (("ndom",(c0d,c0e,0,0,1.0)),("ngar",(dict(c0d,gk=C[dom]["gk"]),dict(c0e,gk=C[ext]["gk"]),0,0,1.0)),("nfat",(C[dom],C[ext],0,0,1.0)),("nabs",(C[dom],C[ext],pre[dom],pre[ext],1.0))): q=N.victoire(N.buts(*w,a,b,fd,fe,ho),R); pas.append((k,q-av)); av=q
    if serie: xd*=MM.SERIES_E; xe*=MM.SERIES_E
    pd=100.0*p; r={"dom":dom,"ext":ext,"pd":_r1(pd),"xd":round(xd,2),"xe":round(xe,2),"rd":rep[dom] if rep[dom]<=9 else None,"re":rep[ext] if rep[ext]<=9 else None,"ha":True,"nf":1,"nc":1}
    if h["scores"]: r["sc"]=h["scores"](xd,xe)
    pi=int(math.floor(_r1(pd)+.5)); fav="d" if pi>=50 else "e"; pf=max(pi,100-pi); sg=1.0 if fav=="d" else -1.0
    rq={"p":pf,"fav":fav,"pr":pf,"nv":0 if pf>=68 else (1 if pf>=58 else 2),"cal":0,"n":E.nb,"f":[[k,_r1(100*v*sg),E.nb] for k,v in pas if abs(100*v)>=0.25],"j":{"n":E.nb}}
    NX={}; pep={}
    for cote,t,o in (("d",dom,ext),("e",ext,dom)):
        c=C[t]; J=[]; choisis={x["id"] for x in S[t][0]}
        for x in S[t][0]:
            z=joueur(x,c,R,serie,OF[t] is not None); tt=x["p"]["t"] if x["p"] else [0]*6; m=tt[0] or 1; z["_b"]=[_p(tt[1]/m),_p(tt[2]/m),_p((tt[1]+tt[2])/m)]; J.append(z)
        pp=pepites(J)
        if pp: pep[cote]=pp
        for z in J: z.pop("_b",None)
        r["j"+cote]=J
        A=[_autre(x) for x in S[t][1] if x["id"] not in choisis and (x["ab"] or x["pj"]>=0.05) and x["p"] and x["p"]["n"]>0]
        A.sort(key=lambda z:(1 if z.get("ab") else 0,0 if z["pj"]>=15 else 1,-(z.get("point") or 0),-((z.get("si") or [0]*4)[2])))
        if A: r["jx"+cote]=A[:20]
        go=_fiche_gardien(E,o,G[o],cl.get(o),c["b2bo"]); r["g"+("e" if cote=="d" else "d")]=go
        mb,ma,mp=(math.exp(sum(R[k].get(z,0.0)*c[z] for z in ("v_o","gk","dom","b2b","b2bo"))) for k in ("but","passe","but")); mp=0.4*mb+0.6*ma
        NX[cote]={"g":{k:go[k] for k in ("nom","p","q","rp","b2b","sur") if k in go} if go else None,"df":_r1(100*(math.exp(c["v_o"])-1)),"at":_r1(100*(math.exp(c["a_t"])-1)),"tp":_r1(c["tp"]),"of":1 if OF[t] is not None else 0}
        if not NX[cote]["g"]: NX[cote].pop("g")
        kk=[]; ds=100*(math.exp(R["passe"]["v_o"]*c["v_o"])-1)
        if abs(ds)>=2: kk.append(["perm" if ds>0 else "solide",round(1+ds/100,2),E.nb])
        kk.append(["dom" if t==dom else "ext",round(math.exp(R["passe"]["dom"]*c["dom"]),2),E.nb])
        if c["b2b"]: kk.append(["fat",round(math.exp(R["passe"]["b2b"]),2),E.nb])
        if c["b2bo"]: kk.append(["advfat",round(math.exp(R["passe"]["b2bo"]),2),E.nb])
        rq["j"][cote]={"m":[round(mb,3),round(ma,3),round(mp,3)],"k":sorted(kk,key=lambda z:-abs(z[1]-1))}
    r["rq"]=rq; r["nx"]=NX
    if pep: r["pep"]=pep
    if manque: r["fz"]=1
    return r
# ---------------------------------------------------------------- les % d'avant match sont figes au coup d'envoi
_g={}; _gl=threading.Lock(); _gs={"t":time.time(),"sale":set(),"lu":{}}
def _debut(utc):
    try: return datetime.fromisoformat(str(utc).replace("Z","+00:00")).timestamp()
    except Exception: return None
def _relit(nuit,force=False):
    """Reprend en base les pronostics figes de la soiree. A une mise en ligne, la derniere copie de l'ancien serveur arrive parfois quelques
    secondes apres le demarrage : pendant les 20 premieres minutes, tant qu'il en manque, on relit (au plus toutes les 20 s)."""
    now=time.time(); vu=_gs["lu"].get(nuit)
    if not _h["kv_get"] or (vu is not None and not force and (now-_gs["t"]>1200 or now-vu<20)): return
    _gs["lu"][nuit]=now
    try:
        kv=_h["kv_get"]("nf:"+nuit)
        if kv and isinstance(kv[0],dict) and kv[0].get("e"):
            for k,v in N.decompresse(kv[0]["e"]).items(): _g.setdefault(k,[nuit,v[0],v[1],v[2]])
    except Exception as e: print("pronostics figes illisibles",nuit,type(e).__name__,e)
def match(dom,ext,gid,nuit,gt,utc,cl=None,cal=None,BL=None):
    """Avant le match : calcul a jour, garde de cote. Des qu'il commence : le dernier calcul d'avant match, qui ne bouge plus."""
    k=str(gid); deb=_debut(utc); now=time.time()
    if deb is not None and now>=deb:
        with _gl:
            g=_g.get(k)
            if not g: _relit(nuit); g=_g.get(k)
        if g: return copy.deepcopy(g[2])
        r=analyse(dom,ext,gid,nuit,gt,cl,cal,BL)
        if r: r["ap"]=1      # rien de garde avant le match : calcul fait apres coup (signale sur la page, jamais compte dans la fiabilite)
        return r
    r=analyse(dom,ext,gid,nuit,gt,cl,cal,BL)
    if r:
        with _gl: _g[k]=[nuit,int(now),copy.deepcopy(r),deb or 0]; _gs["sale"].add(nuit)
    return r
def garde(avance=2700):
    """Appelee regulierement par le robot : ecrit en base les pronostics des matchs commences ou tout proches, et oublie les vieux."""
    if not _h["kv_set"] or not _gs["sale"]: return
    now=time.time(); auj=MM._ici_ny(); lim=(datetime.fromisoformat(auj)-timedelta(days=3)).date().isoformat()
    with _gl:
        for k in [k for k,v in _g.items() if v[0]<lim]: _g.pop(k,None)
        nuits={n for n in _gs["sale"] if n<=auj}
        for n in nuits: _relit(n,True)      # ce qui est deja en base et pas ici est garde (jamais efface par une ecriture incomplete)
        lots={n:{k:v[1:] for k,v in _g.items() if v[0]==n} for n in nuits}
    for n,L in lots.items():
        if not L or not any(now>=v[2]-avance for v in L.values()): continue      # 1er match de la soiree dans plus de 45 min : rien ne presse
        _h["kv_set"]("nf:"+n,{"v":1,"e":N.compresse(L)})
        with _gl: _gs["sale"].discard(n)
    if _h["kv_vide"]: _h["kv_vide"]("nf:"+lim)
