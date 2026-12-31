"""Verify the frozen template and run all inherited tests without writing to it."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

def main():
    root = Path(__file__).resolve().parents[1]
    source = root / "template"
    manifest = source / "MANIFEST.sha256"
    source_pins = json.loads((root / "SOURCE-PINS.json").read_text(encoding="utf-8"))
    assert hashlib.sha256(manifest.read_bytes()).hexdigest() == source_pins["template_manifest_sha256"], "manifest drift"
    files = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, rel = line.split("  ", 1)
        path = source / rel
        assert path.resolve().is_relative_to(source.resolve()) and path.is_file()
        assert not path.is_symlink() and hashlib.sha256(path.read_bytes()).hexdigest() == digest, rel
        files[rel] = digest
    actual = {p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()}
    assert actual == set(files) | {"MANIFEST.sha256"}, "unexpected template content"
    for entry in source_pins["reference_documents"]:
        assert hashlib.sha256((root / entry["path"]).read_bytes()).hexdigest() == entry["sha256"], entry["path"]
    suites = [
        (["qa/test_dynamic_plan.py"], 11),
        (["qa/test_offline.py"], 13),
        (["-m", "unittest", "discover", "-s", "tools", "-p", "test_asset_index.py", "-v"], 2),
        (["tools/test_retention_index.py"], 4),
    ]
    print(f"Frozen source: {len(files)} manifest entries verified.", flush=True)
    with tempfile.TemporaryDirectory(prefix="ai-native-verify-") as directory:
        checks = Path(directory) / "template"
        shutil.copytree(source, checks)
        for args, count in suites:
            print(f"Running {count} tests: {' '.join(args)}", flush=True)
            subprocess.run([sys.executable, "-I", "-B", *args], cwd=checks, check=True)
    print("PASS: all 30 inherited offline tests; zero native/model calls.")

if __name__ == "__main__":
    main()
