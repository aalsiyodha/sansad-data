import unittest
from collectors.export_standards import project,validate
class StandardsTest(unittest.TestCase):
    def test_observation_not_term(self):
        t,p=project({'people':[{'id':'p','name':'Test','identifiers':[]}],'parties':[{'id':'party','label':'Party'}],'constituencies':[{'id':'s','name':'Seat'}],'membership-observations':[{'id':'m','person_id':'p','house':'LS','constituency_id':'s','party_id':'party','observed_on':'2026-12-03','status':'unverified','provenance':{}}]})
        self.assertNotIn('start_date',t['memberships'][0])
        self.assertEqual(t['memberships'][0]['post_id'],'post:s')
        self.assertEqual(p[0]['party_id'],'party')
        t['memberships'][0]['person_id']='missing'
        with self.assertRaises(ValueError): validate(t)
