from __future__ import annotations
import hashlib,json,os
from pathlib import Path
from .config import mesh_home

SKIP={".git",".hg",".svn","node_modules","venv",".venv","__pycache__","dist","build","target"}
def approved_roots():
    raw=os.getenv("JARVIS_INGEST_ROOTS","")
    return [Path(x.strip()).expanduser().resolve() for x in raw.split(os.pathsep) if x.strip()]
def ingest_path(path:str,max_files:int=20000,max_bytes:int=2_000_000)->dict:
    target=Path(path).expanduser().resolve()
    roots=approved_roots()
    if not roots: raise PermissionError("Set JARVIS_INGEST_ROOTS to explicit local folders JARVIS may index")
    if not any(target==r or r in target.parents for r in roots): raise PermissionError("Path is outside JARVIS_INGEST_ROOTS")
    if not target.is_dir(): raise NotADirectoryError(str(target))
    rows=[]; total=0
    for base,dirs,files in os.walk(target):
        dirs[:]=[d for d in dirs if d not in SKIP and not d.startswith(".jarvis")]
        for name in files:
            p=Path(base)/name
            try:
                size=p.stat().st_size
                if size>max_bytes: continue
                digest=hashlib.sha256(p.read_bytes()).hexdigest()
                rows.append({"path":str(p.relative_to(target)),"size":size,"sha256":digest})
                total+=size
                if len(rows)>=max_files: break
            except (OSError,PermissionError): continue
        if len(rows)>=max_files: break
    key=hashlib.sha256(str(target).encode()).hexdigest()[:16]
    out=mesh_home()/"indexes"/(key+".json"); out.parent.mkdir(parents=True,exist_ok=True)
    doc={"root":str(target),"file_count":len(rows),"total_bytes":total,"files":rows,
         "policy":"metadata/hash index only; no files executed; contents are not uploaded"}
    out.write_text(json.dumps(doc,indent=2),encoding="utf-8")
    return {"root":str(target),"file_count":len(rows),"total_bytes":total,"index":str(out),"executed":False}
