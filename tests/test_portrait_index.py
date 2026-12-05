import unittest
from collectors.portrait_index import references,validate,preferred_images,official_url
class PortraitTests(unittest.TestCase):
    def test_reference(self):
        p={"namespace":"knowmoreindia-ls-member-no","source_member_id":"1","portrait_url":"https://sansad.in/photo/1.jpg","source":"https://github.com/example/source","source_blob_sha":"a"*40}
        rows=validate(references([p],[],[]))
        self.assertEqual(rows,references([p],[],[]))
        self.assertIsNone(rows[0]["person_id"])
        self.assertIsNone(rows[0]["delivery_url"])
        self.assertEqual(preferred_images(rows,[],[]),{})
    def test_review(self):
        p={"namespace":"digital-sansad-rs-mpsno","source_member_id":"1","portrait_url":"https://sansad.in/photo/1.jpg","source_url":"https://sansad.in/api_rs/member"}
        people=[{"id":"p"}];links=[{"namespace":p["namespace"],"external_id":"1","person_id":"p","review_status":"verified","evidence_url":"https://sansad.in/","reviewed_by":"reviewer","reviewed_on":"2026-12-05"}]
        r=validate(references([p],people,links))
        self.assertEqual(r[0]["person_id"],"p")
        self.assertEqual(preferred_images(r,people,links),{"p":p["portrait_url"]})
    def test_url(self):
        self.assertEqual(official_url("https://sansad.in/getFile/dms/fetch/example?source=dsp2"),"https://sansad.in/getFile/dms/fetch/example?source=dsp2")
        for u in ("https://sansad.in.evil.test/x","http://sansad.in/x","https://sansad.in:8080/x","https://user@sansad.in/x","https://sansad.in/x?token=x"):
            self.assertIsNone(official_url(u))
