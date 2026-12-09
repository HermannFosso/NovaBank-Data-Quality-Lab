# Modèle, architectures et réalisations

Le modèle conceptuel part de la demande courante. Les demandes précédentes et les crédits bureau s’y rattachent. Les paiements, soldes mensuels et historiques bureau ont leur grain propre. TRAIN contient TARGET, TEST l'omet par construction. L’expérience a couvert huit sources métier et deux fichiers auxiliaires. Le volume agrégé précis est conservé dans le dossier de release soumis à revue de diffusion.

![Grains Home Credit](visuels/03_mcd_oral.svg)

| Domaine | Réalisation documentée | Périmètre du candidat |
|---|---|---|
| E | Python, Docker, reconstruction MySQL, migration/réconciliation MongoDB et pilote 360°. | Démonstrations, modules portables et suites autonomes. La chaîne D7 complète reste privée. |
| F | Databricks Serverless, PySpark, Delta Lake Bronze/Silver V2/Gold, contrôles, F07 aval et exports F09. | Contrat, calcul Spark sur fixture et documentation. Notebooks historiques et références restent privés. |
| ML | Supervisé avec test interne, non supervisé Isolation Forest sur validation. | Description et réserves. Partitions, modèles et scores individuels restent privés. |
| Restitution | Power BI V2, candidat comparatif à sept pages. | Documentation. La recette Desktop complète reste à établir. |
| Gouvernance et QA | Grain, qualification métier, oracles, contrôles négatifs, intégrité et provenance. | Tests synthétiques, workflows candidats et conditions de reproduction. |

![Chaîne E](visuels/06_E_oral.svg)
![Chaîne F](visuels/07_F_oral.svg)

CHECK contrôle l’environnement et les références. REPLAY réutilise des sorties épinglées. FULL recalcule son périmètre. Les recettes D7 et F-HIST documentent un FULL préparé avec références. Une reconstruction indépendante reste un chantier distinct. Les chronos servent à décrire les fenêtres d’exécution.

Le backlog suit les écarts métier, la preuve, les recettes et les évolutions. Pour une banque, arbitrer selon SLA, gouvernance, reprise et coût complet sur trois ans, avec licences, infrastructure, sécurité, assistance IA et contrôle humain. Les scénarios économiques sont des simulations.
