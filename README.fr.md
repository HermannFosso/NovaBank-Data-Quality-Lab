# NovaBank Data Quality Lab

**Étude Data Analyst sur la fiabilité des indicateurs de crédit.** NovaBank étudie la couverture des historiques et le rapprochement des paiements. Le laboratoire compare deux architectures autour d’un même contrat métier et documente les conditions de reproduction.

[English overview](README.en.md) · [Architecture E/F](docs/architecture.md) · [Réalisations et preuves](docs/realisations.md) · [Reproduction](docs/reproduction.md) · [Limites](docs/limites.md)

![Panorama NovaBank](docs/visuels/01_global_oral.svg)

| Parcours | À faire |
|---|---|
| Comprendre | Lire le modèle métier, les résultats du laboratoire et le périmètre de la comparaison. |
| Expérimenter | Lancer DQ04 et DQ06 sur des fixtures synthétiques. |
| Reproduire | Exécuter les tests autonomes et de contrat. Docker et Spark demandent leurs runtimes. |
| Approfondir | Étudier CHECK, REPLAY et FULL, les dépendances des chaînes privées, le Gantt et les arbitrages. |

```sh
python -B qa/experience_dq04.py
python -B qa/dq06/experience.py
```

Sur la fixture, l’union des historiques couvre 75 % des demandes. La démo DQ06 confronte 28 mesures à un oracle indépendant et montre pourquoi deux paiements, 40 et 60, couvrent une seule échéance de 100.

Les chaînes complètes ont utilisé Home Credit et des références épinglées. Le candidat fournit des modules portables, des workflows et des données synthétiques. Les recettes privées et la recette du SHA de livraison ont leurs propres preuves.
