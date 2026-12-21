"""Run against a locally started application; creates only demonstration data."""
import os,json,time
import httpx

def show(data):
    print(json.dumps(data,indent=2,ensure_ascii=False))

def main():
    base=os.getenv("APP_URL","http://127.0.0.1:8000")
    with httpx.Client(base_url=base,timeout=70,headers={}) as client:
        def get(path):
            r=client.get(path);r.raise_for_status();return r.json()
        def post(path,payload=None):
            r=client.post(path,json=payload);r.raise_for_status();return r.json()
        board=post("/boards")["id"]
        post(f"/boards/{board}/changes",{"version":0,"op":"create","shape":{"x":90,"y":90,"text":"Roadmap"}})
        shape=get(f"/boards/{board}")["shapes"][0]["id"]
        post(f"/boards/{board}/batch",{"version":1,"edits":[{"op":"move","id":shape,"x":200,"y":150},{"op":"label","id":shape,"text":"Milestone"}]})
        show(post(f"/boards/{board}/duplicate"))
        print(client.get(f"/boards/{board}/export.svg").text)

if __name__=="__main__":
    main()
