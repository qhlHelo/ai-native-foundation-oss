#!/usr/bin/env python3
"""Local deterministic workbench controller. No native/model dispatch or scheduler."""
import argparse,fcntl,hashlib,json,os,re,stat,sys,uuid,tempfile,datetime,urllib.parse,shlex,importlib.util,types
from contextlib import contextmanager
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
END='<!-- workbench-result-complete -->'
class Hold(ValueError):pass
def require(ok,why):
    if not ok:raise Hold(why)
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def dig(x):return hashlib.sha256(enc(x)).hexdigest()
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def read(p):
    def unique(v):
        x=dict(v);require(len(x)==len(v),'duplicate JSON key');return x
    return json.loads(Path(p).read_text(),object_pairs_hook=unique)
def ident(x):return isinstance(x,str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]*',x) is not None
def is_uuid(x):
    try:return isinstance(x,str) and str(uuid.UUID(x))==x
    except (ValueError,TypeError):return False
def safe(root,relative,exists=True):
    require(isinstance(relative,str) and relative and '\x00' not in relative and '\\' not in relative,'unsafe relative path')
    q=PurePosixPath(relative);require(not q.is_absolute() and all(x not in ('','.','..') for x in q.parts) and str(q)==relative,'unsafe relative path')
    p=root/relative;require(p.resolve()==p and p.is_relative_to(root),'path escape or symlink')
    if exists:require(p.is_file() and p.stat().st_nlink==1,'file missing or linked')
    return p
def file_ref(root,p):return {'path':str(p.relative_to(root)),'sha256':sha(p),'bytes':p.stat().st_size}
def verify_ref(root,r):
    require(set(r)=={'path','sha256','bytes'},'invalid exact file reference');p=safe(root,r['path']);require(file_ref(root,p)==r,'file changed: '+r['path']);return p
def atomic_once(p,value,raw=False):
    b=value if raw else enc(value)
    if p.exists():require(p.is_file() and not p.is_symlink() and p.read_bytes()==b,'immutable record conflict: '+p.name);return
    fd,name=tempfile.mkstemp(prefix='.'+p.name+'-',dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f:f.write(b);f.flush();os.fsync(f.fileno())
        # Hard-link publication is atomic and exclusive; temporary link is
        # immediately removed. Receipt is visible only after all bytes fsync.
        try:os.link(name,p,follow_symlinks=False)
        except FileExistsError:require(p.is_file() and not p.is_symlink() and p.read_bytes()==b,'record appeared with conflicting contents')
        os.unlink(name);d=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY);os.fsync(d);os.close(d)
    finally:
        if os.path.exists(name):os.unlink(name)
@contextmanager
def locked(p):
    f=os.open(p,os.O_CREAT|os.O_WRONLY|os.O_NOFOLLOW,0o600)
    try:
        try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise Hold('current writer active; do not duplicate operation')
        yield
    finally:os.close(f)
