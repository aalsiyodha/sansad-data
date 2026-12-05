import unittest
from collectors.membership_status import classify,project
class StatusTests(unittest.TestCase):
    def test_status(self):
        self.assertEqual(classify("Sitting"),"source_reported_sitting")
        self.assertEqual(classify("Ex-MP"),"source_reported_former")
        self.assertEqual(classify("Deceased"),"unknown")
        self.assertEqual(classify(None),"unknown")
    def test_historical_is_not_former(self):
        p={"namespace":"x","source_member_id":"1","house":"LS","term":2,"status":"source_reported_term","source":"https://example.org"}
        self.assertEqual(project([], [p])[0]["status"],"historical_term_observation")
