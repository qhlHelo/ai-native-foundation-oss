"""AI Native 4.3 task-plan compiler. Pure validation and local immutable projection;
no model call, scheduler, native send, inferred approval, or domain acceptance.
"""
import json
import urllib.parse
from pathlib import Path, PurePosixPath

SCHEMA="workbench-dynamic-proposal/1"
REGISTRY="workbench-capability-registry/1"
SELECTION="workbench-plan-selection/1"
RECEIPT="workbench-dynamic-plan/1"
GATES={"owner_scope","artifact_evidence","local_delivery","independent_review","external_release"}
MODES={"text-return","scoped-file"}
KINDS={"utf8-text","file"}

def exact(C,obj,keys,reason):
    C.require(type(obj) is dict and set(obj)==set(keys),reason)

def ids(C,values,reason,empty=True):
    C.require(type(values) is list and (empty or values) and all(C.ident(x) for x in values) and len(set(values))==len(values),reason)

def string(C,v,reason):
    C.require(isinstance(v,str) and v.strip(),reason)

def private_ref(C,root,r):
    p=C.verify_ref(root,r)
    C.require(PurePosixPath(r["path"]).parts[0] in (".local","local","runs"),"owner evidence must remain in local private paths")
    return p

def registry(C,root,project):
    r=C.read(C.safe(root,project["capability_registry_ref"]))
    exact(C,r,{"schema","project_id","capabilities"},"invalid capability registry")
    C.require(r["schema"]==REGISTRY and r["project_id"]==project["project_id"] and type(r["capabilities"]) is dict and r["capabilities"],"wrong capability registry")
    for key,c in r["capabilities"].items():
        C.require(C.ident(key),"bad capability id")
        exact(C,c,{"roles","gate","output_modes","inputs","outputs","required_ancestor_gates","proof_relations"},"invalid capability rule")
        ids(C,c["roles"],"bad capability roles",False)
        ids(C,c["output_modes"],"bad capability modes",False)
        ids(C,c["required_ancestor_gates"],"bad mandatory gates")
        C.require(c["gate"] in GATES and set(c["output_modes"])<=MODES and set(c["required_ancestor_gates"])<=GATES,"unsupported gate or output mode")
        if c["gate"]=="owner_scope":
            C.require(c["roles"]==[project["coordinator_role"]] and not c["required_ancestor_gates"] and not c["inputs"],"owner scope must be coordinator local and not inferred")
        else:C.require("owner_scope" in c["required_ancestor_gates"],"every non-owner capability needs owner-scope ancestor")
        if c["gate"]=="external_release":C.require("independent_review" in c["required_ancestor_gates"],"cannot omit independent release approval")
        C.require(type(c["inputs"]) is dict and type(c["outputs"]) is dict and c["outputs"],"typed ports required")
        for k,i in c["inputs"].items():
            C.require(C.ident(k),"bad input port")
            exact(C,i,{"type","required","allow_external"},"invalid input rule")
            C.require(C.ident(i["type"]) and type(i["required"]) is bool and type(i["allow_external"]) is bool,"invalid input port")
        for k,o in c["outputs"].items():
            C.require(C.ident(k),"bad output port")
            exact(C,o,{"type","kinds"},"invalid output rule")
            ids(C,o["kinds"],"bad output kinds",False)
            C.require(C.ident(o["type"]) and set(o["kinds"])<=KINDS,"invalid output port")
        C.require(type(c["proof_relations"]) is list,"invalid proof relations")
        for rel in c["proof_relations"]:
            exact(C,rel,{"evidence_input","subject_input","evidence_subject_port"},"invalid proof relation")
            C.require(rel["evidence_input"] in c["inputs"] and rel["subject_input"] in c["inputs"] and C.ident(rel["evidence_subject_port"]) and c["inputs"][rel["evidence_input"]]["required"] and c["inputs"][rel["subject_input"]]["required"],"proof relation ports must be mandatory")
    return r

def output_path(C,path,kind,mode):
    C.require(isinstance(path,str) and path and "\x00" not in path and "\\" not in path,"bad output path")
    p=PurePosixPath(path)
    C.require(not p.is_absolute() and str(p)==path and p.parts and all(x not in ("",".","..") for x in p.parts),"unsafe output path")
    if mode=="text-return":C.require(len(p.parts)==1 and p.suffix==".md" and kind=="utf8-text","text-return needs named Markdown artifact")
    return p

