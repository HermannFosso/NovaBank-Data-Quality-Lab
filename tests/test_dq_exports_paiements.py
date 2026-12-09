"""Tests synthetiques des exports DQ-05/06, sans fichiers Home Credit."""
import csv
import sys
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'/'python'))
import dq05_qualite_paiements as dq05
import dq06_granularite_echeances as dq06
from dq_exports_paiements import export_dq05, export_dq06, publier


def lire(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


class TestExports(unittest.TestCase):
    def test_dq05_reconciliation(self):
        fixture = [dq05.COLONNES, ('0','-3','10','-3'), ('','','10','-3'), ('10','-4','10','-3')]
        n,e,m,a,d = dq05.profiler(iter(fixture))
        with tempfile.TemporaryDirectory() as tmp:
            p = export_dq05(tmp,n,e,m,a,d,{'fixture':True})
            self.assertEqual(len(list(p.glob('*.csv'))),4)
            profils=lire(p/'profil_variables.csv')
            self.assertEqual(len(profils),4)
            for r in profils:
                self.assertEqual(sum(int(r[k]) for k in ('absent','invalide','negatif','zero','positif')),n)
            self.assertEqual(sum(int(r['effectif']) for r in lire(p/'masques_absence.csv')),n)
            self.assertEqual(sum(int(r['effectif']) for r in lire(p/'comparaisons_lignes.csv')),2*n)
            self.assertTrue(all(r['run_id']==p.name for f in p.glob('*.csv') for r in lire(f)))

    def test_dq06_finances_et_zero(self):
        g=defaultdict(list)
        for ligne in [('1','1','1','10','-10','0.3','-11','0.1'),('1','1','1','10','-10','0.3','-9','0.2')]:
            g[dq06.cle(ligne)].append(ligne)
        c,t,f=dq06.analyser_groupes(g)
        with tempfile.TemporaryDirectory() as tmp:
            p=export_dq06(tmp,2,0,c,t,f,{'fixture':True})
            m={r['indicateur']:r['montant_unite_source'] for r in lire(p/'finances.csv')}
            self.assertEqual(m,{'prevu_somme_lignes':'0.6','prevu_une_fois_par_groupe':'0.3','paiements_enregistres':'0.3','ecart_conditionnel':'0.3'})
            grain={r['indicateur']:int(r['effectif']) for r in lire(p/'grain.csv')}
            self.assertEqual(grain['groupes_multilignes'],1)
            self.assertEqual(grain['groupes_clients_divergents'],0)
            self.assertTrue(all(r['run_id']==p.name for f in p.glob('*.csv') for r in lire(f)))

    def test_refus_echec(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                publier(tmp,'dq05',{}, {'fixture':False})
            self.assertFalse((Path(tmp)/'data').exists())

    def test_runs_distincts(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=publier(tmp,'dq05',{}, {'fixture':True})
            b=publier(tmp,'dq05',{}, {'fixture':True})
            self.assertNotEqual(a,b)
            self.assertTrue(a.is_dir() and b.is_dir())
            self.assertEqual(len(list(a.parent.iterdir())),2)

if __name__=='__main__':
    unittest.main()
