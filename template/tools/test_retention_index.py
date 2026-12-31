"""Generic isolated retention/index cases; no real user files or business effects."""
import copy,json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
TOOL=Path(__file__).resolve().with_name('asset_index.py')
class Retention(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name)
  self.a=self.p/'original';self.a.mkdir();(self.a/'records').mkdir()
  (self.a/'records'/'brief.md').write_text('Generic illustrative requirement',encoding='utf-8')
  (self.a/'records'/'receipt.json').write_text('{"state":"candidate_only"}',encoding='utf-8')
  self.req={'project_id':'P','requirement_id':'REQ','index_revision':'I1','roots':{'project':{'hint':'logical local root'}},'assets':[
   {'asset_id':'brief','asset_version':'V1','root_id':'project','relative_path':'records/brief.md','kind':'markdown','workflow_node':'plan','source':{'role_id':'writer','job_id':'JOB','run_revision':'R1','evidence_class':'candidate','receipt_asset_id':'receipt'},'status':'produced_unaccepted'},
   {'asset_id':'receipt','asset_version':'V1','root_id':'project','relative_path':'records/receipt.json','kind':'receipt-metadata','workflow_node':'plan','source':{'role_id':'coordinator','job_id':'JOB','run_revision':'R1','evidence_class':'candidate'},'status':'produced_unaccepted'}]}
 def tearDown(self):self.tmp.cleanup()
 def call(self,action,obj,root=None,ok=True):
  q=self.p/'request.json';q.write_text(json.dumps(obj),encoding='utf-8')
  r=subprocess.run([sys.executable,'-I','-B',str(TOOL),action,str(q),'--root','project='+str(root or self.a)],capture_output=True)
  self.assertEqual(r.returncode==0,ok,r.stderr.decode());return r.stdout
 def test_actual_build_verify_idempotence_and_no_physical_root(self):
  b=self.call('build',self.req);idx=json.loads(b)
  self.assertEqual(idx['schema'],'ai-native-asset-index/1');self.assertEqual(idx['assets'][0]['source']['role_id'],'writer')
  self.assertEqual(b,self.call('build',self.req));self.assertEqual(b,self.call('verify',idx))
  self.assertNotIn(str(self.a).encode(),b)
  snap=self.p/'I1.json'
  with snap.open('xb') as f:f.write(b)
  with self.assertRaises(FileExistsError):snap.open('xb')
  self.assertEqual(snap.read_bytes(),b)
 def test_optional_archive_relocation_and_tamper(self):
  idx=json.loads(self.call('build',self.req));archive=self.p/'archive';shutil.copytree(self.a,archive)
  self.assertEqual(json.loads(self.call('verify',idx,archive)),idx)
  self.assertTrue((self.a/'records'/'brief.md').exists())
  (archive/'records'/'brief.md').write_text('changed')
  self.call('verify',idx,archive,ok=False)
  self.assertTrue((self.a/'records'/'brief.md').exists())
 def test_immutable_version_and_changed_bytes(self):
  old=self.call('build',self.req);idx=json.loads(old)
  (self.a/'records'/'brief.md').write_text('new requirement revision')
  self.call('verify',idx,ok=False)
  q=copy.deepcopy(self.req);q['index_revision']='I2';q['assets'][0]['asset_version']='V2'
  new=self.call('build',q);self.assertNotEqual(old,new);self.assertEqual(json.loads(old)['index_revision'],'I1');self.assertEqual(json.loads(new)['assets'][0]['asset_version'],'V2')
 def test_wrong_sha_size_duplicate_unsafe_and_missing(self):
  idx=json.loads(self.call('build',self.req))
  for k,val in [('sha256','0'*64),('bytes',999999)]:
   q=copy.deepcopy(idx);q['assets'][0][k]=val;self.call('verify',q,ok=False)
  q=copy.deepcopy(self.req);q['assets'].append(q['assets'][0]);self.call('build',q,ok=False)
  (self.a/'records'/'link.md').symlink_to(self.a/'records'/'brief.md')
  for path in ('../outside','/etc/passwd','records/link.md','records/absent.md'):
   q=copy.deepcopy(self.req);q['assets'][0]['relative_path']=path;self.call('build',q,ok=False)
  self.call('verify',idx,self.p/'not-mounted-archive',ok=False)
if __name__=='__main__':unittest.main(verbosity=2)
