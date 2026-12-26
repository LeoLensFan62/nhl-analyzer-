# -*- coding: utf-8 -*-
"""NBA : le calcul (chance de gagner, puis points, rebonds, passes et paniers a 3 points de chaque joueur).
La memoire lit les matchs dans l'ordre. Avant chaque match elle dit ce qu'elle attend, avec seulement ce qui etait connu ce jour-la.
Un joueur : ses minutes attendues x son rythme par minute x ce qui change ce soir (defense adverse, rythme du match, domicile, fatigue, absents).
Ensuite : la chance d'atteindre 10, 15, 20... points, avec une loi qui laisse la place aux gros et aux petits matchs.
Les reglages (C) sont appris sur les saisons passees et verifies sur des matchs jamais vus (nba_depart.json)."""
import json, math, zlib, base64
from datetime import date
VER=1; NS=4      # 4 statistiques : points, rebonds, passes, paniers a 3 points
# les paliers montres sur le site, pour chaque statistique
ECH=((5,10,15,20,25,30,35,40,45,50),(2,4,6,8,10,12,14,16),(2,4,6,8,10,12,14),(1,2,3,4,5,6,7))
HL_R,HL_L,HL_V=35.0,16.0,3.5      # demi-vies, en matchs : rythme du joueur, minutes (lent), minutes (vif)
KR=(80.0,60.0,80.0,110.0)      # minutes « moyennes du poste » ajoutees : prudence avec les joueurs peu vus
SAISON_J,SAISON_E=0.70,0.62       # ce qui reste d'une saison a l'autre (joueur, equipe)
PRIOR={"G":(.43,.105,.115,.053),"F":(.42,.165,.062,.046),"C":(.43,.275,.060,.016)}
NH=15      # matchs gardes par equipe et par joueur (fiches)
def _j(s): return date.fromisoformat(s[:10]).toordinal()
def groupe(p):
    p=str(p or "F").upper(); return "C" if p=="C" else ("G" if p.endswith("G") else "F")
def nb_sup(mu,al,n):
    """P(X >= n) ; X : loi binomiale negative de moyenne mu et de variance mu + al*mu^2."""
    if n<=0: return 1.0
    mu=max(1e-4,mu)
    if al<1e-4:
        t=s=math.exp(-mu)
        for k in range(1,n): t*=mu/k; s+=t
        return max(0.0,1.0-s)
    r=1.0/al; q=mu/(r+mu); t=s=math.exp(-r*math.log1p(mu/r))
    for k in range(1,n): t*=(r+k-1)/k*q; s+=t
    return max(0.0,min(1.0,1.0-s))
def valeur(x):
    """Ce qu'un joueur apporte dans un match (points, passes, rebonds... moins les tirs rates et les ballons perdus)."""
    mi,pt,rb,pa,tm,ta,fm,fa,lm,la,st,bl,to,pf=x
    return pt+.4*fm-.7*fa-.4*(la-lm)+.42*rb+st+.7*pa+.7*bl-.4*pf-to
