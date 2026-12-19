import json,sys,os
from .github_client import GitHubClient
from .ingest import ingest_repository
from .capabilities import Capability,CapabilityRegistry
from .device_registry import DeviceRegistry
from .node_client import run_remote_task
from .path_ingest import ingest_path
def pair_device(name,address,secret_env):
 secret=os.getenv(secret_env,"")
 if len(secret)<32: raise RuntimeError(f"Set {secret_env} in the local MCP server environment to a random secret of at least 32 characters")
 return DeviceRegistry().pair(name,address,secret)
def build():
 r=CapabilityRegistry()
 def add(name,desc,risk,schema,fn): r.register(Capability(name,desc,risk,schema),fn)
 add("github.list_repositories","List repositories visible to token","read",{"type":"object","properties":{}},lambda:GitHubClient().list_repositories())
 add("github.get_repository","Get repository metadata","read",{"type":"object","required":["owner","repo"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"}}},lambda owner,repo:GitHubClient().get_repository(owner,repo))
 add("github.get_tree","Read repository tree","read",{"type":"object","required":["owner","repo"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"ref":{"type":"string"}}},lambda owner,repo,ref="HEAD":GitHubClient().get_tree(owner,repo,ref))
 add("github.search_code","Search code","read",{"type":"object","required":["query"],"properties":{"query":{"type":"string"}}},lambda query:GitHubClient().search_code(query))
 add("github.rate_limit","Read API quota status","read",{"type":"object","properties":{}},lambda:GitHubClient().rate_limit())

 add("github.list_commits","List recent repository commits","read",{"type":"object","required":["owner","repo"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"per_page":{"type":"integer"}}},lambda owner,repo,per_page=30:GitHubClient().list_commits(owner,repo,per_page))
 add("github.list_releases","List releases","read",{"type":"object","required":["owner","repo"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"}}},lambda owner,repo:GitHubClient().list_releases(owner,repo))
 add("github.list_tags","List tags","read",{"type":"object","required":["owner","repo"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"}}},lambda owner,repo:GitHubClient().list_tags(owner,repo))
 add("github.list_workflow_runs","Read Actions workflow runs","read",{"type":"object","required":["owner","repo"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"per_page":{"type":"integer"}}},lambda owner,repo,per_page=30:GitHubClient().list_workflow_runs(owner,repo,per_page))
 add("github.list_security_advisories","Read Dependabot alerts (requires repository permission)","read",{"type":"object","required":["owner","repo"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"}}},lambda owner,repo:GitHubClient().list_security_advisories(owner,repo))
 add("github.search_issues","Search issues and PRs","read",{"type":"object","required":["query"],"properties":{"query":{"type":"string"},"per_page":{"type":"integer"}}},lambda query,per_page=30:GitHubClient().search_issues(query,per_page))
 add("github.list_issues","List repository issues","read",{"type":"object","required":["owner","repo"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"state":{"type":"string"}}},lambda owner,repo,state="open":GitHubClient().list_issues(owner,repo,state))
 add("github.list_pull_requests","List repository pull requests","read",{"type":"object","required":["owner","repo"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"state":{"type":"string"}}},lambda owner,repo,state="open":GitHubClient().list_pull_requests(owner,repo,state))
 add("github.get_commit","Read a commit and its changed files","read",{"type":"object","required":["owner","repo","ref"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"ref":{"type":"string"}}},lambda owner,repo,ref:GitHubClient().get_commit(owner,repo,ref))
 add("github.compare_commits","Compare two refs","read",{"type":"object","required":["owner","repo","base","head"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"base":{"type":"string"},"head":{"type":"string"}}},lambda owner,repo,base,head:GitHubClient().compare_commits(owner,repo,base,head))

 add("github.create_branch","Create feature branch from commit SHA","write",{"type":"object","required":["owner","repo","branch","from_sha"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"branch":{"type":"string"},"from_sha":{"type":"string"}}},lambda **kw:GitHubClient().create_branch(**kw))
 add("github.commit_file","Commit file on feature branch; main/master blocked","write",{"type":"object","required":["owner","repo","path","content","message","branch"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"path":{"type":"string"},"content":{"type":"string"},"message":{"type":"string"},"branch":{"type":"string"}}},lambda **kw:GitHubClient().commit_file(**kw))
 add("github.create_draft_pr","Create draft pull request","write",{"type":"object","required":["owner","repo","title","head","base"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"title":{"type":"string"},"head":{"type":"string"},"base":{"type":"string"},"body":{"type":"string"}}},lambda **kw:GitHubClient().create_draft_pr(**kw))
 add("device.list","List paired worker devices without exposing their secrets","read",{"type":"object","properties":{}},lambda:DeviceRegistry().list())
 add("device.pair","Pair a worker node using its private overlay HTTPS address and a locally configured secret environment-variable name","sensitive-write",{"type":"object","required":["name","address","secret_env"],"properties":{"name":{"type":"string"},"address":{"type":"string"},"secret_env":{"type":"string"}}},lambda name,address,secret_env:pair_device(name,address,secret_env))
 add("device.disable","Disable a paired worker node","write",{"type":"object","required":["device_id"],"properties":{"device_id":{"type":"string"}}},lambda device_id:DeviceRegistry().disable(device_id) or {"disabled":device_id})
 add("device.run_task","Run one allowlisted task on a paired node","remote-execution",{"type":"object","required":["device_id","task","workspace"],"properties":{"device_id":{"type":"string"},"task":{"type":"string","enum":["health","git_status","semgrep","bandit","trivy_fs","pytest"]},"workspace":{"type":"string"}}},lambda device_id,task,workspace:run_remote_task(device_id,task,workspace))
 add("local.ingest_path","Index an explicitly approved local directory; hashes/paths only, no upload or execution","read",{"type":"object","required":["path"],"properties":{"path":{"type":"string"},"max_files":{"type":"integer"},"max_bytes":{"type":"integer"}}},lambda path,max_files=20000,max_bytes=2000000:ingest_path(path,max_files,max_bytes))
 add("repo.ingest","Clone/update repository as source-only knowledge; no code execution","read",{"type":"object","required":["full_name"],"properties":{"full_name":{"type":"string"},"depth":{"type":"integer"}}},lambda full_name,depth=1:ingest_repository(full_name,depth))
 return r
def serve():
 r=build()
 for line in sys.stdin:
  try:
   m=json.loads(line); method=m.get("method"); ident=m.get("id")
   if method=="initialize": result={"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"serverInfo":{"name":"jarvis-capability-mesh","version":"0.1.0"}}
   elif method=="notifications/initialized": continue
   elif method=="ping": result={}
   elif method=="tools/list": result={"tools":[{"name":x["name"],"description":x["description"]+" Risk: "+x["risk"],"inputSchema":x["input_schema"]} for x in r.describe()]}
   elif method=="tools/call":
    p=m.get("params",{})
    try: result={"content":[{"type":"text","text":json.dumps(r.call(p["name"],p.get("arguments",{})),default=str)}],"isError":False}
    except Exception as e: result={"content":[{"type":"text","text":type(e).__name__+": "+str(e)}],"isError":True}
   else:
    if ident is not None: print(json.dumps({"jsonrpc":"2.0","id":ident,"error":{"code":-32601,"message":"Method not found"}}),flush=True)
    continue
   if ident is not None: print(json.dumps({"jsonrpc":"2.0","id":ident,"result":result}),flush=True)
  except Exception as e: print(json.dumps({"jsonrpc":"2.0","id":None,"error":{"code":-32603,"message":str(e)}}),flush=True)
