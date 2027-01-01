# -*- coding: utf-8 -*-
# =====================================================================
#  COMPRENDRE UNE QUESTION  -  « crosby va marké se soir ? »
#
#  1. La question devient une suite de mots simples (sans accent, SMS traduits).
#  2. On y cherche des joueurs et des equipes, meme mal ecrits.
#  3. On y cherche un sport, un moment, un pari, des nombres, et ce qui est demande.
#  Rien n'est garde, rien n'est envoye ailleurs. Utilise par reponses.py.
# =====================================================================
import re, threading, unicodedata
from datetime import date, timedelta

import jour

# ---------------- 1. les mots ----------------
SMS = {}
for _l in ("""ki=qui ke=que koi=quoi kwa=quoi kel=quel kelle=quelle kels=quels kan=quand kand=quand qd=quand cb=combien cbien=combien cmb=combien cmbien=combien combi1=combien pk=pourquoi pkoi=pourquoi
pq=pourquoi prk=pourquoi ajd=aujourd_hui auj=aujourd_hui aujourdhui=aujourd_hui ojd=aujourd_hui aujourdui=aujourd_hui dem1=demain dmain=demain 2main=demain demin=demain mtn=maintenant mnt=maintenant mtnt=maintenant stp= svp= plz=
jpp= mdr= ptdr= frr= frero= bro= gros= stpl= wesh=salut slt=salut cc=salut coucou=salut bjr=bonjour bsr=bonsoir yo=salut hello=salut hey=salut hola=salut mrc=merci thx=merci thanks=merci ds=dans bcp=beaucoup ya=y_a yaura=y_aura
tt=tout ts=tous tjrs=toujours tjr=toujours vs=contre jai=j_ai jsuis=je_suis jsui=je_suis chui=je_suis cest=c_est cetait=c_etait c=c_est keske=qu_est_ce_que kesque=qu_est_ce_que estce=est_ce eske=est_ce_que esq=est_ce_que esk=est_ce_que esque=est_ce_que estceque=est_ce_que
quesque=qu_est_ce_que kesako=c_est_quoi vrm=vraiment pronostic=prono pronostics=pronos pronostique=prono pronostiques=pronos stat=stats statistique=stats statistiques=stats marke=marque marker=marquer markera=marquera
swar=soir soar=soir pts=points pt=point reb=rebonds rebs=rebonds ast=passes asts=passes pds=passes 3pts=3_points 3pt=3_points fav=favori favs=favoris combi=combine combis=combines safe=certain safes=certains secure=certain
banker=certain euro=euros eur=euros balles=euros balle=euros boules=euros eu=euros pourcentage=pourcent pourcentages=pourcent proba=chances probas=chances probabilite=chances probabilites=chances chance=chances matches=matchs
bute=but goals=buts nhk=nhl nlh=nhl nba2=nba parit=pari paries=parier gagnera=gagner gagneront=gagner gagnerait=gagner marquera=marquer marqueront=marquer marquerait=marquer scorer=marquer scorera=marquer""").split():
    _a, _b = _l.split("=")
    SMS[_a] = _b.replace("_", " ")

def mots(q):
    """« McDavid, 2,5 buts + ? » -> ["mcdavid", "2v5", "buts", "plus"]"""
    t = unicodedata.normalize("NFC", str(q or "")[:200].lower()).replace("’", "'").replace("€", " euros ").replace("%", " pourcent ")
    t = re.sub(r"\bs[ûü]r(e?s?)\b", " certain ", t)        # l'accent dit que ce n'est pas « sur la glace »
    t = re.sub(r"(\d)[.,](\d)", r"\1v\2", t)
    t = re.sub(r"(\d)\s*\+", r"\1 ou plus ", t)
    t = re.sub(r"\b(\d+(?:v\d+)?)\s*e\b", r"\1 euros", t)
    W = []
    N = jour.nu(t).split()
    for i, w in enumerate(N): W += ["gros"] if w == "gros" and re.match(r"(?:match|affiche|cote|gain|ticket|favori|risque|pari|coup)", N[i + 1] if i + 1 < len(N) else "") else SMS.get(w, w).split()          # « gros » seul : « wesh gros »
    t = " " + " ".join(W[:40]) + " "
    for a, b in ((" se soir ", " ce soir "), (" se soire ", " ce soir "), (" c est est ", " c est "), (" d hier ", " hier "), (" hockey sur glace ", " hockey "), (" sa va ", " ca va "), (" sa veut dire ", " ca veut dire "), (" se passe ", " se deroule "), (" se passent ", " se deroulent "), (" s est passe ", " s est deroule "), (" passe t il ", " deroule t il "), (" clasico ", " real madrid barcelone "), (" classico ", " psg marseille ")): t = t.replace(a, b)
    t = re.sub(r" t (?=(?:nul|nulle|con|qui|une?|quoi|fort|fou|bete|sur|certain|la|le|mauvais\w*|genial\w*|trop|vraiment|pas) )", " tu es ", t)
    return t.split()

def nombre(w):
    """« 2v5 » -> 2.5 ; None si ce n'est pas un nombre."""
    if re.match(r"^\d{1,6}(v\d{1,3})?$", w): return float(w.replace("v", "."))
    return {"deux": 2.0, "trois": 3.0, "quatre": 4.0, "cinq": 5.0, "six": 6.0, "sept": 7.0, "huit": 8.0, "neuf": 9.0, "dix": 10.0, "vingt": 20.0, "cent": 100.0}.get(w)

