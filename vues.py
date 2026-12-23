# -*- coding: utf-8 -*-
# ================== LES PAGES DU SITE HOCKEY ==================
# 4 onglets : Matchs, Pronos, Bilan, Plus. Un match, un joueur ou un pari s'ouvre quand on le touche.
# Le bouton retour du telephone revient toujours a la page d'avant, a la meme hauteur.
JS = r'''
/* ---------- petits outils ---------- */
var VI={m:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M12 4v16M3 12h18"/>',v:'<path d="m5 9 7 7 7-7"/>',x:'<path d="M6 6l12 12M18 6 6 18"/>',g:'<path d="m15 5-7 7 7 7"/>',d:'<path d="m9 5 7 7-7 7"/>'};
function vIc(k){return '<svg viewBox="0 0 24 24" aria-hidden="true">'+VI[k]+'</svg>';}
function vNom(c){var t=S.eq&&S.eq[c];return t&&t.nom?t.nom:c;}
function vLogo(c,g){var t=S.eq&&S.eq[c];return t&&t.logo?'<img class="mlo'+(g?' g1':'')+'" src="'+esc(t.logo)+'" alt="">':'<span class="mlo tx'+(g?' g1':'')+'">'+esc(String(c||'?').slice(0,3))+'</span>';}
/* la couleur de l'equipe, son nom court, et son carre de couleur avec le logo */
function vCo(c){return ((typeof COUL!=='undefined'&&COUL[LG])||{})[c]||'#2b2a55';}
function vCourt(c){var n=vNom(c);if(LG!=='nhl')return n;var m=n.split(' ');return m.slice(/^(Maple|Blue|Red|Golden)$/.test(m[m.length-2])?-2:-1).join(' ');}
function vCar(c,g){var t=S.eq&&S.eq[c],u=t&&t.logo||'',q=vCo(c),cl=clair(q);if(LG==='nhl'&&!cl)u=u.replace('_light.svg','_dark.svg');
return '<span class="mec'+(g?' '+g:'')+(cl?' cl':'')+(LG==='nhl'?'':' ds')+'" style="--q:'+q+'">'+(u?'<img class="mlo" src="'+esc(u)+'" alt="">':'<span class="mlo tx">'+esc(String(c||'?').slice(0,3))+'</span>')+(g?'':'<b>'+esc(vCourt(c))+'</b>')+'</span>';}
/* le visage du joueur sur la couleur de son equipe (NHL) ; ailleurs, le logo du club */
function vTete2(id,c,g){var t=S.eq&&S.eq[c],u=t&&t.logo?[t.logo]:[];if(LG!=='nhl'||!/^\d+$/.test(String(id)))return vCar(c,g);return '<span class="mec ph '+g+'" style="--q:'+vCo(c)+'"><img src="https://assets.nhle.com/mugs/nhl/latest/'+id+'.png" alt="" loading="lazy" data-ph="'+esc(JSON.stringify(u))+'"></span>';}
function vPc(n){return n==null||n===''||isNaN(n)?'–':n+'&nbsp;%';}
function vIso(j){var t=new Date();t.setDate(t.getDate()+(j||0));return t.getFullYear()+'-'+('0'+(t.getMonth()+1)).slice(-2)+'-'+('0'+t.getDate()).slice(-2);}
function vPlus(d,j){var x=new Date(d+'T12:00:00');x.setDate(x.getDate()+j);return x.getFullYear()+'-'+('0'+(x.getMonth()+1)).slice(-2)+'-'+('0'+x.getDate()).slice(-2);}
function vMaj(s){s=String(s||'');return s.charAt(0).toUpperCase()+s.slice(1);}
function vEtat(m){var e=m&&m.etat;return e==='LIVE'||e==='CRIT'?'L':(e==='FINAL'||e==='OFF'?'F':'');}
function vPer(n,s){n=+n||0;return n===1?'1re période':(n===2||n===3?n+'e période':(n>4&&!s?'Tirs au but':(n>3?'Prolongation':'')));}
function vSerie(m){return m&&(m.gt===3||(m.gtl||'').indexOf('Pré')<0&&/tour|finale|séries/i.test(m.gtl||''));}
function vSeg(f,v,L,cl){return '<div class="mseg'+(cl||'')+'">'+L.map(function(z){return '<button data-'+f+'="'+z[0]+'" class="'+(z[0]===v?'on':'')+'" aria-pressed="'+(z[0]===v)+'">'+z[1]+'</button>';}).join('')+'</div>';}
function vLi(at,g,b,s,d){return '<li><button class="mli" '+at+'>'+(g||'')+'<span class="mtx"><b>'+b+'</b>'+(s?'<small>'+s+'</small>':'')+'</span>'+(d==null?'<i class="mch">'+vIc('d')+'</i>':d)+'</button></li>';}
function vLn(h,b,s,cl){return '<li><a class="mli'+(cl?' '+cl:'')+'" href="'+h+'"><span class="mtx"><b>'+b+'</b>'+(s?'<small>'+s+'</small>':'')+'</span><i class="mch">'+vIc('d')+'</i></a></li>';}
/* un logo qui ne charge pas laisse la place au nom court */
document.addEventListener('error',function(e){var i=e.target;if(!i||i.tagName!=='IMG'||i.hasAttribute('data-ph'))return;var u=i.getAttribute('src'),k,c='';if(i.classList.contains('mlo')){[S,K].forEach(function(D){var q=D&&D.eq||{};if(!c)for(k in q)if(q[k].logo&&q[k].logo.replace('_light.','_dark.')===u.replace('_light.','_dark.'))c=k;});var s=document.createElement('span');s.className=i.className+' tx';s.textContent=c.slice(0,3);i.parentNode.replaceChild(s,i);}else i.style.visibility='hidden';},true);
/* en NHL une soiree deborde sur le lendemain : on ecrit la nuit entiere */
function vQuand(n,h){var u=LG==='nhl'&&prNuit(n);return (u?'nuit du '+u:(n?dlabel(n):''))+(h?(n?(u?', ':' à '):'')+h:'');}
function vRow(t,v){return '<li><div class="mli bas"><span class="mtx mg">'+t+'</span><b class="mva">'+v+'</b></div></li>';}
/* une partie repliee : son contenu n'est calcule que si elle est ouverte */
function vPli(k,t,s,fn){k='v-'+k;return '<details class="mpli" data-pli="'+k+'"'+(PRO_D[k]?' open':'')+'><summary><span class="mtx"><b>'+t+'</b>'+(s?'<small>'+s+'</small>':'')+'</span></summary><div class="mplb">'+(PRO_D[k]?fn():'')+'</div></details>';}
document.addEventListener('toggle',function(e){var d=e.target,k=d&&d.getAttribute&&d.getAttribute('data-pli');if(k&&k.indexOf('v-')===0&&d.open){PRO_D[k]=1;if(k.indexOf('v-cmp|')===0){var c=k.slice(6);cmpOpen[c]=1;if(!cmpData[c]||Date.now()-(cmpT[c]||0)>60000)cmpLoad(c);}prRe();}},true);

/* ---------- navigation : chaque page est une etape de l'historique du telephone ---------- */
var VT={matchs:'Matchs',match:'Match',tips:'Pronos',bilan:'Bilan',plus:'Plus',mes:'Mes joueurs',equipes:'Équipes',joueurs:'Joueurs','class':'Classement',fiab:'Fiabilité',paris:'Pronos amis',diag:'Diagnostic'};
var VRAC={matchs:1,tips:1,bilan:1,plus:1},NV={lg:'nhl',v:'matchs',x:null,i:0,t:'matchs',d:0,p:''},YS={},NVN=0,OV=null,OVF=null;
function vCopie(o,p){var r={};[o,p||{}].forEach(function(z){Object.keys(z).forEach(function(k){r[k]=z[k];});});return r;}
function navKey(s){return s.lg+'|'+s.v+'|'+JSON.stringify(s.x||0);}
function navY(){return window.pageYOffset||document.documentElement.scrollTop||0;}
function navTo(v,x,lg){lg=v==='paris'?'nhl':(lg||LG);var s={lg:lg,v:v,x:x||null,i:Date.now()*10+(NVN=(NVN+1)%10),t:VRAC[v]?v:NV.t,d:NV.d+1,p:VT[NV.v]||'Retour'};
if(navKey(s)===navKey(NV)){if(OV)ovClose();else{try{window.scrollTo({top:0,behavior:'smooth'});}catch(e){window.scrollTo(0,0);}}return;}
try{if(OV){var f=OV;OV=null;f(1);history.replaceState(s,'');}else{if(!VOLT)YS[NV.i]=navY();history.pushState(s,'');}}catch(e){}
var a=NV,tour=VRAC[s.v]||s.lg!==a.lg;NV=s;if(tour){vBas();volCartes(function(){navDraw(0,'anim');},s.lg!==a.lg?((LIGUES[s.lg]||{}).nom||'NHL'):VT[s.v]);}else navDraw(0,'glg');}
/* k : comment la page arrive (anim = cartes distribuees, glg = de la droite, gld = de la gauche) */
var VAN='anim';
function navDraw(y,k){volStop();VAN=k||'anim';var s=NV,x=s.x||{};if(s.lg!==LG||!navDraw.ok){navDraw.ok=1;setLg(s.lg);}
if(LG==='nhl'){vue=s.v==='joueurs'?'fiches':(s.v==='class'?'classement':s.v);selTeam=s.v==='equipes'?(x.t||null):null;selPlayer=s.v==='joueurs'?(x.p||null):null;plTeam=s.v==='joueurs'?(x.t||null):null;render(true);}
else{kvue=s.v;kSelTeam=s.v==='equipes'?(x.t||null):null;kSelPl=s.v==='joueurs'?(x.p||null):null;kPlTeam=s.v==='joueurs'?(x.t||null):null;kKey=null;drawKhl(true);}
try{window.scrollTo(0,y||0);}catch(e){}}
function navRet(){if(NV.d>0){history.back();return;}var s=vCopie(NV,{v:NV.t,x:null,i:Date.now()*10,d:0,p:''});try{history.replaceState(s,'');}catch(e){}NV=s;navDraw(0);}
/* appele aussi par les alertes et les favoris */
function navGo(lg,v,k,x){v=v==='fiches'?'joueurs':(v==='classement'?'class':v);if(!VT[v])v='matchs';navTo(v,k==='p'?{p:String(x)}:(k==='t'?{t:String(x)}:null),lg);}
function setLeague(l){navTo(VRAC[NV.v]?NV.v:'matchs',null,l);}
window.addEventListener('popstate',function(e){if(OV){var f=OV;OV=null;f();}
var s=e.state;if(!s||!s.v||!VT[s.v]){try{history.replaceState(vCopie(NV),'');}catch(er){}return;}
if(navKey(s)===navKey(NV)){NV=s;return;}
YS[NV.i]=navY();NV=s;navDraw(YS[s.i]||0,'gld');});
window.addEventListener('pagehide',function(){YS[NV.i]=navY();try{sessionStorage.setItem('ys',JSON.stringify(YS));}catch(e){}});
function navInit(){try{history.scrollRestoration='manual';}catch(e){}try{YS=JSON.parse(sessionStorage.getItem('ys')||'{}')||{};}catch(e){YS={};}
var s=null;try{s=history.state;}catch(e){}
if(s&&s.v&&VT[s.v]&&(s.lg==='nhl'||LIGUES[s.lg])){NV=vCopie(s);delete NV.f;}else NV={lg:LG,v:'matchs',x:null,i:Date.now()*10,t:'matchs',d:0,p:''};
try{history.replaceState(vCopie(NV),'');}catch(e){}navDraw(YS[NV.i]||0);}
/* fenetre par-dessus la page (fiche, recherche, guide) : le bouton retour la ferme */
function ovOpen(f){if(OV){var o=OV;OV=f;o(1);return;}YS[NV.i]=navY();OVF=document.activeElement;OV=f;try{history.pushState(vCopie(NV,{f:1}),'');}catch(e){}}
function ovClose(){if(!OV)return;var f=OV;OV=null;f();if(OVF&&OVF.isConnected)try{OVF.focus({preventScroll:true});}catch(e){}OVF=null;try{history.back();}catch(e){}}
function ovBloque(on){document.body.classList.toggle('feuon',!!on);['.wrap','#bnav'].forEach(function(q){var e=document.querySelector(q);if(e)e.inert=!!on;});}
function feu(h,nom){ovOpen(feuFin);var d=document.getElementById('feu');d.innerHTML='<div class="mvo" data-ov="1"></div><div class="mfeu" role="dialog" aria-modal="true" aria-label="'+esc(nom||'')+'">'+h+'</div>';ovBloque(1);var b=d.querySelector('.mic');if(b)try{b.focus({preventScroll:true});}catch(e){}}
function feuFin(){document.getElementById('feu').innerHTML='';ovBloque(0);}
function vHd(t,s,l){return '<div class="mhd">'+(l||'')+'<div><b>'+t+'</b>'+(s?'<small>'+s+'</small>':'')+'</div><button class="mic" data-ov="1" aria-label="Fermer">'+vIc('x')+'</button></div>';}
function vLigues(){var F=[['l1','Ligue 1'],['liga','Liga'],['pl','Premier League'],['bl','Bundesliga'],['sa','Serie A'],['ucl','Coupes d’Europe']];
feu(vHd('Choisir une ligue')+'<h2>Hockey</h2><div class="mlgs">'+[['nhl','NHL'],['khl','KHL'],['liiga','Liiga']].map(function(z){return '<button data-lgv="'+z[0]+'" class="'+(z[0]===LG?'on':'')+'" aria-pressed="'+(z[0]===LG)+'">'+z[1]+'</button>';}).join('')+'</div><h2>Foot</h2><div class="mlgs">'+F.map(function(z){return '<a href="/foot/" data-lgf="'+z[0]+'">'+z[1]+'</a>';}).join('')+'</div>','Choisir une ligue');}
function vTete(){var e=document.getElementById('tl');if(!e)return;var h=VRAC[NV.v]?'<button class="mlig" data-lgs="1" aria-label="Changer de ligue, ligue actuelle : '+(LG==='nhl'?'NHL':ligNom())+'">'+(LG==='nhl'?'NHL':ligNom())+vIc('v')+'</button>':'<button class="mlig ret" data-ret="1">'+vIc('g')+esc(NV.d>0&&NV.p?NV.p:VT[NV.t])+'</button>';if(e._h!==h){e._h=h;e.innerHTML=h;}}
function vBas(){var D=LG==='nhl'?S:K,lv=!!(D&&(D.live||[]).some(function(m){return vEtat(m)==='L';})),B=document.querySelectorAll('#bnav [data-bn]');for(var i=0;i<B.length;i++){var k=B[i].getAttribute('data-bn'),on=k===NV.t;B[i].classList.toggle('on',on);if(on)B[i].setAttribute('aria-current','page');else B[i].removeAttribute('aria-current');B[i].classList.toggle('lv',k==='matchs'&&lv);if(on)document.getElementById('bnav').style.setProperty('--k',i);}}
function vPanne(){var n=document.getElementById('net');if(!n)return;var ko=LG==='nhl'?netFail>=3:kFail>=3;n.hidden=!ko;}

/* ---------- Matchs : un jour, une ligne par match ---------- */
var VJ={},HIER={},HIERR={};
function hierLoad(){var lg=LG,c=HIER[lg];if(HIERR[lg]||(c&&Date.now()-c.t<900000))return;HIERR[lg]=1;
jget('hier.json?lg='+lg+'&t='+Date.now(),45000).then(function(d){HIERR[lg]=0;var ok=d&&d.ok;HIER[lg]={t:ok?Date.now():Date.now()-840000,d:ok?d:(c&&c.d)||null,ko:!ok};if(LG===lg&&(NV.v==='matchs'||NV.v==='match'))prRe();}).catch(function(){HIERR[lg]=0;HIER[lg]={t:Date.now()-840000,d:c&&c.d||null,ko:1};if(LG===lg&&NV.v==='matchs')prRe();});}
function avSoon(){if(LG!=='nhl'||avSoon.t||(AV&&Date.now()-avT<1800000))return;avSoon.t=setTimeout(function(){avSoon.t=0;if(!avLoading)loadAvenir();},AV?0:1200);}
function vJours(){var n=S.night||'',A=vIso(0),V=vIso(-1),H=(HIER[LG]||{}),L=[],nl=LG==='nhl';
if(!H.d||(H.d.games||[]).length)L.push({k:'h',n:H.d?H.d.night:'',t:!H.d||H.d.night===V||H.d.night===vPlus(n||A,-1)?'Hier':dlabel(H.d.night),g:H.d?H.d.games:null});
L.push({k:'c',n:n,t:!n||n===A?(nl?'Ce soir':'Aujourd’hui'):(nl&&n===V&&new Date().getHours()<14?'Cette nuit':dlabel(n)),g:S.an||[]});
(nl?(AV||[]):(S.av||[])).forEach(function(d){if(d.date!==n&&(d.games||[]).length)L.push({k:d.date,n:d.date,t:dlabel(d.date),g:d.games});});return L;}
function vJour(L){var k=VJ[LG],r=null;L.forEach(function(j){if(j.k===k)r=j;});if(r)return r;L.forEach(function(j){if(!r&&j.k!=='h'&&j.g.length)r=j;});return r||L.filter(function(j){return j.k==='c';})[0];}
function vLv(a,j){return j==='h'?a.lv:(j==='c'?liveOf(a):null);}
function vFav(a){var p=Math.round(+a.pd);if(a.pd==null||isNaN(p))return null;var d=p>=50;return {d:d,p:d?p:100-p,c:d?a.dom:a.ext};}
function vFin(m){return /SO|TAB|WINNING|SHOOT/i.test(m.fin||'')||(+m.per===5&&!vSerie(m))?', tirs au but':(/OT|PROL|EXTENDED/i.test(m.fin||'')||+m.per>3?', prolongation':'');}
function vMt(a,j,n){var m=vLv(a,j),e=vEtat(m),f=vFav(a),k=a.ext+'@'+a.dom,h;
if(e==='L'){var p=f&&a.pd!=null?liveProba(a,m):NaN;h='<small class="mdi">'+(vPer(m.per,vSerie(a))||'En direct')+ckSpan(m,', ')+'</small><strong>'+m.se+' - '+m.sd+'</strong>'+(isNaN(p)?'':'<small>'+esc(vNom(p>=50?a.dom:a.ext))+' : '+vPc(p>=50?p:100-p)+' de chances de gagner</small>');}
else if(e==='F'){var g=f&&(+m.sd>+m.se)===f.d;h='<small>Terminé'+vFin(m)+'</small><strong>'+m.se+' - '+m.sd+'</strong>'+(f?'<small class="'+(g?'mok':'mko')+'">'+(g?'&#10003; Favori gagnant':'&#10007; Favori battu')+'</small><small>'+esc(vCourt(f.c))+', '+vPc(f.p)+'</small>':'');}
else h='<small>'+esc(a.heure||'')+'</small>'+(f?'<strong>'+vPc(f.p)+'</strong><b>'+esc(vNom(f.c))+'</b><small>favori</small>':'<strong>?</strong>')+(a.fz?'<small>calcul en cours</small>':'');
return '<li><button class="mmt'+(e==='L'?' dir':'')+(flashSet[k]?' but':'')+'" data-m="'+esc(n+'|'+k)+'">'+vCar(a.ext)+'<span class="mmi">'+(flashSet[k]?'<b class="mok">But !</b>':'')+h+(a.gtl?gtTag(a):'')+'</span>'+vCar(a.dom)+'</button></li>';}
/* la carte du jour : les donnees viennent du serveur (cartes.py), les % d'ici pour rester les memes que dans le match */
function vCarteJ(){var o=S.cj;if(!o)return '';var r=chFind(S,o.id),eq=r&&r.eq||o.eq,t=S.eq[eq]||{},p=r&&!r.p.ab&&r.p.point!=null?r.p:null,s,b='',bl='',dos='',m=r&&!r.jour?liveOf(r.a):null,e=vEtat(m),c=r&&e?vCompte(r.a,m,'c')(r.p):null;
if(p){b=p.point+'&nbsp;%';bl='point';s=esc(vNom(eq))+'<br>'+(r.dom?'contre ':'chez ')+esc(vCourt(r.opp))+(c?(c[0]||c[1]?' : '+vFait(c):''):', '+esc(r.jour?r.jour.slice(8,10)+'/'+r.jour.slice(5,7):r.a.heure||''));
dos='<div class="cj-q">'+VTYP.map(function(z){return '<div><b>'+vPc(p[z[0]])+'</b><small>'+z[1]+'</small></div>';}).join('')+'</div><p>'+(e==='F'?'Match terminé':(e==='L'?'Match en cours':vMaj(esc(vQuand(r.jour||S.night,r.a.heure)))))+(c&&(c[0]||c[1])?' : '+vFait(c):'')+'.</p>';}
else{if(o.but){b=o.but;bl='but'+(o.but>1?'s':'');}s=esc(vNom(eq));dos='<p style="margin-top:12px">'+(o.but?o.but+' but'+(o.but>1?'s':'')+' cette saison, parmi les meilleurs de la ligue. ':'')+(LG==='nhl'&&!AV?'Recherche de son prochain match…':'Pas de match prévu pour lui dans les prochains jours.')+'</p>';}
return carteJour({id:o.id,n:o.n,s:s,b:b,bl:bl,ph:o.ph,logo:t.logo,code:eq,c:vCo(eq),dos:dos,pg:o.pg,lien:'<button data-pid="'+esc(String(o.id))+'">Voir sa fiche</button>'});}
function vChoix(){proSync();var P=PRO;if(!P)return '<button class="card mcs" data-vv="tips"><span class="mg">Le choix du soir</span><span class="mg">Calcul en cours…</span></button>';
if(!P.ok||P.night!==S.night)return '';var o=pr3(P),z=o.filter(function(q){return q[0]==='Le plus sûr';})[0]||o[0];if(!z)return '';var x=z[1];
return '<button class="card mcs" data-vv="tips"><span class="mg">Le choix '+(LG==='nhl'?'du soir':'du jour')+'</span><span class="mli">'+vCar(x.eq,'p')+'<span class="mtx"><b>'+esc(x.n)+'</b><small>'+vPari(x)+(x.r?' · '+vRes(x.r):'')+'</small></span><span class="mpc">'+prP(x.pe)+'&nbsp;%</span></span></button>';}
function rJours(){loadPro();hierLoad();avSoon();var L=vJours(),J=vJour(L),g=J.g,h=vCarteJ()+vSeg('jo',J.k,L.map(function(j){return [j.k,vMaj(j.t)];}),' mjrs'),fin=J.k==='c'?vChoix():'';
if(!g)return h+'<p class="mvide">'+((HIER[LG]||{}).ko?'Les résultats d’hier ne sont pas disponibles pour le moment.':'Chargement des résultats…')+'</p>';
if(!g.length){var s=L.filter(function(j){return j.k!=='h'&&j.k!=='c';})[0];return h+'<p class="mvide">Pas de match '+(J.k==='c'?(LG==='nhl'?'ce soir':'aujourd’hui'):'ce jour-là')+'.</p>'+fin+(s?'<button class="mbt" data-jo="'+s.k+'">Voir les matchs du '+esc(dlong(s.n))+'</button>':'');}
var nu=LG==='nhl'&&prNuit(J.n);h+='<p class="mg">'+(nu?'Nuit du '+nu:vMaj(dlong(J.n)))+'</p>';
if(J.k==='h'){var F=g.filter(function(a){return vFav(a);}),ok=F.filter(function(a){return (+a.lv.sd>+a.lv.se)===vFav(a).d;}).length;if(F.length)h+='<p class="mg">Le favori a gagné '+ok+' fois sur '+F.length+'.</p>';}
var R={L:0,'':1,F:2};if(J.k==='c')g=g.map(function(a,i){return [R[vEtat(liveOf(a))],i,a];}).sort(function(p,q){return p[0]-q[0]||p[1]-q[1];}).map(function(z){return z[2];});
return h+'<ul class="mga">'+g.map(function(a){return vMt(a,J.k,J.n);}).join('')+'</ul>'+fin;}

/* ---------- la page d'un match ---------- */
var VMO='j',VTY='point',VTOUT=0,VMK='';
var VTYP=[['but','But','b'],['passe','Passe','a'],['point','Point','p'],['p2','2 pts +','2']];
function vTrouve(k){k=String(k||'');var n=k.split('|')[0],c=k.split('|')[1]||'',r=null,r0=null;vJours().forEach(function(j){(j.g||[]).forEach(function(a){if(a.ext+'@'+a.dom!==c)return;var o={a:a,j:j.k,n:j.n,m:vLv(a,j.k)};if(j.n===n)r=r||o;else r0=r0||o;});});return r||r0;}
function vCompte(a,m,j){var C={};if(j!=='h'&&m)(m.goals||[]).forEach(function(g){var p=function(id,k){if(id==null||id==='')return;var z=C[id]||(C[id]=[0,0]);z[k]++;};p(g.id,0);(g.aid||[]).forEach(function(i){p(i,1);});});return function(p){if(j==='h')return [+p.g||0,+p.a||0];return C[p.id]||[0,0];};}
function vOk(t,c){return t==='but'?c[0]>0:(t==='passe'?c[1]>0:(t==='point'?c[0]+c[1]>0:c[0]+c[1]>1));}
function vFait(c){return [c[0]?c[0]+' but'+(c[0]>1?'s':''):'',c[1]?c[1]+' passe'+(c[1]>1?'s':''):''].filter(Boolean).join(', ');}
function vPos(p){return /^d/i.test(p.poste||'')?'Défenseur':(p.poste?'Attaquant':'');}
function vJl(p,eq,X,s){var c=X.c(p),ok=vOk(VTY,c),e=X.e,q=p[VTY],t;
if(ok)t='<span class="mok">&#10003; '+vFait(c)+'</span>';else if(e==='F')t=X.j==='h'&&p.jou===0?'N’a pas joué':'Pas réussi';
else t=[esc(vCourt(eq)),s||(vPos(p)),p.pj!=null&&p.pj<90&&!s?'pas sûr de jouer':''].filter(Boolean).join(' · ');
return '<li><button class="mjo'+(ok?' ok':'')+'" data-pid="'+esc(String(p.id))+'">'+vTete2(p.id,eq,'v')+'<b>'+esc(p.nom)+(p._pe?' <span aria-label="pépite">&#128142;</span>':'')+'</b><small>'+t+'</small><span class="mpc">'+vPc(q)+'</span></button></li>';}
function vJoueurs(a,X){var L=[],A=[],P=[],b={but:'b',passe:'a',point:'p'}[VTY],bi={but:1,passe:2,point:4}[VTY]||0,I={},h;
[['je','jxe',a.ext,'e'],['jd','jxd',a.dom,'d']].forEach(function(z){(a[z[0]]||[]).forEach(function(p){I[p.id]=[p,z[2]];if(p[VTY]!=null&&!p.ab)L.push([p,z[2]]);});(a[z[1]]||[]).forEach(function(p){I[p.id]=I[p.id]||[p,z[2]];if(p[VTY]!=null&&!p.ab)A.push([p,z[2]]);});
var q=b&&a.pep&&a.pep[z[3]]&&a.pep[z[3]][b];if(q)P.push(String(q.id));});
if(X.j==='h'&&bi)L.forEach(function(z){if((+z[0].pep||0)&bi)P.push(String(z[0].id));});
var tri=function(p,q){return (q[0][VTY]-p[0][VTY])||((q[0].point||0)-(p[0].point||0));};L.sort(tri);A.sort(tri);
h=vSeg('ty',VTY,VTYP.map(function(t){return [t[0],t[1]];}),' mty');
if(!L.length)return h+'<p class="mvide">'+(X.j==='h'?'Les % des joueurs n’ont pas été gardés pour ce match.':'Les % des joueurs arrivent un peu avant le match.')+'</p>';
var n=VTOUT?L.length:8,V=L.slice(0,n);h+='<ul class="mul mgr">'+V.map(function(z){return vJl(z[0],z[1],X);}).join('')+'</ul>';
var W=P.filter(function(i){return I[i]&&(VTOUT||!V.some(function(z){return String(z[0].id)===i;}));});
if(!VTOUT&&L.length+A.length>8)h+='<button class="mpl" data-tout="1">Voir tous les joueurs</button>';
if(W.length)h+='<h2>Pépites &#128142;</h2><p class="mg">Petit %, mais une vraie occasion'+(X.e==='F'?'':' ce soir')+'.</p><ul class="mul mgr">'+W.map(function(i){return vJl(I[i][0],I[i][1],X);}).join('')+'</ul>';
if(VTOUT&&A.length)h+='<h2>S’ils jouent</h2><p class="mg">Pas prévus pour ce match.</p><ul class="mul mgr">'+A.map(function(z){return vJl(z[0],z[1],X,'pas prévu');}).join('')+'</ul>';
return h+(X.e==='F'?'':'<p class="mg mb">Le % vaut si le joueur est sur la glace. Touche un joueur pour voir le détail.</p>');}
function vGar(g){return g?esc(g.nom)+(g.arret?' <span class="mg">'+(g.arret<=1?svf(g.arret):esc(g.arret))+'</span>':'')+(g.p!=null&&g.p<80?' <span class="mg">(à confirmer)</span>':''):'?';}
function vMatch(a,X){var h='',m=X.m,e=X.e,E=S.eq[a.ext]||{},D=S.eq[a.dom]||{},R=[],s=a.sc&&a.sc[0],n1=function(v){return fjN((+v).toFixed(1));};
if(m&&(m.goals||[]).length)h+='<h2>Les buts</h2><ul class="mul">'+m.goals.map(function(g){var P=(g.a||[]).filter(Boolean),t=vPer(g.per,vSerie(a));return '<li><button class="mli"'+(g.id!=null&&g.id!==''?' data-pid="'+esc(String(g.id))+'"':'')+'>'+vLogo(g.eq)+'<span class="mtx"><b>'+esc(g.j)+'</b><small>'+(t||'Période '+esc(g.per))+(g.t&&t!=='Tirs au but'?', '+esc(g.t):'')+(P.length?'<br>Passe'+(P.length>1?'s':'')+' : '+P.map(esc).join(', '):'')+'</small></span></button></li>';}).join('')+'</ul>';
else if(e)h+='<p class="mg">'+(e==='L'?'Pas encore de but.':'Le détail des buts n’est pas disponible.')+'</p>';
if(s&&!e)R.push(['Score le plus probable',s.e+' - '+s.d+' <span class="mg">('+fjN(vPc(s.p))+')</span>']);
if(a.xe!=null&&a.xd!=null)R.push(['Buts prévus',n1(a.xe)+' et '+n1(a.xd)]);
if(a.ge||a.gd)R.push(['Gardiens probables',vGar(a.ge)+'<br>'+vGar(a.gd)]);
if(E.pts!=null&&D.pts!=null)R.push(['Points au classement',E.pts+' et '+D.pts]);
if(E.l10v!=null&&D.l10v!=null)R.push(['Victoires sur les 10 derniers',E.l10v+' et '+D.l10v]);
if(R.length)h+=(h?'<h2>Les équipes</h2>':'')+'<ul class="mul">'+R.map(function(r){return vRow(r[0],r[1]);}).join('')+'</ul><div class="mdeux">'+[a.ext,a.dom].map(function(c){return '<button class="mbt" data-team="'+esc(c)+'">Voir '+esc(vNom(c))+'</button>';}).join('')+'</div>';
if(a.rq&&e!=='F')h+=vPli('rq'+a.ext+a.dom,'Le risque sur le favori','Risque '+(RQN[a.rq.nv]||''),function(){return rqHtml(a);});
if(a.id&&X.j!=='h'){var k=fiabLg()+'|'+a.id;h+=vPli('cmp|'+k,'Compositions et blessés','Officielles dès leur annonce',function(){return '<div data-cmpp="'+k+'">'+cmpHtml(cmpData[k])+'</div>';});}
return h;}
function rMatch(){var k=(NV.x||{}).m,z=vTrouve(k);if(VMK!==k){VMK=k;VMO='j';VTY='point';VTOUT=0;}
if(!z){hierLoad();if(LG==='nhl'&&!AV){avSoon();return '<p class="mvide">Chargement du match…</p>';}return '<p class="mvide">'+(HIER[LG]?'Ce match n’est plus affiché.':'Chargement du match…')+'</p>';}
var a=z.a,m=z.m,e=vEtat(m),f=vFav(a),pd=f?Math.round(a.pd):null,p=e==='L'&&f?liveProba(a,m):NaN,q=isNaN(p)?pd:p,X={m:m,e:e,j:z.j,c:vCompte(a,m,z.j)};
var h='<div class="mdc"><div class="mdu"><button data-team="'+esc(a.ext)+'">'+vCar(a.ext,'g')+'<b>'+esc(vNom(a.ext))+'</b></button><div><strong>'+(e?m.se+' - '+m.sd:esc(a.heure||''))+'</strong><small>'+(e==='L'?'<span class="mdi">'+(vPer(m.per,vSerie(a))||'En direct')+'</span>'+ckSpan(m,'<br>'):(e==='F'?'Terminé'+vFin(m):(LG==='nhl'&&prNuit(z.n)?'Nuit du '+prNuit(z.n):esc(dlabel(z.n)))))+'</small></div><button data-team="'+esc(a.dom)+'">'+vCar(a.dom,'g')+'<b>'+esc(vNom(a.dom))+'</b></button></div>';
if(a.gtl)h+='<p class="mce">'+gtTag(a)+(a.gts?' <span class="mg">'+esc(a.gts)+'</span>':'')+'</p>'+gtNote(a);
if(q!=null){var d=q>=50;h+='<div class="mba"><i class="'+(d?'':'f')+'" style="width:'+(100-q)+'%"></i><i class="'+(d?'f':'')+'" style="width:'+q+'%"></i></div><div class="mbl"><span class="'+(d?'':'f')+'">'+vPc(100-q)+'</span><span>'+(e==='F'?'annoncé avant le match':'chances de gagner')+'</span><span class="'+(d?'f':'')+'">'+vPc(q)+'</span></div>';
if(e==='L'&&!isNaN(p)&&p!==pd)h+='<p class="mce mg">Avant le match : '+esc(vNom(f.c))+' '+vPc(f.p)+'</p>';
if(e==='F'){var g=(+m.sd>+m.se)===f.d;h+='<p class="mce"><span class="'+(g?'mok':'mko')+'">'+(g?'&#10003; Favori gagnant':'&#10007; Favori battu')+'</span></p>';}}
return h+'</div>'+vSeg('mo',VMO,[['j','Joueurs'],['m','Le match']],' msp')+(VMO==='j'?vJoueurs(a,X):vMatch(a,X));}

/* ---------- la fiche rapide d'un joueur ---------- */
function vJou(id){id=String(id);if(NV.v==='joueurs'){navTo('joueurs',{p:id});return;}
withLg(LG,function(){var r=null,z=NV.v==='match'?vTrouve((NV.x||{}).m):null;
if(z){[['jd',z.a.dom,z.a.ext,1],['je',z.a.ext,z.a.dom,0],['jxd',z.a.dom,z.a.ext,1],['jxe',z.a.ext,z.a.dom,0]].forEach(function(t){(z.a[t[0]]||[]).forEach(function(p){if(!r&&String(p.id)===id)r={p:p,a:z.a,eq:t[1],opp:t[2],dom:t[3],m:z.m,j:z.j,jour:z.j==='c'?'':z.n};});});}
if(!r){r=chFind(S,id);if(r&&r.vx)r=null;}
if(!r){navTo('joueurs',{p:id});return;}
var p=r.p,a=r.a,e=vEtat(r.m||(r.jour?null:liveOf(a))),nx=((a&&a.nx)||{})[r.dom?'d':'e']||{},h='',m=r.m||(r.jour?null:liveOf(a)),c=vCompte(a,m,r.j||'c')(p),q=function(v){return p[v]==null?'–':p[v]+'&nbsp;%';};
h+=vHd(esc(p.nom),esc(vNom(r.eq))+(vPos(p)?' · '+vPos(p):''),vTete2(id,r.eq,'v'));
h+='<p class="mg">'+(r.dom?'Contre ':'Chez ')+esc(vNom(r.opp))+(e==='F'?', match terminé':(e==='L'?', match en cours':', '+esc(r.jour?vQuand(r.jour,a.heure):a.heure||'')))+'</p>';
if(p.ab)h+='<p class="mav">Absent'+(p.bl?' : '+esc(p.bl):'')+'.</p>';
else h+='<div class="mq">'+VTYP.map(function(t){var o=e&&vOk(t[0],c);return '<div><b>'+q(t[0])+'</b><small>'+(o?'<span class="mok">&#10003; '+t[1]+'</span>':t[1])+'</small></div>';}).join('')+'</div>';
if(e&&(c[0]||c[1]))h+='<p class="mok">&#10003; '+vFait(c)+(e==='L'?' pour l’instant':'')+'</p>';else if(e==='F')h+='<p class="mg">'+(p.jou===0?'Il n’a pas joué.':'Ni but, ni passe.')+'</p>';
if(!p.ab&&e!=='F'){if(p.pj!=null&&p.pj<90)h+='<p class="mav">Pas sûr de jouer : '+Math.round(p.pj)+'&nbsp;% de chances d’être sur la glace.</p>';
if(p.cf!=null)h+='<p class="mg">'+cfDots(p.cf)+' Confiance '+CFL[p.cf]+((p.cfr||[]).length&&CFR[p.cfr[0]]?' : '+CFR[p.cfr[0]]:'')+'</p>';
var N=a.nc?NCL:FXL,F=(p.fx||[]).map(function(z){return [N[z[0]]||'',Math.round((z[3]-1)*100)];}).filter(function(z){return z[0]&&z[1];}).sort(function(x,y){return Math.abs(y[1])-Math.abs(x[1]);}).slice(0,5);
if(F.length)h+='<h2>Ce qui change ses chances de point</h2><ul class="mul">'+F.map(function(z){return '<li><div class="mli bas"><span class="mtx">'+z[0]+'</span><b class="'+(z[1]>0?'mok':'mko')+'">'+(z[1]>0?'+':'&minus;')+Math.abs(z[1])+'&nbsp;%</b></div></li>';}).join('')+'</ul>';}
h+='<div class="mac"><button class="mbt p" data-fic="'+esc(id)+'">Voir sa fiche complète</button>'+faT(id,{n:p.nom,t:r.eq})+'</div>';feu(h,p.nom);});}

/* ---------- la fiche complete, en 2 ou 3 parties ---------- */
var VFI='c',VFIN='<p class="mvide">Pas de match prévu pour le moment.</p>';
function vFiche(id,p,D,corps,duel){var c=chSoir(D,id),L=[['c','Ses chances']];if(vFiche.id!==id){vFiche.id=id;VFI=c||duel&&!AV?'c':'s';}if(duel)L.push(['d','Face-à-face']);else if(VFI==='d')VFI='c';L.push(['s','Sa saison']);
var e=document.getElementById(duel?'pd':'kpd');if(e)e.className='fi-'+VFI;var q=p.pos?KPOSL[p.pos]||'':posfr(p.p||'',1),t=D&&D.eq&&D.eq[p.t]||{};
return '<h1>'+esc(p.n)+'</h1><p class="mg">'+[esc(p.tn||p.teamn||t.nom||p.t||''),q].filter(Boolean).join(' · ')+'</p><div class="mfa">'+faT(id,p)+'</div>'+vSeg('fi',VFI,L)+'<div class="fs fs-c">'+(c||VFIN)+'</div>'+(duel?'<div class="fs fs-d"><div id="duel"></div></div>':'')+'<div class="fs fs-s">'+corps+'</div>';}

/* ---------- Pronos ---------- */
var VPR='c',PRX={},VPLU={};
function vPari(x){return {b:'Marque un but',a:'Fait une passe',p:'Fait au moins 1 point','2':'Fait 2 points ou plus',db:'L’un des deux marque',v:'Résultat de l’équipe'}[x.k]||esc(PRML[x.k]||x.k||'');}
function vRes(r){return r==='g'?'<span class="mok">&#10003; Passé</span>':(r==='p'?'<span class="mko">&#10007; Raté</span>':(r==='r'?'Remboursé':''));}
function vQui(x){return x.k==='db'&&x.nn?x.nn.map(esc).join(' ou '):(x.k==='dc'||x.k==='v'?prTx(prWho(x)):esc(x.n||'?'));}
function vPl(x,s,g){var k=x.mid+'|'+x.pid+'|'+x.k;PRX[k]=x;return vLi('data-prx="'+esc(k)+'"',g&&x.k!=='db'&&x.k!=='dc'&&x.k!=='v'?vTete2(x.pid,x.eq,'v'):vCar(x.eq,'p'),vQui(x)+(x.pep?' <span aria-label="pépite">&#128142;</span>':''),(s?s+'<br>':'')+vPari(x)+' · '+prP(x.pe)+'&nbsp;%'+(x.r?' · '+vRes(x.r):''),'<span class="mco">'+prC(x.c)+'<small>cote</small></span>');}
function vPariF(k){var x=PRX[k];if(!x)return;withLg(LG,function(){var w=x.why||[],h=vHd(vQui(x),vPari(x),vLogo(x.eq));
h+='<p class="mg">'+prMatch(x)+'</p><div class="mq d"><div><b>'+prP(x.pe)+'&nbsp;%</b><small>de chances</small></div><div><b>'+prC(x.c)+'</b><small>'+prCt(x)+'</small></div></div>'+(x.r?'<p>'+vRes(x.r)+'</p>':'')+(prFl(x)||prNv(x)?'<p>'+prFl(x)+prNv(x)+'</p>':'')+prPaye(x);
if(w.length)h+='<h2>Pourquoi lui</h2><ul class="mpu">'+w.map(function(s){return '<li>'+esc(s)+'</li>';}).join('')+'</ul>';
var J=x.k==='db'&&x.p2?x.p2.map(function(p,i){return [p,(x.nn||[])[i]];}):(x.k==='v'||x.k==='dc'?[]:[[x.pid,x.n]]);
h+='<div class="mac">'+J.map(function(z){return '<button class="mbt" data-pid="'+esc(String(z[0]))+'">Voir '+(J.length>1?esc(z[1]||'le joueur'):'toutes ses chances')+'</button>';}).join('')+'</div>';feu(h,x.n);});}
function vNote(P){var u=P.ub,t=P.fige?'Figés depuis le début du 1er match'+(P.h0?' ('+esc(P.h0)+')':'')+'.':'Mis à jour jusqu’au 1er match'+(P.h0?' ('+esc(P.h0)+')':'')+'.';
return '<p class="mg">'+(P.ubna?'Cotes estimées : Unibet n’en propose pas sur les joueurs '+esc(ligNom())+'.':(prTous(P).some(function(z){return z[0].ub;})?'Cotes Unibet quand elles existent, sinon estimées.':'Cotes estimées'+(u&&u.on&&!P.fige?', en attendant celles d’Unibet':'')+'.'))+' '+t+'</p>';}
var VJEU='<p class="mg mb">Même le plus sûr rate environ 1 fois sur 4. Ne mise que ce que tu peux perdre. Interdit aux moins de 18 ans. Aide : 09&nbsp;74&nbsp;75&nbsp;13&nbsp;13 (appel non surtaxé).</p>';
function rTips(){loadPro();var P=PRO,kl=prKl(),h;
if(!P)return '<h1>Pronos</h1><p class="mvide">Calcul des pronos…</p>';if(!P.ok)return '<h1>Pronos</h1><p class="mvide">Pronos indisponibles pour le moment. Réessaie dans un instant.</p>';
var n=0;prTous(P).forEach(function(){n++;});
h='<h1>'+(P.night?vMaj(dlong(P.night)):'Pronos')+'</h1>';
if(!n&&!tkN(P))return h+'<p class="mvide">Pas de prono pour l’instant. Ils arrivent dès que les prochains matchs sont au programme.</p>';
h+=vNote(P)+vSeg('pr',VPR,[['c','3 choix'],['j','Joueurs'],['t','Tickets'],['g','Pépites']],' msp');
if(VPR==='c'){var o=pr3(P),tk=tkUn(P);h+='<ul class="mul mch3">'+o.map(function(z){return vPl(z[1],'<span class="mfg">'+z[0]+'</span>',1);}).join('')+
(tk?vLi('data-pr="t"','<span class="mec v tkx">&times;'+(tk.legs||[]).length+'</span>','Le petit ticket',(tk.legs||[]).length+' paris · '+tkCh(tk)+(tk.r?' · '+vRes(tk.r):''),'<span class="mco">'+prC(tk.c)+'<small>cote</small></span>'):'')+'</ul>'+prVerdict(P)+vPli('how','Comment le site choisit','',function(){return '<p class="mg">Le site part de ses propres %'+(P.tbr?', vérifiés en rejouant d’anciens matchs':' et de ce qui passe vraiment dans les matchs déjà suivis')+'. Il écarte les joueurs pas sûrs de jouer.'+(kl?'':' Quand Unibet a ouvert ses paris, il fait la moyenne entre son % et celui que suppose la cote.')+' Puis il garde le meilleur rapport entre la chance et la cote.</p>';})+VJEU;}
if(VPR==='j'){(P.sec||[]).forEach(function(s){var L=s.p||[];if(!L.length||s.k==='pep')return;var t=VPLU[s.k]?L.length:3;h+='<h2>'+esc(s.g==='cotes'?'Grosse cote, '+s.b:s.t)+'</h2>'+(s.s?'<p class="mg">'+vMaj(esc(s.s))+'</p>':'')+'<ul class="mul">'+L.slice(0,t).map(function(x){return vPl(x);}).join('')+'</ul>'+(L.length>3?'<button class="mpl" data-vplu="'+esc(s.k)+'">'+(VPLU[s.k]?'En voir moins':L.length===4?'Voir 1 autre':'Voir les '+(L.length-3)+' autres')+'</button>':'');});}
if(VPR==='t')h+=(tkBloc(P)||'<p class="mvide">Pas de ticket pour ces matchs.</p>').replace('<h2 id="tk">Les tickets</h2>','')+'<p class="mg mb">Un ticket fun ne passe presque jamais : mise toujours très petit. Interdit aux moins de 18 ans. Aide : 09&nbsp;74&nbsp;75&nbsp;13&nbsp;13.</p>';
if(VPR==='g'){var G=[];(P.sec||[]).forEach(function(s){if(s.k==='pep')G=G.concat(s.p||[]);});h+='<p class="mg">Petit %, mais une vraie occasion '+(kl?'dans ce match':'ce soir')+'. Plus risqué.</p>'+(G.length?'<ul class="mul">'+G.map(function(x){return vPl(x);}).join('')+'</ul>':'<p class="mvide">Pas de pépite à jouer dans ces matchs.</p>')+peHtml();}
return h;}

/* ---------- Bilan ---------- */
var VBI={};
function vBl(k,t,s,p,f){VBI[k]=f;return vLi('data-bi="'+k+'"','',t,s,'<span class="mpc g">'+(p==null?'–':p+'&nbsp;%')+'</span>');}
function rBilan(){loadPro();peLit();var lg=LG;if(FIAB[lg]===undefined)loadFiab(lg);var P=PRO,B=P&&P.bil||{},s=B.s||{},n=B.nuits||0,F=FIAB[lg],x=typeof PEB!=='undefined'&&PEB&&PEB.l&&PEB.l[lg],v=x&&x.v&&x.v[0]?x.v:null,pct=function(a,b){return b?Math.round(100*a/b):null;};
var h='<h1>Ce qui est vraiment passé</h1><p class="mg">'+(!P?'Chargement…':n?(B.vieux?'Ancien calcul : ':'')+n+' '+prJourMot(n)+' de pronos comptée'+(n>1?'s':'')+'. Touche une ligne pour le détail.':'Le bilan démarre après la première '+prJourMot(1)+' de matchs.')+'</p><ul class="mul">';
h+=vBl('p','Pronos du site',s.n?s.g+' sur '+s.n:'Rien de terminé pour l’instant',pct(s.g,s.n),function(){return prBil(B).replace(/^<h2>[^<]*<\/h2>/,'');});
h+=vBl('g','Pépites &#128142;',v?v[1]+' sur '+v[0]:(x&&x.r&&x.r[0]?tkMil(x.r[1])+' sur '+tkMil(x.r[0])+' en rejouant d’anciens matchs':'Rien de terminé pour l’instant'),v?pct(v[1],v[0]):(x&&x.r?pct(x.r[1],x.r[0]):null),function(){return peHtml()||'<p class="mg">Les premières arrivent après la prochaine soirée.</p>';});
h+=vBl('f','Favoris gagnants',F&&F.n?Math.round(F.n*F.taux/100)+' sur '+F.n:(F===undefined?'Chargement…':'Rien de terminé pour l’instant'),F&&F.n?Math.round(F.taux):null,function(){return fiabHtml();});
var T=[['ts','Tickets sécurité'],['tf','Tickets fun']],vu=0;T.forEach(function(z){var b=B[z[0]];if(b&&b.n)vu=1;});
if(vu)T.forEach(function(z){var b=B[z[0]]||{};h+=vBl(z[0],z[1],b.n?b.g+' sur '+b.n:'Rien de terminé pour l’instant',pct(b.g,b.n),function(){return '<div class="card pr-bil"><div class="pr-bs">'+tkBil(B)+'</div></div>';});});
else{var a=0,g=0;TKA.concat(['tpp']).forEach(function(k){var b=B[k];if(b){a+=b.n||0;g+=b.g||0;}});h+=vBl('t','Tickets',a?g+' sur '+a+' (ancienne formule)':'Rien de terminé pour l’instant',pct(g,a),function(){return a?'<div class="card pr-bil"><div class="pr-bs">'+tkBil(B)+'</div></div>':'<p class="mg">Les premiers tickets seront comptés après la prochaine soirée.</p>';});}
h+='</ul>'+(typeof CA!=='undefined'&&CA?caHtml():'')+'<h2>Pour vérifier</h2><ul class="mul">'+vLi('data-vv="fiab"','','Les % sont-ils justes ?','Ce que le site annonce, et ce qui arrive');
if(P&&P.ok&&P.tb)h+=vLi('data-bi="tb"','','Pari par pari','Buteur, passeur, point : annoncé et arrivé');VBI.tb=function(){return (P.tbr?'':prRr(P))+prTb(P);};
return h+vLn('/pepites'+(x?'#'+lg:''),'Toutes les pépites passées','Soir après soir')+'</ul>';}
var VBT={p:'Pronos du site',g:'Pépites',f:'Favoris',ts:'Tickets',tf:'Tickets',t:'Tickets',tb:'Pari par pari'};

/* ---------- Plus ---------- */
function rMes(){return '<h1>Mes joueurs et alertes</h1>'+(typeof FA!=='undefined'&&FA?faHtml().replace('<h2>Mes joueurs</h2>',''):'')+'<button class="mbt" data-vv="joueurs">Chercher un joueur</button>';}
function rPlus(){var c=document.body.classList.contains('calme'),n=typeof DMN!=='undefined'?DMN:0,ad=typeof ME!=='undefined'&&ME&&ME.admin,L=function(v,b,s){return vLi('data-vv="'+v+'"','',b,s);};
return '<h1>Plus</h1><ul class="mul">'+L('mes','Mes joueurs et alertes','Être prévenu quand il marque')+L('paris','Pronos entre amis',ME?'Connecté : '+esc(ME.name):'Avec un compte gratuit')+'</ul>'+
'<h2>Chercher</h2><ul class="mul">'+L('joueurs','Joueurs')+L('equipes','Équipes')+L('class','Classement')+'</ul>'+
'<h2>Aide</h2><ul class="mul">'+vLi('data-guide="1"','','Comprendre les %','En 2 minutes')+L('fiab','Les % sont-ils justes ?')+vLn('/demande',ad?'Demandes reçues':'Demande à l’admin',n?'<span class="mok">'+n+' nouveau'+(n>1?'x':'')+' message'+(n>1?'s':'')+'</span>':'')+vLn('/mentions','Mentions légales')+'</ul>'+
'<h2>Réglages</h2><ul class="mul">'+vLi('data-calme="1" role="switch" aria-checked="'+c+'"','','Mode fluide','Moins d’animations, pour un téléphone lent','<span class="mint'+(c?' on':'')+'"></span>')+vLi('data-reload="1"','','Actualiser le site','','')+'</ul><p class="mg mb">Foot : touche le nom de la ligue, tout en haut.</p>';}

/* ---------- une seule fonction qui dessine la page demandee ---------- */
function rVue(v){return v==='matchs'?rJours():v==='match'?rMatch():v==='tips'?rTips():v==='bilan'?rBilan():v==='plus'?rPlus():v==='mes'?rMes():v==='fiab'?rFiab():null;}
/* redessine sans bouger ce qu'on est en train de lire */
function vPose(c,h,anim){if(!anim&&c._h===h&&c._v===NV.v&&c.firstChild)return;var j=c.querySelector('.mjrs'),x=j?j.scrollLeft:0,a=document.activeElement,B=null,i=-1,n=0;
if(!anim&&a&&a!==document.body&&c.contains(a)){B=c.querySelectorAll('button,a,input,summary');n=B.length;for(i=n-1;i>=0;i--)if(B[i]===a)break;}
var ra=arriveFin(c);if(anim)c.innerHTML=h;else keepY(c,function(){c.innerHTML=h;});c._h=h;c._v=NV.v;
if(i>=0){B=c.querySelectorAll('button,a,input,summary');if(B.length===n&&B[i])try{B[i].focus({preventScroll:true});}catch(e){}}
j=c.querySelector('.mjrs');if(j){if(anim){var o=j.querySelector('.on');if(o)j.scrollLeft=o.offsetLeft-(j.clientWidth-o.offsetWidth)/2;}else j.scrollLeft=x;}
if(anim||VDI)arrive(c,anim?VAN:'anim');else if(ra)arrive(c,ra);VDI=0;}
/* VDI : on vient de changer de jour ou de choix, les cartes sont redistribuees */
var VDI=0;

/* ---------- ce qu'on touche ---------- */
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;var b;
if(t.closest('[data-fa]')||t.closest('[data-fac]'))return;
if(t.closest('[data-ov]')){ovClose();return;}
if((b=t.closest('#bnav [data-bn]'))){navTo(b.getAttribute('data-bn'));return;}
if(t.closest('[data-ret]')){navRet();return;}
if(t.closest('[data-lgs]')){vLigues();return;}
if((b=t.closest('[data-lgv]'))){if(b.getAttribute('data-lgv')===LG)ovClose();else setLeague(b.getAttribute('data-lgv'));return;}
if((b=t.closest('[data-lgf]'))){try{localStorage.setItem('ftlg',b.getAttribute('data-lgf'));}catch(er){}return;}
if(t.closest('#sxo')){sxOuvre();return;}
if(t.closest('#accb')){navTo('paris');return;}
if((b=t.closest('[data-fic]'))){navTo('joueurs',{p:b.getAttribute('data-fic')});return;}
if((b=t.closest('[data-pid]'))){if(b.closest('.vcard'))return;vJou(b.getAttribute('data-pid'));return;}
if((b=t.closest('[data-team]'))){navTo('equipes',{t:b.getAttribute('data-team')});return;}
if((b=t.closest('[data-m]'))){navTo('match',{m:b.getAttribute('data-m')});return;}
if((b=t.closest('[data-vv]'))){navTo(b.getAttribute('data-vv'));return;}
if((b=t.closest('[data-prx]'))){vPariF(b.getAttribute('data-prx'));return;}
if((b=t.closest('[data-bi]'))){var k=b.getAttribute('data-bi');if(VBI[k])feu(vHd(VBT[k]||'')+withLg(LG,VBI[k]),VBT[k]);return;}
if((b=t.closest('[data-jo]'))){VJ[LG]=b.getAttribute('data-jo');VDI=1;prRe();if(navY()>60)window.scrollTo(0,0);return;}
if((b=t.closest('[data-mo]'))){VMO=b.getAttribute('data-mo');VDI=1;prRe();return;}
if((b=t.closest('[data-ty]'))){VTY=b.getAttribute('data-ty');VDI=1;prRe();return;}
if((b=t.closest('[data-fi]'))){VFI=b.getAttribute('data-fi');var g=b.closest('#pd,#kpd');if(g){g.className='fi-'+VFI;[].forEach.call(g.querySelectorAll('[data-fi]'),function(z){var o=z===b;z.classList.toggle('on',o);z.setAttribute('aria-pressed',o);});}return;}
if(t.closest('[data-tout]')){VTOUT=1;prRe();return;}
if((b=t.closest('[data-pr]'))){VPR=b.getAttribute('data-pr');VDI=1;prRe();return;}
if((b=t.closest('[data-vplu]'))){var z=b.getAttribute('data-vplu');if(VPLU[z])delete VPLU[z];else VPLU[z]=1;prRe();return;}
if(t.closest('[data-calme]')){var on=!document.body.classList.contains('calme');document.body.classList.toggle('calme',on);try{localStorage.setItem('calme',on?'1':'0');}catch(er){}prRe();return;}
if(t.closest('[data-reload]')){location.reload();return;}});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&OV&&!document.getElementById('caf'))ovClose();});
try{if(localStorage.getItem('calme')==='1')document.body.classList.add('calme');}catch(e){}
'''
CSS = r"""
/* ---------- les pages ---------- */
body{font-size:16px}
h1,h2{font-family:var(--ft);font-weight:900;text-transform:uppercase;letter-spacing:0;color:var(--fg)}
h1{margin:4px 0 8px;font-size:36px;line-height:.95}h2{margin:26px 0 10px;font-size:27px;line-height:1}
.card,.mfeu .card{margin-bottom:16px;padding:16px;border:0}.gd-m{margin:0;padding-left:18px}.gd-m li{margin:8px 0}.gd{z-index:75}.foot{margin-top:32px}
.topbar{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:4px;height:var(--top);margin:0 -16px;padding:0 8px 0 16px;background:var(--bg) var(--pts) 0 0/14px 14px}
body.lig #content{display:none}@media (max-width:389px){.topbar{margin:0 -10px}}
#tl{flex:1;min-width:0}.mlig{display:flex;align-items:center;gap:8px;max-width:100%;min-height:44px;padding:0;border:0;background:none;color:var(--fg);font:900 32px/1 var(--ft);text-transform:uppercase}.mlig svg{flex:none;width:20px}.mlig.ret{gap:4px;margin-left:-6px;font-size:27px}.mlig.ret svg{width:24px}
.mic,.accb{flex:none;display:grid;place-items:center;width:44px;height:44px;padding:0;border:0;border-radius:12px;background:none;color:var(--fg)}
.mic svg,.accb svg,.mlig svg,.mch svg{fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}.mic svg,.accb svg{width:23px}.accb.on{color:var(--acc2)}
#net{margin:0 0 12px;padding:12px 14px;border-radius:12px;background:#1c1a3a;color:#fff;font-size:15px}
/* la page arrive : les cartes sont distribuees une par une */
.anim .mga>li,.anim .mgr>li,.anim .tk-d,.anim .mch3>li,.glg .mgr>li{animation:dist .42s cubic-bezier(.2,1.35,.4,1) backwards}
.mga>li:nth-child(2),.mgr>li:nth-child(2),.mch3>li:nth-child(2),.tk-d:nth-of-type(2){animation-delay:.06s!important}.mga>li:nth-child(3),.mgr>li:nth-child(3),.mch3>li:nth-child(3),.tk-d:nth-of-type(3){animation-delay:.12s!important}.mga>li:nth-child(4),.mgr>li:nth-child(4),.mch3>li:nth-child(4){animation-delay:.18s!important}.mga>li:nth-child(n+5),.mgr>li:nth-child(5){animation-delay:.24s!important}.mgr>li:nth-child(n+6){animation-delay:.3s!important}
/* barre du bas : une carte rouge glisse sous l'onglet choisi */
.bnav{--k:0;position:fixed;z-index:60;bottom:0;left:50%;transform:translateX(-50%);display:grid;grid-template-columns:repeat(4,1fr);width:100%;max-width:560px;padding-bottom:env(safe-area-inset-bottom);background:#fff;box-shadow:0 -3px 0 #1c1a3a1f}
.bnav::before{content:"";position:absolute;z-index:0;left:0;top:-9px;width:25%;height:calc(var(--bn) + 3px);background:linear-gradient(#dc2a24,#dc2a24) center/calc(100% - 20px) 100% no-repeat;-webkit-mask:none;transform:translateX(calc(var(--k)*100%)) rotate(-3deg);transition:transform .45s cubic-bezier(.3,1.4,.5,1)}
.bnav button{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;height:var(--bn);padding:0;border:0;background:none;color:var(--fg);font-size:14px;font-weight:700}
.bnav svg{width:23px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}.bnav .on{color:#fff}
.bnav .lv::after,.bnav .dm-on::before{content:"";position:absolute;top:9px;left:calc(50% + 12px);width:10px;height:10px;border:2px solid #fff;border-radius:50%;background:var(--live);box-sizing:content-box;margin:-2px}.bnav .dm-on::before{background:#0d7a45}.bnav .on.lv::after,.bnav .on.dm-on::before{border-color:#dc2a24;background:#ffd45c}
small{font-size:max(13px,.85em)}.mg{color:var(--muted);font-size:15px}p.mg{margin:0 0 8px}.mb{margin:16px 0!important}.mfg{color:var(--acc2);font-weight:700}.mok{color:var(--ok);font-weight:600}.mko{color:var(--bad);font-weight:600}.mce{margin:10px 0 0;text-align:center;font-size:15px}
.mvide{margin:16px 0;padding:22px 16px;border-radius:16px;background:var(--panel);color:var(--muted);text-align:center}.mfeu .mvide,.card .mvide{padding:0}.mav{margin:8px 0;color:var(--warn);font-size:15px;font-weight:600}
/* boutons de choix */
.mseg{display:flex;gap:7px;margin:0 0 16px}.mseg button{flex:1 1 0;min-height:46px;padding:0 6px;border:0;border-radius:11px;background:#fff;color:var(--fg);font-size:16px;font-weight:700;box-shadow:0 2px 0 #1c1a3a26}
.mseg .on{background:#1c1a3a;color:#fff}.msp{margin-top:16px}.mfeu .mseg button:not(.on){background:var(--panel2)}
.mjrs{margin:0 -16px 6px;padding:4px 16px 8px;overflow-x:auto;scrollbar-width:none}.mjrs::-webkit-scrollbar{display:none}.mjrs button{flex:1 0 auto;padding:0 15px;white-space:nowrap}.mjrs .on{background:#dc2a24;transform:rotate(-2deg)}
.mseg button:active,.mmt:active,.mjo:active,.mbt:active{transform:scale(.97)}
/* listes sur une carte blanche */
.mul{margin:0 0 16px;padding:2px 14px;border-radius:16px;background:var(--panel);list-style:none}.mul>li{border-bottom:1px solid var(--line)}.mul>li:last-child{border:0}.card .mul,.mfeu .mul,.mplb .mul{margin-bottom:8px;padding:0;border-radius:0;background:none}
.mli{display:flex;align-items:center;gap:12px;width:100%;min-height:62px;padding:9px 0;border:0;background:none;color:var(--fg);font-size:17px;text-align:left;text-decoration:none}.mli.bas{min-height:50px}
.mtx{flex:1;min-width:0;overflow-wrap:anywhere}.mtx b{display:block;font-weight:700;line-height:1.25}.mtx small{display:block;color:var(--muted);font-size:15px;line-height:1.35}
.mlo{flex:none;width:36px;height:30px;object-fit:contain}.mlo.g1{width:72px;height:52px}.mlo.tx{display:grid;place-items:center;font-size:14px;font-weight:800}
.mpc{flex:none;font:900 27px/1 var(--ft);white-space:nowrap}.mpc.g{font-size:34px}.mva{text-align:right;font-weight:700}.mch{flex:none;color:var(--dim)}.mch svg{display:block;width:20px}
.mco{flex:none;min-width:52px;text-align:right;font:900 27px/1 var(--ft)}.mco small{display:block;margin-top:2px;color:var(--muted);font:500 14px/1 var(--f)}
/* le carre de couleur d'une equipe */
.mec{flex:none;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;overflow:hidden;border-radius:10px;background:var(--q);color:#fff;text-align:center}.mec.cl{color:#1c1a3a}
.mec .mlo{width:100%;height:54px;transform:scale(1.25)}.mec.ds .mlo,.mec .mlo.tx{transform:none}.tkx{background:#c9221d;font:900 34px/1 var(--ft)}.mec>b{display:-webkit-box;max-width:100%;padding:0 5px;overflow:hidden;font:900 16px/.95 var(--ft);text-transform:uppercase;-webkit-line-clamp:2;-webkit-box-orient:vertical}
.mec.ds .mlo{width:50px;height:50px;padding:6px;border-radius:50%;background:#fff}.mec .mlo.tx{width:50px;height:50px;color:#1c1a3a;background:#fff;border-radius:50%}.mec.p .mlo.tx{width:38px;height:38px}
.mec.p{width:48px;height:48px}.mec.p .mlo{height:34px}.mec.p.ds .mlo{width:38px;height:38px;padding:4px}
.mec.g{width:100%;height:92px}.mec.g .mlo{height:76px}.mec.g.ds .mlo{width:72px;height:72px;padding:9px}
.mec.v{width:68px;height:68px}.mec.v .mlo{height:48px}.mec.v.ds .mlo{height:50px}.mec.ph{display:block}.mec.ph img{display:block;width:100%;height:100%;object-fit:cover;object-position:50% 0}
/* un match = une carte */
.mga{margin:0 0 18px;padding:0;list-style:none}.mga>li+li{margin-top:14px}
.mmt{display:grid;grid-template-columns:84px minmax(0,1fr) 84px;align-items:stretch;gap:8px;width:100%;min-height:118px;padding:9px;border:0;border-radius:16px;background:var(--panel);color:var(--fg);text-align:center;box-shadow:0 3px 0 #1c1a3a26;transition:transform .12s}
.mga>li:nth-child(4n+1) .mmt{rotate:-.8deg}.mga>li:nth-child(4n+2) .mmt{rotate:.6deg}.mga>li:nth-child(4n+3) .mmt{rotate:-.4deg}.mga>li:nth-child(4n) .mmt{rotate:.9deg}
.mmi{display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:0;line-height:1.22}.mmi strong{font:900 40px/.95 var(--ft);white-space:nowrap}.mmi b{font-size:17px;overflow-wrap:anywhere}.mmi small{color:var(--muted);font-size:15px}.mmi small.mok{color:var(--ok)}.mmi small.mko{color:var(--bad)}.mmi .gtag{margin-top:5px}
.mmi .mdi,.mdi{color:var(--live);font-weight:700}.mmt.dir{box-shadow:0 0 0 3px #dc2a24,0 4px 0 3px #1c1a3a26}.mmt.but{animation:mbut 1.6s ease-out}@keyframes mbut{0%,30%{background:#bff0d3}}
.mcs{display:block;width:100%;border:0;text-align:left;color:var(--fg)}.mcs>.mg{display:block}.mcs .mli{min-height:0;padding:8px 0 0}
/* la page d'un match */
.mdc{padding:12px 12px 16px;border-radius:18px;background:var(--panel);box-shadow:0 3px 0 #1c1a3a26}
.mdu{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:start;gap:10px;text-align:center}.mdu button{padding:0;border:0;background:none;color:var(--fg)}.mdu button>b{display:block;margin-top:8px;font-size:16px;line-height:1.2}.mdu strong{display:block;padding-top:16px;font:900 42px/1 var(--ft);white-space:nowrap}.mdu small{display:block;margin-top:4px;color:var(--muted);font-size:15px;line-height:1.25}.mdu>div{max-width:112px}
.mba{display:flex;gap:3px;height:14px;margin:16px 0 8px}.mba i{border-radius:4px;background:var(--panel3)}.mba .f{background:var(--acc)}.mbl{display:flex;align-items:baseline;justify-content:space-between;color:var(--muted);font-size:15px}.mbl .f{color:var(--fg);font:900 27px/1 var(--ft)}
/* les joueurs : de petites cartes, 2 par ligne */
.mgr{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px 12px;padding:6px 0 0;border-radius:0;background:none}.mgr>li{border:0}
.mjo{position:relative;display:flex;flex-direction:column;align-items:stretch;justify-content:flex-start;width:100%;height:100%;padding:7px 7px 11px;border:0;border-radius:14px;background:var(--panel);color:var(--fg);text-align:left;box-shadow:0 3px 0 #1c1a3a26;transition:transform .12s}.mjo.ok{box-shadow:0 0 0 3px #0d7a45,0 4px 0 3px #1c1a3a26}
.mgr>li:nth-child(4n+1) .mjo{rotate:-1deg}.mgr>li:nth-child(4n+2) .mjo{rotate:.8deg}.mgr>li:nth-child(4n+3) .mjo{rotate:.7deg}.mgr>li:nth-child(4n) .mjo{rotate:-.8deg}
.mjo .mec{width:100%;height:92px}.mjo .mec.ph{height:128px}.mjo .mec.ph img{object-fit:contain;object-position:50% 100%}.mjo>b{display:block;margin:9px 3px 0;font:900 24px/.92 var(--ft);text-transform:uppercase;overflow-wrap:anywhere}.mjo>small{display:block;margin:5px 3px 0;color:var(--muted);font-size:15px;line-height:1.25}
.mjo .mpc{position:absolute;right:-4px;top:-6px;min-width:60px;padding:6px 8px 5px;border-radius:9px;background:var(--acc);color:#fff;font-size:27px;text-align:center;transform:rotate(4deg)}.mjo.ok .mpc{background:#0d7a45}
/* les 3 choix : une carte chacun */
.mch3{padding:0;border-radius:0;background:none}.mch3>li{margin-bottom:12px;padding:2px 14px 2px 10px;border:0;border-radius:16px;background:var(--panel);box-shadow:0 3px 0 #1c1a3a26}.mch3 .mli{min-height:88px}.pr-vd{margin-bottom:12px;border:0}
.mpl{display:block;width:100%;min-height:48px;margin:0 0 16px;padding:0;border:0;border-radius:11px;background:#1c1a3a;color:#fff;font-size:16px;font-weight:700;text-align:center}
.mbt{display:block;width:100%;min-height:50px;margin:0 0 12px;padding:8px 14px;border:0;border-radius:11px;background:#fff;color:var(--fg);font-size:16px;font-weight:700;box-shadow:0 2px 0 #1c1a3a26}.mfeu .mbt,.card .mbt,.status .mbt{background:var(--panel2);box-shadow:none}.mbt.p,.mfeu .mbt.p{background:#1c1a3a;color:#fff}.mdeux{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:12px}
.mpli{margin:0 0 12px;padding:0 14px;border-radius:14px;background:var(--panel)}.card .mpli,.mfeu .mpli{padding:0;border-top:1px solid var(--line);border-radius:0;background:none}.mpli summary{display:flex;align-items:center;gap:12px;min-height:62px;padding:8px 0;cursor:pointer;list-style:none}.mpli summary::-webkit-details-marker{display:none}.mpli summary::after{content:"";flex:none;width:10px;height:10px;margin:0 6px 4px 0;border:solid var(--fg);border-width:0 2.5px 2.5px 0;transform:rotate(45deg)}.mpli[open] summary::after{margin-bottom:-4px;transform:rotate(-135deg)}.mplb{padding:0 0 16px}.mplb .card{margin:0 0 10px;padding:0}
.mint{flex:none;position:relative;width:50px;height:30px;border-radius:15px;background:#6b6480}.mint::after{content:"";position:absolute;top:3px;left:3px;width:24px;height:24px;border-radius:50%;background:#fff;transition:transform .15s}.mint.on{background:#0d7a45}.mint.on::after{transform:translateX(20px)}
.fs{display:none}.fi-c .fs-c,.fi-d .fs-d,.fi-s .fs-s{display:block}.mfa .fa-b{margin:8px 0 16px}
.tprof{grid-template-columns:repeat(3,minmax(0,1fr))}.tprof .tp-c{padding:12px 8px}.tprof .tp-c b{font-size:19px}
/* la carte du joueur, sans retournement */
.vcard{max-width:none;cursor:auto;perspective:none;user-select:text;-webkit-user-select:text}.vc-inner{display:block;transform:none;transition:none}.vc-face{border-radius:16px;border:0;-webkit-backface-visibility:visible;backface-visibility:visible}.vc-back{transform:none;margin-top:12px}.vc-ribbon,.vc-btitle{display:none}.vc-photo{width:100%;height:190px;margin:8px auto 12px;border:0;border-radius:12px;background:linear-gradient(155deg,var(--panel3),var(--bg))}.vc-photo img{object-fit:contain;object-position:50% 100%}.vc-front .vc-frame{background:none}
.vc-bgrid b,.tv,.tp-c b,.chs-t b,.chs-t i,.mq b,.fi-b,.fx-cmp b,.pr-bg b,.pv-k b,.du-kt b{font-family:var(--ft);font-weight:900}.chs-t b{font-size:31px}.chs-t i{font-size:21px;color:inherit}.vc-bgrid b,.tv,.pr-bg b,.du-kt b{font-size:26px}
.tdr{flex:none;width:56px;font-size:15px}.tdr.ok{color:var(--ok)}.tdr.ko{color:var(--bad)}.tdg{display:grid;gap:12px;margin:8px 0 0;padding:0;list-style:none}.tdg li{display:flex;gap:10px;font-size:15px;color:var(--fg2)}.tdg b{color:var(--fg)}.tdg .glogo{flex:none;width:22px;height:22px}
/* tout bouton se touche facilement */
.seg button,.fj-tabs button,.clr-g,.back,.ch,.ca-jo,.sx-c,.du-pick select{min-height:44px}.addb{width:44px;height:44px}.gd-x{width:44px;height:44px}
/* les tickets : de vrais tickets, avec les encoches */
.card.tk{margin:0 0 22px;padding:0;background:none}.tk h3{margin:0 0 4px;font:900 27px/1 var(--ft);text-transform:uppercase;color:var(--fg)}.tk-f h3{color:var(--fg)}.tk-i{margin:0 0 12px;font-size:15px}
.tk-d{margin:0 0 12px;padding:0 24px;border:0;border-radius:12px;background:#fff;-webkit-mask:radial-gradient(circle 10px at 0 38px,#0000 97%,#000) left/51% 100% no-repeat,radial-gradient(circle 10px at 100% 38px,#0000 97%,#000) right/51% 100% no-repeat;mask:radial-gradient(circle 10px at 0 38px,#0000 97%,#000) left/51% 100% no-repeat,radial-gradient(circle 10px at 100% 38px,#0000 97%,#000) right/51% 100% no-repeat}
.tk-d summary{min-height:76px}.tk-d[open] summary{border-bottom:2px dashed #1c1a3a66}.tk-c{font:900 34px/1 var(--ft);min-width:70px}.tk-c small{font:500 14px/1.1 var(--f)}.tk-t b{font-size:18px}.tk-t small{font-size:15px}.tk-b li:first-child{border-top:0}
.tk-f .tk-d summary{margin:0 -24px;padding:8px 24px;background:#c9221d;color:#fff}.tk-f .tk-d summary::after{border-color:#fff}.tk-f .tk-d summary *{color:#fff}.tk-f .tk-d summary .pr-r{background:#fff}.tk-f .tk-d summary .pr-r.g{color:var(--ok)}.tk-f .tk-d summary .pr-r.p{color:var(--bad)}.tk-f .tk-d summary .pr-r.v{color:var(--muted)}.tk-d .pr-lg{background:none}
/* fenetre du bas */
body.feuon{overflow:hidden}.mvo{position:fixed;inset:0;z-index:70;background:#1c1a3a99;animation:mvo .2s}@keyframes mvo{from{opacity:0}}
.mfeu{position:fixed;z-index:71;left:50%;bottom:0;transform:translateX(-50%);width:100%;max-width:560px;max-height:88vh;max-height:88dvh;overflow:auto;overscroll-behavior:contain;padding:18px 16px calc(24px + env(safe-area-inset-bottom));border-radius:22px 22px 0 0;background:#fff;animation:mfeu .32s cubic-bezier(.2,1.1,.4,1)}@keyframes mfeu{from{transform:translate(-50%,70%) rotate(3deg)}}
.mhd{display:flex;align-items:center;gap:12px;margin-bottom:10px}.mhd>div{flex:1;min-width:0}.mhd b{display:block}.mhd>div>b{font:900 29px/.95 var(--ft);text-transform:uppercase}.mhd small{display:block;margin-top:3px;color:var(--muted);font-size:15px}.mhd .mic{margin:-6px -8px 0 0;align-self:flex-start}
.mfeu h2{margin-top:20px;font-size:23px}.mfeu .pr-pay{font-size:15px}.mfeu .pr-pay button{min-height:44px;padding:0 16px;font-size:15px}.mfeu .card{background:var(--panel2)}.mfeu .card .chs-t,.mfeu .card .pr-bg>div,.mfeu .card .fj-cat{background:#fff}
.mq{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:12px 0;text-align:center}.mq.d{grid-template-columns:1fr 1fr}.mq div{padding:11px 2px 9px;border-radius:12px;background:var(--panel2)}.mq b{display:block;font-size:31px;line-height:1}.mq small{color:var(--muted);font-size:15px}
.mpu{margin:0;padding:0 0 0 18px;font-size:16px}.mpu li{margin:6px 0}.mac{margin-top:20px}.mac .mbt:last-child{margin-bottom:0}.mac .fa-b{width:100%;justify-content:center;margin:0;min-height:50px}
.mlgs{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.mlgs>*{display:grid;place-items:center;min-height:54px;padding:4px;border:0;border-radius:11px;background:var(--panel2);color:var(--fg);font-size:16px;font-weight:700;text-align:center;text-decoration:none}.mlgs .on{background:#1c1a3a;color:#fff}
/* recherche plein ecran */
.msx{position:fixed;inset:0;z-index:70;display:flex;flex-direction:column;background:var(--bg) var(--pts) 0 0/14px 14px}.msx[hidden]{display:none}.msx-t{display:flex;align-items:center;gap:4px;padding:6px 16px 6px 8px}.msx-t .search{flex:1}.msx .sx-dd{display:block;position:static;flex:1;min-height:0;max-height:none;overflow:auto;padding:0 16px 40px;border:0;border-radius:0;background:none;box-shadow:none}.msx .search input{height:46px;border:0;background:#fff}.msx>*{width:100%;max-width:640px;margin-left:auto;margin-right:auto}.msx .sx-i{margin-bottom:8px;background:#fff}.msx .sx-c{border:0;background:#fff}.msx .sx-h{color:var(--fg)}.sx-n{font-size:16px}.sx-m{font-size:15px}
@media (min-width:900px){.wrap{max-width:720px}.bnav{top:0;bottom:auto;width:400px;height:var(--top);padding:0;border:0;background:none;box-shadow:none}.bnav::before{top:6px;height:44px;background-size:calc(100% - 6px) 100%}.bnav button{flex-direction:row;gap:6px;height:var(--top);font-size:16px}.bnav svg{width:20px}.bnav .lv::after,.bnav .dm-on::before{top:12px;left:22px}body{padding-bottom:24px}.mfeu{bottom:50%;border-radius:22px;transform:translate(-50%,50%);animation:none}.mli:hover b{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px}.mmt:hover,.mjo:hover{transform:translateY(-3px)}.mgr{grid-template-columns:repeat(4,minmax(0,1fr))}.cj{max-width:360px}}
@media (min-width:600px) and (max-width:899px){.mgr{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:359px){.mq{grid-template-columns:1fr 1fr}.mseg button{font-size:15px;padding:0 3px}.mseg{gap:5px}.mmt{grid-template-columns:70px minmax(0,1fr) 70px}.mmi strong{font-size:35px}.mdu strong{font-size:35px}.mjo>b{font-size:21px}.mjrs{margin-left:-10px;margin-right:-10px;padding-left:10px;padding-right:10px}}
@media (min-width:360px) and (max-width:389px){.mjrs{margin-left:-10px;margin-right:-10px;padding-left:10px;padding-right:10px}}
"""
