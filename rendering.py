from xml.etree.ElementTree import Element,SubElement,tostring
from fastapi.responses import Response
from fastapi import HTTPException

def render_svg(shapes):
    root=Element("svg",{"xmlns":"http://www.w3.org/2000/svg","viewBox":"0 0 1000 600"})
    SubElement(root,"rect",{"width":"1000","height":"600","fill":"#fff"})
    for s in shapes.values():
        x,y=s["x"],s["y"]
        color=s.get("color") or ("#f4dc93" if s["kind"]=="note" else "#b6dad4")
        SubElement(root,"rect",{"x":str(x),"y":str(y),"width":"100","height":"50","rx":"6","fill":color,"stroke":"#526b66"})
        SubElement(root,"text",{"x":str(x+7),"y":str(y+27),"font-size":"12"}).text=s["text"][:15]
    return tostring(root,encoding="unicode")

def install_rendering(app,boards,lock):
    @app.get("/boards/{board}/export.svg")
    def export(board:str):
        with lock:
            if board not in boards:raise HTTPException(404,"Board not found")
            svg=render_svg(boards[board]["shapes"])
        return Response(svg,media_type="image/svg+xml",headers={"Content-Disposition":"attachment; filename=board.svg"})
