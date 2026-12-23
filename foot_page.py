# -*- coding: utf-8 -*-
# ================== LA PAGE DU SITE FOOT ==================
# Structure de la page et code d'affichage. Le style vient de design.py.
from foot_design import CSS

HTML = r'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#0a0e14"><meta name="color-scheme" content="dark"><meta name="referrer" content="strict-origin-when-cross-origin"><title>Foot Analyzer by xLeo62</title>
__CSS__</head><body class="notabs fb"><div class="drwo" id="drwo"></div><aside class="drw" id="drw" aria-hidden="true"></aside><div class="wrap">
<div class="topbar" id="topbar"><button class="menub" id="menub" aria-label="Ouvrir le menu"><span class="hb"><i></i><i></i><i></i></span><b>Menu</b></button><div class="tb-loc" id="tbloc"></div><div class="search tb-sx"><input id="q" placeholder="Joueur ou équipe (ex : Mbappé)" autocomplete="off" enterkeyhint="search" aria-label="Rechercher"><button class="tb-lp" id="tbsearch" aria-label="Rechercher">&#128269;</button><div class="sx-dd" id="sxdd"></div></div><button class="accb" id="accb" aria-label="Mon compte (pronos)" title="Connexion">&#128100;</button></div>
<header><h1><span class="lgn">FOOT</span> <span class="p">ANALYZER</span><small>L1 &middot; Liga &middot; PL &middot; Bundesliga &middot; Serie A &middot; Coupes d’Europe &middot; Coupe de France &mdash; by xLeo62</small></h1><div class="hbtns"><a class="refresh sportsw hide" id="sportsw" href="/">&#127954; Hockey</a><button class="refresh" id="refresh" aria-label="Actualiser">&#8635; Actualiser</button></div></header>
<div class="lsw lsw5"><button data-lg="l1">L1<small>France</small></button><button data-lg="liga">Liga<small>Espagne</small></button><button data-lg="pl">PL<small>Angleterre</small></button><button data-lg="bl">Bundes.<small>Allemagne</small></button><button data-lg="sa">Serie A<small>Italie</small></button></div>
<div class="lsw lsweu"><button data-lg="ucl"><i class="eus">&#9733;</i>LDC<small>Ligue des champions</small></button><button data-lg="uel"><i class="eus">&#9733;</i>Europa<small>Ligue Europa</small></button><button data-lg="uecl"><i class="eus">&#9733;</i>Conf.<small>Ligue Conférence</small></button><button data-lg="cdf"><i class="eus fr3"></i>Coupe Fr.<small>Coupe de France</small></button></div>
<div class="syncb hide" id="syncb"></div>
<button class="legbtn" id="legbtn"><span>&#9432; Que veulent dire les % ?</span><span class="ar" id="legar">+</span></button>
<div class="leg hide" id="leg"><dl>
<dt>Le match</dt>
<dd><span class="k">1 &middot; N &middot; 2</span> = chance de <b>victoire de l’équipe à domicile</b> (1), de <b>match nul</b> (N) et de <b>victoire de l’équipe à l’extérieur</b> (2). La barre en 3 couleurs montre la même chose. En direct, ces chances bougent avec le score et les minutes restantes.</dd>
<dd><span class="k">Buts prévus 1,6 - 1,1</span> = nombre de buts <b>estimé</b> pour chaque équipe.</dd>
<dd><span class="k">+2,5 buts 54%</span> = chance qu’il y ait <b>au moins 3 buts</b> dans le match. <span class="k">Les 2 marquent 51%</span> = chance que <b>chaque équipe marque</b> au moins une fois.</dd>
<dd><span class="k">Score le + probable</span> = le score exact qui a le plus de chances d’arriver (souvent seulement 10 à 15 %).</dd>
<dt>Les joueurs</dt>
<dd><span class="k">But 34%</span> = chance que le joueur <b>marque au moins un but</b> dans le match <b>s’il joue</b> (selon la qualité de ses tirs, son temps de jeu, son poste et la défense adverse).</dd>
<dd><span class="k">Passe 18%</span> = chance qu’il fasse au moins une <b>passe décisive</b>. <span class="k">Décisif 45%</span> = un but <b>ou</b> une passe décisive. <span class="k">Doublé 8%</span> = au moins <b>2 buts</b>.</dd>
<dd><span class="k">Pépite</span> = un joueur peu attendu qui a de bonnes chances ce jour-là (adversaire faible derrière, bonne forme...).</dd>
<dt>Les autres chiffres</dt>
<dd><span class="k">V V N D V</span> = forme sur les <b>5 derniers matchs</b>, toutes compétitions (V = victoire, N = nul, D = défaite). Une case <b>entourée</b> = match de Coupe d’Europe.</dd>
<dt>Les coupes d’Europe</dt>
<dd><span class="k">LDC &middot; Europa &middot; Conférence</span> = Ligue des champions, Ligue Europa et Ligue Conférence. Chaque match porte sa phase : <b>phase de ligue</b> (journée 1 à 8), <b>barrages</b>, <b>8es</b>, <b>quarts</b>, <b>demies</b>, <b>finale</b>, avec <b>aller</b> ou <b>retour</b>.</dd>
<dd><span class="k">Qualification 64%</span> = au match retour, chance de <b>passer le tour</b> en comptant le score de l’aller (prolongation et tirs au but compris).</dd>
<dd>Les forces d’un club en Coupe d’Europe partent de son niveau dans <b>son championnat</b> (corrigé selon le niveau du championnat), puis s’ajustent avec ses matchs européens. C’est vrai aussi pour les <b>clubs étrangers</b> (Benfica, Ajax, Celtic...) : le site suit les résultats de leur championnat (Portugal, Pays-Bas, Écosse, Belgique, Turquie...), qui comptent aussi pour leur forme et leur fatigue.</dd>
<dd><span class="k">Risque</span> = à quel point le pronostic peut <b>se tromper</b> : faible, moyen ou élevé, d’après ce qui s’est passé dans des matchs qui ressemblent (fatigue, enjeu, absents...).</dd>
<dd><span class="k">Tirs cadrés</span> = tirs qui vont vers le but. <span class="k">Absents</span> = blessés et suspendus connus.</dd>
<dt>À retenir</dt>
<dd>Tout est une <b>estimation</b> calculée à partir des matchs de la saison, pas une certitude. Les compositions officielles arrivent environ 1 h avant le match : avant, ce sont les joueurs <b>probables</b>.</dd>
</dl></div>
<div id="content"></div>
<div class="foot">Estimations &middot; compositions probables avant l’annonce officielle &middot; Données : ESPN.</div>
</div>
<nav class="bnav" id="bnav" aria-label="Navigation"><button data-bn="accueil" class="on"><svg viewBox="0 0 24 24"><path d="M3 11 12 4l9 7"/><path d="M5 10v10h5v-6h4v6h5V10"/></svg><span>Accueil</span></button><button data-bn="matchs"><svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="M3 10h18M9 4v16"/></svg><span>Matchs</span></button><button data-bn="tips"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="0.8"/></svg><span>Pronos</span></button><button data-bn="avenir"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/></svg><span>À venir</span></button><button data-bn="live"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M6.3 6.3a8 8 0 0 0 0 11.4M17.7 6.3a8 8 0 0 1 0 11.4"/></svg><span>Live</span></button><button data-bn="menu"><svg viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16"/></svg><span>Menu</span></button></nav>
__DATA__
__JS__
</body></html>'''

JS = r'''var S=JSON.parse(document.getElementById('d0').textContent);
var LGS=S.lgs||[],LGN={};LGS.forEach(function(l){LGN[l.id]=l;});(S.fonds||[]).forEach(function(l){LGN[l.id]={id:l.id,nom:l.nom,court:l.court,fd:1};});
var LG=(function(){try{var v=localStorage.getItem('ftlg');if(LGN[v])return v;}catch(e){}return S.def||'l1';})();
var vue='accueil',ACC=S.acc||{m:[],eq:{}},ACCT=Date.now(),ACCL={},ACCLT={},ACCALL=false,D={},DT={},DDAY={},AV={},AVT={},AVDAY={},LV=null,LVT=0,FIAB={},FJ={},FJT='b',TEAMC={},PLC={},MC={},PIDX=null,PEQ=null;
var EQ={},selTeam=null,selPl=null,plBack=null,navFrom=null,openBox={},flipStep={},bData={},accChip=null;
function eqAdd(m){if(!m)return;for(var k in m){if(!m.hasOwnProperty(k))continue;var o=EQ[k]||{},n=m[k]||{};for(var j in n){if(n[j]!=null&&n[j]!=='')o[j]=n[j];}EQ[k]=o;}}
eqAdd(ACC.eq);
/* ---------- petits outils ---------- */
function esc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');}
function norm(s){s=String(s||'').toLowerCase();var m={'à':'a','á':'a','â':'a','ä':'a','ã':'a','å':'a','é':'e','è':'e','ê':'e','ë':'e','í':'i','ì':'i','î':'i','ï':'i','ó':'o','ò':'o','ô':'o','ö':'o','õ':'o','ø':'o','ú':'u','ù':'u','û':'u','ü':'u','ç':'c','ñ':'n','ß':'ss','ć':'c','č':'c','š':'s','ž':'z','ł':'l','ı':'i','ğ':'g','ş':'s'};var o='';for(var i=0;i<s.length;i++)o+=(m[s[i]]||s[i]);return o;}
function fjN(v){return v==null?'?':String(v).replace('.',',');}
var JS_=['dimanche','lundi','mardi','mercredi','jeudi','vendredi','samedi'],MS_=['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.'],ML_=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];
function pd(s){var p=String(s||'').split('-');return p.length===3?new Date(+p[0],+p[1]-1,+p[2]):null;}
function today(){var d=new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);}
function dplus(s,n){var d=pd(s);d.setDate(d.getDate()+n);return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);}
function dlabel(s){var t=today();if(s===t)return 'Aujourd’hui';if(s===dplus(t,1))return 'Demain';if(s===dplus(t,-1))return 'Hier';var d=pd(s);return d?JS_[d.getDay()].charAt(0).toUpperCase()+JS_[d.getDay()].slice(1)+' '+d.getDate()+' '+MS_[d.getMonth()]:s;}
function dcourt(s){var t=today();if(s===t)return 'Aujourd’hui';if(s===dplus(t,1))return 'Demain';if(s===dplus(t,-1))return 'Hier';var d=pd(s);return d?JS_[d.getDay()].slice(0,3)+'. '+d.getDate()+' '+MS_[d.getMonth()]:s;}
function dlong(s){var d=pd(s);return d?JS_[d.getDay()]+' '+d.getDate()+' '+ML_[d.getMonth()]:s;}
function fdate(s){var d=pd(s);return d?d.getDate()+' '+MS_[d.getMonth()]:s;}
function lgNom(lg){return (LGN[lg]||{}).nom||lg;}
function lgCourt(lg){return (LGN[lg]||{}).court||lg;}
function lgEu(lg){return !!(LGN[lg]||{}).eu;}
function lgCn(lg){return !!(LGN[lg]||{}).cn;}
function lgMk(lg){return lgCn(lg)?'<i class="fr3"></i>':(lgEu(lg)?'&#9733; ':'');}
function lgFd(lg){return !!(LGN[lg]||{}).fd;}
function ctag(lg,ph){return lg?'<span class="ctag c-'+esc(lgFd(lg)?'fd':lg)+'">'+esc(lgCourt(lg))+(ph?' &middot; '+esc(ph):'')+'</span>':'';}
function T_(t){return EQ[t]||{};}
function tn(t){var e=T_(t);return e.court||e.nom||e.ab||t;}
function tnom(t){var e=T_(t);return e.nom||e.court||e.ab||t;}
function tab(t){var e=T_(t);return e.ab||String(e.court||t).slice(0,3).toUpperCase();}
function logo(t,cls){var e=T_(t);return e.logo?'<img class="'+(cls||'slogo')+'" src="'+esc(e.logo)+'" data-ab="'+esc(tab(t))+'" alt="" loading="lazy">':'<i class="nl '+(cls||'slogo')+'">'+esc(tab(t))+'</i>';}
function shortN(n){n=String(n||'');var p=n.split(' ');return p.length>1&&n.length>15?p[0].charAt(0)+'. '+p.slice(1).join(' '):n;}
var POS={G:'Gardien',D:'Défenseur',M:'Milieu',F:'Attaquant'};
var ENJ={debut:'début de saison',fini:'saison finie',titre:'course au titre',condamne:'quasi condamné',maintien:'lutte pour le maintien',europe:'course à l’Europe',ventre:'ventre mou',normal:'milieu de tableau',top8:'course au top 8',barrage:'vers les barrages',danger:'menacé d’élimination',elimine:'éliminé',ko:'phase finale'};
function rkTxt(r){return r?(r===1?'1er':r+'e'):'';}
function f5(s){if(!s)return '';return '<span class="f5">'+String(s).split('').map(function(c){return '<i class="'+c+'">'+c+'</i>';}).join('')+'</span>';}
/* une image qui ne charge pas (logo, photo) : on met les initiales a la place */
/* photo absente : pour un joueur (data-wk), on demande une photo Wikipedia au serveur ; sinon l'initiale */
var PHW={};
function imgKo(t){if(t.getAttribute('data-ko'))return;t.setAttribute('data-ko','1');var ab=t.getAttribute('data-ab');
if(ab!=null&&t.parentNode){var i=document.createElement('i');i.className='nl '+(t.className||'');i.textContent=ab;t.parentNode.replaceChild(i,t);}else t.style.visibility='hidden';}
function phCred(pid,pg){var c=document.querySelector('.phcr[data-pid="'+pid+'"]');if(c&&pg)c.innerHTML='<a href="'+esc(pg)+'" target="_blank" rel="noopener">photo Wikipédia</a>';}
document.addEventListener('error',function(e){var t=e.target;if(!t||t.tagName!=='IMG'||t.getAttribute('data-ko'))return;var wk=t.getAttribute('data-wk');
if(wk&&!t.getAttribute('data-wkt')){t.setAttribute('data-wkt','1');t.style.visibility='hidden';
jget('photo.json?id='+encodeURIComponent(wk),15000).then(function(x){PHW[wk]=(x&&x.ok&&x.u)?{u:x.u,pg:x.pg||''}:{u:''};if(PHW[wk].u&&t.isConnected){t.style.visibility='';t.src=PHW[wk].u;phCred(wk,PHW[wk].pg);}else imgKo(t);}).catch(function(){imgKo(t);});return;}
imgKo(t);},true);
/* ---------- reseau ---------- */
var netFail=0;
function jget(u,ms){var ctl=window.AbortController?new AbortController():null,tm=setTimeout(function(){if(ctl)ctl.abort();},ms||20000);
return fetch(u,{credentials:'same-origin',cache:'no-store',signal:ctl?ctl.signal:undefined}).then(function(r){clearTimeout(tm);if(!r.ok)throw new Error('HTTP '+r.status);netFail=0;return r.json();}).catch(function(e){clearTimeout(tm);netFail++;throw e;});}
function api(p,b){return fetch(p,{method:b?'POST':'GET',credentials:'same-origin',cache:'no-store',headers:b?{'Content-Type':'application/json'}:{},body:b?JSON.stringify(b):undefined}).then(function(r){return r.json().catch(function(){return {ok:false,err:'Réponse illisible.'};});});}
/* ---------- chargements ---------- */
var ldg={};
var LDQ={};
function loadData(lg,d,force){var k=lg+'|'+(d||'');if(ldg[k])return;if(!d&&LDQ[lg])return;if(!force&&D[lg]&&(!d||D[lg].d===d)&&Date.now()-(DT[lg]||0)<90000)return;ldg[k]=1;if(d)LDQ[lg]=d;
jget('data.json?lg='+lg+(d?'&d='+d:'')+'&t='+Date.now(),30000).then(function(x){ldg[k]=0;if(d&&LDQ[lg]===d)LDQ[lg]=null;if(!x||!x.ok)return;eqAdd(x.eq);D[lg]=x;DT[lg]=Date.now();DDAY[lg]=x.d;syncBan();if(LG===lg&&(vue==='matchs'||vue==='classement'||vue==='fiab'||vue==='equipes'))render();if(drwOpen)drwBuild();}).catch(function(){ldg[k]=0;if(d&&LDQ[lg]===d)LDQ[lg]=null;if(LG===lg&&vue==='matchs'&&!D[lg])render();});}
/* accueil d'une seule competition (celle choisie en haut) ; ACCALL : toutes les competitions */
function accPar(){return !ACCALL&&LGN[LG]&&!LGN[LG].fd;}
function accAge(){return Date.now()-(accPar()?(ACCLT[LG]||0):ACCT);}
function accLoad(){if(accPar())loadAccL(LG);else loadAcc();}
function loadAccL(lg){if(ldg['al'+lg])return;ldg['al'+lg]=1;jget('accueil.json?lg='+lg+'&t='+Date.now(),30000).then(function(x){ldg['al'+lg]=0;if(!x||!x.ok)return;eqAdd(x.eq);ACCL[lg]=x;ACCLT[lg]=Date.now();if(vue==='accueil'&&LG===lg&&accPar())render();}).catch(function(){ldg['al'+lg]=0;});}
function loadAcc(){if(ldg.acc)return;ldg.acc=1;jget('accueil.json?t='+Date.now(),30000).then(function(x){ldg.acc=0;if(!x||!x.ok)return;eqAdd(x.eq);ACC=x;ACCT=Date.now();syncBan();if(vue==='accueil')render();}).catch(function(){ldg.acc=0;});}
function loadAv(lg){if(ldg['av'+lg])return;ldg['av'+lg]=1;jget('avenir.json?lg='+lg+'&t='+Date.now(),30000).then(function(x){ldg['av'+lg]=0;if(!x||!x.ok)return;eqAdd(x.eq);AV[lg]=x.days||[];AVT[lg]=Date.now();if(LG===lg&&(vue==='avenir'||vue==='fiab'))render();}).catch(function(){ldg['av'+lg]=0;if(LG===lg&&vue==='avenir'&&!AV[lg]){AV[lg]=null;render();}});}
function loadMatch(lg,id,cb){var k=lg+'|'+id,c=MC[k];if(c&&Date.now()-c.t<60000){cb(c.m);return;}
jget('match.json?lg='+lg+'&id='+id+'&t='+Date.now(),30000).then(function(x){if(x&&x.ok&&x.m){eqAdd(x.m.eq);MC[k]={t:Date.now(),m:x.m};cb(x.m);}else cb(null);}).catch(function(){cb(null);});}
function loadPidx(cb){if(PIDX){if(cb)cb();return;}if(ldg.pidx){return;}ldg.pidx=1;jget('players.json?t='+Date.now(),40000).then(function(x){ldg.pidx=0;if(!x||!x.ok)return;PIDX=x.p||[];PEQ=x.eq||{};for(var l in PEQ)eqAdd(PEQ[l]);if(cb)cb();sxRefresh();if(vue==='joueurs'||vue==='equipes')render();}).catch(function(){ldg.pidx=0;});}
/* ---------- bandeau : chargement de la saison ---------- */
function syncBan(){var el=document.getElementById('syncb');if(!el)return;var sy=(D[LG]&&D[LG].sync)||((ACC.sync||{})[LG]);
if(sy&&!sy.init){el.className='syncb';el.innerHTML='<b>Chargement de la saison '+esc(lgNom(LG))+' : '+(sy.pc||0)+' %</b><span>Le site récupère tous les matchs depuis août. Les pourcentages s’affinent pendant quelques minutes.</span>';}
else if(sy&&sy.n&&sy.det<sy.n*0.3&&sy.n>40){el.className='syncb';el.innerHTML='<b>Lecture des feuilles de match en cours</b><span>Les % des joueurs se complètent pendant quelques minutes.</span>';}
else{el.className='syncb hide';el.innerHTML='';}}
/* ---------- ligue choisie ---------- */
function setLeague(lg,noRender){if(!LGN[lg])return;LG=lg;try{localStorage.setItem('ftlg',lg);}catch(e){}
var cs=(document.body.className||'').split(' ').filter(function(c){return c&&c.indexOf('lg-')!==0;});cs.push('lg-'+lg);document.body.className=cs.join(' ');
var B=document.querySelectorAll('.lsw [data-lg]');for(var i=0;i<B.length;i++)B[i].classList.toggle('on',B[i].getAttribute('data-lg')===lg);
selTeam=null;selPl=null;ACCALL=false;syncBan();if(!noRender)render();}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('.lsw [data-lg]');if(!b)return;var lg=b.getAttribute('data-lg');if(lg!==LG){setLeague(lg);try{window.scrollTo(0,0);}catch(er){}}});
/* ---------- menu (tiroir) ---------- */
var drwOpen=false,drwSec={};
var VUES=[['accueil','&#8962;','Accueil'],['tips','&#127919;','Pronostics du site'],['matchs','&#9917;','Matchs'],['avenir','&#128197;','À venir'],['live','&#9679;','Live'],['paris','&#127942;','Pronos entre amis'],['equipes','&#128737;','Équipes'],['joueurs','&#128100;','Joueurs'],['classement','&#128202;','Classement'],['fiab','&#9673;','Fiabilité']];
var VNOMS={accueil:'Accueil',tips:'Pronostics du site',matchs:'Matchs',avenir:'À venir',live:'Live',paris:'Pronos entre amis',equipes:'Équipes',joueurs:'Joueurs',classement:'Classement',fiab:'Fiabilité'};
function drwSub(v){var X=D[LG],h='';
if(v==='matchs'){if(!X){loadData(LG);return '<div class="drw-e">Chargement&hellip;</div>';}if(!X.m.length)return '<div class="drw-e">Pas de match ce jour-là.</div>';
X.m.forEach(function(c){var en=c.st==='in',fin=c.st==='post';h+='<button class="drw-i" data-nav="'+LG+'|matchs|m|'+esc(c.id)+'"><span class="drw-mt">'+logo(c.h,'')+esc(tab(c.h))+' <em>'+(en||fin?c.bh+' - '+c.ba:'vs')+'</em> '+esc(tab(c.a))+logo(c.a,'')+'</span><small>'+(en?'<b class="live">EN DIRECT</b>':(fin?'Terminé':esc(c.hr||'')))+(c.p?' &middot; '+Math.max(c.p[0],c.p[2])+'% '+esc(tab(c.fav==='1'?c.h:c.a)):'')+'</small></button>';});return h;}
if(v==='equipes'){var E=(X&&X.eq)||(PEQ&&PEQ[LG])||{};var ks=Object.keys(E);if(!ks.length){loadData(LG);return '<div class="drw-e">Chargement&hellip;</div>';}
return '<div class="drw-gr">'+ks.sort(function(x,y){return String(tnom(x)).localeCompare(String(tnom(y)));}).map(function(c){return '<button class="drw-tm" data-nav="'+LG+'|equipes|t|'+esc(c)+'">'+logo(c,'')+'<span>'+esc(tn(c))+'</span></button>';}).join('')+'</div>';}
if(v==='joueurs'){h+='<button class="drw-i" data-nav="'+LG+'|joueurs|q|"><span>&#128269; Rechercher un joueur</span></button>';var top=[];
(X?X.m:[]).forEach(function(c){(c.jh||[]).concat(c.ja||[]).forEach(function(p){top.push(p);});});top.sort(function(p,q){return q.but-p.but;});
if(top.length){h+='<div class="drw-h">Chances de marquer ('+esc(X?dlabel(X.d).toLowerCase():'')+')</div>';top.slice(0,6).forEach(function(p){h+='<button class="drw-i" data-nav="'+LG+'|joueurs|p|'+esc(p.id)+'"><span>'+esc(p.nom)+'</span><b>'+p.but+'%</b></button>';});}return h;}
if(v==='fiab')return [['r','Risques des prochains matchs'],['m','Pronostic des matchs'],['b','% Buteur'],['a','% Passeur'],['p','% Décisif'],['2','% Doublé']].map(function(x){return '<button class="drw-i" data-nav="'+LG+'|fiab|f|'+x[0]+'"><span>'+x[1]+'</span></button>';}).join('');
return '';}
function drwBuild(){var el=document.getElementById('drw');if(!el)return;var X=D[LG];
var h='<div class="drw-top"><b>Menu</b><button class="drw-x" id="drwx" aria-label="Fermer le menu">&#10005;</button></div>';
var lgb=function(l){return '<button data-drwlg="'+l.id+'" class="'+(LG===l.id?'on':'')+'">'+(l.cn?'<i class="fr3"></i>'+esc(l.nom):esc(l.eu?{ucl:'LDC',uel:'Europa',uecl:'Conférence'}[l.id]||l.court:l.court))+'</button>';};
h+='<div class="drw-lg drw-lg5">'+LGS.filter(function(l){return !l.eu;}).map(lgb).join('')+'</div><div class="drw-lg drw-lg3">'+LGS.filter(function(l){return l.eu&&!l.cn;}).map(lgb).join('')+'</div>'+
(LGS.some(function(l){return l.cn;})?'<div class="drw-lg drw-lg1">'+LGS.filter(function(l){return l.cn;}).map(lgb).join('')+'</div>':'');
h+='<button class="drw-sr" data-nav="'+LG+'|search"><span>&#128269;</span> Rechercher un joueur ou une équipe</button>';
VUES.forEach(function(v){var sub=(v[0]==='matchs'||v[0]==='equipes'||v[0]==='joueurs'||v[0]==='fiab'),op=!!drwSec[v[0]];
var nb='';if(X&&v[0]==='matchs')nb=X.m.length;
var lv=v[0]==='live'&&LV&&(LV.m||[]).some(function(c){return c.st==='in';});
h+='<div class="drw-s'+(vue===v[0]?' cur':'')+(op?' op':'')+'"><div class="drw-r"><button class="drw-go" data-nav="'+LG+'|'+v[0]+'"><span class="drw-ic">'+v[1]+'</span>'+(v[0]==='classement'&&lgCn(LG)?'Tableau':v[2])+(nb!==''?' <i class="drw-nb">'+nb+'</i>':'')+(lv?' <i class="drw-live"></i>':'')+'</button>'+(sub?'<button class="drw-ex" data-drwex="'+v[0]+'" aria-label="Plus de choix">'+(op?'&#9662;':'&#9656;')+'</button>':'')+'</div>'+(sub&&op?'<div class="drw-sub">'+drwSub(v[0])+'</div>':'')+'</div>';});
if(typeof peMenu==='function')h+=peMenu();if(typeof dmMenu==='function')h+=dmMenu();
h+='<div class="drw-s"><div class="drw-r"><button class="drw-go" data-nav="'+LG+'|leg"><span class="drw-ic">&#9432;</span>Que veulent dire les % ?</button></div></div>';
var cm=document.body.classList.contains('calme');h+='<button class="drw-calme'+(cm?' on':'')+'" id="calmeb" aria-pressed="'+(cm?'true':'false')+'"><span class="dc-t"><b>Mode fluide</b><small>moins d’animations, pour les téléphones qui rament</small></span><span class="dc-s"><i></i></span></button>';
h+='<div class="drw-f">FOOT ANALYZER &middot; by xLeo62</div>';el.innerHTML=h;}
function drwShow(op){drwOpen=op;document.body.classList.toggle('drwon',op);var el=document.getElementById('drw');if(el)el.setAttribute('aria-hidden',op?'false':'true');if(op)drwBuild();}
var UTOUCH=0;['touchstart','wheel','keydown'].forEach(function(t){window.addEventListener(t,function(){UTOUCH=Date.now();},{passive:true});});
/* attend qu'un element apparaisse ; abandonne si on touche l'ecran entre-temps (pas de saut de page surprise) */
function whenEl(sel,fn,n,t0){n=n||0;t0=t0||Date.now();if(n&&UTOUCH>t0)return;var el=document.querySelector(sel);if(el){fn(el);return;}if(n<40)setTimeout(function(){whenEl(sel,fn,n+1,t0);},120);}
function navGo(lg,v,k,x,dh){drwShow(false);if(lg&&lg!==LG)setLeague(lg,true);
if(v==='search'){render();var q=document.getElementById('q');if(q)q.focus();return;}
if(v==='leg'){render();var lb=document.getElementById('leg');if(lb&&lb.classList.contains('hide')){var b=document.getElementById('legbtn');if(b)b.click();}whenEl('#legbtn',function(b){try{b.scrollIntoView({block:'start',behavior:'smooth'});}catch(e){}});return;}
if(v==='fiab'&&k==='f'&&x!=='m'&&x!=='r')FJT=x;
if(v==='joueurs'){selPl=k==='p'?String(x):null;plBack=k==='p'?navFrom:null;}navFrom=null;
if(v==='equipes'){selTeam=k==='t'?String(x):null;}
if(v==='matchs'&&k==='m'&&x){var c=findCard(LG,x),dd=c?c.d:dh;if(dd&&(!D[LG]||D[LG].d!==dd)){D[LG]=null;loadData(LG,dd,true);}}
vue=v;render();try{window.scrollTo(0,0);}catch(e){}
if(v==='matchs'&&k==='m')whenEl('[data-mid="'+x+'"]',function(el){try{el.scrollIntoView({block:'start',behavior:'smooth'});}catch(e){}el.classList.add('drw-flash');setTimeout(function(){el.classList.remove('drw-flash');},1800);});
if(v==='fiab'&&k==='f')whenEl(x==='r'?'.rqlist':(x==='m'?'.fiab:not(.fj)':'.fj'),function(el){try{el.scrollIntoView({block:'start',behavior:'smooth'});}catch(e){}});
if(v==='joueurs'&&k==='q')whenEl('#pq',function(q){q.focus();});}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;
if(t.closest('#menub')){drwShow(!drwOpen);return;}
if(t.closest('#drwo')||t.closest('#drwx')){drwShow(false);return;}
var lb=t.closest('[data-drwlg]');if(lb){var l=lb.getAttribute('data-drwlg');if(l!==LG)setLeague(l);drwBuild();return;}
var ex=t.closest('[data-drwex]');if(ex){var k=ex.getAttribute('data-drwex');if(drwSec[k])delete drwSec[k];else drwSec[k]=1;drwBuild();return;}
var n=t.closest('[data-nav]');if(n){var p=n.getAttribute('data-nav').split('|');navGo(p[0],p[1],p[2],p.slice(3).join('|'));}});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&drwOpen)drwShow(false);});
(function(){var x0=null,y0=0;document.addEventListener('touchstart',function(e){var t=e.touches[0];x0=drwOpen?t.clientX:null;y0=t.clientY;},{passive:true});
document.addEventListener('touchend',function(e){if(x0===null)return;var t=e.changedTouches[0];if(x0-t.clientX>60&&Math.abs(t.clientY-y0)<50)drwShow(false);x0=null;},{passive:true});})();
try{if(localStorage.getItem('calme')==='1')document.body.classList.add('calme');}catch(e){}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('#calmeb');if(!b)return;var on=!document.body.classList.contains('calme');document.body.classList.toggle('calme',on);try{localStorage.setItem('calme',on?'1':'0');}catch(er){}b.classList.toggle('on',on);b.setAttribute('aria-pressed',on?'true':'false');});
/* barre du bas */
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('#bnav [data-bn]');if(!b)return;var v=b.getAttribute('data-bn');if(v==='menu'){drwShow(!drwOpen);return;}navGo(LG,v);});
function bnSync(){var lv=LV&&(LV.m||[]).some(function(c){return c.st==='in';});var B=document.querySelectorAll('#bnav [data-bn]');for(var i=0;i<B.length;i++){var k=B[i].getAttribute('data-bn');B[i].classList.toggle('on',k===vue||(k==='menu'&&['accueil','tips','matchs','avenir','live'].indexOf(vue)<0));B[i].classList.toggle('lv',k==='live'&&!!lv);}}
function isDesk(){try{return window.matchMedia('(min-width: 1024px)').matches;}catch(e){return false;}}
function navSync(){bnSync();var el=document.getElementById('tbloc');if(el)el.innerHTML='<b>'+esc(vue==='tips'?'Tout le foot':lgNom(LG))+'</b><i>&#8250;</i><span>'+esc(VNOMS[vue]||vue)+'</span>';
var c=document.getElementById('content');if(c){var cs=(c.className||'').split(' ').filter(function(x){return x&&x.indexOf('v-')!==0;});cs.push('v-'+vue);c.className=cs.join(' ');}
if(isDesk()){var d=document.getElementById('drw');if(d){var y=d.scrollTop;drwBuild();d.scrollTop=y;}}}
(function(){var w0=isDesk();window.addEventListener('resize',function(){var w=isDesk();if(w!==w0){w0=w;if(w)drwShow(false);navSync();}});})();
/* legende */
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('#legbtn');if(!b)return;var l=document.getElementById('leg'),a=document.getElementById('legar');var op=l.classList.contains('hide');l.classList.toggle('hide',!op);if(a)a.textContent=op?'−':'+';});
/* ---------- recherche (barre du haut) ---------- */
function sxFind(q){var n=norm(q).trim();if(n.length<2)return null;var T=[],P=[],seen={};
var add=function(lg,E){for(var c in E){if(seen[c])continue;var t=E[c]||{};if(norm((t.nom||'')+' '+(t.court||'')+' '+(t.ab||'')).indexOf(n)>=0){seen[c]=1;T.push({lg:lg,c:c,t:t});}}};
if(PEQ){for(var l in PEQ)add(l,PEQ[l]);}else if(D[LG])add(LG,D[LG].eq);
if(PIDX){var vu={};PIDX.forEach(function(p){var nn=norm(p[1]);if(nn.indexOf(n)<0)return;var x={p:p,s:(nn.indexOf(n)===0||nn.indexOf(' '+n)>=0?0:1)-(p[2]===LG?0.5:(lgEu(p[2])?0:0.3))-p[6]/100},o=vu[p[0]];
if(!o){vu[p[0]]=x;P.push(x);}else if(x.s<o.s){o.p=p;o.s=x.s;}});}
P.sort(function(a,b){return a.s-b.s;});T.sort(function(a,b){return (a.lg===LG?0:1)-(b.lg===LG?0:1);});return {T:T,P:P};}
function sxHl(s,q){var n=norm(s),i=n.indexOf(norm(q).trim());if(i<0)return esc(s);var L=norm(q).trim().length;return esc(s.slice(0,i))+'<b>'+esc(s.slice(i,i+L))+'</b>'+esc(s.slice(i+L));}
function sxRes(q){var r=sxFind(q);if(!r)return '<div class="sx-e">Tape au moins 2 lettres : un joueur ou une équipe (5 championnats et coupes d’Europe).</div>';var h='<div class="sx-res">';
if(r.T.length){h+='<div class="sx-h">Équipes</div>';r.T.slice(0,5).forEach(function(x){h+='<button class="sx-i" data-sx="t" data-v="'+esc(x.lg+'|'+x.c)+'"><span class="sx-lg">'+logo(x.c,'')+'</span><span class="sx-tx"><span class="sx-n">'+sxHl(x.t.nom||x.c,q)+'</span><span class="sx-m">'+esc(lgNom(x.lg))+'</span></span><span class="sx-go">&#8250;</span></button>';});}
if(!PIDX){loadPidx();h+='<div class="sx-h">Joueurs</div><div class="sx-e ld">Chargement de la liste des joueurs&hellip;</div>';}
else if(r.P.length){h+='<div class="sx-h">Joueurs'+(r.P.length>12?' <span>'+r.P.length+' résultats</span>':'')+'</div>';r.P.slice(0,12).forEach(function(x){var p=x.p;
h+='<button class="sx-i" data-sx="p" data-v="'+esc(p[2]+'|'+p[0])+'"><span class="sx-ph"><i>'+esc(String(p[1]||'?').charAt(0))+'</i></span><span class="sx-tx"><span class="sx-n">'+sxHl(p[1],q)+'</span><span class="sx-m">'+esc(p[4])+' &middot; '+esc(lgCourt(p[2]))+' &middot; '+esc(POS[p[5]]||'')+' &middot; '+p[6]+' but'+(p[6]>1?'s':'')+'</span></span><span class="sx-go">&#8250;</span></button>';});}
if(!r.T.length&&PIDX&&!r.P.length)h+='<div class="sx-e">Aucun joueur ni aucune équipe ne correspond à « '+esc(q)+' ».</div>';return h+'</div>';}
function sxShow(){var dd=document.getElementById('sxdd'),q=document.getElementById('q');if(!dd||!q)return;dd.innerHTML=sxRes(q.value);dd.classList.add('on');}
function sxHide(){var dd=document.getElementById('sxdd');if(dd)dd.classList.remove('on');}
function sxRefresh(){var dd=document.getElementById('sxdd');if(dd&&dd.classList.contains('on'))sxShow();}
(function(){var q=document.getElementById('q');if(!q)return;q.addEventListener('focus',function(){loadPidx();sxShow();});q.addEventListener('input',sxShow);
q.addEventListener('keydown',function(e){if(e.key==='Enter'){var f=document.querySelector('#sxdd.on .sx-i');if(f)sxPick(f.getAttribute('data-sx'),f.getAttribute('data-v'));}if(e.key==='Escape'){sxHide();q.blur();}});})();
function sxPick(k,v){var p=String(v).split('|'),q=document.getElementById('q');sxHide();if(q){q.value='';q.blur();}if(k==='t')navGo(p[0],'equipes','t',p[1]);else if(k==='p')navGo(p[0],'joueurs','p',p[1]);}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;var i=t.closest('.sx-i');if(i){sxPick(i.getAttribute('data-sx'),i.getAttribute('data-v'));return;}
if(t.closest('#tbsearch')){var q=document.getElementById('q');if(q){q.focus();sxShow();}return;}if(!t.closest('.tb-sx'))sxHide();});
/* liens vers un joueur / une equipe / un match partout dans le site */
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;if(t.closest('#drw')||t.closest('.sx-dd')||t.closest('[data-flip]')&&!t.closest('.pl'))return;
var p=t.closest('[data-pid]');if(p){var lg=p.getAttribute('data-plg')||(p.closest('[data-lgc]')||{getAttribute:function(){return null;}}).getAttribute('data-lgc')||LG;navFrom=vue==='joueurs'?null:vue;navGo(lg,'joueurs','p',p.getAttribute('data-pid'));return;}
var tm=t.closest('[data-team]');if(tm){var lg2=tm.getAttribute('data-tlg')||(tm.closest('[data-lgc]')||{getAttribute:function(){return null;}}).getAttribute('data-lgc')||LG;navGo(lg2,'equipes','t',tm.getAttribute('data-team'));return;}
var g=t.closest('[data-goto]');if(g){var x=g.getAttribute('data-goto').split('|');navGo(x[0],x[1],x[2],x[3],x[4]);}});
/* ===================== LES CARTES DE MATCH ===================== */
function findCard(lg,id){var r=null;id=String(id);var sc=function(L){(L||[]).forEach(function(c){if(!r&&String(c.id)===id)r=c;});};
if(D[lg])sc(D[lg].m);sc(ACC.m);if(ACCL[lg])sc(ACCL[lg].m);(AV[lg]||[]).forEach(function(d){sc(d.m);});if(LV)sc(LV.m);return r;}
function bar3(p){return '<div class="bar bar3"><span class="h" style="width:'+p[0]+'%"></span><span class="n" style="width:'+p[1]+'%"></span><span class="a" style="width:'+p[2]+'%"></span></div>';}
function p3(c,p,lab){return '<div class="probs p3"><span>'+esc(tn(c.h))+' <b>'+p[0]+'%</b></span><span>'+(lab||'Nul')+' <b>'+p[1]+'%</b></span><span><b>'+p[2]+'%</b> '+esc(tn(c.a))+'</span></div>';}
function stTxt(c){if(c.st==='in')return '<span class="live">EN DIRECT '+esc(c.clk||'')+'</span>';if(c.st==='post')return '<span class="fin">TERMINÉ'+(c.ap?' &middot; APRÈS PROLONGATION':'')+(c.tab?' &middot; TIRS AU BUT '+c.tab[0]+'-'+c.tab[1]:'')+'</span>';if(c.st==='rep')return '<span class="fin">REPORTÉ</span>';return '';}
function evList(c){var E=(c.ev||[]).filter(function(e){return e.k!=='rouge'||true;});if(!E.length)return c.st==='in'?'<div class="small">Pas encore de but.</div>':'';
return '<div class="evs">'+E.map(function(e){var ic=e.k==='rouge'?'<i class="rc"></i>':'&#9917;',sd=e.t===c.a?' a':'';
return '<div class="ev'+sd+'"><span class="mn">'+esc(e.m||'')+'</span>'+logo(e.t,'glogo')+'<span class="sc"><span>'+ic+' <span class="pl"'+(e.p?' data-pid="'+esc(e.p)+'"':'')+'>'+esc(e.n||'?')+'</span>'+(e.k==='pen'?' <i class="tm">(pen.)</i>':'')+(e.k==='csc'?' <i class="tm">(c.s.c.)</i>':'')+'</span>'+(e.an&&e.k!=='pen'&&e.k!=='csc'&&e.k!=='rouge'?'<span class="as">passe : <span class="pl"'+(e.ap?' data-pid="'+esc(e.ap)+'"':'')+'>'+esc(e.an)+'</span></span>':'')+'</span></div>';}).join('')+'</div>';}
function verdict(c){if(c.st!=='post'||!c.res||!c.p)return '';var fav=c.fav==='1'?c.h:c.a,ok=c.res===c.fav;
var txt=ok?'&#10003; Pronostic réussi : '+esc(tn(fav))+' a gagné':(c.res==='N'?'&#10007; Match nul (favori : '+esc(tn(fav))+')':'&#10007; Surprise : '+esc(tn(c.res==='1'?c.h:c.a))+' a gagné');
return '<div class="verd"><span class="stamp '+(ok?'ok':'ko')+'">'+txt+'</span>'+(c.tab&&c.qw?'<span class="stamp tabq">'+esc(tn(c.qw))+' qualifié aux tirs au but</span>':'')+'</div>';}
/* proba en direct : il reste (95 - minute) minutes, avec les buts attendus d'avant match */
function liveP(c){if(!c.x||c.st!=='in')return null;var mn=parseInt(String(c.clk||'0'),10)||0,rem=Math.max(0,95-mn)/95,lh=c.x[0]*rem,la=c.x[1]*rem;
function po(k,l){if(l<=0)return k===0?1:0;var f=1;for(var i=2;i<=k;i++)f*=i;return Math.pow(l,k)*Math.exp(-l)/f;}
var a=0,n=0,b=0;for(var i=0;i<=8;i++)for(var j=0;j<=8;j++){var p=po(i,lh)*po(j,la),x=(c.bh||0)+i,y=(c.ba||0)+j;if(x>y)a+=p;else if(x===y)n+=p;else b+=p;}var s=a+n+b||1;
var r=[Math.round(100*a/s),Math.round(100*n/s)];r.push(100-r[0]-r[1]);return r;}
function fx(c){if(!c.p)return '';var s0=c.sc&&c.sc[0];return '<div class="fx">'+(s0?'<span>Score probable <b>'+esc(s0[0])+'</b></span>':'')+'<span>+2,5 buts <b>'+c.o25+'%</b></span><span>Les 2 marquent <b>'+c.btts+'%</b></span>'+(c.nab&&(c.nab[0]||c.nab[1])?'<span class="ab">Absents '+c.nab[0]+' / '+c.nab[1]+'</span>':'')+'</div>';}
function qualBox(c){var q=c.qual;if(!q)return '';var al=q[2],un=!al&&q[3],fi=!al&&!un;
return '<div class="qual"><div class="qh"><span>'+(fi?'&#127942; Vainqueur de la finale':'Qualification pour le tour suivant')+'</span>'+(al?'<em>Aller : '+esc(tn(al[0]))+' <b>'+al[2]+'-'+al[3]+'</b> '+esc(tn(al[1]))+'</em>':(un?'<em>tirs au but si égalité (pas de prolongation)</em>':'<em>prolongation et tirs au but compris</em>'))+'</div><div class="bar bar3"><span class="h" style="width:'+q[0]+'%"></span><span class="a" style="width:'+q[1]+'%"></span></div><div class="probs p3"><span>'+esc(tn(c.h))+' <b>'+q[0]+'%</b></span><span></span><span><b>'+q[1]+'%</b> '+esc(tn(c.a))+'</span></div></div>';}
function teamTop(c,s){var rk=c.rk?c.rk[s==='h'?0:1]:null,en=c.enj?c.enj[s==='h'?0:1]:null;return (rk?rkTxt(rk):'')+(en&&en!=='normal'&&en!=='debut'?' &middot; '+esc(ENJ[en]||en):'');}
function gameCard(c,o){o=o||{};var lv=c.st==='in',fin=c.st==='post',pl=liveP(c);
var h='<div class="card gm'+(lv?' islive':'')+'" data-mid="'+esc(c.id)+'" data-lgc="'+esc(c.lg)+'">';
if(o.lgTag||c.ph)h+='<div class="lgtag'+(lgEu(c.lg)?' eu c-'+esc(c.lg):'')+'">'+lgMk(c.lg)+esc(o.lgTag||!c.ph?lgNom(c.lg):'')+(c.ph?(o.lgTag?' &middot; ':'')+esc(c.ph):'')+'</div>';
if(lv||fin)h+='<div class="mtop'+(fin?' fin':'')+'">'+stTxt(c)+'</div>';
h+='<div class="teams"><div class="team" data-team="'+esc(c.h)+'"><div class="logo">'+logo(c.h,'')+'</div><div class="tn">'+esc(tnom(c.h))+'</div><div class="tr">'+teamTop(c,'h')+'</div></div><div class="vs">'+(lv||fin?'<b class="vsc">'+c.bh+'-'+c.ba+'</b>':'–')+'</div><div class="team" data-team="'+esc(c.a)+'"><div class="logo">'+logo(c.a,'')+'</div><div class="tn">'+esc(tnom(c.a))+'</div><div class="tr">'+teamTop(c,'a')+'</div></div></div>';
if(c.st==='rep')return h+'<div class="time">Match reporté</div></div>';
if(!lv&&!fin)h+='<div class="time">'+(o.jour?esc(dlabel(c.d))+' &middot; ':'')+esc(c.hr||'')+' (heure de Paris)</div>';
if(!c.p)return h+'<div class="small">Pronostic en cours de calcul&hellip;</div></div>';
h+='<div class="xg"><span class="n">'+fjN(c.x[0])+'</span><span class="l">BUTS PRÉVUS</span><span class="n">'+fjN(c.x[1])+'</span></div>';
if(pl){h+=bar3(pl)+p3(c,pl)+'<div class="ppre">en direct &middot; avant le match : '+c.p[0]+'% / '+c.p[1]+'% / '+c.p[2]+'%</div>';}
else{h+=bar3(c.p)+p3(c,c.p)+(fin?'<div class="ppre">pronostic d’avant match</div>':'');}
h+=fx(c)+qualBox(c)+verdict(c);
if(lv||fin)h+=evList(c);
if(c.rq&&!fin)h+=rqBox(c);
h+=boxBtn(c,'pb','Chances des joueurs','But &middot; Passe &middot; Décisif &middot; Doublé')+boxBtn(c,'cp',c.off?'Compositions officielles':'Compositions probables','titulaires, absents, forme');
return h+bcard(c)+'</div>';}
/* ---------- boites qui s'ouvrent (joueurs, compos, risques) ---------- */
function boxBtn(c,k,t,s){var key=k+'|'+c.lg+'|'+c.id,op=!!openBox[key];return '<button class="pbtn" data-box="'+esc(key)+'"><b>'+(op?'&#9662;':'&#9656;')+' '+t+'</b><span>'+s+'</span></button><div class="pbox" data-boxp="'+esc(key)+'" style="display:'+(op?'block':'none')+'">'+(op?boxIn(key):'')+'</div>';}
function boxIn(key){var p=key.split('|'),k=p[0],lg=p[1],id=p[2],c=findCard(lg,id)||{id:id,lg:lg},M=MC[lg+'|'+id];
if(k==='rq')return rqHtml(c,M&&M.m);
if(!M){loadMatch(lg,id,function(){boxPaint(key);});return '<div class="small">Chargement&hellip;</div>';}
return k==='pb'?pbIn(M.m):cmpIn(M.m);}
function boxPaint(key){var el=document.querySelector('[data-boxp="'+key+'"]');if(el&&el.style.display!=='none')el.innerHTML=boxIn(key);}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;var b=t.closest('[data-box]');if(!b)return;var key=b.getAttribute('data-box'),el=document.querySelector('[data-boxp="'+key+'"]');if(!el)return;
var op=el.style.display==='none';el.style.display=op?'block':'none';if(op){openBox[key]=1;el.innerHTML=boxIn(key);}else delete openBox[key];
var bb=b.querySelector('b');if(bb)bb.innerHTML=bb.innerHTML.replace(/^(▾|▸)/,op?'▾':'▸');});
function pTeam(M,s){var L=M['j'+s]||[],t=M[s],h='<div class="pbt">'+logo(t,'')+esc(tnom(t))+'</div>';if(!L.length)return h+'<div class="small">Pas encore assez de matchs joués pour cette équipe.</div>';
h+='<table class="gl10 ptab"><tr><th class="l">Joueur</th><th>But</th><th>Passe</th><th>Décisif</th><th title="Au moins 2 buts">Doublé</th></tr>';
L.forEach(function(p){h+='<tr data-pid="'+esc(p.id)+'"><td class="l w">'+esc(p.nom)+' <span class="tm">'+esc((POS[p.pos]||'').slice(0,3)+'.')+(p.off===1?' &middot; titulaire':(p.off===0?' &middot; remplaçant':(p.tit===0?' &middot; incertain':'')))+'</span></td><td'+(p.but>=30?' class="hl"':'')+'>'+p.but+'%</td><td'+(p.passe>=20?' class="hl"':'')+'>'+p.passe+'%</td><td'+(p.dec>=40?' class="hl"':'')+'>'+p.dec+'%</td><td'+(p.dbl>=8?' class="hl"':'')+'>'+p.dbl+'%</td></tr>';});return h+'</table>';}
function pbIn(M){return pTeam(M,'h')+pTeam(M,'a')+'<div class="small">Chance que le joueur <b>marque au moins 1 but</b>, donne au moins <b>1 passe décisive</b>, soit <b>décisif</b> (but ou passe) ou marque <b>2 buts ou plus</b> dans ce match : ses stats de la saison, son temps de jeu récent, la défense adverse et les buts attendus de son équipe. Touche un joueur pour ouvrir sa fiche.</div>';}
function pitch(X,s){if(!X||!X.xi||!X.xi.length)return '<div class="small">Composition indisponible.</div>';var L={G:[],D:[],M:[],F:[]};X.xi.forEach(function(p){(L[p[2]]||L.M).push(p);});
var lines=s==='a'?['F','M','D','G']:['G','D','M','F'];return '<div class="pitch '+s+'">'+lines.map(function(k){return L[k].length?'<div class="ln">'+L[k].map(function(p){return '<span class="pp" data-pid="'+esc(p[0])+'"><i>'+esc(p[3]||'')+'</i>'+esc(shortN(p[1]))+'</span>';}).join('')+'</div>':'';}).join('')+'</div>';}
function cmpIn(M){var h='';[['h',M.ch,M.absh],['a',M.ca,M.absa]].forEach(function(x){var t=M[x[0]],X=x[1];
h+='<div class="cmp-eq"><div class="cmp-h">'+logo(t,'')+'<b>'+esc(tnom(t))+'</b><span class="cmp-st2 '+(X&&X.off?'ok':'pr')+'">'+(X&&X.off?'officielle':'probable')+(X&&X.f?' &middot; '+esc(X.f):'')+'</span></div>'+pitch(X,x[0]);
var A=x[2]||[];h+='<div class="cmp-gt">Absents ou incertains <i>'+A.length+'</i></div>'+(A.length?'<div class="absl">'+A.map(function(a){return '<div class="ab1" data-pid="'+esc(a.id)+'"><b>'+esc(a.nom)+'</b> <span class="tm">'+esc(POS[a.pos]||'')+' &middot; '+a.g+' but'+(a.g>1?'s':'')+', '+a.a+' passe'+(a.a>1?'s':'')+'</span><small>'+esc(a.r)+'</small></div>';}).join('')+'</div>':'<div class="small" style="margin-top:2px">Aucun joueur important en moins.</div>')+'</div>';});
var neu=0,ncn=0,f=function(s,L){return '<div class="fo"><b>'+esc(tn(M[s]))+'</b> '+(L||[]).map(function(x){if(lgEu(x.lg)){neu++;if(lgCn(x.lg))ncn++;}return '<i class="fr '+x.r+(lgCn(x.lg)?' cn':(lgEu(x.lg)?' eu':''))+'" title="'+esc(fdate(x.d)+' '+lgCourt(x.lg)+(x.ph?' ('+x.ph+')':'')+' : '+(x.dom?'vs ':'à ')+tn(x.o)+' '+x.s+(x.tab?' (tirs au but '+x.tab[0]+'-'+x.tab[1]+')':''))+'">'+x.r+'</i>';}).join('')+'</div>';};
h+='<div class="cmp-gt">Forme (5 derniers matchs, toutes compétitions)</div>'+f('h',M.f5h)+f('a',M.f5a)+(neu?'<div class="small" style="margin-top:0">Case entourée = match de '+(ncn===neu?'Coupe de France':(ncn?'coupe (Coupe d’Europe ou Coupe de France)':'Coupe d’Europe'))+'.</div>':'');
if(M.h2h&&M.h2h.length)h+='<div class="cmp-gt">Déjà joué cette saison</div>'+M.h2h.map(function(x){return '<div class="small" style="margin:2px 0">'+esc(fdate(x.d))+' '+ctag(x.lg)+' : '+esc(tn(x.h))+' <b>'+x.bh+'-'+x.ba+'</b> '+esc(tn(x.a))+'</div>';}).join('');
var r=function(s,v,c,eu){return v==null?'':'<div class="small" style="margin:2px 0"><b>'+esc(tn(M[s]))+'</b> : '+(v<3.6?'<span class="warn">':'')+fjN(v)+' jours de repos'+(v<3.6?'</span>':'')+(c?' (dernier match : '+esc(c)+')':'')+(eu?' &middot; Coupe d’Europe en semaine':'')+'</div>';};
h+='<div class="cmp-gt">Repos</div>'+r('h',M.rh,M.lch,M.euh)+r('a',M.ra,M.lca,M.eua);
return h+'<div class="small">La composition probable vient des derniers matchs (titulaires réguliers, temps de jeu). L’officielle remplace la probable environ 1 h avant le coup d’envoi.</div>';}
/* ---------- la carte qui se retourne : buteurs, passeurs, decisifs ---------- */
var BK=['','but','passe','dec'],BC=['','b','a','p'],BT=[,'Qui va marquer ?','Qui va faire une passe décisive ?','Qui sera décisif ?'],BT2=[,'Qui devait marquer ?','Qui devait faire la passe ?','Qui devait être décisif ?'];
function bPick(c,s,i){var L=c['j'+s]||[],k=BK[i],t=L.filter(function(p){return p[k]!=null;}).slice().sort(function(a,b){return b[k]-a[k];}).slice(0,3),ids=t.map(function(p){return String(p.id);}),pp=c.pep&&c.pep[s]&&c.pep[s][BC[i]];
var out=t.map(function(p){return {p:p,pep:null};});
if(pp&&ids.indexOf(String(pp.id))<0){var q={id:pp.id,nom:pp.nom};q[k]=pp.v;out.push({p:q,pep:pp});}
else{var r=L.filter(function(p){return ids.indexOf(String(p.id))<0;}).sort(function(a,b){return b[k]-a[k];})[0];if(r)out.push({p:r,pep:null});}return out;}
function bCount(c,i){var o={};(c.ev||[]).forEach(function(e){if(e.k==='rouge'||e.k==='csc')return;var add=function(x){if(x)o[String(x)]=(o[String(x)]||0)+1;};if(i===1||i===3)add(e.p);if(i===2||i===3)add(e.ap);});return o;}
function bDots(i){var h='<div class="bc-dots">';for(var j=0;j<4;j++)h+='<i'+(j===i?' class="on"':'')+'></i>';return h+'</div>';}
function bFaceHtml(c,i){var st=c.st==='in'||c.st==='post';
if(i===0){var np=0;['h','a'].forEach(function(s){[1,2,3].forEach(function(j){if(c.pep&&c.pep[s]&&c.pep[s][BC[j]])np++;});});
return '<div class="bc-frame"><div class="bc-shine"></div><div class="bc-logos">'+logo(c.h)+'<span>VS</span>'+logo(c.a)+'</div><div class="bc-title">Buteurs, passeurs &amp; décisifs</div><div class="bc-sub">3 favoris + 1 pépite &#128142; par équipe</div>'+(np?'<div class="bc-pepn">'+np+' pépite'+(np>1?'s':'')+' repérée'+(np>1?'s':'')+' sur ce match</div>':'')+'<div class="bc-hint">&#8635; Touche : buteurs, passeurs, puis décisifs</div>'+bDots(0)+'</div>';}
var k=BK[i],cnt=bCount(c,i),hit=0,tot=0;
function col(s){var t=bPick(c,s,i),r='<div class="bc-col"><div class="bc-th">'+logo(c[s])+'<b>'+esc(tab(c[s]))+'</b></div>';
t.forEach(function(x){var p=x.p;tot++;var n=cnt[String(p.id)]||0;if(n)hit++;
r+='<div class="bc-r'+(n?' hit':'')+(x.pep?' pep':'')+'"><span class="bc-n">'+(x.pep?'<span class="gem">&#128142;</span>':'')+'<span class="pl" data-pid="'+esc(String(p.id))+'" title="'+esc(p.nom)+'">'+esc(shortN(p.nom))+'</span></span><span class="pch'+(i===1?'':' pa')+'">'+p[k]+'%</span>'+(i===3&&p.dbl!=null?'<span class="pch pt" title="Chance de marquer 2 buts ou plus">'+p.dbl+'</span>':'')+(n?'<span class="bc-ok">&#10003;'+(n>1?' x'+n:'')+'</span>':'')+'</div>';});
if(!t.length)r+='<div class="bc-vide">Pas encore assez de matchs joués.</div>';return r+'</div>';}
var cols=col('h')+col('a'),why='';
['h','a'].forEach(function(s){var pp=c.pep&&c.pep[s]&&c.pep[s][BC[i]];if(!pp)return;why+='<div class="bc-why"><span class="gem">&#128142;</span><span><b>'+esc(shortN(pp.nom||''))+'</b> '+pp.v+'%'+(pp.q>pp.v?' &rarr; <b>&asymp;'+pp.q+'%</b>':'')+(pp.why&&pp.why.length?' : '+esc(pp.why.join(' · ')):'')+'</span></div>';});
why=why?'<div class="bc-whys">'+why+'</div>':'<div class="bc-whys none">&#128142; Pas de pépite sur ce match : aucun petit % n’a d’occasion nette (4e choix = 4e favori).</div>';
var V=[,['a marqué','marqué'],['a fait la passe','fait la passe'],['a été décisif','été décisif']][i];
var foot=!st?'Le match n’a pas encore commencé':(!hit?(c.st==='post'?'Bilan : aucun des choix n’':'Aucun des choix n’')+V[0]:(c.st==='post'?'Bilan : ':'En direct : ')+'<b>'+hit+' sur '+tot+'</b> '+(hit>1?'ont':'a')+' '+V[1]);
return '<div class="bc-frame"><div class="bc-bt"><span>'+(st?BT2[i]:BT[i])+'</span><em>'+(i===3?'% décisif &middot; 2 buts+':'% avant match')+'</em></div><div class="bc-cols">'+cols+'</div>'+why+'<div class="bc-foot">'+foot+'</div>'+bDots(i)+'</div>';}
function bKind(i){return i===0?'dos':(i===1?'but':(i===2?'pas':'pas k-pts'));}
function bFace(c,i,b){return '<div class="bc-face k-'+bKind(i)+(b?' bc-b':'')+'">'+bFaceHtml(c,i)+'</div>';}
function bcard(c){if(!c.jh&&!c.ja)return '';var k=c.lg+c.id,st=flipStep[k]||0;bData[k]=c;var pair=st%2===0,cur=st%4,nxt=(st+1)%4;
return '<div class="bcard" data-flip="'+esc(k)+'" tabindex="0" role="button" aria-label="Retourner la carte : buteurs, passeurs puis décisifs probables"><div class="bc-inner" style="transform:rotateY(-'+(st*180)+'deg)">'+bFace(c,pair?cur:nxt,0)+bFace(c,pair?nxt:cur,1)+'</div></div>';}
function bflip(el){var k=el.getAttribute('data-flip'),c=bData[k];if(!c)return;var st=(flipStep[k]||0)+1;flipStep[k]=st;var inner=el.querySelector('.bc-inner'),fs=el.querySelectorAll('.bc-face');if(!inner||fs.length<2)return;
var pair=st%2===0,cur=st%4,tgt=pair?fs[0]:fs[1];tgt.className='bc-face k-'+bKind(cur)+(pair?'':' bc-b');tgt.innerHTML=bFaceHtml(c,cur);inner.style.transform='rotateY(-'+(st*180)+'deg)';}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;if(t.closest('[data-pid]'))return;var c=t.closest('[data-flip]');if(c)bflip(c);});
document.addEventListener('keydown',function(e){if(e.key!=='Enter'&&e.key!==' ')return;var c=e.target&&e.target.closest&&e.target.closest('[data-flip]');if(c){e.preventDefault();bflip(c);}});
/* ===================== MATCHS (une journee, une ligue) ===================== */
function rMatchs(){var X=D[LG];if(!X){loadData(LG);return '<div class="status">Chargement des matchs '+esc(lgNom(LG))+'&hellip;</div>';}
if(Date.now()-(DT[LG]||0)>120000)loadData(LG,X.d,true);
var h='<div class="dnav">'+(X.prev?'<button data-day="'+X.prev+'" aria-label="Jour précédent">&#8249; '+esc(dcourt(X.prev))+'</button>':'<span></span>')+'<b>'+esc(dlabel(X.d))+'<small>'+esc(dlong(X.d))+'</small></b>'+(X.next?'<button data-day="'+X.next+'" aria-label="Jour suivant">'+esc(dcourt(X.next))+' &#8250;</button>':'<span></span>')+'</div>';
if(!X.m.length)return h+'<div class="status">Aucun match '+esc(lgNom(LG))+' ce jour-là.</div>';
h+='<div class="plcount">'+X.m.length+' match'+(X.m.length>1?'s':'')+' &middot; heures de Paris</div>';
X.m.forEach(function(c){h+=gameCard(c);});return h+fiabLink();}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-day]');if(!b)return;var d=b.getAttribute('data-day');loadData(LG,d,true);
var c=document.getElementById('content');if(c)c.style.opacity='.55';setTimeout(function(){if(c)c.style.opacity='';},1500);});
function fiabLink(){var F=FIAB[LG];if(F===undefined){loadFiab(LG);return '';}if(!F||!F.n||F.n<20)return '';
return '<button class="card fiablink" data-goto="'+LG+'|fiab|f|m"><span>&#9673; Fiabilité '+esc(lgNom(LG))+' : le favori annoncé a gagné <b>'+F.taux+'%</b> du temps ('+F.n+' matchs, annoncé moyen '+F.attendu+'%)</span><em>&#8250;</em></button>';}
/* ===================== A VENIR ===================== */
function rAvenir(){var A=AV[LG];if(A===undefined||(A&&Date.now()-(AVT[LG]||0)>300000))loadAv(LG);
if(!A)return '<div class="status">'+(A===null?'Impossible de charger les prochains matchs. Réessaie dans un instant.':'Chargement des prochains matchs&hellip;')+'</div>';
if(!A.length)return '<div class="status">Pas d’autre match prévu dans les 12 prochains jours.</div>';
var i=Math.min(AVDAY[LG]||0,A.length-1),h='<div class="daychips">'+A.map(function(d,j){return '<button class="dchip'+(j===i?' on':'')+'" data-avd="'+j+'">'+esc(dlabel(d.d))+'<span>'+d.m.length+' match'+(d.m.length>1?'s':'')+'</span></button>';}).join('')+'</div>';
h+='<div class="plcount">'+esc(dlong(A[i].d))+' &middot; heures de Paris</div>';A[i].m.forEach(function(c){h+=gameCard(c);});return h;}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-avd]');if(!b)return;AVDAY[LG]=+b.getAttribute('data-avd');render();});
/* ===================== LIVE (les 5 championnats) ===================== */
function rLive(){if(!LV){pullLive();return '<div class="status">Chargement des scores&hellip;</div>';}var L=LV.m||[];
if(!L.length)return '<div class="status">Aucun match en cours ni dans les 3 prochaines heures.<br>Regarde l’onglet Matchs ou À venir.</div>';
var h='<div class="plcount">Championnats et coupes d’Europe &middot; mis à jour toutes les 30 s pendant les matchs</div>';
L.forEach(function(c){var en=c.st==='in',fin=c.st==='post',pl=liveP(c);
h+='<div class="card'+(en?' islive':'')+'" data-lgc="'+esc(c.lg)+'"><div class="lgtag'+(lgEu(c.lg)?' eu c-'+esc(c.lg):'')+'">'+lgMk(c.lg)+esc(lgNom(c.lg))+(c.ph?' &middot; '+esc(c.ph):'')+'</div><div class="lvhd"><div class="score">'+logo(c.h)+esc(tab(c.h))+' '+(en||fin?c.bh+' - '+c.ba:'<span class="tm">'+esc(c.hr)+'</span>')+' '+esc(tab(c.a))+logo(c.a)+'</div>'+(stTxt(c)||'<span class="tm">à venir</span>')+'</div>';
if(c.p){var P=pl||c.p;h+='<div class="lvp"><span class="lt">'+(pl?'Chances en direct':(fin?'Pronostic d’avant match':'Pronostic'))+'</span>'+bar3(P)+p3(c,P)+(pl?'<div class="ppre">avant le match : '+c.p[0]+'% / '+c.p[1]+'% / '+c.p[2]+'%</div>':'')+'</div>';}
if(fin&&c.p){var res=c.bh>c.ba?'1':(c.bh===c.ba?'N':'2');h+=verdict({st:'post',res:res,p:c.p,fav:c.fav,h:c.h,a:c.a});}
if(en||fin)h+=evList(c);
if(c.sx)h+='<div class="sxl"><span>Tirs cadrés <b>'+(c.sx[0].sot==null?'?':c.sx[0].sot)+' - '+(c.sx[1].sot==null?'?':c.sx[1].sot)+'</b></span><span>Possession <b>'+(c.sx[0].poss==null?'?':Math.round(c.sx[0].poss))+'% - '+(c.sx[1].poss==null?'?':Math.round(c.sx[1].poss))+'%</b></span></div>';
h+='<button class="lnk2" data-goto="'+esc(c.lg)+'|matchs|m|'+esc(c.id)+'">Voir le match en détail &#8250;</button></div>';});return h;}
var lvTimer=null;
function pullLive(){jget('live.json?v='+encodeURIComponent((LV&&LV.v)||'')+'&t='+Date.now(),15000).then(function(x){if(!x||!x.ok){planLive();return;}if(x.same&&LV){LVT=Date.now();bnSync();planLive();return;}eqAdd(x.eq);var old=LV;LV=x;LVT=Date.now();
var sig=function(L){return (L&&L.m||[]).map(function(c){return c.id+c.st+c.bh+c.ba;}).join(',');},ch=sig(old)!==sig(LV);
if(vue==='live')render();else if(ch&&old){if(vue==='matchs')loadData(LG,D[LG]&&D[LG].d,true);if(vue==='accueil')accLoad();}bnSync();planLive();}).catch(function(){planLive();});}
function planLive(){clearTimeout(lvTimer);var en=LV&&(LV.m||[]).some(function(c){return c.st==='in';}),bientot=LV&&(LV.m||[]).some(function(c){return c.st==='pre';});lvTimer=setTimeout(pullLive,document.hidden?300000:(en?2000:(bientot?60000:180000)));}
document.addEventListener('visibilitychange',function(){if(!document.hidden&&Date.now()-(LVT||0)>5000){clearTimeout(lvTimer);pullLive();}});
/* ===================== ACCUEIL (les 5 championnats) ===================== */
function accTile(cls,titre,go,corps){return '<div class="card acc-t '+cls+'"'+(go?' data-goto="'+go+'"':'')+'><div class="acc-h"><span>'+titre+'</span>'+(go?'<em>&#8250;</em>':'')+'</div>'+corps+'</div>';}
var CHIPS=[['but','&#9917; Buteurs du jour'],['fav','&#128170; Gros favoris'],['o25','&#128293; Matchs à buts'],['nul','&#129309; Nuls probables'],['btts','&#9878;&#65039; Les deux marquent'],['pep','&#128142; Pépites']];
function accList(k,M){var h='',pre=M.filter(function(c){return c.st==='pre'&&c.p;});
var row=function(c,v,sub){return '<button class="acc-r2" data-goto="'+esc(c.lg)+'|matchs|m|'+esc(c.id)+'"><span class="acc-m">'+logo(c.h)+'<b>'+esc(tn(c.h))+'</b><i>–</i><b>'+esc(tn(c.a))+'</b>'+logo(c.a)+'</span><span class="acc-v">'+v+'</span><small>'+esc(lgCourt(c.lg))+(c.ph?' ('+esc(c.ph)+')':'')+' &middot; '+esc(dlabel(c.d))+' '+esc(c.hr)+(sub?' &middot; '+sub:'')+'</small></button>';};
if(k==='but'||k==='pep'){var P=[];pre.forEach(function(c){['h','a'].forEach(function(s){if(k==='but')(c['j'+s]||[]).forEach(function(p){P.push({p:p,c:c,s:s,v:p.but});});else{var pp=c.pep&&c.pep[s]&&c.pep[s].b;if(pp)P.push({p:{id:pp.id,nom:pp.nom},c:c,s:s,v:pp.v,q:pp.q,why:pp.why});}});});
P.sort(function(a,b){return (b.q||b.v)-(a.q||a.v);});if(!P.length)return '<div class="acc-e">Rien pour le moment.</div>';
return P.slice(0,12).map(function(x,i){return '<div class="acc-p" data-pid="'+esc(x.p.id)+'" data-plg="'+esc(x.c.lg)+'"><span class="acc-rk">'+(i+1)+'</span><span class="acc-lg">'+logo(x.c[x.s])+'</span><span class="acc-pn">'+esc(x.p.nom)+'<small>'+esc(tn(x.c[x.s]))+' contre '+esc(tn(x.c[x.s==='h'?'a':'h']))+' &middot; '+esc(dlabel(x.c.d))+' '+esc(x.c.hr)+(x.why&&x.why.length?' &middot; '+esc(x.why[0]):'')+'</small></span><b>'+x.v+'%'+(x.q&&x.q>x.v?'<small>&asymp;'+x.q+'%</small>':'')+'</b></div>';}).join('')+(k==='pep'?'<div class="small">Une pépite = un petit % qui a une vraie occasion dans ce match (défense adverse perméable, adversaire fatigué, joueur habitué à surprendre&hellip;). &asymp; = estimation corrigée d’après les matchs déjà suivis.</div>':'');}
var S2={fav:function(c){return c.pf;},o25:function(c){return c.o25;},nul:function(c){return c.p[1];},btts:function(c){return c.btts;}}[k];
pre.sort(function(a,b){return S2(b)-S2(a);});if(!pre.length)return '<div class="acc-e">Rien pour le moment.</div>';
return pre.slice(0,10).map(function(c){var v=S2(c);return row(c,'<b>'+v+'%</b>',k==='fav'?esc(tn(c.fav==='1'?c.h:c.a))+' favori'+(c.rq?', risque '+RQN[c.rq.nv]:''):(k==='o25'?fjN(Math.round((c.x[0]+c.x[1])*10)/10)+' buts attendus':(k==='nul'?'score probable '+esc((c.sc&&c.sc[0]&&c.sc[0][0])||''):'')));}).join('');}
function enLg(lg){return 'en '+lgNom(lg);}
function rAccueil(){var par=accPar(),A=par?(ACCL[LG]||{m:(ACC.m||[]).filter(function(c){return c.lg===LG;}),fin:ACC.fin,next:ACC.next,fb:ACC.fb,tmp:1}):ACC,M=A.m||[];
if(accAge()>(M.length&&!A.tmp?120000:15000))accLoad();var h='';
var live=M.filter(function(c){return c.st==='in';}),pre=M.filter(function(c){return c.st==='pre'&&c.p;});
var quand=A.fin&&A.fin!==dplus(today(),1)?'d’ici '+esc(dlabel(A.fin).toLowerCase()):'aujourd’hui et demain';
if(par)h+='<div class="acc-intro">'+(M.length?'<b>'+M.length+' match'+(M.length>1?'s':'')+'</b> '+esc(enLg(LG))+' '+quand:(A.tmp?'Chargement&hellip;':'Pas de match '+esc(enLg(LG))+' dans les 3 prochaines semaines.'))+
' &middot; <button class="acc-sw" data-accall="1">Toutes les compétitions</button></div><div class="acc">';
else h+='<div class="acc-intro">'+(M.length?'<b>'+M.length+' matchs</b> au programme '+quand+', toutes compétitions':'Pas de match dans les prochains jours.')+
' &middot; <button class="acc-sw" data-accall="0">Seulement : '+esc(lgNom(LG))+'</button></div><div class="acc">';
var hero=live[0];if(!hero&&pre.length){var b=null;pre.forEach(function(c){var r=(c.rk&&c.rk[0]&&c.rk[1])?c.rk[0]+c.rk[1]:40,e=Math.abs(c.p[0]-c.p[2])+r;if(!b||e<b.e)b={c:c,e:e};});hero=b&&b.c;}
if(hero){var c=hero,en=c.st==='in',P=liveP(c)||c.p,s0=c.sc&&c.sc[0];
h+='<div class="card acc-t acc-hero'+(en?' islive':'')+'" data-goto="'+esc(c.lg)+'|matchs|m|'+esc(c.id)+'"><div class="acc-h"><span>'+(en?'<b class="live">EN DIRECT</b> Le match du moment':'Le match à suivre')+' &middot; '+esc(lgNom(c.lg))+'</span><em>&#8250;</em></div>'+
'<div class="acc-vs"><div class="acc-tm">'+logo(c.h)+'<b>'+esc(tab(c.h))+'</b><small>'+esc(tn(c.h))+'</small></div><div class="acc-mid">'+(en?'<div class="acc-sc">'+c.bh+'<i>-</i>'+c.ba+'</div><div class="acc-st">'+esc(c.clk)+'</div>':'<div class="acc-hr">'+esc(c.hr)+'</div><div class="acc-st">'+esc(dlabel(c.d))+'</div>')+'</div><div class="acc-tm">'+logo(c.a)+'<b>'+esc(tab(c.a))+'</b><small>'+esc(tn(c.a))+'</small></div></div>'+
bar3(P)+'<div class="acc-pc"><span>'+P[0]+'%</span><span class="acc-lab">nul '+P[1]+'%'+(s0&&!en?' &middot; score probable <b>'+esc(s0[0])+'</b>':'')+'</span><span>'+P[2]+'%</span></div></div>';}
h+=accPro();
var rows='';(live.length?live:((par&&A.res)||M.filter(function(c){return c.st==='post';}))).slice(0,6).forEach(function(c){var en=c.st==='in';rows+='<div class="acc-r'+(en?' on':'')+'"><span class="acc-rt">'+logo(c.h)+esc(tab(c.h))+'</span><span class="acc-rs">'+c.bh+' - '+c.ba+'</span><span class="acc-rt r">'+esc(tab(c.a))+logo(c.a)+'</span><span class="acc-re">'+(en?'<b class="live">'+esc(c.clk)+'</b>':(c.tab?'TAB '+c.tab[0]+'-'+c.tab[1]:'FIN'))+'</span></div>';});
h+=accTile('acc-wide',live.length?'En direct':'Derniers résultats',live.length||!par?'|live':LG+'|matchs',rows||'<div class="acc-e">'+(par?'Pas encore de résultat ces 30 derniers jours.':'Aucun match en cours.')+'</div>');
var fav=null;pre.forEach(function(c){if(!fav||c.pf>fav.pf)fav=c;});
h+=accTile('','Le grand favori',fav?fav.lg+'|matchs|m|'+fav.id:'',fav?'<div class="acc-big">'+logo(fav.fav==='1'?fav.h:fav.a)+'<b>'+fav.pf+'</b><i>%</i></div><div class="acc-sub">'+esc(tn(fav.fav==='1'?fav.h:fav.a))+' <span>contre '+esc(tn(fav.fav==='1'?fav.a:fav.h))+'</span></div>':'<div class="acc-e">&mdash;</div>');
var top=null;pre.forEach(function(c){['h','a'].forEach(function(s){(c['j'+s]||[]).forEach(function(p){if(!top||p.but>top.p.but)top={p:p,c:c,s:s};});});});
h+=accTile('','Joueur à surveiller','',top?'<div class="acc-big" data-pid="'+esc(top.p.id)+'" data-plg="'+esc(top.c.lg)+'"><b>'+top.p.but+'</b><i>%</i></div><div class="acc-sub" data-pid="'+esc(top.p.id)+'" data-plg="'+esc(top.c.lg)+'">'+esc(top.p.nom)+' <span>de marquer &middot; '+esc(tn(top.c[top.s]))+'</span></div>':'<div class="acc-e">&mdash;</div>');
h+='</div>';
var k=accChip||'but';h+='<div class="chips">'+CHIPS.map(function(x){return '<button class="ch'+(x[0]===k?' on':'')+'" data-accc="'+x[0]+'">'+x[1]+'</button>';}).join('')+'</div><div class="card acc-list">'+accList(k,M)+'</div>';
h+='<div class="acc acc5">';LGS.forEach(function(l){var n=M.filter(function(c){return c.lg===l.id;}),nl=n.length,ld=n.some(function(c){return c.st==='in';}),nx=(A.next||ACC.next||{})[l.id],F=(A.fb||ACC.fb||{})[l.id];
if(A.cnt){var cn=A.cnt[l.id]||[0,0];nl=cn[0];ld=cn[1]>0;}
h+='<div class="card acc-t acc-lgt'+(l.eu?' eu c-'+l.id:'')+(l.id===LG&&par?' cur':'')+'" data-goto="'+l.id+'|'+(par&&l.id!==LG?'accueil':'matchs')+'"><div class="acc-h"><span>'+lgMk(l.id)+esc(l.nom)+'</span><em>&#8250;</em></div><div class="acc-sub">'+(nl?'<b>'+nl+'</b> match'+(nl>1?'s':'')+' '+(ld?'<b class="live">dont en direct</b>':''):(nx?'Prochain : '+esc(dlabel(nx)):'—'))+(F&&F.n>=20?'<br><span>favori gagnant '+F.taux+'% ('+F.n+' matchs)</span>':'')+'</div></div>';});
h+='</div>'+(typeof peHtml==='function'?peHtml():'');return typeof FA!=='undefined'&&FA?faAcc(h):h;}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-accc]');if(!b)return;accChip=b.getAttribute('data-accc');render();});
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-accall]');if(!b)return;ACCALL=b.getAttribute('data-accall')==='1';render();});
/* ===================== PRONOSTICS DU SITE (tout le foot) : joueurs a tenter, grosses cotes, tickets prudents et tickets, vrais resultats, bilan ===================== */
/* une seule reserve pour tout le foot : les 5 championnats et les 3 coupes d'Europe ensemble */
var PRO=null,PROT=0,PROW={},PROUT=null,PROLD=0;
var PRML={b:'Buteur',d:'Buteur ou passeur',a:'Passeur décisif','2':'Doublé',e:'Buteur et passeur',p:'2 passes décisives ou +',db:'Double chance buteur',v:'Victoire (90 min)',dc:'Victoire ou nul (90 min)'},PRTIT={d:1,a:1,e:1,p:1};
var PRVL={db:'double chance buteur',v:'victoire d&#39;une équipe',dc:'victoire ou nul',d:'buteur ou passeur'};
function prRe(){if(vue==='tips'||vue==='accueil')render();}
function loadPro(force){if(PROLD)return;if(!force&&PRO&&Date.now()-PROT<120000)return;PROLD=1;
jget('pronos.json?t='+Date.now(),30000).then(function(d){PROLD=0;PROT=Date.now();PRO=d||{ok:false};if(PRO.eq)eqAdd(PRO.eq);prRe();
clearTimeout(PROUT);var w=PRO.charge?30000:(PRO.ub&&PRO.ub.att&&!PRO.fige?15000:0);if(w)PROUT=setTimeout(function(){if(!document.hidden&&(vue==='tips'||vue==='accueil'))loadPro(true);},w);})
.catch(function(){PROLD=0;PROT=Date.now()-90000;if(!PRO){PRO={ok:false};if(vue==='tips')render();}});}
function prQuand(P){var j=P&&P.night,t=today();if(!j)return '';if(j===t)return 'aujourd’hui';if(j===dplus(t,1))return 'demain';return 'le '+dlong(j);}
function prSoir(P){var j=P&&P.night,t=today();if(!j||j===t)return 'aujourd’hui';if(j===dplus(t,1))return 'demain';return 'ce jour-là';}
function prDateLigne(P){var cps=P.cps||[],n=P.njour||0;
return '<div class="pr-nt">&#128197; Matchs du '+esc(dlong(P.night))+' &middot; heures de Paris</div>'+(cps.length?'<div class="pr-cps">'+(n?'<span class="pr-cpn"><b>'+n+'</b> match'+(n>1?'s':'')+'</span>':'')+cps.map(function(lg){return ctag(lg);}).join('')+'</div>':'');}
function prC(c){return (+c||0).toFixed(2).replace('.',',');}
function prCt(x){return x&&x.ub?'cote Unibet':'cote estimée';}
function prUb(P){var u=P&&P.ub;if(!u||!u.on)return '<div class="pr-warn">&#9888;&#65039; Cotes <b>estimées</b>, marge des sites comprise : vérifie toujours la vraie cote sur ton site de paris.</div>';
var hs=!u.hors?'':(P.fige?' '+u.hors+' match'+(u.hors>1?'s':'')+' n’avai'+(u.hors>1?'ent':'t')+' pas encore de paris joueurs sur Unibet : pas pris en compte.':' '+u.hors+' match'+(u.hors>1?'s':'')+' '+(u.hors>1?'n’ont':'n’a')+' pas encore de paris joueurs sur Unibet : ajouté'+(u.hors>1?'s':'')+' dès qu’Unibet les ouvre.');
if(u.m)return '<div class="pr-ub ok"><b>&#9989; Uniquement des paris proposés sur Unibet</b><span>Avec les vraies cotes Unibet'+(u.h?' relevées à '+esc(u.h):'')+(u.ko&&!P.fige?' (Unibet ne répond plus depuis, on garde ce relevé)':'')+'.'+hs+' Les cotes bougent : vérifie toujours sur Unibet avant de valider.</span></div>';
if(u.att&&!P.fige)return '<div class="pr-ub att"><b>&#8987; Lecture des paris proposés sur Unibet&hellip;</b><span>En attendant : liste et cotes <b>estimées</b> (certains joueurs ne sont peut-être pas sur Unibet). La page se met à jour toute seule.</span></div>';
if(u.ok&&!u.ne)return '<div class="pr-ub att"><b>&#8987; Unibet n’a pas encore ouvert les paris joueurs de ces matchs</b><span>Pour l’instant : liste et cotes <b>estimées</b>. Dès qu’Unibet les ouvre, le site ne garde que ses paris, avec ses vraies cotes.</span></div>';
return '<div class="pr-ub ko"><b>&#9888;&#65039; Liste Unibet indisponible pour le moment</b><span>Cotes <b>estimées</b> : certains joueurs ne sont peut-être pas proposés sur Unibet. Vérifie toujours sur ton site de paris.</span></div>';}
function prE(v){v=+v||0;return (Math.abs(v)>=100?v.toFixed(0):v.toFixed(2)).replace('.',',');}
function prP(v){v=+v||0;return (v>=10?String(Math.round(v)):v.toFixed(1).replace('.',','));}
/* le match du joueur : competition, son equipe soulignee (domicile a gauche), heure de Paris */
function prMatch(x){var a=esc(tn(x.eq)),b=esc(tn(x.opp));return ctag(x.cp,x.ph)+' '+(x.dom?'<u>'+a+'</u> – '+b:b+' – <u>'+a+'</u>')+' &middot; '+esc(x.h||'');}
function prRes(r,lab){return r==='g'?'<span class="pr-r g">&#10003; '+(lab?'Gagné':'Passé')+'</span>':(r==='p'?'<span class="pr-r p">&#10007; '+(lab?'Perdu':'Raté')+'</span>':(r==='r'?'<span class="pr-r v">&#8634; Remboursé</span>':''));}
function prVal(x){var c=+x.c||0;if(c<=1)return '';var im=100/c,pe=+x.pe||0;
return '<div class="pr-val"><span>La cote <b>'+prC(c)+'</b> suppose <b>'+prP(im)+'&nbsp;%</b> de chances</span><span class="'+(pe>=im+0.5?'up':'eq')+'">le site en voit <b>'+prP(pe)+'&nbsp;%</b></span></div>';}
function prRrB(x){var r=+x.rr||0;if(!r||Math.abs(r-1)<0.04)return '';var v=Math.round((r-1)*100);return '<span class="pr-rrb '+(v>0?'up':'dn')+'">'+(v>0?'&#9650; vrais résultats +':'&#9660; vrais résultats &minus;')+Math.abs(v)+'&nbsp;%</span>';}
/* variantes : la double chance buteur montre les 2 joueurs (chacun cliquable), le resultat montre l'equipe */
function prVar(x){return x&&(x.k==='db'||x.k==='v'||x.k==='dc');}
function prWho(x){if(x.k==='db'&&x.p2&&x.nn)return '<span class="pr-dbn" style="font-size:15px;line-height:1.4">'+x.p2.map(function(p,i){return '<b class="pl" data-pid="'+esc(p)+'" data-plg="'+esc(x.cp)+'">'+esc(x.nn[i]||'?')+'</b>'+(x.pp?'&nbsp;<small style="opacity:.8">'+prP(x.pp[i])+'&nbsp;%</small>':'');}).join(' <i style="font-style:normal;opacity:.7">ou</i> ')+'</span>';
if(x.k==='v'||x.k==='dc'){var t=esc(tn(x.eq)||x.n);return '<b>'+(x.k==='v'?t+' gagne':t+' gagne ou nul')+'</b>';}
return '<b class="pl" data-pid="'+esc(x.pid)+'" data-plg="'+esc(x.cp)+'">'+esc(x.n)+'</b>';}
function prMkS(k){return k==='db'?' style="background:rgba(255,99,146,.15);color:#ff7aa2"':(k==='v'||k==='dc'?' style="background:rgba(64,160,255,.15);color:#5fb0ff"':'');}
function prPp(x){return x&&x.pep?'<span class="pr-rrb" style="background:rgba(76,201,240,.15);color:#4cc9f0">&#128142; pépite</span>':'';}
function prNv(x){if(x.k!=='v'||x.nv==null)return '';var c=['#2fcf7c','#f6c64a','#ff6b6b'][x.nv]||'#999';return '<span class="pr-rrb" style="background:rgba(127,127,127,.12);color:'+c+'">risque '+(['faible','moyen','élevé'][x.nv]||'?')+'</span>';}
/* est-ce bien payé ? vraie cote Unibet : ce que 10 € joués rendent en moyenne ; cote estimée : la cote à partir de laquelle ça vaut le coup */
var PRPAY=1.03,PRJUST=0.95,PRO_D={};
function prRd(x){return (+x.pe||0)*(+x.c||0)/100;}
function prFini(x){return x.r==='g'||x.r==='p'||x.r==='r';}
function prCmin(p){p=(+p||0)/100;if(p<=0)return 0;for(var c=1.03/p;c<60;c+=c<4?0.05:0.1)if((p+Math.pow(c,-1/0.88))/2*c>=PRPAY)return Math.ceil(c*20-1e-6)/20;return 0;}
function prPayB(r){return r>=PRPAY?'<b class="pr-pb up">Bien payé</b>':(r>=PRJUST?'<b class="pr-pb eq">Payé juste</b>':'<b class="pr-pb dn">Mal payé</b>');}
function prPaye(x){if(prFini(x)||!(+x.pe)||!(+x.c>1))return '';if(x.ub){var r=prRd(x);return '<div class="pr-pay">'+prPayB(r)+'<span>10&nbsp;€ joués rendent en moyenne <b>'+prE(10*r)+'&nbsp;€</b></span>'+prJo(x)+'</div>';}
var c=prCmin(x.pe);return c?'<div class="pr-pay"><b class="pr-pb eq">Cote à trouver</b><span>Bien payé à partir de <b>'+prC(c)+'</b></span>'+prJo(x)+'</div>':'';}
function prPayT(c){if(prFini(c)||!(+c.pe)||!(+c.c>1))return '';var L=c.legs||[],ub=L.length&&L.every(function(x){return x.ub;}),r=prRd(c);
return '<div class="pr-pay">'+(ub?prPayB(r):'<b class="pr-pb eq">Cotes estimées</b>')+'<span>10&nbsp;€ joués rendent en moyenne <b>'+(ub?'':'environ ')+prE(10*r)+'&nbsp;€</b></span>'+prJo(c)+'</div>';}
function prJo(x){return typeof CA!=='undefined'&&CA?caBtn(x):'';}
function prTous(P){var o=[],vu={};(P.sec||[]).forEach(function(s){(s.p||[]).forEach(function(x){var k=x.pid+'|'+x.k+'|'+x.mid;if(vu[k])return;vu[k]=1;o.push([x,s.k]);});});return o;}
function prVerdict(P){var T=prTous(P).map(function(z){return z[0];}).filter(function(x){return x.ub&&!prFini(x);});if(!T.length)return '<div class="pr-vd eq"><b>Cotes estimées pour l’instant</b><span>Compare avec ton site de paris : sous chaque prono, le site écrit la cote à partir de laquelle il est bien payé. En dessous, laisse passer.</span></div>';
var n=T.filter(function(x){return prRd(x)>=PRPAY;}).length;if(!n)return '<div class="pr-vd dn"><b>Aucun pari bien payé '+prSoir(P)+'</b><span>Sur '+T.length+' paris regardés, tous rendent moins que ce qu’ils coûtent en moyenne. Ne rien jouer est un bon choix.</span></div>';
return '<div class="pr-vd up"><b>'+n+' pari'+(n>1?'s':'')+' bien payé'+(n>1?'s':'')+' '+prSoir(P)+'</b><span>Sur '+T.length+' regardés. Les autres rendent moins que ce qu’ils coûtent en moyenne.</span></div>';}
/* les 3 choix : le plus sûr, le mieux payé (ou un buteur tant que les cotes sont estimées), le petit ticket */
function prTrois(P){var A=prTous(P),pris={},o=[],J=A.filter(function(z){return !prVar(z[0]);});
function top(L,f){var b=null;L.forEach(function(z){if(pris[z[0].pid])return;if(!b||f(z[0])>f(b))b=z[0];});if(b)pris[b.pid]=1;return b;}
var S=J.filter(function(z){return z[1]==='surs';}),a=top(S.length?S:J,function(x){return +x.pe||0;});if(a)o.push(['Le plus sûr',a]);
var U=J.filter(function(z){return z[0].ub&&!prFini(z[0])&&(+z[0].pe)>=12;}),b=U.length?top(U,prRd):null;
if(b)o.push(['Le mieux payé',b]);else{var B=J.filter(function(z){return z[0].k==='b';});b=top(B.length?B:J,function(x){return +x.pe||0;});if(b)o.push(['Le buteur',b]);}
var tk=P.c5||P.c10||P.c15||null;if(!o.length&&!tk)return '';
return '<h2 id="pr-3">Les 3 choix '+prSoir(P)+'</h2><div class="card pr-tr">'+o.map(function(z){var x=z[1];return '<div class="pr-tc'+(x.r?' res-'+x.r:'')+'"><div class="pr-tl">'+z[0]+'</div><div class="pr-top"><span class="pr-lg">'+logo(x.eq,'')+'</span><div class="pr-who">'+prWho(x)+'<small>'+prMatch(x)+'</small></div><div class="pr-cote"><b>'+prC(x.c)+'</b><small>'+prCt(x)+'</small></div></div><div class="pr-mid"><span class="pr-mk mk'+esc(x.k)+'">'+esc(PRML[x.k]||x.k)+'</span><span class="pr-ch"><b>'+prP(x.pe)+'&nbsp;%</b> de chances</span>'+prRes(x.r)+'</div>'+prPaye(x)+'</div>';}).join('')+
(tk?'<div class="pr-tc'+(tk.r?' res-'+tk.r:'')+'"><div class="pr-tl">Le petit ticket</div><ol class="pr-t3">'+(tk.legs||[]).map(function(x){return '<li><b class="pl" data-pid="'+esc(x.pid)+'">'+esc(x.n)+'</b> <em class="mk'+esc(x.k)+'">'+esc(PRML[x.k]||x.k)+'</em><span>'+prC(x.c)+'</span></li>';}).join('')+'</ol><div class="pr-mid"><span class="pr-ch">Cote <b>'+prC(tk.c)+'</b> &middot; passe environ <b>1 fois sur '+(tk.n||'?')+'</b></span>'+prRes(tk.r,1)+'</div>'+prPayT(tk)+'</div>':'')+'</div>';}
/* le reste de la page est replié : on ouvre ce qu'on veut, et ça reste ouvert quand la page se met à jour */
function prBilC(B){if(!B||!B.nuits||!(B.s||{}).n)return '';var s=B.s,g=+s.gain||0;return '<h2>Le bilan du site</h2><div class="card pr-bc"><b>'+s.g+' prono'+(s.g>1?'s':'')+' passé'+(s.g>1?'s':'')+' sur '+s.n+'</b><span>'+(B.vieux?'Ancien calcul. ':'')+'En misant 1&nbsp;€ sur chacun : <b class="'+(g>=0?'up':'dn')+'">'+(g>=0?'+':'&minus;')+prE(Math.abs(g))+'&nbsp;€</b> au total (gain fictif).</span></div>';}
function prPli(k,t,s,h){return h?'<details class="pr-pli" data-pli="'+k+'"'+(PRO_D[k]?' open':'')+'><summary><span><b>'+t+'</b>'+(s?'<small>'+s+'</small>':'')+'</span></summary><div class="pr-plb">'+h+'</div></details>':'';}
document.addEventListener('toggle',function(e){var d=e.target;if(d&&d.getAttribute&&d.getAttribute('data-pli'))PRO_D[d.getAttribute('data-pli')]=d.open?1:0;},true);
function prPick(x,gc){var k=x.pid+'|'+x.k,op=!!PROW[k],w=x.why||[];
return '<div class="pr-pk'+(x.r?' res-'+x.r:'')+'"><div class="pr-top"><span class="pr-lg">'+logo(x.eq,'')+'</span><div class="pr-who">'+prWho(x)+'<small>'+prMatch(x)+'</small></div><div class="pr-cote"><b>'+prC(x.c)+'</b><small>'+prCt(x)+'</small></div></div>'+
'<div class="pr-mid"><span class="pr-mk mk'+esc(x.k)+'"'+prMkS(x.k)+'>'+esc(PRML[x.k]||x.k)+'</span>'+(x.xi?'<span class="pr-xi">&#10003; titulaire</span>':'')+'<span class="pr-ch"><b>'+prP(x.pe)+'&nbsp;%</b> de chances</span>'+prPp(x)+prNv(x)+prRrB(x)+prRes(x.r)+'</div>'+
'<div class="pr-bar"><span style="width:'+Math.max(2,Math.min(100,+x.pe||0))+'%"></span></div>'+(PRTIT[x.k]&&!x.r?'<div class="pr-rb">&#8634; Remboursé s’il n’est pas titulaire</div>':'')+prPaye(x)+
(w.length?'<div class="pr-why">'+esc(w[0])+'</div>'+(op&&w.length>1?'<ul class="pr-wl">'+w.slice(1).map(function(s){return '<li>'+esc(s)+'</li>';}).join('')+'</ul>':'')+(w.length>1?'<button class="pr-more" data-prw="'+esc(k)+'">'+(op?'Moins de détails':'+ '+(w.length-1)+' autre'+(w.length>2?'s':'')+' raison'+(w.length>2?'s':''))+'</button>':''):'')+'</div>';}
/* les tickets du site : ~50, ~100, ~250, ~500 ; plusieurs tickets par cote, on touche la carte pour passer au suivant */
var PRCIB=[['c30',30],['c50',50],['c100',100],['c250',250],['c500',500]],PRTK={k:'c30',i:0,st:0},PRTKT=null;
function prTks(P,k){return P&&P[k]?[P[k]].concat(((P.alt||{})[k])||[]):[];}
function prTkT(k){for(var j=0;j<PRCIB.length;j++)if(PRCIB[j][0]===k)return PRCIB[j][1];return 50;}
function prTkN(P){var n=0;PRCIB.forEach(function(z){n+=prTks(P,z[0]).length;});return n;}
function prTkBody(c,T){var cr=c.cr||c.c,L=c.legs||[],ub=L.length&&L.every(function(x){return x.ub;}),tit=L.some(function(x){return PRTIT[x.k];});
return (c.pep?'<div class="pr-tpp" style="margin:2px 0 8px;font-size:13px;line-height:1.35;color:#4cc9f0">&#128142; Avec <b>'+c.pep+' pépite'+(c.pep>1?'s':'')+'</b> : un petit % qui a une vraie occasion aujourd’hui (grosse cote), puis les paris les plus sûrs des autres matchs.</div>':'')+'<div class="pr-cbm"><div class="pr-cbc"><b>'+prC(c.c)+'</b><small>cote totale '+(ub?'Unibet':'estimée')+'</small></div><div class="pr-cbp"><b>1 chance sur '+(c.n||'?')+'</b><small>soit environ '+prP(c.pe)+'&nbsp;%</small></div></div>'+
prPayT(c)+'<div class="pr-cbg">1&nbsp;€ misé &rarr; <b>'+prC(cr)+'&nbsp;€</b> si tout passe &middot; 5&nbsp;€ &rarr; <b>'+prE(5*cr)+'&nbsp;€</b></div>'+
'<ol class="pr-legs">'+L.map(function(x){return '<li class="'+(x.r?'res-'+x.r:'')+'"><span class="pr-lg">'+logo(x.eq,'')+'</span><div class="pr-lw"><b class="pl" data-pid="'+esc(x.pid)+'" data-plg="'+esc(x.cp)+'">'+esc(x.n)+'</b><small>'+(x.pep?'<span class="gem" title="Pépite" style="color:#4cc9f0;font-weight:700">&#128142; pépite</span> &middot; ':'')+'<em class="mk'+esc(x.k)+'">'+esc(PRML[x.k]||x.k)+'</em> &middot; '+prMatch(x)+'</small></div><span class="pr-lc">'+prC(x.c)+'</span>'+(x.r?'<i class="pr-ri '+x.r+'">'+(x.r==='g'?'&#10003;':(x.r==='p'?'&#10007;':'&#8634;'))+'</i>':'')+'</li>';}).join('')+'</ol>'+
'<div class="small">'+L.length+' joueurs, chacun dans un match différent (les sites de paris refusent souvent 2 paris du même match sur un ticket). <b>Tous</b> doivent passer'+(c.r?'.':' : d’après le site, ce ticket passe environ 1 fois sur '+(c.n||'?')+'. C’est une estimation : en vrai, c’est souvent un peu moins.')+
(c.r?'':' Un joueur qui ne joue pas'+(tit?' (ou pas titulaire, pour les paris avec une passe décisive)':'')+' est remboursé : le ticket continue sans lui.')+(T>=250&&!c.r?' <b>Très risqué</b> : si tu le joues, mise seulement une toute petite somme.':'')+'</div>';}
function prTkDots(n,i){var h='<div class="bc-dots">';for(var j=0;j<n;j++)h+='<i'+(j===i?' class="on"':'')+'></i>';return h+'</div>';}
function prTkFace(P,b,vide){var cl='pr-tkf'+(b?' b':'');if(vide)return '<div class="'+cl+' off"></div>';
var k=PRTK.k,T=prTkT(k),L=prTks(P,k),n=L.length;if(PRTK.i>=n)PRTK.i=0;var c=L[PRTK.i];
if(!c)return '<div class="'+cl+' t'+T+' vide"><div class="pr-cbh"><span>Ticket &middot; cote visée ~'+T+'</span></div><div class="pr-e" style="margin-top:8px">Pas de ticket raisonnable à cette cote '+prSoir(P)+' : il faut assez de matchs pas encore commencés avec des joueurs fiables.</div>'+(PRCIB.some(function(z){return z[0]!==k&&prTks(P,z[0]).length;})?'<div class="pr-tkh">Choisis une autre cote juste au-dessus</div>':'')+'</div>';
return '<div class="'+cl+' t'+T+(c.r?' res-'+c.r:'')+'"><div class="pr-cbh"><span>'+(c.pep?'&#128142; Ticket pépite &middot; '+(PRTK.i+1)+'/'+n:'Ticket '+(PRTK.i+1)+' sur '+n)+' &middot; cote visée ~'+T+'</span>'+prRes(c.r,1)+'</div>'+prTkBody(c,T)+
'<div class="pr-tkh">'+(n>1?'&#8635; Touche le ticket pour voir le suivant':'Un seul ticket raisonnable à cette cote '+prSoir(P))+'</div>'+(n>1?prTkDots(n,PRTK.i):'')+'</div>';}
function prTkChips(P){return '<div class="pr-tkt" role="group" aria-label="Cote visée">'+PRCIB.map(function(z){var n=prTks(P,z[0]).length,on=PRTK.k===z[0];
return '<button data-prtk="'+z[0]+'" class="t'+z[1]+(on?' on':'')+'" aria-pressed="'+on+'"><b>~'+z[1]+'</b><small>'+(n?n+' ticket'+(n>1?'s':''):'aucun')+'</small></button>';}).join('')+'</div>';}
function prTkCard(P){var st=PRTK.st,pair=st%2===0;
return '<div class="pr-tkc" tabindex="0" role="button" aria-label="Voir le ticket suivant"><div class="pr-tki" style="transform:rotateY(-'+(st*180)+'deg)">'+(pair?prTkFace(P,0)+prTkFace(P,1,1):prTkFace(P,0,1)+prTkFace(P,1))+'</div></div>';}
function prTkShow(c){var P=PRO,inner=c&&c.querySelector('.pr-tki');if(!P||!inner)return;var fs=inner.children;if(fs.length<2)return;
PRTK.st++;var st=PRTK.st,pair=st%2===0,tgt=pair?fs[0]:fs[1],tmp=document.createElement('div');tmp.innerHTML=prTkFace(P,!pair);
inner.replaceChild(tmp.firstChild,tgt);inner.style.transform='rotateY(-'+(st*180)+'deg)';
clearTimeout(PRTKT);PRTKT=setTimeout(function(){var f=inner.children,h=f[PRTK.st%2===0?1:0];if(h&&h.className.indexOf(' off')<0){h.className+=' off';h.innerHTML='';}},650);}
function prTkNext(c){var n=prTks(PRO,PRTK.k).length;if(n<2)return;PRTK.i=(PRTK.i+1)%n;prTkShow(c);}
function prTkGo(k){if(!PRO||(k===PRTK.k&&!PRTK.i))return;PRTK.k=k;PRTK.i=0;PRTK.u=1;var bs=document.querySelectorAll('[data-prtk]');
for(var j=0;j<bs.length;j++){var on=bs[j].getAttribute('data-prtk')===k;bs[j].classList.toggle('on',on);bs[j].setAttribute('aria-pressed',String(on));}
var c=document.querySelector('.pr-tkc');if(c)prTkShow(c);}
/* tant qu'on n'a pas choisi de cote : si ~30 n'a aucun ticket (ex. pronos figés d'avant la mise à jour), on ouvre la 1re cote qui en a */
function prTkAuto(P){if(PRTK.u||prTks(P,PRTK.k).length)return;for(var j=0;j<PRCIB.length;j++)if(prTks(P,PRCIB[j][0]).length){PRTK.k=PRCIB[j][0];PRTK.i=0;return;}}
function prTkBloc(P){prTkAuto(P);return '<h2 id="pr-tk">Les tickets du site</h2><div class="pr-gi">Plusieurs joueurs sur <b>un seul ticket</b> (un combiné). Choisis la cote visée, puis <b>touche le ticket</b> pour passer au suivant : les tickets d’une même cote n’ont aucun joueur en commun (sauf le ticket &#128142; pépite, qui reprend les paris les plus sûrs autour d’une pépite).</div><div class="card pr-tkw">'+prTkChips(P)+prTkCard(P)+'</div>';}
/* tickets prudents : ~5, ~10, ~15, ~20, ~25 ; un seul ticket par cote, on choisit la cote avec les boutons */
var PRPC=[['c5',5],['c10',10],['c15',15],['c20',20],['c25',25]],PRPD={k:'c5',u:0};
function prPdT(k){for(var j=0;j<PRPC.length;j++)if(PRPC[j][0]===k)return PRPC[j][1];return 10;}
function prPdN(P){var n=0;PRPC.forEach(function(z){if(P&&P[z[0]])n++;});return n;}
function prPdOk(P){return !!(P&&('c5' in P));}
function prPdAuto(P){if(PRPD.u||(P&&P[PRPD.k]))return;for(var j=0;j<PRPC.length;j++)if(P&&P[PRPC[j][0]]){PRPD.k=PRPC[j][0];return;}}
function prPdChips(P){return '<div class="pr-tkt pr-pdt" role="group" aria-label="Cote visée (tickets prudents)">'+PRPC.map(function(z){var c=P[z[0]],on=PRPD.k===z[0];
return '<button data-prpd="'+z[0]+'" class="t'+z[1]+(on?' on':'')+'" aria-pressed="'+on+'"><b>~'+z[1]+'</b><small>'+(c?(c.r?(c.r==='g'?'gagné':(c.r==='p'?'perdu':'remboursé')):'1 sur '+(c.n||'?')):'aucun')+'</small></button>';}).join('')+'</div>';}
function prPdFace(P){var k=PRPD.k,T=prPdT(k),c=P[k];
if(!c)return '<div class="pr-tkf pr-pdf t'+T+' vide"><div class="pr-cbh"><span>Ticket prudent &middot; cote visée ~'+T+'</span></div><div class="pr-e" style="margin-top:8px">Pas de ticket prudent raisonnable à cette cote '+prSoir(P)+' : il faut assez de matchs pas encore commencés avec des joueurs fiables.</div>'+(PRPC.some(function(z){return z[0]!==k&&P[z[0]];})?'<div class="pr-tkh">Choisis une autre cote</div>':'')+'</div>';
return '<div class="pr-tkf pr-pdf t'+T+(c.r?' res-'+c.r:'')+'"><div class="pr-cbh"><span>Ticket prudent &middot; cote visée ~'+T+'</span>'+prRes(c.r,1)+'</div>'+prTkBody(c,T)+'</div>';}
function prPdGo(k){if(!PRO||k===PRPD.k)return;PRPD.k=k;PRPD.u=1;var bs=document.querySelectorAll('[data-prpd]');
for(var j=0;j<bs.length;j++){var on=bs[j].getAttribute('data-prpd')===k;bs[j].classList.toggle('on',on);bs[j].setAttribute('aria-pressed',String(on));}
var c=document.querySelector('.pr-pdc');if(c)c.innerHTML=prPdFace(PRO);}
function prPdBloc(P){if(!prPdOk(P))return '';prPdAuto(P);return '<h2 id="pr-pd">Tickets prudents</h2><div class="pr-gi">De <b>petites cotes</b> (~5 à ~25) avec <b>peu de joueurs</b> : ils passent bien plus souvent que les gros tickets. Un seul ticket par cote, fait avec les paris qui passent le plus <b>dans les vrais résultats</b>.</div><div class="card pr-tkw pr-pdw">'+prPdChips(P)+'<div class="pr-pdc">'+prPdFace(P)+'</div></div>';}
/* ce que disent les vrais résultats : ce qui passe plus, moins, et les joueurs qui surprennent (par type de pari) */
function prRrNom(z){return z[4]?'<b class="pl" data-pid="'+esc(z[4])+'"'+(z[5]?' data-plg="'+esc(z[5])+'"':'')+'>'+esc(z[0]||'?')+'</b>':esc(z[0]||'?');}
function prRr(P){var R=P.rr||{},T=R.t||{},ks=['b','d','a','2','e','p'].filter(function(k){return T[k];});
var h='<h2 id="pr-rr">Ce que disent les vrais résultats</h2><div class="card pr-rr"><div class="small" style="margin-top:0">Le site oublie les idées toutes faites : sur <b>'+(R.n||0)+' cas suivis</b> (chaque joueur, chaque match, toutes compétitions), il regarde ce qui passe <b>plus</b> ou <b>moins</b> souvent qu’annoncé, et les joueurs qui passent <b>sans qu’on s’y attende</b>. Les pronos et les tickets en tiennent compte tout seuls.</div>';
if(!ks.length)return h+'<div class="pr-e">Pas encore assez de résultats suivis : cette rubrique se remplit toute seule, journée après journée.</div></div>';
ks.forEach(function(k){var o=T[k];h+='<div class="pr-rrk"><div class="pr-tbt"><span class="pr-mk mk'+k+'">'+esc(PRML[k]||k)+'</span></div>';
(o.plus||[]).forEach(function(z){h+='<div class="pr-rrl up"><i>&#9650;</i><span>'+esc(z[0])+'</span><b>+'+z[1]+'&nbsp;%</b><small>'+z[2]+' cas suivis</small></div>';});
(o.moins||[]).forEach(function(z){h+='<div class="pr-rrl dn"><i>&#9660;</i><span>'+esc(z[0])+'</span><b>&minus;'+Math.abs(z[1])+'&nbsp;%</b><small>'+z[2]+' cas suivis</small></div>';});
(o.surp||[]).forEach(function(z){h+='<div class="pr-rrl sp"><i>&#9889;</i><span>'+prRrNom(z)+' passe sans qu’on l’attende</span><b>'+z[1]+' sur '+z[2]+'</b><small>on l’annonçait à '+z[3]+'&nbsp;% en moyenne</small></div>';});
(o.rates||[]).forEach(function(z){h+='<div class="pr-rrl rt"><i>&#9888;</i><span>'+prRrNom(z)+' rate souvent</span><b>'+z[1]+' sur '+z[2]+'</b><small>on l’annonçait à '+z[3]+'&nbsp;% en moyenne</small></div>';});
h+='</div>';});
return h+'<div class="small">&#9650; passe plus souvent qu’annoncé &middot; &#9660; moins souvent &middot; &#9889; passe sans qu’on l’attende. Le % : de combien la chance change, une fois tout le reste pris en compte.</div></div>';}
function prTb(P){var tb=P.tb||{},ks=['b','d','a','2','e','p'].filter(function(k){return tb[k]&&tb[k].length;});
var h='<h2>Ce que nos % donnent vraiment</h2><div class="card pr-tb"><div class="small" style="margin-top:0">Pour chaque type de pari : ce qu’ont vraiment donné les joueurs annoncés dans chaque tranche de %. C’est ce qui permet au site de préférer les % qui passent le plus souvent.</div>';
if(!ks.length)return h+'<div class="pr-e">Le suivi démarre : il faut au moins 30 cas par tranche. Ce tableau se remplit tout seul, journée après journée.</div></div>';
ks.forEach(function(k){h+='<div class="pr-tbk"><div class="pr-tbt"><span class="pr-mk mk'+k+'">'+esc(PRML[k])+'</span></div>'+tb[k].map(function(r){var d=r[3]-r[2],cl=d>=3?'up':(d<=-3?'dn':'eq');
return '<div class="pr-tbr"><span class="pr-tba">'+r[0]+'&ndash;'+r[1]+'&nbsp;% annoncés</span><span class="pr-tbv '+cl+'"><b>'+prP(r[3])+'&nbsp;%</b> réels</span><small>'+r[4]+' cas</small></div>';}).join('')+'</div>';});
return h+'<div class="small">En vert : la tranche passe plus souvent qu’annoncé. En rouge : moins souvent. Le site en tient compte tout seul.</div></div>';}
function prTkDc(t){var w=t[0]||0,r=t[1]||0,p=t[2]||0;return '<i class="pr-dc '+(w?'g':(r>=p?'p':'a'))+'">&#127903; '+w+'/'+p+' ticket'+(p>1?'s':'')+(r<p?' &hellip;':'')+'</i>';}
function prVk(B){var V=B.vk||{};return ['db','v','dc','d'].filter(function(k){return V[k]&&V[k].n;}).map(function(k){var o=V[k];return '<div class="pr-bsr" style="padding-left:14px;opacity:.85"><span>&middot; '+PRVL[k]+'</span><b>'+o.g+'/'+o.n+'</b><em class="'+(o.gain>=0?'up':'dn')+'">'+(o.gain>=0?'+':'&minus;')+prE(Math.abs(o.gain))+'&nbsp;€</em></div>';}).join('');}
function prBil(B){var h='<h2>Bilan des pronos du site</h2>';
if(!B||!B.nuits)return h+'<div class="card pr-bil"><div class="pr-e">Le bilan démarre avec la première journée : les pronos sont figés au début du 1er match, puis vérifiés automatiquement après les matchs (passé, raté, ou remboursé si le joueur n’a pas joué).</div></div>';
var s=B.s||{n:0,g:0,gain:0},tx=s.n?Math.round(100*s.g/s.n):0,anc=B.anc;
if(B.vieux)h+='<div class="gtnote">Ce bilan est celui de l’<b>ancien calcul</b>. Celui du nouveau calcul démarre avec la prochaine journée terminée.</div>';
if(anc)h+='<div class="gtnote">Bilan du <b>nouveau calcul</b> seulement. L’ancien calcul : '+anc.g+' passés sur '+anc.n+' ('+Math.round(100*anc.g/anc.n)+'&nbsp;%), il annonçait '+prP(anc.att)+'&nbsp;% en moyenne.</div>';
h+='<div class="card pr-bil"><div class="pr-bg"><div><b>'+s.g+'/'+s.n+'</b><small>pronos passés ('+tx+'&nbsp;%)</small></div><div><b>'+prP(s.att)+'&nbsp;%</b><small>chance annoncée en moyenne</small></div><div class="'+(s.gain>=0?'up':'dn')+'"><b>'+(s.gain>=0?'+':'&minus;')+prE(Math.abs(s.gain))+'&nbsp;€</b><small>gain fictif (1&nbsp;€ par prono)</small></div></div>';
var S_=B.sec||{},OR=['surs','buteurs','dec2','pep','var','c2','c3','c4'];Object.keys(S_).forEach(function(k){if(OR.indexOf(k)<0)OR.push(k);});h+='<div class="pr-bs">'+OR.filter(function(k){return S_[k]&&S_[k].n;}).map(function(k){var o=S_[k];return '<div class="pr-bsr"><span>'+esc(o.t||k)+'</span><b>'+o.g+'/'+o.n+'</b><em class="'+(o.gain>=0?'up':'dn')+'">'+(o.gain>=0?'+':'&minus;')+prE(Math.abs(o.gain))+'&nbsp;€</em></div>'+(k==='var'?prVk(B):'');}).join('');
PRPC.concat(PRCIB).forEach(function(z){var o=B[z[0]]||{n:0};if(!o.n)return;h+='<div class="pr-bsr"><span>'+(z[1]<30?'Ticket prudent ~':'Tickets ~')+z[1]+'</span><b>'+o.g+' gagné'+(o.g>1?'s':'')+' sur '+o.n+'</b><em class="'+(o.gain>=0?'up':'dn')+'">'+(o.gain>=0?'+':'&minus;')+prE(Math.abs(o.gain))+'&nbsp;€</em></div>';});
var tq=B.tpp||{n:0};if(tq.n)h+='<div class="pr-bsr"><span>&#128142; Tickets avec pépite</span><b>'+tq.g+' gagné'+(tq.g>1?'s':'')+' sur '+tq.n+'</b><em class="'+(tq.gain>=0?'up':'dn')+'">'+(tq.gain>=0?'+':'&minus;')+prE(Math.abs(tq.gain))+'&nbsp;€</em></div>';
h+='</div>';
if((B.der||[]).length){h+='<div class="pr-der">'+B.der.map(function(n){var p=String(n.d||'').split('-');return '<div class="pr-dr"><span>'+(p.length===3?p[2]+'/'+p[1]:esc(n.d))+'</span><b>'+n.g+'/'+n.n+' passés</b>'+(n.tk?prTkDc(n.tk):'')+'</div>';}).join('')+'</div>';}
return h+'<div class="small">Gains <b>fictifs</b>, calculés avec les cotes affichées au moment du prono : ton vrai résultat dépend des cotes que tu as prises. '+B.nuits+' journée'+(B.nuits>1?'s':'')+' suivie'+(B.nuits>1?'s':'')+'.</div></div>';}
function rTips(){loadPro();var P=PRO,q=prQuand(P);
var h='<div class="pr"><div class="card pr-hero"><div class="pr-hk">Pronostics du site &middot; tout le foot</div><div class="pr-ht">Les joueurs à tenter'+(q?' '+esc(q):'')+'</div>'+
(P&&P.vc?'<details class="pr-hd"><summary>Comment le site choisit</summary><div class="pr-hs">Tous les championnats et toutes les coupes ensemble. Le site part de ses propres %, <b>vérifiés sur des matchs rejoués</b> (onglet Fiabilité). Quand Unibet a ouvert ses paris, il fait la moyenne entre son % et celui que suppose la cote : deux avis valent mieux qu’un. Puis il garde le meilleur rapport chance / cote. En passeur et en décisif, le % suppose que le joueur est <b>titulaire</b>.</div></details>':'<details class="pr-hd"><summary>Comment le site choisit</summary><div class="pr-hs">Les 5 championnats et les 3 coupes d’Europe ensemble. Le site ne prend pas juste les plus gros % : il regarde aussi la <b>régularité</b> de chaque joueur cette saison et surtout <b>ce qui passe vraiment</b> : les résultats suivis dans les cas qui ressemblent (le genre de match, le rôle, le joueur lui-même). Puis il choisit le meilleur rapport chance / cote.</div></details>');
if(P&&P.ok&&P.night)h+=prDateLigne(P);
if(P&&P.ok&&P.night)h+='<div class="pr-st'+(P.fige?' fg':'')+'">'+(P.fige?'&#128274; Figés depuis le début du 1er match'+(P.h0?' ('+esc(P.h0)+')':'')+' : ce sont eux qui comptent dans le bilan.':P.ubw?'&#8635; Lecture des cotes Unibet en cours : les pronos seront figés juste après (quelques minutes).':'&#8635; Mis à jour jusqu’au 1er match'+(P.h0?' ('+esc(P.h0)+')':'')+', puis figés.')+(P.tard?' Publiés après le début des premiers matchs : seulement ceux qui n’avaient pas commencé.':'')+'</div>';
if(P&&P.ok&&P.night)h+=prUb(P);h+='</div>';
if(!P)return h+'<div class="status ld">Calcul des pronostics&hellip;</div></div>';
if(P.charge)return h+'<div class="status ld">Le site finit de lire les matchs de la saison&hellip; Les pronos arrivent dans quelques minutes : la page se met à jour toute seule.</div>'+prTb(P)+prBil(P.bil)+'</div>';
if(!P.ok)return h+'<div class="status">Pronostics indisponibles pour le moment. Réessaie dans un instant.</div></div>';
var npk=0,ngc=0,agc=false,pvu={};(P.sec||[]).forEach(function(s){if(s.g==='cotes'){agc=true;ngc+=(s.p||[]).length;}else (s.p||[]).forEach(function(x){if(!prVar(x)&&!pvu[x.pid]){pvu[x.pid]=1;npk++;}});});
var ntk=prTkN(P)+prPdN(P);
if(npk||ngc||ntk){
h+=prVerdict(P)+prTrois(P);var H0=h,hS='',hC='';h='';
var gcv=false,gcT='<h2 id="pr-gc">Grosses cotes en simple</h2><div class="pr-gi">Un <b>seul pari</b> à la fois, pas de combiné. Une cote suppose une chance (100 ÷ la cote : 2,00 &rarr; 50&nbsp;%, 3,00 &rarr; 33&nbsp;%). Dans chaque palier, le site choisit les joueurs où <b>il voit le plus de chances par rapport à ce que suppose la cote</b>.</div>';
(P.sec||[]).forEach(function(s){if(!s.p||!s.p.length)return;
if(s.g==='cotes'&&!gcv){gcv=true;hS=h;h=gcT;}
h+='<div class="card pr-sec s-'+esc(s.k)+'">'+(s.b?'<div class="pr-sh pr-sht"><span class="pr-tier"><small>cote</small>'+esc(s.b)+'</span><span class="pr-shx"><b>'+esc(s.t)+'</b><small>'+esc(s.s)+'</small></span></div>':'<div class="pr-sh"><b>'+esc(s.t)+'</b><small>'+esc(s.s)+'</small></div>')+s.p.map(function(x){return prPick(x,!!s.b||s.k==='pep');}).join('')+'</div>';});
if(!gcv){hS=h;h='';}if(agc&&!gcv)h+=gcT+'<div class="card"><div class="pr-e">Pas de grosse cote intéressante '+prSoir(P)+' : aucun joueur n’a assez de chances pour sa cote.</div></div>';
hC=h;h=H0+(typeof CA!=='undefined'&&CA?caHtml():'')+(typeof peHtml==='function'?peHtml():'')+'<h2>Tout le reste</h2>'+prPli('pr-sel','Joueurs à tenter',npk+' joueur'+(npk>1?'s':''),hS)+prPli('pr-gc','Grosses cotes en simple',ngc+' pari'+(ngc>1?'s':''),hC)+prPli('pr-pd','Tickets prudents','cotes de ~5 à ~25',prPdBloc(P))+prPli('pr-tk','Gros tickets','cotes de ~30 à ~500, très risqués',prTkBloc(P));}
else h+='<div class="card"><div class="pr-e">'+(P.vide||!P.night?'Pas de match au programme dans les 15 prochains jours (trêve ?). Les pronos reviennent dès que les prochains matchs sont programmés.':'Pas de prono pour l’instant : aucun joueur assez fiable dans les matchs pas encore commencés '+prSoir(P)+'. La liste se met à jour jusqu’au 1er match.')+'</div></div>';
h+=prBilC(P.bil)+prPli('pr-bil','Bilan complet des pronos','type par type, journée par journée',prBil(P.bil))+prPli('pr-tb','Ce que nos % donnent vraiment','annoncé et arrivé',prRr(P)+prTb(P));
h+='<div class="card pr-rg"><b>Jouer doit rester un plaisir</b><div class="small">Un prono n’est jamais une certitude : même à 70&nbsp;%, ça rate 3 fois sur 10, et un ticket à cote 50 ne passe qu’une fois sur plusieurs dizaines, et un ticket à 500 presque jamais : sur ceux-là, mise toujours très petit. Ne mise que ce que tu peux te permettre de perdre. Les paris sont interdits aux moins de 18 ans. Besoin d’aide&nbsp;? Joueurs Info Service : 09&nbsp;74&nbsp;75&nbsp;13&nbsp;13 (appel non surtaxé).</div></div>';
return h+'</div>';}
/* la tuile de l'accueil : le meilleur prono (celui de la competition affichee s'il y en a un), une grosse cote et les tickets */
function accPro(){var P=PRO;if(!P||Date.now()-PROT>120000)loadPro();var T='Le prono du site';
if(!P||P.charge)return accTile('acc-wide acc-pr',T,'|tips','<div class="acc-e">'+(P?'les pronos arrivent dans quelques minutes&hellip;':'calcul en cours&hellip;')+'</div>');
if(!P.ok)return accTile('acc-wide acc-pr',T,'|tips','<div class="acc-e">indisponible pour le moment</div>');
var par=accPar(),x=null,y=null;(P.sec||[]).forEach(function(s){(s.p||[]).forEach(function(z){if(prVar(z))return;if(!x)x=z;if(par&&!y&&z.cp===LG)y=z;});});if(y)x=y;
var c='';
if(x)c+='<div class="acc-prp"><span class="pr-lg">'+logo(x.eq,'')+'</span><div class="pr-who"><b class="pl" data-pid="'+esc(x.pid)+'" data-plg="'+esc(x.cp)+'">'+esc(x.n)+'</b><small><em class="mk'+esc(x.k)+'">'+esc(PRML[x.k]||x.k)+'</em> &middot; '+prP(x.pe)+'&nbsp;% de chances &middot; '+ctag(x.cp)+' '+esc(dlabel(P.night).toLowerCase())+' '+esc(x.h||'')+'</small></div><div class="pr-cote"><b>'+prC(x.c)+'</b><small>'+prCt(x)+'</small></div></div>';
else c+='<div class="acc-e">'+(P.vide||!P.night?'Pas de match dans les 15 prochains jours.':'Pas de prono pour l’instant : aucun match pas encore commencé.')+'</div>';
var gx=null;['c3','c2','c4'].forEach(function(k){(P.sec||[]).forEach(function(s){if(!gx&&s.k===k&&s.p&&s.p.length)gx=s.p[0];});});
if(prTkN(P)||prPdN(P)||gx)c+='<div class="acc-prc">'+(gx?'<span class="gc">Grosse cote <b>'+prC(gx.c)+'</b> <small>'+esc(gx.n)+' &middot; '+esc(PRML[gx.k]||gx.k)+'</small></span>':'')+[['c5',5]].concat(PRCIB).map(function(z){var o=P[z[0]];return o?'<span class="tk t'+z[1]+'">'+(z[1]<30?'Ticket prudent ~':'Ticket ~')+z[1]+' <b>'+prC(o.c)+'</b></span>':'';}).join('')+'</div>';
return accTile('acc-wide acc-pr',T+(P.fige?' &middot; figé':''),'|tips',c);}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;
var b=t.closest('[data-prw]');if(b){var k=b.getAttribute('data-prw');if(PROW[k])delete PROW[k];else PROW[k]=1;prRe();return;}
var tk=t.closest('[data-prtk]');if(tk){prTkGo(tk.getAttribute('data-prtk'));return;}
var pd=t.closest('[data-prpd]');if(pd){prPdGo(pd.getAttribute('data-prpd'));return;}
var tc=t.closest('.pr-tkc');if(tc){if(!t.closest('[data-pid]'))prTkNext(tc);return;}
var g=t.closest('[data-prgo]');if(g){var pl=document.querySelector('[data-pli="'+g.getAttribute('data-prgo')+'"]');if(pl)pl.open=true;var el=document.getElementById(g.getAttribute('data-prgo'));if(el){try{el.scrollIntoView({block:'start',behavior:'smooth'});}catch(er){el.scrollIntoView();}}}});
document.addEventListener('keydown',function(e){var t=e.target;if((e.key==='Enter'||e.key===' ')&&t&&t.classList&&t.classList.contains('pr-tkc')){e.preventDefault();prTkNext(t);}});
/* ===================== RISQUES : % realiste, niveau de risque, raisons ===================== */
var RQN=['faible','modéré','élevé'];
var RQL={fdom:'Favori à domicile',ecart:'Gros écart au classement en faveur du favori',inv:'Favori moins bien classé que son adversaire',proche:'Équipes proches au classement',ffat:'Favori fatigué (a joué il y a moins de 4 jours)',ofat:'Adversaire fatigué (a joué il y a moins de 4 jours)',feur:'Le favori a joué la Coupe d’Europe en semaine',oeur:'L’adversaire a joué la Coupe d’Europe en semaine',ffo:'Favori en forme (5 derniers matchs)',fmal:'Favori en difficulté (5 derniers matchs)',ofo:'Adversaire en forme (5 derniers matchs)',omal:'Adversaire en difficulté (5 derniers matchs)',ftitre:'Le favori joue le titre',fmaint:'Le favori joue le maintien',omaint:'L’adversaire joue le maintien',oeuro:'L’adversaire se bat pour l’Europe',fventre:'Le favori n’a plus grand-chose à jouer',oventre:'L’adversaire n’a plus rien à jouer',debut:'Début de saison : classement encore peu parlant',fatt:'Le favori a une des meilleures attaques',odef:'L’adversaire a une des meilleures défenses',operm:'L’adversaire a une des défenses les plus perméables',ouvert:'Match ouvert : beaucoup de buts attendus',ferme:'Match fermé : peu de buts attendus',fabs:'Le favori a des absents importants',nuls:'Deux équipes qui font souvent match nul'};
var RJL={dom:'À domicile',tit:'Titulaire probable',inc:'Temps de jeu incertain',D:'Défenseur',M:'Milieu',perm:'Défense adverse perméable',solide:'Défense adverse solide',ouvert:'Beaucoup de buts attendus pour son équipe',ferme:'Peu de buts attendus pour son équipe',advfat:'Adversaire fatigué',fat:'Son équipe est fatiguée',fav:'Son équipe est favorite',outs:'Son équipe est outsider',attfort:'Une des meilleures attaques',attfaible:'Une des attaques les plus faibles',advmieux:'Adversaire bien mieux classé',advmoins:'Adversaire bien moins bien classé',forme:'Son équipe est en forme',mal:'Son équipe est en difficulté',advmal:'Adversaire en difficulté',advmaint:'L’adversaire joue le maintien',advventre:'L’adversaire n’a plus rien à jouer',eur:'Son équipe a joué la Coupe d’Europe'};
function rqPt(v){var r=Math.round(v*10)/10;return (r>0?'+':(r<0?'−':''))+fjN(Math.abs(r))+' pt'+(Math.abs(r)>=2?'s':'');}
function rqLabel(c,op){var R=c.rq,fav=c.fav==='1'?c.h:c.a;return '<b>'+(op?'&#9662;':'&#9656;')+' Risque <i class="rq-nv nv'+R.nv+'">'+RQN[R.nv]+'</i></b><span>'+esc(tn(fav))+' '+c.pf+'% &rarr; &asymp;'+R.pr+'% réaliste</span>';}
function rqBox(c){var key='rq|'+c.lg+'|'+c.id,op=!!openBox[key];return '<button class="pbtn rqb" data-box="'+esc(key)+'">'+rqLabel(c,op)+'</button><div class="rq" data-boxp="'+esc(key)+'" style="display:'+(op?'block':'none')+'">'+(op?boxIn(key):'')+'</div>';}
function rqCtx(c,M){if(!M)return '<div class="small">chargement&hellip;</div>';var h='';
[['h',M.kh,M.rh,M.euh],['a',M.ka,M.ra,M.eua]].forEach(function(x){var k=x[1]||{},t=M[x[0]];var bits=[];
if(k.rk)bits.push(rkTxt(k.rk)+' sur '+(k.n||'?')+' ('+k.pts+' pts)');if(k.enj&&ENJ[k.enj])bits.push(ENJ[k.enj]);if(k.f5)bits.push('forme '+f5(k.f5));
if(k.ar)bits.push('attaque n°'+k.ar+(k.bpm!=null?' ('+fjN(k.bpm)+' but/match)':''));if(k.dr)bits.push('défense n°'+k.dr+(k.bcm!=null?' ('+fjN(k.bcm)+' encaissé/match)':''));
if(x[2]!=null)bits.push((x[2]<3.6?'<span class="warn">':'')+fjN(x[2])+' j de repos'+(x[2]<3.6?'</span>':''));if(x[3])bits.push('Coupe d’Europe en semaine');
h+='<div class="rq-ctx"><b>'+logo(t)+esc(tn(t))+'</b><span>'+bits.join(' &middot; ')+'</span></div>';});return h;}
function rqJ(M){var J=M.rq&&M.rq.j,h='';if(!J)return '';
[['h',M.jh],['a',M.ja]].forEach(function(s){var X=J[s[0]];if(!X)return;h+='<div class="rq-jt"><b>'+esc(tn(M[s[0]]))+'</b>'+[['Buteurs',0],['Passeurs',1],['Décisifs',2]].map(function(t){var m=X.m[t[1]];return '<span class="rq-m '+(m>=1.04?'up':(m<=0.96?'dn':''))+'">'+t[0]+' &times;'+fjN(m.toFixed(2))+'</span>';}).join('')+'</div>';
var why=(X.k||[]).filter(function(z){return Math.abs(z[1]-1)>=0.02;}).slice(0,4).map(function(z){return '<span class="'+(z[1]>1?'up':'dn')+'">'+(z[1]>1?'&#9650; ':'&#9660; ')+(RJL[z[0]]||esc(z[0]))+(z[2]>=30?'':' <i>a priori</i>')+'</span>';}).join('');if(why)h+='<div class="rq-jw">'+why+'</div>';
var L=(s[1]||[]).slice().sort(function(p,q){return q.but-p.but;}).slice(0,3);if(L.length)h+='<div class="rq-jl"><i>Buteur</i>'+L.map(function(p){var r=Math.round(Math.min(95,p.but*X.m[0]));return '<span><span class="pl" data-pid="'+esc(p.id)+'">'+esc(shortN(p.nom))+'</span> '+p.but+'%'+(r!==p.but?' &rarr; <b class="'+(r>p.but?'up':'dn')+'">&asymp;'+r+'%</b>':'')+'</span>';}).join('')+'</div>';});
return h+'<div class="small">&times;1 = comme d’habitude. &times;1,10 = dans ce match, les % de l’équipe ont tendance à passer 10 % plus souvent. « a priori » = pas encore vérifié sur assez de matchs.</div>';}
function rqHtml(c,M){var R=(M&&M.rq)||c.rq;if(!R)return '<div class="small">Analyse indisponible pour ce match.</div>';if(!M){loadMatch(c.lg,c.id,function(){boxPaint('rq|'+c.lg+'|'+c.id);});}
var F=FIAB[c.lg];if(F===undefined)loadFiab(c.lg);var fav=c.fav==='1'?c.h:c.a,dif=R.pr-R.p;
var h='<div class="rq-top"><div class="rq-big nv'+R.nv+'"><b>'+R.pr+'%</b><span>réaliste</span></div><div class="rq-sum">Favori annoncé : <b>'+esc(tn(fav))+' '+R.p+' %</b> (victoire).<br>'+
(Math.abs(dif)<2?'Dans ce genre de situation, ce % tient la route.':(dif<0?'Dans ce genre de situation, ce % est <b>trop optimiste</b> de '+rqPt(-dif).replace('+','')+'.':'Dans ce genre de situation, le favori gagne <b>plus souvent</b> que ce % ('+rqPt(dif)+').'))+
'<br><span class="rq-nv nv'+R.nv+'">Risque '+RQN[R.nv]+'</span> &asymp; '+(100-R.pr)+' % de chances que '+esc(tn(fav))+' ne gagne pas (nul ou défaite).</div></div>';
var tb=null;if(F&&F.b5)F.b5.forEach(function(b){if(R.p>=b.a&&R.p<b.b)tb=b;});
h+='<div class="fi-l">Ce que disent les matchs déjà suivis</div>';
if(F===undefined)h+='<div class="small">chargement&hellip;</div>';
else if(!tb||tb.n<10)h+='<div class="small">Pas encore assez de matchs suivis autour de '+R.p+' % ('+(tb?tb.n:0)+') pour juger cette tranche : ce sont surtout les situations ci-dessous qui comptent.</div>';
else h+='<div class="small">Quand le favori est annoncé entre <b>'+tb.a+' et '+(tb.b>=100?100:tb.b-1)+' %</b>, il a gagné <b>'+fjN(tb.reel)+' %</b> du temps ('+tb.n+' matchs, annoncé en moyenne '+fjN(tb.att)+' %)'+(Math.abs(tb.reel-tb.att)<=4?' : tranche fiable.':(tb.reel<tb.att?' : tranche un peu trop optimiste.':' : tranche plutôt prudente.'))+'</div>';
h+='<div class="fi-l">Ce qui joue pour ou contre le favori</div>';var L=R.f||[];if(!L.length)h+='<div class="small">Rien de particulier.</div>';
L.forEach(function(x){var v=x[1],n=x[2]||0,cl=v>=0.3?'up':(v<=-0.3?'dn':'nt');h+='<div class="rq-f '+cl+'"><span class="rq-ar">'+(cl==='up'?'&#9650;':(cl==='dn'?'&#9660;':'&bull;'))+'</span><span class="rq-fl">'+(RQL[x[0]]||esc(x[0]))+'</span><span class="rq-fv">'+(cl==='nt'?'sans effet':rqPt(v))+'<small>'+(n>=30?'vérifié sur '+n+' matchs':'a priori'+(n?' ('+n+' matchs)':''))+'</small></span></div>';});
h+='<div class="fi-l">Le contexte</div>'+rqCtx(c,M);
if(M&&M.rq&&M.rq.j)h+='<div class="fi-l">Les % joueurs de ce match</div>'+rqJ(M);
return h+'<details class="fj-how"><summary>Comment c’est calculé</summary><div class="small"><p><b>1.</b> Le % de base vient des buts attendus des deux équipes : attaque, défense (en tenant compte de la force des adversaires déjà rencontrés), domicile, fatigue, absents.</p><p><b>2.</b> Avant chaque match, le site garde ce % avec le contexte : classement, enjeu (titre, Europe, maintien), forme sur 5 matchs, attaque, défense, repos, Coupe d’Europe. Après le match, il note le résultat et qui a marqué.</p><p><b>3.</b> Pour chaque situation, il compare ce qui est arrivé à ce qui était annoncé. Si les favoris fatigués gagnent moins souvent que prévu, cette situation compte en négatif.</p><p><b>4.</b> Tant qu’une situation a moins de 30 matchs suivis, son effet reste proche d’une estimation de départ (« a priori »).</p><p><b>Risque :</b> faible = 62 % réaliste ou plus, modéré = 50 à 61 %, élevé = moins de 50 %.</p></div></details>';}
function rqRow(c){var R=c.rq,fav=c.fav==='1'?c.h:c.a,key='rq|'+c.lg+'|'+c.id,op=!!openBox[key];
var why=(R.f||[]).filter(function(x){return Math.abs(x[1])>=0.3;}).slice(0,2).map(function(x){return '<span class="'+(x[1]>0?'up':'dn')+'">'+(x[1]>0?'&#9650; ':'&#9660; ')+(RQL[x[0]]||esc(x[0]))+'</span>';}).join('');
return '<button class="rq-row'+(op?' on':'')+'" data-box="'+esc(key)+'"><span class="rq-mt"><b>'+esc(tn(c.h))+' – '+esc(tn(c.a))+'</b><small>'+esc(dlabel(c.d))+' '+esc(c.hr||'')+'</small></span><span class="rq-nv nv'+R.nv+'">'+RQN[R.nv]+'</span><span class="rq-pp">'+esc(tn(fav))+' '+R.p+'% &rarr; <b>&asymp;'+R.pr+'%</b></span>'+(why?'<span class="rq-why">'+why+'</span>':'')+'</button><div class="rq rq-in" data-boxp="'+esc(key)+'" style="display:'+(op?'block':'none')+'">'+(op?boxIn(key):'')+'</div>';}
function rqList(){var L=[];var X=D[LG];if(!X)loadData(LG);if(AV[LG]===undefined)loadAv(LG);
var add=function(c){if(c&&c.rq&&c.st==='pre'&&!L.some(function(y){return y.id===c.id;}))L.push(c);};
if(X)X.m.forEach(add);(AV[LG]||[]).forEach(function(d){d.m.forEach(add);});
var h='<div class="card rqlist"><div class="fi-t">Risques des prochains matchs</div><div class="small">Pour chaque match : le % du favori annoncé, puis le % <b>réaliste</b> d’après tous les matchs déjà suivis dans la même situation. Touche un match pour voir les raisons.</div>';
if(!L.length)return h+'<div class="small">'+(X?'Aucun match à venir pour le moment.':'chargement&hellip;')+'</div></div>';
L.sort(function(a,b){return (a.d+a.hr).localeCompare(b.d+b.hr);});
var cnt=[0,0,0];L.forEach(function(c){cnt[c.rq.nv]++;});h+='<div class="rq-cnt"><span class="nv0">'+cnt[0]+' faible'+(cnt[0]>1?'s':'')+'</span><span class="nv1">'+cnt[1]+' modéré'+(cnt[1]>1?'s':'')+'</span><span class="nv2">'+cnt[2]+' élevé'+(cnt[2]>1?'s':'')+'</span></div>';
L.slice(0,30).forEach(function(c){h+=rqRow(c);});return h+'</div>';}
/* ===================== FIABILITE DES PRONOSTICS DE MATCH ===================== */
var fbEnCours={};
function loadFiab(lg){if(fbEnCours[lg])return;fbEnCours[lg]=1;jget('fiabilite.json?lg='+lg+'&t='+Date.now(),25000).then(function(d){fbEnCours[lg]=0;if(d&&d.ok){FIAB[lg]=d.f||{n:0};if(LG===lg&&(vue==='fiab'||vue==='matchs'))render();}}).catch(function(){fbEnCours[lg]=0;});}
function fjVerd(d){if(!d||!d.n)return '<span class="fj-vd pe">aucun cas pour l’instant</span>';if(d.v==='peu')return '<span class="fj-vd pe">encore trop peu de cas ('+d.n+')</span>';if(d.v==='ok')return '<span class="fj-vd ok">&#10003; fiable</span>';
return d.v==='plus'?'<span class="fj-vd up">&#9650; arrive plus souvent que prévu</span>':'<span class="fj-vd dn">&#9660; arrive moins souvent que prévu</span>';}
function fjBar(d){var m=Math.max(d.att||0,d.reel||0,1),s=100/Math.max(m*1.15,10);return '<div class="fj-bars"><div><i>annoncé</i><span class="fj-b a" style="width:'+Math.min(100,(d.att||0)*s)+'%"></span><b>'+fjN(d.att)+'%</b></div><div><i>en vrai</i><span class="fj-b r" style="width:'+Math.min(100,(d.reel||0)*s)+'%"></span><b>'+fjN(d.reel)+'%</b></div></div>';}
function rqFac(d){var e=d.eff||0,c=d.sig==='plus'?'up':(d.sig==='moins'?'dn':(e>=0.3?'up':(e<=-0.3?'dn':''))),w=Math.min(100,50+e*6);
return '<div class="fj-f '+c+'"><div class="fj-fl">'+(RQL[d.k]||esc(d.k))+(d.sig?' <em>sûr</em>':'')+'</div><div class="fj-fb"><span style="width:'+Math.max(2,w)+'%"></span><i></i></div><div class="fj-fv"><b>'+rqPt(e)+'</b><small>'+(d.n?'favori gagnant '+fjN(d.reel)+'% (attendu '+fjN(d.exp)+'%) &middot; '+d.n+' matchs':'pas encore vu : estimation de départ')+'</small></div></div>';}
function rqFacJ(d){var r=d.lift||1,c=d.sig==='plus'?'up':(d.sig==='moins'?'dn':(r>=1.04?'up':(r<=0.96?'dn':''))),w=Math.min(100,r*50);
return '<div class="fj-f '+c+'"><div class="fj-fl">'+(RJL[d.k]||esc(d.k))+(d.sig?' <em>sûr</em>':'')+'</div><div class="fj-fb"><span style="width:'+w+'%"></span><i></i></div><div class="fj-fv"><b>&times;'+fjN(r.toFixed(2))+'</b><small>'+(d.n?'arrivé '+fjN(d.reel)+'% (attendu '+fjN(d.exp)+'%) &middot; '+d.n+' cas':'pas encore vu')+'</small></div></div>';}
function rqSplit(L,fn){var net=L.filter(function(d){return d.n&&(d.sig||Math.abs((d.eff!=null?d.eff/10:(d.lift||1)-1))>=0.04);}),aut=L.filter(function(d){return net.indexOf(d)<0;});
return (net.length?net.map(fn).join(''):'<div class="small"><b>Aucune situation ne se détache pour l’instant.</b></div>')+(aut.length?'<details class="fj-more"><summary>'+aut.length+' autres situations sans effet net</summary>'+aut.map(fn).join('')+'</details>':'');}
function calib(t,d,lab){if(!d||!d.n)return '';var h='<div class="fi-l">'+t+'</div><div class="small">Annoncé en moyenne <b>'+fjN(d.att)+' %</b>, arrivé <b>'+fjN(d.reel)+' %</b> du temps ('+d.n+' matchs). '+fjVerd(d)+'</div>';
(d.tr||[]).forEach(function(x){h+='<div class="fi-r"><span>'+lab+' <b>'+x.a+' à '+(x.b>=100?100:x.b-1)+'%</b> <span class="tm">(moy. '+fjN(x.att)+'%)</span></span><span class="fi-v'+(Math.abs(x.reel-x.att)<=Math.max(4,x.marge||0)?' ok':'')+'">'+fjN(x.reel)+'%</span><span class="tm">'+x.n+' matchs</span></div>';});return h;}
function fiabTxt(f){var h='<div class="fi-t">Fiabilité du pronostic &middot; '+esc(lgNom(LG))+'</div>';
if(!f||!f.n)return h+'<div class="small">Aucun match terminé n’a encore été vérifié. Le site recalcule toute la saison au premier démarrage : reviens dans quelques minutes.</div>';
if(f.n<20)return h+'<div class="small">Seulement <b>'+f.n+'</b> match'+(f.n>1?'s':'')+' vérifié'+(f.n>1?'s':'')+' : trop peu pour juger. Il en faut une vingtaine.</div>';
h+='<div class="fi-g"><div class="fi-b">'+f.taux+'%</div><div class="fi-d">de victoire du favori annoncé<br><span class="small">sur les <b>'+f.n+'</b> matchs vérifiés &middot; annoncé moyen : '+f.attendu+'% &middot; le bon résultat (1, N ou 2) le plus probable sorti : <b>'+f.top+'%</b></span></div></div>';
h+='<div class="small">'+(f.avant?'<b>'+f.avant+'</b> pronostics enregistrés avant le coup d’envoi, ':'')+'<b>'+f.recalc+'</b> recalculés après coup <b>sans rien savoir du match</b> (seulement les matchs joués avant ce jour-là).'+(f.attente?' '+f.attente+' en attente du résultat.':'')+'</div>';
if(f.tranches&&f.tranches.length){h+='<div class="fi-l">Victoire du favori, par niveau de confiance</div>';
f.tranches.forEach(function(t){h+='<div class="fi-r"><span>quand j’annonce <b>'+t.a+' à '+(t.b>=100?100:t.b-1)+'%</b></span><span class="fi-v'+(Math.abs(t.taux-t.attendu)<=7?' ok':'')+'">'+t.taux+'%</span><span class="tm">'+t.n+' matchs</span></div>';});
h+='<div class="small">Si les deux colonnes sont proches, mes pourcentages sont honnêtes. Un écart marqué veut dire que je suis trop (ou pas assez) sûr de moi.</div>';}
if(f.b5&&f.b5.length)h+='<details class="fj-more"><summary>Détail par tranche fine</summary>'+f.b5.map(function(t){return '<div class="fi-r"><span>annoncé <b>'+t.a+' à '+(t.b>=100?100:t.b-1)+'%</b> <span class="tm">(moy. '+fjN(t.att)+'%)</span></span><span class="fi-v'+(Math.abs(t.reel-t.att)<=5?' ok':'')+'">'+fjN(t.reel)+'%</span><span class="tm">'+t.n+' matchs</span></div>';}).join('')+'</details>';
h+=calib('Les matchs nuls',f.nul,'nul annoncé')+calib('Plus de 2,5 buts',f.o25,'annoncé');
if(f.fac&&f.fac.length){h+='<div class="fi-l">Ce qui fait gagner (ou perdre) le favori</div><div class="small">Situation par situation : combien de fois le favori a vraiment gagné, et l’<b>effet propre</b> de la situation, mesuré une fois toutes les autres prises en compte.'+(f.nc!=null?' <b>'+f.nc+'</b> matchs suivis avec tout le contexte.':'')+'</div>'+rqSplit(f.fac,rqFac)+'<div class="small">+2 pts = dans cette situation, le favori gagne 2 points de % plus souvent que prévu : moins risqué. &minus;2 pts = plus risqué. « sûr » = l’écart est trop grand pour être dû au hasard.</div>';}
return h;}
function fiabHtml(){var F=FIAB[LG];if(F===undefined)loadFiab(LG);return '<div class="card fiab">'+(F!==undefined?fiabTxt(F):'<div class="fi-t">Fiabilité du pronostic</div><div class="small">calcul en cours&hellip;</div>')+'</div>';}
/* ===================== FIABILITE DES % JOUEURS ===================== */
var fjEnCours={};
function loadFj(lg){if(fjEnCours[lg])return;fjEnCours[lg]=1;jget('fiabj.json?lg='+lg+'&t='+Date.now(),30000).then(function(d){fjEnCours[lg]=0;if(d&&d.ok){if(d.pv)FPV=d.pv;FJ[lg]={t:Date.now(),f:d.f||{n:0}};if(LG===lg&&vue==='fiab')render();}}).catch(function(){fjEnCours[lg]=0;});}
function fjQui(x,t,lo){return '<div class="fj-l" data-pid="'+esc(x.pid)+'"><span class="fj-v'+(lo?' lo':' hi')+'">'+x.v+'%</span><span class="fj-n"><b>'+esc(x.n)+'</b><small>'+esc(x.eq)+(x.dom?' vs ':' à ')+esc(x.opp)+' &middot; '+esc(fdate(x.d))+'</small></span><span class="fj-r'+(lo?'':' ko')+'">'+(lo?'&#10003; '+t:'&#10007; raté')+'</span></div>';}
function fjList(L,fn){if(!L||!L.length)return '<div class="small">Aucun pour l’instant.</div>';var h=L.slice(0,5).map(fn).join('');if(L.length>5)h+='<details class="fj-more"><summary>Voir les '+(L.length-5)+' autres</summary>'+L.slice(5).map(fn).join('')+'</details>';return h;}
function fjFac(d){var r=d.lift||0,c=d.sig==='plus'?'up':(d.sig==='moins'?'dn':''),w=Math.min(100,r*50);
return '<div class="fj-f '+c+'"><div class="fj-fl">'+esc(d.lab)+(d.sig?' <em>sûr</em>':'')+'</div><div class="fj-fb"><span style="width:'+w+'%"></span><i></i></div><div class="fj-fv"><b>&times;'+fjN(r)+'</b><small>arrivé '+fjN(d.reel)+'% (annoncé '+fjN(d.att)+'%) &middot; '+d.n+' cas</small></div></div>';}
function fjTxt(f){var h='<div class="fi-t">Fiabilité des % joueurs &middot; '+esc(lgNom(LG))+'</div>';
if(!f||!f.n)return h+'<div class="small">Le suivi des joueurs démarre. Pour chaque match, le site garde le % de chaque joueur (buteur, passeur, décisif, doublé), puis vérifie ce qui s’est vraiment passé.'+(f&&f.attente?' <b>'+f.attente+'</b> pronostics joueurs attendent déjà leur résultat.':'')+'</div>';
var T=(f.types||{})[FJT]||{},nm={b:'a marqué',a:'a fait la passe',p:'a été décisif','2':'doublé'}[FJT];
h+='<div class="fj-tabs">'+[['b','Buteur'],['a','Passeur'],['p','Décisif'],['2','Doublé']].map(function(x){return '<button class="'+(FJT===x[0]?'on':'')+'" data-fjt="'+x[0]+'">'+x[1]+'</button>';}).join('')+'</div>';
h+='<div class="small">Basé sur <b>'+f.n+'</b> pronostics joueurs vérifiés (environ '+f.matchs+' matchs)'+(f.attente?' &middot; '+f.attente+' en attente du résultat':'')+'. Les joueurs qui n’ont pas joué ne comptent pas.</div>';
h+='<div class="fi-l">Comment je classe les %</div><div class="fj-cats">';
(T.cats||[]).forEach(function(d){h+='<div class="fj-cat '+d.k+'"><div class="fj-ch"><b>'+esc(d.lab)+'</b><span>'+(d.a===0?'moins de '+d.b+' %':(d.b>=100?d.a+' % et plus':d.a+' à '+(d.b-1)+' %'))+'</span></div>'+(d.n?fjBar(d):'')+'<div class="fj-cf">'+fjVerd(d)+(d.n?'<span class="tm">'+d.n+' cas'+(d.marge?' &middot; marge &plusmn;'+fjN(d.marge)+' pts':'')+'</span>':'')+'</div></div>';});h+='</div>';
if((T.tranches||[]).length){h+='<div class="fi-l">Détail par tranche</div>';T.tranches.forEach(function(d){var ec=Math.abs((d.reel||0)-(d.att||0));h+='<div class="fi-r"><span>annoncé <b>'+d.a+' à '+(d.b>=100?'100':d.b-1)+'%</b> <span class="tm">(moy. '+fjN(d.att)+'%)</span></span><span class="fi-v'+(ec<=Math.max(3,d.marge||0)?' ok':'')+'">'+fjN(d.reel)+'%</span><span class="tm">'+d.n+' cas</span></div>';});}
h+='<div class="fi-l">Les petits % qui sont passés (moins de '+T.lo+' %)</div>'+fjList(T.surprises,function(x){return fjQui(x,nm,1);});
h+='<div class="fi-l">Les gros % qui ont raté ('+T.hi+' % et plus)</div>'+fjList(T.rates,function(x){return fjQui(x,nm,0);});
if(T.pep){var P=T.pep;h+='<div class="fi-l">&#128142; Les pépites des cartes</div>';
if(!P.n)h+='<div class="small">Les pépites (le petit % avec une vraie occasion, 4e choix sur les cartes) sont suivies match après match.</div>';
else{h+='<div class="small"><b>'+P.n+'</b> pépite'+(P.n>1?'s':'')+' suivie'+(P.n>1?'s':'')+' : annoncées en moyenne à <b>'+fjN(P.att)+' %</b>, passées dans <b>'+fjN(P.reel)+' %</b> des cas. '+fjVerd(P)+'</div>';
h+=fjList(P.der,function(x){return '<div class="fj-l" data-pid="'+esc(x.pid)+'"><span class="fj-v lo">'+x.v+'%</span><span class="fj-n"><b>'+esc(x.n)+'</b><small>'+esc(x.eq)+' &ndash; '+esc(x.opp)+' &middot; '+esc(fdate(x.d))+'</small></span><span class="fj-r'+(x.ok?'':' ko')+'">'+(x.ok?'&#10003; '+nm:'&#10007; raté')+'</span></div>';});}}
h+='<div class="fi-l">Ce qui fait passer les petits %</div>';var fa=T.facteurs||[];
if(!fa.length)h+='<div class="small">Il faut au moins 20 cas par situation pour en tirer quelque chose.</div>';
else{var bas=(T.cats||[])[0]||{};h+='<div class="small">Sous '+T.lo+' %, j’annonce en moyenne <b>'+fjN(bas.att)+'%</b> et ça passe en vrai <b>'+fjN(bas.reel)+'%</b> du temps. Voici les situations où les petits % passent plus (ou moins) souvent que prévu :</div>';
var net=fa.filter(function(d){return d.sig||Math.abs((d.lift||1)-1)>=0.12;}),aut=fa.filter(function(d){return net.indexOf(d)<0;});
h+=net.length?net.map(fjFac).join(''):'<div class="small"><b>Aucune situation ne se détache pour l’instant</b>.</div>';if(aut.length)h+='<details class="fj-more"><summary>'+aut.length+' autres situations sans effet net</summary>'+aut.map(fjFac).join('')+'</details>';
h+='<div class="small">&times;1 = comme les autres petits %. &times;1,5 = dans cette situation, les petits % passent 1,5 fois plus souvent. « sûr » = l’écart est trop grand pour être dû au hasard.</div>';}
if(T.rq&&T.rq.length)h+='<div class="fi-l">Tous les % : ce qui les fait passer plus ou moins souvent</div><div class="small">Pour chaque situation : son <b>effet propre</b> une fois les autres prises en compte (classement, enjeu, attaque et défense adverses, forme, fatigue, temps de jeu).'+(T.rqn!=null?' <b>'+T.rqn+'</b> cas avec tout le contexte.':'')+'</div>'+rqSplit(T.rq,rqFacJ);
if((T.habitues||[]).length){h+='<div class="fi-l">Les habitués des petits %</div><div class="small">Ils passent souvent alors que leur % est bas.</div>';T.habitues.forEach(function(x){h+='<div class="fj-l" data-pid="'+esc(x.pid)+'"><span class="fj-v lo">'+x.att+'%</span><span class="fj-n"><b>'+esc(x.n)+'</b><small>'+esc(x.eq)+' &middot; '+x.fois+' fois sur '+x.sur+' ('+x.reel+'%)</small></span><span class="fj-r">&times;'+fjN(x.ratio)+'</span></div>';});}
h+='<details class="fj-how"><summary>Comment le % d’un joueur est calculé</summary><div class="small"><p><b>1. La qualité de ses tirs.</b> Un tir devant le but compte beaucoup plus qu’un tir de loin. Le site regarde chaque tir et chaque passe qui amène un tir, depuis 2 saisons. Les matchs récents comptent plus.</p><p><b>2. Son temps de jeu.</b> Le % est donné <b>s’il joue</b>. Avant la composition officielle, le site tient compte du risque qu’il commence sur le banc.</p><p><b>3. Le match.</b> Combien de buts son équipe devrait marquer : la force des 2 équipes, le terrain, et les cotes publiques d’avant-match quand elles existent.</p><p><b>4. Les penaltys.</b> Le tireur habituel a un % de but plus haut.</p></div></details>';
return h;}
function fjHtml(){if(!FJ[LG]||Date.now()-FJ[LG].t>600000)loadFj(LG);return '<div class="card fiab fj">'+(FJ[LG]?fjTxt(FJ[LG].f):'<div class="fi-t">Fiabilité des % joueurs</div><div class="small">calcul en cours&hellip;</div>')+'</div>';}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-fjt]');if(!b)return;FJT=b.getAttribute('data-fjt');render();});
var FPV=null,FPQ={b:['Buteur','buteurs','a marqué'],a:['Passeur','passeurs','a fait la passe'],d:['Décisif','joueurs décisifs','a marqué ou fait la passe']};
function fpvHtml(){var V=FPV;if(!V||!V.t)return '';var v=(V.t.v||{}).top;
return '<div class="card fiab fpv"><div class="fi-t">&#9989; La preuve : '+V.n+' matchs rejoués</div><div class="small">Le site a étudié <b>3 500 matchs</b> des 2 saisons d’avant (chaque tir, chaque passe). Puis il a <b>rejoué '+V.n+' matchs de cette saison sans connaître les résultats</b>. Voici ce qu’il annonçait pour ses plus gros %, et ce qui est vraiment arrivé.</div><table class="fpv-t"><tr><th></th><th>annoncé</th><th>arrivé</th></tr>'+
['b','a','d'].map(function(k){var h=(V.t[k]||{}).haut;return h?'<tr class="s"><td colspan="3">'+FPQ[k][0]+'</td></tr><tr><td>Ancien calcul</td><td>'+fjN(h[0])+' %</td><td>'+fjN(h[1])+' %</td></tr><tr class="nv"><td>Nouveau calcul</td><td>'+fjN(h[2])+' %</td><td><b>'+fjN(h[3])+' %</b></td></tr>':'';}).join('')+
(v?'<tr class="s"><td colspan="3">Le favori gagne le match</td></tr><tr><td>Ancien calcul</td><td>'+fjN(v[0])+' %</td><td>'+fjN(v[1])+' %</td></tr><tr class="nv"><td>Nouveau calcul</td><td>'+fjN(v[2])+' %</td><td><b>'+fjN(v[3])+' %</b></td></tr>':'')+
'</table><div class="small">Plus les deux colonnes se ressemblent, plus le % est honnête. L’ancien calcul était beaucoup trop optimiste sur les passeurs.</div></div>';}
function rFiab(){return rqList()+fiabHtml()+fpvHtml()+fjHtml();}
/* ===================== CLASSEMENT ===================== */
var ZC={ldc:'Ligue des champions',ldcq:'Ligue des champions (qualif.)',lde:'Ligue Europa',conf:'Ligue Conférence',bar:'Barrage',rel:'Relégation',q8:'Qualifié pour les 8es',kob:'Barrages (16es)',elim:'Éliminé'};
function rTableau(C){var T=C.tours||[];if(!T.length)return '<div class="status">Pas encore de match de '+esc(lgNom(LG))+' reçu.</div>';
var h='<h2>Tableau &middot; '+esc(lgNom(LG))+'</h2><div class="small">Un seul match par tour : en cas d’égalité, tirs au but directement (pas de prolongation). Le petit club reçoit. En gras : le club qualifié. Touche un match pour l’ouvrir.</div>';
T.forEach(function(t,i){var hd='<span>'+esc(t.lab)+'</span><small>'+(t.nf>=t.n?'terminé':(t.nf?t.nf+' / '+t.n+' joués':t.n+' matchs'))+'</small>',L='';
t.m.forEach(function(m){var fin=m.st==='post',en=m.st==='in',w=m.w;
L+='<button class="tab-m'+(en?' on':'')+'" data-goto="'+esc(LG)+'|matchs|m|'+esc(m.id)+'|'+esc(m.d||'')+'"><span class="tab-e'+(w===m.h?' w':(w?' l':''))+'">'+logo(m.h,'mini')+'<span>'+esc(tn(m.h))+'</span></span><span class="tab-s">'+
(fin||en?'<b>'+m.bh+' - '+m.ba+'</b>'+(m.tab?'<small>tab '+m.tab[0]+'-'+m.tab[1]+'</small>':(en?'<small class="live">en direct</small>':'')):'<small>'+esc(dlabel(m.d))+(m.hr?'<br>'+esc(m.hr):'')+'</small>')+
'</span><span class="tab-e r'+(w===m.a?' w':(w?' l':''))+'"><span>'+esc(tn(m.a))+'</span>'+logo(m.a,'mini')+'</span></button>';});
h+=i===0?'<div class="card tab-t"><div class="fi-t tab-h">'+hd+'</div>'+L+'</div>':'<details class="card tab-t"><summary class="fi-t tab-h">'+hd+'</summary>'+L+'</details>';});
return h+'<div class="small">Les tours précédents : touche leur nom pour les ouvrir. « Équipes » : où en est chaque club.</div>';}
function rClass(){var X=D[LG];if(!X){loadData(LG);return '<div class="status">Chargement du classement&hellip;</div>';}var C=X.cl;if(C&&C.cn)return rTableau(C);if(!C||!C.rows||!C.rows.length)return '<div class="status">Classement indisponible pour le moment.</div>';
var h='<h2>Classement &middot; '+esc(lgNom(LG))+(lgEu(LG)?' <small class="tm">phase de ligue</small>':'')+'</h2><div class="tblw"><table class="stand"><tr><th>#</th><th class="t">Équipe</th><th>MJ</th><th>V</th><th>N</th><th>D</th><th>Diff</th><th>PTS</th><th class="fo5">Forme</th></tr>';
C.rows.forEach(function(r){var df=r.bp-r.bc;h+='<tr class="z-'+esc(r.z||'')+'" data-team="'+esc(r.t)+'"><td><span class="rkm">'+r.rk+'</span></td><td class="t">'+logo(r.t,'mini')+'<span>'+esc(tn(r.t))+'</span></td><td>'+r.mj+'</td><td>'+r.v+'</td><td>'+r.n+'</td><td>'+r.d+'</td><td>'+(df>0?'+':'')+df+'</td><td><b class="pts">'+r.pts+'</b></td><td class="fo5">'+f5(r.f5)+'</td></tr>';});
h+='</table></div><div class="zleg">';var vu={};C.rows.forEach(function(r){if(r.z&&!vu[r.z]){vu[r.z]=1;h+='<span class="z-'+esc(r.z)+'"><i></i>'+esc(r.zl||ZC[r.z]||r.z)+'</span>';}});
return h+'</div><div class="small">'+(C.src==='espn'?'Classement officiel (ESPN).':'Classement recalculé par le site à partir des résultats.')+(lgEu(LG)?' Phase de ligue : chaque club joue '+(LG==='uecl'?6:8)+' matchs contre des adversaires différents. Les 8 premiers vont directement en 8es de finale, du 9e au 24e en barrages (aller-retour), du 25e au 36e : éliminés.':' Les places européennes peuvent changer selon les vainqueurs de coupes.')+' Touche une équipe pour voir sa fiche.</div>';}
/* ===================== EQUIPES ===================== */
function loadTeam(lg,t){var k=lg+'|'+t;jget('team.json?lg='+lg+'&id='+t+'&t='+Date.now(),30000).then(function(x){if(x&&x.ok&&x.t){eqAdd(x.t.eq);TEAMC[k]={t:Date.now(),d:x.t};}else TEAMC[k]={t:Date.now(),d:null};if(vue==='equipes'&&selTeam===t)render();}).catch(function(){TEAMC[k]={t:Date.now(),d:null};if(vue==='equipes'&&selTeam===t)render();});}
function rEquipes(){if(selTeam)return rTeam(selTeam);var X=D[LG];if(!X){loadData(LG);return '<div class="status">Chargement des équipes&hellip;</div>';}
var rows=(X.cl&&X.cl.rows)||[],ks=rows.length?rows.map(function(r){return r.t;}):Object.keys(X.eq||{});
return '<div class="plcount">'+ks.length+' équipes &middot; '+esc(lgNom(LG))+' &middot; '+(lgCn(LG)?'les clubs encore en course d’abord':'dans l’ordre du classement')+'</div><div class="grid">'+ks.map(function(t){var r=rows.filter(function(x){return x.t===t;})[0];return '<button class="tbtn" data-team="'+esc(t)+'">'+logo(t,'')+'<span class="n">'+esc(tn(t))+'</span><span class="r">'+(r?(lgCn(LG)?'<span class="zt z-'+esc(r.z)+'">'+esc(r.zl)+'</span>':rkTxt(r.rk)+' &middot; '+r.pts+' pts'):'')+'</span></button>';}).join('')+'</div>';}
function rTeam(t){var k=LG+'|'+t,C=TEAMC[k];if(!C||Date.now()-C.t>120000){if(!C||!C.loading){TEAMC[k]=C||{t:0,d:null};TEAMC[k].loading=1;loadTeam(LG,t);}if(!C||!C.d)return '<button class="back" data-back="eq">&#8249; Toutes les équipes</button><div class="status">Chargement de la fiche&hellip;</div>';}
var x=C.d;if(!x)return '<button class="back" data-back="eq">&#8249; Toutes les équipes</button><div class="status">Fiche indisponible pour le moment.</div>';
var h='<button class="back" data-back="eq">&#8249; Toutes les équipes</button><div class="card tprof"><div class="teamhead"><div class="logo big">'+logo(t,'')+'</div><div><h2>'+esc(tnom(t))+'</h2><div class="tm">'+esc(lgNom(LG))+(x.rk?' &middot; '+rkTxt(x.rk)+' sur '+x.nb:'')+(x.zl?' &middot; <span class="zt z-'+esc(x.z)+'">'+esc(x.zl)+'</span>':'')+(x.enj&&ENJ[x.enj]?' &middot; '+esc(ENJ[x.enj]):'')+'</div><div style="margin-top:6px">'+f5(x.f5)+'</div></div></div>';
h+='<div class="tiles"><div class="tile"><div class="tv">'+(x.cn?x.mj:x.pts)+'</div><div class="tl">'+(x.cn?'Matchs joués':'Points')+'</div></div><div class="tile"><div class="tv">'+x.v+'-'+x.n+'-'+x.d+'</div><div class="tl">V-N-D</div></div><div class="tile"><div class="tv">'+x.bp+':'+x.bc+'</div><div class="tl">Buts pour:contre</div></div>'+
(x.cn?'</div>':'<div class="tile"><div class="tv">'+(x.dom[0]?x.dom[1]+' pts':'–')+'</div><div class="tl">à domicile ('+x.dom[0]+' m.)</div></div><div class="tile"><div class="tv">'+(x.ext[0]?x.ext[1]+' pts':'–')+'</div><div class="tl">à l’extérieur ('+x.ext[0]+' m.)</div></div><div class="tile"><div class="tv">'+(x.ar||'–')+' / '+(x.dr||'–')+'</div><div class="tl">rang attaque / défense</div></div></div>');
h+='<div class="small">Force ('+(x.cn?'1 = un club moyen de Premier League ; d’après le championnat du club (Ligue 1, Ligue 2) et ses matchs de Coupe de France ; club amateur : niveau supposé, corrigé par ses matchs de coupe':x.eu?'1 = moyenne des clubs de la compétition, d’après leur championnat et leurs matchs européens':'1 = moyenne de la ligue, corrigée selon les adversaires')+') : attaque <b>&times;'+fjN(x.att)+'</b>, défense <b>&times;'+fjN(x.def)+'</b> (plus bas = plus solide).</div></div>';
if(x.comps&&x.comps.length>1){h+='<div class="card"><div class="fi-t">Ses compétitions cette saison</div>';x.comps.forEach(function(k){h+='<button class="nxr cmpr'+(k.lg===LG?' on':'')+(k.fd?' fd':'')+'"'+(k.fd?' disabled':' data-goto="'+esc(k.lg)+'|equipes|t|'+esc(t)+'"')+'><span>'+ctag(k.lg)+'</span><span>'+esc(lgNom(k.lg))+'</span><span>'+(k.cn&&k.zl?'<span class="zt z-'+esc(k.z)+'">'+esc(k.zl)+'</span>':k.rk?'<b>'+rkTxt(k.rk)+'</b>'+(k.n?' / '+k.n:'')+(k.pts!=null&&k.mj?' &middot; '+k.pts+' pts':''):'<span class="tm">pas encore joué</span>')+(k.enj&&ENJ[k.enj]&&k.enj!=='normal'&&k.enj!=='debut'?'<small>'+esc(ENJ[k.enj])+'</small>':'')+'</span></button>';});h+='</div>';}
if(x.prochains&&x.prochains.length){h+='<div class="card"><div class="fi-t">Prochains matchs</div>';var mc=x.comps&&x.comps.length>1;x.prochains.forEach(function(m){var P=m.p;h+='<button class="nxr'+(mc?' nx4':'')+'" data-goto="'+esc(m.lg||LG)+'|matchs|m|'+esc(m.id)+'|'+esc(m.d||'')+'"><span>'+esc(dlabel(m.d))+' '+esc(m.hr)+(mc?'<br>'+ctag(m.lg):'')+'</span><span>'+(m.dom?'vs ':'à ')+logo(m.o,'mini')+'<b>'+esc(tn(m.o))+'</b></span>'+(P&&P[0]!=null?'<span class="tm">'+(m.dom?P[0]:P[2])+'% / nul '+P[1]+'%</span>':'')+'</button>';});h+='</div>';}
if(x.der&&x.der.length){h+='<div class="card"><div class="fi-t">Derniers résultats</div>';x.der.forEach(function(m){h+='<div class="nxr'+(mc?' nx4':'')+'"'+(m.fd?'':' data-goto="'+esc(m.lg||LG)+'|matchs|m|'+esc(m.id)+'|'+esc(m.d||'')+'"')+'><span>'+esc(fdate(m.d))+(mc?'<br>'+ctag(m.lg):'')+'</span><span>'+(m.dom?'vs ':'à ')+logo(m.o,'mini')+esc(tn(m.o))+'</span><span><i class="fr '+m.r+'">'+m.r+'</i> <b>'+esc(m.s)+'</b>'+(m.tab?' <small class="tm">tab '+m.tab[0]+'-'+m.tab[1]+'</small>':'')+'</span></div>';});h+='</div>';}
if(x.xi)h+='<div class="card"><div class="fi-t">Composition '+(x.xi.off?'officielle':'probable')+' du prochain match'+(x.xi.f?' ('+esc(x.xi.f)+')':'')+'</div>'+pitch(x.xi,'h')+'</div>';
if(x.abs&&x.abs.length)h+='<div class="card"><div class="fi-t">Absents ou incertains</div>'+x.abs.map(function(a){return '<div class="ab1" data-pid="'+esc(a.id)+'"><b>'+esc(a.nom)+'</b> <span class="tm">'+esc(POS[a.pos]||'')+' &middot; '+a.g+' b., '+a.a+' p.</span><small>'+esc(a.r)+'</small></div>';}).join('')+'</div>';
if(x.j&&x.j.length){h+='<div class="card tbl"><div class="fi-t">Effectif &middot; stats en '+esc(lgNom(LG))+'</div><table class="gl10"><tr><th class="l">Joueur</th><th>MJ</th><th>Min</th><th>B</th><th>P</th><th>Tirs c.</th><th>Cart.</th></tr>';
x.j.forEach(function(p){h+='<tr data-pid="'+esc(p.id)+'"><td class="l w">'+esc(p.nom)+' <span class="tm">'+esc((POS[p.pos]||'').slice(0,3))+(p.ab==='susp'?' &middot; suspendu':(p.ab==='abs'?' &middot; absent':''))+'</span></td><td>'+p.mj+'</td><td>'+p.min+'</td><td'+(p.g>=5?' class="hl"':'')+'>'+p.g+'</td><td>'+p.a+'</td><td>'+p.sot+'</td><td>'+(p.yc?p.yc+'J':'')+(p.rc?' '+p.rc+'R':'')+'</td></tr>';});h+='</table></div>';}
return h;}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-back]');if(!b)return;var k=b.getAttribute('data-back');if(k==='eq'){selTeam=null;render();}else if(k==='pl'){selPl=null;if(plBack){var v=plBack;plBack=null;vue=v;}render();}try{window.scrollTo(0,0);}catch(er){}});
/* ===================== JOUEURS ===================== */
var plQ='',plTri='g';
function loadPl(lg,id){var k=lg+'|'+id;jget('player.json?lg='+lg+'&id='+id+'&t='+Date.now(),30000).then(function(x){if(x&&x.ok&&x.p){eqAdd(x.p.eq);PLC[k]={t:Date.now(),d:x.p};}else PLC[k]={t:Date.now(),d:null};if(vue==='joueurs'&&selPl===id)render();}).catch(function(){PLC[k]={t:Date.now(),d:null};if(vue==='joueurs'&&selPl===id)render();});}
function rJoueurs(){if(selPl)return rPlayer(selPl);if(!PIDX){loadPidx();return '<div class="status">Chargement des joueurs des 5 championnats&hellip;</div>';}
var L=PIDX.filter(function(p){return p[2]===LG;}),q=norm(plQ).trim();if(q.length>=2)L=L.filter(function(p){return norm(p[1]+' '+p[4]).indexOf(q)>=0;});
var key={g:function(p){return p[6]*1000+p[7];},a:function(p){return p[7]*1000+p[6];},d:function(p){return (p[6]+p[7])*1000+p[6];},m:function(p){return p[9];}}[plTri];L.sort(function(a,b){return key(b)-key(a);});
var h='<div class="search"><input id="pq" placeholder="Chercher un joueur ou une équipe ('+esc(lgCourt(LG))+')" value="'+esc(plQ)+'" autocomplete="off" enterkeyhint="search" aria-label="Chercher un joueur"></div>';
h+='<div class="chips" style="margin-top:10px">'+[['g','Buteurs'],['a','Passeurs'],['d','Décisifs (B+P)'],['m','Temps de jeu']].map(function(x){return '<button class="ch'+(plTri===x[0]?' on':'')+'" data-tri="'+x[0]+'">'+x[1]+'</button>';}).join('')+'</div>';
h+='<div class="plcount">'+L.length+' joueur'+(L.length>1?'s':'')+(q?' trouvé'+(L.length>1?'s':''):' ont joué cette saison')+'</div><div id="plist"><div class="card">';
L.slice(0,60).forEach(function(p,i){h+='<div class="prow" data-pid="'+esc(p[0])+'"><span class="rk">'+(i+1)+'</span><span class="nm">'+esc(p[1])+'<span class="tm">'+esc(tn(p[3])||p[4])+' &middot; '+esc(POS[p[5]]||'')+' &middot; '+p[8]+' match'+(p[8]>1?'s':'')+'</span></span><span class="pmeta"><b>'+(plTri==='a'?p[7]:(plTri==='d'?p[6]+p[7]:(plTri==='m'?p[9]+'′':p[6])))+'</b><small>'+(plTri==='m'?'minutes':p[6]+' b. &middot; '+p[7]+' p.')+'</small></span></div>';});
if(!L.length)h+='<div class="small" style="padding:12px 0">Aucun joueur ne correspond.</div>';
return h+'</div></div>'+(L.length>60?'<div class="small">Les 60 premiers sont affichés : tape un nom pour chercher.</div>':'');}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-tri]');if(!b)return;plTri=b.getAttribute('data-tri');render();});
document.addEventListener('input',function(e){if(!e.target||e.target.id!=='pq')return;plQ=e.target.value;var el=document.getElementById('plist');if(!el)return;var pos=e.target.selectionStart;render();var q=document.getElementById('pq');if(q){q.focus();try{q.setSelectionRange(pos,pos);}catch(er){}}});
function rPlayer(id){var k=LG+'|'+id,C=PLC[k];var back='<button class="back" data-back="pl">&#8249; '+(plBack?'Retour':'Tous les joueurs')+'</button>';
if(!C||Date.now()-C.t>120000){if(!C||!C.loading){PLC[k]=C||{t:0,d:null};PLC[k].loading=1;loadPl(LG,id);}if(!C||!C.d)return back+'<div class="status">Chargement de la fiche&hellip;</div>';}
var p=C.d;if(!p)return back+'<div class="status">Fiche indisponible : ce joueur n’a pas encore joué cette saison.</div>';var S_=p.S;
if(p.phpg&&!PHW[p.id])PHW[p.id]={u:p.photo,pg:p.phpg};var pw=PHW[p.id],ini=esc(String(p.nom).charAt(0));
var pim=pw&&!pw.u?'<i class="nl">'+ini+'</i>':'<img src="'+esc(pw?pw.u:p.photo)+'" alt="" data-ab="'+ini+'"'+(pw?' data-wkt="1"':' data-wk="'+esc(p.id)+'"')+'>';
var h=back+(typeof FA!=='undefined'&&FA?faBtn(p.id,p.nom,p.t,p.lg||LG):'')+'<div class="card tprof"><div class="teamhead"><div class="logo big ph">'+pim+'</div><div><h2>'+esc(p.nom)+'</h2><div class="tm" data-team="'+esc(p.t)+'" data-tlg="'+esc(p.lg||LG)+'">'+logo(p.t,'mini')+' '+esc(tnom(p.t))+' &middot; '+esc(POS[p.pos]||'')+'</div><div class="phcr" data-pid="'+esc(p.id)+'">'+(pw&&pw.u&&pw.pg?'<a href="'+esc(pw.pg)+'" target="_blank" rel="noopener">photo Wikipédia</a>':'')+'</div></div></div>';
h+='<div class="fi-l" style="margin-top:10px">'+(p.ici?'En '+esc(lgNom(LG)):'Toutes compétitions')+' cette saison</div>';
h+='<div class="tiles"><div class="tile"><div class="tv">'+S_.mj+'</div><div class="tl">Matchs</div></div><div class="tile"><div class="tv">'+S_.g+'</div><div class="tl">Buts</div></div><div class="tile"><div class="tv">'+S_.a+'</div><div class="tl">Passes déc.</div></div><div class="tile"><div class="tv">'+S_.min+'′</div><div class="tl">Minutes</div></div><div class="tile"><div class="tv">'+S_.sot+'/'+S_.sh+'</div><div class="tl">Tirs cadrés/tirs</div></div><div class="tile"><div class="tv">'+S_.yc+' / '+S_.rc+'</div><div class="tl">Jaunes / rouges</div></div></div>';
if(p.par&&p.par.length){h+='<table class="gl10 parc"><tr><th class="l">Compétition</th><th>MJ</th><th>Min</th><th>B</th><th>P</th></tr>'+p.par.map(function(r){return '<tr data-goto="'+esc(r.lg)+'|joueurs|p|'+esc(p.id)+'"'+(r.lg===LG?' class="tot"':'')+'><td class="l">'+ctag(r.lg)+' '+esc(lgNom(r.lg))+'</td><td>'+r.mj+'</td><td>'+r.min+'</td><td'+(r.g?' class="hl"':'')+'>'+r.g+'</td><td>'+r.a+'</td></tr>';}).join('')+'</table>';}
h+='<div class="small">'+(S_.min?'Un but toutes les <b>'+(S_.g?Math.round(S_.min/S_.g)+' min':'– (pas encore marqué)')+'</b> &middot; décisif (but ou passe) toutes les <b>'+(S_.g+S_.a?Math.round(S_.min/(S_.g+S_.a))+' min':'–')+'</b> &middot; titulaire '+S_.tit+' fois.':'')+'</div>'+manqH(p)+'</div>';
if(p.next){var n=p.next,P=n.p;h+='<div class="card chs"><div class="fi-t">Ses chances au prochain match</div><div class="chs-m" data-goto="'+esc(n.lg||LG)+'|matchs|m|'+esc(n.id)+'">'+(n.lg?ctag(n.lg,n.ph)+' ':'')+esc(tn(p.t))+(n.dom?' vs ':' à ')+esc(tn(n.o))+' &middot; '+esc(dlabel(n.d))+' '+esc(n.hr)+' &#8250;</div>';
if(P)h+='<div class="chs-g">'+[['But',P.but,30],['Passe',P.passe,20],['Décisif',P.dec,40],['Doublé',P.dbl,8]].map(function(t){return '<div class="chs-t'+(t[1]>=t[2]?' hi':'')+'"><b>'+t[1]+'</b><i>%</i><span>'+t[0]+'</span></div>';}).join('')+'</div><div class="small">Temps de jeu prévu : environ <b>'+P.min+' min</b>'+(P.tit===1?' (titulaire probable)':(P.tit===0?' (pas sûr d’être titulaire)':''))+'. Son rythme de la saison, ajusté à l’adversaire et au match.</div>';
else h+='<div class="small">Pas dans les joueurs attendus pour ce match (temps de jeu récent trop faible, suspendu ou absent).</div>';h+='</div>';}
if(p.der&&p.der.length){h+='<div class="card tbl"><div class="fi-t">Derniers matchs</div><table class="gl10"><tr><th class="l">Date</th><th class="l">Adversaire</th><th>Min</th><th>B</th><th>P</th><th>T.c.</th><th>Score</th></tr>';
var pmc=p.par&&p.par.length>1;p.der.forEach(function(m){h+='<tr><td class="l">'+esc(fdate(m.d))+'</td><td class="l w">'+(pmc?ctag(m.lg)+' ':'')+(m.dom?'vs ':'à ')+esc(tn(m.o))+'</td><td>'+m.min+(m.tit?'':'<span class="tm">r</span>')+'</td><td'+(m.g?' class="hl"':'')+'>'+m.g+'</td><td'+(m.a?' class="hl"':'')+'>'+m.a+'</td><td>'+m.sot+'</td><td>'+esc(m.s)+(m.rc?' <i class="rc"></i>':'')+'</td></tr>';});h+='</table><div class="small">r = entré en cours de match. T.c. = tirs cadrés.</div></div>';}
if(p.hist&&p.hist.length){var ok=0;p.hist.forEach(function(x){if(x.g>0)ok++;});h+='<div class="card tbl"><div class="fi-t">Ses % d’avant match et ce qui s’est passé</div><table class="gl10"><tr><th class="l">Date</th><th class="l">Contre</th><th>But</th><th>Passe</th><th>Résultat</th></tr>';
p.hist.forEach(function(x){h+='<tr><td class="l">'+esc(fdate(x.d))+'</td><td class="l w">'+(pmc?ctag(x.lg)+' ':'')+esc(tn(x.o))+'</td><td>'+x.pb+'%</td><td>'+x.pa+'%</td><td>'+(x.g?'<b class="okc">'+x.g+' but'+(x.g>1?'s':'')+'</b>':'')+(x.a?' <b class="okc">'+x.a+' p.</b>':'')+(!x.g&&!x.a?'<span class="tm">–</span>':'')+'</td></tr>';});
h+='</table><div class="small">A marqué dans '+ok+' de ces '+p.hist.length+' matchs.</div></div>';}
return h;}

