"""Candidate lexical policy. Kept external to Python and Spark historical calculations."""
import csv
import io
import re
from decimal import Decimal


def parse_csv(data):
    return list(csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True))


def common_key(value):
    token = (value or "").strip(" \t")
    if not re.fullmatch(r"[+-]?[0-9]{1,19}", token):
        return None
    number = int(token)
    return number if -(2**63) <= number < 2**63 else None


def common_amount(value):
    token = (value or "").strip(" \t")
    if not re.fullmatch(r"[+-]?[0-9]{1,20}(?:\.[0-9]{1,18})?", token):
        return None
    return Decimal(token)
