import unittest
from datetime import date
from collectors.build_biography_view import age_on,birth,build
class BiographyTests(unittest.TestCase):
    def test_dates(self):
        self.assertEqual(age_on("1990-06-05",date(2024,6,4)),33)
        self.assertEqual(age_on("1990-06-04",date(2024,6,4)),34)
        self.assertIsNone(birth("1990-02-30"))
        self.assertIsNone(birth("1990"))
    def test_multiple_occupations(self):
        row=dict(member_no="1",name="Example",profession="SPORTSPERSON",other_professions="Writing, Unknown label",lok_sabhas="13,18,18",date_of_birth="1980-01-01",terms="2",status="Resigned",gender="",qualification="")
        r=build([row],[],[],{"sports":["sportsperson"],"literature":["writing"]})[0]
        self.assertEqual(r["occupation_groups"],["literature","sports"])
        self.assertEqual(r["unmapped_occupation_labels"],["Unknown label"])
        self.assertEqual(r["distinct_reported_ls_terms"],2)
        self.assertTrue(r["prior_ls_service"])
        self.assertIsNone(r["prior_mla_service"])
        self.assertEqual(r["membership_status"],"source_reported_former")
        self.assertEqual(r["vital_status"],"unknown")
        self.assertIsNone(r["person_id"])
