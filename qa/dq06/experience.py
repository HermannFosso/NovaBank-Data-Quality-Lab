"""DQ06 synthetic demo. Run from the release candidate with Python 3.12+."""
import csv
import json
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1] / "src" / "python"))
from dq06_granularite_echeances import analyser_groupes, cle

with (here / "fixture.csv").open(encoding="utf-8", newline="") as file:
    reader = csv.reader(file)
    next(reader)
    rows = [tuple(row[1:]) for row in reader]
groups = defaultdict(list)
for row in rows:
    key = cle(row)
    if None not in key:
        groups[key].append(row)
counts, sizes, amounts = analyser_groupes(groups)
expected = json.loads((here / "oracle.json").read_text(encoding="utf-8"))
actual = {k: counts.get(k, 0) for k in expected if k.startswith(("groupes", "lignes_"))}
actual.update(amounts)
actual.update({f"multiplicite_{k}": v for k, v in sizes.items()})
actual.update(lignes_source=len(rows), lignes_cle_non_interpretable=len(rows)-counts["lignes_groupees"],
              lignes_excedentaires_grain_candidat=counts["lignes_groupees"]-counts["groupes"],
              maximum_lignes_par_groupe=max(sizes),
              ecart_conditionnel=amounts["prevu_somme_lignes"]-amounts["prevu_une_fois_par_groupe"])
if set(actual) != set(expected):
    raise SystemExit("Measure keys differ from the oracle.")
failures = 0
print("measure;oracle;python;delta;verdict")
for key, oracle in expected.items():
    delta = Decimal(str(actual[key])) - Decimal(str(oracle))
    failures += int(delta != 0)
    print(f"{key};{oracle};{actual[key]};{delta};{'FAIL' if delta else 'PASS'}")
raise SystemExit(int(bool(failures)))