def _rx(p): return re.compile(" (?:" + p + ")(?= )")
# des expressions ou un mot ressemble a un nom : « power play » n'est pas Owen Power, « back to back » n'est pas Oskar Bäck
_EXPR = _rx(r"(?:ligue|la|en|championnat) magnus(?! \w{4,}sen)|power ?plays?|back to back|day to day|jour le jour|hat ?tricks?|cash ?outs?|clean ?sheets?|free ?bets?|values? ?bets?|shut ?outs?|shoot ?outs?|over ?time|over under|play ?offs?|empty net|face ?offs?|mi temps|justes? prix|coup du chapeau|coups? de poker|bank ?roll|draw no bet|hors jeu|coupe stanley|stanley cup|ballon d or|coupe du monde|coupe d europe|premier trio|temps de glace|temps de jeu|mise en jeu|mises en jeu|all ?stars?(?: games?)?|winter classic|trade deadline|free agents?|cages? vides?|(?:gros|grosses?|beaux?|belles?|petite?s?|bons?|bonnes?) (?:matchs?|cotes?|affiches?|tickets?|gains?|risques?|favoris?|paris?|coups?|mises?)")
# ce qui est demande : plusieurs façons de le dire (sans accent)
RX = {k: _rx(v) for k, v in {
    "detresse": r"suicid\w*|me tuer|en finir|plus envie de vivre|envie de (?:mourir|crever)|(?:veux|vais|voudrais|voulais|prefere\w*) (?:mourir|crever)|me pendre|me faire du mal|mettre fin a mes jours|sauter (?:du|d un) (?:pont|toit|balcon)",
    "accro": r"accros?|addict\w*|(?:peux|peut) plus (?:de |arreter|m arreter)|dependan\w*|j ai tout perdu|perdu (?:tout|beaucoup|trop|gros)|(?:me|se) refaire|(?:recuperer|rattraper) (?:mes|ses|les) pertes|(?:peux|arrive|peut) (?:plus|pas)(?: a)?(?: m| s)? arreter|endett\w*|dettes?|ruine\w*|arreter (?:de (?:parier|jouer|miser)|les (?:paris?|jeux?)(?! \w)|le jeu|completement)|jeu excessif|probleme (?:de|avec le) jeu",
    "mineur": r"mineurs?|j ai 1[0-7] ans|moins de 18 ans|sans avoir 18 ans",
    "def": r"c est quoi|quoi (?:un|une)|qu est ce qu (?:un|une|on)|qu est ce que(?: c est)?|que veut dire|veut dire(?: quoi)?|ca veut dire|signifi\w*|definition|definir|expliqu\w*|sens de|c est koi|ca correspond a quoi",
    "comment": r"comment|ou (?:est|sont|trouver|trouve|se trouve|voir|puis je|je|on|aller)|peut on|on peut|je peux|puis je|possible de|tuto\w*|comment on",
    "hier": r"hier|avant hier|la nuit derniere|hier soir",
    "passe_": r"(?:a|ont|as|avait|avaient|ai)(?: t)?(?: il| elle| ils| on)?(?: deja| bien| pas| encore| ete)? (?:marque\w*|score|gagne|perdu|fait|mis|joue|inscrit|plante|passe|reussi|donne)|dernier (?:match|resultat)|derniere (?:nuit|soiree|journee)|resultats?|s est (?:fini|termine)|termines?|ca a donne quoi",
    "soir": r"ce soir|cette nuit|aujourd hui|tout a l heure|tonight|du soir|la soiree|du jour|tantot",
    "live": r"en ce moment|maintenant|en direct|direct|live|en cours|actuellement|scores?|ca donne quoi|combien il y a|il y a combien|ou en (?:est|sont)|mene(?:nt)?",
    "prochain": r"prochains?|prochaine fois|quand|quel jour|quelle heure|quelles heures|c est quand|bientot|date|jouent? quand",
    "but": r"buts?|marqu\w*|but+eurs?|buteuse|goal|plant(?:er|e|era)|inscri\w*",
    "passe": r"passes?(?: decisives?| de)?|passeurs?|assists?",
    "point": r"points?|pointeurs?",
    "decisif": r"decisi\w*|impliqu\w*|buteurs? ou passeurs?|marquer ou (?:faire une )?passer?",
    "deux": r"doubles?|doubler|(?:2|deux) (?:buts|points|fois)|multi points",
    "rebond": r"rebonds?|rebondeurs?",
    "trois": r"(?:3|trois) points|a (?:3|trois)(?: points)?|primes?|tirs? primes?",
    "gagne": r"gagn\w*|victoires?|vainqueurs?|remport\w*|l emport\w*|bat|battre|battra|battent|perd|perdre|perdra|win",
    "favori": r"favoris?|(?:meilleures?|quelles?|une?|les?) equipes?|quelle equipe",
    "nul": r"nuls?|matchs? nuls?|egalite",
    "sur": r"certaine?s?|surs|sures?|(?:plus|tres|bien|truc|ticket|pari|paris|joueurs?|valeur|buteurs?|choix|quasi|presque) surs?|secur\w*|prudents?|probables?|confiance|solides?|tranquilles?|moins risques?|moins risquee?s?|peu risquee?s?|plus de chances|meilleur(?:e|s|es)? (?:paris?|pronos?|choix|picks?|conseils?|coups?|joueurs?)|conseill?\w*|quoi (?:parier|jouer|miser|mettre|prendre|choisir)|(?:parier|miser|jouer|mettre|prendre|parie|mise|mets|prends|je joue|on joue) (?:sur )?(?:quoi|qui)|quel(?:le|s|les)? (?:joueurs?|equipes?|paris?|matchs?|buteurs?) (?:je |on |tu |me )?(?:prendre|jouer|miser|mettre|choisir|parier|prends?|mets?|mise|parie)|sur (?:quoi|qui) (?:parier|miser|jouer|je|on)|qui (?:parier|jouer|choisir|prendre)|idees?|pronos?|selections?",
    "pepite": r"pepites?|outsiders?|surprises?|surprenan\w*|gross?es? cotes?|belles? cotes?|cotes? (?:elevees?|hautes?|interessantes?)|values?|inattendu\w*|coups? (?:tordu|de poker)|underdogs?|sous cotes?",
    "ticket": r"tickets?|combines?|combinaisons?|multiples?|coupons?|grilles?|multi",
    "fun": r"fun|fous?|folle|risques?|risquee?s?|gros|enormes?|jackpot|delire|ose",
    "stats": r"tous les combien|toutes les combien|stats|saison|moyennes?|forme|derniers matchs|serie|nombre de|historique|carriere|fiche|profil|perfs?|performances?|chiffres|combien de (?:buts?|points?|passes?|rebonds?|matchs?)|combien (?:de fois )?(?:il )?a(?: t il)? marque",
    "blesse": r"blesse\w*|blessures?|absents?|absences?|forfaits?|infirmerie|dispo\w*|indispo\w*|titulaires?|remplacants?|compos?|composition\w*|suspendu\w*|alignements?|line ?ups?|retour|revient|joue(?:ra)? t il|va(?: t il)? jouer|manque\w*|manquant\w*|convoque\w*|sur le banc|malades?",
    "gardien": r"gardiens?|goalies?|goalers?|portiers?|keepers?|arrets?|blanchissages?|clean sheets?",
    "classement": r"classements?|classee?s?|premiers? (?:du|de|en|au)|leaders?|rangs?|positions?|tableau|places?|qui est (?:premier|en tete|dernier)|en tete|derniers? (?:du|de|de la|en|au) (?:championnat|classement|ligue|premier|serie|liga|bundesliga|nhl|khl|nba|liiga|magnus|l1|pl)|lanterne rouge|relega\w*",
    "top": r"meilleur\w*|tops?|(?:plus|maximum) de (?:buts|points|passes|rebonds)|qui domine",
    "cote": r"cotes?|payee?s?|rapporte\w*|odds?",
    "matchs": r"matchs?|rencontres?|affiches?|programme|calendrier|qui joue|y a quoi|quoi (?:ce soir|demain|au programme)|jouent?|au menu|planning|regarder",
    "heure": r"heures?|quand|quel jour|date",
    "ouvert": r"(?:plus|beaucoup|max|maximum) de buts|ouverts?|spectac\w*|over|plus de [0-9v]+ buts|moins de [0-9v]+ buts|prolifiques?|combien de buts|nombre de buts|(?:les )?(?:2|deux) equipes marquent|but partout|btts",
    "exact": r"score exact|scores exacts|quels? scores?|score final|score probable|ca (?:va )?fini\w* (?:a )?combien|resultat exact|prono(?:stic)? de score",
    "fiable": r"fiab\w*|(?:as|a|ont|avez|avoir)(?: tu| t il)?(?: souvent| toujours| vraiment| deja)? raison|taux de reussite|reussite|ca marche (?:vraiment|bien)|marche vraiment|vraiment marcher|arnaques?|serieux|credibles?|bilan|(?:paris|pronos?|pepites?|tickets?)(?: du site)? (?:passes?|gagnes?|valides?|reussis?)|se trompe\w*|tu te trompes|combien (?:de )?(?:paris|pronos?|tickets?) (?:sont |ont )?(?:ete )?(?:passes?|gagnes?|reussis?)|faire confiance",
    "source": r"calcul\w*|d ou (?:viennent|vient|sortent|sort)|base(?:s)? sur|algorithme|comment (?:tu|le site|vous) (?:sait|sais|fait|fais|trouve\w*|savez|faites)",
    "garanti": r"(?:100|cent) pourcent|a coup sur|a coup certain|garanti\w*|sans risque|truque\w*|(?:devenir|etre) riche|gagner (?:de l argent|sa vie|ma vie|a tous les coups|a coup|toujours|tout le temps|tous les jours)|argent facile|vivre des paris|martingales?|methodes?|astuces?|infaillible",
    "mise": r"combien (?:miser|mettre|parier|jouer|je (?:mets|mise|dois|parie|joue)|dois je|faut il (?:miser|mettre))|quelle (?:mise|somme)|mises?|miser combien|mettre combien|gerer (?:mon|son) (?:argent|budget)|bankroll",
    "chances": r"chances|pourcent",
    "cotepour": r"cote (?:de|a) [0-9v]+",
    "moi_ticket": r"mon ticket|mes tickets|mon combine|ma selection|mon panier|mon pari",
    "moi_gains": r"mes gains|mes pertes|mon carnet|mes(?: vrais)? paris|combien (?:j ai|ai je) (?:gagne|perdu)|j ai (?:gagne|perdu) combien|mon bilan|mes resultats",
    "moi_budget": r"mon budget|(?:me|m) reste(?: t il)?(?: \w+){0,3} (?:combien|argent|sous|budget|ce mois(?: ci)?|euros?|a jouer|pour jouer)|combien(?: \w+){0,3} (?:me|m) reste(?: t il)?|ou (?:part|passe|va|vont|partent) (?:tout )?(?:mon|mes) (?:argent|sous|euros?)|mes depenses|combien (?:j ai|ai je) (?:depense|mise|joue)\w*|mon point faible|ce que j ai depense|limite (?:de |des )?(?:mises?|depenses?|pertes?|budget)",
    "moi_fav": r"mes favoris|mes joueurs|mes alertes|mes equipes",
    "salut": r"bonjour|bonsoir|salut",
    "merci": r"merci\w*|super|genial\w*|parfait|cool|nickel|bravo|bien joue|je t aime|trop fort|excellent|top",
    "cava": r"ca va|tu vas bien|comment (?:vas tu|tu vas|ca va)|la forme|quoi de neuf",
    "hors": r"comment (?:on |se |tu |ca se )?di[ts]\w*(?: \w+){1,4} en \w+|(?:mot|phrase)(?: \w+){1,4} en (?:anglais|espagnol|italien|allemand|russe|arabe)|meteo|quel temps|temps (?:fait|qu il fait)|il (?:pleut|neige)|la capitale|president\w* (?:de|du|des)|recettes?|traduis|traduction|traduire|horoscope|astrologie|poeme|code postal|combien font|racine carree|devoirs?|dissertation|bitcoin|crypto\w*|bourse|elections?",
    "heure_": r"quelle heure (?:est|il|est il|il est)|il est quelle heure|t as l heure|on est quel jour|quel jour (?:on est|sommes nous|est on|est ce|est il)|quelle (?:est la )?date(?: (?:on est|sommes nous))?|date du jour|la date d aujourd hui",
    "quies": r"qui (?:t |tu )?a (?:developpe|programme|invente|construit)|ton createur|qui est ton|es tu (?:reel|vivant\w*|reelle)|qui es tu|tu (?:es|est) qui|t es qui|(?:es tu|tu es|t es|c est) (?:une?|quel) (?:ia|robot|bot|humain|machine|intelligence \w*)|comment tu t appelles?|ton nom|qui (?:t )?a (?:cree|fait|code)|createur|une ia|intelligence artificielle|chatgpt|chat gpt|gpt",
    "aide": r"(?:que|quoi) (?:sais|peux) tu(?: faire)?|tu (?:sais|peux) (?:faire )?quoi|tu sais faire quoi|a quoi (?:tu sers|sert|ca sert)|tu sers a quoi|quelles? questions?|que puis je|aide|aide moi|help|comment ca marche|ce site|le site sert|poser (?:comme )?questions?",
    "insulte": r"connards?|con|conne|putes?|merde|salope|encule\w*|fdp|ntm|tg|ta gueule|batard|abruti|debile|idiot|nique\w*|bouffon|clochard|pd|bordel|chier|nul a chier|(?:tu es|t es|c est|es|est|site|trop|vraiment|bien|appli|ia|bot) nul(?:le)?s?|tu sers a rien|sert a rien|mauvais site|site pourri|pourri",
    "blague": r"blagues?|raconte|chante|dessine",
    "bye": r"au revoir|bye|a plus|a demain|bonne nuit|bonne soiree|ciao",
    "pourquoi": r"pourquoi|raisons?|explique|justifie|qu est ce qui fait|comment ca se fait",
    "autre": r"(?:un|une|d) autres?|encore|autre chose|la suite|suivants?|change|remplace|plus d idees",
    "ailleurs": r"tennis|rugby|top 14|formule 1|f1|moto ?gp|mma|ufc|boxe|handball|hand|volley\w*|cyclisme|velo|tour de france|golf|baseball|mlb|nfl|football americain|ski|biathlon|natation|petanque|e ?sports?|dota|csgo|judo|athletisme|cheval|chevaux|pmu|tierce|quinte|poker|loto|euromillions?|euroleague|betclic elite|pro b|ligue 2|mls|ahl|shl",
    "chaine": r"chaines?|canal|dazn|bein|quelle chaine|tele|television|streaming|stream|regarder|diffus\w*|retransmi\w*",
    "ensemble": r"ensemble|tous les (?:2|deux|3|trois)|les (?:2|deux)|en combine|dans le meme ticket",
    "ouou": r"ou|plutot|entre|compar\w*|contre|mieux|meilleur|face a|qui de|lequel|preferes?|versus",
    "champion": r"champion\w*|titre|stanley cup|coupe stanley|remporter (?:la|le)|gagner la (?:ligue|coupe|premier|liga|serie|bundesliga|nba|nhl|stanley|champions)|trophee|ballon d or|mvp|play ?offs?|series eliminatoires",
}.items()}

