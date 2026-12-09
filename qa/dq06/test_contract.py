import csv
import io
import json
import re
import sys
import tempfile
import unittest
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src" / "python"))

from dq06_granularite_echeances import analyser_groupes, cle
from dq_exports_paiements import export_dq06

SCHEMAS = {
    "grain.csv": ["run_id", "indicateur", "effectif"],
    "multiplicites.csv": ["run_id", "lignes_par_groupe", "effectif_groupes"],
    "finances.csv": ["run_id", "indicateur", "montant_unite_source"],
    "tests.csv": ["run_id", "test", "verdict"],
}


class TestDQ06Contract(unittest.TestCase):
    def test_publication_shape_and_independent_oracle(self):
        with (HERE / "fixture.csv").open(encoding="utf-8", newline="") as file:
            rows = [tuple(row)[1:] for row in csv.reader(file)][1:]
        groups = defaultdict(list)
        for row in rows:
            key = cle(row)
            if None not in key:
                groups[key].append(row)
        counts, histogram, finances = analyser_groupes(groups)
        with tempfile.TemporaryDirectory(prefix="dq06_contract_", dir=HERE) as temp:
            lot = export_dq06(temp, len(rows), len(rows)-counts["lignes_groupees"],
                              counts, histogram, finances, {"fixture": True})
            self.assertRegex(lot.name, r"^\d{8}_\d{6}_\d{6}_[a-f0-9]{8}$")
            self.assertEqual({p.name for p in lot.iterdir()}, set(SCHEMAS))
            measures = {}
            for name, fields in SCHEMAS.items():
                data = (lot / name).read_bytes()
                self.assertTrue(data.startswith(b"\xef\xbb\xbf"))
                reader = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
                self.assertEqual(next(reader), fields)
                keys = set()
                for run_id, key, value in reader:
                    self.assertEqual(run_id, lot.name)
                    self.assertNotIn(key, keys)
                    keys.add(key)
                    if name == "tests.csv":
                        self.assertEqual((key, value), ("fixture", "PASS"))
                    else:
                        output_key = f"multiplicite_{key}" if name == "multiplicites.csv" else key
                        self.assertNotIn(output_key, measures)
                        measures[output_key] = Decimal(value)
                if name == "tests.csv":
                    self.assertEqual(keys, {"fixture"})
        expected = json.loads((HERE / "oracle.json").read_text(encoding="utf-8"))
        self.assertEqual(measures, {k: Decimal(str(v)) for k, v in expected.items()})


if __name__ == "__main__":
    unittest.main()