def option(C,root,project,reg,external,o):
    exact(C,o,{"id","title","summary","targets","instances"},"invalid option")
    C.require(C.ident(o["id"]),"invalid option id");string(C,o["title"],"option title required");string(C,o["summary"],"option description required")
    nodes=o["instances"]
    C.require(type(nodes) is list and nodes,"empty task plan")
    idx={n.get("id"):n for n in nodes if type(n) is dict}
    C.require(len(idx)==len(nodes) and all(C.ident(k) for k in idx),"duplicate or invalid task instance")
    ids(C,o["targets"],"invalid targets",False)
    C.require(set(o["targets"])<=idx.keys(),"unknown target")
    logical=set()
    for n in nodes:
        exact(C,n,{"id","capability","role","goal","requires","inputs","outputs","output_mode"},"invalid capability instance")
        C.require(n["capability"] in reg["capabilities"],"unknown capability")
        c=reg["capabilities"][n["capability"]]
        C.require(n["role"] in c["roles"] and n["output_mode"] in c["output_modes"],"role/output mode outside capability scope")
        for name in ("AGENT.md","SOP.md"):C.safe(root,"agents/"+n["role"]+"/"+name)
        string(C,n["goal"],"instance actual goal required");ids(C,n["requires"],"invalid dynamic edges")
        C.require(set(n["requires"])<=idx.keys() and n["id"] not in n["requires"],"unknown/self dependency")
        C.require(type(n["inputs"]) is dict and set(n["inputs"])<=c["inputs"].keys() and {k for k,v in c["inputs"].items() if v["required"]}<=n["inputs"].keys(),"missing required evidence input or unknown port")
        C.require(type(n["outputs"]) is dict and set(n["outputs"])==c["outputs"].keys(),"missing or unknown output port")
        paths=[]
        for port,v in n["outputs"].items():
            exact(C,v,{"artifact_id","path","kind"},"invalid output instance")
            C.require(C.ident(v["artifact_id"]) and v["artifact_id"] not in logical,"duplicate logical writer/artifact")
            logical.add(v["artifact_id"]);C.require(v["kind"] in c["outputs"][port]["kinds"],"invalid output kind")
            p=output_path(C,v["path"],v["kind"],n["output_mode"]);paths.append(p)
        C.require(len(set(paths))==len(paths) and not any(a.is_relative_to(b) for a in paths for b in paths if a!=b),"overlapping output write scope")
        if c["gate"]=="owner_scope":C.require(not n["requires"],"owner scope cannot depend on generated work")
    # Typed data dependencies cannot be removed from explicit dynamic edges.
    ancestors={};visiting=set()
    def visit(k):
        C.require(k not in visiting,"cycle in selected task dependency graph")
        if k in ancestors:return ancestors[k]
        visiting.add(k);a=set(idx[k]["requires"])
        for dep in idx[k]["requires"]:a|=visit(dep)
        visiting.remove(k);ancestors[k]=a;return a
    for k in idx:visit(k)
    closure=set(o["targets"])
    for k in o["targets"]:closure|=ancestors[k]
    C.require(closure==set(idx),"plan contains instance outside selected target closure")
    owners=[n["id"] for n in nodes if reg["capabilities"][n["capability"]]["gate"]=="owner_scope"]
    C.require(len(owners)==1,"exactly one original owner-scope entry required")
    for n in nodes:
        c=reg["capabilities"][n["capability"]]
        gates={reg["capabilities"][idx[k]["capability"]]["gate"] for k in ancestors[n["id"]]}
        C.require(set(c["required_ancestor_gates"])<=gates,"required approval or evidence gate missing: "+n["id"])
        for port,s in n["inputs"].items():
            typ=c["inputs"][port]["type"]
            C.require(type(s) is dict,"invalid evidence source")
            if set(s)=={"external_id"}:
                C.require(c["inputs"][port]["allow_external"] and s["external_id"] in external and external[s["external_id"]]["type"]==typ,"external evidence not authorized or wrong type")
            else:
                exact(C,s,{"node","port"},"invalid typed node evidence")
                C.require(s["node"] in n["requires"],"required direct evidence edge missing")
                prev=idx[s["node"]];pc=reg["capabilities"][prev["capability"]]
                C.require(s["port"] in prev["outputs"] and pc["outputs"][s["port"]]["type"]==typ,"wrong predecessor evidence type")
        for rel in c["proof_relations"]:
            proof=n["inputs"][rel["evidence_input"]]
            C.require("node" in proof,"verification proof cannot be unverified external data")
            source=idx[proof["node"]]["inputs"]
            C.require(source.get(rel["evidence_subject_port"])==n["inputs"][rel["subject_input"]],"verification is for another artifact, not delivered subject")
    projection={"schema":"workbench-workflow/1","project_id":project["project_id"],"nodes":[{"id":n["id"],"role":n["role"],"requires":n["requires"],"outputs":[{"path":v["path"],"kind":v["kind"]} for v in (n["outputs"][k] for k in sorted(n["outputs"]))],"output_mode":n["output_mode"],"gate":reg["capabilities"][n["capability"]]["gate"]} for n in nodes]}
    # Stable explicit list order breaks ties; dependencies remain the authority.
    return projection,idx

