# -*- coding: utf-8 -*-
# ================== LE STYLE PROPRE AU FOOT ==================
# Le reste (cartes, boutons, listes, tableaux) est commun avec le hockey : cartes.py, vues.py et design.py.
CSS = r"""
/* ---------- le foot ---------- */
.ctag{display:inline-block;padding:1px 9px;border-radius:99px;background:var(--panel2);color:var(--fg2);font-size:15px;font-weight:700;white-space:nowrap;vertical-align:baseline}.fr3{display:none}
.nl{display:inline-grid;place-items:center;flex:none;width:30px;height:30px;border-radius:50%;background:var(--panel2);color:var(--fg2);font-style:normal;font-size:15px;font-weight:800;line-height:1;overflow:hidden;vertical-align:middle}.wt .nl{width:26px;height:26px}
.slogo{width:30px;height:30px;object-fit:contain;vertical-align:middle}.warn{color:var(--warn);font-weight:700}.okc{color:var(--ok)}
.rc{display:inline-block;flex:none;width:13px;height:18px;border-radius:2px;background:#d3232f;vertical-align:-2px}
/* la forme : V N D */
.f5{display:inline-flex;gap:4px;vertical-align:middle}.f5 i,.fr{display:inline-grid;place-items:center;width:25px;height:25px;border-radius:6px;background:#5b6675;color:#fff;font-style:normal;font-size:15px;font-weight:800;line-height:1}.f5 .V,.fr.V{background:#0d7a45}.f5 .D,.fr.D{background:#c3202e}.fr.eu,.fr.cn{box-shadow:0 0 0 2px #fff,0 0 0 4px var(--jau)}
.fo{display:flex;align-items:center;flex-wrap:wrap;gap:7px;margin:9px 0;font-size:16px}.fo b{flex:0 0 100%}.ffo{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;margin:0 0 14px;color:var(--muted);font-size:16px}
/* la composition, sur la pelouse */
.pitch{display:flex;flex-direction:column;gap:12px;margin:10px 0 16px;padding:16px 6px;border-radius:14px;background:repeating-linear-gradient(#4f9f49 0 34px,#479441 34px 68px);box-shadow:inset 0 0 0 2px #ffffffb0}.ln{display:flex;justify-content:space-around;gap:4px}
.pp{display:flex;flex-direction:column;align-items:center;flex:1 1 auto;min-width:0;padding:0;color:#fff;font-size:15px;font-weight:700;line-height:1.1;text-align:center;letter-spacing:-.025em;text-shadow:0 1px 2px #0f3a16,0 0 1px #0f3a16;cursor:pointer}.pp i{display:grid;place-items:center;flex:none;width:44px;height:44px;overflow:hidden;border:2px solid #fff;margin-bottom:3px;border-radius:50%;background:#fff;color:#0f1b2d;font-style:normal;font-size:16px;font-weight:800;text-shadow:none}.pp u{max-width:100%;padding:0 2px;text-decoration:none;overflow-wrap:anywhere}.pitch.a .pp i{border-color:#12171c;background:#12171c;color:#fff}.pp i img{display:block;width:100%;height:100%;object-fit:cover;object-position:50% 12%;background:#dfe7ec}
.cmp-h{font-size:19px}.cmp-h .slogo,.cmp-h img{width:30px;height:30px}.cmp-gt{margin-top:14px;font-size:17px;font-weight:800;letter-spacing:0;text-transform:none;color:var(--fg)}.cmp-st2{font-size:15px}.cmp-st2.pr{background:#fbeecb;color:#7a4b00}
.absl{margin-top:2px}.ab1{padding:10px 0;border-bottom:1px solid var(--line);font-size:17px;cursor:pointer}.ab1:last-child{border-bottom:0}.ab1 small{display:block;margin-top:2px;color:var(--bad);font-size:16px}
/* classement */
.tblw{margin:14px 0 0;overflow-x:auto;border-radius:16px}.stand{font-size:17px}.stand td{padding:10px 5px}.stand td.t{display:table-cell;width:60%;white-space:normal;line-height:1.15}.stand td.t img,.stand td.t .nl{margin-right:9px;vertical-align:middle}.stand td.t img{width:26px;height:26px}.stand tr[data-team],.parc tr[data-goto]{cursor:pointer}.stand .rkm,.stand tr:nth-child(-n+4) .rkm{background:none;color:var(--fg)}
.z-ldc,.z-q8,.zt.z-v,.zt.z-c{--zc:#1f5fbf}.z-ldcq{--zc:#7aa7e6}.z-lde{--zc:#e09a12}.z-conf,.z-kob{--zc:#17a35c}.z-bar{--zc:#e07b39}.z-rel,.z-elim{--zc:#d0202e}.stand tr[class^=z-] td:first-child{box-shadow:inset 5px 0 0 var(--zc,transparent)}
.zleg{display:flex;flex-wrap:wrap;gap:8px 16px;margin:14px 0;font-size:16px;color:var(--fg2)}.zleg i{display:inline-block;width:13px;height:13px;margin-right:7px;border-radius:4px;vertical-align:-1px;background:var(--zc,#8a97a5)}.zt{font-weight:700}
@media (max-width:480px){.stand .fo5,.stand tr>:nth-child(4),.stand tr>:nth-child(5),.stand tr>:nth-child(6){display:none}}
/* le tableau de la coupe */
.tab-t{padding:6px 14px 8px!important}.tab-h{display:flex;align-items:baseline;justify-content:space-between;gap:10px;min-height:44px;padding-top:12px}summary.tab-h{cursor:pointer;list-style:none}.tab-h small{color:var(--muted);font-weight:500}
.tab-m{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:8px;width:100%;min-height:58px;padding:7px 0;border:0;border-top:1px solid var(--line);background:none;color:var(--fg);font-size:17px;text-align:left}.tab-e{display:flex;align-items:center;gap:8px;min-width:0}.tab-e>span{min-width:0;overflow-wrap:anywhere;line-height:1.15}.tab-e.r{justify-content:flex-end;text-align:right}.tab-e.w{font-weight:800}.tab-e.l{color:var(--muted)}.tab-s{text-align:center;white-space:nowrap}.tab-s b{display:block;font:900 24px/1 var(--ft)}.tab-s small{display:block;font-size:15px}
/* prochains matchs et derniers resultats d'une equipe */
.nxr{display:grid;grid-template-columns:78px minmax(0,1fr) auto;align-items:center;gap:10px;width:100%;min-height:56px;padding:8px 0;border:0;border-bottom:1px solid var(--line);background:none;color:var(--fg);font-size:17px;line-height:1.25;text-align:left}.nxr:last-child{border-bottom:0}.nxr>span:first-child{color:var(--fg2);font-size:16px}.nxr>span:last-child{text-align:right}.nxr .tm{font-size:16px}.nxr img,.nxr .nl{margin:0 7px 0 4px}.nxr[data-goto]{cursor:pointer}.nxr .ctag{margin-top:3px;font-size:15px}.nxr small{display:block}.cmpr{grid-template-columns:minmax(0,1fr) auto}.cmpr>span:first-child{display:none}.cmpr.on{font-weight:700}
.chs-m{margin-bottom:12px;color:var(--fg2);font-size:17px;cursor:pointer}.chs-m b{display:block;color:var(--fg);font-size:20px}.parc{margin-top:14px}
/* risques d'un match */
.rq-ctx{display:block;margin:12px 0;font-size:16px;line-height:1.5}.rq-ctx>b{display:flex;align-items:center;gap:8px;margin-bottom:3px;font-size:18px}
.rq-jt{display:flex;flex-wrap:wrap;align-items:center;gap:7px;margin-top:14px}.rq-jt b{flex:0 0 100%;font-size:18px}.rq-m{padding:4px 11px;border-radius:99px;background:var(--panel2);font-size:16px;font-weight:700;color:var(--fg2)}.rq-m.up,.rq-jw .up,.rq-jl b.up{color:var(--ok)}.rq-m.dn,.rq-jw .dn,.rq-jl b.dn{color:var(--bad)}
.rq-jw,.rq-jl{display:flex;flex-direction:column;gap:3px;margin:8px 0 0;font-size:16px}.rq-jw i,.rq-jl>i{color:var(--muted);font-style:normal}.rq-jl .pl{font-weight:700;cursor:pointer}
.fpv-t{width:100%;margin:12px 0;border-collapse:collapse;font-size:17px}.fpv-t th{padding:4px 0;color:var(--muted);font-weight:600;text-align:right}.fpv-t td{padding:8px 0;border-top:1px solid var(--line);text-align:right}.fpv-t td:first-child{text-align:left}.fpv-t .s td{padding-top:16px;border:0;font-weight:800}
/* match a elimination, photo, pronos entre amis, guide */
.fq{margin-top:18px}.fq .mva{line-height:1.5}.mfa{display:flex;flex-wrap:wrap;align-items:center;gap:4px 16px}.fcr{display:inline-flex;align-items:center;min-height:44px;color:var(--fg2);font-size:15px}
.pzlg{margin:22px 0 10px;font:900 26px/1 var(--ft);text-transform:uppercase}.w3{grid-template-columns:repeat(3,minmax(0,1fr))}.manq{margin-top:10px}
.fgd dl{margin:0}.fgd dt{margin-top:20px;font:900 26px/1 var(--ft);text-transform:uppercase}.fgd dd{margin:12px 0 0;font-size:17px;line-height:1.5;color:var(--fg2)}.fgd b,.fgd .k{color:var(--fg);font-weight:700}.fgd .k{font-size:18px}
"""
