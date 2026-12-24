# -*- coding: utf-8 -*-
# ================== L'ECLAT DU SITE (commun au hockey et au foot) ==================
# Projecteurs, carte du jour « collection », affiche du soir, pepites en or grave, podiums, confettis au but,
# et (hockey) les meilleurs de la saison : points, buts, passes.
# Le mode fluide et le reglage « mouvements reduits » du telephone gardent tout, sans les animations.
JS = r'''
/* ---------- l'affiche : le match le plus serre du jour, en grand ----------
memes donnees que xMatch (cartes.py), plus : tg le ruban, vs dans le rond (rien = VS), hr l'heure, w la phrase, j [gauche, nul, droite] */
function xAfC(t,z){return '<span class="'+(t.f?'fv':'')+'"><b'+(xLong(t.n,9)?' class="lo"':'')+'>'+esc(t.n)+'</b>'+(t.lo?'<img class="lo" src="'+esc(t.lo)+'" alt="">':'')+'<em>'+t.v+'</em></span>';}
function xAff(o){var p=function(t,k){return '<span class="af-p '+k+'">'+xImg(t.ph,t.logo)+'</span>';},vs=o.vs?String(o.vs):'',n=vs.replace(/<[^>]*>|&[a-z]+;/g,'').length,j=o.j;
return '<button class="x-af'+(o.cl?' '+o.cl:'')+'" '+(o.at||'')+(o.aria?' aria-label="'+esc(o.tg+' : '+o.aria)+'"':'')+' style="--a:'+esc(o.e.c)+';--z:'+esc(o.z.c)+'"><span class="af-t">'+o.tg+'</span><span class="af-s"><i class="a"></i><i class="z"></i>'+p(o.e,'ga')+p(o.z,'dr')+'<i class="r"></i><span class="af-v'+(vs?' t'+(n>4?' l':''):'')+'">'+(vs||'VS')+'</span></span>'+
'<span class="af-b"><span class="af-n">'+xAfC(o.e)+'<i>'+(o.hr||o.m||'')+'</i>'+xAfC(o.z)+'</span>'+(j?'<span class="af-j"><u style="flex:'+j[0]+'"></u>'+(j[1]?'<u class="n" style="flex:'+j[1]+'"></u>':'')+'<u style="flex:'+j[2]+'"></u></span>':'')+(o.w?'<span class="af-w">'+o.w+'</span>':'')+'</span>'+xConf(o)+'</button>';}
/* L : [[% gauche, % droite, deux photos ?]] ou null ; rend le rang du match le plus serre (de preference avec deux photos) */
function xSerre(L){var r=-1,m=1e9;L.forEach(function(z,i){if(!z||isNaN(z[0])||isNaN(z[1]))return;var d=Math.abs(z[0]-z[1])+(z[2]?0:40);if(d<m){m=d;r=i;}});return r;}
function xSerreT(a,z,n,nom){var d=Math.abs(a-z);return d<=3?(z+a>98?'Presque 50-50 : personne n’a l’avantage.':'Très serré : personne n’a l’avantage.'):(n>1?'Le match le plus serré : '+d+' points d’écart.':'Avantage '+esc(nom)+' : '+d+' points d’écart.');}

/* ---------- un but : la lampe et les confettis du club ----------
BUT[match] = le camp qui vient de marquer (e a gauche, z a droite), pendant 7 secondes */
var BUT={},BUTT={};
function butMis(k,c){BUT[k]=c;clearTimeout(BUTT[k]);BUTT[k]=setTimeout(function(){delete BUT[k];prRe();},7000);}
/* hockey : compare les scores d'avant et de maintenant */
function butVu(av,ap){var A={},n=0;(av||[]).forEach(function(m){A[m.ext+'@'+m.dom]=m;});(ap||[]).forEach(function(m){var k=m.ext+'@'+m.dom,a=A[k],e=vEtat(m);if(!a||e!=='L'||!vEtat(a))return;var c=+m.se>+a.se?'e':(+m.sd>+a.sd?'z':'');if(c){butMis(LG+k,c);n++;}});if(n&&navigator.vibrate)try{navigator.vibrate([120,60,120]);}catch(er){}return n;}
/* toujours les memes confettis pour un but : la page peut se redessiner sans les relancer */
function xConf(o){if(!o.bt||sobre())return '';var g=o.bt==='e',a=esc(g?o.e.c:o.z.c),K=[a,'#fff','#f7c62f',a],h='',r=function(i,k){var x=Math.sin(i*12.9898+k*78.233)*43758.5453;return x-Math.floor(x);};
for(var i=1;i<57;i++)h+='<i style="--l:'+((g?2:54)+r(i,1)*44).toFixed(1)+'%;--v:'+Math.round((r(i,2)-.5)*260)+'px;--u:-'+Math.round(50+r(i,3)*120)+'px;--r:'+Math.round(300+r(i,4)*900)+'deg;--t:'+(1.5+r(i,5)*1.1).toFixed(2)+'s;--d:'+(r(i,6)*.45).toFixed(2)+'s;--k:'+K[i%4]+'"></i>';return '<span class="x-cf" aria-hidden="true">'+h+'</span>';}

/* ---------- la carte du jour suit le doigt (ou la souris) ---------- */
function carteRepos(c){c.classList.remove('dgt');['--rx','--ry','--mx','--my','--gx'].forEach(function(k){c.style.removeProperty(k);});}
document.addEventListener('pointermove',function(e){var t=e.target,c=t&&t.closest&&t.closest('.x-pc');if(!c||sobre())return;var r=c.getBoundingClientRect(),b=function(v){return Math.max(0,Math.min(1,v));},x=b((e.clientX-r.left)/r.width),y=b((e.clientY-r.top)/r.height),s=c.style;c.classList.add('dgt');
s.setProperty('--ry',((x-.5)*26).toFixed(1)+'deg');s.setProperty('--rx',((.5-y)*18).toFixed(1)+'deg');s.setProperty('--mx',Math.round(x*100)+'%');s.setProperty('--my',Math.round(y*100)+'%');s.setProperty('--gx',Math.round(118-x*136)+'%');clearTimeout(c._r);c._r=setTimeout(function(){carteRepos(c);},900);},{passive:true});
['pointerleave','pointercancel'].forEach(function(k){document.addEventListener(k,function(e){var t=e.target,c=t&&t.closest&&t.closest('.x-pc');if(c&&(k!=='pointerleave'||t===c))carteRepos(c);},true);});

/* ---------- les meilleurs de la saison (hockey) : S.poi, S.but, S.pas viennent du serveur ---------- */
var VTOP='p',VTOPS=[['p','Points','poi'],['b','Buts','but'],['a','Passes','pas']];
/* KHL : « Goldobin Nikolai » ou « Tkachyov Vladimir E. », le nom d'abord */
function vTopN(p){var n=String(p.nom||'?').trim(),f=String(p.prenom||'').trim(),i;if(!f&&LG==='khl'&&(i=n.replace(/ \S+\.$/,'').lastIndexOf(' '))>0){f=n.slice(i+1);n=n.slice(0,i);}return [f,n];}
function vTopD(p){return p.b==null||p.a==null?'':p.b+' but'+(p.b>1?'s':'')+', '+p.a+' passe'+(p.a>1?'s':'');}
function vTopH(){var T=VTOPS.filter(function(z){return (S[z[2]]||[]).length;});if(!T.length)return '';var t=T.filter(function(z){return z[0]===VTOP;})[0]||T[0],L=S[t[2]].slice(0,10),
ph=function(p){return [p.photo].filter(Boolean);},at=function(p,i){return 'data-pid="'+esc(String(p.id==null?'':p.id))+'" aria-label="'+esc((i+1)+'. '+vTopN(p).join(' ')+', '+vNom(p.eq)+' : '+p.val+' '+t[1].toLowerCase())+'"';};
return vSeg('cl',t[0],T.map(function(z){return [z[0],z[1]];}),' mty')+(t[0]==='p'?'<p class="x-sub">Points = buts + passes.</p>':'')+
'<ol class="x-top">'+L.slice(0,3).map(function(p,i){var n=vTopN(p),c=doux(vCo(p.eq)),w=xLong(n[1],7)?(xLong(n[1],9)?' class="tl"':' class="lo"'):'';return '<li><button '+at(p,i)+' style="--q:'+c+';--qs:'+fonce(c,clair(c)?.86:.72)+'"><span class="x-fo'+(p.photo&&xTy(p.photo)==='ph'?' ro':'')+'">'+xImg(ph(p),vLo(p.eq))+'</span><u>'+(i+1)+'</u><small>'+(esc(n[0])||'&nbsp;')+'</small><b'+w+'>'+esc(n[1])+'</b><em>'+esc(p.val)+'</em></button></li>';}).join('')+'</ol>'+
(L.length>3?'<ol class="mul x-tl">'+L.slice(3).map(function(p,i){var n=vTopN(p),d=t[0]==='p'?vTopD(p):'';return '<li><button class="mli" '+at(p,i+3)+'><i>'+(i+4)+'</i>'+xAv(ph(p),vLo(p.eq),doux(vCo(p.eq)))+'<span class="mtx"><b>'+esc((n[0]+' '+n[1]).trim())+'</b><small>'+esc(vCourt(p.eq))+(d?'<br>'+d:'')+'</small></span><span class="mpc">'+esc(p.val)+'</span></button></li>';}).join('')+'</ol>':'');}
function vTops(){var h=vTopH();return h?'<h2>Les meilleurs de la saison</h2><div id="tops">'+typo(h)+'</div>':'';}
document.addEventListener('click',function(e){var b=e.target&&e.target.closest&&e.target.closest('[data-cl]'),d=document.getElementById('tops');if(!b||!d)return;VTOP=b.getAttribute('data-cl');d.innerHTML=typo(withLg(LG,vTopH));arrive(d,'anim');var o=d.querySelector('[data-cl].on');if(o)try{o.focus({preventScroll:true});}catch(er){}});
'''

