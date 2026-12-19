from __future__ import annotations
import hashlib,json,os
from pathlib import Path
from .config import mesh_home

SKIP_DIRS={".git",".hg",".svn","node_modules","venv",".venv","__pycache__","dist","build","target"}
SKIP_NAMES={".env",".env.local",".env.production","id_rsa","id_ed25519","credentials.json","secrets.json"}
TEXT_SUFFIXES={".py",".js",".ts",".tsx",".jsx",".java",".go",".rs",".c",".h",".cpp",".cs",".php",".rb",".sh",".ps1",".bat",".cmd",".yml",".yaml",".toml",".ini",".cfg",".conf",".json",".md",".txt",".html",".css",".sql",".graphql",".proto",".xml"}
def approved_roots():
    raw=os.getenv("JARVIS_INGEST_ROOTS","")
    return [Path(x.strip()).expanduser().resolve() for x in raw.split(os.pathsep) if x.strip()]
def ingest_path(path:str,max_files:int=20000,max_bytes:int=2000000,max_content_bytes:int=20000000)->dict:
    target=Path(path).expanduser().resolve()
    roots=approved_roots()
    if not roots: raise PermissionError("Set JARVIS_INGEST_ROOTS to explicit local folders JARVIS may index")
    if not any(target==r or r in target.parents for r in roots): raise PermissionError("Path is outside JARVIS_INGEST_ROOTS")
    if not target.is_dir(): raise NotADirectoryError(str(target))
    rows=[]; total=0; content_total=0
    for base,dirs,files in os.walk(target):
        dirs[:]=[d for d in dirs if d not in SKIP_DIRS and not d.startswith(".jarvis")]
        for name in files:
            p=Path(base)/name
            if name.lower() in SKIP_NAMES or name.lower().endswith((".pem",".key",".p12",".pfx",".kdbx")): continue
            try:
                size=p.stat().st_size
                if size>max_bytes: continue
                raw=p.read_bytes()
                row={"path":str(p.relative_to(target)),"size":size,"sha256":hashlib.sha256(raw).hexdigest()}
                if p.suffix.lower() in TEXT_SUFFIXES and content_total<max_content_bytes:
                    try:
                        text=raw.decode("utf-8")
                        if "\x00" not in text:
                            text=text[:min(len(text),max_content_bytes-content_total)]
                            row["text"]=text
                            content_total+=len(text.encode("utf-8"))
                    except UnicodeDecodeError: pass
                rows.append(row); total+=size
                if len(rows)>=max_files: break
            except (OSError,PermissionError): continue
        if len(rows)>=max_files: break
    key=hashlib.sha256(str(target).encode()).hexdigest()[:16]
    out=mesh_home()/"indexes"/(key+".json"); out.parent.mkdir(parents=True,exist_ok=True)
    doc={"root":str(target),"file_count":len(rows),"total_bytes":total,"indexed_text_bytes":content_total,"files":rows,
         "policy":"local-only text index; no upload; secret-named files and binary files excluded; no code executed"}
    out.write_text(json.dumps(doc,indent=2),encoding="utf-8")
    return {"root":str(target),"file_count":len(rows),"total_bytes":total,"indexed_text_bytes":content_total,"index":str(out),"uploaded":False,"executed":False}
