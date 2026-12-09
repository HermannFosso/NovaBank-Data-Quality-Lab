"""Expérience pédagogique synthétique de couverture, sans dépendance."""
from fractions import Fraction

eligible = {"A", "B", "C", "D"}
parents = eligible | {"E"}
events = {"paiements": ["A", "A", "B", "E", "X"], "bureau": ["B", "C"], "carte": ["C"]}
covered = {name: eligible.intersection(keys) for name, keys in events.items()}
combined = set.union(*covered.values())
rates = {name: Fraction(len(keys), len(eligible)) for name, keys in covered.items()}
orphans = set().union(*events.values()) - parents
assert rates == {"paiements": Fraction(1, 2), "bureau": Fraction(1, 2), "carte": Fraction(1, 4)}
assert combined == {"A", "B", "C"} and eligible - combined == {"D"} and orphans == {"X"}
for name, rate in rates.items():
    print(name, f"{rate:.0%}")
print("Union : 75 % ; gain : 25 points ; résiduel D ; orphelin X")
