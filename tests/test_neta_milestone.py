import unittest
from collectors.official_history import term_report,native_variants
from collectors.prs_activity_probe import listing,profile
from collectors.source_policy import validate,release_allowed
from collectors.build_career_view import build

class MilestoneTests(unittest.TestCase):
    def test_history(self):
        row={"source_member_id":"1","house":"LS","lok_sabha_number":1,"name":"Jawaharlal Nehru"}
        self.assertTrue(term_report(1,[row])["anchor_present"])
        with self.assertRaises(ValueError):term_report(2,[row])
    def test_native(self):
        row={"namespace":"ls","source_member_id":"1","name":"English","source_url":"https://example.org","source_sha256":"sha"}
        self.assertEqual(len(native_variants([row],[dict(row,name="राम")])),1)
        self.assertEqual(native_variants([row],[row]),[])
    def test_prs(self):
        raw='<div class="views-row"><a href="/mptrack/18th-lok-sabha/example">Example</a>Debates Total 0 Questions 2 Pvt Member Bills 0</div>'
        self.assertEqual(listing(raw,"LS")[0]["questions"],2)
        self.assertIsNone(profile("nothing")["attendance_pct"])
        self.assertEqual(profile('field-name-field-attendance field-type-text">0 %')["attendance_pct"],0)
    def test_policy(self):
        s={"id":"fixture","url":"https://example.org","publisher":"Test","cadence":"weekly","redistribution":"review","adapter":None}
        self.assertFalse(release_allowed(validate({"schema_version":1,"sources":[s]})["fixture"]))
        with self.assertRaises(ValueError):validate({"schema_version":1,"sources":[dict(s,redistribution="allowed")]})
    def test_career(self):
        p={"id":"p","name":"Example"}
        source={"namespace":"x","source_member_id":"1","name":"Example","house":"LS","term":1,"source":"https://example.org","source_blob_sha":"sha"}
        r=build([p],[source],[source],[],[])
        self.assertIsNone(r["source_timelines"][0]["person_id"])
        self.assertIsNone(r["source_timelines"][0]["events"][0]["start_date"])

    def test_staging_cross_house(self):
        from collectors.stage_official_refresh import cross_house_candidates
        a={"namespace":"ls","source_member_id":"1","name":"Example Kumar","state":"X","house":"LS","party":"P","profile_url":"https://example.org"}
        b=dict(a,person_id="p",house="RS")
        self.assertEqual(len(cross_house_candidates([a],[b],set(),{})),1)
        self.assertEqual(cross_house_candidates([a],[b],{("ls","1","p")},{}),[])
        self.assertEqual(cross_house_candidates([a],[b],set(),{("ls","1"):"p"}),[])

    def test_wikidata(self):
        from collectors.wikidata_identifiers import parse
        b={"p":{"value":"http://www.wikidata.org/entity/Q1"},"en":{"value":"Example"},"prs":{"value":"example"}}
        rows=parse({"results":{"bindings":[b,b]}},"2026-12-05","sha")
        self.assertEqual(len(rows),1)
        self.assertEqual(len(rows[0]["identifiers"]),2)
        self.assertIsNone(rows[0]["person_id"])
