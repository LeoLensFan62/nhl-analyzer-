# -*- coding: utf-8 -*-
# =====================================================================
#  LE SUJET DE LA QUESTION  -  « quel âge a Crosby ? », « la meilleure défense ? », « qui entraîne les Bruins ? »
#
#  reponses.py parle des matchs, des chances et des chiffres de la saison. Ici, tout le reste :
#  1. ce que le site sait aussi : l'age, la taille, le pays, le numero, le poste, la carriere d'un joueur ; la meilleure
#     attaque ou defense ; les joueurs en forme ; le match le plus serre ; « et sans lui ? »
#  2. ce qu'il ne sait pas (salaire, transferts, records, anciens titres...) : il le dit, au lieu de repondre a cote.
#     Ces reponses ont k = "inconnu" : si le bot IA est allume (ia.py), c'est lui qui repond.
#  R_ est le module reponses.py, donne a chaque appel (il a les outils pour lire les donnees et ecrire les phrases).
# =====================================================================
import re, time
from datetime import date, datetime, timedelta, timezone

def _rx(p): return re.compile(" (?:" + p + ")(?= )")

# ---------------- les pays ----------------
_PAYS = """CAN Canada=le Canada|USA United_States=les États-Unis|SWE Sweden=la Suède|FIN Finland=la Finlande|RUS Russia=la Russie|CZE Czechia Czech_Republic=la Tchéquie|SVK Slovakia=la Slovaquie|CHE SUI Switzerland=la Suisse|DEU GER Germany=l'Allemagne|LVA LAT Latvia=la Lettonie|DNK DEN Denmark=le Danemark|NOR Norway=la Norvège|FRA France=la France|SVN SLO Slovenia=la Slovénie|BLR Belarus=le Bélarus|AUT Austria=l'Autriche|KAZ Kazakhstan=le Kazakhstan|UKR Ukraine=l'Ukraine|GBR United_Kingdom=le Royaume-Uni|England=l'Angleterre|Scotland=l'Écosse|Wales=le pays de Galles|Northern_Ireland=l'Irlande du Nord|IRL Republic_of_Ireland Ireland=l'Irlande|LTU Lithuania=la Lituanie|EST Estonia=l'Estonie|POL Poland=la Pologne|NLD NED Netherlands=les Pays-Bas|BEL Belgium=la Belgique|HRV CRO Croatia=la Croatie|SRB Serbia=la Serbie|BIH Bosnia-Herzegovina Bosnia_and_Herzegovina=la Bosnie-Herzégovine|MNE Montenegro=le Monténégro|MKD North_Macedonia=la Macédoine du Nord|ALB Albania=l'Albanie|XKX Kosovo=le Kosovo|GRC GRE Greece=la Grèce|TUR Turkey Türkiye=la Turquie|HUN Hungary=la Hongrie|ROU Romania=la Roumanie|BGR Bulgaria=la Bulgarie|GEO Georgia=la Géorgie|ARM Armenia=l'Arménie|AZE Azerbaijan=l'Azerbaïdjan|ITA Italy=l'Italie|ESP Spain=l'Espagne|PRT POR Portugal=le Portugal|ISL Iceland=l'Islande|LUX Luxembourg=le Luxembourg|ISR Israel=Israël|AUS Australia=l'Australie|NZL New_Zealand=la Nouvelle-Zélande|JPN Japan=le Japon|CHN China=la Chine|KOR South_Korea=la Corée du Sud|UZB Uzbekistan=l'Ouzbékistan|IRN Iran=l'Iran|IRQ Iraq=l'Irak|SAU Saudi_Arabia=l'Arabie saoudite|BRA Brazil=le Brésil|ARG Argentina=l'Argentine|URY Uruguay=l'Uruguay|COL Colombia=la Colombie|CHL Chile=le Chili|ECU Ecuador=l'Équateur|PRY Paraguay=le Paraguay|PER Peru=le Pérou|VEN Venezuela=le Venezuela|BOL Bolivia=la Bolivie|MEX Mexico=le Mexique|CRI Costa_Rica=le Costa Rica|PAN Panama=le Panama|HND Honduras=le Honduras|JAM Jamaica=la Jamaïque|HTI Haiti=Haïti|DOM Dominican_Republic=la République dominicaine|BHS Bahamas=les Bahamas|PRI Puerto_Rico=Porto Rico|LCA St._Lucia Saint_Lucia=Sainte-Lucie|SUR Suriname=le Suriname|CUW Curacao Curaçao=Curaçao|MAR Morocco=le Maroc|DZA ALG Algeria=l'Algérie|TUN Tunisia=la Tunisie|EGY Egypt=l'Égypte|SEN Senegal=le Sénégal|CIV Ivory_Coast Cote_d'Ivoire Côte_d'Ivoire=la Côte d'Ivoire|CMR Cameroon=le Cameroun|NGA Nigeria=le Nigeria|GHA Ghana=le Ghana|MLI Mali=le Mali|BFA Burkina_Faso=le Burkina Faso|GIN Guinea=la Guinée|GNB Guinea-Bissau=la Guinée-Bissau|GAB Gabon=le Gabon|COG Congo=le Congo|COD DR_Congo Congo_DR Democratic_Republic_of_the_Congo=la République démocratique du Congo|AGO Angola=l'Angola|TGO Togo=le Togo|BEN Benin=le Bénin|CPV Cape_Verde=le Cap-Vert|GMB Gambia The_Gambia=la Gambie|MOZ Mozambique=le Mozambique|ZMB Zambia=la Zambie|ZWE Zimbabwe=le Zimbabwe|ZAF South_Africa=l'Afrique du Sud|SSD South_Sudan=le Soudan du Sud|COM Comoros=les Comores|MDG Madagascar=Madagascar|CAF Central_African_Republic=la Centrafrique|GNQ Equatorial_Guinea=la Guinée équatoriale|LBR Liberia=le Liberia|SLE Sierra_Leone=la Sierra Leone|GLP Guadeloupe=la Guadeloupe|MTQ Martinique=la Martinique|GUF French_Guiana=la Guyane"""
PAYS = {k.replace("_", " ").lower(): v for x in _PAYS.split("|") for ks, v in [x.split("=")] for k in ks.split(" ")}
def pays(c): return PAYS.get(str(c or "").strip().lower())
def au_pays(p):
    """« le Canada » -> « au Canada », « la Suede » -> « en Suede »"""
    return "aux " + p[4:] if p[:4] == "les " else "en " + p[2:] if p[:2] == "l'" else "en " + p[3:] if p[:3] == "la " else "au " + p[3:] if p[:3] == "le " else "à " + p

