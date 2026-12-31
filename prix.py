# -*- coding: utf-8 -*-
# =====================================================================
#  LE JUSTE PRIX  -  ta cote est-elle bien payee ?  (hockey, NBA et foot)
#
#  1. Dans « Mon ticket » : le juste prix (1 / la chance du ticket) a cote de
#     la cote du site de paris, que l'on peut changer. Le site dit si elle est
#     bien payee : pour 100 euros joues, combien il en revient en moyenne.
#     La chance du ticket ne vient toujours JAMAIS de la cote (panier.py).
#  2. Quels paris paient le mieux ? Pour chaque genre de pari (un but, une
#     passe, un point...), la moyenne de « chance x vraie cote » sur TOUS les
#     joueurs du soir (resume). Seulement de vraies cotes, jamais d'estimees.
#  On ne promet jamais de gagner : meme bien paye, un pari peut rater.
#  Utilise par page.py, foot_page.py, serveur.py, foot_serveur.py, nba_pronos.py.
# =====================================================================

MINI = 12        # vraies cotes d'un genre de pari, au moins, pour en parler
TOTAL = 40       # et en tout

def resume(L, nm):
    """L : [(genre de pari, chance entre 0 et 1, vraie cote)], nm : nombre de matchs.
    -> {"n": cotes, "m": matchs, "L": [[genre, ce que rendent 100 euros, cotes], ...]}, le mieux paye d'abord. None s'il n'y en a pas assez."""
    T = {}
    for k, p, c in L:
        try: p = float(p); c = float(c)
        except (TypeError, ValueError): continue
        if not 0 < p < 1 or not 1 < c <= 1000: continue
        z = T.setdefault(k, [0, 0.0]); z[0] += 1; z[1] += p * c
    G = sorted(([k, int(round(100 * s / n)), n] for k, (n, s) in T.items() if n >= MINI), key=lambda g: (-g[1], -g[2], g[0]))
    n = sum(g[2] for g in G)
    return {"n": n, "m": int(nm), "L": G} if len(G) > 1 and n >= TOTAL else None

