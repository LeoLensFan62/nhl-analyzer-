# -*- coding: utf-8 -*-
# =====================================================================
#  LE CARNET DE MES VRAIS PARIS  -  hockey et foot, un seul carnet
#
#  Ce que la personne a vraiment joue (mise, cote), et ce que ca a donne.
#  - garde d'abord sur le telephone (localStorage) ;
#  - si elle est connectee (compte cote hockey), copie aussi dans la base,
#    pour le retrouver sur un autre telephone. Personne d'autre ne le voit.
#  - les paris du site (bouton « Je l'ai joue ») sont regles tout seuls.
#  Ce fichier est utilise par page.py, foot_page.py, serveur.py, foot_serveur.py.
# =====================================================================
import json, time

MAXI = 1500          # paris gardes au plus par personne

# ---------------- cote serveur ----------------
def propre(b):
    """Un pari recu du telephone, nettoye ; None s'il n'est pas correct."""
    if not isinstance(b, dict): return None
    i = str(b.get("i") or "")[:16]
    if not i or not all(c.isalnum() for c in i): return None
    try: u = int(b.get("u") or 0); m = round(float(b.get("m") or 0), 2); c = round(float(b.get("c") or 0), 2)
    except (TypeError, ValueError, OverflowError): return None
    if not (0 < u <= (time.time() + 86400) * 1000): return None
    if b.get("x"):
        o = {"i": i, "u": u, "x": 1}
        if i == "budget":          # le budget du mois (budget.py) : une ligne a part, jamais comptee comme un pari
            try: v = round(float(b.get("bu") or 0), 2)
            except (TypeError, ValueError, OverflowError): v = 0
            if 0 < v <= 100000: o["bu"] = v
        return o
    d = str(b.get("d") or "")[:10]
    if len(d) != 10 or not (0 < m <= 100000) or not (1 <= c <= 100000) or not d.replace("-", "").isdigit(): return None
    o = {"i": i, "u": u, "d": d, "n": " ".join(str(b.get("n") or "Pari").split())[:160], "m": m, "c": c, "r": b.get("r") if b.get("r") in ("g", "p", "r") else "", "s": "f" if b.get("s") == "f" else "h"}
    lg = str(b.get("lg") or "")[:8]
    if lg.isalnum(): o["lg"] = lg
    ks = [str(k)[:60] for k in (b.get("ks") or [])[:60] if isinstance(k, str)] if isinstance(b.get("ks"), list) else []
    if ks: o["ks"] = ks
    return o

def fusion(vieux, neufs):
    """La version la plus recente de chaque pari gagne."""
    D = {b["i"]: b for b in vieux if isinstance(b, dict) and b.get("i")}
    for b in neufs:
        b = propre(b)
        if b and b["u"] > int((D.get(b["i"]) or {}).get("u") or 0): D[b["i"]] = b
    return sorted(D.values(), key=lambda b: -b["u"])[:MAXI]

def lire(DB, uid):
    r = DB.q("SELECT js FROM carnet WHERE user_id=?", (uid,), "one")
    try: L = json.loads(r[0]) if r else []
    except ValueError: L = []
    return L if isinstance(L, list) else []

def ecrire(DB, uid, neufs):
    L0 = lire(DB, uid); L = fusion(L0, neufs)
    if L != L0:
        js = json.dumps(L, separators=(",", ":"), ensure_ascii=True)
        DB.q("INSERT INTO carnet(user_id,js,maj) VALUES(?,?,?) ON CONFLICT(user_id) DO UPDATE SET js=excluded.js,maj=excluded.maj", (uid, js, int(time.time())))
    return L

