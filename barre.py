# -*- coding: utf-8 -*-
# La barre « Pose ta question », en haut des pages, et l'ecran qui repond : des phrases simples et des cartes a toucher.
# Le serveur comprend et repond (questions.py, reponses.py, lexique.py). Ici : la barre, l'ecran, et ce qui se calcule sur le telephone
# (mon ticket, mes gains) : rien de personnel n'est envoye. Un nom tape montre aussi les fiches, comme avant (page.py, foot_vues.py, jour.py).
FL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20V5M5.500 11.500 12 5l6.500 6.500"/></svg>'
LOUPE = '<svg class="jr-s" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>'
BARRE = '<div class="ba-b" id="bab" hidden><button class="ba-q" data-jrq="1" aria-label="Pose ta question">' + LOUPE + '<span class="ba-x" aria-hidden="true"><i>Pose ta question…</i></span><span class="ba-go">' + FL + '</span></button></div>\n'
_CHAMP = '<input id="q" placeholder="Joueur ou équipe" autocomplete="off" enterkeyhint="search" aria-label="Rechercher">'
_NEUF = '<input id="q" placeholder="Pose ta question…" maxlength="200" autocomplete="off" enterkeyhint="send" aria-label="Ta question, un joueur ou une équipe"><button class="ba-ok ba-go" data-baq="1" aria-label="Demander" hidden>' + FL + '</button>'

def avec_barre(h):
    """La barre dans la page, et le champ de l'ecran de recherche qui devient celui des questions."""
    for a, b in (('<div id="content"', BARRE + '<div id="content"'), (_CHAMP, _NEUF), ('id="sx" role="dialog" aria-modal="true" aria-label="Recherche"', 'id="sx" role="dialog" aria-modal="true" aria-label="Pose ta question"'),
                 ('<div class="sx-dd on" id="sxdd"></div>', '<div class="sx-dd on" id="sxdd"></div><div class="ba-v" id="bav" role="status"></div>'), ('aria-label="Rechercher un joueur ou une équipe"', 'aria-label="Poser une question, chercher un joueur ou une équipe"')):
        if h.count(a) != 1: raise SystemExit("barre.py : introuvable dans la page : " + a[:60])
        h = h.replace(a, b)
    return h

