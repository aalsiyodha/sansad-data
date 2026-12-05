import unittest
from collectors.official_roster_probe import official_email,parse_page
from collectors.identity_evidence import key,compare,candidates

class NetaInspiredTests(unittest.TestCase):
    def test_email(self):
        self.assertEqual(official_email(["private@example.org","A[at]mpls[dot]sansad[dot]in"]),"a@mpls.sansad.in")
        self.assertIsNone(official_email("a@evilsansad.in"))
    def test_page(self):
        data={"membersDtoList":[{"mpsno":1,"mpFirstLastName":"Fixture","email":"a@mpls.sansad.in","homeAddress":"private"}],"metaDatasDto":{"totalPages":1}}
        rows,pages=parse_page(data,"LS",18,"https://sansad.in/api_ls/member","2026-12-05","x")
        self.assertEqual(pages,1)
        self.assertNotIn("homeAddress",rows[0])
        self.assertEqual(rows[0]["source_member_id"],"1")
        self.assertIsNone(rows[0]["person_id"])
    def test_bad_page(self):
        with self.assertRaises(ValueError): parse_page({},"RS",None,"u","d","h")
    def test_name(self):
        self.assertEqual(key("Shri Example Kumar"),key("Kumar Example"))
        self.assertNotEqual(key("Md Example"),key("Example"))
        self.assertNotEqual(key("राम"),key("रम"))
    def test_evidence(self):
        a={"name":"Example","state":"X","constituency":"Y","house":"LS"}
        self.assertEqual(compare(a,a)["review_priority"],"strong_candidate")
        self.assertEqual(compare(a,{"name":"Example"})["review_priority"],"review")
    def test_rejected(self):
        a={"name":"Example","state":"X","house":"LS","namespace":"official","source_member_id":"1","profile_url":"https://example.org"}
        b={"name":"Example","state":"X","house":"LS","person_id":"p"}
        self.assertEqual(len(candidates([a],[b])),1)
        self.assertEqual(candidates([a],[b],[("official","1","p")]),[])
