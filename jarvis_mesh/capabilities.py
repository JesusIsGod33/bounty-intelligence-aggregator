from dataclasses import dataclass,asdict
@dataclass(frozen=True)
class Capability:
 name:str
 description:str
 risk:str
 input_schema:dict
 source:str="jarvis-mesh"
class CapabilityRegistry:
 def __init__(self): self.items={}
 def register(self,cap,fn=None):
  if cap.name in self.items: raise ValueError("duplicate capability")
  self.items[cap.name]=(cap,fn)
 def describe(self): return [asdict(x[0]) for x in self.items.values()]
 def call(self,name,args):
  if name not in self.items: raise KeyError(name)
  fn=self.items[name][1]
  if fn is None: raise PermissionError("metadata-only capability")
  if not isinstance(args,dict): raise TypeError("arguments must be object")
  return fn(**args)
