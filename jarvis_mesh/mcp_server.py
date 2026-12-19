import json,sys
from .github_client import GitHubClient
from .ingest import ingest_repository
from .capabilities import Capability,CapabilityRegistry
def build():
 r=CapabilityRegistry()
 def add(name,desc,risk,schema,fn): r.register(Capability(name,desc,risk,schema),fn)
 add("github.list_repositories","List repositories visible to token","read",{"type":"object","properties":{}},lambda:GitHubClient().list_repositories())
 add("github.get_repository","Get repository metadata","read",{"type":"object","required":["owner","repo"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"}}},lambda owner,repo:GitHubClient().get_repository(owner,repo))
 add("github.get_tree","Read repository tree","read",{"type":"object","required":["owner","repo"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"ref":{"type":"string"}}},lambda owner,repo,ref="HEAD":GitHubClient().get_tree(owner,repo,ref))
 add("github.search_code","Search code","read",{"type":"object","required":["query"],"properties":{"query":{"type":"string"}}},lambda query:GitHubClient().search_code(query))
 add("github.rate_limit","Read API quota status","read",{"type":"object","properties":{}},lambda:GitHubClient().rate_limit())
 add("github.create_branch","Create feature branch from commit SHA","write",{"type":"object","required":["owner","repo","branch","from_sha"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"branch":{"type":"string"},"from_sha":{"type":"string"}}},lambda **kw:GitHubClient().create_branch(**kw))
 add("github.commit_file","Commit file on feature branch; main/master blocked","write",{"type":"object","required":["owner","repo","path","content","message","branch"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"path":{"type":"string"},"content":{"type":"string"},"message":{"type":"string"},"branch":{"type":"string"}}},lambda **kw:GitHubClient().commit_file(**kw))
 add("github.create_draft_pr","Create draft pull request","write",{"type":"object","required":["owner","repo","title","head","base"],"properties":{"owner":{"type":"string"},"repo":{"type":"string"},"title":{"type":"string"},"head":{"type":"string"},"base":{"type":"string"},"body":{"type":"string"}}},lambda **kw:GitHubClient().create_draft_pr(**kw))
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
