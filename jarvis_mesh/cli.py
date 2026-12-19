import argparse,json,os,shutil,sys
from .config import mesh_home,repo_root
from .node_agent import serve as node
from .mcp_server import serve as mcp
from .github_client import GitHubClient
def main():
 p=argparse.ArgumentParser(prog="jarvis-mesh"); s=p.add_subparsers(dest="cmd",required=True)
 for x in ("doctor","mcp","node","repos"): s.add_parser(x)
 i=s.add_parser("ingest"); i.add_argument("repository"); i.add_argument("--depth",type=int,default=1)
 a=p.parse_args()
 if a.cmd=="mcp": return mcp()
 if a.cmd=="node": return node()
 if a.cmd=="doctor":
  d={"python":sys.version.split()[0],"git":shutil.which("git"),"home":str(mesh_home()),"repo_root":str(repo_root()),"github_token_set":bool(os.getenv("GITHUB_TOKEN"))}
  if d["github_token_set"]:
   try:d["rate_limit"]=GitHubClient().rate_limit()
   except Exception as e:d["github_error"]=str(e)
  print(json.dumps(d,indent=2));return
 if a.cmd=="repos": print(json.dumps(GitHubClient().list_repositories(),indent=2));return
 if a.cmd=="ingest":
  from .ingest import ingest_repository
  print(json.dumps(ingest_repository(a.repository,a.depth),indent=2))
if __name__=="__main__":main()
