# -*- coding: utf-8 -*-
# ================== LA PAGE DU SITE FOOT ==================
# Structure de la page et donnees. Les pages elles-memes sont dans vues.py (commun) et foot_vues.py (ce qui change au foot).
from design import CSS

HTML = r'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#a9d793"><meta name="color-scheme" content="light"><meta name="referrer" content="strict-origin-when-cross-origin"><title>Foot Analyzer by xLeo62</title>
__CSS__</head><body class="notabs fb"><div class="leg" hidden id="leg"><dl>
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
<div class="wrap">
<div class="topbar" id="topbar"><div id="tl"></div><button class="mic" id="sxo" aria-label="Rechercher un joueur ou une équipe"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg></button><button class="accb" id="accb" aria-label="Mon compte" title="Connexion"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 5-6 8-6s7 1 8 6"/></svg></button></div>
<div id="net" role="status" hidden>Le site se réveille ou ta connexion est coupée. Nouvel essai tout seul…</div>
<div id="content"></div>
<div class="foot">Tout est une estimation, jamais une certitude.</div>
</div>
<nav class="bnav" id="bnav" aria-label="Pages"><button data-bn="matchs"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M12 4v16"/><circle cx="12" cy="12" r="3"/></svg><span>Matchs</span></button><button data-bn="tips"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg><span>Pronos</span></button><button data-bn="bilan"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20V11M10 20V4M16 20v-6M22 20H2"/></svg><span>Bilan</span></button><button data-bn="plus"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><span>Plus</span></button></nav><div id="feu"></div><div class="msx" id="sx" role="dialog" aria-modal="true" aria-label="Recherche" hidden><div class="msx-t"><button class="mic" data-ov="1" aria-label="Fermer la recherche"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m15 5-7 7 7 7"/></svg></button><div class="search"><input id="q" placeholder="Joueur ou équipe" autocomplete="off" enterkeyhint="search" aria-label="Rechercher"></div></div><div class="sx-dd on" id="sxdd"></div></div>
__DATA__
__JS__
</body></html>'''

JS = r'''var S=JSON.parse(document.getElementById('d0').textContent);
var LGS=S.lgs||[],LGN={};LGS.forEach(function(l){LGN[l.id]=l;});(S.fonds||[]).forEach(function(l){LGN[l.id]={id:l.id,nom:l.nom,court:l.court,fd:1};});
var LG=(function(){try{var v=localStorage.getItem('ftlg');if(LGN[v])return v;}catch(e){}return S.def||'l1';})();
var vue='matchs',ACC=S.acc||{m:[],eq:{}},ACCT=Date.now(),D={},DT={},AV={},AVT={},LV=null,LVT=0,FIAB={},FJ={},FJT='b',TEAMC={},PLC={},MC={},PIDX=null,PEQ=null,LIGUES=LGN;
var EQ={},selTeam=null,selPl=null,openBox={};
function eqAdd(m){if(!m)return;for(var k in m){if(!m.hasOwnProperty(k))continue;var o=EQ[k]||{},n=m[k]||{};for(var j in n){if(n[j]!=null&&n[j]!=='')o[j]=n[j];}EQ[k]=o;}}
eqAdd(ACC.eq);
function cjAdd(m){S.cj=S.cj||{};for(var k in m||{}){var o=m[k],e={};if(!o)continue;S.cj[k]=o;if(o.ei)e[o.eq]=o.ei;if(o.oi)e[o.opp]=o.oi;eqAdd(e);}}
cjAdd(S.cj);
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
function lgFd(lg){return !!(LGN[lg]||{}).fd;}
function ctag(lg,ph){return lg?'<span class="ctag c-'+esc(lgFd(lg)?'fd':lg)+'">'+esc(lgCourt(lg))+(ph?' &middot; '+esc(ph):'')+'</span>':'';}
function T_(t){return EQ[t]||{};}
function tn(t){var e=T_(t);return e.court||e.nom||e.ab||t;}
function tnom(t){var e=T_(t);return e.nom||e.court||e.ab||t;}
function tab(t){var e=T_(t);return e.ab||String(e.court||t).slice(0,3).toUpperCase();}
function logo(t,cls){var e=T_(t);return e.logo?'<img class="'+(cls||'slogo')+'" src="'+esc(vig(e.logo))+'" data-ab="'+esc(tab(t))+'" alt="" loading="lazy">':'<i class="nl '+(cls||'slogo')+'">'+esc(tab(t))+'</i>';}
/* la couleur du club (donnee par ESPN) */
function coul(t){var c=T_(t).coul;return c?'#'+c:'#2b2a55';}
function shortN(n){n=String(n||'');var p=n.split(' ');return p.length>1&&n.length>15?p[0].charAt(0)+'. '+p.slice(1).join(' '):n;}
var POS={G:'Gardien',D:'Défenseur',M:'Milieu',F:'Attaquant'};
var ENJ={debut:'début de saison',fini:'saison finie',titre:'course au titre',condamne:'quasi condamné',maintien:'lutte pour le maintien',europe:'course à l’Europe',ventre:'ventre mou',normal:'milieu de tableau',top8:'course au top 8',barrage:'vers les barrages',danger:'menacé d’élimination',elimine:'éliminé',ko:'phase finale'};
function rkTxt(r){return r?(r===1?'1er':r+'e'):'';}
function f5(s){if(!s)return '';return '<span class="f5">'+String(s).split('').map(function(c){return '<i class="'+c+'">'+c+'</i>';}).join('')+'</span>';}
/* une image qui ne charge pas (logo, photo) : on met les initiales a la place */
function imgKo(t){if(t.getAttribute('data-ko'))return;t.setAttribute('data-ko','1');var ab=t.getAttribute('data-ab');
if(ab!=null&&t.parentNode){var i=document.createElement('i');i.className='nl '+(t.className||'');i.textContent=ab;t.parentNode.replaceChild(i,t);}else t.style.visibility='hidden';}
document.addEventListener('error',function(e){var t=e.target;if(t&&t.tagName==='IMG'&&!t.hasAttribute('data-ph'))imgKo(t);},true);
/* ---------- reseau ---------- */
var netFail=0;
function jget(u,ms){var ctl=window.AbortController?new AbortController():null,tm=setTimeout(function(){if(ctl)ctl.abort();},ms||20000);
return fetch(u,{credentials:'same-origin',cache:'no-store',signal:ctl?ctl.signal:undefined}).then(function(r){clearTimeout(tm);if(!r.ok)throw new Error('HTTP '+r.status);netFail=0;return r.json();}).catch(function(e){clearTimeout(tm);netFail++;throw e;});}
function api(p,b){return fetch(p,{method:b?'POST':'GET',credentials:'same-origin',cache:'no-store',headers:b?{'Content-Type':'application/json'}:{},body:b?JSON.stringify(b):undefined}).then(function(r){return r.json().catch(function(){return {ok:false,err:'Réponse illisible.'};});});}
/* ---------- chargements ---------- */
var ldg={};
/* le serveur a repondu tout de suite avec ce qu'il avait : les nouvelles donnees sont pretes dans quelques secondes */
var BTT={};
function bientot(k,f){var b=BTT[k]=BTT[k]||{n:0,t:0};if(Date.now()-b.t>60000)b.n=0;if(b.n>=3)return;b.n++;b.t=Date.now();setTimeout(f,3500*b.n);}
var LDQ={};
function loadData(lg,d,force){var k=lg+'|'+(d||'');if(ldg[k])return;if(!force&&D[lg]&&Date.now()-(DT[lg]||0)<90000)return;ldg[k]=1;
jget('data.json?lg='+lg+'&t='+Date.now(),30000).then(function(x){ldg[k]=0;if(!x||!x.ok)return;eqAdd(x.eq);phAdd(x.ph);D[lg]=x;DT[lg]=Date.now();prRe();if(x.vieux&&!d)bientot('d'+lg,function(){loadData(lg,'',true);});}).catch(function(){ldg[k]=0;DT[lg]=Date.now()-90000;prRe();});}
/* les matchs et la carte du jour de toutes les competitions (le serveur se reveille : on redemande) */
function loadAcc(){if(ldg.acc)return;ldg.acc=1;ACCT=Date.now();jget('accueil.json?t='+Date.now(),30000).then(function(x){ldg.acc=0;if(!x||!x.ok)return;eqAdd(x.eq);phAdd(x.ph);cjAdd(x.cj);ACC=x;prRe();if(x.vieux)bientot('acc',loadAcc);}).catch(function(){ldg.acc=0;});}
function accSoon(){var v=!(S.cj||{})[LG];if(Date.now()-ACCT>(v&&accSoon.n<8?12000:900000)){accSoon.n++;loadAcc();}}accSoon.n=0;
function loadAv(lg){if(ldg['av'+lg])return;ldg['av'+lg]=1;jget('avenir.json?lg='+lg+'&t='+Date.now(),30000).then(function(x){ldg['av'+lg]=0;if(!x||!x.ok)return;eqAdd(x.eq);phAdd(x.ph);AV[lg]=x.days||[];AVT[lg]=Date.now();prRe();if(x.vieux)bientot('av'+lg,function(){loadAv(lg);});}).catch(function(){ldg['av'+lg]=0;AVT[lg]=Date.now()-240000;if(!AV[lg])AV[lg]=null;});}
function loadMatch(lg,id,cb,force){var k=lg+'|'+id,c=MC[k];if(!force&&c&&Date.now()-c.t<60000){cb(c.m);return;}
jget('match.json?lg='+lg+'&id='+id+'&t='+Date.now(),30000).then(function(x){if(x&&x.ok&&x.m){eqAdd(x.m.eq);phAdd(x.ph);MC[k]={t:Date.now(),m:x.m};cb(x.m);}else cb(null);}).catch(function(){cb(null);});}
function loadPidx(cb){if(PIDX){if(cb)cb();return;}if(ldg.pidx){return;}ldg.pidx=1;jget('players.json?t='+Date.now(),40000).then(function(x){ldg.pidx=0;if(!x||!x.ok)return;PIDX=x.p||[];PEQ=x.eq||{};for(var l in PEQ)eqAdd(PEQ[l]);if(cb)cb();sxRefresh();if(vue==='joueurs')render();}).catch(function(){ldg.pidx=0;});}
function findCard(lg,id){var r=null;id=String(id);var sc=function(L){(L||[]).forEach(function(c){if(!r&&String(c.id)===id)r=c;});};
if(D[lg])sc(D[lg].m);(AV[lg]||[]).forEach(function(d){sc(d.m);});for(var k in DJ[lg]||{})sc(DJ[lg][k].m);sc(ACC.m);if(LV)sc(LV.m);return r;}
/* proba en direct : il reste (95 - minute) minutes, avec les buts attendus d'avant match */
function liveP(c){if(!c.x||c.st!=='in')return null;var mn=parseInt(String(c.clk||'0'),10)||0,rem=Math.max(0,95-mn)/95,lh=c.x[0]*rem,la=c.x[1]*rem;
function po(k,l){if(l<=0)return k===0?1:0;var f=1;for(var i=2;i<=k;i++)f*=i;return Math.pow(l,k)*Math.exp(-l)/f;}
var a=0,n=0,b=0;for(var i=0;i<=8;i++)for(var j=0;j<=8;j++){var p=po(i,lh)*po(j,la),x=(c.bh||0)+i,y=(c.ba||0)+j;if(x>y)a+=p;else if(x===y)n+=p;else b+=p;}var s=a+n+b||1;
var r=[Math.round(100*a/s),Math.round(100*n/s)];r.push(100-r[0]-r[1]);return r;}
/* ---------- boites qui s'ouvrent (joueurs, compos, risques) ---------- */
function boxIn(key){var p=key.split('|'),k=p[0],lg=p[1],id=p[2],c=findCard(lg,id)||{id:id,lg:lg},M=MC[lg+'|'+id];
if(k==='rq')return rqHtml(c,M&&M.m);
if(!M){loadMatch(lg,id,function(){boxPaint(key);});return '<div class="small">Chargement&hellip;</div>';}
return cmpIn(M.m);}
function boxPaint(key){var el=document.querySelector('[data-boxp="'+key+'"]');if(el&&el.style.display!=='none')el.innerHTML=boxIn(key);}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;var b=t.closest('[data-box]');if(!b)return;var key=b.getAttribute('data-box'),el=document.querySelector('[data-boxp="'+key+'"]');if(!el)return;
var op=el.style.display==='none';el.style.display=op?'block':'none';if(op){openBox[key]=1;el.innerHTML=boxIn(key);}else delete openBox[key];
var bb=b.querySelector('b');if(bb)bb.innerHTML=bb.innerHTML.replace(/^(▾|▸)/,op?'▾':'▸');});
function ppN(n){n=String(n||'');var p=n.split(' ');return p.length>1?p.slice(1).join(' '):n;}
function pitch(X,s){if(!X||!X.xi||!X.xi.length)return '<div class="small">Composition indisponible.</div>';phDem(X.xi.map(function(p){return p[0];}));var L={G:[],D:[],M:[],F:[]};X.xi.forEach(function(p){(L[p[2]]||L.M).push(p);});
var lines=s==='a'?['F','M','D','G']:['G','D','M','F'];return '<div class="pitch '+s+'">'+lines.map(function(k){var l=L[k],m=Math.ceil(l.length/2);return (l.length>5?[l.slice(0,m),l.slice(m)]:[l]).map(function(z){return z.length?'<div class="ln">'+z.map(function(p){var n=ppN(p[1]).split(/([ -])/).map(function(w){return w.length>6?w.slice(0,w.length>>1)+'\u00AD'+w.slice(w.length>>1):w;}).join('');return '<span class="pp" data-pid="'+esc(p[0])+'"><i'+(PHO[p[0]]?' class="ph"><img'+(xPf(PHO[p[0]])?' class="pf"':'')+' src="'+esc(PHO[p[0]])+'" alt="" loading="lazy">':'>'+esc(p[3]||shortN(p[1]).charAt(0)))+'</i><u>'+esc(n)+'</u></span>';}).join('')+'</div>':'';}).join('');}).join('')+'</div>';}
function cmpIn(M){var h='';[['h',M.ch,M.absh],['a',M.ca,M.absa]].forEach(function(x){var t=M[x[0]],X=x[1];
h+='<div class="cmp-eq"><div class="cmp-h">'+logo(t,'')+'<b>'+esc(tnom(t))+'</b><span class="cmp-st2 '+(X&&X.off?'ok':'pr')+'">'+(X&&X.off?'officielle':'probable')+(X&&X.f?' &middot; '+esc(X.f):'')+'</span></div>'+pitch(X,x[0]);
var A=x[2]||[];h+='<div class="cmp-gt">Absents ou incertains <i>'+A.length+'</i></div>'+(A.length?'<div class="absl">'+A.map(function(a){return '<div class="ab1" data-pid="'+esc(a.id)+'"><b>'+esc(a.nom)+'</b> <span class="tm">'+esc(POS[a.pos]||'')+' &middot; '+a.g+' but'+(a.g>1?'s':'')+', '+a.a+' passe'+(a.a>1?'s':'')+'</span><small>'+esc(a.r)+'</small></div>';}).join('')+'</div>':'<div class="small" style="margin-top:2px">Aucun joueur important en moins.</div>')+'</div>';});
var neu=0,ncn=0,f=function(s,L){return '<div class="fo"><b>'+esc(tn(M[s]))+'</b> '+(L||[]).map(function(x){if(lgEu(x.lg)){neu++;if(lgCn(x.lg))ncn++;}return '<i class="fr '+x.r+(lgCn(x.lg)?' cn':(lgEu(x.lg)?' eu':''))+'" title="'+esc(fdate(x.d)+' '+lgCourt(x.lg)+(x.ph?' ('+x.ph+')':'')+' : '+(x.dom?'vs ':'à ')+tn(x.o)+' '+x.s+(x.tab?' (tirs au but '+x.tab[0]+'-'+x.tab[1]+')':''))+'">'+x.r+'</i>';}).join('')+'</div>';};
h+='<div class="cmp-gt">Forme (5 derniers matchs, toutes compétitions)</div>'+f('h',M.f5h)+f('a',M.f5a)+(neu?'<div class="small" style="margin-top:0">Case entourée = match de '+(ncn===neu?'Coupe de France':(ncn?'coupe (Coupe d’Europe ou Coupe de France)':'Coupe d’Europe'))+'.</div>':'');
if(M.h2h&&M.h2h.length)h+='<div class="cmp-gt">Déjà joué cette saison</div>'+M.h2h.map(function(x){return '<div class="small" style="margin:2px 0">'+esc(fdate(x.d))+' '+ctag(x.lg)+' : '+esc(tn(x.h))+' <b>'+x.bh+'-'+x.ba+'</b> '+esc(tn(x.a))+'</div>';}).join('');
var r=function(s,v,c,eu){return v==null?'':'<div class="small" style="margin:2px 0"><b>'+esc(tn(M[s]))+'</b> : '+(v<3.6?'<span class="warn">':'')+fjN(v)+' jours de repos'+(v<3.6?'</span>':'')+(c?' (dernier match : '+esc(c)+')':'')+(eu?' &middot; Coupe d’Europe en semaine':'')+'</div>';};
h+='<div class="cmp-gt">Repos</div>'+r('h',M.rh,M.lch,M.euh)+r('a',M.ra,M.lca,M.eua);
return h+'<div class="small">La composition probable vient des derniers matchs (titulaires réguliers, temps de jeu). L’officielle remplace la probable environ 1 h avant le coup d’envoi.</div>';}
var lvTimer=null,FLT={};
function fSc(){var o={};((LV&&LV.m)||[]).forEach(function(c){o[c.id]=c;});return o;}
function pullLive(){jget('live.json?v='+encodeURIComponent((LV&&LV.v)||'')+'&t='+Date.now(),15000).then(function(x){if(!x||!x.ok){planLive();return;}if(x.same&&LV){LVT=Date.now();vBas();vPanne();planLive();return;}eqAdd(x.eq);phAdd(x.ph);var a=LV?fSc():null;LV=x;LVT=Date.now();
var ch={};if(a)LV.m.forEach(function(c){var p=a[c.id];if(!p||(p.st===c.st&&p.bh===c.bh&&p.ba===c.ba))return;ch[c.lg]=1;if(c.st==='in'&&p.st==='in'&&(c.bh>p.bh||c.ba>p.ba)){FLASH[c.id]=c.bh>p.bh?'e':'z';clearTimeout(FLT[c.id]);FLT[c.id]=setTimeout(function(){delete FLASH[c.id];prRe();},12000);}});
for(var l in ch){if(D[l])loadData(l,'',true);for(var k in MC)if(k.indexOf(l+'|')===0)MC[k].t=0;}
if(vue==='matchs'||vue==='match')prRe();vBas();vPanne();planLive();}).catch(function(){vPanne();planLive();});}
function planLive(){clearTimeout(lvTimer);var en=LV&&(LV.m||[]).some(function(c){return c.st==='in';}),bientot=LV&&(LV.m||[]).some(function(c){return c.st==='pre';});lvTimer=setTimeout(pullLive,document.hidden?300000:(en?2000:(bientot?60000:180000)));}
document.addEventListener('visibilitychange',function(){if(!document.hidden&&Date.now()-(LVT||0)>5000){clearTimeout(lvTimer);pullLive();}});
/* la photo de Wikipedia en plus grand (500 de large) ; si elle n'existe pas, celle deja connue */
function cjGr(L){var R=[];(L||[]).forEach(function(u){var g=String(u).replace(/\/\d+px-(?=[^\/]+$)/,'/500px-');if(g!==u)R.push(g);R.push(u);});return R;}
/* une seule reserve pour tout le foot : les 5 championnats et les 3 coupes d'Europe ensemble */
var PRO=null,PROT=0,PROUT=null,PROLD=0;
var PRML={b:'Buteur',d:'Buteur ou passeur',a:'Passeur décisif','2':'Doublé',e:'Buteur et passeur',p:'2 passes décisives ou +',db:'Double chance buteur',v:'Victoire (90 min)',dc:'Victoire ou nul (90 min)'},PRTIT={d:1,a:1,e:1,p:1};
var PRVL={db:'double chance buteur',v:'victoire d&#39;une équipe',dc:'victoire ou nul',d:'buteur ou passeur'};
function loadPro(force){if(PROLD)return;if(!force&&PRO&&Date.now()-PROT<120000)return;PROLD=1;
jget('pronos.json?t='+Date.now(),30000).then(function(d){PROLD=0;PROT=Date.now();PRO=d||{ok:false};if(PRO.vieux)bientot('pro',function(){loadPro(true);});if(PRO.eq)eqAdd(PRO.eq);phAdd(PRO.ph);prRe();
clearTimeout(PROUT);var w=PRO.charge?30000:(PRO.ub&&PRO.ub.att&&!PRO.fige?15000:0);if(w)PROUT=setTimeout(function(){if(!document.hidden)loadPro(true);},w);})
.catch(function(){PROLD=0;PROT=Date.now()-90000;if(!PRO)PRO={ok:false};prRe();});}
function prSoir(P){var j=P&&P.night,t=today();if(!j||j===t)return 'aujourd’hui';if(j===dplus(t,1))return 'demain';return 'ce jour-là';}
function prC(c){return (+c||0).toFixed(2).replace('.',',');}
function prCt(x){return x&&x.ub?'cote Unibet':'cote estimée';}
function prE(v){v=+v||0;return (Math.abs(v)>=100?v.toFixed(0):v.toFixed(2)).replace('.',',');}
function prP(v){v=+v||0;return (v>=10?String(Math.round(v)):v.toFixed(1).replace('.',','));}
/* le match du joueur : competition, son equipe soulignee (domicile a gauche), heure de Paris */
function prMatch(x){var a=esc(tn(x.eq)),b=esc(tn(x.opp));return ctag(x.cp,x.ph)+' '+(x.dom?'<u>'+a+'</u> – '+b:b+' – <u>'+a+'</u>')+' &middot; '+esc(x.h||'');}
function prRes(r,lab){return r==='g'?'<span class="pr-r g">&#10003; '+(lab?'Gagné':'Passé')+'</span>':(r==='p'?'<span class="pr-r p">&#10007; '+(lab?'Perdu':'Raté')+'</span>':(r==='r'?'<span class="pr-r v">&#8634; Remboursé</span>':''));}
/* variantes : la double chance buteur montre les 2 joueurs (chacun cliquable), le resultat montre l'equipe */
function prVar(x){return x&&(x.k==='db'||x.k==='v'||x.k==='dc');}
function prWho(x){if(x.k==='db'&&x.p2&&x.nn)return '<span class="pr-dbn" style="font-size:15px;line-height:1.4">'+x.p2.map(function(p,i){return '<b class="pl" data-pid="'+esc(p)+'" data-plg="'+esc(x.cp)+'">'+esc(x.nn[i]||'?')+'</b>'+(x.pp?'&nbsp;<small style="opacity:.8">'+prP(x.pp[i])+'&nbsp;%</small>':'');}).join(' <i style="font-style:normal;opacity:.7">ou</i> ')+'</span>';
if(x.k==='v'||x.k==='dc'){var t=esc(tn(x.eq)||x.n);return '<b>'+(x.k==='v'?t+' gagne':t+' gagne ou nul')+'</b>';}
return '<b class="pl" data-pid="'+esc(x.pid)+'" data-plg="'+esc(x.cp)+'">'+esc(x.n)+'</b>';}
function prNv(x){if(x.k!=='v'||x.nv==null)return '';var c=['var(--ok)','var(--gold)','var(--bad)'][x.nv]||'#999';return '<span class="pr-rrb" style="background:rgba(127,127,127,.12);color:'+c+'">risque '+(['faible','moyen','élevé'][x.nv]||'?')+'</span>';}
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
document.addEventListener('toggle',function(e){var d=e.target;if(d&&d.getAttribute&&d.getAttribute('data-pli'))PRO_D[d.getAttribute('data-pli')]=d.open?1:0;},true);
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
h+=tkBil(B);
h+='</div>';
if((B.der||[]).length){h+='<div class="pr-der">'+B.der.map(function(n){var p=String(n.d||'').split('-');return '<div class="pr-dr"><span>'+(p.length===3?p[2]+'/'+p[1]:esc(n.d))+'</span><b>'+n.g+'/'+n.n+' passés</b>'+(n.tk?prTkDc(n.tk):'')+'</div>';}).join('')+'</div>';}
return h+'<div class="small">Gains <b>fictifs</b>, calculés avec les cotes affichées au moment du prono : ton vrai résultat dépend des cotes que tu as prises. '+B.nuits+' journée'+(B.nuits>1?'s':'')+' suivie'+(B.nuits>1?'s':'')+'.</div></div>';}
/* ===================== RISQUES : % realiste, niveau de risque, raisons ===================== */
var RQN=['faible','modéré','élevé'];
var RQL={fdom:'Favori à domicile',ecart:'Gros écart au classement en faveur du favori',inv:'Favori moins bien classé que son adversaire',proche:'Équipes proches au classement',ffat:'Favori fatigué (a joué il y a moins de 4 jours)',ofat:'Adversaire fatigué (a joué il y a moins de 4 jours)',feur:'Le favori a joué la Coupe d’Europe en semaine',oeur:'L’adversaire a joué la Coupe d’Europe en semaine',ffo:'Favori en forme (5 derniers matchs)',fmal:'Favori en difficulté (5 derniers matchs)',ofo:'Adversaire en forme (5 derniers matchs)',omal:'Adversaire en difficulté (5 derniers matchs)',ftitre:'Le favori joue le titre',fmaint:'Le favori joue le maintien',omaint:'L’adversaire joue le maintien',oeuro:'L’adversaire se bat pour l’Europe',fventre:'Le favori n’a plus grand-chose à jouer',oventre:'L’adversaire n’a plus rien à jouer',debut:'Début de saison : classement encore peu parlant',fatt:'Le favori a une des meilleures attaques',odef:'L’adversaire a une des meilleures défenses',operm:'L’adversaire a une des défenses les plus perméables',ouvert:'Match ouvert : beaucoup de buts attendus',ferme:'Match fermé : peu de buts attendus',fabs:'Le favori a des absents importants',nuls:'Deux équipes qui font souvent match nul'};
var RJL={dom:'À domicile',tit:'Titulaire probable',inc:'Temps de jeu incertain',D:'Défenseur',M:'Milieu',perm:'Défense adverse perméable',solide:'Défense adverse solide',ouvert:'Beaucoup de buts attendus pour son équipe',ferme:'Peu de buts attendus pour son équipe',advfat:'Adversaire fatigué',fat:'Son équipe est fatiguée',fav:'Son équipe est favorite',outs:'Son équipe est outsider',attfort:'Une des meilleures attaques',attfaible:'Une des attaques les plus faibles',advmieux:'Adversaire bien mieux classé',advmoins:'Adversaire bien moins bien classé',forme:'Son équipe est en forme',mal:'Son équipe est en difficulté',advmal:'Adversaire en difficulté',advmaint:'L’adversaire joue le maintien',advventre:'L’adversaire n’a plus rien à jouer',eur:'Son équipe a joué la Coupe d’Europe'};
function rqPt(v){var r=Math.round(v*10)/10;return (r>0?'+':(r<0?'−':''))+fjN(Math.abs(r))+' pt'+(Math.abs(r)>=2?'s':'');}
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
function loadFiab(lg){if(fbEnCours[lg])return;fbEnCours[lg]=1;jget('fiabilite.json?lg='+lg+'&t='+Date.now(),25000).then(function(d){fbEnCours[lg]=0;if(d&&d.ok){FIAB[lg]=d.f||{n:0};prRe();}}).catch(function(){fbEnCours[lg]=0;});}
function fjVerd(d){if(!d||!d.n)return '<span class="fj-vd pe">aucun cas pour l’instant</span>';if(d.v==='peu')return '<span class="fj-vd pe">encore trop peu de cas ('+d.n+')</span>';if(d.v==='ok')return '<span class="fj-vd ok">&#10003; fiable</span>';
return d.v==='plus'?'<span class="fj-vd up">&#9650; arrive plus souvent que prévu</span>':'<span class="fj-vd dn">&#9660; arrive moins souvent que prévu</span>';}
function fjBar(d){var m=Math.max(d.att||0,d.reel||0,1),s=100/Math.max(m*1.15,10);return '<div class="fj-bars"><div><i>annoncé</i><span class="fj-b a" style="width:'+Math.min(100,(d.att||0)*s)+'%"></span><b>'+fjN(d.att)+'%</b></div><div><i>en vrai</i><span class="fj-b r" style="width:'+Math.min(100,(d.reel||0)*s)+'%"></span><b>'+fjN(d.reel)+'%</b></div></div>';}
function rqFac(d){var e=d.eff||0,c=d.sig==='plus'?'up':(d.sig==='moins'?'dn':(e>=0.3?'up':(e<=-0.3?'dn':''))),w=Math.min(100,50+e*6);
return '<div class="fj-f '+c+'"><div class="fj-fl">'+(RQL[d.k]||esc(d.k))+(d.sig?' <em>sûr</em>':'')+'</div><div class="fj-fb"><span style="width:'+Math.max(2,w)+'%"></span><i></i></div><div class="fj-fv"><b>'+rqPt(e)+'</b><small>'+(d.n?'favori gagnant '+fjN(d.reel)+'% (attendu '+fjN(d.exp)+'%) &middot; '+d.n+' matchs':'pas encore vu : estimation de départ')+'</small></div></div>';}
function rqFacJ(d){var r=d.lift||1,c=d.sig==='plus'?'up':(d.sig==='moins'?'dn':(r>=1.04?'up':(r<=0.96?'dn':''))),w=Math.min(100,r*50);
return '<div class="fj-f '+c+'"><div class="fj-fl">'+(RJL[d.k]||esc(d.k))+(d.sig?' <em>sûr</em>':'')+'</div><div class="fj-fb"><span style="width:'+w+'%"></span><i></i></div><div class="fj-fv"><b>&times;'+fjN(r.toFixed(2))+'</b><small>'+(d.n?'arrivé '+fjN(d.reel)+'% (attendu '+fjN(d.exp)+'%) &middot; '+d.n+' cas':'pas encore vu')+'</small></div></div>';}
function rqSplit(L,fn){var net=L.filter(function(d){return d.n&&(d.sig||Math.abs((d.eff!=null?d.eff/10:(d.lift||1)-1))>=0.04);}),aut=L.filter(function(d){return net.indexOf(d)<0;});
return (net.length?net.map(fn).join(''):'<div class="small"><b>Aucune situation ne se détache pour l’instant.</b></div>')+(aut.length?'<details class="fj-more"><summary>'+aut.length+' autres situations sans effet net</summary>'+aut.map(fn).join('')+'</details>':'');}
function calib(t,d,lab){if(!d||!d.n)return '';var h='<div class="fi-l">'+t+'</div><div class="small">Annoncé en moyenne <b>'+fjN(d.att)+' %</b>, arrivé <b>'+fjN(d.reel)+' %</b> du temps ('+d.n+' matchs). '+fjMaj(fjVerd(d))+'</div>';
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
return fiPli(h,'m');}
function fiabHtml(){var F=FIAB[LG];if(F===undefined)loadFiab(LG);return '<div class="card fiab">'+(F!==undefined?fiabTxt(F):'<div class="fi-t">Fiabilité du pronostic</div><div class="small">calcul en cours&hellip;</div>')+'</div>';}
/* ===================== FIABILITE DES % JOUEURS ===================== */
var fjEnCours={};
function loadFj(lg){if(fjEnCours[lg])return;fjEnCours[lg]=1;jget('fiabj.json?lg='+lg+'&t='+Date.now(),30000).then(function(d){fjEnCours[lg]=0;if(d&&d.ok){if(d.pv)FPV=d.pv;FJ[lg]={t:Date.now(),f:d.f||{n:0}};prRe();}}).catch(function(){fjEnCours[lg]=0;});}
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
if(T.pep){var P=T.pep;h+='<div class="fi-l">'+GEM+'Les pépites des cartes</div>';
if(!P.n)h+='<div class="small">Les pépites (le petit % avec une vraie occasion, 4e choix sur les cartes) sont suivies match après match.</div>';
else{h+='<div class="small"><b>'+P.n+'</b> pépite'+(P.n>1?'s':'')+' suivie'+(P.n>1?'s':'')+' : annoncées en moyenne à <b>'+fjN(P.att)+' %</b>, passées dans <b>'+fjN(P.reel)+' %</b> des cas. '+fjMaj(fjVerd(P))+'</div>';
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
return fiPli(h,'j');}
function fjHtml(){if(!FJ[LG]||Date.now()-FJ[LG].t>600000)loadFj(LG);return '<div class="card fiab fj">'+(FJ[LG]?fjTxt(FJ[LG].f):'<div class="fi-t">Fiabilité des % joueurs</div><div class="small">calcul en cours&hellip;</div>')+'</div>';}
var FPV=null,FPQ={b:['Buteur','buteurs','a marqué'],a:['Passeur','passeurs','a fait la passe'],d:['Décisif','joueurs décisifs','a marqué ou fait la passe']};
function fpvHtml(){var V=FPV;if(!V||!V.t)return '';var v=(V.t.v||{}).top;
return '<div class="card fiab fpv"><div class="fi-t">&#9989; La preuve : '+V.n+' matchs rejoués</div><div class="small">Le site a étudié <b>3 500 matchs</b> des 2 saisons d’avant (chaque tir, chaque passe). Puis il a <b>rejoué '+V.n+' matchs de cette saison sans connaître les résultats</b>. Voici ce qu’il annonçait pour ses plus gros %, et ce qui est vraiment arrivé.</div><table class="fpv-t"><tr><th></th><th>annoncé</th><th>arrivé</th></tr>'+
['b','a','d'].map(function(k){var h=(V.t[k]||{}).haut;return h?'<tr class="s"><td colspan="3">'+FPQ[k][0]+'</td></tr><tr><td>Ancien calcul</td><td>'+fjN(h[0])+' %</td><td>'+fjN(h[1])+' %</td></tr><tr class="nv"><td>Nouveau calcul</td><td>'+fjN(h[2])+' %</td><td><b>'+fjN(h[3])+' %</b></td></tr>':'';}).join('')+
(v?'<tr class="s"><td colspan="3">Le favori gagne le match</td></tr><tr><td>Ancien calcul</td><td>'+fjN(v[0])+' %</td><td>'+fjN(v[1])+' %</td></tr><tr class="nv"><td>Nouveau calcul</td><td>'+fjN(v[2])+' %</td><td><b>'+fjN(v[3])+' %</b></td></tr>':'')+
'</table><div class="small">Plus les deux colonnes se ressemblent, plus le % est honnête. L’ancien calcul était beaucoup trop optimiste sur les passeurs.</div></div>';}
function rFiab(){return '<h1>Les % sont-ils justes ?</h1><p class="x-sub">'+esc(fNom(LG))+'. Le site garde chaque prono avant le match, puis vérifie ce qui s’est vraiment passé.</p>'+fiabHtml()+fpvHtml()+fjHtml()+vPli('rq','Risques des prochains matchs','Pourquoi un favori peut tomber',rqList);}
/* ===================== CLASSEMENT ===================== */
var ZC={ldc:'Ligue des champions',ldcq:'Ligue des champions (qualif.)',lde:'Ligue Europa',conf:'Ligue Conférence',bar:'Barrage',rel:'Relégation',q8:'Qualifié pour les 8es',kob:'Barrages (16es)',elim:'Éliminé'};
function rTableau(C){var T=C.tours||[];if(!T.length)return '<h1>Tableau</h1><p class="mvide">Pas encore de match de '+esc(lgNom(LG))+'.</p>';
var h='<h1>Tableau</h1><p class="x-sub">'+esc(lgNom(LG))+'. Un seul match par tour, tirs au but en cas d’égalité. En gras : le club qualifié.</p>';
T.forEach(function(t,i){var hd='<span>'+esc(t.lab)+'</span><small>'+(t.nf>=t.n?'terminé':(t.nf?t.nf+' / '+t.n+' joués':t.n+' matchs'))+'</small>',L='';
t.m.forEach(function(m){var fin=m.st==='post',en=m.st==='in',w=m.w;
L+='<button class="tab-m'+(en?' on':'')+'" data-goto="'+esc(LG)+'|matchs|m|'+esc(m.id)+'|'+esc(m.d||'')+'"><span class="tab-e'+(w===m.h?' w':(w?' l':''))+'">'+logo(m.h,'mini')+'<span>'+esc(tn(m.h))+'</span></span><span class="tab-s">'+
(fin||en?'<b>'+m.bh+' - '+m.ba+'</b>'+(m.tab?'<small>tab '+m.tab[0]+'-'+m.tab[1]+'</small>':(en?'<small class="live">en direct</small>':'')):'<small>'+esc(dlabel(m.d))+(m.hr?'<br>'+esc(m.hr):'')+'</small>')+
'</span><span class="tab-e r'+(w===m.a?' w':(w?' l':''))+'"><span>'+esc(tn(m.a))+'</span>'+logo(m.a,'mini')+'</span></button>';});
h+=i===0?'<div class="card tab-t"><div class="fi-t tab-h">'+hd+'</div>'+L+'</div>':'<details class="card tab-t"><summary class="fi-t tab-h">'+hd+'</summary>'+L+'</details>';});
return h;}
function rClass(){var X=D[LG];if(!X){loadData(LG);return '<h1>Classement</h1><p class="mvide">Chargement du classement…</p>';}var C=X.cl;if(C&&C.cn)return rTableau(C);if(!C||!C.rows||!C.rows.length)return '<h1>Classement</h1><p class="mvide">Classement indisponible pour le moment.</p>';
var h='<h1>Classement</h1><p class="x-sub">'+esc(fNom(LG))+(lgEu(LG)?', phase de ligue':'')+'. Touche une équipe pour voir sa fiche.</p><div class="tblw"><table class="stand"><tr><th>#</th><th class="t">Équipe</th><th>MJ</th><th>V</th><th>N</th><th>D</th><th>Diff</th><th>PTS</th><th class="fo5">Forme</th></tr>';
C.rows.forEach(function(r){var df=r.bp-r.bc;h+='<tr class="z-'+esc(r.z||'')+'" data-team="'+esc(r.t)+'"><td><span class="rkm">'+r.rk+'</span></td><td class="t">'+logo(r.t,'mini')+'<span>'+esc(tn(r.t))+'</span></td><td>'+r.mj+'</td><td>'+r.v+'</td><td>'+r.n+'</td><td>'+r.d+'</td><td>'+(df>0?'+':'')+df+'</td><td><b class="pts">'+r.pts+'</b></td><td class="fo5">'+f5(r.f5)+'</td></tr>';});
h+='</table></div><div class="zleg">';var vu={};C.rows.forEach(function(r){if(r.z&&!vu[r.z]){vu[r.z]=1;h+='<span class="z-'+esc(r.z)+'"><i></i>'+esc(r.zl||ZC[r.z]||r.z)+'</span>';}});
return h+'</div><div class="small">'+(C.src==='espn'?'Classement officiel (ESPN).':'Classement recalculé par le site à partir des résultats.')+(lgEu(LG)?' Phase de ligue : chaque club joue '+(LG==='uecl'?6:8)+' matchs contre des adversaires différents. Les 8 premiers vont directement en 8es de finale, du 9e au 24e en barrages (aller-retour), du 25e au 36e : éliminés.':' Les places européennes peuvent changer selon les vainqueurs de coupes.')+'</div>';}
/* ===================== EQUIPES ===================== */
function loadTeam(lg,t){var k=lg+'|'+t;jget('team.json?lg='+lg+'&id='+t+'&t='+Date.now(),30000).then(function(x){if(x&&x.ok&&x.t){eqAdd(x.t.eq);TEAMC[k]={t:Date.now(),d:x.t};}else TEAMC[k]={t:Date.now(),d:null};if(vue==='equipes'&&selTeam===t)render();}).catch(function(){TEAMC[k]={t:Date.now(),d:null};if(vue==='equipes'&&selTeam===t)render();});}
function rEquipes(){var X=D[LG];if(!X){loadData(LG);return '<h1>Équipes</h1><p class="mvide">Chargement des équipes…</p>';}
var rows=(X.cl&&X.cl.rows)||[],ks=rows.length?rows.map(function(r){return r.t;}):Object.keys(X.eq||{});
return '<h1>Équipes</h1><p class="x-sub">'+esc(fNom(LG))+', '+(lgCn(LG)?'les clubs encore en course d’abord':'dans l’ordre du classement')+'.</p><ul class="mul">'+ks.map(function(t){var r=rows.filter(function(x){return x.t===t;})[0];return vLi('data-team="'+esc(t)+'"',vCar(t),esc(tnom(t)),r?(lgCn(LG)?esc(r.zl):rkTxt(r.rk)+', '+r.pts+' points'):'');}).join('')+'</ul>';}
function rTeam(t){var k=LG+'|'+t,C=TEAMC[k];if(!C||Date.now()-C.t>120000){if(!C||!C.loading){TEAMC[k]=C||{t:0,d:null};TEAMC[k].loading=1;loadTeam(LG,t);}if(!C||!C.d)return xTete(tnom(t),esc(fNom(LG)),[],vLo(t),vCo(t))+'<p class="mvide">Chargement de la fiche…</p>';}
var x=C.d;if(!x)return xTete(tnom(t),esc(fNom(LG)),[],vLo(t),vCo(t))+'<p class="mvide">Fiche indisponible pour le moment.</p>';
var h=xTete(tnom(t),[esc(fNom(LG))+(x.rk?', '+rkTxt(x.rk)+' sur '+x.nb:''),x.zl?esc(x.zl):(x.enj&&ENJ[x.enj]?esc(vMaj(ENJ[x.enj])):'')].filter(Boolean).join('<br>'),[],vLo(t),vCo(t))+'<div class="card">'+(x.f5?'<p class="ffo"><span>Ses 5 derniers matchs</span>'+f5(x.f5)+'</p>':'');
h+='<div class="tiles"><div class="tile"><div class="tv">'+(x.cn?x.mj:x.pts)+'</div><div class="tl">'+(x.cn?'Matchs joués':'Points')+'</div></div><div class="tile"><div class="tv">'+x.v+'-'+x.n+'-'+x.d+'</div><div class="tl">V-N-D</div></div><div class="tile"><div class="tv">'+x.bp+':'+x.bc+'</div><div class="tl">Buts pour:contre</div></div>'+
(x.cn?'</div>':'<div class="tile"><div class="tv">'+(x.dom[0]?x.dom[1]+' pts':'–')+'</div><div class="tl">à domicile ('+x.dom[0]+' m.)</div></div><div class="tile"><div class="tv">'+(x.ext[0]?x.ext[1]+' pts':'–')+'</div><div class="tl">à l’extérieur ('+x.ext[0]+' m.)</div></div><div class="tile"><div class="tv">'+(x.ar||'–')+' / '+(x.dr||'–')+'</div><div class="tl">rang attaque / défense</div></div></div>');
h+='<div class="small">Force ('+(x.cn?'1 = un club moyen de Premier League ; d’après le championnat du club (Ligue 1, Ligue 2) et ses matchs de Coupe de France ; club amateur : niveau supposé, corrigé par ses matchs de coupe':x.eu?'1 = moyenne des clubs de la compétition, d’après leur championnat et leurs matchs européens':'1 = moyenne de la ligue, corrigée selon les adversaires')+') : attaque <b>&times;'+fjN(x.att)+'</b>, défense <b>&times;'+fjN(x.def)+'</b> (plus bas = plus solide).</div></div>';
if(x.comps&&x.comps.length>1){h+='<div class="card"><div class="fi-t">Ses compétitions</div>';x.comps.forEach(function(k){h+='<button class="nxr cmpr'+(k.lg===LG?' on':'')+(k.fd?' fd':'')+'"'+(k.fd?' disabled':' data-goto="'+esc(k.lg)+'|equipes|t|'+esc(t)+'"')+'><span>'+ctag(k.lg)+'</span><span>'+esc(lgNom(k.lg))+'</span><span>'+(k.cn&&k.zl?'<span class="zt z-'+esc(k.z)+'">'+esc(k.zl)+'</span>':k.rk?'<b>'+rkTxt(k.rk)+'</b>'+(k.n?' / '+k.n:'')+(k.pts!=null&&k.mj?' &middot; '+k.pts+' pts':''):'<span class="tm">pas encore joué</span>')+(k.enj&&ENJ[k.enj]&&k.enj!=='normal'&&k.enj!=='debut'?'<small>'+esc(ENJ[k.enj])+'</small>':'')+'</span></button>';});h+='</div>';}
if(x.prochains&&x.prochains.length){h+='<div class="card"><div class="fi-t">Prochains matchs</div>';var mc=x.comps&&x.comps.length>1;x.prochains.forEach(function(m){var P=m.p;h+='<button class="nxr'+(mc?' nx4':'')+'" data-goto="'+esc(m.lg||LG)+'|matchs|m|'+esc(m.id)+'|'+esc(m.d||'')+'"><span>'+esc(dlabel(m.d))+' '+esc(m.hr)+(mc?'<br>'+ctag(m.lg):'')+'</span><span>'+(m.dom?'vs ':'à ')+logo(m.o,'mini')+'<b>'+esc(tn(m.o))+'</b></span>'+(P&&P[0]!=null?'<span class="tm">'+(m.dom?P[0]:P[2])+'% / nul '+P[1]+'%</span>':'')+'</button>';});h+='</div>';}
if(x.der&&x.der.length){h+='<div class="card"><div class="fi-t">Derniers résultats</div>';x.der.forEach(function(m){h+='<div class="nxr'+(mc?' nx4':'')+'"'+(m.fd?'':' data-goto="'+esc(m.lg||LG)+'|matchs|m|'+esc(m.id)+'|'+esc(m.d||'')+'"')+'><span>'+esc(fdate(m.d))+(mc?'<br>'+ctag(m.lg):'')+'</span><span>'+(m.dom?'vs ':'à ')+logo(m.o,'mini')+esc(tn(m.o))+'</span><span><i class="fr '+m.r+'">'+m.r+'</i> <b>'+esc(m.s)+'</b>'+(m.tab?' <small class="tm">tab '+m.tab[0]+'-'+m.tab[1]+'</small>':'')+'</span></div>';});h+='</div>';}
if(x.xi)h+='<div class="card"><div class="fi-t">Composition '+(x.xi.off?'officielle':'probable')+' du prochain match'+(x.xi.f?' ('+esc(x.xi.f)+')':'')+'</div>'+pitch(x.xi,'h')+'</div>';
if(x.abs&&x.abs.length)h+='<div class="card"><div class="fi-t">Absents ou incertains</div>'+x.abs.map(function(a){return '<div class="ab1" data-pid="'+esc(a.id)+'"><b>'+esc(a.nom)+'</b> <span class="tm">'+esc(POS[a.pos]||'')+' &middot; '+a.g+' b., '+a.a+' p.</span><small>'+esc(a.r)+'</small></div>';}).join('')+'</div>';
if(x.j&&x.j.length){h+='<div class="card tbl"><div class="fi-t">L’effectif, '+esc(fNom(LG))+'</div><table class="gl10"><tr><th class="l">Joueur</th><th>MJ</th><th>Min</th><th>B</th><th>P</th><th>Tirs c.</th><th>Cart.</th></tr>';
x.j.forEach(function(p){h+='<tr data-pid="'+esc(p.id)+'"><td class="l w">'+esc(p.nom)+' <span class="tm">'+esc((POS[p.pos]||'').slice(0,3))+(p.ab==='susp'?' &middot; suspendu':(p.ab==='abs'?' &middot; absent':''))+'</span></td><td>'+p.mj+'</td><td>'+p.min+'</td><td'+(p.g>=5?' class="hl"':'')+'>'+p.g+'</td><td>'+p.a+'</td><td>'+p.sot+'</td><td>'+(p.yc?p.yc+'J':'')+(p.rc?' '+p.rc+'R':'')+'</td></tr>';});h+='</table></div>';}
return h;}
/* ===================== JOUEURS ===================== */
var plQ='',plTri='g';
function loadPl(lg,id){var k=lg+'|'+id;jget('player.json?lg='+lg+'&id='+id+'&t='+Date.now(),30000).then(function(x){if(x&&x.ok&&x.p){eqAdd(x.p.eq);PLC[k]={t:Date.now(),d:x.p};}else PLC[k]={t:Date.now(),d:null};if(vue==='joueurs'&&selPl===id)render();}).catch(function(){PLC[k]={t:Date.now(),d:null};if(vue==='joueurs'&&selPl===id)render();});}
function rJoueurs(){if(!PIDX){loadPidx();return '<h1>Joueurs</h1><p class="mvide">Chargement des joueurs…</p>';}
var L=PIDX.filter(function(p){return p[2]===LG;}),q=norm(plQ).trim();if(q.length>=2)L=L.filter(function(p){return norm(p[1]+' '+p[4]).indexOf(q)>=0;});
var key={g:function(p){return p[6]*1000+p[7];},a:function(p){return p[7]*1000+p[6];},d:function(p){return (p[6]+p[7])*1000+p[6];},m:function(p){return p[9];}}[plTri];L.sort(function(a,b){return key(b)-key(a);});
var h='<h1>Joueurs</h1><p class="x-sub">'+esc(fNom(LG))+', cette saison.</p><div class="search"><input id="pq" placeholder="Joueur ou équipe" value="'+esc(plQ)+'" autocomplete="off" enterkeyhint="search" aria-label="Chercher un joueur"></div>';
h+=vSeg('tri',plTri,[['g','Buts'],['a','Passes'],['d','Les deux'],['m','Minutes']]);
if(!L.length)return h+'<p class="mvide">Aucun joueur ne correspond.</p>';
phDem(L.slice(0,60).map(function(p){return p[0];}));h+='<ul class="mul">'+L.slice(0,60).map(function(p,i){return vLi('data-pid="'+esc(p[0])+'"',vTete2(p[0],p[3]),esc(p[1]),esc(tn(p[3])||p[4])+', '+p[8]+' match'+(p[8]>1?'s':''),'<span class="mpc">'+(plTri==='a'?p[7]:(plTri==='d'?p[6]+p[7]:(plTri==='m'?p[9]:p[6])))+'</span>');}).join('')+'</ul>';
return h+(L.length>60?'<p class="mg">Les 60 premiers. Tape un nom pour chercher les autres.</p>':'');}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-tri]');if(!b)return;plTri=b.getAttribute('data-tri');render();});
document.addEventListener('input',function(e){if(!e.target||e.target.id!=='pq')return;plQ=e.target.value;render();});
function rPlayer(id){var k=LG+'|'+id,C=PLC[k];
if(!C||Date.now()-C.t>120000){if(!C||!C.loading){PLC[k]=C||{t:0,d:null};PLC[k].loading=1;loadPl(LG,id);}if(!C||!C.d)return '<p class="mvide">Chargement de la fiche…</p>';}
var p=C.d;if(!p)return '<p class="mvide">Fiche indisponible : ce joueur n’a pas encore joué cette saison.</p>';var S_=p.S,c='',h='';id=String(p.id);
if(p.phpg){PHO[id]=p.photo;PHP[id]=p.phpg;PHC[id]=p.phc||'';}else if(PHO[id]===undefined||(PHO[id]&&!PHP[id]))fPhoto(id);if(rPlayer.id!==id){rPlayer.id=id;VFI=p.next?'c':'s';}
if(p.next){var n=p.next,P=n.p;c+='<div class="card chs"><div class="chs-m" data-goto="'+esc(n.lg||LG)+'|matchs|m|'+esc(n.id)+'|'+esc(n.d||'')+'" role="link" tabindex="0">'+'<b>'+(n.dom?'Contre ':'Chez ')+esc(tn(n.o))+'</b>'+esc(vMaj(dlabel(n.d)))+(n.hr?', '+esc(n.hr):'')+(n.lg&&n.lg!==LG?', '+esc(fNom(n.lg)):'')+(n.ph?', '+esc(n.ph):'')+'</div>';
if(P)c+='<div class="chs-g">'+[['But',P.but,30],['Passe',P.passe,20],['Décisif',P.dec,40],['Doublé',P.dbl,8]].map(function(t){return '<div class="chs-t'+(t[1]>=t[2]?' hi':'')+'"><b>'+t[1]+'</b><i>%</i><span>'+t[0]+'</span></div>';}).join('')+'</div><div class="small">Temps de jeu prévu : environ <b>'+P.min+' min</b>'+(P.tit===1?' (titulaire probable)':(P.tit===0?' (pas sûr d’être titulaire)':''))+'. Son rythme de la saison, ajusté à l’adversaire et au match.</div>';
else c+='<div class="small">Pas dans les joueurs attendus pour ce match (temps de jeu récent trop faible, suspendu ou absent).</div>';c+='</div>';}
h+='<div class="card"><div class="fi-t">'+(p.ici?esc(fNom(LG)):'Toutes compétitions')+'</div>';
h+='<div class="tiles"><div class="tile"><div class="tv">'+S_.mj+'</div><div class="tl">Matchs</div></div><div class="tile"><div class="tv">'+S_.g+'</div><div class="tl">Buts</div></div><div class="tile"><div class="tv">'+S_.a+'</div><div class="tl">Passes déc.</div></div><div class="tile"><div class="tv">'+S_.min+'′</div><div class="tl">Minutes</div></div><div class="tile"><div class="tv">'+S_.sot+'/'+S_.sh+'</div><div class="tl">Tirs cadrés/tirs</div></div><div class="tile"><div class="tv">'+S_.yc+' / '+S_.rc+'</div><div class="tl">Jaunes / rouges</div></div></div>';
if(p.par&&p.par.length){h+='<table class="gl10 parc"><tr><th class="l">Compétition</th><th>MJ</th><th>Min</th><th>B</th><th>P</th></tr>'+p.par.map(function(r){return '<tr data-goto="'+esc(r.lg)+'|joueurs|p|'+esc(p.id)+'"'+(r.lg===LG?' class="tot"':'')+'><td class="l">'+ctag(r.lg)+' '+esc(lgNom(r.lg))+'</td><td>'+r.mj+'</td><td>'+r.min+'</td><td'+(r.g?' class="hl"':'')+'>'+r.g+'</td><td>'+r.a+'</td></tr>';}).join('')+'</table>';}
h+='<div class="small">'+(S_.min?'Un but toutes les <b>'+(S_.g?Math.round(S_.min/S_.g)+' min':'– (pas encore marqué)')+'</b> &middot; décisif (but ou passe) toutes les <b>'+(S_.g+S_.a?Math.round(S_.min/(S_.g+S_.a))+' min':'–')+'</b> &middot; titulaire '+S_.tit+' fois.':'')+'</div>'+manqH(p)+'</div>';
if(p.der&&p.der.length){h+='<div class="card tbl"><div class="fi-t">Derniers matchs</div><table class="gl10"><tr><th class="l">Date</th><th class="l">Adversaire</th><th>Min</th><th>B</th><th>P</th><th>T.c.</th><th>Score</th></tr>';
var pmc=p.par&&p.par.length>1;p.der.forEach(function(m){h+='<tr><td class="l">'+esc(fdate(m.d))+'</td><td class="l w">'+(pmc?ctag(m.lg)+' ':'')+(m.dom?'vs ':'à ')+esc(tn(m.o))+'</td><td>'+m.min+(m.tit?'':'<span class="tm">r</span>')+'</td><td'+(m.g?' class="hl"':'')+'>'+m.g+'</td><td'+(m.a?' class="hl"':'')+'>'+m.a+'</td><td>'+m.sot+'</td><td>'+esc(m.s)+(m.rc?' <i class="rc"></i>':'')+'</td></tr>';});h+='</table><div class="small">r = entré en cours de match. T.c. = tirs cadrés.</div></div>';}
if(p.hist&&p.hist.length){var ok=0;p.hist.forEach(function(x){if(x.g>0)ok++;});h+='<div class="card tbl"><div class="fi-t">Ses % d’avant match et ce qui s’est passé</div><table class="gl10"><tr><th class="l">Date</th><th class="l">Contre</th><th>But</th><th>Passe</th><th>Résultat</th></tr>';
p.hist.forEach(function(x){h+='<tr><td class="l">'+esc(fdate(x.d))+'</td><td class="l w">'+(pmc?ctag(x.lg)+' ':'')+esc(tn(x.o))+'</td><td>'+x.pb+'%</td><td>'+x.pa+'%</td><td>'+(x.g?'<b class="okc">'+x.g+' but'+(x.g>1?'s':'')+'</b>':'')+(x.a?' <b class="okc">'+x.a+' p.</b>':'')+(!x.g&&!x.a?'<span class="tm">–</span>':'')+'</td></tr>';});
h+='</table><div class="small">A marqué dans '+ok+' de ces '+p.hist.length+' matchs.</div></div>';}
return '<div id="pd" class="fi-'+VFI+'">'+xTete(p.nom,'<span data-team="'+esc(p.t)+'" data-tlg="'+esc(p.lg||LG)+'">'+esc(tnom(p.t))+'</span>'+(POS[p.pos]?'<br>'+POS[p.pos]:''),cjGr(vPhs(id)),vLo(p.t),vCo(p.t))+'<div class="mfa">'+(typeof FA!=='undefined'&&FA?faBtn(p.id,p.nom,p.t,p.lg||LG):'')+(PHO[id]&&PHP[id]?'<a class="fcr" href="'+esc(PHP[id])+'" target="_blank" rel="noopener">Photo : '+esc(PHC[id]||'Wikipédia')+'</a>':'')+'</div>'+vSeg('fi',VFI,[['c','Ses chances'],['s','Sa saison']])+'<div class="fs fs-c">'+(c||VFIN)+'</div><div class="fs fs-s">'+h+'</div></div>';}
/* une photo pas encore connue : le serveur la cherche sur Wikipedia */
function fPhoto(id){if(ldg['ph'+id])return;ldg['ph'+id]=1;jget('photo.json?id='+encodeURIComponent(id),20000).then(function(x){PHO[id]=x&&x.ok&&x.u||'';PHP[id]=x&&x.pg||'';PHC[id]=x&&x.c||'';if(!PHO[id])ldg['ph'+id]=1;prRe();}).catch(function(){});}
/* feuilles de match pas encore lues : les stats du joueur vont encore se completer */
function manqH(p){if(!p.manq||!p.manq.length)return '';var n=0,ko=0;p.manq.forEach(function(x){n+=x.n;ko+=x.ko||0;});
return '<div class="small manq">&#8987; '+n+' feuille'+(n>1?'s':'')+' de match de son équipe pas encore lue'+(n>1?'s':'')+' ('+p.manq.map(function(x){return x.n+' en '+esc(lgCourt(x.lg));}).join(', ')+') : '+(ko<n?'ses stats se complètent toutes seules dans les minutes qui viennent.':'ESPN ne les donne pas pour l\u2019instant, nouvel essai toutes les 3 h.')+'</div>';}
/* ===================== PRONOS ENTRE AMIS ===================== */
var ME=null,PZ=null,pzView='parier',authMode='login',pzMsg='',pzBusy=false,pzOpen={},pzNight=null;
function accBtn(){var b=document.getElementById('accb');if(!b)return;b.classList.toggle('on',!!ME);b.title=ME?ME.name+' : '+ME.pts+' pts':'Connexion (pronos)';}
function loadMe(){api('api/me').then(function(d){if(d&&d.ok){ME=d.user;accBtn();if(vue==='plus')prRe();}}).catch(function(){});}
function rParis(){setTimeout(drawParis,0);return '<h1>Pronos entre amis</h1><div id="pzc"><div class="status">Chargement&hellip;</div></div>';}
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
function keepY(c,fn){var a=null;if(c&&(window.pageYOffset||0)>0){var Q='.card,.mli,.x-ma,.x-or,.x-jo,.x-bl,.mvide,h2',L=c.querySelectorAll(Q);for(var i=0;i<L.length;i++){var r=L[i].getBoundingClientRect();if(r.bottom>80){a={i:i,t:r.top,n:L.length};break;}}}fn();if(!a)return;var M=c.querySelectorAll(Q);if(M.length!==a.n||!M[a.i])return;var d=M[a.i].getBoundingClientRect().top-a.t;if(Math.abs(d)>=1)window.scrollBy(0,d);}
'''
# le depart : une fois que toutes les fonctions et les reglages sont la
FIN = r'''
/* ===================== DEPART ===================== */
document.addEventListener('visibilitychange',function(){if(!document.hidden)prRe();});
window.addEventListener('online',function(){pullLive();prRe();});
sxWire();navInit();pullLive();loadMe();if(!(ACC.m||[]).length)setTimeout(loadAcc,1500);
setInterval(function(){if(!document.hidden)prRe();},60000);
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
    import tickets as _tk         # les 3 tickets securite et les 3 tickets fun (tickets.py)
    CSS=CSS+_tk.CSS; JS=_tk.JS+JS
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
    import cartes as _cj        # le style « les cartes » : polices, couleurs des equipes, carte du jour (cartes.py)
    CSS=_cj.POLICES+_cj.VARS+CSS+_cj.CSS; JS=_cj.JS+JS; HTML=HTML.replace("</title>","</title>"+_cj.TETE,1)
