# Réalisations et preuves

| Réalisation | Question métier et résultat du laboratoire | Preuve accessible |
| --- | --- | --- |
| Couverture DQ04 | Quels historiques aident à documenter une demande ? L’union de sources augmente la couverture. Les cas encore non couverts demandent une qualification. | [Démo synthétique DQ04](../qa/experience_dq04.py). La fixture utilise paiement, bureau et carte. L’analyse réelle combine paiement, POS et carte sur les demandes antérieures approuvées de TRAIN. |
| Échéances DQ06 | Quel grain évite de compter deux fois un montant prévu lorsque les paiements sont fractionnés ? Une échéance stable et éligible définit le grain du calcul. | [Moteur Python](../src/python/dq06_granularite_echeances.py), [fixture](../qa/dq06/fixture.csv), [oracle](../qa/dq06/oracle.json), [contrat Spark](../qa/dq06/spark_compute.py). |
| MySQL et MongoDB | Un référentiel relationnel et une projection documentaire ont été structurés et rapprochés sur un pilote borné. | [Modèle relationnel MySQL](visuels/04_mld_oral.svg) · [Projection documentaire MongoDB](visuels/05_mongo_oral.svg). Les données et preuves du pilote restent privées. |
| Databricks et Delta | Le typage et les couches ont été consolidés. Les rapprochements sur agrégats appariés sont distincts des vérifications F contre références historiques. | [Architecture](architecture.md) et [pilote PySpark sur fixture](../qa/dq06/spark_local.py). Les exports F09 et les preuves de recette sont retenus dans le périmètre privé. |
| Machine Learning | Évaluation supervisée sur test interne et détection d’atypies sur validation. A1 strict E échoue. La provenance de l’écart historique d’Isolation Forest reste ouverte. | [Schéma ML](visuels/10_ml_oral.svg) et [limites](limites.md). Les scores individuels, partitions et résultats détaillés restent privés. |
| Assurance qualité | Les contrôles des programmes, les comparaisons Spark à un oracle et les verdicts métier des lots DQ sont trois preuves de portée différente. | [Reproduction](reproduction.md) et [recette historique par SHA](release-v1.0.0-ajc.md). |
| Gouvernance | Passer d’un signal à une qualification métier reproductible, avec rôle, décision et recontrôle. | [Cas fictif documenté](gouvernance.md). |

## Power BI FIX

Le candidat privé M21_FINAL_POLISH_FIX présente huit pages. Le porteur a examiné les huit vues et déclaré **10/10 contrôles Desktop réussis sur le périmètre ciblé**. La recette couvre neuf tests de filtres/retours à Tout et un test de persistance après réouverture. Le gel est **PASS avec réserves**. L’actualisation générale, le recalcul et la recette exhaustive du modèle restent hors de ce périmètre.

| Page | Usage |
| --- | --- |
| 01 Pilotage DQ | Séparer les lots historiques, la qualité métier et la recette technique. |
| 02 Patrimoine bancaire | Présenter les sources, grains et volumes. |
| 03 Machine Learning | Restituer les métriques historiques et les réserves. |
| 04 Pilotage des exécutions | Suivre les périmètres et la traçabilité de la CI. |
| 05 Gouvernance | Qualifier les écarts et attribuer les responsabilités. |
| 06 Couverture des historiques | Comparer source unique et union de sources. |
| 07 Comparaison E/F | Séparer rapprochements directs, références historiques et chronos. |
| 08 Stockage et transformation F | Comparer les fichiers actifs CSV, Bronze et Silver. |

### Schéma historique de restitution

Ce schéma décrit un état antérieur qui comprend les six pages historiques et la page 07. Sa mention « Recette Desktop finale à documenter » concerne cet état. Le FIX à huit pages et sa recette ciblée sont décrits ci-dessus. Les captures et le projet Power BI restent privés.

![Schéma historique des pages 01 à 07](visuels/13_bi_oral.svg)

## Jalons du laboratoire

Conception du modèle et des contrôles, recettes E/F sur environnement préparé, rapprochement d’agrégats, consolidation QA, restitution et revue des limites. La décision d’architecture dépend des usages, du SLA, de la reprise et du coût complet. Le modèle économique compare des hypothèses simulées. [Feuille de route](limites.md)
