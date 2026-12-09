# Réalisations et preuves

| Réalisation | Ce qui a été construit ou recetté |
|---|---|
| Python | Profilage portable, qualité des paiements et contrat du grain DQ06. Fixture commune et comparaison à l’oracle. |
| MySQL | Reconstruction relationnelle et pilote InnoDB. Quatre tables du pilote avec trois clés étrangères et vues d’indicateurs. |
| MongoDB | Projection imbriquée à la demande et réconciliation sur un pilote borné. |
| Docker / AJC | Recette indépendante DQ/EXT depuis un kit, avec montage des sources en lecture seule et réseau coupé pendant le run. D7 global est une recette distincte avec références préparées. |
| Databricks / PySpark / Delta | Bronze, typage Silver V2, Gold, contrôles Spark, orchestration aval F07 et exports agrégés F09. Recette F-HIST avec références. |
| ML | Supervision avec seuil choisi en validation et évaluation sur test interne. Isolation Forest score des atypies sur validation. Le FAIL strict A1 reste une réserve. |
| Power BI | Six restitutions V2 et une page de synthèse E/F statique dans le candidat privé. Recette Desktop ouverte. |
| E/F | Rapprochements directs sur des agrégats appariés, concordances avec oracles historiques et écarts de représentation analysés séparément. |
| QA | Suites autonomes, contrats de sortie et oracle Spark. L’historique G06 et le SHA de release demandent des preuves distinctes. |

## Dimensionnement des couches Delta

La chaîne Databricks ingère huit sources métier dans Bronze, applique un contrat de typage explicite en Silver V2 et produit des agrégats dans Gold. Unity Catalog situe les tables et volumes. Les bilans d’intégrité et de conversion enregistrent les verdicts et les mesures physiques Delta. La chaîne globale F-HIST utilise des références épinglées et inclut F07 pour les traitements aval. D7 orchestre séparément le périmètre E sous Docker. Les mesures de fichiers actifs servent au dimensionnement. L’occupation totale et les coûts facturés suivent des mesures propres.

## Exploitation et conseil

CHECK vérifie les prérequis, REPLAY reconsolide des sorties épinglées et FULL recalcule le périmètre déclaré. Les références et droits conditionnent les recettes privées. La décision bancaire dépend du SLA, de la reprise, des droits et du coût complet. Le TCO simulé distingue licences, infrastructure, exploitation, assistance IA et revue humaine. Les durées de recette sont descriptives.

## Jalons et suite

| Période | Jalon et dépendance |
|---|---|
| 5 décembre | Recettes historiques AJC DQ/EXT et CI. |
| 6 décembre | D7 et F-HIST, avec références préparées. |
| 7–9 décembre | Rapprochements directs, QA locale et préparation de la release et de l’oral. |
| Après AJC | Manifestes de sources et solde EXT avant benchmark, puis reprise et industrialisation. |

La feuille de route maintient les réserves A1, Isolation Forest, snapshots et conventions DQ04. Kafka, Spark Structured Streaming, Lambda/Kappa, benchmark intégral et reconstruction autonome sont des perspectives.

![MySQL](visuels/04_mld_oral.svg)

![MongoDB](visuels/05_mongo_oral.svg)

![Machine Learning](visuels/10_ml_oral.svg)

![Modes de recette](visuels/11_modes.svg)

![Power BI](visuels/13_bi_oral.svg)
