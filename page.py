# -*- coding: utf-8 -*-
# ================== LA PAGE DU SITE ==================
# Structure de la page et code d'affichage. Le style vient de design.py.
from design import CSS

HTML = r'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#e3edf4"><meta name="color-scheme" content="light"><meta name="referrer" content="strict-origin-when-cross-origin"><title>PépiStat by xLeo62</title>
__CSS__</head><body><div class="gd" id="gd" aria-hidden="true" role="dialog" aria-label="Guide débutant"><div class="gd-p"><div class="gd-top"><b>&#127891; Guide débutant</b><button class="gd-x" id="gdx" aria-label="Fermer">&times;</button></div><div class="gd-b">
<section><h3>1. Un % = une chance, pas une promesse</h3><p><b>27 %</b> veut dire environ <b>3 chances sur 10</b>. Sur 10 soirs comme celui-ci, ça passerait à peu près 3 fois… et ça raterait les 7 autres. Même un très bon % peut perdre un soir donné.</p></section>
<section class="gd-h"><h3>2. Pourquoi les % de but paraissent petits ?</h3><p>Au hockey, même les meilleurs buteurs marquent environ <b>1 match sur 2</b>. Un but à 35 % est donc déjà un <b>excellent</b> choix. Chaque type de pari a sa propre échelle :</p>
<table class="gd-t"><tr><th></th><th class="n0">Top</th><th class="n1">Bon</th><th class="n2">Moyen</th><th class="n3">Faible</th></tr>
<tr><td>But</td><td>40 %+</td><td>30-39</td><td>20-29</td><td>&lt; 20</td></tr>
<tr><td>Passe</td><td>50 %+</td><td>38-49</td><td>25-37</td><td>&lt; 25</td></tr>
<tr><td>Point</td><td>65 %+</td><td>55-64</td><td>40-54</td><td>&lt; 40</td></tr>
<tr><td>2 pts ou +</td><td>30 %+</td><td>20-29</td><td>12-19</td><td>&lt; 12</td></tr></table>
<p class="gd-s">Un <b>point</b> = un but OU une passe décisive. <b>2 pts ou +</b> = au moins deux (2 buts, 2 passes, ou 1 but + 1 passe).</p></section>
<section class="gd-n"><h3>2. Pourquoi « 15 points ou plus » ?</h3><p>En NBA, presque tout le monde marque. La vraie question est : <b>combien ?</b> Pour chaque joueur, le site choisit le nombre qu’il atteint environ <b>1 fois sur 2 ou un peu plus</b> : 10, 15, 20 points… Pareil pour les rebonds, les passes et les paniers à 3 points.</p>
<ul class="gd-l"><li><span>&#11015;&#65039;</span><span>Un nombre <b>plus petit</b> : plus de chances, petite cote.</span></li><li><span>&#11014;&#65039;</span><span>Un nombre <b>plus grand</b> : moins de chances, grosse cote.</span></li></ul>
<p class="gd-s">Les autres nombres sont dans la fiche du joueur et dans « Mon ticket ».</p></section>
<section class="gd-n"><h3>3. Ce que regarde le % (NBA)</h3><ul class="gd-l">
<li><span>&#128202;</span><span><b>Son vrai niveau</b>, le plus important : ses points, ses rebonds, ses passes et ses tirs, cette saison et les précédentes. Les matchs récents comptent plus.</span></li>
<li><span>&#9201;</span><span><b>Ses minutes</b> en ce moment : plus il joue, plus il marque</span></li>
<li><span>&#129657;</span><span><b>Les absents</b> : quand un coéquipier important manque, les autres ont plus de ballons</span></li>
<li><span>&#128737;&#65039;</span><span><b>L’adversaire</b> : une défense solide ou fragile, un match rapide ou lent</span></li>
<li><span>&#128564;</span><span><b>La fatigue</b> : une équipe qui joue 2 soirs de suite est un peu moins forte</span></li>
<li><span>&#127968;</span><span><b>Le lieu</b> : un petit plus à domicile</span></li></ul>
<p class="gd-s">Ces réglages sont appris sur plus de 4 000 matchs de NBA (4 saisons), puis vérifiés.</p>
<p class="gd-s">Le détail de chaque joueur est dans sa fiche : touche son nom.</p></section>
<section class="gd-h"><h3>3. Ce que regarde le % (hockey)</h3><ul class="gd-l">
<li><span>&#128202;</span><span><b>Son vrai niveau</b>, le plus important : ses buts, ses passes, ses tirs et la qualité de ses occasions, cette saison et les précédentes. Les matchs récents comptent plus.</span></li>
<li><span>&#9201;</span><span><b>Son temps de jeu</b> en ce moment, surtout quand son équipe joue en supériorité numérique</span></li>
<li><span>&#128737;&#65039;</span><span><b>L’adversaire</b> : une défense qui laisse beaucoup d’occasions, ou très peu</span></li>
<li><span>&#128564;</span><span><b>La fatigue</b> : une équipe qui joue 2 soirs de suite est moins forte</span></li>
<li><span>&#127968;</span><span><b>Le lieu</b> : un petit plus à domicile</span></li>
<li><span>&#129657;</span><span><b>Qui joue vraiment</b> : blessés, absents, matchs manqués, puis la composition officielle dès qu’elle sort</span></li></ul>
<p class="gd-s">Ces réglages ne sont pas choisis au hasard : ils sont appris sur les anciens matchs des 5 dernières saisons (NHL, KHL, Liiga et Ligue Magnus, chacune à part), puis vérifiés.</p>
<p class="gd-s">La KHL, la Liiga et la Ligue Magnus publient moins de chiffres : en KHL, le site regarde les buts, les passes, les tirs et les minutes ; en Liiga, les buts, les passes et la ligne du joueur ; en Ligue Magnus, les buts, les passes et les tirs.</p>
<p class="gd-s">Le détail de chaque joueur est dans sa fiche : touche son nom.</p></section>
<section><h3>4. La confiance <span class="cfd cf2"><i></i><i></i><i></i></span></h3><p>Elle ne dit <b>pas</b> si le joueur va marquer. Elle dit si on a <b>assez d’informations</b> pour croire au %.</p>
<ul class="gd-l"><li><span class="cfd cf2"><i></i><i></i><i></i></span><span><b>Élevée</b> : beaucoup de matchs joués, situation claire.</span></li><li><span class="cfd cf1"><i></i><i></i><i></i></span><span><b>Moyenne</b> : une petite incertitude (temps de jeu qui change, blessure légère…).</span></li><li><span class="cfd cf0"><i></i><i></i><i></i></span><span><b>Faible</b> : peu de matchs joués, retour de blessure<span class="gd-h">, gardien adverse inconnu</span>…</span></li></ul>
<p class="gd-s">Exemple : un 30 % avec une confiance élevée est souvent un meilleur choix qu’un 33 % avec une confiance faible.</p></section>
<section><h3>5. Les pépites</h3><p>Un joueur avec un <b>petit %</b>, mais une <b>vraie occasion</b> ce soir (une équipe en face qui défend mal, plus de temps de jeu, un adversaire fatigué…). Plus risqué, mais c’est là que se cachent les belles surprises.</p></section>
<section><h3>6. Attention aux combinés</h3><p>Chaque joueur ajouté <b>multiplie le risque</b> :</p><ul class="gd-l"><li><span>2&times;</span><span>2 joueurs à 50 % &rarr; <b>25 %</b> ensemble (1 chance sur 4)</span></li><li><span>3&times;</span><span>3 joueurs à 50 % &rarr; <b>12 %</b> (1 chance sur 8)</span></li><li><span>3&times;</span><span>3 paris à 30 % &rarr; <b>moins de 3 %</b></span></li></ul></section>
<section><h3>7. La cote juste</h3><p><b>Cote juste = 100 &divide; le %</b>. Un joueur à 25 % &rarr; cote juste <b>4,00</b>. Si un site de paris propose plus (4,50), le pari est bien payé pour le risque ; moins (3,20), il ne l’est pas.</p></section>
<section><h3>8. Le site se vérifie tout seul</h3><p>Chaque nuit, il relit les matchs terminés et met à jour le niveau de chaque joueur, puis il compare ses % aux vrais résultats (onglet <b>Bilan</b>).</p><p>Il a aussi <b>rejoué d’anciens matchs</b> sans connaître le résultat, pour vérifier ses % : la preuve est dans Bilan, « Les % sont-ils justes ? ».</p></section>
<section class="gd-n"><h3>9. Les autres mots</h3><ul class="gd-m">
<li><b>Chances de gagner</b> : la barre en haut d’un match. Pendant le match, elle bouge avec le score et le temps restant.</li>
<li><b>Points prévus</b> : le nombre de points que le site attend pour chaque équipe.</li>
<li><b>Rebond</b> : le joueur récupère le ballon après un tir raté.</li>
<li><b>Passe décisive</b> : la passe juste avant un panier.</li>
<li><b>Panier à 3 points</b> : un tir réussi de loin.</li>
<li><b>Incertain</b> : le joueur est touché, on ne sait pas encore s’il joue. Les % valent s’il joue.</li>
<li><b>Playoffs</b> : la phase finale. Il faut gagner 4 matchs pour passer un tour.</li></ul></section>
<section class="gd-h"><h3>9. Les autres mots</h3><ul class="gd-m">
<li><b>Chances de gagner</b> : la barre en haut d’un match. Pendant le match, elle bouge avec le score et le temps restant.</li>
<li><b>Buts prévus</b> : le nombre de buts que le site attend pour chaque équipe.</li>
<li><b>91 % à côté d’un gardien</b> : la part des tirs qu’il arrête. Plus c’est haut, mieux il garde. C’est le gardien probable, pas confirmé.</li>
<li><b>24-11-3</b> : victoires, défaites, défaites en prolongation.</li>
<li><b>Pré-saison</b> : match d’entraînement. Le pronostic est seulement indicatif et ne compte pas dans le bilan.</li>
<li><b>Séries</b> : la phase finale (Coupe Stanley). La prolongation dure jusqu’au but.</li></ul></section>
<div class="gd-w"><b>À retenir</b>Aucun % n’est une certitude. Ne mise jamais plus que ce que tu peux te permettre de perdre. Les jeux d’argent sont interdits aux mineurs. Besoin d’aide ? Joueurs Info Service : 09 74 75 13 13 (appel non surtaxé).</div>
</div></div></div>
<div class="wrap">
<div class="topbar" id="topbar"><div id="tl"></div><button class="mic" id="sxo" aria-label="Rechercher un joueur ou une équipe"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg></button><button class="accb" id="accb" aria-label="Mon compte" title="Connexion"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 5-6 8-6s7 1 8 6"/></svg></button></div>
<div id="net" role="status" hidden>Le site se réveille ou ta connexion est coupée. Nouvel essai tout seul…</div>
<div id="content" class="nhlonly"></div>
<div id="khlv"></div>
<div class="foot">Tout est une estimation, jamais une certitude.</div>
</div>
<nav class="bnav" id="bnav" aria-label="Pages"><button data-bn="matchs"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M12 4v16M3 12h18"/></svg><span>Matchs</span></button><button data-bn="tips"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg><span>Pronos</span></button><button data-bn="bilan"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20V11M10 20V4M16 20v-6M22 20H2"/></svg><span>Bilan</span></button><button data-bn="plus"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><span>Plus</span></button></nav><div id="feu"></div><div class="msx" id="sx" role="dialog" aria-modal="true" aria-label="Recherche" hidden><div class="msx-t"><button class="mic" data-ov="1" aria-label="Fermer la recherche"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m15 5-7 7 7 7"/></svg></button><div class="search"><input id="q" placeholder="Joueur ou équipe" autocomplete="off" enterkeyhint="search" aria-label="Rechercher"></div></div><div class="sx-dd on" id="sxdd"></div></div>
__DATA__
__JS__
</body></html>'''

JS = r'''var S=JSON.parse(document.getElementById('d0').textContent), vue='matchs', selTeam=null, eqKey=null, tdCache={};
function norm(s){s=s.toLowerCase();var m={'à':'a','â':'a','ä':'a','é':'e','è':'e','ê':'e','ë':'e','î':'i','ï':'i','ô':'o','ö':'o','û':'u','ù':'u','ü':'u','ç':'c'};var o='';for(var i=0;i<s.length;i++)o+=(m[s[i]]||s[i]);return o;}
function liveOf(a){if(!S.live)return null;for(var i=0;i<S.live.length;i++){var m=S.live[i];if(m.ext===a.ext&&m.dom===a.dom)return m;}return null;}
function liveProba(a,lv){var per=lv.per||1;var cr=lv.clock?20:(lv.em!=null?Math.max(0,(per>3?65:per*20)-lv.em):10);if(lv.clock){var pp=(''+lv.clock).split(':');if(pp.length===2)cr=(parseInt(pp[0],10)||0)+(parseInt(pp[1],10)||0)/60;}var rem;if(lv.etat==='FUT'||lv.etat==='PRE')rem=60;else if(lv.etat==='FINAL'||lv.etat==='OFF')rem=0;else{if(per>3)rem=Math.max(0,cr);else rem=Math.max(0,60-((per-1)*20+(20-cr)));}var dr=((a.xd||0)/60)*rem,er=((a.xe||0)/60)*rem;function po(k,l){if(l<=0)return k===0?1:0;var f=1;for(var i=2;i<=k;i++)f*=i;return Math.pow(l,k)*Math.exp(-l)/f;}var sd=lv.sd||0,se=lv.se||0,pDom=0,pTie=0;for(var i=0;i<=10;i++){for(var j=0;j<=10;j++){var p=po(i,dr)*po(j,er);var fd=sd+i,fe=se+j;if(fd>fe)pDom+=p;else if(fd===fe)pTie+=p;}}return Math.round((pDom+pTie*0.5)*100);}
var pctPrev={};
var FIAB={},fiabEnCours={};
function fiabLg(){return S.kp==='k'?'khl':(S.kp==='l'?'liiga':(S.kp==='m'?'magnus':(S.kp==='b'?'nba':(S.kp==='t'?'tennis':'nhl'))));}
function fiabTxt(f,lg){
if(PVS[lg]&&(!f||f.n<20))return '<div class="fi-t">Suivi en direct : le favori</div><div class="small">'+(lg==='magnus'?'Le suivi démarre : ':'Le nouveau calcul démarre : ')+(f&&f.n?'<b>'+f.n+'</b> match'+(f.n>1?'s':'')+' terminé'+(f.n>1?'s':'')+' suivi'+(f.n>1?'s':'')+' pour l&#39;instant, il en faut une vingtaine pour juger.':'le site garde chaque pronostic avant le match, puis vérifie le résultat. Les premiers chiffres arrivent après la première soirée.')+(lg==='magnus'?'':' Les résultats de l&#39;ancien calcul ne sont pas mélangés avec ceux-ci.')+'</div>';
if(!f||!f.n)return '<div class="fi-t">Fiabilité du pronostic</div><div class="small">Aucun match terminé n&#39;a encore été enregistré. Le suivi démarre maintenant : reviens dans quelques jours.</div>';
if(f.n<20)return '<div class="fi-t">Fiabilité du pronostic</div><div class="small">Seulement <b>'+f.n+'</b> match'+(f.n>1?'s':'')+' terminé'+(f.n>1?'s':'')+' enregistré'+(f.n>1?'s':'')+' : trop peu pour juger. Il en faut une vingtaine.</div>';
var h='<div class="fi-t">'+(PVS[lg]?'Suivi en direct : le favori':'Fiabilité du pronostic')+'</div><div class="fi-g"><div class="fi-b">'+f.taux+'%</div><div class="fi-d">de réussite du favori annoncé<br><span class="small">sur les <b>'+f.n+'</b> derniers matchs terminés &middot; annoncé moyen : '+f.attendu+'%</span></div></div>';
if(f.tranches&&f.tranches.length){h+='<div class="fi-l">Détail par niveau de confiance</div>';
f.tranches.forEach(function(t){var ec=t.taux-t.attendu;h+='<div class="fi-r"><span>quand j&#39;annonce <b>'+t.a+' a '+(t.b-1)+'%</b></span><span class="fi-v'+(Math.abs(ec)<=7?' ok':'')+'">'+t.taux+'%</span><span class="tm">'+esc(t.n)+' matchs</span></div>';});
h+='<div class="small">Si les deux colonnes sont proches, mes pourcentages sont honnêtes. Un écart marqué veut dire que je suis trop (ou pas assez) sûr de moi.</div>';}
if(f.b5&&f.b5.length)h+='<details class="fj-more"><summary>Détail par tranche de 5 %</summary>'+f.b5.map(function(t){return '<div class="fi-r"><span>annoncé <b>'+t.a+' à '+(t.b>=100?100:t.b-1)+'%</b> <span class="tm">(moy. '+fjN(t.att)+'%)</span></span><span class="fi-v'+(Math.abs(t.reel-t.att)<=5?' ok':'')+'">'+fjN(t.reel)+'%</span><span class="tm">'+t.n+' matchs</span></div>';}).join('')+'</details>';
if(f.fac&&f.fac.length){h+='<div class="fi-l">Ce qui fait gagner (ou perdre) le favori</div><div class="small">Situation par situation : combien de fois le favori a vraiment gagné, et l&#39;<b>effet propre</b> de la situation, mesuré une fois toutes les autres prises en compte (deux situations qui vont souvent ensemble ne comptent pas deux fois).'+(f.nc!=null?' <b>'+f.nc+'</b> matchs suivis avec tout le contexte (classement, séries, forme, attaque, défense).':'')+'</div>'+rqSplit(f.fac,rqFac,'situations');
h+='<div class="small">+2 pts = dans cette situation, le favori gagne 2 points de % plus souvent que prévu : moins risqué. &minus;2 pts = plus risqué. &laquo; sûr &raquo; = l&#39;écart est trop grand pour être dû au hasard.</div>';}
return fiPli(h,'m');}
function fiabIns(lg){var el=document.getElementById('fiab_'+lg);if(el)el.innerHTML=fiabTxt(FIAB[lg],lg);}
function loadFiab(lg){if(fiabEnCours[lg])return;fiabEnCours[lg]=1;
jget('fiabilite.json?lg='+lg+'&t='+Date.now(),25000).then(function(d){fiabEnCours[lg]=0;if(d&&d.ok){pvSet(d.pv,lg);FIAB[lg]=d.f||{n:0};fiabIns(lg);accRefresh(lg);rqRepaint();}}).catch(function(){fiabEnCours[lg]=0;});}
function fiabHtml(){var lg=fiabLg();if(FIAB[lg]===undefined)loadFiab(lg);
return '<div class="card fiab" id="fiab_'+lg+'">'+(FIAB[lg]!==undefined?fiabTxt(FIAB[lg],lg):'<div class="fi-t">Fiabilité du pronostic</div><div class="small">calcul en cours&hellip;</div>')+'</div>';}
/* ---------- fiabilite des % joueurs (buteur, passeur, point) ---------- */
var FJ={},FJN,FJT='b',fjEnCours={};
function fjN(v){return v==null?'?':String(v).replace('.',',');}
function fjVerd(d){if(!d||!d.n)return '<span class="fj-vd pe">aucun cas pour l&#39;instant</span>';
if(d.v==='peu')return '<span class="fj-vd pe">encore trop peu de cas ('+d.n+')</span>';
if(d.v==='ok')return '<span class="fj-vd ok">&#10003; fiable</span>';
return d.v==='plus'?'<span class="fj-vd up">&#9650; passe plus souvent que prévu</span>':'<span class="fj-vd dn">&#9660; passe moins souvent que prévu</span>';}
function fjBar(d){var m=Math.max(d.att||0,d.reel||0,1),s=100/Math.max(m*1.15,10);
return '<div class="fj-bars"><div><i>annoncé</i><span class="fj-b a" style="width:'+Math.min(100,(d.att||0)*s)+'%"></span><b>'+fjN(d.att)+'%</b></div><div><i>en vrai</i><span class="fj-b r" style="width:'+Math.min(100,(d.reel||0)*s)+'%"></span><b>'+fjN(d.reel)+'%</b></div></div>';}
function fjQui(x,t){return '<div class="fj-l"'+(x.pid?' data-pid="'+esc(String(x.pid))+'"':'')+'><span class="fj-v'+(x.v<20?' lo':' hi')+'">'+x.v+'%</span><span class="fj-n"><b>'+esc(x.n)+'</b><small>'+esc(x.eq)+(x.dom?' vs ':' @ ')+esc(x.opp)+' &middot; '+esc(fdate(x.d))+'</small></span><span class="fj-r">'+(x.v<20?'&#10003; '+t:'&#10007; raté')+'</span></div>';}
function fjList(L,fn){if(!L||!L.length)return '<div class="small">Aucun pour l&#39;instant.</div>';var h=L.slice(0,5).map(fn).join('');if(L.length>5)h+='<details class="fj-more"><summary>Voir les '+(L.length-5)+' autres</summary>'+L.slice(5).map(fn).join('')+'</details>';return h;}
function fjFac(d){var r=d.lift||0,c=d.sig==='plus'?'up':(d.sig==='moins'?'dn':''),w=Math.min(100,r*50);
return '<div class="fj-f '+c+'"><div class="fj-fl">'+esc(d.lab)+(d.sig?' <em>sûr</em>':'')+'</div><div class="fj-fb"><span style="width:'+w+'%"></span><i></i></div><div class="fj-fv"><b>&times;'+fjN(r)+'</b><small>passe '+fjN(d.reel)+'% (annoncé '+fjN(d.att)+'%) &middot; '+d.n+' cas</small></div></div>';}
function fjNm(){return {};}
function fjTb(){return [['b','Buteur'],['a','Passeur'],['p','Point'],['2','2+ pts']];}
function fjTxt(f,lg){var nc=!!PVS[lg],h='<div class="fi-t">'+(nc?'Suivi en direct : les joueurs':'Fiabilité des % joueurs')+'</div>';
if(nc&&(!f||!f.n))return h+'<div class="small">'+(lg==='magnus'?'Le suivi démarre.':'Le nouveau calcul démarre.')+' Avant chaque match, le site garde le % de chaque joueur, puis vérifie après le match ce qui s&#39;est vraiment passé.'+(f&&f.attente?' <b>'+mil(f.attente)+'</b> pronostics joueurs attendent déjà leur résultat.':'')+' Les premiers chiffres arrivent après la première soirée de matchs.</div>'+ncHow();
if(!f||!f.n)return h+'<div class="small">Le suivi des joueurs vient de démarrer. Avant chaque match, le site garde le % de chaque joueur (buteur, passeur, point), puis vérifie après le match ce qui s&#39;est vraiment passé.'+(f&&f.attente?' <b>'+f.attente+'</b> pronostics joueurs attendent déjà leur résultat.':'')+' Les premiers chiffres arrivent après la première soirée de matchs.</div>';
var T=(f.types||{})[FJT]||{},nm={b:'a marqué',a:'a fait une passe',p:'a marqué un point','2':'2 points ou +'}[FJT];if(lg==='nba')nm=fjNm()[FJT];
h+='<div class="fj-tabs">'+fjTb().map(function(x){return '<button class="'+(FJT===x[0]?'on':'')+'" data-fjt="'+x[0]+'">'+x[1]+'</button>';}).join('')+'</div>';
h+='<div class="small">Basé sur <b>'+f.n+'</b> pronostics joueurs vérifiés (environ '+f.matchs+' matchs)'+(f.attente?' &middot; '+f.attente+' en attente du résultat':'')+'. Les joueurs qui n&#39;ont pas joué ne comptent pas.</div>';
if(T.fin&&T.fin.n){var Fn=T.fin;h+='<div class="fi-l">Le % final des cartes (NHL)</div><div class="small">Sur <b>'+Fn.n+'</b> cas : annoncé en moyenne <b>'+fjN(Fn.f.att)+' %</b>, arrivé <b>'+fjN(Fn.f.reel)+' %</b> du temps. '+fjMaj(fjVerd(Fn.f))+'</div>'+
'<div class="fx-cmp"><div class="'+(Fn.ef<=Fn.eb?'on':'')+'"><span>Erreur du % final</span><b>'+fjN(Fn.ef)+'</b></div><div class="'+(Fn.eb<Fn.ef?'on':'')+'"><span>Erreur du % de base</span><b>'+fjN(Fn.eb)+'</b></div></div>'+
'<div class="small">'+({peu:'Encore trop tôt pour départager les deux (il faut au moins 200 cas).',mieux:'<b>Le % final est plus juste que le % de base</b>'+(Fn.gain>0?' : erreur réduite de '+fjN(Fn.gain)+' %':'')+'.',moins:'<b>Pour l&#39;instant, le % de base est plus juste.</b> Les corrections se recalent toutes seules avec le suivi.',egal:'Pas encore de différence nette entre les deux.'}[Fn.v]||'')+' L&#39;erreur mesure l&#39;écart entre le % annoncé et ce qui s&#39;est passé : plus elle est basse, mieux c&#39;est.</div>';
(Fn.tr||[]).forEach(function(d){var ec=Math.abs((d.reel||0)-(d.att||0));h+='<div class="fi-r"><span>% final <b>'+d.a+' à '+(d.b>=100?'100':d.b-1)+'%</b> <span class="tm">(moy. '+fjN(d.att)+'%)</span></span><span class="fi-v'+(ec<=Math.max(3,d.marge||0)?' ok':'')+'">'+fjN(d.reel)+'%</span><span class="tm">'+d.n+' cas</span></div>';});
h+='<div class="small">La suite de cette page (catégories, tranches, situations) porte sur le % de base, celui dont le site apprend.</div>';}
h+='<div class="fi-l">Comment je classe les %</div><div class="fj-cats">';
(T.cats||[]).forEach(function(d){h+='<div class="fj-cat '+d.k+'"><div class="fj-ch"><b>'+esc(d.lab)+'</b><span>'+(d.a===0?'moins de 20 %':(d.b>=100?d.a+' % et plus':d.a+' à '+(d.b-1)+' %'))+'</span></div>'+(d.n?fjBar(d):'')+'<div class="fj-cf">'+fjVerd(d)+(d.n?'<span class="tm">'+d.n+' cas'+(d.marge?' &middot; marge &plusmn;'+fjN(d.marge)+' pts':'')+'</span>':'')+'</div></div>';});
h+='</div>';
if((T.tranches||[]).length){h+='<div class="fi-l">Détail par tranche de 10 %</div>';
T.tranches.forEach(function(d){var ec=Math.abs((d.reel||0)-(d.att||0));h+='<div class="fi-r"><span>annoncé <b>'+d.a+' à '+(d.b>=100?'100':d.b-1)+'%</b> <span class="tm">(moy. '+fjN(d.att)+'%)</span></span><span class="fi-v'+(ec<=Math.max(3,d.marge||0)?' ok':'')+'">'+fjN(d.reel)+'%</span><span class="tm">'+d.n+' cas</span></div>';});}
h+='<div class="fi-l">Les petits % qui sont passés (moins de 20 %)</div>'+fjList(T.surprises,function(x){return fjQui(x,nm);});
h+='<div class="fi-l">Les gros % qui ont raté (40 % et plus)</div>'+fjList(T.rates,function(x){return fjQui(x,nm);});
if(T.pep){var P=T.pep;h+='<div class="fi-l">'+GEM+'Les pépites des cartes</div>';
if(!P.n)h+='<div class="small">Les pépites (le petit % avec une vraie occasion, proposé en '+(fiabLg()==='nhl'?'5e':'4e')+' choix sur les cartes) sont suivies match après match. Les premiers chiffres arrivent après la première soirée.</div>';
else{h+='<div class="small"><b>'+P.n+'</b> pépite'+(P.n>1?'s':'')+' suivie'+(P.n>1?'s':'')+' : annoncée'+(P.n>1?'s':'')+' en moyenne à <b>'+fjN(P.att)+' %</b>, passée'+(P.n>1?'s':'')+' dans <b>'+fjN(P.reel)+' %</b> des cas. '+fjMaj(fjVerd(P))+'</div>';
h+=fjList(P.der,function(x){return '<div class="fj-l"'+(x.pid?' data-pid="'+esc(String(x.pid))+'"':'')+'><span class="fj-v lo">'+x.v+'%</span><span class="fj-n"><b>'+esc(x.n)+'</b><small>'+esc(x.eq)+' &ndash; '+esc(x.opp)+' &middot; '+esc(fdate(x.d))+'</small></span><span class="fj-r'+(x.ok?'':' ko')+'">'+(x.ok?'&#10003; '+nm:'&#10007; raté')+'</span></div>';});}}
h+='<div class="fi-l">Ce qui fait passer les petits %</div>';
var fa=T.facteurs||[];
if(nc&&PV&&PV.nm&&(f.matchs||0)<60)h+='<div class="small">Avec si peu de matchs suivis, ce serait surtout du hasard : cette partie s&#39;ouvre à partir de 60 matchs. En attendant, regarde plus haut <b>&laquo;&nbsp;Ce qui compte vraiment pour un joueur&nbsp;&raquo;</b>&nbsp;: c&#39;est mesuré sur '+mil(PV.nm)+' matchs rejoués.</div>';
else if(!fa.length)h+='<div class="small">Il faut au moins 20 cas par situation pour en tirer quelque chose. Reviens après quelques soirées de matchs.</div>';
else{var bas=(T.cats||[])[0]||{};h+='<div class="small">Sous 20 %, j&#39;annonce en moyenne <b>'+fjN(bas.att)+'%</b> et ça passe en vrai <b>'+fjN(bas.reel)+'%</b> du temps. Voici les situations où les petits % passent plus (ou moins) souvent que prévu :</div>';
var net=fa.filter(function(d){return d.sig||Math.abs((d.lift||1)-1)>=0.12;}),aut=fa.filter(function(d){return net.indexOf(d)<0;});
h+=net.length?net.map(fjFac).join(''):'<div class="small"><b>Aucune situation ne se détache pour l&#39;instant</b> : les petits % passent à peu près pareil partout.</div>';
if(aut.length)h+='<details class="fj-more"><summary>'+aut.length+' autres situations sans effet net</summary>'+aut.map(fjFac).join('')+'</details>';
h+='<div class="small">&times;1 = comme les autres petits %. &times;1,5 = dans cette situation, les petits % passent 1,5 fois plus souvent que d&#39;habitude. &laquo; sûr &raquo; = l&#39;écart est trop grand pour être dû au hasard ; sans cette mention, c&#39;est peut-être de la chance.</div>';}
if(T.rq&&T.rq.length){h+='<div class="fi-l">Tous les % : ce qui les fait passer plus ou moins souvent</div><div class="small">Pour chaque situation : ce qui est vraiment arrivé, et son <b>effet propre</b> (une fois les autres situations prises en compte) : classement, course aux séries, attaque, défense et gardien adverses, forme, fatigue, place dans l&#39;alignement.'+(T.rqn!=null?' <b>'+T.rqn+'</b> cas avec tout le contexte.':'')+'</div>'+rqSplit(T.rq,rqFacJ,'situations')+'<div class="small">&times;1,20 = dans cette situation, les % passent 1,2 fois plus souvent que prévu. &times;0,80 = moins souvent : plus risqué.</div>';}
if((T.habitues||[]).length){h+='<div class="fi-l">Les habitués des petits %</div><div class="small">Ils passent souvent alors que leur % est bas.</div>';
T.habitues.forEach(function(x){h+='<div class="fj-l"'+(x.pid?' data-pid="'+esc(String(x.pid))+'"':'')+'><span class="fj-v lo">'+x.att+'%</span><span class="fj-n"><b>'+esc(x.n)+'</b><small>'+esc(x.eq)+' &middot; '+x.fois+' fois sur '+x.sur+' ('+x.reel+'%)</small></span><span class="fj-r">&times;'+fjN(x.ratio)+'</span></div>';});}
h+=nc?ncHow():'<details class="fj-how"><summary>Comment le % d&#39;un joueur est calculé</summary><div class="small"><p><b>1. Son rythme de la saison.</b> Buts (ou passes, ou points) par match depuis le début de la saison. Ex. 0,20 but par match.</p><p><b>2. Le match du soir.</b> On multiplie par (buts attendus de son équipe ce soir / sa moyenne de buts). Contre une défense qui encaisse beaucoup ou un gardien en difficulté, ça monte ; contre un gros gardien, ça baisse. Ce facteur est limité entre &times;0,6 et &times;1,6.</p><p><b>3. La formule.</b> Chance d&#39;au moins un but = 1 &minus; e<sup>&minus;rythme</sup>. Ex. 0,20 &times; 1,1 = 0,22 &rarr; 20 %.</p><p><b>Pourquoi un petit % ne grimpe pas d&#39;un coup :</b> le rythme se calcule sur toute la saison. Un but de plus sur 25 matchs ne change presque rien. C&#39;est voulu : un doublé isolé ne fait pas d&#39;un joueur un buteur. C&#39;est pour ça que ce tableau cherche plutôt <i>les situations</i> où les petits % passent.</p><p><b>Faible / Moyen / Élevé :</b> moins de 20 %, de 20 à 39 %, 40 % et plus (en surbrillance dans les fiches). &laquo; Fiable &raquo; veut dire que ce qui arrive vraiment reste dans la marge d&#39;erreur normale du hasard.</p></div></details>';
return fiPli(h,'j');}
function fjIns(lg){var el=document.getElementById('fj_'+lg);if(el)el.innerHTML=withLg(lg,function(){return fjTxt(FJ[lg]&&FJ[lg].f,lg);});}
function loadFj(lg){if(fjEnCours[lg])return;fjEnCours[lg]=1;
jget('fiabj.json?lg='+lg+'&t='+Date.now(),30000).then(function(d){fjEnCours[lg]=0;if(d&&d.ok){pvSet(d.pv,lg);PVN[lg]=d.pv?0:1;FJ[lg]={t:Date.now(),f:d.f||{n:0}};fjIns(lg);pvPaint(lg);fiabIns(lg);rqRepaint();}}).catch(function(){fjEnCours[lg]=0;});}
function fjHtml(){var lg=fiabLg();if(!FJ[lg]||Date.now()-FJ[lg].t>600000)loadFj(lg);
return '<div class="card fiab fj" id="fj_'+lg+'">'+(FJ[lg]?fjTxt(FJ[lg].f,lg):'<div class="fi-t">Fiabilité des % joueurs</div><div class="small">calcul en cours&hellip;</div>')+'</div>';}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;var b=t.closest('[data-fjt]');if(!b)return;FJT=b.getAttribute('data-fjt');
var c=b.closest('.fj');if(c){var lg=c.id.replace('fj_','');fjIns(lg);}});
/* ---------- le nouveau calcul (appris sur les anciennes saisons), NHL, KHL et Liiga : explications en clair ---------- */
var PVS={},PVN={},PVT='p';      /* la preuve de chaque ligue ; PV = celle de la ligue affichee */
Object.defineProperty(window,'PV',{get:function(){return PVS[fiabLg()]||null;}});
function pvSet(d,lg){if(d&&d.vic&&(d.k||!PVS[lg]))PVS[lg]=d;}
/* m : la Ligue Magnus ; sans m, comme la KHL (les deux donnent les buts, les passes et les tirs) */
function ncL(n,k,l,m){var g=fiabLg();return g==='khl'?k:(g==='liiga'?l:(g==='magnus'?(m!==undefined?m:k):n));}
function ncLg(){return fiabLg()==='nba'?'NBA':ncL('NHL','KHL','Liiga','Ligue Magnus');}
function mil(n){return String(Math.round(+n||0)).replace(/\B(?=(\d{3})+(?!\d))/g,'\u202f');}
function sgn(v){v=Math.round(v);return (v>0?'+':(v<0?'&minus;':''))+Math.abs(v);}
function ncMin(x,y){return Math.round(x)!==Math.round(y)?[Math.round(x)+' min',Math.round(y)+' min']:[mmss(x*60),mmss(y*60)];}
/* va-t-il jouer ? (les % sont donnes « s'il joue ») */
function ncJoue(p,a,r){if(p.pj==null||p.ab)return '';var of=(((a||{}).nx||{})[r&&r.dom?'d':'e']||{}).of,w=[];
if(of)return p.pj>=50?'<div class="clr-pj ok">&#9989; Il est dans la <b>composition officielle</b>.</div>':'<div class="clr-pj no">&#10060; Il n&#39;est <b>pas dans la composition officielle</b> : il ne devrait pas jouer. Les % ne comptent que s&#39;il joue.</div>';
if(p.mq)w.push('il a manqué '+(p.mq>1?'les '+p.mq+' derniers matchs':'le dernier match')+' de son équipe');
if(p.bl)w.push(esc(p.bl));
if(p.rs&&!w.length)w.push('il n&#39;est pas dans les 18 joueurs prévus');
if(p.pj>=90&&!w.length)return '';
return '<div class="clr-pj'+(p.pj<50?' no':'')+'"><b>'+p.pj+' %</b> de chances qu&#39;il joue ce match'+(w.length?' : '+w.join(', '):'')+'. Les % au-dessus sont valables <b>s&#39;il joue</b>.</div>';}
var NCR={gp:'encore peu de matchs dans cette ligue',bl:'blessure : pas sûr qu&#39;il joue',mq:'il vient de manquer des matchs',eq:'il vient de changer d&#39;équipe',role:'son rôle change en ce moment'};
function ncOcc(v,up){var ok=v!=null&&(v>0)===up,g=ok&&Math.abs(v)>=8;var bu=ncL(0,1,1);return (g?(up?'beaucoup'+(bu?' de buts':' d&#39;occasions'):'très peu'+(bu?' de buts':' d&#39;occasions')):(up?'un peu plus':'un peu moins')+(bu?' de buts':' d&#39;occasions')+' que la moyenne')+(ok&&Math.abs(v)>=1?' ('+sgn(v)+' %)':'');}
function ncWhy1(k,up,p,a,r,nx,adv){var t=p.ts,oc=p.oc,ec=t&&oc!=null?oc-t[0]:0,o=p.ro,d,m;
if(k==='tal'){if(p.n!=null&&p.n<25)return ['&#128202;','Seulement '+plur(p.n,'match')+' en '+ncLg()+' : on reste prudent, son % est rapproché de celui des joueurs qui ont le même rôle'];
if(up&&ec>=2)return ['&#127919;','Il a marqué '+plur(t[0],'but')+' cette saison, mais ses occasions en valaient <b>'+Math.round(oc)+'</b> : ça devrait tourner en sa faveur'];
if(!up&&ec<=-2)return ['&#127808;','Il a marqué '+plur(t[0],'but')+' cette saison alors que ses occasions en valaient <b>'+Math.round(oc)+'</b> : ça risque de se calmer'];
return up?['&#128200;','Son vrai niveau ('+ncL('tirs, occasions','tirs, passes','buts, passes','tirs, présence sur les buts')+', saisons passées) est meilleur que ses stats de cette saison']:['&#128202;','Ses stats de cette saison sont un peu flatteuses par rapport à son vrai niveau'];}
if(k==='role'){if(p.li)return ['&#9201;&#65039;','Il joue dans la <b>'+(p.li===1?'1re':p.li+'e')+' ligne</b> : '+(up?'plus haut que d&#39;habitude, donc plus de temps sur la glace':'plus bas que d&#39;habitude, donc moins de temps sur la glace')];if(o&&o.length===4){d=(o[0]+o[2])-(o[1]+o[3]);
if(Math.abs(d)>=0.4&&(d>0)===up){m=ncMin(o[0]+o[2],o[1]+o[3]);return ['&#9201;&#65039;','Il joue '+(up?'plus':'moins')+' que d&#39;habitude en ce moment : environ <b>'+m[0]+'</b> par match au lieu de '+m[1]];}
d=o[2]-o[3];if(Math.abs(d)>=0.25&&(d>0)===up)return ['&#9201;&#65039;','Il a '+(up?'plus':'moins')+' de temps en supériorité numérique en ce moment : environ <b>'+mmss(o[2]*60)+'</b> par match au lieu de '+mmss(o[3]*60)];}
return ['&#9201;&#65039;','Son rôle dans l&#39;équipe '+(up?'grandit':'se réduit')+' un peu en ce moment'];}
if(k==='eq')return ['&#9889;','Son équipe '+ncL('se crée','marque','marque')+' '+ncOcc(nx.at,up)];
if(k==='def')return ['&#128737;&#65039;',adv+' '+ncL('laisse à ses adversaires','encaisse','encaisse')+' '+ncOcc(nx.df,up)];
if(k==='gar')return ['&#129349;','Gardien adverse '+(up?'en difficulté':'très solide')+(nx.g?' ('+esc(nx.g.nom)+')':'')];
if(k==='dom')return r&&r.dom?['&#127968;','Il joue à domicile : un petit plus']:['&#9992;&#65039;','Il joue à l&#39;extérieur : un petit moins'];
if(k==='fat'){var me=r&&r.dom?a.rd:a.re,lu=r&&r.dom?a.re:a.rd;if(me===1&&lu===1)return ['&#128564;','Les deux équipes ont déjà joué la veille'];
return me===1?['&#128564;','Son équipe a déjà joué la veille : 2e match en 2 soirs']:['&#128564;',adv+' a déjà joué la veille : une défense plus fatiguée'];}
if(k==='ser')return ['&#127942;','Séries : les matchs sont plus serrés, on marque un peu moins'];
if(k==='auto')return ['&#9881;&#65039;','Petit réglage automatique, d&#39;après les derniers matchs de toute la ligue'];
return null;}
function ncWhy(p,a,r){var nx=((a&&a.nx)||{})[r&&r.dom?'d':'e']||{},adv=esc((r&&r.opp)||'L\'adversaire'),out=[],ab=function(v){return Math.abs(Math.log(Math.max(0.01,v)));};
(p.fx||[]).map(function(z){return [z[0],Math.abs(z[3]-1)>=0.02?z[3]:(Math.abs(z[1]-1)>=0.02?z[1]:1)];}).filter(function(z){return z[1]!==1;}).sort(function(x,y){return ab(y[1])-ab(x[1]);}).slice(0,4)
.forEach(function(z){var w=ncWhy1(z[0],z[1]>1,p,a,r,nx,adv);if(w){w.push(z[1]>1);out.push(w);}});return out;}
/* le calcul etape par etape : de sa moyenne de la saison au % de ce soir, en points de % */
var NCL={tal:'Son vrai niveau',role:'Son temps de jeu en ce moment',eq:'L&#39;attaque de son équipe',def:'La défense adverse',gar:'Le gardien adverse',dom:'Domicile ou extérieur',fat:'La fatigue (match la veille)',auto:'Réglage automatique',ser:'Match de séries'};
function ncFx(p,a){var F=p.fx||[],n=F.length,ks=['but','passe','point'],X=p.x||[p.but,p.passe,p.point],V=[0,1,2].map(function(i){var v=+X[i],L=[];for(var j=n-1;j>=0;j--){L[j+1]=j===n-1?p[ks[i]]:Math.round(v);v=F[j][1+i]>0?v/F[j][1+i]:v;}L[0]=p.ts?p.b0[i]:(n?Math.round(v):p[ks[i]]);return L;}),
td=function(v){return '<td class="'+(v>0?'up':(v<0?'dn':'eq'))+'">'+(v>0?'+'+v:(v<0?'&minus;'+(-v):'='))+'</td>';},
h='<div class="fx"><div class="fx-h">Le calcul, étape par étape</div><table class="nfx"><tr><th></th><th>But</th><th>Passe</th><th>Point</th></tr><tr><td>'+(p.ts?'Sa moyenne de la saison<small>'+plur(p.ts[2],'match')+'</small>':'Son niveau des saisons passées')+'</td>'+V.map(function(L){return '<td>'+L[0]+' %</td>';}).join('')+'</tr>';
F.forEach(function(z,j){h+='<tr><td>'+(z[0]==='role'&&p.li?'Sa ligne en ce moment':(z[0]==='role'&&LG==='magnus'?'Son rôle en ce moment':NCL[z[0]]||esc(z[0])))+'</td>'+V.map(function(L){return td(L[j+1]-L[j]);}).join('')+'</tr>';});
return h+'<tr class="fin"><td>Ses chances s&#39;il joue</td><td>'+p.but+' %</td><td>'+p.passe+' %</td><td>'+p.point+' %</td></tr></table><div class="small">Chaque ligne ajoute ou enlève des points de %. &laquo; = &raquo; : ça ne change presque rien pour lui. Ces effets sont appris sur '+(a.rq&&a.rq.n?'<b>'+mil(a.rq.n)+' matchs de '+ncLg()+'</b>':'les anciens matchs de '+ncLg())+', pas choisis à la main.</div></div>';}
function ncHow(){return '<details class="fj-how"><summary>Comment le % d&#39;un joueur est calculé</summary><div class="small"><p><b>1. Son vrai niveau.</b> Le site suit chaque joueur match après match depuis '+ncL('5 saisons : buts, passes, tirs et qualité des occasions. Un but heureux compte moins qu&#39;une série de grosses occasions.','2 saisons et demie : buts, passes, tirs et minutes jouées. Un joueur qui tire beaucoup finit par marquer.','3 saisons et demie : buts, passes, et la ligne où il jouait.','2 saisons et demie : buts, passes et tirs arrêtés par le gardien. Un joueur qui tire beaucoup finit par marquer.')+' Les matchs récents comptent plus que les anciens.</p><p><b>2. Son rôle ce soir.</b> '+ncL('Son temps de jeu en ce moment, à égalité et en supériorité numérique.','Son temps de jeu en ce moment.','Sa ligne (de la 1re à la 4e) : celle de la composition officielle dès qu&#39;elle sort, sinon celle de son dernier match.','La Ligue Magnus ne publie pas le temps de jeu : le site regarde s&#39;il est souvent sur la glace quand son équipe marque, ces derniers matchs.')+'</p><p><b>3. Le match.</b> L&#39;attaque de son équipe, la défense adverse, le lieu'+ncL(', la fatigue (match la veille), et un peu le gardien adverse','',', la fatigue (match la veille)',', la fatigue (match la veille)')+'.</p><p><b>4. La formule.</b> On obtient un nombre de buts attendus. Ex. 0,40 but attendu &rarr; 1 &minus; e<sup>&minus;0,40</sup> = 33 % de chances de marquer au moins une fois.</p><p><b>Pourquoi un % ne grimpe pas après un gros match :</b> un doublé isolé, c&#39;est souvent de la chance. En rejouant les anciens matchs, on voit que tenir compte du niveau sur la durée tombe bien plus juste.</p></div></details>';}
/* la victoire, en clair : on part de 50-50, chaque chose ajoute ou enleve des points au favori */
function ncRqL(k,v,a){var R=a.rq,D=R.fav==='d',fav=esc(D?a.dom:a.ext),adv=esc(D?a.ext:a.dom),up=v>0,qui=up?fav:adv,cf=(S.eq[D?a.dom:a.ext]||{}).cx,ca=(S.eq[D?a.ext:a.dom]||{}).cx,gf=D?a.gd:a.ge,ga=D?a.ge:a.gd,rf=D?a.rd:a.re,ro=D?a.re:a.rd;
var g=function(x){return x?esc(shortN(x.nom))+(x.p<80?' ('+x.p+' % de chances de débuter)':''):'?';};
if(k==='nniv')return [qui+' est la plus forte des deux équipes',(cf&&ca?'au classement : '+fav+' '+rqOrd(cf.rk)+', '+adv+' '+rqOrd(ca.rk)+'. ':'')+'Ici on compte '+ncL('les occasions créées et laissées','les buts marqués et encaissés','les buts et les occasions')+', pas les points'];
if(k==='ndom')return [qui+' joue à domicile',''];
if(k==='ngar')return ['Avantage gardien pour '+qui,g(gf)+' contre '+g(ga)];
if(k==='nfat')return [rf===1&&ro===1?'Les deux équipes ont joué la veille':(rf===1?fav:adv)+' a déjà joué la veille','2e match en 2 soirs'];
if(k==='nabs')return ['Joueurs présents : avantage '+qui,'absents et retours de chaque côté'];
return [RQL[k]||esc(k),''];}
function ncTrV(p){var t=null;((PV&&PV.vic&&PV.vic.tr)||[]).forEach(function(b){if(p>=b[0]&&(p<b[1]||b[1]>=100))t=b;});return t;}
function ncBande(z){return z[0]<=0?'moins de '+z[1]+' %':(z[1]>=100?z[0]+' % et plus':z[0]+' à '+(z[1]-1)+' %');}
function ncRq(a){var R=a.rq,D=R.fav==='d',fav=D?a.dom:a.ext,adv=D?a.ext:a.dom,ft=S.eq[fav]||{},t=ncTrV(R.p);if(!PV&&FIAB[fiabLg()]===undefined)loadFiab(fiabLg());
var h='<div class="rq-top"><div class="rq-big nv'+R.nv+'"><b>'+R.p+'%</b><span>de gagner</span></div><div class="rq-sum">Favori : <b>'+esc(ft.nom||fav)+'</b>, environ '+surDix(R.p)+' de gagner (prolongation comprise).<br><span class="rq-nv nv'+R.nv+'">Risque '+RQN[R.nv]+'</span> &asymp; '+(100-R.p)+' % de chances que '+esc(fav)+' perde.</div></div>';
if(a.ap)h+='<div class="gtnote">Calculé après le début du match : seulement indicatif, pas compté dans la fiabilité.</div>';
h+='<div class="fi-l">D&#39;où vient ce %</div><div class="small">On part de <b>50-50</b>, puis chaque chose ajoute ou enlève des points à '+esc(fav)+'&nbsp;:</div>';
var L=R.f||[];if(!L.length)h+='<div class="small">Rien ne les départage vraiment : c&#39;est du 50-50.</div>';
L.forEach(function(x){var v=x[1],q=ncRqL(x[0],v,a);h+='<div class="rq-f '+(v>0?'up':'dn')+'"><span class="rq-ar">'+(v>0?'&#9650;':'&#9660;')+'</span><span class="rq-fl">'+q[0]+(q[1]?'<small>'+q[1]+'</small>':'')+'</span><span class="rq-fv">'+rqPt(v)+'</span></div>';});
h+='<div class="rq-f fin"><span class="rq-ar">=</span><span class="rq-fl">'+esc(fav)+' gagne</span><span class="rq-fv">'+R.p+' %</span></div>';
if(t)h+='<div class="fi-l">Est-ce que ce % tient la route&nbsp;?</div><div class="small">Sur <b>'+mil(PV.nm)+' matchs rejoués</b>, quand le site donnait <b>'+ncBande(t)+'</b> au favori, il a gagné <b>'+fjN(t[4])+' %</b> du temps ('+mil(t[2])+' matchs). Une surprise reste toujours possible.</div>';
h+='<div class="fi-l">Le contexte</div>'+rqCtx(a);
if(R.j)h+='<div class="fi-l">Les chances des joueurs dans ce match</div>'+rqJ(a);
return h+'<details class="fj-how"><summary>Comment c&#39;est calculé</summary><div class="small"><p><b>1.</b> Le niveau de chaque équipe : '+ncL('les occasions qu&#39;elle crée et qu&#39;elle laisse','les buts qu&#39;elle marque et qu&#39;elle encaisse','les buts et les occasions, pour et contre')+', match après match depuis '+ncL('5','5','5','7')+' saisons. Les matchs récents comptent plus.</p><p><b>2.</b> On ajoute '+ncL('le domicile, les gardiens probables, la fatigue et les joueurs présents ou absents','le domicile','le domicile et la fatigue','le domicile et la fatigue')+'.</p><p><b>3.</b> On obtient les buts attendus de chaque équipe, puis la chance de gagner, prolongation et tirs au but compris.</p><p><b>4.</b> Tout est appris sur les anciens matchs, puis vérifié sur des matchs que le calcul n&#39;avait jamais vus (la preuve est dans Plus, « Les % sont-ils justes ? »).</p><p><b>Risque :</b> faible si le favori a au moins 68 %, modéré de 58 à 67 %, élevé en dessous. Au hockey, le hasard compte beaucoup : même les meilleures équipes perdent souvent.</p></div></details>';}
/* ---------- LA PREUVE : anciens matchs rejoues, ancien calcul contre nouveau ---------- */
var PVQ={b:['But','de marquer'],a:['Passe','de faire une passe'],p:['Point','de faire un point'],'2':['2+ pts','de faire 2 points ou plus'],v:['Victoire','de victoire']};
function pvD(){return PVT==='v'?PV.vic:(PV.k||{})[PVT];}
function pvGraph(D){var N=D.tr||[],O=D.tro||[],lo=PVT==='v'?40:0,hi=0;N.concat(O).forEach(function(z){hi=Math.max(hi,z[3],z[4]);});hi=Math.min(100,Math.ceil((hi+3)/10)*10);
var W=340,H=286,L=30,R=12,T=22,B=36,st=hi-lo>50?20:10,X=function(v){return (L+(v-lo)/(hi-lo)*(W-L-R)).toFixed(1);},Y=function(v){return (H-B-(v-lo)/(hi-lo)*(H-T-B)).toFixed(1);},g='';
for(var v=lo;v<=hi;v+=st)g+='<line class="pv-gl" x1="'+L+'" y1="'+Y(v)+'" x2="'+(W-R)+'" y2="'+Y(v)+'"/><text x="'+(L-6)+'" y="'+(+Y(v)+4)+'" text-anchor="end">'+v+'</text><text x="'+X(v)+'" y="'+(H-B+16)+'" text-anchor="middle">'+v+'</text>';
var li=function(Q,c){return '<polyline class="pv-l '+c+'" points="'+Q.map(function(z){return X(z[3])+','+Y(z[4]);}).join(' ')+'"/>'+Q.map(function(z,i){return '<circle class="pv-p '+c+'" data-pvc="'+c+i+'" cx="'+X(z[3])+'" cy="'+Y(z[4])+'" r="'+(c==='n'?5:4)+'"/>';}).join('');},
ht=function(Q,c){return Q.map(function(z,i){return '<circle class="pv-h" data-pvp="'+c+i+'" tabindex="0" role="button" aria-label="'+pvLu(c+i).replace(/<[^>]+>/g,'')+'" cx="'+X(z[3])+'" cy="'+Y(z[4])+'" r="13"/>';}).join('');},
ln=N[N.length-1],lo_=O[O.length-1];
return '<div class="pv-g"><svg viewBox="0 0 '+W+' '+H+'" role="group" aria-label="Pourcentage annoncé et pourcentage arrivé, ancien et nouveau calcul">'+g+
'<text class="pv-ax" x="2" y="10">% vraiment arrivé</text><text class="pv-ax" x="'+(W-R)+'" y="'+(H-3)+'" text-anchor="end">% annoncé par le site</text>'+
'<line class="pv-id" x1="'+X(lo)+'" y1="'+Y(lo)+'" x2="'+X(hi)+'" y2="'+Y(hi)+'"/>'+(ln&&hi-ln[3]<24?'<text class="pv-lb" x="'+(+X(lo+(hi-lo)*.17)+6)+'" y="'+(+Y(lo+(hi-lo)*.17)+14)+'">parfait</text>':'<text class="pv-lb" x="'+(+X(hi)-26)+'" y="'+(+Y(hi)+11)+'" text-anchor="end">parfait</text>')+
li(O,'o')+li(N,'n')+(lo_?'<text class="pv-lb" x="'+X(lo_[3])+'" y="'+(+Y(lo_[4])+19)+'" text-anchor="middle">ancien</text>':'')+(ln?'<text class="pv-lb f" x="'+(+X(ln[3])-9)+'" y="'+(+Y(ln[4])-8)+'" text-anchor="end">nouveau</text>':'')+ht(O,'o')+ht(N,'n')+'</svg>'+
'<div class="pv-lg"><span><i class="n"></i>nouveau calcul</span><span><i class="o"></i>ancien calcul</span><span><i class="id"></i>parfait : annoncé = arrivé</span></div><div class="pv-r" id="pvr" aria-live="polite">Touche un point pour lire ses chiffres.</div></div>';}
function pvLu(c){var D=pvD(),z=((c.charAt(0)==='n'?D.tr:D.tro)||[])[+c.slice(1)];if(!z)return '';return '<b>'+(c.charAt(0)==='n'?'Nouveau':'Ancien')+' calcul</b>, annoncé '+ncBande(z)+' : en moyenne <b>'+fjN(z[3])+' %</b> annoncé, <b>'+fjN(z[4])+' %</b> arrivé ('+mil(z[2])+(PVT==='v'?' matchs':' cas')+')';}
function pvLignes(Q){return Q.map(function(z){return '<tr><td>'+ncBande(z)+'</td><td>'+fjN(z[3])+' %</td><td><b>'+fjN(z[4])+' %</b></td><td>'+mil(z[2])+'</td></tr>';}).join('');}
function pvType(){var D=pvD();if(!D)return '<div class="small">Chargement&hellip;</div>';var N=D.tr||[],O=D.tro||[],n=N[N.length-1],o=O[O.length-1],h='<div class="pv-k"><div><span>Écart moyen entre le % annoncé et la réalité</span><b>'+rqPt(D.ec[1]).replace('+','')+'</b><small>ancien calcul : '+rqPt(D.ec[0]).replace('+','')+'</small></div>';
h+=PVT==='v'?'<div><span>Le favori annoncé a gagné</span><b>'+fjN(D.taux[1])+' %</b><small>ancien calcul : '+fjN(D.taux[0])+' %</small></div></div>':
'<div><span>Les 5 plus gros % de chaque soir ont réussi</span><b>'+D.top[1]+' %</b><small>ancien calcul : '+D.top[0]+' %</small></div></div>';
if(n&&o)h+='<div class="pv-s"><p>Avant : quand le site annonçait <b>'+Math.round(o[3])+' %</b> de chances '+PVQ[PVT][1]+', ça n&#39;arrivait que <b>'+Math.round(o[4])+' fois sur 100</b>.</p><p>Maintenant : quand il annonce <b>'+Math.round(n[3])+' %</b>, ça arrive <b>'+Math.round(n[4])+' fois sur 100</b>.</p></div>';
return h+pvGraph(D)+(PVT==='v'?'<div class="small">La victoire reste le plus dur à prévoir : au hockey, le hasard compte beaucoup, et même le meilleur favori perd plus d&#39;une fois sur 4.</div>':'')+'<details class="fj-more"><summary>Tous les chiffres</summary><table class="pv-t"><tr><th>% annoncé</th><th>moyenne</th><th>arrivé</th><th>'+(PVT==='v'?'matchs':'cas')+'</th></tr><tr class="s"><td colspan="4">Nouveau calcul</td></tr>'+pvLignes(N)+'<tr class="s"><td colspan="4">Ancien calcul</td></tr>'+pvLignes(O)+'</table></details>';}
function pvEff(){var E=PV.eff;if(!E)return '';var m=16,ba=function(lo,hi){return '<div class="pv-b" aria-hidden="true">'+(lo<0?'<span class="dn" style="right:50%;width:'+Math.min(50,-lo/m*50)+'%"></span>':'')+(hi>0?'<span class="up" style="left:50%;width:'+Math.min(50,hi/m*50)+'%"></span>':'')+'<i></i></div>';},
li=function(t,s,lo,hi){var pc=function(v){return sgn(v)+' %';};return '<div class="pv-e"><div class="pv-et"><span>'+t+(s?'<small>'+s+'</small>':'')+'</span><b>'+(Math.abs(lo)<1&&Math.abs(hi)<1?'presque 0':(lo===hi?pc(hi):'de '+pc(lo)+' à '+pc(hi)))+'</b></div>'+ba(Math.min(lo,0),Math.max(hi,0))+'</div>';},h='<div class="fi-l">Ce qui compte vraiment pour un joueur</div><div class="small"><b>Son vrai niveau d&#39;abord</b>, de très loin. Ensuite, voici de combien chaque chose fait monter ou baisser ses chances&nbsp;:</div>';
h+=li('La défense adverse','de la plus solide à la plus perméable',E.def[0],E.def[1]);
if(E.role)h+=li(ncL('Son temps de jeu en ce moment','Son temps de jeu en ce moment','Sa ligne en ce moment','Son rôle en ce moment'),LG==='magnus'?'s&#39;il est moins, ou plus, souvent là quand son équipe marque':'s&#39;il joue moins, ou plus, que d&#39;habitude',E.role[0],E.role[1]);
h+=li('Son équipe a joué la veille','',E.fat,E.fat)+li('L&#39;adversaire a joué la veille','',E.advfat,E.advfat)+li('L&#39;attaque de son équipe','de la moins bonne à la meilleure',E.att[0],E.att[1])+li('Jouer à domicile','',E.dom,E.dom)+(E.gar?li('Le gardien adverse','il change peu de chose pour UN joueur, mais il compte pour la victoire',E.gar[0],E.gar[1]):'');
return h+'<div class="small">Exemple : un joueur à 40 % qui affronte une défense très perméable monte à environ '+Math.round(100*(1-Math.pow(0.6,1+E.def[1]/100)))+' %.</div>';}
var PVCR=[['flamme','&#128293; Un point à chacun de ses 2 derniers matchs (ou plus) contre cette équipe'],['serie_pt','Un point à chacun de ses 4 derniers matchs, ou plus'],['forme_haut','En pleine forme : bien plus de points que d&#39;habitude sur 5 matchs'],['buteur_chaud','&#127919; Buteur chaud : 3 buts ou plus en 5 matchs'],['forme_bas','En méforme sur ses 5 derniers matchs'],['disette','Aucun point depuis 6 matchs : «&nbsp;c&#39;est son tour&nbsp;»'],['bete_noire','Sa bête noire : aucun point à ses derniers matchs contre cette équipe']];
function pvCro(){var C=PV.cro;if(!C)return '';return '<details class="fj-more"><summary>La forme, les séries, les flammes : est-ce que ça change quelque chose&nbsp;?</summary><div class="small">On a pris tous les matchs rejoués où le joueur était dans cette situation, et on a comparé notre % à ce qui est arrivé&nbsp;:</div><table class="pv-t"><tr><th>Situation</th><th>annoncé</th><th>arrivé</th><th>cas</th></tr>'+PVCR.map(function(z){var c=C[z[0]];return c?'<tr><td>'+z[1]+'</td><td>'+Math.round(c[1])+' %</td><td><b>'+Math.round(c[2])+' %</b></td><td>'+mil(c[0])+'</td></tr>':'';}).join('')+'</table><div class="small"><b>Notre % tombait déjà juste à chaque fois</b> ('+ncL('à 1 ou 2 points près','à quelques points près : normal, il y a peu de cas','à quelques points près : normal, il y a peu de cas')+'). Un joueur en série passe souvent… parce qu&#39;il est bon, et ça, le % le sait déjà. Ajouter un bonus «&nbsp;il est en feu&nbsp;» rendrait le % faux.</div></details>';}
function pvIn(){if(!PV||!PV.k)return '<div class="fi-t">&#9989; La preuve : des anciens matchs rejoués</div><div class="small">chargement&hellip;</div>';var A=PV.aff,G=PV.gard,E=(PV.pep||{}).p;
return '<div class="fi-t">&#9989; La preuve : '+mil(PV.nm)+' matchs rejoués</div><div class="small">Le site a étudié <b>'+mil(PV.etu||PV.nm)+' matchs de '+ncLg()+'</b> ('+(PV.sais||5)+' saisons). Pour vérifier ses %, il a <b>rejoué '+mil(PV.nm)+' matchs</b> (toute la saison dernière et le début de celle-ci) avec des réglages appris seulement sur les saisons d&#39;avant, <b>sans connaître les résultats</b>.'+(PV.njm?' Pour les joueurs, le contrôle porte sur <b>cette saison</b> : '+mil(PV.njm)+' matchs, '+mil(PV.nj)+' cas.':'')+' Voici ce qu&#39;il annonçait, et ce qui est vraiment arrivé.</div>'+
'<div class="pv-2"><div><div class="fj-tabs pv-tabs">'+['b','a','p','2','v'].map(function(k){return '<button data-pvt="'+k+'" class="'+(PVT===k?'on':'')+'" aria-pressed="'+(PVT===k)+'">'+PVQ[k][0]+'</button>';}).join('')+'</div><div id="pvb">'+pvType()+'</div></div><div>'+pvEff()+pvCro()+
'<details class="fj-more"><summary>Autres vérifications</summary>'+(A?'<div class="fi-r"><span>Joueurs affichés qui ont vraiment joué</span><span class="fi-v ok">'+fjN(A[1])+' %</span><span class="tm">'+(A[2]?'annoncé':'avant')+' : '+fjN(A[0])+' %</span></div>':'')+(G?'<div class="fi-r"><span>Le gardien annoncé a bien débuté</span><span class="fi-v ok">'+fjN(G[1])+' %</span><span class="tm">annoncé : '+fjN(G[0])+' %</span></div>':'')+(E&&E[0]?'<div class="fi-r"><span>&#128142; Pépites « point » qui sont passées</span><span class="fi-v ok">'+fjN(E[3])+' %</span><span class="tm">annoncé : '+fjN(E[2])+' %</span></div>':'')+'</details>'+
'<div class="small">Chaque nuit, le site relit les matchs terminés et met à jour le niveau de chaque joueur'+(PV.jusq?' (à jour jusqu&#39;au '+PV.jusq.slice(8,10)+'/'+PV.jusq.slice(5,7)+')':'')+'.</div></div></div>';}
function pvHtml(){var lg=fiabLg();return PVN[lg]?'':'<div class="card fiab pv" id="pv_'+lg+'">'+pvMot(pvIn())+'</div>';}
/* Ligue Magnus : pas d'ancien calcul sur le site ; la comparaison se fait avec une simple moyenne de la saison */
function pvMot(h){return fiabLg()!=='magnus'?h:h.replace(/Avant : quand le site annonçait/g,'Avec une simple moyenne de la saison : quand elle annonçait').replace(/Maintenant : quand il annonce/g,'Avec le calcul du site : quand il annonce').replace(/ancien calcul/g,'simple moyenne').replace(/Ancien calcul/g,'Simple moyenne').replace(/nouveau calcul/g,'calcul du site').replace(/Nouveau calcul/g,'Calcul du site').replace(/>ancien</g,'>moyenne<').replace(/>nouveau</g,'>le site<').replace('ancien et calcul du site','simple moyenne et calcul du site');}
function pvPaint(lg){var el=document.getElementById('pv_'+lg);if(!el)return;if(PVN[lg]){el.style.display='none';return;}el.innerHTML=withLg(lg,function(){return pvMot(pvIn());});}
function pvPt(t){withLg(LG,function(){pvPt0(t);});}
function pvPt0(t){var b=t&&t.closest?t.closest('[data-pvp]'):null;if(!b)return;var c=b.getAttribute('data-pvp'),r=document.getElementById('pvr'),g=b.closest('svg');if(!r||!PV||!PV.k)return;r.innerHTML=pvMot(pvLu(c));if(g){var o=g.querySelector('.pv-p.on');if(o)o.classList.remove('on');var n=g.querySelector('[data-pvc="'+c+'"]');if(n)n.classList.add('on');}}
['click','mouseover','focusin'].forEach(function(e){document.addEventListener(e,function(ev){var t=ev.target;if(t&&t.closest&&t.closest('[data-pvp]'))pvPt(t);});});
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;var b=t.closest('[data-pvt]');if(!b||!PVS[LG])return;PVT=b.getAttribute('data-pvt');var L=b.parentNode.children;for(var i=0;i<L.length;i++){var on=L[i]===b;L[i].classList.toggle('on',on);L[i].setAttribute('aria-pressed',String(on));}var el=document.getElementById('pvb');if(el)el.innerHTML=withLg(LG,function(){return pvMot(pvType());});});
/* ---------- chances d'un joueur pour son prochain match (fiche) ---------- */
function chVieux(a){var t=Date.parse((a&&a.utc)||'');return !isNaN(t)&&Date.now()-t>5*3600000;}
function chFind(D,id){if(!D)return null;var r=null,r0=null;id=String(id);
function scan(a,jour){if(r)return;[['jd',a.dom,a.ext,1],['je',a.ext,a.dom,0]].forEach(function(t){if(r)return;(a[t[0]]||[]).forEach(function(p){if(!r&&String(p.id)===id)r={p:p,a:a,eq:t[1],opp:t[2],dom:t[3],jour:jour};});});}
/* NHL, nouveau calcul : les autres joueurs de l'effectif (pas dans les 18 prevus) ont aussi leurs chances, s'ils jouent */
function autre(a,jour){[['jxd',a.dom,a.ext,1],['jxe',a.ext,a.dom,0]].forEach(function(t){(a[t[0]]||[]).forEach(function(p){if(!r&&String(p.id)===id)r={p:p,a:a,eq:t[1],opp:t[2],dom:t[3],jour:jour};});});}
(D.an||[]).forEach(function(a){if(chVieux(a)){if(!r&&!r0){scan(a,'');r0=r;r=null;if(r0)r0.vx=1;}return;}scan(a,'');});
if(!r)(D.an||[]).forEach(function(a){if(a.nc&&!chVieux(a))autre(a,'');});
if(!r){var av=D.av||(D===S&&typeof AV!=='undefined'&&AV?AV:null);(av||[]).forEach(function(d){(d.games||[]).forEach(function(a){scan(a,d.date||a.jour||'');if(!r&&a.nc)autre(a,d.date||a.jour||'');});});}
return r||r0;}
function chSoir(D,id){var r=chFind(D,id);if(!r)return '';var p=r.p,a=r.a;
var T=[['But',p.but,40],['Passe',p.passe,40],['Point',p.point,50],['2 pts ou +',p.p2,25]];
return '<div class="card chs"><div class="fi-t">'+(r.jour?'Ses chances au prochain match':'Ses chances ce soir')+'</div><div class="chs-m">'+esc(r.eq)+(r.dom?' vs ':' @ ')+esc(r.opp)+' &middot; '+esc(r.jour?vQuand(r.jour,a.heure):a.heure||'')+'</div><div class="chs-g">'+
T.map(function(t){return '<div class="chs-t'+(t[1]!=null&&t[1]>=t[2]?' hi':'')+'"><b class="cnt" data-v="'+(t[1]==null?0:t[1])+'">'+(t[1]==null?'–':t[1])+'</b><i>%</i><span>'+t[0]+'</span></div>';}).join('')+
'</div>'+(p.ab?'<div class="fx-ab">Absent : '+esc(p.bl||'blessé')+'. Il ne figure pas sur les cartes.</div>'+(p.si&&a.nc?'<div class="small">S&#39;il jouait : but <b>'+p.si[0]+' %</b> &middot; passe <b>'+p.si[1]+' %</b> &middot; point <b>'+p.si[2]+' %</b></div>':''):clairHtml(p,a,r))+(p.b0?'<details class="fxd"><summary>Voir le calcul détaillé</summary>'+fxHtml(p,a)+'</details>':a.nc?'':'<div class="small">Sa moyenne de la saison, ajustée au match : force de l&#39;adversaire, son gardien et le lieu. &laquo; 2 pts ou + &raquo; = au moins 2 points (buts + passes) dans le match.</div>')+'</div>';}
/* ---------- EN CLAIR : le % explique simplement (debutants) ---------- */
var NIV={but:[40,30,20,10],passe:[50,38,25,12],point:[65,55,40,25],p2:[30,20,12,6]},NIVL=['Top','Bon','Moyen','Faible','Très faible'];
function nivDe(k,v){var t=NIV[k]||NIV.point,i=0;while(i<4&&v<t[i])i++;return i;}
function surDix(v){if(v==null)return '';if(v<=0)return 'aucune chance';if(v>=30){var x=Math.round(v/10);return x+' chance'+(x>1?'s':'')+' sur 10';}return '1 chance sur '+Math.max(2,Math.round(100/v));}
function coteJ(v){return v>0?fjN((100/v).toFixed(2)):'–';}
var CFL=['faible','moyenne','élevée'],CFR={gp:'peu de matchs joués cette saison',bl:'blessure : pas sûr qu&#39;il joue',mq:'il vient de manquer des matchs',fo:'ses derniers matchs ne sont pas encore lus',role:'son temps de jeu change en ce moment',gar:'on ne sait pas encore quel gardien adverse jouera',ecart:'les calculs ne sont pas tous d&#39;accord'};
function cfDots(c,sm){c=+c;return '<span class="cfd'+(sm?' sm':'')+' cf'+c+'"'+(sm?' title="Confiance du calcul : '+CFL[c]+'"':' aria-hidden="true"')+'><i></i><i></i><i></i></span>';}
function mmss(s){s=Math.round(+s||0);return Math.floor(s/60)+':'+('0'+(s%60)).slice(-2);}
function plur(n,m){return n+' '+m+(n>1?'s':'');}
function fxD(z){return Math.abs(z[1]-1)>Math.abs(z[3]-1)?z[1]:z[3];}
function whyOne(p,z,nx){var k=z[0],up=fxD(z)>=1,g=(nx||{}).g,f=p.f5,t=p.ts;
if(k==='tal'){if(t&&t[2]<10)return ['&#128202;','Seulement '+plur(t[2],'match')+' joué'+(t[2]>1?'s':'')+' cette saison : on reste prudent'];
if(t&&t[1]>0&&Math.abs(z[1]-1)>=0.08)return up?['&#127919;','Il tire beaucoup mais marque peu ('+t[0]+' buts sur '+t[1]+' tirs) : ça devrait tourner en sa faveur']:['&#127808;','Il marque beaucoup par rapport à ses tirs ('+t[0]+' buts sur '+t[1]+' tirs) : ça risque de se calmer'];
return up?['&#128200;','Son vrai niveau est un peu meilleur que ses stats de la saison']:['&#128202;','Ses stats de la saison sont un peu flatteuses : on reste prudent'];}
if(k==='gar'){if(!g)return null;if(g.rp)return ['&#129349;','Gardien adverse probable : le remplaçant, '+esc(g.nom)+(g.b2b?' (le n°1 a joué la veille)':'')+(up?' : plus facile à battre':'')];
return up?['&#129349;','Le gardien adverse ('+esc(g.nom)+') est moins imbattable que ses chiffres ne le laissent croire']:['&#129349;','Gardien adverse plus solide que d&#39;habitude pour son équipe ('+esc(g.nom)+')'];}
if(k==='pp'){var pk=nx&&nx.pk!=null?' ('+fjN(nx.pk)+' % d&#39;infériorités tuées, moyenne '+fjN(nx.pkl)+' %)':'';
return up?['&#9889;','L&#39;adversaire encaisse souvent quand il a un joueur pénalisé'+pk+(p.ppg?' et il a marqué '+plur(p.ppg,'but')+' en supériorité':'')]:['&#9889;','L&#39;adversaire défend très bien quand il a un joueur pénalisé'+pk];}
if(k==='role'&&p.tm)return ['&#9201;','Il joue '+(up?'plus':'moins')+' que d&#39;habitude ces derniers matchs ('+mmss(p.tm[0])+' par match au lieu de '+mmss(p.tm[1])+')'];
if(k==='forme'&&f)return up?['&#128293;','En forme : '+plur(f[3],'point')+' et '+plur(f[4],'tir')+' sur ses '+f[0]+' derniers matchs, mieux que d&#39;habitude']:['&#10052;','Un peu moins bien que d&#39;habitude : '+plur(f[3],'point')+' sur ses '+f[0]+' derniers matchs'];
if(k==='mq')return ['&#9888;','Il a manqué '+plur(p.mq||1,'match')+' de son équipe : il revient peut-être de blessure'];
if(k==='bl')return ['&#129657;','Blessure'+(p.bl?' ('+esc(p.bl)+')':'')+' : pas sûr qu&#39;il joue'];
if(k==='niv')return ['&#128269;','Le suivi a vu que nos % de ce niveau passent un peu '+(up?'plus':'moins')+' souvent que prévu'];
if(k==='sit')return ['&#129517;','Le contexte du match lui est '+(up?'favorable':'défavorable')+' (appris par le suivi)'];
if(k==='ligne')return ['&#127954;','Sa place dans l&#39;alignement '+(up?'l&#39;avantage':'le désavantage')+' (appris par le suivi)'];
if(k==='hist')return ['&#128203;','Avec nos %, il passe '+(up?'plus':'moins')+' souvent que prévu'];
if(k==='auto')return ['&#9881;','Correction automatique : nos % de ce niveau étaient un peu trop '+(up?'bas':'hauts')];
return null;}
function whyList(p,a,r){var nx=((a&&a.nx)||{})[r&&r.dom?'d':'e'],out=[];(p.fx||[]).forEach(function(z){if(out.length>=4)return;var w=whyOne(p,z,nx);if(w){w.push(fxD(z)>=1);out.push(w);}});return out;}
function clairHtml(p,a,r){var L=[['but','But',p.but],['passe','Passe',p.passe],['point','Point',p.point],['p2','2 pts ou +',p.p2]],h='<div class="clr"><div class="clr-h">En clair</div>';
L.forEach(function(x){if(x[2]==null)return;var n=nivDe(x[0],x[2]);h+='<div class="clr-r"><span class="clr-t">'+x[1]+'</span><b class="clr-p">'+x[2]+' %</b><span class="clr-s">&asymp; '+surDix(x[2])+'</span><span class="niv n'+n+'">'+NIVL[n]+'</span></div>';});
var v=p.point;if(v!=null){var fo=Math.round(v/10);h+='<div class="clr-ex">Sur 10 matchs comme celui-ci, il ferait au moins un point environ <b>'+fo+' fois</b>'+(fo<10?', et aucun point les '+(10-fo)+' autres.':'.')+'</div>';}
var nc=!!(a&&a.nc);if(nc)h+=ncJoue(p,a,r);
if(p.cf!=null)h+='<div class="clr-cf">'+cfDots(p.cf)+'<span>Confiance du calcul : <b>'+CFL[p.cf]+'</b>'+((p.cfr||[]).length?' &middot; '+(nc&&p.cf===2?'petite réserve : ':'')+p.cfr.map(function(k){return (nc?NCR:CFR)[k]||'';}).filter(Boolean).join(', '):(p.cf===2?' &middot; assez d&#39;informations pour croire à ce %':''))+'</span></div>';
var W=nc?ncWhy(p,a,r):whyList(p,a,r);if(W.length)h+='<div class="clr-w"><div class="clr-wh">Pourquoi ce % ?</div>'+W.map(function(w){return '<div class="clr-wi '+(w[2]?'up':'dn')+'"><span class="ic">'+w[0]+'</span><span>'+w[1]+'</span></div>';}).join('')+'</div>';
h+='<div class="clr-cj">Cote juste : but <b>'+coteJ(p.but)+'</b> &middot; point <b>'+coteJ(p.point)+'</b><small>Si un site de paris propose plus, le pari est bien payé pour le risque ; moins, il ne l&#39;est pas. Aucun % n&#39;est une certitude.</small></div>';
return h+'<button class="clr-g" data-guide="1">&#127891; Comprendre les % (guide débutant)</button></div>';}
var FXL={tal:'Son vrai niveau (tirs, matchs joués)',pp:'Supériorité numérique face à cet adversaire',role:'Temps de jeu sur ses 5 derniers matchs',forme:'Forme sur ses 5 derniers matchs',mq:'A manqué des matchs de son équipe',bl:'Blessure',niv:'Fiabilité de ce niveau de % (suivi)',sit:'Contexte du match (appris par le suivi)',ligne:'Place dans l&#39;alignement (suivi)',hist:'Ses résultats passés face à nos %',gar:'Gardien adverse probable (n°1 ou remplaçant)',auto:'Correction automatique (le suivi compare nos % aux résultats)'};
function fxM(z){if(z[0]==='bl'&&z[3]===0)return 'absent';var f=function(v){return '&times;'+fjN(v.toFixed(2));};return Math.abs(z[1]-z[3])<0.03?f(z[3]):'but '+f(z[1])+' &middot; pt '+f(z[3]);}
function fxHtml(p,a){if(a&&a.nc)return ncFx(p,a);var h='<div class="fx"><div class="fx-h">Comment ce % final est calculé</div><div class="fx-b"><span>Départ : sa saison, ajustée au match</span><b>'+p.b0[0]+' &middot; '+p.b0[1]+' &middot; '+p.b0[2]+' %</b></div>';
(p.fx||[]).forEach(function(z){var d=Math.abs(z[1]-1)>Math.abs(z[3]-1)?z[1]:z[3],up=d>=1;h+='<div class="fx-r '+(up?'up':'dn')+'"><span>'+(up?'&#9650; ':'&#9660; ')+(FXL[z[0]]||esc(z[0]))+(z[0]==='mq'&&p.mq?' ('+p.mq+')':'')+(z[0]==='bl'&&p.bl?' : '+esc(p.bl):'')+'</span><b>'+fxM(z)+'</b></div>';});
if(!(p.fx||[]).length)h+='<div class="small">Aucune correction notable : le % de départ est confirmé.</div>';
return h+'<div class="fx-b fin"><span>= % final (but &middot; passe &middot; point)</span><b>'+p.but+' &middot; '+p.passe+' &middot; '+p.point+' %</b></div><div class="small">Chaque correction est bornée : le % final ne descend jamais sous la moitié du % de départ (sauf blessure ou absence) et ne s&#39;envole pas.</div></div>';}
/* ---------- risques : % realiste, niveau de risque et raisons (match + joueurs) ---------- */
var RQL={fdom:'Favori à domicile',fext:'Favori à l&#39;extérieur',ecart:'Gros écart au classement en faveur du favori',inv:'Favori moins bien classé que son adversaire',proche:'Équipes proches au classement',ffat:'Favori fatigué (2e match en 2 soirs)',ofat:'Adversaire fatigué (2e match en 2 soirs)',ffo:'Favori en forme (10 derniers matchs)',fmal:'Favori en difficulté (10 derniers matchs)',ofo:'Adversaire en forme (10 derniers matchs)',omal:'Adversaire en difficulté (10 derniers matchs)',ocourse:'L&#39;adversaire joue sa place en séries',fcourse:'Le favori joue sa place en séries',fconf:'Favori déjà bien placé pour les séries',oloin:'Adversaire presque hors course pour les séries',floin:'Favori presque hors course pour les séries',debut:'Début de saison : classement encore peu parlant',series:'Fin de saison / séries',riv:'Match de division (rivaux directs)',fatt:'Le favori a une des meilleures attaques',odef:'L&#39;adversaire a une des meilleures défenses',operm:'L&#39;adversaire a une des défenses les plus perméables',ouvert:'Match ouvert : beaucoup de buts attendus',ferme:'Match fermé : peu de buts attendus'};
var RJL={dom:'à domicile',ext:'à l&#39;extérieur',l1:'1re ligne',l2:'2e ligne',l34:'bas de l&#39;alignement',D:'défenseur',perm:'défense adverse perméable',solide:'défense adverse solide',gfaible:'gardien adverse en difficulté',gsolide:'gardien adverse solide',ouvert:'beaucoup de buts attendus pour son équipe',ferme:'peu de buts attendus pour son équipe',advfat:'adversaire fatigué',fat:'son équipe est fatiguée',fav:'son équipe est favorite',outs:'son équipe est outsider',attfort:'une des meilleures attaques',attfaible:'une des attaques les plus faibles',advmieux:'adversaire bien mieux classé',advmoins:'adversaire bien moins bien classé',course:'son équipe joue sa place en séries',confort:'son équipe est déjà bien placée',advcourse:'l&#39;adversaire joue sa place en séries',advloin:'l&#39;adversaire n&#39;a presque plus rien à jouer',forme:'son équipe est en forme',mal:'son équipe est en difficulté',advmal:'adversaire en difficulté'};
var RQN=['faible','modéré','élevé'],RQX={},rqOpen={};
function rqCap(s){s=String(s||'');return s.charAt(0).toUpperCase()+s.slice(1);}
function rqOrd(n){n=+n;return n===1?'1er':n+'e';}
function rqPt(v){var a=Math.abs(v||0),s=fjN(a.toFixed(1).replace(/\.0$/,''));return (v>0?'+':(v<0?'&minus;':''))+s+' pt'+(a>=2?'s':'');}
function rqPts(n){n=Math.abs(n);return n+' pt'+(n>1?'s':'');}
function rqEnj(c){if(!c)return '';var ec=c.ec||0,cf=c.grp?' de sa conférence':'',p=rqOrd(c.pos)+cf+' : ';
if(c.enj==='debut')return p+'début de saison, tout reste ouvert';
if(c.enj==='series')return p+'saison régulière terminée';
if(c.pos<=c.N){if(c.enj==='confort')return p+'place en séries quasi assurée ('+rqPts(ec)+' d&#39;avance)';return p+(ec<=0?'à égalité de points avec le 1er non qualifié':rqPts(ec)+' d&#39;avance sur le '+rqOrd(c.N+1));}
return p+(c.enj==='loin'?'presque hors course, ':'')+(ec>=0?'à égalité de points avec la '+rqOrd(c.N)+' place':'à '+rqPts(ec)+' de la '+rqOrd(c.N)+' place');}
function rqEnjC(c){if(!c)return '–';var ec=c.ec||0,t;
if(c.enj==='debut')t='début de saison';else if(c.enj==='series')t='saison finie';else if(c.enj==='confort')t='quasi qualifié';else if(c.enj==='loin')t='presque hors course';
else if(c.pos<=c.N)t=(c.enj==='course'?'qualifié de justesse':'qualifié')+' (+'+Math.max(0,ec)+')';else t=(c.enj==='course'?'juste derrière la ligne':'non qualifié')+' ('+ec+')';
return rqOrd(c.pos)+(c.grp?' conf.':'')+'<small>'+t+'</small>';}
function rqL10(ab){var t=S.eq[ab];if(!t||t.l10v==null)return '';return esc(ab)+' : '+t.l10v+'-'+t.l10d+'-'+(t.l10dp||0)+' sur les 10 derniers matchs';}
function rqDet(k,a){var R=a.rq,fav=R.fav==='d'?a.dom:a.ext,adv=R.fav==='d'?a.ext:a.dom,cf=(S.eq[fav]||{}).cx,ca=(S.eq[adv]||{}).cx;
switch(k){case 'ecart':case 'inv':case 'proche':return cf&&ca?esc(fav)+' '+rqOrd(cf.rk)+', '+esc(adv)+' '+rqOrd(ca.rk)+' (sur '+cf.n+')':'';
case 'ocourse':case 'oloin':return ca?esc(adv)+' '+rqEnj(ca):'';
case 'fcourse':case 'fconf':case 'floin':return cf?esc(fav)+' '+rqEnj(cf):'';
case 'ffo':case 'fmal':return rqL10(fav);
case 'ofo':case 'omal':return rqL10(adv);
case 'ffat':case 'ofat':return 'joue déjà la veille';
case 'fatt':return cf?esc(fav)+' : '+fjN((+cf.bpm).toFixed(1))+' buts marqués par match ('+rqOrd(cf.ar)+')':'';
case 'odef':case 'operm':return ca?esc(adv)+' : '+fjN((+ca.bcm).toFixed(1))+' buts encaissés par match ('+rqOrd(ca.dr)+')':'';
case 'ouvert':case 'ferme':return a.xd!=null&&a.xe!=null?fjN((+a.xd + +a.xe).toFixed(1))+' buts attendus au total':'';}
return '';}
function rqCtx(a){var T=[a.ext,a.dom].map(function(ab){var t=S.eq[ab]||{};return {ab:ab,t:t,c:t.cx};});
if(!T[0].c||!T[1].c)return '<div class="small">Classement indisponible pour le moment.</div>';
var R=[['Classement',function(o){return rqOrd(o.c.rk)+' / '+o.c.n;}],['Séries',function(o){return rqEnjC(o.c);}],
['Attaque',function(o){return fjN((+o.c.bpm).toFixed(1))+'<small>buts/match &middot; '+rqOrd(o.c.ar)+'</small>';}],
['Défense',function(o){return fjN((+o.c.bcm).toFixed(1))+'<small>encaissés/match &middot; '+rqOrd(o.c.dr)+'</small>';}],
['Forme',function(o){return o.t.l10v!=null?o.t.l10v+'-'+o.t.l10d+'-'+(o.t.l10dp||0)+'<small>10 derniers'+(o.c.fo!=null?' &middot; '+Math.round(o.c.fo*100)+' % des pts':'')+'</small>':'–';}],
['Repos',function(o){var j=o.ab===a.dom?a.rd:a.re;return j===1?'<b class="dn">2e soir de suite</b>':(j==null?'–':j+' jours');}]];
return '<table class="rq-ctx"><tr><th></th><th>'+esc(a.ext)+'</th><th>'+esc(a.dom)+'</th></tr>'+R.map(function(r){return '<tr><td>'+r[0]+'</td><td>'+r[1](T[0])+'</td><td>'+r[1](T[1])+'</td></tr>';}).join('')+'</table>';}
function rqJp(J,X,i,v,poste){var b=0;[10,20,30,40,50].forEach(function(s,j){if(v>=s)b=j+1;});var c=((J.cal||[])[i]||[])[b]||1,m=/(\d)/.exec(poste||''),n=m?+m[1]:0,
ln=n===1?'l1':(n===2?'l2':(n>=3?'l34':'')),ml=ln?(((J.ln||{})[ln]||[1,1,1])[i]||1):1;if(/^Def/.test(poste||''))ml*=(((J.ln||{}).D||[1,1,1])[i]||1);
var r=Math.round(v*c*X.m[i]*ml);return Math.max(Math.max(1,Math.round(v/2)),Math.min(Math.min(95,v*2),r));}
var RJV=[[1.15,'bien plus souvent'],[1.04,'un peu plus souvent'],[0.9601,'comme d&#39;habitude'],[0.85,'un peu moins souvent'],[-1,'bien moins souvent']];
function rqMot(m){for(var i=0;i<RJV.length;i++)if(m>=RJV[i][0])return RJV[i][1];return RJV[RJV.length-1][1];}
function rqCl(m){return m>=1.04?'up':(m<=0.96?'dn':'');}
/* les % joueurs du match, en clair : un avis par equipe, le pourquoi, puis le % a retenir pour chaque joueur */
function rqJ(a){var J=a.rq.j,h='';[['e',a.ext,a.je],['d',a.dom,a.jd]].forEach(function(s){var X=J[s[0]];if(!X)return;
var moy=(X.m[0]+X.m[1]+X.m[2])/3,cl=rqCl(moy),t=S.eq[s[1]]||{};
h+='<div class="rqj"><div class="rqj-h"><b>'+esc(s[1])+'</b>'+(t.nom&&t.nom!==s[1]?'<span>'+esc(t.nom)+'</span>':'')+'</div>';
h+=a.nc?'<div class="rqj-v '+cl+'">'+(cl==='up'?'&#128200; Bon match pour ses joueurs':(cl==='dn'?'&#128201; Match plus dur pour ses joueurs':'&#10134; Match normal pour ses joueurs'))+'</div><div class="rqj-e">'+(cl?'Leurs chances sont <b>'+(cl==='up'?'plus hautes':'plus basses')+'</b> que d&#39;habitude ce soir ('+sgn((moy-1)*100)+' %).':'Leurs chances sont proches de d&#39;habitude.')+'</div>':
'<div class="rqj-v '+cl+'">'+(cl==='up'?'&#128200; Bon match pour ses joueurs':(cl==='dn'?'&#128201; Match plus dur pour ses joueurs':'&#10134; Match normal pour ses joueurs'))+'</div>'+
'<div class="rqj-e">'+(cl==='up'?'D&#39;après les matchs déjà joués, dans ce genre de match, leurs % passent <b>plus souvent</b> que prévu.':
(cl==='dn'?'D&#39;après les matchs déjà joués, dans ce genre de match, leurs % passent <b>moins souvent</b> que prévu.':'Dans ce genre de match, leurs % passent à peu près comme prévu.'))+'</div>';
if(!a.nc)h+='<div class="rqj-m">'+[['Buts',0],['Passes',1],['Points',2]].map(function(z){var m=X.m[z[1]];return '<span class="'+rqCl(m)+'">'+z[0]+' : <b>'+rqMot(m)+'</b></span>';}).join('')+'</div>';
var K=(X.k||[]).filter(function(z){return Math.abs(z[1]-1)>=0.02;}).slice(0,4),
pq=function(up){var L=K.filter(function(z){return (z[1]>1)===up;});return L.length?'<div class="rqj-w '+(up?'up':'dn')+'"><b>'+(up?'&#9650; Ce qui fait monter':'&#9660; Ce qui fait baisser')+' :</b> '+L.map(function(z){return (RJL[z[0]]||esc(z[0]))+(z[2]>=30?'':' <i>(à confirmer)</i>');}).join(', ')+'</div>':'';};
h+=pq(false)+pq(true);
[['but',0,'Chances de marquer un but'],['point',2,'Chances de faire un point (but ou passe)']].forEach(function(u){var L=(s[2]||[]).filter(function(p){return p[u[0]]!=null&&p.id!=null&&!p.ab;}).sort(function(p,q){return q[u[0]]-p[u[0]];}).slice(0,3);if(!L.length)return;
h+='<div class="rqj-l"><i>'+u[2]+'</i>'+L.map(function(p){var v=p.b0?p.b0[u[1]]:p[u[0]],r=p.b0?p[u[0]]:rqJp(J,X,u[1],v,p.poste);
return '<div class="rqj-p"><span class="pl" data-pid="'+esc(String(p.id))+'">'+esc(shortN(p.nom))+'</span><span class="rqj-pc">'+(r!==v?'<small>au lieu de '+v+' %</small>':'')+'<b class="'+(r>v?'up':(r<v?'dn':''))+'">'+r+' %</b></span></div>';}).join('')+'</div>';});
h+='</div>';});
if(a.nc)return h+'<div class="small rqj-n">Le % en gras est celui à retenir, <b>s&#39;il joue</b>. Le petit % «&nbsp;au lieu de&nbsp;» est sa moyenne de la saison, sans regarder le match de ce soir.</div>';
return h+'<div class="small rqj-n">Le % en gras est celui à retenir. Le petit % «&nbsp;au lieu de&nbsp;» est le calcul de base : le site le corrige avec ce qu&#39;il a vu sur les matchs déjà joués dans les mêmes situations. «&nbsp;à confirmer&nbsp;» = pas encore vu sur assez de matchs.</div>';}
function rqHtml(a){var R=a&&a.rq;if(!R)return '<div class="small">Analyse indisponible pour ce match.</div>';if(a.nc)return ncRq(a);var lg=fiabLg(),F=FIAB[lg];if(F===undefined)loadFiab(lg);
var fav=R.fav==='d'?a.dom:a.ext,ft=S.eq[fav]||{},dif=R.pr-R.p;
var h='<div class="rq-top"><div class="rq-big nv'+R.nv+'"><b>'+R.pr+'%</b><span>réaliste</span></div><div class="rq-sum">Favori annoncé : <b>'+esc(ft.nom||fav)+' '+R.p+' %</b>.<br>'+
(Math.abs(dif)<2?'Dans ce genre de situation, ce % tient la route.':(dif<0?'Dans ce genre de situation, ce % est <b>trop optimiste</b> de '+rqPts(dif)+'.':'Dans ce genre de situation, le favori gagne <b>plus souvent</b> que ce % (+'+rqPts(dif)+').'))+
'<br><span class="rq-nv nv'+R.nv+'">Risque '+RQN[R.nv]+'</span> &asymp; '+(100-R.pr)+' % de chances que '+esc(fav)+' ne gagne pas.</div></div>';
var tb=null;if(F&&F.b5)F.b5.forEach(function(b){if(R.p>=b.a&&R.p<b.b)tb=b;});
h+='<div class="fi-l">Ce que disent les matchs déjà suivis</div>';
if(F===undefined)h+='<div class="small">chargement&hellip;</div>';
else if(!tb||tb.n<10)h+='<div class="small">Pas encore assez de matchs suivis autour de '+R.p+' % ('+(tb?tb.n:0)+') pour juger cette tranche : ce sont surtout les situations ci-dessous qui comptent.</div>';
else h+='<div class="small">Quand le favori est annoncé entre <b>'+tb.a+' et '+(tb.b>=100?100:tb.b-1)+' %</b>, il a gagné <b>'+fjN(tb.reel)+' %</b> du temps ('+tb.n+' matchs, annoncé en moyenne '+fjN(tb.att)+' %)'+(Math.abs(tb.reel-tb.att)<=4?' : tranche fiable.':(tb.reel<tb.att?' : tranche un peu trop optimiste.':' : tranche plutôt prudente.'))+'</div>';
h+='<div class="fi-l">Ce qui joue pour ou contre le favori</div>';
var L=R.f||[];if(!L.length)h+='<div class="small">Rien de particulier.</div>';
L.forEach(function(x){var k=x[0],v=x[1],n=x[2]||0,c=v>=0.3?'up':(v<=-0.3?'dn':'nt'),d=rqDet(k,a);
h+='<div class="rq-f '+c+'"><span class="rq-ar">'+(c==='up'?'&#9650;':(c==='dn'?'&#9660;':'&bull;'))+'</span><span class="rq-fl">'+(RQL[k]||esc(k))+(d?'<small>'+d+'</small>':'')+'</span><span class="rq-fv">'+(c==='nt'?'sans effet':rqPt(v))+'<small>'+(n>=30?'vérifié sur '+n+' matchs':'a priori'+(n?' ('+n+' matchs)':''))+'</small></span></div>';});
h+='<div class="fi-l">Le contexte</div>'+rqCtx(a);
if(R.j)h+='<div class="fi-l">Les chances des joueurs dans ce match</div>'+rqJ(a);
return h+'<details class="fj-how"><summary>Comment c&#39;est calculé</summary><div class="small"><p><b>1.</b> Le % de base vient des buts attendus des deux équipes : attaque, défense, gardiens, domicile, fatigue.</p><p><b>2.</b> Avant chaque match, le site garde ce % avec le contexte : classement, course aux séries, forme sur 10 matchs, attaque et défense. Après le match, il note qui a gagné et qui a marqué.</p><p><b>3.</b> Pour chaque situation, il compare ce qui est arrivé à ce qui était annoncé. Si les favoris fatigués gagnent moins souvent que prévu, cette situation compte en négatif.</p><p><b>4.</b> Tant qu&#39;une situation a moins de 30 matchs suivis, son effet est une estimation de départ prudente (&laquo; a priori &raquo;), corrigée petit à petit par les vrais résultats.</p><p><b>Risque :</b> faible si le % réaliste est d&#39;au moins 68 %, modéré de 58 à 67 %, élevé en dessous. Même un risque faible n&#39;est jamais une certitude.</p></div></details>';}
function rqLabel(a,op){var R=a.rq,fav=R.fav==='d'?a.dom:a.ext;return '<b>'+(op?'&#9662;':'&#9656;')+' Risque <i class="rq-nv nv'+R.nv+'">'+RQN[R.nv]+'</i></b><span>'+(a.nc?esc(fav)+' favori à <b>'+R.p+' %</b>':esc(fav)+' '+R.p+'% &rarr; &asymp;'+R.pr+'% réaliste')+'</span>';}
function rqPaint(k){var e=RQX[k],el=document.querySelector('[data-rqp="'+k+'"]');if(!e||!el||el.style.display==='none')return;el.innerHTML=e.kp?withK(function(){return rqHtml(e.a);}):rqHtml(e.a);}
function rqRepaint(){Object.keys(rqOpen).forEach(rqPaint);}
document.addEventListener('click',function(ev){var t=ev.target;if(!t||!t.closest)return;var b=t.closest('[data-rq]');if(!b)return;var k=b.getAttribute('data-rq'),e=RQX[k],el=document.querySelector('[data-rqp="'+k+'"]');if(!e||!el)return;
var op=el.style.display==='none';el.style.display=op?'block':'none';if(op){rqOpen[k]=1;rqPaint(k);}else delete rqOpen[k];
if(b.classList.contains('rq-row'))b.classList.toggle('on',op);else b.innerHTML=e.kp?withK(function(){return rqLabel(e.a,op);}):rqLabel(e.a,op);});
/* la liste des prochains matchs, dans l'onglet Fiabilite */
function rqJours(){var J=[],lv,soir=[];(S.an||[]).forEach(function(a){lv=liveOf(a);var et=lv?lv.etat:'';if(et==='LIVE'||et==='CRIT'||et==='FINAL'||et==='OFF')return;if(a.rq)soir.push(a);});
if(soir.length)J.push({t:'Ce soir',g:soir,d:'s'});
var av=S.kp?(S.av||[]):(AV||[]);av.forEach(function(D){var g=(D.games||[]).filter(function(a){return a.rq;});if(g.length)J.push({t:rqCap(dlong(D.date)),g:g,d:D.date});});
return J;}
function rqRow(a,key){var R=a.rq,fav=R.fav==='d'?a.dom:a.ext,k='rq'+key,op=!!rqOpen[k];RQX[k]={a:a,kp:S.kp||''};
var why=(R.f||[]).filter(function(x){return Math.abs(x[1])>=(a.nc?1:0.3);}).slice(0,a.nc?3:2).map(function(x){return '<span class="'+(x[1]>0?'up':'dn')+'">'+(x[1]>0?'&#9650; ':'&#9660; ')+(a.nc?ncRqL(x[0],x[1],a)[0]+' ('+rqPt(x[1])+')':(RQL[x[0]]||esc(x[0])))+'</span>';}).join('');
return '<button class="rq-row'+(op?' on':'')+'" data-rq="'+esc(k)+'"><span class="rq-mt"><b>'+esc(a.ext)+' @ '+esc(a.dom)+'</b><small>'+esc(a.heure||'')+'</small></span><span class="rq-nv nv'+R.nv+'">'+RQN[R.nv]+'</span><span class="rq-pp">'+(a.nc?esc(fav)+' favori à <b>'+R.p+' %</b>':esc(fav)+' '+R.p+'% &rarr; <b>&asymp;'+R.pr+'%</b>')+'</span>'+(why?'<span class="rq-why">'+why+'</span>':'')+'</button><div class="rq rq-in" data-rqp="'+esc(k)+'" style="display:'+(op?'block':'none')+'">'+(op?rqHtml(a):'')+'</div>';}
function rqListIn(){var lg=fiabLg(),J=rqJours(),h='<div class="fi-t">&#9888;&#65039; Risques des prochains matchs</div>';
if(!S.kp&&!AV&&!avLoading)loadAvenir();
if(!J.length)return h+'<div class="small">'+(!S.kp&&!AV?'Chargement des prochains matchs&hellip;':'Aucun match à venir pour le moment.')+'</div>';
var c=[0,0,0];J.forEach(function(j){j.g.forEach(function(a){c[a.rq.nv]++;});});
h+='<div class="rq-cnt"><span class="rq-nv nv2">'+c[2]+' élevé'+(c[2]>1?'s':'')+'</span><span class="rq-nv nv1">'+c[1]+' modéré'+(c[1]>1?'s':'')+'</span><span class="rq-nv nv0">'+c[0]+' faible'+(c[0]>1?'s':'')+'</span></div>';
h+=J.some(function(j){return j.g.some(function(a){return a.nc;});})?'<div class="small">Pour chaque match : la chance de gagner du favori, et le risque qu&#39;il perde. Touche un match pour voir <b>d&#39;où vient ce %</b> et les meilleures chances des joueurs.</div>':'<div class="small">Pour chaque match : le % annoncé du favori, le % <b>réaliste</b> d&#39;après les matchs déjà suivis dans les mêmes situations (classement, enjeux, attaque, défense, forme, fatigue), et le risque qu&#39;il ne passe pas. Touche un match pour tout voir.</div>';
J.forEach(function(j){h+='<div class="fi-l">'+esc(j.t)+'</div>'+j.g.map(function(a){return rqRow(a,'L'+lg+(a.id||'')+a.ext+a.dom+j.d);}).join('');});
return h;}
function rqListHtml(){return '<div class="card rqlist" id="rql_'+fiabLg()+'">'+rqListIn()+'</div>';}
function rqListPaint(){var el=document.getElementById('rql_nhl');if(el&&LG==='nhl')el.innerHTML=rqListIn();}
function rqFac(d){var e=d.eff||0,c=e>=0.3?'up':(e<=-0.3?'dn':''),w=Math.min(50,Math.abs(e)*6);
return '<div class="fj-f rq-fa '+c+'"><div class="fj-fl">'+(RQL[d.k]||esc(d.k))+(d.sig?' <em>sûr</em>':'')+'</div><div class="rq-fb"><span style="'+(e>=0?'left:50%':'right:50%')+';width:'+w+'%"></span><i></i></div><div class="fj-fv"><b>'+(c?rqPt(e):'sans effet')+'</b><small>'+(d.n?'favori gagnant '+fjN(d.reel)+' % (annoncé '+fjN(d.att)+' %) &middot; '+d.n+' matchs':'pas encore observé')+(d.n<30?' &middot; a priori '+rqPt(d.pri):'')+'</small></div></div>';}
function rqFacJ(d){var r=d.lift||1,c=r>=1.04?'up':(r<=0.96?'dn':''),w=Math.min(100,r*50);
return '<div class="fj-f '+c+'"><div class="fj-fl">'+rqCap(RJL[d.k]||esc(d.k))+(d.sig?' <em>sûr</em>':'')+'</div><div class="fj-fb"><span style="width:'+w+'%"></span><i></i></div><div class="fj-fv"><b>&times;'+fjN(r)+'</b><small>'+(d.n?'passe '+fjN(d.reel)+' % (annoncé '+fjN(d.att)+' %) &middot; '+d.n+' cas':'pas encore observé')+(d.n<30?' &middot; a priori':'')+'</small></div></div>';}
function rqSplit(L,fn,lab){var v=L.filter(function(d){return d.n>=30;}),p=L.filter(function(d){return d.n<30;}),h='';
h+=v.length?v.map(fn).join(''):'<div class="small">Aucune situation n&#39;a encore 30 cas suivis : ci-dessous, les estimations de départ.</div>';
if(p.length)h+='<details class="fj-more"'+(v.length?'':' open')+'><summary>'+p.length+' '+lab+' encore en observation (a priori)</summary>'+p.map(fn).join('')+'</details>';return h;}
/* ---------- onglet Fiabilite ---------- */
function rFiab(){return '<h1>Les % sont-ils justes ?</h1><p class="x-sub">Le site garde chaque prono avant le match, puis vérifie ce qui s’est vraiment passé.</p>'+pvHtml()+fiabHtml()+fjHtml()+vPli('rq','Risques des prochains matchs','Pourquoi un favori peut tomber',rqListHtml);}
/* ---------- guide debutant (fenetre) ---------- */
var gdFocus=null;
function gdShow(op){var g=document.getElementById('gd');if(!g)return;g.classList.toggle('on',op);g.setAttribute('aria-hidden',op?'false':'true');document.body.classList.toggle('gdon',op);
if(op){gdFocus=document.activeElement;var b=g.querySelector('.gd-b');if(b)b.scrollTop=0;var x=document.getElementById('gdx');if(x)try{x.focus({preventScroll:true});}catch(e){}}else if(gdFocus&&gdFocus.focus){try{gdFocus.focus({preventScroll:true});}catch(e){}gdFocus=null;}}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;if(t.closest('[data-guide]')){e.preventDefault();ovOpen(function(){gdShow(false);});gdShow(true);return;}
var g=document.getElementById('gd');if(g&&g.classList.contains('on')&&(t.closest('#gdx')||t===g))ovClose();});
function shortN(n){n=String(n||'');var p=n.split(' ');if(p.length<2)return n;if(S.kp&&S.kp!=='b'&&S.kp!=='t'&&S.kp!=='m')return p[0]+' '+p[1].charAt(0)+'.';return p[0].charAt(0)+'. '+p.slice(1).join(' ');}
function gtTag(a){if(!a||!a.gtl)return '';return '<span class="gtag gt'+(a.gt===1?'1':a.gt===3?'3':'x')+'">'+esc(a.gtl)+'</span>'+(a.gts?'<span class="gts">'+esc(a.gts)+'</span>':'');}
function gtNote(a){if(!a||!a.gt||a.gt===3)return '';return '<div class="gtnote">'+(a.gt===1?'Match de pré-saison : effectifs incomplets, pronostic seulement indicatif. Pas compté dans la fiabilité ni dans les pronos entre amis.':'Match spécial, hors championnat : pas compté dans la fiabilité ni dans les pronos entre amis.')+'</div>';}
var AV=null,avT=0,avLoading=false,avDay=0,avKey=null;
function dlabel(d){if(!d||d.length<10)return d||'';var x=new Date(d.slice(0,10)+'T12:00:00');return ['dim.','lun.','mar.','mer.','jeu.','ven.','sam.'][x.getDay()]+' '+d.slice(8,10)+'/'+d.slice(5,7);}
function dlong(d){if(!d||d.length<10)return d||'';var x=new Date(d.slice(0,10)+'T12:00:00');return ['dimanche','lundi','mardi','mercredi','jeudi','vendredi','samedi'][x.getDay()]+' '+x.getDate()+' '+['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'][x.getMonth()];}
function loadAvenir(){if(avLoading)return;avLoading=true;jget('avenir.json?t='+Date.now(),60000).then(function(d){avLoading=false;if(d&&d.ok&&d.days){AV=d.days;avT=Date.now();if(d.vieux)bientot('av',loadAvenir);var inc=AV.some(function(x){return (x.games||[]).some(function(a){return !(a.jd&&a.jd.length&&a.je&&a.je.length);});});if(inc){avT=Date.now()-1680000;setTimeout(function(){if(LG==='nhl'&&/^(matchs|match|tips|ticket)$/.test(NV.v))loadAvenir();},125000);}}if(!AV)throw new Error('ko');if(LG==='nhl'&&/^(matchs|match|tips|ticket)$/.test(NV.v))render();rqListPaint();pdAvenir();}).catch(function(){avLoading=false;pdAvenir(1);if(AV)return;});}
function rClass(){var a=Object.keys(S.eq).map(function(k){return S.eq[k];}).sort(function(x,y){return y.pts-x.pts;});if(!a.length)return '<div class="status">Classement indisponible.</div>';var h='<h2>Classement de la ligue</h2><table class="stand"><tr><th>#</th><th class="t">Équipe</th><th>MJ</th><th>V</th><th>D</th><th>DP</th><th>PTS</th></tr>';a.forEach(function(t,i){h+='<tr><td><span class="rkm">'+(i+1)+'</span></td><td class="t"><img class="mini" src="'+esc(t.logo)+'">'+esc(t.nom)+'</td><td>'+t.gp+'</td><td>'+t.v+'</td><td>'+t.d+'</td><td>'+t.dp+'</td><td><b style="color:var(--ice)">'+t.pts+'</b></td></tr>';});return h+'</table>';}
function render(anim){if(LG!=='nhl')return;try{render0(anim);}catch(e){if(window.console)console.error(e);var ec=document.getElementById('content');if(ec&&!ec.innerHTML.length)ec.innerHTML='<div class="status ld">Chargement des données…</div>';}}
/* equipes, joueurs et compte : dessines une seule fois (ils chargent leur propre contenu) */
var VFIX={equipes:1,joueurs:1,paris:1};
function render0(anim){var c=document.getElementById('content'),v=NV.v,k=navKey(NV);if(VFIX[v]){if(!anim&&c._k===k)return;c._k=k;}else c._k=null;
vPose(c,rVue(v)||(v==='equipes'?rEquipes():v==='joueurs'?rFiches():v==='paris'?rParis():rClass()),anim);
if(v==='equipes')wireEq();if(v==='joueurs')wireFiches();if(v==='paris')wireParis();}
/* quand une liste est redessinee toute seule (donnees rafraichies), la carte qu'on est en train de lire reste a la meme place a l'ecran */
function keepY(c,fn){var a=null;if(c&&(window.pageYOffset||0)>0){var Q='.card,.mli,.x-ma,.x-or,.x-bl,.mvide,.tb tr,h2',L=c.querySelectorAll(Q);for(var i=0;i<L.length;i++){var r=L[i].getBoundingClientRect();if(r.bottom>80){a={i:i,t:r.top,n:L.length};break;}}}fn();if(!a)return;var M=c.querySelectorAll(Q);if(M.length!==a.n||!M[a.i])return;var d=M[a.i].getBoundingClientRect().top-a.t;if(Math.abs(d)>=1)window.scrollBy(0,d);}
function fdate(d){if(!d||d.length<10)return d||'';return d.slice(8,10)+'/'+d.slice(5,7);}
function gLogo(c){var t=(S.eq||{})[c];return t&&t.logo?'<img class="glogo" src="'+esc(t.logo)+'" alt="'+esc(c)+'" title="'+esc(t.nom||c)+'">':'&#127954;';}
function renderTeamDetail(ab,games){if(!games||!games.length)return '<p class="mvide">Aucun match terminé cette saison pour le moment.</p>';var w=0;games.forEach(function(g){if(g.win)w++;});var l=games.length-w,D=LG==='nhl'?S:K,nom=function(c){var t=D&&D.eq&&D.eq[c];return esc(t&&t.nom||c);};
return '<h2>'+(games.length>1?games.length+' derniers matchs':'Dernier match')+'</h2><p class="mg">'+w+' victoire'+(w>1?'s':'')+', '+l+' défaite'+(l>1?'s':'')+'. Touche un match pour le détail.</p>'+games.map(function(g){
var ex=[],fin=g.fin==='OT'?', prolongation':(g.fin==='SO'?', tirs au but':''),ty=g.gt===3?' · séries':(g.gt===1?' · présaison':'');
if(g.shots&&g.shots.t!=null)ex.push('Tirs : '+g.shots.t+' à '+(g.shots.o!=null?g.shots.o:'?'));if(g.pp){if(g.pp.c)ex.push('Avantage numérique : '+esc(g.pp.c));else if(g.det)ex.push('Buts en avantage numérique : '+g.pp.t+' à '+g.pp.o);}
var h=ex.length?'<p class="mg">'+ex.join('<br>')+'</p>':'';if(!g.det)h+='<p class="mg">Les buts de ce match ne sont pas encore disponibles.</p>';
var qd=function(x){return (x.per?vPer(x.per,g.gt===3):'')+(x.t?(x.per?', ':'')+esc(x.t):'');};
if(g.goals&&g.goals.length)h+='<ul class="tdg">'+g.goals.map(function(x){return '<li>'+gLogo(x.eq)+'<span><b>'+esc(x.j)+'</b> '+qd(x)+(x.str==='pp'?', avantage numérique':'')+(x.a&&x.a.length?'<br>Passe'+(x.a.length>1?'s':'')+' : '+x.a.map(esc).join(', '):'')+'</span></li>';}).join('')+'</ul>';
if(g.pens&&g.pens.length)h+='<h3>Pénalités</h3><ul class="tdg">'+g.pens.map(function(x){return '<li>'+gLogo(x.eq)+'<span><b>'+esc(x.j)+'</b> '+qd(x)+(x.min!==''&&x.min!=null?', '+esc(x.min)+' min':'')+'</span></li>';}).join('')+'</ul>';
return '<details class="mpli"><summary><b class="tdr'+(g.win?' ok':' ko')+'">'+(g.win?'Gagné':'Perdu')+'</b><span class="mtx"><b>'+g.tS+' - '+g.oS+' '+(g.home?'contre':'chez')+' '+nom(g.opp)+'</b><small>'+fdate(g.date)+fin+ty+'</small></span></summary><div class="mplb">'+h+'</div></details>';}).join('');}
function loadTeamDetail(ab,tid,tries){tid=tid||"td";tries=tries||0;var td=document.getElementById(tid);if(!td)return;td.setAttribute("data-ab",ab);var cc=tdCache[ab];if(cc&&Date.now()-cc.t<300000){td.innerHTML=renderTeamDetail(ab,cc.g);return;}td.innerHTML='<div class="status ld" style="margin-top:10px">Chargement des 10 derniers matchs...<br><span>(jusqu&#39;à 30 s si le serveur se réveille)</span></div>';jget("team?ab="+ab+"&t="+Date.now(),45000).then(function(d){var t=document.getElementById(tid);if(!t||t.getAttribute("data-ab")!==ab)return;var games=(d&&d.games)?d.games:(Object.prototype.toString.call(d)==="[object Array]"?d:null);if((d&&d.ok===false)||!games)throw new Error("ko");tdCache[ab]={t:Date.now(),g:games};t.innerHTML=renderTeamDetail(ab,games);}).catch(function(){var t=document.getElementById(tid);if(!t||t.getAttribute("data-ab")!==ab)return;if(tries<1){t.innerHTML='<div class="status" style="margin-top:10px">Serveur occupé, nouvel essai...</div>';setTimeout(function(){loadTeamDetail(ab,tid,tries+1);},4000);return;}t.innerHTML='<div class="status" style="margin-top:10px">Matchs indisponibles pour le moment.<br><button class="back" style="margin:10px 0 0">Réessayer</button></div>';var bt=t.getElementsByTagName("button")[0];if(bt)bt.onclick=function(){loadTeamDetail(ab,tid,0);};});}
// la forme de l'equipe : ses 10 derniers matchs, ses buts
function eqForme(t){var v=+t.l10v||0,d=(+t.l10d||0)+(+t.l10dp||0);return '<div class="card eqf"><p>'+(v+d?'<b>'+v+' victoire'+(v>1?'s':'')+'</b> sur ses '+(v+d)+' derniers matchs. ':'')+'Marque <b>'+(t.bpm||0).toFixed(1).replace('.',',')+'</b> buts par match, en encaisse <b>'+(t.bcm||0).toFixed(1).replace('.',',')+'</b>.'+(t.coach?' Entraîneur : '+esc(t.coach)+'.':'')+'</p></div>';}
function rEquipes(){if(selTeam){var t=S.eq[selTeam];if(!t){selTeam=null;return rEquipes();}var h='';h+=xTete(t.nom,t.pts+' points<br>'+t.v+' victoires, '+(t.d+t.dp)+' défaites',[],vLo(selTeam),vCo(selTeam))+eqForme(t);return h+profilPlus(t,selTeam,{eq:S.eq,an:S.an||[]})+gaEq(selTeam)+'<div id="td2"></div>';}var ks=Object.keys(S.eq);if(!ks.length)return '<div class="status">Équipes indisponibles pour le moment.</div>';ks.sort(function(a,b){return S.eq[a].nom<S.eq[b].nom?-1:1;});var h='<h2>Choisis une équipe</h2><div class="grid">';ks.forEach(function(ab){var t=S.eq[ab];h+='<button class="tbtn" data-ab="'+ab+'"><img src="'+esc(t.logo)+'"><span class="n">'+esc(t.nom)+'</span><span class="r">'+t.v+'-'+t.d+'-'+t.dp+'</span></button>';});return h+'</div>';}
function wireEq(){var c=document.getElementById("content");if(selTeam){loadTeamDetail(selTeam,"td2");}else{var bs=c.getElementsByClassName("tbtn");for(var i=0;i<bs.length;i++){bs[i].onclick=function(){navTo("equipes",{t:this.getAttribute("data-ab")});};}}}
function majScores(live){live=live||[];if(live.length===0&&S.live&&S.live.length>0)return;butVu(S.live,live);S.live=live;render();}
var netFail=0,lastOk=0,pulling=false,scoreTimer=null;
function setStatus(){vPanne();}
function jget(u,ms){return new Promise(function(ok,ko){var ctl=null;try{ctl=new AbortController();}catch(e){}var to=setTimeout(function(){try{if(ctl)ctl.abort();}catch(e){}ko(new Error("timeout"));},ms||12000);fetch(u,ctl?{signal:ctl.signal}:{}).then(function(r){clearTimeout(to);if(!r.ok){ko(new Error("http"));return;}r.json().then(ok,ko);}).catch(function(e){clearTimeout(to);ko(e);});});}
var CLK={},CLKS={};
function ckSet(ck,age){var now=Date.now();age=Math.max(0,+age||0);Object.keys(ck||{}).forEach(function(k){var c=ck[k];if(!c||typeof c[1]!=='number')return;CLK[k]={per:+c[0]||0,sec:c[1]-(c[2]?age:0),run:!!c[2],inter:!!c[3],at:now};});}
function ckFmt(s){s=Math.max(0,Math.ceil(s-0.001));var m=Math.floor(s/60),r=s%60;return (m<10?'0':'')+m+':'+(r<10?'0':'')+r;}
function ckK(k,per,fb){var c=CLK[k];if(!k||!c||c.per!==per)return fb||'';if(c.inter)return 'Pause';var s=c.sec;if(c.run)s=Math.max(0,s-(Date.now()-c.at)/1000);var sh=CLKS[k];if(sh&&sh.per===per&&s>sh.s&&s-sh.s<25)s=sh.s;CLKS[k]={per:per,s:s};return ckFmt(s);}
function ckTxt(m){return (S.kp||'')?(m.inter?(m.per>2&&m.se!==m.sd?'fini':'Pause'):m.clock||''):ckK(m.ext+'@'+m.dom,+m.per||0,m.clock);}
function ckSpan(m,pre){var t=ckTxt(m);if(!t)return '';return pre+'<span data-ck="'+((S.kp||'')?'':esc(m.ext+'@'+m.dom))+'" data-per="'+(+m.per||0)+'" style="font-variant-numeric:tabular-nums">'+esc(t)+'</span>';}
setInterval(function(){if(document.hidden)return;var els=document.querySelectorAll('[data-ck]');for(var i=0;i<els.length;i++){var el=els[i],k=el.getAttribute('data-ck');if(!k||!CLK[k])continue;var t=ckK(k,+el.getAttribute('data-per')||0,el.textContent);if(t&&t!==el.textContent)el.textContent=t;}},1000);
function anyLive(){var a=false;(S.live||[]).forEach(function(m){if(m.etat==="LIVE"||m.etat==="CRIT")a=true;});return a;}
function planScores(ms){if(scoreTimer)clearTimeout(scoreTimer);scoreTimer=setTimeout(pullScores,ms);}
var SCV='',SCR=0;
function pullScores(){if(document.hidden){planScores(30000);return;}if(pulling){planScores(5000);return;}pulling=true;jget("scores.json?v="+encodeURIComponent(SCV)+"&t="+Date.now(),12000).then(function(d){pulling=false;var g=(d&&d.games)?d.games:(Object.prototype.toString.call(d)==="[object Array]"?d:null);if(d&&d.ok===false){netFail++;setStatus();planScores(netFail<3?4000:12000);return;}netFail=0;lastOk=Date.now();if(d&&d.ck)ckSet(d.ck,d.age);
if(g){SCV=(d&&d.v)||'';majScores(g);SCR=Date.now();}else if(d&&d.same&&LG==='nhl'&&anyLive()&&Date.now()-SCR>15000){(S.live||[]).forEach(function(m){var c=CLK[m.ext+'@'+m.dom];if(c&&!c.inter&&c.per===(+m.per||0)){var t=ckTxt(m);if(t)m.clock=t;}});render();SCR=Date.now();}
setStatus();planScores(anyLive()?(LG==='nhl'?2000:15000):45000);}).catch(function(){pulling=false;netFail++;setStatus();planScores(netFail===1?3000:(netFail<4?6000:15000));});}
function pullStandings(){jget("standings.json?t="+Date.now(),12000).then(function(arr){if(arr&&arr.length){arr.forEach(function(t){var e=S.eq[t.ab];if(e){e.v=t.v;e.d=t.d;e.dp=t.dp;e.pts=t.pts;}});render();}}).catch(function(){});}
setInterval(function(){if(!document.hidden)pullStandings();},45000);
var dataT=Date.now();
/* le serveur a repondu tout de suite avec ce qu'il avait : les nouvelles donnees sont pretes dans quelques secondes */
var BTT={};
function bientot(k,f){var b=BTT[k]=BTT[k]||{n:0,t:0};if(Date.now()-b.t>60000)b.n=0;if(b.n>=3)return;b.n++;b.t=Date.now();setTimeout(f,3500*b.n);}
if(S.vieux)bientot('nhl',function(){pullData();});
function pullData(){dataT=Date.now();fetch("data.json?t="+Date.now()).then(function(r){return r.json();}).then(function(nd){if(!nd||!nd.eq||!nd.an)return;var cur=S.live;S=nd;if(cur&&cur.length)S.live=cur;render();if(nd.vieux)bientot('nhl',pullData);}).catch(function(){});}
setInterval(function(){if(!document.hidden)pullData();},120000);
var PIDX=null,pidxT=0,pidxPart='',pidxLoading=false,plTeam=null,plQ='',selPlayer=null,pdCache={},fiKey=null;
var DIA=new RegExp('['+String.fromCharCode(768)+'-'+String.fromCharCode(879)+']','g');
function nrm(s){s=String(s||'');try{s=s.normalize('NFD').replace(DIA,'');}catch(e){}return norm(s);}
var PAYS={CAN:['CA','Canada'],USA:['US','États-Unis'],SWE:['SE','Suède'],FIN:['FI','Finlande'],RUS:['RU','Russie'],CZE:['CZ','Tchéquie'],SVK:['SK','Slovaquie'],CHE:['CH','Suisse'],DEU:['DE','Allemagne'],AUT:['AT','Autriche'],LVA:['LV','Lettonie'],DNK:['DK','Danemark'],NOR:['NO','Norvège'],FRA:['FR','France'],SVN:['SI','Slovénie'],BLR:['BY','Biélorussie'],UKR:['UA','Ukraine'],KAZ:['KZ','Kazakhstan'],GBR:['GB','Royaume-Uni'],AUS:['AU','Australie'],NLD:['NL','Pays-Bas'],ITA:['IT','Italie'],POL:['PL','Pologne'],JPN:['JP','Japon'],KOR:['KR','Corée du Sud'],HUN:['HU','Hongrie'],EST:['EE','Estonie'],LTU:['LT','Lituanie'],BHS:['BS','Bahamas'],JAM:['JM','Jamaïque'],NGA:['NG','Nigeria'],CHN:['CN','Chine'],TWN:['TW','Taïwan'],HRV:['HR','Croatie'],BEL:['BE','Belgique'],ZAF:['ZA','Afrique du Sud'],BRA:['BR','Brésil'],SRB:['RS','Serbie'],ROU:['RO','Roumanie'],BRN:['BN','Brunei'],VEN:['VE','Venezuela'],ISR:['IL','Israël'],ESP:['ES','Espagne'],IRL:['IE','Irlande'],NZL:['NZ','Nouvelle-Zélande'],MEX:['MX','Mexique'],UZB:['UZ','Ouzbékistan'],GEO:['GE','Géorgie'],LUX:['LU','Luxembourg'],BGR:['BG','Bulgarie'],GRC:['GR','Grèce'],PRT:['PT','Portugal'],HKG:['HK','Hong Kong'],SGP:['SG','Singapour'],PHL:['PH','Philippines'],IND:['IN','Inde'],TUR:['TR','Turquie']};
function flag(c){var x=PAYS[c];if(!x)return '';try{return String.fromCodePoint(127462+x[0].charCodeAt(0)-65,127462+x[0].charCodeAt(1)-65);}catch(e){return '';}}
function paysN(c){var x=PAYS[c];return x?x[1]:(c||'–');}
function age(bd){if(!bd||bd.length<10)return '';var b=new Date(bd.slice(0,10)+'T12:00:00'),n=new Date(),a=n.getFullYear()-b.getFullYear();if(n.getMonth()<b.getMonth()||(n.getMonth()===b.getMonth()&&n.getDate()<b.getDate()))a--;return isNaN(a)?'':a+' ans';}
function dfr(d){return d&&d.length>=10?d.slice(8,10)+'/'+d.slice(5,7)+'/'+d.slice(0,4):(d||'');}
function sfmt(x){x=String(x||'');return x.length===8?x.slice(0,4)+'-'+x.slice(6,8):x;}
function posfr(p,lg){var m={C:['C','Centre'],L:['AG','Ailier gauche'],R:['AD','Ailier droit'],D:['D','Défenseur'],G:['G','Gardien']};var x=m[p];return x?(lg?x[1]:x[0]):(p||'');}
function grp(p){return p==='G'?'G':(p==='D'?'D':'F');}
function esc(x){return String(x==null?'':x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');}
function nv(v,dec){if(v==null||v==='')return '–';if(dec!=null){var f=parseFloat(v);return isNaN(f)?'–':f.toFixed(dec);}return esc(v);}
function pmf(v){if(v==null||v==='')return '–';v=parseInt(v,10);return isNaN(v)?'–':(v>0?'+'+v:String(v));}
function svf(v){if(v==null||v==='')return '–';var f=parseFloat(v);if(isNaN(f))return '–';return f<=1?f.toFixed(3).replace(/^0/,''):f.toFixed(1);}
function rFiches(){if(selPlayer)return '<div id="pd"></div>';return '<h2>Fiches joueurs</h2><div class="search" style="margin-bottom:12px"><input id="pq" placeholder="Nom d&#39;un joueur (ex : Suzuki)" value="'+esc(plQ)+'" autocomplete="off"></div><div id="plist"></div>';}
function wireFiches(){if(selPlayer){loadPlayer(selPlayer);return;}var q=document.getElementById('pq');if(q)q.oninput=function(){plQ=this.value;drawPlist();};drawPlist();if(!PIDX||Date.now()-pidxT>3600000)loadPidx();}
function loadPidx(){if(pidxLoading)return;pidxLoading=true;jget('players.json?t='+Date.now(),60000).then(function(d){pidxLoading=false;if(d&&d.ok&&d.p&&d.p.length){PIDX=d.p;pidxPart=(d.teams_ok<d.teams)?(d.teams_ok+'/'+d.teams):'';pidxT=pidxPart?Date.now()-3300000:Date.now();}if(!PIDX)throw new Error('ko');drawPlist();sxRefresh('n');}).catch(function(){pidxLoading=false;if(PIDX)return;var pl=document.getElementById('plist');if(!pl)return;pl.innerHTML='<div class="status">Liste des joueurs indisponible pour le moment.<br><button class="back" style="margin:10px 0 0">&#8635; Réessayer</button></div>';var bt=pl.getElementsByTagName('button')[0];if(bt)bt.onclick=function(){pl.innerHTML='<div class="status ld">Chargement...</div>';loadPidx();};});}
function prow2(p){return '<div class="prow plrow" data-id="'+esc(p.id)+'"><img src="'+esc(vig(p.ph))+'" loading="lazy" alt=""><div class="nm">'+esc(p.n)+' <span class="tm">'+(p.no!=null?'#'+esc(p.no)+' &middot; ':'')+posfr(p.p)+(plTeam?'':' &middot; '+esc(p.t))+(p.h?' &middot; pas dans l’effectif en ce moment':'')+'</span></div><div class="pmeta">'+(p.h?'':flag(p.c)+' '+age(p.b))+'</div></div>';}
function wirePl(c){var rs=c.querySelectorAll('.plrow');for(var i=0;i<rs.length;i++)rs[i].onclick=function(){navTo('joueurs',{p:this.getAttribute('data-id')});};}
function drawPlist(){var pl=document.getElementById('plist');if(!pl)return;if(!PIDX){pl.innerHTML='<div class="status ld">Chargement de tous les joueurs NHL...<br><span>(quelques secondes la première fois)</span></div>';return;}
var part=pidxPart?'<div class="small" style="margin:-4px 0 10px">Liste incomplète ('+pidxPart+' équipes chargées), elle se complète toute seule.</div>':'';
var q=nrm(plQ.trim());
if(q.length>=2){var r=PIDX.filter(function(p){return nrm(p.n).indexOf(q)>=0;});r.sort(function(a,b){return (nrm(a.n).indexOf(q)-nrm(b.n).indexOf(q))||(a.n<b.n?-1:1);});pl.innerHTML=part+(r.length?'<div class="plcount">'+r.length+' joueur'+(r.length>1?'s':'')+(r.length>50?' (50 premiers affichés)':'')+'</div><div class="card" style="padding:2px 12px">'+r.slice(0,50).map(prow2).join('')+'</div>':'<div class="status">Aucun joueur actuel de la NHL ne correspond à « '+esc(plQ)+' ».</div>');wirePl(pl);return;}
if(plTeam){var list=PIDX.filter(function(p){return p.t===plTeam;}),te=S.eq[plTeam];var h=xTete(te?te.nom:plTeam,list.filter(function(p){return !p.h;}).length+' joueurs',[],vLo(plTeam),vCo(plTeam));
[['F','Attaquants'],['D','Défenseurs'],['G','Gardiens']].forEach(function(gr){var L=list.filter(function(p){return grp(p.p)===gr[0];});L.sort(function(a,b){return (a.no||99)-(b.no||99);});if(L.length)h+='<h2>'+gr[1]+' ('+L.length+')</h2><div class="card" style="padding:2px 12px">'+L.map(prow2).join('')+'</div>';});
pl.innerHTML=part+h;wirePl(pl);return;}
var cnt={},nj=0;PIDX.forEach(function(p){if(p.h)return;nj++;cnt[p.t]=(cnt[p.t]||0)+1;});var ks=Object.keys(cnt).sort(function(a,b){var na=S.eq[a]?S.eq[a].nom:a,nb=S.eq[b]?S.eq[b].nom:b;return na<nb?-1:1;});
var h=vTops()+'<div class="plcount">'+nj+' joueurs actuellement en NHL &middot; choisis une équipe ou tape un nom</div>'+part+'<div class="grid">';
ks.forEach(function(ab){var t=S.eq[ab];h+='<button class="tbtn" data-pt="'+ab+'">'+(t&&t.logo?'<img src="'+esc(t.logo)+'">':'<span style="font-family:Oswald,sans-serif;font-weight:700;font-size:18px;color:var(--ice);height:40px;line-height:40px">'+ab+'</span>')+'<span class="n">'+esc(t?t.nom:ab)+'</span><span class="r">'+cnt[ab]+' joueurs</span></button>';});
pl.innerHTML=h+'</div>';var bs=pl.querySelectorAll('[data-pt]');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){navTo('joueurs',{t:this.getAttribute('data-pt')});};}
function faT(id,p){return typeof FA!=='undefined'&&FA?faBtn(id,p.n,p.t,LG):'';}
function loadPlayer(id,tries){tries=tries||0;var pd=document.getElementById('pd');if(!pd)return;pd.setAttribute('data-id',id);var c=pdCache[id];if(c&&Date.now()-c.t<1800000){pd.innerHTML=vFiche(id,c.p,S,renderPlayer(c.p),1);wireHist(pd);duelInit(id,c.p);return;}pd.innerHTML='<div class="status ld">Chargement de la fiche...</div>';
jget('player?id='+id+'&t='+Date.now(),45000).then(function(d){var t=document.getElementById('pd');if(!t||t.getAttribute('data-id')!==String(id))return;if(!d||!d.ok||!d.p)throw new Error('ko');pdCache[id]={t:Date.now(),p:d.p};t.innerHTML=vFiche(id,d.p,S,renderPlayer(d.p),1);wireHist(t);duelInit(id,d.p);}).catch(function(){var t=document.getElementById('pd');if(!t||t.getAttribute('data-id')!==String(id))return;if(tries<1){t.innerHTML='<div class="status">Serveur occupé, nouvel essai...</div>';setTimeout(function(){loadPlayer(id,tries+1);},4000);return;}t.innerHTML='<div class="status">Fiche indisponible pour le moment.<br><button class="back" style="margin:10px 0 0">&#8635; Réessayer</button></div>';var bt=t.getElementsByTagName('button')[0];if(bt)bt.onclick=function(){loadPlayer(id,0);};});}
/* ---------- face-a-face\u00a0: le joueur contre l'adversaire du soir (saison en cours + 3 precedentes) ---------- */
var DUC={},MOISC=['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.'];
function duCtx(D,id,t){var r=chFind(D,id),rv=r?{opp:r.opp,dom:r.dom,jour:r.jour,heure:(r.a&&r.a.heure)||'',vx:1}:null;if(r&&!r.vx)return {opp:r.opp,dom:r.dom,jour:r.jour,heure:(r.a&&r.a.heure)||''};if(!t||!D)return rv;var x=null;
function sc(a,j){if(x||!a)return;if(a.dom===t)x={opp:a.ext,dom:1,jour:j,heure:a.heure||''};else if(a.ext===t)x={opp:a.dom,dom:0,jour:j,heure:a.heure||''};}
var x0=null;(D.an||[]).forEach(function(a){if(chVieux(a)){if(!x&&!x0){sc(a,'');x0=x;x=null;}return;}sc(a,'');});if(!x){var av=D.av||(D===S&&typeof AV!=='undefined'&&AV?AV:null);(av||[]).forEach(function(d){(d.games||[]).forEach(function(a){sc(a,d.date||a.jour||'');});});}
if(x)return x;if(rv)return rv;if(x0)x0.vx=1;return x0;}
function duNom(ab){var e=S&&S.eq&&S.eq[ab];return e&&e.nom?e.nom:ab;}
function duLogo(ab){var e=S&&S.eq&&S.eq[ab];return e&&e.logo?'<img src="'+esc(e.logo)+'" alt="">':'<i class="du-nl">'+esc(ab)+'</i>';}
function duD(d){if(!d||d.length<10)return {j:esc(d||''),a:''};return {j:(+d.slice(8,10))+' '+MOISC[(+d.slice(5,7))-1],a:d.slice(0,4)};}
function duF(v){return (+v||0).toFixed(2).replace('.',',');}
function duPc(q){return (q>=0?'+':'−')+Math.round(Math.abs(q)*100)+' %';}
function duSais(s){s=String(s||'');return s.length===8?s.slice(0,4)+'-'+s.slice(4):s;}
function duHead(P,opp,cx){var soir=cx&&cx.opp===opp,w=soir?((cx.jour?esc(dlabel(cx.jour)):'Ce soir')+(cx.heure?' &middot; '+esc(cx.heure):'')+' &middot; '+(cx.dom?'à domicile':'à l’extérieur')):'Ses matchs passés';
return '<div class="du-top"><span class="du-eb">Face-à-face</span><span class="du-when">'+w+'</span></div><div class="du-vs"><div class="du-sd"><span class="du-av">'+(P.ph?'<img src="'+esc(vig(P.ph))+'" alt="">':'')+'</span><b>'+esc(P.n||'')+'</b><i>'+esc(posfr(P.pos,1))+(P.t?' &middot; '+esc(P.t):'')+'</i></div><div class="du-x"><b>VS</b></div><div class="du-sd r"><span class="du-av lg">'+duLogo(opp)+'</span><b>'+esc(duNom(opp))+'</b><i>'+esc(opp)+'</i></div></div>';}
function duBadge(d,on){var t=d.t,M=d.m,n=t.gp,i;if(!n)return null;var S0=(d.saisons||[])[0],dep=M[M.length-1].s===S0?'cette saison':'depuis '+duSais(M[M.length-1].s);
if(d.G){var nd=t.nd||0,sv=t.sa?(t.sa-t.ga)/t.sa:null;
if(nd>=2&&t.dw===nd)return {k:'hot',i:'🏆',t:'Fiche parfaite contre '+on+'\u00a0: '+plur(t.dw,'victoire')+' en '+plur(nd,'match')};
if(n>=3&&sv!=null&&sv>=0.925)return {k:'hot',i:'🧱',t:'Un mur contre '+on+'\u00a0: '+svf(sv)+' d’arrêts sur '+plur(n,'match')};
if(nd>=3&&t.dw===0)return {k:'cold',i:'🧊',t:'Jamais gagné contre '+on+' en '+plur(nd,'match')};
if(n>=3&&sv!=null&&sv<0.885)return {k:'cold',i:'⚠️',t:'Souvent en difficulté contre '+on+' ('+svf(sv)+' d’arrêts)'};
if(nd>=3&&t.dw/nd>=0.6)return {k:'hot',i:'📈',t:plur(t.dw,'victoire')+' en '+plur(nd,'match')+' contre '+on};
return {k:'info',i:'📋',t:plur(n,'match')+' contre '+on+' '+dep};}
var sp=0,sg=0;for(i=0;i<M.length&&M[i].p>0;i++)sp++;for(i=0;i<M.length&&M[i].g>0;i++)sg++;
var r=d.ref,pr=r&&r.gp?r.p/r.gp:null,pv=t.p/n;
if(sg>=2)return {k:'hot',i:'🎯',t:'A marqué lors de ses '+sg+' derniers matchs contre '+on};
if(sp>=3)return {k:'hot',i:'🔥',t:sp+' matchs de suite avec au moins 1 point contre '+on};
if(n>=3&&t.np===0)return {k:'cold',i:'🧊',t:'Aucun point en '+n+' matchs contre '+on};
if(n>=4&&t.ng/n>=0.4)return {k:'hot',i:'🎯',t:'Buteur dans '+t.ng+' de ses '+n+' matchs contre '+on};
if(n>=4&&pr&&pv>=pr*1.3)return {k:'hot',i:'📈',t:'Plus décisif contre '+on+' que d’habitude'};
if(n>=4&&pr&&pv<=pr*0.6)return {k:'cold',i:'📉',t:'Moins décisif contre '+on+' que d’habitude'};
return {k:'info',i:'📋',t:plur(n,'match')+' contre '+on+' '+dep};}
function duBar(lab,f,txt,c){var w=Math.max(0,Math.min(100,f*100));return '<div class="du-bar"><span class="du-bl">'+lab+'</span><span class="du-bt"><i class="'+c+'" style="width:'+(w>0?Math.max(3,w):0).toFixed(0)+'%"></i></span><b>'+txt+'</b></div>';}
function duCmp(d,on){var t=d.t,n=t.gp,r=d.ref;if(!r||!r.gp||!n)return '';var rl=r.lab==='cette saison'?'Cette saison':'Carrière',h='<div class="du-sec"><div class="du-h">Contre '+esc(on)+' ou d’habitude\u00a0?</div>',q,vd;
if(d.G){var sv=t.sa?(t.sa-t.ga)/t.sa:null,rs=r.svp!=null?+r.svp:null,ga=t.toi?t.ga*3600/t.toi:null,rg=r.gaa!=null?+r.gaa:null;if(sv==null||rs==null)return '';
var fs=function(v){return (v-0.85)/0.1;};h+='<div class="du-cl">% d’arrêts (plus c’est haut, mieux c’est)</div>'+duBar('Contre '+esc(d.opp),fs(sv),svf(sv),'a')+duBar(rl,fs(rs),svf(rs),'b');
if(ga!=null&&rg!=null){var mg=Math.max(ga,rg,1)*1.15;h+='<div class="du-cl">Buts encaissés par match (plus c’est bas, mieux c’est)</div>'+duBar('Contre '+esc(d.opp),ga/mg,duF(ga),'a')+duBar(rl,rg/mg,duF(rg),'b');}
q=sv-rs;vd=q>=0.01?'<span class="up">Meilleur</span> contre '+esc(on)+' que d’habitude\u00a0: '+svf(sv)+' d’arrêts au lieu de '+svf(rs)+'.':(q<=-0.01?'<span class="dn">Moins bon</span> contre '+esc(on)+' que d’habitude\u00a0: '+svf(sv)+' d’arrêts au lieu de '+svf(rs)+'.':'Contre '+esc(on)+', il arrête les tirs <b>comme d’habitude</b>.');
return h+'<div class="du-vd">'+vd+'</div></div>';}
[['Buts',t.g/n,r.g/r.gp],['Points',t.p/n,r.p/r.gp]].forEach(function(x){var mx=Math.max(x[1],x[2],0.1)*1.15;h+='<div class="du-cl">'+x[0]+' par match</div>'+duBar('Contre '+esc(d.opp),x[1]/mx,duF(x[1]),'a')+duBar(rl,x[2]/mx,duF(x[2]),'b');});
var rp=r.p/r.gp;q=rp>0?(t.p/n)/rp-1:0;
vd=q>=0.15?'<span class="up">Plus décisif</span> contre '+esc(on)+' que d’habitude ('+duPc(q)+' de points par match).':(q<=-0.15?'<span class="dn">Moins décisif</span> contre '+esc(on)+' que d’habitude ('+duPc(q)+' de points par match).':'Contre '+esc(on)+', il produit <b>à peu près comme d’habitude</b>.');
return h+'<div class="du-vd">'+vd+'</div></div>';}
function duRing(k,n,lab){var p=n?Math.round(k/n*100):0;return '<div class="du-rg"><div class="du-ring" style="--p:'+p+'"><b>'+p+'<small>%</small></b></div><div class="du-rl">'+lab+'</div><div class="du-rq">'+k+' match'+(k>1?'s':'')+' sur '+n+'</div></div>';}
function duRow(m,G,opp,cls){var dd=duD(m.d),rc=m.res==='V'?'w':(m.res==='D'?'l':(m.res==='DP'?'o':'n'));
var chip='<span class="du-rs '+rc+'">'+(m.res||'–')+(m.sc?' '+esc(m.sc):'')+'</span>';
var tags=(m.lpt==='OT'?'<span class="du-tg">Prolongation</span>':(m.lpt==='SO'?'<span class="du-tg">Tirs au but</span>':''))+(m.gt===3?'<span class="du-tg po">Séries</span>':'');
var st;if(G){st=(m.st===0?'<span class="du-c">Entré en cours de match</span>':'')+'<span class="du-c k">'+m.sv+' arrêts sur '+m.sa+'</span>'+(m.sa?'<span class="du-c">'+svf((m.sa-m.ga)/m.sa)+'</span>':'')+(m.so?'<span class="du-c g">Blanchissage</span>':'');}
else{st=(m.g?'<span class="du-c g">'+plur(m.g,'but')+'</span>':'')+(m.a?'<span class="du-c a">'+plur(m.a,'passe')+'</span>':'')+(!m.p?'<span class="du-c z">0 point</span>':'')+'<span class="du-c">'+plur(m.sh||0,'tir')+'</span>'+(m.toi?'<span class="du-c t">'+esc(m.toi)+' de jeu</span>':'');}
return '<li class="du-li '+rc+cls+'"><div class="du-dt"><b>'+dd.j+'</b><i>'+dd.a+'</i></div><div class="du-bo"><div class="du-l1">'+chip+'<span class="du-wh">'+(m.h?'à domicile':'à l’extérieur')+'</span>'+tags+'</div><div class="du-l2">'+st+'</div></div></li>';}
function duSel(own,cur){var L=Object.keys((S&&S.eq)||{}).filter(function(a){return a!==own;}).sort(function(a,b){return duNom(a).localeCompare(duNom(b));});
return '<label class="du-pick"><span>Voir contre</span><select class="du-sel" aria-label="Choisir une autre équipe">'+(cur?'':'<option value="">Choisir une équipe…</option>')+L.map(function(a){return '<option value="'+esc(a)+'"'+(a===cur?' selected':'')+'>'+esc(duNom(a))+'</option>';}).join('')+'</select></label>';}
function duelHtml(d,cx,P){var opp=d.opp,on=duNom(opp),G=d.G,t=d.t,n=t.gp,M=d.m||[],h='<div class="card du">'+duHead(P,opp,cx)+'<div class="du-in">';
if(!n){var SS=d.saisons||[];return h+'<div class="du-bd info"><span>🆕</span><span>Aucun match contre '+esc(on)+(SS.length>1?' depuis '+duSais(SS[SS.length-1]):' cette saison (sa première saison en NHL)')+'.</span></div><div class="du-nt">Pas d’historique contre cette équipe\u00a0: le % de la fiche se fie au reste de l’analyse (forme, gardien adverse, temps de jeu…).</div>'+duSel(P.t,opp)+'</div></div>';}
var b=duBadge(d,on);if(b)h+='<div class="du-bd '+b.k+'"><span>'+b.i+'</span><span>'+esc(b.t)+'</span></div>';
var sv=t.sa?(t.sa-t.ga)/t.sa:null,gaa=t.toi?t.ga*3600/t.toi:null;
var K=G?[['Matchs',n],['Victoires',t.dw||0,1],['Moyenne',gaa!=null?duF(gaa):'–'],['% arrêts',sv!=null?svf(sv):'–',1],['Blanchis.',t.so||0]]:[['Matchs',n],['Buts',t.g,1],['Passes',t.a],['Points',t.p,1],['Tirs',t.sh]];
h+='<div class="du-k">'+K.map(function(x){return '<div class="du-kt'+(x[2]?' hi':'')+'"><b>'+x[1]+'</b><span>'+x[0]+'</span></div>';}).join('')+'</div>';
h+=duCmp(d,on);
if(G){var g2=M.filter(function(m){return m.ga<=2;}).length,s9=M.filter(function(m){return m.sa&&(m.sa-m.ga)/m.sa>=0.9;}).length;
h+='<div class="du-sec"><div class="du-h">Ses matchs contre '+esc(on)+'</div><div class="du-rgs">'+duRing(t.dw||0,t.nd||n,'Victoires')+duRing(g2,n,'2 buts ou moins encaissés')+duRing(s9,n,'90 % d’arrêts ou +')+'</div></div>';}
else{h+='<div class="du-sec"><div class="du-h">Ce qu’il a fait contre '+esc(on)+'</div><div class="du-rgs">'+duRing(t.ng,n,'A marqué')+duRing(t.np,n,'Au moins 1 point')+duRing(t.n2,n,'2 points ou +')+'</div></div>';}
if(t.w+t.l+t.otl>0)h+='<div class="du-rec"><span>Son équipe dans ces matchs\u00a0:</span><span class="du-rs w">'+t.w+' V</span><span class="du-rs l">'+t.l+' D</span>'+(t.otl?'<span class="du-rs o">'+t.otl+' DP</span>':'')+'</div>';
var SHOW=5,k=0,ls=null,tl='';M.forEach(function(m){var hid=k>=SHOW?' du-hid':'';if(m.s!==ls){tl+='<li class="du-sn'+hid+'">Saison '+esc(duSais(m.s))+'</li>';ls=m.s;}tl+=duRow(m,G,opp,hid);k++;});
h+='<div class="du-sec"><div class="du-h">Match par match</div><ul class="du-tl">'+tl+'</ul>'+(M.length>SHOW?'<button class="back du-more" data-n="'+(M.length-SHOW)+'">Voir '+(M.length-SHOW>1?'les '+(M.length-SHOW)+' autres matchs':'l’autre match')+'</button>':'')+'<div class="du-lg">V = victoire de son équipe &middot; D = défaite &middot; DP = défaite en prolongation ou aux tirs au but. Le score est celui de son équipe en premier.</div></div>';
h+='<div class="du-nt"><b>À savoir\u00a0:</b> '+plur(n,'match')+', c’est '+(n<5?'très peu':'peu')+'. Ces chiffres montrent une tendance, pas une certitude. Le % de la fiche combine déjà bien d’autres éléments (forme, gardien adverse, temps de jeu…). Période\u00a0: saison en cours et 3 saisons d’avant, saison régulière et séries.</div>';
return h+duSel(P.t,opp)+'</div></div>';}
function duPut(sl,h){var r=sl.getBoundingClientRect(),h0=sl.offsetHeight;sl.innerHTML=typo(h);var dh=sl.offsetHeight-h0;if(dh&&r.bottom<70){try{window.scrollBy(0,dh);}catch(e){}}}
function duWire(sl){var s=sl.querySelector('.du-sel');if(s)s.addEventListener('change',function(){var v=this.value;if(!v)return;duelGo(sl,v,1);});
var mb=sl.querySelector('.du-more');if(mb)mb.addEventListener('click',function(){var u=sl.querySelector('.du-tl');if(!u)return;var o=u.classList.toggle('open');var n=this.getAttribute('data-n');this.textContent=o?'Masquer les anciens matchs':(n>1?'Voir les '+n+' autres matchs':'Voir l’autre match');});
var rb=sl.querySelector('.du-re');if(rb)rb.addEventListener('click',function(){duelGo(sl,rb.getAttribute('data-o'),0);});}
function duelInit(id,P,nl){var sl=document.getElementById('duel');if(!sl||!P)return;sl._id=String(id);sl._P=P;sl._cx=duCtx(S,id,P.t);
if(!nl&&!AV&&(!sl._cx||sl._cx.vx))loadAvenir();
if(sl._cx&&sl._cx.opp)duelGo(sl,sl._cx.opp,0);else{var att=!AV&&!nl;sl.setAttribute('data-k','');duPut(sl,'<div class="card du du-min"><div class="du-top"><span class="du-eb">Face-à-face</span></div><div class="du-in"><div class="du-wait">'+(att?'<span class="du-sp"></span>Recherche de son prochain match&hellip;':'Pas de match prévu pour le moment. Choisis une équipe pour voir ses anciens matchs contre elle.')+'</div>'+duSel(P.t,'')+'</div></div>');duWire(sl);}}
function pdAvenir(nl){var t=document.getElementById('pd'),sl=document.getElementById('duel');if(!t||!sl||!sl._P||LG!=='nhl')return;var id=sl._id,P=sl._P,cx=duCtx(S,id,P.t),old=sl._cx;
if(cx&&old&&old.opp===cx.opp&&old.jour===cx.jour)return;if(!cx&&!old&&nl===undefined&&sl.querySelector('.du-sp')===null)return;
var fc=t.querySelector('.fs-c');if(fc)fc.innerHTML=chSoir(S,id)||VFIN;
duelInit(id,P,nl===undefined?1:nl);}
function duelGo(sl,opp,user){var k=sl._id+'|'+opp;sl.setAttribute('data-k',k);var c=DUC[k];
if(c&&Date.now()-c.t<1800000){duPut(sl,duelHtml(c.d,sl._cx,sl._P));duWire(sl);if(user)try{sl.scrollIntoView({block:'start'});}catch(e){}return;}
duPut(sl,'<div class="card du du-ld">'+duHead(sl._P,opp,sl._cx)+'<div class="du-in"><div class="du-wait"><span class="du-sp"></span>Recherche de ses matchs contre '+esc(duNom(opp))+'…</div></div></div>');
if(user)try{sl.scrollIntoView({block:'start'});}catch(e){}
jget('duel.json?id='+encodeURIComponent(sl._id)+'&opp='+encodeURIComponent(opp),30000).then(function(d){if(!d||!d.ok||!d.t)throw new Error('ko');DUC[k]={t:Date.now(),d:d};if(sl.getAttribute('data-k')!==k||!document.body.contains(sl))return;duPut(sl,duelHtml(d,sl._cx,sl._P));duWire(sl);}).catch(function(){if(sl.getAttribute('data-k')!==k||!document.body.contains(sl))return;duPut(sl,'<div class="card du du-min">'+duHead(sl._P,opp,sl._cx)+'<div class="du-in"><div class="du-wait">Face-à-face indisponible pour le moment.<br><button class="back du-re" data-o="'+esc(opp)+'">&#8635; Réessayer</button></div>'+duSel(sl._P.t,opp)+'</div></div>');duWire(sl);});}
function wireHist(t){var b=t.querySelector('#morehist');if(b)b.onclick=function(){var o=document.getElementById('othhist');if(!o)return;var sh=o.style.display==='none';o.style.display=sh?'block':'none';this.textContent=sh?'Masquer les autres ligues':'Voir aussi juniors et autres ligues';};}
function tiles(st,G){if(!st)return '<div class="status">Pas encore de match joué.</div>';var t=G?[['Matchs',nv(st.gamesPlayed)],['Victoires',nv(st.wins)],['Moyenne',nv(st.goalsAgainstAvg,2)],['% arrêts',svf(st.savePctg)],['Blanchiss.',nv(st.shutouts)]]:[['Matchs',nv(st.gamesPlayed)],['Buts',nv(st.goals)],['Passes',nv(st.assists)],['Points',nv(st.points)],['+/-',pmf(st.plusMinus)]];return '<div class="tiles">'+t.map(function(x){return '<div class="tile"><div class="tv">'+x[1]+'</div><div class="tl">'+x[0]+'</div></div>';}).join('')+'</div>';}
function htab(rows,lg,G){var h='<table class="gl10"><tr><th class="l">Saison</th><th class="l">Équipe</th>'+(lg?'<th>Ligue</th>':'')+(G?'<th>MJ</th><th>V</th><th>Moy.</th><th>% arr.</th>':'<th>MJ</th><th>B</th><th>A</th><th>Pts</th>')+'</tr>';rows.forEach(function(x){h+='<tr><td class="l">'+sfmt(x.s)+'</td><td class="l w">'+esc(x.tm)+'</td>'+(lg?'<td>'+esc(x.lg)+'</td>':'')+(G?'<td>'+nv(x.gp)+'</td><td>'+nv(x.w)+'</td><td>'+nv(x.gaa,2)+'</td><td>'+svf(x.sv)+'</td>':'<td>'+nv(x.gp)+'</td><td>'+nv(x.g)+'</td><td>'+nv(x.a)+'</td><td class="hl">'+nv(x.p)+'</td>')+'</tr>';});return h+'</table>';}
function renderPlayer(p){var G=p.pos==='G',L=p.last||[];
var h='';
var lieu=[p.city,p.prov].filter(function(x){return x;}).join(', ');
var inf=[['Âge',age(p.bd)||'–'],['Né le',dfr(p.bd)||'–'],['Taille',p.cm?p.cm+' cm':'–'],['Poids',p.kg?p.kg+' kg':'–'],['Pays de naissance',(flag(p.c)?flag(p.c)+' ':'')+esc(paysN(p.c))],['Ville natale',esc(lieu)||'–'],[G?'Attrape':'Tire',p.sh==='L'?'de la gauche':(p.sh==='R'?'de la droite':'–')],['Repêchage',p.draft?(esc(p.draft.y)+' &middot; '+esc(p.draft.r)+(p.draft.r==1?'re':'e')+' ronde, '+esc(p.draft.o)+(p.draft.o==1?'er':'e')+' choix ('+esc(p.draft.t)+')'):'Non repêché']];
var cs=p.cur||{},sl=G?[['MJ',nv(cs.gamesPlayed)],['V',nv(cs.wins)],['Moy.',nv(cs.goalsAgainstAvg,2)],['% arr.',svf(cs.savePctg)],['BL',nv(cs.shutouts)]]:[['MJ',nv(cs.gamesPlayed)],['B',nv(cs.goals)],['A',nv(cs.assists)],['PTS',nv(cs.points)],['+/-',pmf(cs.plusMinus)]];
var fact='';if(L.length){if(G){var nw=L.filter(function(x){return x.dec==='W';}).length;fact='<b>'+nw+' victoire'+(nw>1?'s':'')+'</b> sur ses '+L.length+' derniers matchs';}else{var bg=L.reduce(function(m,x){return (+x.p||0)>(+m.p||0)?x:m;},L[0]);if(+bg.p>0)fact='Meilleur match récent : <b>'+bg.p+' point'+(bg.p>1?'s':'')+'</b> contre '+esc(bg.o)+' le '+fdate(bg.d);}}
h+=vcardHtml({lg:'NHL',no:p.no,ph:p.ph,name:p.n,team:p.tn||p.t,logo:p.logo,pos:posfr(p.pos,1),line:[age(p.bd),p.cm?p.cm+' cm':'',(flag(p.c)?flag(p.c)+' ':'')+esc(paysN(p.c))].filter(function(x){return x;}).join(' &middot; '),infos:inf,stats:null,season:'Cette saison',fact:fact});
h+='<h2>Cette saison</h2>'+tiles(p.cur,G)+(G?gaFi(p.t,p.id):'');
h+='<h2>'+(L.length?L.length+' derniers matchs':'Derniers matchs')+'</h2>';
if(!L.length){h+='<div class="status">Aucun match joué cette saison pour le moment.</div>';}
else if(G){var w=0,l=0,o=0,sa=0,ga=0;var rows=L.map(function(x){if(x.dec==='W')w++;else if(x.dec==='L')l++;else if(x.dec==='O')o++;sa+=(+x.sa||0);ga+=(+x.ga||0);var dc={W:'V',L:'D',O:'DP'}[x.dec]||'–';return '<tr><td class="l">'+fdate(x.d)+'</td><td>'+(x.h?'':'@')+esc(x.o)+'</td><td'+(x.dec==='W'?' class="hl"':'')+'>'+dc+'</td><td>'+nv(x.sa)+'</td><td>'+nv(x.ga)+'</td><td>'+svf(x.sv)+'</td><td>'+esc(x.toi||'–')+'</td></tr>';}).join('');
h+='<div class="sumline">Bilan : <b>'+w+' V</b> &middot; '+l+' D &middot; '+o+' DP &middot; '+(sa?svf(1-ga/sa):'–')+' d&#39;arrêts</div><table class="gl10"><tr><th class="l">Date</th><th>Adv.</th><th>Déc.</th><th>Tirs</th><th>BC</th><th>% arr.</th><th>TdG</th></tr>'+rows+'<tr class="tot"><td class="l">Total</td><td></td><td>'+w+'-'+l+'-'+o+'</td><td>'+sa+'</td><td>'+ga+'</td><td>'+(sa?svf(1-ga/sa):'–')+'</td><td></td></tr></table><div class="small">@ = à l&#39;extérieur &middot; Déc. = décision (V, D, DP = défaite en prolongation) &middot; BC = buts contre &middot; TdG = temps de glace</div>';}
else{var tg=0,ta=0,tp=0,tpm=0,ts=0;var rows=L.map(function(x){tg+=(+x.g||0);ta+=(+x.a||0);tp+=(+x.p||0);tpm+=(+x.pm||0);ts+=(+x.s||0);return '<tr><td class="l">'+fdate(x.d)+'</td><td>'+(x.h?'':'@')+esc(x.o)+'</td><td'+(x.g>0?' class="hl"':'')+'>'+nv(x.g)+'</td><td'+(x.a>0?' class="hl"':'')+'>'+nv(x.a)+'</td><td'+(x.p>0?' class="hl"':'')+'>'+nv(x.p)+'</td><td>'+pmf(x.pm)+'</td><td>'+nv(x.s)+'</td><td>'+esc(x.toi||'–')+'</td></tr>';}).join('');
h+='<div class="sumline">Sur ces '+L.length+' matchs : <b>'+tg+' but'+(tg>1?'s':'')+'</b>, '+ta+' passe'+(ta>1?'s':'')+', <b>'+tp+' point'+(tp>1?'s':'')+'</b> ('+(tp/L.length).toFixed(1).replace('.',',')+' par match)</div><table class="gl10"><tr><th class="l">Date</th><th>Adv.</th><th>B</th><th>A</th><th>Pts</th><th>+/-</th><th>Tirs</th><th>TdG</th></tr>'+rows+'<tr class="tot"><td class="l">Total</td><td></td><td>'+tg+'</td><td>'+ta+'</td><td>'+tp+'</td><td>'+pmf(tpm)+'</td><td>'+ts+'</td><td></td></tr></table><div class="small">@ = à l&#39;extérieur &middot; B = buts &middot; A = passes décisives &middot; TdG = temps de glace</div>';}
if(p.lsrc==='last5')h+='<div class="small">Seuls les 5 derniers matchs sont disponibles pour le moment.</div>';
h+='<h2>Carrière NHL (saison régulière)</h2>'+tiles(p.car,G);
var hn=(p.hist||[]).filter(function(x){return x.lg==='NHL';}).reverse(),ho=(p.hist||[]).filter(function(x){return x.lg!=='NHL';}).reverse();
h+='<h2>Historique</h2>'+(hn.length?htab(hn,false,G):'<div class="status">Pas encore de saison en NHL.</div>');
if(ho.length)h+='<button class="back moreh" id="morehist">Voir aussi juniors et autres ligues ('+ho.length+')</button><div id="othhist" style="display:none;margin-top:10px">'+htab(ho,true,G)+'</div>';
return h;}
var LG='nhl';try{var _lg0=localStorage.getItem('lg');if(_lg0==='khl'||_lg0==='liiga'||_lg0==='magnus'||_lg0==='nba'||_lg0==='tennis')LG=_lg0;}catch(e){}
var LIGUES={khl:{nom:'KHL',kp:'k',chargement:'22 équipes et tous leurs joueurs'},liiga:{nom:'Liiga',kp:'l',chargement:'17 équipes et tous leurs joueurs'},magnus:{nom:'Ligue Magnus',kp:'m',chargement:'12 équipes et tous leurs joueurs'},nba:{nom:'NBA',kp:'b',chargement:'30 équipes et tous leurs joueurs'},tennis:{nom:'Tennis',kp:'t',chargement:'les 500 meilleurs, hommes et femmes'}};
var KCACHE={khl:null,liiga:null,magnus:null,nba:null,tennis:null};
function ligNom(){return (LIGUES[LG]||{}).nom||'';}
var KD=null,kdLoading=false;
var K=null,kLoading='',kErr='',kvue='matchs',kAvDay=0,kSelTeam=null,kTdC={},kPI=null,kPIload=false,kSelPl=null,kPlTeam=null,kPlQ='',kPdC={},kKey=null,kBack=null,kLiveT=0,kDataT=0;
function withK(fn){var s0=S;S=K;try{return fn();}finally{S=s0;}}
/* change de ligue (les donnees) ; la page a afficher est decidee par navDraw */
function setLg(l){LG=l;document.body.classList.toggle('nba',l==='nba');document.body.classList.toggle('tennis',l==='tennis');if(FJN!==(l==='nba')){FJN=l==='nba';FJT=FJN?'p':'b';}try{localStorage.setItem('lg',l);}catch(e){}
document.body.classList.toggle('khl',l==='khl');document.body.classList.toggle('liiga',l==='liiga');document.body.classList.toggle('magnus',l==='magnus');document.body.classList.toggle('lig',l!=='nhl');
if(l==='nhl')return;K=KCACHE[l];kSelTeam=null;kSelPl=null;kPlTeam=null;kPlQ='';kTdC={};kPI=null;kPIload=false;kPdC={};kKey=null;kErr='';kFail=0;
if(K){kDataT=KCACHE[l+'_t']||0;kLiveT=0;setTimeout(pullKLive,0);}else setTimeout(loadK,0);}
function kprep(d,lg){d.kp=(LIGUES[lg]||{}).kp||'k';d.recf=function(t){return t.pts+' pts &middot; '+t.gp+' MJ';};KCACHE[lg]=d;KCACHE[lg+'_t']=Date.now();if(LG===lg){K=d;kDataT=Date.now();}}
/* le menu des ligues s'ouvre : on demande deja la KHL et la Liiga, elles seront la quand on touche leur nom */
var KPRE={},KATT={};
function kPre(lg){var p=KPRE[lg];if(p&&Date.now()-p.t<60000)return p.p;p=KPRE[lg]={t:Date.now()};var fin=function(){if(KPRE[lg]===p)delete KPRE[lg];};p.p=jget(lg+'/data.json?t='+Date.now(),120000);p.p.then(function(d){if(!d||!d.ok)fin();},fin);return p.p;}
function kAvance(){['khl','liiga','magnus','nba','tennis'].forEach(function(lg){if(!KCACHE[lg]&&lg!==LG)kPre(lg);});}
/* kLoading = la ligue en cours de lecture : passer de la KHL a la Liiga pendant une lecture en lance une autre */
function loadK(){var lg=LG;if(lg==='nhl'||kLoading===lg)return;kLoading=lg;drawKhl(NV.v!=='jour');
kPre(lg).then(function(d){delete KPRE[lg];if(kLoading===lg)kLoading='';if(d&&d.ok&&d.K){kprep(d.K,lg);if(LG===lg){kErr='';if(d.vieux)kDataT=Date.now()-880000;}}else if(d&&d.attends&&(KATT[lg]=(KATT[lg]||0)+1)<30){if(LG===lg)setTimeout(function(){if(LG===lg&&!K)loadK();},2500);}else if(LG===lg){KATT[lg]=0;kErr=(d&&d.err)||('Données '+ligNom()+' indisponibles pour le moment.');setTimeout(function(){if(LG===lg&&!K&&!document.hidden)loadK();},20000);}
if(LG===lg){drawKhl(NV.v!=='jour');if(K)pullKLive();}}).catch(function(){if(kLoading===lg)kLoading='';if(LG===lg){kErr='Le serveur ne répond pas pour le moment.';drawKhl(true);}});}
var kLP=false,kTry=0,kFail=0,kDataTry=0;
function pullKLive(){if(!K||LG==='nhl'||kLP)return;var lg=LG;kLP=true;kTry=Date.now();jget(lg+'/live.json?v='+encodeURIComponent(K._lv||'')+'&t='+Date.now(),40000).then(function(d){kLP=false;if(d&&d.ok&&LG===lg&&K){kFail=0;kLiveT=Date.now();if(d.live){butVu(K.live,d.live);K.live=d.live;K._lv=d.v||'';if(kvue==='matchs'||kvue==='match')kView(false);}if(d.vieux)bientot(lg+'v',function(){if(LG===lg)pullKLive();});}else kFail++;vPanne();}).catch(function(){kLP=false;kFail++;vPanne();});}
setInterval(function(){if(LG==='nhl'||document.hidden||!K)return;var lg=LG;var any=(K.live||[]).some(function(m){return m.etat==='LIVE';});
if(!kLP&&Date.now()-kTry>(kFail?Math.min(30000,4000*kFail):(any?1900:120000)))pullKLive();
if(Date.now()-kDataT>900000&&!kLoading&&Date.now()-kDataTry>60000){kDataTry=Date.now();jget(lg+'/data.json?t='+Date.now(),120000).then(function(d){if(d&&d.ok&&d.K&&LG===lg&&K){var lv=K.live;kprep(d.K,lg);if(lv&&lv.length)K.live=lv;kKey=null;kView(false);}}).catch(function(){});}},1000);
function drawKhl(anim){var c=document.getElementById('khlv');if(!c||LG==='nhl')return;
if(kvue==='plus'||kvue==='recu'||kvue==='jour'||kvue==='diag'||K){if(!document.getElementById('kc'))c.innerHTML='<div id="kc"></div>';if(kvue==='diag'){drawKdiag();return;}kView(anim);return;}
c.innerHTML=kLoading||!kErr?'<div class="status ld">Chargement '+(LG==='tennis'?'du tennis':'de la '+ligNom())+'…<br><small>Jusqu’à 30 secondes la première fois : '+((LIGUES[LG]||{}).chargement||'')+'</small></div>':'<div class="status">'+esc(kErr)+'<br><button class="mbt" style="margin:12px 0 0" id="kretry">Réessayer</button></div>';var r=document.getElementById('kretry');if(r)r.onclick=loadK;}
function kView(anim){var kc=document.getElementById('kc'),v=NV.v;if(!kc||LG==='nhl'||(!K&&v!=='plus'&&v!=='recu'&&v!=='jour'))return;var key=navKey(NV);
if(VFIX[v]){if(!anim&&kKey===key)return;kKey=key;}else kKey=null;var s0=S;S=K||{eq:{}};var h;try{h=rVue(v)||(v==='equipes'?kEquipesHtml():v==='joueurs'?kJoueursHtml():kClassHtml());}finally{S=s0;}
vPose(kc,h,anim);if(v==='equipes')wireKEq();if(v==='joueurs')wireKPl();}
function kConfName(c){return c==='West'?'Conférence Ouest':c==='East'?'Conférence Est':(c?'Conférence '+esc(c):ligNom());}
function kClassHtml(){var cf={};Object.keys(K.eq).forEach(function(k){var t=K.eq[k];t.code=k;var c=t.conf||'';(cf[c]=cf[c]||[]).push(t);});var order=Object.keys(cf).sort(function(a,b){var r={West:0,East:1};return (r[a]!=null?r[a]:2)-(r[b]!=null?r[b]:2);});
var h='';order.forEach(function(c){var L=cf[c].sort(function(a,b){return (b.pts-a.pts)||(a.gp-b.gp)||((b.gf-b.ga)-(a.gf-a.ga));});h+='<h2>'+kConfName(c)+'</h2><table class="stand"><tr><th>#</th><th class="t">Équipe</th><th>MJ</th><th>V</th><th>D</th><th>Prol.</th><th>PTS</th><th>Diff</th></tr>';L.forEach(function(t,i){var df=t.gf-t.ga;h+='<tr'+(i===7?' class="kcut"':'')+'><td><span class="rkm">'+(i+1)+'</span></td><td class="t"><img class="mini" src="'+esc(t.logo)+'" alt="">'+esc(t.nom)+'</td><td>'+t.gp+'</td><td>'+t.v+'</td><td>'+t.d+'</td><td>'+t.dp+'</td><td><b style="color:var(--ice)">'+t.pts+'</b></td><td>'+(df>0?'+':'')+df+'</td></tr>';});h+='</table>';});
return h+'<div class="small">V et D = victoires et défaites dans le temps réglementaire. Prol. = matchs décidés en prolongation ou aux tirs au but (victoire 2 pts, défaite 1 pt). Les 8 premiers '+(LG==='magnus'?'jouent le titre en séries (trait de couleur), les 4 derniers jouent leur maintien.':'de chaque conférence vont en séries (trait de couleur).')+'</div>';}
function kEquipesHtml(){if(kSelTeam){var t=K.eq[kSelTeam];if(!t){kSelTeam=null;return kEquipesHtml();}
return xTete(t.nom,t.pts+' points<br>'+t.v+' victoires, '+(t.d+t.dp)+' défaites',[],t.logo||vLo(kSelTeam),vCo(kSelTeam))+eqForme(t)+profilPlus(t,kSelTeam,{eq:K.eq,an:K.an||[]})+gaEq(kSelTeam)+'<div id="ktd"></div>';}
var ks=Object.keys(K.eq).sort(function(a,b){return K.eq[a].nom<K.eq[b].nom?-1:1;});return '<h2>Choisis une équipe</h2><div class="grid">'+ks.map(function(k){var t=K.eq[k];return '<button class="tbtn" data-kt="'+k+'"><img src="'+esc(t.logo)+'" alt=""><span class="n">'+esc(t.nom)+'</span><span class="r">'+t.pts+' pts</span></button>';}).join('')+'</div>';}
function wireKEq(){var kc=document.getElementById('kc');if(kSelTeam){loadKTeam(kSelTeam,0);return;}var bs=kc.querySelectorAll('[data-kt]');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){navTo('equipes',{t:this.getAttribute('data-kt')});};}
function loadKTeam(code,tries){var td=document.getElementById('ktd');if(!td)return;td.setAttribute('data-ab',code);var c=kTdC[code];if(c&&Date.now()-c.t<300000){td.innerHTML=withK(function(){return renderTeamDetail(code,c.g);});return;}td.innerHTML='<div class="status ld" style="margin-top:10px">Chargement des 10 derniers matchs...</div>';
jget(LG+'/team?ab='+encodeURIComponent(code)+'&t='+Date.now(),60000).then(function(d){var t=document.getElementById('ktd');if(!t||t.getAttribute('data-ab')!==code)return;if(!d||!d.ok)throw new Error('ko');kTdC[code]={t:Date.now(),g:d.games};t.innerHTML=withK(function(){return renderTeamDetail(code,d.games);});}).catch(function(){var t=document.getElementById('ktd');if(!t||t.getAttribute('data-ab')!==code)return;if(!tries){setTimeout(function(){loadKTeam(code,1);},4000);t.innerHTML='<div class="status" style="margin-top:10px">Serveur occupé, nouvel essai...</div>';return;}t.innerHTML='<div class="status" style="margin-top:10px">Matchs indisponibles pour le moment.</div>';});}
function kPosL(x){return KPOSL[x];}
function kGrp(){return [['F','Attaquants'],['D','Défenseurs'],['G','Gardiens']];}
var KPOS={F:'Att',D:'Déf',G:'Gardien'},KPOSL={F:'Attaquant',D:'Défenseur',G:'Gardien'};
function kprow(p){return '<div class="prow plrow" data-kp="'+esc(p.id)+'"><img src="'+esc(vig(p.ph))+'" loading="lazy" alt=""><div class="nm">'+esc(p.n)+' <span class="tm">'+(p.no!=null?'#'+esc(p.no)+' &middot; ':'')+KPOS[p.pos]+(kPlTeam?'':' &middot; '+esc(p.t))+'</span></div><div class="pmeta">'+(p.flag?'<img class="kflag" src="'+esc(p.flag)+'" alt="">':'')+(p.age?' '+esc(p.age)+' ans':'')+'</div></div>';}
function kJoueursHtml(){if(kSelPl)return '<div id="kpd"></div>';return '<h2>Fiches joueurs '+ligNom()+'</h2><div class="search" style="margin-bottom:12px"><input id="kpq" placeholder="Nom d&#39;un joueur (ex : '+(LG==='khl'?'Kuzmin':(LG==='nba'?'Doncic':(LG==='magnus'?'Bozon':'Mäkiaho')))+')" value="'+esc(kPlQ)+'" autocomplete="off"></div><div id="kplist"></div>';}
function wireKPl(){if(kSelPl){loadKPlayer(kSelPl,0);return;}
var q=document.getElementById('kpq');if(q)q.oninput=function(){kPlQ=this.value;kDrawPl();};kDrawPl();if(!kPI)loadKPI();}
function loadKPI(){if(kPIload)return;kPIload=true;jget(LG+'/players.json?t='+Date.now(),60000).then(function(d){kPIload=false;if(d&&d.ok&&d.p){kPI=d.p;kDrawPl();sxRefresh('k');}else throw new Error('ko');}).catch(function(){kPIload=false;var pl=document.getElementById('kplist');if(pl&&!kPI)pl.innerHTML='<div class="status">Liste des joueurs indisponible pour le moment.</div>';});}
function kDrawPl(){var pl=document.getElementById('kplist');if(!pl)return;if(!kPI){pl.innerHTML='<div class="status ld">Chargement des joueurs '+ligNom()+'…</div>';return;}var q=nrmK(kPlQ.trim());
if(q.length>=2){var r=kPI.filter(function(p){return nrmK(p.n).indexOf(q)>=0;}).sort(function(a,b){return (nrmK(a.n).indexOf(q)-nrmK(b.n).indexOf(q))||(a.n<b.n?-1:1);});pl.innerHTML=r.length?'<div class="plcount">'+r.length+' joueur'+(r.length>1?'s':'')+(r.length>50?' (50 premiers)':'')+'</div><div class="card" style="padding:2px 12px">'+r.slice(0,50).map(kprow).join('')+'</div>':'<div class="status">Aucun joueur ne correspond.</div>';kWireRows(pl);return;}
if(kPlTeam){var t=K.eq[kPlTeam]||{nom:kPlTeam,logo:''},L=kPI.filter(function(p){return p.t===kPlTeam;}),h=xTete(t.nom,L.length+' joueurs',[],t.logo||vLo(kPlTeam),vCo(kPlTeam));
kGrp().forEach(function(gr){var M=L.filter(function(p){return String(p.pos||'').charAt(0)===gr[0];}).sort(function(a,b){return (a.no||99)-(b.no||99);});if(M.length)h+='<h2>'+gr[1]+' ('+M.length+')</h2><div class="card" style="padding:2px 12px">'+M.map(kprow).join('')+'</div>';});
pl.innerHTML=h;kWireRows(pl);return;}
var cnt={};kPI.forEach(function(p){cnt[p.t]=(cnt[p.t]||0)+1;});var ks=Object.keys(cnt).sort(function(a,b){return ((K.eq[a]||{}).nom||a)<((K.eq[b]||{}).nom||b)?-1:1;});
pl.innerHTML=withK(vTops)+'<div class="plcount" style="margin-top:14px">'+kPI.length+' joueurs dans les effectifs '+ligNom()+' &middot; choisis une équipe ou tape un nom</div><div class="grid">'+ks.map(function(k){var t=K.eq[k]||{nom:k,logo:''};return '<button class="tbtn" data-kpt="'+k+'"><img src="'+esc(t.logo)+'" alt=""><span class="n">'+esc(t.nom)+'</span><span class="r">'+cnt[k]+' joueurs</span></button>';}).join('')+'</div>';
var bs=pl.querySelectorAll('[data-kpt]');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){navTo('joueurs',{t:this.getAttribute('data-kpt')});};kWireRows(pl);}
function kWireRows(c){var rs=c.querySelectorAll('[data-kp]');for(var i=0;i<rs.length;i++)rs[i].onclick=function(){navTo('joueurs',{p:this.getAttribute('data-kp')});};}
function nrmK(s){return nrm(String(s||''));}
var KST={gp:'Matchs joués',g:'Buts',a:'Passes décisives',pts:'Points',pm:'+/-',pim:'Minutes de pénalité',pim_avg:'Pénalités par match (min)',toi_avg:'Temps de glace par match (min)',sft_avg:'Présences par match',fow:'Mises au jeu gagnées',sds:'Tirs au but décisifs',top_speed:'Vitesse max (km/h)',time_on_ice:'Temps de glace total (h)',distance_travelled:'Distance parcourue (km)',w:'Victoires',l:'Défaites',ga:'Buts encaissés',sv:'Arrêts',so:'Blanchissages',sop:'Tirs au but joués',gf:'Buts',pima:'Pénalités provoquées (min)',sv_pct:'% d&#39;arrêts',gaa:'Moyenne de buts encaissés',shots:'Tirs'};
function kfmt(v){if(v==null||v==='')return '–';var f=parseFloat(v);if(isNaN(f))return esc(v);return Math.round(f)===f?String(f):f.toFixed(f<1?3:1);}
function kSt(p,id){for(var i=0;i<(p.stats||[]).length;i++)if(p.stats[i].id===id)return p.stats[i].v;return null;}
function loadKPlayer(id,tries){var pd=document.getElementById('kpd');if(!pd)return;pd.setAttribute('data-id',id);var c=kPdC[id];if(c&&Date.now()-c.t<600000){pd.innerHTML=withK(function(){return vFiche(id,c.p,K,kRenderPlayer(c.p),0);});return;}pd.innerHTML='<div class="status ld">Chargement de la fiche...</div>';
jget(LG+'/player?id='+encodeURIComponent(id)+'&t='+Date.now(),60000).then(function(d){var t=document.getElementById('kpd');if(!t||t.getAttribute('data-id')!==String(id))return;if(!d||!d.ok||!d.p)throw new Error('ko');kPdC[id]={t:Date.now(),p:d.p};t.innerHTML=withK(function(){return vFiche(id,d.p,K,kRenderPlayer(d.p),0);});}).catch(function(){var t=document.getElementById('kpd');if(!t||t.getAttribute('data-id')!==String(id))return;if(!tries){setTimeout(function(){loadKPlayer(id,1);},4000);t.innerHTML='<div class="status">Serveur occupé, nouvel essai...</div>';return;}t.innerHTML='<div class="status">Fiche indisponible pour le moment.</div>';});}
function kRenderPlayer(p){var G=p.pos==='G',L=p.games||[];var bd=p.bd?new Date((+p.bd>1e12?+p.bd:+p.bd*1000)):null;
var h='';
var inf=[['Âge',p.age?esc(p.age)+' ans':'–'],['Date de naissance',bd&&!isNaN(bd)?('0'+bd.getUTCDate()).slice(-2)+'/'+('0'+(bd.getUTCMonth()+1)).slice(-2)+'/'+bd.getUTCFullYear():'–'],['Taille',p.cm?esc(p.cm)+' cm':'–'],['Poids',p.kg?esc(p.kg)+' kg':'–'],['Pays',(p.flag?'<img class="kflag" src="'+esc(p.flag)+'" alt=""> ':'')+esc(p.c||'–')],[G?'Attrape':'Tire',p.stick==='l'?'de la gauche':(p.stick==='r'?'de la droite':'–')],['Saisons en '+ligNom(),p.nk!=null?esc(p.nk):'–'],['Club actuel',esc(p.teamn||p.t)]].filter(function(x){return LG!=='magnus'||x[1]!=='–';});
var ksv=kSt(p,'sv_pct');if(ksv==null&&kSt(p,'sv')!=null&&kSt(p,'ga')!=null){var ka=+kSt(p,'sv'),kb=+kSt(p,'ga');if(ka+kb>0)ksv=ka/(ka+kb);}
var ksl=G?[['MJ',kfmt(kSt(p,'gp'))],['V',kfmt(kSt(p,'w'))],['% arr.',ksv!=null?svf(ksv):'–'],['Moy.',kfmt(kSt(p,'gaa'))],['BL',kfmt(kSt(p,'so'))]]:[['MJ',kfmt(kSt(p,'gp'))],['B',kfmt(kSt(p,'g'))],['A',kfmt(kSt(p,'a'))],['PTS',kfmt(kSt(p,'pts'))],['+/-',kSt(p,'pm')!=null?pmf(kSt(p,'pm')):'–']];
var kfact='';if(L.length){if(G){var kw=L.filter(function(x){return x.res==='V';}).length;kfact='Son équipe a gagné <b>'+kw+' de ses '+L.length+'</b> derniers matchs avec lui';}else{var kbg=L.reduce(function(m,x){return (+x.p||0)>(+m.p||0)?x:m;},L[0]);if(+kbg.p>0)kfact='Meilleur match récent : <b>'+kbg.p+' point'+(kbg.p>1?'s':'')+'</b> contre '+esc(kbg.o)+' le '+fdate(kbg.d);}}
h+=vcardHtml({lg:ligNom().toUpperCase(),no:p.no,ph:p.ph,name:p.n,team:p.teamn||p.t,logo:p.teamlogo,pos:KPOSL[p.pos],line:[p.age?esc(p.age)+' ans':'',p.cm?esc(p.cm)+' cm':'',(p.flag?'<img class="kflag" src="'+esc(p.flag)+'" alt=""> ':'')+esc(p.c||'')].filter(function(x){return x;}).join(' &middot; '),infos:inf,stats:null,season:(K&&K.saison)||'Cette saison',fact:kfact,cover:true});
var sv=kSt(p,'sv_pct');if(sv==null&&kSt(p,'sv')!=null&&kSt(p,'ga')!=null){var a=+kSt(p,'sv'),b=+kSt(p,'ga');if(a+b>0)sv=a/(a+b);}
var tl=G?[['Matchs',kSt(p,'gp')],['Victoires',kSt(p,'w')],['% arrêts',sv!=null?svf(sv):null],['Moyenne',kSt(p,'gaa')],['Blanchiss.',kSt(p,'so')]]:[['Matchs',kSt(p,'gp')],['Buts',kSt(p,'g')],['Passes',kSt(p,'a')],['Points',kSt(p,'pts')],['+/-',kSt(p,'pm')!=null?pmf(kSt(p,'pm')):null]];
h+='<h2>Cette saison</h2><div class="tiles">'+tl.map(function(x){return '<div class="tile"><div class="tv">'+(x[1]==null?'–':(typeof x[1]==='string'?x[1]:kfmt(x[1])))+'</div><div class="tl">'+x[0]+'</div></div>';}).join('')+'</div>'+(G?gaFi(p.t,p.id):'');
h+='<h2>'+(L.length?L.length+' derniers matchs':'Derniers matchs')+'</h2>';
if(!L.length)h+='<div class="status">Pas de match récent trouvé pour ce joueur.</div>';
else if(G){h+='<table class="gl10"><tr><th class="l">Date</th><th>Adv.</th><th>Rés.</th><th>Score</th><th>TdG</th></tr>'+L.map(function(x){return '<tr><td class="l">'+fdate(x.d)+'</td><td>'+(x.h?'':'@')+esc(x.o)+'</td><td'+(x.res==='V'?' class="hl"':'')+'>'+x.res+(x.fin?' <span class="tm">'+(x.fin==='SO'?'TB':'prol.')+'</span>':'')+'</td><td>'+esc(x.sc)+'</td><td>'+esc(x.toi||'–')+'</td></tr>';}).join('')+'</table>';}
else{var tg=0,ta=0,ts=0;L.forEach(function(x){tg+=x.g;ta+=x.a;ts+=(+x.s||0);});h+='<div class="sumline">Sur ces '+L.length+' matchs : <b>'+tg+' but'+(tg>1?'s':'')+'</b>, '+ta+' passe'+(ta>1?'s':'')+', <b>'+(tg+ta)+' point'+(tg+ta>1?'s':'')+'</b></div><table class="gl10"><tr><th class="l">Date</th><th>Adv.</th><th>Rés.</th><th>B</th><th>A</th><th>Pts</th><th>Tirs</th>'+(LG==='magnus'?'':'<th>TdG</th>')+'</tr>'+L.map(function(x){return '<tr><td class="l">'+fdate(x.d)+'</td><td>'+(x.h?'':'@')+esc(x.o)+'</td><td>'+x.res+'</td><td'+(x.g>0?' class="hl"':'')+'>'+x.g+'</td><td'+(x.a>0?' class="hl"':'')+'>'+x.a+'</td><td'+(x.p>0?' class="hl"':'')+'>'+x.p+'</td><td>'+(x.s!=null?kfmt(x.s):'–')+'</td>'+(LG==='magnus'?'':'<td>'+esc(x.toi||'–')+'</td>')+'</tr>';}).join('')+'<tr class="tot"><td class="l">Total</td><td></td><td></td><td>'+tg+'</td><td>'+ta+'</td><td>'+(tg+ta)+'</td><td>'+(ts||'–')+'</td>'+(LG==='magnus'?'':'<td></td>')+'</tr></table>';}
if(L.length)h+='<div class="small">@ = à l&#39;extérieur &middot; Rés. = résultat de son équipe &middot; '+(LG==='magnus'&&!G?'Tirs = tirs cadrés':'TdG = temps de glace')+' &middot; seulement les matchs qu&#39;il a joués parmi les 10 derniers de son équipe.</div>';
if((p.stats||[]).length)h+='<h2>Toutes ses stats de la saison</h2><table class="gl10">'+p.stats.map(function(s){return '<tr><td class="l w">'+(KST[s.id]||esc(s.t||s.id))+'</td><td class="hl">'+kfmt(s.v)+'</td></tr>';}).join('')+'</table>';
if((p.clubs||[]).length)h+='<h2>Clubs en KHL</h2><div class="card" style="padding:2px 12px">'+p.clubs.map(function(c){return '<div class="prow" style="cursor:default"><img src="'+esc(c.img)+'" alt="" style="border-radius:8px;background:#fff"><div class="nm">'+esc(c.n)+' <span class="tm">'+esc(c.ville)+'</span><div class="tm" style="white-space:normal">'+esc(String(c.s||'').split(',').join(', '))+'</div></div></div>';}).join('')+'</div>';
return h;}
function loadKdiag(force){if(kdLoading)return;kdLoading=true;drawKdiag();jget('khl/diag.json?t='+Date.now()+(force?'&force=1':''),110000).then(function(d){kdLoading=false;KD=d;drawKdiag();}).catch(function(){kdLoading=false;KD={err:1};drawKdiag();});}
function drawKdiag(){var c=document.getElementById('kc');if(!c)return;
var h='<div class="card"><div class="pzt" style="font-family:Oswald,sans-serif;font-size:21px;font-weight:700">Test de connexion KHL</div><div class="small" style="margin-top:2px">Vérifie que ton serveur reçoit bien les données de l&#39;application mobile de la KHL, et prépare un rapport à envoyer à Claude en cas de problème.</div>';
if(kdLoading){c.innerHTML=h+'<div class="status ld" style="margin-top:12px">Test en cours... (jusqu&#39;à 1 minute)</div></div>';return;}
if(!KD){c.innerHTML=h+'<button class="kbtn" id="krun">Lancer le test</button></div>';document.getElementById('krun').onclick=function(){loadKdiag(false);};return;}
if(KD.err||!KD.rep){c.innerHTML=h+'<div class="pzmsg" style="margin-top:12px">Ton serveur n&#39;a pas répondu au test. Réessaie dans un instant.</div><button class="kbtn" id="krun">Relancer</button></div>';document.getElementById('krun').onclick=function(){loadKdiag(true);};return;}
var R=KD.rep,allok=R.ok===R.total&&R.total>0;
h+=(allok?'<div class="pzok" style="margin-top:12px">&#9989; <b>Connexion KHL réussie</b> : '+R.ok+'/'+R.total+' étapes OK.</div>':'<div class="pzmsg" style="margin-top:12px">&#9888;&#65039; '+R.ok+'/'+R.total+' étapes OK. Envoie le rapport à Claude.</div>')+'<button class="kbtn" id="kcopy">&#128203; Copier le rapport pour Claude</button><button class="kbtn alt" id="kre">&#8635; Relancer le test</button><textarea id="khltxt" readonly></textarea></div>';
h+='<div class="card" style="padding:4px 14px">'+R.etapes.map(function(x){return '<div class="kstep"><div>'+(x.ok?'&#9989;':'&#10060;')+' '+esc(x.nom)+(x.n!=null?' <span>('+esc(x.n)+')</span>':'')+(x.erreur?'<div class="small" style="margin-top:2px">'+esc(x.erreur)+'</div>':'')+'</div><span>'+(x.http!=null?'HTTP '+x.http+' &middot; ':'')+(x.ms!=null?x.ms+' ms':'')+'</span></div>';}).join('')+'</div>';
c.innerHTML=h;document.getElementById('kre').onclick=function(){loadKdiag(true);};
document.getElementById('kcopy').onclick=function(){var b=this,t=KD.text||'',ta=document.getElementById('khltxt');function ok(){b.innerHTML='&#9989; Copié ! Colle-le dans la conversation avec Claude';}function manual(){ta.style.display='block';ta.value=t;try{ta.focus();ta.select();if(document.execCommand('copy')){ok();return;}}catch(e){}b.textContent='Copie le texte ci-dessous (appui long, Tout sélectionner, Copier)';}try{if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,manual);return;}}catch(e){}manual();};}
function vcardHtml(o){var st=(o.stats||[]).map(function(x){return '<div><b>'+x[1]+'</b><span>'+x[0]+'</span></div>';}).join('');
return '<div class="vcard"><div class="vc-inner">'
+'<div class="vc-face vc-front"><div class="vc-frame"><div class="vc-top"><span class="vc-lg">'+o.lg+'</span><span class="vc-no">'+(o.no!=null?'#'+esc(o.no):'')+'</span></div>'
+'<div class="vc-photo'+(o.cover?' cover':'')+'"><img src="'+esc(vig(o.ph))+'" alt=""><span class="vc-shine"></span></div>'
+'<div class="vc-ribbon">'+esc(o.name)+'</div><div class="vc-team">'+(o.logo?'<img src="'+esc(o.logo)+'" alt="">':'')+'<span>'+esc(o.team)+'</span><em>'+esc(o.pos)+'</em></div>'
+(o.line?'<div class="vc-line">'+o.line+'</div>':'')+'</div></div>'
+'<div class="vc-face vc-back"><div class="vc-frame"><div class="vc-btitle"><span>'+esc(o.name)+'</span><em>'+o.lg+(o.no!=null?' &middot; #'+esc(o.no):'')+'</em></div>'
+'<div class="vc-binfo">'+(o.infos||[]).map(function(x){return '<div><span>'+x[0]+'</span><b>'+x[1]+'</b></div>';}).join('')+'</div>'
+(st?'<div class="vc-bstat"><div class="vc-bst">'+esc(o.season||'Cette saison')+'</div><div class="vc-bgrid">'+st+'</div></div>':'')
+(o.fact?'<div class="vc-fact">&#9733; '+o.fact+'</div>':'')+'</div></div></div></div>';}
var ME=null,meLoaded=false,meLoading=false,pzView='parier',PZ=null,pzMsg='',pzMsgOk=false,authMode='login',pzKey=null,pzOpen={},pzBusy=false;
function api(path,body){return new Promise(function(ok,ko){var ctl=null;try{ctl=new AbortController();}catch(e){}var to=setTimeout(function(){try{if(ctl)ctl.abort();}catch(e){}ko(new Error('timeout'));},45000);var o={credentials:'same-origin',headers:{}};if(ctl)o.signal=ctl.signal;if(body!==undefined){o.method='POST';o.headers['Content-Type']='application/json';o.body=JSON.stringify(body);}fetch(path,o).then(function(r){clearTimeout(to);return r.json();}).then(ok,ko).catch(function(e){clearTimeout(to);ko(e);});});}
function accBtn(){var b=document.getElementById('accb');if(b){b.className='accb'+(ME?' on':'');b.title=ME?ME.name:'Connexion';}}
function loadMe(){if(meLoading)return;meLoading=true;api('api/me').then(function(d){meLoading=false;meLoaded=true;if(d&&d.ok){ME=d.user||null;}else{ME=null;pzMsg=(d&&d.err)||'Serveur indisponible.';}accBtn();if(vue==='paris')drawParis();}).catch(function(){meLoading=false;meLoaded=true;ME=null;pzMsg='Serveur injoignable pour le moment.';if(vue==='paris')drawParis();});}
function rParis(){return '<h1>Pronos entre amis</h1><div id="pz"></div>';}
function wireParis(){drawParis();if(!meLoaded)loadMe();}
function say2(m,ok){pzMsg=m||'';pzMsgOk=!!ok;var z=document.getElementById('pzm');if(!z)return;z.innerHTML=pzMsg?'<div class="'+(pzMsgOk?'pzok':'pzmsg')+'">'+esc(pzMsg)+'</div>':'';if(pzMsg){var mm=pzMsg;setTimeout(function(){if(pzMsg===mm)say2('');},6000);}}
function rankTxt(r){return r?(r+(r===1?'er':'e')):'';}
function drawParis(){var c=document.getElementById('pz');if(!c)return;
if(!meLoaded){c.innerHTML='<div class="status">Chargement...</div>';return;}
if(!ME){c.innerHTML=authHtml();wireAuth();return;}
var tabs=[['parier','Parier'],['mes','Mes paris'],['board','Classement']];if(ME.admin)tabs.push(['admin','Admin']);
c.innerHTML='<div class="accbar"><div class="accn">&#128100; '+esc(ME.name)+'<span>'+ME.pts+' pts'+(ME.rank?' &middot; '+rankTxt(ME.rank)+' sur '+ME.nb:'')+'</span></div><div class="acca"><button class="lnk" id="pwb">Mot de passe</button><button class="lnk" id="lob">Déconnexion</button></div></div><div class="seg">'+tabs.map(function(t){return '<button data-pv="'+t[0]+'"'+(pzView===t[0]?' class="on"':'')+'>'+t[1]+'</button>';}).join('')+'</div><div id="pzm"></div><div id="pzc"></div>';
var sb=c.querySelectorAll('[data-pv]');for(var i=0;i<sb.length;i++)sb[i].onclick=function(){pzView=this.getAttribute('data-pv');drawParis();};
document.getElementById('lob').onclick=function(){api('api/logout',{}).then(function(){ME=null;PZ=null;pzView='parier';authMode='login';pzMsg='';accBtn();drawParis();}).catch(function(){say2('Déconnexion impossible pour le moment.');});};
document.getElementById('pwb').onclick=function(){pzView='pw';drawParis();};
say2(pzMsg,pzMsgOk);
if(pzView==='parier')loadParier();else if(pzView==='mes')loadMes();else if(pzView==='board')loadBoard();else if(pzView==='admin'&&ME.admin)loadAdmin();else if(pzView==='pw')pwForm();else{pzView='parier';loadParier();}}
function authHtml(){var su=authMode==='signup';return '<div class="card"><div class="pzt">&#127919; Le jeu des pronos</div><div class="small" style="margin:0 0 12px">Parie <b>sans argent</b> avec tes amis sur les matchs <b>NHL</b> : choisis jusqu&#39;à <b>3 buteurs</b> par soirée et le <b>vainqueur</b> des matchs. Plus ton pari est improbable, plus il rapporte de points. Un classement compare tout le monde.</div><div class="seg"><button data-am="login"'+(su?'':' class="on"')+'>Se connecter</button><button data-am="signup"'+(su?' class="on"':'')+'>Créer un compte</button></div><form class="authf" id="authf" autocomplete="on"><input id="au" name="username" placeholder="Pseudo" autocomplete="username" maxlength="20" autocapitalize="off" spellcheck="false"><input id="ap" name="password" type="password" placeholder="Mot de passe'+(su?' (8 caractères minimum)':'')+'" autocomplete="'+(su?'new-password':'current-password')+'" maxlength="72">'+(su?'<input id="ap2" type="password" placeholder="Confirme le mot de passe" autocomplete="new-password" maxlength="72">':'')+'<button class="ask" type="submit">'+(su?'Créer mon compte':'Se connecter')+'</button><div class="aerr" id="aerr">'+esc(pzMsg)+'</div></form><div class="small" style="margin-top:10px">'+(su?'Pas d&#39;e-mail demandé. ':'')+'Ton pseudo et ton activité sur le jeu (connexions, type d&#39;appareil, paris) sont visibles par l&#39;administrateur du site. Mot de passe oublié ? Demande-lui de t&#39;en créer un nouveau.</div></div>';}
function wireAuth(){var bs=document.querySelectorAll('[data-am]');for(var i=0;i<bs.length;i++)bs[i].onclick=function(){authMode=this.getAttribute('data-am');pzMsg='';drawParis();};
document.getElementById('authf').onsubmit=function(e){e.preventDefault();if(pzBusy)return;var u=document.getElementById('au').value.trim(),p=document.getElementById('ap').value,er=document.getElementById('aerr'),su=authMode==='signup';
if(su){var p2=document.getElementById('ap2').value;if(p!==p2){er.textContent='Les deux mots de passe ne sont pas identiques.';return;}if(p.length<8){er.textContent='Mot de passe : au moins 8 caractères.';return;}}
if(!u||!p){er.textContent='Remplis le pseudo et le mot de passe.';return;}
pzBusy=true;er.textContent=su?'Création du compte...':'Connexion...';
api(su?'api/signup':'api/login',{u:u,p:p}).then(function(d){pzBusy=false;if(d&&d.ok){ME=d.user;pzMsg='';PZ=null;pzView='parier';authMode='login';accBtn();drawParis();if(su)say2('Compte créé, bienvenue '+ME.name+' !',true);}else{er.textContent=(d&&d.err)||'Erreur.';}}).catch(function(){pzBusy=false;er.textContent='Serveur injoignable, réessaie dans un instant.';});};}
function stBadge(m){if(!m||m.st==='attente')return '';if(m.st==='gagne')return '<span class="stb ok">+'+m.pts+' pts</span>';if(m.st==='rembourse')return '<span class="stb rb">Remboursé</span>';return '<span class="stb ko">Perdu</span>';}
function findPl(D,gid,pid){for(var i=0;i<D.games.length;i++){if(D.games[i].id===gid){var L=D.games[i].pl||[];for(var j=0;j<L.length;j++)if(L[j].id===pid)return L[j];}}return null;}
function loadParier(night){var c=document.getElementById('pzc');if(!c)return;if(PZ&&PZ.data&&(!night||PZ.data.night===night))drawParier();else c.innerHTML='<div class="status">Chargement des cotes...<br><span>(quelques secondes la première fois)</span></div>';
api('api/paris'+(night?'?night='+encodeURIComponent(night):(PZ&&PZ.data?'?night='+encodeURIComponent(PZ.data.night):''))).then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'Erreur');PZ=d;if(d.user)ME=d.user;if(vue==='paris'&&pzView==='parier')drawParier();}).catch(function(e){var c2=document.getElementById('pzc');if(c2&&!PZ)c2.innerHTML='<div class="status">'+esc(e.message==='timeout'?'Le serveur met trop de temps à répondre.':e.message)+'</div>';else say2(e.message);});}
function pzGame(g,mine,tr){var lock=!g.open,tw=(tr['vainqueur|'+g.id+'|'+g.ext]||0)+(tr['vainqueur|'+g.id+'|'+g.dom]||0);
var h='<div class="card pzg">'+(g.gtl?'<div class="gtrow">'+gtTag(g)+'</div>':'')+'<div class="pzh"><b>'+esc(g.ext)+' @ '+esc(g.dom)+'</b><span>'+(g.jour?esc(g.jour)+' &middot; ':'')+esc(g.heure)+(lock?' &middot; &#128274; paris fermés':'')+'</span></div><div class="pzl">Vainqueur du match</div><div class="wins">';
g.win.forEach(function(w){var k='vainqueur|'+g.id+'|'+w.sel,m=mine[k],n=tr[k]||0,te=S.eq[w.sel];h+='<button class="wbtn'+(m?' on':'')+'" data-pk="vainqueur" data-g="'+g.id+'" data-s="'+esc(w.sel)+'"'+(lock?' disabled':'')+'><span class="wt">'+(te&&te.logo?'<img src="'+esc(te.logo)+'" alt="">':'')+esc(te?te.nom:w.sel)+'</span><span class="cote">&times;'+Number(w.c).toFixed(2)+'</span><span class="wp">'+w.p+'% selon l&#39;IA'+(tw?'<br>'+Math.round(100*n/tw)+'% des parieurs':'')+'</span>'+(m?stBadge(m):'')+'</button>';});
h+='</div>';var myb=(g.pl||[]).filter(function(p){return mine['buteur|'+g.id+'|'+p.id];}).length,op=!!pzOpen[g.id];
h+='<button class="pbtn" data-po="'+g.id+'"><b>'+(op?'&#9662;':'&#9656;')+' Buteurs'+(myb?' ('+myb+' choisi'+(myb>1?'s':'')+')':'')+'</b><span>une cote par joueur</span></button>';
if(op){h+='<table class="gl10 ptab"><tr><th class="l">Joueur</th><th>But<sup class="m">*</sup></th><th>Cote</th><th></th></tr>';(g.pl||[]).forEach(function(p){var k='buteur|'+g.id+'|'+p.id,m=mine[k],n=tr[k]||0;h+='<tr><td class="l w">'+esc(p.n)+' <span class="tm">'+esc(p.t)+(n?' &middot; &#128293; '+n:'')+'</span></td><td>'+p.b+'%</td><td class="hl">&times;'+Number(p.c).toFixed(2)+'</td><td>'+(m&&m.st!=='attente'?stBadge(m):'<button class="addb'+(m?' on':'')+'" data-pk="buteur" data-g="'+g.id+'" data-s="'+esc(p.id)+'"'+(lock?' disabled':'')+' aria-label="'+(m?'Retirer':'Choisir')+' '+esc(p.n)+'">'+(m?'&#10003;':'+')+'</button>')+'</td></tr>';});h+='</table>';}
return h+'</div>';}
function drawParier(){var c=document.getElementById('pzc');if(!c||!PZ)return;var D=PZ.data;if(!D||!PZ.nights||!PZ.nights.length){c.innerHTML='<div class="status">Aucun match ouvert aux paris pour le moment.</div>';return;}
var mine={},tr={};(D.mine||[]).forEach(function(m){mine[m.k+'|'+m.g+'|'+m.s]=m;});(D.trend||[]).forEach(function(t){tr[t.k+'|'+t.g+'|'+t.s]=t.n;});
var h='<div class="daychips">'+PZ.nights.map(function(n){return '<button class="dchip'+(n.night===D.night?' on':'')+'" data-nt="'+n.night+'">'+(n.night===S.night?'Ce soir':dlabel(n.night))+'<span>'+n.n+' match'+(n.n>1?'s':'')+'</span></button>';}).join('')+'</div>';
var bs=(D.mine||[]).filter(function(m){return m.k==='buteur';}),gain=0;bs.forEach(function(m){gain+=Math.round(10*m.c);});
h+='<div class="card coupon"><div class="pbt">Ton coupon buteurs : '+bs.length+'/3</div>';
if(!bs.length)h+='<div class="small" style="margin-top:0">Ouvre « Buteurs » sous un match et touche + pour choisir jusqu&#39;à 3 joueurs qui vont marquer.</div>';
else{h+=bs.map(function(m){var p=findPl(D,m.g,m.s);return '<div class="cprow"><span>'+esc(p?p.n:'Joueur')+' <span class="tm">'+(p?p.t:'')+'</span></span><span class="cpr"><span class="cote">&times;'+Number(m.c).toFixed(2)+'</span>'+stBadge(m)+'</span></div>';}).join('');h+='<div class="small">Gain possible : <b>'+gain+' pts</b>'+(bs.length===3?', et <b>'+(gain*2)+' pts</b> si les 3 marquent (carton plein).':'.')+'</div>';}
h+='</div>';
var top=(D.trend||[]).filter(function(t){return t.k==='buteur';}).sort(function(a,b){return b.n-a.n;}).slice(0,4);
h+='<div class="plcount">'+D.bettors+' parieur'+(D.bettors>1?'s':'')+' sur cette soirée'+(top.length?' &middot; les plus joués : '+top.map(function(t){var p=findPl(D,t.g,t.s);return esc(p?p.n:'?')+' ('+esc(t.n)+')';}).join(', '):'')+'</div>';
if(!D.games.length)h+='<div class="status">Aucun match ce soir-là.</div>';D.games.forEach(function(g){h+=pzGame(g,mine,tr);});
h+='<div class="small" style="margin-top:12px">Règles : points gagnés = 10 &times; la cote. Les paris ferment au début de chaque match. Joueur absent du match = pari remboursé. Les tirs au but ne comptent pas comme des buts. Aucun argent en jeu.</div>';
c.innerHTML=h;}
function pzClick(e){var el=e.target;while(el&&el.id!=='pzc'&&!(el.getAttribute&&(el.getAttribute('data-nt')||el.getAttribute('data-pk')||el.getAttribute('data-po'))))el=el.parentNode;if(!el||el.id==='pzc')return;
if(el.getAttribute('data-nt')){loadParier(el.getAttribute('data-nt'));return;}
if(el.getAttribute('data-po')){var gi=el.getAttribute('data-po');if(pzOpen[gi])delete pzOpen[gi];else pzOpen[gi]=1;drawParier();return;}
if(el.disabled||pzBusy)return;var add=!el.classList.contains('on');pzBusy=true;el.style.opacity='.5';
api('api/pick',{k:el.getAttribute('data-pk'),g:+el.getAttribute('data-g'),s:el.getAttribute('data-s'),add:add}).then(function(d){pzBusy=false;if(d&&d.ok){PZ.data=d.data;if(d.user)ME=d.user;drawParier();}else{el.style.opacity='';say2((d&&d.err)||'Erreur.');}}).catch(function(){pzBusy=false;el.style.opacity='';say2('Serveur injoignable, pari non enregistré.');});}
function ago(ts){if(!ts)return 'jamais';var s=Math.floor(Date.now()/1000)-ts;if(s<90)return 'à l&#39;instant';if(s<3600)return 'il y a '+Math.round(s/60)+' min';if(s<86400)return 'il y a '+Math.round(s/3600)+' h';return 'il y a '+Math.round(s/86400)+' j';}
function dts(ts){if(!ts)return '–';var d=new Date(ts*1000);return ('0'+d.getDate()).slice(-2)+'/'+('0'+(d.getMonth()+1)).slice(-2)+'/'+d.getFullYear();}
function loadMes(){var c=document.getElementById('pzc');c.innerHTML='<div class="status">Chargement...</div>';api('api/mes').then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'Erreur');if(d.user)ME=d.user;var c2=document.getElementById('pzc');if(!c2||pzView!=='mes')return;if(!d.nights.length){c2.innerHTML='<div class="status">Tu n&#39;as encore rien parié. Va dans « Parier » !</div>';return;}
var w=0,t=0;d.nights.forEach(function(n){n.picks.forEach(function(p){if(p.k!=='bonus'&&(p.st==='gagne'||p.st==='perdu')){t++;if(p.st==='gagne')w++;}});});
var h='<div class="plcount">'+ME.pts+' points au total &middot; '+w+' pari'+(w>1?'s':'')+' gagné'+(w>1?'s':'')+' sur '+t+' terminé'+(t>1?'s':'')+'</div>';
d.nights.forEach(function(n){h+='<div class="card"><div class="pzh"><b>'+(n.night===S.night?'Ce soir':dlabel(n.night))+'</b><span>'+n.pts+' pts</span></div>';n.picks.forEach(function(p){var ic=p.k==='buteur'?'&#127954;':(p.k==='vainqueur'?'&#127942;':'&#11088;');var what=p.k==='buteur'?esc(p.l)+' marque <span class="tm">('+esc(p.t)+' contre '+p.o+')</span>':(p.k==='vainqueur'?esc(p.l)+' gagne <span class="tm">(contre '+p.o+')</span>':esc(p.l));h+='<div class="cprow"><span>'+ic+' '+what+'</span><span class="cpr">'+(p.k!=='bonus'?'<span class="cote">&times;'+Number(p.c).toFixed(2)+'</span>':'')+(p.st==='attente'?'<span class="stb rb">En attente</span>':stBadge(p))+'</span></div>';});h+='</div>';});
c2.innerHTML=h;}).catch(function(e){var c3=document.getElementById('pzc');if(c3)c3.innerHTML='<div class="status">'+esc(e.message)+'</div>';});}
function loadBoard(){var c=document.getElementById('pzc');c.innerHTML='<div class="status">Chargement...</div>';api('api/board').then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'Erreur');var c2=document.getElementById('pzc');if(!c2||pzView!=='board')return;
var h='<table class="gl10"><tr><th>#</th><th class="l">Joueur</th><th>Points</th><th>Réussis</th><th>En cours</th></tr>';d.rows.forEach(function(r){h+='<tr'+(r.me?' class="tot"':'')+'><td>'+r.rank+'</td><td class="l w">'+esc(r.n)+(r.me?' (toi)':'')+'</td><td class="hl">'+r.pts+'</td><td>'+r.w+'/'+esc(r.t)+'</td><td>'+r.att+'</td></tr>';});
c2.innerHTML=h+'</table><div class="small">Réussis = paris gagnés sur les paris terminés. Le classement se met à jour quand les matchs sont finis.</div>';}).catch(function(e){var c3=document.getElementById('pzc');if(c3)c3.innerHTML='<div class="status">'+esc(e.message)+'</div>';});}
function loadAdmin(){var c=document.getElementById('pzc');c.innerHTML='<div class="status">Chargement...</div>';api('api/admin').then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'Accès réservé à l&#39;administrateur.');var c2=document.getElementById('pzc');if(!c2||pzView!=='admin')return;
var h=d.storage.persistent?'<div class="pzok">&#9989; Base de données '+(d.storage.kind==='postgres'?'PostgreSQL':'fichier')+' : les comptes et les paris sont conservés.</div>':'<div class="pzmsg">&#9888;&#65039; <b>Stockage temporaire</b> : les comptes et les paris sont effacés à chaque redémarrage du serveur (Render l&#39;endort après 15 min sans visite). Ajoute une base de données (DATABASE_URL) avant d&#39;inviter tes amis.</div>';
h+='<a class="ml-dm" style="display:flex" href="/demande">&#128172; Demandes reçues</a>';if(d.robot)h+='<div class="'+(d.robot.ok?'pzok':'pzmsg')+'">&#129302; '+esc(d.robot.txt)+' <a href="robot" style="color:inherit;font-weight:700">Voir</a></div>';h+='<div class="tiles" style="grid-template-columns:repeat(3,1fr);margin-bottom:12px"><div class="tile"><div class="tv">'+d.users.length+'</div><div class="tl">Comptes</div></div><div class="tile"><div class="tv">'+d.online+'</div><div class="tl">En ligne</div></div><div class="tile"><div class="tv">'+d.visits.today+'</div><div class="tl">Pages vues auj.</div></div></div><div class="plcount">'+d.visits.week+' pages vues sur les 7 derniers jours (tous visiteurs, connectés ou non)</div>';
d.users.forEach(function(u){h+='<div class="card urow"><div class="pzh"><b>'+(u.on?'<span class="dot ok"></span>':'')+esc(u.n)+(u.me?' (toi)':'')+'</b><span>'+u.pts+' pts &middot; '+u.np+' pari'+(u.np>1?'s':'')+'</span></div><div class="infos" style="margin-top:6px;padding-top:8px"><div><div class="k">Inscrit le</div><div class="v">'+dts(u.cr)+'</div></div><div><div class="k">Dernière connexion</div><div class="v">'+ago(u.ll)+'</div></div><div><div class="k">Vu pour la dernière fois</div><div class="v">'+(u.on?'en ligne':ago(u.ls))+'</div></div><div><div class="k">Connexions</div><div class="v">'+u.lg+'</div></div><div><div class="k">Appareil</div><div class="v">'+esc(u.dev||'–')+'</div></div></div>'+(u.me?'':'<div class="acts"><button class="lnk" data-rs="'+u.id+'" data-nm="'+esc(u.n)+'">Nouveau mot de passe</button><button class="lnk danger" data-dl="'+u.id+'" data-nm="'+esc(u.n)+'">Supprimer le compte</button></div>')+'</div>';});
c2.innerHTML=h;var r=c2.querySelectorAll('[data-rs]');for(var i=0;i<r.length;i++)r[i].onclick=function(){var nm=this.getAttribute('data-nm');if(!confirm('Créer un nouveau mot de passe pour '+nm+' ? L&#39;ancien ne marchera plus.'.replace('&#39;',String.fromCharCode(39))))return;api('api/admin/reset',{id:+this.getAttribute('data-rs')}).then(function(x){if(x&&x.ok)say2('Nouveau mot de passe de '+x.name+' : '+x.tmp+' (donne-le-lui, il pourra le changer ensuite)',true);else say2((x&&x.err)||'Erreur.');});};
var dl=c2.querySelectorAll('[data-dl]');for(var j=0;j<dl.length;j++)dl[j].onclick=function(){var nm=this.getAttribute('data-nm');if(!confirm('Supprimer définitivement le compte '+nm+' et tous ses paris ?'))return;api('api/admin/delete',{id:+this.getAttribute('data-dl')}).then(function(x){if(x&&x.ok){say2('Compte '+nm+' supprimé.',true);loadAdmin();}else say2((x&&x.err)||'Erreur.');});};
}).catch(function(e){var c3=document.getElementById('pzc');if(c3)c3.innerHTML='<div class="status">'+e.message+'</div>';});}
function pwForm(){var c=document.getElementById('pzc');c.innerHTML='<div class="card"><div class="pbt" style="margin-top:0">Changer de mot de passe</div><form class="authf" id="pwf"><input id="po" type="password" placeholder="Mot de passe actuel" autocomplete="current-password" maxlength="72"><input id="pn" type="password" placeholder="Nouveau mot de passe (8 caractères min.)" autocomplete="new-password" maxlength="72"><input id="pn2" type="password" placeholder="Confirme le nouveau" autocomplete="new-password" maxlength="72"><button class="ask" type="submit">Enregistrer</button><div class="aerr" id="perr"></div></form></div>';
document.getElementById('pwf').onsubmit=function(e){e.preventDefault();var o=document.getElementById('po').value,n=document.getElementById('pn').value,n2=document.getElementById('pn2').value,er=document.getElementById('perr');if(n!==n2){er.textContent='Les deux nouveaux mots de passe ne sont pas identiques.';return;}if(n.length<8){er.textContent='Au moins 8 caractères.';return;}er.textContent='Enregistrement...';api('api/password',{old:o,new:n}).then(function(d){if(d&&d.ok){pzView='parier';drawParis();say2('Mot de passe changé.',true);}else er.textContent=(d&&d.err)||'Erreur.';}).catch(function(){er.textContent='Serveur injoignable.';});};}
document.getElementById('content').addEventListener('click',function(e){var z=document.getElementById('pzc');if(z&&z.contains(e.target))pzClick(e);});
loadMe();setInterval(function(){if(ME&&!document.hidden)api('api/me').then(function(d){if(d&&d.ok&&d.user){ME=d.user;}}).catch(function(){});},180000);
/* ---------- recherche avec suggestions (NHL : 'n', KHL/Liiga : 'k') ---------- */
var SXI={n:-1,k:-1};
function sxSrc(w){if(w==='n')return {eq:S.eq||{},pl:PIDX,load:function(){if(!PIDX&&!pidxLoading)loadPidx();},an:S.an||[],but:S.but||[],lg:'nhl',nom:'NHL'};
var nb=LG==='nba';return {eq:(K&&K.eq)||{},pl:kPI,load:function(){if(!kPI&&!kPIload)loadKPI();},an:(K&&K.an)||[],but:(K&&(nb?K.poi:K.but))||[],lg:LG,nom:ligNom(),mt:nb?'Meilleurs marqueurs':'',mu:nb?'points par match':''};}
function sxTok(q){return nrm(q).replace(/[^a-z0-9 -]/g,' ').split(' ').filter(function(x){return x;});}
function sxScore(toks,txt){var t=' '+nrm(txt).replace(/[^a-z0-9]+/g,' ').trim()+' ',sc=0;
for(var i=0;i<toks.length;i++){var k=toks[i],j=t.indexOf(' '+k);if(j===0)sc+=0;else if(j>0)sc+=1;else if(t.indexOf(k)>=0)sc+=3;else return -1;}return sc;}
function sxFind(w,q){var src=sxSrc(w),toks=sxTok(q),T=[],P=[];if(!toks.length)return null;
Object.keys(src.eq).forEach(function(c){var t=src.eq[c],s=sxScore(toks,(t.nom||'')+' '+c+' '+(t.ville||''));if(s>=0)T.push({s:s,c:c,t:t});});
T.sort(function(a,b){return a.s-b.s||((a.t.nom||'')<(b.t.nom||'')?-1:1);});
(src.pl||[]).forEach(function(p){var s=sxScore(toks,p.n||'');if(s>=0)P.push({s:s,p:p});});
P.sort(function(a,b){return a.s-b.s||((a.p.n||'')<(b.p.n||'')?-1:1);});
return {T:T,P:P,src:src};}
function sxHl(name,q){name=String(name||'');var t=sxTok(q)[0];if(!t)return esc(name);var n=nrm(name);if(n.length!==name.length)return esc(name);var i=n.indexOf(t);if(i<0)return esc(name);
return esc(name.slice(0,i))+'<b>'+esc(name.slice(i,i+t.length))+'</b>'+esc(name.slice(i+t.length));}
function eqPt(t){return t.pts!=null?t.pts+' pts':'';}
function sxPos(p){var x=p.p||p.pos||'';return {C:'centre',L:'ailier gauche',R:'ailier droit',D:'défenseur',G:'gardien',F:'attaquant'}[x]||'';}
function sxItemT(c,t,q){return '<button class="sx-i" data-sx="t" data-v="'+esc(c)+'"><span class="sx-lg"><img src="'+esc(t.logo||'')+'" alt=""></span><span class="sx-tx"><span class="sx-n">'+(q?sxHl(t.nom||c,q):esc(t.nom||c))+'</span><span class="sx-m">'+esc(c)+(eqPt(t)?' &middot; '+eqPt(t):'')+(t.gp?' &middot; '+t.gp+' matchs':'')+'</span></span><span class="sx-go">&#8250;</span></button>';}
function sxItemP(p,q,pre){var no=(p.no!=null&&p.no!=='')?'n&deg; '+esc(p.no):'';var m=[pre||'',esc(p.t||''),sxPos(p),no].filter(function(x){return x;}).join(' &middot; ');
return '<button class="sx-i" data-sx="p" data-v="'+esc(String(p.id))+'"><span class="sx-ph">'+(p.ph?'<img src="'+esc(vig(p.ph))+'" alt="" loading="lazy">':'<i>'+esc(String(p.n||'?').charAt(0))+'</i>')+'</span><span class="sx-tx"><span class="sx-n">'+(q?sxHl(p.n,q):esc(p.n))+'</span><span class="sx-m">'+m+'</span></span><span class="sx-go">&#8250;</span></button>';}
function sxRec(lg){try{var L=JSON.parse(localStorage.getItem('sxr_'+lg)||'[]');return Array.isArray(L)?L:[];}catch(e){return [];}}
function sxRecAdd(lg,it){try{var L=sxRec(lg).filter(function(x){return !(x.k===it.k&&String(x.v)===String(it.v));});L.unshift(it);localStorage.setItem('sxr_'+lg,JSON.stringify(L.slice(0,6)));}catch(e){}}
function sxEmpty(w){var src=sxSrc(w),h='';src.load();
var R=sxRec(src.lg);
if(R.length){h+='<div class="sx-h">Récemment consultés<button class="sx-clr" data-sx="clr" data-v="">effacer</button></div>';
R.forEach(function(r){h+='<button class="sx-i" data-sx="'+(r.k==='t'?'t':'p')+'" data-v="'+esc(r.v)+'"><span class="'+(r.k==='t'?'sx-lg':'sx-ph')+'">'+(r.i?'<img src="'+esc(vig(r.i))+'" alt="">':'<i>'+esc(String(r.n||'?').charAt(0))+'</i>')+'</span><span class="sx-tx"><span class="sx-n">'+esc(r.n)+'</span><span class="sx-m">'+esc(r.m||'')+'</span></span><span class="sx-go">&#8250;</span></button>';});}
var tm=[];src.an.forEach(function(a){[a.ext,a.dom].forEach(function(c){if(tm.indexOf(c)<0&&src.eq[c])tm.push(c);});});
if(tm.length)h+='<div class="sx-h">Jouent aujourd&#39;hui</div><div class="sx-chips">'+tm.map(function(c){return '<button class="sx-c" data-sx="t" data-v="'+esc(c)+'"><img src="'+esc(src.eq[c].logo||'')+'" alt="">'+esc(c)+'</button>';}).join('')+'</div>';
var B=src.but.filter(function(b){return b&&b.id;}).slice(0,5);
if(B.length){h+='<div class="sx-h">'+(src.mt||'Meilleurs buteurs')+' '+esc(src.nom)+'</div>';B.forEach(function(b){h+=sxItemP({id:b.id,n:((b.prenom||'')+' '+(b.nom||'')).trim(),t:b.eq,ph:b.photo},'','<b>'+esc(b.val)+' '+(src.mu||'buts')+'</b>');});}
return h||'<div class="sx-e">Tape le nom d&#39;un joueur ou d&#39;une équipe.</div>';}
function sxRes(w,q){var r=sxFind(w,q);if(!r)return sxEmpty(w);var h='<div class="sx-res">';
if(r.T.length){h+='<div class="sx-h">Équipes</div>';r.T.slice(0,5).forEach(function(x){h+=sxItemT(x.c,x.t,q);});}
if(!r.src.pl){r.src.load();h+='<div class="sx-h">Joueurs</div><div class="sx-e ld">Chargement de la liste des joueurs&hellip;</div>';}
else if(r.P.length){h+='<div class="sx-h">Joueurs'+(r.P.length>12?' <span>'+r.P.length+' résultats</span>':'')+'</div>';r.P.slice(0,12).forEach(function(x){h+=sxItemP(x.p,q,'');});
if(r.P.length>12)h+='<div class="sx-e">Continue à taper pour affiner&hellip;</div>';}
var vide=!r.T.length&&r.src.pl&&!r.P.length,a=jrAutres(q,vide);if(vide&&!a)h+='<div class="sx-e">Aucun joueur ni aucune équipe ne correspond à « '+esc(q)+' ».'+'</div>';
return h+a+'</div>';}
function sxEls(w){return [document.getElementById('q'),document.getElementById('sxdd')];}
function sxW(){return LG==='nhl'?'n':'k';}
function sxShow(w){var e=sxEls(w),inp=e[0],dd=e[1];if(!inp||!dd)return;var q=inp.value.trim();dd.innerHTML=NV.v==='jour'?jrRes(q):(q.length?sxRes(w,q):sxEmpty(w));SXI[w]=-1;}
function sxOuvre(){var b=document.getElementById('sx'),q=document.getElementById('q');ovOpen(function(){b.hidden=true;q.blur();ovBloque(0);});q.value='';q.placeholder=NV.v==='jour'?'Un joueur, tous sports':'Joueur ou équipe';b.hidden=false;ovBloque(1);sxShow(sxW());q.focus();}
function sxRefresh(w){w=sxW();var b=document.getElementById('sx');if(b&&!b.hidden)sxShow(w);}
function sxPick(w,k,v){if(k==='j'){jrPick(v);return;}var src=sxSrc(w),inp=sxEls(w)[0];
if(k==='clr'){try{localStorage.removeItem('sxr_'+src.lg);}catch(e){}sxShow(w);if(inp)inp.focus();return;}
var it=null;
if(k==='t'){var t=src.eq[v];if(!t)return;it={k:'t',v:v,n:t.nom||v,m:v+(eqPt(t)?' · '+eqPt(t):''),i:t.logo||''};}
else{var p=null;(src.pl||[]).forEach(function(x){if(String(x.id)===String(v))p=x;});
if(!p)src.but.forEach(function(b){if(String(b.id)===String(v))p={id:b.id,n:((b.prenom||'')+' '+(b.nom||'')).trim(),t:b.eq,ph:b.photo};});
it={k:'p',v:String(v),n:p?p.n:'Joueur',m:p?[p.t||'',sxPos(p)].filter(function(x){return x;}).join(' · '):'',i:p?(p.ph||''):''};}
sxRecAdd(src.lg,it);
navTo(k==='t'?'equipes':'joueurs',k==='t'?{t:v}:{p:String(v)});}
function sxWire(w){var e=sxEls(w),inp=e[0],dd=e[1];if(!inp||!dd||inp.getAttribute('data-sxw'))return;inp.setAttribute('data-sxw','1');inp.setAttribute('autocomplete','off');
inp.addEventListener('input',function(){sxShow(sxW());});
inp.addEventListener('keydown',function(ev){var its=dd.querySelectorAll('.sx-i,.sx-c');
if(ev.key==='ArrowDown'||ev.key==='ArrowUp'){if(!its.length)return;ev.preventDefault();var i=SXI[sxW()];i=ev.key==='ArrowDown'?Math.min(its.length-1,i+1):Math.max(0,i-1);SXI[sxW()]=i;
for(var j=0;j<its.length;j++)its[j].classList.toggle('hi',j===i);try{its[i].scrollIntoView({block:'nearest'});}catch(er){}return;}
if(ev.key==='Enter'){var i2=SXI[sxW()];
if(i2>=0&&its[i2]){ev.preventDefault();ev.stopImmediatePropagation();sxPick(sxW(),its[i2].getAttribute('data-sx'),its[i2].getAttribute('data-v'));return;}
if(inp.value.trim().length){var first=dd.querySelector('.sx-res .sx-i');if(first){ev.preventDefault();ev.stopImmediatePropagation();sxPick(sxW(),first.getAttribute('data-sx'),first.getAttribute('data-v'));}}}},true);
dd.addEventListener('mousedown',function(ev){ev.preventDefault();});
dd.addEventListener('click',function(ev){var el=ev.target;while(el&&el!==dd&&!(el.getAttribute&&el.getAttribute('data-sx')))el=el.parentNode;if(!el||el===dd)return;ev.preventDefault();sxPick(sxW(),el.getAttribute('data-sx'),el.getAttribute('data-v'));});}
/* ---------- profil d'equipe : rang, domicile / exterieur, prochain match ---------- */
function vf(x){return (Math.round(x*10)/10).toFixed(1).replace('.',',');}
function profilPlus(t,c,src){var lgP=LG;var E=src.eq||{},ks=Object.keys(E).sort(function(a,b){return ((E[b].pts||0)-(E[a].pts||0))||((E[b].v||0)-(E[a].v||0));});
var rk=ks.indexOf(c)+1,h='<div class="tprof"><div class="tp-c"><span class="tp-l">Classement</span><b>'+rk+'<sup>'+(rk===1?'er':'e')+'</sup></b><span class="tp-s">sur '+ks.length+' équipes</span></div>';
if(t.hgp)h+='<div class="tp-c"><span class="tp-l">À domicile</span><b>'+vf(t.hgf/t.hgp)+' <i>–</i> '+vf(t.hga/t.hgp)+'</b><span class="tp-s">buts pour – contre<br>'+t.hgp+' matchs</span></div>';
if(t.agp)h+='<div class="tp-c"><span class="tp-l">À l&#39;extérieur</span><b>'+vf(t.agf/t.agp)+' <i>–</i> '+vf(t.aga/t.agp)+'</b><span class="tp-s">buts pour – contre<br>'+t.agp+' matchs</span></div>';
h+='</div>';
(src.an||[]).forEach(function(a){if(a.dom!==c&&a.ext!==c)return;var lz=liveOf(a);if(lz&&lz.etat==='FINAL')return;var dom=a.dom===c,pd=Math.round(a.pd||50),p=dom?pd:100-pd,adv=dom?a.ext:a.dom,s0=a.sc&&a.sc[0];
h+='<div class="tp-next"><span class="tp-l">'+(lz&&lz.etat==='LIVE'?'Match en cours':'Prochain match')+'</span>'+esc(vMaj(vQuand(src.night,a.heure)))+' '+(dom?'contre':'chez')+' <b>'+esc((E[adv]||{}).nom||adv)+'</b> &middot; <b>'+p+'%</b> de chances de gagner'+(s0?' &middot; score probable <b>'+(dom?s0.d+'-'+s0.e:s0.e+'-'+s0.d)+'</b>':'')+'</div>';});
return h+blSection(lgP,c);}
/* ---------- ACCUEIL : le tableau de bord (w = 'n' NHL, 'k' KHL/Liiga ; S = donnees de la ligue) ---------- */
function accLogo(c){var t=S.eq[c];return t&&t.logo?'<img src="'+esc(t.logo)+'" alt="">':'<i>'+esc(c)+'</i>';}
/* ---------- PRONOSTICS DU SITE (NHL) : joueurs a tenter, combines ~50 et ~100, bilan ---------- */
/* une reserve de pronos par ligue (NHL, KHL, Liiga) : PRO = ceux de la ligue affichee */
var PRO=null,PROT=0,PROW={},PROUT=null,PROC={},PROLG='';
var PRML={b:'Buteur',p:'1 point ou +',a:'1 passe ou +','2':'2 points ou +',db:'Double chance buteur',v:'Victoire (prolongation comprise)'};
var PRVL={db:'double chance buteur',v:'victoire d&#39;une équipe',p:'point du joueur'};
function proVue(){return LG==='nhl'?vue:kvue;}
function prRe(){if(LG==='nhl')render();else kView(false);}
function proSync(){if(PROLG===LG)return;var c=PROC[LG]||{};PRO=c.d||null;PROT=c.t||0;PROLG=LG;}
function loadPro(force){proSync();var lg=LG,c=PROC[lg]||(PROC[lg]={});if(c.run)return;if(!force&&c.d&&Date.now()-(c.t||0)<(c.d.ok||c.d.charge?120000:6000))return;c.run=1;
jget((lg==='nhl'?'':lg+'/')+'pronos.json?t='+Date.now(),30000).then(function(d){c.run=0;c.t=Date.now();c.d=d||{ok:false};if(LG!==lg)return;proRe(c.d.ok||c.d.charge);PRO=c.d;PROT=c.t;if(PRO.vieux)bientot('pro'+lg,function(){if(LG===lg)loadPro(true);});var v=proVue();if(v==='tips'||v==='matchs'||v==='bilan'||v==='tous'||v==='match')prRe();
clearTimeout(PROUT);if(lg==='nhl'&&PRO.ub&&PRO.ub.att&&!PRO.fige)PROUT=setTimeout(function(){if(!document.hidden&&LG==='nhl'&&(vue==='tips'||vue==='matchs'))loadPro(true);},15000);}).catch(function(){c.run=0;c.t=Date.now()-(c.d&&c.d.ok?90000:0);if(LG===lg)proRe(c.d&&c.d.ok);if(!c.d){c.d={ok:false};if(LG===lg){PRO=c.d;prRe();}}});}
function prKl(){return LG!=='nhl'&&LG!=='nba';}
function prSoir(P){if(!prKl())return 'ce soir';var t=new Date(),j=t.getFullYear()+'-'+('0'+(t.getMonth()+1)).slice(-2)+'-'+('0'+t.getDate()).slice(-2);return P&&P.night&&P.night!==j?'ce jour-là':'aujourd&#39;hui';}
function prJourMot(n){return (prKl()?'journée':'soirée')+(n>1?'s':'');}
function prNuit(n){var m=/^(\d{4})-(\d\d)-(\d\d)$/.exec(n||'');if(!m)return '';var J=['dim.','lun.','mar.','mer.','jeu.','ven.','sam.'],a=new Date(Date.UTC(+m[1],+m[2]-1,+m[3])),b=new Date(a.getTime()+864e5),p=function(x){return ('0'+x).slice(-2);};
return J[a.getUTCDay()]+' '+p(a.getUTCDate())+(a.getUTCMonth()!==b.getUTCMonth()?'/'+p(a.getUTCMonth()+1):'')+' au '+J[b.getUTCDay()]+' '+p(b.getUTCDate())+'/'+p(b.getUTCMonth()+1);}
function prC(c){return (+c||0).toFixed(2).replace('.',',');}
function prCt(x){return x&&x.ub?'cote Unibet':'cote estimée';}
function prE(v){v=+v||0;return (Math.abs(v)>=100?v.toFixed(0):v.toFixed(2)).replace('.',',');}
function prP(v){v=+v||0;return (v>=10?String(Math.round(v)):v.toFixed(1).replace('.',','));}
function prMatch(x){return esc(x.eq)+' <i>'+(x.dom?'vs':'@')+'</i> '+esc(x.opp)+' &middot; '+esc(x.h||'');}
function prRes(r,lab){return r==='g'?'<span class="pr-r g">&#10003; '+(lab?'Gagné':'Passé')+'</span>':(r==='p'?'<span class="pr-r p">&#10007; '+(lab?'Perdu':'Raté')+'</span>':(r==='r'?'<span class="pr-r v">&#8634; Remboursé</span>':''));}
/* la « flamme » : en serie contre l'adversaire de ce soir (au moins 2 matchs de suite avec un point, ou avec un but pour un pari buteur) */
function prFl(x){var f=x.fl;if(!f||f.length<2)return '';var b=x.k==='b'&&f[1]>=2,n=b?f[1]:f[0];if(n<2)return '';return '<span class="pr-rrb" style="background:rgba(255,128,32,.16);color:#9a3d00">'+(b?'&#127919; ':'&#128293; ')+n+' de suite</span>';}
/* variantes : la double chance buteur montre les 2 joueurs (chacun cliquable), la victoire montre l'equipe */
function prVar(x){return x&&(/^db/.test(x.k)||x.k==='v');}
function prWho(x){if(/^db/.test(x.k)&&x.p2&&x.nn)return '<span class="pr-dbn" style="font-size:15px;line-height:1.4">'+x.p2.map(function(p,i){return '<b class="pl" data-pid="'+esc(p)+'">'+esc(x.nn[i]||'?')+'</b>'+(x.pp?'&nbsp;<small style="opacity:.8">'+prQ(x.pp[i])+'&nbsp;%</small>':'');}).join(' <i style="font-style:normal;opacity:.7">ou</i> ')+'</span>';
if(x.k==='v')return '<b>'+esc(x.n)+' gagne</b>';return '<b class="pl" data-pid="'+esc(x.pid)+'">'+esc(x.n)+'</b>';}
function prNv(x){if(x.k!=='v'||x.nv==null)return '';var c=['var(--ok)','var(--gold)','var(--bad)'][x.nv]||'#999';return '<span class="pr-rrb" style="background:rgba(127,127,127,.12);color:'+c+'">risque '+(['faible','moyen','élevé'][x.nv]||'?')+'</span>';}
/* est-ce bien payé ? vraie cote Unibet : ce que 10 € joués rendent en moyenne ; cote estimée : la cote à partir de laquelle ça vaut le coup */
var PRPAY=1.03,PRJUST=0.95,PRO_D={};
function prFini(x){return x.r==='g'||x.r==='p'||x.r==='r';}
function prCmin(p){p=(+p||0)/100;if(p<=0)return 0;for(var c=1.03/p;c<60;c+=c<4?0.05:0.1)if((p+Math.pow(c,-1/0.88))/2*c>=PRPAY)return Math.ceil(c*20-1e-6)/20;return 0;}
function prPayB(r){return r>=PRPAY?'<b class="pr-pb up">Bien payé</b>':(r>=PRJUST?'<b class="pr-pb eq">Payé juste</b>':'<b class="pr-pb dn">Mal payé</b>');}
function prJo(x){return typeof CA!=='undefined'&&CA?caBtn(x):'';}
function prTous(P){var o=[],vu={};(P.sec||[]).forEach(function(s){(s.p||[]).forEach(function(x){var k=x.pid+'|'+x.k+'|'+x.mid;if(vu[k])return;vu[k]=1;o.push([x,s.k]);});});return o;}
/* les 3 choix : le plus sûr, le mieux payé (ou un buteur tant que les cotes sont estimées), le petit ticket */
function prBu(x){return x.k==='b';}
function prBuT(){return 'Le buteur';}
function prMl(k){return PRML[k];}
function pr3(P){var A=prTous(P),pris={},o=[],J=A.filter(function(z){return !prVar(z[0]);});
function top(L,f){var b=null;L.forEach(function(z){if(pris[z[0].pid])return;if(!b||f(z[0])>f(b))b=z[0];});if(b)pris[b.pid]=1;return b;}
var S=J.filter(function(z){return z[1]==='surs';}),a=top(S.length?S:J,function(x){return +x.pe||0;});if(a)o.push(['Le plus sûr',a]);
var U=J.filter(function(z){return z[0].ub&&!prFini(z[0])&&(+z[0].pe)>=12;}),b=U.length?top(U,prRd):null;
if(b)o.push(['Le mieux payé',b]);else{var B=J.filter(function(z){return prBu(z[0]);});b=top(B.length?B:J,function(x){return +x.pe||0;});if(b)o.push([prBu(b)?prBuT():'Un autre choix',b]);}
return o;}
document.addEventListener('toggle',function(e){var d=e.target;if(d&&d.getAttribute&&d.getAttribute('data-pli'))PRO_D[d.getAttribute('data-pli')]=d.open?1:0;},true);
/* ce que disent les vrais résultats : ce qui passe plus, moins, et les joueurs qui surprennent (par type de pari) */
function prRrNom(z){return z[4]?'<b class="pl" data-pid="'+esc(z[4])+'">'+esc(z[0]||'?')+'</b>':esc(z[0]||'?');}
function prRr(P){var R=P.rr||{},T=R.t||{},ks=['p','b','a','2'].filter(function(k){return T[k];});
var h='<h2 id="pr-rr">Ce que disent les vrais résultats</h2><div class="card pr-rr"><div class="small" style="margin-top:0">Le site oublie les idées toutes faites : sur <b>'+(R.n||0)+' cas suivis</b> (chaque joueur, chaque match), il regarde ce qui passe <b>plus</b> ou <b>moins</b> souvent qu&#39;annoncé, et les joueurs qui passent <b>sans qu&#39;on s&#39;y attende</b>. Les pronos et les tickets en tiennent compte tout seuls.</div>';
if(!ks.length)return h+'<div class="pr-e">Pas encore assez de résultats suivis : cette rubrique se remplit toute seule, '+prJourMot(1)+' après '+prJourMot(1)+'.</div></div>';
ks.forEach(function(k){var o=T[k];h+='<div class="pr-rrk"><div class="pr-tbt"><span class="pr-mk mk'+k+'">'+esc(prMl(k)||k)+'</span></div>';
(o.plus||[]).forEach(function(z){h+='<div class="pr-rrl up"><i>&#9650;</i><span>'+esc(z[0])+'</span><b>+'+z[1]+'&nbsp;%</b><small>'+z[2]+' cas suivis</small></div>';});
(o.moins||[]).forEach(function(z){h+='<div class="pr-rrl dn"><i>&#9660;</i><span>'+esc(z[0])+'</span><b>&minus;'+Math.abs(z[1])+'&nbsp;%</b><small>'+z[2]+' cas suivis</small></div>';});
(o.surp||[]).forEach(function(z){h+='<div class="pr-rrl sp"><i>&#9889;</i><span>'+prRrNom(z)+' passe sans qu&#39;on l&#39;attende</span><b>'+z[1]+' sur '+z[2]+'</b><small>on l&#39;annonçait à '+z[3]+'&nbsp;% en moyenne</small></div>';});
(o.rates||[]).forEach(function(z){h+='<div class="pr-rrl rt"><i>&#9888;</i><span>'+prRrNom(z)+' rate souvent</span><b>'+z[1]+' sur '+z[2]+'</b><small>on l&#39;annonçait à '+z[3]+'&nbsp;% en moyenne</small></div>';});
h+='</div>';});
return h+'<div class="small">&#9650; passe plus souvent qu&#39;annoncé &middot; &#9660; moins souvent &middot; &#9889; passe sans qu&#39;on l&#39;attende. Le % : de combien la chance change, une fois tout le reste pris en compte.</div></div>';}
function prTb(P){var tb=P.tb||{},ks=['b','p','a','2'].filter(function(k){return tb[k]&&tb[k].length;});
if(P.tbr&&ks.length)return vTbr(P,ks,prMl);
var h='<h2>Ce que nos % donnent vraiment</h2><div class="card pr-tb"><div class="small" style="margin-top:0">Pour chaque type de pari : ce qu&#39;ont vraiment donné les joueurs annoncés dans chaque tranche de %. C&#39;est ce qui permet au site de préférer les % qui passent le plus souvent.</div>';
if(!ks.length)return h+'<div class="pr-e">Le suivi démarre : il faut au moins 30 cas par tranche. Ce tableau se remplit tout seul, soir après soir.</div></div>';
ks.forEach(function(k){h+='<div class="pr-tbk"><div class="pr-tbt"><span class="pr-mk mk'+k+'">'+esc(prMl(k))+'</span></div>'+tb[k].map(function(r){var d=r[3]-r[2],cl=d>=3?'up':(d<=-3?'dn':'eq');
return '<div class="pr-tbr"><span class="pr-tba">'+r[0]+'&ndash;'+r[1]+'&nbsp;% annoncés</span><span class="pr-tbv '+cl+'"><b>'+prP(r[3])+'&nbsp;%</b> réels</span><small class="pr-tbn">'+r[4]+' cas</small></div>';}).join('')+'</div>';});
return h+'<div class="small">En vert : la tranche passe plus souvent qu&#39;annoncé. En rouge : moins souvent. Le site en tient compte tout seul.</div></div>';}
function prTkDc(t){var w=t[0]||0,r=t[1]||0,p=t[2]||0;return '<i class="pr-dc '+(w?'g':(r>=p?'p':'a'))+'">&#127903; '+w+'/'+p+' ticket'+(p>1?'s':'')+(r<p?' &hellip;':'')+'</i>';}
function prVk(B){var V=B.vk||{};return ['db','v','p'].filter(function(k){return V[k]&&V[k].n;}).map(function(k){var o=V[k];return '<div class="pr-bsr" style="padding-left:14px;opacity:.85"><span>&middot; '+PRVL[k]+'</span><b>'+o.g+'/'+o.n+'</b><em class="'+(o.gain>=0?'up':'dn')+'">'+(o.gain>=0?'+':'&minus;')+prE(Math.abs(o.gain))+'&nbsp;€</em></div>';}).join('');}
function prBil(B){var h='<h2>Bilan des pronos du site</h2>';
if(!B||!B.nuits)return h+'<div class="card pr-bil"><div class="pr-e">Le bilan démarre avec la première '+prJourMot(1)+' : les pronos sont figés au début du 1er match, puis vérifiés automatiquement après les matchs (passé, raté, ou remboursé si le joueur n&#39;a pas joué).</div></div>';
var s=B.s||{n:0,g:0,gain:0},tx=s.n?Math.round(100*s.g/s.n):0,anc=B.anc;
if(B.vieux)h+='<div class="gtnote">Ce bilan est celui de l&#39;<b>ancien calcul</b>. Celui du nouveau calcul démarre avec la prochaine soirée terminée.</div>';
if(anc)h+='<div class="gtnote">Bilan du <b>nouveau calcul</b> seulement. L&#39;ancien calcul : '+anc.g+' passés sur '+anc.n+' ('+Math.round(100*anc.g/anc.n)+'&nbsp;%), il annonçait '+prP(anc.att)+'&nbsp;% en moyenne.</div>';
h+='<div class="card pr-bil"><div class="pr-bg"><div><b>'+s.g+'/'+s.n+'</b><small>pronos passés ('+tx+'&nbsp;%)</small></div><div><b>'+prP(s.att)+'&nbsp;%</b><small>chance annoncée en moyenne</small></div><div class="'+(s.gain>=0?'up':'dn')+'"><b>'+(s.gain>=0?'+':'&minus;')+prE(Math.abs(s.gain))+'&nbsp;€</b><small>gain fictif (1&nbsp;€ par prono)</small></div></div>';
var S_=B.sec||{},OR=['surs','buteurs','dec2','serie','pep','var','c2','c3','c4','risques'];Object.keys(S_).forEach(function(k){if(OR.indexOf(k)<0)OR.push(k);});h+='<div class="pr-bs">'+OR.filter(function(k){return S_[k]&&S_[k].n;}).map(function(k){var o=S_[k];return '<div class="pr-bsr"><span>'+esc(o.t||k)+'</span><b>'+o.g+'/'+o.n+'</b><em class="'+(o.gain>=0?'up':'dn')+'">'+(o.gain>=0?'+':'&minus;')+prE(Math.abs(o.gain))+'&nbsp;€</em></div>'+(k==='var'?prVk(B):'');}).join('');
h+=tkBil(B);
h+='</div>';
if((B.der||[]).length){h+='<div class="pr-der">'+B.der.map(function(n){var p=String(n.d||'').split('-');return '<div class="pr-dr"><span>'+(p.length===3?p[2]+'/'+p[1]:esc(n.d))+'</span><b>'+n.g+'/'+n.n+' passés</b>'+(n.tk?prTkDc(n.tk):[['c50','~50'],['c100','~100']].map(function(z){var c=n[z[0]];if(!c)return '';var r=c[1];return '<i class="pr-dc '+(r||'a')+'">'+z[1]+' '+(r==='g'?'&#10003;':(r==='p'?'&#10007;':(r==='r'?'&#8634;':'&hellip;')))+'</i>';}).join(''))+'</div>';}).join('')+'</div>';}
return h+'<div class="small">Gains <b>fictifs</b>, calculés avec les cotes affichées au moment du prono : ton vrai résultat dépend des cotes que tu as prises. '+B.nuits+' '+prJourMot(B.nuits)+' suivie'+(B.nuits>1?'s':'')+'.</div></div>';}
/* la fiabilite vient d'arriver : le bilan se met a jour */
function accRefresh(lg){if(LG===lg&&NV.v==='bilan')prRe();}
/* ---------- compositions et blesses ---------- */
var cmpOpen={},cmpData={},cmpT={},blData={},blT={};
function withLg(lg,fn){return lg==='nhl'?fn():withK(fn);}
function cmpLabel(op){return '<b>'+(op?'&#9662;':'&#9656;')+' Compositions &amp; blessés</b><span>officielles dès leur publication</span>';}
function cmpAbs(b){return '<div class="cmp-a"><b>'+esc(b.n)+'</b> <span class="cmp-s">'+esc(b.s||'')+'</span>'+(b.lieu?' <span class="tm">'+esc(b.lieu)+'</span>':'')+(b.retour?' <span class="tm">&middot; retour prévu '+esc(fdate(b.retour))+'</span>':'')+(b.com?'<div class="small">'+esc(b.com)+'</div>':'')+'</div>';}
function cmpHtml(d){if(!d)return '<div class="small">Chargement&hellip;</div>';if(!d.ok)return '<div class="small">'+esc(d.err||'Compositions indisponibles pour le moment.')+'</div>';
var E=d.equipes||[],off=E.length&&E.every(function(e){return e.statut==='officielle';}),un=E.some(function(e){return e.statut==='officielle';});
var h='<div class="cmp-top"><span class="cmp-st '+(off?'ok':(un?'mi':'pr'))+'">'+(off?'&#10003; Compositions officielles':(un?'Une composition officielle publiée':'Compositions probables'))+'</span><span class="tm">maj '+esc(d.maj||'')+' &middot; '+esc(d.source||'')+'</span></div>';
E.forEach(function(e){var t=(S.eq||{})[e.c]||{};
h+='<div class="cmp-eq"><div class="cmp-h">'+(t.logo?'<img src="'+esc(t.logo)+'" alt="">':'')+'<b>'+esc(t.nom||e.c)+'</b><span class="cmp-st2 '+(e.statut==='officielle'?'ok':'pr')+'">'+(e.statut==='officielle'?'officielle':'probable')+'</span></div>'+(e.coach?'<div class="tm">Entraîneur : '+esc(e.coach)+'</div>':'');
(e.groupes||[]).forEach(function(g){h+='<div class="cmp-g"><div class="cmp-gt">'+esc(g.t)+' <i>'+g.j.length+'</i></div><div class="cmp-j">'+g.j.map(function(j){return '<span class="cmp-p'+(j.tag?' tg':'')+'"'+(j.id?' data-pid="'+esc(String(j.id))+'"':'')+'>'+(j.no!=null&&j.no!==''?'<i>'+esc(j.no)+'</i>':'')+esc(j.n)+(j.tag&&j.tag!=='cinq de départ'?'<em>'+esc(j.tag)+'</em>':'')+'</span>';}).join('')+'</div></div>';});
if(!(e.groupes||[]).length)h+='<div class="small">Effectif indisponible pour le moment.</div>';
if((e.absents||[]).length)h+='<div class="cmp-g ab"><div class="cmp-gt">Absents <i>'+e.absents.length+'</i></div>'+e.absents.map(cmpAbs).join('')+'</div>';
h+='<div class="small cmp-n">'+esc(e.note||'')+'</div></div>';});
return h;}
function cmpPaint(k){var el=document.querySelector('[data-cmpp="'+k+'"]');if(el&&el.style.display!=='none')el.innerHTML=withLg(k.split('|')[0],function(){return cmpHtml(cmpData[k]);});}
function cmpLoad(k){var p=k.split('|');cmpT[k]=Date.now();jget('compos.json?lg='+p[0]+'&id='+p[1]+'&t='+Date.now(),45000).then(function(d){cmpData[k]=d;cmpT[k]=Date.now();cmpPaint(k);}).catch(function(){if(!cmpData[k]){cmpData[k]={ok:false,err:'Le serveur ne répond pas pour le moment.'};cmpPaint(k);}});}
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;var b=t.closest('[data-cmp]');if(!b)return;var k=b.getAttribute('data-cmp'),el=document.querySelector('[data-cmpp="'+k+'"]');if(!el)return;
var op=el.style.display==='none';el.style.display=op?'block':'none';b.innerHTML=cmpLabel(op);
if(op){cmpOpen[k]=1;cmpPaint(k);if(!cmpData[k]||Date.now()-(cmpT[k]||0)>60000)cmpLoad(k);}else delete cmpOpen[k];});
setInterval(function(){if(document.hidden)return;Object.keys(cmpOpen).forEach(function(k){var el=document.querySelector('[data-cmpp="'+k+'"]');if(el&&el.style.display!=='none'&&Date.now()-(cmpT[k]||0)>60000)cmpLoad(k);});},15000);
function blHtml(lg,d){if(lg==='khl'||lg==='magnus')return '<div class="small">La '+(lg==='khl'?'KHL':'Ligue Magnus')+' ne publie pas de liste officielle des blessés. Les absents apparaissent dans la composition officielle de chaque match.</div>';
if(!d)return '<div class="small">Chargement&hellip;</div>';if(!d.ok)return '<div class="small">Liste indisponible pour le moment.</div>';
if(!d.b.length)return '<div class="small">Aucun blessé signalé.</div>';return d.b.map(cmpAbs).join('');}
function blPaint(k){var el=document.querySelector('[data-bl="'+k+'"]');if(el)el.innerHTML=blHtml(k.split('|')[0],blData[k]);}
function blLoad(k){var p=k.split('|');if(p[0]==='khl'||p[0]==='magnus'){blPaint(k);return;}if(blData[k]&&Date.now()-(blT[k]||0)<300000){blPaint(k);return;}blT[k]=Date.now();
jget('blesses.json?lg='+p[0]+'&ab='+encodeURIComponent(p[1])+'&t='+Date.now(),40000).then(function(d){blData[k]=d;blT[k]=Date.now();blPaint(k);}).catch(function(){blData[k]={ok:false};blPaint(k);});}
function blSection(lg,c){var k=lg+'|'+c;setTimeout(function(){blLoad(k);},0);
return '<div class="card tbl"><div class="fi-t">Blessés et absents</div><div data-bl="'+esc(k)+'">'+blHtml(lg,blData[k])+'</div></div>';}
navInit();pullScores();pullStandings();sxWire();
document.addEventListener("visibilitychange",function(){if(!document.hidden){pullScores();pullStandings();if(Date.now()-dataT>120000)pullData();}});
window.addEventListener("focus",function(){pullScores();});
window.addEventListener("online",function(){pullScores();pullStandings();});

