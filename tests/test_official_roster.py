import unittest
from collectors.official_roster import project,shape
from collectors.reconcile_official import reconcile,label_key
from collectors.normalize import identity_key
class OfficialTests(unittest.TestCase):
    def test_allowlist(self):
        r=project(dict(mpsno=25,firstName='Azad Kirti',lastName='Jha',stateName='West Bengal',partySname='AITC',constituencyName='Bardhaman-Durgapur',personalPhone='private',email='private'), 'LS','https://sansad.in/api_ls/member')
        self.assertEqual(r['official_id'],'25')
        self.assertEqual(identity_key(r),'digital-sansad-ls-mpsno|25')
        self.assertNotIn('personalPhone',r)
        self.assertNotIn('email',r)
        self.assertEqual(r['emails'],[])
    def test_shape(self):
        self.assertEqual(shape({'content':[{}],'totalElements':1}),([{}],1))
        with self.assertRaises(ValueError): shape({'unexpected':1})
    def test_reconciliation(self):
        old=dict(house='LS',state='West Bengal',name='Shri Azad Kirti Jha',constituency='Bardhaman-Durgapur')
        new=dict(old,name='Azad Kirti Jha',official_id='25',official_namespace='digital-sansad-ls-mpsno')
        reg={label_key(old):'person:existing'}
        links,pending=reconcile([old],[new],reg)
        self.assertEqual(reg[identity_key(new)],'person:existing')
        self.assertEqual(len(links),1)
        self.assertFalse(pending)
    def test_ambiguous(self):
        old=dict(house='RS',state='Delhi',name='Shri Example',constituency='')
        new=dict(old,name='Example',official_id='25',official_namespace='digital-sansad-rs-mpsno')
        reg={label_key(old):'person:existing'}
        links,pending=reconcile([old,old],[new],reg)
        self.assertFalse(links)
        self.assertEqual(len(pending),1)
