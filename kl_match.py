# -*- coding: utf-8 -*-
"""KHL, Liiga et Ligue Magnus : l'analyse d'un match avec le nouveau calcul (chance de gagner, chances de chaque joueur, pepites, explications).
Le resultat a la meme forme que l'analyse NHL (nhl_match.py) : la page, les pronos et le suivi le lisent pareil."""
import copy, math
import kl_calcul as K
TRIO=("1er trio","2e trio","3e trio","4e trio"); PAIRE=("1re paire","2e paire","3e paire"); NOMS=("but","passe","point","p2")
def _r1(v): return round(float(v),1)
def _p(l): return 100.0*(1-math.exp(-l))
def _p2(l): return 100.0*(1-math.exp(-l)*(1+l))
def _joueur(E,x,serie=False):
    """x : {id, nom, D, pj, lb, la, e (etapes), ro, poste, mq, ech}. -> le dictionnaire envoye a la page."""
    j=E.J.get(x["id"]); s=j["s"] if j else [0]*5; m=s[0]; lb,la=x["lb"],x["la"]; v=[_p(lb),_p(la),_p(lb+la),_p2(lb+la)]
    fb,fa,fp=int(round(v[0])),int(round(v[1])),int(round(v[2])); fp=max(fb,fa,min(fp,fb+fa)); o={"nom":x["nom"],"id":x["id"],"poste":x["poste"],"but":fb,"passe":fa,"point":fp,"p2":int(round(v[3])),"x":[_r1(z) for z in v]}
    mb,ma=(s[1]/m,s[2]/m) if m else (None,None); o["b0"]=[int(round(_p(mb))),int(round(_p(ma))),int(round(_p(mb+ma))),int(round(_p2(mb+ma)))] if m else [fb,fa,fp,o["p2"]]
    a=[_p(mb),_p(ma),_p(mb+ma)] if m else None; b_,a_=1.,1.; fx=[]
    for k,zb,za in x["e"]:      # de sa moyenne de la saison au % de ce soir, etape par etape
        b_*=zb; a_*=za; n_=[_p(b_),_p(a_),_p(b_+a_)]
        if a is not None:
            r=[round(min(9.0,n_[i]/a[i]),3) if a[i]>0.5 else 1.0 for i in range(3)]
            if max(abs(z-1) for z in r)>=0.01: fx.append([k]+r)
        a=n_
    o["fx"]=fx; n=j["n"] if j else 0; cf=3.0; w=[]
    if n<25: cf-=1.5 if n<10 else 1.0; w.append("gp")
    if x["mq"] and not x["of"]: cf-=1.0; w.append("mq"); o["mq"]=x["mq"]
    if x["ech"]: cf-=0.5; w.append("eq")
    if abs(math.log(max(.2,x["e"][1][1]*.4+x["e"][1][2]*.6)))>=0.12: cf-=0.5; w.append("role")
    o["cf"]=2 if cf>=2.5 else (1 if cf>=1.5 else 0)
    if w: o["cfr"]=w
    o["pj"]=int(round(100*x["pj"])); o["n"]=n
    if E.lg=="khl": o["ro"]=[_r1(x["ro"][0]),_r1(x["ro"][1]),0,0]
    elif x["ro"][0]: o["li"]=x["ro"][0]
    if m: o["ts"]=[s[1],s[3],m,s[2]]
    h=j["h"] if j else []
    if len(h)>=3:
        o["f5"]=[len(h),sum(z[0] for z in h),sum(z[1] for z in h),sum(z[0]+z[1] for z in h),sum(z[2] for z in h)]
        if m>=5 and E.lg=="khl": o["tm"]=[int(round(60*sum(z[3] for z in h)/len(h))),int(round(60*s[4]/m))]
    return o
def _autre(x):
    """Joueur hors des 18 probables : un % quand meme (s'il jouait), pour l'affichage."""
    lb,la=x["lb"],x["la"]; v=[_p(lb),_p(la),_p(lb+la),_p2(lb+la)]; fb,fa,fp=int(round(v[0])),int(round(v[1])),int(round(v[2]))
    o={"nom":x["nom"],"id":x["id"],"poste":"Def" if x["D"] else "Att","mj":x["mj"],"but":fb,"passe":fa,"point":max(fb,fa,min(fp,fb+fa)),"p2":int(round(v[3])),"rs":1,"pj":int(round(100*x["pj"]))}
    if x["mq"]: o["mq"]=x["mq"]
    return o
