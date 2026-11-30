"""
Independent reference-comparison tests for Auto-Fill-Google-Forms.

Source preconditions and contract (line numbers):
  - readme.md line 1: documents the Python script to auto fill Google Forms.
  - readme.md line 29, 35: records come from a .csv file and are filled in order.
  - test.py lines 6-11: XPath targets inputName, inputEmailID, inputPhone, Submit.
  - test.py lines 18-22: creates webdriver.Firefox once and calls get(FORM_URL).
  - test.py lines 26-31: opens "input.csv" read-only and extracts columns
    'name', 'email', 'phone_number' in CSV row order without mutating the file.
  - test.py lines 36-45: for each row i, sends name[i], email[i], phone[i],
    sleeps, clicks Submit, sleeps, calls back(), sleeps.
  - test.py line 48: calls quit() once after the loop.

Independent reference oracle:
  An explicit, hand-calculated expected-result table of 22 small valid CSV
  inputs (0 to 6 rows) mapping each raw CSV text to its exact expected
  ordered list of (name, email, phone_number) records and exact browser event
  sequence. The oracle neither calls test.py nor uses csv.DictReader.

Expected values were written by hand before running.
"""

import importlib.util
import os
import sys
import tempfile
import time
import types
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "test.py")
BUNDLED_CSV = os.path.join(HERE, "input.csv")

FORM_URL = (
    "https://docs.google.com/forms/d/e/"
    "1FAIpQLScBejWF809oacjZlvkciXREi50fyHcq75l988KDJo3ycG7xkg/viewform"
)
XPATH_NAME = (
    "/html/body/div/div[2]/form/div[2]/div/div[2]/div[1]/"
    "div/div/div[2]/div/div[1]/div/div[1]/input"
)
XPATH_EMAIL = (
    "/html/body/div/div[2]/form/div[2]/div/div[2]/div[2]/"
    "div/div/div[2]/div/div[1]/div/div[1]/input"
)
XPATH_PHONE = (
    "/html/body/div/div[2]/form/div[2]/div/div[2]/div[3]/"
    "div/div/div[2]/div/div[1]/div/div[1]/input"
)
XPATH_SUBMIT = "/html/body/div/div[2]/form/div[2]/div/div[3]/div[1]/div/div"


