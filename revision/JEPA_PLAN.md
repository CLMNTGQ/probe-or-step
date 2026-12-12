# JEPA et mémoire des contacts · Plan de recherche

Proposition de développement en simulation, 12 décembre 2026. Base [ae2f6d6](https://github.com/CLMNTGQ/probe-or-step/tree/ae2f6d6cc198b17492f77cf5393d7bb77ad19d06). Aucune nouvelle expérience ou modification du protocole confirmatoire.

## La question qui départage les approches

À observation présente, prix et échéance comparables, l'ordre des contacts passés permet-il de prévoir si l'attente supprimera une possibilité de correction dans une situation nouvelle ? Si oui, la simulation latente exploite-t-elle cette mémoire mieux qu'une politique récurrente directe ou qu'un filtre physique dynamique ?

La distinction importante est entre trois capacités. Un historique peut aider à identifier un paramètre constant. Un matériau peut aussi conserver un état interne qui dépend de la charge passée. Enfin un planificateur peut tirer parti de cet état pour choisir quand mesurer. Un gain dans le premier cas ne démontre ni le deuxième ni le troisième.

## Point de départ vérifié dans le dépôt

- [ContactPredictor](https://github.com/CLMNTGQ/probe-or-step/blob/ae2f6d6cc198b17492f77cf5393d7bb77ad19d06/experiments/contact_jepa/network.py) encode un paquet et prédit dix continuations en parallèle, avec trois cibles de pose résiduelle à 1,10, 1,60 et 2,20 s. La prédiction auxiliaire entre fenêtres intervient à l'entraînement. Le prédicteur seul ne propage pas une croyance récurrente au fil d'une séquence de commandes.
- [La collecte continue](https://github.com/CLMNTGQ/probe-or-step/blob/ae2f6d6cc198b17492f77cf5393d7bb77ad19d06/experiments/contact_jepa/collect_stream.py) contient déjà des séquences et des changements de régime. Elle exécute une seule continuation par observation. Elle permet un diagnostic de mémoire sur les données de développement. Elle ne contient pas les deux résultats contrefactuels nécessaires à la question d'achat.
- [Le dernier écran](https://github.com/CLMNTGQ/probe-or-step/blob/ae2f6d6cc198b17492f77cf5393d7bb77ad19d06/revision/PREFIX.md) mesure un avantage de 0,18 point contre la distance en marche et une égalité avec le filtre en poussée. La représentation utilisée pour la décision y résume les 100 premières millisecondes par un bit. Un signal ordonné et une séquence de contacts sont deux changements à tester séparément.

## Lot 0 · Audit économique avant toute collecte

1. Vérifier la disponibilité des flux d'entraînement et les exclusions dans SEEDS.md. Conserver les anciens résultats de validation comme données déjà vues. Ne pas consommer les réservations du protocole de transfert. Inscrire les nouveaux choix de développement avant calcul.
2. Sur les seules données de développement, comparer quatre entrées sous un même prédicteur léger. Employer le dernier état, le résumé RMS continu, les échantillons ordonnés du contact actuel, puis plusieurs contacts et commandes. Utiliser uniquement les signaux réellement disponibles avant le choix. Le reste de la fenêtre payante est interdit. Ne pas concaténer des départs indépendants pour simuler un historique.
3. Déterminer ce qui est identifiable dans chaque archive. Sur les flux à une seule action, prédire la réponse observée à la commande absolument identique entre méthodes. Comparer les erreurs de pose et de réponse au contact sur trajectoires disjointes. Un modèle simple de l'état courant et des retards sert de contrôle. Le bénéfice de l'achat demeure non identifié à ce stade.
4. Si les données manquent, collecter seulement les champs manquants sur développement après inscription du protocole. Journaliser les dates de commande et de disponibilité de chaque capteur. Estimer le coût par trajectoire avant tout lancement long.

**Livrable** — matrice des champs, temps d'accès et comparaisons possibles. Un résultat nul sur le simulateur sans mémoire constitue un témoin valable.

## Lot 1 · Construire un test causal de mémoire

Commencer avec la poussée. Ajouter d'abord un seul mécanisme à état interne, par exemple un déplacement élastique résiduel au contact qui se relâche avec le temps. Sur MicroDuck, tester ensuite un support déformable avec récupération entre deux appuis sur la même zone. Le modèle physique et ses paramètres doivent être justifiés à partir de sources primaires ou explicitement qualifiés de constructions synthétiques. Ne pas confondre une variation commandée du solveur avec une propriété mesurée du matériau.

| Paire de trajectoires | Ce qu'elle vérifie |
|---|---|
| Même état visible, passés de charge différents, réponse future différente | L'historique contient potentiellement une information manquante |
| Même passé, état interne restauré à l'équilibre dans une copie | L'effet provient-il du mécanisme ajouté ? |
| Passés différents, temps de repos suffisant pour retrouver l'équilibre | Contrôle d'extinction de l'effet |
| Même état interne, même capteur, échéances de correction différentes | L'information change-t-elle de valeur selon les actions encore possibles ? |

Apparier position, vitesse, état des actionneurs, commandes en attente et temps disponible. Mesurer les écarts résiduels. Restaurer les variables du simulateur de manière physiquement cohérente. Garder les interventions artificielles de remise à zéro dans les diagnostics. Évaluer la performance principale sur des trajectoires réalisables sans téléportation. Les actions et charges passées doivent être accessibles à toutes les références.

Restaurer chaque départ avec ses bruits appariés. Rejouer acheter maintenant, attendre la même donnée horodatée et ne jamais la recevoir. Fixer la politique de continuation commune. Garder le prix de 0,05, trois commandes, les échéances et les droits de correction du dernier banc pour la première comparaison. Vérifier que la nouvelle mesure peut encore apporter de l'information après l'historique gratuit.

**Décision** — vérifier la discrimination prévue par le protocole, la présence de décisions inversées au même prix et la marge contre les meilleures références simples. Conserver le seuil de développement d'un point net avec borne descriptive inférieure positive sur les deux tâches et un avantage sur la prédiction directe. Sinon, comprendre et publier la limite avant un entraînement lourd.

## Lot 2 · Architecture candidate si la marge existe

1. Ajouter une mémoire récurrente des commandes et contacts à l'encodeur commun. Une branche suit le mouvement rapide, une autre conserve la réponse du contact. Comparer à un GRU unique de capacité équivalente. Aucun état interne du simulateur en entrée de déploiement.
2. À partir du même état, tirer deux suites de commandes réalisables qui divergent à une seule étape. Entraîner la prédiction des représentations futures et, en ablation, de leur différence entre branches. Employer les mêmes cibles et normalisations pour les deux branches. Éviter les normalisations propres à un identifiant d'action inédit. Contrôler la variance latente, le rang effectif et la sensibilité à une permutation des commandes.
3. Tester un prédicteur déterministe avant une distribution de futurs. N'ajouter plusieurs hypothèses persistantes que si des réponses incompatibles subsistent conditionnellement à l'historique disponible. Contrôler la calibration avec un score probabiliste et la réussite nette. Garder les hypothèses cohérentes d'un pas à l'autre.
4. Simuler les calendriers immédiat et différé avec bruits appariés. Les actions antérieures à la révélation doivent être communes entre hypothèses indiscernables. L'encodeur cible ne voit les fenêtres futures qu'à l'entraînement.
5. Pour isoler l'apport de la simulation, comparer une tête directe et des simulations à 1, 2 et 3 commandes à encodeur partagé. Former aussi un GRU direct indépendant. Le filtre dynamique reçoit la même histoire et ajuste ses paramètres uniquement sur développement. Conserver les autres références de la feuille de route et des plafonds communs de données, étiquettes, latence et calcul.

## Lot 3 · Preuve et portée

- Réserver des familles de charge, repos et séquences de commandes. Scinder avant de produire les fenêtres. Les deux membres d'une paire et toutes les branches d'un même départ restent dans la même partition.
- Rapporter la valeur d'achat nette sous le même contrôleur aval. Distinguer gain de mémoire, gain de simulation et avantage contre la physique. Une meilleure reconstruction ne valide aucun de ces trois gains à elle seule.
- Si l'effet reste identique après effacement contrôlé de la mémoire physique, rechercher un raccourci. Si le GRU fait aussi bien, préférer le GRU sous contrainte de calcul. Si le filtre dynamique gagne, documenter son coût de calibration et son domaine de validité.
- Avant tout test, proposer une seule comparaison principale à valider par l'humain, recalculer la puissance conjointe et couvrir les familles, départs et graines. Le résultat de cette exploration n'autorise aucun gel automatique.

## Lecture ciblée et limites de nouveauté

Résumés originaux consultés. Pour PAST-WM et Tactile-JEPA, vérification à partir des résumés arXiv indexés. Ces prépublications ne garantissent pas la priorité de l'idée.

- Danny Tran et Kristen Grauman (2026), [Learning Persistent-State World Models from Video](https://arxiv.org/abs/2612.06840). Une mémoire persistante conditionnée par les actions a déjà été étudiée. La question proposée concerne la perte d'une correction pendant le délai.
- Santosh Kumar Radha et Oktay Goktas (2026), [UWM-JEPA: Predictive World Models That Imagine in Belief Space](https://arxiv.org/abs/2605.25313). Étudier la conservation de plusieurs futurs et les cibles contrefactuelles. Leur tâche de vitesse cachée ne démontre pas le bénéfice sur notre robot.
- Elizaveta Kovtun, Matvey Konovalov, Andrey Sakhovskiy et Semen Budennyy (2026), [Tactile-JEPA: Topology-Aware Self-Supervised Representation Learning for Distributed Tactile Sensors](https://arxiv.org/abs/2609.24385). Tester un masquage par groupes articulaires seulement si les signaux distincts sont enregistrés. La peau tactile et la proprioception sont des modalités différentes.
- Lucas Maes, Quentin Le Lidec, Damien Scieur, Yann LeCun et Randall Balestriero (2026), [LeWorldModel: Stable End-to-End Joint-Embedding Predictive Architecture from Pixels](https://arxiv.org/abs/2603.19312). Alternative de stabilisation à comparer séparément sur les mêmes données.
- Randall Balestriero et Yann LeCun (2025), [LeJEPA: Provable and Scalable Self-Supervised Learning Without the Heuristics](https://arxiv.org/abs/2511.08544). SIGReg fournit un contrôle de régularisation. Cette technique seule ne démontre ni mémoire physique ni valeur décisionnelle.