# pepites : petite moyenne de saison, mais chance nettement plus haute ce soir (memes regles que la NHL)
PEP_B={0:(5.0,20.0),1:(8.0,25.0),2:(12.0,35.0)}; PEP_X,PEP_P=1.25,3.0
PEP_L={"tal":"mieux que ses stats de la saison","role":"joue plus que d'habitude","eq":"son équipe marque beaucoup","def":"défense adverse perméable","dom":"à domicile","fat":"adversaire fatigué"}
PEP_LI=dict(PEP_L,role="joue dans une meilleure ligne que d'habitude"); PEP_LM=dict(PEP_L,role="très présent sur les buts de ses derniers matchs")
def pepites(L,lg="khl"):
    out={}; M={"liiga":PEP_LI,"magnus":PEP_LM}.get(lg,PEP_L)
    for i,(nom,c) in enumerate((("but","b"),("passe","a"),("point","p"))):
        top={x["id"] for x in sorted(L,key=lambda x:-x["x"][i])[:4]}; lo,hi=PEP_B[i]; best=None
        for x in L:
            m=(x.get("ts") or [0,0,0])[2]
            if m<8 or x["id"] in top: continue
            b=x["_b"][i]; v=x["x"][i]
            if lo<=b<hi and v>=b*PEP_X and v>=b+PEP_P and (best is None or v>best[0]): best=(v,b,x)
        if best:
            v,b,x=best; z=sorted([f for f in x["fx"] if f[1+i]>=1.03 and f[0] in M],key=lambda f:-f[1+i])[:3]
            out[c]={"id":x["id"],"nom":x["nom"],"v":int(round(b)),"q":x[nom],"why":[M[f[0]] for f in z]}
    return out or None
_an={}
def _pour(E,an):
    """La memoire, prete pour la saison du match (a la rentree : niveaux ramenes vers la moyenne, comme dans l'apprentissage)."""
    if not an or an<=E.an: return E
    c=_an.get(E.lg)
    if not c or c[0] is not E or c[1]!=an: E2=copy.deepcopy(E); E2._saison(an); c=_an[E.lg]=(E,an,E2)
    return c[2]
