"""Offline deterministic test executor. No native model or network invocation."""
import copy,hashlib,importlib.util,json,shutil,subprocess,sys,tempfile,unittest,uuid
from pathlib import Path
TEMPLATE=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location('controller',TEMPLATE/'controller.py');C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
class T(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name).resolve()/'新 工作台';shutil.copytree(TEMPLATE,self.root,ignore=shutil.ignore_patterns('runs','__pycache__'));(self.root/'runs').mkdir();self.ev=self.root/'qa'/'temporary-evidence';self.ev.mkdir();self.count=0
        p=json.loads((self.root/'project.json').read_text());p['runtime_binding']['selected']='offline-test';(self.root/'project.json').write_text(json.dumps(p));b={'schema':'workbench-runtime-bindings/1','project_id':'workbench','adapter':'offline-test','roles':{k:{'actor':'offline:'+k} for k in ('coordinator','producer','verifier')}};(self.root/'runtime-bindings.json').write_text(json.dumps(b))
        self.req={'schema':'workbench-request/1','project_id':'workbench','job_id':'qa-offline','revision':'first','owner_request_ref':'OFFLINE_SYNTHETIC_ONLY','requirement':'Offline fixture: count the distinct tokens red blue red; verify exactly two.','targets':['deliver_local'],'allowed_nodes':['intake','produce','verify','deliver_local'],'output_scope':{'intake':['brief.md'],'produce':['result.md'],'verify':['verification.md'],'deliver_local':['delivery.md']},'runtime_adapter':'offline-test','input_refs':[]}
        self.r=self.put(self.req);self.run=Path(self.cli('init','--request',str(self.r))['run'])
    def tearDown(self):self.tmp.cleanup()
    def put(self,d):
        self.count+=1;p=self.ev/f'{self.count}.json';p.write_text(json.dumps(d));return p
    def cli(self,*args,ok=True):
        x=subprocess.run([sys.executable,'-I','-B','controller.py',*args],cwd=self.root,capture_output=True,text=True);self.assertEqual(x.returncode,0 if ok else 2,x.stdout+x.stderr);return json.loads(x.stdout) if ok else x.stdout
    def act(self,expected):
        a=self.cli('status','--run',str(self.run));self.assertEqual(a['next_node'],expected);v=self.cli('prepare','--run',str(self.run));p=json.loads(Path(v['packet']).read_text());op=p['operation_id'];ad={'adapter':'offline-test','operation_id':op,'actor':'offline:'+p['role'],'status':'admitted'};ae=self.put(ad);self.cli('admit','--run',str(self.run),'--evidence',str(ae));self.cli('admit','--run',str(self.run),'--evidence',str(ae))
        return p
    def output(self,p):
        d=self.root/p['output_root'];k=p['node_id'];ins=[(self.root/x['path']).read_text() for x in p['inputs']]
        if k=='intake':text=p['requirement']+'\n'
        elif k=='produce':self.assertIn('red blue red',ins[-1]);text=str(len(set(ins[-1].split('tokens ')[1].split(';')[0].split())))+'\n'
        elif k=='verify':self.assertEqual(ins[-1],'2\n');text='Verified actual distinct count: 2\n'
        else:self.assertIn('Verified actual',ins[-1]);text='Local offline deliverable: count 2; not native or business acceptance.\n'
        f=d/p['outputs'][0]['path'];f.write_text(text);return {'adapter':'offline-test','operation_id':p['operation_id'],'actor':'offline:'+p['role'],'status':'completed','artifacts':[C.file_ref(self.root,f)]}
    def finish(self,p):
        e=self.output(p);ep=self.put(e);out=self.cli('complete','--run',str(self.run),'--evidence',str(ep));self.assertEqual(self.cli('complete','--run',str(self.run),'--evidence',str(ep))['status'],'ALREADY_COMPLETED_VERIFIED');return out,e
    def test_real_cli_complete_event_chain(self):
        result=None
        for k in self.req['allowed_nodes']:result,_=self.finish(self.act(k))
        self.assertEqual(result['status'],'COMPLETE_LOCAL_CANDIDATE');self.assertEqual(self.cli('verify','--run',str(self.run))['completed_nodes'],self.req['allowed_nodes']);self.assertIn('count 2',(self.run/'deliver_local/staging/delivery.md').read_text());events=[]
        for k in self.req['allowed_nodes']:
            n=self.run/k
            for name in ('intent','admission','receipt'):events.append(json.loads((n/(name+'.json')).read_text()))
        self.assertEqual(len({x['event_id'] for x in events}),12);self.assertEqual(len([x for x in events if x['event_type']=='node_completed']),4);self.assertTrue(all(x.get('native_execution',{}).get('source','OFFLINE_DETERMINISTIC_TEST_NOT_NATIVE')=='OFFLINE_DETERMINISTIC_TEST_NOT_NATIVE' for x in events));print('OFFLINE_E2E: actual local output count=2; 4 stages / 3 roles, 12 immutable events, zero native calls; receipt SHA',C.sha(self.run/'deliver_local/receipt.json'))
    def test_unknown_intent_no_duplicate(self):
        self.cli('prepare','--run',str(self.run));self.assertEqual(self.cli('status','--run',str(self.run))['status'],'HOLD_UNKNOWN_INTENT_DO_NOT_RESEND');self.cli('prepare','--run',str(self.run),ok=False)
    def test_missing_file_and_conflict(self):
        p=self.act('intake');e={'adapter':'offline-test','operation_id':p['operation_id'],'actor':'offline:coordinator','status':'completed','artifacts':[]};self.cli('complete','--run',str(self.run),'--evidence',str(self.put(e)),ok=False);self.finish(p);(self.run/'intake/staging/brief.md').write_text('changed');self.cli('verify','--run',str(self.run),ok=False)
    def test_conflicting_admission(self):
        p=self.act('intake');e={'adapter':'offline-test','operation_id':'wrong','actor':'offline:coordinator','status':'admitted'};self.cli('admit','--run',str(self.run),'--evidence',str(self.put(e)),ok=False)
    def test_graph_change(self):
        w=json.loads((self.root/'workflow.json').read_text());w['nodes'][1]['requires']=[];(self.root/'workflow.json').write_text(json.dumps(w));self.cli('status','--run',str(self.run),ok=False)
    def test_symlink_artifact(self):
        p=self.act('intake');d=self.root/p['output_root'];(d/'brief.md').symlink_to(self.root/'project.json');e={'adapter':'offline-test','operation_id':p['operation_id'],'actor':'offline:coordinator','status':'completed','artifacts':[]};self.cli('complete','--run',str(self.run),'--evidence',str(self.put(e)),ok=False)
    def test_unsafe_request_and_no_parallel_revision(self):
        q=copy.deepcopy(self.req);q['revision']='next';q['input_refs']=[{'path':'../outside','sha256':'x','bytes':0}];self.cli('init','--request',str(self.put(q)),ok=False);q['supersedes']={'revision':'first','reason':'offline rerun'};self.cli('init','--request',str(self.put(q)),ok=False)
    def test_actual_graph_dependency_recompiled(self):
        shutil.rmtree(self.run);w=json.loads((self.root/'workflow.json').read_text());w['nodes'][2]['requires']=['intake'];w['nodes'][3]['requires']=['produce','verify'];w['nodes'][1],w['nodes'][2]=w['nodes'][2],w['nodes'][1];(self.root/'workflow.json').write_text(json.dumps(w));self.run=Path(self.cli('init','--request',str(self.r))['run']);self.finish(self.act('intake'));self.assertEqual(self.cli('status','--run',str(self.run))['next_node'],'verify')
        # New isolated copy of run state (test only, no real effects), same
        # original requirement; changed prerequisite makes produce first.
        shutil.rmtree(self.run);w['nodes'][1]['requires']=['produce'];(self.root/'workflow.json').write_text(json.dumps(w));self.run=Path(self.cli('init','--request',str(self.r))['run']);self.finish(self.act('intake'));self.assertEqual(self.cli('status','--run',str(self.run))['next_node'],'produce');self.finish(self.act('produce'));self.assertEqual(self.cli('status','--run',str(self.run))['next_node'],'verify')
    def test_rework_preserves_prior(self):
        for k in self.req['allowed_nodes']:self.finish(self.act(k))
        before=C.sha(self.run/'deliver_local/receipt.json');q=copy.deepcopy(self.req);q['revision']='second';q['supersedes']={'revision':'first','reason':'explicit offline rework'};out=self.cli('init','--request',str(self.put(q)));self.assertNotEqual(out['run'],str(self.run));self.assertEqual(C.sha(self.run/'deliver_local/receipt.json'),before)
    def test_independent_gate_unavailable_without_protected_adapter(self):
        shutil.rmtree(self.run);w=json.loads((self.root/'workflow.json').read_text());w['nodes'][0]['gate']='independent_review';(self.root/'workflow.json').write_text(json.dumps(w));self.run=Path(self.cli('init','--request',str(self.r))['run']);self.cli('prepare','--run',str(self.run),ok=False)
    def test_native_readback_validator_synthetic(self):
        sid=str(uuid.uuid4());tid=str(uuid.uuid4());packet={'runtime_adapter':'codex-desktop','operation_id':'synthetic','binding':{'thread_id':sid,'host_id':'local'},'coordinator_local':False,'output_mode':'text-return','output_root':'runs/synthetic/revision/node/staging','outputs':[{'path':'稿件.md'}]};ad={'adapter':'codex-desktop','operation_id':'synthetic','native':{'threadId':sid,'turnId':tid}};v={'thread':{'id':sid,'hostId':'local','cwd':str(self.root),'status':{'type':'idle'}},'turns':[{'id':tid,'status':'completed','error':None,'durationMs':2000000,'items':[{'id':'inspect','type':'commandExecution','status':'completed','exitCode':0,'cwd':str(self.root),'command':C.inspect_command(self.root,self.root/'runs/synthetic/revision/node/packet.json')},{'id':'final','type':'agentMessage','phase':'final_answer','text':'## 稿件\n'+'完整'*15000+'\n'+C.END}]}]};e={'adapter':'codex-desktop','operation_id':'synthetic','readback':v,'confirmation':copy.deepcopy(v)};files,n=C.verify_adapter_completion(self.root,packet,ad,e);self.assertGreater(len(files['稿件.md']),12000);self.assertEqual(n['turn_id'],tid);self.assertEqual(n['duration_ms'],2000000);e['confirmation']['turns'][0]['items'][-1]['text']='changed';self.assertRaises(C.Hold,C.verify_adapter_completion,self.root,packet,ad,e)
    def test_explicit_cli_jsonl_shape_synthetic(self):
        sid=str(uuid.uuid4());packet={'runtime_adapter':'codex-cli','operation_id':'synthetic','binding':{'actor':'fixture','session_id':sid},'coordinator_local':False,'output_mode':'text-return','output_root':'runs/synthetic/revision/node/staging','outputs':[{'path':'result.md'}]};start={'type':'thread.started','thread_id':sid};ad={'adapter':'codex-cli','operation_id':'synthetic','thread_started':start};C.verify_admission(packet,ad);e={'adapter':'codex-cli','operation_id':'synthetic','exit_code':0,'events':[start,{'type':'turn.started'},{'type':'item.completed','item':{'type':'command_execution','exit_code':0,'command':C.inspect_command(self.root,self.root/'runs/synthetic/revision/node/packet.json')}},{'type':'item.completed','item':{'type':'agent_message','text':'## result\nactual synthetic\n'+C.END}},{'type':'turn.completed','usage':{'input_tokens':1}}]};f,n=C.verify_adapter_completion(self.root,packet,ad,e);self.assertEqual(n['session_id'],sid);self.assertIsNone(n['turn_id']);self.assertIn(b'synthetic',f['result.md'])
    def test_private_git_ignore(self):
        subprocess.run(['git','init','-q'],cwd=self.root,check=True,capture_output=True)
        for name in ('.local/runtime-bindings.json','local/actual.json','credentials/key.txt','assets/private/asset.png','assets/media/big.mp4','runs/test/private.json','assets/icon.png'):
            p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('synthetic')
        for name in ('.local/runtime-bindings.json','local/actual.json','credentials/key.txt','assets/private/asset.png','assets/media/big.mp4','runs/test/private.json'):
            self.assertEqual(subprocess.run(['git','check-ignore','-q',name],cwd=self.root).returncode,0)
        self.assertEqual(subprocess.run(['git','check-ignore','-q','assets/icon.png'],cwd=self.root).returncode,1)
if __name__=='__main__':unittest.main(verbosity=2)
