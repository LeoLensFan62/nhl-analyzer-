# -*- coding: utf-8 -*-
"""Calcul NHL appris sur les saisons passees (tous les matchs, tous les tirs) : chances de but, de passe, de point et de victoire.
Python pur et leger. Les reglages sont dans nhl_depart.json. Ils ont ete verifies sur des matchs jamais vus : appris sur les saisons d'avant,
testes ensuite sur 2025-26 puis sur 2026-27 (en ne sachant, avant chaque match, que ce qui s'etait passe avant lui).
Principe : 1) une memoire de chaque joueur, equipe et gardien, mise a jour apres chaque match ;
           2) avant un match : le niveau du joueur, puis ce qui change ce soir (role recent, equipe, defense, gardien, lieu, fatigue)."""
import json, math, os, zlib, base64
from datetime import date as _date
ICI=os.path.dirname(os.path.abspath(__file__))
# ---------------------------------------------------------------- 1) qualite d'un tir : chance qu'il finisse au fond
TYPES=("wrist","snap","slap","tip-in","deflected","backhand","wrap-around","poke","bat","")
_CAT={"shot-on-goal":"s","goal":"s","missed-shot":"m","blocked-shot":"b","faceoff":"f","giveaway":"g","takeaway":"t","hit":"h"}
def tir_feats(X,Y,typ,me,op,mg,og,sc,pv):
    """Description d'un tir (position, type, nombre de joueurs, action juste avant) -> {nom: valeur}."""
    f={}
    if X is None or Y is None: X,Y=60.0,0.0; f["xy0"]=1.0
    dx=89.0-X; d=math.hypot(dx,Y); an=math.degrees(math.atan2(abs(Y),dx)) if (dx or Y) else 0.0
    f["ld"]=math.log(max(d,3.0)/30.0); f["ld2"]=f["ld"]**2; f["ld3"]=f["ld"]**3; f["d"]=d/30.0
    a=min(an,90.0)/45.0; f["a"]=a; f["a2"]=a*a; f["ad"]=a*d/30.0
    if an>90: f["der"]=1.0
    if d<=12: f["pres"]=1.0
    if d<=32 and an<=45: f["slot"]=1.0
    if d>60: f["loin"]=1.0
    t=typ if typ in TYPES else ""
    f["t_"+(t or "autre")]=1.0
    if t in ("tip-in","deflected"): f["tip_d"]=d/30.0
    if t=="slap": f["slap_d"]=d/30.0
    if t=="backhand": f["back_d"]=d/30.0
    df=me-op
    if og and df>0 and mg: f["pp%d"%min(2,df)]=1.0; f["pp_d"]=d/30.0
    elif not mg: f["ea"]=1.0
    elif df<0: f["sh"]=1.0
    elif me<=3: f["s3"]=1.0
    elif me==4: f["s4"]=1.0
    if pv:
        k,own,dt,px,py=pv
        q="1" if dt<=1 else "3" if dt<=3 else "8" if dt<=8 else ""
        if q:
            c=_CAT.get(k,"x"); f["p_%s%d%s"%(c,1 if own else 0,q)]=1.0
            if c=="s" and own and q!="8" and px is not None:
                a0=math.degrees(math.atan2(py,89.0-px)) if (89.0-px or py) else 0.0; a1=math.degrees(math.atan2(Y,dx)) if (dx or Y) else 0.0
                f["reb_a"]=min(90.0,abs(a1-a0))/45.0
        if px is not None and px<25 and dt<=6 and k!="faceoff" and X>25: f["rush"]=1.0
    if sc<=-1: f["mene"]=1.0
    elif sc>=1: f["devant"]=1.0
    return f
def tir_p(f,W):
    z=W["_b"]
    for k,v in f.items(): z+=W.get(k,0.0)*v
    return 1.0/(1.0+math.exp(-z))
def _sec(t):
    m,s=str(t or "0:00").split(":"); return int(m)*60+int(s)
