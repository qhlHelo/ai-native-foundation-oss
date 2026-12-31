#!/usr/bin/env python3
"""Build/verify metadata-only asset indexes from explicitly selected files."""
import argparse, hashlib, json, os, stat
from pathlib import Path, PurePosixPath
SCHEMA = "ai-native-asset-index/1"
def clean_relative(s):
    p=PurePosixPath(s)
    if not s or p.is_absolute() or ".." in p.parts or str(p)!=s or s=="." or "\\" in s:
        raise ValueError("unsafe relative path")
    return p
def fingerprint(root, rel):
    p=Path(root).expanduser().absolute()
    if not p.is_dir() or p.is_symlink(): raise ValueError("root missing or symbolic link")
    for part in clean_relative(rel).parts:
        p=p/part
        if p.is_symlink(): raise ValueError("symbolic link not accepted")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb") as f:
        before=os.fstat(f.fileno())
        if not stat.S_ISREG(before.st_mode): raise ValueError("not a regular file")
        digest=hashlib.sha256()
        for buf in iter(lambda:f.read(1024*1024),b""): digest.update(buf)
        after=os.fstat(f.fileno())
        if (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)!=(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns):
            raise ValueError("asset changed while hashing")
        return {"bytes":after.st_size,"sha256":digest.hexdigest()}
def make(request, roots, check=False):
    out={"schema":SCHEMA,"project_id":request["project_id"],"requirement_id":request["requirement_id"],
         "index_revision":request["index_revision"],"roots":request["roots"],"assets":[]}
    if check and request.get("schema")!=SCHEMA: raise ValueError("index schema mismatched")
    if set(out["roots"])!=set(roots): raise ValueError("root mappings incomplete")
    seen=set()
    for entry in request["assets"]:
        fields=("asset_id","asset_version","root_id","relative_path","kind","workflow_node","source","status")
        x={k:entry[k] for k in fields}
        key=(x["asset_id"],x["asset_version"])
        if key in seen: raise ValueError("duplicate asset identity/version")
        seen.add(key)
        actual=fingerprint(roots[x["root_id"]],x["relative_path"])
        expected=entry.get("sha256")
        if expected and actual["sha256"]!=expected: raise ValueError("asset hash mismatch: "+x["asset_id"])
        if check and (entry["bytes"]!=actual["bytes"] or not expected): raise ValueError("asset size/hash mismatch")
        x.update(actual)
        out["assets"].append(x)
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument("action",choices=["build","verify"])
    p.add_argument("file");p.add_argument("--root",action="append",required=True,help="root_id=/authorized/local/directory")
    a=p.parse_args()
    roots=dict(s.split("=",1) for s in a.root)
    request=json.loads(Path(a.file).read_text())
    result=make(request,roots,a.action=="verify")
    print(json.dumps(result,ensure_ascii=False,indent=2)+"\n",end="")
if __name__=="__main__": main()
