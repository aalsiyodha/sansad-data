import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]

class PublicationPolicyTests(unittest.TestCase):
    def test_attribution_inventory(self):
        m=json.loads((ROOT/"config/source-rights.json").read_text())
        credits=json.loads((ROOT/"config/source-attribution.json").read_text())
        self.assertTrue(all(set(r)=={"name","url"} for r in credits["projects"]))
        ids=[r["id"] for r in m["sources"]]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertTrue(all(r["publisher"] and r["url"].startswith("https://") and r["notes"] for r in m["sources"]))
        operational=json.loads((ROOT/"config/source-manifests.json").read_text())
        self.assertTrue({r["id"] for r in operational["sources"]}<=set(ids))
    def test_legacy_refresh_read_only(self):
        s=(ROOT/".github/workflows/refresh.yml").read_text()
        self.assertIn("contents: read",s)
        for command in ("git push","collectors/reconcile_official.py","collectors/promote_roster.py","contents: write"):
            self.assertNotIn(command,s)
    def test_legacy_imports_paused(self):
        self.assertNotIn("- run: python -m collectors.import_activity",(ROOT/".github/workflows/additional-data.yml").read_text())
        self.assertNotIn("run: python -m collectors.contacts",(ROOT/".github/workflows/enrichment.yml").read_text())
    def test_main_write_workflows(self):
        for name in ("additional-data","enrichment","interop"):
            s=(ROOT/".github/workflows"/(name+".yml")).read_text()
            self.assertIn("if: github.ref == 'refs/heads/main'",s)
            self.assertIn("group: sansad-data-publication",s)