def assess(C,root,p,selected=None,require_selection=True):
    project=C.read(root/"project.json")
    required={"schema","project_id","job_id","revision","owner_request_ref","requirement","runtime_adapter","decision_mode","external_inputs","options"}
    C.require(type(p) is dict and set(p) in (required,required|{"supersedes"}) and p["schema"]==SCHEMA and p["project_id"]==project["project_id"],"invalid task proposal")
    C.require(C.ident(p["job_id"]) and C.ident(p["revision"]) and p["runtime_adapter"] in ("codex-desktop","codex-cli","offline-test"),"invalid task or adapter")
    private_ref(C,root,p["owner_request_ref"]);string(C,p["requirement"],"actual owner requirement required")
    if "supersedes" in p:
        exact(C,p["supersedes"],{"revision","reason","change_ref"},"invalid change scope")
        private_ref(C,root,p["supersedes"]["change_ref"]);C.require(p["supersedes"]["change_ref"]["sha256"]!=p["owner_request_ref"]["sha256"],"actual distinct change request required")
        C.require(C.ident(p["supersedes"]["revision"]) and p["supersedes"]["revision"]!=p["revision"],"invalid superseded revision")
        string(C,p["supersedes"]["reason"],"actual change reason required")
    C.require(type(p["external_inputs"]) is list,"explicit external references required")
    external={}
    for x in p["external_inputs"]:
        exact(C,x,{"id","type","ref"},"invalid external input")
        C.require(C.ident(x["id"]) and C.ident(x["type"]) and x["id"] not in external,"duplicate/bad external input")
        C.verify_ref(root,x["ref"]);external[x["id"]]=x
    reg=registry(C,root,project)
    C.require(type(p["options"]) is list and p["options"],"at least one candidate option required")
    options={}
    for o in p["options"]:
        graph,nodes=option(C,root,project,reg,external,o)
        C.require(o["id"] not in options,"duplicate option ID");options[o["id"]]=(o,graph,nodes)
    C.require(p["decision_mode"] in ("DIRECT","CHOICE_REQUIRED"),"clarity/choice must be recorded")
    if p["decision_mode"]=="DIRECT":
        C.require(len(options)==1 and selected is None,"DIRECT cannot silently choose or override multiple options")
        chosen=next(iter(options))
    else:
        if selected is None:
            C.require(not require_selection,"HOLD_SELECTION_REQUIRED: select actual option with owner response evidence")
            chosen=None
        else:
            exact(C,selected,{"schema","project_id","job_id","revision","option_id","owner_response_ref"},"invalid actual selection record")
            C.require(selected["schema"]==SELECTION and all(selected[k]==p[k] for k in ("project_id","job_id","revision")) and selected["option_id"] in options,"wrong task/revision/option selection")
            private_ref(C,root,selected["owner_response_ref"])
            C.require(selected["owner_response_ref"]["sha256"]!=p["owner_request_ref"]["sha256"],"choice must reference distinct actual owner response")
            chosen=selected["option_id"]
    return project,reg,external,options,chosen