def dynamic_api():
    sp=importlib.util.spec_from_file_location('workbench_dynamic_plan',ROOT/'dynamic_plan.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m,types.SimpleNamespace(**globals())
def config(root,workflow_override=None):
    p=read(root/'project.json');require(p['schema']=='workbench-project/1' and ident(p['project_id']) and p['local_first'] is True,'project config')
    w=read(verify_ref(root,workflow_override) if workflow_override else safe(root,p['workflow_ref']));require(w['schema']=='workbench-workflow/1' and w['project_id']==p['project_id'],'workflow project mismatch')
    b=read(safe(root,p['runtime_binding']['registry_ref']));adapter=p['runtime_binding']['selected'];require(b['schema']=='workbench-runtime-bindings/1' and b['project_id']==p['project_id'] and b['adapter']==adapter,'adapter registry mismatch')
    require(adapter in ('codex-desktop','codex-cli','offline-test'),'runtime unbound or unavailable; deliberately configure an adapter; no fallback')
    if adapter!='offline-test':require(PurePosixPath(p['runtime_binding']['registry_ref']).parts[0] in ('.local','local'),'real runtime navigation registration must be private local; do not commit actual IDs')
    nodes=w['nodes'];idx={n['id']:n for n in nodes};require(nodes and len(idx)==len(nodes),'empty/duplicate graph')
    for n in nodes:
        require(set(n)=={'id','role','requires','outputs','output_mode','gate'} and ident(n['id']) and ident(n['role']) and isinstance(n['requires'],list) and len(set(n['requires']))==len(n['requires']) and set(n['requires'])<=idx.keys() and n['id'] not in n['requires'],'invalid canonical graph node')
        require(n['output_mode'] in ('text-return','scoped-file') and n['gate'] in ('owner_scope','artifact_evidence','local_delivery','independent_review','external_release'),'unknown output/gate')
        paths=[]
        for o in n['outputs']:
            require(set(o)=={'path','kind'} and o['kind'] in ('utf8-text','file'),'unknown artifact type');x=PurePosixPath(o['path']);require(not x.is_absolute() and str(x)==o['path'] and '\\' not in o['path'] and all(a not in ('','.','..') for a in x.parts),'unsafe artifact path');paths.append(o['path'])
            if n['output_mode']=='text-return':require(len(x.parts)==1 and x.suffix=='.md' and o['kind']=='utf8-text','text return uses plain named Markdown documents')
        require(paths and len(set(paths))==len(paths) and not any(PurePosixPath(a).is_relative_to(PurePosixPath(b)) for a in paths for b in paths if a!=b),'duplicate/overlapping artifacts')
        for name in ('AGENT.md','SOP.md'):safe(root,'agents/'+n['role']+'/'+name)
    seen=set();stack=set()
    def visit(k):
        require(k not in stack,'workflow cycle')
        if k in seen:return
        stack.add(k)
        for a in idx[k]['requires']:visit(a)
        stack.remove(k);seen.add(k)
    for k in idx:visit(k)
    roles={n['role'] for n in nodes}|{p['coordinator_role']};require(roles<=b['roles'].keys(),'unregistered role; navigation does not grant permission')
    for role in roles:
        x=b['roles'][role]
        if adapter=='codex-desktop':require(set(x)=={'thread_id','host_id'} and is_uuid(x['thread_id']) and isinstance(x['host_id'],str) and x['host_id'],'invalid native desktop role registration')
        elif adapter=='codex-cli':require(set(x)=={'actor','session_id'} and isinstance(x['actor'],str) and x['actor'] and (x['session_id'] is None or is_uuid(x['session_id'])),'invalid explicit CLI role registration')
        else:require(x=={'actor':'offline:'+role},'offline test binding only')
    if adapter=='codex-desktop':
        require(len({b['roles'][role]['thread_id'] for role in roles})==len(roles),'native role conversations must be uniquely registered')
        require(os.environ.get('CODEX_THREAD_ID')==b['roles'][p['coordinator_role']]['thread_id'],'actual registered coordinator conversation required')
    return p,w,b,idx

def job_path(root,job,rev):
    require(ident(job) and ident(rev),'invalid job/revision identity');p=root/'runs'/urllib.parse.quote(job,safe='._-')/urllib.parse.quote(rev,safe='._-');require(p.resolve()==p,'run path escape');return p

def init(root,request):
    D,A=dynamic_api();di=D.verify_compiled(A,root,request) if 'dynamic_plan_ref' in request else None
    p,w,b,idx=config(root,di['workflow_ref'] if di else None);required={'schema','project_id','job_id','revision','owner_request_ref','requirement','targets','allowed_nodes','output_scope','runtime_adapter','input_refs'}
    if di:required.add('dynamic_plan_ref')
    else:require(p.get('planning_mode')!='dynamic' or b['adapter']=='offline-test','4.3 real task requires compiled selected task plan; fixed graph only offline regression')
    require(set(request) in (required,required|{'supersedes'} ) and request['schema']=='workbench-request/1' and request['project_id']==p['project_id'] and request['runtime_adapter']==b['adapter'] and isinstance(request['owner_request_ref'],str) and request['owner_request_ref'] and isinstance(request['requirement'],str) and request['requirement'],'explicit current owner request and selected runtime required')
    run=job_path(root,request['job_id'],request['revision']);run.parent.mkdir(parents=True,exist_ok=True)
    with locked(run.parent/'job.lock'):
        require(not run.exists(),'revision already exists; resume original scope')
        prior=[x for x in run.parent.iterdir() if x.is_dir()]
        if prior:
            require('supersedes' in request and set(request['supersedes'])=={'revision','reason'} and request['supersedes']['reason'],'new revision needs explicit prior and reason')
            old=job_path(root,request['job_id'],request['supersedes']['revision']);require(old in prior and (old/'plan.json').exists(),'prior revision missing')
            # No parallel native effect while prior unresolved. Completed prior
            # remains immutable; explicit new request forms separate revision.
            for x in prior:require(status(root,x)['status']=='COMPLETE_LOCAL_CANDIDATE','prior run unresolved; reconcile before rework')
        else:require('supersedes' not in request,'no prior revision')
        allowed=set(request['allowed_nodes']);targets=set(request['targets']);require(targets and targets<=idx.keys() and allowed<=idx.keys(),'invalid explicit targets/nodes')
        selected=set()
        def add(k):
            if k in selected:return
            require(k in allowed,'prerequisite outside direct owner scope: '+k)
            for x in idx[k]['requires']:add(x)
            selected.add(k)
        for k in targets:add(k)
        require(set(request['output_scope'])==selected,'exact selected node output scopes required')
        for k in selected:require(set(request['output_scope'][k])=={o['path'] for o in idx[k]['outputs']},'declared output scope differs from workflow '+k)
        for r in request['input_refs']:verify_ref(root,r)
        specs=[file_ref(root,safe(root,x)) for x in p['spec_refs']];wf_ref=di['workflow_ref'] if di else file_ref(root,safe(root,p['workflow_ref']));refs=[*specs,wf_ref,file_ref(root,root/'project.json'),file_ref(root,safe(root,p['runtime_binding']['registry_ref']))];role_refs={}
        if di:refs.append(request['dynamic_plan_ref'])
        for role in {idx[k]['role'] for k in selected}:
            role_refs[role]=[file_ref(root,safe(root,'agents/'+role+'/'+s)) for s in ('AGENT.md','SOP.md')]
        run.mkdir(mode=0o700);plan={'schema':'workbench-plan/1','request':request,'scope_sha256':dig(request),'spec_refs':specs,'workflow_sha256':wf_ref['sha256'],'project_source_refs':refs,'role_refs':role_refs,'runtime_bindings':b,'coordinator_role':p['coordinator_role'],'nodes':[idx[k] for k in idx if k in selected]}
        if di:plan.update({'dynamic_contracts':di['instances'],'dynamic_external':di['external'],'dynamic_owner_response_ref':di['evidence']['owner_response_ref'],'dynamic_owner_request_ref':di['evidence']['owner_request_ref']})
        atomic_once(run/'plan.json',plan)
        return {'status':'READY_FOR_PLAN','run':str(run),'scope_sha256':plan['scope_sha256']}

def load(root,run):
    run=Path(run);require(run.resolve()==run and run.is_relative_to(root/'runs') and run.is_dir(),'invalid run')
    plan=read(run/'plan.json');q=plan['request'];require(plan['schema']=='workbench-plan/1' and dig(q)==plan['scope_sha256'] and job_path(root,q['job_id'],q['revision'])==run,'plan identity changed')
    D,A=dynamic_api();di=D.verify_compiled(A,root,q) if 'dynamic_plan_ref' in q else None
    p,w,b,idx=config(root,di['workflow_ref'] if di else None);require(b==plan['runtime_bindings'],'runtime registration changed; reconcile frozen run, no fallback')
    if di:require(plan.get('dynamic_contracts')==di['instances'] and plan.get('dynamic_external')==di['external'] and plan.get('dynamic_owner_request_ref')==di['evidence']['owner_request_ref'] and plan.get('dynamic_owner_response_ref')==di['evidence']['owner_response_ref'] and plan['workflow_sha256']==di['workflow_ref']['sha256'],'dynamic plan contract changed')
    for v in [*plan['project_source_refs'],*q['input_refs']]:verify_ref(root,v)
    for r in plan['role_refs'].values():
        for v in r:verify_ref(root,v)
    require(all(idx[n['id']]==n for n in plan['nodes']),'canonical graph changed')
    return plan

def base_event(plan,node,operation,kind):
    q=plan['request'];v={'schema':'workbench-event/1','event_type':kind,'project_id':q['project_id'],'job_id':q['job_id'],'revision':q['revision'],'node_id':node['id'],'role':node['role'],'operation_id':operation,'scope_sha256':plan['scope_sha256'],'spec_refs_sha256':dig(plan['spec_refs']),'workflow_sha256':plan['workflow_sha256']};return v

def verify_receipt(root,run,plan,n,done):
    d=run/n['id'];i=read(d/'intent.json');a=read(d/'admission.json');r=read(d/'receipt.json');require(i['packet_sha256']==sha(d/'packet.json') and i['event_id']==dig({k:v for k,v in i.items() if k!='event_id'}) and a['event_id']==dig({k:v for k,v in a.items() if k!='event_id'}) and r['event_id']==dig({k:v for k,v in r.items() if k!='event_id'}),'event digest mismatch')
    packet=read(d/'packet.json');require(dig({k:v for k,v in packet.items() if k!='operation_id'})==packet['operation_id'] and i['prompt_sha256']==sha(d/'prompt.txt'),'frozen packet/prompt changed');require(i['operation_id']==a['operation_id']==r['operation_id']==packet['operation_id'] and i['scope_sha256']==a['scope_sha256']==r['scope_sha256']==plan['scope_sha256'],'operation/scope mismatch')
    expect=[{'node_id':k,'event_id':done[k]['event_id'],'receipt_sha256':sha(run/k/'receipt.json')} for k in n['requires']];require(packet['upstream']==r['upstream']==expect,'upstream evidence changed')
    require(sha(d/'adapter-evidence.json')==r['adapter_evidence_sha256'] and r['formal_independent_acceptance'] is False,'actual receipt source drift')
    evidence=read(d/'adapter-evidence.json');verify_admission(packet,a['adapter_evidence']);files,native=verify_adapter_completion(root,packet,a['adapter_evidence'],evidence);require(native==r['native_execution'],'native completion binding changed')
    if files is None:require(evidence.get('artifacts')==r['artifacts'],'actual file manifest differs from receipt')
    else:
        for name,body in files.items():require(safe(d/'staging',name).read_bytes()==body,'actual source text changed')
    for v in r['artifacts']:verify_ref(root,v)
    require({v['path'] for v in r['artifacts']}=={str((d/'staging'/o['path']).relative_to(root)) for o in n['outputs']},'artifact set changed')
    for f in (d/'staging').rglob('*'):require(not f.is_symlink() and (f.is_dir() or str(f.relative_to(root)) in {v['path'] for v in r['artifacts']}),'undeclared staged artifact')
    return r

def state(root,run,ignore_replan_hold=False):
    run=Path(run);plan=load(root,run);nodes={n['id']:n for n in plan['nodes']};done={};pending=[];remaining=set(nodes)
    # Derive the verified completed closure from actual DAG prerequisites, not
    # a fixed role itinerary or an assumed ordering in the source array.
    while remaining:
        ready=[k for k in nodes if k in remaining and set(nodes[k]['requires'])<=done.keys() and (run/k/'receipt.json').exists()]
        if not ready:break
        for k in ready:done[k]=verify_receipt(root,run,plan,nodes[k],done);remaining.remove(k)
    require(not any((run/k/'receipt.json').exists() for k in remaining),'completed receipt before valid prerequisites')
    eligible=[k for k in nodes if k in remaining and set(nodes[k]['requires'])<=done.keys()]
    for k in remaining:
        if (run/k).exists():pending.append(k)
    require(len(pending)<=1 and set(pending)<=set(eligible),'ambiguous prior effect; reconcile')
    if (run/'replan-hold.json').exists() and not ignore_replan_hold:return plan,done,None,'HOLD_REPLAN_ACTIVATION_NOT_IMPLEMENTED'
    if pending:
        k=pending[0];d=run/k
        status='ADMITTED_AWAIT_COMPLETION' if (d/'admission.json').exists() else 'HOLD_UNKNOWN_INTENT_DO_NOT_RESEND';return plan,done,nodes[k],status
    if not remaining:return plan,done,None,'COMPLETE_LOCAL_CANDIDATE'
    require(eligible,'workflow blocked by missing predecessor')
    return plan,done,nodes[eligible[0]],'READY'

def status(root,run):
    p,done,n,s=state(root,run);return {'status':s,'completed_nodes':list(done),'next_node':n['id'] if n else None,'next_role':n['role'] if n else None,'formal_independent_acceptance':False}
def event(value):
    x={**value,'recorded_at':datetime.datetime.now(datetime.timezone.utc).isoformat()};return {**x,'event_id':dig(x)}
def prepare(root,run):
    run=Path(run);plan,done,n,s=state(root,run);require(s=='READY','not ready; do not resend pending/unknown operation');require(n['gate'] not in ('independent_review','external_release'),'separate registered independent or release authority not implemented by local candidate controller')
    d=run/n['id'];up=[{'node_id':k,'event_id':done[k]['event_id'],'receipt_sha256':sha(run/k/'receipt.json')} for k in n['requires']];inputs=[*plan['request']['input_refs']]
    contract=plan.get('dynamic_contracts',{}).get(n['id'])
    if contract:
        inputs=[]
        if n['gate']=='owner_scope':inputs=[plan['dynamic_owner_request_ref']]+([plan['dynamic_owner_response_ref']] if plan['dynamic_owner_response_ref'] else [])
        for src in contract['inputs'].values():
            if 'external_id' in src:inputs.append(plan['dynamic_external'][src['external_id']]['ref'])
            else:
                actual=str((run/src['node']/'staging'/plan['dynamic_contracts'][src['node']]['outputs'][src['port']]['path']).relative_to(root));refs=[x for x in done[src['node']]['artifacts'] if x['path']==actual];require(len(refs)==1,'typed prerequisite artifact absent');inputs+=refs
        inputs=list({r['path']:r for r in inputs}.values())
    else:
        for k in n['requires']:inputs+=done[k]['artifacts']
    packet={'schema':'workbench-role-packet/1','project_id':plan['request']['project_id'],'job_id':plan['request']['job_id'],'revision':plan['request']['revision'],'node_id':n['id'],'role':n['role'],'owner_request_ref':plan['request']['owner_request_ref'],'requirement':plan['request']['requirement'],'scope_sha256':plan['scope_sha256'],'workflow_sha256':plan['workflow_sha256'],'spec_refs':plan['spec_refs'],'role_refs':plan['role_refs'][n['role']],'inputs':inputs,'upstream':up,'outputs':n['outputs'],'output_mode':n['output_mode'],'output_root':str((d/'staging').relative_to(root)),'runtime_adapter':plan['request']['runtime_adapter'],'binding':plan['runtime_bindings']['roles'][n['role']],'coordinator_local':n['role']==plan['coordinator_role']}
    if contract:packet['task_contract']=contract
    operation=dig(packet);packet['operation_id']=operation;d.mkdir(mode=0o700);(d/'staging').mkdir(mode=0o700);atomic_once(d/'packet.json',packet)
    prompt='Inspect the exact authorized role packet using '+inspect_command(root,d/'packet.json')+'. Work only within its authorized role/output scope. If text-return, return each declared Markdown filename stem as a ## heading with full actual content, then '+END+'; no extra dispatch or other tools. If scoped-file, write only the approved staging paths; otherwise report the real permission blocker.'
    atomic_once(d/'prompt.txt',prompt.encode(),True);i=event({**base_event(plan,n,operation,'intent_prepared'),'packet_sha256':sha(d/'packet.json'),'prompt_sha256':sha(d/'prompt.txt'),'effect':'INTENT_ONLY_NOT_ADMITTED'});atomic_once(d/'intent.json',i)
    return {'status':'INTENT_PREPARED_SEND_OR_EXECUTE_ONCE','operation_id':operation,'packet':str(d/'packet.json'),'role':n['role'],'binding':packet['binding'],'coordinator_local':packet['coordinator_local'],'prompt':prompt}

def unwrap(x):
    require(type(x)is dict and not x.get('isError'),'native tool error')
    if 'content' in x:require(len(x['content'])==1 and x['content'][0]['type']=='text','unsupported native envelope');return json.loads(x['content'][0]['text'])
    return x

def verify_admission(packet,evidence):
    adapter=packet['runtime_adapter'];binding=packet['binding'];op=packet['operation_id'];require(evidence['operation_id']==op,'admission operation mismatch')
    if adapter=='offline-test':require(evidence=={'adapter':'offline-test','operation_id':op,'actor':binding['actor'],'status':'admitted'},'offline fixture admission')
    elif packet['coordinator_local']:
        require(evidence['adapter']=='coordinator-local' and evidence['operation_id']==op and isinstance(evidence['execution_ref'],str) and evidence['execution_ref'],'local coordinator admission ref required')
        if adapter=='codex-desktop':require(os.environ.get('CODEX_THREAD_ID')==binding['thread_id'],'actual coordinator identity')
    elif adapter=='codex-desktop':
        require(evidence['adapter']==adapter,'adapter mismatch');x=unwrap(evidence['native']);require(set(x)=={'threadId','turnId'} and x['threadId']==binding['thread_id'] and is_uuid(x['turnId']),'wrong native admission')
    elif adapter=='codex-cli':
        require(evidence['adapter']==adapter and isinstance(evidence['thread_started'],dict),'actual CLI start event required');x=evidence['thread_started'];require(x['type']=='thread.started' and is_uuid(x['thread_id']) and (binding['session_id'] is None or x['thread_id']==binding['session_id']),'wrong explicit CLI session')
    else:raise Hold('adapter unavailable; no fallback')

def admit(root,run,evidence):
    run=Path(run);plan,done,n,s=state(root,run);require(s in ('HOLD_UNKNOWN_INTENT_DO_NOT_RESEND','ADMITTED_AWAIT_COMPLETION') and n,'no pending exact native intent');d=run/n['id'];packet=read(d/'packet.json');i=read(d/'intent.json');require(i['packet_sha256']==sha(d/'packet.json') and i['prompt_sha256']==sha(d/'prompt.txt') and i['operation_id']==packet['operation_id'],'incomplete reservation; reconcile only');verify_admission(packet,evidence);base={**base_event(plan,n,packet['operation_id'],'effect_admitted'),'adapter_evidence':evidence};prior=d/'admission.json'
    if prior.exists():
        a=read(prior);require({k:v for k,v in a.items() if k not in ('event_id','recorded_at')}==base and a['event_id']==dig({k:v for k,v in a.items() if k!='event_id'}),'conflicting actual admission')
    else:atomic_once(prior,event(base))
    return {'status':'ADMITTED_AWAIT_COMPLETION','operation_id':packet['operation_id']}

def parse_text(text,packet):
    require(isinstance(text,str) and text.rstrip().endswith(END) and text.count(END)==1 and '\x00' not in text,'missing author completion marker; reconcile original source, no rerun');names={PurePosixPath(o['path']).stem:o['path'] for o in packet['outputs']};body=text.rstrip()[:-len(END)];parts=re.split(r'(?m)^## ('+'|'.join(re.escape(k) for k in names)+r')\n',body);require(not parts[0].strip() and len(parts)==1+2*len(names),'declared document headings missing or ambiguous');out={}
    for i in range(1,len(parts),2):require(parts[i] in names and names[parts[i]] not in out and parts[i+1].strip(),'empty/duplicate artifact');out[names[parts[i]]]=parts[i+1].encode()
    return out

def inspect_command(root,packet_path):return shlex.join(['python3','-I','-B',str(root/'controller.py'),'role-inspect','--packet',str(packet_path)])
def shell_source(x):
    require(isinstance(x,str) and x,'missing actual command')
    if x.startswith(('/bin/zsh ','/bin/bash ','/bin/sh ','zsh ','bash ','sh ')):
        a=shlex.split(x);require(len(a)==3 and a[1] in ('-lc','-c'),'unsupported command wrapper');return a[2]
    return x

def role_inspect(root,packet_path):
    p=Path(packet_path);require(p.resolve()==p and p.is_relative_to(root/'runs') and p.name=='packet.json','role packet outside actual run');q=read(p);require(dig({k:v for k,v in q.items() if k!='operation_id'})==q['operation_id'],'packet operation changed')
    if q['runtime_adapter']=='codex-desktop':require(os.environ.get('CODEX_THREAD_ID')==q['binding']['thread_id'],'registered actual role identity required')
    print('Requirement / 原需：'+q['requirement']);print('Operation: '+q['operation_id'])
    if 'task_contract' in q:
        t=q['task_contract'];print('本节点实际目标：'+t['goal']);print('能力：'+t['capability']+'；输入端口：'+', '.join(t['inputs'])+'；输出端口：'+', '.join(k+'='+v['path'] for k,v in t['outputs'].items()))
    for v in [*q['spec_refs'],*q['role_refs'],*q['inputs']]:
        f=verify_ref(root,v);print('\n'+v['path']+' SHA256='+v['sha256'])
        if f.suffix.lower() in ('.md','.txt','.json','.csv','.srt','.py','.js','.ts','.yaml','.yml','.toml','.gd','.glsl','.html'):
            try:print(f.read_text())
            except UnicodeDecodeError:print('(non UTF-8; exact reference only)')
    print('\nDeclared artifacts: '+', '.join(o['path'] for o in q['outputs']));print('Output mode: '+q['output_mode']+'; no permission granted by packet.')
    if q['output_mode']=='text-return':print('Return actual complete named Markdown sections, then '+END)

def native_view(raw,packet,admission,root):
    x=unwrap(raw);tref=unwrap(admission['native']);th=x['thread'];require(th['id']==tref['threadId']==packet['binding']['thread_id'] and th['hostId']==packet['binding']['host_id'] and th['cwd']==str(root) and th['status']['type'] in ('idle','notLoaded'),'actual native source mismatch');t=next((t for t in x['turns'] if t['id']==tref['turnId']),None);require(t and t['status']=='completed' and t['error'] is None,'actual admitted turn incomplete')
    require(not any(x.get(k) or t.get(k) for k in ('nextItemCursor','itemCursor','hasMoreItems','itemsTruncated')),'actual item pages incomplete; retrieve genuine source')
    items=t['items'];ids=[i['id'] for i in items];require(len(ids)==len(set(ids)) and all(not any(i.get(k) for k in ('truncated','isTruncated','textTruncated','nextTextCursor')) for i in items),'incomplete or conflicting actual item view');f=[i for i in items if i['type']=='agentMessage' and i.get('phase')=='final_answer'];require(len(f)==1 and items[-1]['id']==f[0]['id'] and isinstance(f[0]['text'],str),'actual final work result missing')
    if packet['output_mode']=='text-return':
        expected=inspect_command(root,(root/packet['output_root']).parent/'packet.json');calls=0
        for i in items:
            if i['type']=='commandExecution':require(i.get('status')=='completed' and i.get('exitCode')==0 and i.get('cwd')==str(root) and shell_source(i.get('command'))==expected,'actual text-role command outside read-only inspect scope');calls+=1
            elif i['type']=='functionCallOutput':require(i is items[0] and i.get('name')=='send_message_to_thread' and i.get('namespace')=='codex_app','unknown tool effect')
            else:require(i['type'] in ('userMessage','reasoning','agentMessage'),'unexpected text-role side effect')
        require(calls==1,'actual role inspection not verified')
    return t,ids,f[0]
def verify_adapter_completion(root,packet,admission,evidence):
    adapter=packet['runtime_adapter'];op=packet['operation_id'];require(evidence['operation_id']==op,'completion operation mismatch')
    if adapter=='offline-test':require(evidence['adapter']=='offline-test' and evidence['actor']==admission['actor'] and evidence['status']=='completed','offline actual test executor only');return None,{'source':'OFFLINE_DETERMINISTIC_TEST_NOT_NATIVE','actor':admission['actor']}
    if packet['coordinator_local']:require(evidence['adapter']=='coordinator-local' and evidence['execution_ref']==admission['execution_ref'] and evidence['status']=='completed','local actual coordinator evidence mismatch');return None,{'source':'COORDINATOR_LOCAL_FILES_NOT_NATIVE_ROLE_TURN','execution_ref':admission['execution_ref']}
    if adapter=='codex-desktop':
        require(evidence['adapter']==adapter,'runtime switch forbidden');t,ids,f=native_view(evidence['readback'],packet,admission,root);t2,ids2,f2=native_view(evidence['confirmation'],packet,admission,root);require(t['id']==t2['id'] and ids==ids2 and f['id']==f2['id'] and f['text']==f2['text'],'native complete readback mismatch; reconcile actual source');return parse_text(f['text'],packet) if packet['output_mode']=='text-return' else None,{'source':'OFFICIAL_NATIVE_DESKTOP_COMPLETED_TURN','session_id':packet['binding']['thread_id'],'turn_id':t['id'],'final_item_id':f['id'],'actual_text_sha256':hashlib.sha256(f['text'].encode()).hexdigest(),'actual_readback_sha256':dig(evidence['readback']),'confirmation_sha256':dig(evidence['confirmation']),'native_usage':t.get('usage'),'duration_ms':t.get('durationMs')}
    if adapter=='codex-cli':
        require(evidence['adapter']==adapter and evidence['exit_code']==0,'actual selected CLI execution did not complete');events=evidence['events'];starts=[x for x in events if x.get('type')=='thread.started'];finished=[x for x in events if x.get('type')=='turn.completed'];final=[x['item'] for x in events if x.get('type')=='item.completed' and x.get('item',{}).get('type')=='agent_message'];require(len(starts)==len(finished)==1 and starts[0]==admission['thread_started'] and len(final)==1 and not any(x.get('type') in ('error','turn.failed') for x in events),'actual CLI JSONL lifecycle incomplete')
        if packet['output_mode']=='text-return':
            expected=inspect_command(root,(root/packet['output_root']).parent/'packet.json');commands=[]
            for x in events:
                if x.get('type')=='item.completed':
                    item=x['item'];kind=item.get('type')
                    if kind=='command_execution':require(item.get('exit_code')==0 and shell_source(item.get('command'))==expected,'CLI command outside declared read-only inspection');commands.append(item)
                    else:require(kind in ('agent_message','reasoning'),'unexpected CLI text role effect')
            require(len(commands)==1,'actual CLI role inspection missing')
        return parse_text(final[0]['text'],packet) if packet['output_mode']=='text-return' else None,{'source':'EXPLICIT_CODEX_CLI_JSONL_CANDIDATE','session_id':starts[0]['thread_id'],'turn_id':None,'event_stream_sha256':dig(events),'native_usage':finished[0].get('usage')}
    raise Hold('adapter unavailable')

def complete(root,run,evidence):
    run=Path(run);plan,done,n,s=state(root,run)
    # Allow exact duplicate completion as a verification, never dispatch.
    found=[k for k,v in done.items() if v['operation_id']==evidence.get('operation_id')]
    if found or not n or s!='ADMITTED_AWAIT_COMPLETION':
        require(len(found)==1 and (run/found[0]/'adapter-evidence.json').read_bytes()==enc(evidence),'no admitted operation; reconcile unknown effect');return {'status':'ALREADY_COMPLETED_VERIFIED','node':found[0],'event_id':done[found[0]]['event_id']}
    d=run/n['id'];packet=read(d/'packet.json');ad=read(d/'admission.json')['adapter_evidence'];files,native=verify_adapter_completion(root,packet,ad,evidence)
    if files is not None:
        for name,body in files.items():atomic_once(safe(d/'staging',name,False),body,True)
    artifacts=[]
    for o in n['outputs']:
        p=safe(d/'staging',o['path']);artifacts.append(file_ref(root,p))
    require(all(not f.is_symlink() and (f.is_dir() or str(f.relative_to(root)) in {a['path'] for a in artifacts}) for f in (d/'staging').rglob('*')),'undeclared actual output')
    # For file execution require exact actor-supplied output references; actual
    # scope enforcement/quality is separately verified, never inferred here.
    if files is None:require(evidence.get('artifacts')==artifacts,'actual file manifest not exact')
    atomic_once(d/'adapter-evidence.json',evidence);receipt=event({**base_event(plan,n,packet['operation_id'],'node_completed'),'upstream':packet['upstream'],'artifacts':artifacts,'adapter_evidence_sha256':sha(d/'adapter-evidence.json'),'native_execution':native,'formal_independent_acceptance':False,'domain_quality_accepted':False});atomic_once(d/'receipt.json',receipt);return status(root,run)

def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True);v=sub.add_parser('init');v.add_argument('--request',required=True);v=sub.add_parser('role-inspect');v.add_argument('--packet',required=True)
    for k in ('plan-options','plan-compile','plan-replan'):
        v=sub.add_parser(k);v.add_argument('--proposal',required=True)
        if k!='plan-options':v.add_argument('--selection')
        if k=='plan-replan':v.add_argument('--run',required=True)
    for k in ('status','prepare','admit','complete','verify'):
        v=sub.add_parser(k);v.add_argument('--run',required=True)
        if k in ('admit','complete'):v.add_argument('--evidence',required=True)
    a=p.parse_args();root=ROOT;require(Path.cwd().resolve()==root,'execute from copied workbench root')
    if a.cmd=='role-inspect':role_inspect(root,a.packet);return
    if a.cmd.startswith('plan-'):
        D,A=dynamic_api();proposal=read(a.proposal)
        if a.cmd=='plan-options':out=D.options_view(A,root,proposal)
        else:
            selection=read(a.selection) if a.selection else None
            if a.cmd=='plan-compile':out=D.freeze(A,root,proposal,selection)
            else:out=D.replan(A,root,Path(a.run).resolve(),proposal,selection)
    elif a.cmd=='init':out=init(root,read(a.request))
    else:
        run=Path(a.run).resolve();require(run.is_relative_to(root/'runs'),'run outside project')
        with locked(run/'coordinator.lock'):
            if a.cmd in ('status','verify'):out=status(root,run)
            elif a.cmd=='prepare':out=prepare(root,run)
            elif a.cmd=='admit':out=admit(root,run,read(a.evidence))
            else:out=complete(root,run,read(a.evidence))
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':
    try:main()
    except (Hold,OSError,ValueError,TypeError,KeyError) as e:print('HOLD: '+str(e));sys.exit(2)
