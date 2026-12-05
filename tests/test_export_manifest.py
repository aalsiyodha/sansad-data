import copy,hashlib,tempfile,unittest
from pathlib import Path
from collectors.validate_export import validate

class ExportGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.release=self.root/'release';self.release.mkdir()
        self.file=self.release/'sample.csv';self.file.write_text('id,name\n1,Example\n')
        h='a'*64
        self.rights={'R1':{'source_id':'fixture','scope':'synthetic rows','source_sha256':h,'status':'approved'}}
        self.m={'manifest_version':'1.0','release_id':'fixture','lab_revision':'b'*40,'sources':[{'id':'fixture','url':'https://example.org/fixture','sha256':h,'rights_decision':'R1','scope':'synthetic rows'}],'artifacts':[{'path':'sample.csv','distribution':'release','format':'csv','bytes':self.file.stat().st_size,'sha256':hashlib.sha256(self.file.read_bytes()).hexdigest(),'rows':1,'schema_version':'0.1','source_ids':['fixture']}]}
    def check(self):return validate(self.m,self.root,self.release,self.rights)
    def test_release_asset(self):self.assertEqual(self.check(),1)
    def test_missing(self):
        self.file.unlink()
        with self.assertRaises(ValueError):self.check()
    def test_tampered(self):
        self.file.write_text('id,name\n2,Example\n')
        with self.assertRaises(ValueError):self.check()
    def test_rows(self):
        self.m['artifacts'][0]['rows']=2
        with self.assertRaises(ValueError):self.check()
    def test_approval(self):
        self.rights={}
        with self.assertRaises(ValueError):self.check()
    def test_scope(self):
        self.m['sources'][0]['scope']='different scope'
        with self.assertRaises(ValueError):self.check()
    def test_traversal(self):
        self.m['artifacts'][0]['path']='../sample.csv'
        with self.assertRaises(ValueError):self.check()
    def test_symlink(self):
        (self.release/'link.csv').symlink_to(self.file)
        self.m['artifacts'][0]['path']='link.csv'
        with self.assertRaises(ValueError):self.check()
    def test_duplicate(self):
        self.m['artifacts'].append(copy.deepcopy(self.m['artifacts'][0]))
        with self.assertRaises(ValueError):self.check()
    def test_unknown_source(self):
        self.m['artifacts'][0]['source_ids']=['other']
        with self.assertRaises(ValueError):self.check()
