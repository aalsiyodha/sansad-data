import unittest
from collectors.normalize import canonical,identity_key,uid,normalize
def fixture():
    rows=[]
    for house,count in (("LS",480),("RS",210)):
        for n in range(count):
            rows.append(dict(name=f"Example {n}",state="Test",house=house,party="P",constituency=f"Seat {n}" if house=="LS" else "",source="https://sansad.in/"+house.lower()+"/members"))
    return dict(members=rows,updated="2026-12-03",source="fixture")
class NormalizationTests(unittest.TestCase):
    def test_repeatable(self):
        s=fixture(); r={}; a=normalize(s,r); b=normalize(s,r)
        self.assertEqual(a,b);self.assertEqual(len(a["people"]),690)
    def test_party_change(self):
        s=fixture();r={};a=normalize(s,r);s["members"][0]["party"]="Q";b=normalize(s,r)
        self.assertEqual(a["people"][0]["id"],b["people"][0]["id"])
        self.assertNotEqual(a["membership-observations"][0]["party_id"],b["membership-observations"][0]["party_id"])
    def test_duplicate(self):
        s=fixture();s["members"][1]=s["members"][0].copy()
        with self.assertRaises(ValueError):normalize(s,{})
    def test_no_cross_house_merge(self):
        s=fixture();a=normalize(s,{})
        self.assertNotEqual(a["people"][0]["id"],a["people"][480]["id"])
    def test_no_invented_dates(self):
        self.assertIsNone(normalize(fixture(),{})["membership-observations"][0]["term_start"])
    def test_small_snapshot(self):
        with self.assertRaises(ValueError):normalize(dict(members=[],updated="2026-12-03"),{})
