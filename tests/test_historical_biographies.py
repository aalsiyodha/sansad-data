import unittest
from collectors.historical_biographies import dob,groups_for,project_rs
from collectors.assembly_career_probe import summarize
class HistoricalBiographies(unittest.TestCase):
    def test_birth(self):
        self.assertEqual(dob("14-07-1940"),"1940-07-14")
        self.assertIsNone(dob("1940"))
        self.assertIsNone(dob("31-02-1940"))
    def test_groups(self):
        self.assertEqual(groups_for("Writer; Actor",{"literature":["writer"],"arts":["actor"]}),["arts","literature"])
    def test_pid_candidate(self):
        a={"source_pid":"p","state":"X","year":2010}
        p={"source_pid":"p","year":2014}
        qa,links=summarize([a],[p])
        self.assertEqual(qa["verified_links"],0)
        self.assertEqual(links[0]["review_status"],"source_pid_candidate_not_verified")
        self.assertEqual(summarize([a],[{"source_pid":"p","year":2009}])[1],[])
