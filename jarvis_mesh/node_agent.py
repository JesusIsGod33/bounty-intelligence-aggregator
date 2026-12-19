import hashlib,hmac,json,os,subprocess,time,secrets
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
from .config import repo_root

TASKS={
 "health":lambda:["python","--version"],
 "git_status":lambda:["git","status","--short","--branch"],
 "semgrep":lambda:["semgrep","scan","--config","auto","--metrics=off","."],
 "bandit":lambda:["bandit","-r",".","-f","json"],
 "trivy_fs":lambda:["trivy","fs","--scanners","vuln,misconfig,secret","--format","json","."],
 "pytest":lambda:["python","-m","pytest","-q"]
}
def handler(secret,root):
 seen_nonces=set()
 class H(BaseHTTPRequestHandler):
  def log_message(self,*a): pass
  def sendj(self,code,obj):
   b=json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
  def do_GET(self):
   if self.path!="/health": return self.sendj(404,{"error":"not found"})
   self.sendj(200,{"status":"online","tasks":sorted(TASKS),"node":os.getenv("HOSTNAME") or os.getenv("COMPUTERNAME") or "worker"})
  def do_POST(self):
   if self.path!="/run": return self.sendj(404,{"error":"not found"})
   raw=self.rfile.read(min(int(self.headers.get("Content-Length","0")),16000))
   sig=self.headers.get("X-Jarvis-Signature","")
   if not hmac.compare_digest(sig,hmac.new(secret.encode(),raw,hashlib.sha256).hexdigest()): return self.sendj(401,{"error":"bad signature"})
   try:
    d=json.loads(raw)
    if abs(time.time()-int(d["timestamp"]))>90: return self.sendj(401,{"error":"stale request"})
    nonce=d.get("nonce","")
    if not nonce or nonce in seen_nonces: return self.sendj(401,{"error":"missing or replayed nonce"})
    seen_nonces.add(nonce)
    if len(seen_nonces)>10000: seen_nonces.clear(); seen_nonces.add(nonce)
    if d["task"] not in TASKS: return self.sendj(403,{"error":"task not allowlisted"})
    if d["task"]=="pytest" and os.getenv("JARVIS_ALLOW_CODE_EXECUTION")!="1": return self.sendj(403,{"error":"pytest executes repository code; set JARVIS_ALLOW_CODE_EXECUTION=1 only for trusted workspaces"})
    cwd=Path(d["workspace"]).expanduser().resolve(); base=root.resolve()
    if cwd!=base and base not in cwd.parents: return self.sendj(403,{"error":"workspace outside worker root"})
    if not cwd.is_dir(): return self.sendj(404,{"error":"workspace missing"})
    p=subprocess.run(TASKS[d["task"]](),cwd=str(cwd),capture_output=True,text=True,timeout=900,shell=False)
    self.sendj(200,{"task":d["task"],"exit_code":p.returncode,"stdout":p.stdout[-20000:],"stderr":p.stderr[-10000:]})
   except subprocess.TimeoutExpired: self.sendj(408,{"error":"timeout"})
   except Exception as e: self.sendj(400,{"error":str(e)})
 return H

def serve():
 secret=os.getenv("JARVIS_NODE_SHARED_SECRET","")
 if len(secret)<32: raise RuntimeError("JARVIS_NODE_SHARED_SECRET must be at least 32 characters")
 host=os.getenv("JARVIS_NODE_HOST","127.0.0.1"); port=int(os.getenv("JARVIS_NODE_PORT","8765"))
 if host not in ("127.0.0.1","localhost","::1") and not (os.getenv("JARVIS_NODE_TLS_CERT") and os.getenv("JARVIS_NODE_TLS_KEY")):
  raise RuntimeError("Remote bind requires TLS; alternatively terminate TLS with Tailscale Serve")
 server=HTTPServer((host,port),handler(secret,repo_root()))
 if os.getenv("JARVIS_NODE_TLS_CERT") and os.getenv("JARVIS_NODE_TLS_KEY"):
  import ssl
  ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(os.environ["JARVIS_NODE_TLS_CERT"],os.environ["JARVIS_NODE_TLS_KEY"])
  server.socket=ctx.wrap_socket(server.socket,server_side=True)
 print(f"Node online {host}:{port}; root={repo_root()}; tasks={','.join(TASKS)}")
 server.serve_forever()
