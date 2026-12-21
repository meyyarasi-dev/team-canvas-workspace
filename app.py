from pathlib import Path
from threading import RLock
from uuid import uuid4
from typing import Literal
from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel,Field
class Shape(BaseModel):
    kind:Literal["note","rectangle"]="note"
    x:int=Field(ge=0,le=900); y:int=Field(ge=0,le=550)
    text:str=Field(default="",max_length=100)
class Change(BaseModel):
    version:int=Field(ge=0)
    op:Literal["create","move","delete"]
    id:str|None=None
    shape:Shape|None=None
def create_app(db=None):
    from history import BoardHistory,install_history
    history=BoardHistory(db)
    app=FastAPI(title="Team Canvas Workspace"); boards=history.latest(); lock=RLock()
    @app.get("/")
    def home():return FileResponse(Path(__file__).with_name("index.html"))
    @app.post("/boards",status_code=201)
    def create():
        with lock:
            ident=uuid4().hex; boards[ident]={"version":0,"shapes":{}}; history.record(ident,boards[ident]); return {"id":ident}
    @app.get("/boards/{ident}")
    def get(ident:str):
        with lock:
            if ident not in boards:raise HTTPException(404,"Board not found")
            b=boards[ident];return {"version":b["version"],"shapes":[{"id":i,**s} for i,s in b["shapes"].items()]}
    @app.post("/boards/{ident}/changes")
    def change(ident:str,c:Change):
        with lock:
            if ident not in boards:raise HTTPException(404,"Board not found")
            b=boards[ident]
            if c.version!=b["version"]:raise HTTPException(409,"Refresh board and retry")
            if c.op=="create":
                if not c.shape:raise HTTPException(422,"Shape required")
                if len(b["shapes"])>=400:raise HTTPException(409,"Board full")
                b["shapes"][uuid4().hex]=c.shape.model_dump()
            else:
                if c.id not in b["shapes"]:raise HTTPException(404,"Shape not found")
                if c.op=="delete":del b["shapes"][c.id]
                else:
                    if not c.shape:raise HTTPException(422,"Shape required")
                    b["shapes"][c.id]=c.shape.model_dump()
            b["version"]+=1
            history.record(ident,b)
            return {"version":b["version"]}
    install_history(app,boards,lock,history)
    from batch_edit import install_batch
    from rendering import install_rendering
    install_batch(app,boards,lock,history)
    install_rendering(app,boards,lock)
    return app
import os
app=create_app(os.getenv("CANVAS_DB","canvas.db"))
