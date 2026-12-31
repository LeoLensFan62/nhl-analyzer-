# -*- coding: utf-8 -*-
"""Bas de page (toutes les pages) et page /mentions : mentions legales, vie privee, cookies, droits d'auteur.
Un seul fichier pour le hockey et le foot.
Contact : variable d'environnement MENTIONS_CONTACT (adresse e-mail ou lien https), facultative.
Si le site change (nouvelle donnee gardee, nouvel hebergeur, publicite...), ce texte doit changer aussi."""
import html, os
from datetime import datetime, timezone

try: import demandes as _dm
except ImportError: _dm = None

DEBUT = 2026                      # annee de mise en ligne
MAJ = "31 décembre 2026"          # a changer quand le texte change
AUTEUR = "xLeo62"

def annees():
    a = datetime.now(timezone.utc).year
    return str(DEBUT) if a <= DEBUT else "%d-%d" % (DEBUT, a)

def contact():
    """Le contact affiche : un lien si MENTIONS_CONTACT est rempli, sinon une phrase."""
    c = (os.environ.get("MENTIONS_CONTACT") or "").strip()
    e = html.escape(c, quote=True)
    if c.startswith("https://"): return '<a href="%s" rel="noopener">%s</a>' % (e, e)
    if "@" in c and " " not in c and ":" not in c: return '<a href="mailto:%s">%s</a>' % (e, e)
    if _dm is not None: return '<a href="/demande">écrire à l’admin sur le site</a>'
    return "adresse-toi directement à " + AUTEUR + ", la personne qui gère le site"

CSS = r'''
.ml-pied{margin:14px 0 8px;padding:16px 4px 4px;border-top:1px solid var(--line);text-align:center;font-size:16px;line-height:1.55;color:var(--fg2)}
.ml-pied p{margin:0 0 6px}.ml-pied nav{display:flex;flex-wrap:wrap;justify-content:center;gap:0;max-width:300px;margin:2px auto 6px}@media (min-width:480px){.ml-pied nav{max-width:none}}
.ml-pied nav a{display:inline-flex;align-items:center;min-height:44px;padding:0 6px;color:var(--acc2);font-size:16px;text-decoration:underline;text-underline-offset:3px}
.ml-pied a[href^="tel"]{color:inherit;white-space:nowrap}
'''

def pied(foot=False):
    u = "/mentions?foot" if foot else "/mentions"
    dm = '<a class="ml-dm" href="/demande%s">Une question ? Demande à l’admin</a>' % ("?foot" if foot else "") if _dm is not None else ""
    return ('<footer class="ml-pied">' + dm + '<p><b>Jeux d’argent interdits aux moins de 18 ans.</b> Besoin d’aide ? Joueurs Info Service : '
            '<a href="tel:0974751313">09 74 75 13 13</a> (appel non surtaxé)</p>'
            '<nav aria-label="Informations légales"><a href="%s#mentions">Mentions légales</a><a href="%s#vie">Vie privée</a><a href="%s#cookies">Cookies</a><a href="%s#droits">Droits d’auteur</a></nav>'
            '<p>Site indépendant, sans lien avec les ligues, les clubs ni les sites de paris.</p>'
            '<p>© %s PépiStat, by %s. Tous droits réservés.</p></footer>') % (u, u, u, u, annees(), AUTEUR)

def avec_pied(page, foot=False):
    """Ajoute le bas de page juste apres la ligne « Estimations », donc sous toutes les vues."""
    i = page.index("</div>", page.index('<div class="foot')) + 6
    return page[:i] + "\n" + pied(foot) + page[i:]

try:
    from cartes import POLICES as _POL
except ImportError: _POL = ""
_STYLE = r'''
:root{color-scheme:light}*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:linear-gradient(#fff 0 7px,#f7c62f 7px) 0 0/100% 13px no-repeat #e3edf4;padding-top:13px;color:#0f1b2d;font:16px/1.6 "Sofia Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:720px;margin:0 auto;padding:14px 16px calc(40px + env(safe-area-inset-bottom))}
a{color:#1a4a99;text-underline-offset:3px;overflow-wrap:anywhere}
.r{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border:1px solid #0f1b2d66;border-radius:12px;background:#fff;color:#0f1b2d;text-decoration:none;font-weight:600;font-size:16px}
h1{font:900 36px/.95 "Sofia Titre","Arial Narrow",sans-serif;text-transform:uppercase;margin:20px 0 4px}h2{font:900 27px/1 "Sofia Titre","Arial Narrow",sans-serif;text-transform:uppercase;margin:0 0 10px}h3{font-size:16px;margin:18px 0 4px}
.m{color:#3f4e61;font-size:16px;margin:0 0 12px}
nav{display:flex;flex-wrap:wrap;gap:0 18px;margin-bottom:10px}nav a{display:inline-flex;align-items:center;min-height:44px}
section{background:#fff;border:1px solid #0f1b2d24;border-radius:16px;padding:18px 16px;margin:0 0 14px;scroll-margin-top:10px}
p{margin:0 0 10px}ul{margin:0 0 10px;padding-left:20px}li{margin:0 0 6px}address{font-style:normal;margin:0 0 10px}
section>:last-child{margin-bottom:0}
'''

