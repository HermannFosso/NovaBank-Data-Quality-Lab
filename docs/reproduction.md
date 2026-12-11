# Expériences, tests et prérequis

Depuis la racine, avec Python 3.12 ou 3.13 :

```sh
python -B qa/experience_dq04.py
python -B qa/dq06/experience.py
python -B qa_ci/run_strict.py historique
python -B qa_ci/run_strict.py contrat_dq06
```

Lancez le contrat DQ06 depuis une **copie inscriptible**. Il crée puis supprime un répertoire temporaire sous `qa/dq06`.

| Commande | Résultat attendu sur les seules fixtures |
| --- | --- |
| DQ04 | 3 demandes sur 4 couvertes par l’union, soit 75 %. Paiements, bureau et carte dans la démo. Le vrai lot utilise paiements, POS et carte. |
| DQ06 | 28 mesures concordantes avec l’oracle synthétique. Deux versements de 40 et 60 couvrent une seule échéance de 100. |
| Historique | 20 cas autonomes. Le terme « historique » désigne ici la suite portable, distincte des recettes AJC sur Home Credit. |
| Contrat DQ06 | 4 cas de contrat. Les identifiants attendus figurent dans [suites.json](../qa_ci/suites.json). |

![Grain DQ06](visuels/09_dq06_oral.svg)

[Python](../.github/workflows/qa-python.yml), [Docker](../.github/workflows/qa-docker.yml), [contrat DQ06](../.github/workflows/qa-dq06-contract.yml) et [PySpark](../.github/workflows/qa-dq06-pyspark.yml) spécifient les commandes canoniques. Docker requiert un moteur compatible avec conteneur Linux. Le build peut accéder au registre. Le conteneur de tests s’exécute sans réseau. Le pilote Spark requiert JDK 17, Python 3.12 et les dépendances [épinglées](../qa/dq06/requirements-spark.txt).

## Résultats CI et périmètres

Le SHA historique de livraison AJC a passé quatre workflows et dix jobs. La matrice Python et Docker et le contrat représentent 116 exécutions de 24 cas distincts. PySpark confronte 28 mesures synthétiques sur 16 lignes. Les verdicts QA des lots métier E/F viennent de recettes distinctes. [Détail et liens de la release AJC](release-v1.0.0-ajc.md)

Les FULL des architectures utilisent des sources et référentiels privés, des versions et des droits opérateur. La reproduction publique porte sur les fixtures du dépôt. Les [règles officielles Home Credit](https://www.kaggle.com/c/home-credit-default-risk/rules) encadrent l’accès et l’usage du corpus.

## Contrôles opérateur DQ02, DQ05 et DQ06

Les trois programmes CLI de `src/python` attendent un fichier JSON privé passé avec `--reference-historique`. DQ02 demande aussi le CSV de complétude validé au moyen de `--csv-reference-dq02`. Conserver ces références hors de l’arbre publié. Elles doivent être établies pour la version du corpus à recetter avant l’exécution. Le chemin de la source opérateur reste configuré localement dans `config/paths.local.json`.

| Programme | Section JSON et valeurs attendues |
| --- | --- |
| `profilage_completude_portable.py` | `dq02` avec `lignes` et `colonnes` strictement positifs. Le CSV de référence compare ensuite les effectifs et les manquants par colonne. |
| `dq05_qualite_paiements.py` | `paiements` avec `lignes` strictement positif et les deux entiers `absents_amt_payment`, `absents_days_entry_payment` entre zéro et le nombre de lignes. |
| `dq06_granularite_echeances.py` | Même section `paiements` pour partager le périmètre source. DQ06 compare le nombre de lignes et conserve ses propres réconciliations. |

Une référence manquante ou invalide empêche le démarrage de la CLI. Une divergence avec les références empêche la publication du nouveau lot. Les commandes de démonstration et les suites autonomes ci-dessus fonctionnent sur les seules fixtures, sans fichier opérateur.
