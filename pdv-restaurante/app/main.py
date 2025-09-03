from fastapi import FastAPI, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import os, io, csv
from datetime import datetime
from . import models, crud
from .database import SessionLocal, engine, Base

Base.metadata.create_all(bind=engine)
app = FastAPI()
templates = Jinja2Templates(directory="app/templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    mesas = crud.listar_mesas(db)
    produtos = crud.listar_produtos(db)
    clientes = crud.listar_clientes(db)
    return templates.TemplateResponse("index.html", {"request": request, "mesas": mesas, "produtos": produtos, "clientes": clientes})

@app.post("/add_produto")
def add_produto(nome: str = Form(...), preco: float = Form(...), db: Session = Depends(get_db)):
    crud.criar_produto(db, nome, preco)
    return RedirectResponse("/", status_code=303)

@app.post("/add_cliente")
def add_cliente(nome: str = Form(...), db: Session = Depends(get_db)):
    crud.criar_cliente(db, nome)
    return RedirectResponse("/", status_code=303)

@app.post("/add_mesa")
def add_mesa(numero: int = Form(...), cliente_id: int = Form(None), db: Session = Depends(get_db)):
    crud.criar_mesa(db, numero, cliente_id)
    return RedirectResponse("/", status_code=303)

@app.post("/add_pedido")
def add_pedido(mesa_id: int = Form(...), produto_id: int = Form(...), quantidade: int = Form(...), db: Session = Depends(get_db)):
    crud.criar_pedido(db, mesa_id, produto_id, quantidade)
    return RedirectResponse("/", status_code=303)

@app.get("/relatorios", response_class=HTMLResponse)
def relatorios(request: Request, cliente_id: int = None, inicio: str = None, fim: str = None, db: Session = Depends(get_db)):
    dt_inicio = datetime.fromisoformat(inicio) if inicio else None
    dt_fim = datetime.fromisoformat(fim) if fim else None
    pedidos = crud.filtrar_pedidos(db, cliente_id, dt_inicio, dt_fim)
    clientes = crud.listar_clientes(db)
    total = sum(p.quantidade * p.produto.preco for p in pedidos)
    return templates.TemplateResponse("relatorio.html", {"request": request, "pedidos": pedidos, "clientes": clientes, "total": total})

@app.get("/relatorios/export")
def exportar_csv(cliente_id: int = None, inicio: str = None, fim: str = None, db: Session = Depends(get_db)):
    dt_inicio = datetime.fromisoformat(inicio) if inicio else None
    dt_fim = datetime.fromisoformat(fim) if fim else None
    pedidos = crud.filtrar_pedidos(db, cliente_id, dt_inicio, dt_fim)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID Pedido", "Mesa", "Cliente", "Produto", "Quantidade", "Preço Unitário", "Data"])
    for p in pedidos:
        writer.writerow([p.id, p.mesa.numero, p.mesa.cliente.nome if p.mesa.cliente else "", p.produto.nome, p.quantidade, p.produto.preco, p.criado_em])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition":"attachment;filename=relatorio.csv"})

@app.get("/admin", response_class=HTMLResponse)
def admin(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request})

@app.post("/admin/reset")
def reset(password: str = Form(...), db: Session = Depends(get_db)):
    if password == os.getenv("ADMIN_PASSWORD", "admin"):
        crud.deletar_tudo(db)
        return RedirectResponse("/", status_code=303)
    return {"error": "Senha incorreta"}
