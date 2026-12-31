# -*- coding: utf-8 -*-
# =====================================================================
#  LE TENNIS dans la page (hommes et femmes, simples, top 500 mondial)
#  La page est la meme que pour les autres sports : ici, seulement ce qui change quand la ligue affichee est le tennis.
#  Chaque joueur tient la place d'une equipe (son code = son numero). « ext » = le joueur ecrit a gauche, « dom » = celui de droite.
#  JS va tout devant le script de page.py, FIN tout derriere.
# =====================================================================
import json
import tennis as _t

JS = r'''
/* ===== LE TENNIS ===== */
var TE={},TEO={},TEG='',TEV={},TECL=null,TECT=0,TECR=0,TENB={c:50,p:30,t:12},TENM=[null,{}],TEFI='',TEPV='v';
try{TEG=localStorage.getItem('teg')||'';}catch(e){}if(TEG!=='m'&&TEG!=='w')TEG='';
/* chaque fonction de TE remplace celle de la page quand on est au tennis (tePose est appele tout a la fin du script) */
function tePose(){Object.keys(TE).forEach(function(k){var f=window[k];TEO[k]=f;window[k]=function(){return (LG==='tennis'?TE[k]:f).apply(this,arguments);};});}
var TEPA=__PAYS__;
/* surface : son nom, « sur ... », et les deux couleurs du court */
var TESU={d:['Dur','sur dur','#3b86c4','#23639f'],t:['Terre battue','sur terre battue','#d9764a','#b9562c'],g:['Gazon','sur gazon','#5fae57','#418f3e']};
/* les paris d'un joueur : [champ, titre du tableau, pari] */
var TETY=[['v','Gagne','v'],['tu','1er set','tu'],['t1','Un set','t1'],['t0','Net','t0']];
function teDr(c){return c?'https://a.espncdn.com/combiner/i?img=/i/teamlogos/countries/500/'+c+'.png&w=80&h=80':'';}
function teId(x){return String(x==null?'':x).replace('eq:','');}
/* les noms des joueurs des pronos, s'ils ne sont plus dans les matchs affiches */
function teNoms(){if(TENM[0]===PRO||!PRO||!PRO.ok)return TENM[1];var N={},un=function(x){if(!x.eq)return;if(x.pid!=='eq:N')N[x.eq]={nom:x.n};if(x.on&&!N[x.opp])N[x.opp]={nom:x.on,nc:x.on};};prTous(PRO).forEach(function(z){un(z[0]);});['s','f'].forEach(function(k){((PRO.tks||{})[k]||[]).forEach(function(c){(c.legs||[]).forEach(un);});});TENM=[PRO,N];return N;}
function teE(c){c=teId(c);var h=(HIER.tennis||{}).d;return (S.eq&&S.eq[c])||(h&&h.eq&&h.eq[c])||teNoms()[c]||{};}
function teT(a){var h=(HIER.tennis||{}).d;return (S.to&&S.to[a.to])||(h&&h.to&&h.to[a.to])||{};}
function teS(a){return TESU[a.su]||TESU.d;}

/* ---------- les noms, les drapeaux, les photos ---------- */
TE.vNom=function(c){return teE(c).nom||teId(c);};
TE.vCourt=function(c){return String(teE(c).nc||vNom(c)).replace(/^(\S\.\s*)+/,'');};
TE.vVille=function(c){return vCourt(c);};
TE.vChez=function(){return 'contre ';};
TE.vSurf=function(){return 'sur le court';};
TE.vCo=function(c){return teE(c).co||'#33414f';};
TE.vLo=function(c){var t=teE(c),l=t.logo,s=String(t.cp||vCourt(c)).slice(0,3).toUpperCase();if(l&&!SIGL[l])SIGL[l]=[s,'#0f1b2d'];return l||xSig(s,'#0f1b2d');};
TE.vPho=function(id){return teE(id).ph||'';};
TE.vClT=function(){return 'Classement mondial';};
TE.faT=function(id,p){return TEO.faT(id,p).replace('Suivre ce joueur',p.g==='w'?'Suivre cette joueuse':'Suivre ce joueur');};
TE.fiabTxt=function(f,lg){return TEO.fiabTxt(f,lg).replace('Le nouveau calcul démarre','Le suivi démarre').replace(/ Les résultats de l&#39;ancien calcul[^<]*/,'').replace('première soirée','première journée');};
/* les deux noms d'un match ; deux joueurs du meme nom : avec l'initiale */
function teNN(a){var x=vCourt(a.ext),z=vCourt(a.dom);return x===z?[teE(a.ext).nc||x,teE(a.dom).nc||z]:[x,z];}
/* la photo dans la moitie de court, le drapeau en petit */
TE.xEc=function(t,k){var f=t.ph;return '<span class="x-ec '+k+(f?' te-ph':'')+(LOK[vig(f||t.logo)]?' ok':'')+'" data-s="'+esc((SIGL[t.logo]||[''])[0])+'"'+(t.at?' '+t.at:'')+'>'+xImg(f?[f]:[],t.logo)+(f?'<img class="te-fl" src="'+esc(t.logo)+'" alt="" decoding="async">':'')+'</span>';};

/* ---------- le score ---------- */
TE.vPer=function(n){n=+n||0;return n?(n===1?'1er set':n+'e set'):'';};
TE.vFin=function(m){return m&&m.st==='R'?', abandon':(m&&m.st==='W'?', forfait':'');};
TE.ckTxt=function(m){var L=m&&m.s||[],s=L[L.length-1];return s?s[0]+'-'+s[1]:'';};
TE.liveProba=function(a,m){if(vEtat(m)==='F')return m.w===1?100:(m.w===0?0:NaN);return m&&m.p&&m.p.v?Math.round(+m.p.v[1]):NaN;};
TE.butVu=function(){};
TE.vCompte=function(){return function(){return [0,0];};};
/* un set est-il fini ? */
function teF(s){var a=+s[0],b=+s[1];return (a>=6||b>=6)&&Math.abs(a-b)>=2||a>=7||b>=7;}
/* « 6-4 3-6 7-5 », dans l'ordre de la carte */
function teSets(m){return (m&&m.s||[]).map(function(z){return '<span class="te-z">'+z[0]+'-'+z[1]+'</span>';}).join(' ');}
/* un pari et le score du moment : g = passe, p = rate, r = rembourse, '' = pas encore joue (la meme regle que tennis_pronos.juge) */
function teJuge(pid,k,m){if(!m||!m.etat)return '';var L=m.s||[],F=L.map(teF),a=[0,0],n=0,c=teId(pid),i=c==='N'?-1:(c===String(m.ext)?0:(c===String(m.dom)?1:-2)),fin=vEtat(m)==='F',st=m.st||'F',j=/^[gh]\d/.test(k)?+k.slice(1):0;
L.forEach(function(z,q){n+=(+z[0])+(+z[1]);if(F[q])a[z[0]>z[1]?0:1]++;});if(i===-2||(fin&&st==='W'))return 'r';
if(k==='tu')return L.length&&F[0]?((L[0][0]>L[0][1])===(i===0)?'g':'p'):(fin?'r':'');
if(k==='t1'&&a[i])return 'g';if(k==='t0'&&a[1-i])return 'p';if(j&&n>j)return k.charAt(0)==='g'?'g':'p';
if(!fin)return '';if(st!=='F')return 'r';if(k==='v')return m.w===i?'g':'p';if(k==='t1')return 'p';if(k==='t0')return m.w===i?'g':'p';
if(k==='td'||k==='tn')return (Math.min(a[0],a[1])===Math.max(a[0],a[1])-1)===(k==='td')?'g':'p';return j?(k.charAt(0)==='h'?'g':'p'):'';}
/* la chance d'un pari dans P (avant le match : a.P, en direct : m.p) ; i : 0 a gauche, 1 a droite, -1 le match entier */
function tePct(P,i,k){if(!P)return null;var x;if(k==='td')return P.td==null?null:+P.td;if(k==='tn')return P.td==null?null:Math.round(1000-10*P.td)/10;
if(/^[gh]\d/.test(k)){x=(P.g||{})[k.slice(1)];return x==null?null:(k.charAt(0)==='g'?+x:Math.round(1000-10*x)/10);}x=P[k];return x&&i>=0&&x[i]!=null?+x[i]:null;}
function teI(a,pid){var c=teId(pid);return c==='N'?-1:(c===String(a.ext)?0:1);}
/* un pari de Mon ticket pendant ou apres le match (panier.py) */
function teVal(x,z){var m=z.m,r=teJuge(x.pid,x.k,m);if(r)return {r:r,p:r==='p'?0:100,e:z.e};var p=z.e==='L'?tePct(m&&m.p,teI(z.o,x.pid),x.k):null;return {p:p==null?x.p:p,e:z.e};}

/* ---------- la carte d'un match ---------- */
/* le vrai jour en France (apres minuit, le lendemain) */
function teJour(a,n){var d=new Date(a.utc||''),p=function(v){return ('0'+v).slice(-2);};return isNaN(d)?n:d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate());}
function teTour(a){return __TOURS__[a.tr]||'';}
/* g : 1 = la grande carte de la page du match, 2 = l'affiche du jour */
TE.vPati=function(a,j,n,i,g){var af=g===2;if(af)g=0;var m=vLv(a,j),e=vEtat(m),f=vFav(a),k=a.ext+'@'+a.dom,pd=f?Math.round(+a.pd):50,p=e==='L'&&f?liveProba(a,m):NaN,s=teS(a),nn=teNN(a),o={n:n},bas=[],vj=teJour(a,n),
C=function(c,v,fv,q){return {c:s[2+q],logo:vLo(c),ph:vPho(c),n:nn[q],v:v,f:fv,at:g?'data-pid="'+esc(c)+'"':''};};
if(e){var se=+m.se||0,sd=+m.sd||0,we=m.w!=null?m.w===0:se>sd,wd=m.w!=null?m.w===1:sd>se;o.e=C(a.ext,se,we,0);o.z=C(a.dom,sd,wd,1);}
else{o.e=C(a.ext,f?xPc(100-pd):'?',f&&!f.d,0);o.z=C(a.dom,f?xPc(pd):'?',f&&f.d,1);}
o.x=100-(isNaN(p)?pd:p);
if(e==='L'){o.p='<span class="x-pk">'+(esc(ckTxt(m))||'&bull;')+'</span>';o.m='<span class="mdi">'+(vPer(m.per)||'En direct')+'</span>';if((m.s||[]).length>1)bas.push(teSets(m));if(!isNaN(p))bas.push(esc(nn[p>=50?1:0])+' : '+vPc(p>=50?p:100-p)+' de chances de gagner');}
else if(e==='F'){var nj=m.st==='W'||m.st==='R',ok=f&&wd===f.d;o.p='<span class="x-pk">'+(m.st==='W'?'Forfait':(m.st==='R'?'Aband.':'Fini'))+'</span>';o.m=f&&!nj?'<span class="'+(ok?'mok">&#10003; comme<br>prévu':'mko">&#10007; surprise')+'</span>':'';if((m.s||[]).length)bas.push(teSets(m));if(g&&f)bas.push('Avant le match&nbsp;: '+esc(nn[f.d?1:0])+' '+vPc(f.p));}
else{o.p='<span class="x-pk">'+esc(a.heure||'?')+'</span>';if(g||vj!==n)bas.push(esc(vMaj(dlong(vj)))+(a.heure?'':', heure pas encore connue'));}
o.b=bas.filter(Boolean).join('<br>');o.cl='mmt'+(e==='L'?' dir':'')+(g?' xg':'')+' te-'+(a.su||'d');
if(g)o.tag='div';else{o.at='data-m="'+esc(n+'|'+k)+'"';o.aria=vNom(a.ext)+' contre '+vNom(a.dom)+(e?', '+(+m.se||0)+' set'+(+m.se>1?'s':'')+' à '+(+m.sd||0):', '+(a.heure||''));}
if(af){o.tg=e==='L'?'En direct':'L’affiche du jour';o.j=[o.x,0,100-o.x];if(e==='L'){o.vs=esc(ckTxt(m))||'&bull;';o.w=o.b;}else if(e==='F'){o.vs='Fini';o.w=o.b;}else{o.hr='<b>'+esc(a.heure||'?')+'</b>';if(f)o.w=xSerreT(100-pd,pd,1,nn[f.d?1:0]);}o.cl=(e==='L'?'dir ':'')+'te-'+(a.su||'d');return xAff(o);}
return xMatch(o,i);};
TE.xSerreT=function(a,z,n,nom){var d=Math.abs(a-z);return d<=6?'Très serré : presque 50-50.':'Avantage '+esc(nom)+' : '+Math.max(a,z)+'&nbsp;% de chances de gagner.';};
TE.smMatch=function(p,z,n,a,b){p=+p;z=+z;if(isNaN(p)||isNaN(z))return '';var f=Math.max(p,z),q=p>=z?a:b;return '<p class="sm-m"><b>En simple.</b> '+(f<55?'Match très serré : impossible de dire qui va gagner.':(f<65?'Petit avantage ':(f<80?'Avantage ':'Net avantage '))+esc(q)+' : environ <b>'+smFois(f).k+' victoires sur 10</b> matchs comme celui-ci.')+'</p>';};

/* ---------- la page Matchs : par tournoi ---------- */
function teSexe(cl){return vSeg('teg',TEG||'t',[['t','Tout'],['m','Hommes'],['w','Femmes']],' mty'+(cl||''));}
function teBon(a){return !TEG||a.g===TEG;}
/* en direct d'abord, puis les mieux classes ; les matchs finis a la fin */
function teTri(G,j){var R={L:0,'':1,F:2};return G.map(function(a){var r=[a.ext,a.dom].map(function(c){return +teE(c).rg||999;}).sort(function(x,y){return x-y;});return [j==='h'?0:R[vEtat(vLv(a,j))],r[0]*1000+r[1],a];}).sort(function(p,q){return p[0]-q[0]||p[1]-q[1];}).map(function(z){return z[2];});}
/* le match des deux joueurs les mieux classes, pas encore fini */
function teAff(G,j){var r=null,b=1e9;G.forEach(function(a){if(j==='h'||vEtat(vLv(a,j))==='F'||!vFav(a))return;var v=(+teE(a.ext).rg||999)*(+teE(a.dom).rg||999);if(v<b){b=v;r=a;}});return r;}
function teCat(t,g){var m=t.m||'',w=t.w||'';return g==='m'?m:(g==='w'?w:(m&&w&&m!==w?m+' et '+w:m||w));}
/* les tournois, le plus grand d'abord : [[numero, ses matchs]...] */
function teGr(G,j){var T={},O=[];teTri(G,j).forEach(function(a){if(!T[a.to]){T[a.to]=[];O.push(a.to);}T[a.to].push(a);});return O.map(function(t,i){return [t,T[t],+((S.to||{})[t]||{}).po||0,i];}).sort(function(x,y){return y[2]-x[2]||x[3]-y[3];});}
function teTh(id,G,g){var t=teT(G[0]),R={},s=TESU[t.su]||TESU.d;G.forEach(function(a){R[teTour(a)]=1;});R=Object.keys(R);return '<div class="te-th te-'+(t.su||'d')+'"><b>'+esc(t.nom||'Tournoi')+'</b><small>'+[esc(t.ville&&t.ville!==t.nom?t.ville:t.pays||''),s[1],esc(teCat(t,g))].filter(Boolean).join(' · ')+(R.length===1&&R[0]?'<br>'+esc(R[0]):'')+'</small></div>';}
TE.rJours=function(){loadPro();hierLoad();var L=vJours(),J=vJour(L),g=J.g,vide=!L.some(function(j){return j.k!=='h'&&(j.g||[]).length;}),h=(vide?'':tbEntree()+vPepH())+'<div class="x-hx"><h2>Les matchs</h2></div>';
if(L.length>1||!vide)h+=vSeg('jo',J.k,L.map(function(j){return [j.k,vMaj(j.t)];}),' mjrs');
if(!g)return h+'<p class="mvide">'+((HIER[LG]||{}).ko?'Les résultats d’hier ne sont pas disponibles pour le moment.':'Chargement des résultats…')+'</p>'+teProch(1);
if(!g.length){var s=L.filter(function(j){return j.k!=='h'&&j.k!=='c';})[0];return h+'<p class="mvide">Pas de match '+(J.k==='c'?'aujourd’hui':'ce jour-là')+' entre joueurs du top 500.</p>'+(s?'<button class="mbt" data-jo="'+s.k+'">Voir les matchs du '+esc(dlong(s.n))+'</button>':'')+teProch(1);}
var V=g.filter(teBon),A=teAff(V,J.k);h+=teSexe()+'<p class="x-sub">'+vMaj(dlong(J.n));
if(J.k==='h'){var F=V.filter(function(a){return vFav(a)&&a.lv&&!a.lv.st;}),ok=F.filter(function(a){return (a.lv.w===1)===vFav(a).d;}).length;if(F.length)h+='. Le site a trouvé le bon vainqueur '+ok+' fois sur '+F.length+'.';}else h+=', '+V.length+' match'+(V.length>1?'s':'')+' du top 500';h+='</p>';
if(!V.length)return h+'<p class="mvide">Pas de match '+(TEG==='m'?'d’hommes':'de femmes')+' ce jour-là.</p>'+teProch();
if(A)h+='<ul class="mga"><li class="x-afl">'+vPati(A,J.k,J.n,0,2)+'</li></ul>';
teGr(V.filter(function(a){return a!==A;}),J.k).forEach(function(z){var k=J.k+'|'+z[0],G=z[1],n=G.length<=6||TEV[k]?G.length:4;h+=teTh(z[0],G,TEG)+'<ul class="mga">'+G.slice(0,n).map(function(a,i){return vMt(a,J.k,J.n,i);}).join('')+'</ul>'+(n<G.length?'<button class="mpl" data-tev="'+esc(k)+'">Voir les '+(G.length-n)+' autres matchs</button>':'');});
return h+teProch();};
/* les prochains tournois ; o : ouverts d'office quand il n'y a pas de match */
function teTo(id){var t=S.to[id],s=TESU[t.su]||TESU.d,d=t.d||'',en=d&&d<=vIso(0);return '<li><div class="mli te-to"><i class="te-c te-'+(t.su||'d')+'"></i><span class="mtx"><b>'+esc(t.nom)+'</b><small>'+[esc([t.ville!==t.nom?t.ville:'',t.pays].filter(Boolean).join(', ')),s[1]].filter(Boolean).join(' · ')+'<br>'+esc(teCat(t,''))+(en?'':(t.ti?', tirage pas encore fait':''))+'</small></span><span class="te-dt">'+(en?'<b class="mok">En cours</b>':'<small>dès le</small><b>'+esc(dlabel(d).replace(/^\S+ /,''))+'</b>')+'</span></div></li>';}
function teProch(o){var T=S.to||{},L=Object.keys(T).filter(function(k){return T[k].f&&T[k].f>=vIso(0);}).sort(function(a,b){return T[a].d<T[b].d?-1:(T[a].d>T[b].d?1:(+T[b].po||0)-(+T[a].po||0));}).slice(0,14),h=function(){return '<ul class="mul">'+L.map(teTo).join('')+'</ul><p class="mg">Le site suit les tournois ATP et WTA en simple. Les Challengers hommes, la United Cup et la Coupe Davis n’y sont pas : leurs scores ne sont pas publiés par notre source.</p>';};
return L.length?(o?'<h2>Les prochains tournois</h2>'+h():vPli('teto','Les tournois','En cours et à venir',h)):'';}

/* ---------- la page d'un match ---------- */
/* set par set */
TE.vButs=function(a,X){var m=X.m,L=m&&m.s||[],nn=teNN(a);if(!X.e||!L.length)return X.e==='F'&&m.st==='W'?'<p class="mav">Forfait avant le match : tous les paris sont remboursés.</p>':'';
return '<h2>Set par set</h2><div class="card nb-qc"><table class="nb-q te-q"><tr><th></th>'+L.map(function(z,i){return '<th>'+(i+1)+'</th>';}).join('')+'<th>Sets</th></tr>'+[[a.ext,0,m.se],[a.dom,1,m.sd]].map(function(r){return '<tr><td>'+vTete2(r[0],r[0])+'<b>'+esc(nn[r[1]])+'</b></td>'+L.map(function(z){var g=teF(z)&&z[r[1]]>z[1-r[1]];return '<td>'+(g?'<b class="te-gs">'+z[r[1]]+'</b>':z[r[1]])+'</td>';}).join('')+'<td><b>'+(+r[2]||0)+'</b></td></tr>';}).join('')+'</table></div>'+(m.st==='R'?'<p class="mav">Abandon : les paris sur le vainqueur sont remboursés.</p>':'');};
/* un pari du match, pret pour Mon ticket */
function teLeg(V,i,k){var a=V.o,p=tePct(a.P,i,k),c=i?a.dom:a.ext;return p==null?null:pnLeg(V,i<0?'eq:N':'eq:'+c,k,p,i<0?teNN(a).join(' – '):vNom(c),i<0?'':String(c));}
/* tous les paris d'un match : [titre, petite phrase, [[cote gauche], [cote droit]]] */
function teLig(a){var n=teNN(a),b=a.bo===5?3:2,P=a.P||{},g=Object.keys(P.g||{}).sort(function(x,y){return x-y;}),L=[['Gagne le match','',[0,'v',n[0]],[1,'v',n[1]]],['Gagne le 1er set','',[0,'tu',n[0]],[1,'tu',n[1]]],['Gagne au moins un set','',[0,'t1',n[0]],[1,'t1',n[1]]],['Gagne '+b+'-0','Sans perdre un seul set.',[0,'t0',n[0]],[1,'t0',n[1]]],['Un '+(b===3?'5e':'3e')+' set ?','C’est le set décisif, à '+(b-1)+' set'+(b>2?'s':'')+' partout.',[-1,'td','Oui'],[-1,'tn','Non']]];
g.forEach(function(l,i){var t=l.replace('.',',');L.push([i?'':'Nombre de jeux',i?'':'On en attend environ '+Math.round(P.j)+' dans tout le match.',[-1,'g'+l,'Plus de '+t],[-1,'h'+l,'Moins de '+t]]);});return L;}
/* un pari qu'on ne peut plus jouer : sa chance du moment, ou son resultat */
function teNo(a,m,z){var i=z[0],k=z[1],r=teJuge(i<0?'eq:N':'eq:'+(i?a.dom:a.ext),k,m),av=tePct(a.P,i,k),v=vEtat(m)==='L'?tePct(m.p,i,k):null;if(v==null)v=av;return '<span class="pn-c te-no'+(r?' '+r:'')+'"><i>'+esc(z[2])+'</i><b>'+(r?(r==='g'?'&#10003;':(r==='p'?'&#10007;':'&#8634;')):(v==null?'–':Math.round(v)+'&nbsp;%'))+'</b><small>'+(r?(r==='r'?'remboursé':(av==null?'':Math.round(av)+'&nbsp;% avant')):'en ce moment')+'</small></span>';}
function teParis(V,m,L){var a=V.o,o=pnOuv(V,vEtat(m));return L.map(function(z){return '<section class="te-pa">'+(z[0]?'<h3>'+z[0]+'</h3>':'')+(z[1]?'<p>'+z[1]+'</p>':'')+'<div class="pn-w">'+[z[2],z[3]].map(function(q){return o?pnB(teLeg(V,q[0],q[1]),esc(q[2])):teNo(a,m,q);}).join('')+'</div></section>';}).join('');}
/* les deux joueurs, cote a cote */
function teDeux(a){var E=teE(a.ext),D=teE(a.dom),nn=teNN(a),R=[],v=function(t){var q=(t.su||{})[a.su];return q?q[0]+' sur '+(q[0]+q[1]):'–';},f=function(t){return (t.last5||[]).slice(0,5).map(function(x){return '<i class="te-f '+(x.win?'v':'d')+'">'+(x.win?'V':'D')+'</i>';}).join('')||'–';},r=function(j){return j==null?'–':(j<=1?'1 jour':(j>60?'plus de 2 mois':j+' jours'));},d=a.dt||[0,0];
R.push(['Classement mondial',E.rg?'n° '+E.rg:'–',D.rg?'n° '+D.rg:'–']);R.push(['Victoires depuis un an',(+E.v||0)+' sur '+(+E.gp||0),(+D.v||0)+' sur '+(+D.gp||0)]);R.push(['Victoires '+teS(a)[1],v(E),v(D)]);R.push(['5 derniers matchs',f(E),f(D)]);if(a.rp)R.push(['Dernier match il y a',r(a.rp[0]),r(a.rp[1])]);
var h='<table class="te-2"><tr><th></th><th>'+esc(nn[0])+'</th><th>'+esc(nn[1])+'</th></tr>'+R.map(function(z){return '<tr><td>'+z[0]+'</td><td>'+z[1]+'</td><td>'+z[2]+'</td></tr>';}).join('')+'</table>';
h+='<h3 class="te-h3">Leurs duels</h3>'+(a.dl&&a.dl.length?'<p>'+(d[0]===d[1]?'Égalité : '+d[0]+' à '+d[1]+'.':'<b>'+esc(nn[d[0]>d[1]?0:1])+'</b> mène '+Math.max(d[0],d[1])+' à '+Math.min(d[0],d[1])+'.')+'</p><ul class="te-du">'+a.dl.map(function(z){var t=TESU[z.su]||TESU.d;return '<li><b>'+esc(nn[z.w?0:1])+'</b> '+(z.s||[]).map(function(q){return z.w?q[0]+'-'+q[1]:q[1]+'-'+q[0];}).join(' ')+'<small>'+esc(fdate(z.d)+'/'+z.d.slice(2,4))+', '+t[1]+'</small></li>';}).join('')+'</ul><p class="mg">Les anciens duels changent peu la chance : le niveau d’aujourd’hui compte beaucoup plus.</p>':'<p>Jamais joué l’un contre l’autre.</p>');return h;}
var TERQ={tniv:['Meilleur niveau','Niveau plus faible'],tsur:['Plus à l’aise sur cette surface','Moins à l’aise sur cette surface'],trep:['Plus de repos ou de rythme','Moins de repos ou de rythme']};
TE.rqHtml=function(a){var R=a&&a.rq;if(!R)return '<p class="mg">Analyse indisponible pour ce match.</p>';var q=esc(teNN(a)[R.fav==='d'?1:0]),m=100-Math.round(R.p),F=(R.f||[]).filter(function(z){return TERQ[z[0]]&&Math.round(Math.abs(z[1]))>=1;});
return smBloc(smPts(m,'r')+'<p>Sur 10 matchs comme celui-ci, '+q+' en perd <b>environ '+Math.max(1,Math.round(m/10))+'</b>.</p>')+(F.length?'<h3 class="te-h3">Ce qui compte pour '+q+'</h3><ul class="mul">'+F.map(function(z){return '<li><div class="mli bas"><span class="mtx">'+TERQ[z[0]][z[1]>0?0:1]+'</span><b class="'+(z[1]>0?'mok':'mko')+'">'+(z[1]>0?'+':'&minus;')+Math.round(Math.abs(z[1]))+'&nbsp;pts</b></div></li>';}).join('')+'</ul><p class="mg">En partant de 50&nbsp;%, match équilibré.</p>':'');};
TE.vMatch=function(a,X){var h=vPli('eq'+a.id,'Les deux joueurs','Classement, surface, forme, duels',function(){return teDeux(a);});if(a.rq&&X.e!=='F')h+=vPli('rq'+a.id,'Le risque','Et si l’avantage ne suffisait pas ?',function(){return rqHtml(a);});
return h+'<div class="mdeux">'+[a.ext,a.dom].map(function(c,i){return '<button class="mbt" data-pid="'+esc(c)+'">Voir '+esc(teNN(a)[i])+'</button>';}).join('')+'</div>';};
/* la pepite du match */
TE.vPepM=function(a,j,n){var z=a.pep;if(!z)return [];var d=String(z.id)===String(a.dom),i=d?1:0,m=vLv(a,j),r=teJuge('eq:'+z.id,'v',m),V=pnMatch(a,n),l=pnOuv(V,vEtat(m))?teLeg(V,i,'v'):null;return [{id:'eq:'+z.id,n:vNom(z.id),eq:String(z.id),opp:String(d?a.ext:a.dom),dom:d,k:'v',v:z.q,w:['classement seul : '+z.v+' %'],r:r,plus:a.P?[['t1',a.P.t1[i]]]:[],c:l&&l.c,m:n+'|'+a.ext+'@'+a.dom,h:a.heure}];};
TE.xRai=function(w){w=String((Array.isArray(w)?w:[w]).filter(Boolean)[0]||'');var m=/n.en laisserait que (\d+)|classement seul : (\d+)/.exec(w);return m?'Son classement mondial seul lui laisserait '+(m[1]||m[2])+'&nbsp;%.':'';};
TE.rMatch=function(){loadPro();var k=(NV.x||{}).m,z=vTrouve(k);if(VMK!==k){VMK=k;VTOUT=0;}
if(!z){hierLoad();return '<p class="mvide">'+(HIER[LG]?'Ce match n’est plus affiché.':'Chargement du match…')+'</p>';}
var a=z.a,m=z.m,e=vEtat(m),X={m:m,e:e,j:z.j},t=teT(a),V=pnMatch(a,z.n),L=teLig(a),nn=teNN(a),G=vPepM(a,z.j,z.n),E=teE(a.ext),D=teE(a.dom);
var h=vPati(a,z.j,z.n,0,1)+'<p class="te-in"><b>'+esc(t.nom||'')+'</b>'+(teTour(a)?', '+esc(teTour(a).toLowerCase()):'')+'<br>'+[teS(a)[0],a.bo===5?'en 3 sets gagnants':'en 2 sets gagnants',a.ct?esc(a.ct):''].filter(Boolean).join(' · ')+(E.rg&&D.rg?'<br>n° '+E.rg+' mondial contre n° '+D.rg:'')+'</p>'+(e||!vFav(a)?'':smMatch(100-Math.round(+a.pd),Math.round(+a.pd),null,nn[0],nn[1]))+(a.pc&&!e?'<p class="mav">Un des deux joueurs a peu de matchs connus : le % est moins précis.</p>':'')+vButs(a,X);
if(a.P){h+='<h2>'+(e==='F'?'Les paris':'Les chances')+'</h2>'+(pnOuv(V,e)?'<p class="x-sub">Touche une cote pour l’ajouter à ton ticket.</p>':'')+'<div class="card te-pc">'+teParis(V,m,L.slice(0,3))+'</div>'+vPli('tepa'+a.id,'Plus de paris',(a.bo===5?'3-0':'2-0')+', set décisif, nombre de jeux',function(){return '<div class="te-pc">'+teParis(V,m,L.slice(3))+'</div>';});}
if(G.length)h+='<h2 class="x-gt">'+GEM+'La pépite du match</h2><div class="x-pl">'+G.map(function(o,i){return vOr(o,i,2,'data-pid="'+esc(o.id)+'"');}).join('')+'</div>';
return h+vMatch(a,X);};

/* ---------- le tableau : une ligne par joueur ---------- */
function teP(a,i){var P=a.P,c=i?a.dom:a.ext;return P?{id:c,nom:vNom(c),v:P.v[i],tu:P.tu[i],t1:P.t1[i],t0:P.t0[i]}:null;}
TE.tbMots=function(){return '<b>Gagne</b> : le match. <b>1er set</b> : le premier set. <b>Un set</b> : au moins un set, même en perdant.';};
TE.tbJoueurs=function(j){var R=[],g=j.g.filter(teBon),v=g.filter(function(a){return vEtat(vLv(a,j.k))!=='F';});(v.length?v:g).forEach(function(a){var m=vLv(a,j.k),e=vEtat(m),nn=teNN(a);[0,1].forEach(function(i){var p=teP(a,i),c=i?a.dom:a.ext;if(p)R.push({p:p,eq:c,e:e,c:m,a:a,at:'data-m="'+esc(j.n+'|'+a.ext+'@'+a.dom)+'"',s:'contre '+esc(nn[1-i])+', <span class="tb-n">'+(e==='L'?'<span class="mdi">en direct</span>':(e==='F'?'fini':esc(a.heure||'?')))+'</span>',g:a.pep&&String(a.pep.id)===String(c)});});});return R;};
TE.tbTri=function(L){if(!TETY.some(function(t){return t[0]===VTY;}))VTY='v';return L.sort(function(a,b){return b.p[VTY]-a.p[VTY]||b.p.v-a.p.v;});};
function teCase(z,t,i){var v=Math.round(z.p[t[0]]),r=z.e?teJuge('eq:'+z.eq,t[2],z.c):'';if(!r&&z.e==='L'){var q=tePct(z.c&&z.c.p,teI(z.a,z.eq),t[2]);if(q!=null)v=Math.round(q);}return '<td class="'+(i>2?'tb4 ':'')+(VTY===t[0]?'on':'')+'"><span class="tb-c '+(r==='g'?'ok':(r?'x':tbCoul(v)))+'"><b>'+(r==='g'?'&#10003;':(r==='p'?'&#10007;':(r?'&#8634;':v+'<small>%</small>')))+'</b></span></td>';}
TE.tbTab=function(L,plus){return '<div class="card tb-b"><table class="tb"><thead><tr><th class="tb-j" scope="col">Joueur</th>'+TETY.map(function(t,i){var s=t[0]===VTY;return '<th scope="col" class="'+(i>2?'tb4 ':'')+(s?'on':'')+'"'+(s?' aria-sort="descending"':'')+'><button data-ty="'+t[0]+'">'+t[1]+'</button></th>';}).join('')+'</tr></thead><tbody>'+
L.map(function(z){return '<tr '+z.at+'><td class="tb-j"><button '+z.at+' aria-label="'+esc(z.p.nom)+'">'+vTete2(z.eq,z.eq)+'<span><b'+(xLong(z.p.nom,9)?' class="lo'+(xLong(z.p.nom,11)?' tl':'')+'"':'')+'>'+xNom2(z.p.nom).replace('<br>',' <br>')+(z.g?' '+GEM:'')+'</b><small>'+z.s+'</small></span></button></td>'+TETY.map(function(t,i){return teCase(z,t,i);}).join('')+'</tr>';}).join('')+'</tbody></table>'+(plus||'')+'</div>';};
TE.tbProno=function(){tbTri([]);var j=tbJour(),R=j?tbTri(tbJoueurs(j)):[],n=R.length;if(!n)return (j?teSexe():'')+'<p class="mvide">'+(j&&TEG?'Pas de match '+(TEG==='m'?'d’hommes':'de femmes')+' ce jour-là.':'Pas de match prévu pour le moment. Les prochains tournois sont dans « Matchs ».')+'</p>';
return teSexe()+'<p class="x-sub">'+tbMots()+'</p>'+tbTab(R.slice(0,TBN),n>TBN?'<button class="mpl" data-tbn="1">Voir plus de joueurs</button>':'')+tbLeg().replace('un joueur pour voir le détail','un joueur pour voir son match');};
TE.tbEntree=function(){return TEO.tbEntree().replace(/<small>.*?<\/small>/,'<small>Victoire, 1er set : leurs chances</small>');};
TE.tbAttente=function(){return 'Pas de match prévu pour le moment.';};
TE.tbQuand=function(j){return vMaj(dlong(j.n));};

/* ---------- les pronos ---------- */
TE.prTete=function(x){return x.pid==='eq:N'?xAv([],PNTN,'#fff'):vTete2(x.eq,x.eq,x.pep?'pe':'');};
TE.prNom=function(x){return esc(x.n||vNom(x.eq));};
TE.prWho=function(x){return x.pid==='eq:N'?'<b>'+esc(x.n)+'</b>':'<b class="pl" data-pid="'+esc(teId(x.pid))+'">'+esc(x.n)+'</b>';};
TE.vQui=function(x){return esc(x.n||'?');};
TE.prMatch=function(x){return (x.pid==='eq:N'?'':'contre '+esc(vCourt(x.opp))+', ')+esc(x.h||'');};
TE.prVar=function(){return false;};
TE.prBu=function(x){return x.k==='v';};TE.prBuT=function(){return 'Le vainqueur';};
TE.prMl=function(k){return {v:'Gagne le match',t1:'Gagne au moins un set',t0:'Gagne sans perdre un set',tu:'Gagne le 1er set',td:'Il y a un set décisif',tn:'Pas de set décisif',g:'Plus de jeux que le nombre',h:'Moins de jeux que le nombre'}[k]||PRML[k];};
TE.vPari=function(x){return esc(PRML[x.k]||x.k||'');};
TE.prTb=function(P){return P.tbr?vTbr(P,['v','tu','t1','t0','td','g'].filter(function(k){return ((P.tb||{})[k]||[]).length;}),prMl):'';};
TE.smSec=function(k){return {surs:'Les plus grosses chances de passer. Petite cote, donc petit gain.',net:'Un match à sens unique : tous les sets pour le même joueur.',set:'Il suffit de gagner un seul set, même si le match est perdu.',s1:'Le pari est joué au bout d’un set.',jeux:'Un match long, ou un match court ?'}[k]||SMS[k];};
TE.vMotJ=function(){return ['Les 500 meilleurs, hommes et femmes','Une alerte quand un de tes joueurs joue','Victoire, sets, jeux : annoncé et arrivé'];};
TE.smPourquoi=function(x){var W=(x.why||[]).filter(Boolean);return W.length?'<h2>Pourquoi ce pari</h2><ul class="sm-w">'+W.map(function(w){var m=/^(Attention|Leurs duels|Il lui faut|On attend|Notre calcul)/.exec(w);return '<li class="'+(m?(m[1]==='Attention'?'dn':'eq'):'up')+'">'+esc(String(w).replace(/^[^\wÀ-ÿ«]+/,''))+'</li>';}).join('')+'</ul>':'';};
/* les pepites des pronos : le gagnant surprise */
TE.vPepH=function(){var h=TEO.vPepH();return h.replace('Elles arrivent avec les % des joueurs du prochain match.','Il en faut un outsider avec une vraie chance.').replace('Pas de pépite pour l’instant. Il en faut','Pas de pépite pour l’instant. Il faut');};

/* ---------- les joueurs ---------- */
/* le prochain match d'un joueur (ou celui en cours) */
function teNx(id){id=teId(id);var r=null;vJours().forEach(function(j){if(j.k==='h'||r&&r.ok)return;(j.g||[]).forEach(function(a){if(String(a.ext)!==id&&String(a.dom)!==id)return;var m=vLv(a,j.k),e=vEtat(m);if(!r||e!=='F'&&!r.ok)r={a:a,j:j.k,n:j.n,m:m,e:e,ok:e!=='F'};});});return r;}
TE.vJou=function(id){id=teId(id);if(id&&id!=='N')navTo('joueurs',{p:id});};
TE.chFind=function(D,id){if(!D)return null;return withLg('tennis',function(){var r=teNx(id);if(!r)return null;var d=String(r.a.dom)===teId(id),p=teP(r.a,d?1:0)||{id:teId(id),nom:vNom(id)};return {p:p,a:r.a,eq:teId(id),opp:String(d?r.a.ext:r.a.dom),dom:d,jour:r.j==='c'?'':r.n};});};
TE.chSoir=function(D,id){return withLg('tennis',function(){var r=teNx(id);if(!r)return '';var a=r.a,V=pnMatch(a,r.n),i=teI(a,id),o=pnOuv(V,r.e),L=teLig(a).slice(0,4);return '<h2>'+(r.e==='F'?'Son dernier match':(r.e==='L'?'Son match en cours':'Son prochain match'))+'</h2><ul class="mga">'+vMt(a,r.j,r.n,0)+'</ul>'+(a.P?'<h2>Ses chances</h2><div class="card te-pc te-1">'+L.map(function(z){return '<div><span>'+z[0]+'</span>'+(o?pnB(teLeg(V,i,z[2][1])):teNo(a,r.m,[i,z[2][1],'']))+'</div>';}).join('')+'</div>':'');});};
TE.vFiche=function(id,p,D,corps){var c=chSoir(D,id);if(TEFI!==id){TEFI=id;VFI=c?'c':'s';}if(VFI==='d')VFI='s';var e=document.getElementById('kpd');if(e)e.className='fi-'+VFI;
return typo(xTete(p.n,[p.rg?'n° '+p.rg+' mondial'+(p.g==='w'?' (WTA)':' (ATP)'):(p.g==='w'?'Circuit féminin':'Circuit masculin'),esc(p.pays||'')].filter(Boolean).join('<br>'),p.ph?[p.ph]:[],p.logo||xSig(String(p.cp||p.n).slice(0,3).toUpperCase()),p.co||'#33414f')+'<div class="mfa">'+faT(id,p)+'</div>'+vSeg('fi',VFI,[['c','Son match'],['s','Sa saison']])+'<div class="fs fs-c">'+(c||'<p class="mvide">Pas de match prévu pour le moment.</p>')+'</div><div class="fs fs-s">'+corps+'</div>');};
function teBi(q){return q&&q[0]+q[1]?q[0]+' victoire'+(q[0]>1?'s':'')+' sur '+(q[0]+q[1]):'';}
TE.kRenderPlayer=function(p){var b=p.b12||{},n=b.n||[0,0],h='<h2>Depuis un an</h2>',t=n[0]+n[1],R=[];
h+=t?'<div class="card te-an"><b>'+Math.round(100*n[0]/t)+'<small>&nbsp;%</small></b><span>de victoires : '+n[0]+' sur '+t+' matchs</span></div><ul class="te-su">'+['d','t','g'].filter(function(k){return b[k]&&b[k][0]+b[k][1];}).map(function(k){var q=b[k],v=Math.round(100*q[0]/(q[0]+q[1]));return '<li><span>'+TESU[k][0]+'</span><i><u class="te-'+k+'" style="width:'+v+'%"></u></i><b>'+q[0]+' sur '+(q[0]+q[1])+'</b></li>';}).join('')+'</ul>':'<p class="mg">Pas de match connu depuis un an.</p>';
if((p.der||[]).length)h+='<h2>Derniers matchs</h2><ul class="te-de">'+p.der.map(function(x){return '<li><i class="te-f '+(x.w?'v':'d')+'">'+(x.w?'V':'D')+'</i><span><b'+(x.o?' class="pl" data-pid="'+esc(x.o)+'"':'')+'>'+esc(x.n)+'</b><small>'+esc(x.to)+', '+(TESU[x.su]||TESU.d)[1]+'<br>'+esc(vMaj(dlabel(x.d)))+(x.st==='R'?', abandon':(x.st==='W'?', forfait':''))+'</small></span><em>'+teSets(x)+'</em></li>';}).join('')+'</ul>';
if(p.pts)R.push(['Points au classement',mil(p.pts)]);if(p.age)R.push(['Âge',esc(p.age)+' ans']);if(p.cm)R.push(['Taille',(p.cm/100).toFixed(2).replace('.',',')+' m']);if(p.main)R.push(['Main',esc(p.main)]);if(p.ville)R.push(['Lieu de naissance',esc(p.ville)]);if(p.pro)R.push(['Pro depuis',esc(p.pro)]);
if(R.length)h+='<h2>Son profil</h2><ul class="mul">'+R.map(function(r){return vRow(r[0],r[1]);}).join('')+'</ul>';
return h+(p.cr?'<p class="mg te-cr">Photo : '+esc(p.cr.a||p.cr[1]||'')+', Wikimedia Commons. <a href="/tennis/photos">Auteurs et licences</a></p>':'');};
TE.kEquipesHtml=function(){return kSelTeam?'<div id="kpd"></div>':kJoueursHtml();};
TE.wireKEq=function(){if(kSelTeam)loadKPlayer(teId(kSelTeam),0);else wireKPl();};
TE.kJoueursHtml=function(){return kSelPl?'<div id="kpd"></div>':'<h1>Les joueurs</h1><p class="x-sub">Les 500 meilleurs du monde, chez les hommes et chez les femmes.</p><div class="search" style="margin-bottom:12px"><input id="kpq" placeholder="Nom d’un joueur (ex : Sinner)" value="'+esc(kPlQ)+'" autocomplete="off"></div>'+teSexe()+'<div id="kplist"></div>';};
TE.kprow=function(p){return '<li><button class="mli" data-kp="'+esc(p.id)+'">'+xAv(p.ph?[p.ph]:[],teDr(p.cp)||xSig('?'),p.ph?'#d5dee5':'')+'<span class="mtx"><b>'+esc(p.n)+'</b><small>'+esc(TEPA[p.cp]||'')+(p._x?', <span class="mok">'+p._x+'</span>':'')+'</small></span><span class="te-rg"><small>n°</small>'+esc(p.r)+'</span></button></li>';};
TE.kDrawPl=function(){var pl=document.getElementById('kplist');if(!pl)return;if(!kPI){pl.innerHTML='<div class="status ld">Chargement des joueurs…</div>';return;}var q=nrmK(kPlQ.trim()),L=kPI.filter(function(p){return !TEG||p.g===TEG;}),J={},n;
withK(function(){vJours().forEach(function(j){if(j.k==='h')return;(j.g||[]).forEach(function(a){if(vEtat(vLv(a,j.k))==='F')return;[a.ext,a.dom].forEach(function(c){if(!J[c])J[c]=j.k==='c'?'joue aujourd’hui':'joue '+j.t;});});});});
if(q.length>=2)L=kPI.filter(function(p){return nrmK(p.n).indexOf(q)>=0;});L=L.slice().sort(function(a,b){return a.r-b.r||(a.g<b.g?-1:1);});n=L.length;
pl.innerHTML=n?'<ul class="mul">'+L.slice(0,TENB.p).map(function(p){p._x=J[p.id]||'';return kprow(p);}).join('')+'</ul>'+(n>TENB.p?'<button class="mpl" data-ten="p">Voir la suite</button>':''):'<p class="mvide">Aucun joueur du top 500 ne correspond.</p>';kWireRows(pl);};

/* ---------- le classement mondial ---------- */
function teLit(){if(TECR||TECL&&Date.now()-TECT<3600000)return;TECR=1;jget('tennis/classement.json?t='+Date.now(),60000).then(function(d){TECR=0;TECT=Date.now();if(d&&(d.m||d.w))TECL=d;if(NV.v==='class')prRe();},function(){TECR=0;setTimeout(function(){if(NV.v==='class'&&LG==='tennis')prRe();},8000);});}
TE.kClassHtml=function(){teLit();var g=TEG==='w'?'w':'m',h='<h1>Classement mondial</h1>'+vSeg('teg',g,[['m','Hommes'],['w','Femmes']],' mty'),L=TECL&&TECL[g]||[],d=TECL&&TECL.d,n;if(d&&typeof d==='object')d=d[g];if(!L.length)return h+'<p class="mvide">'+(TECL?'Classement indisponible pour le moment.':'Chargement du classement…')+'</p>';n=L.length;
return h+'<p class="x-sub">Classement '+(g==='m'?'ATP':'WTA')+' officiel'+(d?' du '+esc(dlong(d)):'')+'. Mis à jour chaque semaine.</p><table class="stand nb-cl te-cl"><tr><th>#</th><th class="t">Joueur</th><th>Points</th></tr>'+L.slice(0,TENB.c).map(function(z){var i='<img class="mini" src="'+esc(teDr(z[2]))+'" alt="'+esc(TEPA[z[2]]||'')+'" loading="lazy">';return '<tr><td>'+z[0]+'</td><td class="t">'+(z[4]?'<button data-pid="'+esc(z[4])+'">'+i+'<span>'+esc(z[1])+'</span></button>':'<span class="te-x">'+i+'<span>'+esc(z[1])+'</span></span>')+'</td><td><b>'+mil(z[3])+'</b></td></tr>';}).join('')+'</table>'+(n>TENB.c?'<button class="mpl" data-ten="c">Voir la suite</button>':'');};

/* ---------- « Les % sont-ils justes ? » ---------- */
TE.rFiab=function(){loadFj('tennis');return '<h1>Les % sont-ils justes ?</h1><p class="x-sub">Le site garde chaque prono avant le match, puis vérifie ce qui s’est vraiment passé.</p>'+pvHtml()+fiabHtml();};
var TEPN={v:'Gagne le match',tu:'Gagne le 1er set',t1:'Gagne un set',t0:'Sans perdre un set',td:'Set décisif',g:'Nombre de jeux'};
TE.pvIn=function(){var P=PV,V;if(!P||!P.k||!P.vic)return '<div class="fi-t">&#9989; La preuve : des anciens matchs rejoués</div><div class="small">chargement&hellip;</div>';V=P.vic;var T=V.taux||[],F=function(v){return fjN(v);},K=['v','tu','t1','t0','td','g'].filter(function(k){return P.k[k];}),S_=P.su||{},p=P.pep||{},np=0,sp=0,rp=0;['m','w'].forEach(function(g){var z=p[g];if(z&&z[0]){np+=z[0];sp+=z[0]*z[2];rp+=z[0]*z[3];}});if(!P.k[TEPV])TEPV='v';
return '<div class="fi-t">&#9989; La preuve : '+mil(P.nm)+' matchs rejoués</div><div class="small">Le site a étudié <b>'+mil(P.nj||P.nm)+' matchs</b> de tennis. Pour vérifier ses %, il a <b>rejoué '+mil(P.nm)+' matchs de 2025 et 2026</b> avec des réglages appris seulement sur les années d’avant, <b>sans connaître les résultats</b>.</div>'+
(T.length?'<div class="te-pv"><div><b>'+F(T[1])+'&nbsp;%</b><span>de bons vainqueurs avec le site</span></div><div><b>'+F(T[0])+'&nbsp;%</b><span>en suivant seulement le classement mondial</span></div></div>':'')+
'<div class="fj-tabs pv-tabs te-tb">'+K.map(function(k){return '<button data-tepv="'+k+'" class="'+(TEPV===k?'on':'')+'" aria-pressed="'+(TEPV===k)+'">'+TEPN[k]+'</button>';}).join('')+'</div>'+tePvT(P.k[TEPV])+
'<details class="fj-more"><summary>Autres vérifications</summary>'+['d','t','g'].filter(function(k){return S_[k];}).map(function(k){return '<div class="fi-r"><span>Bon vainqueur '+TESU[k][1]+'</span><span class="fi-v ok">'+F(S_[k][1])+' %</span><span class="tm">'+mil(S_[k][0])+' matchs</span></div>';}).join('')+(P.fo||[]).map(function(z){return '<div class="fi-r"><span>Quand le site donne '+(z[1]>100?'plus de '+z[0]:z[0]+' à '+z[1])+' %</span><span class="fi-v ok">'+F(z[3])+' %</span><span class="tm">'+mil(z[2])+' matchs</span></div>';}).join('')+(np?'<div class="fi-r"><span>&#128142; Pépites qui sont passées</span><span class="fi-v ok">'+F((rp/np).toFixed(1))+' %</span><span class="tm">annoncé : '+F((sp/np).toFixed(1))+' %, '+mil(np)+' cas</span></div>':'')+'</details><div class="small">Après chaque match, le site met à jour le niveau des deux joueurs.</div>';};
function tePvT(z){return '<table class="vtb"><tr><th>Annoncé</th><th>Arrivé</th><th>Cas</th></tr>'+((z||{}).tr||[]).map(function(r){var d=r[4]-r[3];return '<tr><td>'+prP(r[3])+'&nbsp;%</td><td'+(d>=3?' class="up"':(d<=-3?' class="dn"':''))+'><b>'+prP(r[4])+'&nbsp;%</b></td><td>'+mil(r[2])+'</td></tr>';}).join('')+'</table>';}

/* ---------- Mon ticket ---------- */
TE.pnE=function(V){return [teLeg(V,0,'v'),teLeg(V,1,'v')].filter(Boolean);};
TE.pnE2=function(V){return [].concat.apply([],teLig(V.o).slice(1).map(function(z){return [teLeg(V,z[2][0],z[2][1]),teLeg(V,z[3][0],z[3][1])];})).filter(Boolean);};
TE.pnRe=function(){return null;};
TE.pnFiche=function(){return '';};
TE.pnCarte=function(V,on){var a=V.o,E=pnE(V),nn=teNN(a);return '<li class="pn-ma te-'+(a.su||'d')+(on?' on':'')+'"><button class="pn-h" data-pnm="'+esc(V.m)+'" aria-expanded="'+on+'">'+vTete2(V.A,V.A)+'<span class="pn-eq"><b>'+esc(nn[0])+'</b><b>'+esc(nn[1])+'</b></span>'+vTete2(V.B,V.B)+'<span class="pn-hr">'+esc(V.h||'')+'</span><i class="pn-ch"></i></button>'+(on?'<div class="te-pc">'+teParis(V,null,teLig(a))+'</div>':(E.length?'<div class="pn-w">'+E.map(function(x,i){return pnB(x,esc(nn[i]));}).join('')+'</div>':'')+'<button class="pn-pl" data-pnm="'+esc(V.m)+'">Voir tous les paris</button>')+'</li>';};
/* les matchs de Mon ticket : par tournoi, les plus connus d'abord */
TE.pnCartes=function(G){var L=G.filter(function(V){return teBon(V.o);}),P={},n=0,h=teSexe();L.forEach(function(V){P[V.id]=V;});if(!L.length)return h+'<p class="mvide">Pas de match '+(TEG==='m'?'d’hommes':'de femmes')+' ce jour-là.</p>';
teGr(L.map(function(V){return V.o;}),'c').forEach(function(z){if(n>=TENB.t)return;var A=z[1].slice(0,TENB.t-n);n+=A.length;h+=teTh(z[0],z[1],TEG)+'<ul class="pn-ms">'+A.map(function(a){var V=P[a.id];return pnCarte(V,V.m===PNM);}).join('')+'</ul>';});return h+(L.length>n?'<button class="mpl" data-ten="t">Voir la suite ('+(L.length-n)+' matchs)</button>':'');};

/* ---------- les boutons ---------- */
document.addEventListener('click',function(e){var t=e.target,b,k;if(!t||!t.closest)return;
if((b=t.closest('[data-teg]'))){k=b.getAttribute('data-teg');TEG=k==='t'?'':k;TENB={c:50,p:30,t:12};TBN=10;try{localStorage.setItem('teg',TEG);}catch(x){}if(NV.v==='joueurs'||NV.v==='equipes'){[].forEach.call(b.parentNode.children,function(q){var o=q===b;q.classList.toggle('on',o);q.setAttribute('aria-pressed',o);});kDrawPl();}else prRe();return;}
if((b=t.closest('[data-tev]'))){TEV[b.getAttribute('data-tev')]=1;prRe();return;}
if((b=t.closest('[data-ten]'))){k=b.getAttribute('data-ten');TENB[k]+=k==='t'?20:(k==='p'?40:100);if(k==='p')kDrawPl();else prRe();return;}
if((b=t.closest('[data-tepv]'))){TEPV=b.getAttribute('data-tepv');prRe();return;}});
/* une balle qui rebondit, au changement de page */
var TEBA='<circle cx="50" cy="50" r="46" fill="#d3e534"/><path d="M15 21c25 15 25 43 0 58M85 21c-25 15-25 43 0 58" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/>';
TE.xBa=function(){return '<svg viewBox="0 0 100 100" aria-hidden="true">'+TEBA+'</svg>';};
TE.xEngin=function(){return '<svg class="nb-eng" viewBox="0 0 250 150"><ellipse cx="125" cy="141" rx="46" ry="6" fill="#0f1b2d33"/><g class="nb-bon"><g transform="translate(75 30)">'+TEBA+'</g></g></svg>';};
'''

