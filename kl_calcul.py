# -*- coding: utf-8 -*-
"""Le nouveau calcul KHL, Liiga et Ligue Magnus (appris sur les saisons passees, verifie sur des matchs jamais vus).
Une memoire par ligue : le niveau de chaque equipe (attaque, defense) et de chaque joueur, mis a jour match apres match, les matchs recents comptent plus.
KHL : la feuille de match donne les tirs et le temps de jeu. Liiga : elle donne la ligne (1 a 4) et les buts attendus du match.
Ligue Magnus : elle donne les tirs, et qui etait sur la glace a chaque but (jamais les minutes ni les lignes).
Rien ici ne lit internet (voir kl_memoire.py)."""
import base64, json, math, zlib
from datetime import date
VER=1
# reglages appris (KHL : saison 2025/26, Liiga : saison 2025/26 ; verifies sur 2026/27)
R={"khl":{"k":.005,"rs":.7,"hb":.06,"bb":0.,"wx":0.,"kg":40.,"ka":12.,"ks":2.,"d":.975,"dt":.85,"wt":.7,"rj":.6},
   "liiga":{"k":.025,"rs":.75,"hb":.05,"bb":.03,"wx":.4,"kg":15.,"ka":14.,"d":.985,"rj":.8,"ex":.5,"sl":.75,"sq":.6,"pb":1.757},      # sl, sq, pb : voir partage()
   # Ligue Magnus : choisi sur 2024/25 et 2025/26, verifie sur 2026/27
   "magnus":{"k":.012,"rs":.9,"hb":.08,"bb":.03,"wx":0.,"kg":160.,"ka":90.,"ks":1.,"ko":9.,"d":.95,"dg":.985,"dr":.7,"wt":.8,"wo":.6,"po":.9,"sg":.45,"rp":.2,"rj":1.}}
MIN0={0:15.,1:17.}              # minutes par match quand on ne sait pas (attaquant, defenseur)
GARDE=8                          # matchs gardes par equipe : qui jouait, et dans quel role
def compresse(d): return base64.b64encode(zlib.compress(json.dumps(d,separators=(",",":"),ensure_ascii=False).encode("utf-8"),9)).decode("ascii")
def decompresse(t): return json.loads(zlib.decompress(base64.b64decode(t)).decode("utf-8"))
def jours(a,b):
    """Nombre de jours entre deux dates AAAA-MM-JJ (a apres b)."""
    try: return (date.fromisoformat(a)-date.fromisoformat(b)).days
    except Exception: return 99
def _pois(l,n=13):
    out=[math.exp(-l)]
    for i in range(1,n): out.append(out[-1]*l/i)
    return out
def gagne(lh,la):
    """Chance que la 1re equipe gagne (egalite : une chance sur deux en prolongation)."""
    a,b=_pois(lh),_pois(la); v=n=0.; cb=0.
    for i,x in enumerate(a): v+=x*cb; n+=x*b[i]; cb+=b[i]
    return min(.98,max(.02,v+n/2))
def _lo(p): return math.log(p/(1-p))
def arbres(A,v):
    """La somme de petits arbres de decision (appris sur les saisons passees). Un arbre : [ingredient, seuil, branche <=, branche >] ou un nombre (feuille)."""
    s=0.0
    for a in A:
        while a.__class__ is list: a=a[2] if v[a[0]]<=a[1] else a[3]
        s+=a
    return s
