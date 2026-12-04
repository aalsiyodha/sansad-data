import unittest
from collectors.legislatures import check_coverage,roster_limits,config
class LegislatureTests(unittest.TestCase):
    def test_future_expansion(self):
        c=config();c["terms"][0]["maximum_snapshot_records"]=815
        self.assertEqual(check_coverage([{"house":"LS"}]*800+[{"house":"RS"}]*240,c)["LS"],800)
    def test_current_guard(self):
        with self.assertRaises(ValueError):check_coverage([{"house":"LS"}]*800+[{"house":"RS"}]*240)
    def test_state_assembly_extension(self):
        c=config();c["institutions"].append(dict(id="in-jk-la",house="JK-LA",level="state",jurisdiction="IN-JK",kind="assembly"));c["terms"].append(dict(id="jk-la-test",institution_id="in-jk-la",minimum_snapshot_records=80,maximum_snapshot_records=90));c["active_roster"].append("jk-la-test")
        self.assertEqual(roster_limits(c)["JK-LA"],(80,90))
