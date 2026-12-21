import unittest
from fastapi.testclient import TestClient
from app import create_app
class BoardTests(unittest.TestCase):
 def test_conflict_and_delete(self):
  c=TestClient(create_app()); b=c.post("/boards").json()["id"]
  url=f"/boards/{b}/changes"; change={"version":0,"op":"create","shape":{"x":10,"y":20,"text":"hello"}}
  self.assertEqual(c.post(url,json=change).status_code,200)
  self.assertEqual(c.post(url,json=change).status_code,409)
  shape=c.get(f"/boards/{b}").json()["shapes"][0]
  self.assertEqual(c.post(url,json={"version":1,"op":"delete","id":shape["id"]}).status_code,200)
  self.assertEqual(c.get(f"/boards/{b}").json()["shapes"],[])
