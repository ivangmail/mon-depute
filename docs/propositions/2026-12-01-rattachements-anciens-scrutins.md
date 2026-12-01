# Rattachement des anciens votes sur l'ensemble à leur texte (point 4.4)

Session `[évol] 4.4 Recherche par texte et surnom`, branche `projet/recherche-texte-surnom`,
partie de `main` au commit `c034d32`. Proposition du 01/12/2026, **à valider par l'éditeur**.

## Le constat

Avant mars 2026, les données ouvertes de l'Assemblée n'indiquent le dossier d'aucun
scrutin (`dossierLegislatif: null` dans `Scrutins.json.zip`, vérifié le 01/12/2026 sur le
scrutin n° 2957). Sur 240 votes sur l'ensemble d'un texte, 150 n'avaient donc pas de texte,
dont la loi Duplomb. Les dossiers, de leur côté, ne renvoient presque jamais vers leurs
scrutins (289 références, surtout des motions de censure).

## La méthode (option B retenue par l'éditeur le 01/12/2026)

Chaque vote est ajouté à `collecte/rattachements_scrutins.csv`, déjà relu par l'éditeur :

- **136 votes** : un document du dossier porte exactement le titre du scrutin (après retrait
  de « l'ensemble de la… » et de la lecture entre parenthèses ; loi organique distinguée de la
  loi ordinaire), et le dossier a une étape (séance ou décision) le jour du vote ; un seul
  dossier remplit ces deux conditions.
- **14 votes** : vérifiés au cas par cas (titre fautif dans les données, titre modifié en
  navette, homonymes). Ils sont listés en premier ci-dessous.

Points d'attention :

- 23 votes portent sur des dossiers ouverts sous une législature précédente (15ᵉ ou 16ᵉ) : propositions de
  loi venues du Sénat ou reprises (identifiant `DLR5L15…` ou `DLR5L16…`).
- Le scrutin 1303 (loi ordinaire sur le mode de scrutin municipal, deuxième lecture) et le
  1304 (loi organique du même nom) sont rattachés à deux dossiers différents.
