# NovaBank Data Quality Lab

**Portfolio Data Analyst · Qualité et gouvernance des données de crédit**

Comment savoir si un historique de crédit est suffisamment couvert, ou si un taux de remboursement est calculé au bon grain ? NovaBank explore ces questions à partir de la compétition Kaggle Home Credit Default Risk de 2018. Le projet montre comment croiser des historiques, qualifier les écarts et produire des indicateurs vérifiables avant de les utiliser pour éclairer une décision. Il s’agit d’un laboratoire pédagogique sur la fiabilité des données et des indicateurs.

**Exemple synthétique DQ06.** Deux versements de 40 et 60 règlent une seule échéance de 100. Additionner le prévu sur les deux lignes donnerait 200. Le contrôle compte le montant prévu une seule fois, au grain de l’échéance.

[English](README.en.md) · [Architecture E/F](docs/architecture.md) · [Réalisations et preuves](docs/realisations.md) · [Preuves AJC](docs/release-v1.0.0-ajc.md) · [Version portfolio](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/releases/tag/v1.0.0-ajc)

![Vue d’ensemble des flux NovaBank, des sources à la restitution](docs/visuels/01_global_oral.svg)

[![Python QA](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-python.yml/badge.svg?branch=main)](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-python.yml) [![Docker QA](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-docker.yml/badge.svg?branch=main)](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-docker.yml) [![DQ06 contract](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-dq06-contract.yml/badge.svg?branch=main)](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-dq06-contract.yml) [![DQ06 PySpark](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-dq06-pyspark.yml/badge.svg?branch=main)](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/workflows/qa-dq06-pyspark.yml)

Ces badges suivent les derniers runs sur main. Les preuves AJC ci-dessous restent rattachées à leur commit d’origine.

## Choisir un parcours

| Parcours | Pour qui | Point de départ |
|---|---|---|
| Comprendre | Jury, recruteurs, décideurs | [Réalisations, résultats et portée métier](docs/realisations.md) |
| Expérimenter | Data Analysts, étudiants, Data Quality Analysts | [Démonstrations DQ04 et DQ06](docs/reproduction.md) |
| Reproduire | QA, testing, développeurs, auditeurs | [Commandes, prérequis et preuves de recette](docs/reproduction.md) |
| Approfondir | Data Stewards, Data Engineers, architectes | [Qualification d’un écart](docs/gouvernance.md) · [Flux et modèles](docs/architecture.md) · [Limites](docs/limites.md) |

## Du contrôle à la décision

| Réalisation | Apport |
|---|---|
| Couverture des historiques et grain des paiements | DQ04 mesure ce que le croisement de plusieurs sources apporte à la couverture. DQ06 distingue une échéance de ses versements pour éviter de compter plusieurs fois son montant prévu. |
| Architecture E | Python et Docker pour les traitements. MySQL et SQL structurent le référentiel du pilote. Un ETL Python assemble une projection MongoDB pour consulter le dossier 360°. |
| Architecture F | Databricks, PySpark et Delta Lake structurent l’ingestion Bronze, le typage Silver, les usages Gold et les exports agrégés. Des rapprochements vérifient des résultats appariés entre E et F. |
| Machine Learning et restitution | Les expériences supervisées évaluent des préparations de données et des seuils. Isolation Forest signale des profils à examiner. Le rapport Power BI FIX compte huit pages examinées dans Desktop, avec un verdict opérateur PASS avec réserves sur la recette ciblée. Le rapport et son cache restent privés. |
| Gouvernance et QA | Catégorisation des écarts, rôles proposés, oracles, tests et journaux. Un [exemple synthétique de qualification](docs/gouvernance.md) relie une alerte à la décision et au recontrôle. |

[Modèle métier](docs/visuels/03_mcd_oral.svg) · [Flux E](docs/visuels/06_E_oral.svg) · [Flux F](docs/visuels/07_F_oral.svg) · [Modes CHECK, REPLAY et FULL](docs/visuels/11_modes.svg)

## Essayer sur données synthétiques

Depuis la racine, avec Python 3.12 ou 3.13.

```sh
python -B qa/experience_dq04.py
python -B qa/dq06/experience.py
```

Sur le jeu DQ04 fictif, l’union des historiques couvre trois demandes sur quatre. Le DQ04 réel combine paiements, POS et cartes sur une population définie de demandes antérieures. La suite rapproche 28 mesures d’un oracle indépendant. Les données distribuées pour ces essais sont synthétiques. Les analyses complètes ont utilisé Home Credit et des références privées épinglées. Les démonstrations Python sont autonomes. Docker et PySpark ont des prérequis propres. [Guide de reproduction](docs/reproduction.md) · [Compétition Home Credit](https://www.kaggle.com/competitions/home-credit-default-risk)

## Ce que la recette établit

Sur le SHA AJC `4a5752667355f5499995e4a7bd84c09a4d3cfa3b`, quatre workflows et dix jobs ont réussi. Les 24 cas distincts totalisent 116 exécutions réussies, soit 80 en Python, 20 en Docker et 16 pour le contrat DQ06. Le pilote PySpark rapproche 28 mesures synthétiques de son oracle. Les indicateurs métier et les verdicts QA issus des exécutions DQ/EXT constituent deux ensembles distincts. Les verdicts CI s’appliquent au SHA recetté. [Notes et périmètre de release](docs/release-v1.0.0-ajc.md) · [GitHub Actions](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions)

Les recettes complètes E et F ont leurs environnements et références. Le FAIL strict A1 demeure, l’écart historique Isolation Forest reste à qualifier et l’identité des snapshots E/F reste à établir. Les durées retracent des exécutions de périmètres différents. Benchmark normalisé, reconstruction autonome et streaming figurent dans la [feuille de route](docs/limites.md).

## Auteur et contribution

**Hermann Fosso** · [LinkedIn](https://www.linkedin.com/in/hermann-fosso-10310814/) · [GitHub](https://github.com/HermannFosso)

J’ai cadré les questions métier de NovaBank, défini les critères de recette, mené les investigations et arbitré les limites du laboratoire. J’ai utilisé des outils d’IA pour accélérer la génération et la correction du code Python, SQL, PySpark et DAX, ainsi que pour préparer des éléments de documentation. J’ai supervisé ces travaux, revu les propositions et complété les tests automatisés par des vérifications manuelles et des recettes fonctionnelles. Le portfolio présente les résultats et les limites des périmètres effectivement vérifiés.

### Exemple de recette Power BI

Dans Power BI Desktop, j’ai reproduit un problème d’affichage et isolé le fond intérieur opaque d’une carte KPI. J’ai testé un seul réglage et vérifié la persistance du résultat après réouverture. L’assistant a comparé les définitions PBIR et utilisé le réglage identifié pour préparer une correction ciblée. J’ai ensuite effectué une recette de filtres et de persistance au périmètre convenu.
