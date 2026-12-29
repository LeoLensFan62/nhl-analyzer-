# -*- coding: utf-8 -*-
"""« Demande à l'admin » : un petit chat entre une personne qui visite le site et l'admin (page /demande).
- avec un compte hockey : la conversation suit le compte ;
- sans compte : elle est liee au telephone par un code secret (seule son empreinte est gardee ici) ;
- l'admin (ADMIN_USER) voit toutes les demandes au meme endroit et repond.
Les alertes sur le telephone passent par alertes.py (facultatif)."""
import hashlib, html, json, re, secrets, threading, time

H = {}                 # db, kv_get, kv_set, alertes (module ou None), admin (fonction), limite, ajoute, ip
_lk = threading.RLock()
MAX_TXT = 1000; MAX_MSG = 100; MAX_CONV = 400; GARDE = 365 * 86400
SUJETS = ("Une question", "Un problème sur le site", "Mon compte", "Mes données", "Autre chose")
TABLE = ("CREATE TABLE IF NOT EXISTS demandes(id TEXT PRIMARY KEY,tk TEXT NOT NULL,uid INTEGER NOT NULL,nom TEXT NOT NULL,js TEXT NOT NULL,"
         "maj BIGINT NOT NULL,na INTEGER NOT NULL DEFAULT 0,nu INTEGER NOT NULL DEFAULT 0)")
_COL = "id,tk,uid,nom,js,maj,na,nu"
_SALE = re.compile("[\x00-\x09\x0b-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\ud800-\udfff]")

def init(**k): H.update(k)

def propre(t, n=MAX_TXT):
    t = _SALE.sub("", str(t if isinstance(t, str) else "").replace("\r\n", "\n").replace("\t", " "))
    return re.sub(r"\n{3,}", "\n\n", t).strip()[:n]

def _emp(t): return hashlib.sha256(("dm:" + t).encode()).hexdigest()
def _conv(r):
    if not r: return None
    d = json.loads(r[4]); return {"id": r[0], "tk": r[1], "uid": int(r[2]), "nom": r[3], "s": d.get("s") or "", "m": d.get("m") or [], "ep": d.get("ep") or "", "maj": int(r[5]), "na": int(r[6]), "nu": int(r[7])}
def _un(ou, *a): return _conv(H["db"].q("SELECT " + _COL + " FROM demandes WHERE " + ou, a, "one"))
def _garder(c):
    js = json.dumps({"s": c["s"], "m": c["m"][-MAX_MSG:], "ep": c["ep"]}, separators=(",", ":"), ensure_ascii=True)
    H["db"].q("INSERT INTO demandes(" + _COL + ") VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET tk=excluded.tk,uid=excluded.uid,nom=excluded.nom,js=excluded.js,maj=excluded.maj,na=excluded.na,nu=excluded.nu",
              (c["id"], c["tk"], c["uid"], c["nom"], js, c["maj"], c["na"], c["nu"]))
def _oter(i): H["db"].q("DELETE FROM demandes WHERE id=?", (i,))
def oublier_compte(uid): H["db"].q("DELETE FROM demandes WHERE uid=?", (int(uid),))

def _mienne(u, tk):
    """La conversation de la personne : celle de son compte, ou celle de son telephone. Une conversation commencee sans compte rejoint le compte."""
    t = _un("tk=?", _emp(tk)) if isinstance(tk, str) and 30 < len(tk) < 80 else None
    if not u: return t if t and not t["uid"] else None
    c = _un("uid=?", u["id"])
    if t and not t["uid"]:
        if c:
            c["m"] = sorted(c["m"] + t["m"], key=lambda m: m[1])[-MAX_MSG:]; c["na"] += t["na"]; c["nu"] += t["nu"]; c["maj"] = max(c["maj"], t["maj"]); c["ep"] = c["ep"] or t["ep"]; _oter(t["id"])
        else: c = t; c["uid"] = u["id"]; c["nom"] = u["name"]; c["tk"] = ""
        _garder(c)
    return c

