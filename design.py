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
#td .card,#td2 .card,#ktd .card{background:linear-gradient(180deg,var(--panel2),var(--panel));box-shadow:none}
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
@media (prefers-reduced-motion:reduce){body.thA .hsnow,body.thA .hpuck,.vc-shine{display:none!important}.status.ld::before,body.thA .butbanner{animation:none}.vc-inner{transition:none}}
@keyframes deal{from{opacity:0;transform:translateY(26px) rotate(-1.5deg) scale(.97)}to{opacity:1;transform:none}}
@keyframes livecard{from{box-shadow:inset 0 0 0 6px var(--panel),inset 0 0 0 7px var(--line),0 0 0 rgba(198,40,40,0)}to{box-shadow:inset 0 0 0 6px var(--panel),inset 0 0 0 7px #c62828,0 0 24px rgba(198,40,40,.4)}}
.flap{display:inline-block;min-width:.95em;text-align:center}
@keyframes flapflip{0%{transform:perspective(220px) rotateX(0)}40%{transform:perspective(220px) rotateX(-90deg)}41%{transform:perspective(220px) rotateX(90deg)}100%{transform:perspective(220px) rotateX(0)}}
@keyframes pennant{0%,100%{transform:skewY(0)}50%{transform:skewY(-1.3deg)}}
.rkm{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:50%;font-family:'Oswald',sans-serif;font-weight:700;font-size:12px;background:var(--panel2);border:1px solid var(--line)}
@keyframes medal{0%,100%{filter:brightness(1)}50%{filter:brightness(1.22)}}
@media (prefers-reduced-motion:reduce){body.thA .deal>.card,body.thA .grid>.tbtn,body.thA #td2>.card,body.thA #ktd>.card,body.thA #td>.card,body.thA .card:has(.live),body.thA .teamhead,body.thA .rkm,body.thA .prow .rk,body.thA .flap.chg,body.thA .pbox{animation:none!important}}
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
.bc-r.pep{background:linear-gradient(90deg,rgba(255,207,58,.16),transparent);box-shadow:inset 2px 0 0 #ffcf3a}
.bc-r.pep.hit{background:linear-gradient(90deg,rgba(61,255,162,.22),rgba(255,207,58,.1))}
.bc-r .gem{font-size:10px;margin-right:2px}
.bc-r.pep .pch{background:rgba(255,207,58,.18)!important;color:#ffcf3a!important}
.bc-whys{margin-top:7px;display:flex;flex-direction:column;gap:4px}
.bc-why{display:flex;gap:6px;align-items:flex-start;font-size:11.5px;line-height:1.35;color:var(--muted);text-align:left;background:rgba(255,207,58,.06);border:1px solid rgba(255,207,58,.22);border-radius:8px;padding:5px 7px}
.bc-why b{color:#ffcf3a}
.bc-why .gem{flex:0 0 auto;font-size:12px}
.bc-whys.none{font-size:11px;font-style:italic;color:var(--muted);text-align:center}
.bc-pepn{display:inline-block;margin-top:4px;font-size:11px;font-weight:700;color:#ffcf3a;border:1px solid rgba(255,207,58,.45);border-radius:999px;padding:1px 9px}
body.thA .k-pts .bc-bt{border-bottom-color:#ffcf3a}body.thA .k-pts .bc-bt em{color:#ffcf3a}
.fj-r.ko{color:var(--muted)}
/* fluidite : rien ne s'anime hors de l'ecran */
.offv,.offv *,.offv::before,.offv::after,.offv *::before,.offv *::after{animation-play-state:paused!important}
body.scr::before,body.scr *,body.scr *::before,body.scr *::after{animation-play-state:paused!important}
body.calme *,body.calme *::before,body.calme *::after,body.calme::before{animation-iteration-count:1!important}
.drw-calme{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;margin-top:14px;padding:11px 12px;border-radius:12px;border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.03);color:var(--fg);text-align:left;cursor:pointer}
.dc-t{display:flex;flex-direction:column;gap:2px;min-width:0}.dc-t b{font-size:14.5px;font-weight:600}.dc-t small{font-size:11.5px;color:var(--muted)}
.dc-s{flex:0 0 42px;height:24px;border-radius:999px;background:rgba(255,255,255,.14);position:relative;transition:background .2s}
.dc-s i{position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%;background:#fff;transition:transform .2s}
.drw-calme.on .dc-s{background:var(--neon);box-shadow:0 0 10px var(--glow)}.drw-calme.on .dc-s i{transform:translateX(18px)}
.bc-vide{font-size:11px;line-height:1.35;color:var(--muted);font-style:italic;padding:6px 2px}
@media (max-width:389px){.k-pts .bc-r,.k-pts .bc-n{font-size:10.5px}.k-pts .bc-cols{gap:0 5px}body.thA .k-pts .bc-r .pch{padding:0 2px;font-size:9px}.k-pts .bc-ok{padding:0 1px}}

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

.cmpb{margin-top:8px}
.cmp{margin-top:8px;padding:10px 2px 2px;border-top:1px dashed var(--line);animation:fadein .25s ease}
.cmp-top{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px}
.cmp-st{font-family:'Oswald',sans-serif;font-size:12px;letter-spacing:1px;text-transform:uppercase;padding:3px 9px;border-radius:999px;border:1px solid currentColor}
.cmp-st.ok{color:#2e9e5b}.cmp-st.pr{color:#c88a12}.cmp-st.mi{color:var(--ice)}
.cmp-eq{margin:10px 0 4px;padding:10px;border:1px solid var(--line);border-radius:12px;background:var(--panel2)}
.cmp-h{display:flex;align-items:center;gap:8px;margin-bottom:4px}
.cmp-h img{width:26px;height:26px;object-fit:contain;background:#fff;border-radius:50%;padding:2px}
.cmp-h b{flex:1;font-size:14px}
.cmp-st2{font-size:10px;text-transform:uppercase;letter-spacing:1px;padding:2px 7px;border-radius:999px;border:1px solid currentColor;font-family:'Oswald',sans-serif}
.cmp-st2.ok{color:#2e9e5b}.cmp-st2.pr{color:#c88a12}
.cmp-g{margin-top:8px}
.cmp-gt{font-family:'Oswald',sans-serif;font-size:11px;letter-spacing:1.2px;text-transform:uppercase;color:var(--muted);margin-bottom:5px}
.cmp-gt i{font-style:normal;opacity:.7;margin-left:3px}
.cmp-j{display:flex;flex-wrap:wrap;gap:5px}
.cmp-p{display:inline-flex;align-items:center;gap:5px;font-size:12px;padding:4px 9px 4px 4px;border-radius:999px;background:var(--panel);border:1px solid var(--line);cursor:pointer;line-height:1.2}
.cmp-p i{font-style:normal;font-family:'Oswald',sans-serif;font-size:11px;min-width:20px;height:20px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;background:var(--ice);color:#fff}
.cmp-p em{font-style:normal;font-size:9.5px;color:var(--muted);margin-left:2px}
.cmp-p.tg{border-color:var(--ice)}
.cmp-a{padding:6px 0;border-bottom:1px dotted var(--line);font-size:12.5px}
.cmp-a:last-child{border-bottom:0}
.cmp-s{display:inline-block;font-size:10.5px;padding:1px 7px;border-radius:999px;background:rgba(216,50,63,.12);color:var(--red);border:1px solid rgba(216,50,63,.35);margin-left:3px}
.cmp-n{margin-top:8px}
.tbl{margin-top:2px}


.glogo{width:20px;height:20px;object-fit:contain;vertical-align:-5px;margin-right:3px;filter:drop-shadow(0 0 3px rgba(0,0,0,.6))}
/* fiabilite des % joueurs */
.fj-tabs{display:flex;gap:6px;margin:2px 0 8px}
.fj-tabs button{flex:1;padding:7px 4px;border-radius:999px;border:1px solid var(--line);background:transparent;color:var(--muted);font-family:'Oswald',sans-serif;font-size:13px;letter-spacing:1px;text-transform:uppercase;cursor:pointer}
.fj-tabs button.on{color:#07101c;background:var(--neon);border-color:var(--neon);box-shadow:0 0 12px var(--glow)}
.fj-cats{display:grid;grid-template-columns:1fr;gap:8px;margin-top:4px}
.fj-cat{border:1px solid var(--line);border-radius:12px;padding:9px 11px;background:rgba(255,255,255,.03);border-left-width:4px}
.fj-cat.faible{border-left-color:#7f93ad}.fj-cat.moyen{border-left-color:var(--neon)}.fj-cat.eleve{border-left-color:var(--led)}
.fj-ch{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.fj-ch b{font-family:'Oswald',sans-serif;font-size:16px;letter-spacing:1px;text-transform:uppercase;color:var(--fg)}
.fj-ch span{font-size:12px;color:var(--muted)}
.fj-bars{margin:7px 0 4px;display:grid;gap:4px}
.fj-bars div{display:grid;grid-template-columns:58px 1fr 52px;align-items:center;gap:8px;font-size:12px}
.fj-bars i{font-style:normal;color:var(--muted)}
.fj-bars b{text-align:right;font-family:'Oswald',sans-serif;font-size:15px;color:var(--fg)}
.fj-b{display:block;height:8px;border-radius:5px;min-width:3px}
.fj-b.a{background:#5b6f8c}.fj-b.r{background:var(--neon);box-shadow:0 0 8px var(--glow)}
.fj-cf{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;font-size:12px}
.fj-vd{font-weight:700;font-size:12.5px}
.fj-vd.ok{color:var(--vert,#3ddc84)}.fj-vd.up{color:#ffcf4a}.fj-vd.dn{color:#ff6b84}.fj-vd.pe{color:var(--muted);font-weight:400}
.fj-l{display:flex;align-items:center;gap:10px;padding:7px 0;border-bottom:1px dotted rgba(255,255,255,.08);cursor:pointer}
.fj-v{flex:0 0 46px;text-align:center;font-family:'Oswald',sans-serif;font-size:15px;font-weight:700;border-radius:8px;padding:3px 0}
.fj-v.lo{color:#ffcf4a;background:rgba(255,207,74,.12)}.fj-v.hi{color:#ff6b84;background:rgba(255,107,132,.12)}
.fj-n{flex:1;min-width:0;display:flex;flex-direction:column;font-size:13.5px;line-height:1.25}
.fj-n b{color:var(--fg);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.fj-n small{color:var(--muted);font-size:11.5px}
.fj-r{flex:0 0 auto;font-size:12px;color:var(--muted);text-align:right;max-width:38%}
.fj-f{padding:7px 0;border-bottom:1px dotted rgba(255,255,255,.08)}
.fj-fl{font-size:13px;color:var(--fg)}
.fj-fl em{font-style:normal;font-size:10px;letter-spacing:1px;text-transform:uppercase;padding:1px 6px;border-radius:999px;border:1px solid currentColor;margin-left:4px;color:var(--neon)}
.fj-fb{position:relative;height:7px;border-radius:5px;background:rgba(255,255,255,.07);margin:5px 0 3px}
.fj-fb span{position:absolute;left:0;top:0;bottom:0;border-radius:5px;background:#5b6f8c}
.fj-fb i{position:absolute;left:50%;top:-3px;bottom:-3px;width:2px;background:rgba(255,255,255,.55)}
.fj-f.up .fj-fb span{background:#ffcf4a;box-shadow:0 0 8px rgba(255,207,74,.5)}.fj-f.dn .fj-fb span{background:#ff6b84}
.fj-fv{display:flex;align-items:baseline;gap:8px;font-size:12px;color:var(--muted)}
.fj-fv b{font-family:'Oswald',sans-serif;font-size:15px;color:var(--fg)}
.fj-f.up .fj-fv b{color:#ffcf4a}.fj-f.dn .fj-fv b{color:#ff6b84}
.fj-more summary{cursor:pointer;color:var(--neon);font-size:12.5px;padding:7px 0;list-style-position:inside}
.fj-how{margin-top:12px;border-top:1px solid var(--line);padding-top:8px}
.fj-how summary{cursor:pointer;color:var(--neon);font-size:13px;font-weight:600}
.fj-how p{margin:7px 0}
/* ================= JUMBOTRON D'ARENA : le theme du site ================= */
body.thA{--bg:#03050a;--panel:#0b111b;--panel2:#111a29;--fg:#eef5ff;--muted:#8ea3bf;--line:#1d2b41;--ice:#36c5ff;--red:#ff3355;
--neon:#36c5ff;--neon2:#ff3355;--glow:rgba(54,197,255,.5);--glow2:rgba(255,51,85,.45);--beam:rgba(54,197,255,.07);--led:#ffcf3a;--ledg:rgba(255,207,58,.55);--vert:#3dffa2;
font-family:-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--fg)}
body.thA.khl{--neon:#ff4646;--neon2:#ffc53d;--ice:#ff4646;--red:#ffc53d;--glow:rgba(255,70,70,.5);--glow2:rgba(255,197,61,.45);--beam:rgba(255,70,70,.07);--panel:#120a10;--panel2:#1b0f17;--line:#3a1d28}
body.thA.liiga{--neon:#3d9bff;--neon2:#dff0ff;--ice:#3d9bff;--red:#8fd8ff;--glow:rgba(61,155,255,.55);--glow2:rgba(223,240,255,.4);--beam:rgba(61,155,255,.08);--panel:#08111f;--panel2:#0d1a2e;--line:#1a2d4b}
body.thA{background:radial-gradient(1100px 520px at 50% -180px,var(--beam),transparent 70%),linear-gradient(180deg,#060a12,#020306 60%,#010203)}
body.thA::before{inset:-30% -60%;background:linear-gradient(100deg,transparent 43%,rgba(255,255,255,.045) 48%,transparent 53%),linear-gradient(78deg,transparent 41%,var(--beam) 47%,transparent 54%),linear-gradient(118deg,transparent 58%,var(--beam) 62%,transparent 66%);
transform-origin:50% 0;animation:aBeams 13s ease-in-out infinite alternate}
body.thA::after{content:"";position:fixed;left:0;right:0;bottom:0;height:42vh;z-index:0;pointer-events:none;background:radial-gradient(ellipse at 50% 120%,var(--beam),transparent 65%),radial-gradient(circle at 1px 1px,rgba(255,255,255,.05) 1px,transparent 1.5px) 0 0/7px 7px;-webkit-mask:linear-gradient(0deg,#000,transparent);mask:linear-gradient(0deg,#000,transparent)}
@keyframes aBeams{0%{transform:rotate(-9deg) translateX(-5%)}100%{transform:rotate(9deg) translateX(5%)}}

/* --- l'ecran geant : en-tete --- */
body.thA header{background:radial-gradient(circle at 1px 1px,rgba(255,255,255,.07) 1px,transparent 1.5px) 0 0/5px 5px,linear-gradient(180deg,#0d1524,#05080f);border:1px solid rgba(255,255,255,.09);border-radius:16px;
box-shadow:0 0 0 1px #000,0 0 34px var(--glow),inset 0 0 44px rgba(0,0,0,.85);padding:18px 16px 20px;overflow:hidden;animation:aPower 1.1s ease-out both}
body.thA header::before{content:"";position:absolute;left:0;right:0;top:-45%;height:45%;background:linear-gradient(180deg,transparent,rgba(255,255,255,.09),transparent);animation:aScan 5.5s linear infinite;pointer-events:none;z-index:1;border:0}
body.thA header::after{content:"";position:absolute;left:0;right:0;bottom:0;height:3px;background:linear-gradient(90deg,var(--neon2),var(--neon),var(--neon2),var(--neon));background-size:200% 100%;animation:aRun 3s linear infinite;box-shadow:0 0 12px var(--glow)}
@keyframes aPower{0%{opacity:0;filter:brightness(3) saturate(0)}35%{opacity:1}45%{opacity:.4}55%{opacity:1}100%{filter:none}}
@keyframes aScan{from{transform:translateY(0)}to{transform:translateY(420%)}}
@keyframes aRun{from{background-position:0 0}to{background-position:200% 0}}
body.thA .hsnow,body.thA .hpuck,body.thA .bl{display:none}
body.thA h1{color:#fff;font-size:27px;letter-spacing:2.5px;text-shadow:0 0 6px rgba(255,255,255,.55),0 0 22px var(--glow);z-index:2;animation:aFlick 6s infinite}
@keyframes aFlick{0%,92%,96%,100%{opacity:1}93%,95%{opacity:.55}}
body.thA h1 .p{color:var(--neon);text-shadow:0 0 10px var(--glow),0 0 26px var(--glow)}
body.thA h1 small{display:block;font-family:'Oswald',sans-serif;font-size:11px;letter-spacing:5px;color:rgba(255,255,255,.55);font-weight:400;margin-top:4px;text-shadow:none}
body.thA h1 .lgn,body.thA h1 .lgk,body.thA h1 .lgl{color:rgba(255,255,255,.28);text-shadow:none;transition:color .4s,text-shadow .4s}
body.thA h1 .sl{color:rgba(255,255,255,.2);text-shadow:none}
body.thA:not(.lig) h1 .lgn,body.thA.khl h1 .lgk,body.thA.liiga h1 .lgl{color:var(--neon);text-shadow:0 0 8px var(--glow),0 0 24px var(--glow)}
body.thA .refresh{background:transparent;color:var(--neon);border:1.5px solid var(--neon);border-radius:999px;box-shadow:0 0 12px var(--glow),inset 0 0 10px var(--glow);font-family:'Oswald',sans-serif;letter-spacing:1.5px;text-shadow:0 0 6px var(--glow)}
body.thA .accb{background:transparent;border:1.5px solid rgba(255,255,255,.25);color:#fff;box-shadow:0 0 10px rgba(255,255,255,.12)}
body.thA #sub{color:rgba(255,255,255,.75)}

/* --- les trois ligues : panneaux LED --- */
body.thA .lsw{background:transparent;border:0;box-shadow:none;padding:0;gap:8px;margin:14px 0 10px}
body.thA .lsw button{position:relative;overflow:hidden;border-radius:12px;padding:12px 4px 10px;background:radial-gradient(circle at 1px 1px,rgba(255,255,255,.06) 1px,transparent 1.4px) 0 0/4px 4px,#070b13;
color:rgba(255,255,255,.35);border:1px solid rgba(255,255,255,.08);font-size:18px;letter-spacing:2px;transition:color .3s,box-shadow .3s,border-color .3s,transform .2s}
body.thA .lsw button small{color:rgba(255,255,255,.28);letter-spacing:.4px}
body.thA .lsw button.on{color:#fff;border-color:var(--neon);box-shadow:0 0 18px var(--glow),inset 0 0 18px var(--glow);text-shadow:0 0 10px var(--glow);transform:translateY(-2px)}
body.thA .lsw button.on small{color:rgba(255,255,255,.75)}
body.thA .lsw button[data-lg="nhl"].on{--neon:#36c5ff;--glow:rgba(54,197,255,.5)}
body.thA .lsw button[data-lg="khl"].on{border-color:#ff4646;box-shadow:0 0 18px rgba(255,70,70,.5),inset 0 0 18px rgba(255,70,70,.45)}
body.thA .lsw button[data-lg="liiga"].on{border-color:#3d9bff;box-shadow:0 0 18px rgba(61,155,255,.55),inset 0 0 18px rgba(61,155,255,.45)}
body.thA .lsw button.on::after{content:"";position:absolute;inset:0;background:linear-gradient(110deg,transparent 35%,rgba(255,255,255,.22) 48%,transparent 60%);animation:aSweep 3.8s ease-in-out infinite;pointer-events:none}
@keyframes aSweep{0%,55%{transform:translateX(-120%)}90%,100%{transform:translateX(120%)}}

/* --- onglets --- */
body.thA .tabs{background:rgba(7,11,19,.92);border:1px solid rgba(255,255,255,.08);border-radius:12px;padding:4px;box-shadow:inset 0 2px 8px rgba(0,0,0,.7);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}
body.thA .tabs button{border-radius:8px;color:rgba(255,255,255,.5);letter-spacing:.6px;transition:color .25s,background .25s,box-shadow .25s}
body.thA .tabs button.on{background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,.02));color:#fff;text-shadow:0 0 8px var(--glow);box-shadow:inset 0 -2px 0 var(--neon),0 6px 14px -6px var(--glow)}
body.thA .tabs button[data-v="accueil"],body.thA .tabs button[data-kv="accueil"],.tabs button[data-v="accueil"],.tabs button[data-kv="accueil"]{flex:0 0 34px;font-size:18px;padding-left:0;padding-right:0}

/* --- panneaux : verre sombre et filet neon --- */
body.thA .card,body.thA .tbtn,body.thA .tile,body.thA .status,body.thA .leg,body.thA #rep,body.thA .back,body.thA table.stand,body.thA table.gl10,body.thA .ch,body.thA .search input,body.thA .dchip,body.thA .legbtn,body.thA .ticker,body.thA .tp-c,body.thA .tp-next{
background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:14px;color:var(--fg);box-shadow:0 10px 24px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.05)}
body.thA .card{overflow:hidden;transition:box-shadow .3s,transform .2s}
body.thA .card::before{content:"";position:absolute;top:0;left:12px;right:12px;height:1px;background:linear-gradient(90deg,transparent,var(--neon),transparent);opacity:.8;box-shadow:0 0 10px var(--glow)}
body.thA .card::after{display:none}
body.thA .card:active{transform:scale(.99)}
body.thA .status{border-style:dashed;color:var(--muted)}
body.thA .back{color:var(--neon);font-family:'Oswald',sans-serif;letter-spacing:1px}
body.thA .tile .tv,body.thA .tv{color:#fff;text-shadow:0 0 10px var(--glow)}
body.thA .tile .tl,body.thA .tl{color:var(--muted)}
body.thA .tbtn{transition:transform .2s,box-shadow .3s}
body.thA .tbtn:hover{box-shadow:0 0 18px var(--glow)}

/* --- titres : bandeau lumineux --- */
body.thA h2{color:var(--neon);font-size:13px;letter-spacing:3px;text-shadow:0 0 8px var(--glow);background:none;border:0;box-shadow:none;padding:2px 0;display:flex;align-items:center;gap:10px}
body.thA h2::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--neon);box-shadow:0 0 10px var(--neon);flex:0 0 auto;animation:pulse 1.8s infinite}
body.thA h2::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,var(--neon),transparent);opacity:.6;display:block}

/* --- tableaux --- */
body.thA table.stand th,body.thA table.gl10 th{background:#05080f;color:var(--neon);font-family:'Oswald',sans-serif;letter-spacing:1px;border-bottom:1px solid var(--neon);text-shadow:0 0 6px var(--glow)}
body.thA table.stand td,body.thA table.gl10 td{border-bottom:1px solid rgba(255,255,255,.06)}
body.thA table.stand tr:nth-child(even) td,body.thA table.gl10 tr:nth-child(even) td{background:rgba(255,255,255,.02)}
body.thA table.stand tr.me td,body.thA .tot td{background:rgba(255,255,255,.07)}
body.thA .hl{color:var(--led);text-shadow:0 0 6px var(--ledg)}
body.thA .w{color:#fff}
body.thA .rkm{background:rgba(255,255,255,.07);color:#fff}

/* --- tableau d'affichage : chiffres LED --- */
body.thA .score{color:#fff;letter-spacing:1px}
body.thA .flap{display:inline-block;background:#000;color:var(--led);border:1px solid rgba(255,207,58,.25);border-radius:6px;padding:0 8px;margin:0 2px;font-variant-numeric:tabular-nums;
text-shadow:0 0 6px var(--ledg),0 0 16px var(--ledg);box-shadow:inset 0 0 10px rgba(255,207,58,.12),0 0 10px rgba(0,0,0,.6);
background-image:radial-gradient(circle at 1px 1px,rgba(255,255,255,.06) 1px,transparent 1.3px);background-size:3px 3px}
body.thA .flap.chg{animation:aRoll .7s cubic-bezier(.2,1.4,.4,1)}
@keyframes aRoll{0%{transform:translateY(-70%) scaleY(.4);opacity:0;filter:brightness(4)}55%{transform:translateY(8%) scaleY(1.05);opacity:1;filter:brightness(2)}100%{transform:none;filter:none}}
body.thA .xg .n{color:var(--led);text-shadow:0 0 8px var(--ledg),0 0 22px var(--ledg)}
body.thA .xg .l{background:transparent;color:var(--neon);border:1px solid var(--neon);border-radius:999px;box-shadow:0 0 10px var(--glow);letter-spacing:2px}
body.thA .live{background:#ff2147;color:#fff;border-radius:6px;letter-spacing:1.5px;box-shadow:0 0 14px rgba(255,33,71,.8);animation:aLive 1.2s ease-in-out infinite}
@keyframes aLive{0%,100%{box-shadow:0 0 6px rgba(255,33,71,.6)}50%{box-shadow:0 0 22px rgba(255,33,71,1)}}
body.thA .card.islive{border-color:rgba(255,33,71,.55);animation:aLiveCard 2.4s ease-in-out infinite}
body.thA .card.islive::before{left:0;right:0;height:2px;background:linear-gradient(90deg,#ff2147,transparent,#ff2147,transparent);background-size:200% 100%;animation:aRun 1.6s linear infinite;box-shadow:0 0 14px rgba(255,33,71,.8)}
@keyframes aLiveCard{0%,100%{box-shadow:0 10px 24px rgba(0,0,0,.55),0 0 0 rgba(255,33,71,0)}50%{box-shadow:0 10px 24px rgba(0,0,0,.55),0 0 26px rgba(255,33,71,.35)}}

/* --- le BUT : explosion de lumiere --- */
body.thA .card.flash{animation:aGoal 1.6s ease-out}
body.thA .card.flash::after{display:block;content:"";position:absolute;inset:-40%;background:radial-gradient(circle,rgba(255,255,255,.9),var(--glow2) 25%,transparent 60%);animation:aBurst 1.2s ease-out forwards;pointer-events:none;z-index:3}
@keyframes aGoal{0%{box-shadow:0 0 0 rgba(255,51,85,0)}15%{box-shadow:0 0 60px var(--neon2),0 0 0 3px var(--neon2)}100%{box-shadow:0 10px 24px rgba(0,0,0,.55)}}
@keyframes aBurst{0%{transform:scale(.2);opacity:1}100%{transform:scale(1.6);opacity:0}}
body.thA .butbanner{position:absolute;inset:0;margin:0;border-radius:0;display:flex;align-items:center;justify-content:center;z-index:5;pointer-events:none;background:radial-gradient(circle,rgba(0,0,0,.35),rgba(0,0,0,.75));color:#fff;font-family:'Oswald',sans-serif;font-size:44px;letter-spacing:8px;text-shadow:0 0 10px var(--neon2),0 0 30px var(--neon2),0 0 60px var(--neon2);animation:aBanner 2.2s cubic-bezier(.2,1.6,.4,1) forwards}
@keyframes aBanner{0%{font-size:120px;opacity:0}22%{font-size:40px;opacity:1}30%{transform:translateX(-5px)}38%{transform:translateX(5px)}46%{transform:none;opacity:1}80%{opacity:1}100%{opacity:0}}

/* --- barres et pourcentages --- */
body.thA .bar{background:#000;border:1px solid rgba(255,255,255,.06);position:relative}
body.thA .bar .d{background:linear-gradient(90deg,var(--neon),#fff);box-shadow:0 0 12px var(--glow)}
body.thA .bar .e{background:linear-gradient(90deg,#fff,var(--neon2));box-shadow:0 0 12px var(--glow2)}
body.thA .bar::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,transparent,rgba(255,255,255,.45),transparent);transform:translateX(-100%);animation:aShim 3.4s ease-in-out infinite;pointer-events:none}
@keyframes aShim{0%,60%{transform:translateX(-100%)}100%{transform:translateX(100%)}}
body.thA .tm,body.thA .small,body.thA .plcount,body.thA .k,body.thA .ppre,body.thA .lpre,body.thA .goalies{color:var(--muted)}
body.thA .pch{background:rgba(255,255,255,.08);color:var(--neon);border:1px solid var(--neon);border-radius:999px;box-shadow:0 0 8px var(--glow)}
body.thA .pch.pa{color:var(--neon2);border-color:var(--neon2);box-shadow:0 0 8px var(--glow2)}
body.thA .bc-r .pch.pt{background:transparent;color:var(--muted);border:1px solid rgba(255,255,255,.15);box-shadow:none}
body.thA .bc-r .pch{border:0;box-shadow:none;padding:0 3px;background:rgba(255,255,255,.1)}
body.thA .bc-r .pch.pt{border:0}
body.thA .pl[data-pid]{text-decoration-color:var(--neon)}
body.thA .slogo{background:#fff;border:2px solid var(--neon);border-radius:50%;padding:2px;box-sizing:border-box;width:32px;height:32px;box-shadow:0 0 10px var(--glow)}
body.thA .arw.up{color:var(--vert);text-shadow:0 0 6px rgba(61,255,162,.6)}body.thA .arw.dn{color:#ff5a76;text-shadow:0 0 6px rgba(255,90,118,.6)}
body.thA .stamp{border-radius:8px;letter-spacing:2.5px;background:transparent;box-shadow:0 0 12px currentColor,inset 0 0 12px currentColor;text-shadow:0 0 8px currentColor;animation:aFlick 5s infinite}
body.thA .stamp.ok{color:var(--vert)}body.thA .stamp.ko{color:#ff5a76}
body.thA .gl{border-bottom:1px solid rgba(255,255,255,.06)}
body.thA .scl .v b{color:var(--led);text-shadow:0 0 6px var(--ledg)}
body.thA .fat{background:rgba(255,255,255,.06);border:1px solid var(--line);border-radius:6px;padding:0 4px;color:var(--muted)}
body.thA .ticker{border-left:3px solid var(--neon)}
body.thA .tickt{color:var(--neon);text-shadow:0 0 6px var(--glow)}
body.thA .ticker .pl{color:var(--fg)}
body.thA .ot{background:rgba(255,255,255,.08);color:var(--muted);border-color:var(--line)}
body.thA .ppb{background:var(--neon);color:#000}
body.thA .dot.ok{background:var(--vert);box-shadow:0 0 8px var(--vert)}body.thA .dot.bad{background:#ff2147;box-shadow:0 0 8px #ff2147}body.thA .dot.warn{background:var(--led)}
body.thA .kflag{border:1px solid rgba(255,255,255,.3)}
body.thA .fi-t{color:var(--neon)}body.thA .fi-b{color:var(--led);text-shadow:0 0 10px var(--ledg),0 0 26px var(--ledg)}
body.thA .fi-v{color:#ff5a76}body.thA .fi-v.ok{color:var(--vert)}body.thA .fi-r{border-bottom-color:rgba(255,255,255,.08)}

/* --- carte joueur : presentation sur l'ecran geant --- */
body.thA .vc-face{background:radial-gradient(circle at 1px 1px,rgba(255,255,255,.06) 1px,transparent 1.4px) 0 0/5px 5px,linear-gradient(180deg,#0e1726,#04070d);border-radius:18px;border:1px solid var(--neon);box-shadow:0 0 26px var(--glow),inset 0 0 30px rgba(0,0,0,.8)}
body.thA .vc-back{background:linear-gradient(180deg,var(--panel2),var(--panel))}
body.thA .vc-frame{border:0;background:none}
body.thA .vc-face::before{content:"";position:absolute;inset:0;background:radial-gradient(ellipse at 50% 0%,var(--glow),transparent 55%);opacity:.55;pointer-events:none;border-radius:18px}
body.thA .vc-face::after{display:none}
body.thA .vc-lg{background:transparent;border:2px solid var(--neon);color:#fff;transform:none;box-shadow:0 0 12px var(--glow);text-shadow:0 0 6px var(--glow)}
body.thA .vc-no{color:var(--led);font-size:42px;text-shadow:0 0 10px var(--ledg),0 0 30px var(--ledg)}
body.thA .vc-photo{border:2px solid rgba(255,255,255,.12);box-shadow:0 0 0 1px #000,0 0 20px var(--glow);background-color:#02040a;background-image:radial-gradient(ellipse at 50% 15%,rgba(255,255,255,.35),transparent 60%)}
body.thA .vc-ribbon{background:#000;color:#fff;clip-path:none;border:1px solid var(--neon);border-radius:8px;letter-spacing:3px;box-shadow:0 0 16px var(--glow);text-shadow:0 0 8px var(--glow)}
body.thA .vc-team{color:rgba(255,255,255,.88)}
body.thA .vc-team em{background:transparent;border:1px solid var(--neon2);color:var(--neon2)}
body.thA .vc-line,body.thA .vc-hint{color:rgba(255,255,255,.6)}
body.thA .vc-btitle{border-bottom:1px solid var(--neon)}
body.thA .vc-btitle span{color:#fff}body.thA .vc-btitle em{color:var(--neon)}
body.thA .vc-binfo div{border-bottom:1px dotted rgba(255,255,255,.15)}
body.thA .vc-binfo span{color:var(--muted)}body.thA .vc-binfo b{color:#fff}
body.thA .vc-bstat{background:#000;border:1px solid var(--line)}
body.thA .vc-bst{color:var(--neon)}
body.thA .vc-fact{background:rgba(255,255,255,.05);color:rgba(255,255,255,.88);border:1px solid var(--line)}

/* --- carte buteurs / passeurs --- */
body.thA .bc-face.k-dos{background:radial-gradient(circle at 1px 1px,rgba(255,255,255,.07) 1px,transparent 1.4px) 0 0/5px 5px,#05080f;box-shadow:0 0 20px var(--glow)}
body.thA .bc-face.k-but,body.thA .bc-face.k-pas{background:linear-gradient(180deg,var(--panel2),var(--panel));box-shadow:0 0 16px var(--glow)}
body.thA .k-dos .bc-frame{border:1px solid var(--neon);color:#fff;background:none}
body.thA .k-dos .bc-frame::before{border-color:rgba(255,255,255,.12)}
body.thA .bc-title{color:#fff;text-shadow:0 0 10px var(--glow),0 0 24px var(--glow)}
body.thA .bc-logos{color:var(--neon)}
body.thA .k-but .bc-frame,body.thA .k-pas .bc-frame{border:1px solid var(--line);color:var(--fg);background:none}
body.thA .k-but .bc-bt span,body.thA .k-pas .bc-bt span{color:#fff}
body.thA .k-but .bc-bt{border-bottom:1px solid var(--neon2)}body.thA .k-pas .bc-bt{border-bottom:1px solid var(--neon)}
body.thA .k-but .bc-bt em{color:var(--neon2)}body.thA .k-pas .bc-bt em{color:var(--neon)}
body.thA .k-but .bc-th,body.thA .k-pas .bc-th{color:#fff}
body.thA .k-but .bc-r,body.thA .k-pas .bc-r{border-bottom-color:rgba(255,255,255,.08);color:var(--fg)}
body.thA .k-but .bc-foot,body.thA .k-pas .bc-foot{color:var(--muted)}
body.thA .k-but .bc-foot b,body.thA .k-pas .bc-foot b{color:#fff}
body.thA .k-but .bc-dots,body.thA .k-pas .bc-dots{color:var(--muted)}
body.thA .bc-r.hit{background:linear-gradient(90deg,rgba(61,255,162,.18),transparent);box-shadow:inset 2px 0 0 var(--vert)}

/* --- pronos --- */
body.thA .seg{background:#05080f;border:1px solid var(--line);border-radius:10px}
body.thA .seg button{color:var(--muted);border-radius:7px}
body.thA .seg button.on{background:rgba(255,255,255,.07);color:#fff;box-shadow:inset 0 -2px 0 var(--neon);text-shadow:0 0 8px var(--glow)}
body.thA .accbar{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--neon);color:#fff;border-radius:12px;box-shadow:0 0 18px var(--glow)}
body.thA .accn span{color:var(--led)}body.thA .accbar .lnk{color:rgba(255,255,255,.75)}
body.thA .authf input{background:#05080f;border:1px solid var(--line);color:#fff;border-radius:10px}
body.thA .authf .ask{background:var(--neon);color:#000;border-radius:10px;font-family:'Oswald',sans-serif;letter-spacing:2px;box-shadow:0 0 18px var(--glow)}
body.thA .pzt{color:#fff;font-family:'Oswald',sans-serif;letter-spacing:1px;text-shadow:0 0 10px var(--glow)}
body.thA .wbtn{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);color:var(--fg);border-radius:12px}
body.thA .wbtn.on{border:1.5px solid var(--neon);box-shadow:0 0 16px var(--glow)}
body.thA .cote{color:var(--led);text-shadow:0 0 6px var(--ledg)}
body.thA .addb{background:transparent;border:1.5px solid var(--neon);color:var(--neon);border-radius:50%;box-shadow:0 0 8px var(--glow)}
body.thA .addb.on{background:var(--neon);color:#000}
body.thA .card.coupon{background:linear-gradient(180deg,#0b0f18,#06080e);border:1.5px dashed var(--led);box-shadow:0 0 20px var(--ledg)}
body.thA .card.coupon::before{background:linear-gradient(90deg,transparent,var(--led),transparent)}
body.thA .card.coupon .pbt{color:var(--led);border-bottom:1px solid rgba(255,207,58,.3);text-shadow:0 0 8px var(--ledg)}
body.thA .card.coupon .cprow{border-bottom-color:rgba(255,255,255,.08)}
body.thA .stb{border-radius:6px;letter-spacing:1px}
body.thA .stb.ok{background:transparent;color:var(--vert);border:1px solid var(--vert);box-shadow:0 0 8px rgba(61,255,162,.5)}
body.thA .stb.ko{background:transparent;color:#ff5a76;border:1px solid #ff5a76}
body.thA .stb.rb{background:transparent;color:var(--muted);border:1px solid var(--line)}
body.thA .pzok{background:rgba(61,255,162,.08);border:1px solid var(--vert);color:#a6ffd6}
body.thA .pzmsg{background:rgba(255,33,71,.1);border:1px solid #ff2147;color:#ffb3c0}

/* --- recherche, puces, legende --- */
body.thA .search input,body.thA .sxk input{background:#05080f;border:1px solid var(--line);color:#fff;border-radius:12px;transition:border-color .25s,box-shadow .25s}
body.thA .search input:focus,body.thA .sxk input:focus{outline:0;border-color:var(--neon);box-shadow:0 0 16px var(--glow)}
body.thA .search input::placeholder{color:rgba(255,255,255,.35)}
body.thA .search .ask{background:var(--neon);color:#000;border:0;font-family:'Oswald',sans-serif;letter-spacing:1px;box-shadow:0 0 14px var(--glow);border-radius:12px}
body.thA .legbtn{border-left:3px solid var(--neon);font-weight:600}
body.thA .legbtn span{color:var(--neon)}
body.thA .dchip.on{background:rgba(255,255,255,.06);color:#fff;border-color:var(--neon);box-shadow:0 0 12px var(--glow)}
body.thA .dchip.on span{color:var(--neon)}
body.thA .pbtn{background:rgba(255,255,255,.04);border:1px solid var(--line);color:var(--neon);border-radius:10px}
body.thA .prow,body.thA .plrow,body.thA .cprow{border-bottom-color:rgba(255,255,255,.07)}
body.thA .sx-dd{background:rgba(6,10,18,.97);border:1px solid var(--neon);box-shadow:0 18px 40px rgba(0,0,0,.75),0 0 24px var(--glow);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}
body.thA .sx-h{color:var(--neon)}
body.thA .sx-i:hover,body.thA .sx-i.hi,body.thA .sx-c.hi{background:rgba(255,255,255,.06);box-shadow:inset 3px 0 0 var(--neon)}
body.thA .sx-n b{color:var(--neon);text-shadow:0 0 6px var(--glow)}
body.thA .sx-lg{background:#fff;border:2px solid var(--neon)}
body.thA .sx-ph{background:#0b1220;border:2px solid rgba(255,255,255,.15)}
body.thA .sx-m b{color:var(--led)}
body.thA .sx-c{background:transparent;border-color:rgba(255,255,255,.18);color:#fff}
body.thA .sx-clr{color:var(--neon)}
body.thA .tp-c b{color:var(--led);text-shadow:0 0 8px var(--ledg)}
body.thA .tp-l{color:var(--neon)}
body.thA .tp-next{border-left:3px solid var(--neon)}

/* --- accueil : le tableau de bord --- */
.acc{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.acc>.card{margin:0;padding:12px}
.acc-hero,.acc-wide{grid-column:1/-1}
.acc-t{cursor:pointer}
.acc-h{display:flex;justify-content:space-between;align-items:center;gap:6px;font-family:'Oswald',sans-serif;font-size:11px;letter-spacing:1.6px;text-transform:uppercase;color:var(--muted);margin-bottom:8px}
.acc-h em{font-style:normal;font-size:18px;line-height:1;color:var(--ice)}
.acc-h .live{margin-right:6px;font-size:9px;padding:2px 6px}
.acc-vs{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:6px;margin:4px 0 12px}
.acc-tm{display:flex;flex-direction:column;align-items:center;gap:3px;text-align:center;min-width:0}
.acc-tm img{width:54px;height:54px;object-fit:contain;background:#fff;border-radius:50%;padding:5px}
.acc-tm b{font-family:'Oswald',sans-serif;font-size:20px;letter-spacing:1px}
.acc-tm small{font-size:11px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
.acc-tm i,.acc-r i,.acc-big i:first-child{font-style:normal}
.acc-mid{text-align:center}
.acc-sc{font-family:'Oswald',sans-serif;font-size:34px;font-weight:700;display:flex;align-items:center;gap:4px}
.acc-sc i{font-style:normal;opacity:.5}
.acc-hr{font-family:'Oswald',sans-serif;font-size:30px;font-weight:700}
.acc-st{font-size:11px;color:var(--muted);margin-top:2px}
.acc-pc{display:flex;justify-content:space-between;align-items:baseline;gap:6px;margin-top:6px;font-family:'Oswald',sans-serif;font-size:18px}
.acc-lab{font-family:inherit;font-size:11px;color:var(--muted);text-align:center;font-family:-apple-system,Roboto,Arial,sans-serif}
.acc-r{display:grid;grid-template-columns:1fr auto 1fr 34px;align-items:center;gap:6px;padding:6px 0;border-bottom:1px dotted var(--line);font-size:13px}
.acc-r:last-child{border-bottom:0}
.acc-rt{display:flex;align-items:center;gap:6px;font-weight:600;min-width:0}
.acc-rt.r{justify-content:flex-end}
.acc-rt img{width:22px;height:22px;object-fit:contain}
.acc-rs{font-family:'Oswald',sans-serif;font-size:17px;font-weight:700;text-align:center;min-width:52px}
.acc-re{font-size:10px;color:var(--muted);text-align:right}
.acc-re .live{font-size:9px;padding:2px 5px}
.acc-big{display:flex;align-items:baseline;gap:4px;justify-content:center;margin:4px 0}
.acc-big img{width:34px;height:34px;object-fit:contain;align-self:center;background:#fff;border-radius:50%;padding:3px;margin-right:4px}
.acc-big b{font-family:'Oswald',sans-serif;font-size:40px;line-height:1}
.acc-big i{font-style:normal;font-family:'Oswald',sans-serif;font-size:18px;color:var(--muted)}
.acc-sub{text-align:center;font-size:12.5px;font-weight:600;line-height:1.35}
.acc-sub span{display:block;font-weight:400;font-size:11px;color:var(--muted)}
.acc-p{display:flex;align-items:center;gap:7px;padding:5px 0;border-bottom:1px dotted var(--line);font-size:12.5px;cursor:pointer}
.acc-p:last-child{border-bottom:0}
.acc-p img{width:28px;height:28px;border-radius:50%;object-fit:cover;object-position:top;background:var(--panel2)}
.acc-lg img{width:22px;height:22px;object-fit:contain;background:#fff;border-radius:50%;padding:2px}
.acc-rk{font-family:'Oswald',sans-serif;font-weight:700;width:14px;color:var(--muted)}
.acc-pn{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-weight:600}
.acc-pn small{display:block;font-weight:400;font-size:10.5px;color:var(--muted)}
.acc-p b{font-family:'Oswald',sans-serif;font-size:17px}
.acc-e{font-size:12.5px;color:var(--muted);line-height:1.5;text-align:center;padding:6px 0}
.acc-fg{display:flex;align-items:center;gap:8px}
.acc-fg b{font-family:'Oswald',sans-serif;font-size:42px;line-height:1}
.acc-fg i{font-style:normal;font-family:'Oswald',sans-serif;font-size:20px;color:var(--muted)}
.acc-fg span{font-size:13px;line-height:1.4;margin-left:6px}
.acc-fg small{color:var(--muted);font-size:11px}
body.thA .acc-h{color:var(--neon);text-shadow:0 0 6px var(--glow)}
body.thA .acc-h em{color:var(--neon)}
body.thA .acc-hero{background:radial-gradient(ellipse at 50% -10%,var(--glow),transparent 60%),radial-gradient(circle at 1px 1px,rgba(255,255,255,.06) 1px,transparent 1.4px) 0 0/5px 5px,linear-gradient(180deg,#0d1625,#04070d);border-color:var(--neon);box-shadow:0 0 26px var(--glow),inset 0 0 30px rgba(0,0,0,.7)}
body.thA .acc-hero::after{display:block;content:"";position:absolute;top:-60%;left:-40%;width:60%;height:220%;background:linear-gradient(90deg,transparent,rgba(255,255,255,.07),transparent);transform:rotate(18deg);animation:aSpot 6s ease-in-out infinite;pointer-events:none}
@keyframes aSpot{0%{transform:translateX(0) rotate(18deg)}50%{transform:translateX(200%) rotate(18deg)}100%{transform:translateX(0) rotate(18deg)}}
body.thA .acc-tm img{box-shadow:0 0 16px var(--glow);border:2px solid var(--neon)}
body.thA .acc-sc,body.thA .acc-hr,body.thA .acc-big b,body.thA .acc-fg b,body.thA .acc-rs{color:var(--led);text-shadow:0 0 8px var(--ledg),0 0 22px var(--ledg)}
body.thA .acc-sc .flap{font-size:34px}
body.thA .acc-pc span:first-child{color:var(--neon2);text-shadow:0 0 8px var(--glow2)}
body.thA .acc-pc span:last-child{color:var(--neon);text-shadow:0 0 8px var(--glow)}
body.thA .acc-r.on{background:linear-gradient(90deg,rgba(255,33,71,.12),transparent)}
body.thA .acc-p b{color:var(--led)}
body.thA .acc-rk{color:var(--neon)}
body.thA .acc-t:hover{box-shadow:0 0 20px var(--glow),0 10px 24px rgba(0,0,0,.55)}

/* --- les entrees en scene --- */
body.thA .deal>.card,body.thA .deal .acc>.card,body.thA .deal .grid>.tbtn,body.thA .deal .tiles>.tile,body.thA .deal .tprof>.tp-c,body.thA .deal>table,body.thA .deal>h2{animation:aRise .6s cubic-bezier(.2,.8,.2,1) backwards}
body.thA .deal .acc>.card:nth-child(2),body.thA .deal>.card:nth-child(2),body.thA .deal .grid>.tbtn:nth-child(2),body.thA .deal .tiles>.tile:nth-child(2),body.thA .deal .tprof>.tp-c:nth-child(2){animation-delay:.07s}
body.thA .deal .acc>.card:nth-child(3),body.thA .deal>.card:nth-child(3),body.thA .deal .grid>.tbtn:nth-child(3),body.thA .deal .tiles>.tile:nth-child(3),body.thA .deal .tprof>.tp-c:nth-child(3){animation-delay:.14s}
body.thA .deal .acc>.card:nth-child(4),body.thA .deal>.card:nth-child(4),body.thA .deal .grid>.tbtn:nth-child(4),body.thA .deal .tiles>.tile:nth-child(4){animation-delay:.21s}
body.thA .deal .acc>.card:nth-child(5),body.thA .deal>.card:nth-child(5),body.thA .deal .grid>.tbtn:nth-child(5),body.thA .deal .tiles>.tile:nth-child(5){animation-delay:.28s}
body.thA .deal .acc>.card:nth-child(6),body.thA .deal>.card:nth-child(6),body.thA .deal .grid>.tbtn:nth-child(6){animation-delay:.35s}
body.thA .deal .acc>.card:nth-child(7),body.thA .deal>.card:nth-child(7),body.thA .deal .grid>.tbtn:nth-child(7){animation-delay:.42s}
body.thA .deal .acc>.card:nth-child(8),body.thA .deal>.card:nth-child(8),body.thA .deal .grid>.tbtn:nth-child(8){animation-delay:.49s}
body.thA .deal .acc>.card:nth-child(n+9),body.thA .deal>.card:nth-child(n+9),body.thA .deal .grid>.tbtn:nth-child(n+9){animation-delay:.56s}
@keyframes aRise{0%{opacity:0;transform:translateY(22px) scale(.96);filter:brightness(2.2) blur(2px)}60%{opacity:1;filter:brightness(1.3)}100%{transform:none;filter:none}}
body.thA .deal .stamp{animation:aStamp .7s cubic-bezier(.2,1.6,.4,1) .5s backwards,aFlick 5s 1.2s infinite}
@keyframes aStamp{0%{transform:scale(2.4) rotate(-4deg);opacity:0}100%{transform:rotate(-4deg);opacity:1}}


/* --- compositions et blesses (jumbotron) --- */
body.thA .cmp{border-top-color:rgba(255,255,255,.1)}
body.thA .cmp-st.ok,body.thA .cmp-st2.ok{color:var(--vert);box-shadow:0 0 10px rgba(61,255,162,.35);text-shadow:0 0 6px rgba(61,255,162,.6)}
body.thA .cmp-st.pr,body.thA .cmp-st2.pr{color:var(--led);box-shadow:0 0 10px var(--ledg)}
body.thA .cmp-st.mi{color:var(--neon);box-shadow:0 0 10px var(--glow)}
body.thA .cmp-eq{background:rgba(0,0,0,.35);border-color:var(--line)}
body.thA .cmp-h img{border:2px solid var(--neon)}
body.thA .cmp-gt{color:var(--neon)}
body.thA .cmp-p{background:rgba(255,255,255,.04);border-color:rgba(255,255,255,.12);color:var(--fg);transition:box-shadow .2s,border-color .2s}
body.thA .cmp-p:hover{border-color:var(--neon);box-shadow:0 0 10px var(--glow)}
body.thA .cmp-p i{background:#000;color:var(--led);border:1px solid rgba(255,207,58,.35);text-shadow:0 0 5px var(--ledg)}
body.thA .cmp-p.tg{border-color:var(--neon);box-shadow:0 0 8px var(--glow)}
body.thA .cmp-s{background:rgba(255,33,71,.1);color:#ff8aa0;border-color:rgba(255,33,71,.5)}
body.thA .cmp-a{border-bottom-color:rgba(255,255,255,.07)}
body.thA .cmp.on-anim .cmp-p{animation:aRise .4s backwards}

/* ================= MENU LATERAL + onglets defilants ================= */
.tabs,body.thA .tabs{overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch;scroll-snap-type:x proximity}
.tabs::-webkit-scrollbar{display:none}
.tabs button,body.thA .tabs button{flex:1 0 auto;padding:10px 11px;white-space:nowrap;scroll-snap-align:center}
/* barre du haut */
body.notabs .tabs{display:none!important}
.topbar{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:10px;margin:-14px -14px 12px;padding:10px 14px;padding-top:calc(10px + env(safe-area-inset-top,0px));background:linear-gradient(180deg,rgba(4,7,13,.97),rgba(4,7,13,.88));border-bottom:1px solid rgba(255,255,255,.07);box-shadow:0 8px 20px -10px rgba(0,0,0,.9);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}
.menub{flex:0 0 auto;display:flex;align-items:center;gap:9px;padding:9px 15px 9px 12px;border-radius:999px;border:1px solid var(--neon);background:rgba(255,255,255,.03);color:#fff;font-family:'Oswald',sans-serif;font-size:14px;letter-spacing:1.5px;text-transform:uppercase;box-shadow:0 0 14px var(--glow);cursor:pointer;transition:transform .15s}
.menub:active{transform:scale(.95)}
.menub .hb{display:flex;flex-direction:column;gap:4px}
.menub .hb i{display:block;width:17px;height:2px;border-radius:2px;background:var(--neon);box-shadow:0 0 6px var(--glow);transition:transform .25s,opacity .25s}
body.drwon .menub .hb i:nth-child(1){transform:translateY(6px) rotate(45deg)}body.drwon .menub .hb i:nth-child(2){opacity:0}body.drwon .menub .hb i:nth-child(3){transform:translateY(-6px) rotate(-45deg)}
.menub b{font-weight:600}
.tb-loc{flex:1;min-width:0;display:flex;align-items:baseline;gap:7px;font-family:'Oswald',sans-serif;font-size:15px;letter-spacing:.8px;text-transform:uppercase;white-space:nowrap;overflow:hidden}
.tb-loc b{color:var(--neon);text-shadow:0 0 8px var(--glow)}
.tb-loc i{font-style:normal;color:var(--muted)}
.tb-loc span{color:#fff;overflow:hidden;text-overflow:ellipsis}
.tb-sx,body.thA .tb-sx{position:static;flex:1 1 auto;min-width:0;display:flex;align-items:center;gap:0;margin:0;height:42px;border-radius:999px;border:1px solid rgba(255,255,255,.16);background:#05080f;transition:border-color .25s,box-shadow .25s}
.tb-sx:focus-within{border-color:var(--neon);box-shadow:0 0 16px var(--glow)}
.tb-sx input,body.thA .tb-sx input{flex:1;min-width:0;height:100%;padding:0 4px 0 16px;border:0;border-radius:999px;background:transparent;box-shadow:none;color:#fff;font-size:14.5px;text-overflow:ellipsis}
.tb-sx input:focus,body.thA .tb-sx input:focus{outline:0;border:0;box-shadow:none}
.tb-sx input::placeholder,body.thA .tb-sx input::placeholder{color:rgba(255,255,255,.4)}
.tb-lp{flex:0 0 auto;width:40px;height:40px;margin-right:1px;border:0;border-radius:50%;background:transparent;color:#fff;font-size:16px;cursor:pointer}
.tb-sx .sx-dd{left:10px;right:10px;top:calc(100% + 4px);max-height:min(70vh,520px)}
@media (max-width:759px){.tb-loc{display:none}.menub{padding:9px 12px 9px 11px}}
.lvhd{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:6px 10px}
.lvhd>.score{display:flex;align-items:center;flex-wrap:nowrap;white-space:nowrap;min-width:0}
.lvhd>:last-child{margin-left:auto;white-space:nowrap}
@media (max-width:430px){.lvhd>.score{font-size:20px}body.thA .lvhd .slogo{width:28px;height:28px}body.thA .lvhd .flap{padding:0 6px}}
.drwo{position:fixed;inset:0;z-index:70;background:rgba(0,0,0,.55);opacity:0;pointer-events:none;transition:opacity .25s;-webkit-backdrop-filter:blur(2px);backdrop-filter:blur(2px)}
body.drwon .drwo{opacity:1;pointer-events:auto}
.drw{position:fixed;top:0;bottom:0;left:0;z-index:80;width:min(86vw,350px);overflow-y:auto;overscroll-behavior:contain;background:linear-gradient(180deg,#0b1320,#05080e);border-right:1px solid var(--neon);box-shadow:8px 0 40px rgba(0,0,0,.7),0 0 24px var(--glow);transform:translateX(-105%);transition:transform .3s cubic-bezier(.2,.8,.2,1);padding:0 12px calc(20px + env(safe-area-inset-bottom,0px));color:var(--fg)}
body.drwon .drw{transform:translateX(0)}
body.drwon{overflow:hidden}
.drw-top{position:sticky;top:0;z-index:2;display:flex;justify-content:space-between;align-items:center;padding:14px 2px 10px;background:linear-gradient(180deg,#0b1320 75%,rgba(11,19,32,0))}
.drw-top b{font-family:'Oswald',sans-serif;font-size:20px;letter-spacing:3px;text-transform:uppercase;color:var(--neon);text-shadow:0 0 10px var(--glow)}
.drw-x{width:38px;height:38px;border-radius:50%;border:1px solid var(--line);background:transparent;color:#fff;font-size:16px;cursor:pointer}
.drw-lg{display:flex;gap:6px;margin-bottom:10px}
.drw-lg button{flex:1;padding:9px 4px;border-radius:10px;border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.03);color:var(--muted);font-family:'Oswald',sans-serif;font-size:15px;letter-spacing:1px;cursor:pointer}
.drw-lg button.on{color:#07101c;background:var(--neon);border-color:var(--neon);box-shadow:0 0 14px var(--glow)}
.drw-sr{display:flex;align-items:center;gap:8px;width:100%;padding:11px 12px;margin-bottom:10px;border-radius:12px;border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.04);color:var(--muted);font-size:14px;text-align:left;cursor:pointer}
.drw-s{border-bottom:1px solid rgba(255,255,255,.06)}
.drw-r{display:flex;align-items:stretch}
.drw-go{flex:1;display:flex;align-items:center;gap:10px;padding:13px 6px;border:0;background:transparent;color:var(--fg);font-size:15.5px;text-align:left;cursor:pointer}
.drw-ic{flex:0 0 26px;text-align:center;font-size:17px;opacity:.9}
.drw-s.cur .drw-go{color:var(--neon);text-shadow:0 0 8px var(--glow)}
.drw-s.cur{box-shadow:inset 3px 0 0 var(--neon)}
.drw-nb{font-style:normal;font-family:'Oswald',sans-serif;font-size:12px;padding:1px 8px;border-radius:999px;background:rgba(255,255,255,.08);color:var(--muted)}
.drw-live{display:inline-block;width:8px;height:8px;border-radius:50%;background:#ff2147;box-shadow:0 0 8px #ff2147;animation:pulse 1.3s infinite}
.drw-ex{flex:0 0 46px;border:0;border-left:1px solid rgba(255,255,255,.06);background:transparent;color:var(--neon);font-size:16px;cursor:pointer}
.drw-sub{padding:2px 0 10px 8px;animation:drwIn .25s ease}
@keyframes drwIn{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}
.drw-h{margin:10px 0 4px;font-family:'Oswald',sans-serif;font-size:11px;letter-spacing:1.2px;text-transform:uppercase;color:var(--muted)}
.drw-i{display:flex;justify-content:space-between;align-items:center;gap:8px;width:100%;padding:9px 10px;margin:3px 0;border-radius:10px;border:1px solid rgba(255,255,255,.06);background:rgba(255,255,255,.03);color:var(--fg);font-size:14px;text-align:left;cursor:pointer;flex-wrap:wrap}
.drw-i b{font-family:'Oswald',sans-serif;color:var(--led);font-size:15px}
.drw-i small{color:var(--muted);font-size:11.5px}
.drw-mt{display:flex;align-items:center;gap:6px;font-family:'Oswald',sans-serif;font-size:15px;letter-spacing:.5px}
.drw-mt em{font-style:normal;color:var(--led);padding:0 4px}
.drw-mt img,.drw-tm img{width:20px;height:20px;object-fit:contain}
.drw-nl{font-style:normal;font-size:9px;width:20px;height:20px;display:inline-flex;align-items:center;justify-content:center;border-radius:50%;background:rgba(255,255,255,.1)}
.drw-i>small{flex-basis:100%}
.drw-gr{display:grid;grid-template-columns:1fr 1fr;gap:5px}
.drw-tm{display:flex;align-items:center;gap:7px;padding:8px;border-radius:10px;border:1px solid rgba(255,255,255,.06);background:rgba(255,255,255,.03);color:var(--fg);font-size:12.5px;text-align:left;cursor:pointer;min-width:0}
.drw-tm span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.drw-e{padding:8px 4px;color:var(--muted);font-size:13px}
.drw-f{margin-top:16px;text-align:center;font-size:11px;color:var(--muted);letter-spacing:1px}
.drw-flash{animation:drwFlash 1.8s ease}
@keyframes drwFlash{0%,100%{box-shadow:none}20%,60%{box-shadow:0 0 0 2px var(--neon),0 0 24px var(--glow)}}
/* chances d'un joueur dans sa fiche */
.chs{margin-bottom:12px}
.chs-m{font-family:'Oswald',sans-serif;font-size:14px;letter-spacing:.5px;color:var(--muted);margin:-4px 0 8px}
.chs-g{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:8px}
.chs-t{text-align:center;padding:9px 2px 7px;border-radius:12px;border:1px solid rgba(255,255,255,.08);background:rgba(255,255,255,.03)}
.chs-t b{font-family:'Oswald',sans-serif;font-size:26px;line-height:1;color:var(--fg)}
.chs-t i{font-style:normal;font-family:'Oswald',sans-serif;font-size:14px;color:var(--muted)}
.chs-t span{display:block;margin-top:4px;font-size:10.5px;letter-spacing:.6px;text-transform:uppercase;color:var(--muted)}
.chs-t.hi{border-color:var(--led);box-shadow:0 0 14px var(--ledg)}
.chs-t.hi b{color:var(--led);text-shadow:0 0 10px var(--ledg)}
.fiablink{margin-top:14px}

/* ================= VERSION PC (grand ecran) ================= */
@media (min-width:1100px){
body.thA{padding-left:310px}
.drw{transform:none!important;width:310px;padding-top:0}
.drwo{display:none!important}
body.drwon{overflow:auto}
.drw-x,.menub{display:none!important}
.wrap{max-width:1120px;padding:14px 28px 40px}
.topbar{margin:-14px -28px 14px;padding:12px 28px}
.tb-loc{font-size:17px}
.tb-sx,body.thA .tb-sx{flex:0 1 460px;position:relative}
.tb-sx .sx-dd{left:0;right:0}
#content.v-matchs,#kc.v-matchs,#content.v-live,#kc.v-live,#content.v-fiab,#kc.v-fiab{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;align-items:start}
#content.v-matchs>*,#kc.v-matchs>*,#content.v-live>*,#kc.v-live>*,#content.v-fiab>*,#kc.v-fiab>*{margin-top:0;margin-bottom:0}
#content.v-matchs>:not(.card),#kc.v-matchs>:not(.card),#content.v-live>:not(.card),#kc.v-live>:not(.card),#content.v-fiab>:not(.card),#kc.v-fiab>:not(.card){grid-column:1/-1}
#kc.v-matchs>.fiablink,#content.v-matchs>.fiablink{grid-column:1/-1}
.acc{grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.acc-wide{grid-column:span 2}
.acc-hero{grid-column:1/-1}
.chs-t b{font-size:32px}
}
@media (min-width:1500px){
.wrap{max-width:1280px}
#content.v-matchs,#kc.v-matchs,#content.v-live,#kc.v-live{grid-template-columns:repeat(3,minmax(0,1fr))}
}
@media (prefers-reduced-motion:reduce){body.thA::before,body.thA header,body.thA header::before,body.thA header::after,body.thA h1,body.thA .lsw button.on::after,body.thA .bar::after,body.thA .live,body.thA .card.islive,body.thA .card.islive::before,body.thA .stamp,body.thA .acc-hero::after,body.thA h2::before,body.thA .flap.chg,body.thA .card.flash,body.thA .card.flash::after,body.thA .butbanner{animation:none!important}
body.thA .deal>.card,body.thA .deal .acc>.card,body.thA .deal .grid>.tbtn,body.thA .deal .tiles>.tile,body.thA .deal .tprof>.tp-c,body.thA .deal>table,body.thA .deal>h2,body.thA .deal .stamp{animation:none!important}}
'''
