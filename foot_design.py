# -*- coding: utf-8 -*-
# ================== LE DESIGN DU SITE ==================
# Un seul theme sombre et sobre, pense d'abord pour le telephone. (version FOOT)
# Polices du telephone (aucune police a telecharger), tres peu d'animations.
CSS = r'''
:root{--r:16px;--r2:12px;--top:60px;--bn:66px}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%;scroll-padding-top:calc(var(--top) + 8px)}
body{margin:0;background:var(--bg) var(--pts) 0 0/14px 14px;color:var(--fg);font:15px/1.45 var(--f);-webkit-font-smoothing:antialiased;-webkit-tap-highlight-color:transparent;min-height:100vh;padding-bottom:calc(var(--bn) + env(safe-area-inset-bottom) + 12px);font-variant-numeric:tabular-nums}
button,input,select,textarea{font:inherit;color:inherit}
button{cursor:pointer;-webkit-appearance:none;appearance:none}
button:disabled{cursor:default;opacity:.5}
img{max-width:100%}
a{color:var(--acc2)}
b,strong{font-weight:700}
:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.hide,.none.hide{display:none!important}
body.lig .nhlonly{display:none!important}
body:not(.lig) #khlv{display:none}
body.notabs .tabs{display:none!important}
.wrap{max-width:760px;margin:0 auto;padding:0 14px 20px}

/* ---------- barre du haut ---------- */
.topbar{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:8px;height:var(--top);margin:0 -14px;padding:10px 14px;background:var(--bg);border-bottom:1px solid var(--line)}
.menub{flex:none;display:flex;align-items:center;gap:8px;height:40px;padding:0 12px 0 10px;border:1px solid var(--line2);border-radius:12px;background:var(--panel)}
.menub b{font-size:13px;font-weight:700}
.hb{display:inline-flex;flex-direction:column;gap:4px;width:18px}
.hb i{display:block;height:2px;border-radius:2px;background:var(--fg);transition:transform .2s,opacity .2s}
body.drwon .menub .hb i:nth-child(1){transform:translateY(6px) rotate(45deg)}
body.drwon .menub .hb i:nth-child(2){opacity:0}
body.drwon .menub .hb i:nth-child(3){transform:translateY(-6px) rotate(-45deg)}
.tb-loc{display:none;align-items:center;gap:8px;min-width:0;font-size:16px;white-space:nowrap}
.tb-loc b{color:var(--acc);font-weight:800}
.tb-loc i{font-style:normal;color:var(--dim)}
@media (min-width:760px){.tb-loc{display:flex}}
.search{position:relative}
.tb-sx{flex:1;min-width:0}
.tb-sx input,#pq,#kpq,.search input{width:100%;height:40px;padding:0 46px 0 16px;border:1px solid var(--line2);border-radius:999px;background:var(--panel);color:var(--fg);font-size:15px;outline:0}
.tb-sx input::placeholder,.search input::placeholder,.authf input::placeholder{color:var(--dim)}
.tb-sx input:focus,.search input:focus,.authf input:focus{border-color:var(--acc);background:var(--panel2)}
.tb-lp{position:absolute;right:4px;top:4px;width:32px;height:32px;border:0;border-radius:50%;background:var(--acc);color:var(--acctx);font-size:14px;line-height:32px;padding:0}
.accb{flex:none;width:40px;height:40px;border:1px solid var(--line2);border-radius:50%;background:var(--panel);font-size:17px;padding:0;position:relative}
.accb.on,.accb.in{border-color:var(--acc);background:var(--accbg)}

/* ---------- marque + ligues + etat ---------- */
header{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px 2px 8px}
header h1{margin:0;font-size:14px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--fg2);line-height:1.2;min-width:0}
header h1 .sl{color:var(--dim);margin:0 1px}
header h1 .lgn,header h1 .lgk,header h1 .lgl{color:var(--dim)}
body:not(.lig) header h1 .lgn,body.khl header h1 .lgk,body.liiga header h1 .lgl{color:var(--acc)}
header h1 .p{color:var(--fg)}
header h1 small{display:block;margin-top:2px;font-size:11px;font-weight:500;letter-spacing:.02em;text-transform:none;color:var(--muted)}
.hbtns{display:flex;gap:8px;flex:none}
.refresh{height:34px;padding:0 14px;border:1px solid var(--line2);border-radius:999px;background:var(--panel);font-size:13px;font-weight:700;color:var(--fg)}
.refresh:active,.menub:active,.accb:active,.ch:active,.dchip:active,.pbtn:active,.tbtn:active,.back:active{transform:scale(.97)}
.lsw{display:grid;grid-template-columns:repeat(3,1fr);gap:4px;padding:4px;margin:0 0 8px;background:var(--panel);border:1px solid var(--line);border-radius:14px}
.lsw button{height:40px;border:0;border-radius:10px;background:transparent;color:var(--muted);font-size:15px;font-weight:800;letter-spacing:.04em;line-height:1}
.lsw button small{display:none}
.lsw button.on{background:var(--acc);color:var(--acctx)}
.sub{display:flex;align-items:center;flex-wrap:wrap;gap:4px 6px;padding:2px 2px 10px;font-size:12px;color:var(--muted)}
.sub b{color:var(--fg2)}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;vertical-align:middle;margin-right:4px;background:var(--dim);flex:none}
.dot.ok{background:var(--ok)}
.dot.warn{background:var(--warn)}
.dot.bad{background:var(--live);animation:pulse 1.4s ease-in-out infinite}
@keyframes pulse{50%{opacity:.35}}

/* ---------- questions rapides + legende ---------- */
.chips{display:flex;gap:6px;overflow-x:auto;padding:0 0 10px;margin:0 -14px;padding-left:14px;padding-right:14px;scrollbar-width:none}
.chips::-webkit-scrollbar,.daychips::-webkit-scrollbar,.sx-chips::-webkit-scrollbar,.tabs::-webkit-scrollbar{display:none}
.ch{flex:none;height:34px;padding:0 14px;border:1px solid var(--line2);border-radius:999px;background:var(--panel);color:var(--fg2);font-size:13px;font-weight:600;white-space:nowrap}
.ch.on{border-color:var(--acc);color:var(--acc2);background:var(--accbg)}
#rep:empty{display:none}
#rep{margin-bottom:12px;padding:10px 14px;background:var(--panel);border:1px solid var(--line);border-radius:var(--r);font-size:13px;color:var(--fg2);overflow-x:auto}
#rep table{width:100%;border-collapse:collapse}
#rep th,#rep td{padding:7px 4px;border-bottom:1px solid var(--line);text-align:left}
#rep th{font-size:11px;color:var(--muted);text-transform:uppercase}
#rep tr:last-child td{border-bottom:0}
.legbtn{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;margin:0 0 12px;padding:9px 14px;border:1px solid var(--line);border-radius:12px;background:var(--panel);color:var(--fg2);font-size:13px;font-weight:600;text-align:left}
.legbtn .ar{color:var(--acc);font-size:18px;font-weight:700;line-height:1}
.leg{margin:-6px 0 14px;padding:4px 16px 14px;background:var(--panel);border:1px solid var(--line);border-radius:12px;font-size:13px}
.leg dl{margin:0}
.leg dt{margin-top:14px;font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--acc)}
.leg dd{margin:6px 0 0;color:var(--muted);line-height:1.55}
.leg .k{display:inline-block;padding:1px 7px;border-radius:6px;background:var(--panel3);color:var(--fg);font-weight:700;font-size:12px}
.leg b{color:var(--fg)}
sup.m{font-size:9px;color:var(--acc2);margin-left:1px}

/* ---------- navigation : barre du bas (telephone) ---------- */
.bnav{position:fixed;left:0;right:0;bottom:0;z-index:60;display:grid;grid-template-columns:repeat(6,1fr);height:calc(var(--bn) + env(safe-area-inset-bottom));padding:0 4px env(safe-area-inset-bottom);background:var(--bg2);border-top:1px solid var(--line)}
.bnav button{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;border:0;background:transparent;color:var(--dim);font-size:11px;font-weight:600;padding:0}
.bnav svg{width:23px;height:23px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.bnav button.on{color:var(--acc)}
.bnav button.on::before{content:"";position:absolute;top:0;left:28%;right:28%;height:2px;border-radius:0 0 2px 2px;background:var(--acc)}
.bnav button.lv::after{content:"";position:absolute;top:10px;left:calc(50% + 8px);width:8px;height:8px;border-radius:50%;background:var(--live);border:2px solid var(--bg2)}
.tabs{display:flex;gap:4px;overflow-x:auto;margin-bottom:12px}
.tabs button{flex:none;padding:8px 12px;border:1px solid var(--line);border-radius:999px;background:var(--panel);color:var(--muted);font-size:13px;font-weight:600}
.tabs button.on{background:var(--acc);border-color:var(--acc);color:var(--acctx)}

/* ---------- menu lateral ---------- */
.drwo{position:fixed;inset:0;z-index:70;background:#1c1a3a99;opacity:0;pointer-events:none;transition:opacity .2s}
body.drwon .drwo{opacity:1;pointer-events:auto}
body.drwon{overflow:hidden}
.drw{position:fixed;top:0;bottom:0;left:0;z-index:80;width:min(86vw,330px);overflow-y:auto;overscroll-behavior:contain;padding:0 14px 24px;background:var(--bg2);border-right:1px solid var(--line);transform:translateX(-102%);transition:transform .22s ease}
body.drwon .drw{transform:none}
.drw-top{position:sticky;top:0;z-index:2;display:flex;align-items:center;justify-content:space-between;height:var(--top);margin:0 -14px 10px;padding:0 14px;background:var(--bg2);border-bottom:1px solid var(--line)}
.drw-top b{font-size:16px;font-weight:800}
.drw-x{width:38px;height:38px;border:1px solid var(--line2);border-radius:50%;background:var(--panel);font-size:15px;padding:0}
.drw-lg{display:grid;grid-template-columns:repeat(3,1fr);gap:4px;padding:4px;margin-bottom:10px;background:var(--panel);border:1px solid var(--line);border-radius:12px}
.drw-lg button{height:36px;border:0;border-radius:9px;background:transparent;color:var(--muted);font-weight:800;font-size:14px}
.drw-lg button.on{background:var(--acc);color:var(--acctx)}
.drw-sr{display:flex;align-items:center;gap:10px;width:100%;height:42px;margin-bottom:10px;padding:0 14px;border:1px solid var(--line2);border-radius:999px;background:var(--panel);color:var(--muted);font-size:14px;text-align:left}
.drw-s{border-radius:12px}
.drw-s.cur{background:var(--panel)}
.drw-r{display:flex;align-items:stretch}
.drw-go{flex:1;display:flex;align-items:center;gap:12px;min-height:46px;padding:0 12px;border:0;background:transparent;color:var(--fg);font-size:15px;font-weight:600;text-align:left}
.drw-s.cur .drw-go{color:var(--acc)}
.drw-s.cur{box-shadow:inset 3px 0 0 var(--acc)}
.drw-ic{width:24px;text-align:center;font-size:17px;flex:none}
.drw-nb{font-style:normal;margin-left:2px;padding:1px 8px;border-radius:999px;background:var(--panel3);color:var(--fg2);font-size:12px;font-weight:700}
.drw-live{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--live);margin-left:2px}
.drw-ex{flex:none;width:46px;border:0;background:transparent;color:var(--dim);font-size:13px}
.drw-sub{padding:2px 6px 10px 44px}
.drw-i{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:2px 8px;width:100%;padding:9px 10px;border:0;border-radius:9px;background:transparent;color:var(--fg2);font-size:13px;text-align:left}
.drw-i:active,.drw-tm:active,.drw-go:active{background:var(--panel2)}
.drw-i b{color:var(--acc2)}
.drw-i small{width:100%;color:var(--muted);font-size:11px}
.drw-i small .live{color:var(--live);font-weight:800}
.drw-mt{display:flex;align-items:center;gap:6px;font-weight:700}
.drw-mt img,.drw-tm img{width:20px;height:20px;object-fit:contain}
.drw-mt em{font-style:normal;color:var(--muted);font-weight:600}
.drw-nl{font-style:normal;font-size:10px;color:var(--muted)}
.drw-h{margin:10px 10px 4px;font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.drw-gr{display:grid;grid-template-columns:1fr 1fr;gap:2px}
.drw-tm{display:flex;align-items:center;gap:8px;padding:8px;border:0;border-radius:9px;background:transparent;color:var(--fg2);font-size:12px;text-align:left}
.drw-e{padding:8px 10px;color:var(--muted);font-size:13px}
.drw-calme{display:flex;align-items:center;justify-content:space-between;gap:12px;width:100%;margin:14px 0 6px;padding:12px 14px;border:1px solid var(--line);border-radius:12px;background:var(--panel);text-align:left}
.dc-t b{display:block;font-size:14px}
.dc-t small{display:block;color:var(--muted);font-size:12px;line-height:1.35}
.dc-s{flex:none;position:relative;width:44px;height:26px;border-radius:999px;background:var(--panel3);transition:background .2s}
.dc-s i{position:absolute;top:3px;left:3px;width:20px;height:20px;border-radius:50%;background:var(--fg2);transition:transform .2s}
.drw-calme.on .dc-s{background:var(--acc)}
.drw-calme.on .dc-s i{transform:translateX(18px);background:#fff}
.drw-f{margin-top:14px;text-align:center;font-size:11px;letter-spacing:.06em;color:var(--dim)}
.drw-flash{box-shadow:0 0 0 2px var(--acc)!important;transition:box-shadow .3s}

/* ---------- recherche ---------- */
.sx-dd{display:none;position:absolute;left:0;right:0;top:calc(100% + 6px);z-index:65;max-height:min(70vh,520px);overflow-y:auto;overscroll-behavior:contain;padding:6px;background:var(--panel);border:1px solid var(--line2);border-radius:14px;box-shadow:0 18px 40px #1c1a3a40}
.sx-dd.on{display:block}
.sx-h{display:flex;align-items:center;justify-content:space-between;margin:8px 8px 4px;font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.sx-h span{text-transform:none;letter-spacing:0;font-weight:500}
.sx-clr{border:0;background:transparent;color:var(--acc2);font-size:12px;text-transform:none;letter-spacing:0}
.sx-chips{display:flex;gap:6px;overflow-x:auto;padding:2px 6px 6px}
.sx-c{flex:none;display:flex;align-items:center;gap:6px;height:34px;padding:0 12px;border:1px solid var(--line2);border-radius:999px;background:var(--panel2);color:var(--fg2);font-size:13px;font-weight:600;white-space:nowrap}
.sx-c img{width:20px;height:20px;object-fit:contain}
.sx-i{display:flex;align-items:center;gap:10px;width:100%;padding:8px;border:0;border-radius:10px;background:transparent;text-align:left}
.sx-i:hover,.sx-i:focus,.sx-i.on{background:var(--panel2)}
.sx-ph,.sx-lg{flex:none;width:38px;height:38px;border-radius:50%;overflow:hidden;background:var(--panel3);display:grid;place-items:center}
.sx-ph img{width:100%;height:100%;object-fit:cover}
.sx-lg img{width:28px;height:28px;object-fit:contain}
.sx-ph i,.sx-lg i{font-style:normal;font-weight:800;color:var(--muted)}
.sx-tx{flex:1;min-width:0;display:flex;flex-direction:column}
.sx-n{font-size:14px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sx-n b{color:var(--acc2)}
.sx-m{font-size:12px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sx-m b{color:var(--fg2)}
.sx-go{color:var(--dim);font-size:18px}
.sx-e{padding:10px;color:var(--muted);font-size:13px;text-align:center}

/* ---------- titres, textes, etats ---------- */
h2{margin:20px 2px 10px;font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
#content>h2:first-child,#kc>h2:first-child{margin-top:6px}
.small{margin-top:8px;font-size:12px;line-height:1.5;color:var(--muted)}
.small b{color:var(--fg2)}
.tm{font-size:11px;font-weight:400;color:var(--muted)}
.plcount{margin:4px 2px 10px;font-size:12px;color:var(--muted)}
.status{padding:28px 16px;text-align:center;font-size:14px;color:var(--muted);background:var(--panel);border:1px dashed var(--line2);border-radius:var(--r)}
.status.ld::before{content:"";display:block;width:26px;height:26px;margin:0 auto 12px;border-radius:50%;border:3px solid var(--panel3);border-top-color:var(--acc);animation:spin .8s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.foot{margin:20px 0 6px;text-align:center;font-size:11px;color:var(--dim)}
.back{display:inline-flex;align-items:center;gap:6px;height:38px;margin:2px 0 12px;padding:0 14px;border:1px solid var(--line2);border-radius:999px;background:var(--panel);color:var(--fg2);font-size:13px;font-weight:600}
.moreh{margin-top:12px}
.lnk{border:0;background:transparent;color:var(--acc2);font-size:13px;font-weight:600;padding:6px 4px}
.lnk.danger{color:var(--bad)}
.ok{color:var(--ok)}
.ko{color:var(--bad)}

/* ---------- cartes ---------- */
.card{position:relative;margin-bottom:12px;padding:14px;background:var(--panel);border:1px solid var(--line);border-radius:var(--r)}
.card.islive{border-color:rgba(255,61,94,.45);box-shadow:inset 3px 0 0 var(--live)}
.card.flash{animation:flash 1.4s ease-out 1}
@keyframes flash{0%{box-shadow:0 0 0 3px var(--live)}100%{box-shadow:0 0 0 0 rgba(255,61,94,0)}}
.butbanner{position:absolute;top:0;left:0;right:0;z-index:3;padding:6px 0;border-radius:var(--r) var(--r) 0 0;background:var(--live);color:#fff;font-size:13px;font-weight:800;letter-spacing:.12em;text-align:center}
.mtop{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px}
.score{display:inline-flex;align-items:center;gap:6px;font-size:20px;font-weight:800;letter-spacing:.02em}
.flap{display:inline-block;min-width:1.1ch;padding:0 6px;border-radius:7px;background:var(--panel3);text-align:center}
.flap.chg{color:var(--live)}
.slogo{width:26px;height:26px;object-fit:contain;vertical-align:middle}
.live{display:inline-block;padding:3px 9px;border-radius:999px;background:var(--live);color:#fff;font-size:11px;font-weight:800;letter-spacing:.04em;white-space:nowrap}
.live.fin,.fin .live{background:var(--panel3);color:var(--fg2)}
.teams{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:start;gap:8px;text-align:center}
.team{min-width:0}
.logo{display:grid;place-items:center;width:58px;height:58px;margin:0 auto 6px;border-radius:50%;background:var(--panel2)}
.logo img{width:44px;height:44px;object-fit:contain}
.logo.big{width:76px;height:76px;margin:0}
.logo.big img{width:58px;height:58px}
.tn{font-size:14px;font-weight:700;line-height:1.25}
.tr{margin-top:2px;font-size:12px;color:var(--muted)}
.vs{align-self:center;margin-top:-18px;font-size:13px;font-weight:800;color:var(--dim)}
.fat{display:inline-block;margin-left:4px;color:var(--warn);font-size:11px;white-space:nowrap}
.time{margin:6px 0 10px;text-align:center;font-size:13px;font-weight:600;color:var(--acc2)}
.xg{display:flex;align-items:baseline;justify-content:space-between;margin:2px 2px 6px}
.xg .n{font-size:24px;font-weight:800;line-height:1}
.xg .n:first-child{color:var(--away)}
.xg .n:last-child{color:var(--home)}
.xg .l{font-size:10px;font-weight:800;letter-spacing:.1em;color:var(--dim)}
.bar{display:flex;gap:2px;height:8px;overflow:hidden;border-radius:999px;background:var(--panel3)}
.bar span{display:block;height:100%;transition:width .5s ease}
.bar .e{background:var(--away)}
.bar .d{background:var(--home)}
.probs{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:7px;font-size:13px;font-weight:700}
.probs>span:first-child{color:var(--away)}
.probs>span:last-child{color:var(--home);text-align:right}
.probs>span:not(:first-child):not(:last-child){font-size:11px;font-weight:500;color:var(--muted)}
.arw{margin-left:4px;font-size:11px;font-weight:700}
.arw.up{color:var(--ok)}
.arw.dn{color:var(--bad)}
.ppre,.goalies{margin-top:8px;font-size:12px;line-height:1.45;color:var(--muted)}
.scl{display:flex;flex-direction:column;gap:2px;margin-top:10px;font-size:12px}
.scl .l{font-size:10px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--dim)}
.scl .v{color:var(--muted)}
.scl .v b{color:var(--fg);font-size:13px}
.scl .v i{font-style:normal}
.sep{margin:0 6px;color:var(--dim)}
.verd{margin-top:10px;text-align:center}
.stamp{display:inline-block;padding:4px 12px;border-radius:999px;background:var(--panel3);color:var(--fg2);font-size:12px;font-weight:800}
.stamp.ok{background:rgba(47,207,124,.15);color:var(--ok)}
.stamp.ko{background:rgba(255,90,110,.15);color:var(--bad)}
.pbtn{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;margin-top:12px;padding:11px 13px;border:1px solid var(--line);border-radius:var(--r2);background:var(--panel2);color:var(--fg);font-size:13px;text-align:left}
.pbtn b{font-weight:700;white-space:nowrap}
.pbtn span{min-width:0;font-size:11px;color:var(--muted);text-align:right;line-height:1.3}
.fiablink{margin:4px 0 12px;background:var(--panel)}
.pbox{margin-top:4px}
.pbt{display:flex;align-items:center;gap:8px;margin:14px 0 6px;font-size:13px;font-weight:800}
.pbt img{width:22px;height:22px;object-fit:contain}
.gl{display:flex;align-items:center;flex-wrap:wrap;gap:4px 8px;padding:6px 0;border-bottom:1px solid var(--line);font-size:13px}
.gl:last-child{border-bottom:0}
.gl img,.glogo{width:20px;height:20px;object-fit:contain;vertical-align:middle}
.gl .sc{font-weight:700}
.gl .as{width:100%;padding-left:28px;font-size:12px;color:var(--muted)}
.pl[data-pid]{cursor:pointer;text-decoration:underline dotted var(--dim);text-underline-offset:3px}
.pch{display:inline-block;margin-left:4px;padding:1px 7px;border-radius:999px;background:var(--accbg);color:var(--acc2);font-size:11px;font-weight:800;white-space:nowrap}
.pch.pa{background:rgba(214,158,0,.13);color:var(--gold)}
.ppb{margin-left:4px;padding:0 5px;border-radius:4px;background:var(--warn);color:#fff;font-size:10px;font-weight:800}
.ot{margin-left:3px;font-size:10px;font-weight:800;color:var(--warn)}
.ticker{margin-bottom:12px;padding:12px 14px;background:var(--panel);border:1px solid var(--line);border-radius:var(--r);box-shadow:inset 3px 0 0 var(--live)}
.tickt{margin-bottom:4px;font-size:11px;font-weight:800;letter-spacing:.08em;color:var(--live)}

/* ---------- tableaux ---------- */
table.gl10,table.ptab,table.stand{width:100%;border-collapse:collapse;font-size:13px}
.gl10 th,.stand th{padding:7px 5px;border-bottom:1px solid var(--line2);font-size:10.5px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:var(--muted);text-align:right;white-space:nowrap}
.gl10 td,.stand td{padding:8px 5px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
.gl10 tr:last-child td,.stand tr:last-child td{border-bottom:0}
.gl10 .l,.stand .t{text-align:left}
.gl10 td.w{white-space:normal;font-weight:600;line-height:1.3}
.gl10 td.hl{color:var(--acc2);font-weight:800}
.gl10 tr.tot td{font-weight:800;background:var(--panel2)}
.ptab tr[data-pid]{cursor:pointer}
.ptab tr[data-pid]:active td{background:var(--panel2)}
.stand td.t{display:flex;align-items:center;gap:8px;font-weight:600;white-space:normal}
.mini{width:22px;height:22px;object-fit:contain;flex:none}
.rkm{display:inline-grid;place-items:center;min-width:24px;height:24px;border-radius:7px;background:var(--panel3);font-size:12px;font-weight:800}
.stand tr:nth-child(-n+4) .rkm{background:var(--accbg);color:var(--acc2)}
.kcut td{border-bottom:2px dashed var(--acc)!important}
.stand{background:var(--panel);border-radius:var(--r);overflow:hidden}
.card.tbl,.tbl{overflow-x:auto}

/* ---------- carte qui se retourne (buteurs / passeurs / points) ---------- */
.bcard{margin-top:12px;perspective:1100px;cursor:pointer;user-select:none;-webkit-user-select:none}
.bc-inner{display:grid;transform-style:preserve-3d;transition:transform .55s cubic-bezier(.2,.7,.2,1)}
.bc-face{grid-area:1/1;-webkit-backface-visibility:hidden;backface-visibility:hidden;border-radius:14px;background:var(--panel2);border:1px solid var(--line2);overflow:hidden}
.bc-face.bc-b{transform:rotateY(180deg)}
.bc-frame{position:relative;height:100%;padding:14px}
.bc-shine{display:none}
.k-dos .bc-frame{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;min-height:160px;text-align:center;background:linear-gradient(150deg,var(--accbg),transparent 65%)}
.bc-logos{display:flex;align-items:center;gap:14px}
.bc-logos .slogo{width:42px;height:42px}
.bc-logos span{font-size:12px;font-weight:800;color:var(--dim)}
.bc-title{margin-top:8px;font-size:17px;font-weight:800}
.bc-sub{font-size:13px;color:var(--muted)}
.bc-pepn{margin-top:4px;padding:3px 10px;border-radius:999px;background:rgba(214,158,0,.13);color:var(--gold);font-size:12px;font-weight:700}
.bc-badge{position:absolute;top:10px;right:10px;max-width:60%;padding:3px 9px;border-radius:999px;background:rgba(47,207,124,.16);color:var(--ok);font-size:11px;font-weight:800;line-height:1.3}
.bc-hint{margin-top:6px;font-size:12px;font-weight:600;color:var(--acc2)}
.bc-dots{display:flex;justify-content:center;gap:6px;margin-top:12px}
.bc-dots i{width:6px;height:6px;border-radius:50%;background:var(--line2)}
.bc-dots i.on{background:var(--acc);width:16px;border-radius:3px}
.bc-bt{display:flex;align-items:baseline;justify-content:space-between;gap:8px;margin-bottom:8px;padding-bottom:8px;border-bottom:1px solid var(--line2)}
.bc-bt span{font-size:15px;font-weight:800}
.bc-bt em{font-style:normal;font-size:11px;color:var(--muted);white-space:nowrap}
.k-but .bc-bt span{color:var(--acc2)}
.k-pas .bc-bt span{color:var(--gold)}
.bc-cols{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 14px}
.bc-th{display:flex;align-items:center;gap:6px;margin-bottom:2px;font-size:13px}
.bc-th .slogo{width:22px;height:22px}
.bc-r{display:flex;align-items:center;gap:4px;min-height:34px;padding:4px 0;border-bottom:1px solid var(--line);font-size:13px}
.bc-r:last-child{border-bottom:0}
.bc-n{flex:1;min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.bc-r .pch{margin-left:0;flex:none}
.bc-r .pch.pt{background:transparent;color:var(--muted);padding:1px 2px}
.bc-r.hit .bc-n{color:var(--ok);font-weight:700}
.bc-ok{flex:none;padding:1px 6px;border-radius:999px;background:var(--ok);color:#fff;font-size:10px;font-weight:800}
.bc-r.pep{margin:0 -6px;padding-left:6px;padding-right:6px;border-radius:8px;background:rgba(214,158,0,.08)}
.bc-r.pep .pch{background:rgba(214,158,0,.18);color:var(--gold)}
.gem{margin-right:3px;font-size:12px}
.k-pts .bc-cols{gap:0 10px}
.k-pts .bc-r{gap:3px}
.k-pts .bc-r .pch{padding:1px 5px;font-size:10.5px}
.k-pts .bc-r .pch.pt{min-width:15px;padding:0;text-align:right;font-size:10.5px}
.k-pts .bc-ok{padding:1px 4px}
.bc-whys{margin-top:10px;display:flex;flex-direction:column;gap:4px}
.bc-whys.none{display:block;font-size:12px;color:var(--muted)}
.bc-why{display:flex;gap:6px;padding:7px 9px;border-radius:9px;background:rgba(214,158,0,.08);font-size:12px;line-height:1.4;color:var(--fg2)}
.bc-foot{margin-top:10px;font-size:12px;color:var(--muted);text-align:center}
.bc-foot b{color:var(--ok)}
.bc-vide{padding:10px 0;font-size:12px;line-height:1.4;color:var(--muted);font-style:italic}

/* ---------- accueil ---------- */
.acc{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.acc>.card{margin:0}
.acc-hero,.acc-wide{grid-column:1/-1}
.acc-t{display:flex;flex-direction:column;cursor:pointer;min-width:0}
.acc-h{display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:10px;font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.acc-h span{display:flex;align-items:center;gap:6px;min-width:0}
.acc-h em{font-style:normal;font-size:16px;color:var(--dim)}
.acc-h .live{font-size:10px;padding:2px 7px}
.acc-vs{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:8px;text-align:center}
.acc-tm img{width:50px;height:50px;object-fit:contain}
.acc-tm b{display:block;font-size:16px;font-weight:800}
.acc-tm small{display:block;font-size:11px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.acc-sc{display:flex;align-items:center;gap:6px;font-size:30px;font-weight:800}
.acc-sc i{font-style:normal;color:var(--dim)}
.acc-st{margin-top:2px;font-size:12px;color:var(--live);font-weight:700}
.acc-hr{font-size:24px;font-weight:800}
.acc-hero .bar{margin-top:12px}
.acc-pc{display:flex;align-items:center;justify-content:space-between;margin-top:7px;font-size:13px;font-weight:800}
.acc-pc>span:first-child{color:var(--away)}
.acc-pc>span:last-child{color:var(--home)}
.acc-lab{font-size:11px!important;font-weight:500;color:var(--muted)!important}
.acc-r{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr) auto;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid var(--line);font-size:14px}
.acc-r:last-child{border-bottom:0}
.acc-rt{display:flex;align-items:center;gap:6px;font-weight:700;min-width:0}
.acc-rt.r{justify-content:flex-end}
.acc-rt img{width:22px;height:22px;object-fit:contain}
.acc-rs{min-width:52px;text-align:center;font-weight:800;color:var(--muted)}
.acc-r.on .acc-rs{color:var(--fg)}
.acc-re{min-width:30px;text-align:right}
.acc-re .live{font-size:10px;padding:2px 6px}
.acc-big{display:flex;align-items:center;gap:8px}
.acc-big img{width:40px;height:40px;object-fit:contain}
.acc-big b{font-size:34px;font-weight:800;line-height:1;color:var(--acc)}
.acc-big i{font-style:normal;font-size:16px;font-weight:800;color:var(--acc)}
.acc-sub{margin-top:6px;font-size:13px;font-weight:600;color:var(--fg2)}
.acc-sub small{display:block;font-weight:400;color:var(--muted)}
.acc-p{display:flex;align-items:center;gap:8px;padding:6px 0;border-bottom:1px solid var(--line);font-size:13px;cursor:pointer;min-width:0}
.acc-p:last-child{border-bottom:0}
.acc-rk{flex:none;width:18px;color:var(--dim);font-weight:800;text-align:center}
.acc-p img{flex:none;width:28px;height:28px;border-radius:50%;object-fit:cover;background:var(--panel3)}
.acc-lg img{width:22px;height:22px;border-radius:0;object-fit:contain;background:none}
.acc-pn{flex:1;min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;font-weight:600}
.acc-pn small{margin-left:4px;color:var(--muted);font-weight:400}
.acc-p b{flex:none;color:var(--acc2);font-weight:800}
.acc-e{font-size:13px;color:var(--muted);line-height:1.45}
.acc-fg{display:flex;align-items:center;gap:10px}
.acc-fg b{font-size:34px;font-weight:800;line-height:1;color:var(--acc)}
.acc-fg i{font-style:normal;font-size:16px;font-weight:800;color:var(--acc);margin-left:-8px;align-self:flex-start;margin-top:4px}
.acc-fg span{font-size:13px;color:var(--fg2);line-height:1.35}
.acc-fg small{color:var(--muted)}

/* ---------- live ---------- */
.lvhd{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px}
.lvhd>.score{font-size:20px}
.lvp{display:grid;grid-template-columns:1fr 1fr;gap:4px 10px;margin:4px 0 8px;font-size:13px}
.lvp .lt{grid-column:1/-1;font-size:11px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:var(--muted)}
.lvp>span:not(.lt):not(.lpre){display:flex;align-items:center;gap:6px;font-weight:700}
.lvp>span b{font-size:18px}
.lvp>span:nth-of-type(2) b{color:var(--away)}
.lvp>span:nth-of-type(3) b{color:var(--home)}
.lpre{grid-column:1/-1;font-size:12px;color:var(--muted)}

/* ---------- jours (a venir) ---------- */
.daychips{display:flex;gap:8px;overflow-x:auto;margin:0 -14px 12px;padding:0 14px;scrollbar-width:none}
.dchip{flex:none;display:flex;flex-direction:column;align-items:center;min-width:96px;padding:8px 14px;border:1px solid var(--line2);border-radius:12px;background:var(--panel);color:var(--fg);font-size:14px;font-weight:800}
.dchip span{font-size:11px;font-weight:500;color:var(--muted)}
.dchip.on{background:var(--acc);border-color:var(--acc);color:var(--acctx)}
.dchip.on span{color:var(--acctx);opacity:.8}

/* ---------- equipes ---------- */
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.tbtn{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;min-height:104px;padding:10px 6px;border:1px solid var(--line);border-radius:14px;background:var(--panel);color:var(--fg);text-align:center}
.tbtn img{width:40px;height:40px;object-fit:contain}
.tbtn>span:first-child:not(.n){font-size:18px;font-weight:800;color:var(--acc2)}
.tbtn .n{font-size:12px;font-weight:700;line-height:1.2}
.tbtn .r{font-size:11px;color:var(--muted)}
.teamhead{display:flex;align-items:center;gap:14px}
.thn{font-size:19px;font-weight:800;line-height:1.2}
.thr{margin-top:2px;font-size:13px;font-weight:700;color:var(--acc2)}
.thf{margin-top:3px;font-size:12px;color:var(--muted)}
.tprof{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-bottom:12px}
.tp-c{display:flex;flex-direction:column;padding:12px;background:var(--panel);border:1px solid var(--line);border-radius:14px}
.tp-l{font-size:10.5px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.tp-c b{font-size:24px;font-weight:800;line-height:1.2}
.tp-c b sup{font-size:12px}
.tp-s{font-size:12px;color:var(--muted)}
.tp-next{margin-bottom:12px;padding:12px 14px;background:var(--panel);border:1px solid var(--line);border-radius:14px;font-size:13px;color:var(--fg2)}
.tp-next .tp-l{display:block;margin-bottom:2px}
.tp-next b{color:var(--fg)}
.g5{display:flex;gap:4px;margin-top:4px}
.g5 .r{display:grid;place-items:center;width:26px;height:26px;border-radius:7px;font-size:12px;font-weight:800}
.g5 .r.W{background:rgba(47,207,124,.16);color:var(--ok)}
.g5 .r.L{background:rgba(255,90,110,.16);color:var(--bad)}
.fi-t{margin-bottom:8px;font-size:15px;font-weight:800}
.cmp-a{padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
.cmp-a:last-child{border-bottom:0}
.cmp-a .tm{margin-left:6px}
.cmp-s{margin-left:6px;padding:1px 7px;border-radius:999px;background:rgba(255,90,110,.15);color:var(--bad);font-size:11px;font-weight:700}

/* ---------- compositions ---------- */
.cmpb{background:var(--panel2)}
.cmp:empty{display:none}
.cmp{margin-top:8px}
.cmp-top{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px}
.cmp-st,.cmp-st2{padding:2px 9px;border-radius:999px;font-size:11px;font-weight:800;background:var(--panel3);color:var(--fg2)}
.cmp-st.ok,.cmp-st2.ok{background:rgba(47,207,124,.16);color:var(--ok)}
.cmp-st.mi{background:rgba(255,179,57,.16);color:var(--warn)}
.cmp-eq{margin-top:10px;padding-top:10px;border-top:1px solid var(--line)}
.cmp-h{display:flex;align-items:center;gap:8px;margin-bottom:6px;font-size:14px}
.cmp-h img{width:22px;height:22px;object-fit:contain}
.cmp-h .cmp-st2{margin-left:auto}
.cmp-g{margin-top:6px}
.cmp-gt{font-size:11px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;color:var(--dim)}
.cmp-gt i{font-style:normal;color:var(--muted)}
.cmp-j{display:flex;flex-wrap:wrap;gap:5px;margin-top:4px}
.cmp-p{display:inline-flex;align-items:center;gap:4px;padding:4px 9px;border-radius:999px;background:var(--panel3);font-size:12px}
.cmp-p[data-pid]{cursor:pointer}
.cmp-p i{font-style:normal;color:var(--dim);font-size:11px}
.cmp-p em{font-style:normal;font-size:10px;font-weight:800;color:var(--warn)}
.cmp-p.tg{box-shadow:inset 0 0 0 1px var(--warn)}
.cmp-n{margin-top:6px}

/* ---------- joueurs ---------- */
.search{margin-bottom:12px}
#plist .card,#kplist .card{padding:2px 14px}
.prow{display:flex;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid var(--line);cursor:pointer}
.prow:last-child{border-bottom:0}
.prow .rk{flex:none;width:20px;font-weight:800;color:var(--dim);text-align:center}
.prow img{flex:none;width:38px;height:38px;border-radius:50%;object-fit:cover;background:var(--panel3)}
.prow .nm{flex:1;min-width:0;font-size:14px;font-weight:700;line-height:1.3}
.prow .nm .tm{display:block}
.prow .vl{flex:none;font-size:18px;font-weight:800;color:var(--acc2)}
.pmeta{flex:none;display:flex;align-items:center;gap:5px;font-size:12px;color:var(--muted)}
.kflag,.pmeta img{width:18px;height:13px;object-fit:cover;border-radius:2px}
.plrow{padding-left:2px;padding-right:2px}
.tiles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-bottom:12px}
.tile{padding:12px 8px;text-align:center;background:var(--panel);border:1px solid var(--line);border-radius:14px}
.tv{font-size:22px;font-weight:800;line-height:1.1}
.tl{margin-top:2px;font-size:11px;color:var(--muted)}
.sumline{margin:0 2px 8px;font-size:13px;color:var(--fg2)}
.chs .fi-t{margin-bottom:2px}
.chs-m{margin-bottom:10px;font-size:12px;color:var(--muted)}
.chs-g{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}
.chs-t{display:block;padding:10px 4px;border-radius:12px;background:var(--panel2);text-align:center;white-space:nowrap}
.chs-t b{font-size:24px;font-weight:800;line-height:1}
.chs-t i{font-style:normal;font-size:12px;font-weight:800;color:var(--muted)}
.chs-t span{display:block;margin-top:4px;font-size:11px;color:var(--muted);white-space:normal}
.chs-t.hi{background:var(--accbg)}
.chs-t.hi b,.chs-t.hi i{color:var(--acc2)}

/* ---------- carte joueur (se retourne) ---------- */
.vcard{max-width:360px;margin:0 auto 14px;perspective:1200px;cursor:pointer;user-select:none;-webkit-user-select:none}
.vc-inner{display:grid;transform-style:preserve-3d;transition:transform .6s cubic-bezier(.2,.7,.2,1)}
.vcard.flip .vc-inner{transform:rotateY(180deg)}
.vc-face{grid-area:1/1;-webkit-backface-visibility:hidden;backface-visibility:hidden;border-radius:20px;overflow:hidden;background:var(--panel);border:1px solid var(--line2)}
.vc-back{transform:rotateY(180deg)}
.vc-frame{height:100%;padding:16px}
.vc-front .vc-frame{background:linear-gradient(170deg,var(--accbg),transparent 55%)}
.vc-top{display:flex;justify-content:space-between;font-size:12px;font-weight:800;letter-spacing:.06em;color:var(--muted)}
.vc-no{color:var(--acc2)}
.vc-photo{position:relative;width:150px;height:150px;margin:10px auto 12px;border-radius:50%;overflow:hidden;background:var(--panel3);border:3px solid var(--acc)}
.vc-photo img{width:100%;height:100%;object-fit:cover}
.vc-shine{display:none}
.vc-ribbon{text-align:center;font-size:22px;font-weight:800;line-height:1.2}
.vc-team{display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:6px;margin-top:6px;font-size:13px;color:var(--fg2)}
.vc-team img{width:22px;height:22px;object-fit:contain}
.vc-team em{font-style:normal;padding:1px 8px;border-radius:999px;background:var(--panel3);color:var(--muted);font-size:11px}
.vc-line{margin-top:8px;text-align:center;font-size:12px;color:var(--muted)}
.vc-hint{margin-top:12px;text-align:center;font-size:11px;font-weight:600;color:var(--acc2)}
.vc-btitle{display:flex;justify-content:space-between;align-items:baseline;gap:8px;padding-bottom:8px;border-bottom:1px solid var(--line2)}
.vc-btitle span{font-size:17px;font-weight:800}
.vc-btitle em{font-style:normal;font-size:11px;color:var(--muted)}
.vc-binfo{display:grid;grid-template-columns:1fr 1fr;gap:6px 12px;margin-top:10px}
.vc-binfo div{display:flex;flex-direction:column}
.vc-binfo span{font-size:10.5px;color:var(--dim);text-transform:uppercase;letter-spacing:.04em}
.vc-binfo b{font-size:13px}
.vc-bstat{margin-top:12px}
.vc-bst{font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.vc-bgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:6px}
.vc-bgrid div{padding:7px 4px;text-align:center;border-radius:10px;background:var(--panel2)}
.vc-bgrid b{display:block;font-size:17px;font-weight:800}
.vc-bgrid span{font-size:10.5px;color:var(--muted)}
.vc-fact{margin-top:10px;padding:8px 10px;border-radius:10px;background:var(--accbg);font-size:12px;color:var(--fg2)}

/* ---------- fiabilite ---------- */
.fi-l{margin:14px 0 6px;font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.fi-g{display:flex;align-items:center;gap:14px;margin:4px 0 8px}
.fi-b{font-size:38px;font-weight:800;line-height:1;color:var(--acc)}
.fi-d{font-size:13px;color:var(--fg2);line-height:1.4}
.fi-r{display:grid;grid-template-columns:minmax(0,1fr) auto auto;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
.fi-r:last-child{border-bottom:0}
.fi-v{font-weight:800;color:var(--warn)}
.fi-v.ok{color:var(--ok)}
.fj-tabs{display:flex;gap:4px;overflow-x:auto;margin:4px 0 8px;padding:4px;background:var(--panel2);border-radius:12px;scrollbar-width:none}
.fj-tabs button{flex:1 0 auto;height:34px;padding:0 10px;border:0;border-radius:9px;background:transparent;color:var(--muted);font-size:13px;font-weight:700;white-space:nowrap}
.fj-tabs button.on{background:var(--acc);color:var(--acctx)}
.fj-cats{display:flex;flex-direction:column;gap:8px}
.fj-cat{padding:10px 12px;border-radius:12px;background:var(--panel2)}
.fj-ch{display:flex;align-items:baseline;justify-content:space-between;gap:8px;margin-bottom:6px;font-size:13px}
.fj-ch span{font-size:12px;color:var(--muted)}
.fj-bars>div{display:grid;grid-template-columns:56px minmax(0,1fr) 46px;align-items:center;gap:8px;margin:3px 0;font-size:12px}
.fj-bars i{font-style:normal;color:var(--muted)}
.fj-bars b{text-align:right}
.fj-b{display:block;height:7px;border-radius:999px;background:var(--dim)}
.fj-b.r{background:var(--acc)}
.fj-b.a{background:var(--line2)}
.fj-cf{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 8px;margin-top:6px;font-size:12px}
.fj-vd{font-weight:700}
.fj-vd.up,.fj-vd.ok{color:var(--ok)}
.fj-vd.dn{color:var(--bad)}
.fj-vd.pe{color:var(--muted);font-weight:500}
.fj-l{display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
.fj-v{flex:none;min-width:44px;padding:3px 0;border-radius:8px;text-align:center;font-weight:800;background:var(--panel3)}
.fj-v.lo{color:var(--gold)}
.fj-v.hi{color:var(--acc2)}
.fj-n{flex:1;min-width:0;display:flex;flex-direction:column}
.fj-n small{font-size:11px;color:var(--muted)}
.fj-r{flex:none;font-size:12px;font-weight:700;color:var(--ok)}
.fj-r.ko{color:var(--bad)}
.fj-more,.fj-how{margin-top:8px}
.fj-more summary,.fj-how summary{padding:8px 0;color:var(--acc2);font-size:13px;font-weight:600;cursor:pointer}
.fj-how p{margin:8px 0}
.fj-f{padding:8px 0;border-bottom:1px solid var(--line)}
.fj-fl{font-size:13px;font-weight:600}
.fj-fl em{font-style:normal;margin-left:4px;padding:0 6px;border-radius:999px;background:rgba(47,207,124,.15);color:var(--ok);font-size:10px}
.fj-fb{position:relative;height:7px;margin:6px 0 4px;border-radius:999px;background:var(--panel3);overflow:hidden}
.fj-fb span{display:block;height:100%;border-radius:999px;background:var(--acc)}
.fj-fb i{position:absolute;top:-2px;bottom:-2px;left:50%;width:2px;background:var(--fg2)}
.fj-f.dn .fj-fb span{background:var(--bad)}
.fj-fv{display:flex;align-items:baseline;gap:8px;font-size:12px}
.fj-fv small{color:var(--muted)}
/* risques : % realiste, niveau de risque, raisons */
.rqb{border-left:3px solid var(--line2)}
.rq-nv{display:inline-block;padding:1px 8px;border-radius:999px;font-style:normal;font-size:11px;font-weight:800;line-height:1.5;white-space:nowrap}
.rq-nv.nv0{background:rgba(47,207,124,.15);color:var(--ok)}
.rq-nv.nv1{background:rgba(255,179,57,.15);color:var(--warn)}
.rq-nv.nv2{background:rgba(255,90,110,.16);color:var(--bad)}
.rq{margin-top:8px;padding:12px;border:1px solid var(--line);border-radius:var(--r2);background:var(--bg2)}
.rq-top{display:flex;align-items:center;gap:12px}
.rq-big{flex:0 0 auto;display:flex;flex-direction:column;align-items:center;justify-content:center;width:72px;height:72px;border-radius:50%;border:3px solid var(--line2);background:var(--panel)}
.rq-big b{font-size:21px;font-weight:800;line-height:1}
.rq-big span{margin-top:2px;font-size:10px;color:var(--muted)}
.rq-big.nv0{border-color:var(--ok)}.rq-big.nv0 b{color:var(--ok)}
.rq-big.nv1{border-color:var(--warn)}.rq-big.nv1 b{color:var(--warn)}
.rq-big.nv2{border-color:var(--bad)}.rq-big.nv2 b{color:var(--bad)}
.rq-sum{min-width:0;font-size:13px;line-height:1.55;color:var(--fg2)}
.rq-sum .rq-nv{margin-right:4px}
.rq-f{display:grid;grid-template-columns:14px minmax(0,1fr) auto;gap:8px;align-items:start;padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
.rq-ar{font-size:11px;line-height:19px}
.rq-f.up .rq-ar,.rq-f.up .rq-fv{color:var(--ok)}
.rq-f.dn .rq-ar,.rq-f.dn .rq-fv{color:var(--bad)}
.rq-f.nt .rq-ar,.rq-f.nt .rq-fv{color:var(--muted)}
.rq-fl{min-width:0;font-weight:600}
.rq-fl small,.rq-fv small{display:block;margin-top:2px;font-size:11px;font-weight:400;color:var(--muted)}
.rq-fv{text-align:right;font-weight:800;white-space:nowrap}
.rq-ctx{width:100%;border-collapse:collapse;table-layout:fixed;font-size:12px}
.rq-ctx th{padding:4px 6px;text-align:center;font-weight:800}
.rq-ctx th:first-child,.rq-ctx td:first-child{width:78px}
.rq-ctx td{padding:7px 4px;border-top:1px solid var(--line);text-align:center;vertical-align:top;overflow-wrap:anywhere}
.rq-ctx td:first-child{text-align:left;color:var(--muted)}
.rq-ctx small{display:block;font-size:10px;color:var(--muted)}
.rq-ctx .dn{color:var(--bad)}
.rq-jt{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:10px}
.rq-jt b{margin-right:4px;font-size:13px}
.rq-m{padding:2px 8px;border-radius:999px;background:var(--panel3);font-size:11px;font-weight:700;color:var(--fg2)}
.rq-m.up{background:rgba(47,207,124,.14);color:var(--ok)}
.rq-m.dn{background:rgba(255,90,110,.14);color:var(--bad)}
.rq-jw,.rq-why{display:flex;flex-wrap:wrap;gap:2px 10px;font-size:11px}
.rq-jw{margin:6px 0 2px}
.rq-jw .up,.rq-why .up,.rq-jl b.up{color:var(--ok)}
.rq-jw .dn,.rq-why .dn,.rq-jl b.dn{color:var(--bad)}
.rq-jw i{font-style:normal;color:var(--dim)}
.rq-jl{display:flex;flex-wrap:wrap;gap:4px 12px;margin-top:6px;font-size:12px}
.rq-jl>i{flex:0 0 100%;font-style:normal;font-size:10px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.rq-jl .pl{cursor:pointer;font-weight:600}
.rq-cnt{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 8px}
.rq-row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 10px;align-items:center;width:100%;margin-top:8px;padding:10px 12px;border:1px solid var(--line);border-radius:var(--r2);background:var(--panel2);color:var(--fg);font-size:13px;text-align:left}
.rq-row.on{border-color:var(--acc)}
.rq-row:active{transform:scale(.99)}
.rq-mt{min-width:0;display:flex;align-items:baseline;gap:8px}
.rq-mt small{font-size:11px;color:var(--muted)}
.rq-pp{grid-column:1/-1;font-size:12px;color:var(--fg2)}
.rq-why{grid-column:1/-1}
.rq-in{margin-top:6px}
.rq-fb{position:relative;height:7px;margin:6px 0 4px;border-radius:999px;background:var(--panel3);overflow:hidden}
.rq-fb span{position:absolute;top:0;bottom:0;background:var(--acc)}
.rq-fb i{position:absolute;top:-2px;bottom:-2px;left:50%;width:2px;background:var(--fg2)}
.rq-fa.up .rq-fb span{background:var(--ok)}
.rq-fa.dn .rq-fb span{background:var(--bad)}
.rqlist{grid-column:1/-1}

/* ---------- pronos entre amis ---------- */
.pzt{margin-bottom:4px;font-size:18px;font-weight:800}
.seg{display:flex;gap:4px;margin:12px 0;padding:4px;background:var(--panel2);border-radius:12px}
.seg button{flex:1;height:38px;border:0;border-radius:9px;background:transparent;color:var(--muted);font-size:13px;font-weight:700}
.seg button.on{background:var(--acc);color:var(--acctx)}
.authf{display:flex;flex-direction:column;gap:8px}
.authf input{height:46px;padding:0 14px;border:1px solid var(--line2);border-radius:12px;background:var(--panel2);color:var(--fg);font-size:16px;outline:0}
.ask,.kbtn{height:46px;padding:0 18px;border:0;border-radius:12px;background:var(--acc);color:var(--acctx);font-size:15px;font-weight:800}
.kbtn{display:block;width:100%;margin-top:10px}
.kbtn.alt{background:var(--panel3);color:var(--fg)}
.aerr{min-height:18px;font-size:13px;color:var(--bad)}
.accbar{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;padding:12px 14px;background:var(--panel);border:1px solid var(--line);border-radius:14px}
.accn{font-size:15px;font-weight:800}
.accn span{display:block;font-size:12px;font-weight:500;color:var(--muted)}
.acca{display:flex;flex-wrap:wrap;justify-content:flex-end}
.pzok,.pzmsg{margin-bottom:10px;padding:10px 12px;border-radius:12px;font-size:13px;font-weight:600}
.pzok{background:rgba(47,207,124,.14);color:var(--ok)}
.pzmsg{background:rgba(255,90,110,.14);color:var(--bad)}
.coupon .pbt{margin-top:0}
.cprow{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
.cpr{display:flex;align-items:center;gap:6px}
.cote{padding:2px 8px;border-radius:999px;background:var(--accbg);color:var(--acc2);font-size:12px;font-weight:800}
.stb{padding:2px 8px;border-radius:999px;font-size:11px;font-weight:800}
.stb.ok{background:rgba(47,207,124,.16);color:var(--ok)}
.stb.ko{background:rgba(255,90,110,.16);color:var(--bad)}
.stb.rb{background:var(--panel3);color:var(--fg2)}
.pzh{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:4px 8px}
.pzh b{font-size:15px}
.pzh span{font-size:12px;color:var(--muted)}
.pzl{margin:10px 0 6px;font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.wins{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.wbtn{display:flex;flex-direction:column;align-items:center;gap:4px;padding:10px 8px;border:1px solid var(--line2);border-radius:12px;background:var(--panel2);text-align:center}
.wbtn.on{border-color:var(--acc);background:var(--accbg)}
.wt{display:flex;align-items:center;gap:6px;font-size:13px;font-weight:700}
.wt img{width:22px;height:22px;object-fit:contain}
.wp{font-size:11px;color:var(--muted);line-height:1.35}
.addb{width:32px;height:32px;border:1px solid var(--line2);border-radius:50%;background:var(--panel2);font-size:16px;font-weight:800;padding:0}
.addb.on{background:var(--acc);border-color:var(--acc);color:var(--acctx)}
.urow .infos,.infos{display:grid;grid-template-columns:1fr 1fr;gap:8px;border-top:1px solid var(--line)}
.infos .k{font-size:10.5px;color:var(--dim);text-transform:uppercase;letter-spacing:.04em}
.infos .v{font-size:13px}
.acts{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}

/* ---------- KHL / Liiga : diagnostic ---------- */
.kstep{padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
.kstep:last-child{border-bottom:0}
.kstep span{color:var(--muted)}
#khltxt{width:100%;min-height:120px;margin-top:10px;padding:10px;border:1px solid var(--line2);border-radius:12px;background:var(--panel2);color:var(--fg2);font:12px/1.4 ui-monospace,Menlo,monospace}

/* ---------- fluidite ---------- */
.offv,.offv *{animation-play-state:paused!important}
body.calme *,body.calme *::before,body.calme *::after{animation:none!important;transition:none!important}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition-duration:.01ms!important}}
@media (max-width:1023px){.tb-sx .sx-dd{position:fixed;left:10px;right:10px;top:calc(var(--top) + 4px);max-height:calc(100vh - var(--top) - var(--bn) - 24px)}}
@media (max-width:479px){.menub b{display:none}.menub{padding:0 11px}}
@media (max-width:440px){.card{padding:12px}.bc-frame{padding:12px 10px}.k-pts .bc-n{font-size:12px}}
@media (max-width:389px){
.wrap{padding:0 10px 20px}.topbar{margin:0 -10px;padding:10px}.menub b{display:none}.menub{padding:0 11px}
.chips,.daychips{margin-left:-10px;margin-right:-10px;padding-left:10px;padding-right:10px}
.bc-cols{gap:0 10px}.bc-r{font-size:12px}.bc-r .pch{padding:1px 5px;font-size:10.5px}.card{padding:10px}.bc-frame{padding:10px 8px}
.k-pts .bc-cols{gap:0 6px}.k-pts .bc-n{font-size:11px}.k-pts .bc-r .pch{padding:1px 3px;font-size:10px}.k-pts .bc-r .pch.pt{min-width:13px;font-size:10px}
.chs-t b{font-size:20px}.xg .n{font-size:21px}.tbtn{min-height:96px}
}

/* ---------- PC et tablette en largeur ---------- */
@media (min-width:1024px){
body{padding-bottom:0;padding-left:300px}
.bnav{display:none}
.drw{width:300px;transform:none!important;transition:none;padding-top:0}
.drwo{display:none!important}
body.drwon{overflow:auto}
.drw-x,.menub{display:none!important}
.wrap{max-width:1180px;padding:0 32px 40px}
.topbar{margin:0 -32px;padding:10px 32px;gap:16px}
.tb-loc{display:flex}
.lsw,.drw-sr{display:none}
header{padding-bottom:12px}
.tb-sx{flex:0 1 480px;margin-left:auto}
header{padding-top:18px}
#content.v-matchs,#kc.v-matchs,#content.v-live,#kc.v-live,#content.v-fiab,#kc.v-fiab,#avc{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;align-items:start}
#content.v-matchs>*,#kc.v-matchs>*,#content.v-live>*,#kc.v-live>*,#content.v-fiab>*,#kc.v-fiab>*,#avc>*{margin:0}
#content.v-matchs>:not(.card),#kc.v-matchs>:not(.card),#content.v-live>:not(.card),#kc.v-live>:not(.card),#content.v-fiab>:not(.card),#kc.v-fiab>:not(.card),#avc>:not(.card),#content .fiablink,#kc .fiablink{grid-column:1/-1}
.acc{grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.acc-wide{grid-column:span 2}
.acc-hero{grid-column:1/-1}
.grid{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}
.tprof{grid-template-columns:repeat(4,minmax(0,1fr))}
.tiles{grid-template-columns:repeat(6,minmax(0,1fr))}
.ptab tr[data-pid]:hover td,.prow:hover,.acc-p:hover{background:var(--panel2)}
.card:hover{border-color:var(--line2)}
}
@media (min-width:1500px){
.wrap{max-width:1320px}
#content.v-matchs,#kc.v-matchs,#content.v-live,#kc.v-live,#avc{grid-template-columns:repeat(3,minmax(0,1fr))}
}
/* =================== FOOT : ajouts au design =================== */
/* une couleur par championnat (domicile = couleur du championnat) */
body.lg-l1{--acc:#2a66d8;--acc2:#1a45ad;--accbg:#2a66d81f;--home:#2a66d8;--away:#dc2a24}
body.lg-liga{--acc:#b93c08;--acc2:#8f2c03;--accbg:#b93c081f;--home:#b93c08;--away:#0b6e8a}
body.lg-pl{--acc:#6a35c9;--acc2:#4d1fa0;--accbg:#6a35c91f;--home:#6a35c9;--away:#0b7a5c}
body.lg-bl{--acc:#c4161c;--acc2:#98090f;--accbg:#c4161c1f;--home:#c4161c;--away:#1f5fbf}
body.lg-sa{--acc:#0b7a5c;--acc2:#075a43;--accbg:#0b7a5c1f;--home:#0b7a5c;--away:#c2410c}
body.fb header h1 .lgn{color:var(--acc)}
/* au foot l'equipe a domicile est a gauche */
body.fb .xg .n:first-child,body.fb .probs>span:first-child{color:var(--home)}
body.fb .xg .n:last-child,body.fb .probs>span:last-child{color:var(--away)}
body.fb .acc-pc>span:first-child{color:var(--home)}
body.fb .acc-pc>span:last-child{color:var(--away)}
.acc-pc .acc-lab{flex:1;text-align:center;font-size:11.5px;font-weight:600;color:var(--muted)}
.lsw5{grid-template-columns:repeat(5,minmax(0,1fr))}
.lsw5 button{padding:0 2px;font-size:13px;letter-spacing:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.drw-lg5{grid-template-columns:repeat(5,minmax(0,1fr))}
.drw-lg5 button{font-size:11.5px;padding:0 2px;white-space:nowrap;overflow:hidden}
/* bandeau de chargement de la saison */
.syncb{margin:0 0 10px;padding:10px 14px;border:1px solid rgba(255,179,57,.35);border-radius:12px;background:rgba(255,179,57,.08);font-size:13px}
.syncb b{display:block;color:var(--warn)}
.syncb span{display:block;margin-top:2px;font-size:12px;color:var(--muted)}
/* logo absent : initiales */
.nl{display:inline-grid;place-items:center;flex:none;width:26px;height:26px;border-radius:50%;background:var(--panel3);color:var(--fg2);font-style:normal;font-size:9.5px;font-weight:800;letter-spacing:0;line-height:1;overflow:hidden;vertical-align:middle}
.nl.mini{width:22px;height:22px;font-size:8.5px}
.nl.glogo{width:20px;height:20px;font-size:8px}
.logo .nl{width:44px;height:44px;font-size:13px}
.logo.big .nl{width:58px;height:58px;font-size:16px}
.bc-logos .nl{width:42px;height:42px;font-size:12px}
.wt .nl{width:22px;height:22px}
/* barre 1 N 2 */
.bar3 .h{background:var(--home)}
.bar3 .n{background:#8a8398}
.bar3 .a{background:var(--away)}
.probs.p3>span{flex:1 1 0;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.probs.p3>span:nth-child(2){text-align:center;font-size:12px;font-weight:700;color:var(--muted)}
.probs.p3 b{font-weight:800}
.vs .vsc{display:block;margin-top:18px;font-size:26px;font-weight:800;color:var(--fg);letter-spacing:.02em;white-space:nowrap}
.card.gm .mtop{justify-content:center;margin-bottom:6px}
.fx{display:flex;flex-wrap:wrap;justify-content:center;gap:4px 14px;margin-top:9px;font-size:12px;color:var(--muted)}
.fx b{color:var(--fg)}
.fx .ab{color:var(--warn)}
.lgtag{display:inline-block;margin-bottom:8px;padding:2px 8px;border-radius:999px;background:var(--panel3);color:var(--muted);font-size:10.5px;font-weight:800;letter-spacing:.05em;text-transform:uppercase}
/* buts et cartons */
.evs{margin-top:10px;padding-top:8px;border-top:1px solid var(--line)}
.ev{display:flex;align-items:center;gap:6px;padding:3px 0;font-size:13px}
.ev.a{flex-direction:row-reverse;text-align:right}
.ev .mn{min-width:32px;font-size:12px;font-weight:800;color:var(--acc2)}
.ev.a .mn{text-align:right}
.ev .pl{cursor:pointer}
.ev .tm{margin-left:4px}
.rc{display:inline-block;width:9px;height:12px;border-radius:2px;background:#dc2a24;vertical-align:-1px}
/* navigation par jour */
.dnav{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:8px;margin:0 0 10px}
.dnav>b{text-align:center;font-size:16px;font-weight:800;line-height:1.15}
.dnav>b small{display:block;font-size:11px;font-weight:500;color:var(--muted)}
.dnav button{max-width:100%;height:38px;padding:0 10px;border:1px solid var(--line2);border-radius:999px;background:var(--panel);color:var(--fg2);font-size:12.5px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.dnav button:first-child{justify-self:start}
.dnav button:last-child{justify-self:end}
/* forme V N D */
.f5{display:inline-flex;gap:3px;vertical-align:middle}
.f5 i,.fr{display:inline-grid;place-items:center;width:18px;height:18px;border-radius:5px;font-style:normal;font-size:10px;font-weight:800;color:#fff;line-height:1}
.f5 .V,.fr.V{background:var(--ok)}
.f5 .N,.fr.N{background:#6b6480}
.f5 .D,.fr.D{background:var(--bad);color:#fff}
.fo{display:flex;align-items:center;flex-wrap:wrap;gap:4px;margin:5px 0;font-size:13px}
.fo b{min-width:96px;margin-right:4px}
/* terrain (compositions) */
.pitch{display:flex;flex-direction:column;gap:8px;margin:8px 0;padding:12px 6px;border:1px solid #1f5c3a;border-radius:12px;background:linear-gradient(180deg,#103f26,#0b311d)}
.ln{display:flex;justify-content:space-around;gap:4px}
.pp{display:flex;flex-direction:column;align-items:center;flex:1 1 0;min-width:0;max-width:76px;font-size:10.5px;line-height:1.15;color:#e8f5ee;text-align:center;cursor:pointer;overflow:hidden;text-overflow:ellipsis}
.pp i{display:grid;place-items:center;width:24px;height:24px;margin-bottom:3px;border-radius:50%;background:var(--home);color:#fff;font-style:normal;font-size:11px;font-weight:800}
.pitch.a .pp i{background:var(--away)}
.cmp-st2.pr{background:rgba(255,179,57,.14);color:var(--warn)}
.absl{margin-top:4px}
.ab1{padding:7px 0;border-bottom:1px solid var(--line);font-size:13px;cursor:pointer}
.ab1:last-child{border-bottom:0}
.ab1 small{display:block;margin-top:1px;font-size:11.5px;color:var(--bad)}
/* classement */
.tblw{overflow-x:auto;margin:0 -2px;-webkit-overflow-scrolling:touch}
.stand td.t{max-width:150px}
.stand td.t span{display:inline-block;max-width:118px;overflow:hidden;text-overflow:ellipsis;vertical-align:middle;margin-left:6px}
.stand .pts{color:var(--fg);font-weight:800}
.stand .fo5 .f5 i{width:15px;height:15px;font-size:8.5px;border-radius:4px}
.stand tr[data-team]{cursor:pointer}
.stand tr.z-ldc td:first-child{box-shadow:inset 4px 0 0 #2a66d8}
.stand tr.z-ldcq td:first-child{box-shadow:inset 4px 0 0 #6aa0f0}
.stand tr.z-lde td:first-child{box-shadow:inset 4px 0 0 #d98a00}
.stand tr.z-conf td:first-child{box-shadow:inset 4px 0 0 #17a35c}
.stand tr.z-bar td:first-child{box-shadow:inset 4px 0 0 #e07b39}
.stand tr.z-rel td:first-child{box-shadow:inset 4px 0 0 #d0202e}
.stand tr:nth-child(-n+4) .rkm{background:var(--panel3);color:var(--fg)}
.zleg{display:flex;flex-wrap:wrap;gap:6px 14px;margin:10px 0;font-size:11.5px;color:var(--muted)}
.zleg i{display:inline-block;width:10px;height:10px;margin-right:5px;border-radius:3px;vertical-align:-1px;background:var(--dim)}
.zleg .z-ldc i,.zt.z-ldc{background:#4c8bf0}.zleg .z-ldcq i,.zt.z-ldcq{background:#7fb0f5}.zleg .z-lde i,.zt.z-lde{background:#e09a12}.zleg .z-conf i,.zt.z-conf{background:#22ab64}.zleg .z-bar i,.zt.z-bar{background:#e88a4d}.zleg .z-rel i,.zt.z-rel{background:#ec5a60}
.zt{padding:1px 7px;border-radius:999px;color:#07101a;font-size:11px;font-weight:800}
@media (max-width:400px){.stand .fo5{display:none}}
/* fiches equipe et joueur */
.nxr{display:grid;grid-template-columns:auto minmax(0,1fr) auto;align-items:center;gap:8px;width:100%;padding:8px 0;border:0;border-bottom:1px solid var(--line);background:none;color:var(--fg);font-size:13px;text-align:left}
.nxr:last-child{border-bottom:0}
.nxr>span:nth-child(2){display:flex;align-items:center;gap:5px;min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.nxr>span:first-child{color:var(--muted);font-size:12px;white-space:nowrap}
.nxr>span:last-child{white-space:nowrap}
.okc{color:var(--ok);font-weight:800}
.ph{overflow:hidden}
.ph img{width:100%!important;height:100%!important;object-fit:cover;border-radius:50%}
/* live */
.sxl{display:flex;flex-wrap:wrap;justify-content:center;gap:4px 14px;margin-top:8px;font-size:12px;color:var(--muted)}
.sxl b{color:var(--fg)}
.lnk2{display:block;width:100%;margin-top:10px;padding:9px;border:1px solid var(--line2);border-radius:10px;background:var(--panel2);color:var(--acc2);font-size:13px;font-weight:700}
/* accueil */
.acc-intro{margin:0 0 12px;font-size:13.5px;line-height:1.45;color:var(--fg2)}
.acc-sw{background:none;border:0;padding:4px 0;margin:0;font:inherit;font-size:13px;color:var(--acc);text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.acc-lgt.cur{border-color:var(--acc)}
.acc-list{padding-top:4px;padding-bottom:4px}
.acc-r2{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:2px 8px;width:100%;padding:9px 0;border:0;border-bottom:1px solid var(--line);background:none;color:var(--fg);text-align:left}
.acc-r2:last-child{border-bottom:0}
.acc-m{display:flex;align-items:center;gap:5px;min-width:0;overflow:hidden;white-space:nowrap;font-size:13.5px}
.acc-m img,.acc-m .nl{width:20px;height:20px;object-fit:contain}
.acc-m b{overflow:hidden;text-overflow:ellipsis;font-weight:700}
.acc-m i{font-style:normal;color:var(--dim)}
.acc-v{font-size:13.5px;font-weight:800;color:var(--acc2);white-space:nowrap}
.acc-r2 small{grid-column:1/-1;font-size:11.5px;color:var(--muted)}
.acc-mid{display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:70px}
.acc-hr{font-size:22px;font-weight:800}
.acc5{margin-top:12px}
.acc-lgt .acc-h span{color:var(--fg2)}
/* pronos */
.wins.w3{grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.w3 .wbtn{padding:9px 4px;min-width:0}
.w3 .wt{flex-direction:column;gap:4px;font-size:12px;line-height:1.2;text-align:center;word-break:break-word}
.pzlg{margin:16px 0 8px;font-size:12px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--acc2)}
@media (min-width:1024px){.acc5{grid-template-columns:repeat(5,minmax(0,1fr))}.stand td.t span{max-width:220px}}
body.fb .lvp{display:block}
body.fb .lvp .lt{display:block;margin-bottom:6px}
.ev .sc{display:flex;flex-direction:column;min-width:0;font-weight:600}
.ev.a .sc{align-items:flex-end}
.ev .as{width:auto;padding:0;font-size:11.5px;font-weight:400;color:var(--muted)}
.card.tprof{display:block}
.card.tprof .tiles{margin:12px 0 0}
.card.tprof .teamhead h2{margin:0 0 2px;font-size:20px}
.acc-tm .nl{width:50px;height:50px;font-size:14px;margin:0 auto 4px;display:grid}

/* =================== COUPES D'EUROPE =================== */
body.lg-ucl{--acc:#2b3f8f;--acc2:#1c2c6b;--accbg:#2b3f8f1f;--home:#2b3f8f;--away:#b4530a}
body.lg-uel{--acc:#a85400;--acc2:#7d3d00;--accbg:#a854001f;--home:#a85400;--away:#1f5fbf}
body.lg-uecl{--acc:#2f7d14;--acc2:#205a0c;--accbg:#2f7d141f;--home:#2f7d14;--away:#c4161c}
body.lg-cdf{--acc:#2a55d8;--acc2:#1a3da5;--accbg:#2a55d81f;--home:#2a55d8;--away:#dc2a24}
.lsw5{margin-bottom:4px}
.lsweu{grid-template-columns:repeat(4,auto);padding:3px;background:var(--panel)}
.lsweu button{height:34px;padding:0 2px;font-size:12.5px;letter-spacing:.02em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lsweu .eus{margin-right:4px;font-style:normal;font-size:10px;color:var(--dim);vertical-align:1px}
.lsweu button[data-lg=ucl] .eus{color:#2b3f8f}.lsweu button[data-lg=uel] .eus{color:#a85400}.lsweu button[data-lg=uecl] .eus{color:#2f7d14}.lsweu button.on .eus{color:inherit}
.lsweu button.on .eus{color:inherit}
/* Coupe de France : petit drapeau tricolore */
.fr3{display:inline-block;width:12px;height:8px;margin-right:5px;border-radius:2px;vertical-align:0;background:linear-gradient(90deg,#3a64ff 0 33.4%,#f4f6fb 33.4% 66.6%,#ff4b5c 66.6%);box-shadow:0 0 0 1px rgba(0,0,0,.25)}
.lsweu .eus.fr3{width:11px;height:7px;margin-right:4px;vertical-align:0}
.drw-lg1{grid-template-columns:1fr;margin-top:-4px}
.drw-lg1 button{font-size:12.5px}
.ctag.c-cdf,.lgtag.c-cdf{background:#dbe4fd;color:#1a3da5}
.acc-lgt.c-cdf{border-color:rgba(91,134,255,.35)}
.lgtag .fr3,.acc-h .fr3{margin-right:6px}
.fr.cn,.f5 i.cn{outline:2px solid #2a55d8;outline-offset:1px}
.zleg .z-enc i,.zt.z-enc{background:#7fb0f5}.zleg .z-qual i,.zt.z-qual{background:#22ab64}.zleg .z-win i,.zt.z-win{background:#e0aa1e}
/* tableau de la Coupe de France */
.tab-t{padding-bottom:6px}
.tab-h{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.tab-h small{font-size:11px;color:var(--muted);font-weight:700}
details.tab-t>summary{cursor:pointer;list-style:none}
details.tab-t>summary::-webkit-details-marker{display:none}
details.tab-t>summary span::before{content:"\25B8  ";color:var(--muted)}
details.tab-t[open]>summary span::before{content:"\25BE  "}
.tab-m{display:grid;grid-template-columns:minmax(0,1fr) 74px minmax(0,1fr);align-items:center;gap:6px;width:100%;padding:7px 2px;border:0;border-top:1px solid var(--line);background:transparent;color:var(--fg2);font:inherit;text-align:left;cursor:pointer}
.tab-m.on{background:var(--accbg);border-radius:8px}
.tab-e{display:flex;align-items:center;gap:6px;min-width:0;font-size:13px}
.tab-e>span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tab-e.r{justify-content:flex-end;text-align:right}
.tab-e.w{color:var(--fg);font-weight:800}
.tab-e.l{color:var(--muted)}
.tab-s{display:flex;flex-direction:column;align-items:center;text-align:center;line-height:1.25}
.tab-s b{font-size:14px;color:var(--fg)}
.tab-s small{font-size:10.5px;color:var(--muted)}
.teamhead .zt,.cmpr .zt{display:inline-block;white-space:nowrap;line-height:1.5}
.tbtn .r .zt{display:inline-block;max-width:100%;padding:2px 7px;border-radius:8px;line-height:1.25;text-align:center}
.verd{display:flex;flex-wrap:wrap;justify-content:center;gap:6px}
.stamp.tabq{background:rgba(91,134,255,.16);color:#1a3da5}
.drw-lg3{grid-template-columns:repeat(3,minmax(0,1fr));margin-top:-4px}
.drw-lg3 button{font-size:11.5px;padding:0 2px;white-space:nowrap;overflow:hidden}
/* etiquette de competition (et de phase) */
.ctag{display:inline-block;padding:1px 6px;border-radius:999px;background:var(--panel3);color:var(--fg2);font-size:9.5px;font-weight:800;letter-spacing:.03em;line-height:1.5;white-space:nowrap;vertical-align:1px}
.ctag.c-l1{color:#1a45ad}.ctag.c-liga{color:#8f2c03}.ctag.c-pl{color:#4d1fa0}.ctag.c-bl{color:#98090f}.ctag.c-sa{color:#075a43}
.ctag.c-ucl,.lgtag.c-ucl{background:#dfe6fb;color:#1c2c6b}.ctag.c-uel,.lgtag.c-uel{background:#ffe8c7;color:#7d3d00}.ctag.c-uecl,.lgtag.c-uecl{background:#ddf3d3;color:#205a0c}
.lgtag.eu{text-transform:none;letter-spacing:.02em;font-size:11px}
.acc-lgt.eu .acc-h span{color:var(--fg)}
.acc-lgt.c-ucl{border-color:rgba(185,200,240,.3)}.acc-lgt.c-uel{border-color:rgba(255,159,28,.3)}.acc-lgt.c-uecl{border-color:rgba(123,220,74,.3)}
.nx4>span:first-child{line-height:1.5}
.cmpr>span:first-child{min-width:46px}
.cmpr>span:last-child{text-align:right;line-height:1.3}
.cmpr small{display:block;font-size:11px;color:var(--muted)}
.cmpr.on{background:var(--accbg);border-radius:8px;padding-left:6px;padding-right:6px}
table.parc{margin:8px 0 2px}
table.parc tr[data-goto]{cursor:pointer}
/* forme : match de Coupe d'Europe entoure */
.fr.eu,.f5 i.eu{outline:2px solid #2b3f8f;outline-offset:1px}
/* chances de qualification (match retour, finale) */
.qual{margin-top:10px;padding:9px 10px 6px;border:1px solid var(--line2);border-radius:12px;background:var(--panel2)}
.qh{display:flex;flex-wrap:wrap;justify-content:space-between;gap:2px 10px;margin-bottom:6px;font-size:12px;font-weight:800;color:var(--fg2)}
.qh em{font-style:normal;font-weight:600;color:var(--muted)}
.qual .bar3 .h{background:var(--home)}.qual .bar3 .a{background:var(--away)}
/* zones du classement de la phase de ligue */
.stand tr.z-q8 td:first-child{box-shadow:inset 4px 0 0 #17a35c}
.stand tr.z-kob td:first-child{box-shadow:inset 4px 0 0 #d98a00}
.stand tr.z-elim td:first-child{box-shadow:inset 4px 0 0 #d0202e}
.zleg .z-q8 i,.zt.z-q8{background:#22ab64}.zleg .z-kob i,.zt.z-kob{background:#e09a12}.zleg .z-elim i,.zt.z-elim{background:#ec5a60}
h2 small.tm{font-size:12px;font-weight:600}

/* bouton pour passer au hockey (site commun) */
a.refresh{display:inline-flex;align-items:center;text-decoration:none;white-space:nowrap}
@media (max-width:420px){.hbtns{gap:6px}.hbtns .refresh{padding:0 10px;font-size:12.5px}}
.fiablink{display:flex;align-items:center;gap:8px;width:100%;text-align:left;white-space:normal;line-height:1.4}
.fiablink span{flex:1;min-width:0}

/* championnats des clubs etrangers (resultats seulement, pas de vue a part) */
.ctag.c-fd{background:var(--panel2);color:var(--fg2);border:1px solid var(--line2)}
.cmpr.fd,.cmpr[disabled]{cursor:default;color:inherit;opacity:1}

.phcr{min-height:0;margin-top:2px}.phcr a{font-size:11px;color:var(--muted);text-decoration:underline}
.small.manq{margin-top:8px;color:var(--muted)}

/* ---------- PRONOSTICS DU SITE ---------- */
.pr{--pb:var(--gold);--pa:var(--ok);--pp:var(--acc);--p2:#5b2bb0}
.pr-hero{background:linear-gradient(150deg,var(--accbg),transparent 62%),var(--panel);border-color:var(--line2)}
.pr-hk{font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--acc2)}
.pr-ht{margin:4px 0 6px;font-size:21px;font-weight:800;line-height:1.2}
.pr-hs{font-size:13px;line-height:1.5;color:var(--fg2)}
.pr-nt{margin-top:12px;font-size:13px;font-weight:700;color:var(--fg)}
.pr-st{margin-top:10px;padding:7px 10px;border-radius:10px;background:var(--panel2);border:1px solid var(--line);font-size:12px;color:var(--fg2)}
.pr-st.fg{border-color:rgba(214,158,0,.4);background:rgba(214,158,0,.08)}
.pr-warn{margin-top:10px;font-size:12px;color:var(--muted)}
.pr-ub{margin-top:10px;padding:9px 11px;border-radius:12px;border:1px solid var(--line);background:var(--panel2);font-size:12px;line-height:1.45;color:var(--fg2)}
.pr-ub>b{display:block;font-size:13px;color:var(--fg);margin-bottom:2px}
.pr-ub span b{color:var(--fg)}
.pr-ub.ok{border-color:rgba(47,207,124,.45);background:rgba(47,207,124,.08)}
.pr-ub.att{border-color:rgba(96,165,250,.4);background:rgba(96,165,250,.07)}
.pr-ub.ko{border-color:rgba(214,158,0,.45);background:rgba(214,158,0,.08)}
.pr-ub.na{border-color:rgba(148,163,184,.45);background:rgba(148,163,184,.08)}
.pr-pay{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;margin-top:8px;font-size:12.5px;color:var(--fg2)}
.pr-pay span b{color:var(--fg)}
.pr-pb{padding:3px 8px;border-radius:7px;background:var(--panel2);font-size:11.5px;font-weight:700;color:var(--fg2)}
.pr-pb.up{color:var(--ok)}.pr-pb.dn{color:var(--muted)}
.pr-vd{margin:10px 0 4px;padding:12px 14px;border:1px solid var(--line);border-radius:var(--r2);background:var(--panel)}
.pr-vd b{display:block;font-size:15px;color:var(--fg)}.pr-vd.up b{color:var(--ok)}
.pr-vd span{display:block;margin-top:3px;font-size:13px;line-height:1.45;color:var(--fg2)}
.pr-tc{padding:14px 0;border-top:1px solid var(--line)}
.pr-tc:first-child{padding-top:2px;border-top:0}.pr-tc:last-child{padding-bottom:2px}
.pr-tl{margin-bottom:8px;font-size:12.5px;font-weight:700;color:var(--acc2)}
.pr-t3{margin:0 0 8px;padding:0;list-style:none}
.pr-t3 li{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 8px;padding:5px 0;font-size:14px}
.pr-t3 em{font-style:normal;font-size:12px;color:var(--muted)}.pr-t3 span{margin-left:auto;font-weight:700}
.pr-bc>b{display:block;font-size:15px;color:var(--fg)}.pr-bc>span{display:block;margin-top:3px;font-size:13px;color:var(--fg2)}.pr-bc .up{color:var(--ok)}.pr-bc .dn{color:var(--fg)}
.pr-hd{margin:4px 0 2px}.pr-hd>summary{display:inline-block;padding:7px 0;color:var(--acc2);font-size:13px;font-weight:600;cursor:pointer}.pr-pli+.pr-rg{margin-top:18px}
.pr-pli{margin-top:10px;border:1px solid var(--line);border-radius:var(--r2);background:var(--panel)}
.pr-pli>summary{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:52px;padding:8px 14px;cursor:pointer;list-style:none}
.pr-pli>summary::-webkit-details-marker{display:none}
.pr-pli>summary::after{content:"+";font-size:20px;font-weight:500;color:var(--muted)}
.pr-pli[open]>summary::after{content:"\2212"}
.pr-pli>summary b{display:block;font-size:15px;color:var(--fg)}.pr-pli>summary small{display:block;margin-top:1px;font-size:12px;color:var(--muted)}
.pr-plb{padding:0 10px 12px}.pr-plb>h2:first-child{display:none}
.pr-sum{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:4px}
.pr-sum button{display:flex;flex-direction:column;align-items:center;gap:2px;padding:10px 4px;border:1px solid var(--line);border-radius:var(--r2);background:var(--panel);min-width:0}
.pr-sum b{font-size:19px;font-weight:800;color:var(--fg)}
.pr-sum small{font-size:10.5px;color:var(--muted);text-align:center;line-height:1.25}
.pr-sec{padding:12px 14px 4px}
.pr-sec.s-surs{--sc:var(--ok)}.pr-sec.s-buteurs{--sc:var(--gold)}.pr-sec.s-risques{--sc:var(--warn)}
.pr-sec.s-dec2{--sc:#5b2bb0}.pr-sec.s-c2{--sc:#1a45ad}.pr-sec.s-c3{--sc:var(--warn)}.pr-sec.s-c4{--sc:#a8121a}
.pr-sum.q4{grid-template-columns:repeat(4,1fr);gap:6px}
.pr-sum.q4 button{padding:10px 2px}
.pr-sum.q4 b{font-size:17px}
.pr-sum.q4 small{font-size:10px}
.pr-gi{margin:-4px 2px 10px;font-size:12.5px;line-height:1.45;color:var(--muted)}
.pr-gi b{color:var(--fg2)}
.pr-sh.pr-sht{flex-direction:row;align-items:center;gap:12px;padding-left:0;border-left:0;margin-bottom:6px}
.pr-tier{flex:none;display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:58px;height:52px;padding:0 6px;border-radius:12px;background:var(--panel2);background:color-mix(in srgb,var(--sc) 15%,transparent);border:1px solid var(--line2);border-color:color-mix(in srgb,var(--sc) 50%,transparent);color:var(--sc);font-size:20px;font-weight:800;line-height:1;white-space:nowrap}
.pr-sh .pr-tier small{margin-bottom:3px;font-size:9px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;color:var(--muted)}
.pr-shx{display:flex;flex-direction:column;gap:1px;min-width:0}
.pr-val{display:flex;flex-wrap:wrap;justify-content:space-between;gap:2px 10px;margin-top:8px;padding:6px 9px;border-radius:9px;background:var(--panel2);font-size:12px;color:var(--muted)}
.pr-val b{color:var(--fg2)}.pr-val .up,.pr-val .up b{color:var(--ok)}
.pr-sh{display:flex;flex-direction:column;gap:1px;padding-left:10px;border-left:3px solid var(--sc,var(--acc));margin-bottom:4px}
.pr-sh b{font-size:15px;font-weight:800}
.pr-sh small{font-size:12px;color:var(--muted)}
.pr-pk{padding:12px 0;border-top:1px solid var(--line)}
.pr-sh+.pr-pk{border-top:0}
.pr-top{display:grid;grid-template-columns:34px minmax(0,1fr) auto;align-items:center;gap:10px}
.pr-lg{display:flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:50%;background:var(--panel2);overflow:hidden}
.pr-lg img{width:28px;height:28px;object-fit:contain}
.pr-lg i{font-style:normal;font-size:10px;font-weight:800;color:var(--muted)}
.pr-who{display:flex;flex-direction:column;min-width:0}
.pr-who b{font-size:15px;font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pr-who small,.pr-lw small{font-size:12px;color:var(--muted)}
.pr-who small i,.pr-lw small i{font-style:normal;color:var(--dim)}
.pr-cote{display:flex;flex-direction:column;align-items:center;padding:5px 10px;border-radius:12px;background:var(--accbg);border:1px solid rgba(42,102,216,.35)}
.pr-cote b{font-size:19px;font-weight:800;line-height:1.1;color:var(--acc2)}
.pr-cote small{font-size:9.5px;color:var(--muted);white-space:nowrap}
.pr-mid{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:9px 0 6px}
.pr-mk{display:inline-block;padding:2px 9px;border-radius:999px;font-size:11.5px;font-weight:800;background:var(--panel3);color:var(--fg)}
.pr-mk.mkb{background:rgba(214,158,0,.16);color:var(--gold)}.pr-mk.mkp{background:var(--accbg);color:var(--acc2)}
.pr-mk.mka{background:rgba(47,207,124,.14);color:var(--ok)}.pr-mk.mk2{background:rgba(180,140,255,.16);color:#5b2bb0}
em.mkb{font-style:normal;color:var(--gold)}em.mkp{font-style:normal;color:var(--acc2)}em.mka{font-style:normal;color:var(--ok)}em.mk2{font-style:normal;color:#5b2bb0}
.pr-ch{font-size:13px;color:var(--fg2)}
.pr-ch b{font-size:15px;color:var(--fg)}
.pr-bar{height:6px;border-radius:999px;background:var(--panel3);overflow:hidden}
.pr-bar span{display:block;height:100%;border-radius:999px;background:var(--sc,var(--acc))}
.pr-why{margin-top:8px;font-size:12.5px;line-height:1.45;color:var(--fg2)}
.pr-wl{margin:6px 0 0;padding-left:18px;font-size:12.5px;line-height:1.5;color:var(--fg2)}
.pr-wl li{margin:2px 0}
.pr-more{margin-top:6px;padding:4px 0;border:0;background:none;font-size:12px;font-weight:700;color:var(--acc2)}
.pr-r{display:inline-block;padding:2px 8px;border-radius:999px;font-size:11.5px;font-weight:800}
.pr-r.g{background:rgba(47,207,124,.16);color:var(--ok)}.pr-r.p{background:rgba(255,90,110,.15);color:var(--bad)}.pr-r.v{background:var(--panel3);color:var(--muted)}
.pr-pk.res-p,.pr-legs li.res-p{opacity:.72}
.pr-pk.res-r,.pr-legs li.res-r{opacity:.55}
.pr-e{font-size:13px;line-height:1.5;color:var(--muted)}
.pr-tbk{margin-top:12px}
.pr-tbt{margin-bottom:4px}
.pr-tbr{display:grid;grid-template-columns:minmax(0,1fr) auto 52px;align-items:center;gap:8px;padding:6px 0;border-top:1px solid var(--line);font-size:13px}
.pr-tba{color:var(--fg2)}
.pr-tbv b{font-size:14px}.pr-tbv.up b{color:var(--ok)}.pr-tbv.dn b{color:var(--bad)}
.pr-tbr small{text-align:right;font-size:11px;color:var(--muted)}
.pr-bg{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.pr-bg>div{display:flex;flex-direction:column;align-items:center;gap:2px;padding:10px 4px;border-radius:var(--r2);background:var(--panel2);text-align:center}
.pr-bg b{font-size:18px;font-weight:800}
.pr-bg small{font-size:10.5px;line-height:1.25;color:var(--muted)}
.pr-bg .up b,.pr-bsr .up{color:var(--ok)}.pr-bg .dn b,.pr-bsr .dn{color:var(--bad)}
.pr-bs{margin-top:10px}
.pr-bsr{display:grid;grid-template-columns:minmax(0,1fr) auto auto;align-items:center;gap:10px;padding:7px 0;border-top:1px solid var(--line);font-size:13px}
.pr-bsr span{color:var(--fg2)}
.pr-bsr em{font-style:normal;font-weight:800;min-width:64px;text-align:right}
.pr-der{margin-top:8px}
.pr-dr{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;padding:7px 0;border-top:1px solid var(--line);font-size:12.5px}
.pr-dr span{min-width:42px;color:var(--muted);font-weight:700}
.pr-dr b{flex:1;font-weight:600;color:var(--fg2)}
.pr-dc{font-style:normal;padding:1px 7px;border-radius:999px;font-size:11px;font-weight:800;background:var(--panel3);color:var(--muted)}
.pr-dc.g{background:rgba(47,207,124,.16);color:var(--ok)}.pr-dc.p{background:rgba(255,90,110,.15);color:var(--bad)}
.pr-sum.q2{grid-template-columns:repeat(2,1fr)}
/* tickets du site : puces de cote + carte qui se retourne */
.acc-prc span.t30{--tc:#3f6b00}
.acc-prc span.t100{--tc:#a8121a}
.acc-prc span.t250{--tc:#5b2bb0}
.acc-prc span.t500{--tc:#075a53}
/* tickets prudents (~5 a ~25) */
.acc-prc span.t5{--tc:#0a5c34}
.acc-prc span.t10{--tc:#0b5a86}
.acc-prc span.t15{--tc:#3a36a8}
.acc-prc span.t20{--tc:#9a3d00}
.acc-prc span.t25{--tc:#a01560}
/* ce que disent les vrais resultats */
.pr-rr{padding:14px}
.pr-rrk{margin-top:12px}
.pr-rrk .pr-tbt{margin-bottom:4px}
.pr-rrl{display:grid;grid-template-columns:20px minmax(0,1fr) auto;column-gap:8px;row-gap:1px;align-items:baseline;padding:7px 0;border-top:1px solid var(--line)}
.pr-rrl i{grid-row:1/3;font-style:normal;font-size:12px;line-height:1.4;text-align:center}
.pr-rrl span{font-size:13px;color:var(--fg2);line-height:1.35;min-width:0}
.pr-rrl span .pl{color:var(--fg);font-weight:700}
.pr-rrl>b{font-size:14px;font-weight:800;text-align:right;white-space:nowrap}
.pr-rrl small{grid-column:2/4;font-size:11px;color:var(--muted)}
.pr-rrl.up i,.pr-rrl.up>b{color:var(--ok)}
.pr-rrl.dn i,.pr-rrl.dn>b{color:var(--bad)}
.pr-rrl.sp i,.pr-rrl.sp>b{color:var(--gold)}
.pr-rrl.rt i,.pr-rrl.rt>b{color:#a8121a}
.pr-rr>.small:last-child{margin-top:10px}
.pr-rrb{display:inline-block;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:700;white-space:nowrap}
.pr-rrb.up{background:rgba(47,207,124,.14);color:var(--ok)}.pr-rrb.dn{background:rgba(255,90,110,.13);color:var(--bad)}
.acc-prc span.tk b{color:var(--tc)}
.acc-prc span.t50{--tc:var(--gold)}
.pr-rg{border-color:rgba(255,179,57,.35);background:rgba(255,179,57,.05)}
.pr-rg>b{font-size:14px}
.acc-pr{cursor:pointer}
.acc-prp{display:grid;grid-template-columns:34px minmax(0,1fr) auto;align-items:center;gap:10px}
.acc-prc{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.acc-prc span{padding:5px 10px;border-radius:999px;background:var(--panel2);border:1px solid var(--line);font-size:12px;color:var(--fg2)}
.acc-prc b{color:var(--fg)}
.acc-prc small{color:var(--muted)}
.acc-prc span.gc{border-color:rgba(255,179,57,.45);background:rgba(255,179,57,.08)}
/* ---------- PRONOSTICS DU SITE : ajouts foot ---------- */
/* 4 types de pari foot : Buteur (or), Buteur ou passeur (bleu), Passeur decisif (vert), Double (violet) */
.pr-mk.mkd{background:rgba(42,102,216,.15);color:var(--acc2)}
em.mkd{font-style:normal;color:var(--acc2)}
.pr-mk.mke{background:rgba(255,150,80,.15);color:#8f2c03}
em.mke{font-style:normal;color:#8f2c03}
.pr-cote{background:rgba(42,102,216,.12);border-color:rgba(42,102,216,.35)}
.pr-cote b{color:var(--acc2)}
.pr-xi{display:inline-block;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:800;background:rgba(47,207,124,.12);color:var(--ok)}
.pr-rb{margin-top:6px;font-size:11.5px;color:var(--muted)}
.pr-cps{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:8px}
.pr-cps .ctag{padding:2px 8px;font-size:11px}
.pr-cpn{margin-right:2px;font-size:12.5px;color:var(--fg2)}
.pr-cpn b{color:var(--fg)}
.pr-who small,.pr-lw small{line-height:1.45}
.pr-who small u,.pr-lw small u{text-decoration:none;color:var(--fg2);font-weight:700}
.pr-who small .ctag,.pr-lw small .ctag{margin-right:1px}
.pr-lg .nl{width:28px;height:28px;font-size:9px;color:var(--fg2)}
.acc-prp .pr-who small{white-space:normal}
.fpv-t{width:100%;border-collapse:collapse;font-size:12.5px;margin:8px 0}
.fpv-t th{padding:4px 0 4px 8px;font-size:11px;font-weight:700;color:var(--muted);text-align:right}
.fpv-t td{padding:7px 0 7px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap;color:var(--fg2)}
.fpv-t td:first-child{padding-left:0;text-align:left}
.fpv-t .s td{padding-top:14px;font-weight:800;color:var(--fg)}
.fpv-t .nv td{color:var(--fg)}
@media (min-width:1024px){
.pr-sum{max-width:640px}.pr-sum.q4{max-width:760px}
.pr-rr{max-width:760px}
}
/* ===================== LE STYLE « LES CARTES » (le meme que le hockey) ===================== */
body.fb{font-size:16px}
.fb h2,.fb .fi-t,.fb .acc-h,.fb .thn,.fb .drw-top b,.fb header h1{font-family:var(--ft);font-weight:900;text-transform:uppercase;letter-spacing:0;color:var(--fg)}
.fb h2{margin:22px 2px 10px;font-size:26px;line-height:1}.fb .fi-t{font-size:23px;line-height:1}.fb .thn{font-size:27px;line-height:.95}.fb header h1{font-size:27px}.fb:not(.lig) header h1 .lgn,.fb header h1 .p{color:var(--fg)}@media (max-width:759px){.fb header h1 small{display:none!important}.fb header{padding:6px 2px 8px}}.fb header h1 small{font:500 13px/1.3 var(--f);text-transform:none;color:var(--fg2)}
.topbar{background:var(--bg) var(--pts) 0 0/14px 14px;border-bottom:0}
.card,.leg,#rep,.stand,.status,.ticker{border:0}.card{box-shadow:0 3px 0 #1c1a3a26}.card .card,.card .status,.pbox .card{box-shadow:none}.status{border-radius:16px}
.menub,.accb,.refresh,.legbtn,.ch,.dchip,.tbtn,.back,.lsw,.fiablink,.tb-sx input,.search input,.tabs button{border-color:#0000;background:#fff;box-shadow:0 2px 0 #1c1a3a26}.pbtn{border-color:#0000}
.lsw{box-shadow:0 3px 0 #1c1a3a26;border-radius:14px}.lsw button{font-family:var(--ft);font-weight:900;font-size:19px;text-transform:uppercase;letter-spacing:0;color:var(--fg)}.lsw button.on,.drw-lg button.on{background:#dc2a24;color:#fff;transform:rotate(-2deg)}
.acc+.chips{margin-top:16px}.ch{min-height:44px;font-size:15px;font-weight:700;color:var(--fg);border-radius:11px}.ch.on{background:#1c1a3a;color:#fff}.dchip{border-radius:11px}.dchip.on{background:#dc2a24;color:#fff;transform:rotate(-2deg)}.dchip.on span{color:#fff;opacity:1}
.back{min-height:44px;border-radius:11px;font-size:15px;font-weight:700;color:var(--fg)}.legbtn{min-height:46px;font-size:15px}.refresh{min-height:40px;border-radius:11px}
/* un match : deux carres aux couleurs des clubs */
.gm .teams{gap:10px;align-items:stretch}.gm .team{display:flex;flex-direction:column;align-items:center;justify-content:flex-start;padding:12px 6px 10px;border-radius:12px;background:var(--q,#2b2a55);color:#fff}.gm .team.cl{color:#1c1a3a;box-shadow:inset 0 0 0 2px #1c1a3a2e}
.gm .team .logo{width:62px;height:62px;background:#fff}.gm .team .tn{font:900 20px/.95 var(--ft);text-transform:uppercase}.gm .team .tr{margin-top:5px;color:inherit;font-size:13px}.gm .vs{margin:0}.vsc{font:900 38px/1 var(--ft);color:var(--fg);white-space:nowrap}
.gm .time{font-size:16px;font-weight:700;color:var(--fg)}
.xg .n,.probs b,.acc-big b,.acc-fg b,.acc-sc,.acc-hr,.tv,.chs-t b,.chs-t i,.acc-big i,.acc-fg i,.pr-cote b,.tile .tv,.score,.acc-tm b,.acc-p>b{font-family:var(--ft);font-weight:900;letter-spacing:0}
.xg .n{font-size:31px}.probs b{font-size:22px}.acc-big b,.acc-fg b{font-size:48px}.acc-big i,.acc-fg i{font-size:24px}.acc-hr,.acc-sc{font-size:38px}.chs-t b,.tile .tv{font-size:31px}.chs-t i{font-size:21px}.acc-tm b{font-size:24px}.acc-p>b{font-size:21px}.pr-cote b{font-size:24px}
.acc-h{font-size:20px;line-height:1}.acc-h .live{font:800 12px/1.3 var(--f)}.acc-st{color:var(--live)}.acc-hero{rotate:-.6deg}.acc>.acc-t:nth-child(odd):not(.acc-wide):not(.acc-hero){rotate:.5deg}.acc-tm img{width:60px;height:60px}
.bar{height:12px}.bar3 .n{background:#b8b1c4}
/* barre du bas : la carte rouge glisse sous l'onglet choisi */
.bnav{--k:0;background:#fff;border:0;box-shadow:0 -3px 0 #1c1a3a1f;padding-left:0;padding-right:0}.bnav button{z-index:1;color:var(--fg);font-size:13px;font-weight:700}.bnav button.on{color:#fff}.bnav button.on::before{display:none}
.bnav::before{content:"";position:absolute;z-index:0;left:0;top:-9px;width:16.666%;height:calc(var(--bn) + 3px);background:linear-gradient(#dc2a24,#dc2a24) center/calc(100% - 6px) 100% no-repeat;transform:translateX(calc(var(--k)*100%)) rotate(-3deg);transition:transform .45s cubic-bezier(.3,1.4,.5,1)}
.bnav button.lv::after{border-color:#fff}.bnav button.on.lv::after{border-color:#dc2a24;background:#ffd45c}
/* menu */
.drw{background:var(--bg) var(--pts) 0 0/14px 14px;border:0}.drw-top{background:var(--bg);border-bottom:0}.drw-top b{font-size:27px}.drw-s{margin-bottom:4px;background:#fff}.drw-s.cur{background:#fff;box-shadow:inset 5px 0 0 #dc2a24}.drw-s.cur .drw-go{color:#a8121a}.drw-go{min-height:50px;font-size:17px;font-weight:700}.drw-lg,.drw-sr,.drw-calme,.drw-x{border:0}.drw-ic{color:inherit}.drw-h,.drw-f{color:var(--fg2)}
.dc-s{background:#6b6480}.dc-s i{background:#fff}.drw-calme.on .dc-s{background:#0d7a45}
.logo.big.ph{border-radius:14px}.pr-tier,.pr-st{border-color:#0000}
/* les tickets : de vrais tickets, avec les encoches */
.fb .tk h3{font:900 27px/1 var(--ft);text-transform:uppercase;color:var(--fg)}.fb .tk-d{padding:0 24px;border:0;border-radius:12px;background:#fff;-webkit-mask:radial-gradient(circle 10px at 0 38px,#0000 97%,#000) left/51% 100% no-repeat,radial-gradient(circle 10px at 100% 38px,#0000 97%,#000) right/51% 100% no-repeat;mask:radial-gradient(circle 10px at 0 38px,#0000 97%,#000) left/51% 100% no-repeat,radial-gradient(circle 10px at 100% 38px,#0000 97%,#000) right/51% 100% no-repeat}
.fb .card.tk{padding:0;background:none;box-shadow:none}.fb .tk-d{margin:0 0 12px}.fb .tk-d summary{min-height:76px}.fb .tk-d[open] summary{border-bottom:2px dashed #1c1a3a66}.fb .tk-c{font:900 34px/1 var(--ft);min-width:70px}.fb .tk-c small{font:500 14px/1.1 var(--f)}.fb .tk-t b{font-size:18px}
.fb .tk-f .tk-d summary{margin:0 -24px;padding:8px 24px;background:#c9221d;color:#fff}.fb .tk-f .tk-d summary::after{border-color:#fff}.fb .tk-f .tk-d summary *{color:#fff}.fb .tk-f .tk-d summary .pr-r{background:#fff}.fb .tk-f .tk-d summary .pr-r.g{color:var(--ok)}.fb .tk-f .tk-d summary .pr-r.p{color:var(--bad)}.fb .tk-f .tk-d summary .pr-r.v{color:var(--muted)}
/* une page arrive : les cartes sont distribuees */
.anim>.card,.anim .acc>.card,.anim .tk-d{animation:dist .42s cubic-bezier(.2,1.35,.4,1) backwards}.anim .card:nth-child(2),.anim .tk-d:nth-of-type(2){animation-delay:.06s}.anim .card:nth-child(3),.anim .tk-d:nth-of-type(3){animation-delay:.12s}.anim .card:nth-child(4){animation-delay:.18s}.anim .card:nth-child(n+5){animation-delay:.24s}
'''