def _menage():
    H["db"].q("DELETE FROM demandes WHERE maj<?", (int(time.time()) - GARDE,))

def _prevenir(eps, titre, texte, tag, foot=False, parti=None):
    """Reveille les telephones, sans faire attendre la personne qui ecrit."""
    A = H.get("alertes"); eps = [e for e in eps if e]
    if A is None or not eps: return
    def go():
        try:
            for ep in eps: A.dire(ep, titre, texte, "/demande", tag)
            for ep, r in A.envoyer(eps).items():
                if r == "parti" and parti: parti(ep)
        except Exception as e: print("demandes : alerte KO", type(e).__name__)
    threading.Thread(target=go, daemon=True).start()

def _tels():
    r = H["kv_get"]("dm:tel")
    try: L = json.loads(r[0]) if r else []
    except (ValueError, TypeError): L = []
    return [e for e in L if isinstance(e, str)]
def _tel_admin(ep, on):
    with _lk:
        L = [e for e in _tels() if e != ep]
        if on: L = (L + [ep])[-5:]
        H["kv_set"]("dm:tel", json.dumps(L))

def _vue(c): return [{"a": m[0], "t": m[1], "x": m[2]} for m in c["m"]]
def _err(t): return {"ok": False, "err": t}

def api(h, u, b):
    q = str(b.get("q") or ""); adm = bool(u) and H["admin"](u); now = int(time.time())
    if q[:2] == "a-":
        if not adm: return _err("Accès réservé à l'administrateur.")
        return _api_admin(q, b, now)
    with _lk:
        if q == "n":
            if adm: return {"ok": True, "n": int(H["db"].q("SELECT COUNT(*) FROM demandes WHERE na>0", (), "one")[0]), "admin": True}
            c = _mienne(u, b.get("tk")); return {"ok": True, "n": c["nu"] if c else 0}
        if q == "lire":
            if adm: return {"ok": True, "admin": True, "moi": u["name"]}
            c = _mienne(u, b.get("tk"))
            if c and c["nu"] and b.get("vu"): c["nu"] = 0; _garder(c)
            return {"ok": True, "moi": u["name"] if u else None, "m": _vue(c) if c else [], "s": c["s"] if c else "", "lu": bool(c and not c["na"]), "tel": bool(c and c["ep"] and c["ep"] == b.get("ep"))}
        if adm: return _err("Tu es l'admin : les demandes arrivent chez toi.")
        if q == "ecrire":
            m = propre(b.get("m"))
            if len(m) < 2: return _err("Écris ta demande avant de l'envoyer.")
            c = _mienne(u, b.get("tk")); ip = H["ip"](h); tk = None
            if H["limite"]("dmi:" + ip, 3600) >= 40 or (c and H["limite"]("dmc:" + c["id"], 300) >= 10) or H["limite"]("dmt", 3600) >= 200:
                return _err("Beaucoup de messages d'un coup. Réessaie dans quelques minutes.")
            if not c:
                if H["limite"]("dmn:" + ip, 3600) >= 5: return _err("Trop de nouvelles demandes. Réessaie plus tard.")
                _menage()
                if H["db"].q("SELECT COUNT(*) FROM demandes", (), "one")[0] >= MAX_CONV: return _err("Il y a trop de demandes en attente. Réessaie plus tard.")
                nom = u["name"] if u else " ".join(propre(b.get("nom"), 30).split())
                if not nom: return _err("Écris ton prénom ou ton pseudo, pour que l'admin sache qui tu es.")
                if not u: tk = secrets.token_urlsafe(32)
                s = b.get("s"); c = {"id": secrets.token_hex(8), "tk": _emp(tk) if tk else "", "uid": u["id"] if u else 0, "nom": nom, "s": s if s in SUJETS else SUJETS[-1], "m": [], "ep": "", "maj": now, "na": 0, "nu": 0}
                H["ajoute"]("dmn:" + ip)
            for k in ("dmi:" + ip, "dmc:" + c["id"], "dmt"): H["ajoute"](k)
            c["m"].append([0, now, m]); c["maj"] = now; c["na"] += 1; c["nu"] = 0; _garder(c)
            _prevenir(_tels(), "Demande de " + c["nom"], m.replace("\n", " ")[:140], "dm:" + c["id"], parti=lambda ep: _tel_admin(ep, False))
            r = {"ok": True, "m": _vue(c), "s": c["s"], "lu": False}
            if tk: r["tk"] = tk
            return r
        c = _mienne(u, b.get("tk"))
        if q == "efface":
            if c: _oter(c["id"])
            return {"ok": True}
        if q == "tel":
            A = H.get("alertes"); ep = b.get("ep")
            if A is None or not A.adresse_ok(ep): return _err("Ce navigateur ne permet pas les alertes.")
            if not c: return _err("Envoie d'abord ta demande.")
            c["ep"] = ep if b.get("on") else ""; _garder(c); return {"ok": True}
    return _err("Demande inconnue.")

