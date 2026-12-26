# -*- coding: utf-8 -*-
# ================== LES PAGES DE LA NBA ==================
# La NBA est une 4e ligue de la page hockey : memes pages, memes boutons. Ce fichier contient seulement ce qui change
# (des points, des rebonds, des passes et des paniers a 3 points a la place des buts et des passes).
# NB.f = la version NBA de la fonction f ; dans les autres ligues, l'originale est appelee.
# JS va tout devant le script de la page, FIN tout derriere (il complete les listes de mots).
JS = r'''
var NB={},NBO={};
function nbPose(){Object.keys(NB).forEach(function(k){var f=window[k];NBO[k]=f;window[k]=function(){return (LG==='nba'?NB[k]:f).apply(this,arguments);};});}
/* les 4 statistiques, toujours dans l'ordre du serveur : rebonds, passes, points, paniers a 3 points */
var NBI={but:0,passe:1,point:2,p2:3,b:0,a:1,p:2,'2':3},NBC=['b','a','p','2'],NBE=[[2,4,6,8,10,12,14,16],[2,4,6,8,10,12,14],[5,10,15,20,25,30,35,40,45,50],[1,2,3,4,5,6,7]],
NBM=[['rebond','rebonds','rebonds'],['passe','passes','passes'],['point','points','pts'],['panier à 3 points','paniers à 3 points','paniers']],
NBV=['prend','fait','marque','met'],NBD=['de prendre','de faire','de marquer','de mettre'],NBG=['Rebonds','Passes','Points','Paniers à 3 points'],
VTYN=[['point','Points','p'],['but','Rebonds','b'],['passe','Passes','a'],['p2','3 points','2']];
/* « 20 points », « 1 panier à 3 points » ; c = en court */
function nbN(i,n,c){return n+' '+(c&&n>1?NBM[i][2]:NBM[i][n>1?1:0]);}
/* 'p20' -> [2, 20] */
function nbK(k){var m=/^([bap2])(\d+)$/.exec(String(k||''));return m?[NBI[m[1]],+m[2]]:null;}
function nbV(v,d){return (+v||0).toFixed(d==null?1:d).replace('.',',');}
function nbPos(x){return {G:'Arrière',F:'Ailier',C:'Pivot'}[String(x||'').charAt(0)]||'';}
/* P(au moins n) quand on attend mu en moyenne : la meme formule que sur le serveur (loi binomiale negative, puis petit reglage) */
function nbSup(i,mu,n){if(n<=0)return 1;var A=K&&K.al;if(!A||!A.al)return null;mu=Math.max(1e-3,mu);var al=Math.max(.005,A.al[i][0]+A.al[i][1]/Math.max(1,mu)),r=1/al,t=al*mu/(1+al*mu),p=Math.pow(1+al*mu,-r),s=p,j;
for(j=0;j<n-1;j++){p=p*(j+r)/(j+1)*t;s+=p;}s=Math.max(1e-6,Math.min(1-1e-6,1-s));var c=A.cal[i];return 1/(1+Math.exp(-(c[0]+c[1]*Math.log(s/(1-s)))));}

/* ---------- les petits mots ---------- */
NB.vPer=function(n){n=+n||0;return n===1?'1er quart':(n>4?'Prolongation':(n>1?n+'e quart':''));};
NB.vFin=function(m){return +m.per>4?', prolongation':'';};
NB.ckTxt=function(m){if(m.mi)return 'Mi-temps';var c=String(m.clock||'');if(/^0?0[:.]0+$/.test(c))return 'Pause';return /^\d+\.\d$/.test(c)?'0:'+('0'+Math.floor(+c)).slice(-2):c;};
NB.vCourt=function(c){return vNom(c).split(' ').pop();};
NB.vVille=function(c){var t=S.eq&&S.eq[c];return c==='LAL'?'LA Lakers':(c==='LAC'?'LA Clippers':(t&&t.ville||vNom(c)));};
NB.vChez=function(c){return c==='LAL'||c==='LAC'?'chez ':'à ';};
NB.vPho=function(id){id=String(id);return /^\d{1,12}$/.test(id)?'https://a.espncdn.com/i/headshots/nba/players/full/'+id+'.png':'';};
NB.vPos=function(p){return p.poste&&p.poste!=='Joueur'?p.poste:'';};
NB.vSurf=function(){return 'sur le terrain';};
NB.vTv=function(p,t){var i=NBI[t];return p.mu?p.mu[i]:(+p[t]||0)/1e3;};
NB.vDeP=function(p){return p.sl?NBD[2]+' '+nbN(2,p.sl[2])+' ou plus':'';};
NB.vLab=function(t,p){var i=NBI[t[0]];return p.sl?p.sl[i]+' '+['reb.','passes','pts','à 3 pts'][i]+' ou +':t[1];};
NB.vBut=function(o){return o.but?[o.but,'points par match','Parmi les meilleurs marqueurs de la ligue. ']:null;};
NB.kPosL=nbPos;
NB.kGrp=function(){return [['G','Arrières'],['F','Ailiers'],['C','Pivots']];};
NB.sxPos=function(p){return nbPos(p.pos||p.p).toLowerCase();};
NB.eqPt=function(t){return t.v+' V – '+t.d+' D';};
NB.prMl=function(k){return {p:'Points',b:'Rebonds',a:'Passes','2':'Paniers à 3 points'}[k]||PRML[k];};
NB.prBu=function(x){return /^p\d/.test(x.k);};
NB.prBuT=function(){return 'Le marqueur';};
NB.vTopT=function(){return [['p','Points','poi'],['b','Rebonds','but'],['a','Passes','pas'],['3','3 points','tro']];};
NB.vTopS=function(){return 'Moyenne par match cette saison.';};
NB.vTopD=function(p){return p.n?p.n+' matchs':'';};
NB.butVu=function(){return 0;};
NB.vMotJ=function(){return ['Meilleurs marqueurs, rebondeurs et passeurs','Être prévenu quand il marque 10 points, 20 points…','Points, rebonds, passes et 3 points : annoncé et arrivé'];};
NB.smSec=function(k){return {surs:'Les plus grosses chances de passer. Petite cote, donc petit gain.',pts:'Le nombre de points qu’il marque dans le match.',reb:'Le nombre de rebonds pris, ou de passes décisives.',tro:'Le nombre de paniers réussis de loin.',serie:'Ils ont réussi ce pari à leurs 5 derniers matchs. C’est déjà compté dans leur %.',
var:'Des paris plus souples : l’un des deux marque assez, une équipe gagne, ou un nombre plus petit.'}[k]||SMS[k];};
NB.smFx=function(k,v){var t={role:['Joue plus de minutes que d’habitude','Joue moins de minutes que d’habitude'],rate:['En grande forme','Un peu moins bon en ce moment'],def:['La défense en face est fragile','L’équipe en face défend bien'],ryt:['Match rapide : plus de ballons','Match lent : moins de ballons'],dom:['Joue à domicile','Joue chez l’adversaire'],
fat:['L’équipe en face a joué hier','Son équipe a joué hier'],abs:['Un coéquipier est absent : plus de ballons pour lui','Un coéquipier revient : moins de ballons pour lui'],ecart:['Petit réglage du site','Match déséquilibré : il peut finir sur le banc']}[k];return t?t[v>0?0:1]:'';};

/* ---------- le ballon de basket, a la place du palet ---------- */
var BALB='<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19" fill="#e8792b" stroke="#12171c" stroke-width="2"/><path d="M20 1v38M1 20h38M6.500 6.500c8 8 8 19 0 27M33.500 6.500c-8 8-8 19 0 27" fill="none" stroke="#12171c" stroke-width="2"/></svg>';
NB.xBa=function(){return BALB;};
NB.xEngin=function(){return '<svg class="nb-eng" viewBox="0 0 250 150"><ellipse cx="125" cy="140" rx="52" ry="8" fill="#0f1b2d2e"/><g class="nb-bon"><circle cx="125" cy="78" r="56" fill="#e8792b" stroke="#12171c" stroke-width="5"/><path d="M125 22v112M69 78h112M86 38c23 23 23 57 0 80M164 38c-23 23-23 57 0 80" fill="none" stroke="#12171c" stroke-width="5"/></g></svg>';};

/* ---------- le direct ---------- */
/* minutes qui restent (48 en tout ; une prolongation dure 5 minutes) */
function nbReste(m){var e=vEtat(m),per=+m.per||1,c=String(m.clock||''),t=c.split(':'),r;if(e==='F')return 0;if(!e)return 48;r=t.length===2?(+t[0]||0)+(+t[1]||0)/60:(+c||0)/60;return per>4?Math.min(5,r):Math.max(0,(4-per)*12+Math.min(12,r));}
/* l'avance actuelle + ce qu'on attend encore, avec de moins en moins d'inconnu */
NB.liveProba=function(a,m){var e=vEtat(m),d=(+m.sd||0)-(+m.se||0),p=Math.max(.5,Math.min(99.5,+a.pd))/100,k=a.k||.14,f=nbReste(m)/48;if(isNaN(p))return NaN;if(e==='F')return d>0?100:0;var v=Math.log(p/(1-p))/k*f+d;return Math.max(1,Math.min(99,Math.round(100/(1+Math.exp(-k*v/Math.sqrt(f+.008))))));};
NB.pnReste=function(m){return nbReste(m)/48;};
/* ce que le joueur a fait : [rebonds, passes, points, 3 points] ; sl = ses paliers, jou = il a joue */
NB.vCompte=function(a,m,j){var J=m&&m.j||{};return function(p){var z=J[p.id],c=z?[+z[2]||0,+z[3]||0,+z[1]||0,+z[4]||0]:[0,0,0,0];c.sl=p.sl||[99,99,99,99];c.jou=!!z;return c;};};
NB.vOk=function(t,c){var i=NBI[t];return c[i]>=c.sl[i];};
NB.vFait=function(c){return [nbN(2,c[2]),nbN(0,c[0]),nbN(1,c[1])].join(', ')+(c[3]?', '+nbN(3,c[3]):'');};
NB.vStar=function(a,m,j,s){var b=null,bs=-1,C=m?vCompte(a,m,j):null;(a['j'+s]||[]).concat(C?a['jx'+s]||[]:[]).forEach(function(p){if(p.ab)return;var c=C?C(p):[0,0,0],v=c[2]*1e3+(p.mu?p.mu[2]:(+p.point||0)/100);if(v>bs){bs=v;b=p;}});return b;};
/* les chances d'un pari pendant le match : ce qu'il a deja + ce qu'on attend encore de lui */
function nbVivant(x,z){var k=nbK(x.k),mu=k&&z.p&&z.p.mu?z.p.mu[k[0]]:null,q;if(mu==null)return x.p;q=nbSup(k[0],mu*z.f,k[1]-z.C[k[0]]);return q==null?x.p:100*q;}

/* ---------- les joueurs d'un match ---------- */
function nbSl(i,n){return n+' '+(i===3?'panier'+(n>1?'s':''):NBM[i][n>1?1:0])+' ou +';}
NB.vJl=function(p,eq,X,s,i){var k=NBI[VTY],n=p.sl?p.sl[k]:null,c=X.c(p),e=X.e,ok=!!e&&n!=null&&c[k]>=n,t=n==null?'':nbSl(k,n);
if(e&&c.jou)t=ok?'<span class="mok">&#10003; '+nbN(k,c[k],1)+'</span>':(e==='F'?'<span class="mko">&#10007; '+nbN(k,c[k],1)+'</span><br>il fallait '+n:nbN(k,c[k],1)+' sur '+n);else if(e==='F')t+='<br>N’a pas joué';else if(s)t+='<br>'+s;else if(p.pj!=null&&p.pj<90)t+='<br>Pas sûr de jouer';
return xJou({at:'data-pid="'+esc(String(p.id))+'" aria-label="'+esc(p.nom+', '+vNom(eq)+(n==null?'':', '+nbSl(k,n))+', '+(p[VTY]==null?'?':p[VTY])+' %')+'"',n:p.nom,v:p[VTY],q:vCo(eq),ph:vPhs(p.id),logo:vLo(eq),s:t,ok:ok,g:X.pe&&X.pe[p.id]},i);};
function nbTous(a){var I={};[['je',a.ext],['jd',a.dom],['jxe',a.ext],['jxd',a.dom]].forEach(function(z){(a[z[0]]||[]).forEach(function(p){if(!I[p.id])I[p.id]=[p,z[1]];});});return I;}
/* le score par quart-temps, puis les meilleurs du match */
NB.vButs=function(a,X){var m=X.m,Q=m&&m.lq,h='',T=[],I,L;if(!X.e)return '';
if(Q&&(Q[0]||[]).length){L=[];for(var i=0;i<Math.max(4,Q[0].length);i++)L.push(i);h+='<h2>Le score</h2><div class="card nb-qc"><table class="nb-q"><tr><th></th>'+L.map(function(i){return '<th>'+(i<4?i+1:'P')+'</th>';}).join('')+'<th>Total</th></tr>'+[[a.ext,Q[0],m.se],[a.dom,Q[1]||[],m.sd]].map(function(z){return '<tr><td>'+vLogo(z[0])+'<b>'+esc(z[0])+'</b></td>'+L.map(function(i){return '<td>'+(z[1][i]==null?'–':z[1][i])+'</td>';}).join('')+'<td><b>'+esc(z[2])+'</b></td></tr>';}).join('')+'</table></div>';}
I=nbTous(a);Object.keys(m.j||{}).forEach(function(id){if(I[id])T.push([id,I[id],X.c(I[id][0])]);});T.sort(function(p,q){return q[2][2]-p[2][2]||q[2][0]-p[2][0];});
if(T.length)h+='<h2>'+(X.e==='F'?'Les meilleurs du match':'Les meilleurs pour l’instant')+'</h2><ul class="mul">'+T.slice(0,5).map(function(z){return '<li><button class="mli" data-pid="'+esc(z[0])+'">'+vTete2(z[0],z[1][1])+'<span class="mtx"><b>'+esc(z[1][0].nom)+'</b><small>'+nbN(0,z[2][0])+', '+nbN(1,z[2][1])+(z[2][3]?'<br>'+nbN(3,z[2][3]):'')+'</small></span><span class="mpc">'+z[2][2]+'<small>&nbsp;pts</small></span></button></li>';}).join('')+'</ul>';
return h||'<p class="x-sub">Le détail du match arrive.</p>';};
function nbAbs(L){return L.map(function(b){return '<li><button class="mli bas" data-pid="'+esc(String(b.id))+'"><span class="mtx"><b>'+esc(b.n)+'</b><small>'+esc(b.s||'Absent')+(b.lieu?', '+esc(b.lieu):'')+(b.ret?'<br>Retour prévu le '+fdate(b.ret):'')+'</small></span>'+(b.p?'<b class="mva">'+nbV(b.p)+'<small class="mg"> pts</small></b>':'')+'</button></li>';}).join('');}
NB.vMatch=function(a,X){var h='<h2>Le match</h2>',e=X.e,E=S.eq[a.ext]||{},D=S.eq[a.dom]||{},R=[],B=a.abs||{},nb=(B.e||[]).length+(B.d||[]).length,ti=function(L){return (L||[]).filter(function(p){return p.ti&&!p.ab;}).slice(0,5);},T=[[a.ext,ti(a.je)],[a.dom,ti(a.jd)]];
if(a.xe!=null&&a.xd!=null)R.push(['Points prévus',Math.round(a.xe)+' et '+Math.round(a.xd)]);
if(E.v!=null&&D.v!=null)R.push(['Victoires et défaites',E.v+'-'+E.d+' et '+D.v+'-'+D.d]);
if(E.l10v!=null&&D.l10v!=null)R.push(['Victoires sur les 10 derniers',E.l10v+' et '+D.l10v]);
if(E.bpm&&D.bpm)R.push(['Points marqués par match',nbV(E.bpm)+' et '+nbV(D.bpm)],['Points encaissés par match',nbV(E.bcm)+' et '+nbV(D.bcm)]);
if(R.length)h+=vPli('eq'+a.ext+a.dom,'Les deux équipes','Points prévus, forme, attaque, défense',function(){return '<ul class="mul">'+R.map(function(r){return vRow(r[0],r[1]);}).join('')+'</ul>';});
if(a.rq&&e!=='F')h+=vPli('rq'+a.ext+a.dom,'Le risque sur le favori','Risque '+(RQN[a.rq.nv]||''),function(){return smRisque(a.rq.p,vCourt(a.rq.fav==='d'?a.dom:a.ext))+rqHtml(a);});
if(!e&&T[0][1].length&&T[1][1].length)h+=vPli('ti'+a.ext+a.dom,'Les cinq de départ probables','Officiels au coup d’envoi',function(){return T.map(function(z){return '<h3>'+esc(vNom(z[0]))+'</h3><ul class="mul">'+z[1].map(function(p){return '<li><button class="mli bas" data-pid="'+esc(String(p.id))+'"><span class="mtx"><b>'+esc(p.nom)+'</b><small>'+esc(vPos(p))+'</small></span><b class="mva">'+(p.mn||'?')+'<small class="mg"> min</small></b></button></li>';}).join('')+'</ul>';}).join('');});
if(a.abs&&X.j!=='h')h+=vPli('ab'+a.ext+a.dom,'Blessés et absents',nb?nb+' joueur'+(nb>1?'s':'')+', avec leurs points par match':'Personne pour l’instant',function(){return [[a.ext,B.e],[a.dom,B.d]].map(function(z){return '<h3>'+esc(vNom(z[0]))+'</h3>'+((z[1]||[]).length?'<ul class="mul">'+nbAbs(z[1])+'</ul>':'<p class="mg">Aucun absent signalé.</p>');}).join('');});
return h+'<div class="mdeux">'+[a.ext,a.dom].map(function(c){return '<button class="mbt" data-team="'+esc(c)+'">Voir '+esc(vCourt(c))+'</button>';}).join('')+'</div>';};

/* ---------- la fiche rapide ---------- */
/* ses 5 derniers matchs : le plus recent a droite, en vert quand le palier est atteint */
function nbD5(p,i){var D=(p.d5||[])[i]||[],n=p.sl?p.sl[i]:99;return D.length?'<span class="nb-d5" aria-label="'+D.length+' derniers matchs, du plus ancien au plus récent : '+D.slice().reverse().join(', ')+'">'+D.slice().reverse().map(function(v){return '<i'+(v>=n?' class="o"':'')+'>'+v+'</i>';}).join('')+'</span>':'';}
function nbStats(p,c,e){return '<ul class="nb-st">'+VTYP.map(function(t){var i=NBI[t[0]],n=p.sl?p.sl[i]:0,o=e&&c&&vOk(t[0],c);return '<li><b>'+(p[t[0]]==null?'–':p[t[0]]+'<small>&nbsp;%</small>')+'</b><span>'+(o?'<em class="mok">&#10003; ':'<em>')+nbN(i,n)+' ou plus</em>'+(e&&c&&c.jou?'<small>'+(o?'Il en a '+c[i]:c[i]+' sur '+n+(e==='L'?' pour l’instant':''))+'</small>':(p.mu?'<small>'+(p.ts?'D’habitude '+nbV(p.ts[i])+', on attend '+nbV(p.mu[i]):'On attend '+nbV(p.mu[i]))+'</small>':''))+'</span></li>';}).join('')+'</ul>';}
NB.vJou=function(id){id=String(id);if(NV.v==='joueurs'){navTo('joueurs',{p:id});return;}
withLg(LG,function(){var r=null,z=NV.v==='match'?vTrouve((NV.x||{}).m):(NV.v==='ticket'&&PNM?vTrouve(PNM):null);
if(z){var I=nbTous(z.a)[id];if(I){var d=I[1]===z.a.dom;r={p:I[0],a:z.a,eq:I[1],opp:d?z.a.ext:z.a.dom,dom:d?1:0,m:z.m,j:z.j,jour:z.j==='c'?'':z.n};}}
if(!r){r=chFind(S,id);if(r&&r.vx)r=null;}
if(!r){navTo('joueurs',{p:id});return;}
var p=r.p,a=r.a,m=r.m||(r.jour?null:liveOf(a)),e=vEtat(m),c=m?vCompte(a,m,r.j||'c')(p):null,h='';
h+=vHd(esc(p.nom),esc(vNom(r.eq))+(vPos(p)?' · '+vPos(p):''),vTete2(id,r.eq,'v'));
h+='<p class="mg">'+(r.dom?'Contre ':'Chez ')+esc(vNom(r.opp))+(e==='F'?', match terminé':(e==='L'?', match en cours':', '+esc(r.jour?vQuand(r.jour,a.heure):a.heure||'')))+'</p>';
if(p.ab)h+='<p class="mav">Absent'+(p.bl?' : '+esc(p.bl):'')+'.</p>';else{if(e==='F'&&!(c&&c.jou))h+='<p class="mav">Il n’a pas joué.</p>';
h+=nbStats(p,c,e);
if(e!=='F'){if(p.pj!=null&&p.pj<90)h+='<p class="mav">Pas sûr de jouer : '+Math.round(p.pj)+'&nbsp;% de chances d’être sur le terrain.</p>';
h+=smJoueur(p.point,nbN(2,p.sl?p.sl[2]:0)+' ou plus')+(r.j==='h'?'':pnFiche(a,r.jour,p,r.eq,e));
var d5=nbD5(p,2);if(d5)h+='<h2>Ses 5 derniers matchs</h2><p class="mg">Ses points, du plus ancien au plus récent.</p>'+d5;
if(p.cf!=null)h+='<p class="mg">'+cfDots(p.cf)+' Confiance '+CFL[p.cf]+((p.cfr||[]).length&&NBCF[p.cfr[0]]?' : '+NBCF[p.cfr[0]]:'')+'</p>';
var F=(p.fx||[]).map(function(z){var v=Math.round((z[3]-1)*100);return [smFx(z[0],v),v];}).filter(function(z){return z[0]&&z[1];}).sort(function(x,y){return Math.abs(y[1])-Math.abs(x[1]);}).slice(0,5);
if(F.length)h+='<h2>Ce qui change ses points</h2><ul class="mul">'+F.map(function(z){return '<li><div class="mli bas"><span class="mtx">'+z[0]+'</span><b class="'+(z[1]>0?'mok':'mko')+'">'+(z[1]>0?'+':'&minus;')+Math.abs(z[1])+'&nbsp;%</b></div></li>';}).join('')+'</ul>';}}
h+='<div class="mac"><button class="mbt p" data-fic="'+esc(id)+'">Voir sa fiche complète</button>'+faT(id,{n:p.nom,t:r.eq})+'</div>';feu(h,p.nom);});};
var NBCF={gp:'encore peu de matchs joués',bl:'blessure : pas sûr qu’il joue',mq:'il vient de manquer des matchs',inc:'il est incertain',min:'ses minutes changent beaucoup',role:'son temps de jeu change en ce moment'};

/* ---------- la fiche complete : ses chances ---------- */
NB.chSoir=function(D,id){var r=chFind(D,id);if(!r)return '';var p=r.p,a=r.a;
return '<div class="card chs"><div class="fi-t">'+(r.jour?'Ses chances au prochain match':'Ses chances ce soir')+'</div><div class="chs-m">'+esc(r.eq)+(r.dom?' vs ':' @ ')+esc(r.opp)+' &middot; '+esc(r.jour?vQuand(r.jour,a.heure):a.heure||'')+'</div>'+(p.ab?'<div class="fx-ab">Absent : '+esc(p.bl||'blessé')+'.</div>':nbStats(p)+clairHtml(p,a,r))+
(p.ts&&!p.ab?'<details class="fxd"><summary>Voir le calcul détaillé</summary>'+ncFx(p,a)+'</details>':'')+'</div>';};
/* toutes ses chances : une ligne par statistique, un palier par case */
function nbEch(p){if(!p.ec)return '';return '<div class="clr-wh">Toutes ses chances</div>'+VTYP.map(function(t){var i=NBI[t[0]],L=(p.ec[i]||[]).map(function(v,j){return [NBE[i][j],v];}).filter(function(z){return z[1]>=3;});if(!L.length)return '';return '<div class="nb-ec"><b>'+NBG[i]+'</b><span class="nb-sc">'+L.map(function(z){return '<i class="'+(p.sl&&z[0]===p.sl[i]?'on':'')+'"><b>'+z[0]+'+</b>'+(z[1]>99?99:z[1])+'&nbsp;%</i>';}).join('')+'</span></div>';}).join('');}
NB.clairHtml=function(p,a,r){var h='<div class="clr">'+ncJoue(p,a,r)+nbEch(p),n=p.sl?p.sl[2]:0,fo=Math.round((p.point||0)/10);
if(p.point!=null)h+='<div class="clr-ex">Sur 10 matchs comme celui-ci, il marquerait '+nbN(2,n)+' ou plus environ <b>'+fo+' fois</b>.</div>';
if((p.d5||[])[2]&&p.d5[2].length)h+='<div class="clr-wh">Ses '+p.d5[2].length+' derniers matchs</div>'+VTYP.map(function(t){var i=NBI[t[0]];return '<div class="nb-l5"><span>'+NBG[i]+'</span>'+nbD5(p,i)+'</div>';}).join('')+'<div class="small">Du plus ancien au plus récent. En vert : le nombre annoncé plus haut est atteint.</div>';
if(p.cf!=null)h+='<div class="clr-cf">'+cfDots(p.cf)+'<span>Confiance du calcul : <b>'+CFL[p.cf]+'</b>'+((p.cfr||[]).length?' &middot; '+p.cfr.map(function(k){return NBCF[k]||'';}).filter(Boolean).join(', '):(p.cf===2?' &middot; assez d&#39;informations pour croire à ce %':''))+'</span></div>';
var W=ncWhy(p,a,r);if(W.length)h+='<div class="clr-w"><div class="clr-wh">Pourquoi ces % ?</div>'+W.map(function(w){return '<div class="clr-wi '+(w[2]?'up':'dn')+'"><span class="ic">'+w[0]+'</span><span>'+w[1]+'</span></div>';}).join('')+'</div>';
return h+'<div class="clr-cj">Cote juste pour '+nbN(2,n)+' ou plus : <b>'+coteJ(p.point)+'</b><small>Si un site de paris propose plus, le pari est bien payé pour le risque ; moins, il ne l&#39;est pas. Aucun % n&#39;est une certitude.</small></div><button class="clr-g" data-guide="1">&#127891; Comprendre les % (guide débutant)</button></div>';};
NB.ncJoue=function(p){if(p.pj==null||p.ab)return '';var w=[];if(p.mq)w.push('il a manqué '+(p.mq>1?'les '+p.mq+' derniers matchs':'le dernier match')+' de son équipe');if(p.bl)w.push(esc(p.bl));if(p.rs&&!w.length)w.push('il n&#39;est pas dans les 10 joueurs prévus');if(p.pj>=90&&!w.length)return '';
return '<div class="clr-pj'+(p.pj<50?' no':'')+'"><b>'+p.pj+' %</b> de chances qu&#39;il joue ce match'+(w.length?' : '+w.join(', '):'')+'. Les % sont valables <b>s&#39;il joue</b>.</div>';};
NB.ncWhy=function(p,a,r){var d=r&&r.dom,nx=((a&&a.nx)||{})[d?'d':'e']||{},adv=esc(r&&r.opp?vNom(r.opp):'L’adversaire'),A=(((a||{}).abs||{})[d?'d':'e']||[]).filter(function(z){return z.m>=18;}).slice(0,2).map(function(z){return esc(z.n);}),pc=function(v){return ' ('+(v>0?'+':'&minus;')+Math.abs(Math.round(v))+' %)';},
T={role:function(u){return ['&#9201;&#65039;','Il joue '+(u?'plus':'moins')+' en ce moment : environ <b>'+p.mn+' minutes</b>'+(p.ts?' au lieu de '+Math.round(p.ts[5]):'')];},rate:function(u){return u?['&#128293;','Il est en grande forme : plus efficace que d&#39;habitude']:['&#10052;&#65039;','Il est un peu moins efficace que d&#39;habitude en ce moment'];},
def:function(u){return ['&#128737;&#65039;',adv+(u?' défend moins bien que la moyenne':' défend mieux que la moyenne')+(nx.a?pc(nx.a[2])+' de points pour ses adversaires':'')];},ryt:function(u){return u?['&#9889;','Match rapide : plus de ballons à jouer']:['&#128012;','Match lent : moins de ballons à jouer'];},
dom:function(){return d?['&#127968;','Il joue à domicile : un petit plus']:['&#9992;&#65039;','Il joue à l&#39;extérieur : un petit moins'];},fat:function(u){return u?null:['&#128564;','Son équipe a déjà joué la veille'];},
abs:function(u){return u?['&#129657;',(A.length?'Sans '+A.join(' et '):'Un coéquipier est absent')+', il touche plus de ballons']:['&#128101;','Un coéquipier revient : il touche moins de ballons'];},ecart:function(u){return u?null:['&#128201;','Match déséquilibré : il peut finir sur le banc'];}};
return (p.fx||[]).filter(function(z){return Math.abs(z[3]-1)>=.02;}).sort(function(x,y){return Math.abs(Math.log(y[3]))-Math.abs(Math.log(x[3]));}).slice(0,5).map(function(z){var u=z[3]>1,w=T[z[0]]&&T[z[0]](u);if(w)w.push(u);return w;}).filter(Boolean);};
/* le calcul, etape par etape : de sa moyenne de la saison a ce qu'on attend ce soir */
NB.ncFx=function(p,a){var F=p.fx||[],n=F.length,O=[2,0,1,3],L={role:'Ses minutes en ce moment',rate:'Sa forme en ce moment',def:'La défense adverse',ryt:'Le rythme du match',dom:'Domicile ou extérieur',fat:'La fatigue (match la veille)',abs:'Les coéquipiers absents',ecart:'Le score prévu, et ses matchs manqués'},
V=O.map(function(i){var v=p.mu[i],R=[];for(var j=n;j>=0;j--){R[j]=v;if(j)v=v/(F[j-1][1+i]||1);}return R;}),td=function(v){v=Math.round(v*10)/10;return '<td class="'+(v>0?'up':(v<0?'dn':'eq'))+'">'+(v>0?'+'+nbV(v):(v<0?'&minus;'+nbV(-v):'='))+'</td>';};
return '<div class="fx"><div class="fx-h">Le calcul, étape par étape</div><table class="nfx"><tr><th></th><th>Pts</th><th>Reb.</th><th>Pas.</th><th>3 pts</th></tr><tr><td>'+(p.ts?'Sa moyenne de la saison<small>'+plur(p.ts[4],'match')+'</small>':'Son niveau des saisons passées')+'</td>'+O.map(function(i,q){return '<td>'+nbV(V[q][0])+'</td>';}).join('')+'</tr>'+
F.map(function(z,j){return '<tr><td>'+(L[z[0]]||esc(z[0]))+'</td>'+V.map(function(R){return td(R[j+1]-R[j]);}).join('')+'</tr>';}).join('')+'<tr class="fin"><td>Attendu à ce match</td>'+O.map(function(i){return '<td>'+nbV(p.mu[i])+'</td>';}).join('')+'</tr></table><div class="small">Chaque ligne ajoute ou enlève un peu à sa moyenne. Ces effets sont appris sur '+(a.rq&&a.rq.n?'<b>'+mil(a.rq.n)+' matchs de NBA</b>':'les anciens matchs de NBA')+', pas choisis à la main.</div></div>';};
NB.ncHow=function(){return '<details class="fj-how"><summary>Comment le % d&#39;un joueur est calculé</summary><div class="small"><p><b>1. Son vrai niveau.</b> Le site suit chaque joueur match après match : points, rebonds, passes et paniers à 3 points, par minute jouée. Les matchs récents comptent plus que les anciens.</p><p><b>2. Ses minutes ce soir.</b> C&#39;est ce qui compte le plus : titulaire ou remplaçant, minutes en hausse ou en baisse, coéquipiers absents.</p><p><b>3. Le match.</b> La défense adverse, le rythme du match, le lieu, la fatigue (match la veille).</p><p><b>4. La formule.</b> On obtient ce qu&#39;il devrait faire en moyenne, par exemple 22,8 points. Puis la chance d&#39;atteindre 20, 25 ou 30, en regardant comment les joueurs varient d&#39;un match à l&#39;autre.</p><p><b>Pourquoi un % ne grimpe pas après un gros match :</b> un match à 40 points, c&#39;est souvent un très bon soir. En rejouant les anciens matchs, on voit que tenir compte du niveau sur la durée tombe bien plus juste.</p></div></details>';};

/* ---------- la victoire, en clair ---------- */
NB.ncRqL=function(k,v,a){var D=a.rq.fav==='d',fav=esc(vCourt(D?a.dom:a.ext)),adv=esc(vCourt(D?a.ext:a.dom)),up=v>0,qui=up?fav:adv,ef=S.eq[D?a.dom:a.ext]||{},ea=S.eq[D?a.ext:a.dom]||{},rf=D?a.rd:a.re,ro=D?a.re:a.rd,B=((a.abs||{})[(D?!up:up)?'d':'e']||[]).filter(function(z){return z.m>=18;}).slice(0,2).map(function(z){return esc(z.n);});
if(k==='nniv')return [qui+' : la plus forte des deux équipes','cette saison : '+fav+' '+ef.v+'-'+ef.d+', '+adv+' '+ea.v+'-'+ea.d];
if(k==='ndom')return [qui+' : à domicile',''];
if(k==='nfat')return [rf===1&&ro===1?'Les deux équipes ont joué la veille':(rf===1?fav:adv)+' : a déjà joué la veille','2e match en 2 soirs'];
if(k==='nabs')return ['Joueurs présents : avantage '+qui,B.length?'en face, sans '+B.join(' et '):'absents et retours de chaque côté'];
return [RQL[k]||esc(k),''];};
NB.rqCtx=function(a){var T=[a.ext,a.dom].map(function(c){return {c:c,t:S.eq[c]||{}};}),R=[['Bilan',function(o){return o.t.v+'-'+o.t.d;}],['Conférence',function(o){return o.t.rg?rqOrd(o.t.rg)+'<small>'+(o.t.conf==='East'?'Est':'Ouest')+'</small>':'–';}],['Attaque',function(o){return nbV(o.t.bpm)+'<small>points par match</small>';}],['Défense',function(o){return nbV(o.t.bcm)+'<small>encaissés par match</small>';}],['Forme',function(o){return o.t.l10v!=null?o.t.l10v+'-'+o.t.l10d+'<small>10 derniers</small>':'–';}],
['Repos',function(o){var j=o.c===a.dom?a.rd:a.re;return j===1?'<b class="dn">2e soir de suite</b>':(j==null?'–':j+' jours');}]];
return '<table class="rq-ctx"><tr><th></th><th>'+esc(a.ext)+'</th><th>'+esc(a.dom)+'</th></tr>'+R.map(function(r){return '<tr><td>'+r[0]+'</td><td>'+r[1](T[0])+'</td><td>'+r[1](T[1])+'</td></tr>';}).join('')+'</table>';};
NB.ncRq=function(a){var R=a.rq,D=R.fav==='d',fav=D?a.dom:a.ext,nf=esc(vCourt(fav)),t=ncTrV(R.p),L=R.f||[];if(!PV&&FIAB.nba===undefined)loadFiab('nba');
var h='<div class="rq-top"><div class="rq-big nv'+R.nv+'"><b>'+R.p+'%</b><span>de gagner</span></div><div class="rq-sum">Favori : <b>'+esc(vNom(fav))+'</b>, environ '+surDix(R.p)+' de gagner (prolongation comprise).<br><span class="rq-nv nv'+R.nv+'">Risque '+RQN[R.nv]+'</span> &asymp; '+(100-R.p)+' % de chances de perdre.</div></div>';
h+='<div class="fi-l">D&#39;où vient ce %</div><div class="small">On part de <b>50-50</b>, puis chaque chose ajoute ou enlève des points à '+nf+'&nbsp;:</div>'+(L.length?'':'<div class="small">Rien ne les départage vraiment : c&#39;est du 50-50.</div>');
L.forEach(function(x){var v=x[1],q=ncRqL(x[0],v,a);h+='<div class="rq-f '+(v>0?'up':'dn')+'"><span class="rq-ar">'+(v>0?'&#9650;':'&#9660;')+'</span><span class="rq-fl">'+q[0]+(q[1]?'<small>'+q[1]+'</small>':'')+'</span><span class="rq-fv">'+rqPt(v)+'</span></div>';});
h+='<div class="rq-f fin"><span class="rq-ar">=</span><span class="rq-fl">'+nf+' : victoire</span><span class="rq-fv">'+R.p+' %</span></div>';
if(t)h+='<div class="fi-l">Est-ce que ce % tient la route&nbsp;?</div><div class="small">Sur <b>'+mil(PV.nm)+' matchs rejoués</b>, quand le site donnait <b>'+ncBande(t)+'</b> au favori, il a gagné <b>'+fjN(t[4])+' %</b> du temps ('+mil(t[2])+' matchs). Une surprise reste toujours possible.</div>';
return h+'<div class="fi-l">Le contexte</div>'+rqCtx(a)+'<details class="fj-how"><summary>Comment c&#39;est calculé</summary><div class="small"><p><b>1.</b> Le niveau de chaque équipe : les points qu&#39;elle marque et qu&#39;elle encaisse, match après match. Les matchs récents comptent plus.</p><p><b>2.</b> On ajoute le domicile, la fatigue et les joueurs présents ou absents.</p><p><b>3.</b> On obtient les points attendus de chaque équipe, puis la chance de gagner, prolongation comprise.</p><p><b>4.</b> Tout est appris sur les anciens matchs, puis vérifié sur des matchs que le calcul n&#39;avait jamais vus (la preuve est dans Plus, « Les % sont-ils justes ? »).</p><p><b>Risque :</b> faible si le favori a au moins 68 %, modéré de 58 à 67 %, élevé en dessous.</p></div></details>';};

/* ---------- la preuve : la simple moyenne de la saison contre le calcul du site ---------- */
var NBQ={b:['Rebonds','d’avoir assez de rebonds'],a:['Passes','d’avoir assez de passes'],p:['Points','d’avoir assez de points'],'2':['3 pts','de mettre assez de paniers à 3 points'],v:['Victoire','de victoire']};
function nbMot(h){return String(h).replace(/ancien et nouveau calcul/g,'simple moyenne et calcul du site').replace(/nouveau calcul/g,'calcul du site').replace(/ancien calcul/g,'simple moyenne').replace(/<b>Nouveau calcul/g,'<b>Calcul du site').replace(/<b>Ancien calcul/g,'<b>Simple moyenne').replace(/Nouveau calcul/g,'Calcul du site').replace(/Ancien calcul/g,'Simple moyenne').replace(/>nouveau</g,'>site<').replace(/>ancien</g,'>moyenne<');}
NB.pvGraph=function(D){return nbMot(NBO.pvGraph(D)).replace(/<text class="pv-lb[^>]*>[^<]*<\/text>/g,'');};
NB.pvLu=function(c){return nbMot(NBO.pvLu(c));};
NB.pvType=function(){var D=pvD();if(!D)return '<div class="small">Chargement&hellip;</div>';var N=D.tr||[],O=D.tro||[],v=PVT==='v',n=N[N.length-(v?2:4)]||N[N.length-1],o=O[O.length-(v?2:4)]||O[O.length-1],base=v?'le meilleur bilan':'simple moyenne',h='<div class="pv-k"><div><span>Écart moyen entre le % annoncé et la réalité</span><b>'+rqPt(D.ec[1]).replace('+','')+'</b><small>'+base+' : '+rqPt(D.ec[0]).replace('+','')+'</small></div>';
h+=v?'<div><span>Le favori annoncé a gagné</span><b>'+fjN(D.taux[1])+' %</b><small>'+base+' : '+fjN(D.taux[0])+' %</small></div></div>':'<div><span>Erreur du calcul (le plus petit est le mieux)</span><b>'+fjN(D.per[1])+'</b><small>'+base+' : '+fjN(D.per[0])+'</small></div></div>';
if(n)h+='<div class="pv-s"><p>Quand le site annonce <b>'+Math.round(n[3])+' %</b> de chances '+NBQ[PVT][1]+', ça arrive <b>'+Math.round(n[4])+' fois sur 100</b>.</p>'+(o&&!v?'<p>Avec la simple moyenne de la saison : <b>'+Math.round(o[3])+' %</b> annoncé, <b>'+Math.round(o[4])+' fois sur 100</b> en vrai.</p>':'')+'</div>';
return h+pvGraph(D)+(v?'<div class="small">Même le meilleur favori perd parfois : en NBA, environ 1 match sur 3 finit par une surprise.</div>':'<div class="small">Tous les nombres sont vérifiés (5, 10, 15, 20 points…), pas seulement celui qui est affiché.</div>')+'<details class="fj-more"><summary>Tous les chiffres</summary><table class="pv-t"><tr><th>% annoncé</th><th>moyenne</th><th>arrivé</th><th>'+(v?'matchs':'cas')+'</th></tr><tr class="s"><td colspan="4">Calcul du site</td></tr>'+pvLignes(N)+'<tr class="s"><td colspan="4">'+vMaj(base)+'</td></tr>'+pvLignes(O)+'</table></details>';};
NB.pvEff=function(){var E=PV.eff;if(!E)return '';var m=26,h='<div class="fi-l">Ce qui compte vraiment pour un joueur</div><div class="small"><b>Son vrai niveau et ses minutes d&#39;abord</b>, de très loin. Ensuite, voici de combien chaque chose fait monter ou baisser ses points&nbsp;:</div>';
[['Ses minutes en ce moment','s’il joue moins, ou plus, que d’habitude',E.role],['Les coéquipiers absents','il touche plus de ballons',E.abs],['La défense adverse','de la plus solide à la plus fragile',E.def],['Le rythme du match','du plus lent au plus rapide',E.ryt],['Son équipe a joué la veille','',[E.fat,E.fat]],['Jouer à domicile','',[E.dom,E.dom]]].forEach(function(z){var r=z[2];if(!r||r[0]==null)return;var a=Math.min(r[0],0),b=Math.max(r[1],0),pc=function(v){return sgn(v)+' %';};
h+='<div class="pv-e"><div class="pv-et"><span>'+z[0]+(z[1]?'<small>'+z[1]+'</small>':'')+'</span><b>'+(r[0]===r[1]?pc(r[1]):'de '+pc(r[0])+' à '+pc(r[1]))+'</b></div><div class="pv-b" aria-hidden="true">'+(a<0?'<span class="dn" style="right:50%;width:'+Math.min(50,-a/m*50)+'%"></span>':'')+(b>0?'<span class="up" style="left:50%;width:'+Math.min(50,b/m*50)+'%"></span>':'')+'<i></i></div></div>';});return h;};
NB.pvCro=function(){var C=PV.cro;if(!C)return '';return '<details class="fj-more"><summary>La forme, les séries : est-ce que ça change quelque chose&nbsp;?</summary><div class="small">On a pris les matchs rejoués où le joueur était dans cette situation, et on a comparé notre % (pour ses points) à ce qui est arrivé&nbsp;:</div><table class="pv-t"><tr><th>Situation</th><th>annoncé</th><th>arrivé</th><th>cas</th></tr>'+[['serie_pt','&#128293; A réussi à chacun de ses 5 derniers matchs'],['forme_haut','En pleine forme : bien plus de points que d&#39;habitude sur 5 matchs'],['forme_bas','En méforme sur ses 5 derniers matchs'],['disette','A raté à ses 3 derniers matchs : «&nbsp;c&#39;est son tour&nbsp;»']].map(function(z){var c=C[z[0]];return c?'<tr><td>'+z[1]+'</td><td>'+Math.round(c[1])+' %</td><td><b>'+Math.round(c[2])+' %</b></td><td>'+mil(c[0])+'</td></tr>':'';}).join('')+'</table><div class="small"><b>Notre % tombait déjà juste, à quelques points près</b> (il y a peu de cas). Un joueur en série réussit souvent… parce qu&#39;il est bon, et ça, le % le sait déjà.</div></details>';};
NB.pvIn=function(){if(!PV||!PV.k)return '<div class="fi-t">&#9989; La preuve : des anciens matchs rejoués</div><div class="small">chargement&hellip;</div>';var A=PV.aff,q=PV.pep||{},P=['p','b','a'].map(function(k){return q[k];}).filter(function(z){return z&&z[0];}),n=0,s=0,r=0;P.forEach(function(z){n+=z[0];s+=z[0]*z[2];r+=z[0]*z[3];});
return '<div class="fi-t">&#9989; La preuve : '+mil(PV.nm)+' matchs rejoués</div><div class="small">Le site a étudié <b>'+mil(PV.etu||PV.nm)+' matchs de NBA</b>. Pour vérifier ses %, il a <b>rejoué '+mil(PV.nm)+' matchs</b> (toute la saison dernière et le début de celle-ci) avec des réglages appris seulement sur les saisons d&#39;avant, <b>sans connaître les résultats</b>. Voici ce qu&#39;il annonçait, et ce qui est vraiment arrivé.</div>'+
'<div class="pv-2"><div><div class="fj-tabs pv-tabs">'+['p','b','a','2','v'].map(function(k){return '<button data-pvt="'+k+'" class="'+(PVT===k?'on':'')+'" aria-pressed="'+(PVT===k)+'">'+NBQ[k][0]+'</button>';}).join('')+'</div><div id="pvb">'+pvType()+'</div></div><div>'+pvEff()+pvCro()+
'<details class="fj-more"><summary>Autres vérifications</summary>'+(A?'<div class="fi-r"><span>Joueurs affichés qui ont vraiment joué</span><span class="fi-v ok">'+fjN(A[1])+' %</span><span class="tm">annoncé : '+fjN(A[0])+' %</span></div>':'')+(n?'<div class="fi-r"><span>&#128142; Pépites qui sont passées</span><span class="fi-v ok">'+fjN((r/n).toFixed(1))+' %</span><span class="tm">annoncé : '+fjN((s/n).toFixed(1))+' %</span></div>':'')+'</details>'+
'<div class="small">Chaque nuit, le site relit les matchs terminés et met à jour le niveau de chaque joueur'+(PV.jusq?' (à jour jusqu&#39;au '+PV.jusq.slice(8,10)+'/'+PV.jusq.slice(5,7)+')':'')+'.</div></div></div>';};
NB.fjNm=function(){return {b:'assez de rebonds',a:'assez de passes',p:'assez de points','2':'assez de 3 points'};};
NB.fjTb=function(){return [['p','Points'],['b','Rebonds'],['a','Passes'],['2','3 points']];};
NB.fiabTxt=function(f,lg){return NBO.fiabTxt(f,lg).replace('Le nouveau calcul démarre','Le suivi de la NBA démarre').replace(/ Les résultats de l&#39;ancien calcul ne sont pas mélangés avec ceux-ci\./,'');};
NB.fjTxt=function(f,lg){return NBO.fjTxt(f,lg).replace('Le nouveau calcul démarre','Le suivi de la NBA démarre');};

/* ---------- les pepites d'un match ---------- */
NB.vPepM=function(a,j,n){var L={},m=vLv(a,j),e=vEtat(m),C=m?vCompte(a,m,j):null,P=PRO&&PRO.ok&&PRO.night===n?PRO:null,cot={},I=nbTous(a);if(P)prTous(P).forEach(function(z){cot[z[0].pid+'|'+z[0].k]=z[0];});
var met=function(id,nom,eq,opp,dom,c,pal,q,hb,w){id=String(id);var p=I[id]&&I[id][0],k=c+pal,ct=cot[id+'|'+k],cp=C&&p?C(p):null,ok=!!cp&&cp[NBI[c]]>=pal,res=e?(ok?'g':(e==='F'?(cp&&cp.jou?'p':'r'):'')):'',o=L[id];if(ct)q=ct.pe;if(!(+q>=10))return;
if(o&&o.v>=q){o.plus.push([k,q,res]);if(res==='g')o.r='g';return;}var plus=o?o.plus.concat([[o.k,o.v,o.r]]):[];L[id]={id:id,n:nom,eq:eq,opp:opp,dom:dom,k:k,v:q,hb:hb,w:w,r:res||(plus.some(function(z){return z[2]==='g';})?'g':''),plus:plus,c:ct&&ct.c,m:n+'|'+a.ext+'@'+a.dom,h:a.heure};};
[['e',a.ext,a.dom,0],['d',a.dom,a.ext,1]].forEach(function(z){if(j==='h'){(a['j'+z[0]]||[]).forEach(function(p){var q=p.pq||{};Object.keys(q).forEach(function(c){met(p.id,p.nom,z[1],z[2],z[3],c,q[c][0],q[c][1],q[c][2],null);});});return;}
var q=a.pep&&a.pep[z[0]];if(q)['p','b','a'].forEach(function(c){var x=q[c];if(x)met(x.id,x.nom,z[1],z[2],z[3],c,x.n,x.q,x.v,x.why);});});
return Object.keys(L).map(function(k){return L[k];}).sort(function(x,y){return y.v-x.v;});};

/* ---------- les paris ---------- */
NB.vPari=function(x){var k=nbK(x.k),d=/^db(\d+)$/.exec(x.k);return k?vMaj(TKV[x.k]||''):(d?'L’un des deux marque '+d[1]+' points ou plus':(x.k==='v'?'Résultat de l’équipe':esc(PRML[x.k]||x.k||'')));};
function nbLeg(V,p,eq,i,n){if(!p.ec||n==null)return null;var j=NBE[i].indexOf(n),q=p.sl&&p.sl[i]===n&&p.x?p.x[i]:(j<0?null:p.ec[i][j]);return q==null?null:pnLeg(V,p.id,NBC[i]+n,q,p.nom,eq);}
NB.pnJ=function(V,p,eq,t){var i=NBI[t];return nbLeg(V,p,eq,i,p.sl?p.sl[i]:null);};
NB.pnRe=function(V,p,x){var k=nbK(x.k);return k?nbLeg(V,p,x.eq,k[0],k[1]):null;};
NB.pnLab=function(p,t){return p.sl?p.sl[NBI[t]]+' ou +':'';};
/* trois nombres par statistique : un plus sur, le bon, un plus fou */
NB.pnFiche=function(o,n,p,eq,e){var V=pnMatch(o,n),k;if(p.ab||!p.ec||!pnOuv(V,e))return '';loadPro();k=V.id+'|'+p.id;
return '<h2>Mon ticket</h2><div class="nb-pl">'+VTYP.map(function(t){var i=NBI[t[0]],E=NBE[i],j=Math.max(1,Math.min(E.length-2,E.indexOf(p.sl[i])));return '<b>'+t[1]+'</b>'+[E[j-1],E[j],E[j+1]].map(function(n){return pnB(nbLeg(V,p,eq,i,n),n+' ou +');}).join('');}).join('')+'</div><p class="mg" data-pnl="'+esc(k)+'">'+pnDans(k)+'</p>';};

/* ---------- classement, equipes, joueurs ---------- */
function nbSerie(s){var m=/^([VD])(\d+)$/.exec(String(s||''));return m?'<span class="'+(m[1]==='V'?'mok':'mko')+'">'+m[2]+'&nbsp;'+m[1]+'</span>':'–';}
function nbRang(t){return t.rg?rqOrd(t.rg)+' de la conférence '+(t.conf==='East'?'Est':'Ouest'):'';}
NB.kClassHtml=function(){var cf={East:[],West:[]};Object.keys(K.eq).forEach(function(k){var t=K.eq[k];(cf[t.conf]=cf[t.conf]||[]).push([k,t]);});
return Object.keys(cf).map(function(c){var L=cf[c].sort(function(a,b){return ((a[1].rg||99)-(b[1].rg||99))||(b[1].pc-a[1].pc);});return L.length?'<h2>Conférence '+(c==='East'?'Est':(c==='West'?'Ouest':esc(c)))+'</h2><table class="stand nb-cl"><tr><th>#</th><th class="t">Équipe</th><th>V</th><th>D</th><th>%</th><th>Série</th></tr>'+L.map(function(z,i){var t=z[1];return '<tr'+(i===5||i===9?' class="kcut"':'')+'><td><span class="rkm">'+(i+1)+'</span></td><td class="t"><button data-team="'+esc(z[0])+'"><img class="mini" src="'+esc(vig(t.logo))+'" alt="">'+esc(vCourt(z[0]))+'</button></td><td>'+t.v+'</td><td>'+t.d+'</td><td><b>'+Math.round(100*t.pc)+'</b></td><td>'+nbSerie(t.serie)+'</td></tr>';}).join('')+'</table>':'';}).join('')+'<div class="small">V et D : victoires et défaites. % : la part de matchs gagnés. Les 6 premiers vont directement en playoffs (premier trait). Du 7e au 10e, il faut passer par un barrage (deuxième trait).</div>';};
NB.eqForme=function(t){var v=+t.l10v||0,d=+t.l10d||0;return '<div class="card eqf"><p>'+(v+d?'<b>'+v+' victoire'+(v>1?'s':'')+'</b> sur ses '+(v+d)+' derniers matchs. ':'')+'Marque <b>'+nbV(t.bpm)+'</b> points par match, en encaisse <b>'+nbV(t.bcm)+'</b>.</p></div>';};
NB.profilPlus=function(t,c,src){var E=src.eq||{},h='<div class="tprof"><div class="tp-c"><span class="tp-l">Classement</span><b>'+(t.rg||'–')+'<sup>'+(t.rg===1?'er':'e')+'</sup></b><span class="tp-s">conférence '+(t.conf==='East'?'Est':'Ouest')+'</span></div>',B=function(l,z){return z&&z[0]+z[1]?'<div class="tp-c"><span class="tp-l">'+l+'</span><b>'+z[0]+' <i>–</i> '+z[1]+'</b><span class="tp-s">victoires – défaites</span></div>':'';};h+=B('À domicile',t.hv)+B('À l&#39;extérieur',t.av)+'</div>';
var A=(src.an||[]).map(function(a){return [a,K.night];});(K.av||[]).forEach(function(d){(d.games||[]).forEach(function(a){A.push([a,d.date]);});});
A=A.filter(function(z){var e=vEtat(liveOf(z[0]));return (z[0].dom===c||z[0].ext===c)&&!(z[1]===K.night&&e);}).slice(0,1);A.forEach(function(z){var a=z[0],dom=a.dom===c,adv=dom?a.ext:a.dom,pd=Math.round(+a.pd),x=dom?[a.xd,a.xe]:[a.xe,a.xd];h+='<button class="tp-next nb-nx" data-m="'+esc(z[1]+'|'+a.ext+'@'+a.dom)+'"><span class="tp-l">Prochain match</span>'+esc(vMaj(vQuand(z[1],a.heure)))+' '+(dom?'contre':'chez')+' <b>'+esc((E[adv]||{}).nom||adv)+'</b>'+(isNaN(pd)?'':' &middot; <b>'+(dom?pd:100-pd)+'%</b> de chances de gagner')+(x[0]!=null?' &middot; points prévus <b>'+Math.round(x[0])+' – '+Math.round(x[1])+'</b>':'')+'</button>';});
return h+blSection('nba',c);};
NB.kEquipesHtml=function(){if(kSelTeam&&K.eq[kSelTeam]){var t=K.eq[kSelTeam];return xTete(t.nom,t.v+' victoires, '+t.d+' défaites<br>'+nbRang(t),[],t.logo||vLo(kSelTeam),vCo(kSelTeam))+eqForme(t)+profilPlus(t,kSelTeam,{eq:K.eq,an:K.an||[]})+'<div id="ktd"></div>';}kSelTeam=null;
return '<h2>Choisis une équipe</h2><div class="grid">'+Object.keys(K.eq).sort(function(a,b){return K.eq[a].nom<K.eq[b].nom?-1:1;}).map(function(k){var t=K.eq[k];return '<button class="tbtn" data-kt="'+k+'"><img src="'+esc(vig(t.logo))+'" alt=""><span class="n">'+esc(t.nom)+'</span><span class="r">'+t.v+' V – '+t.d+' D</span></button>';}).join('')+'</div>';};
NB.renderTeamDetail=function(ab,G){if(!G||!G.length)return '<p class="mvide">Aucun match terminé cette saison pour le moment.</p>';var w=G.filter(function(g){return g.win;}).length,l=G.length-w;
return '<h2>'+(G.length>1?G.length+' derniers matchs':'Dernier match')+'</h2><p class="mg">'+w+' victoire'+(w>1?'s':'')+', '+l+' défaite'+(l>1?'s':'')+'. Touche un match pour voir les meilleurs marqueurs.</p>'+G.map(function(g){var t=K.eq[g.opp]||{};
return '<details class="mpli"><summary><b class="tdr'+(g.win?' ok':' ko')+'">'+(g.win?'Gagné':'Perdu')+'</b><span class="mtx"><b>'+g.tS+' - '+g.oS+' '+(g.home?'contre':'chez')+' '+esc(t.nom||g.opp)+'</b><small>'+fdate(g.date)+(g.fin?', prolongation':'')+(g.gt===3?' · playoffs':'')+'</small></span></summary><div class="mplb">'+((g.top||[]).length?'<ul class="mul">'+g.top.map(function(p){return '<li><button class="mli bas" data-pid="'+esc(p[0])+'"><span class="mtx"><b>'+esc(p[1])+'</b><small>'+nbN(0,p[3])+', '+nbN(1,p[4])+'</small></span><b class="mva">'+p[2]+'<small class="mg"> pts</small></b></button></li>';}).join('')+'</ul>':'<p class="mg">Le détail de ce match n’est pas disponible.</p>')+'</div></details>';}).join('');};
NB.kprow=function(p){return '<div class="prow plrow" data-kp="'+esc(p.id)+'"><img src="'+esc(vig(p.ph))+'" loading="lazy" alt=""><div class="nm">'+esc(p.n)+' <span class="tm">'+[p.no!=null&&p.no!==''?'#'+esc(p.no):'',nbPos(p.pos),kPlTeam?'':esc(p.t)].filter(Boolean).join(' &middot; ')+'</span></div><div class="pmeta">'+(p.age?esc(p.age)+' ans':'')+'</div></div>';};
NB.kRenderPlayer=function(p){var L=p.games||[],m=p.moy,h='',an=p.age||String(age(p.bd)).replace(/ ans$/,''),I=[['Âge',an?esc(an)+' ans':''],['Né le',p.bd?dfr(p.bd):''],['Taille',p.cm?(p.cm/100).toFixed(2).replace('.',',')+' m':''],['Poids',p.kg?esc(p.kg)+' kg':''],['Saisons en NBA',p.exp!=null?(+p.exp?esc(p.exp):'1re saison'):''],['Université',esc(p.univ||'')],['Ville natale',esc(p.ville||'')],['Équipe',esc(p.teamn||p.t)]].filter(function(z){return z[1];}),b=null,f='';
L.forEach(function(x){if(!b||x.p>b.p)b=x;});if(b&&b.p)f='Meilleur match récent : <b>'+nbN(2,b.p)+'</b> contre '+esc(vCourt(b.o))+' le '+fdate(b.d);
h+=vcardHtml({lg:'NBA',no:p.no,ph:p.ph,name:p.n,team:p.teamn||p.t,logo:p.teamlogo,pos:nbPos(p.pos),line:[an?esc(an)+' ans':'',p.cm?(p.cm/100).toFixed(2).replace('.',',')+' m':''].filter(Boolean).join(' &middot; '),infos:I,stats:null,season:(K&&K.saison)||'Cette saison',fact:f});
if(p.bl&&p.bl.s)h+='<p class="mav">'+esc(p.bl.s)+(p.bl.lieu?' : '+esc(p.bl.lieu):'')+(p.bl.ret?', retour prévu le '+fdate(p.bl.ret):'')+'.</p>';
h+='<h2>Cette saison</h2>';if(!m||!m.n)h+='<div class="status">Pas encore de match joué cette saison.</div>';else h+='<p class="mg">Par match, sur '+m.n+' match'+(m.n>1?'s':'')+(m.tit!=null?', dont '+m.tit+' comme titulaire':'')+'.</p><div class="tiles">'+[['Points',m.p],['Rebonds',m.b],['Passes',m.a],['3 points',m['2']],['Minutes',m.min]].map(function(z){return '<div class="tile"><div class="tv">'+nbV(z[1])+'</div><div class="tl">'+z[0]+'</div></div>';}).join('')+'</div>';
h+='<h2>'+(L.length?L.length+' derniers matchs':'Derniers matchs')+'</h2>';if(!L.length)return h+'<div class="status">Pas de match récent trouvé pour ce joueur.</div>';var T=[0,0,0,0,0],n=L.length;L.forEach(function(x){[x.min,x.p,x.b,x.a,x['2']].forEach(function(v,i){T[i]+=+v||0;});});
return h+'<table class="gl10 nb-gl"><tr><th class="l">Date</th><th>Adv.</th><th>Min</th><th>Pts</th><th>Reb</th><th>Pas</th><th>3 pts</th></tr>'+L.map(function(x){return '<tr><td class="l">'+fdate(x.d)+'</td><td>'+(x.h?'':'@')+esc(x.o)+' <span class="'+(x.res==='V'?'mok':'mko')+'">'+esc(x.res)+'</span></td><td>'+x.min+'</td><td class="hl">'+x.p+'</td><td>'+x.b+'</td><td>'+x.a+'</td><td>'+x['2']+'</td></tr>';}).join('')+'<tr class="tot"><td class="l">Moyenne</td><td></td>'+T.map(function(v,i){return '<td>'+(i?nbV(v/n):Math.round(v/n))+'</td>';}).join('')+'</tr></table><div class="small">@ = à l&#39;extérieur &middot; V ou D = résultat de son équipe &middot; Min = minutes jouées &middot; 3 pts = paniers réussis à 3 points.</div>';};
nbPose();
'''

