# -*- coding: utf-8 -*-
# =====================================================================
#  MON BUDGET  (hockey, NBA et foot)
#
#  Dans « Bilan », sous « Mes vrais paris » : la personne decide combien elle
#  peut perdre dans le mois sans que ca la gene. Le site compte ce qu'il lui
#  reste, avec les paris qu'elle note, et il montre ou part son argent (un
#  point, un but, les gros tickets...).
#
#  Ce qu'il reste = le budget - ce qui est perdu ce mois-ci - les mises des
#  paris en attente. Gagner ne fait jamais monter le reste au-dessus du budget.
#  Le budget est une ligne a part du carnet : {i:'budget', x:1, bu:50}. Il suit
#  donc le carnet (ce telephone, et le compte si la personne en a un).
#  Ce fichier est utilise par page.py et foot_page.py ; le serveur ne fait que
#  garder la ligne (propre() dans carnet.py).
# =====================================================================

JS = r'''
/* ===== mon budget du mois ===== */
/* BU.o : on est en train de choisir ; BU.v : le montant affiche */
var BU={o:0,v:20},BUQ=[5,10,15,20,30,40,50,75,100,150,200,300,400,500,750,1000,1500,2000];
/* les genres de paris : [cle, son nom, « tu perds surtout sur ... »] */
var BUG=[['p','Un point','les points'],['b','Un but','les buteurs'],['a','Une passe','les passeurs'],['d','But ou passe','les paris « but ou passe »'],['2','2 points ou plus','les paris « 2 points ou plus »'],['2f','2 buts ou plus','les paris « 2 buts ou plus »'],['db','L’un des deux marque','les paris à deux buteurs'],['eq','Une équipe','les équipes'],['n','Basket','le basket'],['te','Tennis','le tennis'],['t2','Tickets de 2 paris','les tickets de 2 paris'],['t3','Tickets de 3 et 4 paris','les tickets de 3 et 4 paris'],['t5','Tickets de 5 paris et plus','les gros tickets'],['m','Paris écrits à la main','']];
function buG(b){var n=(b.ks||[]).length,m,k;if(!n&&(m=/^Ticket (\d+) (?:paris|joueurs)/.exec(b.n||'')))n=+m[1];if(!n)return 'm';if(n>1)return n>4?'t5':(n>2?'t3':'t2');k=b.ks[0].split('#')[0].split('|');if(b.lg==='tennis')return 'te';
if(/^eq:/.test(k[1])||/^(v|dc|n|e|vn)$/.test(k[2]))return 'eq';if(b.lg==='nba')return 'n';if(/^db/.test(k[2]))return 'db';if(k[2]==='2')return b.s==='f'?'2f':'2';return /^[bapd]$/.test(k[2])?k[2]:'m';}
function buE(){var b=CA.b.filter(function(z){return z.i==='budget';})[0];return b&&+b.bu>0?+b.bu:0;}
function buMs(n){var d=new Date();return new Date(d.getFullYear(),d.getMonth()+(n||0),1).toLocaleDateString('fr-FR',{month:'long'});}
function buDe(m){return (/^[aeiouéâ]/i.test(m)?'d’':'de ')+m;}
/* ou en est le mois : B le budget, p perdu, a mises en attente, r ce qu'il reste (moins de 0 : depasse) */
function buEtat(){var mo=caJour().slice(0,7),M=caVis().filter(function(b){return String(b.d).slice(0,7)===mo;}),T=caTot(M),B=buE(),p=Math.max(0,-Math.round(100*T.g)/100);return {B:B,T:T,M:M,p:p,a:T.am,r:Math.round(100*(B-p-T.am))/100};}
/* ou part l'argent : le mois s'il a assez de paris termines, sinon depuis le debut */
function buArg(M){var f=function(b){return b.r==='g'||b.r==='p';},L=M.filter(f),mois=L.length>=3,D={},O;if(!mois)L=caVis().filter(f);L.forEach(function(b){var k=buG(b),z=D[k]||(D[k]={k:k,n:0,ok:0,g:0});z.n++;z.g+=caGain(b);if(b.r==='g')z.ok++;});
O=Object.keys(D).map(function(k){return D[k];}).sort(function(a,b){return Math.abs(b.g)-Math.abs(a.g);});return {mois:mois,L:O,n:L.length};}
/* le point faible : la ou part au moins 40 % de ce qui est perdu, avec 2 paris ou plus */
function buPire(A){var s=0,w=null;A.L.forEach(function(z){if(z.g<0){s-=z.g;if(!w||z.g<w.g)w=z;}});return w&&A.L.length>1&&w.k!=='m'&&w.n>1&&-w.g>=1&&-w.g>=.4*s?w:null;}
function buNom(k,i){return BUG.filter(function(z){return z[0]===k;})[0][i];}
function buEu(v){return pnEu(Math.round(100*v)/100);}
function buArgent(M){var A=buArg(M),w=buPire(A);if(!A.n)return '';var L=A.L.slice(0,5).sort(function(a,b){return b.g-a.g;});
return '<h3 class="bu-h">Où part ton argent</h3><p class="mg">'+(A.mois?'En '+buMs():'Depuis le début')+'</p><ul class="bu-a">'+L.map(function(z){var g=Math.round(100*z.g)/100;return '<li><span><b>'+esc(buNom(z.k,1))+'</b><small>'+z.ok+' passé'+(z.ok>1?'s':'')+' sur '+z.n+'</small></span><strong class="'+(g>0?'mok':(g<0?'mko':''))+'">'+(g>0?'+':(g<0?'&minus;':''))+buEu(Math.abs(g))+'</strong></li>';}).join('')+'</ul>'+
(w?'<div class="px-v c"><b>Le point faible</b><p>'+(A.mois?'Ce mois-ci':'Jusqu’ici')+', tu perds surtout sur '+buNom(w.k,2)+'.</p></div>':'');}
function buHtml(){var Z=buEtat(),B=Z.B,h='<h2 id="bu-h">Mon budget '+buDe(buMs())+'</h2><div class="card bu">',q;
if(!B||BU.o){if(!BU.o)BU.v=20;h+='<p class="bu-q">Combien peux-tu perdre ce mois-ci sans que ça te gêne ?</p><div class="px-c bu-c"><button data-bum="-1" aria-label="Baisser le budget">&minus;</button><label><input id="buin" data-garde="1" inputmode="decimal" autocomplete="off" enterkeyhint="done" aria-label="Mon budget du mois, en euros" value="'+axTx(BU.v)+'">€</label><button data-bum="1" aria-label="Monter le budget">+</button></div>'+
'<button class="ca-pl" data-buok="1">Garder ce budget</button>'+(B?'<button class="mbt bu-x" data-buno="1">Ne plus avoir de budget</button>':'<p class="mg">Le site compte ce qu’il te reste, avec les paris que tu notes au-dessus.</p>');}
else{q=Math.max(0,Math.min(100,100*(B-Z.r)/B));h+='<div class="bu-r"><b>'+buEu(Math.max(0,Z.r))+'</b><span>c’est ce qu’il te reste<br>sur '+buEu(B)+'</span></div><div class="bu-j'+(Z.r<=0?' f':'')+'"><i style="width:'+q.toFixed(1)+'%"></i></div>'+
'<p class="mg">'+(Z.p?buEu(Z.p)+' perdus':(Z.T.g>0?'Tu gagnes '+buEu(Z.T.g)+' ce mois-ci':'Rien de perdu ce mois-ci'))+(Z.a?', et '+buEu(Z.a)+' dans des paris en attente':'')+'. <button class="px-r" data-buc="1">Changer mon budget</button></p>'+buVd(Z);}
return h+buArgent(Z.M)+'</div>';}
/* bientot fini, fini, depasse */
function buVd(Z){var d=new Date(),n=new Date(d.getFullYear(),d.getMonth()+1,0).getDate()-d.getDate();
if(Z.r<=0)return '<div class="px-v b"><b>Budget fini</b><p>'+(Z.r<0?'Tu as dépassé de '+buEu(-Z.r)+'. ':'')+'Fais une pause : le prochain commence le 1er '+buMs(1)+'.</p></div><p class="mg">Du mal à t’arrêter ? <a href="tel:0974751313">09&nbsp;74&nbsp;75&nbsp;13&nbsp;13</a>, tous les jours, appel non surtaxé.</p>';
return Z.r<=.2*Z.B?'<div class="px-v c"><b>Bientôt fini</b><p>'+(n>1?'Et il reste '+n+' jours dans le mois.':'Le prochain commence le 1er '+buMs(1)+'.')+'</p></div>':'';}
function buMet(v){var b={i:'budget',x:1};CA.b.forEach(function(z){if(z.i==='budget')b.u=z.u;});if(v>0)b.bu=v;BU.o=0;caPose(b);}
/* sous la mise, quand on note un pari : ce qu'il reste */
function buLigne(v){var Z=buEtat();if(!Z.B)return '';if(Z.r<=0)return 'Ton budget '+buDe(buMs())+' est déjà fini.';return v>Z.r+.001?'C’est plus que ton budget : il te reste '+buEu(Z.r)+' ce mois-ci.':'Il te reste '+buEu(Z.r)+' sur ton budget '+buDe(buMs())+'.';}
/* la reponse de la recherche : « il me reste combien ce mois-ci ? », « ou part mon argent ? » */
function buLoc(o){var Z=buEtat(),A=buArg(Z.M),w=buPire(A),q;if(!Z.B){o.t='Tu n’as pas encore choisi de budget pour le mois.';o.d=['Dans « Bilan », dis combien tu peux perdre : le site compte ce qu’il te reste.'];}
else{o.t=Z.r>0?'Il te reste '+baEu(Z.r)+' sur ton budget de '+baEu(Z.B)+' ce mois-ci.':'Ton budget de '+baEu(Z.B)+' est fini pour ce mois-ci.';o.d=[Z.p?baEu(Z.p)+' perdus'+(Z.a?', et '+baEu(Z.a)+' dans des paris en attente.':'.'):(Z.a?baEu(Z.a)+' dans des paris en attente.':'')].filter(Boolean);}
q=w?(A.mois?'Ce mois-ci':'Jusqu’ici')+', tu perds surtout sur '+buNom(w.k,2)+'.':'';
if(o.ou){if(Z.B)o.d=[o.t];o.t=q||(A.n?'Aucun genre de pari ne te coûte plus que les autres.':'Tu n’as pas encore de vrai pari terminé.');if(!A.n)o.d=['Sous un pari ou un ticket, touche « Je l’ai joué » : le site fait les comptes pour toi.'];}else if(q)o.d.push(q);if(A.n)o.R=A.L.slice(0,5).sort(function(a,b){return b.g-a.g;}).map(function(z){return {n:buNom(z.k,1),t:z.ok+' passé'+(z.ok>1?'s':'')+' sur '+z.n,v:(z.g>0?'+':(z.g<0?'−':''))+baEu(Math.abs(Math.round(100*z.g)/100))};});
o.a=[[Z.B?'Voir mon budget':'Choisir mon budget','nav','bilan']];return o;}
document.addEventListener('click',function(e){var t=e.target,b,f,i,s,v;if(!t||!t.closest)return;
if((b=t.closest('[data-bum]'))){s=+b.getAttribute('data-bum');v=BU.v;if(s>0){for(i=0;i<BUQ.length-1&&BUQ[i]<=v;i++);v=BUQ[i];}else{for(i=BUQ.length-1;i>0&&BUQ[i]>=v;i--);v=BUQ[i];}BU.v=v;if(!BU.o)BU.o=1;f=document.getElementById('buin');if(f)f.value=axTx(v);}
else if(t.closest('[data-buok]')){f=document.getElementById('buin');v=f?caNb(f.value):0;if(!(v>0)||v>100000){if(f)f.focus();return;}buMet(v);}
else if(t.closest('[data-buno]'))buMet(0);
else if(t.closest('[data-buc]')){BU.v=buE()||20;BU.o=1;caRe();}
else return;e.stopPropagation();e.preventDefault();},true);
document.addEventListener('input',function(e){var t=e.target,v,d;if(!t)return;if(t.id==='buin'){v=caNb(t.value);if(v>0){BU.v=v;BU.o=1;}}else if(t.id==='cam'&&(d=document.getElementById('bul')))d.innerHTML=typo(buLigne(caNb(t.value)));});
document.addEventListener('keydown',function(e){if(e.key==='Enter'&&e.target&&e.target.id==='buin'){e.target.blur();var b=document.querySelector('[data-buok]');if(b)b.click();}});
'''

