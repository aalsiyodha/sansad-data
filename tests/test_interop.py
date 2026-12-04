import unittest
from collectors.build_interop import norm,name,state,index
class InteropTests(unittest.TestCase):
    def test_titles_and_order(self):
        self.assertEqual(name("Adv Dean Kuriakose"),name("Kuriakose Dean"))
    def test_ambiguity_preserved(self):
        self.assertEqual(len(index([{"name":"A"},{"name":"A"}],lambda r:r["name"])["A"]),2)
    def test_state_alias(self):
        self.assertEqual(state("Jammu & Kashmir"),state("Jammu and Kashmir"))
