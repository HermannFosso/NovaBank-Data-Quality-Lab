"""NovaBank B2.1: profilage des observations de paiement, sans modifier les CSV."""
import csv
import json
import time
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from dq_exports_paiements import export_dq05
from references_historiques import arguments_reference

COLONNES = ('AMT_PAYMENT', 'DAYS_ENTRY_PAYMENT', 'AMT_INSTALMENT', 'DAYS_INSTALMENT')
ETATS = ('Absent', 'Invalide', 'Negatif', 'Zero', 'Positif')


def nombre(brut, entier=False):
    """Retourne l'etat de la valeur et son nombre Decimal, si interpretable."""
    if brut is None or not brut.strip():
        return 'Absent', None
    try:
        x = Decimal(brut.strip())
    except InvalidOperation:
        return 'Invalide', None
    if not x.is_finite() or (entier and x != x.to_integral_value()):
        return 'Invalide', None
    return ('Negatif' if x < 0 else 'Positif' if x > 0 else 'Zero'), x


def profiler(lecteur):
    entetes = next(lecteur)
    positions = {c: entetes.index(c) for c in COLONNES}
    etats = {c: Counter() for c in COLONNES}
    masques = Counter()
    montants = Counter()
    dates = Counter()
    lignes = 0
    for ligne in lecteur:
        lignes += 1
        valeurs = {}
        for c in COLONNES:
            etat, x = nombre(ligne[positions[c]], entier=c.startswith('DAYS_'))
            etats[c][etat] += 1
            valeurs[c] = (etat, x)
        ep, p = valeurs['AMT_PAYMENT']
        ej, j = valeurs['DAYS_ENTRY_PAYMENT']
        _, a = valeurs['AMT_INSTALMENT']
        _, d = valeurs['DAYS_INSTALMENT']
        # Les masques portent exclusivement sur les champs vides.
        masques[(ep == 'Absent', ej == 'Absent')] += 1
        if p is None or a is None or p < 0 or a < 0:
            montants['Non comparable'] += 1
        elif p < a:
            montants['Paiement inferieur'] += 1
        elif p > a:
            montants['Paiement superieur'] += 1
        else:
            montants['Montants egaux'] += 1
        # Les dates sont relatives : une valeur plus grande est plus tardive.
        # Les dates positives sont signalees dans le profil et exclues ici.
        if j is None or d is None or j > 0 or d > 0:
            dates['Non comparable'] += 1
        elif j < d:
            dates['Avant echeance'] += 1
        elif j > d:
            dates['Apres echeance'] += 1
        else:
            dates['Jour echeance'] += 1
    return lignes, etats, masques, montants, dates


def tests_synthetiques():
    cas = [('', False, 'Absent'), ('0', False, 'Zero'), ('-2.0', True, 'Negatif'),
           ('2.5', True, 'Invalide'), ('2.5', False, 'Positif'), ('NaN', False, 'Invalide'),
           ('Infinity', False, 'Invalide'), ('abc', False, 'Invalide')]
    parseur = all(nombre(x, e)[0] == s for x, e, s in cas)
    fixture = [list(COLONNES), ['5', '-2', '10', '-3'], ['10', '-4', '10', '-3'],
               ['', '', '10', '-3'], ['', '-3', '10', '-3'], ['15', '', '10', '-3'],
               ['0', '-3', '0', '-3']]
    n, _, m, a, d = profiler(iter(fixture))
    return {
        'Parseur - 8 cas synthetiques': parseur,
        'Masques - 4 combinaisons synthetiques': n == 6 and m == {
            (False, False): 3, (True, True): 1, (True, False): 1, (False, True): 1},
        'Comparaison montants synthetique': a == {'Paiement inferieur': 1, 'Montants egaux': 2,
                                                'Non comparable': 2, 'Paiement superieur': 1},
        'Comparaison dates synthetique': d == {'Apres echeance': 1, 'Avant echeance': 1,
                                              'Non comparable': 2, 'Jour echeance': 2},
    }


def main():
    _, reference = arguments_reference('DQ05 - Qualite des paiements', 'paiements')
    debut = time.perf_counter()
    tests = tests_synthetiques()
    if not all(tests.values()):
        print(tests)
        raise SystemExit(1)
    racine = Path(__file__).resolve().parents[2]
    with (racine / 'config' / 'paths.local.json').open(encoding='utf-8-sig') as f:
        data = Path(json.load(f)['home_credit_raw_dir'])
    print('===== DQ-05 / B2.1 - PROFILAGE DES PAIEMENTS =====', flush=True)
    with (data / 'installments_payments.csv').open(encoding='utf-8-sig', newline='') as f:
        n, etats, masques, montants, dates = profiler(csv.reader(f))
    print('Lignes lues :', n)
    print('\n===== PROFIL DES 4 VARIABLES =====')
    for c in COLONNES:
        print(c)
        for s in ETATS:
            print(f'  {s}: {etats[c][s]}')
    print('\n===== COINCIDENCE DES CHAMPS VIDES =====')
    for cle, lib in [((False, False), 'Aucun champ vide'), ((True, True), 'Deux champs vides'),
                     ((True, False), 'AMT_PAYMENT seul vide'), ((False, True), 'DAYS_ENTRY_PAYMENT seul vide')]:
        print(f'{lib}: {masques[cle]}')
    print('\n===== COMPARAISONS AU GRAIN LIGNE (NON AU GRAIN ECHEANCE) =====')
    print('Montants :')
    for s in ('Paiement inferieur', 'Montants egaux', 'Paiement superieur', 'Non comparable'):
        print(f'  {s}: {montants[s]}')
    print('Dates :')
    for s in ('Avant echeance', 'Jour echeance', 'Apres echeance', 'Non comparable'):
        print(f'  {s}: {dates[s]}')
    tests.update({
        'Effectif historique': n == reference['lignes'],
        'Reference AMT_PAYMENT absent': etats['AMT_PAYMENT']['Absent'] == reference['absents_amt_payment'],
        'Reference DAYS_ENTRY_PAYMENT absent': etats['DAYS_ENTRY_PAYMENT']['Absent'] == reference['absents_days_entry_payment'],
        'Reconciliation profils': all(sum(c.values()) == n for c in etats.values()),
        'Reconciliation masques': sum(masques.values()) == n,
        'Marges masques': (masques[True, True] + masques[True, False] == etats['AMT_PAYMENT']['Absent']
                          and masques[True, True] + masques[False, True] == etats['DAYS_ENTRY_PAYMENT']['Absent']),
        'Reconciliation montants': sum(montants.values()) == n,
        'Reconciliation dates': sum(dates.values()) == n,
    })
    print('\n===== TESTS =====')
    for nom, ok in tests.items():
        print(f'{nom}: {"PASS" if ok else "FAIL"}')
    print(f'Tests reussis : {sum(tests.values())}/{len(tests)}')
    print(f'Duree totale : {time.perf_counter() - debut:.3f} s')
    if not all(tests.values()):
        raise SystemExit(1)
    destination = export_dq05(racine, n, etats, masques, montants, dates, tests)
    print("EXPORTS STRUCTURES :", destination)


if __name__ == '__main__':
    main()