def lit_deroule(j,W):
    """Deroule officiel d'un match -> par joueur [xE,xP,xS,gE,gP,gS,sE,sP,aE,aP] et par equipe [xE,xP,xS,bE,bP,bS] (hors filet desert et tirs au but), gardiens {pid:[qualite recue,buts]}."""
    H,A=j["homeTeam"]["id"],j["awayTeam"]["id"]; J={}; E={1:[0.0]*6,0:[0.0]*6}; G={}; prev=None; sc={H:0,A:0}
    def jo(p): return J.setdefault(p,[0.0]*10)
    for p in j.get("plays") or []:
        k=p.get("typeDescKey"); pd=p.get("periodDescriptor") or {}; d=p.get("details") or {}
        if pd.get("periodType")=="SO": break
        t=(int(pd.get("number") or 1)-1)*1200+_sec(p.get("timeInPeriod")); own=d.get("eventOwnerTeamId"); x,y=d.get("xCoord"),d.get("yCoord")
        if k in ("goal","shot-on-goal","missed-shot") and own in (H,A):
            sit=str(p.get("situationCode") or "1551").zfill(4)
            try: ag,ask,hsk,hg=(int(c) for c in sit[:4])
            except ValueError: ag,ask,hsk,hg=1,5,5,1
            home=own==H; me,op,mg,og=(hsk,ask,hg,ag) if home else (ask,hsk,ag,hg)
            side=p.get("homeTeamDefendingSide"); s=None
            if side in ("left","right"): s=(1 if side=="left" else -1)*(1 if home else -1)
            if x is not None and d.get("zoneCode")=="O" and abs(x)>25: s=1 if x>0 else -1
            if s is None and x is not None: s=1 if x>0 else -1
            X=Y=None
            if x is not None and y is not None: X,Y=x*s,y*s
            penalty=(me==1 and op<=1) or sit in ("0101","1010"); but=k=="goal"
            sh=d.get("scoringPlayerId") if but else d.get("shootingPlayerId")
            if og:
                pv=None
                if prev: px,py=prev[3],prev[4]; pv=(prev[0],prev[1]==own,t-prev[2],px*s if px is not None and s else None,py*s if py is not None and s else None)
                q=0.33 if penalty else tir_p(tir_feats(X,Y,d.get("shotType") or "",me,op,1 if mg else 0,1,sc[own]-sc[A if home else H],pv),W)
                z=1 if (mg and me>op) else (2 if (me<op and mg) else 0); e=jo(sh); T=E[1 if home else 0]; e[z]+=q; T[z]+=q
                if k!="missed-shot": e[7 if z==1 else 6]+=1
                go=G.setdefault(d.get("goalieInNetId") or 0,[0.0,0]); go[0]+=q
                if but:
                    e[3+z]+=1; T[3+z]+=1; go[1]+=1
                    for a in (d.get("assist1PlayerId"),d.get("assist2PlayerId")):
                        if a: jo(a)[9 if z==1 else 8]+=1
            if but: sc[own]+=1
        if k in _CAT: prev=(k,own,t,x,y)
        elif k=="period-start": prev=None
    J.pop(None,None); return J,E,G
def totaux(j):
    """Deroule officiel -> {joueur: [buts, passes, tirs cadres]} (tous les buts du match, sans les tirs au but de la fin)."""
    T={}
    for p in j.get("plays") or []:
        if (p.get("periodDescriptor") or {}).get("periodType")=="SO": break
        k=p.get("typeDescKey"); d=p.get("details") or {}
        if k=="goal":
            for q,i in ((d.get("scoringPlayerId"),0),(d.get("scoringPlayerId"),2),(d.get("assist1PlayerId"),1),(d.get("assist2PlayerId"),1)):
                if q: T.setdefault(q,[0,0,0])[i]+=1
        elif k=="shot-on-goal" and d.get("shootingPlayerId"): T.setdefault(d["shootingPlayerId"],[0,0,0])[2]+=1
    return T