# a la fin du script : les mots de chaque pari (« p20 » -> « marque 20 points ou plus »), pour les pronos, les tickets et le carnet
FIN = r'''
(function(){[[0,2,25],[1,2,25],[2,2,70],[3,1,14]].forEach(function(z){for(var i=z[0],n=z[1];n<=z[2];n++){var k=NBC[i]+n;PRML[k]=nbN(i,n)+' ou +';TKV[k]=NBV[i]+' '+nbN(i,n)+' ou plus';VKP[k]=NBD[i]+' '+nbN(i,n)+' ou plus';}});
for(var n=5;n<=50;n++){PRML['db'+n]='L’un des deux marque '+n+' points ou +';TKV['db'+n]='l’un des deux marque '+n+' points ou plus';}})();
'''

CSS = r'''
/* ---------- la NBA : le parquet, le ballon orange ---------- */
.nba{--bg:#efdec3;--gl:url(data:image/webp;base64,UklGRpIEAABXRUJQVlA4IIYEAADwVQCdASrgAeABPxF+tlmsNbYjoFILesAiCWlu7r5/xwgKJ8UA5/9kf9s7gfAGmAbhAhkHgPjG+ABK6R60baIZ9DjsUxqUqdr/JE6lTtf5InUtHYolM+WBWAN/H5jd/j8yscZSKDlb6J1KmsUANm35rq1/kipRijHvmVO1/kijOArgb+QbVNSjOlRoT50zHvFjXb17uK+h7jvfRfuCUz5gDbFW79HCgwKbKElKGtaJvIXalTtNMTXyidR3Xh15LOoSw8jT9zsSCUz5YHVGcMoSpZgJ453R7urB7UXit5M26RoeKnaRiFcXjNohnmwZCLUnGM3dWQEpnzAG/iOh7jvd8z3Fcm9gDfx+ZWUYMJnzKyjJF0XU6+ZZFKna+RTxTwvUfThU3c4ub8U7+sTyAM5V5K2ouFMjjvd8zLPu+mJd3rEzG9/MkS1vR2F+hzYWRSpsA2JOs6/yROpVCV6rs4QxV+1f5I013LgrmJLPmAN/H5AU3fsK7jvfRklglMmW+/Deh7XQFbfkdoLvHtvVStf5GTStvyRSM7H0An/1ApkceBHCkbc24RRKReZuqTEQrnlUhilTtf4PzKb2zmNMilTtf6Ejjvd9Ms8FO4Bim7okjjvd4sFM+YA5NzAG/iRcB+ZWUZF0PHHa/wR9FLLoYOJL51RB0DqLJZzYWRSp1dUXkrqhsJgj8kswLROwW2vVoCxZe34p4X0gOLpR2m7Zn3bM5Xw+dzv1XsL9MQcu/Rx3t61EB0NNE3cZb+PzSrp1qMkllemSgn2KJTPm5f4CQCL0doIvmiDCicr4Wv8kTqVO1/ilmsZ9uD1X8BTzPHfo473eLDQmU1jhl+xDIGgr56v51/rq18u9GxtjZJ6kVwkfQ5sLOpsLLy18ajjvd4sFM+YA34isAb+PaHMy38fkAuYA38fkA6z5fUAA/vxXFv3PFrOv6aeCwXd8u5oJgIijFR4r/ikxZV4sIJmrV5ERxjLOv7CNuzrgHDADBuPavux0oVIK34aOiXmQ+OABSDdSo6s2xh9ImnNayoujjVnmKlhKttOmc5nUy1GbRHuQjZTCVG7DKrZIKEsj4cUbSXLF4Bv1B15UfEYSQ5fBn4z9DKfP2CNL7uyZm8GcX0qJAUhJPnZpPuapkSYlQCGsoAAABc++WWglMOM9KpxcXBH4ZvAH7ZjfBWsmCOsJBucVQSmHU6QLZc4zbhkhHURzWn8sCAGWY20P+Pp4vqEpHshbHSuR+OxiTFhHELZaQEnkwGthVzCEI79WQ5KUshifDrHI2RuqhUNyYcJqfYvweCuHuGN3Nqu8wEOfqiYeB2SBdaRrZWS1ZRZgd67afRz9vR24AHyZDhKcJficLVDIJTDjPRe+3m0/ChGj9BHtRuwg+rq8PaoHRghWBuMF7RBQEasZid6GjXGBeB39urWMHUFoAYcbAwKtcQHKPcwF3oEecG+UV3Uyy5eVmIqFxbIcj82fvZATfjIlvFkxJ+BOSeX51mVWy0kT1CcEoGUGD/KdzJUBaXirkXV3LyEOUJCkgITEULYEzhAAAAA=);--gls:480px 480px;--muted:#3f4b5c;--dim:#4c5869}
.nba .foot,.nba .foot a,.nba .foot~*{color:#1f2d40}
.nba .x-pt{border-radius:20px}.nba .x-pt .r{background:#fff}.nba .xg .x-pt{border-radius:22px}.nba .x-vi,.nba .xg .x-vi{clip-path:inset(-60px 0 0 0 round 0 0 16px 16px)}
.nba .x-pt::after{background:linear-gradient(#ffffff3d,#fff0 34%,#0000 62%,#00000030),radial-gradient(circle at 0 50%,#0000 66px,#ffffff66 67px 69px,#0000 70px),radial-gradient(circle at 100% 50%,#0000 66px,#ffffff66 67px 69px,#0000 70px)}
.nba .pv-tabs button{padding-left:4px;padding-right:4px;flex:1 1 auto}
.gd-n{display:none}.nba .gd-n{display:block}.nba .gd-h{display:none}.nba span.gd-n{display:inline}
.nb-qc{padding:8px 12px}.nb-q{width:100%;border-collapse:collapse;font-size:18px;font-variant-numeric:tabular-nums}.nb-q th{padding:6px 4px;color:var(--muted);font-size:16px;font-weight:600;text-align:right}.nb-q td{padding:9px 4px;border-top:1px solid var(--line);text-align:right}.nb-q td:first-child{display:flex;align-items:center;gap:8px;text-align:left}.nb-q .mlo{width:30px;height:30px}.nb-q td:last-child b{font:900 24px/1 var(--ft)}
.nb-st{margin:14px 0;padding:0;list-style:none}.nb-st li{display:grid;grid-template-columns:84px minmax(0,1fr);align-items:center;gap:12px;padding:10px 0;border-top:1px solid var(--line)}.nb-st li:first-child{border-top:0}.nb-st li>b{font:900 34px/1 var(--ft);text-align:right}.nb-st li>b small{font-size:.6em}.nb-st em{display:block;font-style:normal;font-size:18px;font-weight:700;line-height:1.25}.nb-st span small{display:block;color:var(--muted);font-size:16px;line-height:1.3}
.nb-pl{display:grid;grid-template-columns:minmax(76px,auto) repeat(3,minmax(0,1fr));align-items:center;gap:8px}.nb-pl>b{font-size:17px}.nb-pl .pn-c{min-width:0;padding:6px 3px}.nb-pl+.mg{margin:12px 0 14px}
.nb-d5{display:flex;gap:6px;margin:6px 0 12px}.nb-d5 i{flex:1;max-width:62px;padding:9px 2px;border-radius:10px;background:var(--panel2);font:900 22px/1 var(--ft);text-align:center}.nb-d5 i.o{background:#d8f0e0;color:#0a5c34}
.nb-l5{display:grid;grid-template-columns:92px minmax(0,1fr);align-items:center;gap:8px;font-size:16px}.nb-l5 .nb-d5{margin:4px 0}.nb-l5 .nb-d5 i{padding:7px 2px;font-size:19px}
.nb-ec{margin:8px 0 12px}.nb-ec>b{font-size:17px}.nb-sc{display:flex;gap:6px;margin-top:5px;padding-bottom:4px;overflow-x:auto;scrollbar-width:none}.nb-sc::-webkit-scrollbar{display:none}.nb-sc i{flex:0 0 auto;min-width:62px;padding:7px 6px;border-radius:10px;background:var(--panel2);font-size:16px;font-style:normal;text-align:center}.nb-sc i b{display:block;font:900 21px/1.05 var(--ft)}.nb-sc .on{background:var(--enc);color:#fff}
.nb-cl td.t button{display:flex;align-items:center;gap:8px;min-height:40px;padding:0;border:0;background:none;color:inherit;font:inherit;font-weight:700;text-align:left}.nb-cl td,.nb-cl th{padding-left:4px;padding-right:4px}
.nb-nx{display:block;width:100%;border:0;font:inherit;text-align:left;color:inherit;cursor:pointer}.nb-gl td,.nb-gl th{padding-left:3px;padding-right:3px}
.nba .x-pk{background:radial-gradient(circle at 36% 26%,#ffb27a,#e8792b 45%,#b95312);color:#12171c;text-shadow:none;box-shadow:0 5px 8px #0006,inset 0 0 0 2px #12171c}
.nba .af-v{background:radial-gradient(circle at 36% 26%,#ffb27a,#e8792b 45%,#b95312);color:#12171c}
.nba .x-jg u{background:none;box-shadow:none}.nba .x-jg u svg{display:block;width:28px;height:28px}
#vol .nb-eng{left:50%;width:190px;margin-left:-95px;animation:none}.nb-bon{animation:nbbon .5s cubic-bezier(.4,0,.8,.5) both}@keyframes nbbon{0%{transform:translateY(-190px)}55%{transform:translateY(0)}78%{transform:translateY(-46px)}100%{transform:translateY(0)}}
@media (max-width:389px){.nb-pl{grid-template-columns:70px repeat(3,minmax(0,1fr));gap:6px}.nb-pl>b{font-size:16px}.nb-pl .pn-c b{font-size:22px}.nb-st li{grid-template-columns:74px minmax(0,1fr)}.nb-st li>b{font-size:30px}.nb-l5{grid-template-columns:80px minmax(0,1fr)}.nb-q td,.nb-q th{padding-left:2px;padding-right:2px}}
@media (prefers-reduced-motion:reduce){.nb-bon{animation:none}}
'''
