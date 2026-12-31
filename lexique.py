# -*- coding: utf-8 -*-
# =====================================================================
#  LES MOTS ET L'AIDE  -  « c'est quoi une cote ? », « comment je fais un ticket ? »
#
#  1. Les mots des paris et du sport, expliques en deux phrases.
#  2. L'aide du site : ou toucher, quoi faire.
#  3. Les reponses importantes : jeu qui fait du mal, moins de 18 ans, combien miser.
#  Pour changer un texte : c'est ici, rien d'autre a toucher. Utilise par reponses.py.
# =====================================================================
import math, re

def _r(t, d=(), a=(), s=(), **k):
    r = {"ok": True, "t": t}
    if d: r["d"] = [d] if isinstance(d, str) else list(d)
    if a: r["a"] = [list(x) for x in a]
    if s: r["s"] = list(s)
    r.update(k); return r
NAV = lambda txt, v: (txt, "nav", v)

# ---------------- 3. les reponses importantes ----------------
DETRESSE = _r("Tu comptes plus que n'importe quel pari. Appelle le 3114, maintenant si tu peux.",
              ["C'est gratuit, jour et nuit. Quelqu'un t'écoute, sans te juger.", "En danger tout de suite : le 15, ou le 112."], [("Appeler le 3114", "tel", "3114"), ("Appeler le 15", "tel", "15")], k="aide")
ACCRO = _r("Ça arrive à beaucoup de monde, et des gens peuvent t'aider.",
           ["Joueurs Info Service : 09 74 75 13 13, tous les jours de 8 h à 2 h. C'est anonyme et non surtaxé.", "Vouloir se refaire fait presque toujours perdre plus. Une pause, même courte, aide vraiment.", "Sur anj.fr, tu peux aussi demander que les sites de paris bloquent ton compte."],
           [("Appeler Joueurs Info Service", "tel", "0974751313")], k="aide")
MINEUR = _r("Les paris sont interdits aux moins de 18 ans.", ["Les stats du site et le jeu « Pronos entre amis », sans argent, sont ouverts à tout le monde."], [NAV("Pronos entre amis", "paris")], k="aide")
MISE = _r("Seulement ce que tu peux perdre sans que ça te gêne.",
          ["Une règle simple : décide d'un budget pour le mois, puis joue toujours une petite part, par exemple 1 ou 2\u00a0%.", "Même un pari à 80\u00a0% rate 2 fois sur 10 : ne mets jamais tout sur le même."], [NAV("Choisir mon budget du mois", "bilan")], s=["C'est quoi un combiné ?", "Le pari le plus sûr"])
QUI = _r("Je suis la recherche de PépiStat : un programme, pas une personne.", ["Je lis ta question et je réponds avec les chiffres du site. Je n'invente rien."], s=["Tu sais faire quoi ?", "Le pari le plus sûr"])
VIVRE = _r("Non : presque personne ne gagne sa vie avec les paris.", ["Le site de paris garde une part à chaque fois. À la longue, la plupart des gens perdent de l'argent.", "Joue pour t'amuser, avec ce que tu peux perdre. Si ça prend trop de place : Joueurs Info Service, 09 74 75 13 13."], [("Appeler Joueurs Info Service", "tel", "0974751313")], ["Combien miser ?"], k="aide")
DOMICILE = _r("Oui, un peu : à domicile, une équipe gagne plus souvent.", ["C'est vrai dans tous les sports, et surtout au foot.", "Le site en tient déjà compte dans ses %."], s=["Qui va gagner ce soir ?"], k="def")
SIMPLE_OU_COMBINE = _r("Un pari simple passe plus souvent. Un combiné paie plus, mais un seul raté et tout est perdu.", ["Exemple avec trois paris à 70\u00a0% : chacun passe 7 fois sur 10, les trois ensemble 1 fois sur 3.", "Pour durer, joue surtout des paris simples, ou de tout petits tickets."], s=["Le pari le plus sûr", "Un ticket à cote 5"], k="def")
PERTES = _r("Oui, ça arrive à tout le monde, même avec de bons paris.", ["Un pari à 60\u00a0% rate 4 fois sur 10 : en rater plusieurs de suite, c'est normal.", "N'augmente pas ta mise pour te refaire : c'est comme ça qu'on perd gros.", "Si ça te pèse : Joueurs Info Service, 09 74 75 13 13, tous les jours."], [("Appeler Joueurs Info Service", "tel", "0974751313")], ["Combien miser ?"], k="aide")
CONSEIL = _r("Mon meilleur conseil : joue peu, et toujours la même petite somme.", ["Préfère les paris simples : un combiné rate bien plus souvent.", "Regarde d'abord le %, puis la cote : au-dessus du juste prix, le pari est bien payé.", "Et aucune méthode ne gagne à tous les coups : joue seulement ce que tu peux perdre."], s=["Le pari le plus sûr", "C'est quoi le juste prix ?", "Combien miser ?"], k="def")
BUT_OU_PASSE = _r("Au hockey, une passe arrive plus souvent qu'un but.", ["Il y a souvent deux passes sur le même but. Et « au moins un point » passe encore plus souvent : il compte les deux.", "Au foot, c'est l'inverse : il y a plus de buts que de passes décisives."], s=["Le pari le plus sûr", "Le meilleur passeur"], k="def")
IA = lambda: False          # le bot IA est-il allume ? (donne par reponses.py) : ces deux reponses changent alors
VIE_IA = _r("Le site ne garde pas tes questions.", ["Quand il ne sait pas répondre, il demande de l'aide à une IA, Claude : elle reçoit ta question et les chiffres du site, jamais ton pseudo.", "N'écris rien de personnel."], [("Lire les mentions légales", "url", "/mentions")])
QUI_IA = _r("Je suis l'assistant de PépiStat : un programme, pas une personne.", ["Je réponds avec les chiffres du site. Quand je ne sais pas, une IA m'aide à écrire la réponse."], s=["Tu sais faire quoi ?", "Le pari le plus sûr"])
AIDE = _r("Demande-moi ce que tu veux sur le hockey, la NBA, le tennis et le foot.", ["Un joueur, une équipe, un match, un ticket à la cote que tu veux, les pépites, les blessés, les gardiens, un mot que tu ne comprends pas…"])

