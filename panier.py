# -*- coding: utf-8 -*-
# =====================================================================
#  MON TICKET  -  le panier virtuel (hockey et foot, un seul panier)
#
#  On touche des cotes comme sur un site de paris, elles vont dans le ticket,
#  et le site calcule en direct la chance que TOUT passe. Aucun argent.
#  - le % d'un pari est le meme que dans le tableau et les pronos : il vient du
#    joueur et du match, JAMAIS de sa cote (une grosse cote ne veut pas dire peu
#    de chances) ;
#  - les cotes sont celles d'Unibet quand le site les a lues (tous les joueurs du
#    soir), sinon estimees ;
#  - cote totale comme sur les sites de paris : plusieurs joueurs du MEME match ne
#    se multiplient pas betement, la cote baisse (voir pnCm) ;
#  - deux paris du meme match sont lies : le calcul en tient compte, avec des
#    liens mesures sur de vrais matchs (voir pnLien). Verifie sur des tickets de
#    2 a 15 joueurs, saisons jamais vues par le reglage : annonce = vrai ;
#  - le ticket est range par match, sans limite genante (60 paris) ;
#  - tout reste sur le telephone (localStorage). Le site dit ensuite tout seul
#    si le ticket est passe (/api/regle, le meme controle que le carnet).
#  Ce fichier est utilise par page.py et foot_page.py.
# =====================================================================

