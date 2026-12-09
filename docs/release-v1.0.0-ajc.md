# v1.0.0-ajc — version candidate

Version de référence proposée pour la soutenance AJC. Le tag sera associé au SHA approuvé après recette distante. Renseigner ce SHA et les liens vers les verdicts au moment de publier les notes de release.

## Périmètre

- Portfolio en français et en anglais, modèle métier et schémas des architectures E et F.
- Expériences DQ04/DQ06 sur données synthétiques, suites Python et Docker, contrat DQ06 et pilote PySpark.
- Documentation des modes CHECK, REPLAY et FULL et des dépendances privées.
- Présentation des réalisations d’ingénierie et de la restitution Power BI. Le rapport privé reste soumis à la recette Desktop.

## Reproduction et validation

Consulter le [guide de reproduction](reproduction.md) et les [limites](limites.md). La démo DQ04 attend 75 % de couverture union et DQ06 confronte 28 mesures à l’oracle synthétique. Sur le SHA à livrer, les attentes sont de 80 exécutions Python, 20 Docker et 16 de contrat. Le pilote Spark rapproche 28 mesures séparément. Les preuves historiques G06 se rapportent à leur propre commit.

## Réserves et suite

Les FULL documentés utilisent des références préparées ou historiques. Le strict A1, l’écart Isolation Forest, l’identité des snapshots et les conventions DQ04 restent ouverts. La comparaison de performance et le dimensionnement de bout en bout demandent un protocole commun. Après AJC, poursuivre la [feuille de route](limites.md) sur de nouvelles versions.