def _api_admin(q, b, now):
    with _lk:
        if q == "a-liste":
            L = [_conv(r) for r in H["db"].q("SELECT " + _COL + " FROM demandes ORDER BY CASE WHEN na>0 THEN 0 ELSE 1 END,maj DESC LIMIT 200", (), "all") or []]
            return {"ok": True, "tel": b.get("ep") in _tels() if b.get("ep") else False,
                    "l": [{"id": c["id"], "nom": c["nom"], "cpt": bool(c["uid"]), "s": c["s"], "n": c["na"], "t": c["maj"], "d": (c["m"][-1][2][:90] if c["m"] else ""), "a": c["m"][-1][0] if c["m"] else 0} for c in L]}
        if q == "a-tel":
            A = H.get("alertes"); ep = b.get("ep")
            if A is None or not A.adresse_ok(ep): return _err("Ce navigateur ne permet pas les alertes.")
            _tel_admin(ep, bool(b.get("on")))
            if b.get("on"): _prevenir([ep], "Les alertes marchent", "Une alerte arrivera à chaque nouvelle demande.", "dm:essai", parti=lambda e: _tel_admin(e, False))
            return {"ok": True}
        c = _un("id=?", str(b.get("id") or "")[:32])
        if q == "a-efface":
            if c: _oter(c["id"])
            return {"ok": True}
        if not c: return _err("Cette conversation n'existe plus.")
        if q == "a-lire":
            if c["na"] and b.get("vu"): c["na"] = 0; _garder(c)
        elif q == "a-rep":
            m = propre(b.get("m"))
            if not m: return _err("Écris ta réponse avant de l'envoyer.")
            c["m"].append([1, now, m]); c["maj"] = now; c["na"] = 0; c["nu"] += 1; _garder(c)
            def parti(ep, i=c["id"]):
                with _lk:
                    x = _un("id=?", i)
                    if x and x["ep"] == ep: x["ep"] = ""; _garder(x)
            _prevenir([c["ep"]], "L'admin t'a répondu", m.replace("\n", " ")[:140], "dm:rep", parti=parti)
        else: return _err("Demande inconnue.")
        return {"ok": True, "id": c["id"], "nom": c["nom"], "cpt": bool(c["uid"]), "s": c["s"], "m": _vue(c), "lu": not c["nu"]}

# ---------------- la page /demande ----------------
try:
    from cartes import POLICES as _POL