FIN = r'''
(function(){var L={v:['Gagne le match','gagne le match','de gagner le match','a gagné'],tu:['Gagne le 1er set','gagne le 1er set','de gagner le 1er set','a gagné le 1er set'],t1:['Gagne au moins un set','gagne au moins un set','de gagner au moins un set','a gagné un set'],t0:['Gagne sans perdre un set','gagne sans perdre un set','de gagner sans perdre un set','sans perdre un set'],td:['Il y a un set décisif','il y a un set décisif','','set décisif'],tn:['Pas de set décisif','pas de set décisif','','pas de set décisif']},k,i;
for(k in L){if(k!=='v'){PRML[k]=L[k][0];TKV[k]=L[k][1];}if(L[k][2])VKP[k]=L[k][2];VKF[k]=L[k][3];}
for(i=6;i<=75;i++){k=i+',5 jeux';PRML['g'+i+'.5']='Plus de '+k;TKV['g'+i+'.5']='plus de '+k;PRML['h'+i+'.5']='Moins de '+k;TKV['h'+i+'.5']='moins de '+k;}})();
tePose();
'''

CSS = r'''
/* ---------- le tennis : la balle jaune, le court et ses lignes ---------- */
.tennis{--bg:#e6edc6;--gl:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='480' height='480'%3E%3Cg fill='none' stroke='%23fff' stroke-width='5' stroke-opacity='.62'%3E%3Cpath d='M60 0v480M420 0v480M60 90h360M60 390h360M240 90v300'/%3E%3C/g%3E%3C/svg%3E");--gls:480px 480px;--muted:#3f4b45;--dim:#4a574f}
.tennis .foot,.tennis .foot a,.tennis .foot~*{color:#1f2d28}
.tennis .x-pt{border-radius:14px}.tennis .x-pt .a{clip-path:polygon(0 0,var(--x) 0,var(--x) 100%,0 100%)}.tennis .x-pt .z{clip-path:polygon(var(--y) 0,100% 0,100% 100%,var(--y) 100%)}.tennis .x-pt .r{background:#fff}.tennis .xg .x-pt{border-radius:16px}
.tennis .x-vi,.tennis .xg .x-vi{clip-path:inset(-60px 0 0 0 round 0 0 14px 14px)}
/* les lignes : le bord du court, les carres de service */
.tennis .x-pt::after{background:linear-gradient(#fff,#fff) 0 8px/100% 2px no-repeat,linear-gradient(#fff,#fff) 0 calc(100% - 8px)/100% 2px no-repeat,linear-gradient(#fff,#fff) 27% 50%/2px calc(100% - 16px) no-repeat,linear-gradient(#fff,#fff) 73% 50%/2px calc(100% - 16px) no-repeat,linear-gradient(#fff,#fff) 50% 50%/46% 2px no-repeat;opacity:.5}
.tennis .x-pk{background:radial-gradient(circle at 36% 26%,#f2fa8e,#d3e534 48%,#a5b81a);color:#12171c;text-shadow:none;box-shadow:0 5px 8px #0006,inset 0 0 0 2px #12171c}
.tennis .af-v{background:radial-gradient(circle at 36% 26%,#f2fa8e,#d3e534 48%,#a5b81a);color:#12171c}
.te-z{display:inline-block;margin:0 3px;font-weight:800;font-variant-numeric:tabular-nums}
.te-th{position:relative;margin:26px 0 10px;padding:4px 0 4px 16px}.te-th::before{content:"";position:absolute;left:0;top:4px;bottom:4px;width:7px;border-radius:4px;background:#2f74b5}.te-th.te-t::before,.te-c.te-t,.te-su u.te-t{background:#cf6a3c}.te-th.te-g::before,.te-c.te-g,.te-su u.te-g{background:#4f9f49}.te-th b{display:block;font:900 27px/1.05 var(--ft)}.te-th small{display:block;margin-top:3px;font-size:16px;line-height:1.35;color:var(--fg2)}
.te-c{flex:none;width:14px;align-self:stretch;min-height:44px;border-radius:7px;background:#2f74b5}.te-to .te-dt{flex:none;text-align:right}.te-dt small{display:block;font-size:16px;color:var(--muted)}.te-dt b{font:900 22px/1.1 var(--ft)}
.te-in{margin:12px 2px 14px;font-size:17px;line-height:1.45}.te-in b{font-weight:800}
.te-pc{padding:6px 14px 14px}.mpli .te-pc{padding:0}.te-pa{padding-top:10px}.te-pa h3{margin:6px 0 0;font:800 21px/1.15 var(--ft)}.te-pa p{margin:2px 0 0;font-size:16px;color:var(--muted)}.te-pa .pn-w{margin-top:8px}
.pn-c.te-no{cursor:default;box-shadow:none;background:var(--panel2);color:var(--fg)}.pn-c.te-no.g{background:#d8f0e0;color:#0a5c34}.pn-c.te-no.p{color:var(--muted)}
.te-1>div{display:grid;grid-template-columns:minmax(0,1fr) 116px;align-items:center;gap:12px;padding:8px 0;border-top:1px solid var(--line)}.te-1>div:first-child{border-top:0}.te-1 span:first-child{font-size:18px;font-weight:700;line-height:1.25}
.te-q td:nth-child(n+2){min-width:26px}.te-gs{color:var(--ok)}@media (max-width:359px){.te-q td:nth-child(n+2),.te-q th:nth-child(n+2){min-width:20px;padding-left:1px;padding-right:1px}.te-q td:first-child{gap:6px}.te-q .mlo,.te-q td:first-child>span{flex:none}}
.te-2{width:100%;border-collapse:collapse;font-size:17px}.te-2 th{padding:6px 4px 8px;font:800 19px/1.1 var(--ft);text-align:center;overflow-wrap:anywhere}.te-2 td{padding:10px 4px;border-top:1px solid var(--line);text-align:center;font-weight:700;width:30%}.te-2 td:first-child{width:40%;text-align:left;font-weight:400;color:var(--fg2)}
.te-h3{margin:20px 0 6px;font:800 21px/1.15 var(--ft)}.te-f{display:inline-flex;align-items:center;justify-content:center;width:21px;height:21px;margin:1px;border-radius:6px;font:800 16px/1 var(--f,inherit);font-style:normal;background:#d8f0e0;color:#0a5c34}.te-f.d{background:#f6d9d3;color:#8e2413}
.te-du{margin:6px 0 10px;padding:0;list-style:none}.te-du li{padding:8px 0;border-top:1px solid var(--line);font-size:17px;font-variant-numeric:tabular-nums}.te-du li:first-child{border-top:0}.te-du small{display:block;font-size:16px;color:var(--muted)}
.te-an{display:flex;align-items:center;gap:16px;padding:14px 16px}.te-an>b{font:900 46px/1 var(--ft)}.te-an>b small{font-size:.55em}.te-an span{font-size:17px;line-height:1.35}
.te-su{margin:14px 0;padding:0;list-style:none}.te-su li{display:grid;grid-template-columns:104px minmax(0,1fr) auto;align-items:center;gap:10px;padding:7px 0;font-size:17px}.te-su i{height:14px;border-radius:7px;background:#0f1b2d1f;overflow:hidden}.te-su u{display:block;height:100%;border-radius:7px;background:#2f74b5}
.te-de{margin:8px 0;padding:0 14px;border-radius:16px;background:var(--panel);list-style:none}.te-de li{display:grid;grid-template-columns:26px minmax(0,1fr) auto;align-items:center;gap:10px;padding:11px 0;border-top:1px solid var(--line)}.te-de li:first-child{border-top:0}.te-de b{font-size:17px}.te-de small{display:block;font-size:16px;line-height:1.35;color:var(--muted)}.te-de .te-z{margin:0 0 0 6px;font-weight:700}.te-de em{max-width:92px;font-style:normal;font-size:17px;font-weight:700;text-align:right;font-variant-numeric:tabular-nums}
.te-rg{flex:none;min-width:54px;text-align:right;font:900 26px/1 var(--ft)}.te-rg small{margin-right:2px;font-size:16px;font-weight:600}
.te-cl.stand{margin-top:12px;font-size:16px}.te-cl .t button,.te-cl .te-x{display:flex;align-items:center;gap:9px}.te-cl img{width:28px;height:28px;object-fit:contain}
.te-pv{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:16px 0}.te-pv div{padding:12px;border-radius:14px;background:var(--panel2)}.te-pv div:first-child{background:#d8f0e0;color:#0a4a2b}.te-pv b{display:block;font:900 34px/1 var(--ft)}.te-pv span{display:block;margin-top:5px;font-size:16px;line-height:1.3}.te-tb{flex-wrap:wrap}
/* la photo d'un joueur, son drapeau en petit */
.x-ec.te-ph{overflow:visible}.te-fl{position:absolute;right:-6px;bottom:-3px;width:26px;height:26px;padding:2px;border-radius:50%;background:#fff;object-fit:contain}
@media (max-width:389px){.te-th b{font-size:24px}.te-su li{grid-template-columns:92px minmax(0,1fr) auto}.te-1>div{grid-template-columns:minmax(0,1fr) 104px}.te-2{font-size:16px}.te-f{width:19px;height:19px;font-size:15px}.te-de em{max-width:80px;font-size:16px}}
'''

JS = JS.replace("__PAYS__", json.dumps({k: _t.pays(k) for k in _t.PAYS}, ensure_ascii=False, separators=(",", ":"))).replace("__TOURS__", json.dumps(list(__import__("tennis_memoire").TOURS), ensure_ascii=False))