class Memoire:
    def __init__(s,C=None):
        s.C=C or {}; s.T={}; s.J={}; s.nb=0; s.date=""; s.an=0
        s.L={"pts":114.0,"poss":99.5,"dom":2.3}
    # ---- acces
    def eq(s,t):
        t=str(t); x=s.T.get(t)
        if x is None: x=s.T[t]={"o":0.0,"d":0.0,"p":0.0,"n":0,"a":[0.0]*NS,"der":0,"h":[]}
        return x
    def jo(s,p,nm="",po="F",t=""):
        x=s.J.get(str(p))
        if x is None: x=s.J[str(p)]={"nm":nm,"po":groupe(po),"eq":str(t),"w":[0.0]*(NS+1),"v":0.0,"ml":0.0,"mv":0.0,"ti":0.0,"pr":0.0,"n":0,"s":[0]*(NS+3),"h":[],"abs":0}
        return x
    def saison(s,an):
        """Nouvelle saison : on garde une partie de ce qu'on savait."""
        for t in s.T.values(): t["o"]*=SAISON_E; t["d"]*=SAISON_E; t["p"]*=SAISON_E; t["n"]=0; t["a"]=[z*.5 for z in t["a"]]; t["der"]=0; t["h"]=[]
        for i in [i for i,x in s.J.items() if x["n"]==0 and s.an]: del s.J[i]
        for x in s.J.values(): x["w"]=[z*SAISON_J for z in x["w"]]; x["v"]*=SAISON_J; x["n"]=0; x["s"]=[0]*(NS+3); x["h"]=[]; x["abs"]=0; x["pr"]=0.0
        s.an=an
    def rythme(s,x):
        w=x["w"]; pr=PRIOR[x["po"]]; return [(w[1+i]+KR[i]*pr[i]*(.8 if x["ml"]<14 else 1))/(w[0]+KR[i]) for i in range(NS)]
    def val(s,x): return (x["v"]+60*.30)/(x["w"][0]+60)
    def effectif(s,t):
        """Les joueurs de l'equipe vus recemment, du plus utilise au moins utilise."""
        t=str(t); return sorted([(i,x) for i,x in s.J.items() if x["eq"]==t and x["n"]>0 and x["abs"]<25],key=lambda z:-z[1]["ml"]*(.3+z[1]["pr"]))
    # ---- avant le match
    def equipes(s,h,a,jour,dh=None,da=None,neutre=False):
        """dh, da : {joueur: 1 disponible, 0.5 incertain} (ceux qui n'y sont pas sont absents), ou None si on ne sait rien. -> les ingredients du match"""
        H,A=s.eq(h),s.eq(a); d=_j(jour); r=lambda t: min(5,d-t["der"]) if t["der"] else 4; L=s.L; out=[]
        for t,D in ((h,dh),(a,da)):
            dv=dm=du=0.0; g={"G":0.0,"F":0.0,"C":0.0}; ab=[]
            if D is not None:
                E=s.effectif(t); vus={i for i,_x in E}; E+=[(i,s.J[i]) for i in D if i not in vus and i in s.J and s.J[i]["eq"]!=str(t)]
                for i,x in E:
                    if x["ml"]<8: continue
                    ici=x["eq"]==str(t); pr=x["pr"] if ici else 0.0; e=D.get(i,0); p=0.0 if not e else (max(pr,.97) if x["ml"]>=14 else (pr if ici else .5))*(1.0 if e==1 else .6); k=p-pr
                    if not e and pr>.3 and x["ml"]>=16: ab.append(i)
                    if abs(k)<.02: continue
                    q=k*x["ml"]; dv+=q*(s.val(x)-.30); dm-=q; du-=q*s.rythme(x)[0]; g[x["po"]]-=q
            out.append({"v":dv,"m":dm,"u":du,"g":g,"ab":ab})
        return {"poss":L["poss"]+H["p"]+A["p"],"nh":H["o"]-A["d"],"na":A["o"]-H["d"],"e":L["pts"]/L["poss"]*100,"dom":0.0 if neutre else 1.0,"rh":r(H),"ra":r(A),"c":out}
    def marge(s,z):
        """-> (ecart attendu, points attendus domicile, exterieur, chance du domicile)"""
        C=s.C.get("eq") or {"n":1.0,"d":2.3,"b":1.2,"v":.35,"k":.125}; p=z["poss"]/100
        m=C["n"]*(z["nh"]-z["na"])*p+C["d"]*z["dom"]+C["b"]*((z["ra"]==1)-(z["rh"]==1))+C["v"]*(z["c"][0]["v"]-z["c"][1]["v"])
        t=2*z["e"]*p+(z["nh"]+z["na"])*p; return m,(t+m)/2,(t-m)/2,1/(1+math.exp(-C["k"]*m))
    def f_minutes(s,x,z,co,mg):
        """Ce qui fait les minutes de ce soir."""
        c=z["c"][co]; b=(z["rh"],z["ra"])[co]==1; ml=x["ml"]; return [1.0,x["mv"],ml,x["ti"],c["m"]*ml/24.0,c["g"][x["po"]]*ml/24.0,1.0 if b else 0.0,min(10,x["abs"])/10.0,max(0.0,abs(mg[0])-6)*max(0.0,ml-26)/10.0]
    def minutes(s,x,z,co,mg):
        C=s.C.get("mi") or [1.0,.45,.50,1.5,.02,.02,-.3,-1.0,-.1]; return max(2.0,min(41.0,sum(a*b for a,b in zip(C,s.f_minutes(x,z,co,mg)))))
    def facteurs(s,x,z,co,m,mg):
        """Ce qui change le rythme d'un joueur ce soir : adversaire, rythme du match, domicile, veille, absents, minutes, ecart, retour."""
        pe,pa=(mg[1],mg[2]) if co==0 else (mg[2],mg[1]); b=(z["rh"],z["ra"])[co]==1
        return [math.log(max(60.0,pe)/s.L["pts"]),math.log(z["poss"]/s.L["poss"]),1.0 if co==0 and z["dom"] else 0.0,1.0 if b else 0.0,z["c"][co]["u"]/s.L["pts"],math.log(max(4.0,m)/max(6.0,x["ml"])),abs(pe-pa)/10.0,min(10,x["abs"])/10.0]
    def joueurs(s,t,adv,z,co,qui,mg):
        """-> [(id, minutes attendues, [moyennes attendues des 4 statistiques], [ingredients], [rythmes], [ecarts de la defense adverse], [rappels vers sa moyenne de la saison])]"""
        A=s.eq(adv)["a"]; out=[]; B=s.C.get("st")
        for i in qui:
            x=s.J.get(str(i))
            if x is None or (x["n"]<1 and x["w"][0]<40): continue
            m=s.minutes(x,z,co,mg); r=s.rythme(x); f=s.facteurs(x,z,co,m,mg); mu=[]; S_=x["s"]; n=S_[0]; G=[n/(n+8.0)*max(-1.2,min(1.2,math.log((S_[2+k]+.3)/(n*max(.004,r[k])*m+.3)))) if n else 0.0 for k in range(NS)]
            for k in range(NS):
                v=math.log(max(.004,r[k])*m)
                if B: b=B[k]; v+=b[0]+sum(b[1+q]*f[q] for q in range(8))+b[9]*A[k]+b[10]*G[k]
                mu.append(math.exp(v))
            out.append((str(i),m,mu,f,r,A,G))
        return out
    def loi(s,k,mu):
        a=(s.C.get("al") or ((.10,.5),(.10,.3),(.12,.3),(.05,.3)))[k]; return max(.005,a[0]+a[1]/max(1.0,mu))
    def chance(s,k,mu,n):
        """La chance (0 a 1) d'atteindre n, recalee sur ce qui est vraiment arrive."""
        p=min(.9995,max(.0005,nb_sup(mu,s.loi(k,mu),n))); c=(s.C.get("cal") or ((0,1),)*NS)[k]
        return 1/(1+math.exp(-c[0]-c[1]*math.log(p/(1-p))))
    # ---- apres le match
    def apprend(s,g):
        """g : une fiche (voir nba.fiche_match) : an, jour, h, a, hs, as, ot, ht, at (equipe), hj, aj (joueurs)."""
        if g["an"]!=s.an: s.saison(g["an"])
        H,A=s.eq(g["h"]),s.eq(g["a"]); L=s.L; d=_j(g["jour"]); ot=1+g.get("ot",0)*25/240.0
        ps=lambda t: t[1]+.44*t[5]-t[6]+t[9]
        if g.get("ht") and g.get("at") and g["ht"][1]>40 and g["at"][1]>40:
            poss=(ps(g["ht"])+ps(g["at"]))/2/ot; eh,ea=[100.0*v/ot/poss for v in (g["hs"],g["as"])]; e=100*L["pts"]/L["poss"]; dm=0 if g.get("neutre") else L["dom"]/2
            rh,ra=eh-(e+dm+H["o"]-A["d"]),ea-(e-dm+A["o"]-H["d"]); pv=max(-18,min(18,poss-(L["poss"]+H["p"]+A["p"])))
            for t,x,y in ((H,rh,ra),(A,ra,rh)):
                k=max(.045,.5/(t["n"]+5)); t["o"]+=k*max(-28,min(28,x)); t["d"]-=k*max(-28,min(28,y)); t["p"]+=max(.04,.45/(t["n"]+5))*pv
            L["pts"]+=.0015*((g["hs"]+g["as"])/2/ot-L["pts"]); L["poss"]+=.0015*(poss-L["poss"]); L["dom"]+=.001*((g["hs"]-g["as"])-L["dom"])
        for t,oj in ((g["h"],g.get("aj") or []),(g["a"],g.get("hj") or [])):      # ce que la defense de t laisse a ses adversaires, compare a ce qu'ils font d'habitude
            T=s.eq(t); at=[0.0]*NS; ob=[0]*NS
            for p in oj:
                if p[3] and str(p[0]) in s.J:
                    r=s.rythme(s.J[str(p[0])])
                    for k,v in enumerate(p[5:9]): at[k]+=r[k]*p[4]; ob[k]+=v
            if at[0]>40:
                for k in range(NS): T["a"][k]+=max(.03,.4/(T["n"]+8))*(max(-.5,min(.5,math.log((ob[k]+2.0)/(at[k]+2.0))))-T["a"][k])
        for t,o,co,J in ((g["h"],g["a"],0,g.get("hj") or []),(g["a"],g["h"],1,g.get("aj") or [])):
            T=s.eq(t); T["n"]+=1; T["der"]=d; vus=set(); t=str(t)
            top=sorted([p for p in J if p[3]],key=lambda p:-p[5])[:3]; T["h"]=(T["h"]+[[str(g["id"]),g["jour"],str(o),1-co,*((g["hs"],g["as"]) if co==0 else (g["as"],g["hs"])),g.get("ot",0),[[str(p[0]),p[1],p[5],p[6],p[7]] for p in top]]])[-NH:]
            for p in J:
                if not p[3]: continue
                x=s.jo(p[0],p[1],p[2],t); i=str(p[0]); vus.add(i)
                if x["eq"]!=t: x["eq"]=t; x["pr"]=0.0
                x["nm"]=p[1]; mi=p[4]/ot if p[4]>38 else p[4]; q=.5**(1/HL_R); st=p[5:9]; x["w"]=[z*q for z in x["w"]]; x["w"][0]+=max(p[4],.5)
                for k in range(NS): x["w"][1+k]+=st[k]
                x["v"]=x["v"]*q+valeur(p[4:18])
                if x["n"]==0 and x["ml"]==0: x["ml"]=x["mv"]=mi*.8+2; x["ti"]=float(p[3]==2)
                else:
                    kl=max(1-.5**(1/HL_L),1/(x["n"]+3.0)); kv=max(1-.5**(1/HL_V),1/(x["n"]+2.0)); x["ml"]+=kl*(mi-x["ml"]); x["mv"]+=kv*(mi-x["mv"]); x["ti"]+=.3*((p[3]==2)-x["ti"])
                x["n"]+=1; x["pr"]+=max(.2,1/(x["n"]+1.0))*(1-x["pr"]); x["abs"]=0; S_=x["s"]; S_[0]+=1; S_[1]+=p[4]; S_[6]+=p[3]==2
                for k in range(NS): S_[2+k]+=st[k]
                x["h"]=(x["h"]+[[g["jour"],str(o),1-co,p[4],*st]])[-NH:]
            if len(vus)>4:
                for i,x in s.J.items():
                    if x["eq"]==t and i not in vus and x["n"]: x["pr"]-=.2*x["pr"]; x["abs"]+=1
        s.nb+=1; s.date=max(s.date,g["jour"])
    # ---- garder la memoire
    def export(s):
        r=lambda v,n=3: round(v,n)
        return {"v":VER,"nb":s.nb,"date":s.date,"an":s.an,"L":{k:r(v,4) for k,v in s.L.items()},"C":s.C,
                "T":{i:[r(t["o"]),r(t["d"]),r(t["p"]),t["n"],[r(z,4) for z in t["a"]],t["der"],t["h"]] for i,t in s.T.items()},
                "J":{i:[x["nm"],x["po"],x["eq"],[r(z,2) for z in x["w"]],r(x["v"],2),r(x["ml"],2),r(x["mv"],2),r(x["ti"],2),r(x["pr"]),x["n"],x["s"],x["h"],x["abs"]] for i,x in s.J.items()}}
    @staticmethod
    def importe(d):
        s=Memoire(d.get("C")); s.nb,s.date,s.an=d["nb"],d["date"],d["an"]; s.L=dict(d["L"])
        for i,t in d["T"].items(): s.T[i]=dict(zip(("o","d","p","n","a","der","h"),t))
        for i,x in d["J"].items(): s.J[i]=dict(zip(("nm","po","eq","w","v","ml","mv","ti","pr","n","s","h","abs"),x))
        return s
    def copie(s): return Memoire.importe(json.loads(json.dumps(s.export())))
def compresse(d): return base64.b64encode(zlib.compress(json.dumps(d,separators=(",",":"),ensure_ascii=False).encode("utf-8"),9)).decode("ascii")
def decompresse(t): return json.loads(zlib.decompress(base64.b64decode(t)).decode("utf-8"))
