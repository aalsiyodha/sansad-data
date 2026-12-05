import unittest
from collectors.build_profile_view import build

class ProfileViewTests(unittest.TestCase):
    def setUp(self):
        self.people=[{"id":"a","name":"Same"},{"id":"b","name":"Same"}]
        self.profiles=[{"namespace":"n","source_member_id":"1","name":"Same"}]
        self.terms=[{"namespace":"n","source_member_id":"1","term":14}]
        self.c={"namespace":"n","external_id":"1","person_id":"a","status":"provisional_exact_multi_field"}
    def test_no_silent_merge(self):
        r=build(self.people,[],self.profiles,self.terms,[self.c])
        self.assertEqual(r["quality"]["verified_links"],0)
        self.assertEqual(r["profiles"][0]["candidate_source_profiles"][0]["source_member_id"],"1")
        self.assertNotIn("reported_terms",r["profiles"][0])
    def test_ambiguous_link(self):
        r=build(self.people,[],self.profiles,self.terms,[self.c,dict(self.c,person_id="b")])
        self.assertEqual(r["quality"]["unambiguous_candidate_links"],0)
        self.assertEqual(r["source_profiles"][0]["candidate_person_ids"],["a","b"])
    def test_orphan_term(self):
        with self.assertRaises(ValueError):
            build(self.people,[],self.profiles,[dict(self.terms[0],source_member_id="2")],[])
    def test_duplicate_person(self):
        with self.assertRaises(ValueError):
            build(self.people+self.people,[],self.profiles,self.terms,[])
    def test_no_candidate_without_evidence(self):
        r=build(self.people,[],self.profiles,self.terms,[])
        self.assertEqual(r["quality"]["unambiguous_candidate_links"],0)
    def test_two_source_ids_one_person(self):
        p2=dict(self.profiles[0],source_member_id="2")
        r=build(self.people,[],self.profiles+[p2],self.terms,[self.c,dict(self.c,external_id="2")])
        self.assertEqual(r["quality"]["unambiguous_candidate_links"],0)

if __name__=="__main__":
    unittest.main()
