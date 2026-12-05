import unittest
from collectors.enrichment_source_probe import inspect_sanctions,inspect_ogd,inspect_bio
from collectors.ogd_discovery import discover
class SecondarySources(unittest.TestCase):
    def test_ftm(self):
        raw=b'{"id":"p","schema":"Person","properties":{"name":["Example"]}}\n'
        self.assertEqual(inspect_sanctions(raw)["entity_counts"],{"Person":1})
        self.assertNotIn("Example",str(inspect_sanctions(raw)))
        with self.assertRaises(ValueError):inspect_sanctions(raw+raw)
    def test_ogd(self):
        self.assertEqual(inspect_ogd(b'{"total":1,"records":[{}]}')["sample_records"],1)
        with self.assertRaises(ValueError):inspect_ogd(b'{}')
    def test_pin(self):
        with self.assertRaises(ValueError):inspect_bio(b"fake","loksabha_2014.csv")
    def test_discovery(self):
        rows=discover([{"resource_id":"12345678-1234-1234-1234-123456789abc","title":"MPLADS spending"},{"resource_id":"x","title":"Election"}])
        self.assertEqual(len(rows),1)
        self.assertFalse(rows[0]["published"])