def page(foot=False, ia=False):
    h = '''<section id="mentions"><h2>Mentions légales</h2>
<h3>Qui fait ce site</h3><p>PépiStat est un site personnel, créé et géré par <b>@A</b>, à titre non professionnel. Comme la loi le permet à un particulier (article 1-1, II, de la loi n° 2004-575 du 21 juin 2004), son identité n’est pas affichée ici.</p>
<p>Responsable de la publication : @A.</p>
<p>Contact : @C.</p>
<h3>Qui héberge le site</h3><address><b>Render Services, Inc.</b><br>525 Brannan Street, Suite 300, San Francisco, CA 94107, États-Unis<br>Téléphone : +1 415 319 8186<br><a href="https://render.com" rel="noopener">render.com</a></address>
<h3>Qui garde la base de données</h3><address><b>Neon</b>, service de Databricks, Inc.<br>One Sansome Street, Suite 2900, San Francisco, CA 94104, États-Unis<br><a href="https://neon.com" rel="noopener">neon.com</a></address>
<h3>Ce que le site fait, et ne fait pas</h3><ul><li>Il donne des statistiques et des estimations, pour information.</li><li>Il ne prend aucun pari et ne reçoit aucun argent.</li><li>Il n’affiche aucune publicité et n’est payé par aucun site de paris.</li></ul></section>

<section id="jeu"><h2>Paris et jeux d’argent</h2>
<p><b>Les jeux d’argent sont interdits aux moins de 18 ans.</b></p>
<p>Un pourcentage n’est jamais une certitude, et un prono n’est pas une promesse de gain. Les cotes affichées peuvent être estimées, ou avoir changé depuis : vérifie toujours sur le site de paris. Chaque personne décide seule de ses paris et reste responsable de son argent.</p>
<p>Jouer comporte des risques : endettement, isolement, dépendance. Pour être aidé : <b>Joueurs Info Service</b>, <a href="tel:0974751313">09 74 75 13 13</a> (appel non surtaxé) ou <a href="https://www.joueurs-info-service.fr" rel="noopener">joueurs-info-service.fr</a>.</p></section>

<section id="vie"><h2>Vie privée</h2>
<p>Tu peux lire presque tout le site sans compte. Le site ne demande ni ton nom, ni ton e-mail, ni ton téléphone, et ne vend aucune donnée.</p>
<h3>Si tu crées un compte</h3><ul><li>Ton pseudo et ton mot de passe. Le mot de passe est transformé avant d’être gardé : personne ne peut le lire.</li><li>Les dates de création, de dernière connexion et de dernière visite, le nombre de connexions et le type d’appareil (par exemple « Android · Chrome »).</li><li>Tes pronos et tes points. Ton pseudo et tes points sont visibles dans le classement entre amis.</li><li>Ton carnet de paris et ton budget du mois, si tu les utilises. Sur le site, ils ne sont montrés qu’à toi.</li></ul><p>@A, qui gère le site, peut voir l’activité des comptes (connexions, type d’appareil, pronos), mais jamais ton mot de passe.</p>
<h3>Si tu écris à l’admin</h3><p>Le site garde ton message, le prénom ou le pseudo que tu donnes et les réponses. Seuls toi et l’admin pouvez les lire. Sans compte, la conversation est liée à ton téléphone par un code secret. Tu peux l’effacer quand tu veux ; sinon elle disparaît après un an sans nouveau message.</p>
<h3>Si tu actives les alertes</h3><p>Le site garde une adresse technique donnée par ton navigateur, la liste des joueurs que tu suis, les paris de tes tickets en cours et tes réglages, dont l’heure et les sports de ton rendez-vous du soir. Un ticket terminé est effacé. Elle sert aussi à te prévenir d’une réponse de l’admin, si tu le demandes. Le réveil de ton téléphone passe par Google, Mozilla, Apple ou Microsoft, selon ton navigateur ; il ne contient pas le texte de l’alerte.</p>
<h3>Pour tout le monde</h3><ul><li>Le site compte les visites par jour, sans savoir qui vient.</li><li>Ton adresse IP sert quelques instants à bloquer les abus. Le site ne l’enregistre pas ; l’hébergeur peut garder ses propres journaux techniques.</li><li>Les photos et les logos viennent directement de la NHL, de la KHL, de la Liiga, de la Ligue Magnus (logos), d’ESPN (NBA, tennis et foot) et de Wikimedia : ces sites voient donc ton adresse IP, comme si tu les visitais.</li></ul>
<h3>Si tu poses une question au site</h3><p>@I Tes dernières questions restent dans ton navigateur, le temps de ta visite. Si tu demandes quand jouent « mes joueurs », la liste de ceux que tu suis part avec la question, seulement pour y répondre.</p>
<h3>Si tu envoies un ticket à un pote</h3><p>Le site garde les paris de ce ticket (joueurs, matchs, cotes et mise), sans ton nom. Toute personne qui a le lien peut le voir. Le message, lui, passe par l’application que tu choisis : WhatsApp, SMS ou une autre.</p>
<h3>Pourquoi, où et combien de temps</h3><p>Ces données servent seulement à faire marcher ton compte, tes pronos, ton carnet, tes alertes et tes envois, parce que tu l’as demandé. Elles sont gardées chez Render et Neon, deux entreprises américaines.</p>
<ul><li>Le compte, les pronos et le carnet : jusqu’à la suppression du compte.</li><li>Les alertes : jusqu’à ce que tu les coupes.</li><li>Les tickets envoyés : 60 jours.</li><li>Les copies de sauvegarde sont remplacées par les suivantes. Une donnée effacée peut donc y rester un moment.</li></ul>
<h3>Tes droits</h3><p>Tu peux demander à voir, corriger ou effacer tes données, ou t’opposer à leur utilisation. Pour cela : @C.</p>
<p>Si la réponse ne te convient pas, tu peux écrire à la CNIL : <a href="https://www.cnil.fr/fr/plaintes" rel="noopener">cnil.fr</a>.</p></section>

<section id="cookies"><h2>Cookies</h2>
<p>Le site n’a aucun cookie de publicité ni de suivi. C’est pour cela qu’il ne te demande pas d’accepter.</p>
<ul><li><b>sid</b> (hockey) et <b>fsid</b> (foot) : ils gardent ton compte ouvert, 30 jours au plus. Ils n’existent que si tu te connectes.</li><li>Ton téléphone garde aussi quelques réglages : dernière ligue ouverte, dernières recherches, joueurs suivis, carnet, tickets pour de faux, liens des tickets que tu as envoyés, code de ta conversation avec l’admin. Tu peux tout effacer dans les réglages de ton navigateur.</li></ul></section>

<section id="droits"><h2>Droits d’auteur</h2>
<p>© @Y @A. Tous droits réservés. Le nom, les textes, la présentation et les calculs propres au site ne peuvent pas être copiés sans accord.</p>
<p>Les noms, logos, marques et photos des ligues, des clubs et des joueurs appartiennent à leurs propriétaires. Ils servent seulement à reconnaître les équipes et les joueurs.</p>
<ul><li>Données de hockey : NHL, KHL, Liiga et site officiel de la Ligue Magnus.</li><li>Données de basket (NBA) : ESPN.</li><li>Données de foot : ESPN.</li><li>Données de tennis : ESPN, classements mondiaux de l’ATP et de la WTA, calendriers de Wikipédia.</li><li>Photos de foot : Wikipédia et Wikimedia Commons, recadrées, chacune sous sa licence. <a href="/foot/photos">Voir les auteurs</a>.</li><li>Certaines cotes : pages publiques d’Unibet.</li><li>Police de caractères : <a href="/police-licence.txt">Sofia Sans</a>, licence libre SIL OFL.</li></ul>
<p>Le site est indépendant : il n’est ni créé, ni approuvé, ni payé par ces ligues, ces clubs ou ces entreprises.</p>
<p>Une photo ou un contenu t’appartient et tu veux le faire retirer ? Voici le contact : @C.</p></section>'''
    h = h.replace("@I", "Le site lit ta question et te répond avec ses propres chiffres. Quand il ne sait pas répondre, une IA l’aide : Claude, de la société Anthropic, aux États-Unis. Elle reçoit ta question, les deux précédentes et les chiffres du site, mais ni ton pseudo, ni ton adresse IP. N’écris donc rien de personnel. Le site ne garde pas tes questions ; Anthropic peut les garder un temps, selon ses propres règles." if ia
                  else "Le site lit ta question, te répond, puis l’oublie : il ne la garde pas et ne l’envoie à personne.")
    h = h.replace("@A", AUTEUR).replace("@Y", annees()).replace("@C", contact().replace('"/demande"', '"/demande?foot"') if foot else contact())
    r = '<a class="r" href="%s">← Retour au %s</a>' % (("/foot/", "foot") if foot else ("/", "hockey"))
    return ('<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
            '<meta name="theme-color" content="#e3edf4"><title>Mentions légales et vie privée</title><link rel="icon" href="/icone-192.png?v=3" type="image/png"><style>' + _POL + _STYLE + '</style></head><body><main>'
            + r + '<h1>Mentions légales et vie privée</h1><p class="m">Mis à jour le ' + MAJ + '</p>'
            '<nav aria-label="Sommaire"><a href="#mentions">Mentions légales</a><a href="#jeu">Paris</a><a href="#vie">Vie privée</a><a href="#cookies">Cookies</a><a href="#droits">Droits d’auteur</a></nav>'
            + h + r + '</main></body></html>').replace("#e3edf4", "#a9d793" if foot else "#e3edf4")      # glace au hockey, pelouse au foot