# ---------------- 1. les mots ----------------
# (nom du mot, comment les gens l'ecrivent (sans accent), 1 si le mot tout seul suffit, la reponse)
_M = [
    ("juste prix", r"justes? prix|cotes? justes?|(?:bien|mal) paye\w*", 1, _r("Le juste prix, c'est la cote qui irait bien avec les vraies chances.", ["Avec 50\u00a0% de chances, le juste prix est 2. Avec 25\u00a0%, c'est 4.", "Au-dessus, c'est bien payé. En dessous, le site de paris garde la différence."], s=["60 % ça fait quelle cote ?", "C'est quoi une cote ?"])),
    ("cote boostée", r"boost\w*|cotes? (?:boost\w*|gonflee?s?)", 1, _r("Une cote boostée, c'est une cote montée par le site de paris, pour attirer.", ["Elle est parfois bien payée, parfois non : compare avec le juste prix."], s=["C'est quoi le juste prix ?"])),
    ("value bet", r"values? ?(?:bets?)?|bets? de valeur|paris? de valeur|valuebets?", 1, _r("Un « value bet », c'est un pari mieux payé que son juste prix.", ["Exemple : 50\u00a0% de chances, et une cote de 2,30 au lieu de 2.", "Ça peut quand même rater. L'avantage se voit seulement sur beaucoup de paris."], s=["C'est quoi le juste prix ?", "Les pépites"])),
    ("double chance", r"doubles? chances?", 1, _r("La double chance, c'est deux résultats dans un seul pari.", ["Au foot : l'équipe gagne, ou fait match nul. Tu perds seulement si elle perd.", "Ça passe plus souvent, donc la cote est plus petite."])),
    ("1N2", r"1n2|1 n 2|1x2", 1, _r("1N2, c'est le vainqueur du match au foot.", ["1 : l'équipe à domicile gagne. N : match nul. 2 : l'équipe à l'extérieur gagne."])),
    ("remboursé si nul", r"rembours\w* si (?:match )?nul|draw no bet|dnb", 1, _r("« Remboursé si nul » : tu choisis une équipe, et si le match finit à égalité, tu récupères ta mise.")),
    ("pari remboursé", r"rembours\w*|void|(?:match|pari) (?:est |soit |sera )?(?:annule|reporte|arrete|interromp)\w*|(?:si|quand) (?:le |mon |un )?joueurs? (?:ne )?(?:joue|est|sont|jouent) (?:pas|absent\w*|blesse\w*|forfait\w*)", 0, _r("Pari remboursé : c'est comme s'il n'existait pas, tu récupères ta mise.", ["Ça arrive souvent quand le joueur ne joue pas du tout, ou que le match est annulé. La règle exacte dépend du site de paris.", "Dans un combiné, ce pari compte pour une cote de 1, et le reste continue."])),
    ("handicap", r"handicaps?|spread", 1, _r("Un handicap donne une avance ou un retard à une équipe avant le match.", ["Handicap -1,5 : ton équipe doit gagner par au moins 2 buts.", "Handicap +1,5 : ton pari passe même si elle perd d'un seul but."])),
    ("les deux équipes marquent", r"btts|(?:les )?(?:2|deux) equipes (?:qui )?marquent", 1, _r("« Les deux équipes marquent » : il faut au moins un but de chaque côté.", ["1-1, 2-1 ou 3-2 : ça passe. 1-0 ou 3-0 : ça rate."])),
    ("cash-out", r"cash ?outs?", 1, _r("Le cash-out, c'est arrêter ton ticket avant la fin, au prix proposé par le site de paris.", ["Ce prix est souvent un peu plus bas que le juste prix.", "Pendant le match, « Mon ticket » te dit si leur prix est bon : touche « J'arrête ou pas ? »."], [NAV("Ouvrir mon ticket", "ticket")])),
    ("freebet", r"free ?bets?|paris? gratuits?|bonus|credit de pari", 1, _r("Un freebet, c'est un pari offert par un site de paris.", ["Si ça passe, tu reçois le gain, mais en général pas la mise offerte.", "Lis les conditions avant : il y en a presque toujours."])),
    ("système", r"systemes?|2 sur 3|2 3|3 sur 4|trixie|yankee|patent", 1, _r("Un système, c'est plusieurs petits combinés joués en même temps.", ["« 2 sur 3 » : trois paris, et tu touches quelque chose si deux passent.", "Ça coûte plus cher : ici, trois mises au lieu d'une."])),
    ("bankroll", r"bankroll|bank ?roll", 1, dict(MISE, t="La bankroll, c'est tout l'argent que tu gardes pour jouer dans le mois.", d=["Joue toujours une petite part de cet argent, par exemple 1 ou 2\u00a0%.", "Quand il n'y en a plus, on s'arrête jusqu'au mois suivant."])),
    ("score exact", r"scores? exacts?", 0, _r("Un score exact, c'est trouver le résultat pile.", ["Ça paie gros, car ça passe rarement : souvent autour de 1 fois sur 10, même pour le score le plus probable."])),
    ("plus de 2,5 buts", r"(?:plus|moins) de [0-9v]+ (?:buts?|points?)|over|under|over under", 1, None),
    ("mi-temps / fin", r"mi temps fin|ht ft", 1, _r("« Mi-temps / fin » : il faut trouver qui mène à la pause, et qui gagne à la fin.", ["Il faut avoir bon sur les deux : c'est plus dur, donc mieux payé."])),
    ("double-double", r"doubles? doubles?", 1, _r("Un double-double, au basket : au moins 10 dans deux catégories.", ["Par exemple 22 points et 11 rebonds."], s=["Jokic va faire un double-double ?"])),
    ("triple-double", r"triples? doubles?", 1, _r("Un triple-double, au basket : au moins 10 dans trois catégories.", ["Par exemple 22 points, 11 rebonds et 10 passes."], s=["Jokic va faire un triple-double ?"])),
    ("doublé", r"(?:un )?doubles?", 0, _r("Un doublé, c'est deux buts du même joueur dans le match.")),
    ("triplé", r"triples?|hat ?tricks?|coup du chapeau", 1, _r("Un triplé, c'est trois buts du même joueur dans le match. En anglais : hat-trick.")),
    ("power play", r"power ?plays?|avantages? numeriques?|superiorites? numeriques?|unites? speciales?|pp", 1, _r("L'avantage numérique, ou power play : l'équipe d'en face a un joueur puni, donc un joueur en moins.", ["On marque bien plus souvent à ce moment-là. Les joueurs qui y participent ont plus de chances."])),
    ("pénalité", r"penalites?|punitions?|prison|cachot", 0, _r("Au hockey, un joueur puni sort en général 2 minutes.", ["Son équipe joue à 4 contre 5 pendant ce temps-là, ou jusqu'au but de l'autre équipe."])),
    ("penalty", r"penaltys?|penos?|penalties", 0, _r("Un penalty, au foot : un tir seul face au gardien, à 11 mètres.", ["Il est donné pour une faute dans la surface. Environ 3 sur 4 finissent au fond."])),
    ("prolongation", r"prolongations?|tirs? (?:au but|de barrage)|shoot ?outs?|fusillades?|over ?time|ot|mort subite", 1, None),
    ("temps réglementaire", r"temps (?:reglementaire|normal)|60 minutes|90 minutes", 1, _r("Le temps réglementaire, c'est le match sans la prolongation : 60 minutes au hockey, 90 au foot.", ["Regarde bien ton pari : certaines cotes comptent la prolongation, d'autres non."])),
    ("% d'arrêts", r"(?:pourcent|pourcentages?|taux) (?:d )?arrets?|save percentage|arrets?", 0, _r("Le % d'arrêts : sur 100 tirs cadrés, combien le gardien en arrête.", ["En NHL, la moyenne est autour de 90\u00a0%. Au-dessus de 91, c'est fort."])),
    ("blanchissage", r"blanchissages?|shut ?outs?|clean ?sheets?", 1, _r("Un blanchissage, c'est un match où le gardien ne prend aucun but.", ["Au foot, on dit plutôt « clean sheet »."])),
    ("+/-", r"plus minus|plus moins|plusminus|differentiel", 1, _r("Le +/- : les buts de son équipe moins ceux d'en face, quand le joueur est sur la glace.", ["+10 : son équipe a marqué 10 buts de plus que l'autre avec ce joueur en jeu."])),
    ("back-to-back", r"back to back|b2b|(?:2|deux) soirs? de suite", 1, _r("Un back-to-back, c'est deux matchs en deux soirs.", ["L'équipe est plus fatiguée, et au hockey le gardien change souvent."])),
    ("au jour le jour", r"(?:au )?jour le jour|day to day|gtd|questionable|incertain\w*", 1, _r("« Au jour le jour » : petite blessure. On sait juste avant le match si le joueur joue.")),
    ("buts attendus", r"xg|buts? attendus?|expected goals?", 1, _r("Les buts attendus : combien de buts une équipe devrait marquer, vu ses chiffres et l'adversaire.", ["2,8 buts attendus : elle marquera souvent 2, 3 ou 4 buts."])),
    ("hors-jeu", r"hors jeu|offside", 1, None),
    ("dégagement interdit", r"icing|degagements? (?:interdits?|refuses?)", 1, _r("Le dégagement interdit, au hockey : envoyer le palet de sa moitié de glace jusqu'au bout, sans que personne le touche.", ["Le jeu s'arrête et repart devant le but de l'équipe qui a dégagé."])),
    ("les séries", r"play ?offs?|series? eliminatoires?|(?:les )?series", 0, _r("Les séries, ou playoffs : après la saison, les meilleures équipes s'éliminent jusqu'au titre.", ["En NHL et en NBA, il faut gagner 4 matchs contre la même équipe pour passer un tour."])),
    ("conférence", r"conferences?|divisions?", 0, _r("En NHL et en NBA, les équipes sont rangées en deux conférences : l'Est et l'Ouest.", ["Chaque conférence est coupée en divisions. Les meilleures de chaque côté vont en séries."])),
    ("trio", r"trios?|(?:1er|1ere|premier|premiere|2e|deuxieme) (?:trio|ligne)|lignes?", 0, _r("Au hockey, trois attaquants jouent toujours ensemble : c'est un trio.", ["Le 1er trio est le meilleur. Il joue plus longtemps, donc il marque plus."])),
    ("titulaire", r"titulaires?|remplacants?|compos?|compositions?|alignements?", 0, _r("Un titulaire commence le match. Un remplaçant commence sur le banc.", ["Au foot, les compositions officielles sortent environ 1 heure avant. Au hockey et au basket, peu avant le match."])),
    ("rebond", r"rebonds?", 0, _r("Un rebond, au basket : récupérer le ballon après un tir raté.")),
    ("panier à 3 points", r"(?:paniers?|tirs?) (?:a )?(?:3|trois) points|(?:3|trois) points", 0, _r("Un panier à 3 points, c'est un tir réussi de loin, derrière la grande ligne.")),
    ("décisif", r"decisi\w*", 1, _r("Décisif, ça veut dire marquer ou faire une passe décisive.", ["Un pari « décisif » passe dans les deux cas : il a donc plus de chances qu'un pari « buteur »."])),
    ("pointeur", r"pointeurs?|points?", 0, _r("Au hockey, un point, c'est un but ou une passe.", ["Un pari « pointeur » passe si le joueur marque ou fait une passe.", "Au basket, les points sont ceux que le joueur marque : 1, 2 ou 3 par panier."])),
    ("passeur", r"passeurs?|passes?(?: decisives?)?|assists?", 0, _r("Une passe décisive, c'est la passe qui amène le but.", ["Au hockey, il peut y en avoir deux sur le même but. Au foot, une seule."])),
    ("buteur", r"buteurs?|buts?", 0, _r("Un pari « buteur » passe si le joueur marque au moins un but.", ["Au hockey, la règle de la prolongation dépend du site de paris : regarde avant de jouer."])),
    ("pépite", r"pepites?", 0, _r("Une pépite, c'est un petit %, mais une bonne occasion ce soir-là.", ["Ça paie bien, et ça rate plus souvent que ça ne passe.", "Le site en choisit quelques-unes par jour."], s=["Les pépites du soir", "Les pépites d'hier"])),
    ("pari simple", r"paris? simples?|simples?", 0, _r("Un pari simple, c'est un seul pari sur un ticket.", ["Il suffit que celui-là passe. C'est plus facile qu'un combiné, mais ça rapporte moins."], s=["Le pari le plus sûr", "C'est quoi un combiné ?"])),
    ("combiné", r"combines?|tickets?|multiples?|accumul\w*|parlay", 0, _r("Un ticket, ou combiné, c'est plusieurs paris ensemble.", ["Les cotes se multiplient : le gain monte vite.", "Mais un seul raté, et tout est perdu."], s=["Un ticket à cote 5", "C'est quoi un pari simple ?"])),
    ("favori", r"favoris?|outsiders?", 0, _r("Le favori, c'est l'équipe qui a le plus de chances de gagner. L'autre, c'est l'outsider.", ["Favori ne veut pas dire gagné : au hockey, le favori perd souvent 4 fois sur 10."])),
    ("pari en direct", r"(?:paris? )?(?:en direct|live)", 0, _r("Un pari en direct, ou live, c'est un pari pris pendant le match.", ["La cote change sans arrêt, selon le score et le temps qui reste."])),
    ("mise", r"mises?", 0, _r("La mise, c'est l'argent que tu joues.", ["Si ça passe, tu reçois ta mise multipliée par la cote. Si ça rate, tu la perds."], s=["Combien miser ?"])),
    ("le %", r"pourcent|chances?", 0, _r("Le %, c'est la chance que ça passe.", ["40\u00a0% : environ 4 fois sur 10. Et ça rate 6 fois sur 10.", "Le site regarde le joueur, son équipe et l'adversaire. Jamais la cote du joueur."], s=["C'est fiable ?"])),
    ("cote", r"cotes?|odds?", 1, _r("La cote, c'est ce que tu reçois si ton pari passe.", ["Cote 2,50 avec 10\u00a0€ : tu reçois 25\u00a0€. Si ça rate, tu perds tes 10\u00a0€.", "Petite cote : ça passe plus souvent. Grosse cote : c'est plus risqué."], s=["C'est quoi le juste prix ?", "10 € à 2,50"])),
    ("NHL", r"nhl", 0, _r("La NHL, c'est le championnat de hockey d'Amérique du Nord : 32 équipes, les meilleurs joueurs du monde.", ["Les matchs se jouent surtout la nuit, heure de Paris."], s=["Les matchs de NHL ce soir", "Le classement NHL"])),
    ("KHL", r"khl", 0, _r("La KHL, c'est le grand championnat de hockey de Russie, avec quelques équipes des pays voisins.", ["Beaucoup de matchs se jouent en fin d'après-midi, heure de Paris."], s=["Les matchs de KHL ce soir"])),
    ("Liiga", r"liiga", 0, _r("La Liiga, c'est le championnat de hockey de Finlande.", ["Les matchs se jouent surtout vers 17 h 30, heure de Paris."], s=["Les matchs de Liiga ce soir"])),
    ("Ligue Magnus", r"ligue magnus|magnus|lm|championnat de france de hockey", 0, _r("La Ligue Magnus, c'est le championnat de France de hockey sur glace : 12 équipes, de Rouen à Briançon.", ["Les matchs se jouent surtout le vendredi et le dimanche, vers 18 h ou 20 h.", "Une victoire vaut 3 points. En prolongation ou aux tirs au but : 2 points, et 1 pour le perdant."], s=["Les prochains matchs de Ligue Magnus", "Le classement de la Ligue Magnus"])),
    ("NBA", r"nba", 0, _r("La NBA, c'est le championnat de basket d'Amérique du Nord : 30 équipes, les meilleurs joueurs du monde.", ["Les matchs se jouent surtout la nuit, heure de Paris."], s=["Les matchs de NBA ce soir", "Le classement NBA"])),
    ("match nul", r"matchs? nuls?|egalites?", 1, _r("Un match nul : les deux équipes finissent à égalité.", ["Au foot, en championnat, ça arrive environ 1 fois sur 4, et on peut parier dessus.", "Au hockey et au basket, on continue jusqu'à avoir un vainqueur."], s=["Le match nul le plus probable"])),
    ("tir cadré", r"tirs? cadres?|shots? on (?:goal|target)", 1, _r("Un tir cadré, c'est un tir qui entre dans le but, ou que le gardien doit arrêter.", ["Un tir à côté, sur le poteau ou bloqué avant ne compte pas."])),
    ("tiers-temps", r"tiers(?: temps)?|periodes?", 1, _r("Un tiers-temps, ou période : un match de hockey en a trois, de 20 minutes chacune.")),
    ("quart-temps", r"quarts? temps", 1, _r("Un quart-temps : un match de NBA en a quatre, de 12 minutes chacun.")),
    ("mi-temps", r"mi temps", 1, _r("La mi-temps, c'est la pause au milieu du match. Au foot, elle arrive après 45 minutes.")),
    ("à domicile", r"(?:avantages? (?:du |de la |de |a )?)?(?:domicile|la maison)", 0, _r("À domicile : l'équipe joue chez elle, dans son stade ou sa patinoire.", ["Elle gagne un peu plus souvent que l'équipe qui se déplace. Le site en tient compte."])),
    ("derby", r"derbys?|derbies", 1, _r("Un derby, c'est un match entre deux équipes de la même ville ou de la même région.")),
    ("corner", r"corners?", 0, _r("Un corner, au foot : le ballon sort derrière le but, touché en dernier par un défenseur.", ["L'équipe qui attaque le remet en jeu depuis le coin du terrain."])),
    ("carton", r"cartons?(?: jaunes?| rouges?)?", 0, _r("Un carton jaune, c'est un avertissement. Deux jaunes, ou un rouge, et le joueur sort.", ["Son équipe finit le match avec un joueur en moins."])),
    ("VAR", r"(?:la )?var|arbitrage video|video assistance", 1, _r("La VAR, c'est l'arbitrage vidéo au foot : on revoit les images d'une action importante.", ["But, penalty ou carton rouge : l'arbitre peut changer d'avis."])),
    ("lancer franc", r"lancers? francs?|free throws?", 1, _r("Un lancer franc, au basket : un tir sans défenseur, donné après une faute.", ["Il vaut 1 point."])),
    ("contre (basket)", r"(?:un|les|des) (?:contres?|blocks?)", 0, _r("Un contre, au basket : arrêter le tir de l'adversaire avec la main.")),
    ("all-star", r"all ?stars?(?: games?)?", 0, _r("Le All-Star Game réunit les meilleurs joueurs de la saison.", ["C'est une fête : ce match ne compte pas pour le classement."])),
    ("draft", r"drafts?|repechages?", 0, _r("La draft, c'est le soir où les équipes choisissent les jeunes joueurs, chacune leur tour.", ["Les équipes les moins bien classées choisissent souvent en premier."])),
    ("mercato", r"mercatos?|trade deadlines?|trades?", 0, _r("Le mercato, c'est la période où les clubs changent de joueurs.", ["En NHL et en NBA, les équipes s'échangent des joueurs : ça s'appelle un « trade »."])),
    ("relégation", r"relegations?|relegue\w*|descendre|barragistes?", 0, _r("La relégation, c'est descendre dans le championnat du dessous.", ["Au foot, les derniers du classement descendent à la fin de la saison. En NHL et en NBA, ça n'existe pas."])),
    ("MVP", r"mvp", 0, _r("Le MVP, c'est le joueur choisi comme le meilleur de la saison, ou du match.")),
    ("temps de glace", r"temps de (?:glace|jeu)|ice time", 1, _r("Le temps de glace, ou de jeu : combien de minutes un joueur passe sur la glace ou le terrain.", ["Plus il joue, plus il a de chances de marquer."])),
    ("cage vide", r"cages? vides?|empty nets?|filets? deserts?", 1, _r("La cage vide : à la fin, l'équipe qui perd sort son gardien pour avoir un attaquant de plus.", ["Si l'autre équipe récupère le palet, elle peut marquer dans un but vide."])),
    ("mise en jeu", r"mises? en jeu|face ?offs?", 0, _r("La mise en jeu, au hockey : l'arbitre lâche le palet entre deux joueurs pour lancer le jeu.")),
    ("mise en échec", r"mises? en echecs?|body ?checks?", 0, _r("La mise en échec, au hockey : bousculer avec le corps le joueur qui a le palet.", ["C'est permis, sauf dans le dos ou à la tête."])),
    ("Coupe Stanley", r"coupe stanley|stanley cup", 0, _r("La Coupe Stanley, c'est le trophée du champion de la NHL.", ["Il faut gagner quatre tours de séries. Chaque tour se joue en 4 matchs gagnés."])),
    ("Ligue des champions", r"ligue des champions|champions league|ldc|c1", 0, _r("La Ligue des champions, c'est la coupe des meilleurs clubs d'Europe.", ["D'abord un seul grand classement, puis des matchs où le perdant est éliminé."])),
    ("surebet", r"sure ?bets?", 1, _r("Un surebet : jouer tous les résultats d'un match, sur plusieurs sites, pour ne pas perdre.", ["C'est rare, ça rapporte très peu, et les sites limitent les comptes qui le font."])),
    ("tipster", r"tipsters?|pronostiqueurs?", 1, _r("Un tipster, c'est une personne qui donne ses pronos, souvent contre de l'argent.", ["Méfie-toi : personne ne gagne tout le temps, et on te montre surtout les paris gagnés."])),
    ("montante", r"montantes?", 1, _r("Une montante : remettre à chaque fois tout ce qu'on vient de gagner.", ["Un seul raté, et tout est perdu. C'est très risqué."])),
    ("martingale", r"martingales?", 1, _r("La martingale : doubler la mise après chaque pari raté.", ["Ça vide un budget très vite. Aucune méthode ne fait gagner à tous les coups."])),
    ("pronostic", r"pronos?", 0, _r("Un prono, c'est ce qui a le plus de chances d'arriver, d'après le calcul du site.", ["Ce n'est jamais certain : regarde toujours le %."], s=["Le pari le plus sûr", "C'est fiable ?"])),
]
_M = [(n, re.compile(" (?:" + p + ")(?= )"), seul, r) for n, p, seul, r in _M]
_DEF = re.compile(r" (?:(?:que|comment|qu est ce qui|quoi)(?: \w+){0,3} deroul\w*|(?:qu est ce qui|que|il) (?:se )?(?:arrive\w*|passe\w*)|il arrive quoi|comment (?:lire|marche|marchent|fonctionne\w*|ca marche|se calcule\w*|est calcule\w*|sont calcule\w*|calculer|on calcule)|a quoi (?:sert|servent|ca sert)|ca sert a quoi|difference entre|regles?|pas compris|comprends? (?:pas|rien)|c est a dire|ca veut dire) ")
_NON = re.compile(r" (?:le|la|les) (?:plus|moins) (?:s|p|r|f|b)\w+| meilleure?s? | (?:ton|ta|tes|mon|mes) | prochaine?s? | propose\w* | donne moi | fais moi ")
def _sport(Q, lg):
    S = Q["S"]; return "foot" if S == ["foot"] or (not S and lg and lg not in ("nhl", "khl", "liiga", "magnus", "nba", "tous", "tennis")) else "nba" if S == ["nba"] or (not S and lg == "nba") else "hockey" if S or lg in ("nhl", "khl", "liiga", "magnus") else ""