_RG = {}
def regle(cles, lire_nuit, jambes, direct=None):
    """Resultat des paris du site. cle = « ligue|jour|match|joueur|pari ». lire_nuit(ligue, jour) -> pronos gardes de ce jour ; jambes(D) -> tous ses paris.
    direct(ligue, jour, match, joueur, pari) -> resultat lu dans le suivi, quand le site a change ses choix apres que le pari a ete note."""
    out = {}; lus = 0; now = time.time()
    for k in cles[:60]:
        p = str(k)[:90].split("|")
        if len(p) != 5 or not p[0].isalnum() or not p[1].replace("-", "").isdigit(): continue
        n = (p[0][:8], p[1][:10]); c = _RG.get(n)
        if c is None or now - c[0] > 180:
            if lus >= 4: continue          # au plus 4 jours relus par demande (le reste a la suivante)
            lus += 1; D = lire_nuit(*n) or {}
            c = (now, {"%s|%s|%s" % (x.get("mid"), x.get("pid"), x.get("k")): x.get("r") for x in jambes(D) if x.get("r") in ("g", "p", "r")})
            if len(_RG) > 40: _RG.clear()
            _RG[n] = c
        r = c[1].get("|".join(p[2:]))
        if r is None and direct is not None:
            try: r = direct(p[0], p[1], p[2], p[3], p[4])
            except Exception as e: print("carnet reglement KO", type(e).__name__); r = None
        if r in ("g", "p", "r"): out[str(k)] = r
    return out