# un sport ou une competition ecrits dans la question
SPORTS = (("nhl", "nhl|lnh|ligue nationale|hockey nord americain"), ("khl", "khl|russie|hockey russe|championnat russe"), ("liiga", "liiga|finlande|finlandais\\w*"), ("magnus", "ligue magnus|magnus(?! \\w{4,}sen)|hockey francais|championnat de france de hockey|championnat francais de hockey"), ("nba", "nba|basket\\w*"),
          ("foot", "foot\\w*|soccer"), ("hockey", "hockey"))
LIGUES = (("l1", "ligue 1|l1|ligue1|championnat de france|championnat francais"), ("pl", "premier league|pl|epl|angleterre|championnat anglais|premiere? ligue|premiere league"), ("liga", "liga|espagne|championnat espagnol"), ("sa", "serie a|italie|calcio|championnat italien"),
          ("bl", "bundesliga|allemagne|buli|championnat allemand"), ("ucl", "ligue des? champions?|ldc|champions league|c1"), ("uel", "ligue europa|europa league|europa|c3"), ("uecl", "ligue conference|conference league|conference|c4"), ("cdf", "coupe de france|cdf"))
_SP = [(s, _rx(p)) for s, p in SPORTS]; _LI = [(s, _rx(p)) for s, p in LIGUES]
_PAS_NBA = re.compile(r" (?:gardiens?|goal|goals|buts?|buteurs?|pointeurs?|arrets?|blanchissages?|match nul|double chance) ")          # des mots du hockey et du foot, jamais du basket
JOURS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
MOIS = ("janvier", "fevrier", "mars", "avril", "mai", "juin", "juillet", "aout", "septembre", "octobre", "novembre", "decembre")

# les petits mots : jamais un nom de joueur a eux seuls
VIDE = set("""a au aux ai as avez avons ont avait avoir aura auront auras aurait all alors apres assez aucun aucune aussi autant autre autres avant avec beau beaucoup belle bien bon bonne bonnes bons bout c ca car ce ceci cela celle celles celui ces cet cette ceux chaque chez chose
comme comment compte contre cours croire crois croit d dans de debut deja dehors depuis des dernier derniere derniers dernieres dessous dessus dire dis dit dites doit dois donc donne donner donnes du duquel elle elles en encore enfin ensuite entre envie est et etait etaient ete etes etre eu eux faire fais fait
faites faut fin fois font grand grande gros grosse hein heure heures hui i il ils j jamais je jour jours juste l la laquelle le lequel les lesquels leur leurs long loin lors lui m ma mais mal me meilleur meilleure meilleurs meilleures meme memes merci mes mettre mets met mieux mis mise moi moins mois mon monde
n ne ni non nos notre nous nul nulle on ou oui p par parce pareil parmi partie parle parler part pas pendant pense penser penses pere petit petite peu peut peuvent peux place plus plutot point points pour pourquoi pourquoi pouvoir premier premiere prendre prend pres prevu prevus puis puisque qu quand quel quelle quelles
quels qui quoi quelque quelques rien s sa sais sait sans sauf savoir se selon ses seul seule si sinon soit son sont sous souvent suis super sur t ta tant te tel telle temps tes tete tiens toi ton toujours tour tous tout toute toutes trop tu un une uns va vais vas vers veut veux voir vois voit voila vont vos votre vous vrai vraie vraiment vue y
aujourd soir soiree nuit demain hier semaine weekend week end annee an ans mois minute minutes seconde moment maintenant lundi mardi mercredi jeudi vendredi samedi dimanche janvier fevrier mars avril mai juin juillet aout septembre octobre novembre decembre
match matchs joue joues jouer joueur joueurs jouent jouera equipe equipes club clubs ligue ligues sport sports hockey foot football basket glace terrain stade patinoire saison coach entraineur arbitre public
deroule deroulent but buts marque marques marquer marqueur buteur buteurs passe passes passeur passeurs decisif decisive decisifs pointeur pointeurs rebond rebonds panier paniers trois deux quatre cinq six sept huit neuf dix vingt trente quarante cinquante cent mille double triple gagne gagner gagnant gagnants perd perdre perdu victoire defaite nul egalite score scores resultat resultats
pari paris parier parie parieur parieurs cote cotes ticket tickets combine combines pepite pepites prono pronos chance chances pourcent euros argent gain gains mise miser budget certain certains certaine surs sure fiable fiables probable probables risque risques favori favoris outsider surprise surprises
stats forme classement tableau blesse blesses absent absents gardien gardiens titulaire remplacant compo composition direct live prochain prochaine prochains programme affiche liste idee idees conseil conseils
site appli application page compte mot question questions reponse aide bonjour bonsoir salut coucou merde con truc trucs chose machin genre exemple cas possible besoin savoir connaitre connais connait explique expliquer signifie calcul calculer comparer compare versus regarder regarde chaine tele
nba nhl khl liiga ligue1 l1 pl ldc vie ville pays france italie espagne angleterre allemagne finlande russie europe champion champions coupe finale demi quart league premier serie bundesliga europa conference
finir finira finiront finiraient finirait finissent fini finis finie termine termines terminer terminera terminent vite lent fort forte faible haut bas gauche droite nouveau nouvelle ancien jeune vieux seul meme ok ouais nan peutetre quasi presque environ autour minimum maximum moyenne total nombre numero
toi moi lui eux soi hello bye stop go top cool fun fou folle grosse petite ligne lignes tir tirs temps place places rang tour groupe poule journee phase aller retour domicile exterieur
j ai c est qu il elle quon dun dune deja cash out value btts over under handicap bankroll boost booste freebet systeme simple simples multiple""".split())

