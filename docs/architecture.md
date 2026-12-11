# Grains et architectures

Le modèle part de la demande courante. Les demandes précédentes et les crédits bureau s’y rattachent. Paiements, soldes mensuels et historiques bureau ont chacun leur propre grain. TRAIN contient TARGET. TEST en est dépourvu par construction.

![Grains du modèle conceptuel](visuels/03_mcd_oral.svg)

| Architecture | Réalisation du laboratoire | Ce qu’un lecteur peut reproduire |
| --- | --- | --- |
| E · Python et Docker | Profilage, contrôles paiements et couverture, reconstruction MySQL, projection MongoDB et réconciliation d’un pilote 360°. | Modules et tests synthétiques. Le FULL D7 utilise un kit privé avec références et environnement préparés. |
| F · PySpark et Delta | Databricks Serverless, Bronze, Silver V2, Gold, F07 en aval et F09 pour l’export d’agrégats. | Contrat et oracle DQ06 sur fixture. Les notebooks et références de la recette F-HIST restent privés. |
| Restitution | Power BI, huit pages dans le candidat privé FIX. | Les usages et le périmètre de recette sont décrits dans les [réalisations](realisations.md). |
| Qualification et preuve | Grains, hypothèses, oracles, contrôles négatifs, intégrité et provenance. | [Exemple de gouvernance](gouvernance.md) et [expériences reproductibles](reproduction.md). |

![Architecture E](visuels/06_E_oral.svg)
![Architecture F](visuels/07_F_oral.svg)

CHECK contrôle l’environnement et les références. REPLAY réutilise des sorties épinglées. FULL recalcule le périmètre déclaré. Le FULL D7 E et le FULL F-HIST s’appuient sur des références préparées. Les chronos sont descriptifs. La reconstruction autonome et la comparaison de performance normalisée restent des chantiers distincts. [Limites et perspectives](limites.md)

[Modèle relationnel MySQL](visuels/04_mld_oral.svg) · [Projection documentaire MongoDB](visuels/05_mongo_oral.svg)