JS = r'''
/* ===== LA BARRE : pose ta question, le site repond ===== */
/* L : les questions posees, la derniere en premier {k numero, q question, r reponse (rien : elle arrive), t quand, v deja vue} ; c : de quoi on parle ; ex : des exemples du soir, par ligue */
var BA={L:[],n:0,c:null,t:0,p:'',ex:{}},BAX=0,BAK='';
function baE(i){return document.getElementById(i);}
function baLg(){return NV.v==='jour'?'tous':LG;}
/* la barre est sur les pages principales ; ailleurs, la loupe ouvre le meme ecran */
function baVoit(){var b=baE('bab'),o=!!VRAC[NV.v];if(!b)return;b.hidden=!o;document.body.classList.toggle('ba1',o);if(BAK!==NV.v+LG){var x=BAK&&b.querySelector('.ba-x');BAK=NV.v+LG;BAX=0;if(x&&x.lastChild)x.lastChild.textContent='Pose ta question…';}}
/* des idees de questions passent une fois dans la barre, puis elle se repose */
function baIdees(){var s=XF?'foot':(NV.v==='jour'?'':LG);return s==='tennis'?['Le tennis aujourd’hui ?','Le pari le plus sûr au tennis','C’est quoi une pépite ?']:s==='nba'?['Qui va marquer le plus de points ?','Un ticket NBA à cote 5','C’est quoi une pépite ?']:(s==='foot'?['Qui va marquer ce soir ?','Un ticket à cote 5','Mbappé joue quand ?']:['Qui va marquer ce soir ?','Un ticket à cote 5',s===''||s==='nhl'?'MacKinnon va marquer ?':'Le pari le plus sûr ?']);}
function baTour(){var b=baE('bab'),e=b&&!b.hidden&&b.querySelector('.ba-x'),L,n,o;if(!e||BAX<0||OV||document.hidden||sobre()||navY()>90)return;
L=['Pose ta question…'].concat(baIdees());o=e.lastChild?e.lastChild.textContent:'';BAX=(BAX+1)%L.length;n=L[BAX];if(!BAX)BAX=-1;if(o!==n)e.innerHTML='<i class="s">'+esc(o)+'</i><i class="e">'+esc(n)+'</i>';}
setInterval(baTour,3000);

/* ---------- l'ecran ---------- */
function sxOuvre(){var b=baE('sx'),q=baE('q');ovOpen(function(){b.hidden=true;q.blur();document.body.classList.remove('baon');ovBloque(0);});
if(BA.L[0]&&Date.now()-(BA.L[0].t||Date.now())>36e5)BA.L=[];
q.value='';b.hidden=false;ovBloque(1);document.body.classList.add('baon');baCharge();sxShow();baE('sxdd').scrollTop=0;q.focus();}
/* des exemples qui marchent ce soir, avec de vrais noms */
function baCharge(){var l=baLg(),o=BA.ex[l];if(o&&Date.now()-o.t<6e5)return;BA.ex[l]={t:Date.now(),L:o?o.L:[]};api('/api/question',{q:'',lg:l}).then(function(d){var L=d&&d.ok&&d.ex;BA.ia=d&&d.ia?1:0;if(L&&L.length)BA.ex[l].L=L;else delete BA.ex[l];if(!BA.L.length)baRe();},function(){delete BA.ex[l];});}
function sxShow(){var d=baE('sxdd'),q=baE('q'),v=q?q.value.trim():'',b=document.querySelector('#sx .ba-ok');if(!d||!q)return;if(b)b.hidden=!v;d.innerHTML=typo(v?baTape(v):baFil());}
/* une liste de noms est arrivee : seulement si on est en train de taper */
function sxRefresh(){var b=baE('sx');if(b&&!b.hidden&&baE('q').value.trim())sxShow();}
function baRe(haut){var b=baE('sx');if(!b||b.hidden||baE('q').value.trim())return;sxShow();if(haut)baE('sxdd').scrollTop=0;}
/* pendant qu'on tape : demander, ou aller droit a une fiche */
function baTape(v){var h=NV.v==='jour'?jrRes(v):(XF?sxRes(v):sxRes(sxW(),v)),f=v.split(/\s+/).length>3||/\?/.test(v);if(!/data-sx=/.test(h))h=!f&&/class="sx-e ld"/.test(h)?'<div class="sx-e ld">Je cherche ce nom…</div>':'';
return '<button class="ba-dem" data-baq="1"><span class="ba-go">'+BAFL+'</span><span class="mtx"><b>Demander</b><small>'+esc(v)+'</small></span></button>'+h;}
var BAFL='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20V5M5.500 11.500 12 5l6.500 6.500"/></svg>';
function baVide(){var o=BA.ex[baLg()],E=o&&o.L.length?o.L:baIdees(),R=NV.v!=='jour'&&!XF?sxRec(LG):[],h='<div class="ba-i"><h2>Pose ta question</h2><p>Un joueur, une équipe, un ticket, un mot : écris comme tu parles.</p>'+(BA.ia?'<p>Quand le site ne sait pas, une IA répond. N’écris rien de personnel.</p>':'')+'</div><div class="ba-ss g">'+E.slice(0,5).map(baPuce).join('')+'</div>',V=R.length?[]:jrVu();
if(R.length)h+='<div class="sx-h">Récemment consultés</div>'+R.slice(0,4).map(function(r){return '<button class="sx-i" data-sx="'+(r.k==='t'?'t':'p')+'" data-v="'+esc(r.v)+'">'+xAv(r.i&&r.k!=='t'?[r.i]:[],r.k==='t'?r.i:'','')+'<span class="sx-tx"><span class="sx-n">'+esc(r.n)+'</span><span class="sx-m">'+esc(r.m||'')+'</span></span><span class="sx-go">&#8250;</span></button>';}).join('');
else if(V.length)h+='<div class="sx-h">Récemment consultés</div>'+V.slice(0,4).map(function(x){return jrSx(x);}).join('');return h;}
function baPuce(t){return '<button class="ba-s" data-bas="'+esc(t)+'">'+baTx(t)+'</button>';}
function baFil(){if(!BA.L.length)return baVide();
return BA.L.map(function(o,i){var n=!o.v&&!sobre();if(o.r)o.v=1;return '<section class="ba-r'+(n?' in':'')+(i?' vi':'')+'"><h2><span>'+baTx(o.q)+'</span></h2>'+(o.r?baRep(o,i,n):'<div class="ba-rep att">'+baLogo()+'<p class="ba-w"><i></i><i></i><i></i></p><p class="ba-d">'+baTx(o.att||'Je cherche…')+'</p></div>')+'</section>';}).join('')+'<button class="ba-ef" data-bax="1">Effacer mes questions</button>';}
function baLogo(){var m=/<svg[\s\S]*?<\/svg>/.exec(MQ);return '<span class="ba-lo">'+(m?m[0]:'')+'</span>';}
function baTx(t){return esc(String(t==null?'':t).replace(/'/g,'’'));}

/* ---------- poser une question ---------- */
/* e : la personne choisie au doigt (« Tu parles de qui ? ») ; o : la meme question, relancee */
function baDit(t,e,o){t=String(t||'').replace(/\s+/g,' ').trim().slice(0,200);if(!t)return;var q=baE('q');q.value='';q.blur();q.placeholder='Une autre question…';
if(!o){o={k:++BA.n,q:t,c:baCtx()};BA.L.unshift(o);if(BA.L.length>12)BA.L.length=12;}o.r=null;o.v=0;o.t=Date.now();o.x=0;o.att='';if(e)o.e=e;baDem(o);baRe(1);}
function baDem(o){var b={q:o.q,lg:baLg()},j=o.j=(o.j||0)+1,ici=function(){return o.j===j&&BA.L.indexOf(o)>=0;},fin=function(r){if(!r.t)r.t='Dis-m’en un peu plus. Par exemple :';o.r=r;o.t=Date.now();baRe(BA.L[0]===o);if(BA.L[0]===o)baE('bav').textContent=(o.r.loc?baLoc(o.r):o.r).t.replace(/\{\w+\}/g,'');baMet();};
if(o.e)b.e=o.e;else if(o.c)b.c=o.c;if(o.f)b.f=o.f;
/* le bot IA (s'il est allume) suit la conversation : il recoit les deux dernieres questions */
if(BA.ia){b.h=BA.L.slice(BA.L.indexOf(o)+1).filter(function(x){return x.r&&!x.r.ko&&x.r.t&&Date.now()-x.t<9e5;}).slice(0,2).reverse().map(function(x){return [x.q,[x.r.t].concat(x.r.d||[]).join(' ').replace(/\{\w[\w.]*\}/g,'?').slice(0,400)];});setTimeout(function(){if(ici()&&!o.r&&!o.att){o.att='Je réfléchis…';baRe();}},2500);}
api('/api/question',b).then(function(r){if(!ici())return;if(!r||!r.ok){fin({t:(r&&r.err)||'Le site ne répond pas pour le moment.',ko:1});return;}
/* le site vient de demarrer : il lit encore les matchs, on redemande tout seul */
if(r.att){if(++o.x>24){fin({t:'Le site vient de redémarrer et lit encore les matchs.',d:['Réessaie dans une minute.'],ko:1});return;}o.att=r.t;baRe();setTimeout(function(){if(ici())baDem(o);},2500);return;}
/* « mes joueurs » : leur liste est sur ce telephone, elle part seulement pour cette question */
if(r.loc==='favoris'&&!o.f){o.f=baFav();if(o.f.length){baDem(o);return;}}
if(BA.L[0]===o&&r.c){BA.c=r.c;BA.t=Date.now();BA.p=navKey(NV);}fin(r);},function(){if(ici())fin({t:'Je n’arrive pas à joindre le site.',d:['Vérifie ta connexion, puis réessaie.'],ko:1});});}
function baFav(){return (FA.L||[]).slice(0,30).map(function(f){return 'p|'+f.lg+'|'+f.id;});}
/* de quoi parle « il », « eux », « et demain ? » : la question d'avant, sinon le joueur, l'equipe ou le match affiche */
function baCtx(){if(BA.c&&BA.L.length&&Date.now()-BA.t<9e5&&BA.p===navKey(NV))return BA.c;var x=NV.x||{},l=x.l||LG,z,M;
if(NV.v==='joueurs'&&x.p)return {i:'j',e:['p|'+l+'|'+x.p]};if(NV.v==='equipes'&&x.t)return {i:'e',e:['t|'+l+'|'+x.t]};
if(NV.v==='match'&&x.m){z=String(x.m).split('|');if(XF){M=findCard(z[0],z[1])||fMc(z[0],z[1]);return M?{i:'m',e:['t|'+z[0]+'|'+M.h,'t|'+z[0]+'|'+M.a]}:null;}z=(z[1]||'').split('@');return z.length===2?{i:'m',e:['t|'+l+'|'+z[0],'t|'+l+'|'+z[1]]}:null;}return null;}
/* la conversation reste le temps de la visite, meme en passant du hockey au foot */
function baMet(){try{var s=JSON.stringify({c:BA.c,t:BA.t,p:BA.p,L:BA.L.filter(function(o){return o.r&&!o.r.ko;}).slice(0,8).map(function(o){return {q:o.q,r:o.r,t:o.t,f:o.f};})});if(s.length<4e5)sessionStorage.setItem('ba',s);}catch(e){}}
function baLit(){try{var o=JSON.parse(sessionStorage.getItem('ba')||'null');if(!o||!Array.isArray(o.L))return;BA.L=o.L.filter(function(x){return x&&x.q&&x.r&&Date.now()-x.t<18e5;}).map(function(x){return {k:++BA.n,q:x.q,r:x.r,t:x.t,f:x.f,v:1};});if(BA.L.length){BA.c=o.c;BA.t=o.t;BA.p=o.p;}}catch(e){}}

/* ---------- une reponse ---------- */
/* les mots arrivent l'un apres l'autre (n : la premiere fois seulement) ; {P} {C} {G10} : la chance, la cote et le gain du ticket, avec le meme calcul que « Mon ticket » */
function baMots(t,T,n){var h=baTx(t).replace(/\{([PC]|G[\d.]+)\}/g,function(z,k){return !T?'':(k==='P'?pnPh(T.p)+'&nbsp;%':(k==='C'?pnC(T.c):pnEu(+k.slice(1)*T.c)));});if(!n)return h;var i=0;
return h.replace(/ (?=[%:;?!»])/g,'&nbsp;').replace(/« /g,'«&nbsp;').split(' ').map(function(m){return '<span style="--i:'+Math.min(24,i++)+'">'+m+'</span>';}).join(' ');}
function baRep(o,i,n){var r=o.r.loc?baLoc(o.r):o.r,P=r.tk&&r.tk.L,T=null,h;if(P){P.forEach(jrId);T=pnTot(P);}
h='<p class="ba-t">'+baMots(r.t,T,n)+'</p>'+(r.d||[]).map(function(d){return '<p class="ba-d">'+baMots(d,T)+'</p>';}).join('');
if(r.qui)h+='<ul class="ba-l">'+r.qui.map(function(z,j){return '<li><button class="mli" data-bae="'+o.k+'|'+j+'">'+xAv(z.ph?[z.ph]:[],z.lo,z.co)+'<span class="mtx"><b>'+esc(z.n)+'</b><small>'+esc(z.m)+'</small></span>'+vIc('d')+'</button></li>';}).join('')+'</ul>';
if(P)h+=baTk(P,o.k);
if(r.L)h+=baParis(r.L,i===0);
if(r.E)h+=baPlus(o,'E',r.E.map(baMatch),6,'ba-l');
if(r.R)h+=baPlus(o,'R',r.R.map(baLigne),8,'ba-l');
if(r.G)h+=baGar(r.G);
if(r.ia)h+='<p class="ba-ia">Réponse écrite par une IA : elle peut se tromper.</p>';
if(r.ko)h+='<div class="ba-a"><button class="mbt" data-bar="'+o.k+'">Réessayer</button></div>';
if(r.a)h+='<div class="ba-a">'+r.a.map(function(a,j){return baBtn(a,o.k+'|'+j);}).join('')+'</div>';
var S=(r.s||[]).concat(r.ex||[]);return '<div class="ba-rep">'+baLogo()+h+'</div>'+(i===0&&S.length?'<div class="ba-ss">'+S.slice(0,4).map(baPuce).join('')+'</div>':'');}
/* une longue liste : le debut, puis « Voir les 14 autres » */
function baPlus(o,k,L,n,cl){var t=o['p'+k]||L.length<=n+1;return '<ul class="'+cl+'">'+(t?L:L.slice(0,n)).map(function(x){return '<li>'+x+'</li>';}).join('')+'</ul>'+(t?'':'<button class="mpl" data-bav="'+o.k+'|'+k+'">Voir les '+(L.length-n)+' autres</button>');}

/* des paris : un joueur seul sur sa ligne, ou plusieurs paris du meme joueur sous son nom. Le % est le bouton qui l'ajoute au ticket */
function baParis(L,aide){var G=[],D={},ok=0;L.forEach(function(x){jrId(x);var k=x.lg+'|'+x.mid+'|'+x.pid;if(!D[k]){D[k]=[];G.push(D[k]);}D[k].push(x);if(!jrParti(x))ok++;});
return '<ul class="ba-l">'+G.map(function(g){var x=g[0],e=/^eq:/.test(x.pid),id=e?(x.k==='n'?'':x.pid.slice(3)):x.pid,s=g.length>1,at=id?' data-bao="'+(e?'t':'p')+'|'+esc(x.lg)+'|'+esc(id)+'"':'';
return '<li'+(s?' class="ba-gr"':'')+'><'+(id?'button':'div')+' class="mli"'+at+'>'+(x.k==='n'?pnTete(x):xAv(x.ph?[x.ph]:[],x.lo,e?'':x.co))+'<span class="mtx"><b>'+esc(x.n)+'</b><small>'+(s?'':'<em>'+baTx(x.w)+'</em>')+baOu(x)+'</small></span></'+(id?'button':'div')+'>'+(s?'<div class="ba-cs">'+g.map(function(y){return baCase(y,1);}).join('')+'</div>':baCase(x))+'</li>';}).join('')+'</ul>'+(ok&&aide?'<p class="mg">Touche un % pour l’ajouter à ton ticket.</p>':'');}
function baOu(x){return esc(x.A)+' – '+esc(x.B)+'<br>'+(x.r?'terminé':(jrParti(x)?'en cours':(x.q?baTx(x.q)+' ':'')+esc(x.h)));}
function baCase(x,nom){var m=nom?'<span>'+baTx(vMaj(x.w))+'</span>':'',o;if(x.r||jrParti(x))return '<span class="ba-c nu">'+m+(x.r?jrMq(x.r):'<b>'+baPc(x)+'</b>')+'</span>';o=pnA(x.id);
return '<button class="ba-c'+(o?' on':'')+'" data-pn="'+esc(x.id)+'" aria-pressed="'+o+'" aria-label="'+esc(x.n+', '+prTx(x.w)+' : '+Math.round(x.pe)+' % de chances, cote '+prC(x.c)+'. Ajouter à mon ticket')+'">'+m+'<b>'+baPc(x)+'</b><small>cote '+prC(x.c)+'</small></button>';}
function baPc(x){return Math.round(x.pe)+'<i>%</i>';}
/* un ticket tout pret */
function baTk(L,k){var a=L.some(jrParti);return '<ul class="ba-l">'+L.map(function(x){var e=/^eq:/.test(x.pid);return '<li><div class="mli">'+(x.k==='n'?pnTete(x):xAv(x.ph?[x.ph]:[],x.lo,e?'':x.co))+'<span class="mtx"><b>'+esc(x.n)+'</b><small><em>'+baTx(x.w)+'</em>'+baOu(x)+'</small></span><span class="ba-c nu">'+(x.r?jrMq(x.r):'<b>'+baPc(x)+'</b><small>cote '+prC(x.c)+'</small>')+'</span></div></li>';}).join('')+'</ul>'+
(a?'<p class="mg">Un match a commencé : ce ticket ne peut plus être pris.</p>':'<button class="mbt pn-mb jr-a'+(jrDedans({L:L})?' on':'')+'" data-bat="'+k+'"><span>'+PNIC+'Ajouter à mon ticket</span><span>&#10003; Dans mon ticket</span></button>');}
/* un match : les deux equipes, leur chance (ou le score) */
function baMatch(m){var fin=m.et==='fin',vu=fin||m.et==='live',v=function(T,U){var x=vu?T.b:T.p,y=vu?U.b:U.p,g=x!=null&&y!=null&&+x>+y;return '<span class="ba-e'+(g?' g':'')+'"><img src="'+esc(T.lo||'')+'" alt=""><b>'+esc(T.n)+'</b>'+(x==null?'':'<strong>'+x+(vu?'':'<i>%</i>')+'</strong>')+'</span>';};
return '<button class="ba-m" data-bam="'+esc(m.s+'~'+m.m)+'"><small'+(m.et==='live'?' class="mdi"':'')+'>'+baTx(m.q)+(!vu&&m.N!=null?', nul '+m.N+'&nbsp;%':'')+'</small>'+v(m.A,m.B)+v(m.B,m.A)+'</button>';}
/* une ligne d'un classement, d'une liste */
function baLigne(z){var h=(z.ph!==undefined||z.lo?xAv(z.ph?[z.ph]:[],z.lo,z.co):'')+'<span class="mtx"><b>'+baTx(z.n)+'</b>'+(z.t?'<small>'+baTx(z.t)+'</small>':'')+'</span>'+(z.v!=null&&z.v!==''?'<strong class="ba-n">'+baTx(z.v)+'</strong>':'');return z.o?'<button class="mli" data-bao="'+esc(z.o.join('|'))+'">'+h+'</button>':'<div class="mli">'+h+'</div>';}
/* les gardiens, cote a cote (gardiens.py) */
function baGar(G){var f=!/^(nhl|khl|liiga|magnus|nba|tennis)$/.test(G.lg),h='';if(f!==!!XF)return '<ul class="ba-l">'+G.L.map(function(g){return '<li>'+baLigne({n:g.n,t:(g.mj!=null?g.mj+' matchs':'')+(g.v!=null?', '+g.v+' victoires':''),v:g.pa!=null?gaF(g.pa,GAL.filter(function(z){return z[0]==='pa';})[0][3]):'',ph:g.ph,o:['p',G.lg,g.id]})+'</li>';}).join('')+'</ul>';
try{h=withLg(G.lg,function(){return gaTab(G.L)+gaVd(G.L);});}catch(e){}return '<div class="ba-ga">'+h.replace(/data-gap="/g,'data-bao="p|'+esc(G.lg)+'|')+'</div>';}
/* un bouton sous la reponse */
function baBtn(a,k){var t=baTx(a[0]);return a[1]==='url'?'<a class="mbt" href="'+esc(a[2])+(XF&&a[2]==='/demande'?'?foot':'')+'">'+t+'</a>':(a[1]==='tel'?'<a class="mbt p" href="tel:'+esc(String(a[2]).replace(/\s/g,''))+'">'+t+'</a>':(a[1]==='sm'?'<button class="mbt" data-sm="1">'+t+'</button>':(a[1]==='guide'?'<button class="mbt" data-guide="1">'+t+'</button>':(a[1]==='pno'?'<button class="mbt" data-pno="1">'+t+'</button>':'<button class="mbt" data-baa="'+k+'">'+t+'</button>'))));}

/* ---------- ce qui se calcule sur ce telephone ---------- */
/* « j'arrete ou pas ? », « on me propose 12 euros » : le juste prix des tickets en jeu (arret.py) */
function baArret(o){var V=PNT.filter(function(T){return axJeu(T,pnEtat(T));}),px=+o.px||0,f=function(T,e){return Math.round(100*axGain(T,e)*e.p)/100;},T,e,j,v;axLit();if(!V.length){if(PNT.length)o.d=['Aucun de tes tickets n’est en cours pour le moment.'].concat(o.d||[]);return o;}
o.s=o.s||[];if(V.length>1){o.t='Tu as '+V.length+' tickets en cours. Voici leur juste prix.';o.d=['Au-dessus de ce prix, la proposition est bonne. En dessous, elle est trop basse.'];o.a=[['Voir mes tickets','mest']];
o.R=V.slice(0,8).map(function(T){var e=pnEtat(T),k=axSur(T,e);return {n:'Ticket du '+baJour(T.t)+', '+pnN(T.L.length),t:k?baPh(e.p)+' de chances en ce moment':'Je regarde où il en est',v:k?baEu(f(T,e)):''};});return o;}
T=V[0];e=pnEtat(T);o.a=[['Ouvrir ce ticket','mest',T.i]];if(!axSur(T,e)){if(axNeuf())return o;o.t='Je regarde où en est ton ticket…';o.d=[];return o;}
j=f(T,e);if(px){v=/<b>(.*?)<\/b><p>(.*?)<\/p>/.exec(axVd(px,j,0)[1]);o.t=baEu(px)+' : '+v[1].toLowerCase()+'.';o.d=['Ton ticket a '+baPh(e.p)+' de chances de passer : le juste prix est de '+baEu(j)+'.',v[2].replace(/&nbsp;/g,' ')];}
else{o.t='Le juste prix de ton ticket est de '+baEu(j)+' en ce moment.';o.d=['Il a '+baPh(e.p)+' de chances de passer. Au-dessus de ce prix, la proposition est bonne ; en dessous, elle est trop basse.'];}return o;}
function baJour(t){return new Date(t).toLocaleDateString('fr-FR',{day:'numeric',month:'long'});}
function baPh(p){return pnPh(p).replace(/&nbsp;/g,' ')+' %';}
/* l'etat des matchs vient d'arriver : la reponse affichee se met a jour */
function baAx(){var o=BA.L[0];if(o&&o.r&&o.r.loc==='arret')baRe();}
function baLoc(r){var o=vCopie(r),T,L,z,v;
if(r.loc==='favoris'&&(FA.L||[]).length){o.t='Je ne retrouve pas tes joueurs pour le moment.';o.d=['Réessaie dans quelques minutes.'];}
if(r.loc==='ticket'){L=PNT.slice(0,4).map(function(T){var e=pnEtat(T),d=new Date(T.t);return {n:'Ticket du '+d.toLocaleDateString('fr-FR',{day:'numeric',month:'long'}),t:pnN(T.L.length)+', cote '+pnC(e.c),v:e.r==='g'?'Passé':(e.r==='p'?'Raté':(e.r==='r'?'Remboursé':pnPc(e.p)+' %'))};});
if(PN.L.length){T=pnMoi();o.t=PN.L.length>1?'Ton ticket a '+pnPc(T.p)+' % de chances de passer, à la cote '+pnC(T.c)+'.':'Un seul pari dans ton ticket : '+PN.L[0].n+', '+pnPc(T.p)+' % de chances.';o.d=['Avec 10 €, tu recevrais '+pnEu(10*T.c).replace('&nbsp;',' ')+' si tout passe.'];
if(PN.L.length>1){z=0;PN.L.forEach(function(x,i){if(T.W[i].p<T.W[z].p)z=i;});v='Le plus risqué : '+PN.L[z].n+', '+Math.round(T.W[z].p)+' %.';if(r.ou==='mieux'){o.d=[o.t,'Sous tes paris, 3 noms à mettre à sa place : tu vois la nouvelle chance avant de choisir.'];o.t=v;}else o.d.push(v);}o.a=[['Ouvrir mon ticket','pno']];if(L.length&&r.ou!=='mieux')o.R=L;}
else if(L.length&&r.ou!=='mieux'){z=pnAtt();o.t=z?(z>1?z+' tickets attendent leur résultat.':'Un ticket attend son résultat.'):'Tous tes tickets sont terminés.';o.d=[];o.R=L;o.a=[['Voir mes tickets','mest']];}}
else if(r.loc==='budget')buLoc(o);
else if(r.loc==='arret')baArret(o);
else if(r.loc==='gains'&&caVis().length){T=caTot(caVis());z=Math.round(T.g*100)/100;o.t=!T.n?'Aucun de tes vrais paris n’est terminé.':(z>0?'Tu as gagné '+baEu(z)+' en tout.':(z<0?'Tu as perdu '+baEu(-z)+' en tout.':'Tu es à l’équilibre : ni gain, ni perte.'));
o.d=[T.n?T.ok+' pari'+(T.ok>1?'s':'')+' passé'+(T.ok>1?'s':'')+' sur '+T.n+', pour '+baEu(T.m)+' misés.':'',T.att?T.att+' en attente, pour '+baEu(T.am)+'.':''].filter(Boolean);}
return o;}
function baEu(v){return prE(v).replace(/,00$/,'')+' €';}

/* ---------- ce qu'on touche ---------- */
/* n'importe quelle page de n'importe quel sport, d'ici ou de l'autre cote (hockey et NBA d'un cote, foot de l'autre) */
function baVa(s,v){var f=!/^(nhl|khl|liiga|magnus|nba|tennis)$/.test(s),l=s==='foot'?null:s;if(f===!!XF){navTo(v,null,l);return;}location.href=(f?'/foot/#':'/#')+v+(l?'-'+l:'');}
function baVaM(s,m){var f=s==='foot',l=f?m.split('|')[0]:s;if(f===!!XF)navTo('match',{m:m},l);else location.href=(f?'/foot/#m=':'/#m=')+l+'~'+m;}
function baO(k){return BA.L.filter(function(o){return o.k===+k;})[0];}
document.addEventListener('click',function(e){var t=e.target,b,z,o;if(!t||!t.closest)return;
if(t.closest('[data-baq]'))baDit(baE('q').value);
else if((b=t.closest('[data-bas]')))baDit(b.getAttribute('data-bas'));
else if((b=t.closest('[data-bae]'))){z=b.getAttribute('data-bae').split('|');o=baO(z[0]);if(o)baDit(o.r.q||o.q,[o.r.qui[+z[1]].e],o);}
else if((b=t.closest('[data-bao]'))){z=b.getAttribute('data-bao').split('|');baNote(z);jrOuvre(z[0],z[1],z[2]);}
else if((b=t.closest('[data-bam]'))){z=b.getAttribute('data-bam');baVaM(z.split('~')[0],z.slice(z.indexOf('~')+1));}
else if((b=t.closest('[data-bat]'))){o=baO(b.getAttribute('data-bat'));if(!o)return;var L=o.r.tk.L,in0=jrDedans({L:L});L.forEach(function(x){jrId(x);if(pnA(x.id)===in0)pnTouche(x.id);});b.classList.toggle('on',jrDedans({L:L}));}
else if((b=t.closest('[data-baa]'))){z=b.getAttribute('data-baa').split('|');o=baO(z[0]);if(!o)return;var a=(o.r.loc?baLoc(o.r):o.r).a[+z[1]];if(a[1]==='va')baVa(a[2],a[3]);else if(a[1]==='ouvre')jrOuvre(a[2],a[3],a[4]);else if(a[1]==='match')baVaM(a[2],a[3]);else if(a[1]==='nav')navTo(a[2]);else if(a[1]==='mest'){if(a[2]&&o.r.px)AXO[a[2]]={v:+o.r.px,t:Date.now()};pnMontre(a[2]||'');}}
else if((b=t.closest('[data-bav]'))){z=b.getAttribute('data-bav').split('|');o=baO(z[0]);if(o){o['p'+z[1]]=1;baRe();}}
else if((b=t.closest('[data-bar]'))){o=baO(b.getAttribute('data-bar'));if(o)baDit(o.q,null,o);}
else if(t.closest('[data-bax]')){BA.L=[];BA.c=null;baE('q').placeholder='Pose ta question…';try{sessionStorage.removeItem('ba');}catch(er){}baRe(1);}
else return;e.preventDefault();});
/* une fiche ouverte depuis une reponse va dans « Récemment consultés » */
function baNote(z){var v=z.join('|'),x=null;if(z[0]!=='p')return;BA.L.forEach(function(o){((o.r||{}).L||[]).forEach(function(y){if(!x&&y.pid===z[2]&&y.lg===z[1])x={s:y.s,lg:y.lg,t:'p',id:y.pid,n:y.n,m:JRN[y.s]||'',ph:y.ph,lo:y.lo,co:y.co};});});if(!x)return;
try{localStorage.setItem('sxr_tous',JSON.stringify([x].concat(jrVu().filter(function(y){return jrCle(y)!==v;})).slice(0,6)));}catch(e){}}
function sxWire(){var q=baE('q'),d=baE('sxdd'),i=-1;if(!q||!d||q.getAttribute('data-sxw'))return;q.setAttribute('data-sxw','1');
q.addEventListener('input',function(){i=-1;sxShow();});
q.addEventListener('keydown',function(e){var I=d.querySelectorAll('.ba-dem,.sx-i,.ba-ss.g .ba-s'),b;if(e.key==='ArrowDown'||e.key==='ArrowUp'){if(!I.length)return;e.preventDefault();i=e.key==='ArrowDown'?Math.min(I.length-1,i+1):Math.max(0,i-1);[].forEach.call(I,function(z,j){z.classList.toggle('hi',j===i);});try{I[i].scrollIntoView({block:'nearest'});}catch(er){}return;}
if(e.key==='Enter'&&!e.isComposing){e.preventDefault();e.stopImmediatePropagation();b=i>=0&&I[i];i=-1;if(b)b.click();else baDit(q.value);}},true);
/* le doigt sur un nom ne ferme pas le clavier avant le choix */
d.addEventListener('mousedown',function(e){if(e.target.closest('.sx-i,.ba-dem'))e.preventDefault();});
d.addEventListener('click',function(e){var b=e.target.closest('[data-sx]');if(!b)return;e.preventDefault();e.stopPropagation();if(XF)sxPick(b.getAttribute('data-sx'),b.getAttribute('data-v'));else sxPick(sxW(),b.getAttribute('data-sx'),b.getAttribute('data-v'));});}
baLit();
'''