/* ---------- l'en-tete et la barre du bas suivent chaque redessin ---------- */
function navSync(){vTete();vBas();vPanne();var a=LG==='nhl',c=document.getElementById('content'),k=document.getElementById('khlv');if(c)c.className=((c.className.match(/anim|glg|gld/)||[''])[0]+' ')+(a?'v-'+vue:'v-off');if(k)k.className=a?'v-off':'v-'+kvue;}
(function(){var r0=render,d0=drawKhl,k0=kView;render=function(a){r0(a);navSync();};drawKhl=function(a){d0(a);navSync();};kView=function(a){k0(a);navSync();};})();
navSync();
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
    import tickets as _tk         # les tickets securite et fun, 3 par cote (tickets.py)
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
except ImportError: raise SystemExit('Le fichier cartes.py manque : mets-le a cote de page.py')
try:
    import vues as _vu          # les pages : Matchs, un match, Pronos, Bilan, Plus (vues.py)
    CSS=CSS+_vu.CSS; JS=_vu.JS+JS
except ImportError: raise SystemExit('Le fichier vues.py manque : mets-le a cote de page.py')
try:
    import mentions as _ml        # bas de page legal (mentions.py) : un seul pour le hockey et le foot
    CSS=CSS+_ml.CSS; HTML=_ml.avec_pied(HTML,foot=False)