# 22 small valid CSV inputs with hand-calculated expected records.
# Tuple format: (label, csv_text, expected_records)
REFERENCE_TABLE = [
    (
        "01_header_only_empty",
        "name,email,phone_number\n",
        [],
    ),
    (
        "02_smallest_1_row_minimal",
        "name,email,phone_number\nA,a@b,1\n",
        [("A", "a@b", "1")],
    ),
    (
        "03_smallest_1_row_ada",
        "name,email,phone_number\nAda,ada@example.com,555-0100\n",
        [("Ada", "ada@example.com", "555-0100")],
    ),
    (
        "04_no_trailing_newline",
        "name,email,phone_number\nBob,bob@example.com,555-0101",
        [("Bob", "bob@example.com", "555-0101")],
    ),
    (
        "05_crlf_line_endings",
        "name,email,phone_number\r\nCal,cal@example.com,555-0102\r\n",
        [("Cal", "cal@example.com", "555-0102")],
    ),
    (
        "06_two_rows",
        "name,email,phone_number\nDan,dan@x.io,10\nEva,eva@x.io,20\n",
        [("Dan", "dan@x.io", "10"), ("Eva", "eva@x.io", "20")],
    ),
    (
        "07_three_rows_preserves_order",
        "name,email,phone_number\nZoe,z@x,3\nAmy,a@x,1\nMax,m@x,2\n",
        [("Zoe", "z@x", "3"), ("Amy", "a@x", "1"), ("Max", "m@x", "2")],
    ),
    (
        "08_duplicate_rows",
        "name,email,phone_number\nSam,s@x,9\nSam,s@x,9\n",
        [("Sam", "s@x", "9"), ("Sam", "s@x", "9")],
    ),
    (
        "09_quoted_comma_in_name",
        'name,email,phone_number\n"Lovelace, Ada",ada@x.org,42\n',
        [("Lovelace, Ada", "ada@x.org", "42")],
    ),
    (
        "10_quoted_spaces_in_fields",
        'name,email,phone_number\n"John Doe","john@x.org"," 555 999 "\n',
        [("John Doe", "john@x.org", " 555 999 ")],
    ),
    (
        "11_empty_name_field",
        "name,email,phone_number\n,noname@x.org,111\n",
        [("", "noname@x.org", "111")],
    ),
    (
        "12_empty_email_field",
        "name,email,phone_number\nNoMail,,222\n",
        [("NoMail", "", "222")],
    ),
    (
        "13_empty_phone_field",
        "name,email,phone_number\nNoPhone,np@x.org,\n",
        [("NoPhone", "np@x.org", "")],
    ),
    (
        "14_all_empty_values_row",
        "name,email,phone_number\n,,\n",
        [("", "", "")],
    ),
    (
        "15_reordered_columns",
        "phone_number,email,name\n777,kai@x.org,Kai\n",
        [("Kai", "kai@x.org", "777")],
    ),
    (
        "16_extra_unused_column",
        "name,email,phone_number,city\nNia,nia@x.org,888,Delhi\n",
        [("Nia", "nia@x.org", "888")],
    ),
    (
        "17_unicode_characters",
        "name,email,phone_number\nRenée,renee@x.org,+91-98765\n",
        [("Renée", "renee@x.org", "+91-98765")],
    ),
    (
        "18_plus_and_dots_in_email",
        "name,email,phone_number\nRaj,raj.k+test@sub.x.co,000\n",
        [("Raj", "raj.k+test@sub.x.co", "000")],
    ),
    (
        "19_single_quote_in_name",
        "name,email,phone_number\nO'Neil,oneil@x.org,321\n",
        [("O'Neil", "oneil@x.org", "321")],
    ),
    (
        "20_four_rows",
        (
            "name,email,phone_number\n"
            "P1,p1@x,1\nP2,p2@x,2\nP3,p3@x,3\nP4,p4@x,4\n"
        ),
        [("P1", "p1@x", "1"), ("P2", "p2@x", "2"), ("P3", "p3@x", "3"), ("P4", "p4@x", "4")],
    ),
    (
        "21_five_rows",
        (
            "name,email,phone_number\n"
            "U1,u1@x,11\nU2,u2@x,22\nU3,u3@x,33\nU4,u4@x,44\nU5,u5@x,55\n"
        ),
        [
            ("U1", "u1@x", "11"),
            ("U2", "u2@x", "22"),
            ("U3", "u3@x", "33"),
            ("U4", "u4@x", "44"),
            ("U5", "u5@x", "55"),
        ],
    ),
    (
        "22_ordinary_bundled_six_rows",
        (
            "name,email,phone_number\n"
            "Constance,Constance@gmail.com,555-1234\n"
            "Homer,Homer@gmail.com,555-1235\n"
            "John,John@gmail.com,555-1236\n"
            "Moe,Moe@gmail.com,7648-4377\n"
            "Sai Harsha Vardhan,sai@gmail.com,988992212\n"
            "sreddhar,sreedhar@gmail.com,988202129\n"
        ),
        [
            ("Constance", "Constance@gmail.com", "555-1234"),
            ("Homer", "Homer@gmail.com", "555-1235"),
            ("John", "John@gmail.com", "555-1236"),
            ("Moe", "Moe@gmail.com", "7648-4377"),
            ("Sai Harsha Vardhan", "sai@gmail.com", "988992212"),
            ("sreddhar", "sreedhar@gmail.com", "988202129"),
        ],
    ),
]


def expected_events(records):
    """Build exact expected browser call trace from expected (name, email, phone) records."""
    events = [("get", FORM_URL)]
    for name, email, phone in records:
        events.append(("send_keys", XPATH_NAME, name))
        events.append(("send_keys", XPATH_EMAIL, email))
        events.append(("send_keys", XPATH_PHONE, phone))
        events.append(("click", XPATH_SUBMIT))
        events.append(("back",))
    events.append(("quit",))
    return events


class _FakeElement:
    def __init__(self, xpath, events):
        self.xpath = xpath
        self.events = events

    def send_keys(self, value):
        self.events.append(("send_keys", self.xpath, value))

    def click(self):
        self.events.append(("click", self.xpath))


class _FakeDriver:
    def __init__(self, events):
        self.events = events

    def get(self, url):
        self.events.append(("get", url))

    def find_element_by_xpath(self, xpath):
        return _FakeElement(xpath, self.events)

    def back(self):
        self.events.append(("back",))

    def quit(self):
        self.events.append(("quit",))