except ImportError: _POL = ""
_CSS = r'''
:root{color-scheme:light}*{box-sizing:border-box}[hidden]{display:none!important}
body{margin:0;background:linear-gradient(#fff 0 7px,#f7c62f 7px) 0 0/100% 13px no-repeat #e3edf4;padding-top:13px;color:#0f1b2d;font:16px/1.5 "Sofia Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:680px;margin:0 auto;padding:14px 16px calc(28px + env(safe-area-inset-bottom))}
a{color:#1a4a99;text-underline-offset:3px}
.haut{display:flex;justify-content:space-between;gap:10px}
.r,button{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:44px;padding:8px 16px;border:1px solid #0f1b2d66;border-radius:12px;background:#fff;color:#0f1b2d;font:inherit;font-size:16px;font-weight:600;text-decoration:none;cursor:pointer}
button:disabled{opacity:.55;cursor:default}button.go{border-color:#12171c;background:#12171c;color:#fff}button.lien{min-height:44px;padding:0;border:0;color:#3f4e61;font-size:16px;font-weight:500;text-decoration:underline;text-underline-offset:3px}
:focus-visible{outline:2px solid #1a4a99;outline-offset:2px}
h1{font:900 36px/.95 "Sofia Titre","Arial Narrow",sans-serif;text-transform:uppercase;margin:18px 0 10px}h2{font:900 26px/1 "Sofia Titre","Arial Narrow",sans-serif;text-transform:uppercase;margin:0 0 4px}.m{margin:0 0 14px;color:#3f4e61;font-size:16px}
label{display:block;margin:0 0 12px;font-size:16px;font-weight:600}
input,select,textarea{display:block;width:100%;margin-top:5px;padding:11px 12px;border:1px solid #0f1b2d66;border-radius:12px;background:#fff;color:#0f1b2d;font:inherit;font-size:16px}
textarea{min-height:96px;resize:vertical}
.err{margin:0 0 10px;color:#a3121b;font-size:16px}.bien{margin:0 0 10px;color:#0a5c34;font-size:16px}
.fil{display:flex;flex-direction:column;gap:8px;margin:0 0 14px;padding:0;list-style:none}
.fil li{max-width:86%;border:1px solid #0f1b2d24;padding:9px 13px;border-radius:16px 16px 16px 5px;background:#edf3f7;white-space:pre-wrap;overflow-wrap:anywhere}
.fil li.moi{border-color:#1f5fbf40;align-self:flex-end;border-radius:16px 16px 5px 16px;background:#dbe6fb}
.fil small{display:block;margin-top:3px;color:#3f4e61;font-size:16px}
.lu{margin:-6px 0 12px;color:#3f4e61;font-size:16px;text-align:right}
.cv{display:block;width:100%;margin:0 0 8px;padding:12px 14px;border-radius:14px;background:#fff;text-align:left;font-weight:400}
.cv b{font-size:16px}.cv span{display:block;color:#3f4e61;font-size:16px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cv.neuf{border-color:#1f5fbf}.nb{display:inline-block;min-width:22px;padding:1px 7px;border-radius:11px;background:#1f5fbf;color:#fff;font-size:16px;font-weight:700;text-align:center;font-style:normal}
.bas{margin-top:20px;padding-top:12px;border-top:1px solid #0f1b2d24}
details summary{min-height:44px;display:flex;align-items:center;color:#1a4a99;font-size:16px;cursor:pointer}ol{padding-left:20px}
'''
def page(foot=False):
    r = ("/foot/", "foot") if foot else ("/", "hockey")
    op = "".join("<option>" + html.escape(s) + "</option>" for s in SUJETS)
    return ('<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#e3edf4">'
            '<meta name="robots" content="noindex"><title>Demande à l’admin</title>' + (H["alertes"].TETE if H.get("alertes") else "") + '<style>' + _POL + _CSS + '</style></head><body><main>'
            '<div class="haut"><a class="r" href="' + r[0] + '">← Retour au ' + r[1] + '</a></div>'
            '<div id="vis" hidden><h1>Demande à l’admin</h1><p class="m" id="intro">Une question, un problème, une demande sur tes données ? Écris ici. L’admin te répondra sur cette page.</p>'
            '<ul class="fil" id="fil" role="log" aria-live="polite"></ul><p class="lu" id="lu" hidden></p>'
            '<form id="f"><div id="neuf"><label id="lnom">Ton prénom ou ton pseudo<input id="nom" maxlength="30" autocomplete="nickname"></label><label>Sujet<select id="suj">' + op + '</select></label></div>'
            '<label>Ton message<textarea id="msg" maxlength="1000" placeholder="Écris ta demande ici"></textarea></label><p class="err" id="err" role="alert" hidden></p><button class="go" id="env">Envoyer</button></form>'
            '<div class="bas"><div id="tel"></div><p class="m" id="garde"></p><details id="cpt"><summary>J’ai un compte</summary><form id="lf"><label>Pseudo<input id="lu1" autocomplete="username" maxlength="20" autocapitalize="none"></label><label>Mot de passe<input id="lp1" type="password" autocomplete="current-password" maxlength="72"></label><p class="err" id="lerr" role="alert" hidden></p><button>Se connecter</button></form></details>'
            '<button class="lien" id="eff" hidden>Effacer ma conversation</button><p class="m">N’écris jamais ton mot de passe dans un message. <a href="/mentions' + ("?foot" if foot else "") + '#vie">Vie privée</a></p></div></div>'
            '<div id="adm" hidden><h1>Demandes reçues</h1><div id="atel"></div><div id="liste"></div></div>'
            '<div id="une" hidden><button id="ret" style="margin-top:14px">← Toutes les demandes</button><h1 id="qui"></h1><p class="m" id="quoi"></p><ul class="fil" id="afil" role="log" aria-live="polite"></ul><p class="lu" id="alu" hidden></p>'
            '<form id="af"><label>Ta réponse<textarea id="amsg" maxlength="1000"></textarea></label><p class="err" id="aerr" role="alert" hidden></p><button class="go" id="aenv">Répondre</button></form><div class="bas"><button class="lien" id="aeff">Effacer cette conversation</button></div></div>'
            '<p id="att" class="m" role="status">Chargement…</p><noscript>Cette page a besoin de JavaScript.</noscript></main><script src="/demande.js?v=' + VPAGE + '"></script></body></html>')