/* feuilles de match pas encore lues : les stats du joueur vont encore se completer */
function manqH(p){if(!p.manq||!p.manq.length)return '';var n=0,ko=0;p.manq.forEach(function(x){n+=x.n;ko+=x.ko||0;});
return '<div class="small manq">&#8987; '+n+' feuille'+(n>1?'s':'')+' de match de son équipe pas encore lue'+(n>1?'s':'')+' ('+p.manq.map(function(x){return x.n+' en '+esc(lgCourt(x.lg));}).join(', ')+') : '+(ko<n?'ses stats se complètent toutes seules dans les minutes qui viennent.':'ESPN ne les donne pas pour l\u2019instant, nouvel essai toutes les 3 h.')+'</div>';}
/* ===================== PRONOS ENTRE AMIS ===================== */
var ME=null,PZ=null,pzView='parier',authMode='login',pzMsg='',pzBusy=false,pzOpen={},pzNight=null;
function accBtn(){var b=document.getElementById('accb');if(!b)return;b.classList.toggle('in',!!ME);b.title=ME?ME.name+' : '+ME.pts+' pts':'Connexion (pronos)';}
function loadMe(){api('api/me').then(function(d){if(d&&d.ok){ME=d.user;accBtn();}}).catch(function(){});}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('#accb');if(!b)return;navGo(LG,'paris');});
function rParis(){setTimeout(drawParis,0);return '<div id="pzc"><div class="status">Chargement&hellip;</div></div>';}
function say2(t,ok){var c=document.getElementById('pzmsg2');if(c){c.className=ok?'pzok':'pzmsg';c.innerHTML=esc(t);c.style.display='block';setTimeout(function(){if(c)c.style.display='none';},4000);}}
function drawParis(){var c=document.getElementById('pzc');if(!c)return;if(!ME){c.innerHTML=authHtml();wireAuth();return;}
var tabs=[['parier','Parier'],['mes','Mes pronos'],['board','Classement']];if(ME.admin)tabs.push(['admin','Admin']);
var h='<div class="card pzme"><div class="pzh"><b>&#128100; '+esc(ME.name)+'</b><span>'+ME.pts+' pts'+(ME.rank?' &middot; '+ME.rank+(ME.rank===1?'er':'e')+' sur '+ME.nb:'')+'</span></div><div class="acts"><button class="lnk" id="pzpw">Changer de mot de passe</button><button class="lnk" id="pzout">Se déconnecter</button></div><div id="pwf"></div></div>';
h+='<div class="seg">'+tabs.map(function(t){return '<button data-pzv="'+t[0]+'"'+(pzView===t[0]?' class="on"':'')+'>'+t[1]+'</button>';}).join('')+'</div><div id="pzmsg2" style="display:none"></div><div id="pzv"></div>';
c.innerHTML=h;document.getElementById('pzout').onclick=function(){api('api/logout',{}).then(function(){ME=null;PZ=null;accBtn();drawParis();});};
document.getElementById('pzpw').onclick=pwForm;
if(pzView==='parier')loadParier();else if(pzView==='mes')loadMes();else if(pzView==='board')loadBoard();else loadAdmin();}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-pzv]');if(!b)return;pzView=b.getAttribute('data-pzv');drawParis();});
function authHtml(){var su=authMode==='signup';return '<div class="card"><div class="pzt">&#127919; Le jeu des pronos</div><div class="small" style="margin:0 0 12px">Joue <b>sans argent</b> avec tes amis sur les matchs des <b>5 championnats</b> : choisis le <b>résultat</b> des matchs (1, N ou 2) et jusqu’à <b>3 buteurs</b> par journée. Plus ton choix est improbable, plus il rapporte de points. Un classement compare tout le monde.</div><div class="seg"><button data-am="login"'+(su?'':' class="on"')+'>Se connecter</button><button data-am="signup"'+(su?' class="on"':'')+'>Créer un compte</button></div><form class="authf" id="authf" autocomplete="on"><input id="au" name="username" placeholder="Pseudo" autocomplete="username" maxlength="20" autocapitalize="off" spellcheck="false"><input id="ap" name="password" type="password" placeholder="Mot de passe'+(su?' (8 caractères minimum)':'')+'" autocomplete="'+(su?'new-password':'current-password')+'" maxlength="72">'+(su?'<input id="ap2" type="password" placeholder="Confirme le mot de passe" autocomplete="new-password" maxlength="72">':'')+'<button class="ask" type="submit">'+(su?'Créer mon compte':'Se connecter')+'</button><div class="aerr" id="aerr">'+esc(pzMsg)+'</div></form><div class="small" style="margin-top:10px">'+(su?'Pas d’e-mail demandé. ':'')+'Ton pseudo et ton activité sur le jeu (connexions, type d’appareil, pronos) sont visibles par l’administrateur du site. Ces comptes sont séparés de ceux du site hockey.</div></div>';}
function wireAuth(){var bs=document.querySelectorAll('[data-am]');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){authMode=this.getAttribute('data-am');pzMsg='';drawParis();};
document.getElementById('authf').onsubmit=function(e){e.preventDefault();if(pzBusy)return;var u=document.getElementById('au').value.trim(),p=document.getElementById('ap').value,er=document.getElementById('aerr'),su=authMode==='signup';
if(su){var p2=document.getElementById('ap2').value;if(p!==p2){er.textContent='Les deux mots de passe ne sont pas identiques.';return;}if(p.length<8){er.textContent='Mot de passe : au moins 8 caractères.';return;}}
if(!u||!p){er.textContent='Remplis le pseudo et le mot de passe.';return;}pzBusy=true;er.textContent=su?'Création du compte...':'Connexion...';
api(su?'api/signup':'api/login',{u:u,p:p}).then(function(d){pzBusy=false;if(d&&d.ok){ME=d.user;pzMsg='';PZ=null;pzView='parier';authMode='login';accBtn();drawParis();if(su)say2('Compte créé, bienvenue '+ME.name+' !',true);}else{er.textContent=(d&&d.err)||'Erreur.';}}).catch(function(){pzBusy=false;er.textContent='Serveur injoignable, réessaie dans un instant.';});};}
function pwForm(){var f=document.getElementById('pwf');if(!f)return;if(f.innerHTML){f.innerHTML='';return;}
f.innerHTML='<form class="authf" id="pwff" style="margin-top:10px"><input id="pwo" type="password" placeholder="Mot de passe actuel" autocomplete="current-password" maxlength="72"><input id="pwn" type="password" placeholder="Nouveau mot de passe (8 caractères min.)" autocomplete="new-password" maxlength="72"><button class="ask" type="submit">Changer</button><div class="aerr" id="pwe"></div></form>';
document.getElementById('pwff').onsubmit=function(e){e.preventDefault();var o=document.getElementById('pwo').value,n=document.getElementById('pwn').value,er=document.getElementById('pwe');
api('api/password',{old:o,new:n}).then(function(d){if(d&&d.ok){f.innerHTML='';say2('Mot de passe changé.',true);}else er.textContent=(d&&d.err)||'Erreur.';}).catch(function(){er.textContent='Serveur injoignable.';});};}
function stBadge(m){if(!m)return '';var st=m.st;return st==='gagne'?'<span class="stb ok">+'+m.pts+' pts</span>':(st==='perdu'?'<span class="stb ko">Perdu</span>':(st==='rembourse'?'<span class="stb rb">Remboursé</span>':'<span class="stb rb">En attente</span>'));}
function loadParier(n){var c=document.getElementById('pzv');if(!c)return;if(!PZ)c.innerHTML='<div class="status">Chargement...</div>';
api('api/paris'+(n||pzNight?'?night='+(n||pzNight):'')).then(function(d){if(!d||!d.ok){if(d&&d.auth===false){ME=null;accBtn();drawParis();return;}throw new Error((d&&d.err)||'Erreur');}PZ=d;if(d.user)ME=d.user;if(d.data){eqAdd(d.data.eq);pzNight=d.data.night;}drawParier();}).catch(function(e){var c2=document.getElementById('pzv');if(c2)c2.innerHTML='<div class="status">'+esc(e.message)+'</div>';});}
function findPl(D_,g,s){var r=null;(D_.games||[]).forEach(function(G){if(G.id===g)(G.pl||[]).forEach(function(p){if(p.id===s)r=p;});});return r;}
function pzGame(g,mine,tr){var lock=!g.open,tw=(tr['resultat|'+g.id+'|1']||0)+(tr['resultat|'+g.id+'|N']||0)+(tr['resultat|'+g.id+'|2']||0);
var h='<div class="card pzg"><div class="pzh"><b>'+esc(tn(g.h))+' – '+esc(tn(g.a))+'</b><span>'+esc(lgCourt(g.lg))+' &middot; '+esc(g.heure)+(lock?' &middot; &#128274; fermé':'')+'</span></div>';
if(g.st!=='pre'&&g.bh!=null)h+='<div class="small" style="margin:0 0 6px">Score : <b>'+g.bh+' - '+g.ba+'</b>'+(g.st==='in'?' (en cours)':'')+'</div>';
h+='<div class="pzl">Résultat du match</div><div class="wins w3">';
g.win.forEach(function(w){var k='resultat|'+g.id+'|'+w.sel,m=mine[k],n=tr[k]||0,lab=w.sel==='1'?tn(g.h):(w.sel==='2'?tn(g.a):'Match nul'),t=w.sel==='1'?g.h:(w.sel==='2'?g.a:null);
h+='<button class="wbtn'+(m?' on':'')+'" data-pk="resultat" data-g="'+g.id+'" data-s="'+w.sel+'"'+(lock?' disabled':'')+'><span class="wt">'+(t?logo(t,''):'<i class="nl">N</i>')+esc(lab)+'</span><span class="cote">&times;'+Number(w.c).toFixed(2)+'</span><span class="wp">'+w.p+'% selon le site'+(tw?'<br>'+Math.round(100*n/tw)+'% des joueurs':'')+'</span>'+(m?stBadge(m):'')+'</button>';});
h+='</div>';var myb=(g.pl||[]).filter(function(p){return mine['buteur|'+g.id+'|'+p.id];}).length,op=!!pzOpen[g.id];
h+='<button class="pbtn" data-po="'+g.id+'"><b>'+(op?'&#9662;':'&#9656;')+' Buteurs'+(myb?' ('+myb+' choisi'+(myb>1?'s':'')+')':'')+'</b><span>une cote par joueur</span></button>';
if(op){h+='<table class="gl10 ptab"><tr><th class="l">Joueur</th><th>But</th><th>Cote</th><th></th></tr>';(g.pl||[]).forEach(function(p){var k='buteur|'+g.id+'|'+p.id,m=mine[k],n=tr[k]||0;
h+='<tr><td class="l w">'+esc(p.n)+' <span class="tm">'+esc(tab(p.t))+(n?' &middot; &#128293; '+n:'')+'</span></td><td>'+p.b+'%</td><td class="hl">&times;'+Number(p.c).toFixed(2)+'</td><td>'+(m&&m.st!=='attente'?stBadge(m):'<button class="addb'+(m?' on':'')+'" data-pk="buteur" data-g="'+g.id+'" data-s="'+esc(p.id)+'"'+(lock?' disabled':'')+' aria-label="'+(m?'Retirer':'Choisir')+' '+esc(p.n)+'">'+(m?'&#10003;':'+')+'</button>')+'</td></tr>';});h+='</table>';}
return h+'</div>';}
function drawParier(){var c=document.getElementById('pzv');if(!c||!PZ)return;var D_=PZ.data;if(!D_||!PZ.nights||!PZ.nights.length){c.innerHTML='<div class="status">Aucun match ouvert aux pronos pour le moment.</div>';return;}
var mine={},tr={};(D_.mine||[]).forEach(function(m){mine[m.k+'|'+m.g+'|'+m.s]=m;});(D_.trend||[]).forEach(function(t){tr[t.k+'|'+t.g+'|'+t.s]=t.n;});
var h='<div class="daychips">'+PZ.nights.map(function(n){return '<button class="dchip'+(n.night===D_.night?' on':'')+'" data-nt="'+n.night+'">'+esc(dlabel(n.night))+'<span>'+n.n+' match'+(n.n>1?'s':'')+'</span></button>';}).join('')+'</div>';
var bs=(D_.mine||[]).filter(function(m){return m.k==='buteur';}),gain=0;bs.forEach(function(m){gain+=Math.round(10*m.c);});
h+='<div class="card coupon"><div class="pbt">Ton coupon buteurs : '+bs.length+'/3</div>';
if(!bs.length)h+='<div class="small" style="margin-top:0">Ouvre « Buteurs » sous un match et touche + pour choisir jusqu’à 3 joueurs qui vont marquer.</div>';
else{h+=bs.map(function(m){var p=findPl(D_,m.g,m.s);return '<div class="cprow"><span>'+esc(p?p.n:'Joueur')+' <span class="tm">'+(p?esc(tab(p.t)):'')+'</span></span><span class="cpr"><span class="cote">&times;'+Number(m.c).toFixed(2)+'</span>'+stBadge(m)+'</span></div>';}).join('');h+='<div class="small">Gain possible : <b>'+gain+' pts</b>'+(bs.length===3?', et <b>'+(gain*2)+' pts</b> si les 3 marquent (carton plein).':'.')+'</div>';}
h+='</div><div class="plcount">'+esc(dlong(D_.night))+' &middot; '+D_.games.length+' match'+(D_.games.length>1?'s':'')+(D_.bettors?' &middot; '+D_.bettors+' joueur'+(D_.bettors>1?'s ont':' a')+' déjà joué':'')+'</div>';
LGS.forEach(function(l){var G=D_.games.filter(function(g){return g.lg===l.id;});if(!G.length)return;h+='<div class="pzlg">'+esc(l.nom)+'</div>';G.forEach(function(g){h+=pzGame(g,mine,tr);});});
h+='<div class="small">Points gagnés = 10 &times; la cote. Un buteur qui ne joue pas est remboursé. Match reporté : remboursé. Les pronos ferment au coup d’envoi.</div>';c.innerHTML=h;}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;var n=t.closest('[data-nt]');if(n){pzNight=n.getAttribute('data-nt');loadParier(pzNight);return;}
var po=t.closest('[data-po]');if(po){var g=po.getAttribute('data-po');if(pzOpen[g])delete pzOpen[g];else pzOpen[g]=1;drawParier();return;}
var pk=t.closest('[data-pk]');if(pk&&!pk.disabled){if(pzBusy)return;var k=pk.getAttribute('data-pk'),g2=+pk.getAttribute('data-g'),s=pk.getAttribute('data-s'),on=pk.classList.contains('on');pzBusy=true;
api('api/pick',{k:k,g:g2,s:s,add:!on}).then(function(d){pzBusy=false;if(d&&d.ok){PZ.data=d.data;eqAdd(d.data.eq);if(d.user)ME=d.user;accBtn();drawParier();}else say2((d&&d.err)||'Erreur.',false);}).catch(function(){pzBusy=false;say2('Serveur injoignable, réessaie.',false);});}});
function ago(t){if(!t)return '–';var s=Date.now()/1000-t;if(s<90)return 'à l’instant';if(s<3600)return 'il y a '+Math.round(s/60)+' min';if(s<86400)return 'il y a '+Math.round(s/3600)+' h';return 'il y a '+Math.round(s/86400)+' j';}
function dts(t){if(!t)return '–';var d=new Date(t*1000);return d.getDate()+' '+MS_[d.getMonth()]+' '+d.getFullYear();}
function loadMes(){var c=document.getElementById('pzv');c.innerHTML='<div class="status">Chargement...</div>';api('api/mes').then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'Erreur');if(d.user)ME=d.user;eqAdd(d.eq);var c2=document.getElementById('pzv');if(!c2||pzView!=='mes')return;
if(!d.nights.length){c2.innerHTML='<div class="status">Tu n’as encore rien joué. Va dans « Parier » !</div>';return;}
var w=0,t=0;d.nights.forEach(function(n){n.picks.forEach(function(p){if(p.k!=='bonus'&&(p.st==='gagne'||p.st==='perdu')){t++;if(p.st==='gagne')w++;}});});
var h='<div class="plcount">'+ME.pts+' points au total &middot; '+w+' prono'+(w>1?'s':'')+' gagné'+(w>1?'s':'')+' sur '+t+' terminé'+(t>1?'s':'')+'</div>';
d.nights.forEach(function(n){h+='<div class="card"><div class="pzh"><b>'+esc(dlabel(n.night))+'</b><span>'+n.pts+' pts</span></div>';n.picks.forEach(function(p){var ic=p.k==='buteur'?'&#9917;':(p.k==='resultat'?'&#127942;':'&#11088;');
var what=p.k==='buteur'?esc(p.l)+' marque <span class="tm">('+esc(tn(p.t))+' contre '+esc(tn(p.o))+')</span>':(p.k==='resultat'?esc(p.l)+(p.t?' <span class="tm">(contre '+esc(tn(p.o))+')</span>':''):esc(p.l));
h+='<div class="cprow"><span>'+ic+' '+what+'</span><span class="cpr">'+(p.k!=='bonus'?'<span class="cote">&times;'+Number(p.c).toFixed(2)+'</span>':'')+stBadge(p)+'</span></div>';});h+='</div>';});c2.innerHTML=h;}).catch(function(e){var c3=document.getElementById('pzv');if(c3)c3.innerHTML='<div class="status">'+esc(e.message)+'</div>';});}
function loadBoard(){var c=document.getElementById('pzv');c.innerHTML='<div class="status">Chargement...</div>';api('api/board').then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'Erreur');var c2=document.getElementById('pzv');if(!c2||pzView!=='board')return;
var h='<table class="gl10"><tr><th>#</th><th class="l">Joueur</th><th>Points</th><th>Réussis</th><th>En cours</th></tr>';d.rows.forEach(function(r){h+='<tr'+(r.me?' class="tot"':'')+'><td>'+r.rank+'</td><td class="l w">'+esc(r.n)+(r.me?' (toi)':'')+'</td><td class="hl">'+r.pts+'</td><td>'+r.w+'/'+r.t+'</td><td>'+r.att+'</td></tr>';});
c2.innerHTML=h+'</table><div class="small">Réussis = pronos gagnés sur les pronos terminés. Le classement se met à jour quand les matchs sont finis.</div>';}).catch(function(e){var c3=document.getElementById('pzv');if(c3)c3.innerHTML='<div class="status">'+esc(e.message)+'</div>';});}
function loadAdmin(){var c=document.getElementById('pzv');c.innerHTML='<div class="status">Chargement...</div>';api('api/admin').then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'Accès réservé à l’administrateur.');var c2=document.getElementById('pzv');if(!c2||pzView!=='admin')return;
var h=d.storage.persistent?'<div class="pzok">&#9989; Base de données '+(d.storage.kind==='postgres'?'PostgreSQL':'fichier')+' : les comptes, les pronos et la saison sont conservés.</div>':'<div class="pzmsg">&#9888;&#65039; <b>Stockage temporaire</b> : tout est effacé à chaque redémarrage du serveur. Ajoute DATABASE_URL sur Render avant d’inviter tes amis.</div>';
if(d.robot)h+='<div class="'+(d.robot.ok?'pzok':'pzmsg')+'">&#129302; '+esc(d.robot.txt)+'</div>';
h+='<div class="pzok">&#128295; Page de diagnostic : <a href="diag" style="color:inherit;font-weight:700">ouvrir /diag</a> (état de la collecte ESPN, base, suivi des pronostics).</div>';
h+='<div class="tiles" style="grid-template-columns:repeat(3,1fr);margin-bottom:12px"><div class="tile"><div class="tv">'+d.users.length+'</div><div class="tl">Comptes</div></div><div class="tile"><div class="tv">'+d.online+'</div><div class="tl">En ligne</div></div><div class="tile"><div class="tv">'+d.visits.today+'</div><div class="tl">Pages vues auj.</div></div></div><div class="plcount">'+d.visits.week+' pages vues sur les 7 derniers jours</div>';
d.users.forEach(function(u){h+='<div class="card urow"><div class="pzh"><b>'+(u.on?'<span class="dot ok"></span>':'')+esc(u.n)+(u.me?' (toi)':'')+'</b><span>'+u.pts+' pts &middot; '+u.np+' prono'+(u.np>1?'s':'')+'</span></div><div class="infos" style="margin-top:6px;padding-top:8px"><div><div class="k">Inscrit le</div><div class="v">'+dts(u.cr)+'</div></div><div><div class="k">Dernière connexion</div><div class="v">'+ago(u.ll)+'</div></div><div><div class="k">Vu pour la dernière fois</div><div class="v">'+(u.on?'en ligne':ago(u.ls))+'</div></div><div><div class="k">Connexions</div><div class="v">'+u.lg+'</div></div><div><div class="k">Appareil</div><div class="v">'+esc(u.dev||'–')+'</div></div></div>'+(u.me?'':'<div class="acts"><button class="lnk" data-rs="'+u.id+'" data-nm="'+esc(u.n)+'">Nouveau mot de passe</button><button class="lnk danger" data-dl="'+u.id+'" data-nm="'+esc(u.n)+'">Supprimer le compte</button></div>')+'</div>';});
c2.innerHTML=h;}).catch(function(e){var c3=document.getElementById('pzv');if(c3)c3.innerHTML='<div class="status">'+esc(e.message)+'</div>';});}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;var rs=t.closest('[data-rs]'),dl=t.closest('[data-dl]');
if(rs){if(!confirm('Donner un nouveau mot de passe à '+rs.getAttribute('data-nm')+' ?'))return;api('api/admin/reset',{id:+rs.getAttribute('data-rs')}).then(function(d){if(d&&d.ok)alert('Nouveau mot de passe de '+d.name+' : '+d.tmp+'\nDonne-le-lui : il pourra le changer ensuite.');else alert((d&&d.err)||'Erreur.');});}
if(dl){if(!confirm('Supprimer le compte de '+dl.getAttribute('data-nm')+' et tous ses pronos ?'))return;api('api/admin/delete',{id:+dl.getAttribute('data-dl')}).then(function(d){if(d&&d.ok)loadAdmin();else alert((d&&d.err)||'Erreur.');});}});
/* ===================== AFFICHAGE ===================== */
function render(){var c=document.getElementById('content');if(!c)return;var h='';
try{h=vue==='accueil'?rAccueil():vue==='tips'?rTips():vue==='matchs'?rMatchs():vue==='avenir'?rAvenir():vue==='live'?rLive():vue==='paris'?rParis():vue==='equipes'?rEquipes():vue==='joueurs'?rJoueurs():vue==='classement'?rClass():vue==='fiab'?rFiab():'';}
catch(e){h='<div class="status">Petit souci d’affichage ('+esc(e.message)+'). Touche Actualiser.</div>';if(window.console)console.error(e);}
var rk=vue+'|'+LG;if(c._rk===rk&&KEEPV.indexOf(vue)>=0)keepY(c,function(){c.innerHTML=h;});else c.innerHTML=h;c._rk=rk;navSync();}
/* liste redessinee toute seule (donnees rafraichies) : la carte qu'on est en train de lire reste a la meme place a l'ecran */
var KEEPV=['accueil','tips','matchs','avenir','live','classement','fiab'];
function keepY(c,fn){var a=null;if(c&&(window.pageYOffset||0)>0){var L=c.querySelectorAll('.card');for(var i=0;i<L.length;i++){var r=L[i].getBoundingClientRect();if(r.bottom>80){a={i:i,t:r.top,n:L.length};break;}}}fn();if(!a)return;var M=c.querySelectorAll('.card');if(M.length!==a.n||!M[a.i])return;var d=M[a.i].getBoundingClientRect().top-a.t;if(Math.abs(d)>=1)window.scrollBy(0,d);}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('#refresh');if(!b)return;b.classList.add('on');setTimeout(function(){b.classList.remove('on');},800);
ACCT=0;ACCLT={};DT[LG]=0;AVT[LG]=0;MC={};TEAMC={};PLC={};FIAB={};FJ={};PROT=0;if(vue==='tips')loadPro(true);if(vue==='accueil')accLoad();else if(vue==='matchs'||vue==='classement')loadData(LG,D[LG]&&D[LG].d,true);pullLive();render();});
document.addEventListener('visibilitychange',function(){if(!document.hidden){pullLive();if(vue==='accueil'&&accAge()>60000)accLoad();if(vue==='matchs'&&Date.now()-(DT[LG]||0)>60000)loadData(LG,D[LG]&&D[LG].d,true);if(vue==='tips'&&Date.now()-PROT>60000)loadPro(true);}});
window.addEventListener('online',function(){pullLive();});
if(S.hk){var sw=document.getElementById('sportsw');if(sw){sw.setAttribute('href',S.hk);sw.classList.remove('hide');}}
setLeague(LG,true);render();pullLive();loadMe();syncBan();
if(!(ACC.m||[]).length)setTimeout(loadAcc,1500);   /* serveur qui se reveille : l'accueil arrive une seconde plus tard */
setInterval(function(){if(document.hidden)return;if(vue==='accueil'&&accAge()>180000)accLoad();if(vue==='matchs'&&Date.now()-(DT[LG]||0)>180000)loadData(LG,D[LG]&&D[LG].d,true);if(vue==='tips'&&Date.now()-PROT>180000)loadPro(true);syncBan();},60000);
'''

import json as _json, hashlib as _hl
def donnees(obj):
    """Les donnees du jour, glissees dans la page sans pouvoir casser le HTML."""
    t=_json.dumps(obj,ensure_ascii=True).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    return '<script id="d0" type="application/json">'+t+'</script>'
def version(txt): return _hl.sha1(txt.encode("utf-8")).hexdigest()[:10]
try:
    import carnet as _ca          # le carnet des vrais paris (carnet.py) : un seul pour le hockey et le foot
    CSS=CSS+_ca.CSS; JS=_ca.JS+JS
except ImportError: pass
try:
    import alertes as _al         # mes joueurs et les alertes sur le telephone (alertes.py)
    CSS=CSS+_al.CSS; JS=_al.JS+JS; HTML=HTML.replace("</title>","</title>"+_al.TETE,1)
except ImportError: pass
try:
    import pepites as _pe         # les pepites qui passent (pepites.py) : lien du menu et petite carte
    CSS=CSS+_pe.CSS; JS=_pe.JS+JS
except ImportError: pass
try:
    import demandes as _dm        # « Demande a l'admin » (demandes.py) : lien du menu et pastille
    CSS=CSS+_dm.CSS; JS=_dm.JS+JS
except ImportError: pass
try:
    import mentions as _ml        # bas de page legal (mentions.py) : un seul pour le hockey et le foot
    CSS=CSS+_ml.CSS; HTML=_ml.avec_pied(HTML,foot=True)
except ImportError: pass
VCSS=version(CSS); VJS=version(JS)
def page(obj,inline=False):
    """Page complete. Le style et le script sont des fichiers a part (mis en cache par le telephone)."""
    if inline:
        return HTML.replace("__CSS__","<style>"+CSS+"</style>").replace("__JS__","<script>"+JS+"</script>").replace("__DATA__",donnees(obj))
    return HTML.replace("__CSS__",'<link rel="stylesheet" href="app.css?v='+VCSS+'">').replace("__JS__",'<script src="app.js?v='+VJS+'"></script>').replace("__DATA__",donnees(obj))