class Memoire:
    def __init__(s,lg):
        s.lg=lg; s.R=R[lg]; s.an=0; s.date=""; s.nb=0; s.nf=0; s.mu={"khl":2.55,"magnus":3.}.get(lg,2.6); s.mx=2.6; s.E={}; s.J={}; s.H={}; s.vus=[]; s.C=[0.,1.]
        s.m=[[.0115,.0165,.115],[.0034,.0115,.062]]      # KHL, par minute : buts, passes, tirs (attaquants, defenseurs)
        if lg=="magnus": s.m=[[.2,.31,1.7,1.],[.07,.26,1.2,1.05]]      # Ligue Magnus, par match : buts, passes, tirs, presences sur un but de son equipe
        s.A=None                                          # A : petits arbres [buts, passes] qui precisent le niveau d'un joueur
        s.L={}; s.P={}                                    # L : Liiga, moyennes de chaque ligne ; P : chance de jouer selon les 3 derniers matchs
        s.S=[1.,1.]                                       # S : Liiga, (buts, passes) attendus des joueurs alignes, additionnes, par rapport a ceux de leur equipe
    # ---- copie compacte
    def export(s): return {"v":VER,"lg":s.lg,"an":s.an,"date":s.date,"nb":s.nb,"nf":s.nf,"mu":round(s.mu,5),"mx":round(s.mx,5),"C":s.C,"A":s.A,"m":[[round(x,7) for x in l] for l in s.m],"L":s.L,"P":s.P,"S":[round(x,5) for x in s.S],"vus":s.vus[-150:],
        "E":{t:[round(e[0],5),round(e[1],5),e[2],e[3]] for t,e in s.E.items()},"H":s.H,
        "J":{p:[[round(x,4) if isinstance(x,float) else x for x in j["c"]],j["n"],j["D"],j["t"],j["d"],j["s"],j["nom"],j["h"]] for p,j in s.J.items()}}
    @classmethod
    def importe(c,d):
        s=c(d["lg"])
        for k in ("an","date","nb","nf","mu","mx","C","m","L","P","E","H"): setattr(s,k,d[k])
        s.A=d.get("A"); s.S=list(d.get("S") or (1.,1.))
        s.vus=list(d["vus"]); s.J={p:dict(zip(("c","n","D","t","d","s","nom","h"),j)) for p,j in d["J"].items()}; return s
    # ---- equipes
    def _saison(s,an):
        if an==s.an: return
        for e in s.E.values(): e[0]*=s.R["rs"]; e[1]*=s.R["rs"]; e[2]=0; e[3]=""
        for p in [p for p,j in s.J.items() if an-s.an>1 or (j["d"] and int(j["d"][:4])<an-2)]: s.J.pop(p)      # plus vu depuis une saison entiere
        for j in s.J.values(): j["c"]=[0. if i>6 else x if i==5 else x*s.R["rj"] for i,x in enumerate(j["c"])] if s.lg=="magnus" else [x*s.R["rj"] if i<4 or i==6 else x for i,x in enumerate(j["c"])]; j["s"]=[0,0,0,0,0]
        s.H={}; s.an=an
    def buts(s,h,a,jour,rh=None,ra=None):
        """Buts attendus (h recoit a), et les morceaux du calcul. rh, ra : jours depuis leur dernier match (s'ils sont deja connus)."""
        n=[0.,0.,0,""]; eh,ea=s.E.get(h) or n,s.E.get(a) or n; b=lambda e: 1 if e[3] and jours(jour,e[3])==1 else 0; bh,ba=(b(eh) if rh is None else int(rh==1)),(b(ea) if ra is None else int(ra==1)); hb,bb=s.R["hb"],s.R["bb"]; mu=s.mu
        ch={"at":eh[0],"df":ea[1],"ho":hb,"fa":-bb*bh+bb*ba}; ca={"at":ea[0],"df":eh[1],"ho":-hb,"fa":-bb*ba+bb*bh}
        for c in (ch,ca): c["f"]=math.exp(c["at"]+c["df"]+c["ho"]+c["fa"]); c["x"]=mu*c["f"]
        return ch,ca
    def chance(s,lh,la): return 1/(1+math.exp(-(s.C[0]+s.C[1]*_lo(gagne(lh,la)))))
    # ---- un joueur ce soir : buts et passes attendus, avec chaque etape
    def _poids(s,D,l):
        """Liiga : ce que vaut la ligne (buts, passes) par rapport a la moyenne du poste."""
        v=s.L.get("%d%s"%(D,l)) if l else None; m=s.L.get("m%d"%D)
        return ((v[0]/m[0])**s.R["ex"],(v[1]/m[1])**s.R["ex"]) if v and m else (1.,1.)
    def joueur(s,p,D,c,ligne=None):
        """p : numero ; D : 1 si defenseur ; c : morceau de buts() pour son equipe. -> (buts, passes, etapes [(nom, x buts, x passes)], role ce soir, role d'habitude)"""
        r=s.R; j=s.J.get(p)
        if s.lg=="khl":
            q=j["c"] if j else [0.,0.,0.,0.,None,1.,0.]; m=s.m[D]; b=MIN0[D]; t=q[4] if q[4] else b*.8; tL=q[0]/q[6] if q[6]>=2 else t; ks,kg,ka=r["ks"]*15,r["kg"]*15,r["ka"]*15
            sh=(q[3]+m[2]*ks)/(q[0]+ks); pg=m[0]*(1-r["wt"]+r["wt"]*sh/m[2]); rb,ra=(q[1]+pg*kg)/(q[0]+kg),(q[2]+m[1]*ka)/(q[0]+ka); lb,la=rb*tL,ra*tL; ro=(t/tL,t/tL); rol=(t,tL)
        elif s.lg=="magnus":      # ses tirs et sa presence sur les buts disent ce qu'il devrait marquer ; ses vrais buts et passes comptent de plus en plus avec les matchs
            q=j["c"] if j else [0.,0.,0.,0.,0.,1.,0.,0.,0.]; m=s.m[D]; n=q[6]; sh,on=(q[3]+m[2]*r["ks"])/(n+r["ks"]),(q[4]+m[3]*r["ko"])/(n+r["ko"])
            pb,pa=m[0]*max(.1,1-r["wt"]-r["wo"]+r["wt"]*sh/m[2]+r["wo"]*on/m[3]),m[1]*(1-r["po"]-r["sg"]+r["po"]*on/m[3]+r["sg"]*sh/m[2])
            lb,la=(q[1]+pb*r["kg"])/(q[0]+r["kg"]),(q[2]+pa*r["ka"])/(q[0]+r["ka"]); h=(q[4]+m[3]*3)/(n+3); z=((q[7]+h*4)/(q[8]+4)/h)**r["rp"] if q[8]>1 else 1.; ro=(z,z); rol=(None,None)      # z : souvent sur la glace aux buts de ses derniers matchs
        else:
            q=j["c"] if j else [0.,0.,0.,0.,None,1.,0.]; m=s.L.get("m%d"%D) or (.13,.22); w=s._poids(D,ligne or (q[4] if q[4] else 0)); n=q[6]; wL=(q[0]/n,q[2]/n) if n>=2 else w
            rb,ra=(q[1]+r["kg"]*m[0])/(q[0]+r["kg"]),(q[3]+r["ka"]*m[1])/(q[2]+r["ka"]); lb,la=rb*wL[0],ra*wL[1]; ro=(w[0]/wL[0],w[1]/wL[1]); rol=(ligne or q[4],None)
        e=[("tal",lb,la),("role",)+ro]
        for k,z in (("eq",math.exp(c["at"])/q[5]),("def",math.exp(c["df"])),("dom",math.exp(c["ho"])),("fat",math.exp(c["fa"]))): e.append((k,z,z))
        for _k,x,y in e[1:]: lb*=x; la*=y
        if s.A and j and j["s"][0]>=3:      # tireur ou passeur, saison comparee a son niveau, temps de jeu : regardes ensemble
            v=s.ingredients(j,D,lb,la,rol); xb,xa=(math.exp(max(-.5,min(.5,arbres(a,v)))) for a in s.A); e[0]=("tal",e[0][1]*xb,e[0][2]*xa); lb*=xb; la*=xa
        return lb,la,e,rol
    def ingredients(s,j,D,lb,la,rol):
        z=j["s"]; n=z[0]; return [math.log(lb),math.log(la),rol[0] or 0,rol[1] or 0,math.log((z[1]/n+.1)/(lb+.1)),math.log((z[2]/n+.15)/(la+.15)),D,math.log1p(n)]
    def partage(s,c,L,n=None):
        """Liiga : les joueurs alignes, additionnes, ne doivent pas marquer plus que ce qu'on attend de leur equipe (depuis 2026/27, les equipes alignent
        presque un joueur de plus : chacun joue un peu moins). Choisi sur 2024/25 et 2025/26, verifie sur 2026/27.
        c : morceau de buts() ; L : [(chance de jouer, buts, passes)] ; n : combien de joueurs l'equipe aligne d'habitude. -> (x buts, x passes) pour chacun"""
        r=s.R; t=sum(z[0] for z in L); o=[]
        if "sq" not in r or t<10: return 1.,1.
        for i,u in ((0,c["x"]),(1,c["x"]*r["pb"])): v=max(.3,sum(z[0]*z[1+i] for z in L)*(n or t)/t); q=s.S[i]; o.append(min(1.6,max(.6,(1/q)**r["sl"]*(u*q/v)**r["sq"])))
        return tuple(o)
    # ---- apres un match
    def ajoute(s,an,jour,gid,h,a,gh,ga,P=None,xh=None,xa=None):
        """Un match fini. gh, ga : buts sans les tirs au but ; P : [(0 si equipe h sinon 1, numero, D, buts, passes, tirs ou None, minutes ou ligne, nom)] ou None."""
        s._saison(an); r=s.R; h,a=str(h),str(a); ch,ca=s.buts(h,a,jour); k_,mu=r["k"],s.mu; E=s.E
        for t in (h,a): E.setdefault(t,[0.,0.,0,""])
        if P:
            s.nf+=1
            for c_ in (0,1) if "sq" in r else ():      # Liiga : la somme des joueurs alignes, comparee a leur equipe (voir partage)
                c=(ch,ca)[c_]; Z=[s.joueur(str(p[1]),p[2],c,p[6]) for p in P if p[0]==c_]
                if len(Z)>=15:
                    for i,u in ((0,c["x"]),(1,c["x"]*r["pb"])): s.S[i]+=.01*(sum(z[i] for z in Z)/u-s.S[i])
            for c_,p,D,g,ap,sh,tl,nom in P:
                p=str(p); c=(ch,ca)[c_]; t=(h,a)[c_]; j=s.J.get(p)
                if j is None: j=s.J[p]={"c":[0.,0.,0.,0.,0.,1.,0.,0.,0.] if s.lg=="magnus" else [0.,0.,0.,0.,None,1.,0.],"n":0,"D":D,"t":t,"d":"","s":[0,0,0,0,0],"nom":nom,"h":[]}
                q=j["c"]; d=r["d"]
                if s.lg=="khl":
                    m=s.m[D]
                    for i,v in enumerate((tl,g,ap,sh or 0)): q[i]=q[i]*d+v
                    q[4]=tl if q[4] is None else q[4]*r["dt"]+tl*(1-r["dt"])
                    for i,v in enumerate((g,ap,sh or 0)): m[i]+=.00004*(v-m[i]*tl)
                elif s.lg=="magnus":      # tl : buts de son equipe quand il etait sur la glace
                    m=s.m[D]
                    for i,v in enumerate((1,g,ap)): q[i]=q[i]*r["dg"]+v
                    for i,v in ((3,sh or 0),(4,tl)): q[i]=q[i]*d+v
                    q[7]=q[7]*r["dr"]+tl; q[8]=q[8]*r["dr"]+1
                    for i,v in enumerate((g,ap,sh or 0,tl)): m[i]+=.0005*(v-m[i])
                else:
                    w=s._poids(D,tl)
                    for i,v in enumerate((w[0],g,w[1],ap)): q[i]=q[i]*d+v
                    q[4]=tl
                q[5]+=.05*(c["f"]-q[5]); q[6]=q[6]*d+1; j["n"]+=1; j["D"]=D; j["t"]=t; j["d"]=jour; j["nom"]=nom or j["nom"]
                z=j["s"]; z[0]+=1; z[1]+=g; z[2]+=ap; z[3]+=sh or 0; z[4]=round(z[4]+(tl if s.lg=="khl" else 0),1); j["h"]=(j["h"]+[[g,ap,sh or 0,round(tl,1)]])[-5:]
            for i,t in enumerate((h,a)): s.H[t]=(s.H.get(t) or [])[-(GARDE-1):]+[[str(x[1]) for x in P if x[0]==i]]
        w=r["wx"]; vh,va=gh,ga
        if w and xh and xa: vh=w*xh*mu/s.mx+(1-w)*gh; va=w*xa*mu/s.mx+(1-w)*ga
        oh,oa=vh/ch["x"]-1,va/ca["x"]-1; kh,ka=(k_*(1+1.5/(1+E[t][2]/8.)) for t in (h,a))
        E[h][0]+=kh*oh; E[a][1]+=ka*oh; E[a][0]+=ka*oa; E[h][1]+=kh*oa
        for t in (h,a): E[t][2]+=1; E[t][3]=jour
        s.mu+=.002*((gh+ga)/2.-mu)
        if xh and xa: s.mx+=.002*((xh+xa)/2.-s.mx)
        s.nb+=1; s.date=max(s.date,jour); s.vus.append(gid)
    # ---- qui va jouer ?
    def bits(s,t,p):
        """A-t-il joue les 3 derniers matchs de son equipe ? « 110 » : les deux derniers, pas celui d'avant."""
        H=(s.H.get(t) or [])[-3:][::-1]; return "".join("1" if p in l else "0" for l in H)
    def effectif(s,t,ros=None,off=None):
        """-> [(numero, D, chance de jouer 0-1)] les plus probables d'abord. ros : numeros de l'effectif actuel ; off : {numero: (D, ligne)} de la composition officielle."""
        if off: return [(p,v[0],1.) for p,v in off.items()]
        H=s.H.get(t) or []; vu=[]
        for l in H[::-1]: vu+=[p for p in l if p not in vu]
        out=[]
        for p in vu:
            j=s.J.get(p)
            if not j or j["t"]!=t or (ros and p not in ros): continue
            out.append((p,j["D"],s.P.get(s.bits(t,p),.5)))
        for p in ros or ():      # vient d'arriver d'une autre equipe de la ligue, ou jouait encore il y a peu
            j=s.J.get(p)
            if j and j["t"]!=t and p not in vu and j["d"] and s.date and jours(s.date,j["d"])<=21: out.append((p,j["D"],.6))
        return sorted(out,key=lambda z:(-z[2],-s.force(z[0])))
    def force(s,p):
        """Pour ranger les joueurs d'une equipe : temps de jeu (KHL), ligne (Liiga), points et presence sur les buts (Ligue Magnus)."""
        j=s.J.get(p); q=j["c"][4] if j else None
        if s.lg=="magnus": return (j["c"][1]+j["c"][2])/(j["c"][0]+8)+.5*(q+j["c"][7])/(j["c"][6]+j["c"][8]+8) if j else 0.
        return 0. if not q else (q if s.lg=="khl" else 10.-q+min(.9,(j["s"][1]+j["s"][2])/max(1.,j["s"][0])/2))
