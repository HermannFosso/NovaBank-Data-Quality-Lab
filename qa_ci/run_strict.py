"""Run one versioned unittest suite and reject incomplete or ambiguous runs."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def cases(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from cases(test)
        else:
            yield test


class Result(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.executed_ids = []
        self.passed_ids = []

    def startTest(self, test):
        super().startTest(test)
        self.executed_ids.append(test.id())

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed_ids.append(test.id())


def run(spec, root):
    expected = spec["ids"]
    count = spec["count"]
    if type(count) is not int or count <= 0 or len(expected) != count or len(set(expected)) != count:
        raise ValueError("Invalid versioned suite inventory")
    expected_ids = Counter(expected)
    loader = unittest.TestLoader()
    suite = loader.discover(str(root / spec["directory"]), pattern="test_*.py")
    discovered = Counter(test.id() for test in cases(suite))
    report = {
        "expected": count, "discovered": sum(discovered.values()), "executed": 0,
        "passed": 0, "skipped": 0, "failures": 0, "errors": 0,
        "expected_failures": 0, "unexpected_successes": 0,
        "missing_discovered_ids": dict(expected_ids - discovered),
        "unexpected_discovered_ids": dict(discovered - expected_ids),
    }
    if loader.errors or discovered != expected_ids:
        report.update(verdict="FAIL_DISCOVERY", discovery_errors=loader.errors)
        return report
    result = unittest.TextTestRunner(verbosity=2, resultclass=Result).run(suite)
    executed_ids = Counter(result.executed_ids)
    passed_ids = Counter(result.passed_ids)
    report.update(
        executed=result.testsRun, passed=len(result.passed_ids), skipped=len(result.skipped),
        failures=len(result.failures), errors=len(result.errors),
        expected_failures=len(result.expectedFailures), unexpected_successes=len(result.unexpectedSuccesses),
        missing_executed_ids=dict(expected_ids - executed_ids), unexpected_executed_ids=dict(executed_ids - expected_ids),
    )
    report["verdict"] = "PASS" if (
        result.testsRun == count and executed_ids == expected_ids and passed_ids == expected_ids
        and result.wasSuccessful() and not (result.skipped or result.expectedFailures or result.unexpectedSuccesses)
    ) else "FAIL_EXECUTION"
    return report


def main():
    catalog = json.loads(Path(__file__).with_name("suites.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=sorted(catalog))
    args = parser.parse_args()
    try:
        report = run(catalog[args.suite], ROOT)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Suite configuration failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"suite": args.suite, **report}, ensure_ascii=True, sort_keys=True))
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
