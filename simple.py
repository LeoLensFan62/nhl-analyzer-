# -*- coding: utf-8 -*-
"""Les conseils du site, dits simplement (hockey et foot).
Un seul endroit pour les mots : « environ 4 fois sur 10 », « la cote est trop petite pour ce risque », « son equipe attaque beaucoup »...
Le serveur garde ses raisons detaillees : elles restent dans la page, repliees sous « Tous les details du calcul ».
Ce fichier va a cote de page.py et foot_page.py."""

JS = r'''
/* ---------- les conseils, en simple (simple.py) ---------- */
/* un % en « fois » : {n : sur combien, k : combien passent, t : la phrase} */
function smFois(v){v=+v||0;if(v>=95)return {n:10,k:10,t:'presque à chaque fois'};if(v>=30){var k=Math.min(9,Math.round(v/10));return {n:10,k:k,t:'environ '+k+' fois sur 10'};}
if(v<5)return {n:20,k:1,t:'moins de 1 fois sur 20'};var n=Math.max(3,Math.round(100/v));return {n:n,k:1,t:'environ 1 fois sur '+n};}
function smPts(v,cl){var f=smFois(v),h='';for(var i=0;i<f.n;i++)h+='<i'+(i<f.k?' class="o"':'')+'></i>';return '<span class="sm-pt'+(cl?' '+cl:'')+'" aria-hidden="true">'+h+'</span>';}
function smBloc(h){return '<div class="sm"><b class="sm-t">En simple</b>'+h+'</div>';}
/* « sur 10 matchs comme celui-ci, ... » */
function smSur(v,quoi,passe){var f=smFois(v);return f.k===10?'Dans un '+quoi+' comme celui-ci, '+passe+' <b>presque à chaque fois</b>.':(v<5?'Dans un '+quoi+' comme celui-ci, '+passe+' <b>moins de 1 fois sur 20</b>.':'Sur '+f.n+' '+quoi+'s comme celui-ci, '+passe+' environ <b>'+f.k+' fois</b>.');}
function smMise(c){return '<b>5&nbsp;€</b> joués donnent <b>'+prE(5*c)+'&nbsp;€</b>';}

/* ce que rend 1 euro a la longue. Prudent : avec une vraie cote, moitié notre %, moitié celui que la cote suppose (2 avis valent mieux qu'un) */
function prPx(x){var p=(+x.pe||0)/100,c=+x.c||0;return x.ub&&c>1?(p+Math.min(.95,Math.pow(c,-1/.88)))/2:p;}
function prRd(x){var L=x.legs||[];return (L.length?L.reduce(function(a,y){return a*prPx(y);},1):prPx(x))*(+x.c||0);}
/* est-ce que ça vaut le coup ? une phrase, avec ce que 10 euros rendent a la longue */
function smAvis(r){var m='10&nbsp;€ joués en rendent environ '+prE(10*r)+'&nbsp;€';
return r>=PRPAY?'La cote est bonne pour ce risque. À la longue, '+m+'. Petite mise quand même : ça peut rater.':(r>=PRJUST?'La cote est juste correcte. À la longue, '+m+' : presque rien à gagner.':'La cote est trop petite pour ce risque. À la longue, '+m+'. Mieux vaut laisser passer.');}
function prPaye(x){if(prFini(x)||!(+x.pe)||!(+x.c>1))return '';var c;if(x.ub)return '<div class="pr-pay">'+prPayB(prRd(x))+'<span>'+smAvis(prRd(x))+'</span>'+prJo(x)+'</div>';
c=prCmin(x.pe);return c?'<div class="pr-pay"><b class="pr-pb eq">Cote à trouver</b><span>Ici la cote est estimée. Sur ton site de paris, ça vaut le coup à partir de <b>'+prC(c)+'</b>. En dessous, laisse passer.</span>'+prJo(x)+'</div>':'';}
function prPayT(c){if(prFini(c)||!(+c.pe)||!(+c.c>1))return '';var L=c.legs||[],ub=L.length&&L.every(function(x){return x.ub;});
return '<div class="pr-pay">'+(ub?prPayB(prRd(c))+'<span>'+smAvis(prRd(c))+'</span>':'<b class="pr-pb eq">Cotes estimées</b><span>Regarde la vraie cote sur ton site de paris avant de jouer.</span>')+prJo(c)+'</div>';}
/* le conseil du jour, sous les tickets securite */
function prVerdict(P){var T=prTous(P).map(function(z){return z[0];}).filter(function(x){return x.ub&&!prFini(x);}),n,s=prSoir(P);
if(!T.length)return '<div class="pr-vd eq"><b>Cotes estimées pour l’instant</b><span>Touche un prono : le site te dit à partir de quelle cote il vaut le coup. En dessous, laisse passer.</span></div>';
n=T.filter(function(x){return prRd(x)>=PRPAY;}).length;if(!n)return '<div class="pr-vd dn"><b>Aucun pari bien payé '+s+'</b><span>Le site a choisi '+T.length+' paris, mais leurs cotes sont trop petites pour le risque. Le mieux '+s+' : ne rien jouer.</span></div>';
return '<div class="pr-vd up"><b>'+n+' pari'+(n>1?'s':'')+' bien payé'+(n>1?'s':'')+' '+s+'</b><span>'+(n>1?'Leur cote est assez grande':'Sa cote est assez grande')+' pour le risque. '+(n>1?'Ils sont marqués':'Il est marqué')+' « Bien payé » dans « Tous les paris du site ». Les autres, laisse passer.</span></div>';}
function smBon(x){return x.ub&&!prFini(x)&&prRd(x)>=PRPAY?' · <span class="mok">Bien payé</span>':'';}

/* les raisons du calcul -> des mots de tous les jours. 1 : ça aide, 0 : pour savoir, -1 : attention */
var SMC=[[/^(\d+).% de chances de plus/,function(m){return +m[1]>=25?'match bien plus favorable que d’habitude':'match plus favorable que d’habitude';}],
[/^ses occasions valaient (\d+) buts.*?que (\d+)/,function(m){return 'a eu de quoi marquer '+m[1]+' buts, mais n’en a mis que '+m[2];}],
[/mieux que ses stats|meilleur que ses stats/,'meilleur que ses chiffres de la saison'],
[/^(il )?joue plus que d.habitude|temps de jeu en hausse/i,'joue plus longtemps que d’habitude'],[/^(il )?joue moins que d.habitude/,'joue moins longtemps que d’habitude',-1],
[/^(.+) concède plus d.occasions/,function(m,v){return smEq(m[1])+(v>=10?' défend mal':' défend un peu moins bien que la moyenne');}],[/^(.+) concède peu d.occasions/,function(m){return smEq(m[1])+' défend bien';},-1],
[/^défense adverse perméable/i,'la défense en face est fragile'],[/^défense adverse solide/i,'l’équipe en face défend bien',-1],
[/^gardien adverse (battable|en difficulté|prenable)/i,'le gardien en face laisse passer plus de tirs que d’autres'],[/^gardien adverse solide/i,'le gardien en face est très bon',-1],
[/^son équipe (se )?crée beaucoup/,'son équipe attaque beaucoup'],[/^(beaucoup de buts attendus|match ouvert)/i,'son équipe devrait marquer plusieurs buts'],
[/^son équipe a déjà joué hier/,'son équipe a déjà joué hier : elle est fatiguée',-1],[/^(.+) a déjà joué hier/,function(m){return smEq(m[1])+' a déjà joué hier : équipe fatiguée';}],[/^adversaire fatigué/i,'l’équipe en face est fatiguée'],
[/^(il joue )?à domicile/i,'joue à domicile'],[/^(il joue )?à l.extérieur/i,'joue chez l’adversaire',-1],[/^titulaire probable/i,'devrait commencer le match'],[/^temps de jeu incertain/i,'pas sûr de jouer longtemps',-1],
[/^1re ligne/,'joue avec les meilleurs de son équipe'],[/^2e ligne/,'joue beaucoup'],[/^bas de l.alignement/,'joue peu, mais peut surprendre']];
/* le nom de l'equipe a la place de son code */
function smEq(c){return XF?tn(c):(S.eq&&S.eq[c]?vVille(c):c);}
function smMot(t){t=String(t||'');var v=+((t.match(/\(\+(\d+).%\)\s*$/)||[])[1]||0);t=t.replace(/\s*\([+−-]\s*\d+.%\)\s*$/,'').trim();for(var i=0;i<SMC.length;i++){var m=t.match(SMC[i][0]);if(m)return [typeof SMC[i][1]==='string'?SMC[i][1]:SMC[i][1](m,v),SMC[i][2]||1];}return [t,1];}
function smMaj(s){s=String(s||'');return s.charAt(0).toUpperCase()+s.slice(1);}
function smListe(s){return String(s||'').replace(/^.*?Pépite du site\s*:\s*/,'').replace(/^\d+.% de chances ce soir contre \d+.% d.habitude(?: \((.*)\))?$/,'$1').split(/,\s+|\s+et\s+(?!il )/).filter(Boolean);}
/* une phrase entiere du serveur -> [[signe, texte]...] ; rien si elle ne parle que du calcul */
var SMP=[[/Pépite du site : (\d+).% de chances ce soir contre (\d+).% d.habitude(?: \((.*)\))?/,function(m){return smListe(m[3]).map(function(t){return [1,smMot(t)[0]];}).concat([[1,m[1]+' % ce soir, contre '+m[2]+' % d’habitude']]);}],
[/^On attend (\d+,\d) (\S+(?: à 3 points)?) de lui ce soir(?: \(sa moyenne : (\d+,\d))?/,function(m){var a=+m[1].replace(',','.'),b=m[3]?+m[3].replace(',','.'):a;return [[a>=b*1.03?1:(a<b*.97?-1:0),'on attend '+m[1]+' '+m[2]+' de lui'+(m[3]?', sa moyenne est '+m[3]:'')]];}],
[/^Ses (\d+) derniers matchs : (.+?)\. Au moins (\d+) : (\d+) fois sur (\d+)/,function(m){return [[0,'il a fait '+m[3]+' ou plus '+(m[4]===m[5]?'à chacun de ses '+m[5]+' derniers matchs':'dans '+m[4]+' de ses '+m[5]+' derniers matchs')]];}],
[/^Ce soir : (.+)/,function(m){return m[1].split(', ').map(function(t){t=t.trim();return [/moins|solide|lent|extérieur|2e match|retour|déséquilibré/.test(t)?-1:1,t];});}],
[/^Variante plus sûre : (.+?) est proposé plus haut pour (\d+) (.+?), ici (\d+) suffi/,function(m){return [[1,'il suffit de '+m[4]+' '+m[3]+', au lieu de '+m[2]]];}],
[/^Il suffit que l.un des deux marque (\d+) points ou plus : (.+)/,function(m){return [[1,'il suffit que l’un des deux marque '+m[1]+' points : '+m[2]]];}],
[/^Score attendu : (\S+) (\d+), (\S+) (\d+)/,function(m){return [[+m[2]>+m[4]?1:-1,'score attendu : '+smEq(m[1])+' '+m[2]+', '+smEq(m[3])+' '+m[4]]];}],[/^Absents en face : (.+)/,function(m){return [[1,'absents en face : '+m[1]]];}],
[/Pépite du site : (.+)/,function(m){return smListe(m[1]).map(function(t){var z=smMot(t);return [z[1],z[0]];});}],
[/^Ce qui fait monter ses chances : (.+)/,function(m){return smListe(m[1]).map(function(t){return [1,smMot(t)[0]];});}],[/^Ce qui le freine : (.+)/,function(m){return smListe(m[1]).map(function(t){return [-1,smMot(t)[0]];});}],
[/^Cette saison[^:]* : (.+?) dans (\d+) de ses (\d+) matchs[^·]*(?:· (\d+) sur ses (\d+) derniers)?/,function(m){return [+m[2]===0?[0,'pas encore réussi cette saison, en '+m[3]+' matchs']:[0,'Cette saison : '+m[1]+' dans '+m[2]+' matchs sur '+m[3]+(m[4]!=null?', dont '+m[4]+' des '+m[5]+' derniers':'')]];}],
[/(\d+) matchs de suite avec au moins 1 point contre ([^(]+)/,function(m){return [[1,'au moins 1 point à chacun de ses '+m[1]+' derniers matchs contre '+smEq(m[2].trim())]];}],
[/A marqué lors de ses (\d+) derniers matchs contre (.+)/,function(m){return [[1,'a marqué à chacun de ses '+m[1]+' derniers matchs contre '+smEq(m[2].trim())]];}],
[/^Gardien adverse prenable/,function(){return [[1,smMot('gardien adverse prenable')[0]]];}],[/^Bon jeu de puissance/,[[1,'son équipe est dangereuse quand un adversaire est puni']]],[/^En forme sur/,[[1,'en forme en ce moment']]],
[/^Temps de jeu en hausse/,function(){return [[1,smMot('temps de jeu en hausse')[0]]];}],[/^Le contexte du match l.avantage/,[[1,'match plus favorable que d’habitude']]],[/^Fait souvent mieux que nos/,[[1,'fait souvent mieux que prévu']]],
[/^Résultats réels : .*?passent (plus|moins) souvent/,function(m){return [[m[1]==='plus'?1:-1,'ce genre de pari passe un peu '+m[1]+' souvent que prévu']];}],
[/^Titulaire dans la composition/,[[1,'commence le match, c’est officiel']]],[/^Il tire les penaltys/,[[1,'tire les penaltys de son équipe']]],[/^Son équipe devrait marquer beaucoup \((\d+)[,.]?(\d?)/,function(m){return [[1,'son équipe devrait marquer environ '+Math.round(+(m[1]+'.'+(m[2]||0)))+' buts']];}],
[/^Il suffit qu.UN des deux marque : (.+?) →/,function(m){return [[1,'il suffit que l’un des deux marque : '+m[1]]];}],[/n.existe pas sur tous les sites/,[[-1,'ce pari n’existe pas sur tous les sites']]],
[/^(Variante plus sûre|Un but ou une passe)/,[[1,'un but ou une passe suffit']]],
[/^Le site voit (.+) gagner contre (.+?) dans (\d+) % des cas \((.+?)\)/,function(m){var L=[+m[3]>=50?[1,smEq(m[1])+' est plus fort sur le papier']:[-1,smEq(m[1])+' n’est pas favori : c’est une surprise à tenter'],[0,/90 minutes/.test(m[4])?'seules les 90 minutes comptent, pas la prolongation':(!XF&&LG==='nba'?'la prolongation compte aussi':'la prolongation et les tirs au but comptent aussi')]];return L;}],
[/^Match nul : (\d+) %/,function(m){return [[-1,'un match nul fait perdre le pari, et ça arrive '+smFois(+m[1]).t]];}],[/^(.+) ne perd pas : victoire/,function(m){return [[1,m[1]+' n’a pas besoin de gagner : un match nul suffit'],[0,'seules les 90 minutes comptent, pas la prolongation']];}],
[/^Buts attendus : (.+?) (\d+,\d) – (\d+,\d) (.+)/,function(m){var a=+m[2].replace(',','.'),b=+m[3].replace(',','.');return Math.abs(a-b)<.25?[]:[[a>b?1:-1,smEq(m[1])+' devrait marquer '+(a>b?'plus':'moins')+' de buts que '+smEq(m[4])]];}],
[/^Risque (faible|moyen|élevé)/,function(m){return [[m[1]==='faible'?1:(m[1]==='moyen'?0:-1),'risque de surprise '+m[1]]];}],
[/sur Unibet, c.est le pari « (.+?) »|^Cote Unibet du pari « (.+?) »/,function(m){return [[0,'sur Unibet, ce pari s’appelle « '+(m[1]||m[2])+' »']];}]];
function smRaisons(w,max){var L=[],vu={},T=[];(w||[]).forEach(function(s){s=String(s).replace(/\u00a0/g,' ');for(var i=0;i<SMP.length;i++){var m=s.match(SMP[i][0]);if(m){(typeof SMP[i][1]==='function'?SMP[i][1](m):SMP[i][1]).forEach(function(z){if(z[1]&&!vu[z[1]]){vu[z[1]]=1;L.push([z[0],smMaj(z[1])]);}});break;}}});
/* ce qui aide d'abord, puis ce qui freine, puis les chiffres ; une chose qui freine garde toujours sa place */
var A=L.filter(function(z){return z[0]>0;}),F=L.filter(function(z){return z[0]<0;}).slice(0,1),C=L.filter(function(z){return !z[0];});max=max||4;
T=A.slice(0,Math.max(1,max-F.length-Math.min(1,C.length))).concat(F);return T.concat(C.slice(0,Math.max(0,max-T.length)));}
function smPourquoi(x){var w=x.why||[],L=smRaisons(w,4),tm=prVar(x)||x.k==='dc';if(!L.length)L=[[0,tm?'Rien de particulier dans ce match':'Son niveau habituel, rien de particulier dans ce match']];
return '<h2>'+(tm?'Pourquoi ce pari':'Pourquoi lui')+'</h2><ul class="sm-w">'+L.map(function(z){return '<li class="'+(z[0]>0?'up':(z[0]<0?'dn':'eq'))+'">'+esc(z[1])+'</li>';}).join('')+'</ul>'+(!w.length?'':'<details class="mpli"><summary><span class="mtx"><b>Tous les détails du calcul</b></span></summary><div class="mplb"><ul class="mpu">'+w.map(function(s){return '<li>'+esc(s)+'</li>';}).join('')+'</ul></div></details>');}
/* le bloc « En simple » d'un prono */
function smProno(x){if(!(+x.pe))return '';if(prFini(x))return smBloc(smPts(x.pe)+'<p>'+smSur(+x.pe,'match','ça passe')+'</p>');
return smBloc(smPts(x.pe)+'<p>'+smSur(+x.pe,'match','ça passe')+'</p>'+(+x.c>1?'<p>'+smMise(+x.c)+' si ça passe. Sinon, tes 5&nbsp;€ sont perdus.</p>':'')+prPaye(x));}
/* les raisons courtes des cartes pepites */
function xRai(w){var vu={},L=(Array.isArray(w)?w:smListe(w)).filter(Boolean).map(function(t){return smMot(t)[0];}).filter(function(t){var n=!vu[t];vu[t]=1;return n;}).slice(0,2);return L.length?esc(smMaj(L.join(', ')))+'.':'';}

/* ---------- un match, un joueur ---------- */
/* p : % de l'equipe a gauche, z : celui de l'equipe a droite, n : % du nul (foot) ; a et b : leurs noms */
function smMatch(p,z,n,a,b){p=+p;z=+z;if(isNaN(p)||isNaN(z))return '';var g=p>=z,f=Math.max(p,z),q=g?a:b,k=smFois(f).k,e=Math.abs(p-z),t;
if(n==null)t=f<55?'Match très serré : impossible de dire qui va gagner.':(f<65?'Petit avantage '+esc(q):esc(q)+' favori')+' : environ <b>'+k+' victoires sur 10</b> matchs comme celui-ci.';
else t=(e<8?'Match très serré : impossible de dire qui va gagner.':(f<50?'Petit avantage '+esc(q):esc(q)+' favori')+' : environ <b>'+Math.round(f/10)+' victoires sur 10</b> matchs comme celui-ci.')+(+n>=15?' Le match nul arrive '+smFois(+n).t+'.':'');
return '<p class="sm-m"><b>En simple.</b> '+t+'</p>';}
/* risque : le favori peut-il perdre ? (r : % qu'il gagne, nul : au foot, un nul compte comme rate) */
/* le % d'un pari seul : le meme nombre entier que dans le tableau (les tickets, eux, gardent la virgule sous 10 %) */
function prQ(v){return String(Math.max(1,Math.round(+v||0)));}
function smRisque(r,nom,nul){r=+r;if(!r)return '';return smBloc(smPts(100-r,'r')+'<p>Le favori, '+esc(nom)+', '+(nul?'ne gagne pas':'perd quand même')+' <b>'+smFois(100-r).t+'</b>.</p>');}
function smJoueur(v,quoi){return v==null||!(+v)?'':smBloc(smPts(v)+'<p>'+smSur(+v,'match',quoi)+'</p>');}
/* ce qui change ses chances, avec le sens (fiche rapide, hockey) */
var SMF={tal:['Meilleur que ses chiffres de la saison','Un peu moins fort que ses chiffres'],role:['Joue plus longtemps que d’habitude','Joue moins longtemps que d’habitude'],eq:['Son équipe attaque beaucoup','Son équipe attaque peu'],def:['La défense en face est fragile','L’équipe en face défend bien'],
gar:['Le gardien en face laisse passer des tirs','Le gardien en face est solide'],dom:['Joue à domicile','Joue chez l’adversaire'],fat:['L’équipe en face est fatiguée','Son équipe est fatiguée'],ser:['Match de séries','Séries : on marque un peu moins'],
pp:['Fort quand un adversaire est puni','L’équipe en face résiste bien quand elle est punie'],forme:['En forme en ce moment','Moins bien en ce moment'],mq:['Revient après des matchs manqués','Revient après des matchs manqués'],bl:['Blessure','Blessure'],
ligne:['Bien placé dans son équipe','Joue avec les remplaçants'],sit:['Match favorable','Match difficile'],hist:['Fait souvent mieux que prévu','Fait souvent moins bien que prévu'],niv:['Petit réglage du site','Petit réglage du site'],auto:['Petit réglage du site','Petit réglage du site']};
function smFx(k,v){if(k==='role'&&typeof LG!=='undefined'&&LG==='magnus')return v>0?'Souvent là quand son équipe marque':'Moins là quand son équipe marque';return (SMF[k]||[])[v>0?0:1]||'';}

/* les titres des groupes de « Tous les paris » */
function smSec(k){return SMS[k];}
var SMS={surs:'Les plus grosses chances de passer. Petite cote, donc petit gain.',buteurs:'Il suffit que le joueur marque un but.',dec2:'Il faut 2 buts ou passes dans le même match.',serie:'Ils ont réussi leurs derniers matchs contre cette équipe. C’est déjà compté dans leur %.',
var:'Des paris plus souples : l’un des deux marque, une équipe gagne, un but ou une passe suffit.',c2:'Passe environ 1 fois sur 2. 5 € donnent à peu près 10 €.',c3:'Passe environ 1 fois sur 3. 5 € donnent à peu près 15 €.',c4:'Passe 1 fois sur 4 ou moins. Gros gain, mais ça rate souvent.'};

/* ---------- « Comment lire un prono ? » : les mots, avec un exemple ---------- */
function smLien(){return '<button class="sm-q" data-sm="1">Comment lire un prono ?</button>';}
function smMots(){var L=[['38&nbsp;%',smPts(38)+'La chance que ça passe. Ici, environ <b>4 fois sur 10</b>. Et ça rate 6 fois.'],['La cote','Ce que tu reçois si ça passe. Avec une cote de 2,45, 5&nbsp;€ joués donnent <b>12,25&nbsp;€</b>. Si ça rate, tu perds tes 5&nbsp;€.'],['Le juste prix','La cote qui rendrait juste ta mise, en moyenne. Avec 50&nbsp;% de chances, c’est 2. En dessous, le site de paris garde la différence.'],
['Pépite',GEM+' Un petit %, mais une bonne occasion '+(prKl()?'ce jour-là':'ce soir-là')+'. Ça paie bien, et ça rate plus souvent.'],['Ticket','Plusieurs paris ensemble. <b>Un seul raté, et tout est perdu.</b>'],
['<b class="pr-pb up">Bien payé</b>','La cote est assez grande pour le risque.'],['<b class="pr-pb dn">Mal payé</b>','La cote est trop petite pour le risque. Mieux vaut laisser passer.'],['Ta mise','Seulement ce que tu peux perdre. Même le plus sûr peut rater.']];
feu(vHd('Lire un prono')+'<dl class="sm-l">'+L.map(function(z){return '<div><dt>'+z[0]+'</dt><dd>'+z[1]+'</dd></div>';}).join('')+'</dl><button class="mbt" data-guide="1">Le guide complet</button>','Lire un prono');}
document.addEventListener('click',function(e){if(e.target&&e.target.closest&&e.target.closest('[data-sm]'))smMots();});
'''

