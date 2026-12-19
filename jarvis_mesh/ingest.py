import json,subprocess
from pathlib import Path
from .config import repo_root
from .github_client import GitHubClient

def run(args,cwd=None):
    p=subprocess.run(args,cwd=str(cwd) if cwd else None,capture_output=True,text=True,timeout=900,shell=False)
    if p.returncode: raise RuntimeError(f"{args[0]} exit={p.returncode}: {(p.stderr or p.stdout)[-2000:]}")
    return p.stdout

def ingest_repository(full_name,depth=1):
    if full_name.count("/")!=1 or any(x in full_name for x in ("..","\\"," ")): raise ValueError("Expected owner/repo")
    owner,repo=full_name.split("/")
    meta=GitHubClient().get_repository(owner,repo)
    if meta.get("disabled") or meta.get("archived"): raise ValueError("Repository disabled or archived")
    root=repo_root(); dest=(root/owner/repo).resolve()
    if root not in dest.parents: raise ValueError("Clone path escaped root")
    dest.parent.mkdir(parents=True,exist_ok=True)
    if (dest/".git").exists():
        run(["git","fetch","--depth",str(max(1,min(depth,50))),"origin"],dest)
        run(["git","pull","--ff-only"],dest); action="updated"
    elif dest.exists(): raise FileExistsError(str(dest))
    else:
        run(["git","clone","--depth",str(max(1,min(depth,50))),meta["clone_url"],str(dest)]); action="cloned"
    files=run(["git","ls-files"],dest).splitlines()
    record={"repository":full_name,"url":meta.get("html_url"),"default_branch":meta.get("default_branch"),
            "head":run(["git","rev-parse","HEAD"],dest).strip(),"file_count":len(files),
            "files":files[:10000],"action":action,"policy":"source-only; repository code was not executed"}
    out=dest/".jarvis-ingestion.json"; out.write_text(json.dumps(record,indent=2),encoding="utf-8")
    return {"path":str(dest),"head":record["head"],"file_count":len(files),"inventory":str(out),"action":action}
