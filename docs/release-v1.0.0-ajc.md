# Référence AJC · recette et périmètre

Commit recetté : `4a5752667355f5499995e4a7bd84c09a4d3cfa3b`. Le nom **v1.0.0-ajc** est une proposition de tag. Les résultats ci-dessous appartiennent à ce SHA et ne constituent pas une recette d’un commit de consolidation ultérieur.

| Workflow | Déclenchement de la recette | Jobs | Résultat |
| --- | --- | ---: | --- |
| [Python QA](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/runs/48215622455) | Push | 4 | 80 exécutions réussies |
| [Docker QA](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/runs/48215621640) | Push | 1 | 20 exécutions réussies |
| [Contrat DQ06](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/runs/48216221256) | Manuel | 4 | 16 exécutions réussies |
| [PySpark](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/actions/runs/48216334758) | Manuel | 1 | 28 mesures conformes sur 16 lignes synthétiques |

**4 workflows et 10 jobs réussis, 116 exécutions de 24 cas distincts.** Les 28 mesures PySpark restent séparées. Aucun test ignoré dans les suites strictes selon les journaux du SHA. La QA métier des lots DQ/EXT et les anciens workflows G06 ont leurs propres preuves. Ces liens identifient les runs historiques de ce SHA. La [note de livraison du portfolio](https://github.com/HermannFosso/NovaBank-Data-Quality-Lab/releases/tag/v1.0.0-ajc) consigne séparément le SHA et les verdicts de la version publiée.

Le périmètre livré comprend les démonstrations synthétiques, les descriptions E/F et les workflows portables. Power BI FIX est un candidat **privé** postérieur à la documentation AJC, avec huit pages et une recette Desktop ciblée déclarée PASS avec réserves. Les chiffres M13 sont des simulations. [Guide de reproduction](reproduction.md) · [Limites](limites.md)
