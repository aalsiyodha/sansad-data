import unittest
import csv
import io
import hashlib
from collectors.import_tcpd_rs import build, parse_date, verify_blob, REQUIRED

def row(**changes):
    r={k:"" for k in REQUIRED}
    r.update(ID="RS00001",Member_Name="Fixture Member",Term_No="1",Start_Date="19-08-1993",End_Date_Actual="18-08-1999",End_Date_Term="18-08-1999",State="Fixture")
    r.update(changes)
    return r

class TCPDTests(unittest.TestCase):
    def test_dates(self):
        self.assertEqual(parse_date("29-02-2000"),"2000-02-29")
        self.assertIsNone(parse_date("29-02-1900"))
        self.assertIsNone(parse_date("n/a"))
    def test_missing_column(self):
        with self.assertRaisesRegex(ValueError,"missing required columns"):
            build(csv.DictReader(io.StringIO("ID,Member_Name\n1,Fixture\n")))
    def test_missing_field(self):
        r=row(); del r["State"]
        with self.assertRaises(ValueError): build([r])
    def test_blob_mismatch(self):
        with self.assertRaises(ValueError): verify_blob(b"unexpected")
    def test_blob_match(self):
        b=b"abc"
        self.assertEqual(verify_blob(b,hashlib.sha1(b"blob 3\x00abc").hexdigest()),hashlib.sha1(b"blob 3\x00abc").hexdigest())
    def test_malformed_date(self):
        r=build([row(Start_Date="nonsense")])[0]
        self.assertIsNone(r["start_date"])
        self.assertIn("unparsed_Start_Date",r["warnings"])
    def test_reversed_interval(self):
        r=build([row(End_Date_Actual="01-01-1990")])[0]
        self.assertEqual(r["membership_contract_status"],"quarantined")
    def test_actual_and_scheduled_separate(self):
        r=build([row(End_Date_Actual="01-01-1998")])[0]
        self.assertEqual(r["actual_end_date"],"1998-01-01")
        self.assertEqual(r["scheduled_end_date"],"1999-08-18")
        self.assertEqual(r["membership_contract_status"],"valid")
    def test_duplicate_and_privacy(self):
        rows=build([row(E_mail="private@example.org"),row()])
        self.assertIn("duplicate_source_key",rows[1]["warnings"])
        self.assertNotEqual(rows[0]["source_record_id"],rows[1]["source_record_id"])
        self.assertNotIn("E_mail",rows[0])
    def test_empty(self):
        with self.assertRaises(ValueError): build([])