# les mots courants du français : ils ne sont jamais pris pour un nom mal ecrit (« riche » n'est pas « La Roche », « combien » n'est pas « Comrie »)
FR = set("""abord absolument accident accord achat acteur actif action activite actuel actuelle admin admirable adorable adresse adulte affaire affichage afrique age agence agreable aille ailleurs aimable aimerais aimerait aine ainsi air alcool
algerie algerien allais allait allemand allez allons alter amateur americain americaine amerique ami amie amour amoureux ampoule amusant ancienne ancre andorre android anglais anglaise animal animaux anniversaire annonce annoncee
anonyme aout appareil apparemment appart appartement appartient appel appli application apprendre apprends appris approximatif arbre argentin argentine arme armee armenie armoire article artificiel artificielle artiste asie askip
assiette assis attaque atteindre attend attendre attends attendu attentif attention australie automatique automne autrement autriche avais avenir aventure aviez avion avis avocat avril away axe ayant back baguette bah bain balance balek
balle banc bande bank banque barre barriere base basse bateau battable batterie battu bavarde beaute bebe belge belgique ben benin best bete bielorussie bientot biere bijou billet biscuit bizarre bjr blabla blanche bleu bleue blond
blonde boire bois boisson boit boite bolivie bonheur bonjour bonsoir bonus bord boss bouche boule boulot bourse bouteille boutique bouton boxe branche bras bref bresil bresilien brillant bruit brune bsr bu bulgarie bureau burkina bus
cadeau cadre cafe calculatrice calme cameroun camion campagne canada canape capable capitale caractere carre carte carton case casque casserole cause cave cc celebre centaine centre cents cependant certainement certes cerveau chaise
chaleur chambre champ changement chanson chant chantier chapeau chat chaud chaude chaussette chaussure chef chelou chemin chemise cher chere cheveu cheveux chiant chien chiffre chili chine chinois chocolat choisi choisir choisis choisit
choix chomage chouette chrome chrono chypre ciao ciel cigarette cinema clair claire clairement class classe classement classique clavier cle client clim climat coach cochon code coeur coin colere colis college collegue colombie colonne
combat comedie commande commencement commerce communaute compagnie comparaison competition complet complete completement complexe complique compliquee comportement compose comprend comprendre comprends compris compte concert concours
concret condition conduire conduite confiance confortable conge congo connaissance connu consequence construire contact content contente contenu contient contraire contrat controle convaincu conversation convient copain copie copine
coree corner corps correct correcte correction costume cotisation coucou coude couleur couloir coup couple courage couramment courant courante courbe courir courrier course court courte cousin cousine couteau couverture couvrir craindre
crampon cran createur createurs creatif cree creee crime crise critique croatie croix cru cruel cuba cuire cuisine culture curieuse curieux cycle cyclisme dac danemark danger dangereuse dangereux danse data date davantage debat debout
decembre decevoir decision decu dedans defaut definitif degre dejeuner delai delicat delicieux demarche demie dent depart departement depense deplacement depot dernierement derriere descendre desert deso desole desolee desormais dessert
dessin dessous detail detruire dette deuil devais devait devant developpement devenir devient devoir devraient devrais devrait diable diagramme dictionnaire dieu difference difficile difficilement difficulte digne dimension diner
diplome directeur disait discours discret discussion disent disponible disque distance divers dizaine docteur document doigt domaine dommage donnee dormir dors dort dos dossier douce doucement douleur doute doux douzaine douze drap
drapeau drogue droit drole dsl duo dur durable dure duree eau ecart echange echarpe echec ecole economie economique ecosse ecran ecrire ecris ecrit ecriture education effet efficace effort egal egale eglise egypte election elegant
elephant eleve email emission emotion emploi employe encaisse encaissement enchere endroit enerve enfant enfer ennemi ennui ennuyeux enorme enormement enquete ensemble entendre entends entendu entier entierement entrainement entraineur
entree entreprise enveloppe envoye epais epaule epoque equateur equation equipement erreur escalier espace espagnol espece espoir esprit esquive essai essence essentiel estonie etage etais etant etat etats eteindre eteint ethiopie
etoile etonnant etrange etranger etude etudiant euh euro europe europeen europeenne evenement evidemment evident evolution exactement examen excellent exceptionnel excuse exercice existence experience explication expression exterieur
extraordinaire extreme facile facilement facteur facture faim faisais faisait fallait falloir fameux familial famille fan fantastique fantome fasse fatigue faudra faudrait fausse faute faux favorable feinte feminin femme fenetre fer
fera ferai ferais ferait feras ferme feront ferveur fete feu feuille fevrier fiche fiction fidele fier fiere fievre figure filet fille film fils final finale finalement financier fine fini finir finis finissent finit finlandais fixe
flamme fleur flou foi folie fonction fond font force forcement foret forfait formation formidable formule fortune foudre foule four fourchette fous fout foutre foyer fragile fraiche frais franc francais francaise frequemment frequent
frere frerot froid fromage front frontiere fruit fumee furieux futur gabon gagne game gamin gant garage garantie garcon gare gars gateau gaz gel genant general generalement generation genou gens gentil gentille georgie geste ghana
gigantesque glace glacon global goal golf gourmand gouter gouvernement grace graine grammaire grandir grandit graphique gras gratuit grave grec grece grele grenouille grippe gris grise grossir groupe guere guerre guide guinee guitare
habibi habitude habituel habituellement haha haie haine haiti handball handicape hasard haute hauteur hello herbe heros heureuse heureusement heureux hey hi hihi histoire historique hiver hockeyeur hola hollandais hollande home homme
hongrie honnete honneur honte hopital horaire horreur horrible hors hotel hourra huawei huile hum humain humeur humide humour icone ideal identique identite idiot illegal image immediat immediatement immense immeuble immobile impatient
important importante impossible impot impression impressionnant incapable incendie inconnu incroyable inde independant indispensable individu industrie inferieur info information infos ingenieur initial injuste injustice innocent
inquiet inquietude inscription insecte instant instantane institution instrument intelligence intelligent intelligente intense intention interessant interessante interet interieur international interne internet intervient interview
intime inutile invisible iphone ira irait irak iran iras irlande iront islande israel italien jaloux jamaique jambe jambon janvier japon japonais jardin jauge jaune jeu jeunesse jeux joie joli jolie jouet journal journaux joyeux jsais
jsp judo juge jugement juillet juin jupe juridique jury jusqu jusqua jusque justement justice kenya khey khouya kiffe kiffer kilo kilometre lacet laid lait lame lampe langage langue lapin large larme latte lecon lecture leger legere
legerement legume lente lentement lettonie lettre liban liberte libre licence lien lieu light limite liquide lire lis liste lit litteraire lituanie live livre livreur local logement logiciel logique loi lointain loisir lol longtemps
longue lorsqu lorsque loss lourd lourde lu lumiere lune lunettes lutte luxe luxembourg machine madame magasin magazine magnifique mai maigre mail maillet maillot main maintien maintient maire maison maitre majorite majuscule malade
maladie maladroit malgre malheureusement malheureux mali malin malte maman manche maniere manteau marche marge mari mariage marin maroc marocain marron mars masculin masque masse materiel maths matiere matin matinee mauvais mauvaise
maximal mec mecanique mechant medecin medical medicament memoire menace menage mensonge mental mentir menu mer merde mere merveilleux message metal meteo metier metre metro meuble meuf meurt mexique mi micro midi miel mignon milieu
militaire millier million mince mine mini ministre minuit minus minuscule minute miracle miroir mission mobile moche mode modele moderne modeste modifie moindre moitie moment monaco monde mondial monnaie monsieur montagne montant montre
moral morale morceau mort moteur moto mou mouais mouche mourir mourrir mouvement moyen moyenne muet municipal mur musee musical musique mystere mysterieux naissance naitre natation nation national nature naturel naturellement navigateur
navire neanmoins necessaire negatif neige nerveux net neuf neutre nez niger nigeria noir noire nom nope nord normal normale normalement norvege notamment note notification notifications nourriture nouveaute nouvelle novembre nuage
nucleaire objectif objet obligatoire observation obtenir obtenu obtient occasion occupe ocean octobre odeur oeil oeuf oeuvre offert office officiel officielle offre offrir oiseau oiseaux okay okey ombre oncle onglet onze opera operation
opinion opposition option orage ordi ordinaire ordinateur ordre oreille organisation original origine osef ouest ouf outil ouverture ouvrage ouvre ouvrier ouvrir paie pain paire paix pakistan palais pale palestine palet palier panique
panneau papa papier papillon paquet paradis paraguay parait paraitre parc pardon parent parfaitement parfois pari parieur parieuse parking parole partenaire parti participation particulier particulierement partir partira partout passage
passager passeport passion passionnant pate patience patient patron pause pauvre pays paysage peau peche peindre peine peinture peloton penalite penible pensee perde perdu periode permanent permet permettre permis permission perou perso
personnage personne personnel personnelle personnellement perte petanque peuple peur photo phrase physique piano piece pied piege pierres pile pilote pire piscine piste pizza placard plafond plage plaire plaisait plaisir plait plan
planche planete plante plat plateau plateforme play player plein pleine pleut pleuvoir pluie plume poche poesie poids poignet poil poing point pointeur poisson poli police politesse politique pologne pomme pont populaire population port
portable porte portugais portugal positif position possibilite poste pot pote poteau potentiel poto poubelle poule poulet poumon poupee pourcent pourra pourrais pourrait pourras pourront pourtant pouvais pouvait power pratique
pratiquement precis precisement prefere preferee preference prends presence present presentation presente president presque presse pression pret prete preuve previent priere primaire prince princesse principal principalement principe
printanier printemps priorite pris prise prison prive privee prix probabilite probas probleme procedure proces processus prochainement produire produit prof professeur profession professionnel profil profit profond profondeur progres
projet promenade promesse promet promettre promis promotion pronostic pronostiqueur proposition propre protection province provisoire ptn publicite puck puisqu puissance puissant puisse punition pur puree putain pyjama qualite quant
quantite quart quartier quatorze quelqu quelquefois queue quinze quoique quota quotidien race racine radio rage raison raisonnable rang rangee rapide rapidement rapport rare rarement rat ratio rayon reaction realite recemment recent
recette recevoir recherche recois recoit recommandation record recrutement recu reduction reel reelle reellement reference reflexion reforme refus regard regime region regional registre regle regulier regulierement rejoindre rejouant
relatif relation religieux religion relou relu remarquable remarque remet remise remplacement remplir rendement rendez rendre rends rendu repart repas repere repond repondre reponds repondu reportage repos representation republique
reseau reserve residence resistance respect responsable ressource restaurant reste retard retient retraite reunion reussi reussir reussit reussite reve reveil revenir revenu reviendra reviens revient revolution revu revue rhume riche
richesse ride rideau ridicule rigolo ring rire risque rit riviere riz robe robinet robot roi role roman rond ronde rotation roue rouge roumanie route royal royaume ruban rude rue rugby ruine rumeur rural russe rwanda rythme sable sac
sache sacre sacrifice safari safe sage sah sain salade salaire sale salle salon salut samsung sandwich sang sante sapin satisfaction satisfait sauce saura saurait sauvage save savon scene schema science scientifique scolaire score
seance sec seche seconde secret secretaire secteur securite sein seize sejour sel selection semblable senegal sens sensation sensible sent sentiment sentir septante septembre sera serai serais serait seras serbie serieusement serieux
seront serpent serre serrure sers sert serveur servi service serviette servir seum severe sexe sexuel sexy shot siecle siege signal signature signe silence silencieux simple simplement sincere sincerement singe site situation skate
slovaquie slovenie slt social societe soeur soient soif soin soixante sol soldat soleil solide solution sombre somme sommeil sommet sorcier sors sort sorte sortent sorti sortie sortir souci soudain soudainement soupe souple source
sourire souris soutien soutient souvenir souviens space special speciale specialement specifique spectacle splendide sponsor stable stade stage standard stat station statue statut strategie strict structure studio stupide style stylo
succes sucre sud suede suedois suffire suffisamment suffisant suffit suisse suite suivant suivante suivi suivie suivre sujet superieur supermarche supplementaire supporter supprime surf surface surprendre surveillance symbole sympa
sympathique syrie table tableau tache tactique tag taille taire talent tandis tante tantot tapis tard tarif tasse taux taxe taxi tchad tcheque team technique technologie telephone tellement temoin temperature tempete temple temporaire
tendance tendon tendre tenir tennis tension tente tenu terme terre terrible terriblement test tete texte thailande theatre theme theorie tient tigre timbre time tir tireur tissu titre tkt togo toilette toit tomate tombe tort tortue tot
total totalement touche tournoi toutefois tqt trace tradition traduction trahison train trait traitement trajet tranche tranquille tranquillement transfert transparent travail travaux travers treize trentaine tresor tribunal triche trio
triste tristement tristesse trottoir trou troupe tube tunisie tunisien turquie type ukraine un unique uniquement unis universel urgence urgent uruguay usa usage usine utile utilisateur utilite vacances vache vague vaisselle valable
valent valeur valise vallee valoir vampire vapeur varie variete vase vaste vaut vecu vehicule veille vend vendeur vendre vendredi vendu venezuela venir vent vente ventre venu verite verra verras verre verrou version vert verte veste
vestiaire vetement viande victime vide video vieillesse viendra viens vient vietnam vif vigne village vingtaine violence violent violet virage virgule virus visage visible visite vit vitesse vitre vitrine vivant vivre vocabulaire voici
voie voient voile vois voisin voisine voiture voix volant volcan volley volonte volontiers vote voudra voudrais voudrait voulais voulait voulez voulons voyage voyait wagon wallah wesh win xd xiaomi yep yes yeux yo youpi zelande zero
zone zoo zut""".split())
# les verbes courants, sans leur fin : « regard » pour regarde, regarder, regardait...
_VB = set("""abonn adapt aid aim ajout ajust allum amen amus appel appell apport arrang arret arriv assist associ assur attir augment avanc avou baiss batt bavard bloqu boug brul cach calm cash cass caus chang chant charg cherch choqu clignot coll
command commenc compar complet compliqu compos compt concern confirm connect consult continu control convert copi corrig couch coup cout cre cri critiqu crois cuisin cumul decal decid declar deconnect defend demand demarr depass depend
depens depos derang desinscri dessin detest devin diminu discut domin donn double dout dribbl dur echang echou ecout effac elimin emmen empech employ encaiss enchain enerv engag enlev ennuy enregistr envoi envoy esper essay estim etudi
evit examin exist explos exprim fach fatigu feint ferm filtr fix forc form frapp fum gagn gard gen ger glan gliss grandi gratt gravi grimp habit ignor imagin import impos imprim indiqu inform inquiet inscri install interess invent invit
jet jug lach laiss lanc lav lev limit livr lou mang manqu march marqu melang men ment mesur mis modifi mont montr multipli nettoy not occup organis oubli pari parl partag particip pass pay pech pens perd pes plac plafonn plant pleur
plong port pos possed pouss precis prefer prepar present press profit progress pronostiqu propos proteg prouv provoqu publi quitt racont rafraich ramen rappel rappell rat realis recherch recommand recommenc recuper reflechi refus regard
regl regrett rejou relanc remarqu remball rembours remont remplac rencontr renseign rentr repar repet repos represent respect rest retir retourn retrouv rev reveill rigol ripost risqu roul sauv score sembl separ serv signal signifi
simplifi simul soign sonn souhait stress suppos supprim surveill tacl telecharg tent termin test tir tomb touch tourn trait travaill travers trich tripl tromp trouv utilis valid vari verifi vis visit vol vot voyag""".split())
_FIN = ("e", "es", "ent", "er", "ez", "ee", "ees", "es", "ais", "ait", "aient", "ant", "ons", "era", "eras", "erai", "erais", "erait", "eront", "ement", "a", "ai")
_VU = {}
def connu(w):
    """Ce mot est-il un mot courant (ou un mot que la recherche comprend) ? Alors ce n'est pas un nom mal ecrit."""
    v = _VU.get(w)
    if v is None:
        if len(_VU) > 4000: _VU.clear()
        q = " " + w + " "
        v = _VU[w] = w in VIDE or w in FR or w in VOC or (w[-1:] in "sxe" and (w[:-1] in FR or w[:-1] in VIDE)) or (w[-2:] == "es" and w[:-2] in FR) or any(w.endswith(f) and w[:-len(f)] in _VB for f in _FIN) or any(r.search(q) for r in RX.values()) or any(r.search(q) for _s, r in _SP + _LI)
    return v

