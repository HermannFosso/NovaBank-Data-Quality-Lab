"""Exports agreges DQ-05/06. Aucun identifiant individuel, aucun acces aux bases."""
import csv
import tempfile
from datetime import datetime
from pathlib import Path
from uuid import uuid4


def publier(racine, famille, tables, tests):
    """Un repertoire de run visible uniquement apres ecriture complete des CSV."""
    if not tests or not all(tests.values()):
        raise ValueError('Tests en echec : aucun lot publie')
    parent = Path(racine) / 'data' / 'outputs' / famille
    parent.mkdir(parents=True, exist_ok=True)
    run = datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '_' + uuid4().hex[:8]
    destination = parent / run
    tables = dict(tables)
    tables['tests.csv'] = (['test', 'verdict'], [(k, 'PASS' if v else 'FAIL') for k, v in tests.items()])
    with tempfile.TemporaryDirectory(prefix='.staging_', dir=parent) as tmp:
        staging = Path(tmp) / 'lot'
        staging.mkdir()
        for nom, (colonnes, lignes) in tables.items():
            with (staging / nom).open('w', encoding='utf-8-sig', newline='') as f:
                w = csv.writer(f)
                w.writerow(['run_id', *colonnes])
                w.writerows([run, *r] for r in lignes)
        staging.rename(destination)
    return destination


def export_dq05(racine, n, etats, masques, montants, dates, tests):
    categories = ('Absent', 'Invalide', 'Negatif', 'Zero', 'Positif')
    profils = [(col, n, *(compte[s] for s in categories)) for col, compte in etats.items()]
    absences = [(int(a), int(b), masques[a,b]) for a,b in ((False,False),(True,True),(True,False),(False,True))]
    comparaison = [('montant', s, montants[s]) for s in ('Paiement inferieur','Montants egaux','Paiement superieur','Non comparable')]
    comparaison += [('date', s, dates[s]) for s in ('Avant echeance','Jour echeance','Apres echeance','Non comparable')]
    return publier(racine, 'dq05', {
        'profil_variables.csv': (['colonne','total','absent','invalide','negatif','zero','positif'], profils),
        'masques_absence.csv': (['amt_payment_absent','days_entry_payment_absent','effectif'], absences),
        'comparaisons_lignes.csv': (['dimension','modalite','effectif'], comparaison),
    }, tests)


def export_dq06(racine, n, rejet, c, tailles, finances, tests):
    noms = ('lignes_groupees','groupes','groupes_multilignes','lignes_groupes_multilignes',
            'groupes_sans_version','groupes_plusieurs_versions','groupes_repetitions_exactes',
            'lignes_repetitions_excedentaires','groupes_clients_divergents',
            'groupes_dates_echeance_divergentes','groupes_montants_prevus_divergents',
            'groupes_plusieurs_dates_paiement','groupes_paiement_incomplet',
            'groupes_financiers_eligibles','lignes_financieres_eligibles',
            'groupes_financiers_inferieur','groupes_financiers_egal','groupes_financiers_superieur')
    grain = [('lignes_source', n), ('lignes_cle_non_interpretable', rejet)]
    grain += [(k, c[k]) for k in noms]
    grain += [('lignes_excedentaires_grain_candidat', c['lignes_groupees']-c['groupes']),
              ('maximum_lignes_par_groupe',max(tailles, default=0))]
    sommes = [(k, format(finances[k], 'f')) for k in ('prevu_somme_lignes','prevu_une_fois_par_groupe','paiements_enregistres')]
    sommes += [('ecart_conditionnel',format(finances['prevu_somme_lignes']-finances['prevu_une_fois_par_groupe'],'f'))]
    return publier(racine, 'dq06', {
        'grain.csv': (['indicateur','effectif'], grain),
        'multiplicites.csv': (['lignes_par_groupe','effectif_groupes'], sorted(tailles.items())),
        'finances.csv': (['indicateur','montant_unite_source'], sommes),
    }, tests)
