import json
import sqlite3
from contextlib import closing
from fastapi import HTTPException
from pydantic import BaseModel, Field

class Annotation(BaseModel):
    author: str = Field(min_length=1,max_length=80)
    message: str = Field(min_length=1,max_length=500)

class Restore(BaseModel):
    version: int = Field(ge=0)
    expected_version: int = Field(ge=0)

class BoardHistory:
    def __init__(self, db=None):
        self.db=db
        self.revisions={}
        self.notes={}
        if db:
            with closing(sqlite3.connect(db)) as c:
                c.executescript('''
                CREATE TABLE IF NOT EXISTS revisions(board TEXT,version INTEGER,state TEXT,PRIMARY KEY(board,version));
                CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY,board TEXT,author TEXT,message TEXT);
                ''')
                for board,version,state in c.execute("SELECT board,version,state FROM revisions ORDER BY version"):
                    self.revisions.setdefault(board,{})[version]=json.loads(state)
                for board,author,message in c.execute("SELECT board,author,message FROM notes ORDER BY id"):
                    self.notes.setdefault(board,[]).append({"author":author,"message":message})

    def latest(self):
        return {b:json.loads(json.dumps(versions[max(versions)])) for b,versions in self.revisions.items()}

    def record(self, board, state):
        snapshot=json.dumps(state)
        if self.db:
            with closing(sqlite3.connect(self.db)) as c:
                c.execute("INSERT INTO revisions VALUES(?,?,?)",(board,state["version"],snapshot));c.commit()
        self.revisions.setdefault(board,{})[state["version"]]=json.loads(snapshot)

    def add_note(self,board,item):
        note=item.model_dump()
        if self.db:
            with closing(sqlite3.connect(self.db)) as c:
                c.execute("INSERT INTO notes(board,author,message) VALUES(?,?,?)",(board,item.author,item.message));c.commit()
        self.notes.setdefault(board,[]).append(note)
        return note

def install_history(app,boards,lock,history):
    def require(board):
        if board not in boards:raise HTTPException(404,"Board not found")
    @app.get("/boards/{board}/history")
    def revisions(board:str):
        with lock:
            require(board)
            return [{"version":v,"shapes":len(s["shapes"])} for v,s in sorted(history.revisions[board].items(),reverse=True)]
    @app.get("/boards/{board}/snapshot/{version}")
    def snapshot(board:str, version:int):
        with lock:
            require(board)
            state=history.revisions[board].get(version)
            if state is None:raise HTTPException(404,"Revision not found")
            return state
    @app.post("/boards/{board}/restore")
    def restore(board:str, item:Restore):
        with lock:
            require(board)
            if boards[board]["version"]!=item.expected_version:raise HTTPException(409,"Version conflict")
            old=history.revisions[board].get(item.version)
            if old is None:raise HTTPException(404,"Revision not found")
            state={"version":item.expected_version+1,"shapes":json.loads(json.dumps(old["shapes"]))}
            history.record(board,state);boards[board]=state
            return {"version":state["version"]}
    @app.post("/boards/{board}/comments",status_code=201)
    def add_comment(board:str,item:Annotation):
        with lock:
            require(board)
            return history.add_note(board,item)
    @app.get("/boards/{board}/comments")
    def comments(board:str):
        with lock:
            require(board)
            return history.notes.get(board,[])
