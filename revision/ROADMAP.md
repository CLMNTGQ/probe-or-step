# Quand faut-il obtenir la mesure avant le prochain mouvement ?

Plan de travail proposé le 12 décembre 2026 à partir de main, commit 6e76ade. Phase 3, développement en simulation. Ce plan conserve la question de l'accès anticipé. La comparaison confirmatoire reste à approuver. Les jalons sont ordonnés par dépendance. Chaque lot peut conduire à un arrêt.

## Décision de recherche

Sur une famille de trajectoires jamais calibrée, un contrôleur qui simule les corrections futures décide-t-il mieux de payer pour une mesure immédiate qu'un contrôleur qui prédit directement le bénéfice de cet achat à partir des mêmes données ?

Le [dernier essai](https://github.com/CLMNTGQ/probe-or-step/blob/6e76ade5794559afbc19edfb51f9d092b4262503/revision/RECOVERY.md) borne le gain d'une table rétrospective sur la règle de distance à 0,773 point en marche et 0,481 point en poussée. Cette limite vaut sur la banque existante, pour les mêmes informations publiques et les mêmes contrôleurs après le choix. Elle ne s'applique pas à un signal différent pour chaque contact. Le modèle envisagé doit exploiter une variation physique observable qui manque à la table.

## Lot 1 — Vérifier l'information disponible avant achat

**Livrable proposé** — Spécification du signal, des délais et des données autorisées, puis un petit jeu de traces appariées.

- Repartir des archives pour contrôler le code et définir les témoins. Les résumés RMS seuls ne permettent pas de reconstruire les préfixes temporels. Pour la marche, enregistrer de nouvelles traces brutes de développement. Pour la poussée, définir une observation pendant l'impulsion, puis une observation de décélération ou de glissement disponible plus tard.
- Construire le signal gratuit avec un préfixe causal de l'historique de commandes, vitesses et contacts. Utiliser comme mesure précise une estimation issue d'un traitement plus complet d'informations **déjà acquises** au moment du choix. Si une donnée n'existe physiquement que plus tard, l'exclure de l'option immédiate. Décrire le prix comme hypothétique tant que son coût matériel n'a pas été mesuré.
- Apparier le mouvement initial, les bruits et la mesure précise entre livraison immédiate et livraison différée. Après révélation, autoriser les politiques à diverger. Aucun accès aux états cachés, fichiers, identifiants de simulation ou observations futures.
- Décrire les familles physiques avant examen des performances. Pour la marche, croiser la réponse du contact et le délai d'actionnement. Pour la poussée, croiser masse, friction et distance de freinage disponible. Introduire les innovations une à une. Éviter qu'une combinaison soit déductible d'un identifiant.
- Comparer un signal nul, le préfixe réel, un préfixe permuté à contexte identique et le paquet complet. Le signal gratuit n'est utile que s'il améliore la décision sur des départs indépendants. Une classification correcte du support ne garantit pas cet effet.

**Arrêt** — Si le préfixe révèle déjà toute l'information utile, mesurer le bénéfice résiduel. S'il ne dit rien sur la correction future, conserver ce résultat. Ne pas injecter du bruit en cherchant le niveau qui avantage un réseau.

## Lot 2 — Mesurer la marge exploitable avant le JEPA

**Livrable proposé** — Tableau des gains, par tâche et famille de trajectoires, avec scénarios impossibles et échecs compris.

Conserver pour la première étude les trois commandes, les deux délais, le prix de 0,05 et les droits de correction du dernier essai. Fixer un contrôleur de continuation commun. Rejouer chaque départ avec et sans accès immédiat. Pour une même histoire, la cible appariée est la différence de réussite moins le prix. Elle peut être négative.

Distinguer trois niveaux de preuve.

1. Un oracle connaissant l'état physique estime une marge privilégiée. Un choix par trajectoire qui voit les deux issues réalisées est encore plus optimiste. Aucune de ces références n'est déployable.
2. Une règle de distance, un seuil selon le délai et les corrections, un filtre bayésien avec dynamique ajustée et un prédicteur direct reçoivent les mêmes informations déployables. Évaluer les ajustements sur des familles distinctes de celles qui servent à les apprendre.
3. Un petit planificateur de référence avec les équations de simulation estime ce que pourrait apporter un modèle précis. Il ne voit pas le véritable état caché du départ évalué. Il raisonne sur une distribution d'hypothèses et respecte la date de révélation. Son accès aux équations est un privilège à signaler.

Rapporter séparément les résultats sur configurations familières, compositions inédites de facteurs connus et paramètres physiques hors plage. La première cible de transfert est la composition inédite. Ne pas mélanger ces catégories. Comparer les règles sur les mêmes départs, y compris les situations où attendre est préférable.

**Décision proposée** — Le seuil de travail reste un point de réussite nette. Avant un entraînement lourd, demander une marge d'au moins un point du planificateur de référence sur la meilleure règle simple retenue sur une partition indépendante, avec borne descriptive inférieure positive sur chacune des deux tâches. Exiger aussi un avantage observable sur la tête directe. Si l'estimation reste trop imprécise, revoir le dimensionnement avant toute décision. Si les références simples saturent à nouveau, documenter où elles suffisent.

## Lot 3 — Isoler la contribution de la simulation latente

**Livrable proposé** — Prototype à encodeur partagé et rapport d'ablation.

| Variante | Ce qu'elle permet d'isoler |
|---|---|
| Encodeur et tête directe du gain | Décision accessible sans simuler les commandes futures |
| Même encodeur et dynamique latente à une étape | Apport de la prédiction locale |
| Même encodeur et simulation de plusieurs commandes | Apport de l'anticipation des corrections |
| Filtre physique bayésien et prédiction directe des états | Possibilité de faire aussi bien avec un modèle plus simple |

Employer les mêmes exemples, étiquettes, objectifs annoncés et budgets de calcul. La tête directe reçoit aussi la séquence des contraintes futures. Entraîner un prédicteur autonome pour vérifier que l'encodeur partagé ne pénalise pas artificiellement cette référence. Conserver les références récurrentes, RMA, gain d'information, toujours payer et toujours attendre pour le bilan.

Simuler deux calendriers avec les mêmes hypothèses physiques. Empêcher toute commande de dépendre d'une information encore cachée. Tester d'abord les horizons un, deux et trois sur le même problème. Allonger ensuite à quatre et huit sur un banc distinct si le premier résultat le justifie. Mesurer coût et latence, et vérifier que permuter les futurs entre contextes comparables supprime bien un éventuel avantage attribué à leur anticipation.

**Arrêt** — Une meilleure prédiction de pose seule ne suffit pas. Si la tête directe fait aussi bien à moindre coût, la recommander. Si le réseau gagne uniquement sur les cas calibrés, limiter la conclusion à ces cas.

## Lot 4 — Préparer une validation indépendante

**Livrable proposé** — Proposition de protocole révisé, note de puissance et rapport de faisabilité. Arrêt pour validation humaine.

- Comparaison principale candidate, soumise à accord explicite avant tout remplacement de la comparaison A1 existante — simulation latente contre tête directe appariée, sur des compositions jamais calibrées.
- Métrique — différence de réussite nette, avec le même prix de mesure et un plafond de latence commun. Les deux tâches doivent réussir séparément. Pour conclure à un effet positif, la borne inférieure doit dépasser zéro. Pour établir une utilité pratique, cette même borne doit dépasser la marge retenue. Dans ce dernier cas, dimensionner sous une hypothèse de gain strictement supérieure à la marge.
- Recalculer la puissance conjointe visée d'au moins 80 % avec la règle finale, en variant les familles physiques, les états initiaux et les entraînements. L'ancien effectif ne se transpose pas. Prévoir au minimum cinq entraînements indépendants et viser seize si le coût le permet. Corriger les comparaisons secondaires et publier les résultats nuls.
- Réconcilier l'inventaire des graines déjà utilisées et les exécutions externes avant toute réservation de test. Séparer familles de conception, calibration, validation de développement et test. Ne pas ouvrir les résultats de test pendant la conception.
- Avant le gel, fournir une estimation de coût à partir d'un court chronométrage. Accord séparé avant tout calcul payant ou de plus de 24 heures.

## Ordre de livraison

La prochaine action proposée est le lot 1. Commencer par la poussée pour vérifier les dates d'accès et le calcul des décisions, puis enregistrer les trajectoires MicroDuck avec les mêmes contrôles. Le premier point de décision scientifique arrive à la fin du lot 2. Le gel, le test unique, la réécriture, la reproduction indépendante et la relecture restent ultérieurs. Les précédents résultats défavorables restent archivés.