CSS = r'''
.x-oi{--etl:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%3E%3Cpath d='M20 0c1.5 13 5 17.5 20 20-15 2.5-18.5 7-20 20-1.5-13-5-17.5-20-20C15 17.5 18.5 13 20 0z' fill='%23fff'/%3E%3C/svg%3E")}
/* 1. les tribunes : deux projecteurs qui se croisent */
:root .x-tri::before,:root .x-tri::after{content:"";position:absolute;inset:0;pointer-events:none;background:conic-gradient(from 145deg at 16% -14%,#fff0 0 14deg,#ffffff80 19deg,#fff0 27deg 40deg,#ffffff33 45deg,#fff0 52deg);animation:epro 7s ease-in-out infinite alternate}
:root .x-tri::after{background:conic-gradient(from 162deg at 86% -16%,#fff0 0 8deg,#ffffff47 13deg,#fff0 21deg 32deg,#ffffff73 37deg,#fff0 45deg);animation-delay:-7s}
@keyframes epro{0%{opacity:.2}100%{opacity:1}}
:root .x-hr{z-index:3}
/* la carte du jour : une carte de collection, le cadre et le vernis changent de couleur avec le doigt */
:root .x-pc{transform:perspective(900px) rotate(-3.5deg) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg));transition:transform .35s ease-out;touch-action:pan-y}
:root .x-pc::before{background:linear-gradient(135deg,#fff,#d6e2ea 45%,#fff)}
:root .cj-f{background:linear-gradient(125deg,#8fe3ff,#fff 14%,#ffbdf0 28%,#fff3a6 42%,#fff 52%,#a9ffd2 64%,#a5c4ff 80%,#ffd0f5);background-size:220% 220%;background-position:var(--mx,30%) var(--my,30%);box-shadow:0 14px 30px #0f1b2d73,0 0 0 1px #0f1b2d1f}
:root .cj-f .x-fe{height:276px;box-shadow:0 0 0 1.5px #fff}
:root .cj-f::before{content:"";position:absolute;z-index:1;left:7px;right:7px;bottom:7px;height:86px;border-radius:0 0 10px 10px;background:#fff}
:root .cj-f .x-ru,:root .cj-f .x-cn{z-index:3}
:root .cj-f::after{content:"";position:absolute;z-index:2;inset:7px;border-radius:10px;pointer-events:none;background:linear-gradient(112deg,#fff0 40%,#ff8be066 45%,#fff0a066 48%,#ffffff94 50%,#8dffc566 52%,#8fd0ff66 55%,#fff0 60%);background-size:320% 100%;background-position:var(--gx,115%) 0;mix-blend-mode:screen;animation:evern 6.5s ease-in-out infinite}
:root .x-pc.dgt .cj-f::after{animation:none}
@keyframes evern{0%,45%{background-position:118% 0}85%,100%{background-position:-18% 0}}
:root .x-dd b{text-shadow:0 3px 0 #00000026}
/* 2. l'affiche du soir */
:root .x-af{position:relative;display:block;width:100%;margin:14px 0 30px;padding:0;border:0;border-radius:22px;background:#fff;color:var(--fg);text-align:left;box-shadow:0 0 0 2px var(--enc),0 9px 0 1px #0f1b2d26,0 18px 30px #0f1b2d33}
.af-s{position:relative;display:block;height:228px;overflow:hidden;border-radius:20px 20px 0 0;isolation:isolate}
.af-s>i{position:absolute;inset:0}
.af-s .a{background:repeating-conic-gradient(from 4deg at 26% 92%,#ffffff24 0 7deg,#fff0 7deg 15deg),radial-gradient(circle at 26% 80%,#ffffff66,#fff0 62%),var(--a);clip-path:polygon(0 0,61% 0,41% 100%,0 100%)}
.af-s .z{background:repeating-conic-gradient(from 4deg at 74% 92%,#ffffff24 0 7deg,#fff0 7deg 15deg),radial-gradient(circle at 74% 80%,#ffffff66,#fff0 62%),var(--z);clip-path:polygon(61% 0,100% 0,100% 100%,41% 100%)}
.af-s .r{z-index:3;background:#fff;clip-path:polygon(calc(61% - 5px) 0,calc(61% + 5px) 0,calc(41% + 5px) 100%,calc(41% - 5px) 100%)}
.af-s img{position:absolute;z-index:2;bottom:0;max-width:none;object-fit:contain;object-position:50% 100%}
.af-s img.de{width:214px;height:214px}.af-s .ga img.de{left:-12px}.af-s .dr img.de{right:-12px}
.af-p{position:absolute;inset:0;z-index:2}.af-p.ga{clip-path:polygon(0 0,61% 0,41% 100%,0 100%)}.af-p.dr{clip-path:polygon(61% 0,100% 0,100% 100%,41% 100%)}
.af-s img.ph{top:0;bottom:auto;width:62%;height:auto}.af-s .ga img.ph{left:-4%}.af-s .dr img.ph{right:-2%}
.af-s:has(img.ph)::after{content:"";position:absolute;z-index:2;inset:55% 0 0;background:linear-gradient(90deg,var(--a) 0 44%,var(--z) 56%);-webkit-mask:linear-gradient(#0000,#000);mask:linear-gradient(#0000,#000);opacity:.72}
.af-s img.ec{width:112px;height:112px;bottom:46px;padding:16px;border-radius:50%;background:#fff}.af-s .ga img.ec{left:22px}.af-s .dr img.ec{right:22px}
.af-t{position:absolute;z-index:5;left:-6px;top:14px;padding:7px 20px 7px 14px;background:var(--jau);color:#17120a;font:900 21px/.95 var(--ft);text-transform:uppercase;clip-path:polygon(0 0,100% 0,calc(100% - 10px) 50%,100% 100%,0 100%)}
.af-v{position:absolute;z-index:4;left:45.2%;top:79%;display:grid;place-items:center;width:74px;height:74px;margin:-37px 0 0 -37px;border-radius:50%;background:radial-gradient(circle at 38% 26%,#56616b,var(--pal) 62%);color:#fff;font:900 34px/1 var(--ft);letter-spacing:-.02em;box-shadow:0 0 0 5px #fff,0 6px 0 5px #0000002e,0 0 34px 10px #ffffff80;animation:evs 2.6s ease-in-out infinite}
@keyframes evs{50%{scale:1.08}}
.fb .af-v{background:radial-gradient(circle at 38% 26%,#fff,#e8eef2 70%);color:#0f1b2d;box-shadow:0 0 0 5px #0f1b2d,0 6px 0 5px #0000002e,0 0 34px 10px #ffffff80}
.af-b{display:block;padding:12px 14px 14px}
.af-n{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:8px;align-items:center}.af-n>span{display:grid;grid-template-columns:42px minmax(0,1fr);column-gap:9px;align-items:center}.af-n>span:last-child{grid-template-columns:minmax(0,1fr) 42px}.af-n>span b{grid-column:1/-1;grid-row:1;margin-bottom:5px}.af-n img.lo{grid-row:2;width:42px;height:42px;object-fit:contain}.af-n>span:last-child img.lo{grid-column:2}.af-n em{grid-row:2}.af-n>span:last-child em{grid-column:1;text-align:right}.af-n b{display:block;font:900 20px/.95 var(--ft);text-transform:uppercase;overflow-wrap:anywhere}.af-n em{display:block;margin-top:3px;font:900 38px/.9 var(--ft)}.af-n em small{font-size:.6em}.af-n span:last-child{text-align:right}.af-n i{font-style:normal;font-size:18px;font-weight:800;text-align:center;line-height:1.1}
.af-j{position:relative;display:flex;gap:4px;height:12px;margin-top:12px}.af-j u{display:block;border-radius:6px;background:var(--a);box-shadow:inset 0 0 0 1px #0f1b2d47}.af-j u+u{background:var(--z)}.af-j u.n{background:#b9c6d0}.af-j u+u.n+u{background:var(--z)}
.af-w{display:block;margin-top:9px;font-size:16px;font-weight:600;line-height:1.3;text-align:center}
/* l'arrivee : les deux joueurs entrent chacun de son cote, le VS claque */
.anim .af-p img{animation:eafg .6s cubic-bezier(.2,1.1,.35,1) both .15s}.anim .af-p.dr img{animation-name:eafd}@keyframes eafg{from{transform:translateX(-110%)}}@keyframes eafd{from{transform:translateX(110%)}}
.anim .af-v{animation:eafv .45s cubic-bezier(.3,1.7,.5,1) both .55s}@keyframes eafv{from{scale:3;opacity:0}}
.anim .af-j u{animation:eafj .7s cubic-bezier(.2,.9,.3,1) both .5s}@keyframes eafj{from{flex:0}}
/* 3. les patinoires et les terrains : lignes, vernis, joueurs plus grands */
:root .x-pt::after{content:"";position:absolute;inset:0;border-radius:inherit;background:linear-gradient(#ffffff4d,#fff0 34%,#0000 62%,#00000030),radial-gradient(circle at 25% 50%,#0000 24px,#ffffff66 25px 27px,#0000 28px),radial-gradient(circle at 75% 50%,#0000 24px,#ffffff66 25px 27px,#0000 28px)}
:root .fb .x-pt::after{background:linear-gradient(#ffffff40,#fff0 34%,#0000 62%,#0000002b)}
:root .x-ma:not(.xg) .x-vi img.de[src*="nhle.com"]{width:144px;height:144px}
:root .x-vi img.de,:root .af-s img.de,:root .x-om img.de{filter:drop-shadow(2px 0 0 #fff) drop-shadow(-2px 0 0 #fff) drop-shadow(0 -2px 0 #fff) drop-shadow(0 3px 5px #0f1b2d66)}
:root .x-vi img.ph{border-width:3px;box-shadow:0 0 0 1.5px #0f1b2d,0 6px 12px #0f1b2d66}
/* 4. les pepites : or grave, rayons derriere le joueur, etincelles */
:root .x-or{background:linear-gradient(112deg,#fff0a8,#ffc727 22%,#fff3b3 34%,#e79a08 58%,#ffe27a 74%,#d98a00);box-shadow:0 6px 0 #a56a0066,0 12px 22px #a56a0047,0 0 0 1px #a56a0055}
:root .x-oi{overflow:visible;border-radius:12px;background:repeating-radial-gradient(circle at 78% 60%,#fff0 0 8px,#ffffff38 8px 9.5px),linear-gradient(112deg,#ffd95a,#f7b81f 42%,#ffe07a 60%,#f0a818)}
:root .x-om::before{content:"";position:absolute;right:-2px;bottom:0;width:176px;height:176px;background:repeating-conic-gradient(from 0deg at 50% 50%,#ffffffb3 0 7deg,#fff0 7deg 18deg);-webkit-mask:radial-gradient(circle,#000 20%,#0000 68%);mask:radial-gradient(circle,#000 20%,#0000 68%);animation:erot 26s linear infinite}
@keyframes erot{to{rotate:360deg}}
:root .x-oi::before{content:"";position:absolute;z-index:3;inset:-8px;pointer-events:none;background:var(--etl) 96% 3%/22px no-repeat,var(--etl) 52% 88%/14px no-repeat,var(--etl) 60% 12%/12px no-repeat;filter:drop-shadow(0 0 3px #fff);animation:eeti 2.8s ease-in-out infinite;animation-delay:calc(var(--n,0)*-.700s)}
@keyframes eeti{0%,100%{opacity:.15;scale:.985}50%{opacity:1;scale:1}}
:root .x-ot em{color:#7a1f00;text-shadow:0 1px 0 #fff6cf}
:root .x-om img.ph{border-width:5px;box-shadow:0 0 0 1.5px #a56a00,0 8px 16px #6b440080}
/* 5. les joueurs : le podium */
:root .pod>li:nth-child(-n+3) .mjo::before{content:"1";position:absolute;z-index:3;left:-7px;top:-9px;display:grid;place-items:center;width:38px;height:38px;border-radius:50%;background:radial-gradient(circle at 34% 26%,#fff6c4,#f7c62f 45%,#c98a00);color:#3b2600;font:900 23px/1 var(--ft);box-shadow:0 0 0 3px #fff,0 4px 7px #0f1b2d59}
:root .pod>li:nth-child(2) .mjo::before{content:"2";background:radial-gradient(circle at 34% 26%,#fff,#c3ced6 45%,#8292a0);color:#1b2733}
:root .pod>li:nth-child(3) .mjo::before{content:"3";background:radial-gradient(circle at 34% 26%,#ffe3c7,#d98d4c 45%,#97531c);color:#331703}
:root .pod>li:first-child .x-jo:not(.ok){box-shadow:0 0 0 3px #f2b01e,0 7px 0 3px #a56a0033}
:root .x-fo::before{background:repeating-conic-gradient(from 0deg at 50% 100%,#ffffff1f 0 7deg,#fff0 7deg 16deg),linear-gradient(104deg,var(--q) 0 62%,var(--qs) 62.3%)}
:root .x-he{background:repeating-conic-gradient(from 0deg at 82% 100%,#ffffff24 0 6deg,#fff0 6deg 14deg),linear-gradient(104deg,var(--q) 0 58%,var(--qs) 58.3%)}
:root .x-he img.ph{border-width:4px;box-shadow:0 0 0 1.5px #0f1b2d,0 8px 16px #0f1b2d59}
/* 6. un but : la lampe et les confettis aux couleurs du club */
.x-cf{position:absolute;z-index:6;inset:-130px -14px -80px;overflow:hidden;pointer-events:none}.x-cf i{position:absolute;left:var(--l);top:56%;width:9px;height:14px;border-radius:2px;background:var(--k);opacity:0;animation:ecx var(--t) linear var(--d) both,ecy var(--t) cubic-bezier(.3,0,.7,1) var(--d) both}.x-cf i:nth-child(3n){width:7px;height:7px;border-radius:50%}
@keyframes ecx{0%{translate:0 0;rotate:0deg;opacity:0}6%,78%{opacity:1}100%{translate:var(--v) 0;rotate:var(--r);opacity:0}}@keyframes ecy{0%{transform:translateY(0);animation-timing-function:cubic-bezier(.1,.7,.3,1)}38%{transform:translateY(var(--u));animation-timing-function:cubic-bezier(.6,0,.9,.6)}100%{transform:translateY(130px)}}
.x-af:active{scale:.99}.af-v.t{font-size:22px;letter-spacing:0}.af-v.t.l{font-size:17px}.af-n i b{font:inherit;text-transform:none}.af-n i .mok,.af-n i .mko{font-size:16px}.af-n b.lo{font-size:18px}.af-n .fv em{color:var(--fg)}
.x-af.dir{box-shadow:0 0 0 3px var(--live),0 9px 0 2px #0f1b2d26,0 18px 30px #0f1b2d33}.x-af.dir .af-t{background:var(--live);color:#fff}.x-af.dir .af-v{outline:3px solid #ff5a50;outline-offset:5px}
.x-af.but{animation:xafb 1.7s ease-out}@keyframes xafb{0%,40%{box-shadow:0 0 0 8px var(--jau),0 0 40px 18px #f7c62f}}.x-af .x-cf{inset:0 0 40px;border-radius:20px}
.af-s img.de:not([src*="nhle.com"]){width:190px;height:190px}.af-s .ga img.de:not([src*="nhle.com"]){left:-8px}.af-s .dr img.de:not([src*="nhle.com"]){right:-8px}

/* 7. les meilleurs de la saison : points, buts, passes. Le podium, puis la liste */
.x-top{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.16fr) minmax(0,1fr);gap:8px;align-items:end;margin:0 0 16px;padding:28px 0 0;list-style:none}.x-top>li:first-child{order:2}.x-top>li:nth-child(2){order:1}.x-top>li:nth-child(3){order:3}
.x-top button{position:relative;display:block;width:100%;padding:6px 6px 12px;border:0;border-radius:15px;background:#fff;color:var(--fg);text-align:center;box-shadow:0 6px 0 #0f1b2d1f}.x-top button:active{scale:.98}.x-top>li:first-child button{box-shadow:0 0 0 3px #f2b01e,0 8px 0 3px #a56a0033}
.x-top .x-fo{height:92px;min-height:0;margin-bottom:26px}.x-top>li:first-child .x-fo{height:122px}
:root .x-top .x-fo img{width:138px;height:138px;margin-left:-69px;filter:drop-shadow(2px 0 0 #fff) drop-shadow(-2px 0 0 #fff) drop-shadow(0 -2px 0 #fff)}:root .x-top>li:first-child .x-fo img{width:168px;height:168px;margin-left:-84px}
:root .x-top .x-fo img:not([src*="nhle.com"]){width:112px;height:112px;margin-left:-56px}:root .x-top>li:first-child .x-fo img:not([src*="nhle.com"]){width:140px;height:140px;margin-left:-70px}
:root .x-top .x-fo img.ph{width:100%;height:100%;margin:0;filter:none}:root .x-top .x-fo img.ec,:root .x-top>li:first-child .x-fo img.ec{bottom:calc(50% - 30px);width:66px;height:66px;margin-left:-33px;padding:10px;filter:none}
.x-top u{position:absolute;z-index:3;left:50%;top:78px;display:grid;place-items:center;width:38px;height:38px;margin-left:-19px;border-radius:50%;background:radial-gradient(circle at 34% 26%,#fff,#c3ced6 45%,#8292a0);color:#1b2733;font:900 23px/1 var(--ft);text-decoration:none;box-shadow:0 0 0 3px #fff,0 4px 7px #0f1b2d59}
.x-top>li:first-child u{top:105px;width:44px;height:44px;margin-left:-22px;background:radial-gradient(circle at 34% 26%,#fff6c4,#f7c62f 45%,#c98a00);color:#3b2600;font-size:27px}.x-top>li:nth-child(3) u{background:radial-gradient(circle at 34% 26%,#ffe3c7,#d98d4c 45%,#97531c);color:#331703}
.x-top small{display:block;overflow:hidden;font-size:16px;line-height:1.15;white-space:nowrap;text-overflow:ellipsis}.x-top b{display:block;margin-top:1px;font:900 21px/.95 var(--ft);text-transform:uppercase}.x-top b.lo{font-size:17px;letter-spacing:-.02em}.x-top b.tl{font-size:16px;letter-spacing:-.04em}.x-top>li:first-child b:not(.lo):not(.tl){font-size:24px}
.x-top em{display:block;margin-top:7px;font:900 38px/.9 var(--ft)}.x-top>li:first-child em{font-size:52px}
.x-tl .mli>i{flex:none;width:23px;font:900 22px/1 var(--ft);text-align:center;color:var(--fg2)}
.anim .x-top>li{animation:xpo .5s cubic-bezier(.2,1.4,.4,1) backwards}.anim .x-top>li:first-child{animation-delay:.18s}.anim .x-top>li:nth-child(2){animation-delay:.09s}
@media (max-width:389px){.af-n em{font-size:33px}.af-n b.lo{font-size:16px;letter-spacing:-.04em}.af-n{gap:4px}.af-n i{font-size:17px}.af-n>span{column-gap:6px}:root .x-ma:not(.xg) .x-vi img.de[src*="nhle.com"]{width:124px;height:124px}.x-top{gap:6px}.x-top button{padding:5px 4px 10px}.x-top b.lo{font-size:16px;letter-spacing:-.04em}.x-top b.tl{letter-spacing:-.065em}}
@media (min-width:600px){.x-afl{grid-column:1/-1}.af-s{height:272px}.af-s img.de{width:258px;height:258px}.af-s .ga img.de{left:9%}.af-s .dr img.de{right:9%}.af-s img.ph{width:46%;-webkit-mask:linear-gradient(90deg,#0000,#000 16% 84%,#0000);mask:linear-gradient(90deg,#0000,#000 16% 84%,#0000)}.af-s .ga img.ph{left:3%}.af-s .dr img.ph{right:3%}.af-s img.ec{width:128px;height:128px}.af-s .ga img.ec{left:17%}.af-s .dr img.ec{right:17%}.af-n b,.af-n b.lo{font-size:26px}.af-n em{font-size:46px}.x-top{gap:16px}.x-top .x-fo{height:112px}.x-top u{top:98px}.x-top>li:first-child .x-fo{height:142px}.x-top>li:first-child u{top:125px}.x-top b{font-size:26px}.x-top b.lo{font-size:22px}.x-top b.tl{font-size:20px}}
/* mode fluide et mouvements reduits : tout reste, sans bouger */
.calme .x-tri::before,.calme .x-tri::after,.calme .cj-f::after,.calme .x-om::before,.calme .x-oi::before,.calme .af-v{animation:none!important}.calme .x-cf{display:none}.calme .cj-f::after{display:none}.calme .x-vi img,.calme .af-s img,.calme .x-om img,.calme .x-fo img{filter:none!important}
@media (prefers-reduced-motion:reduce){.x-tri::before,.x-tri::after,.cj-f::after,.x-om::before,.x-oi::before,.af-v,.af-p img,.af-j u,.x-af,.x-cf i,.x-top>li{animation:none!important}}
'''
