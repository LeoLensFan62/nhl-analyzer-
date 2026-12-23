# -*- coding: utf-8 -*-
# ================== LE DESIGN DU SITE ==================
# Un seul theme sombre et sobre, pense d'abord pour le telephone.
# Polices du telephone (aucune police a telecharger), tres peu d'animations.
CSS = r'''
:root{
--bg:#0a0e14;--bg2:#0d131b;--panel:#111822;--panel2:#19222f;--panel3:#202b39;
--line:#202a38;--line2:#2d3a4b;
--fg:#e8edf4;--fg2:#c4cdd9;--muted:#a3afbf;--dim:#8795a8;
--acc:#3d9bff;--acc2:#7fbaff;--accbg:rgba(61,155,255,.14);--acctx:#04121f;
--home:#3d9bff;--away:#ff7a8a;
--live:#ff3d5e;--ok:#5be39d;--warn:#ffb339;--gold:#f6c64a;--bad:#ff8a8a;
--ice:var(--acc);--red:#ff5a6e;--neon:var(--acc);--neon2:var(--live);--glow:var(--accbg);
--r:16px;--r2:11px;--top:56px;--bn:62px;
--f:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
color-scheme:dark}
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
body.lig .nhlonly{display:none!important}
body:not(.lig) #khlv{display:none}
.wrap{max-width:560px;margin:0 auto;padding:0 16px 24px}
/* types de match NHL : pre-saison, series, match special */
.gtrow{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:0 0 8px}
.gtag{display:inline-block;font:700 13px/1 Oswald,sans-serif;letter-spacing:.06em;text-transform:uppercase;padding:4px 7px;border-radius:6px;border:1px solid currentColor;white-space:nowrap;vertical-align:middle}
.gtag.gt1{color:#a7b4c6;background:rgba(167,180,198,.10)}
.gtag.gt3{color:#ffcf4a;background:rgba(255,207,74,.12)}
.gtag.gtx{color:#d59bff;background:rgba(213,155,255,.12)}
.gts{font-size:13px;color:var(--muted);font-weight:600}
.gtnote{font-size:13px;line-height:1.4;color:var(--muted);background:var(--panel2);border-radius:8px;padding:6px 9px;margin:6px 0 4px}
.search{position:relative}
#pq,#kpq,.search input{width:100%;height:40px;padding:0 46px 0 16px;border:1px solid var(--line2);border-radius:999px;background:var(--panel);color:var(--fg);font-size:15px;outline:0}
.search input::placeholder,.authf input::placeholder{color:var(--dim)}
.search input:focus,.authf input:focus{border-color:var(--acc);background:var(--panel2)}
/* ---------- marque + ligues + etat ---------- */
.ch:active,.dchip:active,.pbtn:active,.tbtn:active,.back:active{transform:scale(.97)}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;vertical-align:middle;margin-right:4px;background:var(--dim);flex:none}
.dot.ok{background:var(--ok)}
/* ---------- questions rapides + legende ---------- */
.daychips::-webkit-scrollbar,.sx-chips::-webkit-scrollbar{display:none}
.ch{flex:none;height:34px;padding:0 14px;border:1px solid var(--line2);border-radius:999px;background:var(--panel);color:var(--fg2);font-size:13px;font-weight:600;white-space:nowrap}
.ch.on{border-color:var(--acc);color:var(--acc2);background:var(--accbg)}
#rep:empty{display:none}
#rep{margin-bottom:12px;padding:10px 14px;background:var(--panel);border:1px solid var(--line);border-radius:var(--r);font-size:13px;color:var(--fg2);overflow-x:auto}
#rep table{width:100%;border-collapse:collapse}
#rep th,#rep td{padding:7px 4px;border-bottom:1px solid var(--line);text-align:left}
#rep th{font-size:13px;color:var(--muted);text-transform:uppercase}
#rep tr:last-child td{border-bottom:0}
sup.m{font-size:11px;color:var(--acc2);margin-left:1px}
/* ---------- menu lateral ---------- */
/* ---------- recherche ---------- */
.sx-dd{display:none;position:absolute;left:0;right:0;top:calc(100% + 6px);z-index:65;max-height:min(70vh,520px);overflow-y:auto;overscroll-behavior:contain;padding:6px;background:var(--panel);border:1px solid var(--line2);border-radius:14px;box-shadow:0 18px 40px rgba(0,0,0,.5)}
.sx-dd.on{display:block}
.sx-h{display:flex;align-items:center;justify-content:space-between;margin:8px 8px 4px;font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.sx-h span{text-transform:none;letter-spacing:0;font-weight:500}
.sx-clr{border:0;background:transparent;color:var(--acc2);font-size:13px;text-transform:none;letter-spacing:0}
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
.sx-m{font-size:13px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sx-m b{color:var(--fg2)}
.sx-go{color:var(--dim);font-size:18px}
.sx-e{padding:10px;color:var(--muted);font-size:13px;text-align:center}
/* ---------- titres, textes, etats ---------- */
h2{margin:20px 2px 10px;font-size:13px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
#content>h2:first-child,#kc>h2:first-child{margin-top:6px}
.small{margin-top:8px;font-size:13px;line-height:1.5;color:var(--muted)}
.small b{color:var(--fg2)}
.tm{font-size:13px;font-weight:400;color:var(--muted)}
.plcount{margin:4px 2px 10px;font-size:13px;color:var(--muted)}
.status{padding:28px 16px;text-align:center;font-size:14px;color:var(--muted);background:var(--panel);border:1px dashed var(--line2);border-radius:var(--r)}
.status.ld::before{content:"";display:block;width:26px;height:26px;margin:0 auto 12px;border-radius:50%;border:3px solid var(--panel3);border-top-color:var(--acc);animation:spin .8s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.foot{margin:20px 0 6px;text-align:center;font-size:13px;color:var(--dim)}
.back{display:inline-flex;align-items:center;gap:6px;height:38px;margin:2px 0 12px;padding:0 14px;border:1px solid var(--line2);border-radius:999px;background:var(--panel);color:var(--fg2);font-size:13px;font-weight:600}
.moreh{margin-top:12px}
.lnk{border:0;background:transparent;color:var(--acc2);font-size:13px;font-weight:600;padding:6px 4px}
.lnk.danger{color:var(--bad)}
.ok{color:var(--ok)}
.ko{color:var(--bad)}
/* ---------- cartes ---------- */
.card{position:relative;margin-bottom:12px;padding:14px;background:var(--panel);border:1px solid var(--line);border-radius:var(--r)}
.score{display:inline-flex;align-items:center;gap:6px;font-size:20px;font-weight:800;letter-spacing:.02em}
.flap{display:inline-block;min-width:1.1ch;padding:0 6px;border-radius:7px;background:var(--panel3);text-align:center}
.flap.chg{color:var(--live)}
.live{display:inline-block;padding:3px 9px;border-radius:999px;background:var(--live);color:#fff;font-size:13px;font-weight:800;letter-spacing:.04em;white-space:nowrap}
.live.fin,.fin .live{background:var(--panel3);color:var(--fg2)}
.teams{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:start;gap:8px;text-align:center}
.team{min-width:0}
.logo{display:grid;place-items:center;width:58px;height:58px;margin:0 auto 6px;border-radius:50%;background:var(--panel2)}
.logo img{width:44px;height:44px;object-fit:contain}
.logo.big{width:76px;height:76px;margin:0}
.logo.big img{width:58px;height:58px}
.tn{font-size:14px;font-weight:700;line-height:1.25}
.tr{margin-top:2px;font-size:13px;color:var(--muted)}
.vs{align-self:center;margin-top:-18px;font-size:13px;font-weight:800;color:var(--dim)}
.fat{display:inline-block;margin-left:4px;color:var(--warn);font-size:13px;white-space:nowrap}
.pbtn{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;margin-top:12px;padding:11px 13px;border:1px solid var(--line);border-radius:var(--r2);background:var(--panel2);color:var(--fg);font-size:13px;text-align:left}
.pbtn b{font-weight:700;white-space:nowrap}
.pbtn span{min-width:0;font-size:13px;color:var(--muted);text-align:right;line-height:1.3}
.pbt{display:flex;align-items:center;gap:8px;margin:14px 0 6px;font-size:13px;font-weight:800}
.pbt img{width:22px;height:22px;object-fit:contain}
.glogo{width:20px;height:20px;object-fit:contain;vertical-align:middle}
.pl[data-pid]{cursor:pointer;text-decoration:underline dotted var(--dim);text-underline-offset:3px}
.ppb{margin-left:4px;padding:0 5px;border-radius:4px;background:var(--warn);color:#201300;font-size:13px;font-weight:800}
.ot{margin-left:3px;font-size:13px;font-weight:800;color:var(--warn)}
/* ---------- tableaux ---------- */
table.gl10,table.ptab,table.stand{width:100%;border-collapse:collapse;font-size:13px}
.gl10 th,.stand th{padding:7px 5px;border-bottom:1px solid var(--line2);font-size:13px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:var(--muted);text-align:right;white-space:nowrap}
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
.rkm{display:inline-grid;place-items:center;min-width:24px;height:24px;border-radius:7px;background:var(--panel3);font-size:13px;font-weight:800}
.stand tr:nth-child(-n+4) .rkm{background:var(--accbg);color:var(--acc2)}
.kcut td{border-bottom:2px dashed var(--acc)!important}
.stand{background:var(--panel);border-radius:var(--r);overflow:hidden}
.card.tbl,.tbl{overflow-x:auto}
/* ---------- jours (a venir) ---------- */
.daychips{display:flex;gap:8px;overflow-x:auto;margin:0 -14px 12px;padding:0 14px;scrollbar-width:none}
.dchip{flex:none;display:flex;flex-direction:column;align-items:center;min-width:96px;padding:8px 14px;border:1px solid var(--line2);border-radius:12px;background:var(--panel);color:var(--fg);font-size:14px;font-weight:800}
.dchip span{font-size:13px;font-weight:500;color:var(--muted)}
.dchip.on{background:var(--acc);border-color:var(--acc);color:var(--acctx)}
.dchip.on span{color:var(--acctx);opacity:.8}
/* ---------- equipes ---------- */
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.tbtn{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;min-height:104px;padding:10px 6px;border:1px solid var(--line);border-radius:14px;background:var(--panel);color:var(--fg);text-align:center}
.tbtn img{width:40px;height:40px;object-fit:contain}
.tbtn>span:first-child:not(.n){font-size:18px;font-weight:800;color:var(--acc2)}
.tbtn .n{font-size:13px;font-weight:700;line-height:1.2}
.tbtn .r{font-size:13px;color:var(--muted)}
.teamhead{display:flex;align-items:center;gap:14px}
.thn{font-size:19px;font-weight:800;line-height:1.2}
.thr{margin-top:2px;font-size:13px;font-weight:700;color:var(--acc2)}
.thf{margin-top:3px;font-size:13px;color:var(--muted)}
.tprof{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-bottom:12px}
.tp-c{display:flex;flex-direction:column;padding:12px;background:var(--panel);border:1px solid var(--line);border-radius:14px}
.tp-l{font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.tp-c b{font-size:24px;font-weight:800;line-height:1.2}
.tp-c b sup{font-size:13px}
.tp-s{font-size:13px;color:var(--muted)}
.tp-next{margin-bottom:12px;padding:12px 14px;background:var(--panel);border:1px solid var(--line);border-radius:14px;font-size:13px;color:var(--fg2)}
.tp-next .tp-l{display:block;margin-bottom:2px}
.tp-next b{color:var(--fg)}
.fi-t{margin-bottom:8px;font-size:15px;font-weight:800}
.cmp-a{padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
.cmp-a:last-child{border-bottom:0}
.cmp-a .tm{margin-left:6px}
.cmp-s{margin-left:6px;padding:1px 7px;border-radius:999px;background:rgba(255,90,110,.15);color:var(--bad);font-size:13px;font-weight:700}
/* ---------- compositions ---------- */
.cmp:empty{display:none}
.cmp{margin-top:8px}
.cmp-top{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px}
.cmp-st,.cmp-st2{padding:2px 9px;border-radius:999px;font-size:13px;font-weight:800;background:var(--panel3);color:var(--fg2)}
.cmp-st.ok,.cmp-st2.ok{background:rgba(47,207,124,.16);color:var(--ok)}
.cmp-st.mi{background:rgba(255,179,57,.16);color:var(--warn)}
.cmp-eq{margin-top:10px;padding-top:10px;border-top:1px solid var(--line)}
.cmp-h{display:flex;align-items:center;gap:8px;margin-bottom:6px;font-size:14px}
.cmp-h img{width:22px;height:22px;object-fit:contain}
.cmp-h .cmp-st2{margin-left:auto}
.cmp-g{margin-top:6px}
.cmp-gt{font-size:13px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;color:var(--dim)}
.cmp-gt i{font-style:normal;color:var(--muted)}
.cmp-j{display:flex;flex-wrap:wrap;gap:5px;margin-top:4px}
.cmp-p{display:inline-flex;align-items:center;gap:4px;padding:4px 9px;border-radius:999px;background:var(--panel3);font-size:13px}
.cmp-p[data-pid]{cursor:pointer}
.cmp-p i{font-style:normal;color:var(--dim);font-size:13px}
.cmp-p em{font-style:normal;font-size:13px;font-weight:800;color:var(--warn)}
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
.pmeta{flex:none;display:flex;align-items:center;gap:5px;font-size:13px;color:var(--muted)}
.kflag,.pmeta img{width:18px;height:13px;object-fit:cover;border-radius:2px}
.plrow{padding-left:2px;padding-right:2px}
.tiles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-bottom:12px}
.tile{padding:12px 8px;text-align:center;background:var(--panel);border:1px solid var(--line);border-radius:14px}
.tv{font-size:22px;font-weight:800;line-height:1.1}
.tl{margin-top:2px;font-size:13px;color:var(--muted)}
.sumline{margin:0 2px 8px;font-size:13px;color:var(--fg2)}
.chs .fi-t{margin-bottom:2px}
.chs-m{margin-bottom:10px;font-size:13px;color:var(--muted)}
.chs-g{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}
.chs-t{display:block;padding:10px 4px;border-radius:12px;background:var(--panel2);text-align:center;white-space:nowrap}
.chs-t b{font-size:24px;font-weight:800;line-height:1}
.chs-t i{font-style:normal;font-size:13px;font-weight:800;color:var(--muted)}
.chs-t span{display:block;margin-top:4px;font-size:13px;color:var(--muted);white-space:normal}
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
.vc-top{display:flex;justify-content:space-between;font-size:13px;font-weight:800;letter-spacing:.06em;color:var(--muted)}
.vc-no{color:var(--acc2)}
.vc-photo{position:relative;width:150px;height:150px;margin:10px auto 12px;border-radius:50%;overflow:hidden;background:var(--panel3);border:3px solid var(--acc)}
.vc-photo img{width:100%;height:100%;object-fit:cover}
.vc-shine{display:none}
.vc-ribbon{text-align:center;font-size:22px;font-weight:800;line-height:1.2}
.vc-team{display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:6px;margin-top:6px;font-size:13px;color:var(--fg2)}
.vc-team img{width:22px;height:22px;object-fit:contain}
.vc-team em{font-style:normal;padding:1px 8px;border-radius:999px;background:var(--panel3);color:var(--muted);font-size:13px}
.vc-line{margin-top:8px;text-align:center;font-size:13px;color:var(--muted)}
.vc-hint{margin-top:12px;text-align:center;font-size:13px;font-weight:600;color:var(--acc2)}
.vc-btitle{display:flex;justify-content:space-between;align-items:baseline;gap:8px;padding-bottom:8px;border-bottom:1px solid var(--line2)}
.vc-btitle span{font-size:17px;font-weight:800}
.vc-btitle em{font-style:normal;font-size:13px;color:var(--muted)}
.vc-binfo{display:grid;grid-template-columns:1fr 1fr;gap:6px 12px;margin-top:10px}
.vc-binfo div{display:flex;flex-direction:column}
.vc-binfo span{font-size:13px;color:var(--dim);text-transform:uppercase;letter-spacing:.04em}
.vc-binfo b{font-size:13px}
.vc-bstat{margin-top:12px}
.vc-bst{font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.vc-bgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:6px}
.vc-bgrid div{padding:7px 4px;text-align:center;border-radius:10px;background:var(--panel2)}
.vc-bgrid b{display:block;font-size:17px;font-weight:800}
.vc-bgrid span{font-size:13px;color:var(--muted)}
.vc-fact{margin-top:10px;padding:8px 10px;border-radius:10px;background:var(--accbg);font-size:13px;color:var(--fg2)}
/* ---------- fiabilite ---------- */
.fi-l{margin:14px 0 6px;font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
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
.fj-ch span{font-size:13px;color:var(--muted)}
.fj-bars>div{display:grid;grid-template-columns:56px minmax(0,1fr) 46px;align-items:center;gap:8px;margin:3px 0;font-size:13px}
.fj-bars i{font-style:normal;color:var(--muted)}
.fj-bars b{text-align:right}
.fj-b{display:block;height:7px;border-radius:999px;background:var(--dim)}
.fj-b.r{background:var(--acc)}
.fj-b.a{background:var(--line2)}
.fj-cf{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 8px;margin-top:6px;font-size:13px}
.fj-vd{font-weight:700}
.fj-vd.up,.fj-vd.ok{color:var(--ok)}
.fj-vd.dn{color:var(--bad)}
.fj-vd.pe{color:var(--muted);font-weight:500}
.fj-l{display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
.fj-v{flex:none;min-width:44px;padding:3px 0;border-radius:8px;text-align:center;font-weight:800;background:var(--panel3)}
.fj-v.lo{color:var(--gold)}
.fj-v.hi{color:var(--acc2)}
.fj-n{flex:1;min-width:0;display:flex;flex-direction:column}
.fj-n small{font-size:13px;color:var(--muted)}
.fj-r{flex:none;font-size:13px;font-weight:700;color:var(--ok)}
.fj-r.ko{color:var(--bad)}
.fj-more,.fj-how{margin-top:8px}
.fj-more summary,.fj-how summary{padding:8px 0;color:var(--acc2);font-size:13px;font-weight:600;cursor:pointer}
.fj-how p{margin:8px 0}
.fj-f{padding:8px 0;border-bottom:1px solid var(--line)}
.fj-fl{font-size:13px;font-weight:600}
.fj-fl em{font-style:normal;margin-left:4px;padding:0 6px;border-radius:999px;background:rgba(47,207,124,.15);color:var(--ok);font-size:13px}
.fj-fb{position:relative;height:7px;margin:6px 0 4px;border-radius:999px;background:var(--panel3);overflow:hidden}
.fj-fb span{display:block;height:100%;border-radius:999px;background:var(--acc)}
.fj-fb i{position:absolute;top:-2px;bottom:-2px;left:50%;width:2px;background:var(--fg2)}
.fj-f.dn .fj-fb span{background:var(--bad)}
.fj-fv{display:flex;align-items:baseline;gap:8px;font-size:13px}
.fj-fv small{color:var(--muted)}
/* risques : % realiste, niveau de risque, raisons */
.rq-nv{display:inline-block;padding:1px 8px;border-radius:999px;font-style:normal;font-size:13px;font-weight:800;line-height:1.5;white-space:nowrap}
.rq-nv.nv0{background:rgba(47,207,124,.15);color:var(--ok)}
.rq-nv.nv1{background:rgba(255,179,57,.15);color:var(--warn)}
.rq-nv.nv2{background:rgba(255,90,110,.16);color:var(--bad)}
.rq{margin-top:8px;padding:12px;border:1px solid var(--line);border-radius:var(--r2);background:var(--bg2)}
.rq-top{display:flex;align-items:center;gap:12px}
.rq-big{flex:0 0 auto;display:flex;flex-direction:column;align-items:center;justify-content:center;width:72px;height:72px;border-radius:50%;border:3px solid var(--line2);background:var(--panel)}
.rq-big b{font-size:21px;font-weight:800;line-height:1}
.rq-big span{margin-top:2px;font-size:13px;color:var(--muted)}
.rq-big.nv0{border-color:var(--ok)}
.rq-big.nv0 b{color:var(--ok)}
.rq-big.nv1{border-color:var(--warn)}
.rq-big.nv1 b{color:var(--warn)}
.rq-big.nv2{border-color:var(--bad)}
.rq-big.nv2 b{color:var(--bad)}
.rq-sum{min-width:0;font-size:13px;line-height:1.55;color:var(--fg2)}
.rq-sum .rq-nv{margin-right:4px}
.rq-f{display:grid;grid-template-columns:14px minmax(0,1fr) auto;gap:8px;align-items:start;padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
.rq-ar{font-size:13px;line-height:19px}
.rq-f.up .rq-ar,.rq-f.up .rq-fv{color:var(--ok)}
.rq-f.dn .rq-ar,.rq-f.dn .rq-fv{color:var(--bad)}
.rq-f.nt .rq-ar,.rq-f.nt .rq-fv{color:var(--muted)}
.rq-fl{min-width:0;font-weight:600}
.rq-fl small,.rq-fv small{display:block;margin-top:2px;font-size:13px;font-weight:400;color:var(--muted)}
.rq-fv{text-align:right;font-weight:800;white-space:nowrap}
.rq-ctx{width:100%;border-collapse:collapse;table-layout:fixed;font-size:13px}
.rq-ctx th{padding:4px 6px;text-align:center;font-weight:800}
.rq-ctx th:first-child,.rq-ctx td:first-child{width:78px}
.rq-ctx td{padding:7px 4px;border-top:1px solid var(--line);text-align:center;vertical-align:top;overflow-wrap:anywhere}
.rq-ctx td:first-child{text-align:left;color:var(--muted)}
.rq-ctx small{display:block;font-size:13px;color:var(--muted)}
.rq-ctx .dn{color:var(--bad)}
.rq-why{display:flex;flex-wrap:wrap;gap:2px 10px;font-size:13px}
.rq-why .up{color:var(--ok)}
.rq-why .dn{color:var(--bad)}
.rqj{margin-top:10px;padding:10px 12px;border:1px solid var(--line);border-radius:12px;background:var(--panel)}
.rqj-h{display:flex;align-items:baseline;gap:8px;min-width:0}
.rqj-h b{font-size:15px}
.rqj-h span{font-size:13px;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rqj-v{margin-top:6px;font-size:14px;font-weight:800;line-height:1.3;color:var(--fg2)}
.rqj-e{margin-top:2px;font-size:13px;line-height:1.35;color:var(--muted)}
.rqj-e b{color:var(--fg2)}
.rqj-v.up{color:var(--ok)}
.rqj-v.dn{color:var(--bad)}
.rqj-m{display:flex;flex-wrap:wrap;gap:2px 12px;margin-top:6px;font-size:13px;color:var(--muted)}
.rqj-m b{font-weight:700;color:var(--fg2)}
.rqj-m .up b{color:var(--ok)}
.rqj-m .dn b{color:var(--bad)}
.rqj-w{margin-top:4px;font-size:13px;line-height:1.35;color:var(--fg2)}
.rqj-w.up b{color:var(--ok)}
.rqj-w.dn b{color:var(--bad)}
.rqj-w i{font-style:normal;color:var(--dim)}
.rqj-l{margin-top:10px}
.rqj-l>i{display:block;font-style:normal;font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim);margin-bottom:2px}
.rqj-p{display:flex;justify-content:space-between;align-items:baseline;gap:8px;padding:4px 0;border-top:1px solid var(--line)}
.rqj-p .pl{cursor:pointer;font-weight:600;font-size:13px;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rqj-pc{white-space:nowrap}
.rqj-pc small{margin-right:8px;font-size:13px;color:var(--dim)}
.rqj-pc b{font-size:15px;font-weight:800}
.rqj-pc b.up{color:var(--ok)}
.rqj-pc b.dn{color:var(--bad)}
.rqj-n{margin-top:8px}
.rq-cnt{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 8px}
.rq-row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 10px;align-items:center;width:100%;margin-top:8px;padding:10px 12px;border:1px solid var(--line);border-radius:var(--r2);background:var(--panel2);color:var(--fg);font-size:13px;text-align:left}
.rq-row.on{border-color:var(--acc)}
.rq-row:active{transform:scale(.99)}
.rq-mt{min-width:0;display:flex;align-items:baseline;gap:8px}
.rq-mt small{font-size:13px;color:var(--muted)}
.rq-pp{grid-column:1/-1;font-size:13px;color:var(--fg2)}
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
.accn span{display:block;font-size:13px;font-weight:500;color:var(--muted)}
.acca{display:flex;flex-wrap:wrap;justify-content:flex-end}
.pzok,.pzmsg{margin-bottom:10px;padding:10px 12px;border-radius:12px;font-size:13px;font-weight:600}
.pzok{background:rgba(47,207,124,.14);color:var(--ok)}
.pzmsg{background:rgba(255,90,110,.14);color:var(--bad)}
.coupon .pbt{margin-top:0}
.cprow{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
.cpr{display:flex;align-items:center;gap:6px}
.cote{padding:2px 8px;border-radius:999px;background:var(--accbg);color:var(--acc2);font-size:13px;font-weight:800}
.stb{padding:2px 8px;border-radius:999px;font-size:13px;font-weight:800}
.stb.ok{background:rgba(47,207,124,.16);color:var(--ok)}
.stb.ko{background:rgba(255,90,110,.16);color:var(--bad)}
.stb.rb{background:var(--panel3);color:var(--fg2)}
.pzh{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:4px 8px}
.pzh b{font-size:15px}
.pzh span{font-size:13px;color:var(--muted)}
.pzl{margin:10px 0 6px;font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.wins{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.wbtn{display:flex;flex-direction:column;align-items:center;gap:4px;padding:10px 8px;border:1px solid var(--line2);border-radius:12px;background:var(--panel2);text-align:center}
.wbtn.on{border-color:var(--acc);background:var(--accbg)}
.wt{display:flex;align-items:center;gap:6px;font-size:13px;font-weight:700}
.wt img{width:22px;height:22px;object-fit:contain}
.wp{font-size:13px;color:var(--muted);line-height:1.35}
.addb{width:32px;height:32px;border:1px solid var(--line2);border-radius:50%;background:var(--panel2);font-size:16px;font-weight:800;padding:0}
.addb.on{background:var(--acc);border-color:var(--acc);color:var(--acctx)}
.urow .infos,.infos{display:grid;grid-template-columns:1fr 1fr;gap:8px;border-top:1px solid var(--line)}
.infos .k{font-size:13px;color:var(--dim);text-transform:uppercase;letter-spacing:.04em}
.infos .v{font-size:13px}
.acts{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
/* ---------- KHL / Liiga : diagnostic ---------- */
.kstep{padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
.kstep:last-child{border-bottom:0}
.kstep span{color:var(--muted)}
#khltxt{width:100%;min-height:120px;margin-top:10px;padding:10px;border:1px solid var(--line2);border-radius:12px;background:var(--panel2);color:var(--fg2);font:13px/1.4 ui-monospace,Menlo,monospace}
/* ---------- fluidite ---------- */
body.calme *,body.calme *::before,body.calme *::after{animation:none!important;transition:none!important}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition-duration:.01ms!important}}
@media (max-width:440px){.card{padding:12px}}
@media (max-width:389px){.wrap{padding:0 10px 20px}.daychips{margin-left:-10px;margin-right:-10px;padding-left:10px;padding-right:10px}.card{padding:10px}.chs-t b{font-size:20px}.tbtn{min-height:96px}}
/* ---------- % final NHL : detail du calcul (fiche joueur) et bilan (fiabilite) ---------- */
.fx{margin-top:12px;padding-top:10px;border-top:1px solid var(--line)}
.fx-h{margin-bottom:6px;font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.fx-b{display:flex;align-items:baseline;justify-content:space-between;gap:10px;padding:6px 0;font-size:13px;color:var(--muted)}
.fx-b b{flex:none;color:var(--fg);white-space:nowrap}
.fx-b.fin{margin-top:4px;padding-top:8px;border-top:1px solid var(--line2)}
.fx-b.fin b{font-size:15px;color:var(--acc2)}
.fx-r{display:flex;align-items:baseline;justify-content:space-between;gap:10px;padding:6px 0;border-bottom:1px dashed var(--line);font-size:13px;color:var(--fg2)}
.fx-r span{min-width:0}
.fx-r b{flex:none;white-space:nowrap;font-weight:700}
.fx-r.up b{color:var(--ok)}
.fx-r.dn b{color:var(--bad)}
.fx-ab{margin-top:10px;padding:8px 10px;border-radius:10px;background:rgba(255,90,110,.12);color:var(--bad);font-size:13px;font-weight:700}
.fx-cmp{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:10px 0 6px}
.fx-cmp div{padding:10px 6px;border-radius:12px;background:var(--panel2);text-align:center}
.fx-cmp span{display:block;margin-bottom:2px;font-size:13px;color:var(--muted)}
.fx-cmp b{font-size:20px;font-weight:800}
.fx-cmp .on{background:var(--accbg)}
.fx-cmp .on b{color:var(--acc2)}
.abs{padding:1px 6px;border-radius:999px;background:rgba(255,90,110,.14);color:var(--bad);font-size:13px;font-weight:800}
/* ---------- EN CLAIR (debutants), confiance, guide ---------- */
.cfd{display:inline-flex;align-items:flex-end;gap:2px;height:12px;vertical-align:middle}
.cfd i{display:block;width:4px;border-radius:1px;background:var(--line2)}
.cfd i:nth-child(1){height:5px}
.cfd i:nth-child(2){height:8px}
.cfd i:nth-child(3){height:12px}
.cfd.cf2 i{background:var(--ok)}
.cfd.cf1 i:nth-child(-n+2){background:var(--warn)}
.cfd.cf0 i:nth-child(1){background:var(--bad)}
.cfd.sm{flex:none;height:10px;gap:1px;margin-left:1px}
.cfd.sm i{width:3px}
.cfd.sm i:nth-child(1){height:4px}
.cfd.sm i:nth-child(2){height:7px}
.cfd.sm i:nth-child(3){height:10px}
.clr{margin-top:12px;padding:12px;border-radius:14px;background:var(--panel2)}
.clr-h{margin-bottom:4px;font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--acc2)}
.clr-r{display:grid;grid-template-columns:64px 42px minmax(0,1fr) auto;align-items:center;gap:6px;padding:7px 0;border-bottom:1px solid var(--line);font-size:13px}
.clr-t{color:var(--fg2);font-weight:600;white-space:nowrap}
.clr-p{font-weight:800;color:var(--fg);text-align:right;white-space:nowrap}
.clr-s{min-width:0;color:var(--muted);font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.niv{padding:2px 8px;border-radius:999px;font-size:13px;font-weight:800;white-space:nowrap}
.niv.n0{background:rgba(47,207,124,.18);color:var(--ok)}
.niv.n1{background:rgba(47,207,124,.09);color:#8fe3b5}
.niv.n2{background:rgba(255,179,57,.14);color:var(--warn)}
.niv.n3,.niv.n4{background:rgba(141,154,172,.14);color:var(--muted)}
.clr-ex{margin-top:9px;font-size:13px;line-height:1.45;color:var(--fg2)}
.clr-ex b{color:var(--fg)}
.clr-cf{display:flex;align-items:center;gap:9px;margin-top:10px;padding:8px 10px;border-radius:10px;background:var(--panel);font-size:13px;line-height:1.4;color:var(--fg2)}
.clr-cf .cfd{flex:none}
.clr-cf b{color:var(--fg)}
.clr-w{margin-top:10px}
.clr-wh{margin-bottom:2px;font-size:13px;font-weight:800;color:var(--fg)}
.clr-wi{display:flex;gap:8px;margin-top:4px;padding:4px 0 4px 8px;border-left:3px solid var(--line2);font-size:13px;line-height:1.4;color:var(--fg2)}
.clr-wi.up{border-left-color:var(--ok)}
.clr-wi.dn{border-left-color:var(--bad)}
.clr-wi .ic{flex:none;width:20px;text-align:center}
.clr-cj{margin-top:10px;padding-top:9px;border-top:1px solid var(--line);font-size:13px;color:var(--fg2)}
.clr-cj b{color:var(--fg)}
.clr-cj small{display:block;margin-top:3px;font-size:13px;line-height:1.4;color:var(--muted)}
.clr-g{display:block;width:100%;height:38px;margin-top:10px;border:1px solid var(--line2);border-radius:10px;background:var(--panel);color:var(--acc2);font-size:13px;font-weight:700}
.fxd{margin-top:6px}
.fxd summary{padding:9px 0 3px;font-size:13px;font-weight:700;color:var(--acc2);list-style:none;cursor:pointer}
.fxd summary::-webkit-details-marker{display:none}
.fxd summary::before{content:'\25B8  '}
.fxd[open] summary::before{content:'\25BE  '}
.fxd .fx{margin-top:6px}
/* ---------- NHL : le nouveau calcul (fiche, risques, preuve) ---------- */
.clr-pj{margin-top:10px;padding:8px 10px;border-radius:10px;background:rgba(255,179,57,.11);font-size:13px;line-height:1.45;color:var(--fg2)}
.clr-pj b{color:var(--fg)}
.clr-pj.no{background:rgba(255,90,110,.12)}
.clr-pj.ok{background:rgba(47,207,124,.11)}
.nfx{width:100%;margin:2px 0 8px;border-collapse:collapse;font-size:13px}
.nfx th{padding:4px 0 4px 8px;font-size:13px;font-weight:700;color:var(--muted);text-align:right}
.nfx td{padding:7px 0 7px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap;color:var(--fg2)}
.nfx td:first-child{padding-left:0;text-align:left;white-space:normal}
.nfx td small{display:block;font-size:13px;color:var(--muted)}
.nfx td.up{font-weight:700;color:var(--ok)}
.nfx td.dn{font-weight:700;color:var(--bad)}
.nfx td.eq{color:var(--dim)}
.nfx .fin td{border-top:1px solid var(--line2);border-bottom:0;font-weight:800;color:var(--fg)}
.rq-f.fin{border-top:1px solid var(--line2);border-bottom:0}
.rq-f.fin .rq-fl,.rq-f.fin .rq-fv{font-weight:800;color:var(--fg)}
.rq-f.fin .rq-ar{color:var(--muted)}
.pv-k{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:10px 0 0}
.pv-k>div{display:flex;flex-direction:column;padding:10px 12px;border-radius:12px;background:var(--panel2)}
.pv-k span{font-size:13px;line-height:1.35;color:var(--muted)}
.pv-k b{margin:auto 0 0;padding-top:6px;font-size:23px;font-weight:800;line-height:1.15;font-variant-numeric:normal}
.pv-k small{margin-top:2px;font-size:13px;color:var(--fg2)}
.pv-s{margin:10px 0 0;padding-left:10px;border-left:3px solid var(--acc);font-size:13px;line-height:1.45;color:var(--fg2)}
.pv-s p{margin:0}
.pv-s p+p{margin-top:6px}
.pv-s b{color:var(--fg)}
.pv-g{max-width:480px;margin:14px auto 0}
.pv-g svg{display:block;width:100%;height:auto;overflow:visible}
.pv-g text{fill:var(--muted);font-family:var(--f);font-size:13px}
.pv-g .pv-ax{fill:var(--fg2);font-size:13px;font-weight:600}
.pv-g .pv-lb{fill:var(--fg2);font-size:13px}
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
.pv-lg{display:flex;flex-wrap:wrap;gap:4px 14px;margin-top:8px;font-size:13px;color:var(--fg2)}
.pv-lg span{display:inline-flex;align-items:center;gap:6px}
.pv-lg i{width:10px;height:10px;border-radius:50%}
.pv-lg i.n{background:var(--acc)}
.pv-lg i.o{background:var(--dim)}
.pv-lg i.id{width:16px;height:0;border-radius:0;border-top:1.5px dashed var(--muted)}
.pv-r{min-height:36px;margin-top:8px;padding:8px 10px;border-radius:10px;background:var(--panel2);font-size:13px;line-height:1.4;color:var(--fg2)}
.pv-r b{color:var(--fg)}
.pv-t{width:100%;border-collapse:collapse;font-size:13px}
.pv-t th{padding:4px 0 4px 8px;font-size:13px;font-weight:700;color:var(--muted);text-align:right}
.pv-t td{padding:7px 0 7px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap;color:var(--fg2)}
.pv-t th:first-child,.pv-t td:first-child{padding-left:0;text-align:left;white-space:normal}
.pv-t td b{color:var(--fg)}
.pv-t .s td{padding-top:12px;font-weight:800;color:var(--fg)}
.pv-e{padding:8px 0;border-bottom:1px solid var(--line)}
.pv-et{display:flex;align-items:baseline;justify-content:space-between;gap:10px;font-size:13px;font-weight:600}
.pv-et small{display:block;margin-top:1px;font-size:13px;font-weight:400;line-height:1.35;color:var(--muted)}
.pv-et b{flex:none;font-size:13px;font-weight:800;white-space:nowrap}
.pv-b{position:relative;height:6px;margin-top:6px;border-radius:999px;background:var(--panel3)}
.pv-b span{position:absolute;top:0;bottom:0}
.pv-b .up{border-radius:0 4px 4px 0;background:var(--ok)}
.pv-b .dn{border-radius:4px 0 0 4px;background:var(--bad)}
.pv-b i{position:absolute;top:-3px;bottom:-3px;left:50%;width:2px;margin-left:-1px;background:var(--fg2)}
@media (min-width:1024px){.pv-2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 32px;align-items:start}}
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
.gd-b p.gd-s{font-size:13px;color:var(--muted)}
.gd-t{width:100%;margin:8px 0;border-collapse:collapse;font-size:13px}
.gd-t th,.gd-t td{padding:6px 3px;border-bottom:1px solid var(--line);text-align:center;color:var(--fg2);white-space:nowrap}
.gd-t td:first-child{text-align:left;font-weight:700;color:var(--fg)}
.gd-t th.n0{color:var(--ok)}
.gd-t th.n1{color:#8fe3b5}
.gd-t th.n2{color:var(--warn)}
.gd-t th.n3{color:var(--muted)}
.gd-l{margin:6px 0;padding:0;list-style:none}
.gd-l li{display:flex;align-items:flex-start;gap:10px;padding:5px 0;font-size:13px;line-height:1.45;color:var(--fg2)}
.gd-l li>span:first-child{flex:none;width:24px;text-align:center;margin-top:1px}
.gd-w{margin-top:14px;padding:12px;border:1px solid rgba(255,179,57,.3);border-radius:12px;background:rgba(255,179,57,.10);font-size:13px;line-height:1.5;color:var(--fg2)}
.gd-w b{display:block;margin-bottom:4px;color:var(--warn)}
@media (min-width:700px){.gd{align-items:center}.gd-p{border-bottom:1px solid var(--line2);border-radius:18px}}
/* ---------- face-a-face : le joueur contre l'adversaire du soir ---------- */
.du{padding:0;overflow:hidden}
.du-top{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px 14px 0}
.du-eb{flex:none;font-size:13px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--acc2)}
.du-when{min-width:0;font-size:13px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.du-vs{display:grid;grid-template-columns:minmax(0,1fr) 46px minmax(0,1fr);align-items:center;margin:10px 14px 0;padding:14px 6px 12px;border:1px solid var(--line);border-radius:14px;background:linear-gradient(112deg,var(--accbg) 0,var(--accbg) 49.5%,rgba(255,122,138,.11) 50.5%,rgba(255,122,138,.11) 100%)}
.du-sd{display:flex;flex-direction:column;align-items:center;gap:6px;min-width:0;text-align:center}
.du-av{display:flex;align-items:center;justify-content:center;width:58px;height:58px;border-radius:50%;background:var(--panel3);box-shadow:0 0 0 2px var(--acc),0 6px 18px rgba(0,0,0,.35);overflow:hidden}
.du-av img{width:100%;height:100%;object-fit:cover}
.du-av.lg{box-shadow:0 0 0 2px var(--away),0 6px 18px rgba(0,0,0,.35)}
.du-av.lg img{width:74%;height:74%;object-fit:contain}
.du-nl{font-style:normal;font-size:13px;font-weight:800;color:var(--fg2)}
.du-sd b{display:-webkit-box;max-width:100%;overflow:hidden;font-size:14px;font-weight:800;line-height:1.2;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow-wrap:anywhere}
.du-sd i{font-style:normal;font-size:13px;color:var(--muted);white-space:nowrap;max-width:100%;overflow:hidden;text-overflow:ellipsis}
.du-x{display:flex;justify-content:center}
.du-x b{display:flex;align-items:center;justify-content:center;width:40px;height:40px;border:1px solid var(--line2);border-radius:50%;background:var(--bg);font-size:13px;font-weight:900;letter-spacing:.05em}
.du-in{padding:12px 14px 14px}
.du-bd{display:flex;align-items:flex-start;gap:8px;margin-bottom:12px;padding:10px 12px;border:1px solid var(--line);border-radius:12px;background:var(--panel2);font-size:13.5px;font-weight:700;line-height:1.35;color:var(--fg2)}
.du-bd>span:first-child{flex:none}
.du-bd.hot{border-color:rgba(246,198,74,.32);background:rgba(246,198,74,.1);color:#ffe08a}
.du-bd.cold{border-color:rgba(61,155,255,.3);background:rgba(61,155,255,.1);color:#a9d2ff}
.du-k{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;margin-bottom:14px}
.du-kt{min-width:0;padding:9px 2px 8px;border-radius:11px;background:var(--panel2);text-align:center}
.du-kt b{display:block;font-size:20px;font-weight:800;line-height:1.1;font-variant-numeric:tabular-nums}
.du-kt span{display:block;margin-top:3px;font-size:13px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.du-kt.hi{background:var(--accbg)}
.du-kt.hi b{color:var(--acc2)}
.du-sec{margin-bottom:14px}
.du-h{margin-bottom:6px;font-size:13px;font-weight:800}
.du-cl{margin:8px 0 2px;font-size:13px;color:var(--muted)}
.du-bar{display:grid;grid-template-columns:86px minmax(0,1fr) 42px;align-items:center;gap:8px;margin-top:5px;font-size:13px}
.du-bl{color:var(--fg2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.du-bt{height:8px;border-radius:6px;background:var(--panel3);overflow:hidden}
.du-bt i{display:block;height:100%;border-radius:6px}
.du-bt i.a{background:var(--acc)}
.du-bt i.b{background:var(--dim)}
.du-bar b{text-align:right;font-variant-numeric:tabular-nums}
.du-vd{margin-top:9px;font-size:13px;line-height:1.4;color:var(--fg2)}
.du-vd b{color:var(--fg)}
.du-vd .up{font-weight:800;color:var(--ok)}
.du-vd .dn{font-weight:800;color:var(--bad)}
.du-rgs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.du-rg{display:flex;flex-direction:column;align-items:center;min-width:0;padding:10px 4px 9px;border-radius:12px;background:var(--panel2);text-align:center}
.du-ring{position:relative;display:flex;align-items:center;justify-content:center;width:56px;height:56px;border-radius:50%;background:conic-gradient(var(--acc) calc(var(--p)*1%),var(--panel3) 0)}
.du-ring::before{content:"";position:absolute;inset:6px;border-radius:50%;background:var(--panel2)}
.du-ring b{position:relative;font-size:15px;font-weight:800;font-variant-numeric:tabular-nums}
.du-ring small{font-size:13px;color:var(--muted)}
.du-rl{margin-top:6px;font-size:13px;font-weight:700;line-height:1.2;color:var(--fg2)}
.du-rq{margin-top:2px;font-size:13px;color:var(--muted)}
.du-rec{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-bottom:14px;font-size:13px;color:var(--fg2)}
.du-rs{display:inline-block;padding:2px 7px;border-radius:7px;font-size:13px;font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap}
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
.du-dt b{display:block;font-size:13px;font-weight:800;white-space:nowrap}
.du-dt i{font-style:normal;font-size:13px;color:var(--muted)}
.du-bo{min-width:0}
.du-l1{display:flex;flex-wrap:wrap;align-items:center;gap:6px}
.du-wh{font-size:13px;color:var(--muted)}
.du-tg{padding:1px 6px;border-radius:6px;background:var(--panel3);font-size:13px;font-weight:700;color:var(--fg2)}
.du-tg.po{background:rgba(246,198,74,.14);color:var(--gold)}
.du-l2{display:flex;flex-wrap:wrap;gap:5px;margin-top:6px}
.du-c{padding:2px 8px;border:1px solid var(--line2);border-radius:999px;font-size:13px;color:var(--fg2);white-space:nowrap}
.du-c.g{border-color:transparent;background:rgba(246,198,74,.16);color:var(--gold);font-weight:800}
.du-c.a{border-color:transparent;background:var(--accbg);color:var(--acc2);font-weight:700}
.du-c.k{border-color:transparent;background:var(--panel3);color:var(--fg);font-weight:700}
.du-c.z,.du-c.t{color:var(--muted)}
.du-sn{position:relative;margin:8px 0 0 68px;font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.du-tl:not(.open) .du-hid{display:none}
.du-more{width:100%;justify-content:center;margin:8px 0 0}
.du-lg{margin-top:8px;font-size:13px;line-height:1.4;color:var(--dim)}
.du-nt{padding:10px 11px;border-radius:10px;background:var(--panel2);font-size:13px;line-height:1.45;color:var(--muted)}
.du-nt b{color:var(--fg2)}
.du-pick{display:flex;align-items:center;gap:8px;margin-top:12px;font-size:13px;color:var(--muted)}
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
.pr-pay{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;margin-top:8px;font-size:13px;color:var(--fg2)}
.pr-pay span b{color:var(--fg)}
.pr-pb{padding:3px 8px;border-radius:7px;background:var(--panel2);font-size:13px;font-weight:700;color:var(--fg2)}
.pr-pb.up{color:var(--ok)}
.pr-pb.dn{color:var(--muted)}
.pr-vd{margin:10px 0 4px;padding:12px 14px;border:1px solid var(--line);border-radius:var(--r2);background:var(--panel)}
.pr-vd b{display:block;font-size:15px;color:var(--fg)}
.pr-vd.up b{color:var(--ok)}
.pr-vd span{display:block;margin-top:3px;font-size:13px;line-height:1.45;color:var(--fg2)}
.pr-lg{display:flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:50%;background:var(--panel2);overflow:hidden}
.pr-lg img{width:28px;height:28px;object-fit:contain}
.pr-lg i{font-style:normal;font-size:13px;font-weight:800;color:var(--muted)}
.pr-mk{display:inline-block;padding:2px 9px;border-radius:999px;font-size:13px;font-weight:800;background:var(--panel3);color:var(--fg)}
.pr-mk.mkb{background:rgba(246,198,74,.16);color:var(--gold)}
.pr-mk.mkp{background:var(--accbg);color:var(--acc2)}
.pr-mk.mka{background:rgba(47,207,124,.14);color:var(--ok)}
.pr-mk.mk2{background:rgba(180,140,255,.16);color:#c9b0ff}
em.mkb{font-style:normal;color:var(--gold)}
em.mkp{font-style:normal;color:var(--acc2)}
em.mka{font-style:normal;color:var(--ok)}
em.mk2{font-style:normal;color:#c9b0ff}
.pr-r{display:inline-block;padding:2px 8px;border-radius:999px;font-size:13px;font-weight:800}
.pr-r.g{background:rgba(47,207,124,.16);color:var(--ok)}
.pr-r.p{background:rgba(255,90,110,.15);color:var(--bad)}
.pr-r.v{background:var(--panel3);color:var(--muted)}
.pr-e{font-size:13px;line-height:1.5;color:var(--muted)}
.pr-tbk{margin-top:12px}
.pr-tbt{margin-bottom:4px}
.pr-tbr{display:grid;grid-template-columns:minmax(0,1fr) auto 64px;align-items:center;gap:8px;padding:6px 0;border-top:1px solid var(--line);font-size:13px}
.pr-tba{color:var(--fg2)}
.pr-tbv b{font-size:14px}
.pr-tbv.up b{color:var(--ok)}
.pr-tbv.dn b{color:var(--bad)}
.pr-tbr small{text-align:right;font-size:13px;color:var(--muted)}
.pr-tbr .pr-tbm{font-size:13px;white-space:nowrap}
.pr-tbr .pr-tbn{white-space:nowrap}
.pr-bg{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.pr-bg>div{display:flex;flex-direction:column;align-items:center;gap:2px;padding:10px 4px;border-radius:var(--r2);background:var(--panel2);text-align:center}
.pr-bg b{font-size:18px;font-weight:800}
.pr-bg small{font-size:13px;line-height:1.25;color:var(--muted)}
.pr-bg .up b,.pr-bsr .up{color:var(--ok)}
.pr-bg .dn b,.pr-bsr .dn{color:var(--bad)}
.pr-bs{margin-top:10px}
.pr-bsr{display:grid;grid-template-columns:minmax(0,1fr) auto auto;align-items:center;gap:10px;padding:7px 0;border-top:1px solid var(--line);font-size:13px}
.pr-bsr span{color:var(--fg2)}
.pr-bsr em{font-style:normal;font-weight:800;min-width:64px;text-align:right}
.pr-der{margin-top:8px}
.pr-dr{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;padding:7px 0;border-top:1px solid var(--line);font-size:13px}
.pr-dr span{min-width:42px;color:var(--muted);font-weight:700}
.pr-dr b{flex:1;font-weight:600;color:var(--fg2)}
.pr-dc{font-style:normal;padding:1px 7px;border-radius:999px;font-size:13px;font-weight:800;background:var(--panel3);color:var(--muted)}
.pr-dc.g{background:rgba(47,207,124,.16);color:var(--ok)}
.pr-dc.p{background:rgba(255,90,110,.15);color:var(--bad)}
/* tickets du site : puces de cote + carte qui se retourne */
.pr-rrb{display:inline-block;padding:2px 8px;border-radius:999px;font-size:13px;font-weight:700;white-space:nowrap}
.pr-rrb.up{background:rgba(47,207,124,.14);color:var(--ok)}
.pr-rrb.dn{background:rgba(255,90,110,.13);color:var(--bad)}
/* ce que disent les vrais resultats */
.pr-rr{padding:14px}
.pr-rrk{margin-top:12px}
.pr-rrk .pr-tbt{margin-bottom:4px}
.pr-rrl{display:grid;grid-template-columns:20px minmax(0,1fr) auto;column-gap:8px;row-gap:1px;align-items:baseline;padding:7px 0;border-top:1px solid var(--line)}
.pr-rrl i{grid-row:1/3;font-style:normal;font-size:13px;line-height:1.4;text-align:center}
.pr-rrl span{font-size:13px;color:var(--fg2);line-height:1.35;min-width:0}
.pr-rrl span .pl{color:var(--fg);font-weight:700}
.pr-rrl>b{font-size:14px;font-weight:800;text-align:right;white-space:nowrap}
.pr-rrl small{grid-column:2/4;font-size:13px;color:var(--muted)}
.pr-rrl.up i,.pr-rrl.up>b{color:var(--ok)}
.pr-rrl.dn i,.pr-rrl.dn>b{color:var(--bad)}
.pr-rrl.sp i,.pr-rrl.sp>b{color:var(--gold)}
.pr-rrl.rt i,.pr-rrl.rt>b{color:#ff8b99}
.pr-rr>.small:last-child{margin-top:10px}
/* ---------- PC et tablette en largeur ---------- */
@media (min-width:1024px){.grid{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}.tiles{grid-template-columns:repeat(6,minmax(0,1fr))}.pr-rr{max-width:760px}.ptab tr[data-pid]:hover td,.prow:hover{background:var(--panel2)}.card:hover{border-color:var(--line2)}}
'''
