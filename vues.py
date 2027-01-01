# -*- coding: utf-8 -*-
# ================== LES PAGES DU SITE (hockey ; le foot reprend tout et change ce qui differe, voir foot_vues.py) ==================
# 4 onglets : Matchs, Pronos, Bilan, Plus. Un match, un joueur ou un pari s'ouvre quand on le touche.
# Le bouton retour du telephone revient toujours a la page d'avant, a la meme hauteur.
JS = r'''
/* ---------- petits outils ---------- */
var VI={m:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M12 4v16M3 12h18"/>',v:'<path d="m5 9 7 7 7-7"/>',x:'<path d="M6 6l12 12M18 6 6 18"/>',g:'<path d="m15 5-7 7 7 7"/>',d:'<path d="m9 5 7 7-7 7"/>'};
function vIc(k){return '<svg viewBox="0 0 24 24" aria-hidden="true">'+VI[k]+'</svg>';}
function vNom(c){var t=S.eq&&S.eq[c];return t&&t.nom?t.nom:c;}
function vLogo(c,g){var t=S.eq&&S.eq[c];return t&&t.logo?'<img class="mlo'+(g?' g1':'')+'" src="'+esc(vig(t.logo))+'" alt="">':'<span class="mlo tx'+(g?' g1':'')+'">'+esc(String(c||'?').slice(0,3))+'</span>';}
/* la couleur de l'equipe, son nom court, et son carre de couleur avec le logo */
function vCo(c){return ((typeof COUL!=='undefined'&&COUL[LG])||{})[c]||'#2b2a55';}
function vCourt(c){var n=vNom(c);if(LG!=='nhl')return n;var m=n.split(' ');return m.slice(/^(Maple|Blue|Red|Golden)$/.test(m[m.length-2])?-2:-1).join(' ');}
/* NHL : la ville seulement (« contre Utah ») */
/* une soiree d'Amerique du Nord : elle finit dans la nuit, en France */
function nuitLg(){return LG==='nhl'||LG==='nba';}
function vChez(){return LG==='nhl'?'à ':'chez ';}
function vSurf(){return 'sur la glace';}
function vVille(c){var n=vNom(c);return LG==='nhl'?n.replace(/ (Maple Leafs|Blue Jackets|Red Wings|Golden Knights|\S+)$/,''):n;}
/* le logo (sur fond clair), la photo d'un joueur, et sa tete ronde */
function vLo(c){var t=S.eq&&S.eq[c],l=t&&t.logo,k=fonce(vCo(c),clair(vCo(c))?.4:.9);if(l&&!SIGL[l])SIGL[l]=[String(c),k];return l||(c?xSig(String(c),k):'');}
function vPho(id){id=String(id);if(LG==='nhl')return /^\d+$/.test(id)?'https://assets.nhle.com/mugs/nhl/latest/'+id+'.png':'';var P=S.ph,u=P&&P.m&&P.m[id];return u?P.b+u:'';}
function vPhs(id){var u=vPho(id);return u?[u]:[];}
function vCar(c,g){return xAv([],vLo(c),'',g||'');}
/* le visage du joueur sur la couleur de son equipe (NHL) ; ailleurs, le logo du club */
function vTete2(id,c,g){return xAv(vPhs(id),vLo(c),vCo(c),g||'');}
/* la tete et le nom d'un pari : le joueur, ou l'equipe */
function prTete(x){return x.k==='v'||x.k==='dc'?vCar(x.eq):(/^db/.test(x.k)&&x.p2?vTete2(x.p2[0],x.eq):vTete2(x.pid,x.eq,x.pep?'pe':''));}
function prNom(x){return x.k==='v'||x.k==='dc'?esc(vNom(x.eq)):(/^db/.test(x.k)&&x.nn?x.nn.map(esc).join(' ou '):esc(x.n||'?'));}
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
document.addEventListener('error',function(e){var i=e.target;if(!i||i.tagName!=='IMG'||i.hasAttribute('data-ph'))return;var u=i.getAttribute('src'),k,c='';if(i.classList.contains('mlo')){(XF?[{eq:EQ}]:[S,K]).forEach(function(D){var q=D&&D.eq||{};if(!c)for(k in q)if(q[k].logo&&q[k].logo.replace('_light.','_dark.')===u.replace('_light.','_dark.'))c=k;});var s=document.createElement('span');s.className=i.className+' tx';s.textContent=XF?tab(c):c.slice(0,3);i.parentNode.replaceChild(s,i);}else i.style.visibility='hidden';},true);
/* en NHL une soiree deborde sur le lendemain : on ecrit la nuit entiere */
function vQuand(n,h){var u=nuitLg()&&prNuit(n);return (u?'nuit du '+u:(n?dlabel(n):''))+(h?(n?(u?', ':' à '):'')+h:'');}
function vRow(t,v){return '<li><div class="mli bas"><span class="mtx mg">'+t+'</span><b class="mva">'+v+'</b></div></li>';}
/* une partie repliee : son contenu n'est calcule que si elle est ouverte */
// une longue page d'explications : la premiere partie se lit, les autres s'ouvrent au doigt (le dernier « Comment... » reste a sa place)
function fiPli(h,c){var P=h.split('<div class="fi-l">'),eg=function(x,t){return (x.match(new RegExp('<'+t+'[ >]','g'))||[]).length===(x.match(new RegExp('</'+t+'>','g'))||[]).length;};if(P.length<3)return h;
return P.map(function(x,i){if(!i)return x;var j=x.indexOf('</div>'),t=x.slice(0,j),b=x.slice(j+6),f='',k=b.indexOf('<details class="fj-how">');if(k>=0){f=b.slice(k);b=b.slice(0,k);}
if(i===1||!eg(b,'div')||!eg(b,'details'))return '<div class="fi-l">'+x;var c2='f-'+c+'-'+i;return '<details class="mpli" data-pli="'+c2+'"'+(PRO_D[c2]?' open':'')+'><summary><span class="mtx"><b>'+t+'</b></span></summary><div class="mplb">'+b+'</div></details>'+f;}).join('');}
function vPli(k,t,s,fn){k='v-'+k;return '<details class="mpli" data-pli="'+k+'"'+(PRO_D[k]?' open':'')+'><summary><span class="mtx"><b>'+t+'</b>'+(s?'<small>'+s+'</small>':'')+'</span></summary><div class="mplb">'+(PRO_D[k]?fn():'')+'</div></details>';}
document.addEventListener('toggle',function(e){var d=e.target,k=d&&d.getAttribute&&d.getAttribute('data-pli');if(k&&k.indexOf('v-')===0&&d.open){PRO_D[k]=1;if(k.indexOf('v-cmp|')===0){var c=k.slice(6);cmpOpen[c]=1;if(!cmpData[c]||Date.now()-(cmpT[c]||0)>60000)cmpLoad(c);}prRe();}},true);

/* ---------- navigation : chaque page est une etape de l'historique du telephone ---------- */
var VT={jour:'Aujourd’hui',matchs:'Matchs',match:'Match',tips:'Pronos',tous:'Tous les paris',ticket:'Mon ticket',recu:'Le ticket',bilan:'Bilan',plus:'Plus',mes:'Mes joueurs',rdv:'Rendez-vous',equipes:'Équipes',joueurs:'Joueurs','class':'Classement',fiab:'Fiabilité',paris:'Pronos amis',diag:'Diagnostic'};
var VRAC={jour:1,matchs:1,tips:1,bilan:1,plus:1},NV={lg:'nhl',v:'matchs',x:null,i:0,t:'matchs',d:0,p:''},YS={},NVN=0,OV=null,OVF=null;
function vCopie(o,p){var r={};[o,p||{}].forEach(function(z){Object.keys(z).forEach(function(k){r[k]=z[k];});});return r;}
function navKey(s){return s.lg+'|'+s.v+'|'+JSON.stringify(s.x||0);}
function navY(){return window.pageYOffset||document.documentElement.scrollTop||0;}
function navTo(v,x,lg){lg=v==='paris'&&!XF?'nhl':(lg||LG);var s={lg:lg,v:v,x:x||null,i:Date.now()*10+(NVN=(NVN+1)%10),t:VRAC[v]?v:NV.t,d:NV.d+1,p:VT[NV.v]||'Retour'};
if(navKey(s)===navKey(NV)){if(OV)ovClose();else{try{window.scrollTo({top:0,behavior:'smooth'});}catch(e){window.scrollTo(0,0);}}return;}
try{if(OV){var f=OV;OV=null;f(1);history.replaceState(s,'');}else{YS[NV.i]=navY();history.pushState(s,'');}}catch(e){}
var a=NV,tour=VRAC[s.v]||s.lg!==a.lg;NV=s;if(tour){vBas();volCartes(function(){navDraw(0,'anim');},s.v!=='jour'&&(s.lg!==a.lg||a.v==='jour')?vLgn(s.lg):'');}else navDraw(0,'glg');}
/* le nom de la ligue ecrit en grand au changement de ligue */
function vLgn(l){return (LIGUES[l]||{}).nom||'NHL';}
/* k : comment la page arrive (anim = cartes distribuees, glg = de la droite, gld = de la gauche) */
var VAN='anim';
function navDraw(y,k){VAN=k||'anim';var s=NV,x=s.x||{};if(s.lg!==LG||!navDraw.ok){navDraw.ok=1;setLg(s.lg);}
if(LG==='nhl'){vue=s.v==='joueurs'?'fiches':(s.v==='class'?'classement':s.v);selTeam=s.v==='equipes'?(x.t||null):null;selPlayer=s.v==='joueurs'?(x.p||null):null;plTeam=s.v==='joueurs'?(x.t||null):null;render(true);}
else{kvue=s.v;kSelTeam=s.v==='equipes'?(x.t||null):null;kSelPl=s.v==='joueurs'?(x.p||null):null;kPlTeam=s.v==='joueurs'?(x.t||null):null;kKey=null;drawKhl(true);}
try{window.scrollTo(0,y||0);}catch(e){}}
function navRet(){if(NV.d>0){history.back();return;}var s=vCopie(NV,{v:NV.t,x:null,i:Date.now()*10,d:0,p:''});try{history.replaceState(s,'');}catch(e){}NV=s;navDraw(0);}
/* appele aussi par les alertes et les favoris */
function navGo(lg,v,k,x){v=v==='fiches'?'joueurs':(v==='classement'?'class':v);if(!VT[v])v='matchs';navTo(v,k==='p'?{p:String(x)}:(k==='t'?{t:String(x)}:null),lg);}
function setLeague(l){jrChoix(0);navTo(NV.v!=='jour'&&VRAC[NV.v]||NV.v==='ticket'?NV.v:'matchs',null,l);}
window.addEventListener('popstate',function(e){if(OV){var f=OV;OV=null;f();}
var s=e.state;if(!s||!s.v||!VT[s.v]){try{history.replaceState(vCopie(NV),'');}catch(er){}return;}
if(navKey(s)===navKey(NV)){NV=s;return;}
YS[NV.i]=navY();NV=s;navDraw(YS[s.i]||0,'gld');});
window.addEventListener('pagehide',function(){YS[NV.i]=navY();try{sessionStorage.setItem('ys',JSON.stringify(YS));}catch(e){}});
function navInit(){try{history.scrollRestoration='manual';}catch(e){}try{YS=JSON.parse(sessionStorage.getItem('ys')||'{}')||{};}catch(e){YS={};}
var s=null,o=null,a=null,k=XF?'ftlg':'lg';try{s=history.state;}catch(e){}
if(s&&s.v&&VT[s.v]&&(s.lg==='nhl'||LIGUES[s.lg])){NV=vCopie(s);delete NV.f;}else if((o=evLit())){NV={lg:evLg(o),v:'recu',x:null,i:Date.now()*10,t:'tips',d:0,p:''};try{a=localStorage.getItem(k);}catch(e){}}else{o=jrDebut()?'jour':'matchs';NV={lg:LG,v:o,x:null,i:Date.now()*10,t:o,d:0,p:''};}
try{history.replaceState(vCopie(NV),'');}catch(e){}navDraw(YS[NV.i]||0);
/* un ticket recu n'est pas un choix de ligue : la prochaine visite s'ouvre comme d'habitude */
if(a)try{localStorage.setItem(k,a);}catch(e){}}
/* fenetre par-dessus la page (fiche, recherche, guide) : le bouton retour la ferme */
function ovOpen(f){if(OV){var o=OV;OV=f;o(1);return;}YS[NV.i]=navY();OVF=document.activeElement;OV=f;try{history.pushState(vCopie(NV,{f:1}),'');}catch(e){}}
function ovClose(){if(!OV)return;var f=OV;OV=null;f();if(OVF&&OVF.isConnected)try{OVF.focus({preventScroll:true});}catch(e){}OVF=null;try{history.back();}catch(e){}}
function ovBloque(on){document.body.classList.toggle('feuon',!!on);['.wrap','#bnav'].forEach(function(q){var e=document.querySelector(q);if(e)e.inert=!!on;});}
function feu(h,nom){ovOpen(feuFin);var d=document.getElementById('feu');d.innerHTML='<div class="mvo" data-ov="1"></div><div class="mfeu" role="dialog" aria-modal="true" aria-label="'+esc(nom||'')+'">'+typo(h)+'</div>';ovBloque(1);var b=d.querySelector('.mic');if(b)try{b.focus({preventScroll:true});}catch(e){}}
function feuFin(){document.getElementById('feu').innerHTML='';ovBloque(0);}
function vHd(t,s,l){return '<div class="mhd">'+(l||'')+'<div><b>'+t+'</b>'+(s?'<small>'+s+'</small>':'')+'</div><button class="mic" data-ov="1" aria-label="Fermer">'+vIc('x')+'</button></div>';}
/* le premier choix : tous les sports sur une page */
function vTous(on){return '<div class="mlgs">'+(XF?'<a class="jr-to" href="/#tous" data-tous="1">':'<button class="jr-to'+(on?' on':'')+'" data-tous="1" aria-pressed="'+on+'">')+'Tous les sports'+(XF?'</a>':'</button>')+'</div>';}
function vLigues(){var F=[['l1','Ligue 1'],['liga','Liga'],['pl','Premier League'],['bl','Bundesliga'],['sa','Serie A'],['ucl','Ligue des champions'],['uel','Ligue Europa'],['uecl','Conférence'],['cdf','Coupe de France']];
var B=function(z){var o=NV.v!=='jour'&&z[0]===LG;return '<button data-lgv="'+z[0]+'" class="'+(o?'on':'')+'" aria-pressed="'+o+'">'+z[1]+'</button>';};
kAvance();feu(vHd('Choisir une ligue')+vTous(NV.v==='jour')+'<h2>Hockey</h2><div class="mlgs">'+[['nhl','NHL'],['magnus','Ligue Magnus'],['khl','KHL'],['liiga','Liiga']].map(B).join('')+'</div><h2>Basket</h2><div class="mlgs">'+B(['nba','NBA'])+'</div><h2>Tennis</h2><div class="mlgs">'+B(['tennis','Hommes et femmes'])+'</div><h2>Foot</h2><div class="mlgs">'+F.map(function(z){return '<a href="/foot/" data-lgf="'+z[0]+'">'+z[1]+'</a>';}).join('')+'</div>','Choisir une ligue');}
/* le nom du site, en haut a gauche. S'il manque de place (nom de ligue long), on garde le mot seul, puis le dessin seul, puis rien */
var MQ='<button class="mrq" data-tous="1" aria-label="PépiStat : tous les sports"><svg viewBox="0 0 100 100" aria-hidden="true"><rect width="100" height="100" fill="#dd4a10"/><path d="M27 24h46l16 20-39 40-39-40z" fill="#fff"/><rect x="33" y="44" width="9" height="13" rx="2" fill="#dd4a10"/><rect x="45.500" y="36" width="9" height="27" rx="2" fill="#0c2b61"/><rect x="58" y="40" width="9" height="17" rx="2" fill="#dd4a10"/></svg><b aria-hidden="true">PépiStat</b></button>',MQF=0;
function mqPlace(e){var i,q=['','mrq1','mrq2','mrq3'];for(i=0;i<4;i++){e.className=q[i];if(e.scrollWidth<=e.clientWidth)break;}
if(!MQF&&document.fonts&&document.fonts.ready){MQF=1;document.fonts.ready.then(function(){mqPlace(e);});addEventListener('resize',function(){mqPlace(e);});}}
function vTete(){var e=document.getElementById('tl'),j=NV.v==='jour';document.body.classList.toggle('jour',j);vTeinte();baVoit();if(!e)return;var n=j?'Tous':(LG==='nhl'?'NHL':ligNom()),h=VRAC[NV.v]||NV.v==='recu'?MQ+'<button class="mlig'+(n.length>12?' lo':'')+'" data-lgs="1" aria-label="'+(j?'Choisir une ligue, tous les sports affichés':'Changer de ligue, ligue actuelle : '+n)+'">'+n+vIc('v')+'</button>':'<button class="mlig ret" data-ret="1">'+vIc('g')+esc(NV.d>0&&NV.p?NV.p:VT[NV.t])+'</button>';if(e._h!==h){e._h=h;e.innerHTML=h;mqPlace(e);}}
/* les couleurs du site : celles du club de la carte du jour ; sans carte, celles de la ligue */
var VDEF={nhl:['#12325a','#c4122e'],khl:['#0c3c84','#c8102e'],liiga:['#0b4a9e','#e07a14'],magnus:['#16307c','#d8202f'],nba:['#1d428a','#c8102e'],tennis:['#14532d','#d6e64b']},VCJ={};
function vTeinte(){if(NV.v==='jour'){teinte('#12325a','#dd4a10');return;}var D=LG==='nhl'?S:K,o=D&&D.cj,q=VDEF[LG]||VDEF.nhl,c1=q[0],c2=q[1];if(o){var e=VCJ[LG+o.id]||o.eq,c=(COUL[LG]||{})[e];if(c){c1=c;c2=(COUL2[LG]||{})[e]||(clair(c)?'#17181b':fonce(c,.45));}}teinte(c1,c2,o&&o.no,!!o&&NV.v==='matchs');}
/* un match en direct dans cette ligue ? (le point rouge de l'onglet Matchs) */
function vDir(){var D=LG==='nhl'?S:K;return !!(D&&(D.live||[]).some(function(m){return vEtat(m)==='L';}));}
/* « sans » : aucun onglet choisi (page Tous, ou un joueur ouvert depuis elle), donc pas de palet */
function vBas(){var lv=vDir(),n=document.getElementById('bnav'),B=document.querySelectorAll('#bnav [data-bn]'),y=0;for(var i=0;i<B.length;i++){var k=B[i].getAttribute('data-bn'),on=k===NV.t;B[i].classList.toggle('on',on);if(on)B[i].setAttribute('aria-current','page');else B[i].removeAttribute('aria-current');B[i].classList.toggle('lv',k==='matchs'&&lv);if(on){y=1;n.style.setProperty('--k',i);}}n.classList.toggle('sans',!y);}
function vPanne(){var n=document.getElementById('net');if(!n)return;var ko=XF||LG==='nhl'?netFail>=3:kFail>=3;n.hidden=!ko;}

/* ---------- Matchs : un jour, une ligne par match ---------- */
var VJ={},HIER={},HIERR={};
function hierLoad(){var lg=LG,c=HIER[lg];if(HIERR[lg]||(c&&Date.now()-c.t<900000))return;HIERR[lg]=1;
jget('hier.json?lg='+lg+'&t='+Date.now(),45000).then(function(d){HIERR[lg]=0;var ok=d&&d.ok;HIER[lg]={t:ok?Date.now():Date.now()-840000,d:ok?d:(c&&c.d)||null,ko:!ok};if(LG===lg&&(NV.v==='matchs'||NV.v==='match'||NV.v==='tips'))prRe();}).catch(function(){HIERR[lg]=0;HIER[lg]={t:Date.now()-840000,d:c&&c.d||null,ko:1};if(LG===lg&&NV.v==='matchs')prRe();});}
function avSoon(){if(LG!=='nhl'||avSoon.t||(AV&&Date.now()-avT<1800000))return;avSoon.t=setTimeout(function(){avSoon.t=0;if(!avLoading)loadAvenir();},AV?0:1200);}
function vJours(){var n=S.night||'',A=vIso(0),V=vIso(-1),H=(HIER[LG]||{}),L=[],nl=nuitLg();
if(!H.d||(H.d.games||[]).length)L.push({k:'h',n:H.d?H.d.night:'',t:!H.d||H.d.night===V||H.d.night===vPlus(n||A,-1)?'Hier':dlabel(H.d.night),g:H.d?H.d.games:null});
L.push({k:'c',n:n,t:!n||n===A?(nl?'Ce soir':'Aujourd’hui'):(nl&&n===V&&new Date().getHours()<14?'Cette nuit':dlabel(n)),g:S.an||[]});
(LG==='nhl'?(AV||[]):(S.av||[])).forEach(function(d){if(d.date!==n&&(d.games||[]).length)L.push({k:d.date,n:d.date,t:dlabel(d.date),g:d.games});});return L;}
function vJour(L){var k=VJ[LG],r=null;L.forEach(function(j){if(j.k===k)r=j;});if(r)return r;L.forEach(function(j){if(!r&&j.k!=='h'&&j.g.length)r=j;});return r||L.filter(function(j){return j.k==='c';})[0];}
function vLv(a,j){return j==='h'?a.lv:(j==='c'?liveOf(a):null);}
function vFav(a){var p=Math.round(+a.pd);if(a.pd==null||isNaN(p))return null;var d=p>=50;return {d:d,p:d?p:100-p,c:d?a.dom:a.ext};}
function vFin(m){return /SO|TAB|WINNING|SHOOT/i.test(m.fin||'')||(+m.per===5&&!vSerie(m))?', tirs au but':(/OT|PROL|EXTENDED/i.test(m.fin||'')||+m.per>3?', prolongation':'');}
function vCamp(c,v,f,g){return {c:doux(vCo(c)),logo:vLo(c),n:vCourt(c),v:v,f:f,at:g?'data-team="'+esc(c)+'"':''};}
/* la patinoire d'un match : a venir, en direct ou fini. g = 1 en grand, sur la page du match ; 2 l'affiche (ns = combien de matchs ce jour-la) */
function vPati(a,j,n,i,g,ns){var af=g===2;if(af)g=0;var m=vLv(a,j),e=vEtat(m),f=vFav(a),k=a.ext+'@'+a.dom,pd=f?Math.round(+a.pd):50,p=e==='L'&&f?liveProba(a,m):NaN,o={n:n},bas=[];
if(a.gtl)bas.push(gtTag(a));
if(e){var sd=+m.sd,se=+m.se;o.e=vCamp(a.ext,se,se>sd,g);o.z=vCamp(a.dom,sd,sd>se,g);}
else{o.e=vCamp(a.ext,f?xPc(100-pd):'?',f&&!f.d,g);o.z=vCamp(a.dom,f?xPc(pd):'?',f&&f.d,g);}
o.x=100-(isNaN(p)?pd:p);
if(e==='L'){o.p='<span class="x-pk">'+(ckSpan(m,'')||'&bull;')+'</span>';o.m='<span class="mdi">'+(vPer(m.per,vSerie(a))||'En direct')+'</span>'+(BUT[LG+k]?'<b class="mok">But !</b>':'');if(!isNaN(p))bas.push(esc(vCourt(p>=50?a.dom:a.ext))+' : '+vPc(p>=50?p:100-p)+' de chances de gagner');}
else if(e==='F'){var ok=f&&(+m.sd>+m.se)===f.d,t=vFin(m);o.p='<span class="x-pk">'+(/tirs/.test(t)?'T.a.b.':(t?'Prol.':'Fini'))+'</span>';o.m=f?'<span class="'+(ok?'mok':'mko')+'">'+(ok?'&#10003; favori<br>gagnant':'&#10007; favori<br>battu')+'</span>':'';if(g&&f)bas.push('Avant le match&nbsp;: '+esc(vCourt(f.c))+' '+vPc(f.p));}
else{o.p='<span class="x-pk">'+esc(a.heure||'?')+'</span>';if(g&&a.fz)bas.push('Calcul en cours, les % vont encore bouger.');if(g)bas.push(nuitLg()&&prNuit(n)?'Nuit du '+prNuit(n):esc(vMaj(dlong(n))));}
o.b=bas.join(' ');o.cl='mmt'+(e==='L'?' dir':'')+(BUT[LG+k]?' but':'')+(g?' xg':'');o.bt=BUT[LG+k];
if(g)o.tag='div';else{o.at='data-m="'+esc(n+'|'+k)+'"';o.aria=vNom(a.ext)+' contre '+vNom(a.dom)+(e?', '+m.se+' à '+m.sd:', '+(a.heure||''));}
if(af){o.tg=e==='L'?'En direct':(nuitLg()?'L’affiche du soir':'L’affiche du jour');o.j=f||!isNaN(p)?[o.x,0,100-o.x]:null;
if(e==='L')o.vs=ckSpan(m,'')||'&bull;';else if(e==='F')o.vs=/prol|T\.a\.b/i.test(o.p)?o.p.replace(/<[^>]*>/g,''):'Fini';else{o.hr='<b>'+esc(a.heure||'?')+'</b>';if(f)o.w=xSerreT(100-pd,pd,ns,vCourt(f.c));}
if(e==='L')o.w=o.b;o.cl=(e==='L'?'dir':'')+(o.bt?' but':'');return xAff(o);}
return xMatch(o,i);}
function vMt(a,j,n,i){return '<li>'+vPati(a,j,n,i,0)+'</li>';}
/* la carte du jour : les donnees viennent du serveur (cartes.py), les % d'ici pour rester les memes que dans le match */
function vCarteJ(){var o=S.cj;if(!o)return '';var vb=vBut(o);var r=chFind(S,o.id),eq=r&&r.eq||o.eq,p=r&&!r.p.ab&&r.p.point!=null?r.p:null,s,txt,b=null,u='',m=r&&!r.jour?liveOf(r.a):null,e=vEtat(m),c=r&&e?vCompte(r.a,m,'c')(r.p):null,fa=c&&(c[0]||c[1]||c[2])?vFait(c):'',j=r&&(r.jour||S.night);
VCJ[LG+o.id]=eq;
if(p){b=p.point;u=vDeP(p);s=(r.dom?'contre ':vChez(r.opp))+esc(vVille(r.opp))+',<br>'+(e==='L'?'en direct':(e==='F'?'match fini':(r.jour||S.night!==vIso(0)?(nuitLg()&&/^0/.test(r.a.heure||'')?'nuit du ':'')+esc(vJr(j))+', ':'')+esc(r.a.heure||'')));
txt=(e==='F'?'Match terminé':(e==='L'?'Match en cours':esc(vNom(eq))+' '+(r.dom?'contre ':'chez ')+esc(vNom(r.opp))))+(fa?' : '+fa:'')+'.';}
else{if(vb){b=vb[0];u=vb[1];}s=esc(vNom(eq));txt=(vb?vb[2]:'')+(LG==='nhl'&&!AV?'Recherche de son prochain match…':'Pas de match prévu dans les prochains jours.');}
return carteJour({id:o.id,n:o.n,no:o.no!=null&&o.no!==''?o.no:eq,b:b,pc:!!p,u:u,s:s,ph:o.ph,logo:vLo(eq),op:o.op,q:p?VTYP.map(function(z){return [vLab(z,p),xPc(p[z[0]])];}):[],txt:txt,pg:o.pg,lien:'<button data-pid="'+esc(String(o.id))+'">Voir sa fiche</button>'});}
/* ce que montre la carte du jour : le but d'un joueur sans match prevu, le mot sous le grand %, les 4 cases du dos */
function vBut(o){return o.but?[o.but,'but'+(o.but>1?'s':'')+' cette saison','Parmi les meilleurs buteurs de la ligue. ']:null;}
function vDeP(){return 'de faire un point';}
function vLab(z){return z[1];}
/* « sam. 26 » */
function vJr(d){var x=new Date(d+'T12:00:00');return isNaN(x)?'':['dim.','lun.','mar.','mer.','jeu.','ven.','sam.'][x.getDay()]+' '+x.getDate();}

/* ---------- les pepites : celles des pronos (avec leur cote), sinon celles des prochains matchs ---------- */
var VKP={p:'de faire un point',b:'de marquer',a:'de faire une passe','2':'de faire 2 points'};
function vPepM(a,j,n){var L={},m=vLv(a,j),e=vEtat(m),C=m?vCompte(a,m,j):null,P=PRO&&PRO.ok&&PRO.night===n?PRO:null,I={},cot={};
if(P)prTous(P).forEach(function(z){cot[z[0].pid+'|'+z[0].k]=z[0];});
var met=function(id,nom,eq,opp,dom,k,v,w,p){id=String(id);var o=L[id],ct=cot[id+'|'+k];if(ct)v=ct.pe;else if(p)v=+p[k==='b'?'but':(k==='a'?'passe':'point')]||v;var /* le meme % partout : pronos, accueil, match */ res=e&&C&&p?(vOk(k==='b'?'but':(k==='a'?'passe':'point'),C(p))?'g':(e==='F'?'p':'')):'';if(o&&o.v>=v){o.plus.push([k,v,res]);if(res==='g')o.r='g';return;}var plus=o?o.plus.concat([[o.k,o.v,o.r]]):[];L[id]={id:id,n:nom,eq:eq,opp:opp,dom:dom,k:k,v:v,w:w,r:res||(plus.some(function(z){return z[2]==='g';})?'g':''),plus:plus,c:ct&&ct.c,m:n+'|'+a.ext+'@'+a.dom,h:a.heure};};
[['e',a.ext,a.dom,0],['d',a.dom,a.ext,1]].forEach(function(z){(a['j'+z[0]]||[]).concat(a['jx'+z[0]]||[]).forEach(function(p){I[p.id]=p;if(j==='h')[[1,'b','but'],[2,'a','passe'],[4,'p','point']].forEach(function(t){if((+p.pep||0)&t[0])met(p.id,p.nom,z[1],z[2],z[3],t[1],p[t[2]],null,p);});});
var q=j!=='h'&&a.pep&&a.pep[z[0]];if(q)['b','a','p'].forEach(function(k){var x=q[k];if(x&&(x.v>=10||x.q>=10))met(x.id,x.nom,z[1],z[2],z[3],k,x.v,x.why,I[x.id]);});});
return Object.keys(L).map(function(k){return L[k];}).sort(function(x,y){return y.v-x.v;});}
function vPeps(){var P=PRO,L=[];if(P&&P.ok)(P.sec||[]).forEach(function(s){if(s.k==='pep')(s.p||[]).forEach(function(x){L.push({id:x.pid,n:x.n,eq:x.eq,opp:x.opp,dom:x.dom,k:x.k,v:x.pe,hb:+((String((x.why||[])[0]).match(/contre (\d+).% d.habitude/)||[])[1]||0),w:(x.why||[])[0],c:x.c,r:x.r,h:x.h,m:P.night+'|'+(x.dom?x.opp+'@'+x.eq:x.eq+'@'+x.opp),x:x});});});
if(L.length||!P)return {L:L.sort(function(x,y){return y.v-x.v;}),n:P&&P.night,att:!P};
var J=vJours().filter(function(j){return j.k!=='h'&&(j.g||[]).length;})[0];if(J)J.g.forEach(function(a){L=L.concat(vPepM(a,J.k,J.n));});return {L:L.sort(function(x,y){return y.v-x.v;}).slice(0,6),n:J&&J.n};}
function vOr(o,i,det,at){var pl=(o.plus||[]).map(function(z){return Math.round(z[1])+'&nbsp;% '+VKP[z[0]];}).join(', ');return carteOr({at:at||'data-m="'+esc(o.m)+'"',n:o.n,v:o.v,u:VKP[o.k]||'',ph:vPhs(o.id),logo:vLo(o.eq),g:o.opp&&det!==2?(o.dom?'contre ':vChez(o.opp))+esc(vVille(o.opp))+(o.h?', '+esc(o.h):''):'',d:o.c?'cote '+prC(o.c):'',r:o.r,why:det?[o.r?'':'<b>'+smMaj(smFois(o.v).t)+'.</b>',o.r?'':esc(moT(moJ(o.id),o.k)),xRai(o.w),o.hb?'D’habitude, c’est '+Math.round(o.hb)+'&nbsp;%.':'',pl?'Aussi : '+pl+'.':''].filter(Boolean).join(' '):''},i);}
function vPepH(){var Z=vPeps(),L=Z.L,h='<div class="x-hx"><h2>'+GEM+'Les pépites</h2>'+(L.length?'<button data-vpep="1">Tout voir</button>':'')+'</div>';
if(Z.att)return h+'<p class="x-sub">Petit %, vraie occasion.</p><div class="x-dl" aria-hidden="true"><span class="x-or att"><span class="x-oi"></span></span><span class="x-or att"><span class="x-oi"></span></span></div>';
if(!L.length)return h+'<p class="x-sub">Pas de pépite pour l’instant. Elles arrivent avec les % des joueurs du prochain match.</p>';
var nu=Z.n&&Z.n!==vIso(0)?(nuitLg()&&prNuit(Z.n)?' Nuit du '+prNuit(Z.n)+'.':' '+vMaj(dlong(Z.n))+'.'):'';
return h+'<p class="x-sub">Petit %, vraie occasion.'+nu+'</p><div class="x-dl'+(L.some(function(o){return xTy(vPho(o.id)||'x.png')==='ph';})?' v':'')+'">'+L.map(function(o,i){return vOr(o,i);}).join('')+'</div>';}
function vChoix(){proSync();var P=PRO;if(!P||!P.ok||P.night!==S.night)return '';var o=pr3(P),z=o.filter(function(q){return q[0]==='Le plus sûr';})[0]||o[0];if(!z)return '';var x=z[1];
return '<h2>Le plus sûr '+(nuitLg()?'du soir':'du jour')+'</h2><button class="card mcs" data-vv="tips"><span class="mli">'+prTete(x)+'<span class="mtx"><b>'+prNom(x)+'</b><small>'+vPari(x)+(x.r?' · '+vRes(x.r):'')+'</small></span><span class="mpc">'+prQ(x.pe)+'&nbsp;%</span></span></button>';}
function rJours(){loadPro();hierLoad();avSoon();var L=vJours(),J=vJour(L),g=J.g,h=vCarteJ()+tbEntree()+vPepH()+'<div class="x-hx"><h2>Les matchs</h2></div>'+vSeg('jo',J.k,L.map(function(j){return [j.k,vMaj(j.t)];}),' mjrs'),fin=J.k==='c'?vChoix():'';
if(!g)return h+'<p class="mvide">'+((HIER[LG]||{}).ko?'Les résultats d’hier ne sont pas disponibles pour le moment.':'Chargement des résultats…')+'</p>';
if(!g.length){var s=L.filter(function(j){return j.k!=='h'&&j.k!=='c';})[0];return h+'<p class="mvide">Pas de match '+(J.k==='c'?(nuitLg()?'ce soir':'aujourd’hui'):'ce jour-là')+'.</p>'+fin+(s?'<button class="mbt" data-jo="'+s.k+'">Voir les matchs du '+esc(dlong(s.n))+'</button>':'');}
var nu=nuitLg()&&prNuit(J.n);h+='<p class="x-sub">'+(nu?'Nuit du '+nu:vMaj(dlong(J.n)));
if(J.k==='h'){var F=g.filter(function(a){return vFav(a);}),ok=F.filter(function(a){return (+a.lv.sd>+a.lv.se)===vFav(a).d;}).length;if(F.length)h+='. Le favori a gagné '+ok+' fois sur '+F.length+'.';}else if(g.some(function(a){return a.fz;}))h+='. Calcul en cours, les % vont encore bouger.';h+='</p>';
/* l'affiche ouvre la liste (les matchs en direct passent devant tant qu'elle n'a pas commence) */
var A=J.k==='h'?-1:xSerre(g.map(function(a){var f=vFav(a);return f?[100-Math.round(+a.pd),Math.round(+a.pd)]:null;})),R={L:0,'':1,F:2},ns=g.length;
g=g.map(function(a,i){return [J.k==='c'?R[vEtat(liveOf(a))]:1,i===A?-1:i,a];}).sort(function(p,q){return p[0]-q[0]||p[1]-q[1];});
return h+'<ul class="mga">'+g.map(function(z,i){return z[1]<0?'<li class="x-afl">'+vPati(z[2],J.k,J.n,i,2,ns)+'</li>':vMt(z[2],J.k,J.n,i);}).join('')+'</ul>'+fin;}

/* ---------- la page d'un match ---------- */
var VTY='point',VTOUT=0,VMK='';
var VTYPH=[['but','But','b'],['passe','Passe','a'],['point','Point','p'],['p2','2 pts +','2']];
Object.defineProperty(window,'VTYP',{get:function(){return LG==='nba'?VTYN:(LG==='tennis'?TETY:VTYPH);}});
function vTrouve(k){k=String(k||'');var n=k.split('|')[0],c=k.split('|')[1]||'',r=null,r0=null;vJours().forEach(function(j){(j.g||[]).forEach(function(a){if(a.ext+'@'+a.dom!==c)return;var o={a:a,j:j.k,n:j.n,m:vLv(a,j.k)};if(j.n===n)r=r||o;else r0=r0||o;});});return r||r0;}
function vCompte(a,m,j){var C={};if(j!=='h'&&m)(m.goals||[]).forEach(function(g){if(g.so)return;var p=function(id,k){if(id==null||id==='')return;var z=C[id]||(C[id]=[0,0]);z[k]++;};p(g.id,0);(g.aid||[]).forEach(function(i){p(i,1);});});return function(p){if(j==='h')return [+p.g||0,+p.a||0];return C[p.id]||[0,0];};}
function vOk(t,c){return t==='but'?c[0]>0:(t==='passe'?c[1]>0:(t==='point'?c[0]+c[1]>0:c[0]+c[1]>1));}
function vFait(c){return [c[0]?c[0]+' but'+(c[0]>1?'s':''):'',c[1]?c[1]+' passe'+(c[1]>1?'s':''):''].filter(Boolean).join(', ');}
function vPos(p){return /^d/i.test(p.poste||'')?'Défenseur':(p.poste?'Attaquant':'');}
function vGar(g){return g?esc(g.nom)+(g.arret?' <span class="mg">'+(g.arret<=1?svf(g.arret):esc(g.arret))+'</span>':'')+(g.p!=null&&g.p<80?' <span class="mg">(à confirmer)</span>':''):'?';}
function vButs(a,X){var m=X.m,G=m&&m.goals||[];if(!X.e)return '';if(!G.length)return '<p class="x-sub">'+(X.e==='L'?'Pas encore de but.':'Le détail des buts n’est pas disponible.')+'</p>';
return '<h2>Les buts</h2><ul class="mul">'+G.map(function(g){var P=(g.a||[]).filter(Boolean),t=g.so?'Tirs au but':vPer(g.per,vSerie(a));return '<li><button class="mli"'+(g.id!=null&&g.id!==''?' data-pid="'+esc(String(g.id))+'"':'')+'>'+(g.id!=null&&g.id!==''?vTete2(g.id,g.eq):vCar(g.eq))+'<span class="mtx"><b>'+esc(g.j)+'</b><small>'+(t||'Période '+esc(g.per))+(g.t&&t!=='Tirs au but'?', '+esc(g.t):'')+(P.length?'<br>Passe'+(P.length>1?'s':'')+' : '+P.map(esc).join(', '):'')+'</small></span></button></li>';}).join('')+'</ul>';}
function vMatch(a,X){var h='<h2>Le match</h2>',e=X.e,E=S.eq[a.ext]||{},D=S.eq[a.dom]||{},R=[],s=a.sc&&a.sc[0],n1=function(v){return fjN((+v).toFixed(1));};
if(s&&!e)R.push(['Score le plus probable',s.e+' - '+s.d+' <span class="mg">('+fjN(vPc(s.p))+')</span>']);
if(a.xe!=null&&a.xd!=null)R.push(['Buts prévus',n1(a.xe)+' et '+n1(a.xd)]);
var ga=X.j==='h'?'':gaMatch(a,e);if((a.ge||a.gd)&&!ga)R.push(['Gardiens probables',vGar(a.ge)+'<br>'+vGar(a.gd)]);
if(E.pts!=null&&D.pts!=null)R.push(['Points au classement',E.pts+' et '+D.pts]);
if(E.l10v!=null&&D.l10v!=null)R.push(['Victoires sur les 10 derniers',E.l10v+' et '+D.l10v]);
if(R.length)h+=vPli('eq'+a.ext+a.dom,'Les deux équipes',(e?'Classement, forme':'Score probable, forme')+(ga?'':', gardiens'),function(){return '<ul class="mul">'+R.map(function(r){return vRow(r[0],r[1]);}).join('')+'</ul>';});
h+=ga;
if(a.rq&&e!=='F')h+=vPli('rq'+a.ext+a.dom,'Le risque sur le favori','Risque '+(RQN[a.rq.nv]||''),function(){return smRisque(a.nc?a.rq.p:a.rq.pr,vCourt(a.rq.fav==='d'?a.dom:a.ext))+rqHtml(a);});
if(a.id&&X.j!=='h'){var k=fiabLg()+'|'+a.id;h+=vPli('cmp|'+k,'Compositions et blessés','Officielles dès leur annonce',function(){return '<div data-cmpp="'+k+'">'+cmpHtml(cmpData[k])+'</div>';});}
return h+'<div class="mdeux">'+[a.ext,a.dom].map(function(c){return '<button class="mbt" data-team="'+esc(c)+'">Voir '+esc(vCourt(c))+'</button>';}).join('')+'</div>';}
function rMatch(){loadPro();var k=(NV.x||{}).m,z=vTrouve(k);if(VMK!==k){VMK=k;VTY='point';VTOUT=0;TBE='';}
if(!z){hierLoad();if(LG==='nhl'&&!AV){avSoon();return '<p class="mvide">Chargement du match…</p>';}return '<p class="mvide">'+(HIER[LG]?'Ce match n’est plus affiché.':'Chargement du match…')+'</p>';}
var a=z.a,m=z.m,e=vEtat(m),X={m:m,e:e,j:z.j,c:vCompte(a,m,z.j),pe:{}},G=vPepM(a,z.j,z.n),n=G.length;G.forEach(function(o){X.pe[o.id]=1;});
var aP=(a.je||[]).concat(a.jd||[]).some(function(p){return p.point!=null;}),h=vPati(a,z.j,z.n,0,1)+(e||!vFav(a)?'':smMatch(100-Math.round(+a.pd),Math.round(+a.pd),null,vCourt(a.ext),vCourt(a.dom)))+(z.j==='h'?'':pnBtn(a,z.n,e))+(a.gtl?gtNote(a):'')+vButs(a,X)+tiBloc((m||{}).id,[a.ext,a.dom],e,vSerie(a))+vJoueurs(a,X);
if(n)h+='<h2 class="x-gt">'+GEM+(n>1?'Les pépites':'La pépite')+' du match</h2><div class="x-pl'+(G.some(function(o){return xTy(vPho(o.id)||'x.png')==='ph';})?' v':'')+'">'+G.slice(0,4).map(function(o,i){return vOr(o,i,2,'data-pid="'+esc(o.id)+'"');}).join('')+'</div>';
else if(aP)h+='<p class="x-sub x-np">'+GEM+'Pas de pépite dans ce match.</p>';
return h+vMatch(a,X);}

/* ---------- la fiche rapide d'un joueur ---------- */
function vJou(id){id=String(id);if(NV.v==='joueurs'){navTo('joueurs',{p:id});return;}
withLg(LG,function(){var r=null,z=NV.v==='match'?vTrouve((NV.x||{}).m):(NV.v==='ticket'&&PNM?vTrouve(PNM):null);
if(z){[['jd',z.a.dom,z.a.ext,1],['je',z.a.ext,z.a.dom,0],['jxd',z.a.dom,z.a.ext,1],['jxe',z.a.ext,z.a.dom,0]].forEach(function(t){(z.a[t[0]]||[]).forEach(function(p){if(!r&&String(p.id)===id)r={p:p,a:z.a,eq:t[1],opp:t[2],dom:t[3],m:z.m,j:z.j,jour:z.j==='c'?'':z.n};});});}
if(!r){r=chFind(S,id);if(r&&r.vx)r=null;}
if(!r){navTo('joueurs',{p:id});return;}
var p=r.p,a=r.a,e=vEtat(r.m||(r.jour?null:liveOf(a))),nx=((a&&a.nx)||{})[r.dom?'d':'e']||{},h='',m=r.m||(r.jour?null:liveOf(a)),c=vCompte(a,m,r.j||'c')(p),q=function(v){return p[v]==null?'–':p[v]+'&nbsp;%';};
h+=vHd(esc(p.nom),esc(vNom(r.eq))+(vPos(p)?' · '+vPos(p):''),vTete2(id,r.eq,'v'));
h+='<p class="mg">'+(r.dom?'Contre ':'Chez ')+esc(vNom(r.opp))+(e==='F'?', match terminé':(e==='L'?', match en cours':', '+esc(r.jour?vQuand(r.jour,a.heure):a.heure||'')))+'</p>';
if(p.ab)h+='<p class="mav">Absent'+(p.bl?' : '+esc(p.bl):'')+'.</p>';
else h+='<div class="mq">'+VTYP.map(function(t){var o=e&&vOk(t[0],c);return '<div><b>'+q(t[0])+'</b><small>'+(o?'<span class="mok">&#10003; '+t[1]+'</span>':t[1])+'</small></div>';}).join('')+'</div>';
if(e&&(c[0]||c[1]))h+='<p class="mok">&#10003; '+vFait(c)+(e==='L'?' pour l’instant':'')+'</p>';else if(e==='F')h+='<p class="mg">'+(p.jou===0?'Il n’a pas joué.':'Ni but, ni passe.')+'</p>';
if(e&&m)h+=tiJou(m.id,id);
if(!p.ab&&e!=='F'){if(p.pj!=null&&p.pj<90)h+='<p class="mav">Pas sûr de jouer : '+Math.round(p.pj)+'&nbsp;% de chances d’être sur la glace.</p>';
h+=smJoueur(p.point,'au moins 1 point')+moH(p,'b')+(r.j==='h'?'':pnFiche(a,r.jour,p,r.eq,e));
if(p.cf!=null)h+='<p class="mg">'+cfDots(p.cf)+' Confiance '+CFL[p.cf]+((p.cfr||[]).length&&CFR[p.cfr[0]]?' : '+CFR[p.cfr[0]]:'')+'</p>';
var N=a.nc?NCL:FXL,F=(p.fx||[]).map(function(z){var v=Math.round((z[3]-1)*100);return [smFx(z[0],v)||N[z[0]]||'',v];}).filter(function(z){return z[0]&&z[1];}).sort(function(x,y){return Math.abs(y[1])-Math.abs(x[1]);}).slice(0,5);
if(F.length)h+='<h2>Ce qui change ses chances de point</h2><ul class="mul">'+F.map(function(z){return '<li><div class="mli bas"><span class="mtx">'+z[0]+'</span><b class="'+(z[1]>0?'mok':'mko')+'">'+(z[1]>0?'+':'&minus;')+Math.abs(z[1])+'&nbsp;%</b></div></li>';}).join('')+'</ul>';}
h+='<div class="mac"><button class="mbt p" data-fic="'+esc(id)+'">Voir sa fiche complète</button>'+faT(id,{n:p.nom,t:r.eq})+'</div>';feu(h,p.nom);});}

/* ---------- la fiche complete, en 2 ou 3 parties ---------- */
var VFI='c',VFIN='<p class="mvide">Pas de match prévu pour le moment.</p>';
function vFiche(id,p,D,corps,duel){var c=chSoir(D,id),L=[['c','Ses chances']];if(vFiche.id!==id){vFiche.id=id;VFI=c||duel&&!AV?'c':'s';}if(duel)L.push(['d','Face-à-face']);else if(VFI==='d')VFI='c';L.push(['s','Sa saison']);
var e=document.getElementById(duel?'pd':'kpd');if(e)e.className='fi-'+VFI;var q=p.pos?kPosL(p.pos)||'':posfr(p.p||'',1),t=D&&D.eq&&D.eq[p.t]||{};
var Y=vPhs(id);if(!Y.length&&/^https/.test(p.ph||''))Y=[p.ph];return typo(xTete(p.n,[esc(p.tn||p.teamn||t.nom||p.t||''),q].filter(Boolean).join('<br>'),Y,vLo(p.t),vCo(p.t))+'<div class="mfa">'+faT(id,p)+'</div>'+moFi(p)+vSeg('fi',VFI,L)+'<div class="fs fs-c">'+(c||VFIN)+'</div>'+(duel?'<div class="fs fs-d"><div id="duel"></div></div>':'')+'<div class="fs fs-s">'+corps+'</div>');}

/* ---------- Pronos ---------- */
var VPR='',PRX={},VPLU={};
function vPari(x){return {b:'Marque un but',a:'Fait une passe',p:'Fait au moins 1 point','2':'Fait 2 points ou plus',db:'L’un des deux marque',v:'Résultat de l’équipe'}[x.k]||esc(PRML[x.k]||x.k||'');}
function vRes(r){return r==='g'?'<span class="mok">&#10003; Passé</span>':(r==='p'?'<span class="mko">&#10007; Raté</span>':(r==='r'?'Remboursé':''));}
function vQui(x){return /^db/.test(x.k)&&x.nn?x.nn.map(esc).join(' ou '):(x.k==='dc'||x.k==='v'?prTx(prWho(x)):esc(x.n||'?'));}
function vPl(x,s){var k=x.mid+'|'+x.pid+'|'+x.k;PRX[k]=x;return vLi('data-prx="'+esc(k)+'"',prTete(x),(x.k==='v'?prNom(x):vQui(x))+(x.pep?' '+GEM:''),(s?s+'<br>':'')+vPari(x)+' · '+prQ(x.pe)+'&nbsp;%'+(x.r?' · '+vRes(x.r):smBon(x)),'<span class="mco">'+prC(x.c)+'<small>cote</small></span>');}
function vPariF(k){var x=PRX[k];if(!x)return;withLg(LG,function(){var h=vHd(vQui(x),vPari(x),prTete(x));
h+='<p class="mg">'+prMatch(x)+'</p><div class="mq d"><div><b>'+prQ(x.pe)+'&nbsp;%</b><small>de chances</small></div><div><b>'+prC(x.c)+'</b><small>'+prCt(x)+'</small></div></div>'+(x.r?'<p>'+vRes(x.r)+'</p>':'')+(prFl(x)||prNv(x)?'<p>'+prFl(x)+prNv(x)+'</p>':'')+pnProno(x)+(/^db/.test(x.k)||x.k==='v'||x.k==='dc'||x.r?'':moH(moJ(x.pid),x.k))+smProno(x)+smPourquoi(x);
var J=/^db/.test(x.k)&&x.p2?x.p2.map(function(p,i){return [p,(x.nn||[])[i]];}):(x.k==='v'||x.k==='dc'?[]:[[x.pid,x.n]]);
h+='<div class="mac">'+J.map(function(z){return '<button class="mbt" data-pid="'+esc(String(z[0]))+'"'+(x.cp?' data-plg="'+esc(x.cp)+'"':'')+'>Voir '+(J.length>1?esc(z[1]||'le joueur'):'toutes ses chances')+'</button>';}).join('')+'</div>';feu(h,x.n);});}
function vNote(P){var u=P.ub,t=P.fige?'Figés depuis le début du 1er match'+(P.h0?' ('+esc(P.h0)+')':'')+'.':'Mis à jour jusqu’au 1er match'+(P.h0?' ('+esc(P.h0)+')':'')+'.';
return '<p class="mg vnote">'+(P.ubna?'Cotes estimées : Unibet n’en propose pas sur les joueurs '+esc(ligNom())+'.':(prTous(P).some(function(z){return z[0].ub;})?'Cotes Unibet quand elles existent, sinon estimées.':'Cotes estimées'+(u&&u.on&&!P.fige?', en attendant celles d’Unibet':'')+'.'))+' '+t+'</p>';}
var VJEU='<p class="mg mb">Même le plus sûr rate <span class="gd-h">environ 1 fois sur 4</span><span class="gd-n">parfois</span>. Ne mise que ce que tu peux perdre. Interdit aux moins de 18 ans. Aide : 09&nbsp;74&nbsp;75&nbsp;13&nbsp;13 (appel non surtaxé).</p>';
/* trois choix : les pepites, les tickets securite (et les paris les plus surs), les tickets fun */
function vProT(P,t){return '<h1>'+t+'</h1><p class="x-sub">'+(P.night?(nuitLg()&&prNuit(P.night)?'Nuit du '+prNuit(P.night):vMaj(dlong(P.night)))+(XF?', tout le foot':''):'')+'</p>';}
function vProKo(t,e){return '<h1>'+t+'</h1>'+(e?pnEntree():'')+'<p class="mvide">'+(!PRO?'Calcul des pronos…':PRO.charge?'Le site finit de lire les matchs de la saison. Les pronos arrivent dans quelques minutes, tout seuls.':PRRE<15?'Le site se réveille. Les pronos arrivent tout seuls.':'Pronos indisponibles pour le moment. Réessaie dans un instant.')+'</p>';}
/* pronos pas encore recus : on redemande tout seul, doucement */
var PRRE=0;function proRe(ok){if(ok){PRRE=0;return;}if(PRRE++>14)return;var g=LG;setTimeout(function(){if(!document.hidden&&(XF||LG===g)&&(NV.v==='tips'||NV.v==='tous'))loadPro(true);},7000);}
function vProS(v){return vSeg('pr',v,[['t','Tableau'],['g','Pépites'],['s','Sécurité'],['f','Fun']],' msp4');}
function rTips(){loadPro();var P=PRO,kl=prKl(),h,v=VPR||'t';if(v==='t'){var j;if(!XF){hierLoad();avSoon();}j=tbJour();return '<h1>Les pronos</h1><p class="x-sub">'+(j?tbQuand(j):'')+'</p>'+pnEntree()+vProS(v)+tbProno()+pxLigne(P)+VJEU;}
if(!P||!P.ok||P.charge)return vProKo('Les pronos',1).replace('<p class="mvide">',vProS(v)+'<p class="mvide">');
if(!prTous(P).length&&!tkN(P))return vProT(P,'Les pronos')+pnEntree()+vProS(v)+'<p class="mvide">Pas de prono pour l’instant. Ils arrivent dès que les prochains matchs sont au programme.</p>'+vPepB();
var G=vPeps(1).L,tout='<ul class="mul">'+vLi('data-vv="tous"','','Tous les paris du site','Joueur par joueur, du plus sûr à la grosse cote')+'</ul>';
h=vProT(P,'Les pronos')+pnEntree()+vProS(v);
if(v==='g')return h+(G.length?'<p class="x-sub">Un petit %, mais une vraie occasion '+(kl?'ce jour-là':'ce soir-là')+'. Ça paie bien, et ça rate plus souvent.'+smLien()+'</p><div class="x-pl'+(G.some(function(o){return xTy(vPho(o.id)||'x.png')==='ph';})?' v':'')+'">'+G.map(function(o,i){var k=o.x?o.x.mid+'|'+o.x.pid+'|'+o.x.k:'';if(k)PRX[k]=o.x;return vOr(o,i,1,k?'data-prx="'+esc(k)+'"':'');}).join('')+'</div>':'<p class="mvide">Pas de pépite dans ces matchs. Elles reviennent dès qu’un petit % a une vraie occasion.</p>')+foPro()+vPepB()+tout+vNote(P)+VJEU;
if(v==='s'){var o=pr3(P);return h+'<p class="x-sub">Des paris probables. Plus la cote monte, plus il en faut, et plus ça rate.'+smLien()+'</p>'+tkCartes(P,'s')+(o.length?'<h2>En un seul pari</h2><ul class="mul mch3">'+o.map(function(z){return vPl(z[1],'<span class="mfg">'+z[0]+'</span>');}).join('')+'</ul>':'')+prVerdict(P)+pxCarte(P)+tout+vPli('how','Comment le site choisit','',function(){return '<p class="mg">Le site part de ses propres %'+(P.tbr||P.vc?', vérifiés en rejouant d’anciens matchs':' et de ce qui passe vraiment dans les matchs déjà suivis')+'. Il écarte les joueurs pas sûrs de jouer.'+(kl&&!XF?'':' La cote d’un joueur ne change jamais son %. Quand Unibet a ouvert ses paris, le site écarte ceux qui paient vraiment trop peu.')+' Puis il garde les joueurs avec le plus gros&nbsp;%. La cote sert seulement à remplir les tickets : 5, 25, 50…</p>';})+vNote(P)+VJEU;}
return h+'<p class="x-sub">Des surprises, pour un gros gain. Ça rate presque toujours : toute petite mise.'+smLien()+'</p>'+tkCartes(P,'f')+tout+vNote(P)+VJEU;}
/* ceux qui marquent plus que d'habitude, dans les matchs a venir (panier.py) */
function foPro(){var J=pnJours();return J.length?foHtml(J[0].G):'';}
/* une ligne : combien de pepites sont passees la derniere fois ; le detail est dans Bilan */
function vPepB(){peLit();var x=typeof PEB!=='undefined'&&PEB&&PEB.l&&PEB.l[LG],t='';if(x&&x.n){var d=new Date(x.d+'T12:00:00').toLocaleDateString('fr-FR',{weekday:'long',day:'numeric'});t=x.ok+' sur '+x.n+' '+d;}
return '<ul class="mul" style="margin-top:22px">'+vLi('data-vv="bilan"',GEM,'Les pépites qui passent',t||'Le compte, '+(XF?'jour après jour':'soir après soir'))+'</ul>';}
function rTous(){loadPro();var P=PRO,h;if(!P||!P.ok||P.charge)return vProKo('Tous les paris');h=vProT(P,'Tous les paris');
(P.sec||[]).forEach(function(s){var L=s.p||[];if(!L.length||s.k==='pep')return;var t=VPLU[s.k]?L.length:3;h+='<h2>'+esc(s.g==='cotes'?'Cote '+(/^\D/.test(s.b)?'autour de '+s.b.replace(/^\D+/,''):s.b.replace('+','et plus')):String(s.t).replace(/^[^A-Za-zÀ-ÿ0-9]+/,''))+'</h2>'+(smSec(s.k)||s.s?'<p class="x-sub">'+(smSec(s.k)||vMaj(esc(s.s)))+'</p>':'')+'<ul class="mul">'+L.slice(0,t).map(function(x){return vPl(x);}).join('')+'</ul>'+(L.length>3?'<button class="mpl" data-vplu="'+esc(s.k)+'">'+(VPLU[s.k]?'En voir moins':L.length===4?'Voir 1 autre':'Voir les '+(L.length-3)+' autres')+'</button>':'');});return h+vNote(P)+VJEU;}

/* ---------- Bilan ---------- */
var VBI={};
function vBl(k,t,s,p,f){VBI[k]=f;return xBar({at:'data-bi="'+k+'"',t:t,s:s,v:p});}
/* les pepites passees au dernier jour de match : leur tete et ce qu'ils ont fait */
var VKF={b:'a marqué',a:'passe',p:'a eu un point'};
function vPasse(x){if(!x||!(x.w||[]).length)return '';var d=new Date(x.d+'T12:00:00').toLocaleDateString('fr-FR',{weekday:'long',day:'numeric'});
return '<b class="x-vt">Passées '+esc(d)+' ('+x.ok+' sur '+x.n+')</b><ul class="x-vs">'+x.w.slice(0,6).map(function(z){var n=String(z[1]).split(' ');return '<li><button data-pid="'+esc(z[0])+'">'+vTete2(z[0],z[2],'pe')+'<span>'+esc(LG==='khl'?n[0]:(n.slice(1).join(' ')||z[1]))+'<br><small>'+(z[4]?esc(z[4]):VKF[z[3]]||'')+'</small></span></button></li>';}).join('')+'</ul>';}
function rBilan(){loadPro();peLit();var lg=LG;if(FIAB[lg]===undefined)loadFiab(lg);var P=PRO,B=P&&P.bil||{},s=B.s||{},n=B.nuits||0,F=FIAB[lg],x=typeof PEB!=='undefined'&&PEB&&PEB.l&&PEB.l[lg],v=x&&x.v&&x.v[0]?x.v:null,pct=function(a,b){return b?Math.round(100*a/b):null;};
VBI.g=function(){return peHtml()||'<p class="mg">Les premières arrivent après les prochains matchs.</p>';};
var h='<h1>Ce qui est passé</h1><p class="x-sub">'+(!P?'Chargement…':n?(B.vieux?'Ancien calcul : ':'')+n+' '+prJourMot(n)+' de pronos comptée'+(n>1?'s':'')+'. Touche une carte pour le détail.':'Le bilan démarre après la première '+prJourMot(1)+' de matchs.')+'</p><div class="x-bls">';
h+='<div class="x-bl x-b1"><button class="x-b0" data-bi="g">'+xBar({t:GEM+'Pépites',s:v?v[1]+' passée'+(v[1]>1?'s':'')+' sur '+v[0]:(x&&x.r&&x.r[0]?tkMil(x.r[1])+' sur '+tkMil(x.r[0])+', en rejouant d’anciens matchs':'Rien de terminé pour l’instant'),v:v?pct(v[1],v[0]):(x&&x.r?pct(x.r[1],x.r[0]):null)}).replace(/^<div class="x-bl" >|<\/div>$/g,'')+'</button>'+vPasse(x)+'</div>';
h+=vBl('p','Pronos du site',s.n?s.g+' passé'+(s.g>1?'s':'')+' sur '+s.n:'Rien de terminé pour l’instant',pct(s.g,s.n),function(){return prBil(B).replace(/^<h2>[^<]*<\/h2>/,'');});
h+=vBl('f','Favoris gagnants',F&&F.n?Math.round(F.n*F.taux/100)+' sur '+F.n+' matchs':(F===undefined?'Chargement…':'Rien de terminé pour l’instant'),F&&F.n?Math.round(F.taux):null,function(){return fiabHtml();});
var T=[['ts','Tickets sécurité'],['tf','Tickets fun']],vu=0;T.forEach(function(z){var b=B[z[0]];if(b&&b.n)vu=1;});
if(vu)T.forEach(function(z){var b=B[z[0]]||{};h+=vBl(z[0],z[1],b.n?b.g+' sur '+b.n:'Rien de terminé pour l’instant',pct(b.g,b.n),function(){return '<div class="card pr-bil"><div class="pr-bs">'+tkBil(B)+'</div></div>';});});
else{var a=0,g=0;TKA.concat(['tpp']).forEach(function(k){var b=B[k];if(b){a+=b.n||0;g+=b.g||0;}});h+=vBl('t','Tickets',a?g+' sur '+a+' (ancienne formule)':'Rien de terminé pour l’instant',pct(g,a),function(){return a?'<div class="card pr-bil"><div class="pr-bs">'+tkBil(B)+'</div></div>':'<p class="mg">Les premiers tickets seront comptés après les prochains matchs.</p>';});}
h+='</div>'+(typeof CA!=='undefined'&&CA?caHtml()+buHtml():'')+'<h2>Pour vérifier</h2><ul class="mul">'+vLi('data-vv="fiab"','','Les % sont-ils justes ?','Ce que le site annonce, et ce qui arrive');
if(P&&P.ok&&P.tb)h+=vLi('data-bi="tb"','','Pari par pari',XF?'Buteur, passeur, décisif : annoncé et arrivé':vMotJ()[2]);VBI.tb=function(){return (P.tbr?'':prRr(P))+prTb(P);};
return h+vLn('/pepites'+(XF?'?foot':'')+(x?'#'+lg:''),'Toutes les pépites passées',XF?'Jour après jour':'Soir après soir')+'</ul>';}
/* « Pari par pari » : le % annonce et ce qui est arrive, sur des matchs rejoues sans connaitre le resultat */
function vTbr(P,ks,nom){var tb=P.tb||{};
return '<h2>Ce que nos % donnent vraiment</h2><div class="card pr-tb"><div class="small" style="margin-top:0">Le site a <b>rejoué '+(XF?mil(P.tbr)+' matchs de la saison '+esc(P.tbs||''):'d’anciens matchs de '+({khl:'KHL',liiga:'Liiga',magnus:'Ligue Magnus',nba:'NBA',tennis:'tennis'}[LG]||'NHL'))+'</b> sans connaître le résultat. Voici le % qu’il annonçait, et ce qui est vraiment arrivé.'+(XF?' Pour la passe et le décisif, seuls les titulaires comptent, comme sur les sites de paris.':'')+'</div>'+
ks.map(function(k){return '<table class="vtb"><caption><span class="pr-mk mk'+k+'">'+esc(nom(k))+'</span></caption><tr><th>Annoncé</th><th>Arrivé</th><th>Cas</th></tr>'+tb[k].map(function(r){var d=r[3]-r[2];return '<tr><td>'+prP(r[2])+'&nbsp;%</td><td'+(d>=3?' class="up"':(d<=-3?' class="dn"':''))+'><b>'+prP(r[3])+'&nbsp;%</b></td><td>'+mil(r[4])+'</td></tr>';}).join('')+'</table>';}).join('')+
'<div class="small">Plus les deux % se ressemblent, plus le site voit juste. Exemple : quand il annonce 34&nbsp;%, il faut que ça passe environ 34 fois sur 100.</div></div>';}
var VBT={p:'Pronos du site',g:'Pépites',f:'Favoris',ts:'Tickets',tf:'Tickets',t:'Tickets',tb:'Pari par pari'};

/* ---------- Plus ---------- */
function vClT(){return 'Classement';}
function rMes(){return '<h1>Mes joueurs et alertes</h1>'+(typeof FA!=='undefined'&&FA?faHtml().replace('<h2>Mes joueurs</h2>',''):'')+'<button class="mbt" data-vv="joueurs">Chercher un joueur</button><ul class="mul">'+rvLi()+'</ul>';}
function vMotJ(){return ['Meilleurs pointeurs, buteurs et passeurs','Une alerte quand il marque','Buteur, passeur, point : annoncé et arrivé'];}
function rPlus(){var c=document.body.classList.contains('calme'),n=typeof DMN!=='undefined'?DMN:0,ad=typeof ME!=='undefined'&&ME&&ME.admin,L=function(v,b,s){return vLi('data-vv="'+v+'"','',b,s);};
return '<h1>Plus</h1><ul class="mul">'+L('ticket','Mon ticket','Compose un pari pour de faux')+L('mes','Mes joueurs et alertes',vMotJ()[1])+rvLi()+L('paris','Pronos entre amis',ME?'Connecté : '+esc(ME.name):'Avec un compte gratuit')+'</ul>'+
'<h2>Chercher</h2><ul class="mul">'+L('joueurs','Joueurs',XF?'':vMotJ()[0])+(LG==='tennis'?'':L('equipes','Équipes'))+L('class',vClT())+'</ul>'+
'<h2>Aide</h2><ul class="mul">'+vLi('data-sm="1"','','Comment lire un prono ?','Les mots, en simple')+vLi('data-guide="1"','','Comprendre les %','En 2 minutes')+L('fiab','Les % sont-ils justes ?')+vLn('/demande'+(XF?'?foot':''),ad?'Demandes reçues':'Demande à l’admin',n?'<span class="mok">'+n+' nouveau'+(n>1?'x':'')+' message'+(n>1?'s':'')+'</span>':'')+vLn('/mentions'+(XF?'?foot':''),'Mentions légales')+'</ul>'+
'<h2>Réglages</h2><ul class="mul">'+vLi('data-calme="1" role="switch" aria-checked="'+c+'"','','Mode fluide','Moins d’animations, pour un téléphone lent','<span class="mint'+(c?' on':'')+'"></span>')+vLi('data-reload="1"','','Actualiser le site','','')+'</ul><p class="mg mb">'+(XF?'Hockey, basket et tennis':LG==='nba'?'Hockey, foot et tennis':LG==='tennis'?'Hockey, basket et foot':'Basket, foot et tennis')+' : touche le nom de la ligue, tout en haut.</p>';}

/* ---------- une seule fonction qui dessine la page demandee ---------- */
function rVue(v){return v==='jour'?rJour():v==='matchs'?rJours():v==='match'?rMatch():v==='tips'?rTips():v==='tous'?rTous():v==='ticket'?rTicket():v==='recu'?rRecu():v==='bilan'?rBilan():v==='plus'?rPlus():v==='mes'?rMes():v==='rdv'?rRdv():v==='fiab'?rFiab():null;}
/* redessine sans bouger ce qu'on est en train de lire ; jamais sous le clavier (data-garde : le champ ou on ecrit) */
function vPose(c,h,anim){var ga=document.activeElement;if(!anim&&c._v===NV.v&&ga&&ga.hasAttribute&&ga.hasAttribute('data-garde')){axMaj();return;}h=typo(h);if(!anim&&c._h===h&&c._v===NV.v&&c.firstChild)return;var j=c.querySelector('.mjrs'),x=j?j.scrollLeft:0,a=document.activeElement,B=null,i=-1,n=0;
if(!anim&&a&&a!==document.body&&c.contains(a)){B=c.querySelectorAll('button,a,input,summary');n=B.length;for(i=n-1;i>=0;i--)if(B[i]===a)break;}
var ra=arriveFin(c);if(anim)c.innerHTML=h;else keepY(c,function(){xMaj(c,h);});c._h=h;c._v=NV.v;
if(i>=0){B=c.querySelectorAll('button,a,input,summary');if(B.length===n&&B[i])try{B[i].focus({preventScroll:true});}catch(e){}}
j=c.querySelector('.mjrs');if(j){if(anim){var o=j.querySelector('.on');if(o)j.scrollLeft=o.offsetLeft-(j.clientWidth-o.offsetWidth)/2;}else j.scrollLeft=x;}
if(anim||VDI)arrive(c,anim?VAN:'anim');else if(ra)arrive(c,ra);VDI=0;axVal();}
/* VDI : on vient de changer de jour ou de choix, les cartes sont redistribuees */
var VDI=0;

/* ---------- ce qu'on touche ---------- */
function vCle(k,v){var o={};o[k]=v;return o;}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;var b;
if(t.closest('[data-fa]')||t.closest('[data-fac]'))return;
if(t.closest('[data-ov]')){ovClose();return;}
if((b=t.closest('#bnav [data-bn]'))){navTo(b.getAttribute('data-bn'));return;}
if(t.closest('[data-ret]')){navRet();return;}
if(t.closest('[data-lgs]')){vLigues();return;}
if((b=t.closest('[data-lgv]'))){if(b.getAttribute('data-lgv')===LG&&NV.v!=='jour')ovClose();else setLeague(b.getAttribute('data-lgv'));return;}
if((b=t.closest('[data-lgf]'))){try{localStorage.setItem('ftlg',b.getAttribute('data-lgf'));}catch(er){}return;}
if((b=t.closest('[data-lgh]'))){jrChoix(0);try{localStorage.setItem('lg',b.getAttribute('data-lgh'));}catch(er){}return;}
if(t.closest('#sxo')){sxOuvre();return;}
if(t.closest('#accb')){navTo('paris');return;}
if((b=t.closest('[data-fic]'))){navTo('joueurs',vCle('p',b.getAttribute('data-fic'),b));return;}
if((b=t.closest('[data-pid]'))){if(b.closest('.vcard'))return;vJou(b.getAttribute('data-pid'),b);return;}
if((b=t.closest('[data-team]'))){navTo('equipes',vCle('t',b.getAttribute('data-team'),b));return;}
if((b=t.closest('[data-m]'))){navTo('match',{m:b.getAttribute('data-m')});return;}
if((b=t.closest('[data-vv]'))){navTo(b.getAttribute('data-vv'));return;}
if((b=t.closest('[data-prx]'))){vPariF(b.getAttribute('data-prx'));return;}
if((b=t.closest('[data-bi]'))){var k=b.getAttribute('data-bi');if(VBI[k])feu(vHd(VBT[k]||'')+withLg(LG,VBI[k]),VBT[k]);return;}
if((b=t.closest('[data-jo]'))){VJ[LG]=b.getAttribute('data-jo');VDI=1;prRe();if(navY()>60)window.scrollTo(0,0);return;}
if(t.closest('[data-vpep]')){VPR='g';navTo('tips');return;}
if((b=t.closest('[data-ty]'))){VTY=b.getAttribute('data-ty');VDI=1;prRe();return;}
if((b=t.closest('[data-fi]'))){VFI=b.getAttribute('data-fi');var g=b.closest('#pd,#kpd');if(g){g.className='fi-'+VFI;[].forEach.call(g.querySelectorAll('[data-fi]'),function(z){var o=z===b;z.classList.toggle('on',o);z.setAttribute('aria-pressed',o);});}return;}
if(t.closest('[data-tout]')){VTOUT=1;prRe();return;}
if((b=t.closest('[data-pr]'))){VPR=b.getAttribute('data-pr');VDI=1;prRe();return;}
if((b=t.closest('[data-vplu]'))){var z=b.getAttribute('data-vplu');if(VPLU[z])delete VPLU[z];else VPLU[z]=1;prRe();return;}
if(t.closest('[data-calme]')){var on=!document.body.classList.contains('calme');document.body.classList.toggle('calme',on);try{localStorage.setItem('calme',on?'1':'0');}catch(er){}prRe();return;}
if(t.closest('[data-reload]')){location.reload();return;}});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&OV&&!document.getElementById('caf'))ovClose();});
try{if(localStorage.getItem('calme')==='1')document.body.classList.add('calme');}catch(e){}
/* le doigt se pose sur une ligue : ses donnees partent tout de suite, sans attendre qu'il se releve */
document.addEventListener('pointerdown',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-lgv]'),l=b&&b.getAttribute('data-lgv');if(!l||l===LG)return;if(XF)loadData(l);else if(l!=='nhl'&&!KCACHE[l])kPre(l);},{passive:true});
'''
CSS = r"""
.vtb{width:100%;margin-top:20px;border-collapse:collapse;table-layout:fixed;font-size:18px;font-variant-numeric:tabular-nums}.vtb caption{padding-bottom:2px;text-align:left}
.vtb th{padding:4px 0;font-size:16px;font-weight:600;color:var(--muted);text-align:right}.vtb td{padding:7px 0;border-top:1px solid var(--line);text-align:right}.vtb th:first-child,.vtb td:first-child{text-align:left}
.vtb td:last-child{color:var(--fg2)}.vtb .up b{color:var(--ok)}.vtb .dn b{color:var(--bad)}.vtb+.small{margin-top:18px}
/* ---------- les pages ---------- */
body{font-size:17px}
h1,h2{font-family:var(--ft);font-weight:900;text-transform:uppercase;letter-spacing:0;color:var(--fg)}
h1{margin:22px 0 0;font-size:32px;line-height:.92}h2{margin:26px 0 11px;font-size:26px;line-height:.95}.x-hx h2{font-size:30px}h1+*{margin-top:12px}h1+.x-sub{margin-top:5px}h1+.mul,h1+.card,h1+.x-sub+.mul,h1+.x-sub+.card,h1+.x-sub+.search{margin-top:14px}.mplb>.rqlist>.fi-t{display:none}.x-sub+.mul,.x-sub+.card{margin-top:10px}.fj-fv b{white-space:nowrap}.fiab .mpli{margin:0}.fj-tabs button.on{background:var(--pal);color:#fff}
@media (max-width:599px){.wrap{overflow-x:clip}}@media (max-width:389px){.fb .x-eq b.lo{font-size:15px;letter-spacing:-.05em}.fj-tabs button{padding:0 5px;letter-spacing:-.02em}.tile{letter-spacing:-.02em}}
.fiab .fj-how{margin-top:0;border-top:1px solid var(--line)}.fiab .fj-how>summary{padding:18px 0 4px}
.card,.mfeu .card{margin-bottom:16px;padding:16px;border:0}.gd-m{margin:0;padding-left:18px}.gd-m li{margin:8px 0}.gd{z-index:75}.foot{margin-top:32px}
/* en haut : la barre, posee sur la glace ; sur l'accueil elle fait partie des tribunes */
.topbar{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:0;height:var(--top);margin:0 calc(-1*var(--pad));padding:0 8px 0 var(--pad);background:var(--bg) var(--gl) 0 0/var(--gls)}
body:not(.x-acc) .topbar::after{content:"";position:absolute;left:0;right:0;top:100%;height:12px;background:linear-gradient(#fff 0 6px,var(--jau) 6px);box-shadow:0 3px 7px #0f1b2d22}body:not(.x-acc) .topbar{margin-bottom:12px}
.x-acc .topbar{background:linear-gradient(104deg,#0000 0 60%,var(--c2) 60.2%) 0 0/100% calc(var(--top) + 326px) no-repeat,radial-gradient(circle at 50% 50%,var(--p1) 2.1px,#0000 2.4px) 0 0/13px 13px,var(--c1)}.x-acc .topbar .mlig{color:var(--t1)}.x-acc .topbar .mic,.x-acc .topbar .accb{color:var(--t2)}
body.lig #content{display:none}
#tl{flex:1;min-width:0;display:flex;align-items:center;gap:9px}.mrq{flex:none;display:flex;align-items:center;gap:7px;color:var(--fg)}.x-acc .mrq{color:var(--t1)}.mrq svg{width:30px;height:30px;margin:1px;border-radius:8px;box-shadow:0 0 0 2px #fff}.mrq b{font:900 24px/1 var(--ft);white-space:nowrap}.mrq1 .mrq svg,.mrq2 .mrq b,.mrq3 .mrq{display:none}@media (max-width:899.9px){.topbar .mlig:not(.ret){position:relative;flex:0 0 auto;gap:6px;padding:0 11px 0 13px;font-family:inherit;font-size:17px;font-weight:800;line-height:1;text-transform:none}.topbar .mlig:not(.ret)::before{content:"";position:absolute;inset:6px 0;border:2px solid currentColor;border-radius:99px}.topbar .mlig:not(.ret) svg{width:15px}.mrq3 .mlig:not(.ret){flex-shrink:1}}@media (min-width:900px){.mrq{position:absolute;right:100%;top:0;height:100%}}@media (min-width:900px) and (max-width:1079.9px){.mrq{display:none}}.mlig{display:flex;align-items:center;gap:8px;max-width:100%;min-height:44px;padding:0;border:0;background:none;color:var(--fg);font:900 28px/1 var(--ft);text-transform:uppercase;white-space:nowrap}.mlig svg{flex:none;width:20px}.mlig.lo{font-size:23px}.mlig.ret{gap:4px;margin-left:-6px;font-size:25px}.mlig.ret svg{width:24px}
.mic,.accb{flex:none;display:grid;place-items:center;width:44px;height:44px;padding:0;border:0;border-radius:12px;background:none;color:var(--fg)}
.mic svg,.accb svg,.mlig svg,.mch svg{fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}.mic svg,.accb svg{width:24px}.accb.on{color:var(--acc2)}.x-acc .accb.on{color:var(--t2)}
#net{position:fixed;z-index:61;left:12px;right:12px;top:8px;max-width:520px;margin:0 auto;padding:12px 14px;border-radius:12px;background:var(--enc);color:#fff;font-size:16px;box-shadow:0 6px 18px #0f1b2d59}
.anim .mch3>li,.anim .tk-d,.anim .x-pl>.x-or,.anim .x-dl>.x-or{animation:dist .28s cubic-bezier(.2,1.35,.4,1) backwards}.mch3>li:nth-child(2),.tk-d:nth-child(2),.x-pl>.x-or:nth-child(2),.x-dl>.x-or:nth-child(2){animation-delay:.04s!important}.mch3>li:nth-child(n+3),.tk-d:nth-child(n+3),.x-pl>.x-or:nth-child(n+3),.x-dl>.x-or:nth-child(n+3){animation-delay:.08s!important}
/* barre du bas : la bande, et le palet (au foot, un carton jaune) qui glisse sous l'onglet choisi */
.bnav{--k:0;position:fixed;z-index:60;bottom:0;left:50%;transform:translateX(-50%);display:grid;grid-template-columns:repeat(4,1fr);width:100%;max-width:560px;padding-bottom:calc(12px + env(safe-area-inset-bottom));background:linear-gradient(var(--c1) 0 4px,#fff 4px var(--bn),var(--jau) var(--bn));box-shadow:0 -6px 16px #0f1b2d26}
.bnav::before{content:"";position:absolute;z-index:0;left:0;top:-6px;width:25%;height:var(--bn);background:none;transform:translateX(calc(var(--k)*100%));transition:transform .26s cubic-bezier(.3,1.2,.5,1)}
.bnav::after{content:"";position:absolute;z-index:0;left:7px;top:-6px;width:calc(25% - 14px);height:var(--bn);border-radius:50%/47%;background:radial-gradient(ellipse at 40% 24%,#3c464f,var(--pal) 60%);box-shadow:0 5px 0 #000,0 10px 10px #0f1b2d4d;transform:translateX(calc(var(--k)*(100% + 14px)));transition:transform .26s cubic-bezier(.3,1.2,.5,1)}
.bnav button{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;height:var(--bn);padding:0;border:0;background:none;color:var(--fg);font-size:16px;font-weight:700}
.bnav svg{width:23px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}.bnav .on{color:#fff}
.bnav .lv::after,.bnav .dm-on::before{content:"";position:absolute;top:8px;left:calc(50% + 12px);width:10px;height:10px;border:2px solid #fff;border-radius:50%;background:#e01f2a;box-sizing:content-box;margin:-2px}.bnav .dm-on::before{background:#0d7a45}.bnav .on.lv::after,.bnav .on.dm-on::before{border-color:var(--pal)}.bnav .on.lv::after{background:#ff5a50}
small{font-size:max(15px,.88em)}.mg{color:var(--muted);font-size:16px}p.mg{margin:0 0 8px}.mb{margin:16px 0!important}.vnote{margin:20px 0 0!important}.mfg{color:var(--acc2);font-weight:700}.mok{color:var(--ok);font-weight:700}.mko{color:var(--bad);font-weight:700}.mce{margin:10px 0 0;text-align:center}
.mvide{margin:16px 0;padding:22px 16px;border-radius:16px;background:var(--panel);color:var(--muted);text-align:center}.mfeu .mvide,.card .mvide{padding:0}.mav{margin:8px 0;color:var(--warn);font-weight:600}
/* boutons de choix : le palet montre ou tu es */
.gd-n{display:none}.mseg{display:flex;gap:8px;margin:16px 0 14px}.mseg button{flex:1 1 0;min-width:0;min-height:48px;padding:0 4px;border:0;border-radius:24px;background:#ffffffe6;color:var(--fg);font-size:17px;font-weight:700}
.mseg .on{background:radial-gradient(ellipse at 40% 20%,#3c464f,var(--pal) 62%);color:#fff;box-shadow:0 4px 0 #000,0 7px 9px #0f1b2d40}.mfeu .mseg button:not(.on),.card .mseg button:not(.on){background:var(--panel2)}
.mjrs{margin:10px calc(-1*var(--pad)) 4px;padding:4px var(--pad) 14px;overflow-x:auto;scrollbar-width:none}.mjrs::-webkit-scrollbar{display:none}.mjrs button{flex:1 0 auto;padding:0 17px;white-space:nowrap}
.mseg button:active,.mbt:active{transform:scale(.97)}.x-np{margin-top:20px}.x-gt+.x-pl{margin-top:-4px}
/* listes sur une carte blanche */
.mul{margin:0 0 16px;padding:2px 14px;border-radius:16px;background:var(--panel);list-style:none}.mul>li{border-bottom:1px solid var(--line)}.mul>li:last-child{border:0}.card .mul,.mfeu .mul,.mplb .mul{margin-bottom:8px;padding:0;border-radius:0;background:none}
.mli{display:flex;align-items:center;gap:12px;width:100%;min-height:64px;padding:10px 0;border:0;background:none;color:var(--fg);font-size:18px;text-align:left;text-decoration:none}.mli.bas{min-height:52px;font-size:17px}.mli.bas .mtx{flex:1 1 9.5em;min-width:42%;overflow-wrap:break-word}.mli.bas .mva{flex:0 1 auto;min-width:0;max-width:62%}
.mtx{flex:1;min-width:0;overflow-wrap:anywhere}.mtx b{display:block;font-weight:700;line-height:1.25}.mtx small{display:block;color:var(--muted);font-size:16px;line-height:1.35}
.mlo{flex:none;width:36px;height:32px;object-fit:contain}.mlo.tx{display:grid;place-items:center;font-size:16px;font-weight:800}
.mpc{flex:none;font:900 30px/1 var(--ft);white-space:nowrap}.mva{text-align:right;font-weight:700}.mch{flex:none;color:var(--dim)}.mch svg{display:block;width:22px}
.mco{flex:none;min-width:54px;text-align:right;font:900 26px/1 var(--ft)}.mco small{display:block;margin-top:2px;color:var(--muted);font:500 16px/1 var(--f)}
.mga{margin:14px 0 8px;padding:0;list-style:none}.mdi{color:var(--live);font-weight:700}
.mcs{display:block;width:100%;border:0;text-align:left;color:var(--fg)}.mcs .mli{min-height:0;padding:0}
.mch3>li{padding:4px 0}.pr-vd{margin-bottom:16px;border:0}
.mpl{display:block;width:100%;min-height:50px;margin:10px 0 16px;padding:0;border:0;border-radius:25px;background:var(--enc);color:#fff;font-size:17px;font-weight:700;text-align:center}
.mli>.x-gem{flex:none;width:28px;height:28px;margin:0}.mbt{display:block;width:100%;min-height:52px;margin:0 0 12px;padding:8px 14px;border:0;border-radius:14px;background:#fff;color:var(--fg);font-size:17px;font-weight:700}.mfeu .mbt,.card .mbt,.status .mbt{background:var(--panel2)}.mbt.p,.mfeu .mbt.p{background:var(--enc);color:#fff}.mdeux{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:12px}
.mpli{margin:0 0 12px;padding:0 14px;border-radius:14px;background:var(--panel)}.card .mpli,.mfeu .mpli{padding:0;border-top:1px solid var(--line);border-radius:0;background:none}.mpli summary{display:flex;align-items:center;gap:12px;min-height:64px;padding:8px 0;font-size:18px;cursor:pointer;list-style:none}.mpli summary::-webkit-details-marker{display:none}.mpli summary::after{content:"";flex:none;width:10px;height:10px;margin:0 6px 4px 0;border:solid var(--fg);border-width:0 2.5px 2.5px 0;transform:rotate(45deg)}.mpli[open] summary::after{margin-bottom:-4px;transform:rotate(-135deg)}.mplb{padding:0 0 16px}.mplb .card{margin:0 0 10px;padding:0}
.mint{flex:none;position:relative;width:50px;height:30px;border-radius:15px;background:#65738a}.mint::after{content:"";position:absolute;top:3px;left:3px;width:24px;height:24px;border-radius:50%;background:#fff;transition:transform .15s}.mint.on{background:#0d7a45}.mint.on::after{transform:translateX(20px)}
/* le bilan : les pepites d'abord, avec la tete de ceux qui sont passes */
.x-bls{margin-top:16px}.x-b1{padding:0}.x-b0{display:block;width:100%;padding:14px 16px 12px;border:0;background:none;color:inherit;text-align:left}.x-vt{display:block;margin:4px 16px 0;font-size:17px;font-weight:800}.x-b1 .x-vs{padding:0 10px 18px}
.x-he{margin-top:26px}.fs{display:none}.fi-c .fs-c,.fi-d .fs-d,.fi-s .fs-s{display:block}.mfa .fa-b{margin:8px 0 16px}.fs-s .vc-top,.fs-s .vc-photo{display:none}.fs-s .vc-front .vc-frame{padding-top:14px}
.tprof{grid-template-columns:repeat(3,minmax(0,1fr))}.tprof .tp-c{padding:12px 8px}.tprof .tp-c b{font-size:20px}
/* la carte du joueur, sans retournement */
.vcard{max-width:none;cursor:auto;perspective:none;user-select:text;-webkit-user-select:text}.vc-inner{display:block;transform:none;transition:none}.vc-face{border-radius:16px;border:0;-webkit-backface-visibility:visible;backface-visibility:visible}.vc-back{transform:none;margin-top:12px}.vc-ribbon,.vc-btitle{display:none}.vc-photo{width:100%;height:200px;margin:8px auto 12px;border:0;border-radius:12px;background:linear-gradient(104deg,var(--c1) 0 62%,var(--c2) 62.3%)}.vc-photo img{object-fit:contain;object-position:50% 100%}.vc-front .vc-frame{background:none}
.vc-bgrid b,.tv,.tp-c b,.chs-t b,.chs-t i,.mq b,.fi-b,.fx-cmp b,.pr-bg b,.pv-k b,.du-kt b{font-family:var(--ft);font-weight:900}.chs-t b{font-size:29px}.chs-t i{font-size:18px;color:inherit}.vc-bgrid b,.tv,.pr-bg b,.du-kt b{font-size:25px}
.tdr{flex:none;width:58px;font-size:16px}.tdr.ok{color:var(--ok)}.tdr.ko{color:var(--bad)}.tdg{display:grid;gap:12px;margin:8px 0 0;padding:0;list-style:none}.tdg li{display:flex;gap:10px;font-size:16px;color:var(--fg2)}.tdg b{color:var(--fg)}.tdg .glogo{flex:none;width:22px;height:22px}
/* tout bouton se touche facilement */
.seg button,.fj-tabs button,.clr-g,.back,.ch,.ca-jo,.sx-c,.du-pick select{min-height:44px}.addb{width:44px;height:44px}.gd-x{width:44px;height:44px}
/* fenetre du bas */
body.feuon{overflow:hidden}.mvo{position:fixed;inset:0;z-index:70;background:#0f1b2d99;animation:mvo .2s}@keyframes mvo{from{opacity:0}}
.mfeu{position:fixed;z-index:71;left:50%;bottom:0;transform:translateX(-50%);width:100%;max-width:560px;max-height:88vh;max-height:88dvh;overflow:auto;overscroll-behavior:contain;padding:18px 16px calc(24px + env(safe-area-inset-bottom));border-radius:22px 22px 0 0;background:linear-gradient(var(--c1) 0 5px,#fff 5px) 0 0/100% 100% no-repeat #fff;animation:mfeu .32s cubic-bezier(.2,1.1,.4,1)}@keyframes mfeu{from{transform:translate(-50%,70%)}}
.mhd{display:flex;align-items:center;gap:12px;margin-bottom:12px}.mhd>div{flex:1;min-width:0}.mhd b{display:block}.mhd>div>b{font:900 27px/.94 var(--ft);text-transform:uppercase}.mhd small{display:block;margin-top:3px;color:var(--muted);font-size:17px}.mhd .mic{margin:-6px -8px 0 0;align-self:flex-start}.mhd .x-av{width:84px;height:84px}.mhd .x-av img.ec{padding:14px}
.mfeu h2{margin-top:22px;font-size:23px}.mfeu .pr-pay{font-size:16px}.mfeu .pr-pay button{min-height:44px;padding:0 16px;font-size:16px}.mfeu .card{background:var(--panel2)}.mfeu .card .chs-t,.mfeu .card .pr-bg>div,.mfeu .card .fj-cat{background:#fff}
.mq{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:12px 0;text-align:center}.mq.d{grid-template-columns:1fr 1fr}.mq div{padding:11px 2px 9px;border-radius:12px;background:var(--panel2)}.mq b{display:block;font-size:29px;line-height:1}.mq small{color:var(--muted);font-size:16px}
.mpu{margin:0;padding:0 0 0 18px}.mpu li{margin:7px 0}.mac{margin-top:20px}.mac .mbt:last-child{margin-bottom:0}.mac .fa-b{width:100%;justify-content:center;margin:0;min-height:52px}
.mlgs{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.mlgs>*{display:grid;place-items:center;min-height:56px;padding:4px;border:0;border-radius:14px;background:var(--panel2);color:var(--fg);font-size:17px;font-weight:700;line-height:1.2;text-align:center;text-decoration:none}.mlgs .on{background:radial-gradient(ellipse at 40% 20%,#3c464f,var(--pal) 62%);color:#fff}
/* recherche plein ecran */
.msx{position:fixed;inset:0;z-index:70;display:flex;flex-direction:column;background:var(--bg) var(--gl) 0 0/var(--gls)}.msx[hidden]{display:none}.msx-t{display:flex;align-items:center;gap:4px;padding:6px 16px 6px 8px}.msx-t .search{flex:1}.msx .sx-dd{display:block;position:static;flex:1;min-height:0;max-height:none;overflow:auto;padding:0 16px 40px;border:0;border-radius:0;background:none;box-shadow:none}.msx .search input{height:48px;border:0;background:#fff;font-size:17px}.msx>*{width:100%;max-width:640px;margin-left:auto;margin-right:auto}.msx .sx-i{margin-bottom:8px;background:#fff}.msx .sx-c{border:0;background:#fff}.msx .sx-h{color:var(--fg)}.sx-n{font-size:17px}.sx-m{font-size:16px}
@media (max-width:389px){h1{font-size:29px}h2{font-size:24px}.x-hx h2{font-size:28px}.mseg{gap:6px}.mseg button{font-size:16px}.mjrs button{padding:0 14px}.bnav::after{left:3px;width:calc(25% - 6px);transform:translateX(calc(var(--k)*(100% + 6px)))}.mq b{font-size:26px}.mli{gap:10px}}
@media (min-width:600px){.x-acc .topbar{background:linear-gradient(104deg,#0000 0 40%,var(--c2) 40.2%) 0 0/100% calc(var(--top) + 326px) no-repeat,radial-gradient(circle at 50% 50%,var(--p1) 2.1px,#0000 2.4px) 0 0/13px 13px,var(--c1)}.mga{display:grid;grid-template-columns:1fr 1fr;gap:0 26px}.x-ma.xg{max-width:560px;margin-left:auto;margin-right:auto}}
@media (min-width:900px){.wrap{max-width:760px}.x-acc .topbar,.x-tri{box-shadow:-740px 0 0 var(--c1),-1480px 0 0 var(--c1),740px 0 0 var(--c2),1480px 0 0 var(--c2)}.x-bande{border-image:linear-gradient(var(--c2) 0 5px,#fff 5px 31px,var(--bb,var(--jau)) 31px) fill 0/0/0 100vw}body:not(.x-acc) .topbar::before{content:"";position:fixed;top:0;left:0;right:0;height:var(--top);z-index:-1;background:inherit}body:not(.x-acc) .topbar::after{border-image:linear-gradient(#fff 0 6px,var(--jau) 6px) fill 0/0/0 100vw}.bnav{top:6px;bottom:auto;width:420px;height:44px;padding:0;border-radius:22px;background:#fff;box-shadow:0 2px 6px #0f1b2d26}.bnav::before{display:none}.bnav::after{top:0;left:0;width:25%;height:44px;border-radius:22px;box-shadow:none;transform:translateX(calc(var(--k)*100%))}.bnav button{flex-direction:row;gap:6px;height:44px;font-size:16px}.bnav svg{width:20px}.bnav .lv::after,.bnav .dm-on::before{top:8px;left:22px}body{padding-bottom:24px}.mfeu{bottom:50%;border-radius:22px;transform:translate(-50%,50%);animation:none}.mli:hover b{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px}}
@media (max-width:359px){.mq{grid-template-columns:1fr 1fr}.mli{font-size:17px}}
"""