def _special(n, Q, lg):
    """Les mots qui changent selon le sport ou le nombre ecrit."""
    s = _sport(Q, lg); T = Q["T"]
    if n == "plus de 2,5 buts":
        m = re.search(r" (plus|moins) de ([0-9]+)(?:v([0-9]+))? (buts?|points?) ", T); v = float(m.group(2) + "." + (m.group(3) or "0")) if m else 2.5; u = "points" if m and m.group(4)[0] == "p" else "buts"; x = ("%g" % v).replace(".", ","); h = int(math.floor(v)) + 1
        return _r("« Plus de %s %s » : il en faut au moins %d dans le match, les deux équipes ensemble." % (x, u, h), ["« Moins de %s » : il en faut %d au plus." % (x, h - 1 if v != int(v) else h - 2), "Le « ,5 » évite l'égalité : c'est gagné ou perdu, jamais entre les deux."] if v != int(v) or not m else [], s=["Le match avec le plus de buts ce soir"])
    if n == "hors-jeu":
        a, b = "Au foot : être plus près du but que le ballon et l'avant-dernier défenseur, au moment de la passe.", "Au hockey : entrer dans la zone d'en face avant le palet."
        return _r(a) if s == "foot" else _r(b) if s == "hockey" else _r(a, [b])
    a = ("Au hockey, égalité à la fin : 5 minutes à 3 contre 3, et le premier but gagne.", ["Toujours égalité : des tirs au but, un joueur seul face au gardien.", "En séries, c'est différent : on rejoue 20 minutes à 5 contre 5, jusqu'au but."])
    b = ("Au basket, égalité à la fin : 5 minutes de plus, autant de fois qu'il faut.", [])
    c = ("Au foot, en championnat, il n'y a pas de prolongation : le match nul compte.", ["En coupe, il peut y avoir 30 minutes de plus, puis des tirs au but."])
    return _r(*(c if s == "foot" else b if s == "nba" else a if s == "hockey" else (a[0], [b[0], c[0]])))
