# Expériences et tests

Utiliser Python 3.12 ou 3.13. Depuis la racine, exécuter les commandes suivantes sur les seules fixtures du dépôt.

```sh
python -B qa/experience_dq04.py
python -B qa/dq06/experience.py
python -B qa_ci/run_strict.py historique
python -B qa_ci/run_strict.py contrat_dq06
```

DQ04 affiche 75 % de couverture union. DQ06 Python attend 28 mesures concordantes. Les suites strictes attendent 20 cas autonomes et 4 cas de contrat. Les identifiants attendus sont consignés dans `qa_ci/suites.json`.

![Deux paiements pour une échéance](visuels/09_dq06_oral.svg)

Consulter les workflows [Python](../.github/workflows/qa-python.yml), [Docker](../.github/workflows/qa-docker.yml), [contrat](../.github/workflows/qa-dq06-contract.yml) et [Spark](../.github/workflows/qa-dq06-pyspark.yml) pour les commandes canoniques et les prérequis. Le run Docker de test coupe le réseau. Le build peut demander le registre. Le pilote Spark requiert Java et les dépendances épinglées. Les verdicts sur le SHA candidat public sont à établir.

Les provisions d'accès, sources, images, références et versions requises pour CHECK/REPLAY/FULL privés relèvent d'un dossier opérateur. Les conditions Home Credit du fournisseur gouvernent toute utilisation des données originales.