PAGEJS = r'''(function(){'use strict';
var $=function(i){return document.getElementById(i);},EP='',ADM=0,ID='',SIG='',NB=0,DER=Date.now(),TM=0,MOI=null,OCC=0;
function get(k){try{return localStorage.getItem(k)||'';}catch(e){return '';}}
function set(k,v){try{if(v)localStorage.setItem(k,v);else localStorage.removeItem(k);}catch(e){}}
function post(u,o){return fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(o)}).then(function(r){return r.json();});}
function api(o){o.tk=get('dm_tk');if(EP&&!o.ep)o.ep=EP;return post('/api/demande',o);}
function dit(id,t){var e=$(id);e.textContent=t||'';e.hidden=!t;}
function quand(t){var d=new Date(t*1000),n=new Date(),h=('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2);return d.toDateString()===n.toDateString()?h:d.toLocaleDateString('fr-FR',{day:'numeric',month:'short'})+' à '+h;}
function fil(id,L,moi,autre){var u=$(id),s=JSON.stringify(L);if(u._s===s)return false;var plus=u._s!==undefined&&L.length>u.children.length;u._s=s;u.textContent='';L.forEach(function(m){var li=document.createElement('li');if(m.a===moi)li.className='moi';li.appendChild(document.createTextNode(m.x));var p=document.createElement('small');p.textContent=(m.a===moi?'Toi':autre)+', '+quand(m.t);li.appendChild(p);u.appendChild(li);});return plus;}
function panne(){$('att').hidden=false;$('att').textContent='Le site ne répond pas. Nouvel essai dans un instant…';}
function montre(v){['vis','adm','une'].forEach(function(i){$(i).hidden=i!==v;});$('att').hidden=true;}
/* ---- la personne qui ecrit ---- */
function visiteur(d){montre('vis');MOI=d.moi;if(d.tk)set('dm_tk',d.tk);NB=d.m.length;if(fil('fil',d.m,0,'Admin')&&d.m[NB-1].a===1)DER=Date.now();
$('neuf').hidden=NB>0;$('lnom').hidden=!!MOI;$('eff').hidden=!NB;$('cpt').hidden=!!MOI;set('dm',NB?'1':'');
var der=NB?d.m[NB-1]:null;dit('lu',der&&der.a===0?(d.lu?'Vu par l’admin':'Envoyé, pas encore lu'):'');
$('garde').textContent=MOI?'Tu écris avec ton compte '+MOI+'. Tu retrouveras la réponse ici sur tous tes appareils.':'Sans compte, la conversation reste sur ce téléphone, dans ce navigateur.';
tel('tel',NB>0,d.tel,'Me prévenir de la réponse','Une alerte arrivera sur ce téléphone avec la réponse.');}
/* ---- l'admin ---- */
function liste(d){montre('adm');var z=$('liste');z.textContent='';if(!d.l.length){var p=document.createElement('p');p.className='m';p.textContent='Aucune demande pour le moment.';z.appendChild(p);}
d.l.forEach(function(c){var b=document.createElement('button');b.className='cv'+(c.n?' neuf':'');var t=document.createElement('b');t.textContent=c.nom+' ';b.appendChild(t);if(c.n){var n=document.createElement('i');n.className='nb';n.textContent=c.n;n.setAttribute('aria-label',c.n+' non lu'+(c.n>1?'s':''));b.appendChild(n);}
[c.s+' · '+quand(c.t)+' · '+(c.cpt?'avec compte':'sans compte'),(c.a?'Toi : ':'')+c.d].forEach(function(x){var s=document.createElement('span');s.textContent=x;b.appendChild(s);});b.onclick=function(){ID=c.id;$('amsg').value='';$('afil')._s=undefined;dit('aerr');va();window.scrollTo(0,0);};z.appendChild(b);});
tel('atel',true,d.tel,'Me prévenir des nouvelles demandes','Ce téléphone te prévient à chaque demande.');}
function une(d){montre('une');$('qui').textContent=d.nom;$('quoi').textContent=d.s+' · '+(d.cpt?'compte vérifié':'sans compte : ce nom n’est pas vérifié. Avant de toucher à un compte, demande à la personne de se connecter et de réécrire ici.');fil('afil',d.m,1,d.nom);var x=d.m[d.m.length-1];dit('alu',x&&x.a===1?(d.lu?'Réponse lue':'Réponse pas encore lue'):'');}
/* ---- alertes sur ce telephone ---- */
function ios(){return /iPhone|iPad|iPod/.test(navigator.userAgent)||(/Macintosh/.test(navigator.userAgent)&&navigator.maxTouchPoints>1);}
function peut(){return 'serviceWorker' in navigator&&'PushManager' in window&&'Notification' in window;}
function tel(id,oui,on,txt,fait){var z=$(id),k=[oui,on].join();if(z._k===k||z._occ)return;z._k=k;z.textContent='';if(!oui)return;
var p=document.createElement('p'),b=document.createElement('button');p.className='m';b.type='button';
if(on){p.className='bien';p.textContent=fait;b.className='lien';b.textContent='Couper';b.onclick=function(){b.disabled=true;api({q:ADM?'a-tel':'tel',ep:EP,on:0}).then(function(){z._k='';va();},function(){b.disabled=false;});};z.appendChild(p);z.appendChild(b);return;}
b.textContent=txt;z.appendChild(b);z.appendChild(p);b.style.marginBottom='10px';
b.onclick=function(){if(!peut()){p.textContent=ios()?'Sur iPhone : touche Partager dans Safari, puis « Sur l’écran d’accueil ». Ouvre le site avec la nouvelle icône, reviens ici et active les alertes.'+(ADM?'':' Pour y retrouver ta conversation, il faut un compte.'):'Ce navigateur ne permet pas les alertes. Essaie avec Chrome ou Firefox.';return;}
z._occ=1;b.disabled=true;p.textContent='Un instant…';Notification.requestPermission().then(function(r){if(r!=='granted')throw new Error('Il faut autoriser les notifications de ce site dans ton navigateur.');return post('/api/alertes',{q:'cle'});})
.then(function(d){if(!d||!d.ok||(ios()&&!d.ios))throw new Error('Les alertes ne sont pas disponibles pour le moment.');return navigator.serviceWorker.register('/sw.js',{scope:'/'}).then(function(){return navigator.serviceWorker.ready;}).then(function(g){return g.pushManager.getSubscription().then(function(s){if(s)return s;var c=d.cle.replace(/-/g,'+').replace(/_/g,'/');while(c.length%4)c+='=';c=atob(c);var u=new Uint8Array(c.length);for(var i=0;i<c.length;i++)u[i]=c.charCodeAt(i);return g.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:u});});});})
.then(function(s){return api({q:ADM?'a-tel':'tel',ep:s.endpoint,on:1}).then(function(d){if(!d||!d.ok)throw new Error((d&&d.err)||'');EP=s.endpoint;});})
.then(function(){z._occ=0;z._k='';va();}).catch(function(e){z._occ=0;b.disabled=false;var t=e&&e.message||'';p.textContent=/^(Il faut|Les alertes|Ce navig|Envoie)/.test(t)?t:'Impossible d’activer les alertes. Réessaie dans un moment.';});};}
/* ---- rafraichir ---- */
function va(){clearTimeout(TM);if(OCC){prog();return;}var id=ID,vu=document.hidden?0:1;return api(ADM?(id?{q:'a-lire',id:id,vu:vu}:{q:'a-liste'}):{q:'lire',vu:vu}).then(function(d){if(id!==ID||OCC)return;
if(!d||!d.ok){if(ADM&&id){ID='';va();return;}if(ADM){ADM=0;va();return;}throw 0;}if(d.admin){ADM=1;set('dm','1');va();return;}if(!ADM)visiteur(d);else if(id)une(d);else liste(d);prog();}).catch(function(){panne();prog();});}
function prog(){clearTimeout(TM);if(document.hidden)return;TM=setTimeout(va,Date.now()-DER<180000?6000:25000);}
document.addEventListener('visibilitychange',function(){if(!document.hidden){DER=Date.now();va();}});
function envoie(f,b,z,e,o,ok){f.addEventListener('input',function(){dit(e);});f.addEventListener('submit',function(ev){ev.preventDefault();if(OCC)return;var t=$(z).value.trim();if(!t){dit(e,ADM?'Écris ta réponse avant de l’envoyer.':'Écris ta demande avant de l’envoyer.');$(z).focus();return;}dit(e);OCC=1;$(b).disabled=true;DER=Date.now();
api(o(t)).then(function(d){OCC=0;$(b).disabled=false;if(!d||!d.ok){dit(e,(d&&d.err)||'Le message n’est pas parti. Réessaie.');return;}$(z).value='';ok(d);}).catch(function(){OCC=0;$(b).disabled=false;dit(e,'Le message n’est pas parti. Vérifie ta connexion et réessaie.');});});}
envoie($('f'),'env','msg','err',function(t){return {q:'ecrire',m:t,nom:$('nom').value,s:$('suj').value};},function(d){d.moi=MOI;visiteur(d);va();});
envoie($('af'),'aenv','amsg','aerr',function(t){return {q:'a-rep',id:ID,m:t};},function(d){une(d);});
$('ret').onclick=function(){ID='';va();window.scrollTo(0,0);};
$('eff').onclick=function(){if(!confirm('Effacer toute ta conversation avec l’admin ?'))return;api({q:'efface'}).then(function(d){if(d&&d.ok){set('dm_tk','');va();}});};
$('aeff').onclick=function(){if(!confirm('Effacer cette conversation pour toi et pour la personne ?'))return;api({q:'a-efface',id:ID}).then(function(d){if(d&&d.ok){ID='';va();}});};
$('lf').addEventListener('submit',function(e){e.preventDefault();dit('lerr');post('/api/login',{u:$('lu1').value,p:$('lp1').value}).then(function(d){$('lp1').value='';if(!d||!d.ok){dit('lerr',(d&&d.err)||'Connexion impossible.');return;}$('cpt').open=false;va();}).catch(function(){dit('lerr','Connexion impossible. Réessaie.');});});
(peut()&&Notification.permission==='granted'?navigator.serviceWorker.getRegistration('/').then(function(r){return r?r.pushManager.getSubscription():null;}).then(function(s){if(s)EP=s.endpoint;}).catch(function(){}):Promise.resolve()).then(va);
})();
'''
VPAGE = hashlib.sha1(PAGEJS.encode()).hexdigest()[:10]

