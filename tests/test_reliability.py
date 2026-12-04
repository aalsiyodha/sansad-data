import json, unittest
from unittest.mock import patch
from urllib.parse import urlparse,parse_qs
from collectors.official_roster import retrieve
from collectors.normalize import normalize
from test_normalize import fixture
def rows(n=539):
    return [dict(mpsno=i+1,firstName='Person '+str(i),stateName='Delhi',partySname='P',constituencyName='Seat '+str(i)) for i in range(n)]
def loader(index=0,unpaged=False,repeat=False):
    data=rows()
    def load(url):
        p=int(parse_qs(urlparse(url).query)['page'][0])
        if unpaged: return json.dumps(data)
        k=max(0,p-index)
        if repeat: k=0
        return json.dumps({'records':data[k*100:(k+1)*100],'_metadata':{'totalElements':len(data)}})
    return load
class ReliabilityTests(unittest.TestCase):
    def test_zero_index(self): self.assertEqual(len(retrieve('LS',loader())),539)
    def test_one_index(self): self.assertEqual(len(retrieve('LS',loader(1))),539)
    def test_unpaged(self): self.assertEqual(len(retrieve('LS',loader(unpaged=True))),539)
    def test_repeat(self):
        with self.assertRaises(ValueError): retrieve('LS',loader(repeat=True))
    def test_rebuild(self):
        self.assertEqual(normalize(fixture(),{}),normalize(fixture(),{}))
