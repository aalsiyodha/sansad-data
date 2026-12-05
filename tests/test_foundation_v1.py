import unittest
from collectors.foundation_v1 import registry, project_profiles, validate_appointment, validate_contact

class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.people = [{"id":"p1","name":"Same Name"},{"id":"p2","name":"Same Name"}]
        self.link = {"person_id":"p1","namespace":"official-test","external_id":"123","review_status":"verified","evidence_url":"https://example.org/source","reviewed_by":"fixture","reviewed_on":"2026-01-01"}
    def test_conflicting_identity(self):
        with self.assertRaises(ValueError):
            registry(self.people,[self.link,dict(self.link,person_id="p2")])
    def test_no_name_join(self):
        profiles, unresolved = project_profiles(self.people,[],{"terms":[{"name":"Same Name"}]})
        self.assertEqual(len(unresolved),1)
        self.assertEqual(len(profiles),2)
    def test_explicit_link(self):
        profiles, unresolved = project_profiles(self.people,[self.link],{"terms":[{"namespace":"official-test","source_member_id":"123"}]})
        self.assertEqual(len(profiles[0]["records"]["terms"]),1)
        self.assertEqual(unresolved,[])
    def test_mismatching_claim(self):
        _, unresolved = project_profiles(self.people,[self.link],{"terms":[{"namespace":"official-test","source_member_id":"123","person_id":"p2"}]})
        self.assertEqual(len(unresolved),1)
    def test_provisional_key_rejected(self):
        with self.assertRaises(ValueError):
            registry(self.people,[dict(self.link,namespace="rti-wiki-observation-key")])
    def test_reversed_dates(self):
        with self.assertRaises(ValueError):
            validate_appointment({"source_url":"https://example.org","government_id":"g","office_id":"o","source_record_id":"1","start_date":"2024-06-10","end_date":"2024-06-09"})
    def test_unknown_dates(self):
        validate_appointment({"source_url":"https://example.org","government_id":"g","office_id":"o","source_record_id":"1","start_date":None,"end_date":None})
    def test_private_contact_rejected(self):
        with self.assertRaises(ValueError):
            validate_contact({"source_url":"https://example.org","scope":"private","email":"x@example.org","checked_on":"2026-01-01","status":"source_listed"})
    def test_no_fake_delivery_confirmation(self):
        with self.assertRaises(ValueError):
            validate_contact({"source_url":"https://example.org","scope":"public_office","email":"x@example.org","checked_on":"2026-01-01","status":"verified_deliverable"})

if __name__ == "__main__":
    unittest.main()
