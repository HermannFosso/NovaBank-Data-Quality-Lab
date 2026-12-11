# Exemple synthétique · qualifier un écart de couverture

**Scénario fictif.** Une demande éligible ne figure dans aucun des trois historiques de la fixture. Le tableau de suivi signale une absence à qualifier. La couverture de l’historique et la qualité du service de crédit sont deux questions distinctes.

| Étape | Travail proposé | Preuve à conserver |
| --- | --- | --- |
| Détecter | Décrire la population, le grain de la demande antérieure et la règle de couverture. | Identifiant de contrôle, version de la règle, dénominateur et première exécution. |
| Qualifier | Le Data Steward examine la provenance, la date de disponibilité et la couverture des autres sources. Distinguer absence, décalage attendu et anomalie confirmée. | Motif de qualification, source et éléments vérifiés. |
| Décider | Le Data Owner valide règles et seuils avec le métier. Selon la cause, documenter l’exception ou mandater une correction et un responsable. | Décision datée, responsable, délai et seuil approuvé. |
| Recontrôler | L’équipe d’exploitation réexécute le seul contrôle concerné, sur un snapshot identifié, vérifie le résiduel et transmet le verdict au métier. | Comparaison avant/après, preuve de recette et décision de clôture. |

Ces rôles et décisions illustrent une démarche de travail. Leur adoption et leur conformité opérationnelles restent propres à l’organisation concernée. [Démo DQ04](../qa/experience_dq04.py) · [Réalisations](realisations.md)

## Fiche renseignée · DQ04-SYN-01

Exercice fictif sur la fixture DQ04. Les rôles, décisions et étapes documentaires sont simulés. Le résultat du contrôle est reproductible.

| Étape | Trace de l’exercice |
| --- | --- |
| Détection J0 | Règle DQ04-SYN v1. Grain demande éligible distincte, population A/B/C/D. Paiements 2/4, bureau 2/4, carte 1/4. Union A/B/C, soit 3/4 (75 %), +25 points sur la meilleure source seule. D reste sans historique. |
| Qualification J0 | Le Data Steward vérifie que D est éligible et absent des trois historiques. Motif « absence observée, cause inconnue ». La répétition de A compte une fois. X est orphelin et relève d’un écart distinct. |
| Décision J0 | Le Data Owner accepte l’exception dans l’exercice. D reste au dénominateur. Il demande un recontrôle à règle et jeu synthétique constants à J+1. Aucun seuil bancaire n’est validé. |
| Recontrôle J+1 | Le lecteur rejoue `python -B qa/experience_dq04.py`. Lot de référence : fixture embarquée dans ce script. Attendu : 3/4 et +25 points, D résiduel, X orphelin. La concordance permet la clôture simulée de la qualification de D comme exception documentée. L’absence demeure. |