CSS = r'''
.sm{margin:14px 0 4px;padding:14px 16px 16px;border-radius:16px;background:var(--panel2)}.sm-t{display:block;margin-bottom:8px;font:800 20px/1.1 var(--ft)}.sm p{margin:10px 0 0;font-size:17px;line-height:1.4}
.sm-pt{display:grid;grid-template-columns:repeat(10,minmax(0,22px));gap:6px}.sm-pt i{aspect-ratio:1;border-radius:50%;background:#fff;box-shadow:inset 0 0 0 2px #0f1b2d47}.sm-pt i.o{background:var(--ok);box-shadow:none}.sm-pt.r i.o{background:#c2410c}.sm+.rq-top{margin-top:16px}
.mfeu .sm .pr-pay{gap:8px 10px;margin-top:12px;padding-top:12px;border-top:1px solid var(--line);font-size:17px;line-height:1.4}.mfeu .sm .pr-pay span,.tk-b .pr-pay span{order:2;flex:1 1 100%;font-size:17px;line-height:1.4}.sm .pr-pay .pr-pb{background:#fff}.sm .pr-pay button,.tk-b .pr-pay button{order:1;margin-left:auto}
.sm-w{margin:10px 0 14px;padding:0;list-style:none}.sm-w li{position:relative;padding:7px 0 7px 34px;font-size:17px;line-height:1.35}.sm-w li::before{content:"";position:absolute;left:0;top:7px;width:24px;height:24px;border-radius:50%;background:var(--panel2);text-align:center;font:800 16px/24px var(--f,inherit)}
.sm-w .up::before{content:"+";background:#d8f0e0;color:var(--ok)}.sm-w .dn::before{content:"!";background:#fde3d3;color:#9a3d00}.sm-w .eq::before{content:"i";color:var(--fg2)}
.sm-m{margin:4px 0 16px;padding:12px 16px;border-radius:14px;background:var(--panel);font-size:17px;line-height:1.4}
.sm-q{display:block;min-height:44px;margin-bottom:-6px;padding:4px 0;border:0;background:none;color:inherit;font:inherit;font-weight:700;text-align:left;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.sm-l{margin:8px 0 16px}.sm-l>div{padding:12px 0;border-bottom:1px solid var(--line)}.sm-l dt{font:800 21px/1.15 var(--ft)}.sm-l dt .pr-pb{font-family:var(--f,inherit);font-size:17px}.sm-l dd{margin:6px 0 0;font-size:17px;line-height:1.4}.sm-l .sm-pt{margin-bottom:8px}.sm-l .x-gem{width:20px;height:20px;margin:0 4px 0 0;vertical-align:-3px}
'''
