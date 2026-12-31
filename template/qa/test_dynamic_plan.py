"""AI Native 4.3 deterministic dynamic-plan and immutable real local file tests.
All task data is generated inside temporary isolated copies. No model/native call.
"""
import copy,importlib.util,json,pathlib,shutil,subprocess,sys,tempfile,unittest
T=pathlib.Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location("controller_dynamic_qa",T/"controller.py");C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)

class DynamicPlanTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name).resolve()/"空白动态工作台"
        shutil.copytree(T,self.root,ignore=shutil.ignore_patterns(".local","runs","__pycache__"));(self.root/"runs").mkdir()
        self.local=self.root/".local";self.local.mkdir();self.count=0
        p=C.read(self.root/"project.json");p["runtime_binding"]["selected"]="offline-test";(self.root/"project.json").write_text(json.dumps(p))
        b={"schema":"workbench-runtime-bindings/1","project_id":"workbench","adapter":"offline-test","roles":{k:{"actor":"offline:"+k} for k in ("coordinator","producer","verifier")}};(self.root/"runtime-bindings.json").write_text(json.dumps(b))
        source=self.local/"source.txt";source.write_text("MiXeD token\n");self.source=C.file_ref(self.root,source)
        req=self.local/"owner-request.txt";req.write_text("Offline engineering test only: create upper/lower artifacts and verify each before returning locally. Either order is allowed.");self.owner=C.file_ref(self.root,req)
        choice=self.local/"owner-choice.txt";choice.write_text("Offline test selection: option reverse.");self.choice=C.file_ref(self.root,choice)
        change=self.local/"owner-change.txt";change.write_text("Offline test change: switch the order of the unfinished stages only; retain completed scope.");self.change=C.file_ref(self.root,change)
    def tearDown(self):self.tmp.cleanup()
    def put(self,obj):
        self.count+=1;p=self.local/("fixture-"+str(self.count)+".json");p.write_text(json.dumps(obj));return p
    def cli(self,*args,ok=True):
        c=subprocess.run([sys.executable,"-I","-B","controller.py",*map(str,args)],cwd=self.root,text=True,capture_output=True)
        self.assertEqual(c.returncode,0 if ok else 2,c.stdout+c.stderr)
        return json.loads(c.stdout) if ok else c.stdout
    def port(self,node,port):return {"node":node,"port":port}
    def node(self,id,cap,role,goal,requires,inputs,output_port):
        return {"id":id,"capability":cap,"role":role,"goal":goal,"requires":requires,"inputs":inputs,"outputs":{output_port:{"artifact_id":"artifact-"+id,"path":id+".md","kind":"utf8-text"}},"output_mode":"text-return"}
    def option(self,reverse=False):
        s=self.node("scope","scope","coordinator","Record offline test scope",[],{},"scope")
        upper=self.node("upper","produce","producer","Convert source to uppercase",["scope"]+(["lower"] if reverse else []),{"scope":self.port("scope","scope"),"source":{"external_id":"source"}},"result")
        lower=self.node("lower","produce","producer","Convert source to lowercase",["scope"]+([] if reverse else ["upper"]),{"scope":self.port("scope","scope"),"source":{"external_id":"source"}},"result")
        a=self.node("verify-upper","verify","verifier","Verify uppercase",["scope","upper"],{"scope":self.port("scope","scope"),"work":self.port("upper","result")},"report")
        b=self.node("verify-lower","verify","verifier","Verify lowercase",["scope","lower"],{"scope":self.port("scope","scope"),"work":self.port("lower","result")},"report")
        c=self.node("deliver-upper","deliver_local","coordinator","Return reviewed uppercase locally",["scope","upper","verify-upper"],{"scope":self.port("scope","scope"),"work":self.port("upper","result"),"verification":self.port("verify-upper","report")},"delivery")
        d=self.node("deliver-lower","deliver_local","coordinator","Return reviewed lowercase locally",["scope","lower","verify-lower"],{"scope":self.port("scope","scope"),"work":self.port("lower","result"),"verification":self.port("verify-lower","report")},"delivery")
        return {"id":"reverse" if reverse else "forward","title":"lower then upper" if reverse else "upper then lower","summary":"Both artifacts and same-artifact evidence required","targets":["deliver-upper","deliver-lower"],"instances":[s,upper,lower,a,b,c,d]}
    def proposal(self,reverse=False,choice=False,revision="first",job="dynamic-offline"):
        return {"schema":"workbench-dynamic-proposal/1","project_id":"workbench","job_id":job,"revision":revision,"owner_request_ref":self.owner,"requirement":"Offline deterministic uppercase/lowercase local test; no native or business acceptance.","runtime_adapter":"offline-test","decision_mode":"CHOICE_REQUIRED" if choice else "DIRECT","external_inputs":[{"id":"source","type":"source-material","ref":self.source}],"options":[self.option(),self.option(True)] if choice else [self.option(reverse)]}
    def selected(self,p,option="reverse"):
        return {"schema":"workbench-plan-selection/1","project_id":p["project_id"],"job_id":p["job_id"],"revision":p["revision"],"option_id":option,"owner_response_ref":self.choice}
    def compile(self,p,selection=None,ok=True):
        args=["plan-compile","--proposal",self.put(p)]
        if selection:args+=["--selection",self.put(selection)]
        return self.cli(*args,ok=ok)
    def init(self,p,selection=None):
        x=self.compile(p,selection);return pathlib.Path(self.cli("init","--request",x["controller_request"])["run"])
    def act(self,run,expected):
        state=self.cli("status","--run",run);self.assertEqual(state["next_node"],expected)
        a=self.cli("prepare","--run",run);p=C.read(pathlib.Path(a["packet"]));self.assertEqual(p["node_id"],expected);self.assertIn("task_contract",p)
        ad={"adapter":"offline-test","operation_id":p["operation_id"],"actor":"offline:"+p["role"],"status":"admitted"}
        self.cli("admit","--run",run,"--evidence",self.put(ad))
        vals={pathlib.Path(x["path"]).name:(self.root/x["path"]).read_text() for x in p["inputs"]}
        if expected=="scope":self.assertIn("owner-request.txt",vals);txt=vals["owner-request.txt"]
        elif expected in ("upper","lower"):
            self.assertEqual(set(vals),{"scope.md","source.txt"});txt=vals["source.txt"].upper() if expected=="upper" else vals["source.txt"].lower()
        elif expected.startswith("verify-"):
            name=expected.split("-",1)[1];self.assertEqual(set(vals),{"scope.md",name+".md"});txt=vals[name+".md"];self.assertEqual(txt,txt.upper() if name=="upper" else txt.lower());txt="VERIFIED "+name+" "+txt
        else:
            name=expected.split("-",1)[1];self.assertEqual(set(vals),{"scope.md",name+".md","verify-"+name+".md"});self.assertEqual(vals["verify-"+name+".md"],"VERIFIED "+name+" "+vals[name+".md"]);txt=vals[name+".md"]
        out=self.root/p["output_root"]/p["outputs"][0]["path"];out.write_text(txt)
        e={"adapter":"offline-test","operation_id":p["operation_id"],"actor":"offline:"+p["role"],"status":"completed","artifacts":[C.file_ref(self.root,out)]};ep=self.put(e);r=self.cli("complete","--run",run,"--evidence",ep)
        self.assertEqual(self.cli("complete","--run",run,"--evidence",ep)["status"],"ALREADY_COMPLETED_VERIFIED");return r
    def finish(self,run):
        order=[]
        while True:
            s=self.cli("status","--run",run)
            if s["status"]=="COMPLETE_LOCAL_CANDIDATE":break
            self.assertEqual(s["status"],"READY");k=s["next_node"];order.append(k);self.act(run,k)
        self.assertEqual((run/"deliver-upper/staging/deliver-upper.md").read_text(),"MIXED TOKEN\n")
        self.assertEqual((run/"deliver-lower/staging/deliver-lower.md").read_text(),"mixed token\n")
        self.assertEqual(len(order),7);self.assertEqual(len(set(order)),7)
        self.assertEqual(self.cli("verify","--run",run)["status"],"COMPLETE_LOCAL_CANDIDATE")
        return order
    def test_two_actual_different_task_plans(self):
        a=self.init(self.proposal(job="forward"));ao=self.finish(a)
        p=self.proposal(choice=True,job="reverse");b=self.init(p,self.selected(p));bo=self.finish(b)
        self.assertLess(ao.index("upper"),ao.index("lower"))
        self.assertLess(bo.index("lower"),bo.index("upper"))
        self.assertNotEqual(ao,bo)
        self.assertEqual(len(list(a.rglob("receipt.json"))),7);self.assertEqual(len(list(b.rglob("receipt.json"))),7)
        print("DYNAMIC_OFFLINE_E2E: two selected actual projections, distinct production order, 14 receipt-backed nodes, same verified uppercase/lowercase files; zero native calls")
    def test_choice_requires_actual_selection(self):
        p=self.proposal(choice=True)
        self.assertEqual(self.cli("plan-options","--proposal",self.put(p))["status"],"HOLD_SELECTION_REQUIRED")
        self.assertIn("HOLD_SELECTION_REQUIRED",self.compile(p,ok=False))
        self.compile(p,self.selected(p,"unknown"),ok=False)
        s=self.selected(p);s["owner_response_ref"]=p["owner_request_ref"];self.compile(p,s,ok=False)
        p["decision_mode"]="DIRECT";self.compile(p,ok=False)
    def test_missing_approval_and_data_dependency(self):
        p=self.proposal();p["options"][0]["instances"][1]["inputs"].pop("scope");self.compile(p,ok=False)
        p=self.proposal();p["options"][0]["instances"][3]["requires"].remove("upper");self.compile(p,ok=False)
    def test_wrong_subject_verification(self):
        p=self.proposal();n=p["options"][0]["instances"][5];n["inputs"]["verification"]=self.port("verify-lower","report");n["requires"]=["scope","upper","verify-lower"];self.compile(p,ok=False)
    def test_cycle_duplicate_instance_and_logical_writer(self):
        p=self.proposal();p["options"][0]["instances"][1]["requires"].append("lower");self.compile(p,ok=False)
        p=self.proposal();p["options"][0]["instances"].append(copy.deepcopy(p["options"][0]["instances"][1]));self.compile(p,ok=False)
        p=self.proposal();p["options"][0]["instances"][2]["outputs"]["result"]["artifact_id"]="artifact-upper";self.compile(p,ok=False)
    def test_unknown_capability_role_and_write_escape(self):
        p=self.proposal();p["options"][0]["instances"][1]["capability"]="unknown";self.compile(p,ok=False)
        p=self.proposal();p["options"][0]["instances"][1]["role"]="coordinator";self.compile(p,ok=False)
        p=self.proposal();p["options"][0]["instances"][1]["outputs"]["result"]["path"]="../escape.md";self.compile(p,ok=False)
    def test_frozen_projection_or_requirement_drift(self):
        p=self.proposal();x=self.compile(p);w=pathlib.Path(x["workflow"]);obj=C.read(w);obj["nodes"][1]["requires"]=[];w.write_text(json.dumps(obj));self.cli("init","--request",x["controller_request"],ok=False)
        p=self.proposal(job="other");x=self.compile(p);q=C.read(pathlib.Path(x["controller_request"]));q["targets"]=["scope"];self.cli("init","--request",self.put(q),ok=False)
    def replan_proposal(self):
        p=self.proposal(reverse=True,revision="second")
        p["supersedes"]={"revision":"first","reason":"Only unfinished order changes","change_ref":self.change};return p
    def test_replan_changes_unfinished_order_fences_old_and_preserves_receipts(self):
        old=self.init(self.proposal());self.act(old,"scope")
        receipt=old/"scope/receipt.json";artifact=old/"scope/staging/scope.md";before=(C.sha(receipt),C.sha(artifact))
        p=self.replan_proposal();x=self.cli("plan-replan","--run",old,"--proposal",self.put(p))
        self.assertEqual(x["status"],"HOLD_REPLAN_ACTIVATION_NOT_IMPLEMENTED")
        self.assertEqual(x["retained_completed_nodes"],["scope"])
        self.assertTrue(x["prior_run_fenced"])
        w=C.read(pathlib.Path(x["workflow"]));self.assertIn("lower",w["nodes"][1]["requires"])
        self.assertEqual(C.read(pathlib.Path(x["plan_evidence"]))["retained_receipts"][0]["receipt_ref"]["sha256"],before[0])
        self.assertEqual((C.sha(receipt),C.sha(artifact)),before)
        self.assertEqual(self.cli("status","--run",old)["status"],"HOLD_REPLAN_ACTIVATION_NOT_IMPLEMENTED")
        self.cli("prepare","--run",old,ok=False)
        self.cli("init","--request",x["controller_request"],ok=False)
        self.assertFalse((old.parent/"second").exists())
    def test_replan_rejects_unknown_effect_or_changed_completed_node(self):
        old=self.init(self.proposal());self.cli("prepare","--run",old)
        self.cli("plan-replan","--run",old,"--proposal",self.put(self.replan_proposal()),ok=False)
        self.assertEqual(self.cli("status","--run",old)["status"],"HOLD_UNKNOWN_INTENT_DO_NOT_RESEND")
        self.assertFalse((old/"replan-hold.json").exists())
    def test_replan_completed_scope_change_and_source_changed_rejected(self):
        old=self.init(self.proposal());self.act(old,"scope")
        p=self.replan_proposal();p["options"][0]["instances"][0]["goal"]="replace completed scope";self.cli("plan-replan","--run",old,"--proposal",self.put(p),ok=False)
        self.assertFalse((old/"replan-hold.json").exists())
        p=self.replan_proposal();p["requirement"]="changed owner scope";self.cli("plan-replan","--run",old,"--proposal",self.put(p),ok=False)
    def test_unbound_clean_template_no_live_dispatch(self):
        p=C.read(T/"project.json");self.assertEqual(p["runtime_binding"]["selected"],"unbound")
        self.assertFalse((T/".local").exists());self.assertEqual([x.name for x in (T/"runs").iterdir()],[".gitkeep"])
        self.assertEqual(C.read(T/"runtime-bindings.json")["roles"],{})

if __name__=="__main__":unittest.main(verbosity=2)
