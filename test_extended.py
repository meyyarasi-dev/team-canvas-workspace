import tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app import create_app
class RevisionTests(unittest.TestCase):
 def test_restore_and_persistence(self):
  with tempfile.TemporaryDirectory() as d:
   db=str(Path(d)/"canvas.db")
   c=TestClient(create_app(db));i=c.post("/boards").json()["id"];p=f"/boards/{i}"
   c.post(p+"/changes",json={"version":0,"op":"create","shape":{"x":5,"y":7}})
   c.post(p+"/comments",json={"author":"Tester","message":"Review"})
   c=TestClient(create_app(db));self.assertEqual(c.get(p).json()["version"],1)
   self.assertEqual(c.post(p+"/restore",json={"version":0,"expected_version":0}).status_code,409)
   self.assertEqual(c.post(p+"/restore",json={"version":0,"expected_version":1}).json()["version"],2)
   self.assertEqual(c.get(p).json()["shapes"],[])
   self.assertEqual(len(c.get(p+"/history").json()),3)
   self.assertEqual(c.get(p+"/comments").json()[0]["message"],"Review")