except ImportError: raise SystemExit('Le fichier cartes.py manque : mets-le a cote de foot_page.py')
try:
    import vues as _vu, foot_vues as _fv, foot_design as _fd     # les pages communes (vues.py), puis ce qui change au foot
    CSS=CSS+_vu.CSS+_fv.CSS+_fd.CSS; JS=_vu.JS+JS+_fv.JS+FIN
except ImportError as e: raise SystemExit('Il manque un fichier a cote de foot_page.py : '+str(e))
try:
    import mentions as _ml        # bas de page legal (mentions.py) : un seul pour le hockey et le foot
    CSS=CSS+_ml.CSS; HTML=_ml.avec_pied(HTML,foot=True)
except ImportError: pass
import eclat as _ec          # l'eclat : affiche du soir, carte de collection, podiums, confettis (eclat.py)
CSS=CSS+_ec.CSS; JS=_ec.JS+JS
import rapide as _rp        # les photos legeres (rapide.py)
JS=_rp.JS+JS
VCSS=version(CSS); VJS=version(JS)
def page(obj,inline=False):
    """Page complete. Normalement le style et le script sont des fichiers a part (mis en cache par le telephone)."""
    if inline:
        return HTML.replace("__CSS__","<style>"+CSS+"</style>").replace("__JS__","<script>"+JS+"</script>").replace("__DATA__",donnees(obj))
    return HTML.replace("__CSS__",'<link rel="stylesheet" href="app.css?v='+VCSS+'">').replace("__JS__",'<script src="app.js?v='+VJS+'"></script>').replace("__DATA__",donnees(obj))