def fichier(chemin, foot=False):
    if chemin.rstrip("/") == "/demande": return (page(foot).replace("#e3edf4", "#a9d793") if foot else page()).encode(), "text/html; charset=utf-8", "no-store"
    if chemin == "/demande.js": return PAGEJS.encode(), "text/javascript; charset=utf-8", "public, max-age=86400"
    return None

# ---------------- cote pages hockey et foot : le lien du menu et la pastille ----------------
JS = r'''
/* ===== demande a l'admin : lien du menu et pastille quand il y a un message non lu ===== */
var DMN=0;
function dmMenu(){return '<div class="drw-s"><div class="drw-r"><a class="drw-go dm-l" href="/demande'+(location.pathname.indexOf('/foot')===0?'?foot':'')+'"><span class="drw-ic">&#128172;</span>'+(DMN&&typeof ME!=='undefined'&&ME&&ME.admin?'Demandes reçues':'Demande à l’admin')+(DMN?' <i class="drw-nb dm-n">'+DMN+'</i>':'')+'</a></div></div>';}
function dmPas(){var b=document.querySelector('.bnav [data-bn="menu"],.bnav [data-bn="plus"]');if(b)b.classList.toggle('dm-on',DMN>0);var p=document.querySelector('.ml-dm');if(p){var i=p.querySelector('i');if(DMN&&!i){i=document.createElement('i');i.className='dm-n';p.appendChild(i);}if(i){if(DMN)i.textContent=DMN;else i.remove();}}
[].forEach.call(document.querySelectorAll('#drw .dm-l'),function(a){var d=document.createElement('div');d.innerHTML=dmMenu();a.innerHTML=d.querySelector('a').innerHTML;});if(typeof NV!=='undefined'&&NV.v==='plus')prRe();}
function dmVoir(){if(document.hidden)return;var k='',on=0;try{k=localStorage.getItem('dm_tk')||'';on=localStorage.getItem('dm');}catch(e){}if(!on&&!(typeof ME!=='undefined'&&ME&&ME.admin))return;
fetch('/api/demande',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({q:'n',tk:k})}).then(function(r){return r.json();}).then(function(d){if(d&&d.ok&&d.n!==DMN){DMN=d.n;dmPas();}}).catch(function(){});}
setTimeout(dmVoir,5000);setInterval(dmVoir,60000);document.addEventListener('visibilitychange',function(){if(!document.hidden)setTimeout(dmVoir,1500);});
'''
CSS = r'''
.dm-l{text-decoration:none}.dm-n{display:inline-block;min-width:20px;margin-left:6px;padding:1px 6px;border-radius:10px;background:var(--live);color:#fff;font-size:16px;font-weight:700;font-style:normal;text-align:center}
.bnav button.dm-on::after{content:"";position:absolute;top:10px;left:calc(50% + 8px);width:8px;height:8px;border-radius:50%;background:var(--live)}
.ml-dm{display:inline-flex;align-items:center;justify-content:center;min-height:44px;margin:0 0 12px;padding:8px 18px;border:0;border-radius:12px;background:var(--panel);color:var(--fg);font-size:16px;font-weight:700;text-decoration:none}
'''
