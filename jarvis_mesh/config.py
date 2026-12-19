from pathlib import Path
import os

def mesh_home():
    p=Path(os.getenv("JARVIS_MESH_HOME") or (Path.home()/".jarvis-mesh")).expanduser().resolve()
    p.mkdir(parents=True,exist_ok=True)
    return p

def repo_root():
    p=Path(os.getenv("JARVIS_REPO_ROOT") or (mesh_home()/"repos")).expanduser().resolve()
    p.mkdir(parents=True,exist_ok=True)
    return p

def github_token():
    v=os.getenv("GITHUB_TOKEN","").strip()
    if not v: raise RuntimeError("GITHUB_TOKEN is not configured")
    return v

def repository_allowlist():
    return {x.strip().lower() for x in os.getenv("GITHUB_REPOSITORY_ALLOWLIST","").split(",") if x.strip()}
