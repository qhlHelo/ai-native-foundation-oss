"""Actual local dynamic-plan demonstration, using deterministic synthetic data only."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

def run_demo():
    base = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="ai-native-demo-") as tmp:
        root = Path(tmp).resolve() / "demo-workbench"
        shutil.copytree(base / "template", root)
        local = root / ".local"
        local.mkdir()
        def put(name, value):
            p = local / name
            p.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
            return p
        def ref(path):
            b = path.read_bytes()
            return {"path": path.relative_to(root).as_posix(), "bytes": len(b),
                    "sha256": hashlib.sha256(b).hexdigest()}
        def cli(*args):
            result = subprocess.run([sys.executable, "-I", "-B", "controller.py", *map(str, args)],
                                    cwd=root, capture_output=True, text=True, check=True)
            return json.loads(result.stdout)
        def port(node, name):
            return {"node": node, "port": name}
        def node(id, cap, role, goal, requires, inputs, output):
            return {"id": id, "capability": cap, "role": role, "goal": goal,
                    "requires": requires, "inputs": inputs,
                    "outputs": {output: {"artifact_id": "demo-"+id, "path": id+".md", "kind":"utf8-text"}},
                    "output_mode": "text-return"}

        project = json.loads((root / "project.json").read_text())
        project["runtime_binding"]["selected"] = "offline-test"
        (root / "project.json").write_text(json.dumps(project), encoding="utf-8")
        (root / "runtime-bindings.json").write_text(json.dumps({
            "schema":"workbench-runtime-bindings/1", "project_id":"workbench",
            "adapter":"offline-test",
            "roles":{r:{"actor":"offline:"+r} for r in ("coordinator","producer","verifier")}
        }), encoding="utf-8")
        owner = local / "synthetic-request.txt"
        owner.write_text("Synthetic offline task: count distinct colors in red blue red. No external effects.\n")
        source = local / "colors.txt"
        source.write_text("red blue red\n")
        scope = port("scope", "scope")
        work = port("count", "result")
        nodes = [
            node("scope","scope","coordinator","Record the synthetic goal",[],{},"scope"),
            node("count","produce","producer","Compute the actual distinct count",["scope"],
                 {"scope":scope,"source":{"external_id":"source"}},"result"),
            node("verify-count","verify","verifier","Check actual count against input",["scope","count"],
                 {"scope":scope,"work":work},"report"),
            node("deliver","deliver_local","coordinator","Return exact verified count locally",
                 ["scope","count","verify-count"],{"scope":scope,"work":work,
                 "verification":port("verify-count","report")},"delivery"),
        ]
        proposal = {
            "schema":"workbench-dynamic-proposal/1", "project_id":"workbench",
            "job_id":"public-demo", "revision":"first", "owner_request_ref":ref(owner),
            "requirement":owner.read_text().strip(), "runtime_adapter":"offline-test",
            "decision_mode":"DIRECT", "external_inputs":[{"id":"source","type":"source-material","ref":ref(source)}],
            "options":[{"id":"count","title":"Count colors","summary":"Verify and return distinct count",
                        "targets":["deliver"],"instances":nodes}]
        }
        frozen = cli("plan-compile","--proposal",put("proposal.json",proposal))
        run = Path(cli("init","--request",frozen["controller_request"])["run"])
        print("Compiled and initialized dynamic plan: scope → count → verify-count → deliver")
        unknown_demo = False
        while True:
            state = cli("status","--run",run)
            if state["status"] == "COMPLETE_LOCAL_CANDIDATE":
                break
            assert state["status"] == "READY", state
            key = state["next_node"]
            prepared = cli("prepare","--run",run)
            packet = json.loads(Path(prepared["packet"]).read_text())
            # Preparing records an intent, not proof that execution was admitted.
            if not unknown_demo:
                held = cli("status","--run",run)
                assert held["status"] == "HOLD_UNKNOWN_INTENT_DO_NOT_RESEND"
                print("  HOLD verified: an unconfirmed intent is not repeated.")
                unknown_demo = True
            op = packet["operation_id"]
            actor = "offline:"+packet["role"]
            admission = {"adapter":"offline-test","operation_id":op,"actor":actor,"status":"admitted"}
            cli("admit","--run",run,"--evidence",put(key+"-admission.json",admission))
            inputs = {Path(x["path"]).name:(root/x["path"]).read_text() for x in packet["inputs"]}
            if key == "scope":
                text = inputs["synthetic-request.txt"]
            elif key == "count":
                text = str(len(set(inputs["colors.txt"].split())))+"\n"
            elif key == "verify-count":
                assert inputs["count.md"] == "2\n"
                text = "Verified actual distinct count: 2\n"
            elif key == "deliver":
                assert inputs["verify-count.md"] == "Verified actual distinct count: 2\n"
                text = inputs["count.md"]
            else:
                raise AssertionError(key)
            out = root / packet["output_root"] / packet["outputs"][0]["path"]
            out.write_text(text, encoding="utf-8")
            evidence = {"adapter":"offline-test","operation_id":op,"actor":actor,
                        "status":"completed","artifacts":[ref(out)]}
            path = put(key+"-completion.json",evidence)
            cli("complete","--run",run,"--evidence",path)
            replay = cli("complete","--run",run,"--evidence",path)
            assert replay["status"] == "ALREADY_COMPLETED_VERIFIED"
            print(f"  {key}: completed, verified, duplicate receipt safely recognized")
        verified = cli("verify","--run",run)
        assert verified["status"] == "COMPLETE_LOCAL_CANDIDATE"
        assert len(verified["completed_nodes"]) == 4
        actual = (run/"deliver/staging/deliver.md").read_text()
        assert actual == "2\n"
        assert len(list(run.rglob("receipt.json"))) == 4
        print(f"Result: {actual.strip()} distinct colors; 4 immutable completion receipts.")
        print("No native/model calls, business acceptance, or external effects. Temporary workspace removed.")

if __name__ == "__main__":
    run_demo()