def run_autofill_with_csv(csv_text):
    """Execute Auto-Fill-Google-Forms/test.py in an isolated temp dir with mocked selenium."""
    events = []
    fake_selenium = types.ModuleType("selenium")
    fake_webdriver = types.ModuleType("selenium.webdriver")
    fake_webdriver.Firefox = lambda **kwargs: _FakeDriver(events)
    fake_common = types.ModuleType("selenium.webdriver.common")
    fake_keys = types.ModuleType("selenium.webdriver.common.keys")
    fake_keys.Keys = object()
    fake_selenium.webdriver = fake_webdriver

    fake_modules = {
        "selenium": fake_selenium,
        "selenium.webdriver": fake_webdriver,
        "selenium.webdriver.common": fake_common,
        "selenium.webdriver.common.keys": fake_keys,
    }

    with tempfile.TemporaryDirectory() as tmpdir:
        csv_path = os.path.join(tmpdir, "input.csv")
        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            f.write(csv_text)

        prev_cwd = os.getcwd()
        os.chdir(tmpdir)
        try:
            spec = importlib.util.spec_from_file_location("autofill_test_mod", SCRIPT)
            module = importlib.util.module_from_spec(spec)
            with mock.patch.dict(sys.modules, fake_modules), mock.patch.object(
                time, "sleep", return_value=None
            ):
                spec.loader.exec_module(module)
        finally:
            os.chdir(prev_cwd)

        with open(csv_path, "r", encoding="utf-8", newline="") as f:
            disk_after = f.read()

    actual_records = list(zip(module.name, module.email, module.phone))
    return actual_records, events, disk_after


class AutoFillReferenceTests(unittest.TestCase):

    def test_smallest_valid_input_literal(self):
        # Precondition: readme.md line 29, 35; test.py lines 26-48
        csv_text = "name,email,phone_number\nAda,ada@example.com,555-0100\n"
        actual_records, events, disk_after = run_autofill_with_csv(csv_text)
        self.assertEqual(actual_records, [("Ada", "ada@example.com", "555-0100")])
        self.assertEqual(
            events,
            [
                ("get", FORM_URL),
                ("send_keys", XPATH_NAME, "Ada"),
                ("send_keys", XPATH_EMAIL, "ada@example.com"),
                ("send_keys", XPATH_PHONE, "555-0100"),
                ("click", XPATH_SUBMIT),
                ("back",),
                ("quit",),
            ],
        )
        self.assertEqual(disk_after, csv_text)

    def test_ordinary_bundled_input_csv(self):
        # Precondition: test.py lines 26-31 read input.csv in order without mutating it
        with open(BUNDLED_CSV, "r", encoding="utf-8", newline="") as f:
            bundled = f.read()
        expected = [
            ("Constance", "Constance@gmail.com", "555-1234"),
            ("Homer", "Homer@gmail.com", "555-1235"),
            ("John", "John@gmail.com", "555-1236"),
            ("Moe", "Moe@gmail.com", "7648-4377"),
            ("Sai Harsha Vardhan", "sai@gmail.com", "988992212"),
            ("sreddhar", "sreedhar@gmail.com", "988202129"),
        ]
        actual_records, events, disk_after = run_autofill_with_csv(bundled)
        self.assertEqual(actual_records, expected)
        self.assertEqual(events, expected_events(expected))
        self.assertEqual(disk_after, bundled)

    def test_matches_reference_table_for_22_inputs(self):
        self.assertGreaterEqual(len(REFERENCE_TABLE), 20)
        for label, csv_text, expected in REFERENCE_TABLE:
            with self.subTest(label=label):
                actual_records, events, disk_after = run_autofill_with_csv(csv_text)
                self.assertEqual(actual_records, expected)
                self.assertEqual(events, expected_events(expected))
                self.assertEqual(disk_after, csv_text)

    def test_missing_required_column_raises_key_error(self):
        # Precondition: test.py line 31 indexes row['phone_number']
        bad_csv = "name,email\nAda,ada@example.com\n"
        with self.assertRaises(KeyError):
            run_autofill_with_csv(bad_csv)


if __name__ == "__main__":
    unittest.main(verbosity=2)
