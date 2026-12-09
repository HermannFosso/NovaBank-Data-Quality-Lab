"""Tests QA autonomes DQ-05 / DQ-06. Donnees exclusivement synthetiques.
A placer dans tests/ ; execute avec python -m unittest discover -s tests -p test_dq_paiements.py -v.
"""
import sys
import unittest
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src' / 'python'))
import dq05_qualite_paiements as dq05
import dq06_granularite_echeances as dq06


def ligne(prev='1', version='1', numero='1', curr='10', echeance='-20',
          prevu='100', date='-21', paiement='100'):
    return (prev, version, numero, curr, echeance, prevu, date, paiement)


def analyser(*lignes):
    groupes = defaultdict(list)
    for r in lignes:
        groupes[dq06.cle(r)].append(r)
    return dq06.analyser_groupes(groupes)


class TestProfilPaiements(unittest.TestCase):
    def test_zero_distinct_absence(self):
        self.assertEqual(dq05.nombre('0'), ('Zero', Decimal('0')))
        self.assertEqual(dq05.nombre(''), ('Absent', None))

    def test_dates_relatives(self):
        fixture = [dq05.COLONNES, ('100', '-21', '100', '-20'),
                   ('100', '-19', '100', '-20')]
        _, _, _, _, dates = dq05.profiler(iter(fixture))
        self.assertEqual(dates, {'Avant echeance': 1, 'Apres echeance': 1})

    def test_champs_vides_et_valeur_invalide(self):
        fixture = [dq05.COLONNES, ('', '', '100', '-20'),
                   ('abc', '-19', '100', '-20')]
        n, etats, masques, montants, _ = dq05.profiler(iter(fixture))
        self.assertEqual(n, 2)
        self.assertEqual(masques, {(True, True): 1, (False, False): 1})
        self.assertEqual(etats['AMT_PAYMENT']['Invalide'], 1)
        self.assertEqual(montants['Non comparable'], 2)


class TestGrainEcheances(unittest.TestCase):
    def test_paiement_fractionne(self):
        a = ligne(paiement='40', date='-22')
        b = ligne(paiement='60', date='-19')
        c, _, f = analyser(a, b)
        self.assertEqual(c['groupes'], 1)
        self.assertEqual(c['groupes_financiers_egal'], 1)
        self.assertEqual(f['prevu_somme_lignes'], Decimal('200'))
        self.assertEqual(f['prevu_une_fois_par_groupe'], Decimal('100'))
        self.assertEqual(f['paiements_enregistres'], Decimal('100'))

    def test_meme_date_ne_signifie_pas_doublon(self):
        c, _, f = analyser(ligne(paiement='35'), ligne(paiement='65'))
        self.assertEqual(c['groupes_multilignes'], 1)
        self.assertEqual(c['groupes_repetitions_exactes'], 0)
        self.assertEqual(c['groupes_plusieurs_dates_paiement'], 0)
        self.assertEqual(f['paiements_enregistres'], Decimal('100'))

    def test_repetition_exacte_exclue_des_finances(self):
        a = ligne()
        c, _, _ = analyser(a, a)
        self.assertEqual(c['lignes_repetitions_excedentaires'], 1)
        self.assertEqual(c['groupes_financiers_eligibles'], 0)

    def test_versions_distinctes(self):
        c, _, _ = analyser(ligne(), ligne(version='2'))
        self.assertEqual(c['groupes'], 2)
        self.assertEqual(c['groupes_sans_version'], 1)
        self.assertEqual(c['groupes_plusieurs_versions'], 1)

    def test_montant_prevu_divergent(self):
        c, _, _ = analyser(ligne(paiement='40'), ligne(prevu='120', paiement='60'))
        self.assertEqual(c['groupes_montants_prevus_divergents'], 1)
        self.assertEqual(c['groupes_financiers_eligibles'], 0)

    def test_paiement_incomplet_non_assimile_a_zero(self):
        c, _, _ = analyser(ligne(date='', paiement=''))
        self.assertEqual(c['groupes_paiement_incomplet'], 1)
        self.assertEqual(c['groupes_financiers_eligibles'], 0)
        self.assertEqual(c['groupes_financiers_inferieur'], 0)

    def test_invariance_ordre(self):
        a = ligne(paiement='0.1', prevu='0.3', date='-21')
        b = ligne(paiement='0.2', prevu='0.3', date='-19')
        self.assertEqual(analyser(a, b), analyser(b, a))
        self.assertEqual(analyser(a, b)[2]['paiements_enregistres'], Decimal('0.3'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
