import unittest
from collectors.drift import compare
def rows():
    return [dict(house=h,name='Example',state='Delhi',party='P',constituency='Seat',person_id=h+str(i)) for h in ('LS','RS') for i in range(100)]
class DriftTests(unittest.TestCase):
    def test_unchanged(self):self.assertEqual(compare(rows(),rows()),[])
    def test_missing_house(self):self.assertTrue(any(x['metric']=='missing_partition' for x in compare(rows(),rows()[:100])))
    def test_count(self):self.assertTrue(any(x['metric']=='count' for x in compare(rows(),rows()[20:])))
    def test_nulls(self):
        a=rows();b=rows()
        for r in b[:3]:r['party']=''
        self.assertTrue(any(x['metric']=='missing_party' for x in compare(a,b)))
    def test_duplicate(self):
        b=rows();b[1]['person_id']=b[0]['person_id']
        self.assertTrue(any(x['metric']=='duplicate_ids' for x in compare(rows(),b)))
    def test_rs_no_constituency(self):
        b=rows()
        for r in b[100:]:r['constituency']=None
        self.assertEqual(compare(rows(),b),[])
