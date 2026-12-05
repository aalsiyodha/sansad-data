import unittest
from collectors.apply_identity_decisions import apply
from collectors.build_identity_review_queue import build
class Decisions(unittest.TestCase):
    def test_review(self):
        p=[dict(id="p",name="Fixture")]
        q=build(p,[dict(namespace="a",external_id="1",person_id="p",source="https://example.org/a"),dict(namespace="b",external_id="2",person_id="p",source="https://example.org/b")])
        self.assertTrue(all(r["cross_namespace_review"] for r in q))
        d=dict(namespace="a",external_id="1",person_id="p",decision="accept",reason="fixture",reviewed_by="fixture",reviewed_on="2026-01-01",evidence_urls=["https://example.org/a","https://example.net/b"])
        r=apply(p,[],q,[d])
        self.assertEqual(r[0]["review_status"],"verified")
        self.assertEqual(apply(p,r,q,[d]),r)
        with self.assertRaises(ValueError): apply(p,[],q,[dict(d,evidence_urls=[])])
