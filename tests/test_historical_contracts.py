import unittest
from collectors.historical_contracts import membership,election,cabinet_event
from collectors.foundation_v1 import validate_appointment
class Contracts(unittest.TestCase):
    def test_missing_ls_term(self):
        with self.assertRaises(ValueError): membership(dict(source_url="https://example.org",source_record_id="x",house="LS"))
    def test_same_day(self):
        validate_appointment(dict(source_url="https://example.org",source_record_id="x",government_id="g",office_id="o",start_date="2024-01-01",end_date="2024-01-01"))
    def test_negative_votes(self):
        with self.assertRaises(ValueError): election(dict(source_url="https://example.org",source_record_id="x",election_type="general",result="elected",votes=-1))
