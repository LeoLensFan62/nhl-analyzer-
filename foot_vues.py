# -*- coding: utf-8 -*-
# ================== LES PAGES DU SITE FOOT ==================
# Memes pages que le hockey (vues.py) : Matchs, Pronos, Bilan, Plus. Ici, seulement ce qui change au foot :
# le terrain avec le match nul, les ballons, les types de paris, les competitions.
try: from cartes import GAZON
except Exception: GAZON = "none"
JS = r'''
/* ===== FOOT : ce qui change par rapport aux pages du hockey ===== */
VT['class']='Classement';VKP.p='de marquer ou de faire une passe';VKP.d=VKP.p;VKP['2']='de marquer 2 buts';VKP.e='de marquer et de faire une passe';VKF.p='but ou passe';VKF.d='but ou passe';
VTYPH=[['but','But','b'],['passe','Passe','a'],['dec','Décisif','d'],['dbl','Doublé','2']];VTY='but';
VDEF={l1:['#12325a','#c4122e'],liga:['#c8102e','#17181b'],pl:['#4a1c6b','#e0357a'],bl:['#c8141f','#17181b'],sa:['#0b4a9e','#17181b'],ucl:['#0b1f63','#2b62d9'],uel:['#d96a00','#17181b'],uecl:['#0b7a3b','#17181b'],cdf:['#12325a','#c4122e']};
/* les photos connues du serveur, et la page Wikipedia de la photo */
var PHO={},PHP={},PHC={},DJ={};
function phAdd(m){for(var k in m||{})if(m[k]||PHO[k]===undefined)PHO[k]=m[k];}
// les photos manquantes d'une liste : une seule demande pour toute la liste, jamais redemandee
var PHD={};
function phDem(ids){var L=(ids||[]).filter(function(i){return i&&/^\d+$/.test(i)&&PHO[i]===undefined&&!PHD[i];}).slice(0,60);if(!L.length)return;L.forEach(function(i){PHD[i]=1;});
jget('photos.json?ids='+L.join(',')).then(function(d){if(!d||!d.ph)return;phAdd(d.ph);if(L.some(function(i){return d.ph[i];})){prRe();sxRefresh();}}).catch(function(){});}
phAdd(S.ph);
function withLg(lg,fn){var o=LG;LG=lg||LG;try{return fn();}finally{LG=o;}}
function setLg(lg){LG=LGN[lg]&&!LGN[lg].fd?lg:'l1';try{localStorage.setItem('ftlg',LG);}catch(e){}}
function fNom(l){return {liga:'Liga',uecl:'Conférence',ucl:'Ligue des champions'}[l]||lgNom(l);}
function ligNom(){return fNom(LG);}
function vLgn(l){return {ucl:'LDC',uel:'Europa',cdf:'Coupe',bl:'Bundes liga'}[l]||fNom(l);}
function vNom(t){return tnom(t);}
function vCourt(t){return tn(t);}
function vVille(t){return tn(t);}
function vCo(t){var c=doux(coul(t));return (!T_(t).logo||LG==='cdf')&&/^#?(000000|000)$/.test(c)?'#475569':c;}
function vLo(t){var l=T_(t).logo,k=fonce(vCo(t),clair(vCo(t))?.4:.9);if(l&&!SIGL[l])SIGL[l]=[tab(t),k];return l||xSig(tab(t),k);}
function vPho(id){return PHO[id]||'';}
/* la meme photo de Wikipedia, plus grande (330 ou 500 de large) ; si elle n'existe pas, celle deja connue */
function fGr(u,n){if(!u)return [];var g=String(u).replace(/\/\d+px-(?=[^\/]+$)/,'/'+n+'px-');return g===u?[u]:[g,u];}
function vPhg(id){return fGr(vPho(id),330);}
/* joueur ou equipe d'une autre competition : la page le sait (l), la ligue choisie ne change pas */
function vCle(k,v,b){var o={},l=b&&(b.getAttribute(k==='t'?'data-tlg':'data-plg')||(b.closest('[data-lgc]')||b).getAttribute('data-lgc'))||(NV.x&&NV.x.l);o[k]=String(v);if(l&&l!==LG&&LGN[l]&&!LGN[l].fd)o.l=l;return o;}
function vDir(){return !!(LV&&(LV.m||[]).some(function(c){return c.st==='in'&&c.lg===LG;}));}
function vTeinte(){var o=(S.cj||{})[LG],q=VDEF[LG]||VDEF.l1,c1=q[0],c2=q[1];if(o){c1=vCo(o.eq);c2=clair(c1)?fonce(c1,.3):fonce(c1,.45);if(c1==='#eceff3')c2='#17305a';}teinte(c1,c2,'',!!o&&NV.v==='matchs');}
function vClT(){return lgCn(LG)?'Tableau de la coupe':'Classement';}
function vLigues(){var b=function(l){return '<button data-lgv="'+l.id+'" class="'+(l.id===LG?'on':'')+'" aria-pressed="'+(l.id===LG)+'">'+esc(fNom(l.id))+'</button>';},C=LGS.filter(function(l){return !l.eu&&!l.cn;}),E=LGS.filter(function(l){return l.eu||l.cn;});
feu(vHd('Choisir une ligue')+'<h2>Championnats</h2><div class="mlgs">'+C.map(b).join('')+'</div><h2>Coupes</h2><div class="mlgs">'+E.map(b).join('')+'</div>'+(S.hk?'<h2>Hockey</h2><div class="mlgs">'+[['nhl','NHL'],['khl','KHL'],['liiga','Liiga']].map(function(z){return '<a href="'+esc(S.hk)+'" data-lgh="'+z[0]+'">'+z[1]+'</a>';}).join('')+'</div><h2>Basket</h2><div class="mlgs"><a href="'+esc(S.hk)+'" data-lgh="nba">NBA</a></div>':''),'Choisir une ligue');}
function navDraw(y,k){VAN=k||'anim';var s=NV,x=s.x||{};if(s.lg!==LG||!navDraw.ok){navDraw.ok=1;setLg(s.lg);}vue=s.v;selTeam=s.v==='equipes'?(x.t||null):null;selPl=s.v==='joueurs'?(x.p||null):null;render(true);try{window.scrollTo(0,y||0);}catch(e){}}
/* appele par les alertes, les favoris et les liens de la page */
function navGo(lg,v,k,x,d){v=v==='classement'?'class':(v==='accueil'||v==='avenir'||v==='live'?'matchs':v);var o={};if(!LGN[lg]||LGN[lg].fd)lg=LG;if(lg!==LG)o.l=lg;
if(v==='joueurs'&&k==='p'){o.p=String(x);navTo(v,o);return;}if(v==='equipes'&&k==='t'){o.t=String(x);navTo(v,o);return;}
if(v==='matchs'&&k==='m'){navTo('match',{m:lg+'|'+x+'|'+(d||'')});return;}if(v==='fiab'&&k==='f'&&'bap2'.indexOf(x)>=0)FJT=x;navTo(VT[v]?v:'matchs',null,lg);}

/* ---------- les jours : le dernier joue, le prochain, puis la suite ---------- */
function loadJour(lg,d){var k='j'+lg+d,o=DJ[lg]=DJ[lg]||{};if(ldg[k]||(o[d]&&Date.now()-o[d].t<600000))return;ldg[k]=1;
jget('data.json?lg='+lg+'&d='+d+'&t='+Date.now(),30000).then(function(x){ldg[k]=0;if(!x||!x.ok||x.d!==d){o[d]=o[d]||{t:Date.now()-570000,ko:1};prRe();return;}eqAdd(x.eq);phAdd(x.ph);o[d]={t:Date.now(),m:x.m,p:x.prev};prRe();}).catch(function(){ldg[k]=0;o[d]=o[d]||{t:Date.now()-570000,ko:1};prRe();});}
function fEt(c){return c&&(c.st==='in'?'L':(c.st==='post'?'F':(c.st==='rep'?'R':'')));}
/* le direct (toutes les 2 secondes) par-dessus la carte du match */
function fLv(c){if(!c||c.st==='post')return c;var r=c;((LV&&LV.m)||[]).forEach(function(l){if(String(l.id)===String(c.id))r=vCopie(c,l);});return r;}
function fJl(d){var t=today();return d===t?'Aujourd’hui':(d===dplus(t,1)?'Demain':(d===dplus(t,-1)?'Hier':vMaj(vJr(d))));}
function fX(){var X=D[LG];if(X)return X;var L=(ACC.m||[]).filter(function(c){return c.lg===LG;}).sort(function(a,b){return String(a.u).localeCompare(String(b.u));});return L.length?{d:L[0].d,m:L.filter(function(c){return c.d===L[0].d;}),tmp:1}:null;}
function vJours(){var X=fX(),J=DJ[LG]||{},k=VJ[LG],L=[];if(!X)return L;var p=X.prev,av=k&&k<(p||X.d)?k:'';
if(av)L.push({k:av,n:av,g:(J[av]||{}).m||null,p:(J[av]||{}).p,ko:(J[av]||{}).ko});
if(p)L.push({k:p,n:p,g:(J[p]||{}).m||null,p:(J[p]||{}).p,ko:(J[p]||{}).ko});L.push({k:X.d,n:X.d,g:X.m,p:av||p?'':X.prev});
(AV[LG]||[]).forEach(function(d){if(d.d>X.d&&(d.m||[]).length)L.push({k:d.d,n:d.d,g:d.m});});return L;}
function vJour(L){var r=null,t=today();L.forEach(function(j){if(j.k===VJ[LG])r=j;});if(!r)L.forEach(function(j){if(!r&&j.n>=t&&j.g&&j.g.length)r=j;});return r||L.filter(function(j){return j.g;}).pop()||L[0];}
/* tous les matchs connus de cette competition, les prochains d'abord */
function fTous(lg){var o=[],vu={},add=function(L){(L||[]).forEach(function(c){if(c.lg===lg&&!vu[c.id]){vu[c.id]=1;o.push(c);}});};if(D[lg])add(D[lg].m);(AV[lg]||[]).forEach(function(d){add(d.m);});add(ACC.m);for(var k in DJ[lg]||{})add(DJ[lg][k].m);
return o.sort(function(a,b){var p=a.st==='post',q=b.st==='post';return p!==q?(p?1:-1):(p?-1:1)*String(a.u).localeCompare(String(b.u));});}
/* un joueur dans un match : lui, son equipe, l'adversaire */
function fDans(c,id,M){var r=null;[['h','a'],['a','h']].forEach(function(z){var L=(M&&M['j'+z[0]]||[]).concat(c['j'+z[0]]||[]);L.forEach(function(p){if(!r&&String(p.id)===String(id))r={p:p,c:c,eq:c[z[0]],opp:c[z[1]],dom:z[0]==='h'};});});return r;}
function fCompte(c){var C={};(c&&c.ev||[]).forEach(function(e){if(e.k!=='but'&&e.k!=='pen')return;[[e.p,0],[e.ap,1]].forEach(function(z){if(!z[0])return;var o=C[z[0]]||(C[z[0]]=[0,0]);o[z[1]]++;});});return function(id){return C[id]||[0,0];};}
function vOk(t,c){return t==='but'?c[0]>0:(t==='passe'?c[1]>0:(t==='dbl'?c[0]>1:c[0]+c[1]>0));}

/* ---------- le terrain d'un match : a gauche l'equipe a domicile, au milieu le match nul ---------- */
/* le joueur montre : le plus gros % de but (avec sa photo si possible), ou celui qui a marque */
function fStar(c,s){var C=fCompte(c),L=(c['j'+s]||[]).map(function(p){var z=C(p.id);return [p,(z[0]*3+z[1]*2)*1000+(+p.but||0)];}).sort(function(a,b){return b[1]-a[1];});if(!L.length)return null;var r=L[0];if(r[1]<1000&&!vPho(r[0].id))L.slice(0,3).forEach(function(z){if(!vPho(r[0].id)&&vPho(z[0].id))r=z;});return r[0];}
function fCote(c,s,v,f,g,af){var p=fStar(c,s),t=c[s];return {c:vCo(t),ph:p?(g||af?vPhg(p.id):vPhs(p.id)):[],logo:vLo(t),lo:vLo(t),n:tn(t),v:v,f:f,at:g?'data-team="'+esc(t)+'" data-tlg="'+esc(c.lg)+'"':''};}
function fGagne(c){return c.res||(c.bh>c.ba?'1':(c.bh<c.ba?'2':'N'));}
function fPati(c,i,g,ns){var af=g===2;if(af)g=0;var e=fEt(c),q=liveP(c)||c.p,o={},b=[],F=c.p?(c.fav==='1'?c.h:c.a):null,v=e==='L'||e==='F';
if(g||c.ph)b.push((g?esc(lgNom(c.lg)):'')+(c.ph?(g?', ':'')+esc(c.ph):''));
o.e=fCote(c,'h',v?c.bh:(q?xPc(q[0]):'?'),v?c.bh>c.ba:q&&q[0]>=q[2],g,af);o.z=fCote(c,'a',v?c.ba:(q?xPc(q[2]):'?'),v?c.ba>c.bh:q&&q[2]>q[0],g,af);
var P=q||[37,26,37],l=Math.max(25,P[0]),r=Math.max(25,P[2]),w=Math.max(17,P[1]),s=l+r+w;o.x=l/s*100;o.y=100-r/s*100;o.p='<span class="x-bal">'+BAL+'</span>';
if(e==='L'){o.m='<b class="mdi">'+(esc(c.clk)||'Direct')+'</b>'+(FLASH[c.id]?'<span class="mok">But !</span>':(q?'nul '+vPc(q[1]):''));if(q)b.push(esc(tn(q[0]>=q[2]?c.h:c.a))+' : '+vPc(Math.max(q[0],q[2]))+' de chances de gagner');}
else if(e==='F'){var R=fGagne(c);o.m='<b>'+(c.tab?'T.a.b.':(c.ap?'Prol.':'Fini'))+'</b>'+(F?'<span class="'+(R===c.fav?'mok':'mko')+'">'+(R===c.fav?'&#10003; favori':(R==='N'?'&#10007; nul':'&#10007; favori<br>battu'))+'</span>':'');
if(c.tab)b.push('Tirs au but : '+c.tab[0]+'-'+c.tab[1]+(c.qw?', '+esc(tn(c.qw))+' qualifié':''));if(g&&c.p)b.push('Avant le match&nbsp;: '+esc(tn(F))+' '+vPc(c.fav==='1'?c.p[0]:c.p[2])+', nul '+vPc(c.p[1]));}
else if(e==='R')o.m='<b>Reporté</b>';
else{o.m='<b>'+esc(c.hr||'?')+'</b>'+(q?'nul '+vPc(q[1]):'');if(g)b.push(esc(vMaj(dlong(c.d))));if(!q)b.push('Calcul en cours');}
o.b=b.filter(Boolean).join('. ');o.cl='mmt'+(e==='L'?' dir':'')+(FLASH[c.id]?' but':'')+(g?' xg':'');o.bt=FLASH[c.id];if(g)o.tag='div';else{o.at='data-m="'+esc(c.lg+'|'+c.id+'|'+(c.d||''))+'"';o.aria=tnom(c.h)+' contre '+tnom(c.a)+(v?', '+c.bh+' à '+c.ba:', '+(c.hr||''));}
if(af){o.tg=e==='L'?'En direct':'L’affiche du jour';o.j=q;if(e==='L'){o.vs=esc(c.clk)||'&bull;';o.m=FLASH[c.id]?'<span class="mok">But !</span>':(q?'nul<br>'+vPc(q[1]):'');}else if(e==='F')o.vs=c.tab?'T.a.b.':(c.ap?'Prol.':'Fini');
o.w=v?(c.tab||e==='L'?o.b:''):(q&&!e?xSerreT(Math.round(q[0]),Math.round(q[2]),ns,tn(q[0]>=q[2]?c.h:c.a)):o.b);o.cl=(e==='L'?'dir':'')+(o.bt?' but':'');return xAff(o);}
return xMatch(o,i);}

/* ---------- la carte du jour ---------- */
function vCarteJ(){var o=(S.cj||{})[LG];if(!o)return '';var r=null;fTous(LG).forEach(function(c){if(!r)r=fDans(c,o.id);});if(r&&r.c.st==='post'&&o.p&&o.d>=today())r=null;
var p=r?r.p:o.p,c=r?fLv(r.c):(o.p&&o.d>=today()?{d:o.d,hr:o.hr,st:'pre'}:null),opp=r?r.opp:o.opp,dom=r?r.dom:o.dom,e=fEt(c),z=c&&e?fCompte(c)(o.id):null,fa=z&&(z[0]||z[1])?vFait(z):'',b=null,u='',s,txt;if(!c)p=null;
if(p){b=p.but;u='de marquer';s=(dom?'contre ':'chez ')+esc(tn(opp))+',<br>'+(e==='L'?'en direct':(e==='F'?'match fini':(c.d===today()?'aujourd’hui':vJr(c.d))+(c.hr?', '+esc(c.hr):'')));
txt=(e==='F'?'Match terminé':(e==='L'?'Match en cours':esc(tnom(o.eq))+' '+(dom?'contre ':'chez ')+esc(tnom(opp))))+(fa?' : '+fa:'')+'.';}
else{if(o.g){b=o.g;u='but'+(o.g>1?'s':'')+' cette saison';}s=esc(tnom(o.eq));txt=(o.g?'Parmi les meilleurs buteurs de la compétition. ':'')+'Pas de match affiché pour le moment.';}
return carteJour({id:o.id,n:o.n,no:tab(o.eq),b:b,pc:!!p,u:u,s:s,ph:cjGr(o.ph),logo:vLo(o.eq),op:o.op,q:p?VTYP.map(function(t){return [t[1],xPc(p[t[0]])];}):[],txt:txt,pg:o.pg,cr:o.cr,lien:'<button data-pid="'+esc(String(o.id))+'" data-plg="'+esc(LG)+'">Voir sa fiche</button>'});}

/* ---------- les pepites ---------- */
function vPepM(c){var L={},e=fEt(c),C=fCompte(c),cot={};if(PRO&&PRO.ok)prTous(PRO).forEach(function(z){if(String(z[0].mid)===String(c.id))cot[z[0].pid+'|'+z[0].k]=z[0];});
[['h','a',1],['a','h',0]].forEach(function(s){var q=c.pep&&c.pep[s[0]];if(q)['b','a','p'].forEach(function(k){var x=q[k];if(!x||x.v<10)return;var K=k==='p'?'d':k,id=String(x.id),o=L[id],ct=cot[id+'|'+K],xv=ct?ct.pe:x.v,r=e==='F'||e==='L'?(vOk(K==='b'?'but':(K==='a'?'passe':'dec'),C(id))?'g':(e==='F'?'p':'')):'';
if(o&&o.v>=xv){o.plus.push([K,xv,r]);if(r==='g')o.r='g';return;}L[id]={id:id,n:x.nom,eq:c[s[0]],opp:c[s[1]],dom:s[2],lg:c.lg,k:K,v:xv,w:x.why,r:r||'',plus:o?o.plus.concat([[o.k,o.v,o.r]]):[],c:ct&&ct.c,m:c.lg+'|'+c.id+'|'+(c.d||''),h:c.hr};if(o&&o.r==='g')L[id].r='g';});});
return Object.keys(L).map(function(k){return L[k];}).sort(function(x,y){return y.v-x.v;});}
/* tout = toutes les competitions (page Pronos) ; sinon celles de la ligue choisie, et a defaut celles des autres */
function vPeps(tout){var P=PRO,A=[],tri=function(x,y){return y.v-x.v;};if(P&&P.ok)(P.sec||[]).forEach(function(s){if(s.k==='pep')(s.p||[]).forEach(function(x){A.push({id:x.pid,n:x.n,eq:x.eq,opp:x.opp,dom:x.dom,lg:x.cp,k:x.k,v:x.pe,w:(x.why||[])[0],c:x.c,r:x.r,h:x.h,m:x.cp+'|'+x.mid+'|'+P.night,x:x});});});
A.sort(tri);if(tout)return {L:A,n:P&&P.night,att:!P};
var J=vJours().filter(function(j){return j.n>=today()&&(j.g||[]).length;})[0],n=P&&P.night,L=A.filter(function(o){return o.lg===LG;}),vu={};L.forEach(function(o){vu[o.id]=1;});
if(J&&(!L.length||J.n===n)){J.g.forEach(function(c){L=L.concat(vPepM(fLv(c)).filter(function(o){return !vu[o.id];}));});n=J.n;}
if(L.length)return {L:L.sort(tri).slice(0,8),n:n};return {L:A.slice(0,8),n:P&&P.night,att:!P&&!(D[LG]&&!J),ail:A.length?'Dans les autres compétitions.':''};}

/* ---------- Matchs ---------- */
function vChoix(J){var P=PRO;if(!P||!P.ok||P.night!==J.n)return '';var b=null;prTous(P).forEach(function(z){var x=z[0];if(x.cp===LG&&!prVar(x)&&(!b||(+x.pe||0)>(+b.pe||0)))b=x;});
return b?'<h2>Le plus sûr du jour</h2><button class="card mcs" data-vv="tips"><span class="mli">'+prTete(b)+'<span class="mtx"><b>'+prNom(b)+'</b><small>'+vPari(b)+(b.r?' · '+vRes(b.r):'')+'</small></span><span class="mpc">'+prP(b.pe)+'&nbsp;%</span></span></button>':'';}
/* premier demarrage du serveur : la saison se charge encore */
function fSync(){var s=(D[LG]&&D[LG].sync)||(ACC.sync||{})[LG];return s&&!s.init?'<p class="mvide">Chargement de la saison : '+(s.pc||0)+'&nbsp;%. Les % s’affinent pendant quelques minutes.</p>':'';}
function rJours(){loadPro();var X=D[LG];if(!X)loadData(LG);else if(Date.now()-(DT[LG]||0)>120000)loadData(LG,'',true);if(AV[LG]===undefined||(AV[LG]&&Date.now()-(AVT[LG]||0)>300000))loadAv(LG);if(!(S.cj||{})[LG]&&!(ACC.m||[]).length)accSoon();
var L=vJours(),J=vJour(L),h=vCarteJ()+fSync()+tbEntree()+vPepH()+'<div class="x-hx"><h2>Les matchs</h2></div>';
if(!J)return h+'<p class="mvide">'+(X?'Pas de match '+esc(fNom(LG))+' dans les prochains jours.':(netFail>1?'Le site ne répond pas pour le moment. Nouvel essai tout seul…':'Chargement des matchs…'))+'</p>';
h+=vSeg('jo',J.k,L.map(function(j){return [j.k,fJl(j.k)];}),' mjrs');var av=J.k<today();if(av)loadJour(LG,J.k);
if(!J.g)return h+'<p class="mvide">'+(J.ko?'Ces résultats ne sont pas disponibles pour le moment.':'Chargement des résultats…')+'</p>';
var g=J.g.map(fLv),F=g.filter(function(c){return c.st==='post'&&c.p;}),ok=F.filter(function(c){return fGagne(c)===c.fav;}).length,p=J.p||((DJ[LG]||{})[J.k]||{}).p;
h+='<p class="x-sub">'+vMaj(dlong(J.n))+(F.length>1?'. Le favori a gagné '+ok+' fois sur '+F.length:'')+'.</p>';
var fin=vChoix(J)+(av&&p?'<button class="mbt" data-jo="'+p+'">Voir les matchs du '+esc(dlong(p))+'</button>':'');if(!g.length)return h+'<p class="mvide">Pas de match ce jour-là.</p>'+fin;
var ph=function(c,s){return (c['j'+s]||[]).some(function(p){return vPho(p.id);});},A=av?-1:xSerre(g.map(function(c){return c.p&&fEt(c)!=='R'?[Math.round(c.p[0]),Math.round(c.p[2]),ph(c,'h')&&ph(c,'a')]:null;})),R={L:0,'':1,R:2,F:3},ns=g.length;g=g.map(function(c,i){return [R[fEt(c)],i===A?-1:i,c];}).sort(function(a,b){return a[0]-b[0]||a[1]-b[1];});
return h+'<ul class="mga">'+g.map(function(z,i){return z[1]<0?'<li class="x-afl">'+fPati(z[2],i,2,ns)+'</li>':'<li>'+fPati(z[2],i)+'</li>';}).join('')+'</ul>'+fin;}

/* ---------- la page d'un match ---------- */
var FLASH={};
function fMc(lg,id){return (MC[lg+'|'+id]||{}).m||null;}
function rMatch(){loadPro();var k=(NV.x||{}).m||'',q=k.split('|'),lg=q[0],id=q[1],d=q[2],kc=lg+'|'+id,Z=MC[kc],M=fMc(lg,id),c=fLv(findCard(lg,id)||M);if(VMK!==k){VMK=k;VTY='but';VTOUT=0;TBE='';}
if(LGN[lg]&&(!Z||Date.now()-Z.t>(c&&c.st==='in'?45000:90000))&&!ldg['m'+kc]){ldg['m'+kc]=1;loadMatch(lg,id,function(m){ldg['m'+kc]=0;if(!m)MC[kc]={t:Date.now()-60000,m:M,ko:1};prRe();},1);}
if(!c)return '<p class="mvide">'+(Z&&Z.ko?'Ce match n’est plus affiché.':'Chargement du match…')+'</p>';
var C=fCompte(c),e=fEt(c),G=vPepM(c.pep===undefined&&M?vCopie(M,c):c),n=G.length,pe={};G.forEach(function(o){pe[o.id]=1;});
return '<div data-lgc="'+esc(lg)+'">'+fPati(c,0,1)+(!e&&c.p?smMatch(Math.round(c.p[0]),Math.round(c.p[2]),Math.round(c.p[1]),tn(c.h),tn(c.a)):'')+pnBtn(c,null,e)+fQual(c)+fButs(c)+fJoueurs(c,M,C,e,pe)+(n?'<h2 class="x-gt">'+GEM+(n>1?'Les pépites':'La pépite')+' du match</h2><div class="x-pl'+(G.some(function(o){return vPho(o.id);})?' v':'')+'">'+G.slice(0,4).map(function(o,i){return vOr(o,i,2,'data-pid="'+esc(o.id)+'"');}).join('')+'</div>':(c.p?'<p class="x-sub x-np">'+GEM+'Pas de pépite dans ce match.</p>':''))+fPlus(c,M,e)+'</div>';}
/* match a elimination : les chances de passer le tour */
function fQual(c){var q=c.qual;if(!q||c.st==='post')return '';var al=q[2];return '<ul class="mul fq"><li><div class="mli bas"><span class="mtx mg">'+(!al&&!q[3]?'Gagner la finale':'Se qualifier')+'</span><b class="mva">'+esc(tn(c.h))+' '+vPc(q[0])+'<br>'+esc(tn(c.a))+' '+vPc(q[1])+'</b></div></li>'+(al?vRow('Match aller',esc(tn(al[0]))+' '+al[2]+'-'+al[3]+' '+esc(tn(al[1]))):'')+'</ul>';}
function fButs(c){var e=fEt(c),E=c.ev||[];if(e!=='L'&&e!=='F')return '';if(!E.length)return '<p class="x-sub">'+(e==='L'?'Pas encore de but.':(c.bh+c.ba?'Le détail des buts n’est pas disponible.':'Aucun but.'))+'</p>';
return '<h2>'+(E.some(function(z){return z.k!=='rouge';})?'Les buts':'Ce qui s’est passé')+'</h2><ul class="mul">'+E.map(function(z){var t=z.k==='rouge'?'Carton rouge':(z.k==='pen'?'Penalty':(z.k==='csc'?'Contre son camp':(z.an?'Passe : '+esc(z.an):''))),mn=esc(z.m||'');if(/^\d+$/.test(mn))mn+='’';
return '<li><button class="mli"'+(z.p?' data-pid="'+esc(z.p)+'" data-plg="'+esc(c.lg)+'"':'')+'>'+(z.p?vTete2(z.p,z.t):vCar(z.t))+'<span class="mtx"><b>'+esc(z.n||tn(z.t))+'</b><small>'+[mn,t].filter(Boolean).join(', ')+'</small></span>'+(z.k==='rouge'?'<i class="rc"></i>':'')+'</button></li>';}).join('')+'</ul>';}
/* le tableau des joueurs (tableau.py) : ici, d'ou viennent les joueurs au foot */
function fTb(p,eq,c,e,n,h){return {p:p,eq:eq,e:e,c:n,at:' data-plg="'+esc(c.lg)+'"',s:tbSous(p,eq,e,n,'',h)};}
function fJoueurs(c,M,C,e,pe){tbTri([]);var L=[],vu={},h='<h2>Les joueurs</h2>',n;['h','a'].forEach(function(s){[M,c].forEach(function(o){(o&&o['j'+s]||[]).forEach(function(p){if(p[VTY]==null||vu[p.id]||TBE&&TBE!==c[s])return;vu[p.id]=1;var z=fTb(p,c[s],c,e,C(p.id));z.g=pe[p.id];L.push(z);});});});
if(!L.length&&!TBE)return h+'<p class="mvide">'+(e==='R'?'Match reporté.':'Les % des joueurs arrivent un peu avant le match.')+'</p>';
tbTri(L);n=L.length-8;return h+'<p class="x-sub">'+tbMots()+'</p>'+tbEq(c.h,c.a)+tbTab(VTOUT?L:L.slice(0,8),tbFin(n))+tbLeg(e==='F');}
/* dans Pronos : ma competition si elle joue aujourd'hui, sinon tout le foot du jour */
var TBF='';
function fTbA(){var t=today(),n='';(ACC.m||[]).forEach(function(c){if(c.d>=t&&fEt(fLv(c))!=='F'&&fEt(fLv(c))!=='R'&&(!n||c.d<n))n=c.d;});return n?{k:'t',n:n,g:(ACC.m||[]).filter(function(c){return c.d===n;}),t:1}:null;}
function fTbL(){var t=today(),r=null;vJours().forEach(function(j){if(!r&&j.n>=t&&(j.g||[]).some(function(c){var e=fEt(fLv(c));return e!=='F'&&e!=='R';}))r=j;});return r;}
function tbJour(){var a=fTbA(),l=fTbL(),v=TBF||(l&&(!a||l.n<=a.n)?'l':'t');return v==='l'?l||a:a||l;}
function tbJoueurs(j){var R=[];j.g.map(fLv).forEach(function(c){var e=fEt(c),C=fCompte(c);if(e==='F'||e==='R')return;['h','a'].forEach(function(s){(c['j'+s]||[]).forEach(function(p){if(p[VTY]!=null)R.push(fTb(p,c[s],c,e,C(p.id),c.hr));});});});return R;}
function tbQuand(j){return vMaj(dlong(j.n))+', '+(j.t?'tout le foot':esc(fNom(LG)));}
function tbChoix(){var a=fTbA(),l=fTbL(),j=tbJour();if(!a||!l||a.g.every(function(c){return c.lg===LG;}))return '';return vSeg('tbf',j&&j.t?'t':'l',[['l',esc(fNom(LG))],['t','Tout le foot']],' tb-e');}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-tbf]');if(b){TBF=b.getAttribute('data-tbf');prRe();}});
function fPlus(c,M,e){var h='<h2>Le match</h2>',R=[],s=c.sc&&c.sc[0],k=c.lg+c.id,sx=c.sx,ab=c.nab||[0,0];if(e==='R')return '';
if(sx){R.push(['Tirs cadrés',(sx[0].sot==null?'?':sx[0].sot)+' et '+(sx[1].sot==null?'?':sx[1].sot)]);if(sx[0].poss!=null)R.push(['Possession',vPc(Math.round(sx[0].poss))+' et '+vPc(Math.round(sx[1].poss))]);}
if(s&&!e)R.push(['Score le plus probable',esc(s[0])+' <span class="mg">('+vPc(s[1])+')</span>']);if(c.x)R.push(['Buts prévus',fjN(c.x[0].toFixed(1))+' et '+fjN(c.x[1].toFixed(1))]);
if(c.o25!=null&&e!=='F')R.push(['Au moins 3 buts',vPc(c.o25)],['Les deux marquent',vPc(c.btts)]);if(c.rk&&c.rk[0]&&c.rk[1])R.push(['Classement',rkTxt(c.rk[0])+' et '+rkTxt(c.rk[1])]);
if(ab[0]||ab[1])R.push(['Absents importants',ab[0]+' et '+ab[1]]);
if(R.length)h+=vPli('eq'+k,'Les deux équipes',sx?'Tirs, possession, classement':R.length>2?'Score probable, buts prévus, classement':R.map(function(r){return r[0];}).join(', '),function(){return '<ul class="mul">'+R.map(function(r){return vRow(r[0],r[1]);}).join('')+'</ul>';});
if(c.rq&&e!=='F')h+=vPli('rq'+k,'Le risque sur le favori','Risque '+(RQN[c.rq.nv]||''),function(){return smRisque(c.rq.pr,tn(c.fav==='1'?c.h:c.a),1)+rqHtml(c,M);});
h+=vPli('cp'+k,'Compositions et absents',c.off?'Officielles':'Probables, puis officielles 1 h avant',function(){return M?cmpIn(M):'<p class="mg">Chargement…</p>';});
return h+'<div class="mdeux">'+[c.h,c.a].map(function(t){return '<button class="mbt" data-team="'+esc(t)+'" data-tlg="'+esc(c.lg)+'">Voir '+esc(tn(t))+'</button>';}).join('')+'</div>';}

/* ---------- la fiche rapide d'un joueur ---------- */
function vJou(id,b){id=String(id);var K=vCle('p',id,b),lg=K.l||LG;if(NV.v==='joueurs'){navTo('joueurs',K);return;}
var r=null,q=NV.v==='match'?String((NV.x||{}).m).split('|'):(NV.v==='ticket'&&PNM?PNM.split('|'):null);if(q){var c=fLv(findCard(q[0],q[1])||fMc(q[0],q[1]));if(c)r=fDans(c,id,fMc(q[0],q[1]));}
if(!r)fTous(lg).forEach(function(c){if(!r)r=fDans(fLv(c),id);});if(!r){navTo('joueurs',K);return;}
var p=r.p,c=r.c,e=fEt(c),z=fCompte(c)(id),h=vHd(esc(p.nom),esc(tnom(r.eq))+(POS[p.pos]?' · '+POS[p.pos]:''),vTete2(id,r.eq,'v')),pp=null;
h+='<p class="mg">'+(r.dom?'Contre ':'Chez ')+esc(tnom(r.opp))+(e==='F'?', match terminé':(e==='L'?', match en cours':', '+esc((c.d===today()?'aujourd’hui':(c.d?dlong(c.d):''))+(c.hr?' à '+c.hr:''))))+'</p>';
h+='<div class="mq">'+VTYP.map(function(t){var o=e&&vOk(t[0],z);return '<div><b>'+vPc(p[t[0]])+'</b><small>'+(o?'<span class="mok">&#10003; '+t[1]+'</span>':t[1])+'</small></div>';}).join('')+'</div>';
if(e&&(z[0]||z[1]))h+='<p class="mok">&#10003; '+vFait(z)+(e==='L'?' pour l’instant':'')+'</p>';else if(e==='F')h+='<p class="mg">Ni but, ni passe.</p>';
if(e!=='F'){h+=smJoueur(p.dec,'un but ou une passe')+pnFiche(c,null,p,r.eq,e);if(p.off===1)h+='<p class="mok">&#10003; Titulaire</p>';else if(p.off===0)h+='<p class="mav">Remplaçant : il commence sur le banc.</p>';else if(p.tit===0)h+='<p class="mav">Pas sûr d’être titulaire.</p>';if(p.min)h+='<p class="mg">Temps de jeu prévu : environ '+p.min+' min.</p>';
vPepM(c).forEach(function(o){if(o.id===id)pp=o;});if(pp)h+='<p>'+GEM+' <b>Pépite.</b> '+xRai(pp.w)+'</p>';}
h+='<div class="mac"><button class="mbt p" data-fic="'+esc(id)+'" data-plg="'+esc(c.lg||lg)+'">Voir sa fiche complète</button>'+(typeof FA!=='undefined'&&FA?faBtn(id,p.nom,r.eq,c.lg||lg):'')+'</div>';feu(h,p.nom);}

/* ---------- Pronos : les mots du foot ---------- */
function vPari(x){return {b:'Marque un but',a:'Fait une passe',d:'Marque ou fait une passe','2':'Marque 2 buts ou plus',e:'Marque et fait une passe',p:'Fait 2 passes ou plus',db:'L’un des deux marque',v:'Résultat de l’équipe',dc:'Gagne ou fait match nul'}[x.k]||esc(PRML[x.k]||x.k||'');}
function prKl(){return true;}
function prFl(){return '';}
function prJourMot(n){return 'journée'+(n>1?'s':'');}
/* le plus sûr, puis le mieux payé (ou un buteur tant que les cotes sont estimées) */
function pr3(P){var A=prTous(P),pris={},o=[],J=A.filter(function(z){return !prVar(z[0]);});
function top(L,f){var b=null;L.forEach(function(z){if(pris[z[0].pid])return;if(!b||f(z[0])>f(b))b=z[0];});if(b)pris[b.pid]=1;return b;}
var S=J.filter(function(z){return z[1]==='surs';}),a=top(S.length?S:J,function(x){return +x.pe||0;});if(a)o.push(['Le plus sûr',a]);
var U=J.filter(function(z){return z[0].ub&&!prFini(z[0])&&(+z[0].pe)>=12;}),b=U.length?top(U,prRd):null;
if(b)o.push(['Le mieux payé',b]);else{var B=J.filter(function(z){return z[0].k==='b';});b=top(B.length?B:J,function(x){return +x.pe||0;});if(b)o.push(['Le buteur',b]);}return o;}

/* ---------- la recherche, en plein ecran ---------- */
function sxFind(q){var n=norm(q).trim();if(!n)return null;var T=[],P=[],vt={},vp={},add=function(lg,E){for(var c in E){if(vt[c])continue;var t=E[c]||{};if(norm((t.nom||'')+' '+(t.court||'')+' '+(t.ab||'')).indexOf(n)>=0){vt[c]=1;T.push({lg:lg,c:c,t:t});}}};
if(PEQ)for(var l in PEQ)add(l,PEQ[l]);else if(D[LG])add(LG,D[LG].eq);
(PIDX||[]).forEach(function(p){var nn=norm(p[1]);if(nn.indexOf(n)<0)return;var x={p:p,s:(nn.indexOf(n)===0||nn.indexOf(' '+n)>=0?0:1)-(p[2]===LG?0.5:(lgEu(p[2])?0:0.3))-p[6]/100},o=vp[p[0]];if(!o){vp[p[0]]=x;P.push(x);}else if(x.s<o.s){o.p=p;o.s=x.s;}});
P.sort(function(a,b){return a.s-b.s;});T.sort(function(a,b){return (a.lg===LG?0:1)-(b.lg===LG?0:1);});return {T:T,P:P};}
function sxHl(s,q){var n=norm(s),i=n.indexOf(norm(q).trim()),L=norm(q).trim().length;return i<0||!L?esc(s):esc(s.slice(0,i))+'<b>'+esc(s.slice(i,i+L))+'</b>'+esc(s.slice(i+L));}
function sxIt(k,v,tete,n,m){return '<button class="sx-i" data-sx="'+k+'" data-v="'+esc(v)+'">'+tete+'<span class="sx-tx"><span class="sx-n">'+n+'</span><span class="sx-m">'+m+'</span></span></button>';}
function sxJ(p,q){return sxIt('p',p[2]+'|'+p[0],vTete2(p[0],p[3]),q?sxHl(p[1],q):esc(p[1]),esc(tn(p[3])||p[4])+' · '+p[6]+' but'+(p[6]>1?'s':''));}
function sxRes(q){var r=sxFind(q),h='';if(!PIDX)loadPidx();else if(r)phDem(r.P.slice(0,12).map(function(x){return x.p[0];}));
if(!r){var B=(PIDX||[]).filter(function(p){return p[2]===LG;}).sort(function(a,b){return b[6]-a[6];}).slice(0,6);return B.length?'<div class="sx-h">Meilleurs buteurs, '+esc(fNom(LG))+'</div>'+B.map(function(p){return sxJ(p);}).join(''):'<div class="sx-e">Tape le nom d’un joueur ou d’une équipe.</div>';}
if(r.T.length)h+='<div class="sx-h">Équipes</div>'+r.T.slice(0,5).map(function(x){return sxIt('t',x.lg+'|'+x.c,vCar(x.c),sxHl(x.t.nom||x.c,q),esc(fNom(x.lg)));}).join('');
if(!PIDX)h+='<div class="sx-e ld">Chargement de la liste des joueurs…</div>';else if(r.P.length)h+='<div class="sx-h">Joueurs</div>'+r.P.slice(0,12).map(function(x){return sxJ(x.p,q);}).join('')+(r.P.length>12?'<div class="sx-e">Continue à taper pour affiner…</div>':'');
return h&&(r.T.length||!PIDX||r.P.length)?h:'<div class="sx-e">Aucun joueur ni aucune équipe ne correspond à « '+esc(q)+' ».</div>';}
function sxShow(){var d=document.getElementById('sxdd'),q=document.getElementById('q');if(d&&q)d.innerHTML='<div class="sx-res">'+sxRes(q.value)+'</div>';}
function sxOuvre(){var b=document.getElementById('sx'),q=document.getElementById('q');ovOpen(function(){b.hidden=true;q.blur();ovBloque(0);});q.value='';b.hidden=false;ovBloque(1);sxShow();q.focus();}
function sxRefresh(){var b=document.getElementById('sx');if(b&&!b.hidden)sxShow();}
function sxPick(k,v){var p=String(v).split('|');navGo(p[0],k==='t'?'equipes':'joueurs',k,p[1]);}
function sxWire(){var q=document.getElementById('q'),d=document.getElementById('sxdd');q.addEventListener('input',sxShow);q.addEventListener('keydown',function(e){if(e.key!=='Enter')return;var f=d.querySelector('.sx-i');if(f&&q.value.trim())sxPick(f.getAttribute('data-sx'),f.getAttribute('data-v'));});
d.addEventListener('mousedown',function(e){e.preventDefault();});d.addEventListener('click',function(e){var i=e.target.closest('.sx-i');if(i){e.stopPropagation();sxPick(i.getAttribute('data-sx'),i.getAttribute('data-v'));}});}

/* ---------- une seule fonction qui dessine la page demandee ---------- */
function fVue(){var v=NV.v;return withLg((NV.x||{}).l||LG,function(){return v==='equipes'?(selTeam?rTeam(selTeam):rEquipes()):(v==='joueurs'?(selPl?rPlayer(selPl):rJoueurs()):(v==='class'?rClass():(v==='paris'?rParis():rVue(v))));});}
function render(a){var c=document.getElementById('content'),h;if(!c||(!a&&NV.v==='paris'&&c._v==='paris'))return;
try{h=fVue();}catch(e){h='<p class="mvide">Petit souci d’affichage. Touche « Plus », puis « Actualiser le site ».</p>';if(window.console)console.error(e);}vPose(c,h,a);navSync();}
function prRe(){render();}
function navSync(){vTete();vBas();vPanne();var c=document.getElementById('content');if(c)c.className=((c.className.match(/anim|glg|gld/)||[''])[0]+' v-'+vue).trim();}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;var g=t.closest('[data-goto]');if(g&&!t.closest('[data-pid],[data-team]')){var x=g.getAttribute('data-goto').split('|');navGo(x[0],x[1],x[2],x[3],x[4]);return;}
if(t.closest('[data-guide]')){feu(vHd('Comprendre les %')+'<div class="fgd">'+document.getElementById('leg').innerHTML+'</div>','Comprendre les %');}});
'''
CSS = r"""
/* ---------- le foot : la pelouse tondue en bandes, les cartons jaunes ---------- */
.fb{--bg:#a9d793;--gl:__GAZON__;--gls:320px 320px;--muted:#36455a;--dim:#3f4e61}
.fb{--bb:#fff}.fb:not(.x-acc) .topbar::after{height:6px;background:#fff}
.fb .foot,.fb .foot a,.fb .foot~*{color:#1f2d40}.fb #content>.mg,.fb #content>.small,.fb #content>.vnote{color:#26344a}
/* sur la pelouse, le vert et le rouge sont plus fonces */
.fb .x-nm .mok{color:#054a27}.fb .x-nm .mko{color:#8a0e19}.fb .x-nm .mdi{color:#a50d18}
.fb .bnav{background:linear-gradient(var(--c1) 0 4px,#fff 4px)}.fb .bnav .on{color:var(--enc)}
.fb .bnav::after{left:16px;top:2px;width:calc(25% - 32px);height:calc(var(--bn) - 6px);border-radius:10px;background:var(--jau);box-shadow:0 4px 8px #0f1b2d40;transform:translateX(calc(var(--k)*(100% + 32px))) rotate(-4deg)}
.fb .mseg button{border-radius:13px}.fb .mseg .on,.fb .mlgs .on{background:var(--jau);color:var(--enc);box-shadow:0 4px 0 #0f1b2d38}.fb .mseg .on{border-radius:8px;transform:rotate(-2deg)}
.fb .bnav .on.lv::after,.fb .bnav .on.dm-on::before{border-color:var(--jau)}.fb .bnav .on.lv::after{background:#d3232f}
@media (max-width:389px){.fb .bnav::after{left:7px;width:calc(25% - 14px);transform:translateX(calc(var(--k)*(100% + 14px))) rotate(-4deg)}}
@media (min-width:900px){.fb .bnav{background:#fff;left:auto;right:calc(50% - 266px);transform:none}.fb .topbar .mlig.lo{font-size:22px}.fb .bnav::after{left:6px;top:4px;width:calc(25% - 12px);height:36px;transform:translateX(calc(var(--k)*(100% + 12px))) rotate(-2deg)}}
""".replace("__GAZON__", GAZON)
