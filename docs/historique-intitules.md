# Historique des intitulés en langage courant

Registre des décisions sur les intitulés des textes (`collecte/libelles_textes.csv`) :
pour chaque texte, le titre officiel, le libellé proposé, le libellé validé par
l'éditeur et la justification de l'époque, avec sa source. Il sert à répondre à
une réclamation : on y retrouve pourquoi un libellé a été validé, à quelle date
et sur quelle source.

Tenue (registre créé à la demande de l'éditeur le 02/12/2026 ; un test vérifie
que chaque texte du CSV et chaque libellé validé en vigueur y figurent) :
- une section par décision, la plus récente en tête ; une section ajoutée à chaque
  validation, dans la même branche que la modification du CSV ;
- on n'efface ni ne réécrit une section passée : un changement de libellé fait
  l'objet d'une nouvelle section, qui renvoie à l'ancienne ;
- colonnes : « Proposé » (libellé soumis à l'éditeur, ou libellé en vigueur avant
  une revue), « Validé » (« idem » si identique) ; « *titre officiel* » : aucun
  libellé, le titre officiel s'affiche ;
- pour retrouver un texte : chercher son identifiant (`grep -n "N53069"
  docs/historique-intitules.md`) ; l'état en vigueur est celui du CSV.

Les sources détaillées sont dans les propositions (`docs/propositions/`) et le
journal des décisions (`docs/journal/`). Sections antérieures au 02/12/2026
reconstituées le 02/12/2026 à partir de ces documents, des commits et des
messages envoyés à l'éditeur.

## 01/12/2026 — Vérification de DLR5L17N53069 (aucun changement)

Consignes de l'éditeur le 01/12/2026, après relecture du texte n° 3393 ;
journal : `docs/journal/2026-12.md` ; commit `16d94de`.