# les noms que les gens donnent aux equipes et aux joueurs : (sport, code) ou (sport, nom du site)
_AL = """habs=nhl:MTL canadien=nhl:MTL canadiens=nhl:MTL leafs=nhl:TOR maple=nhl:TOR avs=nhl:COL avalanche=nhl:COL bolts=nhl:TBL lightning=nhl:TBL canes=nhl:CAR caroline=nhl:CAR preds=nhl:NSH sens=nhl:OTT senateurs=nhl:OTT nucks=nhl:VAN caps=nhl:WSH pens=nhl:PIT pingouins=nhl:PIT penguins=nhl:PIT
isles=nhl:NYI islanders=nhl:NYI hawks=nba:ATL blackhawks=nhl:CHI wings=nhl:DET knights=nhl:VGK vegas=nhl:VGK mammoth=nhl:UTA mammouth=nhl:UTA jackets=nhl:CBJ cbj=nhl:CBJ kraken=nhl:SEA habitants=nhl:MTL oil=nhl:EDM floride=nhl:FLA panthers=nhl:FLA bruins=nhl:BOS sabres=nhl:BUF flames=nhl:CGY ducks=nhl:ANA sharks=nhl:SJS
canucks=nhl:VAN jets=nhl:WPG devils=nhl:NJD flyers=nhl:PHI blues=nhl:STL wild=nhl:MIN stars_de_dallas=nhl:DAL dallas_stars=nhl:DAL oilers=nhl:EDM predators=nhl:NSH hurricanes=nhl:CAR capitals=nhl:WSH senators=nhl:OTT
sixers=nba:PHI 76ers=nba:PHI mavs=nba:DAL mavericks=nba:DAL wolves=nba:MIN timberwolves=nba:MIN cavs=nba:CLE cavaliers=nba:CLE blazers=nba:POR clips=nba:LAC clippers=nba:LAC dubs=nba:GS warriors=nba:GS okc=nba:OKC thunder=nba:OKC lakers=nba:LAL celtics=nba:BOS bulls=nba:CHI heat=nba:MIA nuggets=nba:DEN knicks=nba:NY nets=nba:BKN
suns=nba:PHX rockets=nba:HOU grizzlies=nba:MEM pelicans=nba:NO,liiga:PEL raptors=nba:TOR pacers=nba:IND pistons=nba:DET bucks=nba:MIL hornets=nba:CHA wizards=nba:WSH jazz=nba:UTAH magic=nba:ORL spurs_de_san_antonio=nba:SA golden_state=nba:GS nouvelle_orleans=nba:NO
psg=foot:Paris_Saint-Germain paris_sg=foot:Paris_Saint-Germain paname=foot:Paris_Saint-Germain om=foot:Marseille ol=foot:Lyon losc=foot:Lille asm=foot:Monaco ogcn=foot:Nice rcl=foot:Lens srfc=foot:Stade_Rennais rennes=foot:Stade_Rennais rcsa=foot:Strasbourg tfc=foot:Toulouse sb29=foot:Brest hac=foot:Le_Havre
barca=foot:Barcelona barcelone=foot:Barcelona fcb=foot:Barcelona real=foot:Real_Madrid real_madrid=foot:Real_Madrid atletico=foot:Atlético_Madrid atleti=foot:Atlético_Madrid atletico_madrid=foot:Atlético_Madrid seville=foot:Sevilla valence=foot:Valencia betis=foot:Real_Betis bilbao=foot:Athletic_Club sociedad=foot:Real_Sociedad majorque=foot:Mallorca
city=foot:Manchester_City man_city=foot:Manchester_City mancity=foot:Manchester_City united=foot:Manchester_United man_united=foot:Manchester_United man_u=foot:Manchester_United manu=foot:Manchester_United man_utd=foot:Manchester_United gunners=foot:Arsenal reds=foot:Liverpool spurs=foot:Tottenham_Hotspur,nba:SA tottenham=foot:Tottenham_Hotspur villa=foot:Aston_Villa
palace=foot:Crystal_Palace forest=foot:Nottingham_Forest newcastle=foot:Newcastle_United west_ham=foot:West_Ham_United wolverhampton=foot:Wolverhampton_Wanderers leeds=foot:Leeds_United brighton=foot:Brighton_&_Hove_Albion
juve=foot:Juventus inter=foot:Internazionale inter_milan=foot:Internazionale milan=foot:AC_Milan milan_ac=foot:AC_Milan milanac=foot:AC_Milan ac_milan=foot:AC_Milan naples=foot:Napoli rome=foot:AS_Roma roma=foot:AS_Roma bologne=foot:Bologna turin=foot:Torino come=foot:Como florence=foot:Fiorentina viola=foot:Fiorentina
bayern=foot:Bayern_Munich munich=foot:Bayern_Munich bvb=foot:Borussia_Dortmund dortmund=foot:Borussia_Dortmund leverkusen=foot:Bayer_Leverkusen leipzig=foot:RB_Leipzig francfort=foot:Eintracht_Frankfurt cologne=foot:FC_Cologne gladbach=foot:Borussia_Mönchengladbach monchengladbach=foot:Borussia_Mönchengladbach fribourg=foot:SC_Freiburg mayence=foot:Mainz hambourg=foot:Hamburg_SV
wemby=nba>wembanyama wembi=nba>wembanyama sga=nba>gilgeous_alexander shai=nba>gilgeous_alexander kd=nba>kevin_durant durant=nba>kevin_durant steph=nba>stephen_curry curry=nba>stephen_curry king_james=nba>lebron_james lebron=nba>lebron_james giannis=nba>antetokounmpo greek_freak=nba>antetokounmpo luka=nba>luka_doncic joker=nba>nikola_jokic ant_man=nba>anthony_edwards
ovi=nhl>ovechkin ovie=nhl>ovechkin sid=nhl>sidney_crosby mcjesus=nhl>connor_mcdavid nate=nhl>nathan_mackinnon kuch=nhl>nikita_kucherov kaprizov=nhl>kirill_kaprizov pasta=nhl>david_pastrnak
philadelphie=nhl:PHI,nba:PHI los_angeles=nhl:LAK,nba:LAL,nba:LAC new_york=nhl:NYR,nhl:NYI,nba:NY,nba:BKN ny=nhl:NYR,nhl:NYI,nba:NY st_louis=nhl:STL saint_louis=nhl:STL las_vegas=nhl:VGK jersey=nhl:NJD salt_lake=nhl:UTA,nba:UTAH
omsk=khl:AVA kazan=khl:AKB ak_bars=khl:AKB saint_petersbourg=khl:SKA st_petersbourg=khl:SKA petersbourg=khl:SKA minsk=khl:DIN dinamo_minsk=khl:DIN magnitogorsk=khl:MET metallourg=khl:MET iaroslavl=khl:LOK yaroslavl=khl:LOK ekaterinbourg=khl:AVT iekaterinbourg=khl:AVT avtomobiliste=khl:AVT
astana=khl:BAR vladivostok=khl:ADM amiral=khl:ADM khabarovsk=khl:AMUR sotchi=khl:HCS novossibirsk=khl:SIB novosibirsk=khl:SIB tcheliabinsk=khl:TRA chelyabinsk=khl:TRA nijni=khl:TOR nijni_novgorod=khl:TOR novgorod=khl:TOR oufa=khl:SAL ufa=khl:SAL nijnekamsk=khl:NEF nizhnekamsk=khl:NEF
tcherepovets=khl:SEV cherepovets=khl:SEV togliatti=khl:LADA shanghai=khl:DRA kunlun=khl:DRA moscou=khl:CSKA,khl:SPA,khl:DYN cska_moscou=khl:CSKA spartak_moscou=khl:SPA dynamo_moscou=khl:DYN dynamo=khl:DYN dinamo=khl:DIN
helsinki=liiga:IFK,liiga:JOK tampere=liiga:TAP,liiga:ILV turku=liiga:TPS oulu=liiga:KÄR rauma=liiga:LUK pori=liiga:ÄSS lahti=liiga:PEL kuopio=liiga:KAL jyvaskyla=liiga:JYP mikkeli=liiga:JUK lappeenranta=liiga:SAI hameenlinna=liiga:HPK vaasa=liiga:SPO kouvola=liiga:KOO espoo=liiga:KES
dragons=magnus:ROU dragons_de_rouen=magnus:ROU bruleurs=magnus:GRE bruleurs_de_loups=magnus:GRE bdl=magnus:GRE ducs=magnus:ANG boxers=magnus:BOR pionniers=magnus:CHA spartiates=magnus:MAR gothiques=magnus:AMI rapaces=magnus:GAP jokers=magnus:CER cergy=magnus:CER pontoise=magnus:CER diables_rouges=magnus:BRI hormadi=magnus:ANL
aigles_de_nice=magnus:NIC spartiates_de_marseille=magnus:MAR ducs_d_angers=magnus:ANG boxers_de_bordeaux=magnus:BOR
madrid=foot:Real_Madrid,foot:Atlético_Madrid manchester=foot:Manchester_City,foot:Manchester_United bruges=foot:Club_Brugge copenhague=foot:København lisbonne=foot:Sporting_CP,foot:Benfica
kyky=foot>kylian_mbappe kylian=foot>kylian_mbappe grizou=foot>griezmann griezou=foot>griezmann vini=foot>vinicius_junior lewy=foot>lewandowski kdb=foot>kevin_de_bruyne lamine=foot>lamine_yamal dembouz=foot>ousmane_dembele cyborg=foot>erling_haaland""".split()
ALIAS = {}
for _x in _AL:
    _a, _b = _x.split("=", 1)
    ALIAS[_a.replace("_", " ")] = _b.replace("_", " ")