CSS = r'''
/* ---------- la barre « Pose ta question » ---------- */
.ba-b{position:relative;z-index:5;padding:14px 0 0}.ba-b[hidden]{display:none}.ba1 #content>h1:first-child,.ba1 #khlv>h1:first-child{margin-top:18px}
.ba-q{display:flex;align-items:center;gap:10px;width:100%;height:52px;padding:0 6px 0 14px;border:0;border-radius:16px;background:#fff;color:var(--fg);font-size:17px;text-align:left;box-shadow:0 0 0 2px #0f1b2d14,0 5px 14px #0f1b2d24;transition:transform .12s}.ba-q:active{transform:scale(.985)}
.ba-x{position:relative;flex:1;min-width:0;height:26px;overflow:hidden}.ba-x i{position:absolute;inset:0;overflow:hidden;font-style:normal;line-height:26px;text-overflow:ellipsis;white-space:nowrap}.ba-x .s{animation:bas .34s ease-in both}.ba-x .e{animation:bae .34s .1s cubic-bezier(.2,1.2,.4,1) both}
@keyframes bas{to{transform:translateY(-26px);opacity:0}}@keyframes bae{from{transform:translateY(26px);opacity:0}}
.ba-go{flex:none;display:grid;place-items:center;width:40px;height:40px;padding:0;border:0;border-radius:12px;background:var(--jau);color:var(--enc)}.ba-go svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2.8;stroke-linecap:round;stroke-linejoin:round}
/* avec la carte du jour : la barre est posee sur les couleurs du club, au-dessus de la carte */
.x-acc.ba1 .ba-b{height:66px;padding:4px 0 10px}.x-acc.ba1 .ba-q{box-shadow:0 0 0 2px #0f1b2d26,0 5px 14px #0f1b2d3d}.x-acc.ba1 .x-tri{margin-top:calc(-1*(var(--top) + 66px));padding-top:calc(var(--top) + 66px)}.x-acc.ba1 .topbar{background-size:100% calc(var(--top) + 392px),13px 13px}
/* l'ecran */
.msx-t .search{margin:0}.msx .search input{padding-right:54px;border-radius:16px}.ba-ok{position:absolute;right:4px;top:4px}.ba-ok[hidden]{display:none}.ba-v{position:absolute;width:1px;height:1px!important;overflow:hidden;clip-path:inset(50%)}
.msx:not([hidden]){animation:bao .18s ease-out}@keyframes bao{from{opacity:.2;transform:translateY(10px)}}.pnon .msx .sx-dd{padding-bottom:110px}
.baon.feuon .pn-bar:not([hidden]){display:flex;z-index:72;bottom:calc(14px + env(safe-area-inset-bottom))}
.ba-i{margin:14px 2px 16px}.ba-i h2{margin:0}.ba-i p{margin:6px 0 0;font-size:18px;line-height:1.35}
.ba-dem{display:flex;align-items:center;gap:12px;width:100%;margin:8px 0 14px;padding:10px 12px;border:0;border-radius:16px;background:#fff;color:var(--fg);font-size:18px;text-align:left;box-shadow:0 0 0 3px var(--jau)}.ba-dem small{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.msx .hi{outline:3px solid var(--c1);outline-offset:-3px}
.ba-ss{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 4px}.ba-s{min-height:46px;padding:9px 16px;border:0;border-radius:23px;background:#fff;color:var(--fg);font-size:17px;font-weight:700;line-height:1.25;text-align:left;box-shadow:inset 0 0 0 2px #0f1b2d29}.ba-s:active,.ba-dem:active{transform:scale(.97)}.ba-ss.g{display:grid;margin-bottom:22px}.ba-ss.g .ba-s{min-height:52px;border-radius:16px;font-size:18px}
/* une question, puis sa reponse */
.ba-r{margin:0 0 26px}.ba-r>h2{margin:14px 0 24px;font:700 18px/1.3 var(--f);text-align:right;text-transform:none}.ba-r>h2 span{display:inline-block;transform-origin:100% 100%;max-width:88%;padding:10px 16px;border-radius:18px 18px 5px 18px;background:var(--c1);color:var(--t1);text-align:left;overflow-wrap:anywhere}
.ba-rep{position:relative;padding:24px 14px 14px;border-radius:18px;background:#fff}.ba-lo{position:absolute;left:12px;top:-17px;width:34px;height:34px;overflow:hidden;border-radius:10px;box-shadow:0 0 0 3px #fff}.ba-lo svg{display:block;width:100%;height:100%}
.ba-t{margin:0;font-size:20px;font-weight:800;line-height:1.32}.ba-d{margin:9px 0 0;color:var(--fg2);font-size:17px;line-height:1.4}.ba-rep .mg{margin:10px 0 0}
.ba-l{margin:12px 0 0;padding:0;list-style:none}.ba-l>li{display:flex;align-items:center;gap:8px;border-top:1px solid var(--line)}.ba-l>li:first-child{border-top:0}.ba-l .mli{flex:1;min-width:0;padding:11px 0;font-size:18px}.ba-l .mli>svg{flex:none;width:20px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}.ba-l .x-av{flex:none;width:50px;height:50px}.ba-l .mtx em{display:block;color:var(--fg);font-style:normal}
.ba-gr{display:block!important}.ba-gr .mli{padding-bottom:13px}.ba-cs{display:grid;grid-template-columns:repeat(auto-fit,minmax(92px,1fr));gap:8px;padding:0 0 12px}.ba-cs .ba-c{width:auto;height:100%;padding-top:15px}
.ba-c{position:relative;flex:none;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;width:88px;min-height:62px;padding:8px 4px 7px;border:0;border-radius:14px;background:var(--panel2);color:var(--fg);text-align:center;transition:background .15s,transform .12s}.ba-c b{font:900 30px/.95 var(--ft);white-space:nowrap}.ba-c b i{margin-left:1px;font-size:18px;font-style:normal}.ba-c small{color:var(--muted);font-size:16px;line-height:1.1;white-space:nowrap}.ba-c>span{margin-bottom:auto;font-size:16px;line-height:1.15}
button.ba-c::after{content:"+";position:absolute;right:-5px;top:-7px;display:grid;place-items:center;width:24px;height:24px;border-radius:50%;background:var(--jau);color:var(--enc);font:900 20px/1 var(--f);box-shadow:0 0 0 2px #fff}button.ba-c.on{background:var(--jau);color:var(--enc)}button.ba-c.on small{color:var(--enc)}button.ba-c.on::after{content:"\2713";background:var(--ok);color:#fff;font-size:16px}button.ba-c:active{transform:scale(.95)}.ba-c.nu{background:none}
.ba-rep .mbt.jr-a{margin:12px 0 0;background:var(--jau)}.ba-rep .mbt.jr-a.on{background:#d9f0df;color:var(--ok)}
.ba-m{display:grid;gap:5px;width:100%;padding:12px 0;border:0;background:none;color:var(--fg);text-align:left}.ba-m>small{color:var(--muted);font-size:16px}.ba-m>small.mdi{color:var(--bad);font-weight:700}.ba-e{display:flex;align-items:center;gap:10px;font-size:18px}.ba-e img{flex:none;width:30px;height:30px;object-fit:contain}.ba-e b{flex:1;min-width:0;font-weight:500}.ba-e strong{font:900 25px/1 var(--ft);color:var(--fg2)}.ba-e strong i{margin-left:1px;font-size:16px;font-style:normal}.ba-e.g b{font-weight:800}.ba-e.g strong{color:var(--fg)}
.ba-n{flex:none;max-width:46%;font:900 23px/1.05 var(--ft);text-align:right}.ba-ga{margin-top:14px;overflow-x:auto}
.ba-rep .mpl{min-height:48px;margin:8px 0 0;background:#fff;color:var(--fg);box-shadow:inset 0 0 0 2px #0f1b2d29}.ba-a{display:grid;gap:8px;margin-top:14px}.ba-rep .mbt{display:flex;align-items:center;justify-content:center;margin:0;background:var(--panel2);text-align:center;text-decoration:none}.ba-rep .mbt.p{background:var(--enc);color:#fff}.ba-ef{display:block;min-height:46px;margin:0 auto 10px;padding:0 14px;border:0;background:none;color:var(--fg);font-size:17px;text-decoration:underline;text-underline-offset:3px}
/* il cherche : trois palets qui sautent */
.ba-ia{margin:12px 0 0;padding-top:10px;border-top:1px solid #0f1b2d1f;color:var(--fg2);font-size:16px;line-height:1.35}
.ba-w{display:flex;gap:9px;margin:4px 0 2px}.ba-w i{width:15px;height:15px;border-radius:50%;background:var(--c1);animation:baw .8s ease-in-out infinite}.ba-w i:nth-child(2){background:var(--jau);animation-delay:.13s}.ba-w i:nth-child(3){background:var(--c2);animation-delay:.26s}@keyframes baw{0%,60%,100%{transform:none}30%{transform:translateY(-9px)}}
/* la reponse arrive */
.ba-r.in .ba-rep{animation:bar .26s cubic-bezier(.2,1.1,.4,1) both}.ba-r.in>h2 span{animation:bah .2s ease-out both}.ba-t span{animation:bam .2s calc(60ms + var(--i)*26ms) ease-out backwards}.ba-r.in .ba-l>li,.ba-r.in .ba-d,.ba-r.in .ba-a,.ba-r.in .ba-rep>.jr-a,.ba-r.in .ba-ga{animation:bam .26s .26s ease-out backwards}.ba-r.in .ba-l>li:nth-child(2){animation-delay:.31s}.ba-r.in .ba-l>li:nth-child(3){animation-delay:.36s}.ba-r.in .ba-l>li:nth-child(n+4){animation-delay:.41s}.ba-r.in .ba-ss{animation:bam .26s .5s ease-out backwards}
@keyframes bar{from{opacity:0;transform:translateY(14px)}}@keyframes bah{from{opacity:0;transform:scale(.9)}}@keyframes bam{from{opacity:0;transform:translateY(7px)}}
@media (max-width:374px){.ba-c{width:80px}.ba-c b{font-size:27px}.ba-l .x-av{width:44px;height:44px}.ba-t{font-size:19px}.ba-rep{padding-left:12px;padding-right:12px}}
@media (min-width:900px){.msx .sx-dd{padding-left:8px;padding-right:8px}.baon.feuon .pn-bar:not([hidden]){bottom:20px}}
@media (prefers-reduced-motion:reduce){.msx:not([hidden]),.ba-x i,.ba-w i,.ba-r *,.ba-r{animation:none!important}}.calme .msx,.calme .ba-x i,.calme .ba-w i,.calme .ba-r *{animation:none!important}
'''