# ---------------- cote page (hockey et foot) ----------------
JS = r'''
/* ===== le carnet de mes vrais paris (un seul carnet pour le hockey et le foot) ===== */
var CA={b:[],moi:null,sv:0,err:'',t:0},CAS=location.pathname.indexOf('/foot')===0?'f':'h',CAJ={},CAN=0;
function caLit(){try{var o=JSON.parse(localStorage.getItem('carnet')||'[]');return Array.isArray(o)?o:[];}catch(e){return [];}}
function caMet(){try{localStorage.setItem('carnet',JSON.stringify(CA.b));CA.err='';}catch(e){CA.err='Ton téléphone refuse de garder le carnet (navigation privée ?).';}}
function caFus(L){var D={};CA.b.concat(L||[]).forEach(function(b){if(b&&b.i&&(!D[b.i]||b.u>D[b.i].u))D[b.i]=b;});CA.b=Object.keys(D).map(function(k){return D[k];}).sort(function(a,b){return b.u-a.u;});}
function caVis(){return CA.b.filter(function(b){return !b.x;}).sort(function(a,b){return a.d<b.d?1:(a.d>b.d?-1:b.u-a.u);});}
function caJour(){var t=new Date();return t.getFullYear()+'-'+('0'+(t.getMonth()+1)).slice(-2)+'-'+('0'+t.getDate()).slice(-2);}
function caE(v){v=+v||0;return (Math.abs(v)>=1000?v.toFixed(0):v.toFixed(2)).replace('.',',')+'&nbsp;€';}
function caS(v){v=Math.round((+v||0)*100)/100;return (v>0?'+':(v<0?'&minus;':''))+caE(Math.abs(v));}
function caGain(b){return b.r==='g'?b.m*b.c-b.m:(b.r==='p'?-b.m:0);}
function caTot(L){var o={n:0,m:0,g:0,ok:0,att:0,am:0};L.forEach(function(b){if(!b.r){o.att++;o.am+=b.m;return;}if(b.r==='r')return;o.n++;o.m+=b.m;o.g+=caGain(b);if(b.r==='g')o.ok++;});return o;}
function caRe(){document.querySelectorAll('.mfeu [data-cajo]').forEach(function(x){var k=x.getAttribute('data-cajo').slice(1),d=CA.b.some(function(b){return !b.x&&b.ks&&b.ks.join('+')===k;});x.classList.toggle('on',d);x.innerHTML=d?'&#10003; Dans ton carnet':'Je l’ai joué';});
var v=typeof proVue==='function'?proVue():vue;if(v!=='tips'&&v!=='bilan')return;if(typeof prRe==='function')prRe();else render();}
/* compte (cote hockey) : le carnet suit la personne d'un telephone a l'autre */
function caEnv(L){if(!CA.moi||!L.length)return;L=L.slice(0,800);var i=0;(function suite(){var P=[],n=0;while(i<L.length&&(!P.length||(n<5500&&P.length<40))){n+=JSON.stringify(L[i]).length*1.2;P.push(L[i++]);}api('/api/carnet',{b:P}).then(function(d){if(!d||!d.ok){CA.sv=0;return;}CA.sv=1;if(i<L.length)suite();else caRe();}).catch(function(){CA.sv=0;});})();}
function caSync(){api('/api/carnet').then(function(d){if(!d||!d.ok||!Array.isArray(d.b))return;var de='';try{de=localStorage.getItem('carnet_de')||'';}catch(e){}
if(de&&de!==CA.moi)CA.b=[];var R={};d.b.forEach(function(b){R[b.i]=b.u;});caFus(d.b);caMet();try{localStorage.setItem('carnet_de',CA.moi);}catch(e){}CA.sv=1;caEnv(CA.b.filter(function(b){return !R[b.i]||b.u>R[b.i];}));caRe();}).catch(function(){});}
function caQui(n){n=n||null;if(n===CA.moi)return;CA.moi=n;CA.sv=0;if(n)caSync();else caRe();}
function caMoi(){if(CAS==='h'&&typeof ME!=='undefined'){if(meLoaded)caQui(ME&&ME.name);return;}if(CA.t&&Date.now()-CA.t<300000)return;CA.t=Date.now();api('/api/me').then(function(d){caQui(d&&d.ok&&d.user&&d.user.name);}).catch(function(){});}
function caPose(b){b.u=Math.max(Date.now(),(b.u||0)+1);caFus([b]);caMet();caEnv([b]);caRe();}
/* les paris du site se reglent tout seuls apres les matchs */
/* s : 'h' (hockey, NBA) ou 'f' (foot) ; un pari peut etre note depuis la page de l'autre sport */
function caRegle(s){s=s||CAS;var A=CA.b.filter(function(b){return !b.x&&!b.r&&b.ks&&b.ks.length&&b.s===s&&b.d<=caJour();}).slice(0,12);if(!A.length)return;var K=[];A.forEach(function(b){b.ks.forEach(function(k){k=b.lg+'|'+b.d+'|'+k.split('#')[0];if(K.indexOf(k)<0)K.push(k);});});
/* 60 paris au plus par demande : on rassemble les reponses, puis on juge */
var J={},at=0;function fini(){if(--at)return;var d={r:J};A.forEach(function(b){var R=b.ks.map(function(k){return d.r[b.lg+'|'+b.d+'|'+k.split('#')[0]]||'';});
if(R.indexOf('p')>=0)b.r='p';else if(R.indexOf('')>=0)return;else if(R.every(function(r){return r==='r';}))b.r='r';else{b.r='g';b.ks.forEach(function(k,j){var c=+k.split('#')[1]||1;if(R[j]==='r'&&c>1)b.c=Math.max(1,Math.round(100*b.c/c)/100);});}
caPose(b);});}
for(var i=0;i<K.length;i+=60){at++;api((s==='f'?'/foot':'')+'/api/regle',{k:K.slice(i,i+60)}).then(function(d){if(d&&d.ok&&d.r)Object.assign(J,d.r);fini();}).catch(fini);}}
/* bouton « Je l'ai joué » sous les paris et les tickets */
function caCle(x){return x.mid+'|'+x.pid+'|'+x.k+'#'+x.c;}
function caBtn(o){if(!o||o.r)return '';var L=o.legs||[o],id='j'+(o.legs?L.map(caCle).join('+'):caCle(o)),deja=CA.b.some(function(b){return !b.x&&b.ks&&b.ks.join('+')===id.slice(1);});CAJ[id]=o;
return '<button class="ca-jo'+(deja?' on':'')+'" data-cajo="'+esc(id)+'">'+(deja?'&#10003; Dans ton carnet':'Je l’ai joué')+'</button>';}
function caNom(x){return x.n+' : '+(PRML[x.k]||x.k);}
/* la fenetre : noter ou modifier un pari */
function caOuvre(b,neuf){caFerme();var f=document.createElement('div');f.className='ca-f';f.id='caf';var tx=neuf&&!b.ks;
f.innerHTML='<form class="ca-w" id="cafo" role="dialog" aria-modal="true" aria-label="Mon pari"><div class="ca-t">'+(neuf?'Noter mon pari':'Mon pari')+'</div>'+
(b.ks?'<div class="ca-n">'+esc(b.n)+'</div>':'<label>Mon pari<input id="can" maxlength="160" placeholder="Ex : victoire de Lens" value="'+esc(b.n||'')+'"></label>')+
'<div class="ca-2"><label>Ma mise (€)<input id="cam" inputmode="decimal" autocomplete="off" placeholder="5" value="'+(b.m?String(b.m).replace('.',','):'')+'"></label><label>La cote que j’ai eue<input id="cac" inputmode="decimal" autocomplete="off" placeholder="2,10" value="'+(b.c?(+b.c).toFixed(2).replace('.',','):'')+'"></label></div>'+(neuf&&buE()?'<p class="bu-l" id="bul">'+buLigne(b.m||0)+'</p>':'')+
(b.ks?'':'<label>Jour<input id="cad" type="date" value="'+esc(b.d||caJour())+'"></label>')+
'<div class="ca-l">Résultat</div><div class="ca-r">'+[['','En attente'],['g','Gagné'],['p','Perdu'],['r','Remboursé']].map(function(z){return '<button type="button" data-car="'+z[0]+'" class="'+((b.r||'')===z[0]?'on':'')+'">'+z[1]+'</button>';}).join('')+'</div>'+
'<div class="ca-e" id="cae"></div><div class="ca-b"><button type="button" data-cax="1">Annuler</button><button type="submit" class="ok">Enregistrer</button></div>'+(neuf?'':'<button type="button" class="ca-s" data-cad="1">Supprimer ce pari</button>')+'</form>';
document.body.appendChild(f);f._b=b;f._r=b.r||'';var i=document.getElementById(tx?'can':'cam');if(i)try{i.focus();}catch(e){}}
function caFerme(){var f=document.getElementById('caf');if(f)f.parentNode.removeChild(f);}
function caNb(v){v=parseFloat(String(v||'').replace(/\s/g,'').replace(',','.'));return isFinite(v)?Math.round(v*100)/100:0;}
document.addEventListener('submit',function(e){if(!e.target||e.target.id!=='cafo')return;e.preventDefault();var f=document.getElementById('caf'),b=f._b,er=document.getElementById('cae'),n=document.getElementById('can'),d=document.getElementById('cad'),m=caNb(document.getElementById('cam').value),c=caNb(document.getElementById('cac').value);
if(n&&!n.value.trim()){er.textContent='Écris ce que tu as joué.';n.focus();return;}if(!(m>0)||m>100000){er.textContent='Écris ta mise en euros, par exemple 5.';document.getElementById('cam').focus();return;}if(!(c>=1.01)||c>100000){er.textContent='Écris la cote, par exemple 2,10.';document.getElementById('cac').focus();return;}
if(d&&!/^\d{4}-\d\d-\d\d$/.test(d.value)){er.textContent='Choisis le jour.';return;}
if(n)b.n=n.value.trim();if(d)b.d=d.value;b.m=m;b.c=c;b.r=f._r;caFerme();caPose(b);});
document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;if(t.id==='caf')return caFerme();var x;
if((x=t.closest('[data-cajo]'))){e.stopPropagation();var id=x.getAttribute('data-cajo'),o=CAJ[id];if(!o)return;var k=id.slice(1),v=CA.b.filter(function(b){return !b.x&&b.ks&&b.ks.join('+')===k;})[0];if(v)return caOuvre(JSON.parse(JSON.stringify(v)));
var L=o.legs||[o];if(o.w&&typeof o.s==='string')return caOuvre({i:caId(),d:o.d,n:o.n+' : '+o.w+' ('+o.A+' – '+o.B+')',c:o.c,s:o.s==='foot'?'f':'h',lg:o.s==='foot'?'foot':o.lg,ks:[caCle(o)]},1);
return caOuvre({i:caId(),d:(PRO&&PRO.night)||caJour(),n:o.legs?'Ticket '+L.length+' joueurs : '+L.map(function(l){return l.n;}).join(', '):caNom(o)+' ('+(o.eq&&o.opp?prTx(prMatch(o)):'')+')',c:o.c,s:CAS,lg:(PRO&&PRO.lg)||(CAS==='f'?'foot':'nhl'),ks:L.map(caCle)},1);}
if(t.closest('[data-can]'))return caOuvre({i:caId(),s:CAS},1);
if((x=t.closest('[data-cai]'))){var q=CA.b.filter(function(b){return b.i===x.getAttribute('data-cai');})[0];if(q)caOuvre(JSON.parse(JSON.stringify(q)));return;}
var f=document.getElementById('caf');if(!f)return;if((x=t.closest('[data-car]'))){f._r=x.getAttribute('data-car');[].forEach.call(f.querySelectorAll('[data-car]'),function(z){z.className=z===x?'on':'';});return;}
if(t.closest('[data-cax]'))return caFerme();if((x=t.closest('[data-cad]'))){if(!f._d){f._d=1;x.textContent='Touche encore une fois pour supprimer';return;}var b=f._b;caFerme();return caPose({i:b.i,u:b.u,x:1});}},true);
document.addEventListener('keydown',function(e){if(e.key==='Escape')caFerme();});
function caId(){CAN++;return Date.now().toString(36)+Math.random().toString(36).slice(2,6)+CAN;}
function prTx(h){var d=document.createElement('div');d.innerHTML=h;return d.textContent.replace(/\s+/g,' ').trim();}
function caLg(b){var g=caGain(b),p=String(b.d).split('-');return '<button class="ca-i" data-cai="'+esc(b.i)+'"><span class="ca-in"><b>'+esc(b.n)+'</b><small>'+p[2]+'/'+p[1]+' &middot; '+(b.s==='f'?'foot':(b.lg==='nba'?'basket':(b.lg==='tennis'?'tennis':'hockey')))+' &middot; '+caE(b.m)+' à '+(+b.c).toFixed(2).replace('.',',')+'</small></span><span class="ca-ir '+(b.r==='g'?'up':'')+'">'+(b.r?(b.r==='r'?'remboursé':caS(g)):'en attente')+'</span></button>';}
/* la rubrique dans la page Pronos */
function caHtml(){setTimeout(caMoi,0);if(!CA.rt||Date.now()-CA.rt>300000){CA.rt=Date.now();setTimeout(function(){caRegle(CAS);caRegle(CAS==='f'?'h':'f');},300);}var L=caVis(),T=caTot(L),mo=caJour().slice(0,7),M=caTot(L.filter(function(b){return b.d.slice(0,7)===mo;}));
var h='<h2 id="ca-h">Mes vrais paris</h2><div class="card ca-c">';
if(!L.length)h+='<div class="ca-v"><b>Note ce que tu joues vraiment</b><span>Le site fait les comptes pour toi : ce que tu as misé, ce que tu as récupéré. Touche «&nbsp;Je l’ai joué&nbsp;» sous un pari, ou écris-le toi-même.</span></div>';
else{h+='<div class="ca-k"><div><small>Résultat</small><b class="'+(T.g>0?'up':'')+'">'+(T.n?caS(T.g):'&ndash;')+'</b></div><div><small>Misé</small><b>'+caE(T.m)+'</b></div><div><small>Gagnés</small><b>'+T.ok+' sur '+T.n+'</b></div></div>'+
'<div class="small">Ce mois-ci : '+caE(M.m+M.am)+' misés'+(M.n?', résultat '+caS(M.g):'')+'.'+(T.att?' '+T.att+' pari'+(T.att>1?'s':'')+' en attente ('+caE(T.am)+').':'')+'</div>'+
'<div class="ca-li">'+L.slice(0,4).map(caLg).join('')+'</div>'+(L.length>4?'<details class="fj-more" data-pli="ca-t"'+(PRO_D['ca-t']?' open':'')+'><summary>Voir les '+(L.length-4)+' autres</summary><div class="ca-li">'+L.slice(4,200).map(caLg).join('')+'</div></details>':'');}
return h+'<button class="ca-pl" data-can="1">Noter un pari</button><div class="small">'+(CA.err?esc(CA.err)+' ':'')+(CA.moi&&CA.sv?'Sauvegardé dans ton compte. Toi seul le vois.':'Gardé sur ce téléphone. Pour ne pas le perdre, connecte-toi à ton compte côté hockey (le bouton en haut à droite).')+'</div></div>';}
CA.b=caLit();window.addEventListener('storage',function(e){if(e.key==='carnet'){caFus(caLit());caRe();}});
'''