for _a in ("spurs de san antonio", "stars de dallas"): ALIAS.setdefault(_a, "")

# ---------------- 2. les noms ----------------
_X = {"L": None, "m": {}, "i": {}, "t": {}, "a": {}}
_lk = threading.Lock()
def index():
    """Chaque mot des noms -> les joueurs et les equipes qui le portent. Refait seulement quand la liste du site change."""
    L = jour._I["L"]
    if _X["L"] is L: return _X
    with _lk:
        if _X["L"] is L: return _X
        m = {}; i0 = {}; t = {}; n = {}
        for i, z in enumerate(L):
            for w in set(z[0].split()):
                if len(w) > 1: m.setdefault(w, []).append(i)
            if z[3] == "t": t[(z[1], z[4])] = i; n.setdefault((z[1], z[0].strip()), i)
        for w in m:
            if len(w) > 3 and not w.isdigit(): i0.setdefault(w[0], []).append(w)
        A = {}
        for a, v in ALIAS.items():
            if ":" in v:          # une equipe, ou plusieurs (« moscou » : trois clubs)
                R = []
                for y in v.split(","):
                    s, c = y.split(":", 1)
                    k = t.get((s, c)) if s != "foot" else n.get((s, jour.nu(c)))
                    if k is None and s == "foot":      # « Lens » s'appelle parfois « RC Lens » dans les donnees
                        q = " " + jour.nu(c) + " "; k = next((x for (s_, nom), x in n.items() if s_ == s and q in " " + nom + " "), None)
                    if k is not None: R.append(k)
                if R: A[a] = R
            elif ">" in v:
                s, c = v.split(">", 1); M = jour.nu(c).split(); C = None
                for w in M: S = {i for i in m.get(w, ()) if L[i][1] == s and L[i][3] == "p"}; C = S if C is None else C & S
                if C: A[a] = sorted(C, key=lambda i: -L[i][10])[:3]
        _X.update(m=m, i=i0, t=t, a=A, L=L)
    return _X

def ecart(a, b, mx):
    """Le nombre de fautes entre deux mots (lettre oubliee, en trop, changee ou inversee) ; 9 s'il y en a plus de mx."""
    if abs(len(a) - len(b)) > mx: return 9
    P = None; A = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        B = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            B[j] = min(A[j] + 1, B[j - 1] + 1, A[j - 1] + (x != y))
            if P and j > 1 and x == b[j - 2] and a[i - 2] == y: B[j] = min(B[j], P[j - 2] + 1)
        if min(B) > mx: return 9
        P, A = A, B
    return A[-1]
def _son(w):
    """Comment le mot sonne en français : « nichouchkine » et « nichushkin » donnent la meme chose."""
    for a, b in (("tch", "ch"), ("sch", "ch"), ("sh", "ch"), ("ch", "c"), ("ph", "f"), ("ck", "k"), ("qu", "k"), ("ou", "u"), ("ov", "of"), ("ev", "ef"), ("v", "w"), ("w", "v"), ("y", "i"), ("z", "s"), ("k", "c"), ("ei", "i"), ("ai", "i"), ("ae", "e"), ("h", "")): w = w.replace(a, b)
    w = re.sub(r"(.)\1+", r"\1", w); return re.sub(r"(?<=..)[aeo]$|(?<=..)s$", "", w)
