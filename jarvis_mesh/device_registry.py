import json,secrets,time
from .config import mesh_home

class DeviceRegistry:
    def __init__(self,path=None):
        self.path=path or mesh_home()/"devices.json"
        self.path.parent.mkdir(parents=True,exist_ok=True)
        if not self.path.exists(): self.path.write_text("{}",encoding="utf-8")
    def read(self): return json.loads(self.path.read_text(encoding="utf-8"))
    def write(self,d):
        t=self.path.with_suffix(".tmp"); t.write_text(json.dumps(d,indent=2),encoding="utf-8"); t.replace(self.path)
    def pair(self,name,address,secret):
        if not name or not address.startswith("https://") or len(secret)<32: raise ValueError("name and HTTPS address required; secret must be >=32 chars")
        d=self.read(); key=secrets.token_hex(8)
        d[key]={"name":name,"address":address,"secret":secret,"created_at":time.time(),"enabled":True,"last_seen":None}
        self.write(d); return {"device_id":key,"name":name,"address":address}
    def list(self): return [{"device_id":k,**{a:b for a,b in v.items() if a!="secret"}} for k,v in self.read().items()]
    def get(self,key):
        v=self.read().get(key)
        if not v or not v.get("enabled"): raise KeyError("Unknown/disabled device")
        return v
    def disable(self,key):
        d=self.read()
        if key not in d: raise KeyError(key)
        d[key]["enabled"]=False; self.write(d)
