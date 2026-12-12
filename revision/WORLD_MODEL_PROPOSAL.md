# Jusqu’à quand une mesure peut-elle encore changer l’issue ?

**Proposition du 12 décembre 2026 · Simulation · À discuter.** A1 reste la question validée. Aucun changement de critère principal, gel, collecte ou choix de graine.

## Décision de conception

Le robot dispose d'une estimation rapide et gratuite. Il peut payer pour obtenir immédiatement une mesure plus précise qui sera disponible gratuitement après un délai connu. Peut-il anticiper, avant de la voir et sans recalibrage sur la nouvelle tâche, si attendre lui fera perdre une possibilité de correction ?

Le prix de cet accès anticipé est une pénalité expérimentale. La latence et le coût d'un traitement embarqué restent à mesurer sur matériel. Cette intervention diffère de la version initiale d'A1 où le paquet pouvait être perdu définitivement. Garder cette version comme témoin.

Dans [l'expérience sur les continuations](MENUS.md), le gain moyen du calcul bayésien sur le gain d'information calibré par paire avoisine 0,016 point dans chaque tâche. Une seule paire de poussée sur 21 est viable selon le filtre proposé. Une calibration locale peut absorber presque toute la structure utile. Les prédicteurs ont appris des issues terminales de commandes connues. Il reste à isoler la contribution de la simulation de plusieurs actions successives.

## 1. Construire deux futurs pour un même passé

Enregistrer une seule fois la séquence de contact initiale et le paquet précis. Cloner le simulateur, les actionneurs, la mémoire et les bruits exogènes. Associer plusieurs plans de tâches au même état. À l'instant de l'achat, toutes les politiques voient l'historique rapide, les commandes disponibles, la géométrie, le délai de livraison, le prix et les objectifs annoncés. Aucune ne voit la mesure précise, le vrai support, une étiquette de récupérabilité ou le futur tirage aléatoire.

| Tâche | Correction encore possible | Correction devenue trop tardive |
|---|---|---|
| MicroDuck sous MuJoCo | Après le même premier appui, le trajet laisse plusieurs appuis pour corriger l'orientation avant la cible. | Une porte intermédiaire impose de préparer le virage avant la prochaine mise à jour précise. |
| Objet glissant | Après la même première impulsion, plusieurs contacts permettent de freiner ou de dévier avant la cible. | Une contrainte de passage ou de freinage impose de préparer la correction plus tôt. |

Conserver le même nombre de décisions, le même temps total, le même ensemble initial de commandes et le même mécanisme d'observation. Croiser géométries, délais et contraintes. Inclure des configurations de même largeur, délai et distance où les dynamiques changent la bonne décision. Comparer à une règle fondée sur le seul temps restant avant le passage. Une consigne qui révèle directement la bonne réponse invalide l'interprétation.

Le premier essai utilise des commandes communes et des enchaînements inédits. Ensuite seulement, isoler une amplitude nouvelle, une propriété physique nouvelle puis un changement d'objectif annoncé en cours d'épisode. Si le futur objectif est inconnu, fournir la même distribution à tous. Ne jamais montrer à un modèle son issue réalisée avant l'annonce.

## 2. Mesurer ce qui disparaît quand on attend

Soit V(d) la meilleure espérance de réussite sans prix, lorsque le même paquet enregistré au départ est révélé juste avant la décision d. Toutes les autres observations suivent la même règle. V(∞) correspond à l'absence de révélation. Sous mémoire parfaite et droits d'action identiques, une politique informée plus tôt peut ignorer le paquet jusqu'à la date tardive. Ainsi V(d) ≥ V(d+1). Cette propriété concerne l'optimum. Un contrôleur appris et imparfait peut violer cet ordre. Afficher alors ses valeurs brutes.

**G(D) = V(0) − V(D) = Σ de d = 0 à D−1 [V(d) − V(d+1)].**

Chaque différence localise le coût d'un délai supplémentaire. Payer si G(D) dépasse le prix. Évaluer séparément l'absence totale de paquet, car V(0) − V(∞) répond à une autre question. En simulation, révéler exactement le même paquet horodaté dans les deux branches. Autoriser des actions différentes après réception et restaurer l'état à la date de départ, sans forcer une trajectoire identique ensuite. Pour une politique de continuation commune, évaluer son propre gain réalisé avec les deux calendriers. Ne jamais présenter ce gain comme l'optimum.

### Exemple analytique vérifiable

Deux supports équiprobables, une mesure parfaite et une seule décision qui exige de distinguer les supports. Une mauvaise décision échoue, une bonne réussit. La même mesure est gratuite juste avant la deuxième décision. Dans le premier scénario, seule la deuxième décision engage le résultat. Attendre réussit avec probabilité 1. Dans le second, la première engage déjà le résultat. Attendre réussit avec probabilité 1/2. Acheter réussit toujours dans les deux scénarios. Le gain d'information immédiat vaut un bit dans les deux cas, mais l'anticipation vaut respectivement zéro et un demi-point d'utilité. Tout prix strictement compris entre ces deux valeurs inverse la décision selon le scénario.

Si les deux scénarios sont équiprobables, une règle ignorant le scénario perd au moins min(c, 1/2 − c)/2 face à la décision informée, pour un prix c entre 0 et 1/2. Acheter partout gaspille c dans la moitié des cas, attendre partout perd 1/2 − c dans l'autre moitié, et toute randomisation indépendante est une combinaison des deux. Cette borne ne s'applique pas à un prédicteur direct voyant les mêmes contraintes. Il peut résoudre ce problème sans simuler.

### Contrôle quantitatif avant entraînement

Sur des tâches courtes, énumérer les politiques contingentes ou résoudre un petit problème en croyance, avec les mêmes informations déployables. Une référence connaissant le support est un plafond séparé. Contrôler que les deux trajectoires restent réalisables sous chaque support et que des scénarios inversent la décision pour un même prix. Publier la distribution de G, les échecs et les exclusions. Garder les seuils de discrimination d'A1 pour les cas où ils s'appliquent. Si l'oracle temporel n'apporte presque rien face à la meilleure règle simple, arrêter cette piste avant d'entraîner le réseau.

## 3. Construire le modèle et son adversaire le plus sérieux

1. **État latent.** Encoder l'historique de commandes, positions articulaires, vitesses et contacts. Distinguer une croyance sur les propriétés physiques persistantes de l'état de mouvement qui évolue vite. Apprendre à prédire des représentations futures conditionnées par les commandes, sur des trajectoires indépendantes du futur prix de la mesure. Prévoir plusieurs hypothèses physiques compatibles avec le passé. Vérifier la dispersion et la calibration des prédictions.
2. **Deux calendriers de révélation.** Échantillonner une même hypothèse physique et les mêmes innovations exogènes pour les deux branches. Simuler des politiques qui pourront modifier leurs commandes une fois la mesure reçue. Le planificateur ne doit pas voir l'hypothèse cachée utilisée pour tirer une trajectoire. Les commandes restent communes entre scénarios dont les historiques observables sont identiques. Une optimisation séparée connaissant le vrai support produirait un oracle artificiel.
3. **Prédiction des conséquences.** Comparer les retours attendus sous les calendriers immédiat et différé. Réutiliser les transitions apprises lorsque la géométrie, la cible ou la contrainte change. Évaluer d'abord le choix d'achat avec une politique aval commune et fixe. Mesurer ensuite séparément le système complet en boucle fermée.
4. **Adversaire direct.** Entraîner un réseau de même capacité qui reçoit les mêmes signaux, les mêmes descriptions de tâche et les mêmes exemples avec et sans information. Lui permettre de prédire directement le gain, avec une représentation des commandes futures et un entraînement auxiliaire identique. Pour mesurer la contribution de la simulation latente, partager l'encodeur et remplacer seulement la simulation à l'inférence par cette tête directe. Réentraîner aussi une version autonome.
5. **Autres références.** Filtre bayésien couplé à une dynamique physique ajustée, régression directe de l'état futur, gain d'information conditionné par la tâche, politique récurrente, adaptation de type RMA, toujours payer, toujours attendre. Autoriser chacune à exploiter les covariables du nouveau scénario. Aucun ajustement sur ses résultats au régime zéro donnée locale. Rapporter séparément une courbe d'adaptation à budget égal. Comparer les performances à latence et appels de modèle plafonnés, et publier les coûts réels.

## 4. Expérience qui pourrait réfuter l'intérêt du modèle

Conserver A1 tant qu'aucun remplacement n'est approuvé. Si la question devient la démonstration du bénéfice de la simulation latente, je propose comme **unique comparaison candidate** le modèle avec simulation contre la tête directe appariée, sans trajectoire de calibration sur les compositions réservées. Les comparaisons aux références physiques et bayésiennes bornent la portée pratique.

Mesurer la différence appariée de réussite moins prix payé. Comparer à capacité de calcul égale, avec des plafonds de latence séparés. Une avance sur la tête directe ne justifie pas le coût de déploiement si une autre méthode plus simple fait aussi bien à moindre coût. Proposer une marge minimale d'un point net comme dans A1, à justifier par le budget de calcul et la valeur d'une réussite avant tout gel. Pour soutenir une utilité pratique, demander que la borne inférieure dépasse la marge sur chaque tâche. Dimensionner alors sous une alternative strictement supérieure à cette marge. Les 128 départs précédemment proposés ne sont pas transférables.

Réserver des familles entières de scénarios et des combinaisons de contraintes, en plus des départs et graines d'entraînement. Évaluer l'incertitude sur ces trois niveaux. Refaire la puissance par simulation de développement en contrôlant le taux de faux positifs et une puissance conjointe d'au moins 80 %. Utiliser au moins cinq entraînements indépendants, viser seize si le coût le permet. Garder les analyses secondaires peu nombreuses et appliquer Holm. Examiner les horizons 1, 2, 4 et 8 décisions, la taille du budget d'échantillonnage et la résolution du planificateur.

| Observation | Conclusion admissible |
|---|---|
| Avantage sur le réseau direct et les alternatives simples, répliqué et robuste au coût | Intérêt pratique dans les familles de simulations étudiées |
| Avantage sur le réseau direct, parité avec la physique bayésienne | Apport de la simulation dans cette architecture, choix industriel encore ouvert |
| Avantage limité aux contextes déjà calibrés ou à un seul domaine | Transfert général non établi |
| Aucun gain utile, même lorsque l'oracle montre une marge | Limite de cette méthode ou du planificateur, à isoler avec un simulateur de référence |
| Aucune marge de l'oracle | Tâche incapable de départager les approches |

## 5. Travaux qui réduisent la nouveauté

Sources originales consultées, résumés lus. Cette recherche ciblée ne garantit aucune priorité.

- Merlijn Krale, Thiago D. Simão et Nils Jansen, 2023. [Act-Then-Measure: Reinforcement Learning for Partially Observable Environments with Active Measuring](https://tdsimao.github.io/assets/pdf/Krale2023act.pdf). La dissociation entre contrôle et mesure et l'évaluation de cette dernière ont un précédent explicite.
- Marina Y. Aoyama, Joao Moura, Juan Del Aguila Ferrandis et Sethu Vijayakumar, 2025. [Poke and Strike: Learning Task-Informed Exploration Policies](https://proceedings.mlr.press/v305/aoyama25a.html). L'exploration physique avant une action difficile à rattraper et la décision d'arrêter sont déjà étudiées.
- Mido Assran et ses coauteurs, 2025. [V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning](https://arxiv.org/abs/2506.09985). La planification robotique par prédiction latente conditionnée par l'action existe déjà.
- Zakariya Laouar, Qi Heng Ho et Zachary Sunberg, 2026. [Leveraging the Value of Information in POMDP Planning](https://arxiv.org/abs/2604.01434). La sélection des observations à traiter en planification a déjà une formulation explicite.

L'apport à vérifier serait la capacité d'un même modèle à prédire **où le délai fait perdre une possibilité de correction**, puis à transférer cette prédiction à des séquences nouvelles, sans recalibrage local, face à une alternative directe qui voit exactement les mêmes informations.