def options_view(C,root,p):
    project,reg,external,options,chosen=assess(C,root,p,require_selection=False)
    return {"status":"DIRECT_PLAN_VALIDATED" if chosen else "HOLD_SELECTION_REQUIRED","options":[{"id":k,"title":o["title"],"summary":o["summary"],"instances":len(g["nodes"]),"protected_gate_nodes":[n["id"] for n in g["nodes"] if n["gate"] in ("independent_review","external_release")]} for k,(o,g,idx) in options.items()],"dispatched":False}

def plan_dir(C,root,p):
    q=root/".local"/"dynamic-plans"/urllib.parse.quote(p["job_id"],safe="._-")/urllib.parse.quote(p["revision"],safe="._-")
    C.require(q.resolve()==q and q.is_relative_to(root),"unsafe private plan path")
    return q

def metadata(C,root,project,reg,p,selected,status,retained):
    data={"schema":RECEIPT,"architecture_version":"4.3","status":status,"job_id":p["job_id"],"revision":p["revision"],"project_id":project["project_id"],"proposal_sha256":C.dig(p),"selection_sha256":C.dig(selected) if selected is not None else None,"registry_ref":C.file_ref(root,C.safe(root,project["capability_registry_ref"])),"project_ref":C.file_ref(root,C.safe(root,"project.json")),"spec_refs":[C.file_ref(root,C.safe(root,x)) for x in project["spec_refs"]],"compiler_ref":C.file_ref(root,C.safe(root,"dynamic_plan.py")),"controller_ref":C.file_ref(root,C.safe(root,"controller.py")),"owner_request_ref":p["owner_request_ref"],"owner_response_ref":selected["owner_response_ref"] if selected else None,"retained_receipts":retained,"formal_authority":False}
    return data

def core_request(C,p,o,graph,selected):
    inputs=[p["owner_request_ref"],*[x["ref"] for x in p["external_inputs"]]]
    if selected:inputs.append(selected["owner_response_ref"])
    unique={}
    for r in inputs:
        C.require(r["path"] not in unique or unique[r["path"]]==r,"conflicting reference")
        unique[r["path"]]=r
    req={"schema":"workbench-request/1","project_id":p["project_id"],"job_id":p["job_id"],"revision":p["revision"],"owner_request_ref":p["owner_request_ref"]["path"]+"#sha256="+p["owner_request_ref"]["sha256"],"requirement":p["requirement"],"targets":o["targets"],"allowed_nodes":[n["id"] for n in graph["nodes"]],"output_scope":{n["id"]:[x["path"] for x in n["outputs"]] for n in graph["nodes"]},"runtime_adapter":p["runtime_adapter"],"input_refs":list(unique.values())}
    if "supersedes" in p:req["supersedes"]={k:p["supersedes"][k] for k in ("revision","reason")};req["input_refs"].append(p["supersedes"]["change_ref"])
    return req

def freeze(C,root,p,selected=None,*,status="COMPILED_LOCAL_CANDIDATE",retained=None):
    project,reg,external,options,chosen=assess(C,root,p,selected)
    C.require("supersedes" not in p or status=="HOLD_REPLAN_ACTIVATION_NOT_IMPLEMENTED","changed running/completed task needs explicit replan reconciliation; no implicit replay")
    o,graph,idx=options[chosen];d=plan_dir(C,root,p);d.mkdir(parents=True,mode=0o700,exist_ok=True)
    C.atomic_once(d/"proposal.json",p)
    if selected is not None:C.atomic_once(d/"selection.json",selected)
    C.atomic_once(d/"workflow-projection.json",graph)
    evidence=metadata(C,root,project,reg,p,selected,status,retained or [])
    req=core_request(C,p,o,graph,selected);evidence.update({"selected_option":chosen,"proposal_ref":C.file_ref(root,d/"proposal.json"),"selection_ref":C.file_ref(root,d/"selection.json") if selected else None,"workflow_ref":C.file_ref(root,d/"workflow-projection.json"),"request_core_sha256":C.dig(req)})
    C.atomic_once(d/"plan-evidence.json",evidence)
    req["dynamic_plan_ref"]=C.file_ref(root,d/"plan-evidence.json")
    C.atomic_once(d/"controller-request.json",req)
    return {"status":status,"selected_option":chosen,"plan_evidence":str(d/"plan-evidence.json"),"workflow":str(d/"workflow-projection.json"),"controller_request":str(d/"controller-request.json"),"formal_authority":False,"dispatched":False}