JS = r'''
/* ===== le juste prix ===== */
/* la cote que tu mets toi-meme vaut pour CES paris-la : un pari de plus ou de moins, et celle du site revient */
function pxK(L){return L.map(function(x){return x.id;}).sort().join(' ');}
function pxQ(){var q=PN.ct;return q&&+q.c>1&&q.k===pxK(PN.L)?+q.c:0;}
/* mon ticket en cours. c : ta cote si tu l'as mise (ct), sinon celle du site (cs) ; ub : que de vraies cotes, aucune estimee */
function pnMoi(){var T=pnTot(PN.L),q=pxQ();T.cs=T.c;T.ct=q;if(q)T.c=q;T.ub=PN.L.every(function(x){return x.ub;});return T;}
function pxMet(c){PN.ct={k:pxK(PN.L),c:Math.round(Math.max(1.01,Math.min(99999,c))*100)/100};pnMet();}
/* + et - : des pas de plus en plus grands, vers des cotes rondes */
function pxPas(c,s){var p=c<3?.05:(c<6?.1:(c<15?.5:(c<50?1:(c<200?5:(c<1000?10:100))))),n=s>0?Math.floor(c/p+1e-6)+1:Math.ceil(c/p-1e-6)-1;return Math.max(1.01,Math.round(n*p*100)/100);}
function pxNb(c){return c<100?prC(c):String(Math.round(c));}
/* a partir de quelle cote c'est bien paye : le meme seuil que pour les pronos du site (PRPAY) */
function pxSeuil(p){return Math.ceil(102.5/p-1e-7)/100;}
/* le verdict : [sa couleur, son texte]. Une cote estimee par le site ne prouve rien : on demande la vraie */
function pxVd(T){var g=Math.round(100*T.c*T.p),h='Pour 100&nbsp;€ joués, il en revient '+g+' en moyenne';
if(!T.ct&&!T.ub)return ['','<b>Et sur ton site ?</b><p>'+(T.c<99999?'Mets sa cote ici. Elle est':'Ce ticket est')+' bien payé'+(T.c<99999?'e':'')+' à partir de '+pnC(pxSeuil(T.p))+'.</p>'];
if(g>=150)return ['c','<b>Très haute</b><p>C’est bien plus que le juste prix. Vérifie la cote, et que ce sont les mêmes paris.</p>'];
if(g>=103)return ['d','<b>Bien payée</b><p>'+h+', si les % du site sont justes. Petite mise quand même : ça peut rater.</p>'];
return g>=95?['c','<b>Correcte</b><p>'+h+'.</p>']:(g>=75?['b','<b>Un peu basse</b><p>'+h+'.</p>']:['a','<b>Trop basse</b><p>'+h+'.'+(T.n>3?' Plus il y a de paris, plus le site de paris garde.':'')+'</p>']);}
/* d'ou vient la cote affichee */
function pxSrc(T){if(T.ct)return 'C’est ta cote. PépiStat avait mis '+pnC(T.cs)+'. <button class="px-r" data-pxr="1">La remettre</button>';
return T.ub?(T.mm?'Cote estimée':'Cote Unibet')+' : mets celle de ton site.':'Cote estimée par PépiStat.';}
function pxHtml(T){var v=pxVd(T);return '<div class="px"><div class="px-2"><div><small>Le juste prix</small><b class="px-j">'+pnC(1/Math.max(T.p,1e-12))+'</b></div><div><small>La cote de ton site</small>'+
(T.c>=99999?'<b class="px-j">'+pnC(T.c)+'</b>':'<span class="px-c"><button data-pxm="-1" aria-label="Baisser la cote">&minus;</button><input id="pxco" inputmode="decimal" autocomplete="off" enterkeyhint="done" aria-label="La cote de ton site de paris" value="'+pxNb(T.c)+'"'+(T.c>=100?' class="l"':'')+'><button data-pxm="1" aria-label="Monter la cote">+</button></span>')+
'</div></div><div class="px-v '+v[0]+'" aria-live="polite">'+v[1]+'</div><p class="mg px-s">'+pxSrc(T)+'</p>'+(pxR(PRO)?'<button class="px-l" data-pxb="t">Quels paris paient le mieux ?</button>':'')+'</div>';}
/* la cote a change : le verdict, le gain et la barre suivent sans redessiner la fenetre (le clavier reste ouvert) */
function pxMaj(f){var d=document.querySelector('#feu .px'),T,v,e,i;if(!d)return;T=pnMoi();v=pxVd(T);e=d.querySelector('.px-v');e.className='px-v '+v[0];e.innerHTML=typo(v[1]);d.querySelector('.px-s').innerHTML=typo(pxSrc(T));
i=document.getElementById('pxco');if(i){if(f||i!==document.activeElement)i.value=pxNb(T.c);i.classList.toggle('l',T.c>=100);}pnGain();pnBar();}

/* ---------- quels paris paient le mieux ? ---------- */
/* P.rt : la moyenne de toutes les vraies cotes du soir (serveur). Rien en KHL, en Liiga et en Ligue Magnus : pas de vraies cotes de joueurs */
function pxR(P){var R=P&&P.ok&&P.rt;return R&&R.L&&R.L.length>1?R:null;}
function pxNom(k){return (LG==='tennis'&&!XF?{v:'La victoire',t1:'Au moins un set',t0:'Sans perdre un set',tu:'Le 1er set',td:'Un set décisif',tn:'Pas de set décisif',g:'Plus de jeux',h:'Moins de jeux'}:XF?{b:'Un but',a:'Une passe',d:'But ou passe','2':'2 buts ou +',v:'Le résultat'}:(LG==='nba'?{p:'Points',b:'Rebonds',a:'Passes','2':'À 3 points',v:'La victoire'}:{b:'Un but',a:'Une passe',p:'Un point','2':'2 points ou +',v:'La victoire'}))[k]||k;}
function pxOu(P){return prSoir(P)+(XF?' au foot':LG==='tennis'?' au tennis':' en '+(LG==='nhl'?'NHL':esc(ligNom())));}
function pxBa(P){var R=pxR(P);return '<b class="px-t">Pour 100 € joués '+pxOu(P)+', il en revient environ…</b><ul class="px-b">'+R.L.map(function(z){return '<li><span>'+pxNom(z[0])+'</span><i><u style="width:'+Math.max(2,Math.min(100,z[1]))+'%"></u></i><b>'+z[1]+' €</b></li>';}).join('')+'</ul><p>Calculé avec les % du site et '+R.n+' vraies cotes de '+R.m+'&nbsp;match'+(R.m>1?'s':'')+'.</p><p>Ça ne fait pas gagner à coup sûr. Mais à chance égale, autant prendre le pari le mieux payé.</p>';}
/* dans Pronos, Securite : la carte. Sous le tableau : une ligne, qui ouvre la fenetre */
function pxCarte(P){return pxR(P)?'<div class="card px-g">'+pxBa(P)+'</div>':'';}
function pxLigne(P){var R=pxR(P),z=R&&R.L[0];return z?'<ul class="mul px-u">'+vLi('data-pxb="p"','','Quels paris paient le mieux ?',pxNom(z[0])+' : '+z[1]+' € rendus pour 100 € joués')+'</ul>':'';}
function pxFeu(d){if(!pxR(PRO))return;feu(vHd('Quels paris paient le mieux ?')+'<div class="px-g">'+pxBa(PRO)+'</div>'+(d==='t'&&PN.L.length?'<div class="mac"><button class="mbt p" data-pno="1">Revenir à mon ticket</button></div>':''),'Quels paris paient le mieux ?');}

/* ---------- ce qu'on touche ---------- */
document.addEventListener('click',function(e){var t=e.target,b;if(!t||!t.closest)return;
if((b=t.closest('[data-pxm]'))){pxMet(pxPas(pnMoi().c,+b.getAttribute('data-pxm')));pxMaj(1);}
else if(t.closest('[data-pxr]')){delete PN.ct;pnMet();pxMaj(1);}
else if((b=t.closest('[data-pxb]')))pxFeu(b.getAttribute('data-pxb'));
else return;e.stopPropagation();e.preventDefault();},true);
document.addEventListener('input',function(e){if(!e.target||e.target.id!=='pxco')return;var v=caNb(e.target.value);if(v>1&&v<99999){pxMet(v);pxMaj();}});
document.addEventListener('focusin',function(e){var i=e.target;if(i&&i.id==='pxco')setTimeout(function(){try{i.select();}catch(er){}},0);});
document.addEventListener('focusout',function(e){if(e.target&&e.target.id==='pxco')pxMaj(1);});
document.addEventListener('keydown',function(e){if(e.key==='Enter'&&e.target&&e.target.id==='pxco')e.target.blur();});
'''