def _duree(Q, lg):
    """« Combien de temps dure un match ? », « combien de joueurs sur la glace ? »"""
    T = Q["T"]; s = _sport(Q, lg)
    if re.search(r" (?:combien de (?:temps|minutes) (?:dure|fait|un match)|dure(?: combien| t il)?(?: de temps)?|duree|combien de (?:periodes?|quart temps|quarts temps|mi temps)|(?:comment|explique\w*)(?: \w+){0,6} deroul\w*(?: \w+){0,2} (?:matchs?|rencontre|soiree|partie)) ", T) and not re.search(r" (?:annule|reporte|arrete|interromp)", T):
        a, b, c = "Au hockey : 3 périodes de 20 minutes. Avec les pauses, un match dure environ 2 h 30.", "Au basket NBA : 4 quart-temps de 12 minutes. Avec les pauses, environ 2 h 15.", "Au foot : 2 mi-temps de 45 minutes, plus le temps perdu. Environ 2 heures en tout."
        return _r({"hockey": a, "nba": b, "foot": c}.get(s, a), [] if s else [b, c])
    if re.search(r" combien (?:de joueurs?|ils sont|sont ils) (?:sur|par|dans|au|en|il)|(?:a|ils? sont|on joue a) combien (?:de joueurs|sur|au|par)", T) and not Q["j"]["dit"]:
        a, b, c = "Au hockey : 5 joueurs et 1 gardien par équipe sur la glace, et ça change toutes les 45 secondes.", "Au basket : 5 joueurs par équipe sur le terrain.", "Au foot : 11 joueurs par équipe, gardien compris."
        return _r({"hockey": a, "nba": b, "foot": c}.get(s, a), [] if s else [b, c])
    return None