- Les votes 242 et 445 portent sur une partie d'un budget : rattachés, mais non présentés
  dans la recherche de textes (votes sur l'ensemble du texte seulement).
- Non vérifié sur les pages officielles des 150 scrutins une à une : la vérification repose
  sur les données ouvertes (titres des documents, dates des étapes). **À VÉRIFIER** par
  sondage si l'éditeur le souhaite.

## Les 14 votes vérifiés au cas par cas

| Scrutin | Date | Vote sur | Dossier | Titre du dossier | Vérification |
|---|---|---|---|---|---|
| 242 | 04/11/2024 | deuxième partie du projet de loi de financement de la sécurité sociale pour 2025 (première lecture). | DLR5L17N50588 | Projet de loi de financement de la sécurité sociale pour 2025 | deuxième partie du budget de la Sécurité sociale pour 2025 ; séance sur ce dossier le même jour |
| 445 | 19/11/2024 | première partie du projet de loi de finances de fin des gestion pour 2024 (première lecture). | DLR5L17N50838 | Projet de loi de finances de fin de gestion pour 2024 | première partie ; titre du scrutin fautif (« fin des gestion ») ; décision sur ce dossier le même jour |
| 611 | 23/01/2025 | proposition de loi visant à lutter contre les pannes d'ascenceur non prises en charge (première lecture). | DLR5L17N50777 | Lutter contre les pannes d'ascenseurs non prises en charge | titre du scrutin fautif (« ascenceur ») ; décision sur ce dossier le même jour |
| 788 | 11/02/2025 | proposition de loi relative à la sûreté dans les transports (première lecture). | DLR5L16N49176 | Proposition de loi relative au renforcement de la sûreté dans les transports | dossier ouvert sous la 16e législature ; décision sur ce dossier le même jour |
| 914 | 06/03/2025 | proposition de loi visant à endiguer le prolifération du frelon asiatique et à préserver la filière apicole (p… | DLR5L16N49472 | Proposition de loi visant à endiguer la prolifération du frelon asiatique et à p… | dossier ouvert sous la 16e législature ; titre du scrutin fautif (« le prolifération ») ; décision le même jour |
| 921 | 06/03/2025 | proposition de loi visant à simplifier la sortie de l'indivison successorale (première lecture). | DLR5L17N51329 | Simplifier la sortie de l’indivision successorale | titre du scrutin fautif (« indivison ») ; décision sur ce dossier le même jour |
| 959 | 11/03/2025 | proposition de loi visant à lutter contre la disparition des terres agricoles et renforcer la régulation des p… | DLR5L17N51312 | Lutter contre la disparition des terres agricoles et renforcer la régulation des… | titre presque identique ; décision sur ce dossier le même jour |
| 1303 | 07/04/2025 | proposition de loi visant à harmoniser le mode de scrutin aux élections municipales afin de garantir la vitali… | DLR5L15N43846 | Renforcement de la parité dans les fonctions électives et exécutives du bloc com… | loi ordinaire, distincte de la loi organique N50579 (scrutin 1304) ; rapport « modifiée par le Sénat » ; deuxième lecture le même jour |
| 2653 | 24/06/2025 | proposition de loi portant programmation nationale pour l'énergie et le climat pour les années 2025 à 2035 (pr… | DLR5L16N49849 | Programmation nationale et simplification normative dans le secteur économique d… | titre modifié en navette (« programmation nationale et simplification normative… de l'énergie ») ; première lecture le même jour |
| 2900 | 02/07/2025 | projet de loi portant création de l'établissement public du commerce et de l'industrie de Corse (première lect… | DLR5L17N52002 | Projet de loi portant création de l’établissement public du commerce et de l’ind… | titre presque identique ; décision sur ce dossier le même jour |
| 3018 | 10/07/2025 | proposition de loi relative au mode d'élection des membres du Conseil de Paris et des conseils municipaux de L… | DLR5L17N50692 | Réformer le mode d'élection des membres du Conseil de Paris et des conseils muni… | lecture définitive le même jour ; titre modifié en navette |
| 4442 | 02/12/2025 | projet de loi de fin de gestion pour 2025 (texte de la commission mixte paritaire). | DLR5L17N53135 | Projet de loi de finances de fin de gestion pour 2025 | titre du scrutin fautif (« projet de loi de fin de gestion ») ; décision sur ce dossier le même jour |
| 4839 | 18/12/2025 | proposition de loi visant à reconnaître le préjudice subi par les personnes condamnées sur le fondement de la … | DLR5L17N51351 | Proposition de loi visant à reconnaître le préjudice subi par les personnes cond… | titre presque identique (IVG) ; décision sur ce dossier le même jour |
| 4947 | 23/12/2025 | projet de loi spéciale prévue par l'article 45 de la loi organique du 1er août 2001 relative aux lois de finan… | DLR5L17N53386 | Projet de loi spéciale prévue par l'article 45 de la loi organique n°2001-692 du… | loi spéciale de décembre 2025, distincte de celle de 2024 (N51079) ; décision le même jour |

## Les 136 votes rapprochés par titre et date

| Scrutin | Date | Vote sur | Dossier | Titre du dossier |
|---|---|---|---|---|
| 217 | 31/10/2024 | proposition de loi visant à restaurer un système de retraite plus juste en annulant les dernières réformes por… | DLR5L17N50453 | Restaurer un système de retraite plus juste en annulant les dernières réformes p… |
| 266 | 06/11/2024 | proposition de loi organique visant à reporter le renouvellement général des membres du congrès et des assembl… | DLR5L17N50450 | Proposition de loi organique visant à reporter le renouvellement général des mem… |
| 289 | 07/11/2024 | proposition de loi visant à renforcer les outils de régulation des meublés de tourisme à l'échelle locale (tex… | DLR5L16N47722 | Remédier aux déséquilibres du marché locatif en zone tendue |
| 451 | 20/11/2024 | proposition de loi organique portant réforme du financement de l'audiovisuel public (première lecture). | DLR5L17N50168 | Proposition de loi organique portant réforme du financement de l'audiovisuel pub… |
| 452 | 20/11/2024 | proposition de loi visant à sécuriser le mécanisme de purge des nullités (première lecture). | DLR5L16N50082 | Proposition de loi visant à sécuriser le mécanisme de purge des nullités |
| 455 | 20/11/2024 | proposition de loi visant à prolonger la dérogation d'usage des titres restaurant pour tout produit alimentair… | DLR5L17N50820 | Prolonger la dérogation d’usage des titres restaurant pour tout produit alimenta… |
| 502 | 03/12/2024 | proposition de loi visant à la création d'un centre hospitalier universitaire en Corse (première lecture). | DLR5L17N50604 | Création d’un centre hospitalier universitaire en Corse |
| 504 | 03/12/2024 | proposition de loi visant à réduire et à encadrer les frais bancaires sur succession (deuxième lecture). | DLR5L16N49258 | Réduire et encadrer les frais bancaires sur succession |
| 515 | 03/12/2024 | proposition de loi visant à optimiser la protection et l'accompagnement des parents d'enfants atteints de canc… | DLR5L17N50444 | Optimiser la protection et l'accompagnement des parents d'enfants atteints de ca… |
| 516 | 03/12/2024 | proposition de loi sur le remboursement intégral des fauteuils roulants par l'Assurance maladie (première lect… | DLR5L17N50370 | Remboursement intégral des fauteuils roulants par l’Assurance maladie |
| 518 | 04/12/2024 | projet de loi de finances de fin de gestion pour 2024 (texte de la commission mixte paritaire). | DLR5L17N50838 | Projet de loi de finances de fin de gestion pour 2024 |
| 525 | 16/12/2024 | projet de loi spéciale prévue par l'article 45 de la loi organique du 1er août 2001 relative aux lois de finan… | DLR5L17N51079 | Projet de loi spéciale prévue par l’article 45 de la loi organique du 1er août 2… |
| 580 | 22/01/2025 | projet de loi d'urgence pour Mayotte (première lecture). | DLR5L17N51222 | Projet de loi d'urgence pour Mayotte |
| 589 | 22/01/2025 | proposition de loi relative à l'exercice de la démocratie agricole (première lecture). | DLR5L17N50915 | Exercice de la démocratie agricole |
| 596 | 23/01/2025 | proposition de loi visant à prendre des mesures d'urgence contre la vie chère et à réguler la concentration de… | DLR5L17N50779 | Prendre des mesures d’urgence contre la vie chère et réguler la concentration de… |
| 600 | 23/01/2025 | proposition de loi, adoptée par le Sénat, relative à l'instauration d'un nombre minimum de soignants par patie… | DLR5L16N46650 | Proposition de loi relative à l'instauration d'un nombre minimum de soignants pa… |
| 606 | 23/01/2025 | proposition de loi visant à rendre accessible à tous les étudiants le repas à 1 euro (première lecture). | DLR5L17N50778 | Rendre accessible à tous les étudiants le repas à 1 euro |
| 612 | 23/01/2025 | proposition de loi prenant des mesures d'urgence pour protéger nos enfants accueillis en crèches privées à but… | DLR5L17N50775 | Mesures d’urgence pour protéger nos enfants accueillis en crèches privées à but … |
| 617 | 27/01/2025 | proposition de loi visant à améliorer le traitement des maladies affectant les cultures végétales à l'aide d'a… | DLR5L17N50636 | Améliorer le traitement des maladies affectant les cultures végétales à l’aide d… |
| 653 | 27/01/2025 | proposition de loi contre toutes les fraudes aux aides publiques (première lecture). | DLR5L17N50715 | Contre toutes les fraudes aux aides publiques |
| 657 | 28/01/2025 | proposition de loi visant à renforcer la lutte contre les violences sexuelles et sexistes (première lecture). | DLR5L17N51017 | Renforcer la lutte contre les violences faites aux femmes et aux enfants |
| 658 | 28/01/2025 | proposition de loi visant à améliorer la prise en charge des soins et dispositifs spécifiques au traitement du… | DLR5L16N49801 | Prise en charge intégrale des soins liés au traitement du cancer du sein par l'a… |
| 682 | 29/01/2025 | proposition de loi visant à restreindre la vente de protoxyde d’azote aux seuls professionnels et à renforcer … | DLR5L17N50911 | Restreindre la vente de protoxyde d’azote aux seuls professionnels et renforcer … |
| 685 | 30/01/2025 | proposition de résolution européenne relative à l’adoption et à la mise en œuvre d’exigences à l’importation p… | DLR5L17N50476 | Adoption et mise en œuvre d’exigences à l’importation pour le respect de normes … |
| 692 | 04/02/2025 | proposition de loi visant à interdire les dispositifs électroniques de vapotage à usage unique (texte de la co… | DLR5L16N46655 | Interdire les dispositifs électroniques de vapotage à usage unique |
| 738 | 06/02/2025 | proposition de loi visant à renforcer les conditions d'accès à la nationalité française à Mayotte (première le… | DLR5L17N51039 | Renforcer les conditions d'accès à la nationalité française à Mayotte |
| 740 | 10/02/2025 | proposition de loi, adoptée par le Sénat, pour améliorer la prise en charge de la sclérose latérale amyotrophi… | DLR5L16N49796 | Proposition de loi pour améliorer la prise en charge de la sclérose latérale amy… |
| 742 | 10/02/2025 | proposition de loi visant à permettre l'élection du maire d'une commune nouvelle en cas de conseil municipal i… | DLR5L16N49843 | Proposition de loi visant à permettre l'élection du maire d'une commune nouvelle… |
| 789 | 12/02/2025 | proposition de loi visant à adapter le fonctionnement des instances de gouvernance des chambres d'agriculture … | DLR5L17N50915 | Exercice de la démocratie agricole |
| 790 | 12/02/2025 | projet de loi d'urgence pour Mayotte (texte de la commission mixte paritaire). | DLR5L17N51222 | Projet de loi d'urgence pour Mayotte |
| 805 | 13/02/2025 | proposition de loi visant à restaurer l'autorité de la justice à l'égard des mineurs délinquants et de leurs p… | DLR5L17N50690 | Restaurer l'autorité de la justice à l'égard des mineurs délinquants et de leurs… |
| 840 | 18/02/2025 | proposition de loi visant à proroger le dispositif d'expérimentation favorisant l'égalité des chances pour l'a… | DLR5L17N51161 | Proroger le dispositif d’expérimentation favorisant l’égalité des chances pour l… |
| 844 | 19/02/2025 | projet de loi d'orientation pour la souveraineté alimentaire et agricole et le renouvellement des générations … | DLR5L16N49726 | Souveraineté en matière agricole et renouvellement des générations en agricultur… |
| 852 | 20/02/2025 | proposition de loi visant à protéger la population des risques liés aux substances perfluoroalkylées et polyfl… | DLR5L16N49455 | Protéger la population des risques liés aux substances per- et polyfluoroalkylée… |
| 881 | 20/02/2025 | proposition de loi instaurant un impôt plancher de 2 % sur le patrimoine des ultra riches (première lecture). | DLR5L17N51215 | Impôt plancher de 2 % sur le patrimoine des ultra riches |
| 898 | 06/03/2025 | proposition de loi pour un démarchage téléphonique consenti et une protection renforcée des consommateurs cont… | DLR5L17N51563 | Proposition de loi pour un démarchage téléphonique consenti et une protection re… |
| 912 | 06/03/2025 | proposition de loi relative à l'organisation et aux missions des professionnels de santé, vétérinaires, psycho… | DLR5L17N51346 | Création du cadre d'emploi des personnels de santé des services d’incendie et de… |
| 918 | 06/03/2025 | de de la proposition de loi instaurant des réponses adaptées et proportionnées pour prévenir notamment le déve… | DLR5L17N51328 | Instaurer un dispositif de sanction contraventionnelle pour prévenir le développ… |
| 931 | 10/03/2025 | proposition de loi simplifiant l'ouverture des débits de boissons en zone rurale (première lecture). | DLR5L17N51453 | Simplifier l'ouverture des débits de boisson en zone rurale |
| 944 | 10/03/2025 | proposition de loi sur la profession d'infirmier (première lecture). | DLR5L17N51002 | Profession d'infirmier |
| 947 | 11/03/2025 | proposition de résolution relative à la publicisation des doléances du grand débat national (art. 34-1 de la C… | DLR5L17N50452 | La publicisation des doléances du grand débat national |
| 997 | 13/03/2025 | proposition de loi visant à assouplir la gestion des compétences "eau" et "assainissement" (première lecture). | DLR5L16N49927 | Proposition de loi visant à assouplir la gestion des compétences « eau » et « as… |
| 1018 | 13/03/2025 | proposition de résolution tendant à la création d'une commission d'enquête sur les effets psychologiques de Ti… | DLR5L17N51279 | Les effets psychologiques de TikTok sur les mineurs |
| 1038 | 17/03/2025 | proposition de loi visant à renforcer la stabilité économique et la compétitivité du secteur agroalimentaire (… | DLR5L17N51504 | Renforcer la stabilité économique et la compétitivité du secteur agroalimentaire |
| 1041 | 18/03/2025 | proposition de loi relative au renforcement de la sûreté dans les transports (texte de la commission mixte par… | DLR5L16N49176 | Proposition de loi relative au renforcement de la sûreté dans les transports |
| 1192 | 31/03/2025 | proposition de résolution pour une stratégie nationale de prévention sur le chemsex (article 34-1 de la Consti… | DLR5L17N50589 | Pour une stratégie nationale de prévention sur le chemsex |
| 1193 | 31/03/2025 | proposition de loi contre les fraudes aux moyens de paiement scripturaux (première lecture). | DLR5L17N51434 | Contre les fraudes aux moyens de paiement scripturaux |
| 1194 | 01/04/2025 | proposition de loi visant à sortir la France du piège du narcotrafic (première lecture). | DLR5L17N50169 | Proposition de loi visant à sortir la France du piège du narcotrafic |
| 1195 | 01/04/2025 | proposition de loi organique fixant le statut du procureur de la République anti-criminalité organisée (premiè… | DLR5L17N51078 | Proposition de loi organique fixant le statut du procureur national anti-stupéfi… |
| 1202 | 01/04/2025 | proposition de loi visant à modifier la définition pénale du viol et des agressions sexuelles (première lectur… | DLR5L17N51349 | Modifier la définition pénale du viol et des agressions sexuelles |
| 1203 | 02/04/2025 | projet de loi portant diverses dispositions d'adaptation au droit de l'Union européenne en matière économique,… | DLR5L17N50796 | Diverses dispositions d’adaptation au droit de l’Union européenne en matière éco… |
| 1212 | 02/04/2025 | proposition de loi visant à renforcer le contrôle du Parlement en période d'expédition des affaires courantes … | DLR5L17N51510 | Renforcer le contrôle du Parlement en période d’expédition des affaires courante… |
| 1234 | 03/04/2025 | proposition de loi visant à valoriser la réserve communale de sécurité civile (première lecture). | DLR5L17N51518 | Valoriser la réserve communale de sécurité civile |
| 1262 | 03/04/2025 | proposition de loi visant à faire exécuter les peines d’emprisonnement ferme (première lecture). | DLR5L17N50631 | Faire exécuter les peines d'emprisonnement ferme |
| 1265 | 03/04/2025 | proposition de loi visant à renforcer la démographie professionnelle des orthophonistes (première lecture). | DLR5L17N51014 | Renforcer la démographie professionnelle des orthophonistes |
| 1304 | 07/04/2025 | proposition de loi organique visant à harmoniser le mode de scrutin aux élections municipales afin de garantir… | DLR5L17N50579 | Proposition de loi organique visant à harmoniser le mode de scrutin aux élection… |
| 1306 | 07/04/2025 | proposition de loi visant à convertir des centrales à charbon vers des combustibles moins émetteurs en dioxyde… | DLR5L17N51485 | Proposition de loi visant à convertir des centrales à charbon vers des combustib… |
| 1308 | 08/04/2025 | proposition de loi visant à renforcer les conditions d'accès à la nationalité française à Mayotte (texte de la… | DLR5L17N51039 | Renforcer les conditions d'accès à la nationalité française à Mayotte |
| 1319 | 09/04/2025 | proposition de loi visant à renforcer la stabilité économique et la compétitivité du secteur agroalimentaire (… | DLR5L17N51504 | Renforcer la stabilité économique et la compétitivité du secteur agroalimentaire |
| 1330 | 09/04/2025 | proposition de loi visant à réformer le mode d'élection des membres du Conseil de Paris et des conseils munici… | DLR5L17N50692 | Réformer le mode d'élection des membres du Conseil de Paris et des conseils muni… |
| 1473 | 29/04/2025 | proposition de loi visant à sortir la France du piège du narcotrafic (texte de la commission mixte paritaire). | DLR5L17N50169 | Proposition de loi visant à sortir la France du piège du narcotrafic |
| 1474 | 29/04/2025 | proposition de loi organique fixant le statut du procureur de la République national anti-criminalité organisé… | DLR5L17N51078 | Proposition de loi organique fixant le statut du procureur national anti-stupéfi… |
| 1550 | 05/05/2025 | proposition de loi visant à renforcer le parcours inclusif des enfants à besoins éducatifs particuliers (premi… | DLR5L17N50686 | Renforcer le parcours inclusif des élèves en situation de handicap |
| 1553 | 05/05/2025 | proposition de loi visant à protéger les personnes engagées dans un projet parental des discriminations au tra… | DLR5L17N50689 | Protéger les personnes engagées dans un projet parental des discriminations au t… |
| 1601 | 07/05/2025 | proposition de loi relative à la lutte contre l'antisémitisme, le racisme, les discriminations, les violences … | DLR5L17N50724 | Proposition de loi relative à la lutte contre l'antisémitisme dans l'enseignemen… |
| 1604 | 07/05/2025 | proposition de loi visant à préserver les droits des victimes dont la plainte est classée sans suite (première… | DLR5L17N51716 | Préserver les droits des victimes dépositaires de plaintes classées sans suite |
| 1607 | 07/05/2025 | proposition de loi visant à lutter contre les déserts médicaux, d'initiative transpartisane (première lecture)… | DLR5L17N51516 | Contre les déserts médicaux, d'initiative transpartisane |
| 1624 | 13/05/2025 | proposition de loi visant à renforcer l'autorité de la justice à l'égard des mineurs délinquants et de leurs p… | DLR5L17N50690 | Restaurer l'autorité de la justice à l'égard des mineurs délinquants et de leurs… |
| 1717 | 15/05/2025 | proposition de loi de simplification du droit de l'urbanisme et du logement (première lecture). | DLR5L17N51852 | Simplification du droit de l'urbanisme et du logement |
| 1723 | 15/05/2025 | proposition de loi visant à lutter contre la mortalité infantile (première lecture). | DLR5L17N51849 | Lutter contre la mortalité infantile |
| 1724 | 15/05/2025 | proposition de loi visant à créer une croix de la valeur des sapeurs-pompiers volontaires et professionnels (p… | DLR5L17N50413 | Créer une croix de la valeur des sapeurs-pompiers volontaires et professionnels |
| 1725 | 15/05/2025 | proposition de loi visant à lutter contre la pédocriminalité (première lecture). | DLR5L17N50627 | Lutter contre la pédocriminalité |
| 2104 | 26/05/2025 | projet de loi relatif au transfert à l’Etat des personnels enseignants de l’enseignement du premier degré dans… | DLR5L17N51986 | Projet de loi relatif au transfert à l’Etat des personnels enseignants de l’ense… |
| 2106 | 27/05/2025 | proposition de loi visant à garantir l'égal accès de tous à l’accompagnement et aux soins palliatifs (première… | DLR5L17N51672 | Soins palliatifs et d’accompagnement |
| 2107 | 27/05/2025 | proposition de loi relative au droit à l’aide à mourir (première lecture). | DLR5L17N51670 | Fin de vie |
| 2214 | 02/06/2025 | proposition de loi visant à garantir un cadre fiscal stable, juste et lisible pour nos micro-entrepreneurs et … | DLR5L17N51973 | Garantir un cadre fiscal stable, juste et lisible pour nos micro-entrepreneurs e… |
| 2215 | 03/06/2025 | proposition de loi visant à faciliter la transformation des bureaux et autres bâtiments en logements (texte de… | DLR5L16N49107 | Faciliter la transformation des bureaux en logements |
| 2217 | 03/06/2025 | proposition de loi créant l'homicide routier et visant à lutter contre la violence routière (deuxième lecture)… | DLR5L16N48739 | Création d'un homicide routier et visant à lutter contre la violence routière |
| 2220 | 03/06/2025 | proposition de loi portant reconnaissance de la Nation envers les rapatriés d'Indochine et réparation des préj… | DLR5L17N51499 | Reconnaissance de la Nation envers les rapatriés d’Indochine et réparation des p… |
| 2244 | 04/06/2025 | proposition de loi relative au droit de vote par correspondance des personnes détenues (première lecture). | DLR5L17N51052 | Proposition de loi relative au droit de vote par correspondance des personnes dé… |
| 2256 | 04/06/2025 | proposition de loi permettant aux salariés de participer aux collectes de sang, de plaquettes ou de plasma sur… | DLR5L17N51132 | Permettre aux salariés de participer aux collectes de sang, de plaquettes ou de … |
| 2262 | 05/06/2025 | proposition de loi expérimentant l'encadrement des loyers et améliorant l'habitat dans les outre-mer (première… | DLR5L17N51115 | Proposition de loi expérimentant l’encadrement des loyers et améliorant l’habita… |
| 2272 | 05/06/2025 | proposition de loi visant à accorder le versement des allocations familiales dès le premier enfant (première l… | DLR5L17N51979 | Accorder le versement des allocations familiales dès le premier enfant |
| 2278 | 10/06/2025 | proposition de loi sur la profession d’infirmier (texte de la commission mixte paritaire). | DLR5L17N51002 | Profession d'infirmier |
| 2458 | 17/06/2025 | projet de loi de simplification de la vie économique (première lecture). | DLR5L16N49868 | Projet de loi de simplification de la vie économique |
| 2460 | 17/06/2025 | projet de loi autorisant la ratification de la résolution LP.3(4) portant amendement de l’article 6 du Protoco… | DLR5L17N51362 | Projet de loi autorisant la ratification de la résolution LP.3(4) portant amende… |
| 2685 | 25/06/2025 | proposition de loi visant à renforcer la sécurité des professionnels de santé (texte de la commission mixte pa… | DLR5L16N49299 | Renforcer la sécurité des professionnels de santé |
| 2874 | 01/07/2025 | projet de loi de programmation pour la refondation de Mayotte (première lecture). | DLR5L17N51985 | Projet de loi de programmation pour la refondation de Mayotte |
| 2875 | 01/07/2025 | projet de loi organique relatif au Département-Région de Mayotte (première lecture). | DLR5L17N51984 | Département-Région de Mayotte |
| 2880 | 02/07/2025 | proposition de loi relative à la lutte contre l'antisémitisme dans l'enseignement supérieur (texte de la commi… | DLR5L17N50724 | Proposition de loi relative à la lutte contre l'antisémitisme dans l'enseignemen… |
| 2935 | 03/07/2025 | projet de loi portant transposition des accords nationaux interprofessionnels en faveur de l'emploi des salari… | DLR5L17N52040 | Projet de loi portant transposition des accords nationaux interprofessionnels en… |
| 2954 | 07/07/2025 | proposition de loi visant à réformer le mode d’élection des membres du conseil de Paris et des conseils munici… | DLR5L17N50692 | Réformer le mode d'élection des membres du Conseil de Paris et des conseils muni… |
| 2957 | 08/07/2025 | proposition de loi visant à lever les contraintes à l'exercice du métier d'agriculteur (texte de la commission… | DLR5L17N50819 | Proposition de loi visant à lever les contraintes à l’exercice du métier d’agric… |
| 2958 | 08/07/2025 | proposition de loi visant à faciliter le maintien en rétention des personnes condamnées pour des faits d’une p… | DLR5L17N51429 | Proposition de loi visant à faciliter le maintien en rétention des personnes con… |
| 2975 | 09/07/2025 | projet de loi de programmation pour la refondation de Mayotte (texte de la commission mixte paritaire). | DLR5L17N51985 | Projet de loi de programmation pour la refondation de Mayotte |
| 2976 | 09/07/2025 | projet de loi organique relatif au Département-Région de Mayotte (texte de la commission mixte paritaire). | DLR5L17N51984 | Département-Région de Mayotte |
| 3053 | 10/07/2025 | proposition de loi visant à encourager, à faciliter et à sécuriser l'exercice du mandat d'élu local (première … | DLR5L16N49280 | Proposition de loi portant création d'un statut de l'élu local |
| 3055 | 15/10/2025 | projet de loi portant transposition des accords nationaux interprofessionnels en faveur de l'emploi des salari… | DLR5L17N52040 | Projet de loi portant transposition des accords nationaux interprofessionnels en… |
| 3056 | 15/10/2025 | proposition de loi de simplification du droit de l'urbanisme et du logement (texte de la commission mixte pari… | DLR5L17N51852 | Simplification du droit de l'urbanisme et du logement |
| 3061 | 23/10/2025 | proposition de loi modifiant la définition pénale du viol et des agressions sexuelles (texte de la commission … | DLR5L17N51349 | Modifier la définition pénale du viol et des agressions sexuelles |
| 3182 | 28/10/2025 | proposition de loi organique visant à reporter le renouvellement général des membres du congrès et des assembl… | DLR5L17N52655 | Proposition de loi organique visant à reporter le renouvellement général des mem… |
| 3273 | 30/10/2025 | proposition de loi visant à rendre systématique l'information du consommateur sur l'origine des denrées alimen… | DLR5L17N52787 | Rendre systématique l’information du consommateur sur l’origine des denrées alim… |
| 3936 | 18/11/2025 | projet de loi de finances de fin de gestion pour 2025 (première lecture). | DLR5L17N53135 | Projet de loi de finances de fin de gestion pour 2025 |
| 4287 | 27/11/2025 | proposition de loi relative à l’établissement de l’égalité d’accès au service public postal en outre-mer (prem… | DLR5L17N52976 | L'établissement de l’égalité d’accès au service public postal en outre-mer |
| 4438 | 27/11/2025 | proposition de loi visant à la nationalisation d'ArcelorMittal France afin de préserver la souveraineté indust… | DLR5L17N52977 | Nationalisation d'ArcelorMittal France |
| 4691 | 08/12/2025 | proposition de loi portant création d'un statut de l'élu local (deuxième lecture). | DLR5L16N49280 | Proposition de loi portant création d'un statut de l'élu local |
| 4696 | 09/12/2025 | projet de loi de financement de la sécurité sociale pour 2026 (nouvelle lecture). | DLR5L17N52922 | Projet de loi de financement de la sécurité sociale pour 2026 |
| 4706 | 10/12/2025 | proposition de loi organique tendant à modifier le II de l’article 43 de la loi organique n° 2004-192 du 27 fé… | DLR5L17N51173 | Proposition de loi organique tendant à modifier le II de l’article 43 de la loi … |
| 4707 | 11/12/2025 | proposition de loi relative à la protection sociale complémentaire des agents publics territoriaux (première l… | DLR5L17N51457 | Proposition de loi relative à la protection sociale complémentaire des agents pu… |
| 4714 | 11/12/2025 | proposition de loi visant à assurer le droit de chaque enfant à être assisté d'un avocat dans le cadre d'une m… | DLR5L17N52781 | Assurer le droit de chaque enfant à disposer d’un avocat dans le cadre d’une mes… |
| 4723 | 11/12/2025 | proposition de loi visant à protéger les mineurs isolés et à lutter contre le sans-abrisme (première lecture). | DLR5L17N53051 | Protéger les mineurs isolés et à lutter contre le sans-abrisme |
| 4745 | 11/12/2025 | proposition de loi pour retrouver la confiance et l'équilibre dans les rapports locatifs (première lecture). | DLR5L17N53069 | Retrouver la confiance et l’équilibre dans les rapports locatifs |
| 4754 | 11/12/2025 | proposition de loi visant à garantir un renouvellement automatique des titres de séjour de longue durée (premi… | DLR5L17N52749 | Garantir un renouvellement automatique des titres de séjour de longue durée |
| 4755 | 11/12/2025 | proposition de loi visant à prendre des mesures d'urgence contre la vie chère en outre-mer dans le secteur des… | DLR5L17N53058 | Prendre des mesures d’urgence contre la vie chère en outre-mer dans le secteur d… |
| 4758 | 16/12/2025 | projet de loi de financement de la sécurité sociale pour 2026 (lecture définitive). | DLR5L17N52922 | Projet de loi de financement de la sécurité sociale pour 2026 |
| 4836 | 18/12/2025 | proposition de loi portant réparation des personnes condamnées pour homosexualité entre 1945 et 1982 (deuxième… | DLR5L16N46127 | Proposition de loi portant réparation des personnes condamnées pour homosexualit… |
| 4962 | 12/01/2026 | proposition de loi visant à améliorer l'accès au logement des travailleurs des services publics (première lect… | DLR5L17N51968 | Améliorer l'accès au logement des travailleurs des services publics |
| 4963 | 13/01/2026 | projet de loi relative à l'organisation des jeux Olympiques et Paralympiques de 2030 (première lecture). | DLR5L17N52100 | Projet de loi relatif à l’organisation des jeux Olympiques et Paralympiques de 2… |
| 5192 | 26/01/2026 | proposition de loi visant à protéger les mineurs des risques auxquels les expose l'utilisation des réseaux soc… | DLR5L17N53187 | Protéger les mineurs des risques auxquels les expose l’utilisation des réseaux s… |
| 5222 | 27/01/2026 | proposition de loi visant à exercer l’accès à l’emploi, à pérenniser et à étendre progressivement l’expériment… | DLR5L17N51962 | Exercer l’accès à l’emploi, pérenniser et étendre progressivement l’expérimentat… |
| 5226 | 28/01/2026 | proposition de résolution tendant à la création d'une commission d'enquête sur le traitement judiciaire des vi… | DLR5L17N53005 | Le traitement judiciaire des violences sexuelles incestueuses parentales commise… |
| 5240 | 28/01/2026 | proposition de loi visant à moderniser la gestion du patrimoine immobilier de l'État (première lecture). | DLR5L17N52746 | Moderniser la gestion du patrimoine immobilier de l'État |
| 5243 | 28/01/2026 | proposition de loi visant à mettre fin au devoir conjugal (première lecture). | DLR5L17N53279 | Mettre fin au devoir conjugal |
| 5244 | 28/01/2026 | proposition de loi visant à réparer les préjudices causés par la transplantation de mineurs de La Réunion en F… | DLR5L17N51845 | Réparer les préjudices causés par la transplantation de mineurs de La Réunion en… |
| 5254 | 29/01/2026 | proposition de loi visant à garantir la gratuité des parkings des hôpitaux publics pour les patients, les visi… | DLR5L17N52744 | Garantir la gratuité des parkings des hôpitaux publics pour les patients, les vi… |
| 5266 | 29/01/2026 | proposition de loi visant à reconnaître les victimes de l'exposition aux essais nucléaires français et à améli… | DLR5L17N53276 | Reconnaître les victimes de l'exposition aux essais nucléaires français et améli… |
| 5283 | 29/01/2026 | proposition de loi relative à l'intérêt des enfants (première lecture). | DLR5L17N51655 | L’intérêt des enfants |
| 5296 | 03/02/2026 | projet de loi relatif à l'organisation des jeux Olympiques et Paralympiques de 2030 (texte de la commission mi… | DLR5L17N52100 | Projet de loi relatif à l’organisation des jeux Olympiques et Paralympiques de 2… |
| 5354 | 05/02/2026 | proposition de loi visant à relancer les investissements dans le secteur de l’hydroélectricité pour contribuer… | DLR5L17N53530 | Relancer les investissements dans le secteur de l’hydroélectricité pour contribu… |
| 5358 | 12/02/2026 | proposition de loi améliorant la protection des personnes ciblées par les réseaux de criminalité organisée (pr… | DLR5L17N53427 | Améliorer la protection des personnes ciblées par les réseaux de criminalité org… |
| 5415 | 16/02/2026 | proposition de loi facilitant l'exercice en France des médecins diplômés au Royaume-Uni avant le Brexit (premi… | DLR5L17N53192 | Faciliter l’exercice en France des médecins diplômés au Royaume-Uni avant le Bre… |
| 5427 | 16/02/2026 | proposition de loi visant à améliorer la protection des commerçants grâce à l'usage d'outils numériques (premi… | DLR5L17N51720 | Améliorer la protection des commerçants grâce à l’usage d’outils numériques |
| 5432 | 16/02/2026 | proposition de loi visant à l'extension de la possibilité de préemption de baux commerciaux dans les mairies a… | DLR5L17N51713 | Extension de la possibilité de préemption de baux commerciaux dans les mairies a… |
| 5435 | 16/02/2026 | proposition de loi d'expérimentation pour l'instauration d'un enseignement d'éducation à l'alimentation obliga… | DLR5L17N53171 | Expérimentation pour l’instauration d’un enseignement d’éducation à l’alimentati… |
| 5728 | 25/02/2026 | proposition de loi visant à garantir l'égal accès de tous à l'accompagnement et aux soins palliatifs (deuxième… | DLR5L17N51672 | Soins palliatifs et d’accompagnement |
| 5729 | 25/02/2026 | proposition de loi relative au droit à l'aide à mourir (deuxième lecture). | DLR5L17N51670 | Fin de vie |

## Décision attendue

- Valider les 150 lignes (ou en écarter certaines, par numéro de scrutin).
- Après validation, la note « proposé le 01/12/2026, à valider par l'éditeur » devient
  « validé par l'éditeur le JJ/MM/AAAA » dans `collecte/rattachements_scrutins.csv`.
