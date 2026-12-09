import csv
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src/python'))
from profilage_completude_122_portable import profil, comparer, COLONNES

class TestProfil(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name)
        self.source=self.base/'source.csv'
        self.ref=self.base/'ref.csv'
    def ecrire(self, rows):
        with self.source.open('w',encoding='utf-8-sig',newline='') as f: csv.writer(f).writerows(rows)
    def reference(self, rows):
        with self.ref.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f,delimiter=';'); w.writerow(COLONNES); w.writerows(rows)
    def test_absences_et_zero(self):
        self.ecrire([['A','B'],['','0'],['   ','X'],['NA','\t']]); self.assertEqual(profil(self.source),(3,{'A':2,'B':0}))
    def test_csv_avec_virgule_et_saut(self):
        self.ecrire([['A','B'],['x,y','x\ny']]); self.assertEqual(profil(self.source),(1,{'A':0,'B':0}))
    def test_largeur(self):
        self.ecrire([['A','B'],['a']]); self.assertRaises(ValueError,profil,self.source)
    def test_colonne_dupliquee(self):
        self.ecrire([['A','A'],['x','y']]); self.assertRaises(ValueError,profil,self.source)
    def test_reference(self):
        self.reference([['A',3,2,66.6667],['B',3,0,0]]); self.assertEqual(comparer(3,{'A':2,'B':0},self.ref),[])
        self.assertEqual(comparer(3,{'A':1,'B':0},self.ref),[('A',2,1)])
    def test_reference_dupliquee(self):
        self.reference([['A',3,2,66.6667],['A',3,2,66.6667]]); self.assertRaises(ValueError,comparer,3,{'A':2},self.ref)

if __name__=='__main__': unittest.main(verbosity=2)
