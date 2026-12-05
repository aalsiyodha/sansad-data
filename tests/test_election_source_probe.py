import gzip
import hashlib
import unittest
from collectors.election_source_probe import inspect

class ElectionProbeTests(unittest.TestCase):
    def test_pinned_csv(self):
        raw=b"Year,Candidate,pid\n2024,Example,A1\n2024,NOTA,\n"
        p={"id":"fixture","url":"https://example.org/fixture","blob":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),"gzip":False,"year":"Year","name":"Candidate"}
        r=inspect(raw,p)[0]
        self.assertEqual(r["source_rows"],2)
        self.assertEqual(r["rows_with_reported_pid"],1)
        self.assertFalse(r["published"])
        with self.assertRaises(ValueError):inspect(raw+b"x",p)
        gz=gzip.compress(raw)
        p.update(gzip=True,blob=hashlib.sha1(b"blob "+str(len(gz)).encode()+b"\0"+gz).hexdigest())
        self.assertEqual(inspect(gz,p)[0]["source_rows"],2)
