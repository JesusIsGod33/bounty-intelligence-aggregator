import tempfile,unittest
from pathlib import Path
from jarvis_mesh.capabilities import Capability,CapabilityRegistry
from jarvis_mesh.device_registry import DeviceRegistry
from jarvis_mesh.github_client import GitHubClient
class Tests(unittest.TestCase):
 def test_registry_call_and_duplicate(self):
  r=CapabilityRegistry();r.register(Capability("sum","sum","read",{}),lambda a,b:a+b)
  self.assertEqual(r.call("sum",{"a":2,"b":3}),5)
  with self.assertRaises(ValueError):r.register(Capability("sum","sum","read",{}))
 def test_device_secret_hidden_and_disable(self):
  with tempfile.TemporaryDirectory() as d:
   r=DeviceRegistry(Path(d)/"devices.json");x=r.pair("spine","https://100.64.0.2:8765","z"*48)
   self.assertNotIn("secret",r.list()[0]);self.assertEqual(r.get(x["device_id"])["secret"],"z"*48)
   r.disable(x["device_id"])
   with self.assertRaises(KeyError):r.get(x["device_id"])
 def test_default_branch_write_blocked(self):
  with self.assertRaises(PermissionError):GitHubClient(token="not-used").commit_file("owner","repo","a","b","m","main")
if __name__=="__main__":unittest.main()