| Dossier | Titre officiel | Proposé | Validé | Justification (source) |
|---|---|---|---|---|
| DLR5L17N53069 | Retrouver la confiance et l'équilibre dans les rapports locatifs | — | Prolonger l'encadrement des loyers et modifier les règles de contestation du loyer (conservé) | Texte modifié par le Sénat n° 3393, lu en entier : art. 1er, I, A, 1°, a bis) « huit » remplacé par « dix » (durée de l'expérimentation, art. 140 de la loi ELAN) ; art. 1er, I, B, 1°, a) « cette action en diminution se prescrit par un an… ». À VÉRIFIER : objet du second délai porté de trois mois à un an (I, B, 2°, b). Écart : la version de l'Assemblée (T.A. n° 196) rend l'encadrement permanent ; « Prolonger » suit le Sénat, à revoir si le texte définitif retient la pérennisation. |

## 30/11/2026 — Revue des anciens libellés à verbe d'appréciation

Décision de l'éditeur le 30/11/2026 (« je valide A et B »), en application de la
décision du 26/11/2026 (revoir les anciens intitulés en une passe). Journal :
`docs/journal/2026-11.md` ; branche `projet/libelles-revue-2026-11-30`, commit
`beb779d`. Sources consultées le 30/11/2026. Colonne « Proposé » : libellé en
vigueur avant la revue.

| Dossier | Titre officiel | Proposé | Validé | Justification (source) |
|---|---|---|---|---|
| DLR5L17N53069 | Retrouver la confiance et l'équilibre dans les rapports locatifs | Rééquilibrer les relations entre propriétaires et locataires | Prolonger l'encadrement des loyers et modifier les règles de contestation du loyer | L'ancien libellé ne disait pas ce que fait le texte. Version de l'Assemblée : encadrement des loyers pérennisé, complément de loyer plafonné à 20 % (T.A. n° 196) ; version du Sénat : expérimentation prolongée (n° 3393 ; Sénat, L'essentiel ppl25-217). Vérifié le 01/12/2026 (voir plus haut). |
| DLR5L17N50731 | Projet de loi relatif à la résilience des infrastructures critiques et au renforcement de la cybersécurité | Mieux protéger les infrastructures essentielles du pays et renforcer la cybersécurité | Transposer les directives européennes sur la résilience des infrastructures critiques et la cybersécurité (NIS 2) | « Mieux » retiré (appréciation). Projet de loi de transposition de la directive NIS 2 (UE 2022/2555) et de la directive REC (tribune JDN du 13/11/2026). À VÉRIFIER : source officielle non lue (fiche vie-publique inaccessible). |
| DLR5L17N54298 | Protéger durablement les jeunes majeurs de l'aide sociale à l'enfance et de la protection judiciaire de la jeunesse | Protéger durablement, après 18 ans, les jeunes suivis par l'aide sociale à l'enfance ou la justice des mineurs | Accompagner de plein droit jusqu'à 25 ans les jeunes majeurs sortis de l'aide sociale à l'enfance ou de la PJJ | « Durablement » retiré (présentation des auteurs). Texte de la commission n° 3381 : « vingt et un » remplacé par « vingt-cinq », accompagnement « de plein droit », recours amiable puis contentieux, fonds de mobilisation départementale. À VÉRIFIER : rattachement du dossier à la PPL n° 2774. |
| DLR5L17N53699 | Proposition de loi visant au renforcement de l'attractivité de l'épargne salariale et à la mise en oeuvre d'une procédure de déblocage exceptionnelle | Rendre l'épargne salariale plus attractive et permettre un déblocage exceptionnel | Permettre un déblocage exceptionnel de l'épargne salariale et ajouter des cas de déblocage anticipé | « Plus attractive » retiré (appréciation). Déblocage exceptionnel des sommes affectées avant le 01/01/2026, nouveaux cas de déblocage anticipé (art. 2 bis) ; plafond non cité car il change en navette : 5 000 € au Sénat, 10 000 € à l'Assemblée (n° 2625 ; LCP, 16/11/2026). |
| DLR5L17N55099 | Suspendre les prestations sociales pour les fraudeurs multirécidivistes | *titre officiel* | Permettre au juge de suspendre jusqu'à 3 ans les prestations sociales d'une personne condamnée en récidive pour fraude | « Multirécidivistes » inexact : une récidive suffit. Peine complémentaire de privation de prestations, trois ans au plus, art. 131-35-2 du code pénal (n° 3334). « 3 ans » en chiffres pour tenir en 120 caractères (choix de l'éditeur). |
| DLR5L17N54989 | Améliorer le dispositif du temps partiel thérapeutique pour les fonctionnaires | *titre officiel* | Fonctionnaires : supprimer la limite d'un an du temps partiel thérapeutique et le délai avant d'en bénéficier à nouveau | « Améliorer » retiré (appréciation). Art. 1er : « un an au maximum » remplacé par « tant que l'état de santé du fonctionnaire le justifie » (L. 823-5 CGFP) ; art. 2 : « délai minimal d'un an » remplacé par « sans délai de carence » (L. 823-6) (n° 3244). À VÉRIFIER : portée exacte du délai de l'art. L. 823-6. |
| DLR5L17N54445 | Moderniser et rééquilibrer le fonctionnement du titre-restaurant | *titre officiel* | Titre-restaurant : fin du papier en 2028, usage pour tout produit alimentaire, remises aux employeurs interdites | « Moderniser et rééquilibrer » ne dit pas ce que fait le texte. Titre dématérialisé au 01/01/2028, utilisable pour « tout produit alimentaire », interdiction de « remise, rabais ou ristourne » à la cession (n° 2892). |
| DLR5L17N55074 | Maintenir les pharmacies existantes dans les communes rurales | *titre officiel* | Permettre de rouvrir une pharmacie dans une commune qui a perdu la dernière, et l'y maintenir dix ans | « Maintenir » est l'objectif annoncé. Article unique : ouverture d'une officine autorisée dans une commune ayant perdu sa dernière pharmacie, transfert interdit pendant dix ans (art. L. 5125-4-1 CSP, n° 3309). |
| DLR5L17N51330 | Renforcer l'effectivité des droits voisins de la presse | *titre officiel* | Droits voisins de la presse : données dues par les plateformes, rémunération fixée par l'Arcom à défaut d'accord | Titre vague. Obligation de fournir les « informations relatives aux utilisations », négociation de bonne foi, fixation de la rémunération par l'Arcom après trois mois, sanction jusqu'à 1 % du chiffre d'affaires mondial (T.A. n° 250). |
| DLR5L17N55014 | Baisser les prix du carburant à la pompe par l'encadrement des marges des raffineurs | *titre officiel* | Encadrer les marges des raffineurs de carburant | La baisse des prix est l'objectif annoncé, pas une mesure. Libellé tiré du seul titre. À VÉRIFIER : dispositif non lu (n° 3269 : page de garde seule). |

## 30/11/2026 — Textes du point du lundi du 30/11/2026

Décision de l'éditeur le 30/11/2026 (« ok pour tes propositions »), sur le
tableau envoyé le même jour. Proposition : `docs/propositions/2026-11-30-libelles.md`
(sources détaillées) ; journal : `docs/journal/2026-11.md` ; commit `03b4934`.
Trois libellés ont été changés à la fusion par la session principale, après
vérification dans les textes de l'Assemblée (justification « Fusion : … »).
Sources consultées le 30/11/2026.

| Dossier | Titre officiel | Proposé | Validé | Justification (source) |
|---|---|---|---|---|
| DLR5L16N46821 | Proposition de loi portant réforme de la loi du 9 février 1895 sur les fraudes en matière artistique | Faux en art : remplacer la loi de 1895 par de nouveaux délits inscrits au code du patrimoine | idem | PPL du Sénat (T.A. Sénat n° 75 du 16/03/2023) : art. 1er, délits créés au code du patrimoine ; art. 2, abrogation de la loi de 1895. |
| DLR5L16N47217 | Mieux indemniser les dégâts sur les biens immobiliers causés par le retrait-gonflement de l’argile | Faciliter la reconnaissance en catastrophe naturelle des dégâts dus au retrait-gonflement de l'argile | Changer les critères de catastrophe naturelle et l'indemnisation des dégâts dus au retrait-gonflement de l'argile | « Mieux » retiré (appréciation). Critères de sécheresse et présomption de causalité (Banque des Territoires, 07/04/2023 ; Sénat, note ppl22-513). Fusion : libellé changé d'après le texte de la commission n° 3528. |
| DLR5L17N50645 | Interdire la vente de chiens et de chats dans les foires et salons | Interdire la vente de chiens et de chats dans toutes les foires et salons, y compris ceux consacrés aux animaux | idem | La loi l'interdit déjà dans les salons « non spécifiquement consacrés aux animaux » ; le texte supprime ces mots (art. L. 214-7 du code rural). Fusion : dossier de la PPL n° 388, confirmé par le texte de la commission n° 3523. |
| DLR5L17N51549 | Création d’un ordre national des audioprothésistes | *titre officiel* | *titre officiel* | Titre clair ; le texte crée l'ordre et rend l'inscription obligatoire (PPL n° 983). |
| DLR5L17N53067 | Reconnaître une politique nationale d’adaptation au changement climatique et à adapter les mécanismes d’assurance | Inscrire dans la loi un plan d'adaptation au changement climatique et modifier l'assurance catastrophes naturelles | idem | Titre bancal. Plan national d'adaptation révisé tous les cinq ans (art. 1er), régime des catastrophes naturelles modifié (art. 2 et 3) (texte modifié par le Sénat n° 3352). |
| DLR5L17N53276 | Reconnaître les victimes de l'exposition aux essais nucléaires français et améliorer leur indemnisation | Reconnaître les victimes des essais nucléaires français et modifier les règles de leur indemnisation | idem | « Améliorer » remplacé (appréciation). Réparation intégrale, délais, zones, remboursement des soins par l'État (dossier de l'Assemblée ; n° 2852). |
| DLR5L17N53375 | Consacrer l’exclusivité de la révision constitutionnelle par la procédure prévue à l’article 89 de la Constitution | Réserver la révision de la Constitution à la procédure de l'article 89, en excluant le référendum de l'article 11 | idem | Proposition de loi constitutionnelle n° 2262 : art. 11 limité aux lois « organique ou ordinaire » ; art. 89 : révision « qu'en application du présent article ». |
| DLR5L17N54448 | La réparation des préjudices résultant de la traite et de l'esclavage | Créer des comités pour évaluer la réparation de la traite et de l'esclavage, et l'indemnité payée par Haïti en 1825 | idem | Le texte n'accorde pas de réparation : il crée deux comités d'évaluation (art. 1er et 2, n° 2895). |
| DLR5L17N54724 | Favoriser le travail en continu et en journée via la commande publique afin d'améliorer les conditions relatives au domaine social et à l'emploi | Marchés publics : prévoir par principe le travail de jour et en continu dans les services comme la propreté | idem | « Favoriser » remplacé. L'acheteur « prévoit » l'exécution en continu et en journée des services à forte intensité de main-d'œuvre, dérogation motivée (n° 3094). |
| DLR5L17N54858 | Renforcer le droit de retrait en période de canicule et instaurer un congé climatique | Ouvrir un droit de retrait en cas de canicule et créer un congé climatique de cinq jours par an | Étendre le droit de retrait aux canicules et créer un congé climatique de cinq jours par an | Droit de retrait en « épisode de chaleur intense » ; congé de cinq jours ouvrés indemnisé (n° 3128). Fusion : le droit de retrait existe déjà, le texte lève la condition de danger grave et imminent, d'où « Étendre ». |
| DLR5L17N54904 | Assurer une meilleure équité en matière de pension alimentaire pour les familles monoparentales en cas de non-respect du droit de visite et d'hébergement | Majorer la pension alimentaire quand l'autre parent n'exerce pas son droit de visite et d'hébergement | idem | « Meilleure équité » retiré. Pension « majorée » à partir du troisième manquement sur douze mois (art. 373-2-2 du code civil, n° 3174). |
| DLR5L17N55071 | Renforcer les interdictions de détenir un animal par la création d’un fichier national | Vérifier avant la vente d'un animal que l'acheteur n'est pas interdit d'en détenir ; rendre cette peine obligatoire | Vérifier avant la vente d'un animal que l'acheteur n'est pas interdit d'en détenir, et rendre cette peine obligatoire | Le texte consulte le casier judiciaire (pas de « fichier » au sens strict) ; peine d'interdiction obligatoire sauf décision motivée (n° 3306). Point-virgule remplacé par « , et » (séparateur du CSV), sens inchangé. |
| DLR5L17N55079 | Autoriser le diagnostic préimplantatoire des aneuploïdies au bénéfice des couples, et des femmes engagées dans une démarche d’assistance médicale à la procréation | Autoriser, en PMA, le dépistage des anomalies chromosomiques des embryons avant leur implantation | idem | Jargon traduit. Quatre indications, dont l'âge maternel au-delà de 35 ans ; choix du sexe interdit (n° 3314). |
| DLR5L17N55084 | Moderniser les communications d’urgence | Permettre d'envoyer photos, vidéos et localisation aux numéros d'urgence depuis son téléphone | idem | Titre vague. Envoi volontaire et gratuit aux 15, 17, 18, 112 et 114 (n° 3319). |
| DLR5L17N55118 | Faire reconnaître l’origine professionnelle du cancer du sein | Inviter le Gouvernement à reconnaître le cancer du sein comme maladie professionnelle | idem | Proposition de résolution selon LCP (17/11/2026) : inscription par décret aux tableaux des maladies professionnelles, sans portée obligatoire. À VÉRIFIER à l'époque : type confirmé par LCP seulement. |
| DLR5L17N55127 | Instaurer un plan décennal de rénovation du bâti scolaire | Programmer 5,2 milliards d'euros par an, de 2027 à 2036, pour rénover écoles, collèges et lycées | idem | Art. 1er : « La Nation s'engage à allouer » 5 200 M€ par an (n° 3358). |
| DLR5L17N55141 | Protéger nos forêts en encadrant les coupes rases | Encadrer les coupes rases en forêt : interdites dans certaines zones, soumises ailleurs à autorisation du préfet | idem | « Protéger nos forêts » : présentation des auteurs. Interdictions, autorisation préfectorale, amende de 750 à 60 000 € par hectare (n° 3372). |
| DLR5L17N55142 | Garantir l’accès à un panier diversifié de denrées alimentaires favorables à la santé et vendues à prix coûtant | Obliger les grandes surfaces à vendre à prix coûtant un panier de denrées alimentaires favorables à la santé | idem | « Garantir » remplacé par l'obligation réelle (LCP ; texte jumeau du Sénat n° 940). À VÉRIFIER : pas de texte de commission publié (rapport n° 3536). |
| DLR5L17N55143 | Faire contribuer davantage les héritiers les plus fortunés | Relever les droits de succession sur les plus gros héritages, avec un abattement unique de 200 000 € à vie | idem | Titre vague. Abattement unique à vie, assurance-vie réintégrée, taux de 50 %, 60 % puis 70 % au-delà de 13 M€ (n° 3374). |
| DLR5L17N55144 | Créer un grand parc social d'un million d'automobiles électriques à loyer modéré | Créer d'ici 2035 un parc public d'un million de voitures électriques louées environ 150 € par mois | Créer d'ici 2035 un parc public d'un million de voitures électriques louées 150 € par mois en moyenne | Service public adossé à la Caisse des dépôts, cinq premiers déciles, objectif au 31/12/2035 (n° 3375). Fusion : « 150 € par mois en moyenne » (loyer mensuel moyen hors assurance). |

## 26/11/2026 — Cinq intitulés et règle de rédaction

Décision de l'éditeur le 24/11/2026, confirmée le 26/11/2026 : règle « reprendre
le titre officiel ou, quand il est vague, dire ce que fait le texte, sans
jugement ni appréciation ». Proposition : `docs/propositions/2026-11-24-libelles.md`
(sources détaillées) ; journal : `docs/journal/2026-11.md` ; commit `3b680cb`.
Trois libellés retouchés à la validation ; le motif des retouches n'a pas été
consigné.

| Dossier | Titre officiel | Proposé | Validé | Justification (source) |
|---|---|---|---|---|
| DLR5L17N52293 | Suspendre les droits aux prestations et aux aides publiques pour les personnes reconnues coupables d'exactions lors de rassemblements ou de manifestations | Suspendre les aides publiques des personnes condamnées pour certains délits commis en manifestation | Suspendre les prestations et aides publiques des personnes condamnées pour certains délits commis en manifestation | « Exactions » : mot des auteurs, contesté ; le dispositif vise aussi des délits sans violence, d'où « certains délits » (amendements n° 8 et 9 en séance ; compte rendu de la commission des lois). Retouche à la validation : « prestations et » ajouté (motif non consigné). |
| DLR5L17N54288 | Réviser la définition de l'œuvre européenne | Réviser la définition de l'« œuvre européenne » dans la directive sur les médias audiovisuels | Demander la révision de la définition de l'« œuvre européenne » dans la directive sur les médias audiovisuels | Proposition de résolution européenne n° 2768 ; directive 2010/13/UE (rapport n° 2914). Retouche à la validation : « Réviser » devenu « Demander la révision » (motif non consigné). |
| DLR5L17N55033 | Faire de l'égalité entre les territoires une priorité de l'ensemble des politiques publiques | Inviter le Gouvernement à tenir compte de l'égalité entre territoires dans toutes ses politiques | Inviter le Gouvernement à faire de l'égalité entre les territoires une priorité de toutes les politiques publiques | Proposition de résolution (art. 34-1 de la Constitution) n° 3289 : elle « invite » le Gouvernement, sans portée obligatoire. Retouche à la validation : formulation reprise du titre officiel (motif non consigné). |
| DLR5L17N55097 | Lever les contraintes pesant sur le foncier | Supprimer l'objectif « zéro artificialisation nette » (ZAN) | idem | « Lever les contraintes » : présentation des auteurs. L'article unique abroge les dispositions du ZAN (PPL n° 3332). Précédent : « Supprimer les ZFE ». |
| DLR5L17N55100 | Garantir l'exécution effective d'une peine minimale dès la première condamnation pour violences volontaires | Instaurer une peine minimale, effectivement exécutée, dès la première condamnation pour violences volontaires | idem | « Garantir » remplacé par « Instaurer ». Peine minimale d'emprisonnement prononcée et exécutée dès la première condamnation (PPL n° 3335) ; « peines planchers » écarté (disputé). |

## 23/11/2026 — Titres officiels jugés déjà clairs

Statut « titre officiel » posé le 23/11/2026 par la session de développement
(commit `9a3e048`, « 12 titres déjà clairs marqués titre officiel ») : aucun
libellé, le titre officiel s'affiche. Justification consignée : « titre déjà
clair », sans détail par texte. À VÉRIFIER : validation explicite de l'éditeur
non retrouvée dans le journal. Quatre de ces textes ont reçu un libellé le
30/11/2026 (revue, voir plus haut).

| Dossier | Titre officiel | Proposé | Validé | Justification (source) |
|---|---|---|---|---|
| DLR5L17N51330 | Renforcer l'effectivité des droits voisins de la presse | *titre officiel* | *titre officiel* | Titre jugé déjà clair (commit `9a3e048`). Remplacé par un libellé le 30/11/2026. |
| DLR5L17N54608 | La relance et la décentralisation du logement | *titre officiel* | *titre officiel* | Titre jugé déjà clair (commit `9a3e048`). |
| DLR5L17N54898 | Créer un parcours de soins intégralement pris en charge par la sécurité sociale pour toutes les victimes de violences sexuelles | *titre officiel* | *titre officiel* | Titre jugé déjà clair (commit `9a3e048`). |
| DLR5L17N54901 | Créer un corps de fonctionnaires de catégorie B pour les accompagnants d'élèves en situation de handicap | *titre officiel* | *titre officiel* | Titre jugé déjà clair (commit `9a3e048`). |
| DLR5L17N54445 | Moderniser et rééquilibrer le fonctionnement du titre-restaurant | *titre officiel* | *titre officiel* | Titre jugé déjà clair (commit `9a3e048`). Remplacé par un libellé le 30/11/2026. |
| DLR5L17N54998 | Régulariser les travailleurs sans-papiers | *titre officiel* | *titre officiel* | Titre jugé déjà clair (commit `9a3e048`). |
| DLR5L17N53870 | Instaurer la responsabilité pénale des mineurs à 16 ans et renforcer la responsabilité pénale des parents | *titre officiel* | *titre officiel* | Titre jugé déjà clair (commit `9a3e048`). |
| DLR5L17N55014 | Baisser les prix du carburant à la pompe par l'encadrement des marges des raffineurs | *titre officiel* | *titre officiel* | Titre jugé déjà clair (commit `9a3e048`). Remplacé par un libellé le 30/11/2026. |
| DLR5L17N53339 | Limiter à deux ans le versement du revenu de solidarité active pour les personnes aptes à travailler | *titre officiel* | *titre officiel* | Titre jugé déjà clair (commit `9a3e048`). |
| DLR5L17N55074 | Maintenir les pharmacies existantes dans les communes rurales | *titre officiel* | *titre officiel* | Titre jugé déjà clair (commit `9a3e048`). Remplacé par un libellé le 30/11/2026. |
| DLR5L17N55099 | Suspendre les prestations sociales pour les fraudeurs multirécidivistes | *titre officiel* | *titre officiel* | Titre jugé déjà clair (commit `9a3e048`). Remplacé par un libellé le 30/11/2026. |
| DLR5L17N54989 | Améliorer le dispositif du temps partiel thérapeutique pour les fonctionnaires | *titre officiel* | *titre officiel* | Titre jugé déjà clair (commit `9a3e048`). Remplacé par un libellé le 30/11/2026. |

## 23/11/2026 — Vingt premiers libellés

Libellés proposés par la session de développement (commit `7c3dd96`, statut
« proposé ») et validés par l'éditeur le 23/11/2026 sans modification
(commit `89c7551`). Journal : `docs/journal/2026-11.md` (« Intitulés en langage
courant : proposés par Claude, validés par l'éditeur avant affichage »). La règle
de rédaction alors en vigueur : reformuler sans rien ajouter au titre officiel
(remplacée le 24/11/2026). Aucune justification par texte n'a été consignée ;
le titre officiel figure dans le fichier pour la relecture.

| Dossier | Titre officiel | Proposé | Validé | Justification (source) |
|---|---|---|---|---|
| DLR5L17N54629 | Projet de loi de finances pour 2027 | Budget de l'État pour 2027 | idem | Justification non consignée à l'époque. |
| DLR5L17N54951 | Projet de loi de financement de la sécurité sociale pour 2027 | Budget de la Sécurité sociale pour 2027 | idem | Justification non consignée à l'époque. |
| DLR5L17N55223 | Projet de loi de finances de fin de gestion pour 2026 | Ajustements de fin d'année du budget de l'État pour 2026 | idem | Justification non consignée à l'époque. |
| DLR5L17N50731 | Projet de loi relatif à la résilience des infrastructures critiques et au renforcement de la cybersécurité | Mieux protéger les infrastructures essentielles du pays et renforcer la cybersécurité | idem | Justification non consignée à l'époque. Remplacé lors de la revue du 30/11/2026. |
| DLR5L17N54776 | Apporter une réponse intégrale au phénomène des violences sexuelles et sexistes contre les femmes et les enfants | Une réponse d'ensemble aux violences sexuelles et sexistes contre les femmes et les enfants | idem | Justification non consignée à l'époque. |
| DLR5L17N54777 | Adapter l'autorité judiciaire à la lutte contre les violences sexuelles et intrafamiliales | Adapter l'organisation de la justice à la lutte contre les violences sexuelles et intrafamiliales | idem | Justification non consignée à l'époque. |
| DLR5L17N54298 | Protéger durablement les jeunes majeurs de l'aide sociale à l'enfance et de la protection judiciaire de la jeunesse | Protéger durablement, après 18 ans, les jeunes suivis par l'aide sociale à l'enfance ou la justice des mineurs | idem | Justification non consignée à l'époque. Remplacé lors de la revue du 30/11/2026. |
| DLR5L17N53331 | Rétablir le droit commun de la prescription acquisitive dans les collectivités régies par l'article 73 de la Constitution ainsi qu'à Saint-Martin et Saint-Barthélemy | Outre-mer : rétablir les règles ordinaires pour devenir propriétaire d'un bien occupé de longue date | idem | Justification non consignée à l'époque. |
| DLR5L17N54096 | Proposition de loi relative à l'expérimentation d'une gouvernance territoriale unifiée pour le centre de ressources, d'expertise et de performance sportive (CREPS) de Vichy | Expérimenter une gestion territoriale unifiée du centre sportif (CREPS) de Vichy | idem | Justification non consignée à l'époque. |
| DLR5L17N53886 | Proposition de loi visant à assouplir la procédure d'autorisation des établissements et services médico-sociaux à caractère expérimental | Assouplir l'autorisation des établissements médico-sociaux expérimentaux | idem | Justification non consignée à l'époque. |
| DLR5L17N53095 | Projet de loi autorisant l'approbation de la convention d'extradition entre le Gouvernement de la République française et le Gouvernement de la République de Colombie | Approuver la convention d'extradition entre la France et la Colombie | idem | Justification non consignée à l'époque. |
| DLR5L17N54557 | Abroger les zones à faibles émissions-mobilités | Supprimer les zones à faibles émissions (ZFE) | idem | Justification non consignée à l'époque. |
| DLR5L17N53330 | Déblocage exceptionnel de la participation et de l'intéressement en 2026 | Permettre en 2026 de débloquer exceptionnellement la participation et l'intéressement | idem | Justification non consignée à l'époque. |
| DLR5L17N53699 | Proposition de loi visant au renforcement de l'attractivité de l'épargne salariale et à la mise en oeuvre d'une procédure de déblocage exceptionnelle | Rendre l'épargne salariale plus attractive et permettre un déblocage exceptionnel | idem | Justification non consignée à l'époque. Remplacé lors de la revue du 30/11/2026. |
| DLR5L17N51962 | Exercer l'accès à l'emploi, pérenniser et étendre progressivement l'expérimentation Territoires zéro chômeur longue durée comme solution de retour à l'emploi pour les personnes privées durablement d'emploi | Pérenniser et étendre l'expérimentation « Territoires zéro chômeur de longue durée » | idem | Justification non consignée à l'époque. |
| DLR5L17N53069 | Retrouver la confiance et l'équilibre dans les rapports locatifs | Rééquilibrer les relations entre propriétaires et locataires | idem | Justification non consignée à l'époque. Remplacé lors de la revue du 30/11/2026. |
| DLR5L17N51095 | Proposition de loi visant à lutter contre la vie chère en renforçant le droit de la concurrence et de la régulation économique outre-mer | Lutter contre la vie chère outre-mer en renforçant la concurrence et la régulation économique | idem | Justification non consignée à l'époque. |
| DLR5L17N53359 | Proposition de loi relative à l'instauration d'une présomption d'utilisation des contenus culturels par les fournisseurs d'intelligence artificielle | Intelligence artificielle : présumer que ses fournisseurs utilisent les contenus culturels | idem | Justification non consignée à l'époque. |
| DLR5L17N54277 | Un traité juridiquement contraignant prévoyant des interdictions et des réglementations aux systèmes d'armes autonomes et l'élaboration d'une position commune européenne sur ce sujet | Pour un traité qui interdise ou encadre les armes autonomes, et une position européenne commune | idem | Justification non consignée à l'époque. |
| DLR5L17N54254 | La révision de la directive « Services de médias audiovisuels » et la défense de l'exception culturelle européenne | Révision de la directive européenne sur les médias audiovisuels et défense de l'exception culturelle | idem | Justification non consignée à l'époque. |