except ImportError: pass
import simple as _si        # les conseils, dits simplement (simple.py)
CSS=CSS+_si.CSS; JS=_si.JS+JS
import tableau as _tb      # le tableau des joueurs : buteur, passeur, point (tableau.py)
CSS=CSS+_tb.CSS; JS=_tb.JS+JS
import panier as _pn       # mon ticket : le panier virtuel (panier.py)
CSS=CSS+_pn.CSS; JS=JS+_pn.JS
import prix as _px         # le juste prix : ta cote est-elle bien payee ? (prix.py)
CSS=CSS+_px.CSS; JS=JS+_px.JS
import mieux as _mx        # ameliore mon ticket : qui mettre a la place du pari le plus risque (mieux.py)
CSS=CSS+_mx.CSS; JS=JS+_mx.JS
import arret as _ax        # j'arrete mon ticket ou pas ? le juste prix en plein match (arret.py)
CSS=CSS+_ax.CSS; JS=JS+_ax.JS
import budget as _bu       # mon budget du mois, et ou part l'argent (budget.py)
CSS=CSS+_bu.CSS; JS=_bu.JS+JS          # au debut du script : « Bilan » peut etre la premiere page dessinee
import gardiens as _ga     # les gardiens, cote a cote (gardiens.py)
CSS=CSS+_ga.CSS; JS=JS+_ga.JS
import tirs as _ti          # les tirs du match : combien, quand, et qui (tirs.py)
CSS=CSS+_ti.CSS; JS=JS+_ti.JS
import eclat as _ec          # l'eclat : affiche du soir, carte de collection, podiums, confettis (eclat.py)
CSS=CSS+_ec.CSS; JS=_ec.JS+JS
import rapide as _rp        # les photos legeres (rapide.py)
JS=_rp.JS+JS
import nba_vues as _nv       # la NBA : ce qui change dans les memes pages (nba_vues.py)
CSS=CSS+_nv.CSS; JS=_nv.JS+JS+_nv.FIN
import tennis_vues as _tv    # le tennis : ce qui change dans les memes pages (tennis_vues.py)
CSS=CSS+_tv.CSS; JS=_tv.JS+JS+_tv.FIN
import jour as _jr         # aujourd'hui : tous les sports sur une page, et la recherche partout (jour.py)
CSS=CSS+_jr.CSS; JS=_jr.JS+JS
import barre as _ba        # la barre « Pose ta question », et l'ecran qui repond (barre.py)
CSS=CSS+_ba.CSS; JS=JS+_ba.JS; HTML=_ba.avec_barre(HTML)
import envoi as _ev        # envoyer un ticket a un pote (envoi.py)
CSS=CSS+_ev.CSS; JS=_ev.DEBUT+JS+_ev.JS+_pn.FIN; HTML=HTML.replace("</title>","</title>"+_ev.TETE,1)
VCSS=version(CSS); VJS=version(JS)
def page(obj,inline=False,plus=""):
    """Page complete. Normalement le style et le script sont des fichiers a part (mis en cache par le telephone). plus : la page « Aujourd'hui », deja prete."""
    if inline:
        return HTML.replace("__CSS__","<style>"+CSS+"</style>").replace("__JS__","<script>"+JS+"</script>").replace("__DATA__",donnees(obj))
    return HTML.replace("__CSS__",'<link rel="stylesheet" href="/app.css?v='+VCSS+'">').replace("__JS__",'<script src="/app.js?v='+VJS+'"></script>').replace("__DATA__",donnees(obj)+plus)
# ancien nom, garde pour compatibilite (page autonome avec __DATA__ a remplacer)
PAGE=HTML.replace("__CSS__","<style>"+CSS+"</style>").replace("__JS__","<script>"+JS+"</script>").replace("__DATA__",'<script id="d0" type="application/json">__DATA__</script>')