CSS = r'''
/* ---------- mon budget ---------- */
.bu-q{margin:0;font-size:20px;font-weight:700;line-height:1.3;text-wrap:balance}.bu-c{margin:14px 0 2px;gap:10px}.bu-c button{background:var(--panel2)}.bu-c label{display:flex;align-items:center;font-size:22px;font-weight:700}.bu-c input{width:104px}
.bu-r{display:flex;align-items:center;gap:14px;font-size:17px;line-height:1.25}.bu-r b{font:900 50px/.95 var(--ft);white-space:nowrap}.bu-j{height:15px;margin-top:14px;border-radius:9px;background:var(--panel3);overflow:hidden}.bu-j i{display:block;height:100%;border-radius:9px;background:var(--acc);transition:width .6s cubic-bezier(.2,.8,.3,1)}.bu-j.f i{background:var(--bad)}
.bu .mg{margin:10px 0 0}.bu .px-v{margin-top:12px}.bu .bu-x{margin:8px 0 0;background:none;font-weight:600}.bu-h{margin:24px 0 0;font:900 25px/1 var(--ft);text-transform:uppercase}.bu .bu-h+.mg{margin:5px 0 0}
.bu-a{margin:4px 0 0;padding:0;list-style:none}.bu-a li{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:11px 0}.bu-a li+li{border-top:1px solid var(--line)}.bu-a b{display:block;font-size:18px;line-height:1.2}.bu-a small{display:block;margin-top:2px;font-size:16px;color:var(--muted)}.bu-a strong{flex:none;font:900 27px/1 var(--ft);white-space:nowrap}
.bu-l{margin:-4px 0 12px;font-size:16px;line-height:1.35;color:var(--fg)}
@media (prefers-reduced-motion:reduce){.bu-j i{transition:none}}.calme .bu-j i{transition:none}
'''