def proches(w, fort=False):
    """Les mots des noms qui ressemblent a w : [(mot, fautes)]. fort : on cherche aussi parmi toutes les premieres lettres."""
    X = index(); mx = 1 if len(w) < 8 else 2; best = {}
    if len(w) < 4: return []
    for x in X["i"].get(w[0], ()):
        e = ecart(w, x, mx)
        if e <= mx: best[x] = e
    if not best or fort:
        s = _son(w)
        if len(s) > 3:
            for c in ("ckqs" if w[0] in "ckqs" else "vwf" if w[0] in "vwf" else "iyj" if w[0] in "iyj" else w[0]):
                for x in X["i"].get(c, ()):
                    if abs(len(x) - len(w)) <= 4 and x not in best and _son(x) == s: best[x] = 1
    if not best and fort and len(w) > 4:
        for c, V in X["i"].items():
            if c != w[0]:
                for x in V:
                    if x[1:3] == w[1:3] or x[:2] == w[1:3] or x[1:3] == w[:2]:
                        e = ecart(w, x, mx)
                        if e <= mx: best[x] = e
    if not best: return []
    if len(w) == 4: best = {x: e for x, e in best.items() if len(x) != 4 or sorted(x) == sorted(w)}          # un mot si court avec une autre lettre, c'est un autre mot (« pote » n'est pas « Pope »)
    if not best: return []
    m = min(best.values()); return [(x, e) for x, e in best.items() if e == m][:12]

_LIENS = {"de", "van", "von", "der", "den", "le", "la", "el", "al", "di", "da", "dos", "st", "saint", "mac", "mc", "o", "d", "n", "ter", "ten", "jr", "junior"}
def _tout_seul(w):
    """Un mot qui peut etre un nom a lui seul."""
    return len(w) > 2 and w not in VIDE and not w.isdigit()
def noms(W, pris=(), fort=False):
    """Les noms cites, dans l'ordre : [(debut, fin, {numero dans la liste: fautes}, alias)]. pris : les mots deja compris autrement."""
    X = index(); n = len(W); C = [None] * n; out = []; i = 0
    def ex(i):
        """les candidats du mot i : {numero: fautes}"""
        w = W[i]
        if C[i] is None:
            C[i] = {}
            if len(w) > 1 and w in X["m"]: C[i] = {k: 0 for k in X["m"][w]}
            elif i not in pris and not nombre(w) and not connu(w): C[i] = {k: e for x, e in proches(w, fort) for k in X["m"][x]}
        return C[i]
    while i < n:
        for m in (4, 3, 2, 1):          # 1. les surnoms, du plus long au plus court
            a = " ".join(W[i:i + m])
            if i + m <= n and a in X["a"] and not (m == 1 and i in pris): break
        else: m = 0; a = ""
        w = W[i]; seul = _tout_seul(w) and i not in pris
        if i in pris: i += 1; continue
        if m > 1: out.append((i, i + m, {k: 0 for k in X["a"][a]}, 1)); i += m; continue
        S = dict(ex(i)) if (seul or w in _LIENS or w in X["m"]) else {}
        j = i + 1; plein = seul and w not in FR and bool(S)          # « prix », « avenir » : des mots courants, meme si un club s'appelle comme ça
        while S and j < n and j - i < 5:          # 2. « connor » + « mcdavid » : ceux qui portent les deux mots
            if j in pris: break
            if W[j] in _LIENS and j + 1 < n and W[j] not in X["m"]: j += 1; continue
            T = {k: e + S[k] for k, e in ex(j).items() if k in S}
            if not T: break
            if _tout_seul(W[j]) and (W[j] not in FR or seul): plein = True          # « de la » ne suffit pas a faire un nom
            S = T; j += 1
        if m == 1 and j - i == 1: out.append((i, i + 1, {k: 0 for k in X["a"][a]}, 1)); i += 1; continue
        if S and plein: out.append((i, j, S, 0)); i = j; continue
        if seul and not connu(w) and i + 1 < n and len(W[i + 1]) > 2 and (i + 1) not in pris and not connu(W[i + 1]):          # 3. « mac david », « mb appe » : un nom coupe en deux
            k = w + W[i + 1]; V = X["m"].get(k)
            V = {q: 0 for q in V} if V else {q: e for x, e in proches(k) if e <= 1 for q in X["m"][x]}
            if V: out.append((i, i + 2, V, 0)); i += 2; continue
        i += 1
    return out

VOC = set(w for k in RX for w in re.findall(r"[a-z]{5,}", RX[k].pattern)) - {"decisi", "inscri", "impliqu", "remport", "surprenan", "inattendu", "expliqu", "definir", "gagn", "marqu"}
VOC |= {"defense", "defenses", "attaque", "attaques", "envoie", "envoies", "envoyer", "marquer", "marque", "gagner", "gagne", "decisif", "decisive", "blesse", "blesses", "gagnant", "remporter", "expliquer", "calculer", "calcul"}
# des mots justes, compris dans sujets.py et lexique.py : on n'y touche pas (« alerte » ne devient pas « alertes », « petites » ne devient pas « pepites »)
SAIT = set("""absence alerte alignement appelle applis arrete bagues ballons blague blanchissage blessure calcule calcules championnats changer composition coupes connard diffuse egalites eliminatoire entrer faciles faibles
fautes gagnent interessants manquer martingale passee passees patent perds perdus petites possibles presidents rebondeur remplacer remporte rencontre reussites riches rouges serres subite tableaux titres trios trophees""".split())
def corrige(W):
    """« tiket » -> « ticket » : les mots courants mal ecrits (seulement ceux qui ne sont le nom de personne)."""
    X = index(); R = []
    for w in W:
        if len(w) > 4 and w not in VOC and w not in SAIT and w not in VIDE and w not in X["m"] and w not in ALIAS and w not in SMS and w not in FR and not w[0].isdigit():
            P = [v for v in VOC if abs(len(v) - len(w)) < 2 and v[0] == w[0] and ecart(w, v, 1) == 1]
            if P and not any(e < 2 for _x, e in proches(w)): w = sorted(P, key=lambda v: (-len(v), v))[0]
        R.append(w)
    return R

# ---------------- 3. le sport, le moment, le pari, les nombres ----------------
def _jours(T, W, auj, passe):
    """Quel jour ? {"a": debut, "b": fin, "dit": ecrit dans la question, "t": comment}"""
    def r(a, b=None, t="jour"): return {"a": auj + timedelta(days=a), "b": auj + timedelta(days=a if b is None else b), "dit": 1, "t": t}
    if " apres demain " in T: return r(2)
    if " demain " in T: return r(1)
    if " avant hier " in T: return r(-2, t="hier")
    if RX["hier"].search(T): return r(-1, t="hier")
    m = re.search(" (\\d{1,2}|premier) (" + "|".join(MOIS) + ") ", T)
    if m:
        try:
            d = date(auj.year, MOIS.index(m.group(2)) + 1, 1 if m.group(1) == "premier" else int(m.group(1)))
            if (d - auj).days < -200: d = d.replace(year=d.year + 1)
            elif (d - auj).days > 200: d = d.replace(year=d.year - 1)
            n = (d - auj).days; return r(n, t="hier" if n < 0 else "jour")
        except ValueError: pass
    for i, j in enumerate(JOURS):
        if " " + j + " " in T:
            n = (i - auj.weekday()) % 7
            if passe or " " + j + " dernier " in T: n = n - 7 if n else -7; return r(n, t="hier")
            return r(n)
    if re.search(" (?:week end|weekend|we) ", T): n = (5 - auj.weekday()) % 7; return r(0 if auj.weekday() == 6 else n, 0 if auj.weekday() == 6 else n + 1)
    if " semaine " in T: return r(0, 6)
    if RX["soir"].search(T): return r(0, t="soir")
    return {"a": auj, "b": auj, "dit": 0, "t": "soir"}

def _nombres(W):
    """[(valeur, unite)] : « 10 euros a 2,50 » -> [(10, « euros »), (2.5, « »)]"""
    out = []
    for i, w in enumerate(W):
        v = nombre(w)
        if v is None: continue
        ap = W[i + 1] if i + 1 < len(W) else ""; av = W[i - 1] if i else ""
        u = "euros" if ap in ("euros",) else "pourcent" if ap == "pourcent" else ""
        if not u:
            for k, L in (("b", ("buts", "but", "buteurs", "buteur")), ("p", ("points", "point", "pointeurs", "pointeur", "marqueurs")), ("a", ("passes", "passe", "passeurs", "passeur")), ("r", ("rebonds", "rebond", "rebondeurs")), ("n", ("paris", "pari", "joueurs", "joueur", "matchs", "match", "selections", "pronos", "prono", "equipes", "tickets", "ticket", "pepites", "pepite", "noms")), ("j", MOIS)):
                if ap in L: u = k; break
        if not u and av in ("cote", "cotes"): u = "cote"
        if not u and (ap == "ou" and i + 2 < len(W) and W[i + 2] == "plus"): u = "plus"
        if not u and v >= 5 and av in ("gagner", "toucher", "recevoir", "empocher", "encaisser", "miser", "mise", "gagne", "touche"): u = "euros"          # « pour gagner 200 »
        out.append((v, u))
    return out

