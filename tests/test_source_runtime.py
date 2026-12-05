import json
import tempfile
import unittest
from unittest.mock import patch
from collectors.source_runtime import Store,check_url
from collectors.official_roster_probe import _acquire

class RuntimeTests(unittest.TestCase):
    def test_capture_replay_and_quarantine(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d)
            def fetcher(url,rules):return b'{"value":1}'
            def runner(read):
                raw,stamp=read("https://sansad.in/api_ls/member")
                return [{"value":json.loads(raw)["value"],"date":stamp}]
            try:
                rid,rows=s.start("digital-sansad-ls","fixture",{},runner,fetcher)
                self.assertEqual(s.replay(rid,runner),(rows,True))
                s.start("digital-sansad-ls","fixture",{},runner,fetcher)
                self.assertEqual(s.db.execute("SELECT COUNT(*) FROM blob").fetchone()[0],1)
                def bad(read):
                    read("https://sansad.in/api_ls/member")
                    raise ValueError("schema drift")
                with self.assertRaises(ValueError):s.start("digital-sansad-ls","fixture",{},bad,fetcher)
                self.assertEqual(s.state("digital-sansad-ls")[0],"quarantined")
                with self.assertRaises(RuntimeError):s.start("digital-sansad-ls","fixture",{},runner,fetcher)
                s.change("digital-sansad-ls","resume","reviewer","verified schema")
                s.db.execute("UPDATE blob SET body=?",(b"corrupt",));s.db.commit()
                with self.assertRaises(ValueError):s.replay(rid,runner)
            finally:s.close()
            s=Store(d)
            try:self.assertEqual(s.state("digital-sansad-ls")[0],"active")
            finally:s.close()
    def test_git_quarantine(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d)
            try:
                with patch("collectors.source_runtime.git_controls",return_value={"digital-sansad-ls":{"status":"quarantined"}}):
                    self.assertTrue(s.blocked("digital-sansad-ls"))
            finally:s.close()
    def test_origin(self):
        m={"runtime":{"allowed_hosts":["sansad.in"]}}
        for url in ("http://sansad.in","https://evil.example","https://sansad.in/?token=x"):
            with self.assertRaises(ValueError):check_url(url,m)
    def test_real_parser_replay(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d)
            raw=json.dumps({"membersDtoList":[{"mpsno":1,"mpFirstLastName":"Fixture"}],"metaDatasDto":{"totalPages":1}}).encode()
            try:
                rid,rows=s.start("digital-sansad-ls","historical-fixture",{"house":"LS","term":1,"sitting":False,"locale":"en"},_acquire,lambda u,r:raw)
                self.assertEqual(s.replay(rid,_acquire),(rows,True))
            finally:s.close()
