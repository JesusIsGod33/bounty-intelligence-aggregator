from __future__ import annotations
import base64,json,os,time,urllib.error,urllib.parse,urllib.request
from .config import github_token,repository_allowlist

class GitHubError(RuntimeError): pass

class GitHubClient:
    """GitHub REST client; permissions and quotas are always enforced by GitHub."""
    def __init__(self,token=None):
        self.token=token or github_token()
        self.base=os.getenv("GITHUB_API_URL","https://api.github.com").rstrip("/")
        self.version=os.getenv("GITHUB_API_VERSION","2022-11-28")
        self.rate={}
    def request(self,method,path,payload=None,retry=True):
        if not path.startswith("/") or ".." in path.split("/"): raise ValueError("Invalid API path")
        data=json.dumps(payload).encode() if payload is not None else None
        req=urllib.request.Request(self.base+path,data=data,method=method,headers={
            "Authorization":"Bearer "+self.token,"Accept":"application/vnd.github+json",
            "X-GitHub-Api-Version":self.version,"User-Agent":"jarvis-capability-mesh/0.1",
            **({"Content-Type":"application/json"} if data else {})})
        try:
            with urllib.request.urlopen(req,timeout=45) as r:
                self.rate={k:v for k,v in r.headers.items() if k.lower().startswith("x-ratelimit-")}
                raw=r.read()
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            h=dict(e.headers.items()) if e.headers else {}
            self.rate={k:v for k,v in h.items() if k.lower().startswith("x-ratelimit-")}
            detail=e.read(3000).decode("utf-8","replace")
            if retry and e.code in (403,429) and h.get("X-RateLimit-Reset"):
                delay=max(0,min(45,int(h["X-RateLimit-Reset"])-int(time.time())))
                if delay: time.sleep(delay); return self.request(method,path,payload,False)
            raise GitHubError(f"GitHub HTTP {e.code}: {detail}; rate={self.rate}") from None
        except urllib.error.URLError as e: raise GitHubError(f"Network error: {e.reason}") from None
    @staticmethod
    def repo(owner,repo):
        if not owner or not repo or any("/" in x or x in (".","..") for x in (owner,repo)): raise ValueError("Invalid owner/repo")
        full=f"{owner}/{repo}".lower(); allow=repository_allowlist()
        if not allow or full not in allow: raise PermissionError(f"{full} is not explicitly approved in GITHUB_REPOSITORY_ALLOWLIST")
        return urllib.parse.quote(owner)+"/"+urllib.parse.quote(repo)
    def list_repositories(self,visibility="all"):
        out=[]; page=1
        while True:
            batch=self.request("GET",f"/user/repos?visibility={urllib.parse.quote(visibility)}&per_page=100&page={page}&sort=updated")
            out.extend(batch)
            if len(batch)<100:return out
            page+=1
    def get_repository(self,owner,repo): return self.request("GET",f"/repos/{self.repo(owner,repo)}")
    def get_tree(self,owner,repo,ref="HEAD"):
        return self.request("GET",f"/repos/{self.repo(owner,repo)}/git/trees/{urllib.parse.quote(ref,safe='')}?recursive=1")
    def get_file(self,owner,repo,path,ref=None):
        p="/".join(urllib.parse.quote(x,safe="") for x in path.split("/"))
        return self.request("GET",f"/repos/{self.repo(owner,repo)}/contents/{p}"+("?ref="+urllib.parse.quote(ref) if ref else ""))
    def search_code(self,query,per_page=30):
        return self.request("GET","/search/code?q="+urllib.parse.quote(query)+"&per_page="+str(max(1,min(100,per_page))))
    def list_branches(self,owner,repo): return self.request("GET",f"/repos/{self.repo(owner,repo)}/branches?per_page=100")
    def create_branch(self,owner,repo,branch,from_sha):
        if not branch or branch.startswith("-") or ".." in branch: raise ValueError("Invalid branch")
        return self.request("POST",f"/repos/{self.repo(owner,repo)}/git/refs",{"ref":"refs/heads/"+branch,"sha":from_sha})
    def commit_file(self,owner,repo,path,content,message,branch):
        if branch in ("main","master") or not branch: raise PermissionError("Direct default-branch commits are blocked")
        try: old=self.get_file(owner,repo,path,branch)
        except GitHubError as e:
            if "HTTP 404" not in str(e): raise
            old=None
        body={"message":message,"content":base64.b64encode(content.encode()).decode(),"branch":branch}
        if old and old.get("sha"): body["sha"]=old["sha"]
        p="/".join(urllib.parse.quote(x,safe="") for x in path.split("/"))
        return self.request("PUT",f"/repos/{self.repo(owner,repo)}/contents/{p}",body)
    def create_draft_pr(self,owner,repo,title,head,base,body=""):
        return self.request("POST",f"/repos/{self.repo(owner,repo)}/pulls",{"title":title,"head":head,"base":base,"body":body,"draft":True})
    def rate_limit(self): return self.request("GET","/rate_limit")

    def list_commits(self,owner,repo,per_page=30):
        return self.request("GET",f"/repos/{self.repo(owner,repo)}/commits?per_page={max(1,min(100,per_page))}")
    def list_releases(self,owner,repo):
        return self.request("GET",f"/repos/{self.repo(owner,repo)}/releases?per_page=100")
    def list_tags(self,owner,repo):
        return self.request("GET",f"/repos/{self.repo(owner,repo)}/tags?per_page=100")
    def list_workflow_runs(self,owner,repo,per_page=30):
        return self.request("GET",f"/repos/{self.repo(owner,repo)}/actions/runs?per_page={max(1,min(100,per_page))}")
    def list_security_advisories(self,owner,repo):
        return self.request("GET",f"/repos/{self.repo(owner,repo)}/dependabot/alerts?per_page=100")
    def search_issues(self,query,per_page=30):
        return self.request("GET","/search/issues?q="+urllib.parse.quote(query)+"&per_page="+str(max(1,min(100,per_page))))
    def list_issues(self,owner,repo,state="open",per_page=50):
        state=state if state in ("open","closed","all") else "open"
        return self.request("GET",f"/repos/{self.repo(owner,repo)}/issues?state={state}&per_page={max(1,min(100,per_page))}")
    def list_pull_requests(self,owner,repo,state="open",per_page=50):
        state=state if state in ("open","closed","all") else "open"
        return self.request("GET",f"/repos/{self.repo(owner,repo)}/pulls?state={state}&per_page={max(1,min(100,per_page))}")
    def get_commit(self,owner,repo,ref):
        return self.request("GET",f"/repos/{self.repo(owner,repo)}/commits/{urllib.parse.quote(ref,safe='')}")
    def compare_commits(self,owner,repo,base,head):
        return self.request("GET",f"/repos/{self.repo(owner,repo)}/compare/{urllib.parse.quote(base,safe='')}...{urllib.parse.quote(head,safe='')}")