_PASSER = re.compile(r" (?:se|ca|c est|cela|qui|est|sont|mot de|bien|va|vont|peut|peuvent|il|elle|ils|tout|a|ont|pas|vraiment|deja|ne) pass(?:e|es|er|era|ent|eront)(?= (?!decisi))")
def _pari(T, S):
    """Le pari demande : b but, a passe, p point, d decisif, 2 deux fois, r rebonds, 3 paniers a 3 points, v victoire, n nul. None s'il n'y en a pas."""
    t = _PASSER.sub(" ", T); f = lambda k: RX[k].search(t); nba = "nba" in S
    if nba and f("trois"): return "3"
    if f("rebond"): return "r"
    if f("deux") and not nba: return "2"
    if f("decisif"): return "d"
    if f("passe"): return "a"
    if f("point") and not re.search(r" (?:combien de|nombre de) points? (?:au|du|de|dans le) (?:classement|equipe)", t): return "p"
    if f("but") and not re.search(r" (?:equipes? (?:qui )?marque|combien de buts dans|buts dans le match|plus de [0-9v]+ buts|moins de [0-9v]+ buts|buts? encaisses?|sans prendre)", t): return "b"
    if f("nul"): return "n"
    if f("gagne"): return "v"
    return None

def _paris_ou_paris(W):
    """« Paris » : la ville (le PSG) ou des paris ? « les paris du soir » / « Paris va gagner ? »"""
    R = list(W)
    for i, w in enumerate(W):
        if w != "paris": continue
        av = W[i - 1] if i else ""; ap = W[i + 1] if i + 1 < len(W) else ""
        if av in ("les", "des", "mes", "tes", "ces", "quels", "vos", "nos", "ses", "meilleurs", "bons", "tous", "aux", "plusieurs", "autres", "vrais", "deux", "trois", "quatre", "cinq", "moins", "types", "simples", "beaux", "beau", "sites") or (av == "de" and i > 1 and W[i - 2] in ("combien", "site", "sites", "idee", "idees", "type", "types", "nombre", "ticket")) or nombre(av): continue
        if ap in ("sportif", "sportifs", "sport", "certain", "certains", "sur", "surs", "du", "de", "des", "en", "combines", "simple", "simples", "interessant", "interessants", "gagnant", "gagnants", "safe", "passes"): continue
        if av in ("un", "ton", "mon", "ce", "le") and ap not in ("saint", "sg"): continue
        R[i] = "psg"
    return R

_PRUDENT = _rx(r"(?:pas|peu|moins|sans) (?:trop |tres |vraiment |de |aucun |grand |gros )*(?:risques?|risquee?s?|dangereu\w*)")
# ---------------- 4. comprendre ----------------
def _note(z, fautes, alias, lg, soir, dits, com=()):
    """Plus c'est haut, plus c'est probablement ce nom-la. com : les sports communs aux autres noms de la question."""
    v = float(z[10] or 0) - 0.35 * fautes + (0.6 if alias else 0) + (0.35 if z[1] in com else 0)
    if lg and (z[1] == lg or z[2] == lg): v += 0.35
    if soir and soir(z): v += 0.3
    if z[3] == "p":
        M = z[0].split(); fam = M[:1] if z[1] == "khl" else M[-1:] if M[-1] not in ("jr", "junior", "ii", "iii") else M[-2:-1]
        v += 0.3 if any(f in dits or any(ecart(f, d, 2) <= 2 and len(d) > 5 for d in dits) for f in fam) else -0.2
        if len(dits) > 1 and set(M) <= set(dits): v += 0.5
    return v

def comprends(q, lg="", auj=None, soir=None, forces=None, sauf_mots=()):
    """Tout ce qu'on lit dans la question. lg : la ligue de la page (« » : tous les sports) ; soir(z) : cette equipe ou ce joueur a-t-il un match bientot ? ;
    forces : des noms deja choisis au doigt (« Tu parles de qui ? »)."""
    L = index()["L"] or []; W = _paris_ou_paris(corrige(mots(q))); T0 = " " + " ".join(W) + " "
    S = [s for s, r in _SP if r.search(T0)]; C = next((c for c, r in _LI if r.search(T0)), None)
    if "hockey" in S: S = [s for s in S if s != "hockey"]; S = S if {"nhl", "khl", "liiga", "magnus"} & set(S) else ["nhl", "khl", "liiga", "magnus"] + S          # « du foot et du hockey » : les deux
    if C and "foot" not in S: S.append("foot")
    J = []; E = []; amb = None; pris = set(); flou = []
    P_ = set()          # les mots deja compris dans une expression
    for m in _EXPR.finditer(T0): a = T0[:m.start()].count(" "); P_ |= set(range(a, a + len(m.group(0).split())))
    N = noms(W, P_)
    if not N: N = noms(W, P_, fort=True)
    com = [{L[k][1] for k, e in D.items() if not e} or {L[k][1] for k in D} for _a, _b, D, _al in N]          # « Montréal - Boston » : Montréal ne joue qu'en NHL, donc c'est le Boston de la NHL
    com = set.intersection(*com) if len(com) > 1 and not S else set()
    eqs = [{(L[k][1], L[k][4] if L[k][3] == "t" else str(L[k][11] if len(L[k]) > 11 else "")) for k, e in D.items() if not e} for _a, _b, D, _al in N]          # « Dobes ou Fowler » : le Fowler qui joue avec Dobes
    eqs = {q for q in set.intersection(*eqs) if q[1]} if len(eqs) > 1 else set()
    panier = not S and not _PAS_NBA.search(T0)
    for a, b, D, al in N:
        dits = W[a:b]; V = [(L[k], e) for k, e in D.items()]
        if not S and not panier and any(z[1] != "nba" for z, e in V): V = [(z, e) for z, e in V if z[1] != "nba"]          # un gardien, un but : pas du basket
        if S and any(z[1] in S for z, e in V): V = [(z, e) for z, e in V if z[1] in S]
        elif S and not al and all(e for z, e in V): continue          # mal ecrit et pas dans ce sport : ce n'est pas un nom
        if len(com) == 1: V = [(z, e) for z, e in V if z[1] in com] or V          # « Spurs - Arsenal » : les Spurs de Tottenham, pas ceux de San Antonio
        elif lg and not S: V = [(z, e) for z, e in V if not e and z[3] == "t" and lg in (z[1], z[2])] or V          # sur la page du foot, « les Spurs » : l'equipe de foot
        W_ = [(z, e) for z, e in V if (z[1], z[4] if z[3] == "t" else str(z[11] if len(z) > 11 else "")) in eqs]; V = W_ or V
        R = sorted(((_note(z, e, al, C or lg, soir, dits, com), z, e) for z, e in V), key=lambda r: (-r[0], r[1][5]))
        if not R: continue
        f = next((z for z in forces or () if any(z is r[1] or z[1:5] == r[1][1:5] for r in R)), None)
        z = f or R[0][1]; g = lambda x: (x[1],) + tuple(x[0].split()[:1] if x[1] == "khl" else x[0].split()[-1:])          # (sport, nom de famille)
        pres = lambda d: [r for r in R if r[0] > R[0][0] - d and r[1][3] == R[0][1][3] and r[2] == R[0][2]]
        P = pres(0.3 if len(dits) > 1 or E or z[3] == "t" else 0.45)
        if len(P) > 1 and len(dits) == 1 and z[3] == "p" and g(z)[1] == dits[0]: P = [r for r in pres(0.85) if r in P or g(r[1]) == g(z)]          # on demande : autant montrer toute la famille
        if z[3] == "p" and float(z[10] or 0) >= 0.2: P = [r for r in P if r[1] is z or float(r[1][10] or 0) >= 0.05]          # « Dembélé » : pas ses homonymes qui ne jouent presque jamais
        if not f and R[0][2] and len(dits) == 1 and z[3] == "p" and (float(z[10] or 0) < (0.12 if len(dits[0]) > 6 else 0.2) or (R[0][0] < 0.05 and not (soir and soir(z)))): flou.append((dits[0], [r[1] for r in R[:3]])); continue          # trop loin : on demandera
        pris |= set(range(a, b))
        if not f and len(P) > 1 and amb is None: amb = {"m": " ".join(dits), "L": [r[1] for r in P[:5]]}
        (J if z[3] == "p" else E).append(z)
        z_ = [r[1] for r in R[1:4] if r[1][3] == z[3]]
        if z_ and not amb: flou.append(("", z_))
    for z in forces or ():
        if z not in J and z not in E: (J if z[3] == "p" else E).append(z)
    U = []
    for z in J:
        if z[1:5] not in [u[1:5] for u in U]: U.append(z)
    E = [z for i, z in enumerate(E) if z[1:5] not in [u[1:5] for u in E[:i]]]          # « SKA Saint-Petersbourg » : une seule equipe
    J = U; X = [w for i, w in enumerate(W) if i not in pris]; T = " " + " ".join(X) + " "
    F = {k for k, r in RX.items() if r.search(T)} | {k for k in ("detresse", "accro", "mineur") if RX[k].search(T0)}; passe = "passe_" in F
    if _PRUDENT.search(T): F.discard("fun"); F.discard("garanti" if "ticket" in F else ""); F.add("sur")          # « un ticket pas trop risqué »
    j = _jours(T, X, auj or date.today(), passe)
    vus = set(w for k in RX for m in RX[k].finditer(T) for w in m.group(0).split())
    reste = [w for w in X if w not in vus and nombre(w) is None and len(w) > 2 and not re.search(r"\d", w) and w not in SMS and not connu(w)]
    return {"q": str(q)[:200], "W": W, "X": X, "T": T, "S": S, "lg": C, "J": J, "E": E, "mal": bool(N) and not forces and all(e for _a, _b, D, al in N for e in D.values()), "amb": amb, "flou": [f for f in flou if f[0]], "alt": [f[1] for f in flou if not f[0]], "F": F, "j": j, "k": _pari(T, S or [z[1] for z in J + E] or ([lg] if lg else [])), "N": _nombres(X), "reste": reste}