JS = r'''
/* ===== mon ticket : le panier virtuel ===== */
var PN={L:[],m:5},PNT=[],PNX={},PNA={},PNAV={},PNAT=0,PNAB=0,PNM='',PNTY='',PNTO='',PNV='c',PNJ={},PNR=0,PNP=null,PNMAX=60,PNH={nhl:1,khl:1,liiga:1,magnus:1,nba:1,tennis:1};
/* la balle : un pari sur tout le match de tennis (nombre de jeux, set decisif) */
var PNTN='data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="40" fill="#c9dc2c"/><path d="M20 24c21 13 21 39 0 52M80 24c-21 13-21 39 0 52" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/></svg>');
function pnLit(k){try{return JSON.parse(localStorage.getItem(k)||'null');}catch(e){return null;}}
function pnBonL(L){return Array.isArray(L)?L.filter(function(x){return x&&x.id&&x.mid!=null&&x.pid&&x.k&&+x.p>=0&&+x.c>=1;}):[];}
function pnCharge(){var o=pnLit('pn'),t=pnLit('pnt');PN={L:pnBonL(o&&o.L).slice(0,PNMAX),m:o&&+o.m>0?+o.m:5};if(o&&o.r&&PN.L.length)PN.r=String(o.r);if(o&&o.ct&&+o.ct.c>1&&PN.L.length)PN.ct={k:String(o.ct.k),c:+o.ct.c};PNT=(Array.isArray(t)?t:[]).filter(function(z){return z&&z.i&&pnBonL(z.L).length;});}
/* PN.r : le ticket deja fait qu'on est en train de changer ; PN.ct : la cote que tu as mise toi-meme (prix.py) */
function pnMet(){if(!PN.L.length){delete PN.r;delete PN.ct;}try{localStorage.setItem('pn',JSON.stringify(PN));}catch(e){}}
/* memoire du telephone pleine : on garde les plus recents */
function pnMetT(){PNT=PNT.slice(0,60);faTk();for(var n=PNT.length;;n-=5){try{localStorage.setItem('pnt',JSON.stringify(PNT.slice(0,Math.max(0,n))));return;}catch(e){if(n<=5)return;}}}

/* ---------- un match, un joueur, une cote ---------- */
/* le meme objet pour le hockey et le foot : A = a gauche, B = a droite */
function pnMatch(o,n){if(XF)return {id:o.id,m:o.lg+'|'+o.id+'|'+(o.d||''),d:o.d,h:o.hr||'',u:o.u,A:o.h,B:o.a,lg:o.lg,o:o};
var d=n||o.night||S.night;return {id:o.id,m:d+'|'+o.ext+'@'+o.dom,d:d,h:o.heure||'',u:o.utc,A:o.ext,B:o.dom,lg:LG,o:o};}
function pnOuv(V,e){var t=Date.parse(V.u||'');return !e&&V.id!=null&&(isNaN(t)||t>Date.now());}
/* le meme pari, avec le % et la cote du moment */
function pnRe(V,p,x){var t=VTYP.filter(function(q){return q[2]===x.k;})[0];return t?pnJ(V,p,x.eq,t[0]):null;}
/* la cote qu'afficherait a peu pres un site de paris. La formule du serveur, sauf en NHL et au foot : la, reglee par type de pari
   sur les vraies cotes d'une soiree (550 cotes NHL, 350 en Premier League), car elle etait trop genereuse. */
var PNCE={nhl:{a:[.765,1.035],p:[.744,1.018],'2':[.493,1.57]},foot:{b:[.56,1.5],d:[.518,1.124],a:[.442,1.83],'2':[.374,4.15]}};
function pnCoteE(p,k){p=Math.max(.012,Math.min(.97,p/100));var c=1/Math.pow(p,.88),z=(XF?PNCE.foot:(LG==='nhl'?PNCE.nhl:{}))[k],s;if(z)c=Math.min(c,z[1]/Math.pow(p,z[0]));s=c<2?.01:(c<4?.05:(c<10?.1:(c<20?.5:1)));return Math.max(1.05,Math.min(50,Math.round(Math.round(c/s)*s*100)/100));}
var PNQ=[null,{}];function pnPro(mid,pid,k){if(!PRO||!PRO.ok)return null;if(PNQ[0]!==PRO){PNQ=[PRO,{}];prTous(PRO).forEach(function(z){PNQ[1][z[0].mid+'|'+z[0].pid+'|'+z[0].k]=z[0];});}return PNQ[1][mid+'|'+pid+'|'+k]||null;}
/* la vraie cote lue par le site (uo : {match : {joueur : ses cotes}}, 0 = pas propose), meme si le site n'a pas retenu ce pari */
function pnUo(mid,pid,k){var T=PRO&&PRO.ok&&PRO.uo&&PRO.uo[mid],L=T&&T[pid];if(LG==='tennis')return L&&+L[k]>1?+L[k]:0;var i=XF?{b:0,d:1,a:2,'2':3,v:0,n:0,dc:1}[k]:{b:0,a:1,p:2,'2':3,v:0}[k],c=L?+L[i]:0;return c>1?c:0;}
function pnCote(V,pid,k,p){var r=pnPro(V.id,pid,k),u;if(r&&+r.c>1&&r.ub)return [r.c,1];u=pnUo(V.id,pid,k);return u?[u,1]:(r&&+r.c>1?[r.c,0]:[pnCoteE(p,k),0]);}
/* les chances d'un prono du site : le % du tableau (un vieux prono garde a encore la moyenne avec la cote dans pe) */
function pnSp(x){return x.p0!=null?x.p0:x.pe;}
/* p : la chance, la meme que partout sur le site (elle sert aussi a estimer une cote quand Unibet n'en donne pas) */
function pnLeg(V,pid,k,p,n,eq){if(p==null||isNaN(p)||!(+p>0))return null;pid=String(pid);p=Math.max(1,Math.min(99,Math.round(+p)));var c=pnCote(V,pid,k,p),e=!/^eq:/.test(pid),q=!e&&k==='n'?'':eq;
var x={id:[V.lg,V.d,V.id,pid,k].join('|'),lg:V.lg,d:V.d,mid:V.id,pid:pid,k:k,w:k==='n'?'après 90 minutes':prTx(TKV[k]||k),n:n,eq:eq||'',A:XF?tn(V.A):vCourt(V.A),B:XF?tn(V.B):vCourt(V.B),m:V.m,h:V.h,u:V.u,p:p,c:c[0],ub:c[1],ph:e||V.lg==='tennis'?vPhs(e?pid:eq)[0]||'':'',lo:q?vLo(q):(pid==='eq:N'&&k!=='n'?PNTN:''),co:q?vCo(q):''};if(String(x.lo).length>1500)x.lo='';
PNX[x.id]=x;return x;}
/* pour ranger les joueurs : le % (en NBA, ce qu'on attend de lui) */
function vTv(p,t){return p[t];}
function pnLab(){return '';}
/* un joueur : ses paris possibles ; une equipe : gagner (et au foot, nul, ou ne pas perdre) */
function pnJ(V,p,eq,t){var z=VTYP.filter(function(y){return y[0]===t;})[0],x=z?pnLeg(V,p.id,z[2],p[t],p.nom,eq):null;return x?pnFoM(x,p):null;}
function pnP3(o){return XF?o.p:(o.pd==null?null:[100-Math.round(+o.pd),0,Math.round(+o.pd)]);}
function pnE(V){var p=pnP3(V.o);if(!p)return [];var L=[pnLeg(V,'eq:'+V.A,'v',p[0],vNom(V.A),V.A)];if(XF)L.push(pnLeg(V,'eq:N','n',p[1],'Match nul',''));L.push(pnLeg(V,'eq:'+V.B,'v',p[2],vNom(V.B),V.B));return L.filter(Boolean);}
function pnE2(V){var p=XF&&V.o.p;return p?[pnLeg(V,'eq:'+V.A,'dc',p[0]+p[1],vNom(V.A),V.A),pnLeg(V,'eq:'+V.B,'dc',p[2]+p[1],vNom(V.B),V.B)].filter(Boolean):[];}
function pnQuoi(x){return x.w||x.k;}
function pnTete(x){var P=x.ph?[x.ph]:[];if(!P.length&&!/^eq:/.test(x.pid)&&(XF?!PNH[x.lg]:x.lg===LG))P=vPhs(x.pid);return x.k==='n'?'<span class="x-av lg pn-nu" style="--q:#d5dee5">N</span>':(x.lg==='tennis'?xAv(P,x.lo,x.co):xAv(/^eq:/.test(x.pid)?[]:P,x.lo,/^eq:/.test(x.pid)?'':x.co));}
function pnA(id){return PN.L.some(function(x){return x.id===id;});}
function pnB(x,t){if(!x)return '<span class="pn-c no">–</span>';var o=pnA(x.id);return '<button class="pn-c'+(o?' on':'')+'" data-pn="'+esc(x.id)+'" aria-pressed="'+o+'" aria-label="'+esc(x.n+', '+prTx(pnQuoi(x))+', cote '+prC(x.c)+', '+x.p+' % de chances')+'">'+(t?'<i>'+t+'</i>':'')+'<b>'+prC(x.c)+'</b><small>'+x.p+'&nbsp;%</small></button>';}

/* ---------- les vrais chiffres du joueur : ce qu'il a fait a ses 5 derniers matchs. Aucune cote ici. ---------- */
/* -> [combien, sur combien de matchs, la phrase, en forme ou non] ; en forme : bien plus que ce que son % laisse attendre */
var PNFM={b:['but','buts','Aucun but'],a:['passe','passes','Aucune passe'],p:['point','points','Aucun point'],d:['but ou passe','buts et passes','Ni but ni passe']};
function pnFo(p,k){if(!p||p.ab)return null;k=String(k);var m=/^([bap2])(\d+)$/.exec(k),i,n,v,c,q;
if(m&&p.d5){i={b:0,a:1,p:2,'2':3}[m[1]];var D=p.d5[i]||[];n=D.length;if(n<3)return null;v=D.filter(function(z){return z>=+m[2];}).length;c=D.reduce(function(s,z){return s+z;},0)/n;
return [v,n,(v?'Réussi '+v+' fois':'Pas réussi')+' sur ses '+n+' derniers matchs',v>=3&&p.ts&&p.ts[4]>=8&&c>=1.25*p.ts[i]?1:0];}
var f=p.f5;if(!f||f[0]<3)return null;n=f[0];if(k==='2')k=XF?'b':'p';if(!PNFM[k])return null;v=k==='b'?f[1]:(k==='a'?f[2]:f[1]+f[2]);q={b:p.but,a:p.passe,p:p.point,d:p.dec}[k];
return [v,n,(v?v+' '+PNFM[k][v>1?1:0]:PNFM[k][2])+' sur ses '+n+' derniers matchs',q!=null&&v>=2&&v>=-1.7*n*Math.log(1-Math.min(97,q)/100)?1:0];}
function pnFoM(x,p){var f=pnFo(p,x.k);if(f)x.fo=[f[2],f[3]];else delete x.fo;f=p&&!p.ab?moT(p,x.k):'';if(f)x.mo=f;else delete x.mo;return x;}
function pnFoT(x){var f=x.fo&&x.fo[0]?'<span class="pn-fo'+(x.fo[1]?' h':'')+'">'+(x.fo[1]?'&#128293; ':'')+esc(x.fo[0])+'</span>':'';return x.mo||f?'<div class="pn-mo">'+(x.mo?esc(x.mo):'')+f+'</div>':'';}
/* ---------- tous les combien ? la moyenne de sa saison, avec des mots simples et des matchs entiers ---------- */
/* ts : hockey et foot [buts, tirs, matchs, passes] ; NBA [rebonds, passes, points, 3 points, matchs] (deja par match) */
function moF(n,m,un,des){var r=m/n,v=n/m;if(r>40)return n+' '+(n>1?des:un)+' en '+m+' matchs';if(r<.95)return v.toFixed(1).replace('.',',').replace(',0','')+' '+(v>=1.95?des:un)+' par match';
return r<1.2?'1 '+un+' par match':(r<1.75?'2 '+des+' tous les 3 matchs':(r<2.25?'1 '+un+' tous les 2 matchs':(r<2.75?'2 '+des+' tous les 5 matchs':'1 '+un+' tous les '+Math.round(r)+' matchs')));}
var MONB=[['rebond','rebonds','Prend'],['passe','passes','Fait'],['point','points','Marque'],['panier à 3 points','paniers à 3 points','Met']];
function moNb(t,i){var v=+t[i]||0;return String(v).replace('.',',')+' '+MONB[i][v>=2?1:0];}
function moP(n,s){return n+' '+s+(n>1?'s':'');}
/* la phrase complete ; k : le pari (b marque, a passe, p point, d but ou passe ; NBA : p20, b8, a6, 23) */
function moT(p,k){var t=p&&p.ts,i,m,g,a,B,A;if(!t)return '';k=String(k||'b');
if(t.length===6){if(!(t[4]>=1))return '';i=/^[bap2]\d+$/.test(k)?{b:0,a:1,p:2,'2':3}[k.charAt(0)]:2;return MONB[i][2]+' en moyenne '+moNb(t,i)+(i===2?' et fait '+moNb(t,1):' et marque '+moNb(t,2))+' par match.';}
m=+t[2];g=+t[0]||0;if(!m||t[3]==null)return '';a=+t[3]||0;
if(m<5)return 'Seulement '+moP(m,'match')+' cette saison : '+moP(g,'but')+' et '+moP(a,'passe')+'.';
B=g&&moF(g,m,'but','buts');A=a&&moF(a,m,'passe','passes');
if(!g&&!a)return 'Ni but ni passe en '+m+' matchs cette saison.';
if(k==='p'||k==='d'||k==='2'&&!XF)return 'Fait en moyenne '+(k==='d'?moF(g+a,m,'but ou passe','buts ou passes'):moF(g+a,m,'point','points'))+(B&&A?' : '+B+', '+A:(B?', que des buts':', que des passes'))+'.';
if(!B)return 'Pas encore de but en '+m+' matchs. Fait en moyenne '+A+'.';if(!A)return 'Marque en moyenne '+B+'. Pas encore de passe en '+m+' matchs.';
var q=/ (par match|tous les \d+ matchs)$/,x=(B.match(q)||[])[1],y=(A.match(q)||[])[1];if(x&&x===y){if(k==='a')A=A.replace(q,'');else B=B.replace(q,'');}
return k==='a'?'Fait en moyenne '+A+' et marque '+B+'.':'Marque en moyenne '+B+' et fait '+A+'.';}
/* la version courte, pour les listes : seulement ce qu'on est en train de choisir */
function moC(p,t){var s=p&&p.ts,m,n,w;if(!s)return '';if(s.length===6)return s[4]>=1?moNb(s,NBI[t])+' par match':'';m=+s[2];if(!m||s[3]==null)return '';
n=t==='but'||t==='dbl'?+s[0]:(t==='passe'?+s[3]:+s[0]+ +s[3]);w=t==='but'||t==='dbl'?['but','buts']:(t==='passe'?['passe','passes']:(XF?['but ou passe','buts ou passes']:['point','points']));return n&&m>=5?moF(n,m,w[0],w[1]):(n||0)+' '+w[n>1?1:0]+' en '+moP(m,'match');}
function moH(p,k){var t=moT(p,k);return t?'<p class="mo-f">'+esc(t)+'</p>':'';}
/* le joueur dans les matchs charges, pour retrouver ses chiffres */
var MOI=[0,'',{}];function moJ(id){id=String(id);if(!XF){var r=chFind(LG==='nhl'?S:K,id);return r&&r.p;}if(Date.now()-MOI[0]>3000||MOI[1]!==LG){var M={};pnJours().forEach(function(j){j.G.forEach(function(V){(V.o.jh||[]).concat(V.o.ja||[]).forEach(function(p){M[p.id]=p;});});});MOI=[Date.now(),LG,M];}return MOI[2][id];}
/* sur sa page : p vient de la fiche du joueur */
function moFi(p){var t=null,f=typeof kSt==='function'?kSt:null,m;if(!p||p.pos==='G'||p.p==='G')return '';if(LG==='tennis')return '';if(XF)t=p.S&&[p.S.g,0,p.S.mj,p.S.a];else if(LG==='nba'){m=p.moy;t=m&&m.n?[m.b,m.a,m.p,m['2'],m.n,0]:null;}else if(LG==='nhl')t=p.cur&&[p.cur.goals,0,p.cur.gamesPlayed,p.cur.assists];else t=f&&[f(p,'g'),0,f(p,'gp'),f(p,'a')];
t=moT({ts:t},'b');return t?'<p class="mo-f">'+esc(t)+'</p>':'';}
/* « En forme en ce moment » : ceux qui ne sont pas favoris pour marquer, mais qui marquent plus que d'habitude. Classes par ce qu'ils ont fait, jamais par la cote. */
function foL(G){var t=VTYP[0],L=[],vu={};if(LG==='tennis')return L;G.forEach(function(V){var o=V.o||{};(XF?[['jh',V.A],['ja',V.B]]:[['je',V.A],['jd',V.B]]).forEach(function(s){(o[s[0]]||[]).forEach(function(p){var q=p[t[0]],x,f;
if(vu[p.id]||p.ab||p.bl||p.off===-1||p.off===0||q==null||(p.pj!=null&&p.pj<80))return;if(LG==='nba'){if(!p.ts||p.ts[NBI[t[0]]]>=20)return;}else if(q>=30)return;
x=pnJ(V,p,s[1],t[0]);f=x&&pnFo(p,x.k);if(!f||!f[3])return;vu[p.id]=1;L.push([p,s[1],x,f]);});});});
return L.sort(function(a,b){return b[3][0]/b[3][1]-a[3][0]/a[3][1]||b[2].p-a[2].p;}).slice(0,5);}
function foHtml(G){var L=foL(G),nm=XF?tn:vCourt;if(!L.length)return '';
return '<h2>En forme en ce moment</h2><p class="x-sub">Pas les favoris, mais ils marquent plus que d’habitude. Le site les choisit sans regarder la cote.</p><ul class="pn-js pn-fl">'+L.map(function(z){var p=z[0];
return '<li><button class="pn-q" data-pid="'+esc(String(p.id))+'"'+(XF?' data-plg="'+esc(z[2].lg)+'"':'')+'>'+vTete2(p.id,z[1])+'<span class="mtx"><b>'+esc(p.nom)+'</b><small>'+esc(nm(z[1]))+'</small></span></button>'+pnB(z[2],LG==='nba'?pnLab(p,VTYP[0][0]):'')+pnFoT(z[2])+'</li>';}).join('')+'</ul><p class="mg">Leur forme est déjà comptée dans le&nbsp;%.'+(LG==='nhl'?' Sur 7&nbsp;961 cas rejoués, on annonçait 17,5&nbsp;% et 17,9&nbsp;% ont marqué.':'')+'</p>';}

/* ---------- la chance du ticket ---------- */
/* Deux paris du meme match vont souvent ensemble (l'un marque, l'autre lui fait la passe ; l'equipe gagne quand il marque).
   Lien mesure sur les vrais matchs, une fois retiree la chance propre de chacun. 0 = aucun lien. */
var PNLH={ab:.11,aa:.06,bb:0,bp:.08,ap:.11,pp:.13},PNLF={ab:.1,aa:0,bb:0,bd:.06,ad:.06,dd:.085,'2a':.08,'2b':0,'2d':.05,'22':0},
PNEH={v:{b:.17,a:.19,p:.24,'2':.26}},PNEF={v:{b:.21,a:.14,d:.23,'2':.15},dc:{b:.17,a:.12,d:.2,'2':.12},n:{b:-.06,a:-.035,d:-.055,'2':-.05}};
/* NBA : mesure sur 3108 matchs, les liens sont tout petits */
var PNNB={'2a':.036,ap:.043,bp:.012},PNNE={p:.066,b:.054,a:.062,'2':.065};
function pnRho(a,b){var h=PNH[a.lg],ea=/^eq:/.test(a.pid),eb=/^eq:/.test(b.pid),t,j,T;if(ea&&eb)return 0;
if(ea||eb){t=ea?a:b;j=ea?b:a;if(a.lg==='nba')return (t.eq===j.eq?1:-1)*(PNNE[j.k.charAt(0)]||0);T=h?PNEH:PNEF;if(t.k==='n')return T.n[j.k]||0;if(t.eq===j.eq)return (T[t.k]||{})[j.k]||0;return -((T[h?'v':(t.k==='v'?'dc':'v')]||{})[j.k]||0);}
if(a.lg==='nba')return a.eq===b.eq?PNNB[[a.k.charAt(0),b.k.charAt(0)].sort().join('')]||0:0;if(a.eq!==b.eq)return 0;var k=[a.k,b.k].sort().join('');return h?(/2/.test(k)?.1:PNLH[k]||0):(PNLF[k]||0);}
/* Deux coequipiers : plus ils sont bons, plus leurs points vont ensemble (meme ligne, meme jeu de puissance).
   Lien = k x la chance de l'un x la chance de l'autre. NHL : regle sur 2 saisons, retrouve a l'identique sur les 2 suivantes ; KHL, Liiga, Ligue Magnus, foot : mesures a part. */
var PNK={h:{pp:.7,ap:.8,bp:.79,ab:1.52,aa:.62,bb:0,'2p':1.37,'22':3.45,'2b':1.75,'2a':1.66},f:{dd:1.05,ad:1.5,bd:1.05,ab:3,aa:0,bb:0,'2d':1.1,'2a':4.5,'2b':0,'22':0}},PNKL={khl:1.3,liiga:1.05,magnus:0.55};
function pnEq(x){return /^eq:/.test(x.pid);}
function pnLien(a,b,p,q){if(a.lg==='nba'||pnEq(a)||pnEq(b))return pnRho(a,b);if(a.eq!==b.eq)return 0;return Math.min(.5,((PNH[a.lg]?PNK.h:PNK.f)[[a.k,b.k].sort().join('')]||0)*(PNKL[a.lg]||1)*p*q);}
/* A 3, 4, 5 joueurs de la meme equipe, les liens se recoupent : chaque paire compte moins. N : joueurs par equipe dans le ticket */
function pnNb(X){var N={};X.forEach(function(x){if(!pnEq(x))N[x.eq]=(N[x.eq]||0)+1;});return N;}
function pnAm(a,b,N){if(a.lg==='nba')return 1;var t=pnEq(a)?a:(pnEq(b)?b:null),j=t===a?b:a,n=N[j.eq]||1;return t?Math.pow(n,t.k!=='n'&&t.eq===j.eq?-.7:-.1):2/Math.max(2,n);}
/* V : [{x, p entre 0 et 1}] d'un meme match */
function pnGr(V){var p=1,s=0,mi=1,l=0,i,j,a,b,r,N=pnNb(V.filter(function(z){return z.p<1;}).map(function(z){return z.x;}));V.forEach(function(z){p*=z.p;s+=z.p;mi=Math.min(mi,z.p);});if(V.length<2||p<=0)return p;
for(i=0;i<V.length;i++)for(j=0;j<i;j++){a=V[i].p;b=V[j].p;if(a<1&&b<1&&(r=pnLien(V[i].x,V[j].x,a,b)))l+=pnAm(V[i].x,V[j].x,N)*Math.log(Math.max(.05,1+r*Math.sqrt((1-a)*(1-b)/(a*b))));}
return Math.max(0,s-(V.length-1),Math.min(mi,p*Math.exp(l)));}
/* La cote de plusieurs paris d'un meme match. Un site de paris (« MyMatch », « MyCombi »...) ne multiplie pas : ces paris passent souvent
   ensemble, donc il baisse la cote (le meme lien que pour la chance), puis il reprend sa marge a chaque pari ajoute (environ 6 %).
   Sa formule exacte n'est pas publique ; reglee sur un vrai ticket : 1,30 x 1,26 x 1,38 = 2,26 -> 1,94. Que des buteurs : simple
   multiplication (mesure sur 590 vrais combines de buteurs). Jamais plus que la multiplication, jamais moins que la plus grosse cote seule. */
var PNMG=1.06;
function pnCm(V){var c=1,l=0,m=1,b=1,i,j,n=V.length,N=pnNb(V);V.forEach(function(x){c*=x.c;m=Math.max(m,x.c);if(x.k!=='b')b=0;});if(n<2||b)return c;
for(i=0;i<n;i++)for(j=0;j<i;j++)l+=pnAm(V[i],V[j],N)*Math.log(Math.max(.05,1+pnRho(V[i],V[j])*Math.sqrt(Math.max(0,(V[i].c-1)*(V[j].c-1)))));
return Math.min(c,Math.max(m,c/Math.exp(l)/Math.pow(PNMG,n-1)));}
/* tout le ticket (w0 : l'etat des paris a un autre moment, arret.py) : p = la chance que tout passe, c = la cote totale, cx = toutes les cotes multipliees, mm = des paris du meme match */
function pnTot(L,w0){var G={},c=1,cx=1,p=1,s=1,mm=0,W=w0||L.map(pnVal);L.forEach(function(x,i){var w=W[i];if(w.r==='r')return;cx*=x.c;s*=w.p/100;var k=x.lg+'|'+x.mid;(G[k]=G[k]||[]).push({x:x,p:w.p/100});});
for(var k in G){if(G[k].length>1)mm=1;p*=pnGr(G[k]);c*=pnCm(G[k].map(function(z){return z.x;}));}return {p:p,c:c,cx:cx,mm:mm,W:W,n:L.length,q:s>0?p/s:1};}

/* ---------- en direct : ou en est ce pari ? ---------- */
/* le match, s'il est deja charge dans la page (sinon on garde le % du depart) */
function pnVoit(x){if(XF?PNH[x.lg]:x.lg!==LG)return null;var r=null;
if(XF){var M=fMc(x.lg,x.mid),c=fLv(findCard(x.lg,x.mid)||M);if(!c)return null;r={o:c,e:fEt(c),V:pnMatch(c)};var q=/^eq:/.test(x.pid)?null:fDans(c,x.pid,M);r.p=q&&q.p;r.C=fCompte(c)(x.pid);
if(r.e==='L')r.f=fRem(c.clk);return r;}
if(LG!=='nhl'&&!K)return null;return withLg(LG,function(){var z=vTrouve(x.m);if(!z||String(z.a.id)!==String(x.mid))return null;var a=z.a,m=z.m;r={o:a,m:m,e:vEtat(m),V:pnMatch(a,z.n)};
['je','jd','jxe','jxd'].forEach(function(k){(a[k]||[]).forEach(function(p){if(!r.p&&String(p.id)===x.pid)r.p=p;});});r.C=r.p?vCompte(a,m,z.j)(r.p):[0,0];
if(r.e==='L')r.f=pnReste(m,(x.eq===a.dom?1:-1)*((+m.sd||0)-(+m.se||0)),vSerie(m)||vSerie(a));
return r;});}
/* La part de ses chances qu'un joueur garde, selon la minute et le score. En fin de match il en reste plus que ne le dit le chrono : gardien sorti,
   prolongation si c'est a egalite. Mesure sur 1 312 matchs NHL de 2025-26, verifie sur 589 matchs de cette saison (a la 58e minute : 5,1 % pour de vrai, 5,2 % ici, 2 % avant).
   Une ligne par ecart au score, vu de l'equipe du joueur : -2 et moins, -1, 0, +1, +2, +3 et plus. Hockey seulement (NBA : nba_vues.py). */
var PNMN=[0,5,10,15,20,25,30,35,40,45,50,52,54,56,58,59],PNPR=[[1,.93,.859,.813,.757,.669,.573,.477,.362,.276,.186,.152,.122,.088,.038,.021],
[1,.953,.921,.826,.728,.623,.525,.437,.367,.288,.211,.183,.16,.135,.092,.049],
[1,.932,.839,.762,.703,.642,.559,.477,.38,.308,.24,.204,.173,.14,.115,.115],
[1,.911,.844,.795,.719,.62,.539,.463,.38,.331,.247,.233,.212,.179,.154,.095],
[1,.961,.835,.752,.664,.581,.526,.444,.378,.276,.251,.24,.223,.201,.148,.078],
[1,.933,.882,.747,.655,.553,.477,.392,.315,.271,.213,.179,.149,.109,.054,.024]],PNPO=.115;
/* les minutes deja jouees ; sans chrono (KHL) : l'estimation du serveur (m.em), sinon le milieu du tiers-temps */
function pnMin(m){if(!m.clock&&m.em!=null)return +m.em;var t=String(m.clock||'').split(':'),per=Math.max(1,+m.per||1),cr=t.length===2?(+t[0]||0)+(+t[1]||0)/60:(per>3?2.5:10);return per>3?60+Math.max(0,5-cr):Math.min(60,(per-1)*20+Math.max(0,20-cr));}
/* dif : buts de son equipe moins ceux d'en face ; ser : match de series (la prolongation dure jusqu'au but) */
function pnReste(m,dif,ser){var per=+m.per||1,t=pnMin(m),d=Math.max(-2,Math.min(3,Math.round(+dif||0))),L=PNPR[d+2],o=ser?.167:PNPO,i=0,n=PNMN.length-1;
if(per>3)return ser?o:(per>4?0:o*Math.max(0,1-(t-60)/5));while(i<n&&PNMN[i+1]<=t)i++;
return (i===n?L[n]+((d?0:PNPO)-L[n])*Math.min(1,t-59):L[i]+(L[i+1]-L[i])*(t-PNMN[i])/(PNMN[i+1]-PNMN[i]))+(ser&&!d?(o-PNPO)*Math.max(0,1-(60-t)/20):0);}
function pnFait(x,C){if(x.lg==='nba'){var kb=nbK(x.k);return !!kb&&C[kb[0]]>=kb[1];}var g=C[0],a=C[1],h=PNH[x.lg];return x.k==='b'?g>0:(x.k==='a'?a>0:(x.k==='2'?(h?g+a>1:g>1):g+a>0));}
/* % maintenant, et r : g = passe, p = rate, r = rembourse */
function pnVal(x){if(x.r)return {r:x.r,p:x.r==='p'?0:100,e:'F'};var z=null;try{z=pnVoit(x);}catch(e){}if(!z||!z.e)return axVoit(x)||{p:x.p,e:''};if(x.lg==='tennis')return teVal(x,z);var eq=/^eq:/.test(x.pid),l,n,p,o=z.o;
if(z.e==='R')return {r:'r',p:100,e:'F'};
if(!eq&&x.lg==='nba'&&z.m&&!z.m.j)return axVoit(x)||{p:x.p,e:z.e};
if(!eq){if(pnFait(x,z.C))return {r:'g',p:100,e:z.e};if(z.e==='F')return {r:z.p&&(z.p.jou===0||z.p.off===-1||(x.lg==='nba'&&!z.C.jou))?'r':'p',p:0,e:'F'};if(x.lg==='nba')return {p:nbVivant(x,z),e:'L'};if(axSort(x))return {p:0,e:'L',so:1};
var h2=x.k==='2',bp=h2&&z.p?(PNH[x.lg]?z.p.point:z.p.but):null;if(bp!=null){l=-Math.log(1-Math.min(.99,bp/100))*z.f;n=PNH[x.lg]?z.C[0]+z.C[1]:z.C[0];p=n?1-Math.exp(-l):1-Math.exp(-l)*(1+l);}else p=1-Math.pow(1-Math.min(.99,x.p/100),z.f);return {p:100*p,e:'L'};}
if(XF){if(z.e==='F'){if(o.ap||o.tab||o.bh==null)return {p:x.p,e:'F'};var g=o.bh>o.ba?o.h:(o.bh<o.ba?o.a:'N'),q=x.pid.slice(3),w=x.k==='n'?g==='N':g===q||(x.k==='dc'&&g==='N');return {r:w?'g':'p',p:w?100:0,e:'F'};}
var P=liveP(o)||pnP3(o);if(!P)return {p:x.p,e:'L'};p=x.k==='n'?P[1]:(x.eq===o.h?P[0]:P[2])+(x.k==='dc'?P[1]:0);return {p:p,e:'L'};}
var dom=x.pid.slice(3)===o.dom;if(z.e==='F'){n=(+z.m.sd>+z.m.se)===dom;return {r:n?'g':'p',p:n?100:0,e:'F'};}p=liveProba(o,z.m);return {p:isNaN(p)?x.p:(dom?p:100-p),e:'L'};}

/* ---------- les mots ---------- */
function pnPc(p){var v=100*p;return v>=99.5?(p>=1?'100':'99'):(v>=10?String(Math.round(v)):(v>=.095?v.toFixed(1).replace('.',','):(v>=.01?v.toFixed(2).replace('.',','):(v>0?'<0,01':'0'))));}
/* le meme, a mettre dans une page */
function pnPh(p){return esc(pnPc(p));}
function pnFois(p){var v=100*p;if(p>=1)return 'Tout est passé';if(v>=30)return 'Ça passe '+smFois(v).t;if(v<=0)return 'C’est raté';var n=1/p;if(n>=1e6)return 'Moins d’une fois sur un million';n=n>=1000?Math.round(n/100)*100:(n>=100?Math.round(n/10)*10:Math.round(n));return 'Ça passe environ 1 fois sur '+tkMil(n);}
function pnNiv(p){return p>=.5?['n1','Bonnes chances']:(p>=.25?['n2','Possible']:(p>=.1?['n3','Risqué']:['n4',p>=.001?'Très risqué':'Presque impossible']));}
/* les nombres geants, en court : 1,3 M (millions), 28 Md (milliards) */
function pnGd(v){var a=v>=1e9?[1e9,' Md']:[1e6,' M'],n=v/a[0];return n>=1000?'1000 Md +':(n<10?n.toFixed(1).replace('.',',').replace(',0',''):Math.round(n))+a[1];}
function pnC(c){return c>=999999.5?pnGd(c):(c>=100?tkMil(c):prC(c));}
function pnEu(v){return (v>=999999.5?pnGd(v):(v>=1000?tkMil(v):prE(v).replace(/,00$/,'')))+'&nbsp;€';}
function pnN(n){return n+' pari'+(n>1?'s':'');}
function pnOu(x){var t=x.lg==='tennis'&&Date.parse(x.u||''),z=t?new Date(t):0,q=z?z.getFullYear()+'-'+('0'+(z.getMonth()+1)).slice(-2)+'-'+('0'+z.getDate()).slice(-2):x.d,n=(x.lg==='nhl'||x.lg==='nba')&&x.h&&x.h<'09',j=q===caJour(),d=q?new Date(q+'T12:00:00').toLocaleDateString('fr-FR',{weekday:'short',day:'numeric'}):'';return esc(x.A)+' – '+esc(x.B)+(d?', '+(j?(n?'cette nuit':'aujourd’hui'):(n?'nuit du ':'')+esc(d).replace(' ','&nbsp;'))+(x.h?', '+esc(x.h):''):'');}

/* ---------- ajouter, enlever ---------- */
function pnTouche(id){var x=PNX[id],i=-1,e;PN.L.forEach(function(y,j){if(y.id===id)i=j;});if(i>=0){PN.L.splice(i,1);pnDit('');}
else{if(!x)return;e=/^eq:/.test(x.pid);var n0=PN.L.length;PN.L=PN.L.filter(function(y){return y.lg!==x.lg||String(y.mid)!==String(x.mid)||(e?!/^eq:/.test(y.pid):y.pid!==x.pid);});
if(PN.L.length>=PNMAX){pnDit(PNMAX+' paris au plus dans un ticket');pnSync();return;}pnDit(PN.L.length<n0?'Remplacé : un seul pari par '+(x.lg==='tennis'?'match':(e?'équipe':'joueur')):'');PN.L.push(x);pnBou=1;}
pnMet();pnSync();}
var pnBou=0,PND='',PNDT=0;
function pnDit(t){PND=t;clearTimeout(PNDT);if(t)PNDT=setTimeout(function(){PND='';pnBar();},2600);}
/* les % et les cotes suivent le site ; un match commence quitte le panier */
function pnMaj(){if(!XF&&LG!=='nhl'&&!K)return 0;return withLg(LG,pnMaj0);}
function pnMaj0(){var n=PN.L.length,ch=0;PN.L=PN.L.filter(function(x){var z=null,t=Date.parse(x.u||'');try{z=pnVoit(x);}catch(e){}if((z&&z.e)||(!isNaN(t)&&t<=Date.now()))return false;
if(z){var y=null,V=z.V,s=x.s?pnPro(x.mid,x.pid,x.k):null;if(s)y={p:Math.max(1,Math.min(99,Math.round(pnSp(s)))),c:s.c,ub:s.ub?1:0};else if(/^eq:/.test(x.pid))pnE(V).concat(pnE2(V)).forEach(function(q){if(q.id===x.id)y=q;});else if(z.p&&!z.p.ab){y=pnRe(V,z.p,x);}if(y&&(y.p!==x.p||y.c!==x.c||y.ub!==x.ub)){x.p=y.p;x.c=y.c;x.ub=y.ub;ch=1;}if(z.p)pnFoM(x,z.p);}return true;});
if(PN.L.length<n){delete PN.r;pnDit(n-PN.L.length>1?n-PN.L.length+' paris enlevés : matchs commencés':'1 pari enlevé : match commencé');ch=1;}if(ch)pnMet();return ch;}

/* ---------- la barre du bas ---------- */
function pnBar(){var b=document.getElementById('pnb'),n=PN.L.length;document.body.classList.toggle('pnon',!!n);
if(!b){b=document.createElement('button');b.id='pnb';b.className='pn-bar';b.setAttribute('data-pno','1');document.body.appendChild(b);}
if(!n){b.hidden=true;PNP=null;if(b._h){b._h='';b.innerHTML='';}return;}
var T=pnMoi(),h='<span class="pn-n">'+n+'</span><span class="pn-t"><b>'+(PND?esc(PND):'Mon ticket')+'</b><small>'+(n>1?'cote '+pnC(T.c):esc(PN.L[0].n))+'</small></span><span class="pn-v"><b>'+pnPh(T.p)+'</b>&nbsp;%</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 15l6-6 6 6"/></svg>';
b.hidden=false;if(b._h!==h){b._h=h;b.innerHTML=h;b.setAttribute('aria-label','Ouvrir mon ticket : '+pnN(n)+', '+pnPc(T.p)+' % de chances');pnCompte(b.querySelector('.pn-v b'),T.p);}
if(pnBou){pnBou=0;b.classList.remove('bou');void b.offsetWidth;b.classList.add('bou');}}
/* le nombre glisse vers sa nouvelle valeur */
function pnCompte(el,p){var a=PNP,t0=0,f=pnPc(p);PNP=p;if(!el||a==null||Math.abs(a-p)<.005||document.body.classList.contains('calme')||(window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches))return;
el.textContent=pnPc(a);function pas(t){if(!el.isConnected)return;if(!t0)t0=t;var k=Math.min(1,(t-t0)/320);k=1-Math.pow(1-k,3);el.textContent=k>=1?f:pnPc(a+(p-a)*k);if(k<1)requestAnimationFrame(pas);}requestAnimationFrame(pas);setTimeout(function(){if(el.isConnected)el.textContent=f;},420);}
function pnSync(){pnBar();mxVeille();[].forEach.call(document.querySelectorAll('[data-pn]'),function(b){var o=pnA(b.getAttribute('data-pn'));if(b.classList.contains('on')!==o){b.classList.toggle('on',o);b.setAttribute('aria-pressed',o);}});
[].forEach.call(document.querySelectorAll('[data-pnl]'),function(b){b.innerHTML=pnDans(b.getAttribute('data-pnl'));});if(document.querySelector('#feu .pn-s'))pnFeu();if(NV.v==='jour')prRe();}

/* ---------- le ticket ouvert ---------- */
function pnGros(p,sous){var v=pnNiv(p);return '<div class="pn-g '+v[0]+'"><b class="pn-p"><span>'+pnPh(p)+'</span><i>%</i></b><div><b>'+v[1]+'</b><span>'+pnFois(p)+(sous||'')+'</span></div></div>';}
function pnLi(x,w,fin,tag){return '<li><div class="mli pn-l">'+pnTete(x)+'<span class="mtx"><b>'+esc(x.n)+'</b><small>'+esc(prTx(pnQuoi(x)))+' : <strong>'+(w&&!w.r?(w.p>=10?Math.round(w.p):prP(w.p)):x.p)+'&nbsp;%</strong>'+(pnAbs(x)&&!(w&&w.r)?' <em class="pn-ab">'+pnAbs(x)+'</em>':'')+'</small>'+(tag||'')+'</span><span class="pn-o">'+prC(x.c)+'</span>'+fin+'</div>'+(w&&(w.r||w.e)?'':pnFoT(x))+'</li>';}
/* ---------- qui ne joue pas ? ---------- */
/* le site relit les blesses et les compositions officielles : on lui demande pour les joueurs des 12 prochaines heures (NHL, NBA, foot), toutes les 5 minutes */
function pnAbs(x){var r=PNA[x.lg+'|'+x.pid],t=Date.parse(x.u||'');return r&&t>Date.now()-3e5&&t<Date.now()+432e5?({banc:'remplaçant',susp:'sans doute suspendu'}[r[0]]||'ne joue pas'):'';}
function pnQui(){var now=Date.now(),L=[],vu={},neuf=0;if(PNAB||now-PNAT<1e4)return;PN.L.concat.apply(PN.L,PNT.map(function(T){return T.L;})).forEach(function(x){var t=Date.parse(x.u||''),k=x.lg+'|'+x.pid;if(vu[k]||x.r||/^eq:/.test(x.pid)||x.lg==='khl'||x.lg==='liiga'||x.lg==='magnus'||!(t>now-3e5&&t<now+432e5)||L.length>=60)return;vu[k]=1;L.push([x.lg,x.pid,x.eq,x.n]);if(!PNAV[k])neuf=1;});
if(!L.length||(!neuf&&now-PNAT<3e5))return;PNAB=1;PNAT=now;api('/api/alertes',{q:'qui',L:L}).then(function(d){PNAB=0;if(!d||!d.ok||!d.r)return;var a=JSON.stringify(PNA);L.forEach(function(z){var k=z[0]+'|'+z[1];PNAV[k]=1;if(d.r[k])PNA[k]=d.r[k];else delete PNA[k];});if(JSON.stringify(PNA)!==a){pnSync();if(NV.v==='ticket'||NV.v==='recu')prRe();}},function(){PNAB=0;});}
/* « Hughes ne joue pas » en haut du ticket */
function pnAbsL(L,t){var A=L.filter(function(x){return !x.r&&pnAbs(x);});return A.map(function(x){return '<p class="pn-no"><b>'+esc(x.n)+' : '+pnAbs(x)+'</b><span>'+esc((PNA[x.lg+'|'+x.pid]||[])[1]||'')+'</span></p>';}).join('')+(A.length&&t?'<p class="mg">'+t+'</p>':'');}
/* le ticket range par match : [[les places de ses paris dans L], ...], le premier match a commencer d'abord */
function pnParM(L){var G={},O=[];L.forEach(function(x,i){var k=x.lg+'|'+x.mid;if(!G[k]){G[k]=[];O.push(G[k]);}G[k].push(i);});return O.map(function(I,n){return [Date.parse(L[I[0]].u||'')||0,n,I];}).sort(function(a,b){return a[0]-b[0]||a[1]-b[1];}).map(function(z){return z[2];});}
/* le titre d'un match : ses equipes, son heure, et la cote de ses paris s'il y en a plusieurs */
function pnTm(L,I,W){var x=L[I[0]],V=I.filter(function(i){return !W||W[i].r!=='r';}).map(function(i){return L[i];}),q=pnOu(x),e=esc(x.A)+' – '+esc(x.B);
return '<div class="pn-mt"><span><b>'+e+'</b><small>'+(I.length>1?pnN(I.length)+(q.length>e.length?', ':''):'')+q.slice(e.length+2)+'</small></span>'+(V.length>1?'<span class="pn-cb"><small>cote</small><b>'+pnC(pnCm(V))+'</b></span>':'')+'</div>';}
function pnHtml(){var L=PN.L,T=pnMoi(),n=L.length,M=mxEtat(L,T.W),h=vHd('Mon ticket',PN.r?'Tu changes un ticket':pnN(n)+', pour de faux')+'<div class="pn-s">'+pnGros(T.p)+pnAbsL(L,M&&pnAbs(M.o)?'Plus bas, choisis quelqu’un à sa place. Ou enlève ce pari avec la croix.':'Enlève ce pari avec la croix, puis choisis quelqu’un d’autre.');
h+=pnParM(L).map(function(I){return '<section class="pn-gm">'+pnTm(L,I,T.W)+'<ul class="mul">'+I.map(function(i){var x=L[i];return pnLi(x,T.W[i],'<button class="pn-x" data-pnx="'+esc(x.id)+'" aria-label="Enlever '+esc(x.n)+'">'+vIc('x')+'</button>',mxTag(M,i));}).join('')+'</ul></section>';}).join('')+mxHtml(M,L,T.W);
if(n>4){var mo=Math.round(T.W.reduce(function(s,w){return s+w.p/100;},0));if(mo<n)h+='<p class="pn-i">En moyenne, <b>'+mo+' de tes '+n+' paris</b> passent. Pour gagner, il faut les '+n+'.</p>';}
if(n>1&&!M){var b=0;L.forEach(function(x,i){if(T.W[i].p<T.W[b].p)b=i;});var q=pnTot(L.filter(function(x,i){return i!==b;})).p;if(pnPc(q)!==pnPc(T.p))h+='<p class="pn-i">Le plus risqué : <b>'+esc(L[b].n)+'</b>. Sans ce pari, ta chance passe de '+pnPh(T.p)+' à <b>'+pnPh(q)+'&nbsp;%</b>.</p>';}
if(T.mm){var bs=T.cx>T.cs*1.004?'<b>'+pnC(T.cs)+'</b> et pas '+pnC(T.cx)+', comme sur les sites de paris.':'';
h+='<p class="pn-i">'+(T.q>1.02?'Tes paris du même match vont bien ensemble : ta chance monte un peu'+(bs?', mais la cote totale baisse : '+bs:'.'):(T.q<.98?'Dans un même match, tes paris se gênent : quand un joueur marque, son équipe gagne plus souvent. Ta chance baisse un peu.'+(bs?' La cote totale aussi : '+bs:''):(bs?'Avec des paris du même match, la cote totale baisse : '+bs:'Tu as des paris du même match.')))+'</p>';}
h+=pxHtml(T)+'<div class="pn-m d"><div><small>Ma mise</small><span class="pn-mi"><button data-pnmi="-1" aria-label="Moins">&minus;</button><label><input id="pnmi" inputmode="decimal" autocomplete="off" aria-label="Ma mise en euros" value="'+String(PN.m).replace('.',',')+'">€</label><button data-pnmi="1" aria-label="Plus">+</button></span></div><div><small>Si tout passe</small><b data-pnga="1">'+pnEu(PN.m*T.c)+'</b></div></div>';
h+='<p class="pn-i pn-sc">'+'Le&nbsp;% vient des vrais chiffres du joueur et du match. <b>Jamais de la cote.</b>'+(L.some(function(x){return x.mo;})?' La moyenne, c’est toute sa saison ; le&nbsp;% regarde aussi l’adversaire, son temps de jeu et ses occasions.':'')+(L.some(function(x){return /^(ucl|uel|uecl)$/.test(x.lg);})?' Sauf en Coupe d’Europe : le site regarde aussi les cotes du match pour savoir quelle équipe est la plus forte.':'')+'</p>';
return h+'<div class="mac"><button class="mbt p" data-pnsim="1">'+(PN.r?'Remplacer l’ancien ticket':'Simuler ce ticket')+'</button>'+evBtn('')+(NV.v==='ticket'&&PNV==='c'?'':'<button class="mbt" data-pnaj="1">Ajouter un pari</button>')+'<button class="mbt" data-pnvide="1">Tout enlever</button></div></div>';}
function pnOuvre(){pnMaj();pnBar();pnQui();if(!PN.L.length)return;feu(pnHtml(),'Mon ticket');}
function pnFeu(){var d=document.querySelector('#feu .mfeu');if(!d)return;if(!PN.L.length){ovClose();return;}var e=d.querySelector('.pn-p span'),a=e?e.textContent:'',y=d.scrollTop,i=document.activeElement;if(i&&(i.id==='pnmi'||i.id==='pxco')){pnGain();return;}
d.innerHTML=typo(pnHtml());d.scrollTop=y;var b=d.querySelector('.pn-p');if(b&&b.textContent.replace('%','')!==a)b.classList.add('bou');}
function pnGain(){var g=document.querySelector('[data-pnga]');if(g)g.innerHTML=pnEu(PN.m*pnMoi().c);}
/* sous la fiche d'un joueur */
function pnDans(k){var n=PN.L.length;return PN.L.some(function(x){return x.mid+'|'+x.pid===k;})?'<span class="mok">&#10003; Dans ton ticket</span> : '+pnN(n)+', '+pnPh(pnTot(PN.L).p)+'&nbsp;% de chances.':'Touche une cote pour l’ajouter à ton ticket.';}
function pnFiche(o,n,p,eq,e){var V=pnMatch(o,n);if(p.ab||!pnOuv(V,e))return '';loadPro();var L=VTYP.map(function(t){return pnB(pnJ(V,p,eq,t[0]));}).join('');return '<h2>Mon ticket</h2><div class="pn-4">'+L+'</div><p class="mg" data-pnl="'+esc(V.id+'|'+p.id)+'">'+pnDans(V.id+'|'+p.id)+'</p>';}
/* sous un prono du site */
function pnProno(x){var t=Date.parse(x.utc||'');if(x.r||/^db/.test(x.k)||x.k==='e'||(XF&&x.k==='p')||!(t>Date.now()))return '';var lg=XF?x.cp:LG,d=PRO&&PRO.night,A=x.dom?x.opp:x.eq,B=x.dom?x.eq:x.opp;if(XF){A=x.dom?x.eq:x.opp;B=x.dom?x.opp:x.eq;}
var V={id:x.mid,m:XF?lg+'|'+x.mid+'|'+d:d+'|'+A+'@'+B,d:d,h:x.h,u:x.utc,A:A,B:B,lg:lg},l=pnLeg(V,x.pid,x.k,pnSp(x),/^eq:/.test(x.pid)?vNom(x.eq):x.n,x.eq);if(l)l.s=1;return l?'<div class="pn-1">'+pnB(l)+'<p class="mg" data-pnl="'+esc(x.mid+'|'+x.pid)+'">'+pnDans(x.mid+'|'+x.pid)+'</p></div>':'';}

/* ---------- la page ---------- */
var PNIC='<svg class="pn-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7h18v3a2 2 0 0 0 0 4v3H3v-3a2 2 0 0 0 0-4z"/><path d="M14 7v10" stroke-dasharray="2 2"/></svg>';
function pnEntree(){var n=pnAtt();return '<button class="pn-e" data-pnv="">'+PNIC+'<span><b>Compose ton ticket</b><small>'+(n?n+' ticket'+(n>1?'s':'')+' en attente de résultat':'Choisis tes joueurs, le site calcule ta chance')+'</small></span>'+vIc('d')+'</button>';}
function pnBtn(o,n,e){var V=pnMatch(o,n);return pnOuv(V,e)?'<button class="mbt pn-mb" data-pnv="'+esc(V.m)+'">'+PNIC+'Faire un ticket avec ce match</button>':'';}
function pnJours(){var L=[];vJours().forEach(function(j){if(!XF&&j.k==='h')return;var G=(j.g||[]).map(function(o){var c=XF?fLv(o):o,e=XF?fEt(c):vEtat(vLv(o,j.k)),V=pnMatch(c,XF?null:j.n);return pnOuv(V,e)?V:null;}).filter(Boolean);if(G.length)L.push({k:j.n,t:XF?fJl(j.k):j.t,G:G});});return L;}
function pnCarte(V,on){var o=V.o,E=pnE(V),nm=XF?tn:vCourt;var h='<li class="pn-ma'+(on?' on':'')+'"><button class="pn-h" data-pnm="'+esc(V.m)+'" aria-expanded="'+on+'">'+vCar(V.A)+'<span class="pn-eq"><b>'+esc(nm(V.A))+'</b><b>'+esc(nm(V.B))+'</b></span>'+vCar(V.B)+'<span class="pn-hr">'+esc(V.h||'')+'</span><i class="pn-ch"></i></button>';
if(E.length)h+='<div class="pn-w'+(E.length>2?' t':'')+'">'+E.map(function(x){return pnB(x,x.k==='n'?'Nul':esc(nm(x.eq)));}).join('')+'</div>';if(!on)return h+'<button class="pn-pl" data-pnm="'+esc(V.m)+'">Choisir des joueurs</button></li>';
if(XF){var D2=pnE2(V);if(D2.length)h+='<div class="pn-w d">'+D2.map(function(x){return pnB(x,esc(nm(x.eq))+' ou nul');}).join('')+'</div>';}
var L=[],vu={},M=null;if(XF){var kc=V.lg+'|'+V.id,Z=MC[kc];M=fMc(V.lg,V.id);if((!Z||Date.now()-Z.t>90000)&&!ldg['m'+kc]){ldg['m'+kc]=1;loadMatch(V.lg,V.id,function(m){ldg['m'+kc]=0;if(!m)MC[kc]={t:Date.now()-60000,m:M,ko:1};prRe();},1);}}
(XF?[['jh',V.A],['ja',V.B]]:[['je',V.A],['jd',V.B]]).forEach(function(s){[M,o].forEach(function(z){(z&&z[s[0]]||[]).forEach(function(p){if(vu[p.id]||p.ab||p.off===-1)return;vu[p.id]=1;L.push([p,s[1]]);});});});
if(!L.length)return h+'<p class="mg pn-vi">Les joueurs arrivent un peu avant le match.</p></li>';
var t=PNTY||VTYP[0][0];L=L.filter(function(z){return z[0][t]!=null;}).sort(function(a,b){return vTv(b[0],t)-vTv(a[0],t);});
h+=vSeg('pnty',t,VTYP.map(function(z){return [z[0],z[1]];}),' mty')+'<ul class="pn-js">'+L.slice(0,PNTO===V.m?99:8).map(function(z){var p=z[0],eq=z[1];return '<li><button class="pn-q" data-pid="'+esc(String(p.id))+'"'+(XF?' data-plg="'+esc(V.lg)+'"':'')+'>'+vTete2(p.id,eq)+'<span class="mtx"><b>'+esc(p.nom)+'</b><small>'+esc(nm(eq))+(p.pj!=null&&p.pj<90||p.off===0||p.tit===0&&p.off!==1?', pas sûr de jouer':'')+'</small>'+(moC(p,t)?'<span class="pn-cb">'+esc(moC(p,t))+'</span>':'')+'</span></button>'+pnB(pnJ(V,p,eq,t),pnLab(p,t))+'</li>';}).join('')+'</ul>';
if(L.length>8&&PNTO!==V.m)h+='<button class="mpl" data-pnto="'+esc(V.m)+'">Voir tous les joueurs</button>';return h+'</li>';}
function rTicket(){if(!PNX)return '<p class="mvide">Chargement…</p>';loadPro();var n=PNT.length,h='<h1>Mon ticket</h1>'+vSeg('pnvu',PNV,[['c','Composer'],['t','Mes tickets'+(n?' ('+n+')':'')]]);if(PNV==='t')return h+pnMes();
if(XF){if(!D[LG])loadData(LG);if(AV[LG]===undefined)loadAv(LG);}else if(LG==='nhl'&&!AV)avSoon();
h+='<p class="x-sub">Touche une cote pour l’ajouter. C’est pour de faux, sans argent.</p><button class="mbt pn-lg" data-lgs="1">'+(LG==='nhl'?'NHL':esc(ligNom()))+' <span>Changer de ligue</span></button>';
var J=pnJours(),k=PNJ[LG],j=null;if(PNM)J.forEach(function(z){if(z.G.some(function(V){return V.m===PNM;})&&!k)k=z.k;});J.forEach(function(z){if(z.k===k)j=z;});j=j||J[0];
if(!j)return h+'<p class="mvide">'+((XF?D[LG]:(LG==='nhl'?AV:S.an))?'Pas de match à venir dans cette ligue pour le moment. Essaie une autre ligue.':'Chargement des matchs…')+'</p>';
if(J.length>1)h+=vSeg('pnj',j.k,J.map(function(z){return [z.k,z.t];}),' mjrs');
return h+pnCartes(j.G)+foHtml(j.G)+'<p class="mg mb">Si un joueur ne joue pas, son pari est remboursé. Tu peux mélanger plusieurs ligues, et même le hockey, le basket, le tennis et le foot.</p>'+VJEU;}
function pnCartes(G){return '<ul class="pn-ms">'+G.map(function(V){return pnCarte(V,V.m===PNM);}).join('')+'</ul>';}

/* ---------- mes tickets ---------- */
/* la cote du site pour tous ces paris, meme ceux rembourses */
function pnCx(L){var G={},c=1,k;L.forEach(function(x){k=x.lg+'|'+x.mid;(G[k]=G[k]||[]).push(x);});for(k in G)c*=pnCm(G[k]);return c;}
function pnEtat(T){var W=T.L.map(pnVal),R=W.map(function(w){return w.r||'';}),r=R.indexOf('p')>=0?'p':(R.indexOf('')>=0?'':(R.every(function(z){return z==='r';})?'r':'g')),t=pnTot(T.L,W);
return {W:W,r:r,p:t.p,c:+T.ct>1&&r!=='r'?Math.max(1,T.ct*t.c/pnCx(T.L)):t.c,l:!r&&W.some(function(w){return w.e==='L';}),ok:R.filter(function(z){return z==='g';}).length};}
function pnAtt(){return PNT.filter(function(T){return !pnEtat(T).r;}).length;}
/* un ticket peut changer tant qu'aucun de ses matchs n'a commence */
function pnLibre(T){return T.L.every(function(x){return !x.r&&Date.parse(x.u||'')>Date.now();});}
/* « Changer ce ticket » : il revient dans Mon ticket, et remplacera l'ancien */
function pnChange(b){var i=b.getAttribute('data-pnchg'),T=PNT.filter(function(z){return z.i===i;})[0];if(!T||!pnLibre(T)){prRe();return;}
if(!b._d&&PN.r!==i&&PN.L.some(function(x){return !T.L.some(function(y){return y.id===x.id;});})){b._d=1;b.textContent='Il remplace ton ticket en cours : touche encore';return;}
if(PN.r!==i)PN={L:T.L.slice(0,PNMAX).map(function(x){return vCopie(x);}),m:T.m,r:i};if(+T.ct>1)PN.ct={k:pxK(PN.L),c:+T.ct};pnMet();pnSync();pnOuvre();}
/* les alertes de ces tickets (alertes.py) */
function pnAl(n){var v=faVit();return n||v?'<div class="card pn-al">'+(v||FA.aide?'':'<b class="fa-t">Ton téléphone peut suivre ton ticket</b>')+faAl(1)+'</div>':'';}
/* on arrive d'une alerte : la page Mes tickets, avec le bon ticket ouvert */
function pnMontre(i){PNV='t';if(i)PRO_D['pnt'+i]=1;pnAller();if(i)setTimeout(function(){var e=document.querySelector('[data-pli="pnt'+i+'"]');if(e)e.scrollIntoView({block:'center'});},420);}
function pnMes(){pnRegle();pnQui();axLit();if(!PNT.length)return '<p class="mvide">Pas encore de ticket. Compose-en un : le site te dira ensuite tout seul s’il est passé.</p>';
var n=0,g=0,s=0,h='',H=PNT.map(function(T,i){var e=pnEtat(T),k='pnt'+T.i,ga=T.m*e.c;if(e.r==='g'||e.r==='p'){n++;if(e.r==='g'){g++;s+=ga-T.m;}else s-=T.m;}
var t=e.r==='g'?'<span class="mok">&#10003; Passé</span>':(e.r==='p'?'<span class="mko">&#10007; Raté</span>':(e.r==='r'?'Remboursé':(e.l?'<span class="mdi">En direct</span> : '+pnPh(e.p)+'&nbsp;%':pnPh(e.p)+'&nbsp;% de chances')));
return '<details class="tk-d pn-d'+(e.r?' res-'+e.r:'')+'" data-pli="'+k+'"'+(PRO_D[k]?' open':'')+'><summary><span class="tk-c"><small>cote</small><b'+(e.c>=1e5?' class="pn-lc"':'')+'>'+pnC(e.c)+'</b></span><span class="tk-t"><b>'+t+'</b><small>'+(e.r==='g'?pnEu(T.m)+' donnaient '+pnEu(ga):(e.r==='p'?pnEu(T.m)+' perdus pour de faux':(e.r==='r'?'mise rendue':pnEu(T.m)+' donnent '+pnEu(ga))))+'</small>'+
[].concat.apply([],pnParM(T.L)).map(function(j,o){var x=T.L[j],w=e.W[j];return '<span class="tk-j'+(T.L.length>5&&o>3?' pl':'')+'">'+pnTete(x)+'<span><b>'+esc(x.n)+'</b><small>'+esc(prTx(pnQuoi(x)))+(w.e==='L'&&!w.r?', <span class="mdi">'+Math.round(w.p)+'&nbsp;%</span>':(pnAbs(x)&&!w.r?', <em class="pn-ab">'+pnAbs(x)+'</em>':''))+'</small></span>'+(w.r?'<i class="tk-r '+w.r+'">'+(w.r==='g'?'&#10003;':(w.r==='p'?'&#10007;':'&#8634;'))+'</i>':'')+'</span>';}).join('')+(T.L.length>5?'<span class="tk-pl">+ '+(T.L.length-4)+' autres paris</span>':'')+axTag(T,e)+'</span></summary><div class="tk-b">'+axHtml(T,e,PRO_D[k])+'<ul>'+
pnParM(T.L).map(function(I){return '<li class="pn-tm">'+pnTm(T.L,I,e.W)+'</li>'+I.map(function(i){var x=T.L[i];return '<li><span class="tk-w"><b>'+esc(x.n)+'</b><small>'+x.p+'&nbsp;% au départ'+(x.nr?', résultat pas trouvé':'')+'</small></span><span class="tk-x">'+prC(x.c)+'</span></li>';}).join('');}).join('')+
'</ul><p>Au départ, ce ticket avait '+pnPh(T.p)+'&nbsp;% de chances.</p>'+pnAbsL(T.L)+(pnLibre(T)?'<button class="mbt'+(T.L.some(pnAbs)?' pn-mb':'')+'" data-pnchg="'+esc(T.i)+'">Changer ce ticket</button>':'')+evBtn(T.i,e.r==='g'?'Montrer à un pote':'')+(e.r?'':'<button class="mbt" data-pnreel="'+esc(T.i)+'">Je l’ai joué en vrai</button>')+'<button class="mbt" data-pnsup="'+esc(T.i)+'">Supprimer ce ticket</button></div></details>';});
h='<p class="x-sub">'+(n?g+' passé'+(g>1?'s':'')+' sur '+n+' terminé'+(n>1?'s':'')+'. Résultat pour de faux : <b class="'+(s>=0?'mok':'mko')+'">'+(s>=0?'+':'&minus;')+pnEu(Math.abs(s))+'</b>':'Le site te dira tout seul s’ils passent, après les matchs.')+'</p>';n=pnAtt();return h+(n?pnAl(n):'')+'<div class="tk">'+H.join('')+'</div>'+(n?'':pnAl(0))+'<p class="mg">Gardés sur ce téléphone, sauf ceux que tu envoies à un pote'+(FA.on&&FA.opt.tk?' et ceux que les alertes suivent':'')+'.</p>';}
function pnSimule(){if(pnMaj()){pnSync();if(!PN.L.length)return;}var T=pnMoi(),r=PN.r,o;if(r)PNT=PNT.filter(function(z){return z.i!==r;});o={i:caId(),t:Date.now(),m:PN.m,c:Math.round(T.c*100)/100,p:T.p,L:PN.L.map(function(x){return vCopie(x);})};if(T.ct)o.ct=T.ct;PNT.unshift(o);PN.L=[];pnMet();pnMetT();PNV='t';PRO_D['pnt'+PNT[0].i]=0;pnBar();pnAller();}
/* la page Mon ticket, meme si on y est deja (fenetre ouverte par-dessus) */
function pnAller(){if(NV.v!=='ticket'){navTo('ticket');return;}if(OV)ovClose();VDI=1;prRe();window.scrollTo(0,0);}
/* les resultats : le serveur sait si chaque pari est passe (le meme controle que le carnet) */
function pnRegle(){var now=Date.now();if(now-PNR<120000)return;var A={h:[],f:[]},V=PNT.concat(EVR?[EVR]:[]),deb=function(x){return Date.parse(x.u||'')||Date.parse(x.d+'T12:00:00Z')||0;},cle=function(x){return (PNH[x.lg]?x.lg:'foot')+'|'+x.d+'|'+x.mid+'|'+x.pid+'|'+x.k;};
V.forEach(function(T){T.L.forEach(function(x){if(x.r||now-deb(x)<5400000)return;var k=cle(x),L=A[PNH[x.lg]?'h':'f'];if(L.indexOf(k)<0)L.push(k);});});if(!A.h.length&&!A.f.length)return;PNR=now;
/* plus de 4 jours apres le match et 3 demandes sans reponse : le resultat ne viendra plus, la mise est rendue */
[['h','/api/regle'],['f','/foot/api/regle']].forEach(function(z){if(!A[z[0]].length)return;for(var i=0;i<A[z[0]].length&&i<300;i+=60)(function(Q){api(z[1],{k:Q}).then(function(d){if(!d||!d.ok||!d.r)return;var c=0;V.forEach(function(T){T.L.forEach(function(x){var k=cle(x),r=d.r[k];if(x.r||Q.indexOf(k)<0)return;if(!r&&now-deb(x)>4*86400000){x.n0=(x.n0||0)+1;c=1;if(x.n0>2){r='r';x.nr=1;}}if(r){x.r=r;c=1;}});});if(c){pnMetT();if(NV.v==='ticket'||NV.v==='recu'||NV.v==='tips')prRe();}}).catch(function(){});})(A[z[0]].slice(i,i+60));});}

/* ---------- ce qu'on touche ---------- */
function pnVa(k){PNV='c';if(k){PNM=k;PNJ={};}pnAller();}
document.addEventListener('click',function(e){var t=e.target,b;if(!t||!t.closest)return;
if(NV.v==='ticket'&&t.closest('[data-lgf],[data-lgh]')){try{sessionStorage.setItem('pnv','1');}catch(er){}return;}
if((b=t.closest('[data-pn]')))pnTouche(b.getAttribute('data-pn'));
else if(t.closest('[data-pno]'))pnOuvre();
else if((b=t.closest('[data-pnx]')))pnTouche(b.getAttribute('data-pnx'));
else if((b=t.closest('[data-pnmi]'))){var m=PN.m,s=+b.getAttribute('data-pnmi'),q=[1,2,3,5,10,15,20,30,50,100,200,500,1000],i;if(s>0){for(i=0;i<q.length&&q[i]<=m;i++);PN.m=q[Math.min(i,q.length-1)];}else{for(i=q.length-1;i>0&&q[i]>=m;i--);PN.m=q[Math.max(0,i)];}pnMet();var f=document.getElementById('pnmi');if(f)f.value=String(PN.m).replace('.',',');pnGain();}
else if(t.closest('[data-pnvide]')){PN.L=[];pnMet();pnSync();}
else if(t.closest('[data-pnsim]'))pnSimule();
else if(t.closest('[data-pnaj]'))pnVa('');
else if((b=t.closest('[data-pnv]')))pnVa(b.getAttribute('data-pnv'));
else if((b=t.closest('[data-pnm]'))){var k=b.getAttribute('data-pnm');PNM=PNM===k?'':k;PNTO='';if(PNM&&!PNJ[LG]){var J=withLg(LG,pnJours);J.forEach(function(z){if(z.G.some(function(V){return V.m===k;}))PNJ[LG]=z.k;});}prRe();}
else if((b=t.closest('[data-pnty]'))){PNTY=b.getAttribute('data-pnty');prRe();}
else if((b=t.closest('[data-pnto]'))){PNTO=b.getAttribute('data-pnto');prRe();}
else if((b=t.closest('[data-pnj]'))){PNJ[LG]=b.getAttribute('data-pnj');PNM='';prRe();}
else if((b=t.closest('[data-pnvu]'))){PNV=b.getAttribute('data-pnvu');prRe();}
else if((b=t.closest('[data-pnsup]'))){if(!b._d){b._d=1;b.textContent='Touche encore une fois pour supprimer';}else{var i2=b.getAttribute('data-pnsup');PNT=PNT.filter(function(T){return T.i!==i2;});pnMetT();prRe();}}
else if((b=t.closest('[data-pnchg]')))pnChange(b);
else if((b=t.closest('[data-pnreel]'))){var T=PNT.filter(function(z){return z.i===b.getAttribute('data-pnreel');})[0];if(T){var L=T.L,x=L[0],un=L.every(function(y){return y.d===x.d&&(PNH[y.lg]?y.lg===x.lg:!PNH[x.lg])&&y.k!=='n';}),o={i:caId(),d:x.d,n:(L.length>1?'Ticket '+L.length+' paris : ':'')+L.map(function(y){return y.n+(L.length>1?'':' : '+prTx(pnQuoi(y)));}).join(', '),m:T.m,c:Math.round(pnEtat(T).c*100)/100,s:PNH[x.lg]?'h':'f',lg:PNH[x.lg]?x.lg:'foot'};if(un)o.ks=L.map(function(y){return y.mid+'|'+y.pid+'|'+y.k+'#'+y.c;});caOuvre(o,1);}}
else return;e.stopPropagation();e.preventDefault();},true);
document.addEventListener('input',function(e){if(!e.target||e.target.id!=='pnmi')return;var v=caNb(e.target.value);if(v>0&&v<=100000){PN.m=v;pnMet();pnGain();}});
document.addEventListener('keydown',function(e){if(e.key==='Enter'&&e.target&&e.target.id==='pnmi')e.target.blur();});
window.addEventListener('storage',function(e){if(e.key==='pn'||e.key==='pnt'){pnCharge();pnSync();}});
setInterval(function(){if(document.hidden||(!PN.L.length&&NV.v!=='ticket'&&NV.v!=='recu'))return;pnQui();if(PN.L.length&&pnMaj())pnSync();if(NV.v==='recu'||NV.v==='ticket'&&PNV==='t')prRe();},5000);
pnCharge();
setTimeout(function(){pnMaj();pnBar();if(PNT.some(function(T){return T.L.some(function(x){return !x.r;});}))pnRegle();var v=null;try{v=sessionStorage.getItem('pnv');sessionStorage.removeItem('pnv');}catch(e){}if(v)navTo('ticket');},60);
'''