def verify_compiled(C,root,q):
    d=C.verify_ref(root,q["dynamic_plan_ref"]).parent
    e=C.read(d/"plan-evidence.json")
    C.require(e["schema"]==RECEIPT and e["status"]=="COMPILED_LOCAL_CANDIDATE","compiled plan not runnable: "+e["status"])
    p=C.read(C.verify_ref(root,e["proposal_ref"]));selected=C.read(C.verify_ref(root,e["selection_ref"])) if e["selection_ref"] else None
    C.require(d==plan_dir(C,root,p) and C.verify_ref(root,q["dynamic_plan_ref"])==d/"plan-evidence.json","frozen plan path mismatch")
    project,reg,external,options,chosen=assess(C,root,p,selected)
    o,graph,nodes=options[chosen]
    refs=metadata(C,root,project,reg,p,selected,"COMPILED_LOCAL_CANDIDATE",[])
    expected=core_request(C,p,o,graph,selected)
    refs.update({"selected_option":chosen,"proposal_ref":C.file_ref(root,d/"proposal.json"),"selection_ref":C.file_ref(root,d/"selection.json") if selected else None,"workflow_ref":C.file_ref(root,d/"workflow-projection.json"),"request_core_sha256":C.dig(expected)})
    C.require(e==refs and C.read(C.verify_ref(root,e["workflow_ref"]))==graph,"compiled standards/plan projection changed")
    C.require(q=={**expected,"dynamic_plan_ref":C.file_ref(root,d/"plan-evidence.json")},"runtime request differs from selected plan")
    return {"workflow_ref":e["workflow_ref"],"evidence":e,"instances":nodes,"external":external,"registry":reg}

def replan(C,root,run,p,selected=None):
    run=Path(run)
    C.require(run.resolve()==run and run.is_relative_to(root/"runs") and run.is_dir(),"invalid prior run")
    # One job + original coordinator lock; protect old route from re-dispatch.
    with C.locked(run.parent/"job.lock"),C.locked(run/"coordinator.lock"):
        old,done,node,state=C.state(root,run,ignore_replan_hold=True)
        C.require(state in ("READY","COMPLETE_LOCAL_CANDIDATE"),"prior execution unknown/admitted; reconcile before changing plan")
        old_info=verify_compiled(C,root,old["request"])
        C.require(p["owner_request_ref"]==old_info["evidence"]["owner_request_ref"] and p["requirement"]==old["request"]["requirement"],"changed owner scope itself requires separate authority and no automatic inheritance")
        C.require(p.get("supersedes",{}).get("revision")==old["request"]["revision"] and p["job_id"]==old["request"]["job_id"] and p["project_id"]==old["request"]["project_id"],"actual prior job and revision required")
        project,reg,external,options,chosen=assess(C,root,p,selected)
        o,newgraph,newnodes=options[chosen]
        kept=[]
        for k in done:
            C.require(k in newnodes and newnodes[k]==old_info["instances"][k],"cannot remove/change completed instance or its dependencies")
            # Same node includes exact declared typed external IDs; also compare
            # their actual refs, so a completed input's bytes cannot be rebound.
            for s in newnodes[k]["inputs"].values():
                if "external_id" in s:C.require(external[s["external_id"]]==old_info["external"][s["external_id"]],"completed external source changed")
            r=C.file_ref(root,run/k/"receipt.json");kept.append({"node_id":k,"receipt_ref":r,"artifacts":done[k]["artifacts"]})
        marker={"schema":"workbench-replan-hold/1","prior_scope_sha256":old["scope_sha256"],"proposal_sha256":C.dig(p),"selection_sha256":C.dig(selected) if selected else None,"new_revision":p["revision"],"retained_receipts":kept,"status":"HOLD_REPLAN_ACTIVATION_NOT_IMPLEMENTED"}
        C.atomic_once(run/"replan-hold.json",marker)
        # No live cross-revision receipt transplant. Old READY chain is fenced;
        # new immutable graph is reviewable but not accepted by init.
        r=freeze(C,root,p,selected,status=marker["status"],retained=kept)
        r["retained_completed_nodes"]=list(done);r["prior_run_fenced"]=True
        return r