_PETITS = set("le la les un une des du de d l au aux en hockey foot basket nba nhl khl et ou c est quoi ca c'est stp svp".split())
def _seul(W, m):
    """Le mot est-il tout seul dans la question ? (« back to back », « le handicap au foot »)"""
    R = list(W)
    for w in m.split():
        if w in R: R.remove(w)
    return not [w for w in R if w not in _PETITS]
def definition(Q, lg=""):
    """Un mot a expliquer ? Sinon None."""
    T = Q["T"]; F = Q["F"]; W = Q["X"]; r = _duree(Q, lg)
    if r: return r
    if re.search(r" (?:si|quand) (?:le |mon |un )?joueurs? (?:ne |n )?(?:joue|est|participe\w*) (?:pas|absent|blesse|forfait|remplacant) ", T) and not Q["J"]: return dict(next(r for n, _x, _s, r in _M if n == "pari remboursé"), k="def")
    sur = bool("def" in F or _DEF.search(T)); dem = sur or bool("pourquoi" in F and not Q["k"] and not Q["J"] and not Q["E"])          # « pourquoi il y a 3 tiers-temps ? »
    if Q["j"]["dit"] or _NON.search(T) or ("pourquoi" in F and " cote" in T and re.search(r" (?:nhl|khl|liiga|magnus|nba|foot|ligue) ", " " + " ".join(W) + " ")): return None
    if re.search(r" (?:cotes?|tickets?|combines?)(?: de| a)? [0-9v]+ ", T) or [1 for v, u in Q["N"] if u == "euros"]: return None
    V = []; pris = T
    for n, rx, seul, r in _M:
        m = rx.search(pris)
        if m and ((dem and (sur or n != "cote")) or (seul and _seul(W, m.group(0)))): V.append((T.find(m.group(0)), n, r)); pris = pris.replace(m.group(0), " ", 1)
    if not V: return None
    V.sort(key=lambda z: z[0]); f = lambda z: z[2] or _special(z[1], Q, lg)
    if " difference " in T and len(V) > 1: a, b = f(V[0]), f(V[1]); return _r(a["t"], [b["t"]] + (a.get("d") or [])[:1] + (b.get("d") or [])[:1], k="def")
    V = [z for z in V if z[1] not in ("le %",)] or V          # « le % de la cote » : on explique la cote
    if len(V) > 1 and V[0][1] in ("buteur", "pari simple", "mise", "pronostic"): V = V[1:] + V[:1]          # le mot le plus rare est celui qu'on demande
    return dict(f(V[0]), k="def")