# ---------------------------------------------------------------- 2) la memoire : ce que l'on sait de chacun avant un match
# demi-vies (en matchs) : hs,hq role recent ; hl role habituel ; hr rythme (occasions, passes) ; hf adresse ; hg gardien ; hpp avantage numerique
H0=dict(hs=2.5,hq=2.5,hl=40.0,hr=80.0,hf=150.0,rs=0.5,rl=0.5,ke=0.035,kd=0.035,wx=0.8,re=0.6,rd=0.6,hg=30.0,rg=0.8,kg=60.0,hpp=8.0)
def jours(a,b):
    f=lambda d: _date(d//10000,d//100%100,d%100)
    return (f(a)-f(b)).days
class Etat:
    def __init__(s,H=None):
        s.H=dict(H0,**(H or {})); s.J={}; s.E={}; s.G={}; s.an=None; s.date=0; s.vus=[]
        h=s.H; s.ds,s.dq,s.dl,s.dr,s.df,s.dg,s.dp=(0.5**(1.0/h[k]) for k in ("hs","hq","hl","hr","hf","hg","hpp"))
        s.L={"mu":2.95,"x":2.95,"ppt":300.0,"px":0.60,"ev":2.35}
        s.c=[0.0]*4; s.nb=0      # correction automatique (buts prevus, buts reels, passes prevues, passes reelles) ; nombre de matchs lus
    def saison(s,an):
        """Nouvelle saison : on oublie une partie du passe."""
        if s.an==an: return
        if s.an is not None:
            h=s.H
            for p in s.J.values():
                for i in range(4): p["s"][i]*=h["rs"]
                for i in range(3): p["l"][i]*=h["rl"]
                for i in range(10): p["r"][i]*=h["rl"]
                for i in range(2): p["f"][i]*=0.8
                p["m"]=0; p["t"]=[0,0,0,0,0,0.0]; p["h"]=[]
            for e in s.E.values():
                e["a"]*=h["re"]; e["d"]*=h["rd"]; e["u"]*=h["re"]; e["v"]*=h["rd"]; e["n"]=0; e["f"]=[0.0,0.0]
            for g in s.G.values(): g[0]*=h["rg"]; g[1]*=h["rg"]
            s.c=[v*0.5 for v in s.c]
        s.an=an
    def eqp(s,t):
        e=s.E.get(t)
        if e is None: e=s.E[t]={"a":0.0,"d":0.0,"u":0.0,"v":0.0,"n":0,"pw":0.0,"pt":0.0,"ct":0.0,"d1":0,"g":[],"f":[0.0,0.0]}
        return e
    def ppt(s,t,o):
        """Minutes d'avantage numerique attendues ce soir : ce que l'equipe obtient x ce que l'adversaire concede."""
        a,b,m=s.eqp(t),s.eqp(o),s.L["ppt"]; K=8.0
        return m*((a["pt"]+K*m)/(a["pw"]+K)/m)*((b["ct"]+K*m)/(b["pw"]+K)/m)/60.0
    def gk(s,pid):
        """Un gardien : buts encaisses / buts attendus d'apres les tirs recus, ramene vers 1 (moins de 1 = meilleur que la moyenne)."""
        g=s.G.get(pid); K=s.H["kg"]
        return (g[1]+K)/(g[0]+K) if g else 1.0
    def maj(s,an,date,eqs,jous,gars,R,gid=0,tot=None):
        """Apres un match. eqs {equipe:(adversaire,dom,buts,qualite,secondes AN,qualite AN,buts AN)} ; jous [(pid,equipe,poste,sec. egalite,sec. AN,xE,xP,gE,gP,aE,aP,sE,sP)] ; gars [(pid,equipe,titulaire,qualite recue,buts)] ;
        tot {pid:(buts,passes,tirs,secondes de jeu,nom)} : les vrais totaux du match (affichage : saison en cours et 5 derniers matchs)"""
        s.saison(an); h=s.H; L=s.L; s.date=max(s.date,date); ob={}; fo={}
        for x in jous:      # force de l'equipe alignee (avant la mise a jour)
            t=x[1]
            if t in eqs: fo[t]=fo.get(t,0.0)+force(s.J.get(x[0]),1 if x[2]=="D" else 0,s.L["ppt"]/60.0,R)
        for t,v in fo.items(): f=s.eqp(t)["f"]; f[0]=f[0]*0.9+v; f[1]=f[1]*0.9+1
        for t,(o,dom,gf,xf,pt,px,gp) in eqs.items():
            v=h["wx"]*xf*L["mu"]/L["x"]+(1-h["wx"])*gf; w=h["wx"]*(xf-px)+(1-h["wx"])*(gf-gp); e,a=s.eqp(t),s.eqp(o); z=0.03 if dom else -0.03
            ob[t]=(v/(L["mu"]*math.exp(e["a"]+a["d"]+z))-1.0,w/(L["ev"]*math.exp(e["u"]+a["v"]+z))-1.0)
        for t,(o,dom,gf,xf,pt,px,gp) in eqs.items():
            e,a=s.eqp(t),s.eqp(o); k=h["ke"]*(1.0+1.5/(1.0+e["n"]/8.0)); k2=h["kd"]*(1.0+1.5/(1.0+a["n"]/8.0))
            e["a"]+=k*ob[t][0]; a["d"]+=k2*ob[t][0]; e["u"]+=k*ob[t][1]; a["v"]+=k2*ob[t][1]
            for c,v in (("mu",gf),("x",xf),("ppt",pt),("px",px),("ev",h["wx"]*(xf-px)+(1-h["wx"])*(gf-gp))): L[c]+=0.0015*(v-L[c])
        for t,(o,dom,gf,xf,pt,px,gp) in eqs.items():
            e=s.eqp(t); z=eqs.get(o)
            for k in ("pw","pt","ct"): e[k]*=s.dp
            e["pw"]+=1; e["pt"]+=pt
            if z: e["ct"]+=z[4]
            e["n"]+=1; e["d1"]=max(e["d1"],date)
        for pid,t,pos,te,tp,xE,xP,gE,gP,aE,aP,sE,sP in jous:
            p=s.J.get(pid)
            if p is None: p=s.J[pid]={"p":pos,"s":[0.0]*4,"l":[0.0]*3,"r":[0.0]*10,"f":[0.0]*2,"m":0,"n":0,"d":0,"e":"","t":[0,0,0,0,0,0.0],"h":[],"nm":""}
            sh=min(1.0,tp/eqs[t][4]) if t in eqs and eqs[t][4]>=60 else None
            S,l,r,f=p["s"],p["l"],p["r"],p["f"]
            q=sh if sh is not None else (S[2]/S[3] if S[3]>0 else 0.0); q2=sh if sh is not None else (l[2]/l[0] if l[0]>0 else 0.0)
            S[0]=S[0]*s.ds+1; S[1]=S[1]*s.ds+te; S[2]=S[2]*s.dq+q; S[3]=S[3]*s.dq+1; l[0]=l[0]*s.dl+1; l[1]=l[1]*s.dl+te; l[2]=l[2]*s.dl+q2
            for i,v in enumerate((te/60.0,tp/60.0,xE,xP,gE,gP,aE,aP,sE,sP)): r[i]=r[i]*s.dr+v
            f[0]=f[0]*s.df+xE+xP; f[1]=f[1]*s.df+gE+gP; p["m"]+=1; p["n"]+=1; p["d"]=max(p["d"],date); p["e"]=t; p["p"]=pos
            z=tot.get(pid) if tot else None
            if z:
                T=p["t"]; T[0]+=1; T[1]+=z[0]; T[2]+=z[1]; T[3]+=z[2]; T[4]+=int(z[3]); T[5]+=xE+xP; p["h"].append([date,z[0],z[1],z[2],int(z[3])]); del p["h"][:-5]
                if len(z)>4 and z[4]: p["nm"]=z[4]
        for pid,t,st,x,g_,*nm in gars:
            g=s.G.setdefault(pid,[0.0,0.0,0,""]); g[0]=g[0]*s.dg+x; g[1]=g[1]*s.dg+g_; g[2]+=1
            if nm and nm[0]: g[3]=nm[0]
            if st: q=s.eqp(t)["g"]; q.append([date,pid]); q.sort(key=lambda z:z[0]); del q[:-14]
        s.nb+=1
        if gid: s.vus.append(gid); del s.vus[:-80]
    # ---- copie compacte (gardee en base et dans le depot)
    def export(s,depuis=0):
        """depuis : on laisse de cote les joueurs qu'on n'a pas vus depuis cette date (retraites, partis ailleurs)."""
        r=lambda v,n: round(v,n)
        return {"v":2,"an":s.an,"date":s.date,"nb":s.nb,"vus":s.vus,"L":{k:r(v,5) for k,v in s.L.items()},"c":[r(v,2) for v in s.c],
                "J":{str(k):[p["p"],[r(x,3) if i!=1 else r(x,0) for i,x in enumerate(p["s"])],[r(x,3) if i!=1 else r(x,0) for i,x in enumerate(p["l"])],[r(x,1 if i<2 else 2) for i,x in enumerate(p["r"])],[r(x,2) for x in p["f"]],p["m"],p["n"],p["d"],p["e"],[r(x,2) for x in p["t"]],p["h"],p["nm"]] for k,p in s.J.items() if p["d"]>=depuis},
                "E":{k:[r(e["a"],5),r(e["d"],5),r(e["u"],5),r(e["v"],5),e["n"],r(e["pw"],3),r(e["pt"],1),r(e["ct"],1),e["d1"],e["g"],[r(x,3) for x in e["f"]]] for k,e in s.E.items()},
                "G":{str(k):[r(g[0],2),r(g[1],2),g[2],g[3]] for k,g in s.G.items()}}
    @staticmethod
    def importe(d,H=None):
        s=Etat(H); s.an=d["an"]; s.date=d["date"]; s.vus=list(d.get("vus") or []); s.L.update(d["L"]); s.nb=int(d.get("nb") or 0); s.c=list(d.get("c") or [0.0]*4)
        for k,p in d["J"].items(): s.J[int(k)]={"p":p[0],"s":list(p[1]),"l":list(p[2]),"r":list(p[3]),"f":list(p[4]),"m":p[5],"n":p[6],"d":p[7],"e":p[8],"t":list(p[9]),"h":[list(z) for z in p[10]],"nm":p[11]}
        for k,e in d["E"].items(): s.E[k]={"a":e[0],"d":e[1],"u":e[2],"v":e[3],"n":e[4],"pw":e[5],"pt":e[6],"ct":e[7],"d1":e[8],"g":[list(z) for z in e[9]],"f":list(e[10])}
        for k,g in d["G"].items(): s.G[int(k)]=list(g)
        return s
def compresse(d): return base64.b64encode(zlib.compress(json.dumps(d,separators=(",",":")).encode("utf-8"),9)).decode("ascii")
def decompresse(t): return json.loads(zlib.decompress(base64.b64decode(t)).decode("utf-8"))
# ---------------------------------------------------------------- 3) les ingredients d'un joueur
KE,KP,KF,KS=700.0,100.0,50.0,0.7      # poids de la moyenne du poste quand on connait peu le joueur (minutes a egalite, minutes d'avantage, tirs, matchs)
TE0=(11.5,15.5); TE1=(11.0,14.5); TER=(12.5,17.0)
def _cl(v,a,b): return a if v<a else (b if v>b else v)
def ingredients(p,D,tp,R):
    """p : memoire du joueur (ou None) ; D : 1 si defenseur ; tp : minutes d'avantage numerique attendues -> niveau (but, passe, tirs) et changement de role recent."""
    pr=R["pri"][D]
    if p and p["l"][0]>0:
        S,l,r,f=p["s"],p["l"],p["r"],p["f"]; n=l[0]; teL=l[1]/n/60.0; sL=l[2]/n; wS=S[0]; teS=S[1]/wS/60.0 if wS>0 else 0.0; sS=S[2]/S[3] if S[3]>0 else 0.0
    else: r,f,n,teL,sL,wS,teS,sS=(0.0,)*10,(0.0,0.0),0.0,TE0[D],0.0,0.0,0.0,0.0
    w=n/(n+1.0); teL=teL*w+TE1[D]*(1-w); shL=sL*w+0.05/(n+1.0); w=wS/(wS+KS); teS=teS*w+teL*(1-w); shS=max(0.0,sS*w+shL*(1-w)); shL=max(0.0,shL)
    rol=_cl(teL/TER[D],0.5,1.6)**0.6; rolp=_cl((shL+0.05)/0.30,0.2,2.5)**0.3; T,U=r[0],r[1]
    xE=(r[2]+KE*pr["xE"]*rol)/(T+KE); gE=(r[4]+KE*1.6*pr["gE"]*rol)/(T+KE*1.6); aE=(r[6]+KE*1.6*pr["aE"]*rol)/(T+KE*1.6); sE=(r[8]+KE*0.4*pr["sE"]*rol)/(T+KE*0.4)
    xP=(r[3]+KP*pr["xP"]*rolp)/(U+KP); gP=(r[5]+KP*1.6*pr["gP"]*rolp)/(U+KP*1.6); aP=(r[7]+KP*1.6*pr["aP"]*rolp)/(U+KP*1.6); sP=(r[9]+KP*0.4*pr["sP"]*rolp)/(U+KP*0.4)
    fin=(f[1]+KF)/(f[0]+KF); pL,pS=shL*tp,shS*tp; xL=xE*teL+xP*pL; aL=aE*teL+aP*pL
    return {"bN":math.log(0.9*xL*fin+0.1*(gE*teL+gP*pL)),"aN":math.log(aL),"tN":math.log(sE*teL+sP*pL),"dR":math.log((xE*teS+xP*pS)/xL),"dA":math.log((aE*teS+aP*pS)/aL),"D":float(D),
            "te":teS,"teL":teL,"sh":shS,"shL":shL,"fin":fin}
def force(p,D,tp,R):
    i=ingredients(p,D,tp,R); return math.exp(i["bN"])+0.6*math.exp(i["aN"])
# ---------------------------------------------------------------- 4) avant un match
GKN=("part","dern_b2b","serie","cinq","qual","j2","repos")
def _gk_indices(E,eq,date,q=None):
    q=E.eqp(eq)["g"] if q is None else q; w={}
    if not q: return []
    for k,(_d,p) in enumerate(reversed(q)): w[p]=w.get(p,0.0)+0.88**k
    tot=sum(w.values()); der=q[-1][1]; r=jours(date,q[-1][0]); n1=next((i for i,(_d,p) in enumerate(reversed(q)) if p!=der),len(q)); L=[]
    for p in sorted(w,key=w.get,reverse=True)[:3]:
        jl=next(jours(date,d) for d,pp in reversed(q) if pp==p); d1=1.0 if p==der else 0.0
        f=(math.log(w[p]/tot+0.02),d1*(r==1),d1*min(n1,5)/5.0,sum(1.0 for z in q[-5:] if z[1]==p)/min(5,len(q)),math.log(E.gk(p))*10,d1*(jl==2),min(max(jl,0),20)/10.0)
        L.append((p,f))
    return L
def titulaires(E,eq,date,R,q=None):
    """Chance de titularisation de chaque gardien, d'apres les derniers matchs de l'equipe -> [(pid, chance)] (le plus probable d'abord).
    q : liste des derniers departs [[date, gardien]...] (sinon celle de la memoire)."""
    L=[(p,sum(a*b for a,b in zip(f,R["gk"]))) for p,f in _gk_indices(E,eq,date,q)]
    if not L: return []
    m=max(z for _p,z in L); e=[(p,math.exp(z-m)) for p,z in L]; t=sum(z for _p,z in e); return sorted(((p,z/t) for p,z in e),key=lambda x:-x[1])
def contexte(E,t,o,dom,date,R,gard=None,rt=None,ro=None):
    """Tout ce qui change pour l'equipe t ce soir contre o. gard : [(pid, chance)] pour le gardien adverse (sinon calcule).
    rt, ro : jours depuis le dernier match de t et de o d'apres le calendrier (sinon d'apres la memoire)."""
    e,z=E.eqp(t),E.eqp(o); T=gard if gard is not None else titulaires(E,o,date,R); s=sum(v for _p,v in T)
    gk=sum(E.gk(p)*v for p,v in T)/s if s>0 else 1.0
    if rt is None: rt=jours(date,e["d1"]) if e["d1"] else 9
    if ro is None: ro=jours(date,z["d1"]) if z["d1"] else 9
    return {"dom":0.5 if dom else -0.5,"a_t":e["a"],"v_o":z["v"],"d_o":z["d"],"gk":math.log(gk),"b2b":1.0 if rt==1 else 0.0,"b2bo":1.0 if ro==1 else 0.0,"tp":E.ppt(t,o),"T":T,"rt":rt,"ro":ro}
def _lam(I,C,w):
    z=w["_"]
    for k,v in w.items():
        if k!="_": z+=v*(I[k] if k in I else C[k])
    return math.exp(_cl(z,-9.0,1.5))
def joueur(E,pid,pos,C,R):
    """-> (buts attendus, passes attendues, ingredients). Chance = 1 - exp(-attendu)."""
    I=ingredients(E.J.get(pid),1 if pos=="D" else 0,C["tp"],R); return _lam(I,C,R["but"]),_lam(I,C,R["passe"]),I
NEUTRE={"dom":0.0,"a_t":0.0,"v_o":0.0,"gk":0.0,"b2b":0.0,"b2bo":0.0}
def effets(I,C,w):
    """Le calcul en clair : niveau du joueur, puis chaque chose qui change ce soir (multiplicateurs)."""
    z=lambda ks,S: math.exp(sum(w.get(k,0.0)*S[k] for k in ks)); base=w["_"]+sum(w.get(k,0.0)*I[k] for k in ("bN","aN","tN","D"))
    return {"niv":math.exp(base),"role":z([k for k in ("dR","dA") if k in w],I),"eq":z(["a_t"],C),"def":z(["v_o"],C),"gard":z(["gk"],C),"lieu":z(["dom"],C),"fat":z(["b2b","b2bo"],C)}
def pct(lb,la):
    """(but, passe, point, 2 points ou +) en chances : les buts et les passes arrivent « au hasard » autour de leur rythme (loi de Poisson)."""
    l=lb+la; return 1-math.exp(-lb),1-math.exp(-la),1-math.exp(-l),1-math.exp(-l)*(1+l)
def _pois(m,n=14):
    o=[math.exp(-m)]
    for i in range(1,n): o.append(o[-1]*m/i)
    return o
def grille(md,me):
    a,b=_pois(md),_pois(me); v=n=0.0
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            if i>j: v+=x*y
            elif i==j: n+=x*y
    return v+n/2.0
def _logit(p): return math.log(p/(1.0-p))
def buts(E,R,Cd,Ce,fd=0.0,fe=0.0,dom=1.0):
    """Buts attendus (domicile, exterieur) hors filet desert. dom=0 : comme sur un terrain neutre."""
    w=R["eq"]; m=[]
    for C,h,f,g in ((Cd,dom,fd,fe),(Ce,0.0,fe,fd)): m.append(E.L["mu"]*math.exp(w["_"]+w["ad"]*(C["a_t"]+C["d_o"])+w["gk"]*C["gk"]+w["dom"]*h+w["b2b"]*C["b2b"]+w["b2bo"]*C["b2bo"]+w["abs"]*f+w["abso"]*g))
    return m
def victoire(m,R):
    """Chance de victoire du domicile (prolongation comprise) pour ces buts attendus, recalee sur les vrais resultats."""
    w=R["eq"]; return 1.0/(1.0+math.exp(-(w["c0"]+w["c1"]*_logit(_cl(grille(*m),0.02,0.98)))))
def equipes(E,dom,ext,date,R,Cd=None,Ce=None,fd=0.0,fe=0.0):
    """Buts attendus de chaque equipe (match entier) et chance de victoire du domicile (prolongation comprise).
    fd, fe : force des joueurs presents ce soir par rapport a l'habitude (0 = comme d'habitude, -0.1 = 10 % de moins)."""
    Cd=Cd or contexte(E,dom,ext,1,date,R); Ce=Ce or contexte(E,ext,dom,0,date,R); m=buts(E,R,Cd,Ce,fd,fe)
    p=victoire(m,R); tot=(m[0]+m[1])*R["eq"]["vide"]
    lo,hi=0.15,0.85      # memes buts au total, repartis pour donner exactement cette chance de victoire
    for _ in range(20):
        x=(lo+hi)/2
        if grille(tot*x,tot*(1-x))<p: lo=x
        else: hi=x
    x=(lo+hi)/2; return tot*x,tot*(1-x),p
def presence(E,eq,ids,R):
    """Force des joueurs presents (18) par rapport aux derniers matchs de l'equipe -> log (0 si inconnu)."""
    f=E.eqp(eq)["f"]
    if f[1]<2.5 or len(ids)<15: return 0.0
    v=0.0
    for p in ids: j=E.J.get(p); v+=force(j,1 if j and j["p"]=="D" else 0,E.L["ppt"]/60.0,R)
    return _cl(math.log(v*(18.0/len(ids))/(f[0]/f[1])),-0.35,0.25)