# tout a la fin du script : la page a ete dessinee avant que le ticket soit lu, on la redessine
FIN = r'''
if(NV.v==='recu'||NV.v==='ticket'||NV.v==='jour')navDraw(YS[NV.i]||0);
'''

CSS = r'''
/* ---------- mon ticket ---------- */
.pn-e{display:flex;align-items:center;gap:12px;width:100%;margin:16px 0 0;padding:14px 16px;border:0;border-radius:16px;background:var(--jau);color:var(--enc);text-align:left;box-shadow:0 5px 0 #0f1b2d2e}.pn-e span{flex:1;min-width:0}.pn-e b{display:block;font:900 25px/1 var(--ft);text-transform:uppercase}.pn-e small{display:block;margin-top:4px;font-size:17px;line-height:1.25}
.pn-e svg,.pn-mb svg{flex:none;width:30px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}.pn-e .pn-ic{width:36px}.pn-e:active{transform:translateY(2px);box-shadow:0 3px 0 #0f1b2d2e}
.mbt.pn-mb{display:flex;align-items:center;justify-content:center;gap:10px;margin-top:16px;background:var(--jau);color:var(--enc)}
.mbt.pn-lg{display:flex;justify-content:space-between;align-items:center;margin:12px 0 4px;padding:8px 16px;font:900 24px/1 var(--ft);text-transform:uppercase}.pn-lg span{font:700 16px/1.2 var(--f);text-transform:none;color:var(--acc2)}
/* une cote : on la touche, elle devient jaune */
.pn-c{position:relative;display:grid;align-content:center;justify-items:center;gap:1px;min-width:78px;min-height:58px;padding:6px 8px;border:2px solid #0f1b2d24;border-radius:14px;background:#fff;color:var(--fg);transition:transform .12s,background .15s}.pn-c b{font:900 25px/1 var(--ft)}.pn-c small{font-size:16px;color:var(--muted);line-height:1.2}.pn-c i{max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-style:normal;font-size:16px;font-weight:700;line-height:1.2}
.pn-c:active{transform:scale(.95)}.pn-c.on{border-color:var(--enc);background:var(--jau);color:var(--enc)}.pn-c.on small{color:var(--enc)}.pn-c.on::after{content:"\2713";position:absolute;top:-9px;right:-7px;width:24px;height:24px;border-radius:50%;background:var(--enc);color:#fff;font:700 15px/24px var(--f);text-align:center;animation:pnok .22s cubic-bezier(.2,1.6,.4,1)}@keyframes pnok{from{transform:scale(0)}}.pn-c.no{border-style:dashed;color:var(--muted)}
.pn-ms,.pn-js{margin:0;padding:0;list-style:none}.pn-ma{margin:0 0 14px;padding:0 14px 14px;border-radius:16px;background:var(--panel)}
.pn-h{display:flex;align-items:center;gap:10px;width:100%;min-height:72px;padding:8px 0;border:0;background:none;color:var(--fg);text-align:left}.pn-h .x-av{width:42px;height:42px}.pn-eq{flex:1;min-width:0}.pn-eq b{display:block;overflow:hidden;font-size:18px;font-weight:700;line-height:1.25;text-overflow:ellipsis;white-space:nowrap}.pn-hr{font:900 22px/1 var(--ft)}.pn-h>.x-av:nth-of-type(3){order:0}
.pn-ch{flex:none;width:10px;height:10px;margin:0 4px 4px 2px;border:solid currentColor;border-width:0 2.5px 2.5px 0;transform:rotate(45deg);transition:transform .2s}.on>.pn-h .pn-ch{transform:rotate(-135deg);margin-bottom:-4px}
.pn-w{display:grid;grid-template-columns:1fr 1fr;gap:10px}.pn-w.t{grid-template-columns:minmax(0,1fr) minmax(0,.7fr) minmax(0,1fr)}.pn-w.d{margin-top:10px}.pn-w .pn-c{min-width:0;min-height:74px}.pn-pl{display:block;width:100%;min-height:46px;margin:10px 0 -6px;border:0;background:none;color:var(--acc2);font-size:17px;font-weight:700}
.pn-ma .mseg{margin:18px 0 4px;gap:6px}.pn-ma .mseg button:not(.on){background:var(--panel2)}.pn-js li{display:flex;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid var(--line)}.pn-js li:last-child{border:0}.pn-q{flex:1;display:flex;align-items:center;gap:11px;min-width:0;min-height:58px;padding:0;border:0;background:none;color:var(--fg);text-align:left}.pn-q .mtx b{font-size:18px}.pn-ma .mpl{margin-bottom:2px}.pn-vi{padding-top:14px}
.pn-4{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.pn-4 .pn-c{min-width:0}.pn-4 .pn-c small{display:none}.pn-4+.mg{margin:10px 0 14px}.pn-1{display:flex;align-items:center;gap:14px;margin-top:16px}.pn-1 .mg{flex:1;margin:0}
/* la barre */
.pn-bar{position:fixed;z-index:59;left:50%;bottom:calc(var(--bn) + 26px + env(safe-area-inset-bottom));display:flex;align-items:center;gap:12px;width:calc(100% - 24px);max-width:536px;min-height:62px;padding:7px 14px 7px 10px;border:0;border-radius:18px;background:var(--jau);color:var(--enc);text-align:left;box-shadow:0 0 0 3px #fff,0 10px 22px #0f1b2d66;transform:translateX(-50%);animation:pnbar .3s cubic-bezier(.2,1.3,.4,1)}@keyframes pnbar{from{transform:translate(-50%,90px)}}
.pn-bar[hidden]{display:none}.pn-bar.bou{animation:pnbou .32s}@keyframes pnbou{40%{transform:translateX(-50%) scale(1.035)}}.pn-n{flex:none;display:grid;place-items:center;width:42px;height:42px;border-radius:12px;background:var(--enc);color:#fff;font:900 25px/1 var(--ft)}.pn-t{flex:1;min-width:0}.pn-t b{display:block;font-size:18px;line-height:1.15}.pn-t small{display:block;overflow:hidden;font-size:16px;text-overflow:ellipsis;white-space:nowrap}
.pn-v{flex:none;font:900 22px/1 var(--ft);white-space:nowrap}.pn-v b{font-size:36px}.pn-bar svg{flex:none;width:22px;fill:none;stroke:currentColor;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}
.pnon .wrap{padding-bottom:calc(var(--bn) + 120px)}.feuon .pn-bar{display:none}
/* le ticket ouvert */
.pn-g{display:flex;align-items:center;gap:14px;padding:12px 16px;border-radius:16px;background:#e3f3ea;color:#0a5c34}.pn-g.n2{background:#fff3cf;color:#6b4a00}.pn-g.n3{background:#ffe6d2;color:#7a3300}.pn-g.n4{background:#fde1e2;color:#96101a}.pn-g>div{flex:1;min-width:0}.pn-g>div b{display:block;font:900 24px/1 var(--ft);text-transform:uppercase}.pn-g>div span{display:block;margin-top:4px;font-size:17px;line-height:1.25;color:var(--fg)}
.pn-p{flex:none;font:900 58px/.9 var(--ft);white-space:nowrap}.pn-p i{margin-left:3px;font-size:30px;font-style:normal}.pn-p.bou{animation:pnp .3s}@keyframes pnp{40%{transform:scale(1.12)}}
.pn-l{gap:11px;font-size:18px}.pn-l strong{color:var(--fg)}.pn-o{flex:none;font:900 24px/1 var(--ft)}.pn-x{flex:none;display:grid;place-items:center;width:44px;height:44px;margin-right:-10px;padding:0;border:0;background:none;color:var(--muted)}.pn-x svg{width:22px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round}
.pn-gm{margin-top:14px}.pn-mt{display:flex;align-items:center;gap:10px;padding:9px 12px;border-radius:12px;background:var(--panel2)}.pn-mt>span:first-child{flex:1;min-width:0}.pn-mt>span:first-child b{display:block;font-size:18px;line-height:1.2;overflow-wrap:anywhere}.pn-mt small{display:block;margin-top:2px;font-size:16px;color:var(--fg2)}.pn-mc{flex:none;text-align:right}.pn-mc small{margin:0;line-height:1.1}.pn-mc b{font:900 24px/1 var(--ft)}.mfeu .pn-gm .mul{margin-bottom:0}.tk-b li.pn-tm{display:block;padding:12px 0 2px;border:0}
.pn-i{margin:8px 0;font-size:17px;line-height:1.4}.pn-m{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:8px 12px;align-items:start;margin:14px 0 8px;padding:12px 14px;border-radius:16px;background:var(--panel2);text-align:center}.pn-m small{display:block;margin-bottom:6px;font-size:16px;color:var(--muted)}.pn-m>div>b{display:block;font:900 27px/44px var(--ft);white-space:nowrap}
.pn-mi{display:flex;align-items:center;justify-content:center;gap:4px}.pn-mi button{flex:none;width:44px;height:44px;padding:0;border:0;border-radius:12px;background:#fff;color:var(--fg);font-size:25px;font-weight:700;line-height:1}.pn-mi label{display:flex;align-items:center;font-size:19px;font-weight:700}.pn-mi input{width:48px;height:44px;padding:0 2px;border:0;border-bottom:2px solid var(--fg);border-radius:0;background:none;color:var(--fg);font:900 25px/1 var(--ft);text-align:center}
.pn-fi{margin-top:10px!important}.pn-fo{display:block;margin-top:2px;font-size:16px;line-height:1.3;color:var(--muted)}.pn-fo.h{font-weight:800;color:var(--fg)}.pn-mo{flex:0 0 100%;margin:-2px 0 12px;font-size:16px;line-height:1.35;color:var(--muted)}.pn-fl li{flex-wrap:wrap}.pn-fl .pn-mo{margin:-4px 0 4px}.pn-cb{display:block;font-size:16px;line-height:1.3;color:var(--fg)}.mo-f{margin:0 0 14px;font-size:17px;line-height:1.4}.pn-fl{margin-bottom:6px;padding:4px 14px;border-radius:16px;background:var(--panel)}.pn-ab{font-style:normal;font-weight:800;color:var(--bad);white-space:nowrap}
.pn-no{margin:10px 0 0;padding:10px 14px;border-radius:14px;background:#fde1e2;color:#96101a;font-size:17px;line-height:1.35}.pn-no b{display:block;font-size:18px}.pn-no span{color:var(--fg)}.pn-no+.mg{margin:8px 0 0}.pn-al{margin:12px 0 16px}.tk-c b.pn-lc{font-size:25px}.pn-nu{display:grid;place-items:center;font:900 24px/1 var(--ft)}.pn-d .tk-b .mbt{margin:12px 0 0;background:var(--panel2)}.tk-d.res-p .tk-c{background:#5b6677;color:#fff}
@media (max-width:389px){.pn-c{min-width:70px}.pn-q .x-av{width:46px;height:46px}.pn-v b{font-size:31px}.pn-p{font-size:50px}.pn-m{padding:12px 8px;gap:6px}.pn-m>div>b{font-size:23px}.pn-mi input{width:40px}.pn-mi button{width:40px}.pn-4{gap:6px}}
@media (min-width:900px){.pn-bar{bottom:20px}.pnon .wrap{padding-bottom:110px}}
@media (prefers-reduced-motion:reduce){.pn-bar,.pn-bar.bou,.pn-p.bou,.pn-c.on::after{animation:none}}.calme .pn-bar,.calme .pn-p.bou,.calme .pn-c.on::after{animation:none}
'''