# ---------------- 2. l'aide du site ----------------
_G = r"(?: \w+){0,4} "
# « j'arrete ou pas ? », « winamax me propose 8 euros » : le telephone calcule le juste prix de ses tickets (barre.py, baArret)
CASH_ = (r"(?:arret\w*|encaiss\w*|stopp?\w*|revend\w*|recuper\w*|cash(?: ?outs?)?)" + _G + r"(?:tickets?|combines?|paris?|avant la fin|gains?|ou pas|ou non|ou (?:j )?attend\w*|maintenant)"
         r"|(?:tickets?|combines?|paris?)" + _G + r"(?:arret\w*|encaiss\w*|cash(?: ?outs?)?)"
         r"|(?:je |j )(?:garde|laisse|continue|attends)(?: \w+){0,3} ou (?:je |j )?(?:pas|non|arret\w*|encaiss\w*|stopp?\w*|prends?)"
         r"|(?:j |je |dois je |faut il |doit on |il faut )(?:dois |peux |devrais )?encaiss\w*"
         r"|(?:on|il|ils|elle|le site|mon site|le bookmaker|unibet|winamax|betclic|parions ?sport|fdj|zebet|bwin|pmu(?: sport)?|vbet|netbet)(?: \w+){0,2} (?:propose\w*|offre\w*|donne\w*)(?: \w+){0,3} euros?(?!(?: \w+){0,4} (?:bonus|bienvenue|offerts?|freebets?|inscri\w*|depots?))")