def analyse(E,dom,ext,hid,aid,jour,an=None,rd=None,re=None,noms=None,off=None,scores=None):
    """hid, aid : numeros des equipes ; noms : {equipe: {numero: (nom, D)}} (effectif actuel) ; off : {equipe: {numero: (D, ligne)}} (composition officielle).
    -> dictionnaire du match, ou None si on ne connait pas assez les joueurs (l'ancien calcul prend le relais)."""
    E=_pour(E,an); T={dom:str(hid),ext:str(aid)}; noms=noms or {}; off=off or {}
    if any(t not in E.E for t in T.values()): return None
    ch,ca=E.buts(T[dom],T[ext],jour,rd,re); C={dom:ch,ext:ca}; S={}
    for t in (dom,ext):
        N=noms.get(t) or {}; of=off.get(t) if len(off.get(t) or {})>=15 else None; H=E.H.get(T[t]) or []; X=[]
        for p,D,pj in E.effectif(T[t],N if len(N)>=15 else None,of):
            j=E.J.get(p); lb,la,e,ro=E.joueur(p,D,C[t],of[p][1] if of else None); mq=0
            for l in H[::-1]:
                if p in l: break
                mq+=1
            X.append({"id":p,"nom":(N.get(p) or (None,))[0] or (j or {}).get("nom") or "?","D":D,"pj":pj,"lb":lb,"la":la,"e":e,"ro":ro,"mq":mq,"of":bool(of),"ech":bool(j and j["t"]!=T[t]),"mj":j["s"][0] if j else 0,"f":E.force(p) if not of or E.lg!="liiga" else 10.-(of[p][1] or 9)})
        fb_,fa_=E.partage(C[t],[(x["pj"],x["lb"],x["la"]) for x in X],None if of or not H else sum(map(len,H))/len(H))      # Liiga : les joueurs, additionnes, collent a leur equipe
        if (fb_,fa_)!=(1.,1.):
            for x in X: x["lb"]*=fb_; x["la"]*=fa_; k_,b_,a_=x["e"][0]; x["e"][0]=(k_,b_*fb_,a_*fa_)
        g=lambda D,n: sorted([x for x in X if x["D"]==D][:n],key=lambda x:-x["f"]); fw,df=(g(0,14),g(1,8)) if of else (g(0,12),g(1,6))      # composition officielle (Liiga : jusqu'a 22 joueurs) : on les montre tous
        if len(fw)+len(df)<15: return None
        li=lambda x,i,n: (min(n,int(x["ro"][0]))-1) if E.lg=="liiga" and x["ro"][0] else min(i,n-1)
        for i,x in enumerate(fw): x["poste"]="Att, "+TRIO[li(x,i//3,4)] if E.lg!="magnus" else "Att"      # la Ligue Magnus ne publie pas les lignes : on ne les invente pas
        for i,x in enumerate(df): x["poste"]="Def, "+PAIRE[li(x,i//2,3)] if E.lg!="magnus" else "Def"
        S[t]=(fw+df,X)
        vus={x["id"] for x in X}; choisis={x["id"] for x in fw+df}; A=[x for x in X if x["id"] not in choisis]
        for p,z in N.items():      # dans l'effectif, mais pas vu recemment
            if p in vus: continue
            lb,la,e,ro=E.joueur(p,z[1],C[t]); j=E.J.get(p); A.append({"id":p,"nom":z[0],"D":z[1],"pj":.05,"lb":lb*fb_,"la":la*fa_,"mq":len(H) if j and j["s"][0] else 0,"mj":j["s"][0] if j else 0})
        S[t]+=(A,)
    # victoire, puis ce que chaque chose lui apporte (en points de %)
    n0,n1=E.mu*math.exp(ch["at"]+ch["df"]),E.mu*math.exp(ca["at"]+ca["df"]); h=E.R["hb"]; q=1/(1+math.exp(-E.C[1]*K._lo(K.gagne(n0,n1)))); pas=[("nniv",q-.5)]; av=q
    for k,l0,l1 in (("ndom",n0*math.exp(h),n1*math.exp(-h)),("nfat",ch["x"],ca["x"])): q=E.chance(l0,l1); pas.append((k,q-av)); av=q
    pd=100.0*q; r={"dom":dom,"ext":ext,"pd":_r1(pd),"xd":round(ch["x"],2),"xe":round(ca["x"],2),"rd":rd,"re":re,"ha":True,"nf":1,"nc":1}
    if scores: r["sc"]=scores(ch["x"],ca["x"])
    pi=int(math.floor(_r1(pd)+.5)); fav="d" if pi>=50 else "e"; pf=max(pi,100-pi); sg=1.0 if fav=="d" else -1.0
    rq={"p":pf,"fav":fav,"pr":pf,"nv":0 if pf>=68 else (1 if pf>=58 else 2),"cal":0,"n":E.nb,"f":[[k,_r1(100*v*sg),E.nb] for k,v in pas if abs(100*v)>=0.25],"j":{"n":E.nb}}; NX={}; pep={}
    for cote,t,o in (("d",dom,ext),("e",ext,dom)):
        c=C[t]; J=[]
        for x in S[t][0]:
            z=_joueur(E,x); s=(E.J.get(x["id"]) or {"s":[0]*5})["s"]; m=s[0] or 1; z["_b"]=[_p(s[1]/m),_p(s[2]/m),_p((s[1]+s[2])/m)]; J.append(z)
        pp=pepites(J,E.lg)
        if pp: pep[cote]=pp
        for z in J: z.pop("_b",None)
        r["j"+cote]=J; A=[_autre(x) for x in S[t][2]]; A.sort(key=lambda z:(0 if z["pj"]>=15 else 1,-(z.get("point") or 0)))
        if A: r["jx"+cote]=A[:20]
        NX[cote]={"df":_r1(100*(math.exp(c["df"])-1)),"at":_r1(100*(math.exp(c["at"])-1)),"of":1 if S[t][0][0]["of"] else 0}
        ds=NX[cote]["df"]; kk=[]; m_=round(math.exp(c["df"]+c["ho"]+c["fa"]),3)
        if abs(ds)>=2: kk.append(["perm" if ds>0 else "solide",round(1+ds/100,2),E.nb])
        kk.append(["dom" if t==dom else "ext",round(math.exp(c["ho"]),2),E.nb])
        if c["fa"]<0: kk.append(["fat",round(math.exp(c["fa"]),2),E.nb])
        if c["fa"]>0: kk.append(["advfat",round(math.exp(c["fa"]),2),E.nb])
        rq["j"][cote]={"m":[m_,m_,m_],"k":sorted(kk,key=lambda z:-abs(z[1]-1))}
    r["rq"]=rq; r["nx"]=NX
    if pep: r["pep"]=pep
    return r