# ---------------- de quoi parle la question ? ----------------
# l'ordre compte : le premier sujet reconnu gagne
_SUJETS = [(k, _rx(p)) for k, p in (
    ("prive", r"femme|copine|petite amie|mariee?s?|celibataire|en couple|enfants?|sa famille|sa vie privee|religion|musulmane?s?|catholiques?|juifs?|juive|gay|homo\w*|instagram|insta|twitter|snap\w*|tiktok|son (?:numero de telephone|adresse|pere)|habite\w*|sa (?:voiture|maison|mere)"),
    ("salaire", r"salaires?|gagne(?: t il)?(?: combien)?(?: d argent)? par (?:an|annee|mois|semaine|jour|match|saison)|(?:touche|est paye) combien|combien (?:il )?(?:est paye|coute|vaut|touche(?: t il)?)|contrats?|clause\w*|valeur marchande|fortune|millions?|plus (?:chers?|riches?|payes?)|mieux payes?|gagne combien"),
    ("transfert", r"transferts?|mercato|echang\w+|trades?|trader|rumeurs?|(?:va(?: t il)?|vont|compte|veut) (?:partir|signer|quitter|rester)|agents? libres?|prolonger|nouveau club|nouvelle equipe"),
    ("coach", r"coachs?|coache|entraineurs?|entraine|managers?|selectionneurs?|qui dirige"),
    ("direction", r"presidents?|proprietaires?|directeurs? \w+|directeur|dg|gm|actionnaires?|qui a rachete"),
    ("arbitre", r"arbitres?|arbitre(?:nt|ra)?"),
    ("stade", r"stades?|arenas?|arenes?|patinoires?|quelle salle|nom de la salle|capacite|combien de (?:places|spectateurs)|spectateurs?|billets?|billetterie|boutique|acheter"),
    ("evenement", r"all star(?: game)?|winter classic|trade deadline|date limite|(?:la|les) finales?|demi finales?|quarts? de finale|coupe du monde|mondial|euro 20\d\d|l euro|jeux olympiques|jo|la draft|draft 20\d\d|(?:fin|debut|reprise) (?:de |du )?(?:la |le |les )?(?:saison|championnat|series|play ?offs?)|(?:quand|date)(?: \w+){0,3} (?:commencent?|debutent?|reprend|reprennent|finit|finissent|termine\w*)"),
    ("palmares", r"palmares|de tous les temps|(?:de |dans )l histoire|l histoire|son histoire|legendes?|records?|fondee?s?|cree(?:e|s)? en|quelle annee|combien de (?:coupes?|titres?|trophees?|championnats?|bagues?|ballons? d or|stanley|ligues des champions)|deja (?:gagne|remporte|ete champion\w*)|(?:derniere|dernier) (?:coupe|titre|sacre|champion\w*|trophee)|sacree?s?|tenante?s? du titre|champions? en titre|(?:a|ont) (?:gagne|remporte) (?:la|le|une|l)(?: \w+){0,2} (?:coupe|ligue|titre|championnat|stanley|finale|euro|mondial|champions)"),
    ("avant", r"(?:l )?(?:annee|saison) (?:derniere|passee|precedente|d avant)|l an (?:dernier|passe)|(?:en|saison) (?:19|20)\d\d(?: 20\d\d)?|il y a (?:[1-9]\d?|un|deux|trois|quelques|plusieurs) ans?"),
    ("pays", r"nationalites?|quel(?:s)? pays|(?:vient|viens|venir) (?:il )?d ou|d ou (?:est ce qu il |il |elle )?(?:vient|sort)|origin\w*|(?:ou|d ou)(?: est ce qu (?:il|elle)| il| elle)? est(?: il| elle)? nee?|nee? ou|ville natale|(?:est il|est elle|il est|elle est|c est un) (?:canadien|americain|francais|suedois|russe|finlandais|tcheque|suisse|allemand|slovaque|danois|norvegien|bresilien|argentin|espagnol|portugais|italien|anglais|belge|serbe|slovene|letton)\w*|passeport"),
    ("age", r"quel(?:le)? age|age|ans|annees|ne en|ne le|nee|(?:est|il est) ne|date de naissance|naissance|anniversaire|(?:plus|trop) (?:jeune|vieux|age)"),
    ("taille", r"mesure\w*|taille|hauteur|combien de (?:cm|metres?|centimetres?)|(?:est|fait)(?: il)? (?:tres |si )?grand|(?:plus|le plus) (?:grand|petit)(?: joueur)?"),
    ("poids", r"pese\w*|poids|combien de kilos?|kilos?|kg|(?:plus )?lourd"),
    ("numero", r"(?:quel|son|le) (?:numero|no)|numero(?: de maillot)?|maillots?"),
    ("capitaine", r"capitaines?|capitaine|brassard"),
    ("nations", r"equipes? nationales?|selections? nationales?|(?:equipe|match) (?:de |du |d |de la |des )(?:france|belgique|suisse|canada|espagne|portugal|italie|angleterre|allemagne|bresil|argentine|maroc|algerie|tunisie|senegal|suede|finlande|russie|etats unis|usa)|les bleus|coupe d afrique|can 20\d\d"),
    ("main", r"pied (?:fort|droit|gauche|prefere)|(?:quel|bon|mauvais) pied|du pied|gaucher|droitier|quelle main|gauche ou (?:la )?droite?"),
    ("draft", r"draft\w*|repech\w*"),
    ("poste", r"(?:quel|son|a quel|a quelle) (?:poste|position)|postes?|attaquant|defenseur|ailier|centre|milieu|pivot|meneur|arriere"),
    ("carriere", r"carriere|depuis (?:ses debuts|qu il joue|le debut de sa carriere)|combien de saisons|sa premiere saison"),
    ("club", r"quelle equipe|quel club|son (?:equipe|club)|pour (?:qui|quelle equipe|quel club)|joue ou|ou (?:est ce qu il )?joue(?: t il)?|dans quelle equipe"),
)]
_LIEU = _rx(r"ou (?:se )?(?:joue\w*|deroule\w*|passe)(?: t il| t elle| ca| le match| la rencontre)?|(?:joue|jouent|jouera|joueront|se (?:passe|deroule)|a lieu) ou(?= $| ce | cette | demain | aujourd | samedi | dimanche | lundi | mardi | mercredi | jeudi | vendredi )|dans quelle ville|chez qui|(?:a )?domicile ou (?:a l )?exterieur|a l exterieur ou (?:a )?domicile|a la maison ou|joue\w* (?:a domicile|a la maison|a l exterieur)")
_DEFENSE = _rx(r"(?:meilleure?s?|pires?|plus (?:solides?|faibles?|fragiles?|mauvaises?|grosses?)|bonnes?|mauvaises?|la|leur|sa|quelle) (?:\w+ )?defenses?|(?:encaiss\w*|prend|prennent) (?:le (?:plus|moins)|beaucoup|peu|combien)|defense \w+")
_ATTAQUE = _rx(r"(?:meilleure?s?|pires?|plus (?:solides?|faibles?|fragiles?|mauvaises?|grosses?|fortes?)|bonnes?|mauvaises?|la|leur|sa|quelle) (?:\w+ )?attaques?|equipes? (?:qui )?(?:marque(?:nt)?|met|mettent) le (?:plus|moins)|attaque \w+")
_CHAUD = _rx(r"joueurs?(?: \w+){0,3} (?:en (?:grande |super |pleine )?forme|chauds?|en feu|on fire|bouillants?)|qui est (?:en (?:grande |super |pleine )?forme|chaud|en feu|bouillant)|(?:le|les) plus en forme|en forme en ce moment")
_RESTE = _rx(r"(?:combien|nombre) de matchs? (?:il |leur |lui |qu il )*(?:reste\w*|restants?)|(?:il )?(?:leur |lui )?reste(?: t il)? combien de matchs?|matchs? restants?")
_SERRE = _rx(r"(?:plus|tres) (?:serres?|indecis|equilibres?|disputes?|incertains?)|50 50|(?:plus|match) (?:chaud|difficile) a (?:pronostiquer|prevoir)")
_ECART = _rx(r"(?:plus|tres) (?:desequilibres?|faciles?)|(?:plus )?(?:gros|grand|grosse|grande) (?:ecart|difference|victoire)|gagn\w* (?:facilement|large\w*|le plus facilement)|ecart")
_SANS = _rx(r"sans|a part|hormis|en dehors de|autre que|qui d autre|si (?:\w+ ){0,3}(?:joue(?:nt)? pas|est (?:absent|blesse|forfait|out|pas la))")
_CREUX = _rx(r"(?:perd\w*|gagne\w*) (?:autant|tout le temps|tous leurs matchs|souvent|toujours|plus|jamais|ces derniers|depuis|en ce moment)|(?:perdu|gagne) (?:autant|tous|les)|si (?:nuls?|mauvais|faibles?|forts?|bons?)|en crise|(?:vont|va) (?:si )?mal|galere\w*|marche(?:nt)? (?:pas|plus|bien)|en difficulte|dans le dur|(?:aussi|tellement|est|sont|etre|trop|tres|vraiment) (?:trop |tres |vraiment |si |devenu\w* )?(?:nul\w*|mauvais\w*|faibles?|fort\w*|bon\w*|en forme|eclate\w*|catastrophi\w*|solides?)|que se passe t il|probleme|enchain\w*|serie de (?:defaites|victoires)|(?:quelle|en|leur) forme")

MOTS = {   # la phrase quand le site ne sait pas (« %s » : le joueur ou l'equipe)
    "salaire": "Je ne connais pas les salaires ni les contrats.", "transfert": "Je ne suis pas les transferts.", "coach": "Je n'ai pas le nom de cet entraîneur.", "direction": "Je ne connais pas les dirigeants des clubs.",
    "arbitre": "Je ne connais pas les arbitres.", "stade": "Je ne connais pas les stades ni les billets.", "evenement": "Je n'ai pas cette info : je vois seulement les matchs déjà au calendrier.",
    "palmares": "Je connais la saison en cours, pas les anciens titres ni les records.", "avant": "Je connais seulement la saison en cours.", "capitaine": "Je ne sais pas qui est capitaine.", "nations": "Je ne suis pas les équipes nationales, seulement les clubs.", "prive": "Je ne réponds pas sur la vie privée."}
def inconnu(R_, Q, lg, t, k="inconnu", d=None):
    """Dire simplement qu'on ne sait pas, et ce qu'on sait a la place."""
    V = Q["J"] + Q["E"]
    if V:
        z = V[0]; p = z[3] == "p"; n = R_.fam(z) if p else R_.le(R_.cote_eq(z[1], z[2], z[4]))
        return R_.R(t, d=d or ["Sur %s, le site connaît les matchs, les chances et les chiffres de la saison." % n], a=[["Voir la fiche" if p else "Voir l'équipe", "ouvre"] + R_.lien(z)], s=["Les stats %s" % den(n), "Quand joue %s ?" % n] if p else ["Le prochain match %s" % R_.de(R_.cote_eq(z[1], z[2], z[4])), "La forme %s" % R_.de(R_.cote_eq(z[1], z[2], z[4]))], k=k)
    return R_.R(t, d=d or ["Le site suit les matchs, les chances et les chiffres de la saison en cours."], s=R_.exemples(lg)[:3], k=k)

def den(n): return ("d'" if n[:1].upper() in "AEIOUYÉÈÎÖÄÅ" else "de ") + n          # « de Crosby », « d'Ovechkin »
def un(v, u): return u if u != "buts" or v >= 2 else "but"          # « 0,65 but », « 2,31 buts »

# ---------------- un joueur : qui est-il ? ----------------
def _naissance(b):
    """« 1997-01-13 » ou un nombre de secondes -> une date"""
    try: return datetime.fromtimestamp(int(b), timezone.utc).date() if isinstance(b, (int, float)) and b else date(*(int(x) for x in str(b)[:10].split("-")))
    except (TypeError, ValueError, OverflowError, OSError): return None
def _age(F):
    n = _naissance(F.get("bd")); a = date.today()
    if n and 14 < a.year - n.year < 60: return a.year - n.year - ((a.month, a.day) < (n.month, n.day)), n
    return (int(F["age"]), n) if str(F.get("age") or "").isdigit() else (None, n)
_POSTE = {"nhl": {"C": "centre", "L": "ailier gauche", "R": "ailier droit", "D": "défenseur", "G": "gardien"}, "nba": {"G": "arrière ou meneur", "F": "ailier", "C": "pivot"}, "foot": {"G": "gardien", "D": "défenseur", "M": "milieu", "F": "attaquant"}}
def _qui(R_, z):
    """La fiche du joueur, avec les memes noms pour tous les sports."""
    F = dict(R_._fiche(z) or {})
    if z[1] == "foot":
        x = R_._mem(("ident", z[4]), 21600, lambda: R_._safe(R_.H["identite"], z[4]) or {}) if R_.H.get("identite") else None
        F.update(x or {})
    return F
