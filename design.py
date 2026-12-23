# -*- coding: utf-8 -*-
# ================== LE DESIGN DU SITE ==================
# Un seul theme sombre et sobre, pense d'abord pour le telephone.
# Polices du telephone (aucune police a telecharger), tres peu d'animations.
CSS = r'''
:root{
--bg:#0a0e14;--bg2:#0d121a;--panel:#121923;--panel2:#18212d;--panel3:#202b39;
--line:#222d3b;--line2:#2d3a4b;
--fg:#e9eef5;--fg2:#c4cdd9;--muted:#8d9aac;--dim:#667386;
--acc:#3d9bff;--acc2:#8cc4ff;--accbg:rgba(61,155,255,.14);--acctx:#04121f;
--home:#3d9bff;--away:#ff7a8a;
--live:#ff3d5e;--ok:#2fcf7c;--warn:#ffb339;--gold:#f6c64a;--bad:#ff5a6e;
--ice:var(--acc);--red:#ff5a6e;--neon:var(--acc);--neon2:var(--live);--glow:var(--accbg);
--r:16px;--r2:11px;--top:60px;--bn:62px;
--f:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
color-scheme:dark}
body.khl{--acc:#ff5a6e;--acc2:#ffa3ad;--accbg:rgba(255,90,110,.14);--acctx:#1f0509;--home:#ff5a6e;--away:#6aa8ff}
body.liiga{--acc:#2dc8c8;--acc2:#93e6e6;--accbg:rgba(45,200,200,.14);--acctx:#031a1a;--home:#2dc8c8;--away:#ff9466}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%;scroll-padding-top:calc(var(--top) + 8px)}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.45 var(--f);-webkit-font-smoothing:antialiased;-webkit-tap-highlight-color:transparent;min-height:100vh;padding-bottom:calc(var(--bn) + env(safe-area-inset-bottom) + 12px);font-variant-numeric:tabular-nums}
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
/* types de match NHL : pre-saison, series, match special */
.gtrow{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:0 0 8px}
.gtag{display:inline-block;font:700 10px/1 Oswald,sans-serif;letter-spacing:.06em;text-transform:uppercase;padding:4px 7px;border-radius:6px;border:1px solid currentColor;white-space:nowrap;vertical-align:middle}
.gtag.gt1{color:#a7b4c6;background:rgba(167,180,198,.10)}
.gtag.gt3{color:#ffcf4a;background:rgba(255,207,74,.12)}
.gtag.gtx{color:#d59bff;background:rgba(213,155,255,.12)}
.gts{font-size:11px;color:var(--muted);font-weight:600}
.gtnote{font-size:11px;line-height:1.4;color:var(--muted);background:var(--panel2);border-radius:8px;padding:6px 9px;margin:6px 0 4px}
.leg .gtag{margin-right:2px}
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
.drwo{position:fixed;inset:0;z-index:70;background:rgba(0,0,0,.6);opacity:0;pointer-events:none;transition:opacity .2s}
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
.sx-dd{display:none;position:absolute;left:0;right:0;top:calc(100% + 6px);z-index:65;max-height:min(70vh,520px);overflow-y:auto;overscroll-behavior:contain;padding:6px;background:var(--panel);border:1px solid var(--line2);border-radius:14px;box-shadow:0 18px 40px rgba(0,0,0,.5)}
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
.pch.pa{background:rgba(246,198,74,.13);color:var(--gold)}
.ppb{margin-left:4px;padding:0 5px;border-radius:4px;background:var(--warn);color:#201300;font-size:10px;font-weight:800}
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
.bc-pepn{margin-top:4px;padding:3px 10px;border-radius:999px;background:rgba(246,198,74,.13);color:var(--gold);font-size:12px;font-weight:700}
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
.bc-ok{flex:none;padding:1px 6px;border-radius:999px;background:var(--ok);color:#03200f;font-size:10px;font-weight:800}
.bc-r.pep{margin:0 -6px;padding-left:6px;padding-right:6px;border-radius:8px;background:rgba(246,198,74,.08)}
.bc-r.pep .pch{background:rgba(246,198,74,.18);color:var(--gold)}
.gem{margin-right:3px;font-size:12px}
.k-pts .bc-cols{gap:0 10px}
.k-pts .bc-r{gap:3px}
.k-pts .bc-r .pch{padding:1px 5px;font-size:10.5px}
.k-pts .bc-r .pch.pt{min-width:15px;padding:0;text-align:right;font-size:10.5px}
.k-pts .bc-ok{padding:1px 4px}
.bc-whys{margin-top:10px;display:flex;flex-direction:column;gap:4px}
.bc-whys.none{display:block;font-size:12px;color:var(--muted)}
.bc-why{display:flex;gap:6px;padding:7px 9px;border-radius:9px;background:rgba(246,198,74,.08);font-size:12px;line-height:1.4;color:var(--fg2)}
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
.acc-pc{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:7px;font-size:13px;font-weight:800}
.acc-pc>span:first-child{color:var(--away)}
.acc-pc>span:last-child{color:var(--home)}
.acc-pc>span:first-child,.acc-pc>span:last-child,.acc-lab b{white-space:nowrap}
.acc-lab{text-align:center;text-wrap:balance;font-size:11px!important;font-weight:500;color:var(--muted)!important}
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
.rqj{margin-top:10px;padding:10px 12px;border:1px solid var(--line);border-radius:12px;background:var(--panel)}
.rqj-h{display:flex;align-items:baseline;gap:8px;min-width:0}
.rqj-h b{font-size:15px}
.rqj-h span{font-size:12px;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rqj-v{margin-top:6px;font-size:14px;font-weight:800;line-height:1.3;color:var(--fg2)}
.rqj-e{margin-top:2px;font-size:12px;line-height:1.35;color:var(--muted)}
.rqj-e b{color:var(--fg2)}
.rqj-v.up{color:var(--ok)}
.rqj-v.dn{color:var(--bad)}
.rqj-m{display:flex;flex-wrap:wrap;gap:2px 12px;margin-top:6px;font-size:12px;color:var(--muted)}
.rqj-m b{font-weight:700;color:var(--fg2)}
.rqj-m .up b{color:var(--ok)}
.rqj-m .dn b{color:var(--bad)}
.rqj-w{margin-top:4px;font-size:12px;line-height:1.35;color:var(--fg2)}
.rqj-w.up b{color:var(--ok)}
.rqj-w.dn b{color:var(--bad)}
.rqj-w i{font-style:normal;color:var(--dim)}
.rqj-l{margin-top:10px}
.rqj-l>i{display:block;font-style:normal;font-size:10px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim);margin-bottom:2px}
.rqj-p{display:flex;justify-content:space-between;align-items:baseline;gap:8px;padding:4px 0;border-top:1px solid var(--line)}
.rqj-p .pl{cursor:pointer;font-weight:600;font-size:13px;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rqj-pc{white-space:nowrap}
.rqj-pc small{margin-right:8px;font-size:11px;color:var(--dim)}
.rqj-pc b{font-size:15px;font-weight:800}
.rqj-pc b.up{color:var(--ok)}
.rqj-pc b.dn{color:var(--bad)}
.rqj-n{margin-top:8px}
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

/* ---------- % final NHL : detail du calcul (fiche joueur) et bilan (fiabilite) ---------- */
.fx{margin-top:12px;padding-top:10px;border-top:1px solid var(--line)}
.fx-h{margin-bottom:6px;font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.fx-b{display:flex;align-items:baseline;justify-content:space-between;gap:10px;padding:6px 0;font-size:12px;color:var(--muted)}
.fx-b b{flex:none;color:var(--fg);white-space:nowrap}
.fx-b.fin{margin-top:4px;padding-top:8px;border-top:1px solid var(--line2)}
.fx-b.fin b{font-size:15px;color:var(--acc2)}
.fx-r{display:flex;align-items:baseline;justify-content:space-between;gap:10px;padding:6px 0;border-bottom:1px dashed var(--line);font-size:12px;color:var(--fg2)}
.fx-r span{min-width:0}
.fx-r b{flex:none;white-space:nowrap;font-weight:700}
.fx-r.up b{color:var(--ok)}
.fx-r.dn b{color:var(--bad)}
.fx-ab{margin-top:10px;padding:8px 10px;border-radius:10px;background:rgba(255,90,110,.12);color:var(--bad);font-size:12px;font-weight:700}
.fx-cmp{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:10px 0 6px}
.fx-cmp div{padding:10px 6px;border-radius:12px;background:var(--panel2);text-align:center}
.fx-cmp span{display:block;margin-bottom:2px;font-size:11px;color:var(--muted)}
.fx-cmp b{font-size:20px;font-weight:800}
.fx-cmp .on{background:var(--accbg)}
.fx-cmp .on b{color:var(--acc2)}
.abs{padding:1px 6px;border-radius:999px;background:rgba(255,90,110,.14);color:var(--bad);font-size:10px;font-weight:800}

/* ---------- EN CLAIR (debutants), confiance, guide ---------- */
.cfd{display:inline-flex;align-items:flex-end;gap:2px;height:12px;vertical-align:middle}
.cfd i{display:block;width:4px;border-radius:1px;background:var(--line2)}
.cfd i:nth-child(1){height:5px}.cfd i:nth-child(2){height:8px}.cfd i:nth-child(3){height:12px}
.cfd.cf2 i{background:var(--ok)}
.cfd.cf1 i:nth-child(-n+2){background:var(--warn)}
.cfd.cf0 i:nth-child(1){background:var(--bad)}
.cfd.sm{flex:none;height:10px;gap:1px;margin-left:1px}.cfd.sm i{width:3px}.cfd.sm i:nth-child(1){height:4px}.cfd.sm i:nth-child(2){height:7px}.cfd.sm i:nth-child(3){height:10px}
.bc-cfl{display:flex;align-items:center;justify-content:center;gap:6px;margin-top:6px;font-size:11.5px;color:var(--muted)}
.clr{margin-top:12px;padding:12px;border-radius:14px;background:var(--panel2)}
.clr-h{margin-bottom:4px;font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--acc2)}
.clr-r{display:grid;grid-template-columns:64px 42px minmax(0,1fr) auto;align-items:center;gap:6px;padding:7px 0;border-bottom:1px solid var(--line);font-size:13px}
.clr-t{color:var(--fg2);font-weight:600;white-space:nowrap}
.clr-p{font-weight:800;color:var(--fg);text-align:right;white-space:nowrap}
.clr-s{min-width:0;color:var(--muted);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.niv{padding:2px 8px;border-radius:999px;font-size:11px;font-weight:800;white-space:nowrap}
.niv.n0{background:rgba(47,207,124,.18);color:var(--ok)}
.niv.n1{background:rgba(47,207,124,.09);color:#8fe3b5}
.niv.n2{background:rgba(255,179,57,.14);color:var(--warn)}
.niv.n3,.niv.n4{background:rgba(141,154,172,.14);color:var(--muted)}
.clr-ex{margin-top:9px;font-size:12.5px;line-height:1.45;color:var(--fg2)}
.clr-ex b{color:var(--fg)}
.clr-cf{display:flex;align-items:center;gap:9px;margin-top:10px;padding:8px 10px;border-radius:10px;background:var(--panel);font-size:12.5px;line-height:1.4;color:var(--fg2)}
.clr-cf .cfd{flex:none}
.clr-cf b{color:var(--fg)}
.clr-w{margin-top:10px}
.clr-wh{margin-bottom:2px;font-size:12px;font-weight:800;color:var(--fg)}
.clr-wi{display:flex;gap:8px;margin-top:4px;padding:4px 0 4px 8px;border-left:3px solid var(--line2);font-size:12.5px;line-height:1.4;color:var(--fg2)}
.clr-wi.up{border-left-color:var(--ok)}
.clr-wi.dn{border-left-color:var(--bad)}
.clr-wi .ic{flex:none;width:20px;text-align:center}
.clr-cj{margin-top:10px;padding-top:9px;border-top:1px solid var(--line);font-size:12.5px;color:var(--fg2)}
.clr-cj b{color:var(--fg)}
.clr-cj small{display:block;margin-top:3px;font-size:11.5px;line-height:1.4;color:var(--muted)}
.clr-g{display:block;width:100%;height:38px;margin-top:10px;border:1px solid var(--line2);border-radius:10px;background:var(--panel);color:var(--acc2);font-size:13px;font-weight:700}
.fxd{margin-top:6px}
.fxd summary{padding:9px 0 3px;font-size:12.5px;font-weight:700;color:var(--acc2);list-style:none;cursor:pointer}
.fxd summary::-webkit-details-marker{display:none}
.fxd summary::before{content:'\25B8  '}
.fxd[open] summary::before{content:'\25BE  '}
.fxd .fx{margin-top:6px}
/* ---------- NHL : le nouveau calcul (fiche, risques, preuve) ---------- */
.clr-pj{margin-top:10px;padding:8px 10px;border-radius:10px;background:rgba(255,179,57,.11);font-size:12.5px;line-height:1.45;color:var(--fg2)}
.clr-pj b{color:var(--fg)}
.clr-pj.no{background:rgba(255,90,110,.12)}
.clr-pj.ok{background:rgba(47,207,124,.11)}
.nfx{width:100%;margin:2px 0 8px;border-collapse:collapse;font-size:12.5px}
.nfx th{padding:4px 0 4px 8px;font-size:11px;font-weight:700;color:var(--muted);text-align:right}
.nfx td{padding:7px 0 7px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap;color:var(--fg2)}
.nfx td:first-child{padding-left:0;text-align:left;white-space:normal}
.nfx td small{display:block;font-size:11px;color:var(--muted)}
.nfx td.up{font-weight:700;color:var(--ok)}
.nfx td.dn{font-weight:700;color:var(--bad)}
.nfx td.eq{color:var(--dim)}
.nfx .fin td{border-top:1px solid var(--line2);border-bottom:0;font-weight:800;color:var(--fg)}
.rq-f.fin{border-top:1px solid var(--line2);border-bottom:0}
.rq-f.fin .rq-fl,.rq-f.fin .rq-fv{font-weight:800;color:var(--fg)}
.rq-f.fin .rq-ar{color:var(--muted)}
.gk-q{font-style:normal;color:var(--warn)}
.pj-q{display:inline-block;padding:0 6px;border-radius:999px;background:rgba(255,179,57,.13);color:var(--warn);font-size:10.5px;font-weight:700;line-height:1.6;white-space:nowrap}
.pj-q.no{background:rgba(141,154,172,.14);color:var(--muted)}
.pv-k{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:10px 0 0}
.pv-k>div{display:flex;flex-direction:column;padding:10px 12px;border-radius:12px;background:var(--panel2)}
.pv-k span{font-size:11.5px;line-height:1.35;color:var(--muted)}
.pv-k b{margin:auto 0 0;padding-top:6px;font-size:23px;font-weight:800;line-height:1.15;font-variant-numeric:normal}
.pv-k small{margin-top:2px;font-size:11.5px;color:var(--fg2)}
.pv-s{margin:10px 0 0;padding-left:10px;border-left:3px solid var(--acc);font-size:13px;line-height:1.45;color:var(--fg2)}
.pv-s p{margin:0}
.pv-s p+p{margin-top:6px}
.pv-s b{color:var(--fg)}
.pv-g{max-width:480px;margin:14px auto 0}
.pv-g svg{display:block;width:100%;height:auto;overflow:visible}
.pv-g text{fill:var(--muted);font-family:var(--f);font-size:11px}
.pv-g .pv-ax{fill:var(--fg2);font-size:11px;font-weight:600}
.pv-g .pv-lb{fill:var(--fg2);font-size:11.5px}
.pv-g .pv-lb.f{fill:var(--fg);font-weight:700}
.pv-gl{stroke:var(--line);stroke-width:1}
.pv-id{stroke:var(--muted);stroke-width:1.5;stroke-dasharray:6 4}
.pv-l{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.pv-l.n{stroke:var(--acc)}
.pv-l.o{stroke:var(--dim)}
.pv-p{stroke:var(--panel);stroke-width:2}
.pv-p.n{fill:var(--acc)}
.pv-p.o{fill:var(--dim)}
.pv-p.on{stroke:var(--fg)}
.pv-h{fill:transparent;cursor:pointer;outline:0}
.pv-h:focus-visible{stroke:var(--acc2);stroke-width:2}
.pv-lg{display:flex;flex-wrap:wrap;gap:4px 14px;margin-top:8px;font-size:12px;color:var(--fg2)}
.pv-lg span{display:inline-flex;align-items:center;gap:6px}
.pv-lg i{width:10px;height:10px;border-radius:50%}
.pv-lg i.n{background:var(--acc)}
.pv-lg i.o{background:var(--dim)}
.pv-lg i.id{width:16px;height:0;border-radius:0;border-top:1.5px dashed var(--muted)}
.pv-r{min-height:36px;margin-top:8px;padding:8px 10px;border-radius:10px;background:var(--panel2);font-size:12px;line-height:1.4;color:var(--fg2)}
.pv-r b{color:var(--fg)}
.pv-t{width:100%;border-collapse:collapse;font-size:12.5px}
.pv-t th{padding:4px 0 4px 8px;font-size:11px;font-weight:700;color:var(--muted);text-align:right}
.pv-t td{padding:7px 0 7px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap;color:var(--fg2)}
.pv-t th:first-child,.pv-t td:first-child{padding-left:0;text-align:left;white-space:normal}
.pv-t td b{color:var(--fg)}
.pv-t .s td{padding-top:12px;font-weight:800;color:var(--fg)}
.pv-e{padding:8px 0;border-bottom:1px solid var(--line)}
.pv-et{display:flex;align-items:baseline;justify-content:space-between;gap:10px;font-size:13px;font-weight:600}
.pv-et small{display:block;margin-top:1px;font-size:11.5px;font-weight:400;line-height:1.35;color:var(--muted)}
.pv-et b{flex:none;font-size:13px;font-weight:800;white-space:nowrap}
.pv-b{position:relative;height:6px;margin-top:6px;border-radius:999px;background:var(--panel3)}
.pv-b span{position:absolute;top:0;bottom:0}
.pv-b .up{border-radius:0 4px 4px 0;background:var(--ok)}
.pv-b .dn{border-radius:4px 0 0 4px;background:var(--bad)}
.pv-b i{position:absolute;top:-3px;bottom:-3px;left:50%;width:2px;margin-left:-1px;background:var(--fg2)}
@media (min-width:1024px){#content .pv{grid-column:1/-1}.pv-2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 32px;align-items:start}}
.gdbtn{display:flex;align-items:center;gap:10px;width:100%;margin:0 0 8px;padding:9px 14px;border:1px solid rgba(61,155,255,.35);border-radius:12px;background:var(--accbg);color:var(--fg2);font-size:13px;text-align:left}
.gdbtn b{color:var(--acc2)}
.gd-ic{font-size:17px;line-height:1}
.gd{position:fixed;inset:0;z-index:300;display:none;align-items:flex-end;justify-content:center;background:rgba(0,0,0,.62)}
.gd.on{display:flex}
body.gdon{overflow:hidden}
.gd-p{display:flex;flex-direction:column;width:100%;max-width:640px;max-height:92vh;max-height:92dvh;background:var(--panel);border:1px solid var(--line2);border-bottom:0;border-radius:18px 18px 0 0}
.gd-top{flex:none;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px 14px 12px 16px;border-bottom:1px solid var(--line);font-size:15px}
.gd-x{flex:none;width:38px;height:38px;border:1px solid var(--line2);border-radius:50%;background:var(--panel2);color:var(--fg);font-size:22px;line-height:1;padding:0}
.gd-b{overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;padding:2px 16px calc(20px + env(safe-area-inset-bottom))}
.gd-b section{padding:12px 0;border-bottom:1px solid var(--line)}
.gd-b h3{display:flex;align-items:center;gap:8px;margin:0 0 6px;font-size:14.5px;color:var(--fg)}
.gd-b p{margin:6px 0;font-size:13px;line-height:1.55;color:var(--fg2)}
.gd-b b{color:var(--fg)}
.gd-b p.gd-s{font-size:12px;color:var(--muted)}
.gd-t{width:100%;margin:8px 0;border-collapse:collapse;font-size:12px}
.gd-t th,.gd-t td{padding:6px 3px;border-bottom:1px solid var(--line);text-align:center;color:var(--fg2);white-space:nowrap}
.gd-t td:first-child{text-align:left;font-weight:700;color:var(--fg)}
.gd-t th.n0{color:var(--ok)}.gd-t th.n1{color:#8fe3b5}.gd-t th.n2{color:var(--warn)}.gd-t th.n3{color:var(--muted)}
.gd-l{margin:6px 0;padding:0;list-style:none}
.gd-l li{display:flex;align-items:flex-start;gap:10px;padding:5px 0;font-size:13px;line-height:1.45;color:var(--fg2)}
.gd-l li>span:first-child{flex:none;width:24px;text-align:center;margin-top:1px}
.gd-w{margin-top:14px;padding:12px;border:1px solid rgba(255,179,57,.3);border-radius:12px;background:rgba(255,179,57,.10);font-size:12.5px;line-height:1.5;color:var(--fg2)}
.gd-w b{display:block;margin-bottom:4px;color:var(--warn)}
@media (min-width:700px){.gd{align-items:center}.gd-p{border-bottom:1px solid var(--line2);border-radius:18px}}
/* ---------- face-a-face : le joueur contre l'adversaire du soir ---------- */
.du{padding:0;overflow:hidden}
.du-top{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px 14px 0}
.du-eb{flex:none;font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--acc2)}
.du-when{min-width:0;font-size:12px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.du-vs{display:grid;grid-template-columns:minmax(0,1fr) 46px minmax(0,1fr);align-items:center;margin:10px 14px 0;padding:14px 6px 12px;border:1px solid var(--line);border-radius:14px;background:linear-gradient(112deg,var(--accbg) 0,var(--accbg) 49.5%,rgba(255,122,138,.11) 50.5%,rgba(255,122,138,.11) 100%)}
.du-sd{display:flex;flex-direction:column;align-items:center;gap:6px;min-width:0;text-align:center}
.du-av{display:flex;align-items:center;justify-content:center;width:58px;height:58px;border-radius:50%;background:var(--panel3);box-shadow:0 0 0 2px var(--acc),0 6px 18px rgba(0,0,0,.35);overflow:hidden}
.du-av img{width:100%;height:100%;object-fit:cover}
.du-av.lg{box-shadow:0 0 0 2px var(--away),0 6px 18px rgba(0,0,0,.35)}
.du-av.lg img{width:74%;height:74%;object-fit:contain}
.du-nl{font-style:normal;font-size:13px;font-weight:800;color:var(--fg2)}
.du-sd b{display:-webkit-box;max-width:100%;overflow:hidden;font-size:14px;font-weight:800;line-height:1.2;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow-wrap:anywhere}
.du-sd i{font-style:normal;font-size:11.5px;color:var(--muted);white-space:nowrap;max-width:100%;overflow:hidden;text-overflow:ellipsis}
.du-x{display:flex;justify-content:center}
.du-x b{display:flex;align-items:center;justify-content:center;width:40px;height:40px;border:1px solid var(--line2);border-radius:50%;background:var(--bg);font-size:12.5px;font-weight:900;letter-spacing:.05em}
.du-in{padding:12px 14px 14px}
.du-bd{display:flex;align-items:flex-start;gap:8px;margin-bottom:12px;padding:10px 12px;border:1px solid var(--line);border-radius:12px;background:var(--panel2);font-size:13.5px;font-weight:700;line-height:1.35;color:var(--fg2)}
.du-bd>span:first-child{flex:none}
.du-bd.hot{border-color:rgba(246,198,74,.32);background:rgba(246,198,74,.1);color:#ffe08a}
.du-bd.cold{border-color:rgba(61,155,255,.3);background:rgba(61,155,255,.1);color:#a9d2ff}
.du-k{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;margin-bottom:14px}
.du-kt{min-width:0;padding:9px 2px 8px;border-radius:11px;background:var(--panel2);text-align:center}
.du-kt b{display:block;font-size:20px;font-weight:800;line-height:1.1;font-variant-numeric:tabular-nums}
.du-kt span{display:block;margin-top:3px;font-size:10.5px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.du-kt.hi{background:var(--accbg)}
.du-kt.hi b{color:var(--acc2)}
.du-sec{margin-bottom:14px}
.du-h{margin-bottom:6px;font-size:13px;font-weight:800}
.du-cl{margin:8px 0 2px;font-size:11.5px;color:var(--muted)}
.du-bar{display:grid;grid-template-columns:86px minmax(0,1fr) 42px;align-items:center;gap:8px;margin-top:5px;font-size:12px}
.du-bl{color:var(--fg2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.du-bt{height:8px;border-radius:6px;background:var(--panel3);overflow:hidden}
.du-bt i{display:block;height:100%;border-radius:6px}
.du-bt i.a{background:var(--acc)}
.du-bt i.b{background:var(--dim)}
.du-bar b{text-align:right;font-variant-numeric:tabular-nums}
.du-vd{margin-top:9px;font-size:12.5px;line-height:1.4;color:var(--fg2)}
.du-vd b{color:var(--fg)}
.du-vd .up{font-weight:800;color:var(--ok)}
.du-vd .dn{font-weight:800;color:var(--bad)}
.du-rgs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.du-rg{display:flex;flex-direction:column;align-items:center;min-width:0;padding:10px 4px 9px;border-radius:12px;background:var(--panel2);text-align:center}
.du-ring{position:relative;display:flex;align-items:center;justify-content:center;width:56px;height:56px;border-radius:50%;background:conic-gradient(var(--acc) calc(var(--p)*1%),var(--panel3) 0)}
.du-ring::before{content:"";position:absolute;inset:6px;border-radius:50%;background:var(--panel2)}
.du-ring b{position:relative;font-size:15px;font-weight:800;font-variant-numeric:tabular-nums}
.du-ring small{font-size:10px;color:var(--muted)}
.du-rl{margin-top:6px;font-size:11.5px;font-weight:700;line-height:1.2;color:var(--fg2)}
.du-rq{margin-top:2px;font-size:11px;color:var(--muted)}
.du-rec{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-bottom:14px;font-size:12.5px;color:var(--fg2)}
.du-rs{display:inline-block;padding:2px 7px;border-radius:7px;font-size:12px;font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap}
.du-rs.w{background:rgba(47,207,124,.15);color:var(--ok)}
.du-rs.l{background:rgba(255,90,110,.14);color:var(--bad)}
.du-rs.o{background:rgba(255,179,57,.15);color:var(--warn)}
.du-rs.n{background:var(--panel3);color:var(--muted)}
.du-tl{position:relative;margin:0;padding:0;list-style:none}
.du-tl::before{content:"";position:absolute;top:8px;bottom:8px;left:57px;width:2px;border-radius:2px;background:var(--line)}
.du-li{position:relative;display:grid;grid-template-columns:46px minmax(0,1fr);gap:22px;padding:7px 0}
.du-li::before{content:"";position:absolute;top:14px;left:53px;width:10px;height:10px;border-radius:50%;background:var(--dim);box-shadow:0 0 0 3px var(--panel)}
.du-li.w::before{background:var(--ok)}
.du-li.l::before{background:var(--bad)}
.du-li.o::before{background:var(--warn)}
.du-dt{text-align:right;line-height:1.15}
.du-dt b{display:block;font-size:12.5px;font-weight:800;white-space:nowrap}
.du-dt i{font-style:normal;font-size:11px;color:var(--muted)}
.du-bo{min-width:0}
.du-l1{display:flex;flex-wrap:wrap;align-items:center;gap:6px}
.du-wh{font-size:12px;color:var(--muted)}
.du-tg{padding:1px 6px;border-radius:6px;background:var(--panel3);font-size:10.5px;font-weight:700;color:var(--fg2)}
.du-tg.po{background:rgba(246,198,74,.14);color:var(--gold)}
.du-l2{display:flex;flex-wrap:wrap;gap:5px;margin-top:6px}
.du-c{padding:2px 8px;border:1px solid var(--line2);border-radius:999px;font-size:11.5px;color:var(--fg2);white-space:nowrap}
.du-c.g{border-color:transparent;background:rgba(246,198,74,.16);color:var(--gold);font-weight:800}
.du-c.a{border-color:transparent;background:var(--accbg);color:var(--acc2);font-weight:700}
.du-c.k{border-color:transparent;background:var(--panel3);color:var(--fg);font-weight:700}
.du-c.z,.du-c.t{color:var(--muted)}
.du-sn{position:relative;margin:8px 0 0 68px;font-size:10.5px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.du-tl:not(.open) .du-hid{display:none}
.du-more{width:100%;justify-content:center;margin:8px 0 0}
.du-lg{margin-top:8px;font-size:11px;line-height:1.4;color:var(--dim)}
.du-nt{padding:10px 11px;border-radius:10px;background:var(--panel2);font-size:12px;line-height:1.45;color:var(--muted)}
.du-nt b{color:var(--fg2)}
.du-pick{display:flex;align-items:center;gap:8px;margin-top:12px;font-size:12px;color:var(--muted)}
.du-pick span{flex:none}
.du-pick select{flex:1;min-width:0;height:38px;padding:0 10px;border:1px solid var(--line2);border-radius:10px;background:var(--panel2);color:var(--fg);font-size:13px}
.du-wait{padding:16px 6px;font-size:13px;line-height:1.45;color:var(--muted);text-align:center}
.du-wait .back{margin:10px 0 0}
.du-ld{min-height:230px}
.du-sp{display:inline-block;width:14px;height:14px;margin:0 8px -2px 0;border:2px solid var(--line2);border-top-color:var(--acc);border-radius:50%;animation:du-r .8s linear infinite}
@keyframes du-r{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){.du-sp{animation:none}}

/* ---------- PRONOSTICS DU SITE ---------- */
.pr{--pb:var(--gold);--pa:var(--ok);--pp:var(--acc);--p2:#b48cff}
.pr-hero{background:linear-gradient(150deg,var(--accbg),transparent 62%),var(--panel);border-color:var(--line2)}
.pr-hk{font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--acc2)}
.pr-ht{margin:4px 0 6px;font-size:21px;font-weight:800;line-height:1.2}
.pr-hs{font-size:13px;line-height:1.5;color:var(--fg2)}
.pr-nt{margin-top:12px;font-size:13px;font-weight:700;color:var(--fg)}
.pr-st{margin-top:10px;padding:7px 10px;border-radius:10px;background:var(--panel2);border:1px solid var(--line);font-size:12px;color:var(--fg2)}
.pr-st.fg{border-color:rgba(246,198,74,.4);background:rgba(246,198,74,.08)}
.pr-warn{margin-top:10px;font-size:12px;color:var(--muted)}
.pr-ub{margin-top:10px;padding:9px 11px;border-radius:12px;border:1px solid var(--line);background:var(--panel2);font-size:12px;line-height:1.45;color:var(--fg2)}
.pr-ub>b{display:block;font-size:13px;color:var(--fg);margin-bottom:2px}
.pr-ub span b{color:var(--fg)}
.pr-ub.ok{border-color:rgba(47,207,124,.45);background:rgba(47,207,124,.08)}
.pr-ub.att{border-color:rgba(96,165,250,.4);background:rgba(96,165,250,.07)}
.pr-ub.ko{border-color:rgba(246,198,74,.45);background:rgba(246,198,74,.08)}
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
.pr-sec.s-dec2{--sc:#c9b0ff}.pr-sec.s-c2{--sc:#5fb4ff}.pr-sec.s-c3{--sc:var(--warn)}.pr-sec.s-c4{--sc:#ff7a8a}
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
.pr-cote{display:flex;flex-direction:column;align-items:center;padding:5px 10px;border-radius:12px;background:var(--accbg);border:1px solid rgba(61,155,255,.35)}
.pr-cote b{font-size:19px;font-weight:800;line-height:1.1;color:var(--acc2)}
.pr-cote small{font-size:9.5px;color:var(--muted);white-space:nowrap}
.pr-mid{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:9px 0 6px}
.pr-mk{display:inline-block;padding:2px 9px;border-radius:999px;font-size:11.5px;font-weight:800;background:var(--panel3);color:var(--fg)}
.pr-mk.mkb{background:rgba(246,198,74,.16);color:var(--gold)}.pr-mk.mkp{background:var(--accbg);color:var(--acc2)}
.pr-mk.mka{background:rgba(47,207,124,.14);color:var(--ok)}.pr-mk.mk2{background:rgba(180,140,255,.16);color:#c9b0ff}
em.mkb{font-style:normal;color:var(--gold)}em.mkp{font-style:normal;color:var(--acc2)}em.mka{font-style:normal;color:var(--ok)}em.mk2{font-style:normal;color:#c9b0ff}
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
.pr-cbs{display:grid;gap:0}
.pr-cb{overflow:hidden}
.pr-cb.t50{background:linear-gradient(160deg,rgba(246,198,74,.10),transparent 55%),var(--panel)}
.pr-cb.t100{background:linear-gradient(160deg,rgba(255,90,110,.10),transparent 55%),var(--panel)}
.pr-cb.res-g{border-color:rgba(47,207,124,.5)}.pr-cb.res-p{border-color:rgba(255,90,110,.35)}
.pr-cbh{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.pr-cbm{display:grid;grid-template-columns:auto minmax(0,1fr);align-items:end;gap:14px;margin:8px 0 6px}
.pr-cbc b{display:block;font-size:36px;font-weight:800;line-height:1;letter-spacing:-.02em}
.pr-cb.t50 .pr-cbc b{color:var(--gold)}.pr-cb.t100 .pr-cbc b{color:#ff8b99}
.pr-cbc small,.pr-cbp small{display:block;margin-top:3px;font-size:11px;color:var(--muted)}
.pr-cbp b{font-size:15px;font-weight:800}
.pr-cbg{padding:8px 10px;border-radius:10px;background:var(--panel2);font-size:13px;color:var(--fg2)}
.pr-cbg b{color:var(--fg)}
.pr-legs{list-style:none;counter-reset:lg;margin:10px 0 0;padding:0}
.pr-legs li{counter-increment:lg;display:grid;grid-template-columns:18px 30px minmax(0,1fr) auto auto;align-items:center;gap:8px;padding:8px 0;border-top:1px solid var(--line)}
.pr-legs li::before{content:counter(lg);font-size:12px;font-weight:800;color:var(--dim);text-align:center}
.pr-legs .pr-lg{width:30px;height:30px}.pr-legs .pr-lg img{width:24px;height:24px}
.pr-lw{display:flex;flex-direction:column;min-width:0}
.pr-lw b{font-size:14px;font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pr-lw small{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pr-lc{font-size:14px;font-weight:800;color:var(--fg)}
.pr-ri{font-style:normal;font-size:13px;font-weight:800}.pr-ri.g{color:var(--ok)}.pr-ri.p{color:var(--bad)}.pr-ri.r{color:var(--muted)}
.pr-e{font-size:13px;line-height:1.5;color:var(--muted)}
.pr-tbk{margin-top:12px}
.pr-tbt{margin-bottom:4px}
.pr-tbr{display:grid;grid-template-columns:minmax(0,1fr) auto 64px;align-items:center;gap:8px;padding:6px 0;border-top:1px solid var(--line);font-size:13px}
.pr-tba{color:var(--fg2)}
.pr-tbv b{font-size:14px}.pr-tbv.up b{color:var(--ok)}.pr-tbv.dn b{color:var(--bad)}
.pr-tbr small{text-align:right;font-size:11px;color:var(--muted)}
.pr-tbr .pr-tbm{font-size:11.5px;white-space:nowrap}
.pr-tbr .pr-tbn{white-space:nowrap}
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
.pr-tkw{padding:12px 12px 14px}
.pr-tkt{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px;margin-bottom:12px}
.pr-tkt button{--tc:var(--gold);display:flex;flex-direction:column;align-items:center;gap:1px;min-width:0;padding:8px 2px;border:1px solid var(--line);border-radius:12px;background:var(--panel2);transition:background .2s,border-color .2s}
.pr-tkt button.t30,.pr-tkf.t30,.acc-prc span.t30{--tc:#a3e635}
.pr-tkt button.t100,.pr-tkf.t100,.acc-prc span.t100{--tc:#ff8b99}
.pr-tkt button.t250,.pr-tkf.t250,.acc-prc span.t250{--tc:#b48cff}
.pr-tkt button.t500,.pr-tkf.t500,.acc-prc span.t500{--tc:#2dd4bf}
.pr-rrb{display:inline-block;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:700;white-space:nowrap}.pr-rrb.up{background:rgba(47,207,124,.14);color:var(--ok)}.pr-rrb.dn{background:rgba(255,90,110,.13);color:var(--bad)}
/* tickets prudents (~5 a ~25) */
.pr-tkt button.t5,.pr-tkf.t5,.acc-prc span.t5{--tc:#4ade80}
.pr-tkt button.t10,.pr-tkf.t10,.acc-prc span.t10{--tc:#38bdf8}
.pr-tkt button.t15,.pr-tkf.t15,.acc-prc span.t15{--tc:#818cf8}
.pr-tkt button.t20,.pr-tkf.t20,.acc-prc span.t20{--tc:#fb923c}
.pr-tkt button.t25,.pr-tkf.t25,.acc-prc span.t25{--tc:#f472b6}
.pr-tkf.t5{background:linear-gradient(160deg,rgba(74,222,128,.12),transparent 55%),var(--panel2)}
.pr-tkf.t10{background:linear-gradient(160deg,rgba(56,189,248,.12),transparent 55%),var(--panel2)}
.pr-tkf.t15{background:linear-gradient(160deg,rgba(129,140,248,.13),transparent 55%),var(--panel2)}
.pr-tkf.t20{background:linear-gradient(160deg,rgba(251,146,60,.12),transparent 55%),var(--panel2)}
.pr-tkf.t25{background:linear-gradient(160deg,rgba(244,114,182,.12),transparent 55%),var(--panel2)}
.pr-pdt small{font-size:9.5px}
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
.pr-rrl.rt i,.pr-rrl.rt>b{color:#ff8b99}
.pr-rr>.small:last-child{margin-top:10px}
.pr-tkt b{font-size:16px;font-weight:800;line-height:1.15;color:var(--tc)}
.pr-tkt small{font-size:10px;color:var(--muted);white-space:nowrap}
.pr-tkt button.on{border-color:var(--tc);background:var(--panel3);background:color-mix(in srgb,var(--tc) 16%,var(--panel2));box-shadow:inset 0 0 0 1px var(--tc)}
.pr-tkt button.on small{color:var(--fg2)}
.pr-tkc{perspective:1200px;cursor:pointer;user-select:none;-webkit-user-select:none;-webkit-tap-highlight-color:transparent;outline:none}
.pr-tkc:focus-visible .pr-tkf{box-shadow:0 0 0 2px var(--acc)}
.pr-tki{display:grid;transform-style:preserve-3d;transition:transform .55s cubic-bezier(.2,.7,.2,1)}
.pr-tkf{--tc:var(--gold);grid-area:1/1;-webkit-backface-visibility:hidden;backface-visibility:hidden;min-width:0;padding:14px;border-radius:14px;border:1px solid var(--line2);background:linear-gradient(160deg,rgba(246,198,74,.12),transparent 55%),var(--panel2);overflow:hidden}
.pr-tkf.b{transform:rotateY(180deg)}
.pr-tkf.off{height:0;padding:0;border-width:0}
.pr-tkf.t30{background:linear-gradient(160deg,rgba(163,230,53,.11),transparent 55%),var(--panel2)}
.pr-tkf.t100{background:linear-gradient(160deg,rgba(255,90,110,.12),transparent 55%),var(--panel2)}
.pr-tkf.t250{background:linear-gradient(160deg,rgba(180,140,255,.14),transparent 55%),var(--panel2)}
.pr-tkf.t500{background:linear-gradient(160deg,rgba(45,212,191,.13),transparent 55%),var(--panel2)}
.pr-tkf .pr-cbh>span:first-child{color:var(--tc)}
.pr-tkf .pr-cbc b{color:var(--tc)}
.pr-tkf .pr-cbg{background:var(--panel)}
.pr-tkf.res-g{border-color:rgba(47,207,124,.55)}.pr-tkf.res-p{border-color:rgba(255,90,110,.4)}
.pr-tkh{margin-top:12px;text-align:center;font-size:12.5px;font-weight:700;color:var(--acc2)}
.pr-tkf .bc-dots{margin-top:8px}
.pr-tkf .bc-dots i.on{background:var(--tc)}
.acc-prc span.tk b{color:var(--tc)}
.acc-prc span.t50{--tc:var(--gold)}
.pr-tkf .pr-lw small{white-space:normal;line-height:1.35}
.pr-rg{border-color:rgba(255,179,57,.35);background:rgba(255,179,57,.05)}
.pr-rg>b{font-size:14px}
.acc-pr{cursor:pointer}
.acc-prp{display:grid;grid-template-columns:34px minmax(0,1fr) auto;align-items:center;gap:10px}
.acc-prc{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.acc-prc span{padding:5px 10px;border-radius:999px;background:var(--panel2);border:1px solid var(--line);font-size:12px;color:var(--fg2)}
.acc-prc b{color:var(--fg)}
.acc-prc small{color:var(--muted)}
.acc-prc span.gc{border-color:rgba(255,179,57,.45);background:rgba(255,179,57,.08)}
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
.pr-cbs{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;align-items:start}
.pr-sum{max-width:640px}.pr-sum.q4{max-width:760px}
.pr-tkw{max-width:760px}.pr-rr{max-width:760px}
.ptab tr[data-pid]:hover td,.prow:hover,.acc-p:hover{background:var(--panel2)}
.card:hover{border-color:var(--line2)}
}
@media (min-width:1500px){
.wrap{max-width:1320px}
#content.v-matchs,#kc.v-matchs,#content.v-live,#kc.v-live,#avc{grid-template-columns:repeat(3,minmax(0,1fr))}
}
'''