CSS = r'''
/* ---------- le juste prix ---------- */
.px{margin-top:16px}.px-2{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px}.px-2>div{padding:12px 10px 13px;border-radius:16px;background:var(--panel2);text-align:center}.px-2 small{display:block;font-size:16px;line-height:1.2;color:var(--muted);white-space:nowrap}
.px-j{display:block;margin-top:8px;font:900 33px/46px var(--ft);white-space:nowrap}.px-c{display:flex;align-items:center;justify-content:center;gap:6px;margin-top:8px}
.px-c button{flex:none;width:46px;height:46px;padding:0;border:0;border-radius:12px;background:#fff;color:var(--fg);font-size:26px;font-weight:700;line-height:1}.px-c button:active{background:var(--jau)}
.px-c input{width:72px;height:46px;padding:0;border:0;border-bottom:2px solid var(--fg);border-radius:0;background:none;color:var(--fg);font:900 33px/1 var(--ft);text-align:center}.px-c input.l{font-size:26px}
.px-v{margin-top:8px;padding:13px 16px 14px;border-radius:16px;background:var(--panel2);color:var(--fg);transition:background .25s,color .25s}.px-v b{display:block;font:900 25px/1 var(--ft);text-transform:uppercase}.px-v p{margin:5px 0 0;font-size:17px;line-height:1.35;color:var(--fg)}
.px-v.a{background:#fde1e2;color:#96101a}.px-v.b{background:#ffe6d2;color:#7a3300}.px-v.c{background:#fff3cf;color:#6b4a00}.px-v.d{background:#e3f3ea;color:#0a5c34}
.mfeu .px-s{margin:9px 0 0}.px-r,.px-l{padding:0;border:0;background:none;color:var(--acc2);font:inherit;font-weight:700;text-decoration:underline;text-underline-offset:3px;cursor:pointer}.px-r{min-height:32px}.px-l{display:block;min-height:46px;font-size:17px;text-align:left}
.pn-m.d{grid-template-columns:1fr 1fr}
/* le graphique : la barre entiere, c'est 100 euros ; ce qui manque, le site de paris le garde */
.px-g p{margin:12px 0 0;font-size:16px;line-height:1.4;color:var(--muted)}.px-g p+p{margin-top:6px}.px-t{display:block;font-size:18px;font-weight:700;line-height:1.3;text-wrap:balance}
.px-b{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:12px;align-items:center;margin:16px 0 0;padding:0;list-style:none}.px-b li{display:contents}.px-b span{font-size:17px;font-weight:600;line-height:1.2;white-space:nowrap}.px-b b{font:900 23px/1 var(--ft);text-align:right;white-space:nowrap}
.px-b i{display:block;height:16px;border-radius:0 4px 4px 0;background:var(--panel3);overflow:hidden}.px-b u{display:block;height:100%;border-radius:0 4px 4px 0;background:var(--acc);transform-origin:0 50%}.mfeu .px-b u{animation:pxb .6s cubic-bezier(.2,.8,.3,1)}@keyframes pxb{from{transform:scaleX(0)}}
.px-u{margin:20px 0 0}
@media (max-width:389px){.px-2>div{padding:12px 7px 13px}.px-c{gap:3px}.px-c button{width:44px}.px-c input{width:66px}}
@media (prefers-reduced-motion:reduce){.mfeu .px-b u{animation:none}.px-v{transition:none}}.calme .px-b u{animation:none}
'''