def joueur(R_, Q, z, s, lg):
    n = R_._nomj(z); F = _qui(R_, z); voir = [["Voir la fiche", "ouvre"] + R_.lien(z)]; S = ["%s va marquer ?" % R_.fam(z) if z[1] != "nba" else "Combien de points pour %s ?" % R_.fam(z), "Quand joue %s ?" % R_.fam(z)]; R = lambda t, d=(): R_.R(t, d=[x for x in d if x], a=voir, s=S)
    if s in ("age", "pays"):
        a, b = _age(F); p = pays(F.get("c")); v = str(F.get("city") or F.get("ville") or "").strip(); D = "Date de naissance : %s %s %d." % ("1er" if b.day == 1 else b.day, R_.MOIS[b.month - 1], b.year) if b else ""
        ou = "%s vient %s." % (n, den(v) + (", " + au_pays(p) if p else "")) if v and z[1] != "foot" else "Le pays de %s : %s." % (n, p) if p else ""
        if s == "age" and a: return R("%s a %d ans." % (n, a), [D, ou])
        if s == "pays" and ou: return R(ou, [D])
    if s in ("taille", "poids"):
        c = int(F.get("cm") or 0); k = int(F.get("kg") or 0); t = "%s mesure %d,%02d m." % (n, c // 100, c % 100) if c > 140 else ""; p = "%s pèse %d kg." % (n, k) if k > 40 else ""
        if t or p: x = (t, p) if s == "taille" else (p, t); return R(x[0] or x[1], [x[1].replace(n + " pèse", "Son poids :").replace(n + " mesure", "Sa taille :") if x[0] else ""])
    if s == "numero" and str(F.get("no") or "").strip(): return R("%s porte le numéro %s." % (n, F["no"]))
    if s == "main" and (F.get("sh") or F.get("stick")): g = str(F.get("sh") or F.get("stick")).upper()[:1]; return R("%s tire %s." % (n, "à gauche" if g == "L" else "à droite"))
    if s == "draft":
        d = F.get("draft")
        if d: return R("%s : choix numéro %s de la draft %s." % (n, d.get("o"), d.get("y")), ["Équipe : %s." % R_.cote_eq("nhl", "nhl", d["t"])["nom"] if (R_._don("nhl").get("eq") or {}).get(d.get("t")) else "", "La draft, c'est le soir où les équipes choisissent les jeunes joueurs, chacune leur tour."])
        if z[1] == "nhl" and F.get("n"): return R("%s n'a pas été choisi à la draft." % n)
    if s == "poste":
        q = _POSTE.get(z[1], {"F": "attaquant", "D": "défenseur", "G": "gardien"}).get(str(F.get("pos") or "")[:1].upper())
        if q: return R("Le poste de %s : %s." % (n, q))
    if s == "club":
        X = R_.trouve_eq(z); M = R_.prochain(z[1], R_.equipe_de(z), z[2])
        if X: T = R_.cote_eq(X[1], X[2], X[4]); O = None if not M else M["B"] if M["A"]["c"] == T["c"] else M["A"]; return R_.R("L'équipe de %s : %s." % (n, T["nom"]), d=["Le prochain match : %s contre %s." % (R_.quand(M["t"]), R_.le(O))] if M and M["et"] == "pre" else [], E=[R_._match(M)] if M else [], a=voir + [["Voir l'équipe", "ouvre", "t", X[2], X[4]]], s=S)
    if s in ("carriere", "avant") and z[1] == "nhl":
        c = F.get("car") or {}; G = str(F.get("pos") or "") == "G"
        def dit(g, b, a, w, sv): return "%s et %s en %s" % (R_.plur(int(b or 0), "but"), R_.plur(int(a or 0), "passe"), R_.plur(int(g), "match")) if not G else "%s en %s%s" % (R_.plur(int(w or 0), "victoire"), R_.plur(int(g), "match"), ", %s\u00a0%% d'arrêts" % R_.nb(100 * float(sv)) if sv else "")
        A = date.today(); an = A.year if A.month >= 9 else A.year - 1; m = re.search(r" ((?:19|20)\d\d)(?: 20\d\d)? ", Q["T"]); v = int(m.group(1)) if m else an - 1
        if m and not re.search(r" (?:19|20)\d\d 20\d\d ", Q["T"]) and v >= an: v = an - 1 if v == an and A.month < 9 else v
        H_ = [h for h in F.get("hist") or [] if h.get("lg") == "NHL" and str(h.get("s") or "")[:4] == str(v)] if s == "avant" else []
        if H_:
            t = {q: sum(float(h.get(q) or 0) for h in H_) for q in ("gp", "g", "a", "w")}; sv = H_[0].get("sv") if len(H_) == 1 else None
            return R("%s, saison %d-%d : %s." % (n, v, v + 1, dit(t["gp"], t["g"], t["a"], t["w"], sv)), ["Équipe : %s." % R_.liste(dict.fromkeys(h.get("tm") for h in H_ if h.get("tm"))), "Cette saison : %s." % dit(*[(F.get("cur") or {}).get(q) for q in ("gamesPlayed", "goals", "assists", "wins", "savePctg")]) if (F.get("cur") or {}).get("gamesPlayed") else ""])
        if s == "carriere" and c.get("gamesPlayed"):
            k = len({h.get("s") for h in F.get("hist") or [] if h.get("lg") == "NHL"}); return R("%s en NHL : %s." % (n, dit(c["gamesPlayed"], c.get("goals"), c.get("assists"), c.get("wins"), c.get("savePctg"))), ["En %s. Les séries ne sont pas comptées." % R_.plur(k, "saison") if k else ""])
    if s == "carriere" and z[1] == "nba" and F.get("exp"): return R("%s joue sa %s saison en NBA." % (n, "%de" % F["exp"] if int(F["exp"]) > 1 else "1re"), [(R_._saison(z) or [""])[0]])
    if s == "avant": return None if not re.search(r" (?:buts?|passes?|points?|stats|marque\w*|matchs?|saison|annee) ", Q["T"]) else inconnu(R_, Q, lg, MOTS["avant"], d=[(R_._saison(z, Q["k"]) or [""])[0]])
    if not F: return R_.R("Je n'arrive pas à lire la fiche de %s pour le moment." % n, a=voir, s=S, k="inconnu")
    return inconnu(R_, Q, lg, {"age": "Je n'ai pas l'âge de %s.", "taille": "Je n'ai pas la taille de %s.", "poids": "Je n'ai pas le poids de %s.", "pays": "Je n'ai pas le pays de %s.", "numero": "Je n'ai pas le numéro de %s."}.get(s, "Je n'ai pas cette info sur %s.") % n)

# ---------------- les equipes ----------------
def _tableau(R_, s, lg):
    """[(equipe, marques par match, encaisses par match, matchs joues)] d'un championnat."""
    if s == "foot": return [(r["t"], r["bp"] / r["mj"], r["bc"] / r["mj"], r["mj"]) for r in (R_._safe(R_._foot().classement, lg) or {}).get("rows") or [] if r.get("mj")]
    return [(c, float(e.get("bpm") or 0), float(e.get("bcm") or 0), int(e.get("gp") or 0)) for c, e in (R_._don(s).get("eq") or {}).items() if e.get("gp")]
def _ou(R_, Q, lg):
    """Le championnat dont on parle : (sport, ligue, son nom)"""
    F = R_._foot(); S = R_._sports(Q, lg); s = S[0] if len(S) == 1 else "foot" if Q["lg"] else "nhl"; x = (Q["lg"] or (lg if F is not None and lg in F.E else "l1")) if s == "foot" else s
    return s, x, F.LIGUES[x]["nom"] if s == "foot" else R_.NOM[s]
def rang(R_, Q, lg, i):
    """La meilleure attaque (i = 1) ou la meilleure defense (i = 2), ou la place d'une equipe."""
    z = Q["E"][0] if Q["E"] else None; s, x, nom = (z[1], z[2], "") if z else _ou(R_, Q, lg); L = _tableau(R_, s, x)
    if len(L) < 4: return None
    L.sort(key=lambda r: -r[1] if i == 1 else r[2]); u = "points" if s == "nba" else "buts"; q = "marqués" if i == 1 else "encaissés"; d = 1 if s == "nba" else 2; V = lambda r: "%s %s %s par match" % (R_.nb(r[i], d), un(r[i], u), q if r[i] >= 2 or u == "points" else q[:-1])
    G = lambda k, r: {"n": "%d. %s" % (k, R_.cote_eq(s, x, r[0])["n"]), "t": R_.plur(r[3], "match"), "v": R_.nb(r[i], d) + " " + un(r[i], u), "lo": R_.cote_eq(s, x, r[0])["lo"], "o": ["t", x, r[0]]}
    if z:
        k = next((k for k, r in enumerate(L) if r[0] == z[4]), None)
        if k is None: return None
        T = R_.cote_eq(s, x, z[4]); m = sum(r[i] for r in L) / len(L); r = L[k]; p = (k + 1.0) / len(L); j = "l'une des meilleures" if p <= .2 else "plutôt bonne" if p <= .42 else "dans la moyenne" if p <= .6 else "plutôt fragile" if p <= .82 else "l'une des plus faibles"
        return R_.R("%s %s : %s, %s sur %d." % ("L'attaque" if i == 1 else "La défense", R_.de(T), j, R_._eme(k + 1).replace("1er", "1re"), len(L)), d=["%s %s %s %s par match. La moyenne du championnat : %s." % (R_.Le(T), R_.acc(T, "marquent" if i == 1 else "encaissent", "marque" if i == 1 else "encaisse"), R_.nb(r[i], d), un(r[i], u), R_.nb(m, d))], a=[["Voir l'équipe", "ouvre", "t", x, z[4]]], s=["La forme %s" % R_.de(T), "Le prochain match %s" % R_.de(T)])
    pire = bool(re.search(r" (?:pires?|plus (?:faibles?|fragiles?|mauvaises?)|mauvaises?) |encaiss\w* (?:le plus|beaucoup)|prennent le plus|prend le plus|marquent? le moins|met(?:tent)? le moins", Q["T"])); W = list(enumerate(L, 1)); W = W[-5:][::-1] if pire else W[:5]; T = R_.cote_eq(s, x, W[0][1][0])
    return R_.R("%s %s en %s : %s, avec %s." % ("La plus faible" if pire else "La meilleure", "attaque" if i == 1 else "défense", nom, R_.le(T), V(W[0][1])), R=[G(k, r) for k, r in W], a=[R_._va("Voir le classement", x, "class")], s=["La meilleure %s" % ("défense" if i == 1 else "attaque"), "Le meilleur buteur"])
def chauds(R_, Q, lg):
    """Les joueurs en forme : ceux qui ont le plus produit sur les 5 derniers matchs."""
    z = Q["E"][0] if Q["E"] else None; J = Q["j"]; S = [z[1]] if z else R_._sports(Q, lg); L = []
    for s in S:
        if z: M = R_.prochain(s, z[4], z[2]); W = [M] if M else []
        else: W = [M for M in R_._soiree([s], J, Q["lg"]) if R_.ouverts(M)] or ([M] if (M := R_._suivant([s], Q["lg"])) else [])
        for M in W:
            for k, c in ((("jh", "A"), ("ja", "B")) if s == "foot" else (("je", "A"), ("jd", "B"))):
                if z and M[c]["c"] != z[4]: continue
                for p in M["a"].get(k) or []:
                    f = p.get("f5")
                    if not isinstance(f, (list, tuple)) or len(f) < 4 or not f[0] or R_.etat(M, p)[0] == "abs": continue
                    b, a, t = (float(f[q] or 0) for q in (1, 2, 3)); L.append((t if s != "foot" else b + a, b, s, M, c, p, int(f[0]), a))
    if not L and S == ["nba"]: x = R_.qui(dict(Q, k="p", N=[]), lg, "p") if not z else R_._joueurs_de(M, "p", ("A",) if M["A"]["c"] == z[4] else ("B",)) if M else None; return dict(x, t="En NBA, je n'ai pas la forme de tous les joueurs d'un coup. Voici qui devrait marquer le plus :", d=[]) if x and x.get("L") else None
    if not L: return None
    if len({x[2] for x in L}) > 1: L = [x for x in L if x[2] == ("nhl" if any(y[2] == "nhl" for y in L) else L[0][2])]
    L.sort(key=lambda x: (-x[0] / x[6], -x[1])); V = L[:5]; s = V[0][2]; nn = lambda p: p.get("nom") or "?"
    f = lambda x: ("%s points par match" % R_.nb(x[0] / x[6]) if s == "nba" else R_.liste([R_.plur(int(x[1]), "but") if x[1] else "", R_.plur(int(x[7]), "passe") if x[7] else ""]) or "rien")
    X = [y for y in (R_.pari(x[3], str(x[5]["id"]), k, R_.chance(x[3], x[5], k)) for x in V[:4] for k in [R_.genre(s, {"nba": "p", "foot": "b"}.get(s, "p"), None, x[5])] if R_.ouverts(x[3]) and k and R_.chance(x[3], x[5], k)) if y]
    return R_.R("%s : %s sur ses %d derniers matchs." % (nn(V[0][5]), f(V[0]), V[0][6]) if s == "nba" else "Le plus en forme%s : %s, avec %s en %d matchs." % (" chez " + R_.le(V[0][3][V[0][4]]) if z else "", nn(V[0][5]), f(V[0]), V[0][6]), R=[{"n": nn(x[5]), "t": x[3][x[4]]["n"], "v": f(x), "lo": x[3][x[4]]["lo"], "o": ["p", x[3]["lg"], str(x[5]["id"])]} for x in V[1:]] if not X else [], L=X, d=["Une bonne série aide un peu, mais ne garantit rien : le % en tient déjà compte."], s=["Un ticket avec eux ?", "Les pépites"], c={"k": "p"})
def gardiens(R_, Q, lg):
    """« Le meilleur gardien ? » : le classement officiel au % d'arrets (NHL), ou les effectifs (KHL)."""
    S = [s for s in R_._sports(Q, lg) if s != "nba"]; s = S[0] if S in (["khl"], ["magnus"]) else "nhl"
    if S in (["foot"], ["liiga"]): return inconnu(R_, Q, lg, "Je n'ai pas le classement des gardiens %s." % ("au foot" if S == ["foot"] else "de Liiga"), d=["Donne-moi une équipe : j'ai les chiffres de ses gardiens."] if S == ["foot"] else ["La ligue ne le publie pas pour la saison."])
    L = R_._mem(("tgar", s), 3600, lambda: R_._safe(R_.H["tops_gardiens"], s) or []) if R_.H.get("tops_gardiens") else []
    if not L: return inconnu(R_, Q, lg, "Je n'ai pas encore le classement des gardiens de %s." % R_.NOM[s], d=["Donne-moi une équipe : j'ai les chiffres de ses gardiens."]) if s != "nhl" else None
    G = [dict({"n": "%d. %s" % (i, g["n"]), "t": R_.cote_eq(s, s, g["c"])["n"], "v": R_.nb(g["pa"]) + "\u00a0%", "lo": R_.cote_eq(s, s, g["c"])["lo"], "o": ["p", s, str(g["id"])]}, **({"ph": g["ph"]} if g.get("ph") else {})) for i, g in enumerate(L[:5], 1)]; a = L[0]
    return R_.R("Le meilleur gardien de %s au %% d'arrêts : %s, avec %s\u00a0%%." % (R_.NOM[s], a["n"], R_.nb(a["pa"])), d=["Le % d'arrêts : sur 100 tirs cadrés, combien le gardien en arrête."], R=G, s=["Le gardien %s ce soir" % R_.de(R_.cote_eq(s, s, a["c"])), "La meilleure défense"])
def restants(R_, Q):
    z = Q["E"][0]; s, lg, c = z[1], z[2], z[4]; T = R_.cote_eq(s, lg, c); L = R_._rangs(s, lg); r = next((r for r in L if r[0] == c), None)
    if not r or not r[2]: return None
    n = {"nhl": 84, "nba": 82}.get(s) or (2 * (len(L) - 1) if s == "foot" and not R_._foot()._coupe(lg) else 0); g = int(r[2]); a = [["Voir l'équipe", "ouvre", "t", lg, c]]
    if not n or g > n: return R_.R("%s %s joué %s cette saison." % (R_.Le(T), R_.acc(T, "ont", "a"), R_.plur(g, "match")), a=a, s=["Le prochain match %s" % R_.de(T)])
    return R_.R("Il reste %s à jouer pour %s." % (R_.plur(n - g, "match"), R_.le(T)) if n > g else "La saison est finie pour %s." % R_.le(T), d=["%s sur %d déjà joués, sans compter les séries ni les coupes." % (R_.plur(g, "match"), n) if s != "foot" else "%s sur %d déjà joués en championnat." % (R_.plur(g, "match"), n)], a=a, s=["Le prochain match %s" % R_.de(T), "Le classement %s" % R_.de(T)])
def creux(R_, Q, z):
    """« Pourquoi les Oilers perdent autant ? » : leurs derniers resultats, leur attaque, leur defense, leurs absents."""
    s, lg, c = z[1], z[2], z[4]; T = R_.cote_eq(s, lg, c); f = R_._forme(T, []); L = _tableau(R_, s, lg); r = next((x for x in L if x[0] == c), None); D = []; d = 1 if s == "nba" else 2; u = "points" if s == "nba" else "buts"
    if r and len(L) > 3:
        a = sorted(L, key=lambda x: -x[1]).index(r) + 1; b = sorted(L, key=lambda x: x[2]).index(r) + 1; e = lambda k: R_._eme(k).replace("1er", "1re")
        D.append("L'attaque : %s sur %d, avec %s %s par match. La défense : %s, avec %s %s encaissé%s." % (e(a), len(L), R_.nb(r[1], d), un(r[1], u), e(b), R_.nb(r[2], d), un(r[2], u), "s" if u == "points" or r[2] >= 2 else ""))
    M = R_.prochain(s, c, lg); A = [x["n"] for x in R_._absents(s, lg, c, M)][:3]
    if A: D.append("Joueurs absents : %s." % R_.liste(A))
    t = f["t"]; l = (T["e"] or {}).get("l10v") if s != "foot" else None; pe = bool(re.search(r" (?:perd\w*|nul\w*|mauvais\w*|faibles?|crise|mal|galer\w*|dur|difficulte|pas|jamais|plus(?! souvent)|pires?|eclate\w*|catastrophi\w*) ", Q["T"]))
    if l is not None: t = ("Pas tant que ça : " if (pe and l >= 5) or (not pe and l <= 4) else "") + "%s sur les 10 derniers matchs pour %s." % (R_.plur(l, "victoire"), R_.le(T)); t = t[:1].upper() + t[1:]
    return R_.R(t, d=D + ["Ces chiffres sont déjà comptés dans les %."], E=[R_._match(M)] if M else [], a=[["Voir l'équipe", "ouvre", "t", lg, c]], s=["Le prochain match %s" % R_.de(T), "Les blessés %s" % R_.de(T)])
def sans_lui(R_, Q, z):
    """« Et sans Kucherov ? » : les meilleurs de son equipe, sans lui."""
    s = z[1]; c = R_.equipe_de(z); M = R_.prochain(s, c, z[2]); k = Q["k"] if Q["k"] not in (None, "v", "n") else {"nba": "p", "foot": "b"}.get(s, "p")
    if M and M["et"] == "live": a = "A" if M["A"]["c"] == c else "B"; return R_.joueurs_vif(M, k, (a,), Q, z[4], "Sans %s, le plus probable pour %s en ce moment" % (R_.fam(z), R_.le(M[a])))
    if not M or not R_.ouverts(M): return None
    a = "A" if M["A"]["c"] == c else "B"; L = [x for x in R_.surs_du_match(M, 6, k, (a,), Q) if x["pid"] != z[4]][:4]
    if not L: return None
    T = M[a]; return R_.R("Sans %s, le plus probable pour %s : %s, %s de chances de %s." % (R_.fam(z), R_.le(T), R_._nomx(L[0]), R_.pc(L[0]["pe"]), R_.verbe(s, L[0]["k"])), d=["Ces % sont calculés avec tout le monde : ils bougeront un peu si l'absence est confirmée."], L=L, a=[["Voir le match", "match", s, M["m"]]], c={"k": k}, s=["Les blessés %s" % R_.de(T), "Qui va gagner ?"])
def series(R_, Q, lg):
    """« Montreal ira loin en series ? » : le site calcule match par match ; on donne le classement."""
    x = R_._rang(R_.cote_eq(*[Q["E"][0][i] for i in (1, 2, 4)]), []) if Q["E"] else R_.classement(Q, lg)
    return dict(x, t="Je ne sais pas qui ira loin : le site calcule les matchs un par un.", d=["Pour le moment : " + x["t"][:1].lower() + x["t"][1:]])
def coupe(R_, Q, z):
    """« Haaland, combien de buts en Ligue des champions ? » : ses chiffres dans cette competition seulement."""
    y = list(z); y[2] = Q["lg"]; n = R_._foot().LIGUES[Q["lg"]]["nom"]; x = R_._saison(y, Q["k"]); voir = [["Voir la fiche", "ouvre"] + R_.lien(z)]
    if not x or not ((R_._fiche(y) or {}).get("S") or {}).get("mj"): return R_.R("%s n'a pas joué en %s cette saison." % (R_._nomj(z), n), d=[(R_._saison(z, Q["k"]) or [""])[0]], a=voir)
    return R_.R(x[0].replace(" cette saison", " en %s cette saison" % n), a=voir, s=["Les stats %s" % den(R_.fam(z)), "%s va marquer ?" % R_.fam(z)])
def lieu(R_, Q, z):
    M = R_.prochain(z[1], R_.equipe_de(z), z[2])
    if not M: return None
    D = M["A"] if M["s"] == "foot" else M["B"]; c = R_.equipe_de(z); X = M["A"] if M["A"]["c"] == c else M["B"]; O = M["B"] if X is M["A"] else M["A"]; dom = D["c"] == c; t = R_.quand(M["t"]) if M["et"] == "pre" else "en ce moment"
    return R_.R("%s jou%s %s %s contre %s." % (R_.Le(X), R_.acc(X, "ent", "e"), t, "à domicile" if dom else "à l'extérieur", R_.le(O)), d=["Le match se joue chez %s." % ("eux" if dom and R_._art(X) == "les " else R_.le(D))] if not dom else [], E=[R_._match(M)], a=[["Voir le match", "match", M["s"], M["m"]]], s=["Qui va gagner ?", "Qui va marquer ?"])
def serre(R_, Q, lg, ecart):
    """Le match le plus serre, ou celui avec le plus gros ecart."""
    S = R_._sports(Q, lg); L = [M for M in R_._soiree(S, Q["j"], Q["lg"]) if R_.ouverts(M) and M["A"].get("p") is not None and M["B"].get("p") is not None]
    if not L: return R_._rien(S, Q["j"], Q["lg"])
    L.sort(key=lambda M: -abs(M["A"]["p"] - M["B"]["p"]) if ecart else abs(M["A"]["p"] - M["B"]["p"])); M = L[0]; A, B = sorted((M["A"], M["B"]), key=lambda T: -T["p"])
    e = ""
    if ecart and M["s"] == "nba" and A.get("x") and B.get("x"): e = "Environ %s points d'écart attendus." % R_.nb(abs(A["x"] - B["x"]), 0)
    return R_.R("Le match le plus déséquilibré %s : %s à %s contre %s." % (R_.periode(Q["j"]), R_.le(A), R_.pc(A["p"]), R_.le(B)) if ecart else "Le match le plus serré %s : %s contre %s, %s à %s." % (R_.periode(Q["j"]), R_.le(M["A"]), R_.le(M["B"]), R_.pc(M["A"]["p"]), R_.pc(M["B"]["p"])), d=[e or ("Même un gros favori perd parfois." if ecart else "Les deux équipes ont presque les mêmes chances : évite de parier sur le vainqueur.")], E=[R_._match(M) for M in L[:4]], s=["Le pari le plus sûr", "Qui va marquer ?"])
def idees(R_, Q, lg):
    """« J'ai 10 euros, je fais quoi ? » : trois niveaux de risque, du plus sur a la pepite."""
    q = dict(Q, o=0, k=None, N=[]); A = (R_.surs(q, lg).get("L") or [])[:1]; P = [x for x in R_.pepites(dict(q, F=set()), lg).get("L") or [] if not A or x["pid"] != A[0]["pid"]][:1]; m = next((v for v, u in Q["N"] if u == "euros" and v > 0), 0); B = []
    for s in R_._sports(Q, lg):
        for D in R_.pronos(s):
            W = [x for x in R_.jour._paris(D) if R_.H["sec"](x.get("utc")) > time.time() + 60 and 50 <= float(x.get("pe") or 0) <= 66 and 1.5 <= float(x.get("c") or 0) <= 2.4]
            for x in sorted(W, key=lambda x: -float(x["pe"]) * float(x["c"]))[:2]:
                f = R_._safe(R_.jour._complet, s, D, x)
                if f and f["pid"] not in [y["pid"] for y in A + P + B]: f["q"] = R_.jour._quand(R_.H["sec"](f["u"]), time.time()); B.append(f)
            if W: break
    B = sorted(B, key=lambda x: -x["pe"])[:1]; L = A + B + P
    if not A: return None
    return R_.R("Voici %s, du plus sûr au plus risqué." % ("trois idées" if len(L) == 3 else "deux idées" if len(L) == 2 else "une idée"), d=["Avec %s, tu reçois %s si ça passe." % (R_.eur(m), R_.liste([R_.eur(m * x["c"]) for x in L], "ou")) if m else "Le premier passe le plus souvent. Le dernier paie le mieux, mais rate plus souvent.", "Aucun n'est certain : joue seulement ce que tu peux perdre."], L=L, s=["Un ticket à cote 5", "Les pépites", "Combien miser ?"])

# ---------------- la soiree : a regarder, fatigue, absents, grosses cotes, triples ----------------
def _du_soir(R_, S, Q):
    """Les matchs pas encore commences du jour demande (sans jour : le prochain soir ou l'on joue), et ce jour."""
    j = Q["j"]; f = lambda j: [M for M in R_._soiree(S, j, Q["lg"]) if R_.ouverts(M)]; L = f(j)
    if not L and not j["dit"]:
        M = R_._suivant(S, Q["lg"])
        if M: d = R_.jour._jour(M["t"]); j = dict(j, a=d, b=d); L = f(j)
    return L, j
_POIDS = {"ucl": 1.2, "liga": .95, "sa": .95, "bl": .95, "uel": .8, "uecl": .7, "khl": .7, "liiga": .6, "magnus": .7, "cdf": .6}
def affiches(R_, Q, lg):
    """« Quel match regarder ce soir ? » : deux equipes fortes, un match serre, des buts."""
    S = R_._sports(Q, lg); L, j = _du_soir(R_, S, Q); L = [M for M in L if M["A"].get("p") is not None and M["B"].get("p") is not None]; T = Q["T"]
    if not L: return R_._rien(S, j, Q["lg"])
    mx = {}
    for M in L: mx[M["s"]] = max(mx.get(M["s"], .1), float(M["A"].get("x") or 0) + float(M["B"].get("x") or 0))
    def note(M):
        W = R_._rangs(M["s"], M["lg"]); P = [r[3] for r in W if r[0] in (M["A"]["c"], M["B"]["c"])]; f = 1 - (sum(P) - 2.0) / max(1, 2 * (len(W) - 1)) if len(P) == 2 else .5
        return _POIDS.get(M["lg"], 1) * (.5 * f + .3 * (1 - abs(M["A"]["p"] - M["B"]["p"]) / 100.0) + .2 * (float(M["A"].get("x") or 0) + float(M["B"].get("x") or 0)) / mx[M["s"]])
    L.sort(key=lambda M: -note(M)); M = L[0]; A, B = M["A"], M["B"]; e = abs(A["p"] - B["p"]); x = float(A.get("x") or 0) + float(B.get("x") or 0); u = "points" if M["s"] == "nba" else "buts"
    D = ["C'est serré : %s contre %s." % (R_.pc(max(A["p"], B["p"])), R_.pc(min(A["p"], B["p"]))) if e < 14 else "%s part avec %s de chances de gagner." % (R_.Le(A if A["p"] > B["p"] else B), R_.pc(max(A["p"], B["p"]))) if R_._art(A if A["p"] > B["p"] else B) != "les " else "%s partent avec %s de chances de gagner." % (R_.Le(A if A["p"] > B["p"] else B), R_.pc(max(A["p"], B["p"]))), "Environ %s %s attendus." % (R_.nb(x, 0 if u == "points" else 1), u) if x else ""]
    if re.search(r" (?:chaine|canal|tele|television|streaming|dazn|bein) ", T): D.append("Je ne connais pas les chaînes de télé, seulement les heures.")
    n = bool(re.search(r" (?:matchs|affiches) ", T)) and len(L) > 1
    return R_.R(("Les plus belles affiches %s. La première : %s contre %s, %s." if n else "Je te conseille %.0s%s contre %s, %s.") % (R_.periode(j), R_.le(A), R_.le(B), R_.quand(M["t"])), d=D, E=[R_._match(M) for M in L[:5 if n else 3]], a=[["Voir le match", "match", M["s"], M["m"]]], s=["Qui va gagner ?", "Le pari le plus sûr", "Les pépites"])
def fatigue(R_, Q, lg):
    """« Les equipes fatiguees ce soir » : celles qui ont deja joue la veille."""
    S = [s for s in R_._sports(Q, lg) if s != "foot"]
    if not S: return R_.R("Au foot, aucune équipe ne joue deux jours de suite.", d=["Entre deux matchs, il y a au moins deux jours de repos."], s=["Les matchs du soir"])
    L, j = _du_soir(R_, S, Q); v = j["a"] - timedelta(days=1); V = []; L = [M for M in R_._soiree(S, j, Q["lg"]) if M["et"] in ("pre", "live")] or L          # ceux qui ont deja commence comptent aussi
    for s in S:
        h = R_._safe(R_.H["hier"], s) or {}; H_ = {c for M in R_._tous_hockey(s) if M["t"] and R_.jour._jour(M["t"]) == v for c in (M["A"]["c"], M["B"]["c"])}
        H_ |= {c for g in h.get("games") or [] if str(g.get("night") or h.get("night") or "")[:10] == str(v) for c in (g["ext"], g["dom"])}
        V += [(M, T) for M in L if M["s"] == s for T in (M["A"], M["B"]) if T["c"] in H_]
    if not L: return R_._rien(S, j)
    if not V: return R_.R("Aucune équipe ne joue %s après un match la veille%s." % (R_.periode(j), R_._dans_sp(S)), E=[R_._match(M) for M in L[:4]], s=["Les matchs du soir"])
    E = list({M["id"]: M for M, _t in V}.values()); n = len(V); W = [R_.le(T) for _m, T in V]
    return R_.R("%s %s après un match la veille : %s%s." % (R_.plur(n, "équipe"), ("jouent " if n > 1 else "joue ") + R_.periode(j), R_.liste(W[:6]) if n < 7 else ", ".join(W[:6]), " et %d autres" % (n - 6) if n > 6 else ""), d=["Deux matchs en deux soirs fatiguent un peu : le % en tient déjà compte."], E=[R_._match(M) for M in E[:8]], s=["Le pari le plus sûr", "Qui va gagner ?"])
def absents(R_, Q, lg):
    """« La liste des blesses » : les absents qui comptent, dans les matchs du soir."""
    S = R_._sports(Q, lg); L, j = _du_soir(R_, S, Q); P = R_._mem(("poids", id(R_.jour._I["L"])), 3600, lambda: {k: (float(z[10] or 0), z[4]) for z in R_.jour._I["L"] or [] if z[3] == "p" for k in ((z[1], z[4]), (z[1], R_.jour.nu(z[5]), str(z[11] if len(z) > 11 else "")))}); V = []; vu = set()
    if S in (["khl"], ["magnus"]): return R_.R("La %s n'annonce pas ses blessés." % R_.NOM[S[0]], d=["Le site le voit seulement quand un joueur manque plusieurs matchs."])
    for M in L[:40]:
        for T in (M["A"], M["B"]):
            for b in R_._absents(M["s"], M["lg"], T["c"], M):
                p, i = P.get((M["s"], b["id"])) or P.get((M["s"], R_.jour.nu(b["n"]), T["c"])) or (0, "")
                if i and (M["s"], i) not in vu: vu.add((M["s"], i)); V.append((p, dict(b, id=i), T, M))
    V = sorted((v for v in V if v[0] >= .12), key=lambda v: -v[0])
    if not V: return None
    G = [{"n": b["n"], "t": T["n"] + (", " + b["r"][:1].lower() + b["r"][1:] if b["r"] else ""), "v": "retour " + b["ret"] if b.get("ret") else "", "lo": T["lo"], "o": ["p", T["lg"], b["id"]]} for _p, b, T, _m in V[:10]]
    return R_.R("Les absences importantes %s : %s." % (R_.periode(j), R_.liste("%s (%s)" % (b["n"], T["n"]) for _p, b, T, _m in V[:3])), R=[{a: b for a, b in g.items() if b} for g in G], d=["Pour une seule équipe, écris son nom : « les blessés %s »." % R_.de(V[0][2])], s=["Les blessés %s" % R_.de(V[0][2]), "Le pari le plus sûr"])
def grosse(R_, Q, lg, k):
    """« Un buteur a grosse cote » : les plus probables, parmi les cotes qui paient bien."""
    S = [s for s in R_._sports(Q, lg) if s != "nba"]
    if not S: return None
    L, j = _du_soir(R_, S, Q); m = {"b": 3.0, "a": 2.5, "2": 5.0}.get(k, 2.0); V = []
    for M in L: V += [x for x in R_.surs_du_match(M, 8, k, Q=dict(Q, N=[])) if float(x["c"] or 0) >= m]
    if not V: return None
    V.sort(key=lambda x: -x["pe"]); o = Q.get("o", 0); V = V[o:o + 5] or V[:5]; x = V[0]
    return R_.R("À grosse cote %s : %s, %s de chances de %s, cote %s." % (R_.periode(j), R_._nomx(x), R_.pc(x["pe"]), R_.verbe(x["s"], x["k"]), R_.co(x["c"])), d=["Ce sont les plus probables parmi les cotes de %s ou plus. Ça rate plus souvent que ça ne passe." % R_.co(m)], L=V, c={"k": k}, s=["Un autre", "Les pépites", "Un ticket à cote 25"])
def triple(R_, Q, lg, n):
    """« Qui peut faire un triple ce soir ? »"""
    S = [s for s in R_._sports(Q, lg) if s != "nba"]
    if not S: return None
    L, j = _du_soir(R_, S, Q); V = []
    for M in L: V += R_.surs_du_match(M, 2, "b", Q=dict(Q, N=[]))
    if not V: return R_._rien(S, j, Q["lg"])
    V.sort(key=lambda x: -x["pe"]); x = V[0]; v = R_.moins(x["pe"], n)
    return R_.R("Le plus probable %s : %s, %s de chances de marquer %d buts ou plus." % (R_.periode(j), R_._nomx(x), "environ " + R_.pc(v) if v >= 1 else "moins de 1\u00a0%", n), d=["C'est rare : environ 1 fois sur %d." % max(2, round(100 / max(v, .2))) if v < 25 else R_.fois(v), "Ci-dessous, leurs chances de marquer au moins un but."], L=V[:5], c={"k": "b"}, s=["Les pépites", "Un buteur à grosse cote"])

# ---------------- une equipe : la forme, a la maison, le total, ses meilleurs, le dernier match contre une autre ----------------
def _maison(R_, s, lg):
    """{equipe: ([victoires, defaites] a domicile, [..] a l'exterieur)} ; au foot, [victoires, nuls, defaites]"""
    if s == "foot":
        X = {}
        for m in list(R_._foot().E[lg].m.values()):
            if m.get("st") != "post" or m.get("bh") is None: continue
            i = 0 if m["bh"] > m["ba"] else 1 if m["bh"] == m["ba"] else 2; X.setdefault(m["h"], ([0, 0, 0], [0, 0, 0]))[0][i] += 1; X.setdefault(m["a"], ([0, 0, 0], [0, 0, 0]))[1][2 - i] += 1
        return X
    return {c: (e["hv"], e["av"]) for c, e in (R_._don(s).get("eq") or {}).items() if e.get("hv") and e.get("av")}
def _bil(R_, v): return R_.liste([R_.plur(v[0], "victoire"), R_.plur(v[1], "nul") if len(v) > 2 else "", R_.plur(v[-1], "défaite")])
def maison(R_, Q, z):
    """« Le bilan des Oilers a domicile »"""
    s, lg, c = z[1], z[2], z[4]; T = R_.cote_eq(s, lg, c); x = _maison(R_, s, lg).get(c); a = [["Voir l'équipe", "ouvre", "t", lg, c]]; S_ = ["Le prochain match %s" % R_.de(T), "La forme %s" % R_.de(T)]
    if not x: return R_.R("Je n'ai pas le détail à domicile %s." % R_.de(T), d=[(R_._forme(T, []) or {}).get("t") or ""], a=a, s=S_)
    e = bool(re.search(r" (?:exterieur|deplacement) ", Q["T"])); m, n = ("À l'extérieur", "À domicile") if e else ("À domicile", "À l'extérieur"); u, v = (x[1], x[0]) if e else x
    return R_.R("%s, %s : %s cette saison." % (m, R_.le(T), _bil(R_, u)), d=["%s : %s." % (n, _bil(R_, v))] + (["En championnat seulement."] if s == "foot" else []), a=a, s=S_)
def formes(R_, Q, lg):
    """« L'equipe la plus en forme », « une equipe qui perd tout le temps », « imbattable a la maison », « la plus longue serie »"""
    s, x, nom = _ou(R_, Q, lg); T = Q["T"]; pire = bool(re.search(r" (?:perd\w*|crise|difficulte|galere\w*|nulles?|mauvaises?|froides?|defaites?|pires?|mal|faibles?|dernieres?) ", T)); dom = bool(re.search(r" (?:domicile|maison|chez (?:elles?|eux)) ", T)); ext = bool(re.search(r" (?:exterieur|deplacement) ", T)); D = []; V = []; E = R_._don(s).get("eq") or {} if s != "foot" else {}
    if dom or ext:
        X = _maison(R_, s, x); V = [(v[0] / float(sum(v)), v[0], c, _bil(R_, v), "%d-%d" % (v[0], v[-1]) if len(v) < 3 else "%d-%d-%d" % tuple(v)) for c, w in X.items() for v in [w[1] if ext else w[0]] if sum(v) > 3]; q = "à l'extérieur" if ext else "à domicile"
        if not V: D.append("Je n'ai pas le détail à domicile pour ce championnat : voici la forme des équipes.")
        else: D.append("Aucune équipe n'est imbattable : regarde le % du match.") if not pire else None
    elif re.search(r" (?:serie|suite|affilee|enchain\w*) ", T) and E:
        W = [(int(m.group(2)), m.group(1).upper()[:1] in "WV", c) for c, e in E.items() for m in [re.match(r"^([A-Za-z]+)(\d+)$", str(e.get("serie") or ""))] if m]; W = sorted((w for w in W if w[1] != pire), key=lambda w: -w[0])[:5]
        if W:
            n = lambda w: "%s de suite" % R_.plur(w[0], "défaite" if pire else "victoire"); C = R_.cote_eq(s, x, W[0][2])
            return R_.R("La plus longue série en cours en %s : %s, %s." % (nom, R_.le(C), n(W[0])), R=[{"n": R_.cote_eq(s, x, w[2])["n"], "v": n(w), "lo": R_.cote_eq(s, x, w[2])["lo"], "o": ["t", x, w[2]]} for w in W], d=["Une série ne dit pas tout : le % regarde toute la saison."], s=["Le prochain match %s" % R_.de(C), "La meilleure défense"])
    if not V:
        q = ""
        if s == "foot": V = [(f.count("V") + f.count("N") / 3.0, r["pts"], r["t"], "%s sur les %d derniers matchs" % (R_.plur(f.count("V"), "victoire"), len(f)), "%d sur %d" % (f.count("V"), len(f))) for r in (R_._safe(R_._foot().classement, x) or {}).get("rows") or [] for f in [r.get("f5") or ""] if len(f) > 2]
        else: V = [(e["l10v"], e.get("v") or 0, c, "%s sur les 10 derniers matchs" % R_.plur(e["l10v"], "victoire"), "%d sur 10" % e["l10v"]) for c, e in E.items() if e.get("l10v") is not None and (e.get("gp") or 0) > 9]
    if len(V) < 4: return None
    V.sort(key=lambda v: (v[0], v[1]) if pire else (-v[0], -v[1])); a = V[0]; C = R_.cote_eq(s, x, a[2]); M = R_.prochain(s, a[2], x)
    if M and M["et"] == "pre": O = M["B"] if M["A"]["c"] == a[2] else M["A"]; P = M["A"] if O is M["B"] else M["B"]; D.append("Prochain match : %s contre %s%s." % (R_.quand(M["t"]), R_.le(O), ", %s de chances de gagner" % R_.pc(P["p"]) if P.get("p") is not None else ""))
    return R_.R("%s %s en %s : %s, %s." % ("La plus faible" if pire and q else "La plus forte" if q else "La plus en difficulté" if pire else "La plus en forme", q, nom, R_.le(C), a[3]) if q else "%s en %s : %s, %s." % ("La plus en difficulté" if pire else "La plus en forme", nom, R_.le(C), a[3]), R=[{"n": R_.cote_eq(s, x, v[2])["n"], "v": v[4], "lo": R_.cote_eq(s, x, v[2])["lo"], "o": ["t", x, v[2]]} for v in V[:5]], d=D[:2], s=["Le prochain match %s" % R_.de(C), "La meilleure défense" if not pire else "La meilleure attaque"])
def total(R_, Q, z):
    """« Combien de buts a marque le PSG cette saison ? »"""
    s, lg, c = z[1], z[2], z[4]; T = R_.cote_eq(s, lg, c); en = bool(re.search(r" (?:encaiss\w*|pris|prend|concede\w*) ", Q["T"])); r = next((r for r in _tableau(R_, s, lg) if r[0] == c), None)
    if not r: return None
    n = int(round(r[2 if en else 1] * r[3])); u = "point" if s == "nba" else "but"; x = rang(R_, dict(Q, E=[z]), lg, 2 if en else 1) or {}
    return R_.R("%s %s %s %s en %s cette saison." % (R_.Le(T), R_.acc(T, "ont", "a"), "encaissé" if en else "marqué", R_.plur(n, u), R_.plur(r[3], "match") + (" de championnat" if s == "foot" else "")), d=[x.get("t") or ""], a=[["Voir l'équipe", "ouvre", "t", lg, c]], s=["Le meilleur buteur %s" % R_.de(T) if s != "nba" else "Le meilleur marqueur %s" % R_.de(T), "Le prochain match %s" % R_.de(T)])
def prevus(R_, Q, z):
    """« Le PSG va mettre combien de buts ? »"""
    s, lg, c = z[1], z[2], z[4]; j = Q["j"]; M = R_.prochain(s, c, lg) if not j["dit"] else next((M for M in R_.matchs(s, (j["a"], j["b"])) if c in (M["A"]["c"], M["B"]["c"])), None)
    if not M or M["et"] != "pre": return None
    X, O = (M["A"], M["B"]) if M["A"]["c"] == c else (M["B"], M["A"]); en = bool(re.search(r" (?:encaiss\w*|prendre|concede\w*) ", Q["T"])); x, y = (X.get("x"), O.get("x"))[::-1 if en else 1]
    if not x: return None
    f = lambda v: "%s %s" % (R_.nb(v, 0 if s == "nba" else 1), ("points" if v > 1 else "point") if s == "nba" else "buts" if v >= 2 else "but")
    return R_.R("%s %s %s environ %s %s contre %s." % (R_.Le(X), R_.acc(X, "devraient", "devrait"), "encaisser" if en else "marquer", f(x), R_.quand(M["t"], True), R_.le(O)), d=["C'est une moyenne : le vrai score peut être assez différent.", "Pour %s : environ %s." % (R_.le(O) if not en else R_.le(X), f(y)) if y else ""], E=[R_._match(M)], a=[["Voir le match", "match", s, M["m"]]], s=["Qui va marquer pour %s ?" % R_.le(X), "Quel score ?"] if s != "nba" else ["Qui va gagner ?", "Combien de points au total ?"])
def tops(R_, Q, z):
    """« Le meilleur buteur du PSG » : depuis le debut de la saison."""
    s, lg, c = z[1], z[2], z[4]; k = Q["k"] if Q["k"] in ("b", "a", "p", "d", "r", "3") else "b" if s == "foot" else "p"; k = "p" if k == "d" or (s == "nba" and k == "b") else k; T = R_.cote_eq(s, lg, c); L = R_._mem(("tclub", s, lg, c, k), 900, lambda: R_._safe(R_.H["tops_club"], s, lg, c, k) or []) if R_.H.get("tops_club") else []
    if not L: return None
    Z = {i: R_.trouve("p|%s|%s" % (lg, i)) for i, _n, _v, _g in L}; P = R_._photo([y for y in Z.values() if y]); w = {"b": ("but", "buts"), "a": ("passe", "passes"), "p": ("point", "points"), "r": ("rebond", "rebonds"), "3": ("panier à 3 points", "paniers à 3 points")}[k]
    if s == "foot" and k == "p": w = ("but ou passe", "buts et passes")
    v = lambda x: "%s %s%s" % (R_.nb(x), w[1] if x > 1 else w[0], " par match" if s == "nba" else ""); n = lambda i, m: R_._nomj(Z[i]) if Z.get(i) else m; q = {"b": "Le meilleur buteur", "a": "Le meilleur passeur", "r": "Le meilleur rebondeur", "3": "Le plus adroit à 3 points"}.get(k, "Le meilleur marqueur" if s == "nba" else "Le joueur le plus décisif" if s == "foot" else "Le meilleur pointeur")
    return R_.R("%s %s cette saison : %s, avec %s en %s." % (q, R_.de(T), n(L[0][0], L[0][1]), v(L[0][2]), R_.plur(L[0][3], "match")), R=[{"n": n(i, m), "t": R_.plur(g, "match"), "v": v(x), "ph": P.get("p|%s|%s" % (lg, i)) or "", "lo": T["lo"], "o": ["p", lg, i]} for i, m, x, g in L], d=["En championnat seulement."] if s == "foot" else [], a=[["Voir l'équipe", "ouvre", "t", lg, c]], c={"k": k if k != "p" or s != "foot" else "d"}, s=["Qui va marquer pour %s ?" % R_.le(T), "Le prochain match %s" % R_.de(T)])
def entre(R_, Q, A, B):
    """« Qui a gagne entre Edmonton et Washington hier ? » : leur dernier match, avec les buteurs."""
    s = A[1]; a, b = A[4], B[4]; TA, TB = R_.cote_eq(s, A[2], a), R_.cote_eq(s, B[2], b); r = None; G = []; j = Q["j"]; u = "point" if s == "nba" else "but"
    if s == "foot":
        F = R_._foot(); V = [(m, x) for m, x in R_._safe(F._tous, A[2], a) or [] if b in (m["h"], m["a"]) and m.get("bh") is not None]
        if V: m, x = V[-1]; h = m["h"] == a; r = (str(m["date"]), m["bh"] if h else m["ba"], m["ba"] if h else m["bh"], R_._match(R_._norm_foot(x, m, False)) if x in F.E else None); G = [e["n"] for e in m.get("evd") or m.get("ev") or [] if e.get("k") in ("but", "pen") and e.get("n")]
    else:
        M = next((M for M in R_._tous_hockey(s)[::-1] if M["et"] == "fin" and {a, b} == {M["A"]["c"], M["B"]["c"]} and M["A"].get("b") is not None), None); g = None
        if M: r = (M["d"], M["A" if M["A"]["c"] == a else "B"]["b"], M["B" if M["A"]["c"] == a else "A"]["b"], R_._match(M)); g = M.get("g") or {}
        else:
            h = R_._safe(R_.H["hier"], s) or {}; y = next((y for y in h.get("games") or [] if {y["ext"], y["dom"]} == {a, b}), None)
            if y: g = y.get("lv") or {}; e = y["ext"] == a; r = (str(y.get("night") or h.get("night") or ""), int(g.get("se" if e else "sd") or 0), int(g.get("sd" if e else "se") or 0), None)
            else:
                y = next((y for y in R_.cinq(s, a) if y.get("opp") == b and y.get("ts") is not None), None)
                if y: r = (str(y.get("d") or ""), y["ts"], y["os"], None)
        G = [x["j"] for x in (g or {}).get("goals") or [] if x.get("j") and not x.get("so")] if s != "nba" else []
    voir = [["Voir l'équipe", "ouvre", "t", z[2], z[4]] for z in (A, B)]; voir = [[t[0].replace("l'équipe", R_.le(T))] + t[1:] for t, T in zip(voir, (TA, TB))]
    if not r:
        D = [(R_._safe(R_._resultat, dict(Q, j=dict(j, t="soir")), T, []) or {}).get("t") for T in (TA, TB)]
        return R_.R("Je ne trouve pas de match %s entre %s et %s." % ("hier" if j["t"] == "hier" else "récent", R_.le(TA), R_.le(TB)), d=[x for x in D if x], a=voir)
    d, x, y, E = r; W, L, p, q = (TA, TB, x, y) if x >= y else (TB, TA, y, x); q_ = R_.le_jour(d) or "au dernier match"
    t = "Match nul %s entre %s et %s, %d à %d." % (q_, R_.le(TA), R_.le(TB), x, y) if x == y else "%s %s gagné %s contre %s, %d à %d." % (R_.Le(W), R_.acc(W, "ont", "a"), q_, R_.le(L), p, q)
    if re.search(r" (?:combien|nombre) (?:\w+ ){0,5}(?:buts|points) ", Q["T"]): t = "%s au total : %s" % (R_.plur(int(x + y), u), R_.bas(t))
    if j["t"] == "hier" and d and str(j["a"]) != d[:10]: t = "Pas de match entre eux hier. Le dernier : " + R_.bas(t)
    C = {}
    for n in G: C[n] = C.get(n, 0) + 1
    return R_.R(t, d=["Les buteurs : %s." % R_.liste("%s (%d)" % (n, c) if c > 1 else n for n, c in sorted(C.items(), key=lambda z: -z[1]))] if C else [], E=[E] if E else [], a=voir, s=["Le prochain match %s" % R_.de(W), "Le prochain match %s" % R_.de(L)])

# ---------------- le bon sujet ----------------
def hors(Q):
    """La question porte-t-elle sur quelque chose que le site ne connait pas ? Inutile alors de demander de quel joueur on parle."""
    x = next((k for k, r in _SUJETS if r.search(Q["T"])), None); return x in MOTS and x not in ("avant", "coach", "palmares", "evenement") and not (x == "salaire" and re.search(r" (?:si|mise\w*|parie\w*|cote|ticket) ", Q["T"])) and not (x == "stade" and _LIEU.search(Q["T"]))
_CLAIR = {"blesse", "stats", "prochain", "heure", "classement", "gardien", "cote", "chances", "pourquoi", "hier", "passe_", "exact", "ouvert", "ticket", "ensemble", "live", "chaine", "champion", "matchs", "top", "source", "favori", "sur", "pepite", "gagne"}
def doute(Q, r):
    """La reponse « par defaut » (le prochain match), quand un mot de la question n'a pas ete compris : le dire, au lieu de faire semblant."""
    m = a_cote(Q) if not Q["k"] and not (Q["F"] & _CLAIR) and not Q["j"]["dit"] and not Q["N"] and not r.get("k") else []
    if not m: return r
    return dict(r, t="Je n'ai pas compris « %s ». Voici ce que je sais :" % " ".join(m[:3]), d=[r["t"]] + (r.get("d") or [])[:1], k="inconnu")
_IDEE = _rx(r"(?:je|on) (?:fais|fait|joue|mise|met|mets|parie|prend|prends) quoi|qu est ce (?:que|qu) (?:je|on|tu) (?:fais|fait|joue|mise|parie|prends|conseille\w*|proposes?)|(?:une?|des|quelques|ton|tes) (?:idees?|suggestions?|conseils?)|(?:donne|trouve|propose|file|sors)(?: moi)? (?:un |des |quelque )?(?:trucs?|chose|bon coup|bons coups|pronos?|paris?)|quelque chose (?:de bien|de sympa|pour|a jouer)|un (?:petit )?truc|(?:que|quoi) (?:jouer|parier|miser|faire)|tu (?:me )?(?:conseilles|proposes) quoi|quoi (?:jouer|parier|prendre)|pas trop risquee?s?")
_VIE = _rx(r"(?:gagner|gagne|faire)(?: de)?(?: l| ma| sa)? (?:vie|argent|fortune)|(?:devenir|etre|finir) riche|vivre (?:des|de) (?:mes |ses )?paris?|gagner de l argent|rentable\w*|(?:les paris|parier) (?:c est|est ce|ca|vaut|rapporte)(?: \w+){0,3} (?:rentable|coup|rapporte|bien)|devenir pro\w*|en faire (?:un|mon) (?:metier|travail)")
_DOM = _rx(r"(?:jouer |joue |etre |match )?(?:a domicile|a la maison|a l exterieur)|avantage (?:du terrain|de la glace|a domicile|du public)")
_SERIES = _rx(r"(?:aller|va|vont|ira|iront|allez|peut|peuvent) (?:\w+ ){0,3}loin|(?:aller |faire |en |aux |finir en |jouer )(?:les )?(?:series|play ?offs?)|(?:se )?qualifi\w*|chances? (?:de |d )?(?:\w+ ){0,2}(?:series|play ?offs?)")
_SIMPLE = _rx(r"simples? (?:\w+ ){0,3}(?:ou|que|plutot que|vs) (?:\w+ ){0,2}(?:combines?|tickets?|multiples?)|(?:combines?|tickets?|multiples?)(?: \w+){0,4} (?:ou|que|plutot que|vs) (?:\w+ ){0,2}simples?")
_PERDU = _rx(r"(?:j ai |je |on )(?:encore |toujours |deja )?(?:perd\w*|rate\w*)(?: \w+){0,4} (?:de suite|d affilee|a la suite|encore|toujours|tout le temps|souvent|jamais)|je (?:perds|rate) (?:toujours|tout|encore|souvent|tous|a chaque)|(?:tous )?mes (?:paris|tickets|combines) (?:\w+ )?(?:passent jamais|ratent|perdent|sont perdus|passent pas)|je (?:ne )?gagne (?:jamais|pas|plus|rien)|(?:manque|pas) de chance(?:s)?$|poisse|malchance")
_CONSEIL = _rx(r"conseils? (?:\w+ ){0,3}(?:gagner|parier|debuter|debutant\w*)|comment (?:gagner|(?:mieux|bien) (?:parier|jouer|gagner)|(?:parier|jouer) (?:mieux|bien|intelligemment))|gagner (?:a|sur le) long terme|(?:quelle|une|ta|bonne|meilleure) strategie")
_REGARDE = _rx(r"quels? matchs? (?:\w+ ){0,4}(?:regarder|voir|suivre|mater|rater|manquer)|(?:regarder|voir|suivre|mater) quels? matchs?|matchs? a (?:ne pas )?(?:regarder|voir|suivre|rater|manquer)|(?:plus (?:beaux?|gros|interessants?)|meilleurs?|beaux?|gros|grands?) matchs?|(?:plus (?:belles?|grosses?)|meilleures?|belles?|grosses?) affiches?")
_FATIGUE = _rx(r"fatigu\w*|epuise\w*|(?:joue|jouent|jouait|jouaient) (?:deja )?(?:hier|la veille)|(?:a|ont) (?:deja )?joue (?:hier|la veille)|(?:deux|2) (?:matchs|soirs|jours) (?:de suite|d affilee)|enchain\w* (?:deux|2)")
_FORMES = _rx(r"equipes?(?: \w+){0,4} (?:en (?:grande |pleine |super |meilleure )?forme|en crise|en difficulte|imbattables?|invincibles?|invaincue?s?|chaudes?|froides?|nulles?|mauvaises?)|equipes? qui (?:\w+ )?(?:perd\w*|gagne\w*|enchain\w*|galere\w*|marche\w*)|imbattables?|invincibles?|(?:longue|grande|grosse) serie|serie de (?:victoires?|defaites?)|(?:victoires?|defaites?) (?:de suite|d affilee)|(?:plus (?:fortes?|faibles?)|meilleures? equipes?) (?:a domicile|a la maison|a l exterieur|en deplacement)|(?:gagne|perd)\w* (?:tout le temps|toujours|jamais) (?:a domicile|a la maison|a l exterieur|en deplacement)")
_CHEZ = _rx(r"a domicile|a la maison|chez (?:elle|eux|elles)|a l exterieur|en deplacement")
_TOPEQ = _rx(r"(?:meilleure?s?|premiers?|top) (?:buteurs?|passeurs?|pointeurs?|marqueurs?|rebondeurs?|scoreurs?)|(?:buteurs?|passeurs?|pointeurs?|marqueurs?|scoreurs?) (?:numero |no |n )(?:1|un)|(?:a|ont) (?:marque|mis|fait|inscrit) le plus|(?:a|ont) le plus (?:marque|de (?:buts|points|passes))|(?:buteurs?|passeurs?|pointeurs?|marqueurs?) (?:\w+ ){0,2}(?:cette saison|de la saison)")
_TOTAL = _rx(r"(?:combien|nombre) de (?:buts?|points?)")
_COMPARE = _rx(r"(?:buteurs?|buts?|marqueurs?) (?:ou|plutot que|vs) (?:\w+ ){0,3}(?:passeurs?|passes?)|passeurs? (?:ou|plutot que|vs) (?:\w+ ){0,3}buteurs?|(?:buteurs?|passeurs?) ou (?:les |des |la )?(?:pointeurs?|points?|victoires?|equipes?)")
def avant(Q, lg, R_):
    """Appelee avant les autres reponses : la reponse au sujet demande, ou None si la question parle bien de matchs, de chances ou de stats."""
    T = Q["T"]; F = Q["F"]; J, E = Q["J"], Q["E"]; nom = bool(J or E); j = Q["j"]["dit"]; lx = R_.lexique
    if F & {"detresse", "accro", "mineur"}: return None
    if not nom:
        if _VIE.search(T) and not [1 for v, u in Q["N"] if u == "euros"]: return lx.VIVRE
        if _DOM.search(T) and re.search(r" (?:change\w*|compte\w*|avantage\w*|importan\w*|influenc\w*|joue sur|mieux|aide\w*|utile|difference|vraiment|plus souvent) ", T): return lx.DOMICILE
        if _SIMPLE.search(T) and "ticket" in F and not [1 for v, u in Q["N"] if u in ("euros", "cote")]: return lx.SIMPLE_OU_COMBINE
        if _PERDU.search(T): return lx.PERTES
        if _CONSEIL.search(T) and not (F & {"garanti", "ticket"}): return lx.CONSEIL
        if _COMPARE.search(T) and re.search(r" (?:mieux|vaut|plutot|ou|parier|jouer|choisir|sur|preferes?) ", T): return lx.BUT_OU_PASSE
    x = next((k for k, r in _SUJETS if r.search(T)), None); eu = [1 for v, u in Q["N"] if u in ("euros", "cote")]
    if x == "age" and not J: x = "x" if re.search(r" plus (?:jeune|vieux|age) ", T) else None
    if x in ("taille", "poids", "numero", "main", "poste", "carriere", "club", "draft", "pays") and not J: x = {"taille": "x", "poids": "x", "draft": "evenement" if "quand" in T else None, "pays": "x" if re.search(r" (?:nationalite|quels? pays) ", T) else None}.get(x)
    if x == "salaire" and (eu or re.search(r" (?:je|j|on|tu) ", T) and not nom or re.search(r" (?:si|mise\w*|parie\w*|cote|ticket) ", T)): x = None          # « je gagne combien avec 10 euros »
    if x == "club" and (j or re.search(r" (?:ce soir|demain|prochain|quand) ", T)): x = None
    if x == "poste" and "blesse" in F: x = None
    if x == "avant" and "cette" in T and not J: x = None
    if x == "coach":
        z = (E or [R_.trouve_eq(q) for q in J if R_.trouve_eq(q)] or [None])[0]; c = R_._mem(("coach", z[1], z[4]), 21600, lambda: R_._safe(R_.H["coach"], z[1], z[4], (R_.prochain(z[1], z[4], z[2]) or {}).get("id") or (R_.dernier(z[1], z[4]) or [""])[-1]) or "") if z and z[1] in ("nhl", "nba") else ""
        if c: T_ = R_.cote_eq(z[1], z[2], z[4]); return R_.R("L'entraîneur %s : %s." % (R_.de(T_), c), a=[["Voir l'équipe", "ouvre", "t", z[2], z[4]]], s=["Le prochain match %s" % R_.de(T_), "La forme %s" % R_.de(T_)])
    if x == "stade" and nom and _LIEU.search(T): x = None
    if x == "palmares" and "record" in T and E and not re.search(r" (?:battre|bat|plus|histoire|absolu|monde) ", T): x = None; F.add("stats")
    if x in ("evenement",) and nom and not re.search(r" (?:all star|finale|coupe du monde|mondial|euro) ", T): x = None
    if x == "prive": return inconnu(R_, Q, lg, MOTS["prive"], "prive", ["Je parle seulement de ses matchs et de ses chiffres."] if J else None)
    if x == "x": return inconnu(R_, Q, lg, "Je n'ai pas ce classement-là.")
    if x == "avant" and not J: return inconnu(R_, Q, lg, MOTS["avant"])
    if x in MOTS and x not in ("avant",): return inconnu(R_, Q, lg, MOTS[x])
    if x and J and len(J) == 1: return joueur(R_, Q, J[0], x, lg)
    if J and len(J) == 1 and _SANS.search(T) and not (F & {"ticket"}):
        r = sans_lui(R_, Q, J[0])
        if r: return r
    if _LIEU.search(T) and nom and len(E) < 2 and not Q["k"]:
        r = lieu(R_, Q, (E or J)[0])
        if r: return r
    if J: return coupe(R_, Q, J[0]) if len(J) == 1 and J[0][1] == "foot" and Q["lg"] and Q["lg"] != J[0][2] and re.search(r" combien| stats | (?:a|ont) (?:marque|mis|fait) | buts? (?:en|a) | passes? en ", T) and not re.search(r" (?:va|vont|peut|ce soir|demain|prochain\w*|chances) ", T) else None
    if len(E) < 2 and not j and _SERIES.search(T) and "matchs" not in F: return series(R_, Q, lg)
    if re.search(r" derb(?:y|ys|ies) ", T) and not E: x = R_.les_matchs(Q, lg); return dict(x, t="Je ne sais pas dire quels matchs sont des derbys. Voici tous les matchs.", d=[x["t"]] + (x.get("d") or [])[:1])
    fut = bool(re.search(r" (?:va|vont|ira|peut|peuvent|chances?|ce soir|demain|prochain\w*|mettre|marquer|gagner) ", T))
    if len(E) == 1 and Q["j"]["t"] != "hier" and "ticket" not in F and "passe_" not in F and re.search(r" combien de (?:buts?|points?) .*(?:va|vont|devrai\w*|peut|peuvent|ce soir|demain|prochain\w*) | (?:va|vont|devrai\w*|peut|peuvent) (?:\w+ ){0,2}(?:marquer|mettre|encaisser|prendre|faire|inscrire) combien ", T) and not re.search(r" (?:total|match|ensemble) ", T):
        x = prevus(R_, Q, E[0])
        if x: return x
    if len(E) == 1 and not j and not fut and "ticket" not in F:
        if _TOPEQ.search(T):
            x = tops(R_, Q, E[0])
            if x: return x
        if _TOTAL.search(T) and ("passe_" in F or re.search(r" (?:saison|encaiss\w*|depuis) ", T)) and (Q["k"] != "p" or E[0][1] == "nba") and not re.search(r" (?:hier|dernier|classement) ", T):
            x = total(R_, Q, E[0])
            if x: return x
        if _CHEZ.search(T) and not (F & {"matchs", "prochain", "heure"}) and not _LIEU.search(T): return maison(R_, Q, E[0])
    if len(E) == 1 and _CREUX.search(T) and not j and ("pourquoi" in F or ((Q["k"] in (None, "v") or Q["k"] == "n" and re.search(r" (?:est|sont|etre|si|trop|vraiment|devenus?) (?:\w+ )?nul(?:le)?s? ", T)) and not re.search(r" (?:va|vont|gagner|chances|cote|prochain\w*|battre|matchs?) ", T))): return creux(R_, Q, E[0])
    if _RESTE.search(T) and E: return restants(R_, Q)
    if len(E) < 2 and not j and not (F & {"ticket"}):
        if _DEFENSE.search(T): return rang(R_, Q, lg, 2)
        if _ATTAQUE.search(T): return rang(R_, Q, lg, 1)
    if "gardien" in F and not E and re.search(r" (?:meilleur\w*|top|pires?|plus (?:fort|solide|chaud|bon)\w*|en forme) ", T):
        x = gardiens(R_, Q, lg)
        if x: return x
    if len(E) < 2 and _CHAUD.search(T) and "ticket" not in F: return chauds(R_, Q, lg)
    if E: return None
    if "ticket" not in F:
        if _FATIGUE.search(T) and (Q["j"]["t"] != "hier" or "fatigu" in T): return fatigue(R_, Q if Q["j"]["t"] != "hier" else dict(Q, j={"a": Q["j"]["a"] + timedelta(days=1), "b": Q["j"]["b"] + timedelta(days=1), "dit": 0, "t": "soir"}), lg)
        if _FORMES.search(T) and not re.search(r" (?:va|vont) (?:gagner|perdre|battre) | ce soir | demain ", T) and "blesse" not in F:
            x = formes(R_, Q, lg)
            if x: return x
        if _REGARDE.search(T) and not re.search(r" (?:buts?|facile|serre|risque\w*|parier|miser|jouer) ", T): return affiches(R_, Q, lg)
    if re.search(r" quel match| quels matchs| (?:plus|le plus) de chances?", T) and re.search(r" (?:prolongations?|matchs? nuls?|tirs? au but|egalite|nul) ", T) and Q["S"] != ["foot"] and lg not in R_._foot().E:
        x = serre(R_, dict(Q, S=[s for s in R_._sports(Q, lg) if s != "foot"]), lg, False); return dict(x, d=["Plus un match est serré, plus il va souvent en prolongation. Le site ne calcule pas ce % exact."]) if x.get("E") else x
    if re.search(r" (?:combien|nombre) (?:\w+ ){0,4}(?:d equipes?|de clubs?|de franchises?) ", T):
        s, l, n = _ou(R_, Q, lg); L = R_._rangs(s, l)
        if L: return R_.R("%s : %d équipes." % (n[:1].upper() + n[1:], len(L)), a=[R_._va("Voir le classement", l, "class")], s=["Le classement", "Les matchs du soir"])
    if "ticket" not in F and _ECART.search(T) and not eu: return serre(R_, Q, lg, True)
    if "ticket" not in F and _SERRE.search(T): return serre(R_, Q, lg, False)
    if _IDEE.search(T) and not (F & {"ticket", "pepite", "matchs", "aide", "live", "hier", "garanti"}) and not Q["k"]: return idees(R_, Q, lg)
    return None

# des mots qui n'annoncent aucun sujet particulier : « parle-moi de Crosby », « Crosby, ça vaut le coup ? »
_NEUTRES = set("""parle parler parles dis dire dit moi toi penses pense penser avis info infos information informations savoir sais connais connait vaut coup bon bonne bien interessant interessante jouable valable faut mettre met mets prendre prends jouer joue jouent
    pari parier parie miser mise sur ce soir cette nuit demain aujourd hui match matchs contre face va vont peut chances chance pourcent pourcentage prono pronostic pronos analyse analyser donne donner montre montrer cherche voir veux voudrais aimerais svp stp plait merci salut bonjour bonsoir slt alors sinon juste
    joueur joueurs equipe equipes club situation cas niveau tout toutes toutes truc chose genre question sens crois croire estime idee idees conseille conseil conseilles tente tenter risque risquee risquer sera serait etre est sont fait faire comment quoi combien quel quelle probabilite proba probable possible resume resumer rapidement vite svp hein bref
    actuel actuelle actuellement encore toujours vraiment surtout plutot aussi meme deja bientot saison forme stats serie bilan attendre attend attendu espere esperer mieux meilleur ok oui non pourquoi raison jeu sport hockey foot basket nhl nba khl liiga magnus ligue premier premiere retour pres loin hockeyeur footballeur basketteur mec gars""".split())
def a_cote(Q):
    """Les mots de la question que rien n'a compris. S'il y en a, la reponse « par defaut » (le prochain match) serait a cote."""
    from questions import RX, VIDE, nombre
    T = Q["T"]; vus = {w for k in RX for m in RX[k].finditer(T) for w in m.group(0).split()}
    return [w for w in Q["X"] if len(w) > 3 and w not in vus and w not in VIDE and w not in _NEUTRES and nombre(w) is None and not re.search(r"\d", w)]