CSS = r'''
.ca-jo{margin-left:auto;padding:6px 11px;border:1px solid var(--line2);border-radius:8px;background:none;color:var(--acc2);font:inherit;font-size:16px;font-weight:600;white-space:nowrap;cursor:pointer}
.ca-jo.on{color:var(--ok)}
.ca-k{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:8px}
.ca-k small{display:block;font-size:16px;color:var(--muted)}.ca-k b{font-size:18px;color:var(--fg);white-space:nowrap}
.ca-c .up{color:var(--ok)}
.ca-v b{display:block;font-size:16px;color:var(--fg)}.ca-v span{display:block;margin-top:3px;font-size:16px;line-height:1.45;color:var(--fg2)}
.ca-i{display:flex;align-items:center;justify-content:space-between;gap:12px;width:100%;padding:10px 0;border:0;border-top:1px solid var(--line);background:none;color:var(--fg);font:inherit;text-align:left;cursor:pointer}
.ca-li{margin-top:8px}.ca-in{min-width:0}.ca-in b{display:block;font-size:16px;font-weight:600;overflow-wrap:anywhere}.ca-in small{display:block;margin-top:2px;font-size:16px;color:var(--muted)}
.ca-ir{font-size:16px;font-weight:700;white-space:nowrap;color:var(--fg2)}
.ca-pl{display:block;width:100%;min-height:46px;margin:12px 0 8px;border:0;border-radius:10px;background:var(--enc);color:#fff;font:inherit;font-size:16px;font-weight:700;cursor:pointer}
.ca-f{position:fixed;inset:0;z-index:400;display:flex;align-items:flex-end;justify-content:center;background:#0f1b2d99}
.ca-w{width:100%;max-width:520px;max-height:92vh;overflow:auto;padding:18px 16px calc(18px + env(safe-area-inset-bottom));border:1px solid var(--line2);border-radius:16px 16px 0 0;background:var(--panel);color:var(--fg)}
.ca-t{margin-bottom:8px;font-size:18px;font-weight:700}.ca-n{margin-bottom:12px;font-size:16px;color:var(--fg2);overflow-wrap:anywhere}
.ca-w label,.ca-l{display:block;margin-bottom:12px;font-size:16px;color:var(--fg2)}.ca-l{margin-bottom:6px}
.ca-w input{display:block;width:100%;min-height:46px;margin-top:5px;padding:8px 12px;border:1px solid var(--line2);border-radius:10px;background:var(--panel2);color:var(--fg);font:inherit;font-size:16px;box-sizing:border-box}
.ca-2{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:end}
.ca-r{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}
.ca-r button,.ca-b button{min-height:44px;border:1px solid var(--line2);border-radius:10px;background:none;color:var(--fg);font:inherit;font-size:16px;font-weight:600;cursor:pointer}
.ca-r button.on{border-color:var(--acc);background:var(--accbg);color:var(--acc2)}
.ca-e{min-height:20px;margin-top:8px;font-size:16px;color:var(--bad)}
.ca-b{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:4px}.ca-b .ok{border-color:var(--acc);background:var(--enc);color:#fff}
.ca-s{display:block;width:100%;min-height:44px;margin-top:10px;border:0;background:none;color:var(--fg2);font:inherit;font-size:16px;text-decoration:underline;cursor:pointer}
@media (min-width:640px){.ca-f{align-items:center}.ca-w{border-radius:16px}}
'''
