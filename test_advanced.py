import unittest
from fastapi.testclient import TestClient
from app import create_app
class BatchTests(unittest.TestCase):
    def test_atomic_edit_and_duplicate(self):
        c=TestClient(create_app());i=c.post("/boards").json()["id"];p=f"/boards/{i}"
        c.post(p+"/changes",json={"version":0,"op":"create","shape":{"x":5,"y":10,"text":"<tag>"}})
        ident=c.get(p).json()["shapes"][0]["id"]
        edits=[{"op":"move","id":ident,"x":20,"y":30},{"op":"delete","id":"missing"}]
        self.assertEqual(c.post(p+"/batch",json={"version":1,"edits":edits}).status_code,404)
        self.assertEqual(c.get(p).json()["shapes"][0]["x"],5)
        self.assertEqual(c.post(p+"/batch",json={"version":1,"edits":edits[:1]}).json()["version"],2)
        new=c.post(p+"/duplicate").json()["id"]
        self.assertNotEqual(c.get(f"/boards/{new}").json()["shapes"][0]["id"],ident)
        result=c.get(p+"/export.svg")
        self.assertIn("&lt;tag&gt;",result.text)
        self.assertIn("image/svg+xml",result.headers["content-type"])