CASH = re.compile(" (?:" + CASH_ + ")(?= )")
ARRET = _r("Pendant le match, « Mon ticket » te dit si leur prix est bon.", ["Une fois ton ticket fait, ouvre-le et touche « J'arrête ou pas ? ».", "Mets le prix proposé par ton site de paris : tu vois tout de suite s'il est correct ou trop bas."], [NAV("Ouvrir mon ticket", "ticket")], ["C'est quoi le cash-out ?"])
MIEUX_ = r"(?:amelior\w*|optimis\w*|corriger)" + _G + r"(?:tickets?|combines?|panier)|(?:mon|mes|ce|ces|notre) (?:tickets?|combines?)(?: \w+){0,4} (?:trop risques?|moins risques?|plus surs?)|(?:tickets?|combines?) (?:est |sont )?trop risques?|(?:tickets?|combines?)(?: \w+){0,4} amelior\w*|(?:qui|quoi|par qui|quel joueur)(?: \w+){0,3} (?:mettre|mets|prendre|remplacer) (?:\w+ ){0,2}a (?:la|sa) place|(?:rempla\w*|changer)" + _G + r"(?:joueurs?|paris?)(?: \w+){0,3} (?:tickets?|combines?|risques?)|(?:tickets?|combines?)" + _G + r"(?:rempla\w*)"
MIEUX = re.compile(" (?:" + MIEUX_ + ")(?= )")
AMELIORE = _r("Ouvre « Mon ticket » : sous tes paris, 3 noms à mettre à la place du plus risqué.", ["À droite de chaque nom, la nouvelle chance de ton ticket. Touche un nom pour l'essayer, touche encore pour annuler."], [NAV("Ouvrir mon ticket", "ticket")])
_A = [
    # (comment les gens le disent, 1 s'il faut « comment », 2 « ou est », 3 meme si un jour est dit, la reponse)
    (CASH_, 3, ARRET),
    (MIEUX_, 0, AMELIORE),
    (r"(?:pas|aucune?|plus|sans)(?: \w+){0,3} cotes?(?: \w+){0,4} (?:khl|liiga|magnus|hockey|joueurs?|matchs?)|(?:khl|liiga|magnus)(?: \w+){0,6} (?:pas|aucune?|sans)(?: \w+){0,2} cotes?|cotes? (?:\w+ ){0,3}(?:estimees?|approximatives?|environ)", 0, _r("Pour la Ligue Magnus, la KHL et la Liiga, je n'ai pas les vraies cotes des sites de paris : le site les estime.", ["En NHL, en NBA et au foot, une cote suivie de « Unibet » est une vraie cote, lue sur leur page publique.", "Pour être au plus juste, mets la cote de ton site de paris dans « Mon ticket »."], [NAV("Ouvrir mon ticket", "ticket")], ["C'est quoi une cote ?"])),
    (r"(?:gratuit\w*|payant\w*|abonnement|abonner|ca coute|coute combien|prix du site|payer pour)", 0, _r("Oui, tout est gratuit. Il n'y a pas de pub, et rien à payer.", ["Le site ne prend aucun pari et n'est payé par aucun site de paris."])),
    (r"(?:install\w*|telecharg\w*|application|l appli|une appli|ecran d accueil|play ?store|app ?store|raccourci)", 0, _r("C'est un site : rien à télécharger. Mais tu peux mettre son icône sur ton téléphone.", ["Android : dans Chrome, touche les trois points en haut à droite, puis « Ajouter à l'écran d'accueil ».", "iPhone : dans Safari, touche Partager, puis « Sur l'écran d'accueil »."])),
    (r"(?:cotes?)" + _G + r"(?:plus (?:basses?|hautes?|petites?|grosses?|faibles?)|differentes?|pas (?:la )?(?:meme|pareille?s?)|chang\w*|baiss\w*|mont\w*|boug\w*)|(?:pourquoi|comment)(?: \w+){0,5} cotes?(?: \w+){0,4} (?:unibet|winamax|betclic|parions ?sport)", 0, _r("Chaque site de paris choisit ses cotes, et elles bougent jusqu'au match.", ["Quand beaucoup de monde joue la même chose, ou quand un joueur est absent, la cote change.", "Dans « Mon ticket », mets la cote de ton site : tu verras si elle est bien payée."], [NAV("Ouvrir mon ticket", "ticket")], ["C'est quoi le juste prix ?"])),
    (r"(?:quels? (?:est (?:le |ton )?)?(?:meilleurs? )?sites? (?:de paris|pour parier|pour jouer|je|pari\w*|utilis\w*|chois\w*)|meilleurs? (?:sites?|applis?|applications?|bookmakers?|bookies?)(?: de paris| pour parier)?|bookmakers?|bookies?|sites? de paris (?:choisir|conseill\w*|fiable)|winamax|betclic|unibet|parions ?sport|fdj|zebet|bwin|pmu sport|vbet|feelingbet|netbet)", 0, _r("Je ne conseille aucun site de paris.", ["Choisis un site autorisé en France : la liste est sur anj.fr.", "La cote change d'un site à l'autre : dans « Mon ticket », tu peux mettre celle de ton site et voir si elle est bonne."], [NAV("Ouvrir mon ticket", "ticket")])),
    (r"(?:(?:parier|miser|jouer|deposer|retirer|gagner)" + _G + r"(?:ici|sur (?:le|ce|ton|votre) site|argent reel|vrai argent)|argent reel|vrai argent|deposer de l argent)", 0, _r("Non : PépiStat ne prend pas de paris et ne reçoit pas d'argent.", ["Il donne les chances. Pour jouer, il faut un site de paris autorisé, et avoir 18 ans."])),
    (r"(?:partager?|envoyer?|montrer?)" + _G + r"(?:tickets?|paris?|combines?|potes?|amis?|copains?|whatsapp|sms|quelqu un)", 0, _r("Ouvre « Mon ticket », puis touche « Envoyer à un pote ».", ["La personne reçoit un lien avec tes joueurs, la cote et le %. Elle peut le copier."], [NAV("Ouvrir mon ticket", "ticket")])),
    (r"(?:rendez vous|rdv)|(?:recevoir|recois|envoi\w*|envoyer|alertes?|notifi\w*|prevenir|previens|messages?)" + _G + r"(?:(?:chaque|tous les|toutes les) (?:soirs?|jours?|matins?|nuits?)|du soir|du matin|le soir|le matin|a [0-9v]+ (?:h|heures?)|quotidien\w*)|(?:donne\w*|avoir|voir|savoir)" + _G + r"(?:chaque|tous les) (?:soirs?|jours?|matins?)|(?:chaque|tous les) (?:soirs?|jours?|matins?)" + _G + r"(?:sur mon (?:telephone|portable)|alertes?|notifi\w*|messages?)", 3, _r("Chaque soir, à l'heure que tu choisis : le pari le plus sûr et la pépite, sur ton téléphone.", ["Le matin, un autre message te dit ce qui est passé. Deux messages par jour, pas plus.", "Tu choisis les sports, et tu coupes quand tu veux."], [NAV("Régler le rendez-vous", "rdv")])),
    (r"(?:alertes?|notifi\w*|me prevenir|previens moi|prevenir|m avertir|me dire quand)", 0, _r("Ton téléphone peut te prévenir quand un joueur marque, ou quand ton ticket avance.", ["Dans « Mes joueurs et alertes », touche « Me prévenir sur ce téléphone ».", "Pour choisir tes joueurs : ouvre leur fiche et touche l'étoile.", "Il y a aussi le rendez-vous du soir : le plus sûr et la pépite, à l'heure que tu veux."], [NAV("Mes joueurs et alertes", "mes"), NAV("Le rendez-vous du soir", "rdv")])),
    (r"(?:(?:note\w*|enregistr\w*|sauvegard\w*|garder|entrer|rentrer|ajouter|suivre)" + _G + r"(?:vrais? paris?|gains?|mon pari|mes paris|carnet|paris? joues?)|je l ai joue)", 0, _r("Sous un pari ou un ticket, touche « Je l'ai joué ».", ["Il va dans « Mes vrais paris », sur la page Bilan : le site fait les comptes pour toi."], [NAV("Ouvrir le bilan", "bilan")])),
    (r"(?:(?:vider?|supprim\w*|efface\w*|enleve\w*|retire\w*)" + _G + r"(?:tickets?|paris?|joueurs?|selections?|match)|tout (?:enlever|effacer|supprimer))", 0, _r("Dans « Mon ticket », touche la croix à côté du pari à enlever.", ["« Tout enlever », en bas, vide le ticket d'un coup."], [NAV("Ouvrir mon ticket", "ticket")])),
    (r"(?:fais|fait|faire|creer|cree|composer|construire|remplir|ajoute|ajouter|mettre|mets|simuler)" + _G + r"(?:tickets?|combines?|panier)", 1, _r("Touche un joueur, puis la cote que tu veux : elle va dans « Mon ticket ».", ["Tu peux aussi ouvrir « Mon ticket » et toucher « Ajouter un pari ».", "Le site calcule ta chance et la cote en même temps. C'est pour de faux : rien n'est joué."], [NAV("Ouvrir mon ticket", "ticket")], ["Un ticket à cote 5"])),
    (r"(?:suivre|ajouter|mettre)" + _G + r"(?:joueurs?|favoris?)|(?:l )?etoile|mettre en favoris?", 0, _r("Ouvre la fiche d'un joueur et touche l'étoile.", ["Tu le retrouves ensuite dans « Mes joueurs et alertes »."], [NAV("Mes joueurs et alertes", "mes")])),
    (r"(?:chang\w*|passer|aller|basculer)" + _G + r"(?:sports?|ligues?|foot|hockey|basket|nba|khl|nhl|liiga|magnus|championnats?)|(?:ou est|ou sont|ou trouver|ou se trouve|trouve pas)" + _G + r"(?:foot|hockey|basket|nba|khl|nhl|liiga|magnus|ligues?|championnats?)", 0, _r("Touche le nom de la ligue, tout en haut de la page.", ["Tu y trouves la NHL, la Ligue Magnus, la KHL, la Liiga, la NBA, le tennis et tous les championnats de foot."])),
    (r"(?:mot de passe|mon compte|un compte|se connecter|me connecter|connexion|deconnect\w*|m inscrire|inscription|pseudo|identifiants?)", 0, _r("Le compte sert au jeu « Pronos entre amis ». Tout le reste marche sans compte.", ["Mot de passe oublié ? Écris à l'admin : tu en recevras un nouveau."], [NAV("Pronos entre amis", "paris"), ("Écrire à l'admin", "url", "/demande")])),
    (r"(?:bugs?|beugs?|bugg?e|beugu?e|marche (?:pas|plus)|fonctionne (?:pas|plus)|plante|rame|lente?|bloque|charge (?:pas|plus)|erreur|page blanche)", 0, _r("Désolé pour la gêne. Essaie « Actualiser le site », dans la page « Plus ».", ["Téléphone un peu lent ? Dans « Plus », le mode fluide enlève les animations.", "Si ça continue, écris à l'admin en disant sur quelle page."], [NAV("Ouvrir « Plus »", "plus"), ("Écrire à l'admin", "url", "/demande")])),
    (r"(?:admin\w*|contact\w*|parler a (?:quelqu un|une personne|un humain)|ecrire a|signaler|reclamation|suggestions?)", 0, _r("Tu peux écrire à l'admin directement sur le site.", ["La réponse arrive au même endroit."], [("Écrire à l'admin", "url", "/demande")])),
    (r"(?:donnees? (?:personnelles?|privee?s?)|mes donnees|vie privee|rgpd|cookies?|espionn\w*|anonyme|(?:enregistr\w*|gard\w*) (?:mes|les) questions?)", 0, _r("Le site ne garde pas tes questions et ne les envoie à aucun autre service.", ["Il ne demande ni ton nom, ni ton e-mail, ni ton téléphone."], [("Lire les mentions légales", "url", "/mentions")], vie=1)),
    (r"(?:mentions legales|copyright|droits? d auteur|qui (?:a fait|gere|est derriere) (?:le|ce) site)", 0, _r("Tout est écrit dans les mentions légales, en bas de la page « Plus ».", (), [("Lire les mentions légales", "url", "/mentions")])),
    (r"(?:pronos? entre amis|entre (?:amis|potes|copains)|(?:avec|contre) (?:mes |des )?(?:amis|potes|copains))", 0, _r("« Pronos entre amis » : chaque personne donne ses pronos et gagne des points. Sans argent.", ["Il faut un compte gratuit : un pseudo et un mot de passe."], [NAV("Ouvrir le jeu", "paris")])),
    (r"(?:mode (?:sombre|nuit|noir)|dark mode|fond noir)", 0, _r("Il n'y a pas de mode sombre pour le moment.", ["Tu peux le demander à l'admin."], [("Écrire à l'admin", "url", "/demande")])),
    (r"(?:mode fluide|animations?|saccade\w*)", 0, _r("Dans « Plus », « Mode fluide » enlève les animations.", (), [NAV("Ouvrir « Plus »", "plus")])),
    (r"(?:lire (?:le |un |les |des )?(?:tableaux?|pronos?|stats|chiffres|pourcent)|debutant\w*|debuter|guide|tuto\w*|comprendre (?:le site|les pronos|les pourcent|les stats|les paris))", 0, _r("Commence par « Lire un prono » : tous les mots en simple, avec un exemple.", ["Et tu peux me demander un mot précis, par exemple « c'est quoi une cote ? »."], [("Lire un prono", "sm", ""), ("Le guide complet", "guide", "")], ["C'est quoi une cote ?", "C'est quoi une pépite ?"])),
    (r"(?:mis(?:es?)? a jour|actualis\w*|rafraichi\w*|(?:quand|a quelle heure|quelle heure) (?:sortent|arrivent|sort|arrive|sont)" + _G + r"(?:pronos?|pepites?|tickets?|compos?|compositions?|alignements?))", 0, _r("Les pronos sont prêts plusieurs heures avant les matchs, puis se mettent à jour tout seuls.", ["Les compositions officielles : environ 1 heure avant au foot, peu avant le match au hockey et au basket."])),
    (r"quel(?:le)?s? (?:sports?|ligues?|championnats?|competitions?)", 0, _r("Hockey, basket, tennis et foot.", ["Hockey : NHL, Ligue Magnus, KHL et Liiga. Basket : NBA. Tennis : ATP et WTA, les 500 meilleurs.", "Foot : Ligue 1, Premier League, Liga, Serie A, Bundesliga, coupes d'Europe et Coupe de France."])),
    (r"(?:pronos?|pepites?|tickets? (?:du site|securite|fun)|conseils?)", 2, _r("Dans la page « Pronos », en bas de l'écran.", (), [NAV("Ouvrir les pronos", "tips")])),
    (r"(?:gardiens?|goals?)", 2, _r("Dans la page d'un match, sous « Les gardiens ». Et dans la page de chaque équipe.", ["Tu peux aussi me demander « le gardien de Montréal ce soir »."])),
    (r"(?:classements?)", 2, _r("Dans « Plus », touche « Classement ».", (), [NAV("Voir le classement", "class")])),
    (r"(?:bilan|resultats?|reussites?|historique)", 2, _r("Dans la page « Bilan », en bas de l'écran.", (), [NAV("Ouvrir le bilan", "bilan")])),
    (r"(?:chercher?|trouver?)" + _G + r"(?:joueurs?|equipes?)", 1, _r("Écris son nom ici, dans la recherche.", ["Même avec une faute, je devrais trouver."])),
    (r"(?:joueurs?|equipes?|stats)", 2, _r("Écris son nom ici, dans la recherche. Ou ouvre « Plus », puis « Joueurs » ou « Équipes ».", (), [NAV("Chercher un joueur", "joueurs"), NAV("Voir les équipes", "equipes")])),
    (r"(?:mon ticket|panier)", 2, _r("« Mon ticket » s'ouvre depuis « Plus », ou depuis la page « Pronos ».", (), [NAV("Ouvrir mon ticket", "ticket")])),
]
_A = [(re.compile(" (?:" + p + ")(?= )"), n, r) for p, n, r in _A]
_OU = re.compile(r" (?:ou (?:est|sont|trouver|trouve|se trouve\w*|voir|je|on|puis je|peut on|aller)|trouve pas|comment (?:voir|trouver|acceder|aller)) ")
SOURCE = _r("Les % viennent d'un calcul fait par le site, avec de vrais matchs.", ["Il regarde le joueur (buts, temps de jeu, forme), son équipe, l'adversaire, le gardien et le lieu du match. Jamais la cote du joueur.", "Chaque soir, il compare ses % avec ce qui est vraiment arrivé.", "Les chiffres viennent de la NHL, de la Ligue Magnus, de la KHL, de la Liiga et d'ESPN."], [NAV("Les % sont-ils justes ?", "fiab")], ["C'est fiable ?"])
PAS_LA = _r("Je n'ai pas les corners, les cartons ni les fautes.", ["Je calcule les buts, les passes, les points, les rebonds, les scores et les victoires."])
_PAS = re.compile(r" (?:corners?|cartons?(?: jaunes?| rouges?)?|fautes?|possession|touches?|interceptions?|contres|mises en jeu|mises en echec) ")
def aide(Q, lg=""):
    """Une question sur le site lui-meme ? Sinon None."""
    T = Q["T"]; F = Q["F"]; com = "comment" in F; ou = bool(_OU.search(T))
    if re.search(r" (?:quel age|a partir de quel age) ", T): return MINEUR
    jour = Q["j"]["dit"] and not (com or ou)          # « ce soir » : c'est une question sur les matchs, pas sur le site
    for rx, n, r in _A:
        if (n == 3 or (not jour and (n == 0 or (n == 1 and com) or (n == 2 and ou)))) and rx.search(T): return {x: y for x, y in dict(VIE_IA if r.get("vie") and IA() else r, k="aide").items() if x != "vie"}
    if jour: return None
    if "source" in F and not (F & {"matchs"} and Q["j"]["dit"]): return dict(SOURCE, k="aide")
    if _PAS.search(T): return PAS_LA
    return None
