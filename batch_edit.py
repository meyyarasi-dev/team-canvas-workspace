from copy import deepcopy
from uuid import uuid4
from fastapi import HTTPException
from pydantic import BaseModel,Field
from typing import Literal

class Edit(BaseModel):
    op:Literal["delete","move","label"]
    id:str
    x:int|None=Field(default=None,ge=0,le=900)
    y:int|None=Field(default=None,ge=0,le=550)
    text:str|None=Field(default=None,max_length=100)
class Batch(BaseModel):
    version:int=Field(ge=0)
    edits:list[Edit]=Field(min_length=1,max_length=50)

def install_batch(app,boards,lock,history):
    @app.post("/boards/{board}/batch")
    def batch(board:str,p:Batch):
        with lock:
            if board not in boards:raise HTTPException(404,"Board not found")
            old=boards[board]
            if old["version"]!=p.version:raise HTTPException(409,"Version conflict")
            state=deepcopy(old)
            for e in p.edits:
                if e.id not in state["shapes"]:raise HTTPException(404,"Shape not found")
                if e.op=="delete":del state["shapes"][e.id]
                elif e.op=="move":
                    if e.x is None or e.y is None:raise HTTPException(422,"Coordinates required")
                    state["shapes"][e.id].update(x=e.x,y=e.y)
                else:
                    if e.text is None:raise HTTPException(422,"Text required")
                    state["shapes"][e.id]["text"]=e.text
            state["version"]+=1
            history.record(board,state);boards[board]=state
            return {"version":state["version"],"applied":len(p.edits)}
    @app.post("/boards/{board}/duplicate",status_code=201)
    def duplicate(board:str):
        with lock:
            if board not in boards:raise HTTPException(404,"Board not found")
            ident=uuid4().hex
            state={"version":0,"shapes":{uuid4().hex:deepcopy(s) for s in boards[board]["shapes"].values()}}
            history.record(ident,state);boards[ident]=state
            return {"id":ident,"shapes":len(state["shapes"])}
