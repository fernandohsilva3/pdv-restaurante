from sqlalchemy.orm import Session
from datetime import datetime
from . import models

def criar_cliente(db: Session, nome: str):
    cliente = models.Cliente(nome=nome)
    db.add(cliente)
    db.commit()
    db.refresh(cliente)
    return cliente

def criar_mesa(db: Session, numero: int, cliente_id: int = None):
    mesa = models.Mesa(numero=numero, cliente_id=cliente_id)
    db.add(mesa)
    db.commit()
    db.refresh(mesa)
    return mesa

def criar_produto(db: Session, nome: str, preco: float):
    produto = models.Produto(nome=nome, preco=preco)
    db.add(produto)
    db.commit()
    db.refresh(produto)
    return produto

def criar_pedido(db: Session, mesa_id: int, produto_id: int, quantidade: int):
    pedido = models.Pedido(mesa_id=mesa_id, produto_id=produto_id, quantidade=quantidade)
    db.add(pedido)
    db.commit()
    db.refresh(pedido)
    return pedido

def listar_clientes(db: Session):
    return db.query(models.Cliente).all()

def listar_mesas(db: Session):
    return db.query(models.Mesa).all()

def listar_produtos(db: Session):
    return db.query(models.Produto).all()

def listar_pedidos(db: Session):
    return db.query(models.Pedido).all()

def filtrar_pedidos(db: Session, cliente_id=None, inicio=None, fim=None):
    query = db.query(models.Pedido)
    if cliente_id:
        query = query.join(models.Mesa).filter(models.Mesa.cliente_id == cliente_id)
    if inicio:
        query = query.filter(models.Pedido.criado_em >= inicio)
    if fim:
        query = query.filter(models.Pedido.criado_em <= fim)
    return query.all()

def deletar_tudo(db: Session):
    db.query(models.Pedido).delete()
    db.query(models.Mesa).delete()
    db.query(models.Produto).delete()
    db.query(models.Cliente).delete()
    db.commit()
