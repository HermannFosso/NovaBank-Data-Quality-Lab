import io
import unittest
from decimal import Decimal

from typing_policy import parse_csv, common_key, common_amount


class TestTypingPolicy(unittest.TestCase):
    def test_transport_with_and_without_bom(self):
        line = 'id,value\r\n"échéance, ""a"""," 0.30 "\r\n'
        for codec in ("utf-8", "utf-8-sig"):
            with self.subTest(codec=codec):
                self.assertEqual(parse_csv(line.encode(codec)), [
                    ["id", "value"], ['échéance, "a"', " 0.30 "]])

    def test_bounded_keys(self):
        self.assertEqual(common_key(" -9223372036854775808 "), -9223372036854775808)
        self.assertEqual(common_key("9223372036854775807"), 9223372036854775807)
        for val in ("9223372036854775808", "-9223372036854775809", "1e2", "1.0", "12_0", None):
            self.assertIsNone(common_key(val))

    def test_amount_domain(self):
        self.assertEqual(common_amount(" -0.0 "), Decimal(0))
        self.assertEqual(common_amount("0.123456789012345678"), Decimal("0.123456789012345678"))
        for val in ("0.0000000000000000001", "123456789012345678901", "1e2", "NaN", "", "NULL", None):
            self.assertIsNone(common_amount(val))
