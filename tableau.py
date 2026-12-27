# -*- coding: utf-8 -*-
# ================== LE TABLEAU DES JOUEURS ==================
# Une ligne par joueur, et ses chances cote a cote : Buteur, Passeur, Point (Points, Rebonds, Passes en NBA).
# Le meme tableau sert dans Pronos (tous les matchs du jour) et sur la page d'un match, au hockey, en NBA et au foot.
JS = r'''
/* ===== LE TABLEAU DES JOUEURS ===== */
var TBE='',TBN=10,TBT={but:'Buteur',passe:'Passeur',point:'Point',p2:'2 points',dec:'Décisif',dbl:'Doublé'};
function tbTitre(t){return LG==='nba'?t[1]:TBT[t[0]]||t[1];}
function tbMots(){return LG==='nba'?'Le % de chances d’atteindre le nombre écrit dessous.':'<b>Buteur</b> : il marque. <b>Passeur</b> : il donne la passe du but. <b>'+(XF?'Décisif':'Point')+'</b> : l’un des deux.';}
/* couleur d'une case : verte a partir de 60 % (ca passe plus souvent que ca rate), jaune a partir de 35 % */
function tbCoul(v){return v>=60?'v':(v>=35?'j':'g');}
/* z = {p:joueur, eq:equipe, s:petite ligne, e:etat du match, c:ce qu'il a deja fait, at:attributs, g:pepite, no:pas prevu} */
function tbCase(z,t,i){var p=z.p,v=p[t[0]],c=z.c,ok=!!(z.e&&c&&vOk(t[0],c)),k=LG==='nba'&&p.sl?NBI[t[0]]:-1,n=k<0?'':(z.e&&c&&c.jou?c[k]+' sur '+p.sl[k]:p.sl[k]+' ou +');
return '<td class="'+(i>2?'tb4 ':'')+(VTY===t[0]?'on':'')+'"><span class="tb-c '+(ok?'ok':(v==null?'x':(z.e==='F'?'x':tbCoul(v))))+'">'+(ok&&k<0?'<b>&#10003;</b><em>'+(v==null?'':v+'&nbsp;%')+'</em>':'<b>'+(ok?'&#10003;':'')+(v==null?'–':v+'<small>%</small>')+'</b>'+(n?'<em>'+n+'</em>':''))+'</span></td>';}
function tbTab(L,plus){var T=VTYP;return '<div class="card tb-b"><table class="tb"><thead><tr><th class="tb-j" scope="col">Joueur</th>'+T.map(function(t,i){var s=t[0]===VTY;return '<th scope="col" class="'+(i>2?'tb4 ':'')+(s?'on':'')+'"'+(s?' aria-sort="descending"':'')+'><button data-ty="'+t[0]+'">'+tbTitre(t)+'</button></th>';}).join('')+'</tr></thead><tbody>'+
L.map(function(z){if(z.h)return '<tr class="tb-h"><td colspan="'+(T.length+1)+'">'+z.h+'</td></tr>';var a='data-pid="'+esc(String(z.p.id))+'"'+(z.at||'');
return '<tr '+a+'><td class="tb-j"><button '+a+' aria-label="'+esc(z.p.nom+', '+vNom(z.eq))+'">'+vTete2(z.p.id,z.eq)+'<span><b'+(xLong(z.p.nom,9)?' class="lo'+(xLong(z.p.nom,11)?' tl':'')+'"':'')+'>'+xNom2(z.p.nom).replace('<br>',' <br>')+(z.g?' '+GEM:'')+'</b><small>'+(z.s||'')+'</small></span></button></td>'+T.map(function(t,i){return tbCase(z,t,i);}).join('')+'</tr>';}).join('')+'</tbody></table>'+(plus||'')+'</div>';}
function tbLeg(fini){return fini?'<p class="tb-l"><span class="ok">&#10003; Il l’a fait</span></p>':'<p class="tb-l"><span class="v">Bonne chance</span><span class="j">Possible</span><span class="g">Rare</span></p><p class="mg tb-a">Touche un titre pour classer, ou un joueur pour voir le détail.</p>';}
function tbTri(L){if(!VTYP.some(function(t){return t[0]===VTY;}))VTY=VTYP[XF||LG==='nba'?0:2][0];var k=XF?'dec':'point';return L.sort(function(a,b){return (vTv(b.p,VTY)-vTv(a.p,VTY))||((b.p[k]||0)-(a.p[k]||0));});}
/* la petite ligne sous le nom : ce qu'il a fait, s'il risque de ne pas jouer, sinon son equipe */
function tbSous(p,eq,e,c,j,h){if(e&&c&&LG!=='nba'&&(c[0]||c[1]))return '<span class="mok">'+vFait(c)+'</span>';
if(e==='F'&&(LG==='nba'?!(c&&c.jou):p.jou===0||p.off===-1))return 'N’a pas joué';
if(!e&&(p.pj!=null&&p.pj<90||p.tit===0&&p.off!==1))return '<span class="tb-q">Pas sûr de jouer</span>';if(!e&&p.off===0)return '<span class="tb-q">Remplaçant</span>';
return esc(vCourt(eq))+(h?', <span class="tb-n">'+(e==='L'?'en direct':esc(h))+'</span>':'');}

/* ---------- sur la page d'un match ---------- */
function tbEq(a,b){return vSeg('tbe',TBE,[['','Tous'],[a,esc(vCourt(a))],[b,esc(vCourt(b))]],' tb-e');}
function tbFin(n){return n>0&&!VTOUT?'<button class="mpl" data-tout="1">Voir tous les joueurs</button>':'';}
function vJoueurs(a,X){var L=[],A=[],h='<h2>Les joueurs</h2>',f=function(R,T,eq,no){(R||[]).forEach(function(p){if(p[VTY]==null||p.ab||TBE&&TBE!==eq)return;var c=X.c(p);T.push({p:p,eq:eq,e:X.e,c:c,g:X.pe&&X.pe[p.id],s:tbSous(p,eq,X.e,c,X.j)});});};
tbTri([]);[['je','jxe',a.ext],['jd','jxd',a.dom]].forEach(function(z){f(a[z[0]],L,z[2]);f(a[z[1]],A,z[2]);});
if(!L.length&&!TBE)return h+'<p class="mvide">'+(X.j==='h'?'Les % des joueurs n’ont pas été gardés pour ce match.':'Les % des joueurs arrivent un peu avant le match.')+'</p>';
tbTri(L);tbTri(A);var n=L.length+A.length-8;if(!VTOUT)L=L.slice(0,8);else if(A.length)L=L.concat([{h:'Pas prévus pour ce match'}],A);
return h+'<p class="x-sub">'+tbMots()+'</p>'+tbEq(a.ext,a.dom)+tbTab(L,tbFin(n))+tbLeg(X.e==='F');}

/* ---------- dans Pronos : tous les joueurs du prochain jour de match ---------- */
/* le premier jour ou il reste un match a jouer (ou en cours) ; w = le jour suivant n'est pas encore recu */
function tbJour(){var L=vJours().filter(function(j){return j.k!=='h'&&(j.g||[]).length;}),r=null;L.forEach(function(j){if(!r&&j.g.some(function(a){return vEtat(vLv(a,j.k))!=='F';}))r=j;});
return r||(LG==='nhl'&&!AV?null:L[L.length-1])||null;}
function tbJoueurs(j){var R=[],g=j.g.filter(function(a){return vEtat(vLv(a,j.k))!=='F';});(g.length?g:j.g).forEach(function(a){var m=vLv(a,j.k),e=vEtat(m),C=vCompte(a,m,j.k);[['je',a.ext],['jd',a.dom]].forEach(function(z){(a[z[0]]||[]).forEach(function(p){if(p.ab||p[VTY]==null)return;var c=C(p);
R.push({p:p,eq:z[1],e:e,c:c,s:tbSous(p,z[1],e,c,j.k,a.heure)});});});});return R;}
function tbQuand(j){return nuitLg()&&prNuit(j.n)?'Nuit du '+prNuit(j.n):vMaj(dlong(j.n));}
function tbChoix(){return '';}
function tbAttente(){return LG==='nhl'&&!AV||!XF&&!(S&&S.night)?'Chargement des prochains matchs…':'Pas de match prévu pour le moment.';}
function tbProno(){tbTri([]);var j=tbJour(),R=j?tbTri(tbJoueurs(j)):[],P={},n=R.length;vPeps(1).L.forEach(function(o){P[o.id]=1;});
if(!n)return tbChoix()+'<p class="mvide">'+(j?'Les % des joueurs arrivent un peu avant les matchs.':tbAttente())+'</p>';
R=R.slice(0,TBN);R.forEach(function(z){z.g=P[z.p.id];});
return tbChoix()+'<p class="x-sub">'+tbMots()+'</p>'+tbTab(R,n>TBN?'<button class="mpl" data-tbn="1">Voir plus de joueurs</button>':'')+tbLeg();}
/* le bouton de l'accueil */
function tbEntree(){return '<button class="pn-e tb-en" data-tbo="1"><svg class="pn-ic" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4.500" width="18" height="15" rx="2.500"/><path d="M3 9.500h18M3 14.500h18M10 4.500v15"/></svg><span><b>Le tableau des joueurs</b><small>'+(LG==='nba'?'Points, rebonds, passes':(XF?'Buteur, passeur, décisif':'Buteur, passeur, point'))+' : leurs chances</small></span>'+vIc('d')+'</button>';}
document.addEventListener('click',function(e){var t=e.target,b;if(!t||!t.closest)return;
if((b=t.closest('[data-tbe]'))){TBE=b.getAttribute('data-tbe');prRe();return;}
if(t.closest('[data-tbn]')){TBN+=20;prRe();return;}
if(t.closest('[data-tbo]')){VPR='t';TBN=10;navTo('tips');}});
'''
CSS = r"""
/* ===== LE TABLEAU DES JOUEURS ===== */
.tb-b{padding:0 10px 6px;margin-top:14px}.tb{width:100%;border-collapse:separate;border-spacing:0;table-layout:fixed}.tb th,.tb td{padding:0;text-align:center;vertical-align:middle;border:0;background:none}
.tb th{position:sticky;top:var(--top);z-index:3;width:57px;height:52px;background:var(--panel);border-bottom:2px solid var(--fg);font:900 18px/1 var(--ft);text-transform:uppercase;letter-spacing:0;color:var(--fg)}
.tb th:first-child{border-top-left-radius:16px}.tb th:last-child{border-top-right-radius:16px}.tb .tb-j{width:auto;text-align:left}.tb th.tb-j{padding-left:4px}
.tb th button{position:relative;width:100%;height:50px;padding:0;border:0;background:none;color:inherit;font:inherit;text-transform:inherit;letter-spacing:inherit}
.tb th.on button::after{content:"";position:absolute;left:50%;bottom:4px;margin-left:-6px;border:6px solid transparent;border-top-color:currentColor;border-bottom:0}
.tb tbody tr{cursor:pointer}.tb tbody td{border-bottom:1px solid var(--line)}.tb tbody tr:last-child td{border-bottom:0}.tb tbody tr:active{background:var(--panel2)}
.tb td.tb-j button{display:flex;align-items:center;gap:9px;width:100%;min-height:66px;padding:7px 4px 7px 0;border:0;background:none;color:var(--fg);text-align:left}.tb td.tb-j .x-av{flex:none;width:40px;height:40px}
.tb td.tb-j button>span:last-child{min-width:0}.tb td.tb-j b{display:block;font-size:17px;font-weight:700;line-height:1.15;overflow-wrap:break-word}.tb td.tb-j b.lo{font-size:16px;letter-spacing:-.2px}.tb td.tb-j b.tl{font-size:15px;letter-spacing:-.4px}.tb-n{white-space:nowrap}.tb td.tb-j small{display:block;margin-top:2px;font-size:15px;line-height:1.2;color:var(--muted)}
.tb td.tb-j .mok{font-size:15px}.tb-q{color:var(--warn)}
.tb-c{display:flex;flex-direction:column;align-items:center;justify-content:center;width:53px;height:46px;margin:0 auto;border-radius:11px;background:var(--panel2);color:var(--fg2)}
.tb-c b{font:900 23px/1 var(--ft)}.tb-c b small{margin-left:1px;font-size:15px}.tb-c em{margin-top:2px;font-size:15px;font-style:normal;font-weight:600;line-height:1;letter-spacing:-.3px;white-space:nowrap}
.tb-c.v,.tb-l .v::before{background:#bfe8c9;color:#07401f}.tb-c.j,.tb-l .j::before{background:#ffe08a;color:#4a3400}.tb-c.x{background:none;color:var(--muted)}.tb-c.ok{background:var(--ok);color:#fff}
.tb .tb-h td{padding:18px 4px 8px;text-align:left;font-weight:700;color:var(--muted)}.tb .tb-h{cursor:default}.tb4{display:none}
.tb-l{display:flex;flex-wrap:wrap;gap:6px 18px;margin:14px 2px 6px;font-size:16px;font-weight:600}.tb-l span{display:inline-flex;align-items:center;gap:7px}.tb-l span:not(.ok)::before{content:"";width:20px;height:20px;border-radius:6px;box-shadow:inset 0 0 0 1px #0f1b2d2b}.tb-l .g::before{background:var(--panel2)}.tb-l .ok{color:var(--ok)}.tb-a{margin:0 2px 18px}
.tb-b .mpl{margin:8px 0 6px}.pn-e.tb-en{margin:18px 0 4px}.mseg.msp4 button{flex:1 1 auto;padding:0 6px}
@media (max-width:389px){.tb-b{padding:0 6px 6px}.tb th{width:51px;font-size:16px}.tb-c{width:48px}.tb-c b{font-size:21px}.tb td.tb-j button{gap:7px}.tb td.tb-j .x-av{width:34px;height:34px}.tb td.tb-j b{font-size:16px}.tb td.tb-j b.lo{font-size:15px}.tb td.tb-j b.tl{font-size:15px;letter-spacing:-.6px}.tb-c em{letter-spacing:-.6px}}
@media (max-width:349px){.tb-b{padding:0 4px 6px}.tb th{width:47px;font-size:15px}.tb-c{width:45px}.tb td.tb-j .x-av{width:28px;height:28px}.tb td.tb-j button{gap:6px;padding-right:2px}.tb td.tb-j small{letter-spacing:-.3px}.tb-c em{letter-spacing:-.8px}.tb td.tb-j b.tl{font-size:14px}}
@media (min-width:700px){.tb4{display:table-cell}.tb th{width:104px}.tb-c{width:78px}.tb td.tb-j br{display:none}.tb td.tb-j b.lo,.tb td.tb-j b.tl{font-size:17px;letter-spacing:0}.tb tbody tr:hover{background:var(--panel2)}}
"""
