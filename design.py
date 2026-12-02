# -*- coding: utf-8 -*-
# ================== LE DESIGN DU SITE ==================
# Tout le style est ici. Pour changer une couleur ou une taille, c'est ce seul fichier.
CSS = r'''
:root{--bg:#e8f1f9;--panel:#ffffff;--panel2:#f2f8fd;--fg:#0b2238;--muted:#5d7694;--line:#d4e4f1;--ice:#0a6cb4;--red:#d2232f}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font-family:-apple-system,Roboto,Arial,sans-serif;-webkit-text-size-adjust:100%}
body::before{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;background:repeating-linear-gradient(115deg,rgba(255,255,255,.5) 0 2px,transparent 2px 10px),radial-gradient(760px 440px at 50% -70px,#ffffff,transparent 72%)}
.wrap{max-width:660px;margin:0 auto;padding:14px;position:relative;z-index:1}
header{position:relative;background:linear-gradient(180deg,#fcfeff,#e9f3fb);border:1px solid var(--line);border-radius:18px;padding:16px;overflow:hidden;box-shadow:0 8px 22px rgba(11,34,56,.09);display:flex;align-items:center;justify-content:space-between;gap:10px}
header::before{content:"";position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:134px;height:134px;border:3px solid rgba(10,108,180,.14);border-radius:50%}
header::after{content:"";position:absolute;top:0;bottom:0;left:50%;width:3px;margin-left:-1.5px;background:rgba(210,35,47,.25)}
.bl{position:absolute;top:0;bottom:0;width:3px;background:rgba(10,108,180,.2)}.bl.a{left:24%}.bl.b{right:24%}
h1{font-family:'Oswald',sans-serif;font-weight:700;font-size:26px;margin:0;text-transform:uppercase;letter-spacing:.5px;position:relative;z-index:2;line-height:1.05}
h1 .p{color:var(--ice)}
h1 small{display:block;font-size:12px;letter-spacing:1.5px;color:var(--ice);font-weight:600;margin-top:3px;text-transform:none}
.refresh{position:relative;z-index:2;background:var(--ice);color:#fff;border:0;border-radius:10px;padding:10px 13px;font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;box-shadow:0 3px 10px rgba(10,108,180,.3)}
.sub{color:var(--muted);font-size:12px;margin:12px 0;font-family:'Oswald',sans-serif;letter-spacing:.5px;text-align:center}
.search{display:flex;gap:8px;margin-bottom:10px}
.search input{flex:1;min-width:0;padding:13px;border-radius:12px;border:1px solid var(--line);background:#fff;color:var(--fg);font-size:15px;box-shadow:0 2px 8px rgba(11,34,56,.05)}
.search input::placeholder{color:#9bb0c6}
.search .ask{padding:13px 17px;border:0;border-radius:12px;background:var(--fg);color:#fff;font-weight:700}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px}
.ch{background:#fff;color:var(--ice);border:1px solid var(--line);border-radius:18px;padding:7px 13px;font-size:12px;font-weight:600}
#rep{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--ice);border-radius:12px;padding:13px;margin-bottom:14px;font-size:14px;line-height:1.55;box-shadow:0 3px 12px rgba(11,34,56,.06)}#rep:empty{display:none}
#rep table{width:100%;border-collapse:collapse}#rep td,#rep th{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left;font-size:13px}#rep th{color:var(--muted);font-size:11px;text-transform:uppercase;font-family:'Oswald',sans-serif}#rep hr{border:0;border-top:1px solid var(--line);margin:9px 0}
.tabs{display:flex;gap:6px;margin-bottom:14px;background:#fff;border:1px solid var(--line);border-radius:14px;padding:5px;box-shadow:0 3px 12px rgba(11,34,56,.06)}
.tabs button{flex:1;min-width:0;padding:10px 1px;border:0;background:transparent;color:var(--muted);border-radius:9px;font-size:11px;font-family:'Oswald',sans-serif;text-transform:uppercase;letter-spacing:.5px;font-weight:500}
.tabs button.on{background:var(--ice);color:#fff;font-weight:700;box-shadow:0 3px 10px rgba(10,108,180,.28)}
h2{font-family:'Oswald',sans-serif;font-size:13px;margin:20px 0 10px;letter-spacing:1.5px;text-transform:uppercase;color:var(--ice);display:flex;align-items:center;gap:8px}
h2::after{content:"";flex:1;height:2px;background:linear-gradient(90deg,rgba(10,108,180,.3),transparent)}
.card{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:14px;margin-bottom:12px;position:relative;overflow:hidden;box-shadow:0 4px 14px rgba(11,34,56,.07)}
.card::before{content:"";position:absolute;top:0;left:0;bottom:0;width:4px;background:linear-gradient(180deg,var(--ice),rgba(10,108,180,.25))}
.flash{animation:flash 2.6s ease-out}
@keyframes flash{0%{box-shadow:0 0 0 3px var(--red),0 0 30px rgba(210,35,47,.45)}100%{box-shadow:0 4px 14px rgba(11,34,56,.07)}}
.teams{display:flex;align-items:center;justify-content:space-between}.team{flex:1;text-align:center;min-width:0}
.logo{width:54px;height:54px;margin:0 auto 6px;background:linear-gradient(180deg,#fff,#eaf3fb);border:1px solid var(--line);border-radius:50%;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 8px rgba(11,34,56,.08)}.logo img{width:38px;height:38px}
.tn{font-size:13px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.tr{font-size:12px;color:var(--muted)}.vs{color:var(--muted);padding:0 6px;font-family:'Oswald',sans-serif;font-size:13px}
.time{text-align:center;color:var(--ice);font-size:12px;margin:10px 0 6px;font-family:'Oswald',sans-serif;letter-spacing:.5px;font-weight:600}
.xg{display:flex;justify-content:space-between;align-items:center;margin:4px 0 8px;font-family:'Oswald',sans-serif;background:var(--panel2);border-radius:10px;padding:6px 12px}
.xg .n{font-size:27px;font-weight:700;color:var(--fg)}.xg .l{font-size:10px;color:var(--muted);letter-spacing:1.5px;text-align:center}
.bar{display:flex;height:13px;border-radius:7px;overflow:hidden;background:#dfeaf4}.bar .e{background:linear-gradient(90deg,#e4545e,var(--red))}.bar .d{background:linear-gradient(90deg,var(--ice),#0d86da)}
.probs{display:flex;justify-content:space-between;font-size:14px;margin-top:6px;font-weight:700;font-family:'Oswald',sans-serif}
.goalies{text-align:center;font-size:11px;color:var(--muted);margin-top:9px;padding-top:8px;border-top:1px dashed var(--line)}
.prow{display:flex;align-items:center;gap:10px;padding:8px 2px;border-bottom:1px solid var(--line)}.prow .rk{width:20px;color:var(--ice);font-size:13px;text-align:center;font-family:'Oswald',sans-serif;font-weight:700}
.prow img{width:34px;height:34px;border-radius:50%;background:var(--panel2);border:1px solid var(--line);object-fit:cover}.prow .nm{flex:1;min-width:0;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.prow .tm{color:var(--muted);font-size:12px}.prow .vl{font-weight:700;font-size:17px;min-width:26px;text-align:right;font-family:'Oswald',sans-serif;color:var(--ice)}
table.stand{width:100%;border-collapse:collapse;font-size:13px;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 4px 14px rgba(11,34,56,.07)}table.stand th,table.stand td{padding:7px 5px;border-bottom:1px solid var(--line);text-align:center}table.stand th{color:var(--muted);font-size:11px;text-transform:uppercase;font-family:'Oswald',sans-serif;background:var(--panel2)}table.stand td.t{text-align:left}table.stand .mini{width:18px;height:18px;vertical-align:middle;margin-right:6px}table.stand tr:nth-child(even) td{background:#fafcfe}
.score{font-family:'Oswald',sans-serif;font-weight:700;font-size:23px;color:var(--fg)}
.live{display:inline-block;background:var(--red);color:#fff;font-size:10px;font-weight:700;padding:4px 8px;border-radius:6px;letter-spacing:1px;font-family:'Oswald',sans-serif;animation:pulse 1.3s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.4}}
.g5{display:flex;gap:4px;margin-top:6px}.g5 .r{width:23px;height:23px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;color:#fff;font-family:'Oswald',sans-serif}.g5 .W{background:#17875a}.g5 .L{background:var(--red)}
.gl{display:flex;align-items:center;gap:7px;padding:5px 0;font-size:13px;border-bottom:1px solid #eef5fa}.gl img{width:21px;height:21px;background:#fff;border:1px solid var(--line);border-radius:50%;padding:1px;flex:0 0 auto}.gl .tm{font-family:'Oswald',sans-serif;color:var(--muted);font-size:11px;white-space:nowrap}.gl .sc{font-weight:700;color:var(--fg)}.gl .as{color:var(--muted);font-size:11px;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.status{color:var(--muted);text-align:center;padding:20px;font-size:13px;background:#fff;border:1px dashed var(--line);border-radius:14px}
.foot{color:var(--muted);font-size:11px;text-align:center;margin:18px 0 6px;line-height:1.5}
@keyframes fadein{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
#content.anim{animation:fadein .35s ease}
.bar span{transition:width .7s ease}
.card,.ch,.tabs button,.refresh,.search .ask,.legbtn{transition:transform .08s ease}
.card:active,.ch:active,.tabs button:active,.refresh:active,.search .ask:active,.legbtn:active{transform:scale(.985)}
.butbanner{position:absolute;top:0;left:0;right:0;background:var(--red);color:#fff;font-family:'Oswald',sans-serif;font-weight:700;text-align:center;padding:5px 0;letter-spacing:2px;font-size:13px;z-index:3;animation:butb 2.6s ease forwards}
@keyframes butb{0%{transform:translateY(-110%)}10%{transform:translateY(0)}80%{transform:translateY(0)}100%{transform:translateY(-110%)}}
.legbtn{width:100%;background:#fff;border:1px solid var(--line);border-left:4px solid var(--red);border-radius:12px;padding:12px 13px;font-size:13px;font-weight:700;color:var(--fg);text-align:left;margin-bottom:12px;box-shadow:0 3px 12px rgba(11,34,56,.06);display:flex;justify-content:space-between;align-items:center}
.legbtn .ar{color:var(--ice);font-size:17px;font-family:'Oswald',sans-serif}
.leg{background:#fff;border:1px solid var(--line);border-radius:12px;padding:4px 14px 13px;margin:-4px 0 14px;box-shadow:0 3px 12px rgba(11,34,56,.06);font-size:13px;animation:fadein .3s ease}
.leg.hide{display:none}
.leg dl{margin:0}.leg dt{font-family:'Oswald',sans-serif;letter-spacing:1px;text-transform:uppercase;font-size:11px;margin-top:13px;color:var(--ice)}.leg dd{margin:5px 0 0;color:var(--muted);font-size:12.5px;line-height:1.55}
.leg .k{display:inline-block;background:var(--panel2);border:1px solid var(--line);border-radius:5px;padding:1px 6px;font-family:'Oswald',sans-serif;font-weight:700;color:var(--fg);font-size:12px}
.leg b{color:var(--fg)}
sup.m{color:var(--red);font-weight:700;font-size:10px;margin-left:1px}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;vertical-align:middle;margin-right:5px}
.dot.ok{background:#17875a;animation:pulse 1.6s infinite}
.dot.warn{background:#e8961e;animation:pulse .9s infinite}
.dot.bad{background:var(--red);animation:pulse .7s infinite}
.prow[data-pid]:not([data-pid=""]),.plrow{cursor:pointer}
.pmeta{font-size:12px;color:var(--muted);white-space:nowrap;text-align:right}
.plcount{font-size:12px;color:var(--muted);margin:-4px 0 10px}
.phead{display:flex;align-items:center;gap:14px}
.phead .ph{width:88px;height:88px;border-radius:50%;background:linear-gradient(180deg,#fff,#eaf3fb);border:1px solid var(--line);object-fit:cover;flex:0 0 auto}
.phead .pn{font-family:'Oswald',sans-serif;font-size:23px;font-weight:700;line-height:1.1}
.phead .ps{font-size:13px;color:var(--ice);font-weight:700;margin-top:3px;font-family:'Oswald',sans-serif;letter-spacing:.5px}
.phead .pt{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--muted);margin-top:4px}
.phead .pt img{width:22px;height:22px}
.infos{display:grid;grid-template-columns:1fr 1fr;gap:11px 14px;margin-top:14px;padding-top:12px;border-top:1px dashed var(--line)}
.infos .k{font-size:11px;color:var(--muted)}
.infos .v{font-size:14px;font-weight:600;color:var(--fg);margin-top:1px}
.tiles{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}
.tile{background:#fff;border:1px solid var(--line);border-radius:12px;padding:9px 2px;text-align:center;box-shadow:0 3px 10px rgba(11,34,56,.05);min-width:0}
.tile .tv{font-family:'Oswald',sans-serif;font-size:21px;font-weight:600;color:var(--fg);line-height:1.1}
.tile .tl{font-size:10px;color:var(--muted);margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
table.gl10{width:100%;border-collapse:collapse;font-size:12px;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 4px 14px rgba(11,34,56,.07)}
table.gl10 th,table.gl10 td{padding:7px 3px;border-bottom:1px solid var(--line);text-align:center;white-space:nowrap}
table.gl10 th{color:var(--muted);font-size:10px;text-transform:uppercase;font-family:'Oswald',sans-serif;background:var(--panel2);letter-spacing:.5px}
table.gl10 .l{text-align:left;padding-left:9px}
table.gl10 td.w{white-space:normal}
table.gl10 tr.tot td{font-weight:700;background:var(--panel2)}
table.gl10 td.hl{color:var(--fg);font-weight:700}
.small{font-size:11px;color:var(--muted);margin-top:6px;line-height:1.5}
.sumline{font-size:13px;color:var(--fg);margin:-2px 0 10px}
.moreh{width:100%;margin-top:10px}
h1 .sl{color:var(--muted);margin:0 1px;font-weight:500}
body:not(.khl) h1 .lgk,body.khl h1 .lgn{color:#9aaabb}
.lsw{display:flex;gap:6px;margin:12px 0 2px;background:#fff;border:1px solid var(--line);border-radius:14px;padding:5px;box-shadow:0 3px 12px rgba(11,34,56,.06)}
.lsw button{flex:1;border:0;border-radius:10px;padding:9px 4px 8px;font-family:'Oswald',sans-serif;font-size:19px;font-weight:700;letter-spacing:1.5px;color:var(--muted);background:transparent;line-height:1.1}
.lsw button small{display:block;font-family:-apple-system,Roboto,Arial,sans-serif;font-size:10px;font-weight:500;letter-spacing:0;margin-top:2px;opacity:.8}
.lsw button[data-lg="nhl"].on{background:#0a6cb4;color:#fff;box-shadow:0 3px 10px rgba(10,108,180,.3)}
.lsw button[data-lg="khl"].on{background:#b5132e;color:#fff;box-shadow:0 3px 10px rgba(181,19,46,.3)}
body.khl{--bg:#f5eeeb;--panel:#ffffff;--panel2:#fbf4f1;--fg:#1d1418;--muted:#77666b;--line:#ecdcd6;--ice:#b5132e;--red:#1b2f5e}
body.liiga{--bg:#eaf0f7;--panel:#ffffff;--panel2:#f2f7fc;--fg:#10243d;--muted:#5f7a99;--line:#d8e4f0;--ice:#002f6c;--red:#0b7285}
body.khl::before{background:repeating-linear-gradient(115deg,rgba(255,255,255,.55) 0 2px,transparent 2px 10px),radial-gradient(760px 440px at 50% -70px,#fff,transparent 72%)}
body.khl header{background:linear-gradient(180deg,#fffdfc,#f8ebe7)}
body.khl header::before{border-color:rgba(181,19,46,.15)}
body.khl header::after{background:rgba(27,47,94,.3)}
body.khl .bl{background:rgba(181,19,46,.2)}
body.khl .refresh{box-shadow:0 3px 10px rgba(181,19,46,.3)}
body.lig .nhlonly{display:none !important}
body.khl h2::after{background:linear-gradient(90deg,rgba(181,19,46,.3),transparent)}
body.khl .bar .e{background:linear-gradient(90deg,#3d5a96,#1b2f5e)}body.khl .bar .d{background:linear-gradient(90deg,#b5132e,#dc3450)}
body.khl .live,body.khl .butbanner{background:#d81f3c}
body.khl .card::before{background:linear-gradient(180deg,var(--ice),rgba(181,19,46,.22))}
body:not(.lig) #khlv{display:none}
#khlv{margin-top:12px}
.kbtn{width:100%;padding:13px;border:0;border-radius:12px;background:var(--ice);color:#fff;font-weight:700;font-size:15px;margin-top:10px}
.kbtn.alt{background:#fff;color:var(--ice);border:1px solid var(--line)}
.kstep{display:flex;justify-content:space-between;gap:8px;padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
.kstep:last-child{border-bottom:0}.kstep span{color:var(--muted);font-size:11px;white-space:nowrap}
.klogos{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;margin-top:8px}
.klogos div{background:#fff;border:1px solid var(--line);border-radius:10px;aspect-ratio:1;display:flex;align-items:center;justify-content:center;padding:4px}
.klogos img{max-width:100%;max-height:100%}
.kplayer{display:flex;gap:12px;align-items:center}
.kplayer img{width:70px;height:70px;border-radius:50%;object-fit:cover;background:var(--panel2);border:1px solid var(--line)}
#kc.anim{animation:fadein .35s ease}
img.kflag,.prow img.kflag{width:18px;height:18px;border-radius:50%;border:1px solid var(--line);object-fit:cover;vertical-align:middle;background:#fff}
table.stand tr.kcut td{border-bottom:2px solid var(--ice)}
.tbtn img{object-fit:contain}
#khltxt{width:100%;height:160px;margin-top:10px;font-family:monospace;font-size:11px;border:1px solid var(--line);border-radius:10px;padding:8px;display:none}
.pbtn{width:100%;margin-top:11px;background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:10px 12px;font-size:12px;color:var(--ice);text-align:left;display:flex;justify-content:space-between;align-items:center;gap:8px}
.pbtn b{font-weight:700}.pbtn span{font-weight:500;color:var(--muted);font-size:11px;white-space:nowrap}
.pbox{margin-top:4px}
.pbt{display:flex;align-items:center;gap:7px;font-family:'Oswald',sans-serif;font-weight:700;font-size:14px;margin:12px 0 6px;letter-spacing:.3px}
.pbt img{width:22px;height:22px}
table.ptab{box-shadow:none;border:1px solid var(--line)}
table.ptab td{padding:6px 3px}
table.ptab tr[data-pid]{cursor:pointer}
.daychips{display:flex;gap:8px;margin-bottom:12px}
.dchip{flex:1;background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 6px;font-family:'Oswald',sans-serif;font-size:16px;font-weight:700;color:var(--fg);text-transform:uppercase;letter-spacing:.5px;box-shadow:0 3px 10px rgba(11,34,56,.05);display:flex;flex-direction:column;align-items:center;gap:2px}
.dchip span{font-family:-apple-system,Roboto,Arial,sans-serif;font-size:11px;font-weight:500;color:var(--muted);text-transform:none;letter-spacing:0}
.dchip.on{background:var(--ice);border-color:var(--ice);color:#fff;box-shadow:0 3px 10px rgba(10,108,180,.28)}
.dchip.on span{color:#dbeeff}
.hbtns{display:flex;gap:8px;align-items:center;position:relative;z-index:2}
.accb{width:42px;height:42px;border-radius:50%;border:1px solid var(--line);background:#fff;font-size:19px;position:relative;box-shadow:0 3px 10px rgba(11,34,56,.08);padding:0}
.accb.on::after{content:"";position:absolute;right:1px;top:1px;width:11px;height:11px;border-radius:50%;background:#17875a;border:2px solid #fff}
.seg{display:flex;gap:4px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:4px;margin-bottom:12px}
.seg button{flex:1;border:0;background:transparent;border-radius:9px;padding:9px 3px;font-size:12px;font-weight:700;color:var(--muted)}
.seg button.on{background:var(--fg);color:#fff}
.authf input{width:100%;padding:13px;border-radius:12px;border:1px solid var(--line);font-size:16px;margin-bottom:8px;background:#fff;color:var(--fg)}
.authf .ask{width:100%;padding:13px;border:0;border-radius:12px;background:var(--ice);color:#fff;font-weight:700;font-size:15px}
.aerr{color:var(--red);font-size:13px;margin-top:8px}
.pzt{font-family:'Oswald',sans-serif;font-size:21px;font-weight:700;margin-bottom:6px}
.accbar{display:flex;justify-content:space-between;align-items:center;gap:8px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin-bottom:10px;box-shadow:0 3px 10px rgba(11,34,56,.05)}
.accn{font-weight:700;font-size:15px;display:flex;flex-direction:column;min-width:0}.accn span{font-weight:600;font-size:12px;color:var(--ice);margin-top:1px}
.acca{display:flex;gap:2px;flex-wrap:wrap;justify-content:flex-end}
.lnk{border:0;background:transparent;color:var(--muted);font-size:12px;text-decoration:underline;padding:4px}
.lnk.danger{color:var(--red)}
.acts{display:flex;gap:10px;justify-content:flex-end;margin-top:8px}
.pzmsg{background:#fdeced;border:1px solid #f3c2c6;color:#a3141f;border-radius:10px;padding:10px 12px;font-size:13px;margin-bottom:10px;line-height:1.45}
.pzok{background:#e8f6ef;border:1px solid #b9e2cc;color:#0f6b45;border-radius:10px;padding:10px 12px;font-size:13px;margin-bottom:10px;line-height:1.45}
.pzh{display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin-bottom:8px}.pzh b{font-family:'Oswald',sans-serif;font-size:17px;display:flex;align-items:center}.pzh span{font-size:11px;color:var(--muted);text-align:right}
.pzl{font-size:11px;color:var(--muted);margin:0 0 6px}
.wins{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.wbtn{background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 9px;text-align:left;display:flex;flex-direction:column;gap:3px;color:var(--fg);font-family:inherit}
.wbtn.on{border:2px solid var(--ice);background:#eef6fd;padding:9px 8px}
.wbtn:disabled{opacity:.55}
.wt{display:flex;align-items:center;gap:6px;font-weight:700;font-size:13px;line-height:1.2}.wt img{width:20px;height:20px;flex:0 0 auto}
.cote{font-family:'Oswald',sans-serif;font-weight:700;color:var(--ice);font-size:16px}
.wp{font-size:10.5px;color:var(--muted);line-height:1.35}
.addb{width:36px;height:32px;border-radius:8px;border:1px solid var(--ice);background:#fff;color:var(--ice);font-weight:700;font-size:17px;padding:0}
.addb.on{background:var(--ice);color:#fff}
.addb:disabled{opacity:.35}
.stb{display:inline-block;border-radius:6px;padding:2px 7px;font-size:11px;font-weight:700;font-family:'Oswald',sans-serif;letter-spacing:.3px;white-space:nowrap}
.stb.ok{background:#17875a;color:#fff}.stb.ko{background:#f6dcde;color:#a3141f}.stb.rb{background:var(--panel2);color:var(--muted);border:1px solid var(--line)}
.cprow{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:7px 0;border-bottom:1px solid var(--line);font-size:13px}
.cprow:last-of-type{border-bottom:0}.cpr{display:flex;gap:6px;align-items:center;flex:0 0 auto}
.card.coupon::before{background:linear-gradient(180deg,var(--red),rgba(210,35,47,.25))}
.urow .infos{grid-template-columns:1fr 1fr}
#pzm{position:sticky;top:8px;z-index:6}#pzm .pzmsg,#pzm .pzok{box-shadow:0 6px 18px rgba(11,34,56,.18)}
.ot{font-size:10px;background:var(--panel2);border:1px solid var(--line);color:var(--muted);border-radius:4px;padding:1px 5px;vertical-align:middle;letter-spacing:.5px;font-weight:600}
.ppb{font-size:9px;background:var(--ice);color:#fff;border-radius:3px;padding:1px 4px;margin-left:4px;font-family:'Oswald',sans-serif;vertical-align:middle;letter-spacing:.5px}
#td .card,#td2 .card{background:linear-gradient(180deg,#f8fcfe,#edf5fc);box-shadow:none}
#td h2,#td2 h2{margin-top:16px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.tbtn{background:#fff;border:1px solid var(--line);border-radius:14px;padding:11px 5px;display:flex;flex-direction:column;align-items:center;gap:5px;box-shadow:0 3px 12px rgba(11,34,56,.06);transition:transform .08s ease}
.tbtn:active{transform:scale(.95)}
.tbtn img{width:40px;height:40px}
.tbtn .n{font-size:11px;font-weight:700;color:var(--fg);text-align:center;line-height:1.2}
.tbtn .r{font-size:10px;color:var(--muted);font-family:'Oswald',sans-serif;letter-spacing:.5px}
.back{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 14px;font-size:12px;font-weight:700;color:var(--ice);margin-bottom:12px;box-shadow:0 3px 12px rgba(11,34,56,.06)}
.teamhead{display:flex;align-items:center;gap:14px}
.logo.big{width:64px;height:64px;margin:0;flex:0 0 auto}.logo.big img{width:46px;height:46px}
.thn{font-family:'Oswald',sans-serif;font-size:20px;font-weight:700;line-height:1.1}
.thr{font-family:'Oswald',sans-serif;color:var(--ice);font-size:13px;font-weight:700;margin-top:3px;letter-spacing:.5px}
.thf{font-size:11.5px;color:var(--muted);margin-top:2px}

/* ================= D : CARTE DE COLLECTION RETRO ================= */
.pzok{background:#e6efdc;border:1px solid #b9cf9f;color:#2f5a2c;border-radius:6px;padding:10px 12px;font-size:13px;line-height:1.45}
.pzmsg{background:#f6e1dc;border:1px solid #e3b5ab;color:#8a2a1f;border-radius:6px;padding:10px 12px;font-size:13px;line-height:1.45}
.hsnow,.hpuck{display:none}
@keyframes hsnow{to{transform:translateY(130px)}}
@keyframes hpuck{0%,12%{left:-40px}62%,100%{left:calc(100% + 30px)}}
@keyframes lamp{from{background:#c62828}to{background:#ff4a2e}}
.status.ld::before{content:"";display:block;width:30px;height:12px;margin:2px auto 12px;border-radius:50%;background:radial-gradient(ellipse at 50% 30%,#555,#111 70%);box-shadow:0 3px 0 #000;animation:pslide 1.1s ease-in-out infinite}
@keyframes pslide{0%,100%{transform:translateX(-28px) rotate(-8deg)}50%{transform:translateX(28px) rotate(8deg)}}
.vcard{perspective:1400px;margin:0 0 16px;cursor:pointer;-webkit-tap-highlight-color:transparent;outline:none}
.vc-inner{display:grid;transition:transform .8s cubic-bezier(.2,.75,.25,1);transform-style:preserve-3d}
.vcard.flip .vc-inner{transform:rotateY(180deg)}
.vc-face{grid-area:1/1;-webkit-backface-visibility:hidden;backface-visibility:hidden;border-radius:14px;padding:9px;background:#fbf5e6;box-shadow:0 14px 28px rgba(60,40,10,.28),0 3px 0 rgba(60,40,10,.18)}
.vc-back{transform:rotateY(180deg);background:#e6d6b4}
.vc-frame{position:relative;height:100%;border:2px solid var(--ice);border-radius:9px;padding:12px 12px 10px;overflow:hidden;background:linear-gradient(180deg,rgba(0,0,0,.035),transparent 35%)}
.vc-top{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}
.vc-lg{width:48px;height:48px;border-radius:50%;background:var(--ice);color:#f0c96a;border:3px double #f0c96a;display:flex;align-items:center;justify-content:center;font-family:'Oswald',sans-serif;font-weight:700;font-size:14px;letter-spacing:1px;transform:rotate(-12deg);box-shadow:0 2px 0 rgba(60,40,10,.25)}
.vc-no{font-family:'Oswald',sans-serif;font-weight:700;font-size:32px;color:var(--red);line-height:1;text-shadow:2px 2px 0 rgba(240,201,106,.7)}
.vc-photo{position:relative;height:236px;border-radius:8px;overflow:hidden;border:3px solid #fbf5e6;box-shadow:0 0 0 2px var(--ice);background-color:var(--ice);background-image:radial-gradient(rgba(255,255,255,.17) 1.2px,transparent 1.7px),radial-gradient(circle at 50% 28%,rgba(255,255,255,.38),transparent 62%);background-size:7px 7px,100% 100%}
.vc-photo img{position:absolute;inset:0;height:100%;width:100%;object-fit:contain;object-position:bottom;filter:saturate(.9) contrast(1.05)}
.vc-photo.cover img{object-fit:cover;object-position:top}
.vc-shine{position:absolute;inset:0;background:linear-gradient(115deg,transparent 32%,rgba(255,255,255,.5) 45%,rgba(255,232,170,.3) 51%,transparent 62%);transform:translateX(-130%);animation:vcshine 5s ease-in-out infinite;pointer-events:none}
@keyframes vcshine{0%,55%{transform:translateX(-130%)}85%,100%{transform:translateX(130%)}}
.vc-ribbon{position:relative;z-index:1;margin:-17px -4px 10px;padding:9px 30px;background:linear-gradient(180deg,#f6d887,#e3b44a);color:#2b2217;font-family:'Oswald',sans-serif;font-size:22px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;text-align:center;line-height:1.15;clip-path:polygon(0 0,100% 0,95% 50%,100% 100%,0 100%,5% 50%)}
.vc-team{display:flex;align-items:center;justify-content:center;gap:8px;font-weight:700;font-size:14px;color:var(--fg);flex-wrap:wrap}
.vc-team img{width:30px;height:30px;object-fit:contain}
.vc-team em{font-style:normal;font-family:'Oswald',sans-serif;font-size:11px;letter-spacing:1px;text-transform:uppercase;background:var(--red);color:#fbf5e6;border-radius:3px;padding:2px 7px}
.vc-line{text-align:center;font-style:italic;color:var(--muted);font-size:13px;margin-top:6px}
.vc-hint{text-align:center;font-size:10.5px;color:var(--muted);margin-top:9px;font-style:italic;letter-spacing:.3px}
.vc-back .vc-frame{border-color:var(--red);background:repeating-linear-gradient(0deg,rgba(255,255,255,.2) 0 1px,transparent 1px 22px)}
.vc-btitle{display:flex;justify-content:space-between;align-items:baseline;gap:8px;border-bottom:3px double var(--red);padding-bottom:6px;margin-bottom:9px}
.vc-btitle span{font-family:'Oswald',sans-serif;font-size:19px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:var(--ice);line-height:1.15}
.vc-btitle em{font-family:'Oswald',sans-serif;font-style:normal;color:var(--red);font-weight:700;font-size:13px;white-space:nowrap}
.vc-binfo{display:grid;grid-template-columns:1fr 1fr;gap:8px 12px}
.vc-binfo div{display:flex;flex-direction:column;border-bottom:1px dotted rgba(90,60,20,.35);padding-bottom:4px;min-width:0}
.vc-binfo span{font-size:10.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.6px;font-family:'Oswald',sans-serif}
.vc-binfo b{font-size:14px;color:var(--fg)}
.vc-bstat{margin-top:11px;background:var(--ice);color:#fbf5e6;border-radius:6px;padding:8px 6px}
.vc-bst{text-align:center;font-family:'Oswald',sans-serif;font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:#f0c96a;margin-bottom:5px}
.vc-bgrid{display:grid;grid-template-columns:repeat(5,1fr);text-align:center}
.vc-bgrid div{display:flex;flex-direction:column}.vc-bgrid b{font-family:'Oswald',sans-serif;font-size:20px;line-height:1.1}.vc-bgrid span{font-size:10px;opacity:.85}
.vc-fact{margin-top:10px;background:#f4d47e;color:#2b2217;border-radius:6px;padding:8px 10px;font-size:12.5px;font-style:italic;line-height:1.4}
@media (prefers-reduced-motion:reduce){body.thJ .hsnow,body.thJ .hpuck,.vc-shine{display:none!important}.status.ld::before,body.thJ .butbanner{animation:none}.vc-inner{transition:none}}
@keyframes deal{from{opacity:0;transform:translateY(26px) rotate(-1.5deg) scale(.97)}to{opacity:1;transform:none}}
@keyframes livecard{from{box-shadow:inset 0 0 0 6px var(--panel),inset 0 0 0 7px var(--line),0 0 0 rgba(198,40,40,0)}to{box-shadow:inset 0 0 0 6px var(--panel),inset 0 0 0 7px #c62828,0 0 24px rgba(198,40,40,.4)}}
.flap{display:inline-block;min-width:.95em;text-align:center}
@keyframes flapflip{0%{transform:perspective(220px) rotateX(0)}40%{transform:perspective(220px) rotateX(-90deg)}41%{transform:perspective(220px) rotateX(90deg)}100%{transform:perspective(220px) rotateX(0)}}
@keyframes pennant{0%,100%{transform:skewY(0)}50%{transform:skewY(-1.3deg)}}
.rkm{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:50%;font-family:'Oswald',sans-serif;font-weight:700;font-size:12px;background:var(--panel2);border:1px solid var(--line)}
@keyframes medal{0%,100%{filter:brightness(1)}50%{filter:brightness(1.22)}}
@media (prefers-reduced-motion:reduce){body.thJ .deal>.card,body.thJ .grid>.tbtn,body.thJ #td2>.card,body.thJ #ktd>.card,body.thJ #td>.card,body.thJ .card:has(.live),body.thJ .teamhead,body.thJ .rkm,body.thJ .prow .rk,body.thJ .flap.chg,body.thJ .pbox{animation:none!important}}
.pl[data-pid]{cursor:pointer;text-decoration:underline dotted;text-decoration-thickness:1px;text-underline-offset:3px}
.pch{display:inline-block;margin:0 0 0 4px;font-family:'Oswald',sans-serif;font-size:10px;font-weight:700;color:#2b2217;background:#f4d47e;border-radius:3px;padding:0 4px;line-height:15px;vertical-align:1px;font-style:normal}
.pch.pa{background:#e9dfc6;color:#5c4d38}
.gl{flex-wrap:wrap;row-gap:2px}.gl .as{white-space:normal;overflow:visible}
.slogo{width:30px;height:30px;object-fit:contain;vertical-align:middle;margin:0 6px 0 0}
.slogo.r{margin:0 0 0 6px}
.lvp .slogo{width:20px;height:20px;margin:0 4px 0 0;padding:1px;border-width:1px}
.arw{display:inline-block;font-family:'Oswald',sans-serif;font-size:11px;font-weight:700;margin-left:5px;vertical-align:1px}
.arw.up{color:#2f7d32}.arw.dn{color:#b3302e}
.arw.chg{animation:bump .9s ease}
@keyframes bump{0%,100%{transform:scale(1)}30%{transform:scale(1.7)}}
.ppre{font-size:11px;color:var(--muted);text-align:center;margin-top:4px;font-style:italic}
.verd{text-align:center;margin-top:8px}
.stamp{display:inline-block;font-family:'Oswald',sans-serif;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;font-size:13px;padding:3px 11px;border:2px solid currentColor;border-radius:4px;transform:rotate(-4deg);color:var(--muted);box-shadow:inset 0 0 0 1px currentColor}
.stamp.ok{color:#2f7d32}.stamp.ko{color:#b3302e}
.deal .stamp{animation:stampin .55s cubic-bezier(.2,1.6,.4,1) .45s backwards}
@keyframes stampin{from{transform:rotate(-4deg) scale(1.9);opacity:0}to{transform:rotate(-4deg) scale(1);opacity:1}}
.lvp{margin-top:10px;padding-top:8px;border-top:1px dashed var(--line);font-size:14px;display:flex;flex-wrap:wrap;gap:4px 16px;align-items:center;justify-content:center;font-family:'Oswald',sans-serif}
.lvp .lt{font-size:10px;letter-spacing:1px;text-transform:uppercase;color:var(--muted);width:100%;text-align:center}
.lvp .lpre{font-family:inherit;font-size:11px;color:var(--muted);font-style:italic;width:100%;text-align:center}
.lvp b{font-size:16px}
@media (prefers-reduced-motion:reduce){.arw.chg,.deal .stamp{animation:none}}

.bcard{perspective:1200px;margin-top:14px;cursor:pointer;-webkit-tap-highlight-color:transparent;outline:none}
.bc-inner{display:grid;transition:transform .8s cubic-bezier(.2,.75,.25,1);transform-style:preserve-3d}
.bc-face{grid-area:1/1;-webkit-backface-visibility:hidden;backface-visibility:hidden;border-radius:12px;padding:6px;box-shadow:0 8px 18px rgba(60,40,10,.22),0 2px 0 rgba(60,40,10,.15)}
.bc-face.k-dos{background:var(--ice)}
.bc-face.k-but,.bc-face.k-pas{background:#e6d6b4}
.bc-face.bc-b{transform:rotateY(180deg)}
.bc-frame{position:relative;height:100%;border-radius:8px;overflow:hidden}
.k-dos .bc-frame{border:2px solid #f0c96a;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:12px 10px;text-align:center;color:#fbf5e6;background:repeating-linear-gradient(45deg,rgba(255,255,255,.055) 0 9px,transparent 9px 18px),radial-gradient(circle at 50% 42%,rgba(240,201,106,.24),transparent 66%)}
.k-dos .bc-frame::before{content:"";position:absolute;inset:5px;border:1px dashed rgba(240,201,106,.55);border-radius:5px;pointer-events:none}
.bc-logos{display:flex;align-items:center;gap:10px;font-family:'Oswald',sans-serif;font-weight:700;color:#f0c96a;font-size:13px;letter-spacing:2px}
.bc-logos .slogo,.bc-th .slogo{margin:0!important}
.bc-title{font-family:'Oswald',sans-serif;font-size:23px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#f0c96a;text-shadow:2px 2px 0 rgba(0,0,0,.35);line-height:1.15;margin-top:4px}
.bc-sub{font-style:italic;font-size:12.5px;opacity:.92}
.bc-hint{font-size:10.5px;font-style:italic;opacity:.78;margin-top:5px;letter-spacing:.3px}
.bc-badge{position:absolute;top:11px;right:12px;background:#2e7d4f;color:#fff;font-family:'Oswald',sans-serif;font-weight:700;border-radius:10px;padding:1px 8px;transform:rotate(5deg);box-shadow:0 2px 0 rgba(0,0,0,.25)}
.bc-shine{position:absolute;inset:0;background:linear-gradient(115deg,transparent 32%,rgba(255,255,255,.26) 45%,rgba(255,232,170,.2) 51%,transparent 62%);transform:translateX(-130%);animation:vcshine 5s ease-in-out infinite;pointer-events:none}
.k-but .bc-frame,.k-pas .bc-frame{border:2px solid var(--red);padding:9px 10px 8px;background:repeating-linear-gradient(0deg,rgba(255,255,255,.2) 0 1px,transparent 1px 22px)}
.bc-bt{display:flex;justify-content:space-between;align-items:baseline;gap:6px;border-bottom:3px double var(--red);padding-bottom:4px;margin-bottom:6px}
.bc-bt span{font-family:'Oswald',sans-serif;font-size:15px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:var(--ice)}
.bc-bt em{font-family:'Oswald',sans-serif;font-style:normal;color:var(--red);font-weight:700;font-size:11px;white-space:nowrap}
.bc-cols{display:grid;grid-template-columns:1fr 1fr;gap:0 8px}
.bc-col{min-width:0}
.bc-th{display:flex;align-items:center;gap:6px;font-family:'Oswald',sans-serif;font-size:13px;color:var(--fg);margin-bottom:2px}
.bc-th .slogo{width:22px!important;height:22px!important}
.bc-r{display:flex;align-items:center;gap:2px;padding:4px 2px;border-bottom:1px dotted rgba(90,60,20,.35);font-size:12.5px;min-width:0;border-radius:3px}
.bc-n{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bc-r .pch{margin:0}
.bc-r.hit{background:linear-gradient(90deg,rgba(46,125,79,.2),transparent);font-weight:700}
.bc-ok{font-family:'Oswald',sans-serif;font-weight:700;color:#fff;background:#2e7d4f;border-radius:3px;padding:0 4px;font-size:10.5px;line-height:15px;white-space:nowrap}
.bc-foot{margin-top:7px;text-align:center;font-style:italic;font-size:12px;color:var(--muted)}
.bc-foot b{color:var(--fg);font-style:normal}
.k-pas .bc-frame{border-color:var(--ice)}
.k-pas .bc-bt{border-bottom-color:var(--ice)}
.k-pas .bc-bt span{color:var(--red)}
.k-pas .bc-bt em{color:var(--ice)}
.bc-r .pch.pt{background:transparent;border:1px solid rgba(90,60,20,.4);color:var(--muted);font-size:9.5px;line-height:14px;padding:0 3px;letter-spacing:0}
.k-pas .bc-r,.k-pas .bc-n{font-size:11.5px}
.k-pas .bc-bt span{font-size:14px}
.k-pas .bc-ok{padding:0 2px;font-size:9.5px}
.k-pas .bc-r .pch.pt{border:0;background:rgba(90,60,20,.08);padding:0 2px}
.k-pas .bc-r .pch{font-size:9.5px;padding:0 3px}
.bc-dots{display:flex;gap:5px;justify-content:center;margin-top:7px}
.bc-dots i{width:6px;height:6px;border-radius:50%;background:currentColor;opacity:.3}
.bc-dots i.on{opacity:1;transform:scale(1.25)}
.k-dos .bc-dots{color:#f0c96a;margin-top:6px}
.k-but .bc-dots,.k-pas .bc-dots{color:var(--muted)}
.bc-badge{font-size:10px;letter-spacing:.2px;max-width:58%;text-align:center;line-height:1.35}
@media (prefers-reduced-motion:reduce){.bc-inner{transition:none}.bc-shine{display:none}}

.ticker{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--red);border-radius:12px;padding:10px 12px;margin-bottom:12px;font-size:12px;box-shadow:0 4px 14px rgba(11,34,56,.07)}
.tickt{color:var(--red);font-family:'Oswald',sans-serif;font-size:11px;letter-spacing:1px;margin-bottom:4px}

.scl{display:flex;justify-content:space-between;align-items:baseline;gap:8px;flex-wrap:wrap;margin-top:8px;font-size:12px}
.scl .l{color:var(--muted);font-size:11px}
.scl .v{font-family:'Oswald',sans-serif;letter-spacing:.3px}
.scl .v i{font-style:normal;color:var(--muted);font-size:11px}
.scl .sep{margin:0 6px;opacity:.5}
.fat{display:inline-block;margin-left:5px;font-size:10px;white-space:nowrap;opacity:.9}

.fiab{margin-top:16px}
.fi-t{font-family:'Oswald',sans-serif;font-size:13px;letter-spacing:1.5px;text-transform:uppercase;color:var(--ice);margin-bottom:8px}
.fi-g{display:flex;align-items:center;gap:12px}
.fi-b{font-family:'Oswald',sans-serif;font-size:38px;font-weight:700;line-height:1;color:var(--fg)}
.fi-d{font-size:13px;line-height:1.45}
.fi-d .small{margin-top:2px}
.fi-l{font-size:11px;color:var(--muted);margin:12px 0 2px;text-transform:uppercase;letter-spacing:.8px;font-family:'Oswald',sans-serif}
.fi-r{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:6px 0;border-bottom:1px dotted var(--line);font-size:12.5px}
.fi-r:last-of-type{border-bottom:0}
.fi-v{font-family:'Oswald',sans-serif;font-size:16px;font-weight:700;color:var(--red)}
.fi-v.ok{color:#2e7d4f}

.search{position:relative}
#chips{display:none!important}
.sxk{margin:2px 0 12px}
.sxk input{width:100%}
.sx-dd{display:none;position:absolute;left:0;right:0;top:calc(100% + 6px);z-index:60;max-height:min(62vh,460px);overflow-y:auto;-webkit-overflow-scrolling:touch;background:var(--panel);border:1px solid var(--line);border-radius:12px;box-shadow:0 14px 34px rgba(0,0,0,.28);padding:4px 0 8px;text-align:left}
.sx-dd.on{display:block;animation:fadein .15s ease}
.sx-h{display:flex;justify-content:space-between;align-items:center;font-family:'Oswald',sans-serif;font-size:11px;letter-spacing:1.2px;text-transform:uppercase;color:var(--muted);padding:10px 14px 4px}
.sx-h span{letter-spacing:.3px;text-transform:none;font-family:inherit}
.sx-clr{border:0;background:none;color:var(--ice);font-size:11px;text-decoration:underline;padding:0;font-family:inherit;text-transform:none;letter-spacing:0}
.sx-i{display:flex;align-items:center;gap:11px;width:100%;border:0;background:none;padding:8px 14px;text-align:left;color:var(--fg);font:inherit;cursor:pointer}
.sx-i:hover,.sx-i.hi,.sx-c.hi{background:var(--panel2)}
.sx-lg,.sx-ph{flex:0 0 auto;width:36px;height:36px;border-radius:50%;overflow:hidden;display:flex;align-items:center;justify-content:center;background:#fff;border:1px solid var(--line)}
.sx-lg img{width:28px;height:28px;object-fit:contain}
.sx-ph{background:var(--panel2)}
.sx-ph img{width:100%;height:100%;object-fit:cover;object-position:top}
.sx-ph i{font-style:normal;font-family:'Oswald',sans-serif;font-weight:700;color:var(--muted)}
.sx-tx{flex:1;min-width:0;display:flex;flex-direction:column}
.sx-n{font-weight:600;font-size:14.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sx-n b{color:var(--ice)}
.sx-m{font-size:11.5px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sx-m b{color:var(--fg)}
.sx-go{color:var(--muted);font-size:20px;line-height:1}
.sx-chips{display:flex;flex-wrap:wrap;gap:6px;padding:4px 14px 6px}
.sx-c{display:inline-flex;align-items:center;gap:5px;border:1px solid var(--line);background:var(--panel2);border-radius:16px;padding:5px 10px 5px 6px;font-size:12px;font-weight:600;color:var(--fg);font-family:inherit;cursor:pointer}
.sx-c img{width:18px;height:18px;object-fit:contain}
.sx-c.q{padding-left:10px;font-weight:500}
.sx-e{padding:10px 14px;font-size:12.5px;color:var(--muted);line-height:1.5}
.tprof{display:grid;grid-template-columns:repeat(auto-fit,minmax(96px,1fr));gap:8px;margin:-2px 0 12px}
.tp-c{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px 8px;text-align:center;display:flex;flex-direction:column;gap:2px}
.tp-c b{font-family:'Oswald',sans-serif;font-size:21px;line-height:1.15;color:var(--fg)}
.tp-c b i{font-style:normal;opacity:.5;font-weight:400}
.tp-c sup{font-size:11px}
.tp-l{font-family:'Oswald',sans-serif;font-size:10.5px;letter-spacing:1px;text-transform:uppercase;color:var(--muted)}
.tp-s{font-size:10.5px;color:var(--muted);line-height:1.3}
.tp-next{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--ice);border-radius:12px;padding:10px 12px;margin:0 0 12px;font-size:13px;line-height:1.5}
.tp-next .tp-l{display:block;margin-bottom:2px}

/* ============ MAILLOT & VESTIAIRE : le theme du site ============ */
body.thJ{--bg:#15100b;--panel:#1a2535;--panel2:#223047;--fg:#eef4fb;--muted:#9bb0c8;--line:#32455f;--ice:#2f6fd0;--red:#d8323f;
--jersey:#14243d;--jersey2:#1d3457;--stripe:#c8102e;--stripe2:#f2f6fb;--gold:#e8c468;--encre:#0b121c;
font-family:-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
body.thJ.khl{--jersey:#3b1119;--jersey2:#58202b;--stripe:#e8c468;--stripe2:#f5ead0;--ice:#b3203a;--red:#e0a526;--panel:#2a1820;--panel2:#352029;--line:#4e3038}
body.thJ.liiga{--jersey:#0b2a55;--jersey2:#114074;--stripe:#dce9f7;--stripe2:#6fb3ec;--ice:#1b63c4;--red:#4aa3e8;--panel:#14263e;--panel2:#1b3250;--line:#2d4a6e}
body.thJ{background:repeating-linear-gradient(90deg,rgba(0,0,0,.33) 0 3px,transparent 3px 92px),repeating-linear-gradient(0deg,rgba(255,255,255,.028) 0 1px,transparent 1px 8px),linear-gradient(180deg,#2b1d12,#1b120b 55%,#120c07)}
body.thJ::before{background:radial-gradient(900px 430px at 50% -130px,rgba(255,255,255,.11),transparent 72%),repeating-linear-gradient(45deg,rgba(255,255,255,.022) 0 3px,transparent 3px 7px)}
body.thJ .wrap{position:relative;z-index:1}

/* --- maille du tissu, reprise sur les panneaux --- */
body.thJ{--maille:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='14' height='14' viewBox='0 0 14 14'><g fill='none' stroke='%23ffffff' stroke-width='.7' opacity='.055'><path d='M0 7h14M7 0v14'/><circle cx='7' cy='7' r='2.4'/></g></svg>")}
body.thJ{--lacet:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='54' height='30' viewBox='0 0 54 30'><g fill='none' stroke='%23f0e6d2' stroke-width='3.4' stroke-linecap='round' opacity='.85'><path d='M6 4 L48 16'/><path d='M48 4 L6 16'/><path d='M8 24 L46 24'/></g><g fill='%230b121c' opacity='.5'><circle cx='6' cy='4' r='2.6'/><circle cx='48' cy='4' r='2.6'/><circle cx='6' cy='16' r='2.6'/><circle cx='48' cy='16' r='2.6'/></g></svg>")}

/* --- en-tete : le haut d'un maillot, col lace --- */
body.thJ header{background:linear-gradient(180deg,var(--jersey2),var(--jersey) 72%),var(--maille);border:0;border-radius:20px 20px 8px 8px;padding:30px 16px 26px;overflow:hidden;
box-shadow:0 14px 30px rgba(0,0,0,.5),inset 0 2px 0 rgba(255,255,255,.14),inset 0 -1px 0 rgba(0,0,0,.4)}
body.thJ header::before{content:"";position:absolute;top:0;left:50%;transform:translateX(-50%);width:62px;height:34px;background:var(--lacet) no-repeat center/contain;opacity:.9;z-index:3}
body.thJ header::after{content:"";position:absolute;left:0;right:0;bottom:0;height:16px;background:linear-gradient(180deg,var(--stripe) 0 6px,var(--stripe2) 6px 10px,var(--stripe) 10px 16px);box-shadow:0 -1px 0 rgba(0,0,0,.35)}
body.thJ h1{color:#fff;font-size:27px;letter-spacing:2px;text-shadow:0 2px 0 rgba(0,0,0,.45);z-index:2}
body.thJ h1 .p{color:var(--stripe2);opacity:.95}
body.thJ h1 small{display:block;font-family:'Oswald',sans-serif;font-size:11px;letter-spacing:4px;color:rgba(255,255,255,.65);font-weight:400;margin-top:3px}
body.thJ h1 .lgn,body.thJ h1 .lgk,body.thJ h1 .lgl{color:rgba(255,255,255,.4);transition:color .25s}
body.thJ h1 .sl{color:rgba(255,255,255,.25);margin:0 1px}
body.thJ:not(.lig) h1 .lgn,body.thJ.khl h1 .lgk,body.thJ.liiga h1 .lgl{color:#fff;text-shadow:0 0 14px rgba(255,255,255,.45)}
body.thJ .refresh{background:var(--stripe);color:#fff;border-radius:8px;border:1px solid rgba(255,255,255,.3);box-shadow:0 3px 0 rgba(0,0,0,.4);font-family:'Oswald',sans-serif;letter-spacing:1px}
body.thJ.liiga .refresh{color:var(--encre)}
body.thJ .bl{background:rgba(255,255,255,.12)}
body.thJ .hsnow{opacity:.5}
body.thJ #sub{color:rgba(255,255,255,.8)}

/* --- choix de la ligue : trois maillots sur leur cintre --- */
body.thJ .lsw{background:transparent;border:0;box-shadow:none;padding:0;gap:8px;margin:16px 0 10px}
body.thJ .lsw button{position:relative;border-radius:4px 4px 12px 12px;padding:16px 4px 11px;background:linear-gradient(180deg,#2b3647,#1d2634);color:rgba(255,255,255,.45);
border:1px solid rgba(255,255,255,.08);box-shadow:0 5px 12px rgba(0,0,0,.4),inset 0 1px 0 rgba(255,255,255,.07);font-size:17px;letter-spacing:1px;overflow:hidden;transition:transform .2s,box-shadow .2s}
body.thJ .lsw button::before{content:"";position:absolute;top:0;left:0;right:0;height:5px;background:rgba(255,255,255,.1)}
body.thJ .lsw button small{color:rgba(255,255,255,.35);letter-spacing:.3px}
body.thJ .lsw button.on{color:#fff;transform:translateY(-3px);box-shadow:0 10px 20px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.2)}
body.thJ .lsw button.on small{color:rgba(255,255,255,.72)}
body.thJ .lsw button[data-lg="nhl"].on{background:linear-gradient(180deg,#1d3457,#14243d)}
body.thJ .lsw button[data-lg="nhl"].on::before{background:linear-gradient(180deg,#c8102e 0 3px,#f2f6fb 3px 5px)}
body.thJ .lsw button[data-lg="khl"].on{background:linear-gradient(180deg,#58202b,#3b1119)}
body.thJ .lsw button[data-lg="khl"].on::before{background:linear-gradient(180deg,#e8c468 0 3px,#f5ead0 3px 5px)}
body.thJ .lsw button[data-lg="liiga"].on{background:linear-gradient(180deg,#114074,#0b2a55)}
body.thJ .lsw button[data-lg="liiga"].on::before{background:linear-gradient(180deg,#dce9f7 0 3px,#6fb3ec 3px 5px)}

/* --- onglets : les portes du vestiaire --- */
body.thJ .tabs{background:linear-gradient(180deg,#232e3d,#19222e);border:1px solid rgba(255,255,255,.07);border-radius:10px;padding:5px;box-shadow:inset 0 2px 6px rgba(0,0,0,.5)}
body.thJ .tabs button{border-radius:6px;color:rgba(255,255,255,.52);letter-spacing:.6px;background:repeating-linear-gradient(0deg,rgba(255,255,255,.035) 0 1px,transparent 1px 5px)}
body.thJ .tabs button.on{background:linear-gradient(180deg,var(--jersey2),var(--jersey));color:#fff;box-shadow:0 2px 0 var(--stripe),0 4px 10px rgba(0,0,0,.45)}

/* --- les panneaux : du tissu de maillot --- */
body.thJ .card,body.thJ .tbtn,body.thJ .tile,body.thJ .status,body.thJ .leg,body.thJ #rep,body.thJ .back,body.thJ table.stand,body.thJ table.gl10,body.thJ .ch,body.thJ .search input,body.thJ .dchip,body.thJ .legbtn{
background:linear-gradient(180deg,var(--panel2),var(--panel)),var(--maille);border:1px solid var(--line);border-radius:12px;color:var(--fg);
box-shadow:0 6px 16px rgba(0,0,0,.38),inset 0 1px 0 rgba(255,255,255,.06)}
body.thJ .card{padding:15px 14px 14px;overflow:hidden}
body.thJ .card::before{content:"";position:absolute;top:0;left:0;right:0;height:7px;background:linear-gradient(180deg,var(--stripe) 0 3px,var(--stripe2) 3px 5px,var(--stripe) 5px 7px);opacity:.92}
body.thJ .card::after{content:"";position:absolute;right:-18px;bottom:-26px;width:116px;height:116px;background:var(--motifj) no-repeat center/contain;opacity:.07;pointer-events:none}
body.thJ{--motifj:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 120'><g fill='none' stroke='%23ffffff' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'><path d='M22 14 L64 86 Q68 94 78 94 L96 94'/><path d='M98 14 L56 86 Q52 94 42 94 L24 94'/></g><ellipse cx='60' cy='104' rx='15' ry='6' fill='%23ffffff'/></svg>")}
body.thJ .status{border-style:dashed;color:var(--muted)}
body.thJ .back{color:var(--stripe2);font-family:'Oswald',sans-serif;letter-spacing:1px}
body.thJ .tile .tv,body.thJ .tv{color:#fff}
body.thJ .tile .tl,body.thJ .tl{color:var(--muted)}

/* --- titres : l'etiquette cousue du vestiaire --- */
body.thJ h2{color:#fff;font-size:14px;letter-spacing:2.5px;background:linear-gradient(180deg,var(--jersey2),var(--jersey));border:1px solid rgba(255,255,255,.12);border-radius:5px;
padding:8px 12px;box-shadow:0 4px 12px rgba(0,0,0,.4),inset 0 0 0 1px rgba(255,255,255,.05);position:relative}
body.thJ h2::before{content:"";position:absolute;inset:3px;border:1px dashed rgba(255,255,255,.22);border-radius:3px;pointer-events:none}
body.thJ h2::after{display:none}

/* --- tableaux --- */
body.thJ table.stand th,body.thJ table.gl10 th{background:linear-gradient(180deg,var(--jersey2),var(--jersey));color:rgba(255,255,255,.88);font-family:'Oswald',sans-serif;letter-spacing:1px;border-bottom:2px solid var(--stripe)}
body.thJ table.stand td,body.thJ table.gl10 td{border-bottom:1px solid rgba(255,255,255,.07)}
body.thJ table.stand tr:nth-child(even) td,body.thJ table.gl10 tr:nth-child(even) td{background:rgba(255,255,255,.022)}
body.thJ table.stand tr.me td,body.thJ .tot td{background:rgba(255,255,255,.07)}
body.thJ .hl{color:var(--stripe2)}
body.thJ .w{color:#fff}

/* --- score, pendule, badges --- */
body.thJ .score{color:#fff;letter-spacing:1px}
body.thJ .flap{background:var(--encre);color:var(--stripe2);border-radius:4px;padding:1px 7px;margin:0 2px;box-shadow:inset 0 2px 5px rgba(0,0,0,.7);font-variant-numeric:tabular-nums}
body.thJ .live{background:var(--red);color:#fff;border-radius:4px;letter-spacing:1.5px;box-shadow:0 0 14px rgba(216,50,63,.55)}
body.thJ.khl .live,body.thJ.liiga .live{background:#d8323f;color:#fff}
body.thJ .butbanner{background:var(--stripe);color:#fff;letter-spacing:2px}
body.thJ.liiga .butbanner{color:var(--encre)}
body.thJ .bar{background:rgba(0,0,0,.45)}
body.thJ .bar .d{background:linear-gradient(90deg,var(--ice),var(--stripe2))}
body.thJ .bar .e{background:linear-gradient(90deg,var(--red),#ff8a93)}
body.thJ .tm,body.thJ .small,body.thJ .plcount,body.thJ .k{color:var(--muted)}
body.thJ .xg .n{color:#fff}
body.thJ .xg .l{background:var(--stripe);color:#fff}
body.thJ.liiga .xg .l{color:var(--encre)}

/* --- chiffres et liens de joueurs --- */
body.thJ .pch{background:var(--stripe);color:#fff;border-radius:3px}
body.thJ.khl .pch,body.thJ.liiga .pch{color:var(--encre)}
body.thJ .pch.pa{background:rgba(255,255,255,.22);color:#fff}
body.thJ .bc-r .pch.pt{background:rgba(255,255,255,.1);color:var(--muted);border:0}
body.thJ .pl[data-pid]{text-decoration-color:var(--stripe2)}
body.thJ .slogo{background:rgba(255,255,255,.95);border:2px solid var(--stripe);border-radius:50%;padding:2px;box-sizing:border-box;width:32px;height:32px}
body.thJ .arw.up{color:#67d49a}body.thJ .arw.dn{color:#ff8a93}
body.thJ .stamp{border-radius:3px;letter-spacing:2px}
body.thJ .stamp.ok{color:#67d49a}body.thJ .stamp.ko{color:#ff8a93}
body.thJ .ppre,body.thJ .lpre{color:var(--muted)}
body.thJ .gl{border-bottom:1px solid rgba(255,255,255,.07)}

/* --- la carte joueur : un maillot a son nom --- */
body.thJ .vc-face{background:linear-gradient(180deg,var(--jersey2),var(--jersey) 70%),var(--maille);border-radius:16px 16px 12px 12px;box-shadow:0 16px 34px rgba(0,0,0,.55),inset 0 2px 0 rgba(255,255,255,.14)}
body.thJ .vc-back{background:linear-gradient(180deg,var(--panel2),var(--panel)),var(--maille)}
body.thJ .vc-frame{border:0;padding:26px 14px 14px;background:none}
body.thJ .vc-face::before{content:"";position:absolute;top:6px;left:50%;transform:translateX(-50%);width:54px;height:30px;background:var(--lacet) no-repeat center/contain;opacity:.85;z-index:3}
body.thJ .vc-face::after{content:"";position:absolute;left:0;right:0;bottom:0;height:13px;background:linear-gradient(180deg,var(--stripe) 0 5px,var(--stripe2) 5px 8px,var(--stripe) 8px 13px);border-radius:0 0 12px 12px}
body.thJ .vc-lg{background:rgba(255,255,255,.1);border:2px solid var(--stripe2);color:#fff;transform:none;box-shadow:none}
body.thJ .vc-no{color:#fff;font-size:40px;text-shadow:0 3px 0 rgba(0,0,0,.45),0 0 22px rgba(255,255,255,.2)}
body.thJ .vc-photo{border:3px solid rgba(255,255,255,.22);box-shadow:0 0 0 1px rgba(0,0,0,.4);background-color:rgba(0,0,0,.3);background-image:radial-gradient(circle at 50% 24%,rgba(255,255,255,.2),transparent 62%)}
body.thJ .vc-ribbon{background:linear-gradient(180deg,var(--stripe2),rgba(255,255,255,.75));color:var(--encre);clip-path:none;border-radius:4px;letter-spacing:2px;box-shadow:0 3px 10px rgba(0,0,0,.4)}
body.thJ .vc-team{color:rgba(255,255,255,.9)}
body.thJ .vc-team em{background:var(--stripe);color:#fff}
body.thJ.liiga .vc-team em{color:var(--encre)}
body.thJ .vc-line,body.thJ .vc-hint{color:rgba(255,255,255,.6)}
body.thJ .vc-btitle{border-bottom:2px solid var(--stripe)}
body.thJ .vc-btitle span{color:#fff}
body.thJ .vc-btitle em{color:var(--stripe2)}
body.thJ .vc-binfo div{border-bottom:1px dotted rgba(255,255,255,.2)}
body.thJ .vc-binfo span{color:var(--muted)}
body.thJ .vc-binfo b{color:#fff}
body.thJ .vc-bstat{background:rgba(0,0,0,.35);border:1px solid rgba(255,255,255,.1)}
body.thJ .vc-bst{color:var(--stripe2)}
body.thJ .vc-fact{background:rgba(255,255,255,.08);color:rgba(255,255,255,.88)}

/* --- la carte buteurs : la planchette du coach --- */
body.thJ .bc-face.k-dos{background:linear-gradient(180deg,var(--jersey2),var(--jersey)),var(--maille)}
body.thJ .bc-face.k-but,body.thJ .bc-face.k-pas{background:linear-gradient(180deg,#f3ede1,#e3dac8)}
body.thJ .k-dos .bc-frame{border:1px solid rgba(255,255,255,.18);color:#fff;background:none}
body.thJ .k-dos .bc-frame::before{border-color:rgba(255,255,255,.2)}
body.thJ .bc-title{color:#fff;text-shadow:0 2px 0 rgba(0,0,0,.4)}
body.thJ .bc-logos{color:var(--stripe2)}
body.thJ .k-but .bc-frame,body.thJ .k-pas .bc-frame{border:1px solid rgba(0,0,0,.25);color:#1d2634;background:repeating-linear-gradient(0deg,rgba(0,0,0,.035) 0 1px,transparent 1px 24px)}
body.thJ .k-but .bc-bt span,body.thJ .k-pas .bc-bt span{color:#1d2634}
body.thJ .k-but .bc-bt{border-bottom-color:#c8102e}
body.thJ .k-pas .bc-bt{border-bottom-color:#1b63c4}
body.thJ .k-but .bc-bt em{color:#c8102e}
body.thJ .k-pas .bc-bt em{color:#1b63c4}
body.thJ .k-but .bc-th,body.thJ .k-pas .bc-th{color:#1d2634}
body.thJ .k-but .bc-r,body.thJ .k-pas .bc-r{border-bottom-color:rgba(0,0,0,.18);color:#1d2634}
body.thJ .k-but .bc-foot,body.thJ .k-pas .bc-foot{color:#5c6b7d}
body.thJ .k-but .bc-foot b,body.thJ .k-pas .bc-foot b{color:#1d2634}
body.thJ .k-but .pch,body.thJ .k-pas .pch{background:#1d2634;color:#fff}
body.thJ .k-pas .bc-r .pch.pt{background:rgba(0,0,0,.08);color:#5c6b7d}
body.thJ .k-but .bc-dots,body.thJ .k-pas .bc-dots{color:#5c6b7d}
body.thJ .bc-r.hit{background:linear-gradient(90deg,rgba(46,125,79,.22),transparent)}

/* --- pronos --- */
body.thJ .accb{background:linear-gradient(180deg,#2b3647,#1d2634);border:1px solid rgba(255,255,255,.14);color:#fff;box-shadow:0 4px 10px rgba(0,0,0,.4)}
body.thJ .seg{background:rgba(0,0,0,.3);border:1px solid var(--line);border-radius:8px}
body.thJ .seg button{color:var(--muted);border-radius:5px}
body.thJ .seg button.on{background:linear-gradient(180deg,var(--jersey2),var(--jersey));color:#fff;box-shadow:0 2px 0 var(--stripe)}
body.thJ .accbar{background:linear-gradient(180deg,var(--jersey2),var(--jersey));border:1px solid rgba(255,255,255,.12);color:#fff;border-radius:10px;box-shadow:0 6px 16px rgba(0,0,0,.4)}
body.thJ .accn span{color:var(--stripe2)}
body.thJ .accbar .lnk{color:rgba(255,255,255,.75)}
body.thJ .authf input{background:rgba(0,0,0,.3);border:1px solid var(--line);color:#fff;border-radius:8px}
body.thJ .authf .ask{background:var(--stripe);color:#fff;border-radius:8px;font-family:'Oswald',sans-serif;letter-spacing:2px;box-shadow:0 3px 0 rgba(0,0,0,.45)}
body.thJ.liiga .authf .ask{color:var(--encre)}
body.thJ .wbtn{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);color:var(--fg);border-radius:10px}
body.thJ .wbtn.on{border:2px solid var(--stripe2);background:linear-gradient(180deg,var(--jersey2),var(--jersey))}
body.thJ .cote{color:var(--stripe2)}
body.thJ .addb{background:rgba(255,255,255,.08);border:2px solid var(--stripe2);color:var(--stripe2);border-radius:50%}
body.thJ .addb.on{background:var(--stripe2);color:var(--encre)}
body.thJ .card.coupon{background:linear-gradient(180deg,#f3ede1,#e3dac8);color:#1d2634;border:2px dashed #b4463f}
body.thJ .card.coupon::before{display:none}
body.thJ .card.coupon::after{display:none}
body.thJ .card.coupon .pbt{color:#b4463f;border-bottom:2px solid rgba(0,0,0,.2)}
body.thJ .card.coupon .cprow{border-bottom-color:rgba(0,0,0,.15)}
body.thJ .card.coupon .small{color:#5c6b7d}
body.thJ .card.coupon .cote{color:#b4463f}
body.thJ .stb{border-radius:3px;letter-spacing:1px}
body.thJ .stb.ok{background:#2e7d4f;color:#fff}
body.thJ .stb.ko{background:rgba(216,50,63,.2);color:#ff8a93;border:1px solid #ff8a93}
body.thJ .stb.rb{background:rgba(255,255,255,.08);color:var(--muted);border:1px solid var(--line)}
body.thJ .pzok{background:rgba(46,125,79,.18);border:1px solid #2e7d4f;color:#8ee0b0}
body.thJ .pzmsg{background:rgba(216,50,63,.14);border:1px solid #d8323f;color:#ffb3b9}
body.thJ .pzt{color:#fff;font-family:'Oswald',sans-serif;letter-spacing:1px}

/* --- divers --- */
body.thJ .dchip.on{background:linear-gradient(180deg,var(--jersey2),var(--jersey));color:#fff;border-color:var(--stripe)}
body.thJ .dchip.on span{color:var(--stripe2)}
body.thJ .search .ask{background:var(--stripe);color:#fff;border:0;font-family:'Oswald',sans-serif;letter-spacing:1px}
body.thJ.liiga .search .ask{color:var(--encre)}
body.thJ .legbtn{background:linear-gradient(180deg,var(--panel2),var(--panel));color:var(--fg);border:1px solid var(--line);border-left:4px solid var(--stripe);font-weight:600}
body.thJ .legbtn span{color:var(--stripe2)}
body.thJ .goalies{color:var(--muted)}
body.thJ .sx-dd{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid rgba(255,255,255,.14);box-shadow:0 18px 40px rgba(0,0,0,.6)}
body.thJ .sx-dd::before{content:"";display:block;height:4px;margin:-4px 0 4px;border-radius:12px 12px 0 0;background:linear-gradient(180deg,var(--stripe) 0 2px,var(--stripe2) 2px 4px)}
body.thJ .sx-h{color:var(--stripe2)}
body.thJ .sx-i:hover,body.thJ .sx-i.hi,body.thJ .sx-c.hi{background:rgba(255,255,255,.07)}
body.thJ .sx-n b{color:var(--stripe2);text-decoration:underline;text-underline-offset:2px}
body.thJ .sx-lg{background:#fff;border:2px solid var(--stripe)}
body.thJ .sx-ph{background:rgba(255,255,255,.08);border:2px solid rgba(255,255,255,.18)}
body.thJ .sx-m b{color:#fff}
body.thJ .sx-c{background:rgba(255,255,255,.06);border-color:rgba(255,255,255,.14);color:#fff}
body.thJ .sx-clr{color:var(--stripe2)}
body.thJ .sxk input{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);color:#fff;border-radius:10px}
body.thJ .tp-c,body.thJ .tp-next{background:linear-gradient(180deg,var(--panel2),var(--panel));border-color:var(--line)}
body.thJ .tp-c b{color:#fff}
body.thJ .tp-l{color:var(--stripe2)}
body.thJ .tp-next{border-left-color:var(--stripe)}
body.thJ .fi-t{color:var(--stripe2)}
body.thJ .fi-b{color:#fff}
body.thJ .fi-v{color:#ff8a93}
body.thJ .fi-v.ok{color:#67d49a}
body.thJ .fi-r{border-bottom-color:rgba(255,255,255,.1)}
body.thJ .scl .v b{color:#fff}
body.thJ .fat{background:rgba(255,255,255,.1);border:1px solid var(--line);border-radius:3px;padding:0 4px;color:var(--muted)}
body.thJ .ticker{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-left:4px solid var(--stripe);color:var(--fg);box-shadow:0 6px 16px rgba(0,0,0,.38)}
body.thJ .tickt{color:var(--stripe2)}
body.thJ .ticker .pl{color:var(--fg)}
body.thJ .search input::placeholder{color:rgba(255,255,255,.35)}
body.thJ .pbtn{background:rgba(255,255,255,.06);border:1px solid var(--line);color:var(--stripe2);border-radius:8px}
body.thJ .prow,body.thJ .plrow,body.thJ .cprow{border-bottom-color:rgba(255,255,255,.08)}
body.thJ .ot{background:rgba(255,255,255,.1);color:var(--muted);border-color:var(--line)}
body.thJ .ppb{background:var(--stripe);color:#fff}
body.thJ .dot.ok{background:#67d49a}body.thJ .dot.bad{background:#ff6b74}body.thJ .dot.warn{background:var(--gold)}
body.thJ .rkm{background:rgba(255,255,255,.08);color:#fff}
body.thJ .kflag{border:1px solid rgba(255,255,255,.3)}

/* --- animations : le maillot vit --- */
@keyframes jswing{0%,100%{transform:rotate(-.5deg)}50%{transform:rotate(.5deg)}}
@keyframes jshine{0%,62%{transform:translateX(-120%)}92%,100%{transform:translateX(120%)}}
@keyframes jstripe{from{background-position:0 0}to{background-position:84px 0}}
body.thJ header{animation:jswing 7s ease-in-out infinite;transform-origin:50% 0}
body.thJ .lsw button.on::after{content:"";position:absolute;inset:0;background:linear-gradient(115deg,transparent 35%,rgba(255,255,255,.3) 48%,transparent 60%);animation:jshine 4.5s ease-in-out infinite;pointer-events:none}
body.thJ .card.flash::before{animation:jstripe 1.1s linear infinite;background-size:84px 100%}
@media (prefers-reduced-motion:reduce){body.thJ header{animation:none}body.thJ .lsw button.on::after{display:none}}
'''
