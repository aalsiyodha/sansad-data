import unittest
from collectors.cross_validate_history import compare
class HistoricalComparison(unittest.TestCase):
    def test_unique_context(self):
        a={"name":"Shri Example Singh","state":"Orissa","constituency":"Seat A","party":"X"}
        b={"name":"Singh Example","state":"Odisha","constituency":"Seat A","party":"Y","pid":"123"}
        r=compare([a],[b])
        self.assertEqual(r["unique_exact_context_matches"],1)
        self.assertEqual(r["matched_reported_pid"],1)
        self.assertEqual(r["party_label_difference"],1)
        self.assertEqual(r["verified_identity_links_created"],0)
        self.assertEqual(compare([a],[b,b])["unique_exact_context_matches"],0)
        self.assertEqual(compare([a],[dict(b,constituency="Seat B")])["unique_exact_context_matches"],0)
    def test_missing_context(self):
        self.assertEqual(compare([{"name":"Example"}],[{"name":"Example"}])["unique_exact_context_matches"],0)
