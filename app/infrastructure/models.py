from sqlalchemy import (Integer, String, Text, Boolean, DateTime, Numeric, ForeignKey, CheckConstraint, UniqueConstraint, func)
from sqlalchemy.orm import mapped_column as col
from app.infrastructure.database import Base

class Cliente(Base):
    __tablename__ = "cliente"
    cliente_id = col(Integer, primary_key=True)
    nome = col(String(255), nullable=False)
    email = col(String(255), nullable=False)
    telefone = col(String(255), nullable=False)
    data_cadastro = col(DateTime(timezone=True), nullable=False, server_default=func.now())
    status = col(Boolean, nullable=False, server_default="true")

class Unidade(Base):
    __tablename__ = "unidade"
    unidade_id = col(Integer, primary_key=True)
    nome = col(String(255), nullable=False)
    endereco = col(String(255), nullable=False)
    telefone = col(String(255), nullable=False)
    status = col(Boolean, nullable=False, server_default="true")

class Categoria(Base):
    __tablename__ = "categoria"
    categoria_id = col(Integer, primary_key=True)
    nome = col(String(255), nullable=False)
    descricao = col(Text, nullable=False)
    status = col(Boolean, nullable=False, server_default="true")

class Perfil(Base):
    __tablename__ = "perfil"
    perfil_id = col(Integer, primary_key=True)
    nome = col(String(255), nullable=False)
    descricao = col(Text, nullable=False)

class Produto(Base):
    __tablename__ = "produto"
    produto_id = col(Integer, primary_key=True)
    nome_produto = col(String(255), nullable=False)
    data_cadastro = col(DateTime(timezone=True), nullable=False, server_default=func.now())
    status = col(Boolean, nullable=False, server_default="true")
    preco = col(Numeric(12, 2), nullable=False)
    categoria_id = col(Integer, ForeignKey("categoria.categoria_id"), nullable=False)

class Pedido(Base):
    __tablename__ = "pedido"
    pedido_id = col(Integer, primary_key=True)
    data_cadastro = col(DateTime(timezone=True), nullable=False, server_default=func.now())
    status = col(String(255), nullable=False)
    unidade_id = col(Integer, ForeignKey("unidade.unidade_id"), nullable=False)
    cliente_id = col(Integer, ForeignKey("cliente.cliente_id"), nullable=False)
    canal_pedido = col(String(255), nullable=False)
    total = col(Numeric(12, 2), nullable=False)

class ItemPedido(Base):
    __tablename__ = "item_pedido"
    item_pedido_id = col(Integer, primary_key=True)
    pedido_id = col(Integer, ForeignKey("pedido.pedido_id"), nullable=False)
    quantidade = col(Integer, nullable=False)
    produto_id = col(Integer, ForeignKey("produto.produto_id"), nullable=False)
    preco_unitario = col(Numeric(12, 2), nullable=False)
    __table_args__ = (CheckConstraint("quantidade > 0", name="ck_item_quantidade"),)

class Pagamento(Base):
    __tablename__ = "pagamento"
    pagamento_id = col(Integer, primary_key=True)
    pedido_id = col(Integer, ForeignKey("pedido.pedido_id"), nullable=False)
    valor = col(Numeric(12, 2), nullable=False)
    metodo_pagamento = col(String(255), nullable=False)
    status = col(String(255), nullable=False)
    data_pagamento = col(DateTime(timezone=True), nullable=True)

class Estoque(Base):
    __tablename__ = "estoque"
    estoque_id = col(Integer, primary_key=True)
    produto_id = col(Integer, ForeignKey("produto.produto_id"), nullable=False)
    unidade_id = col(Integer, ForeignKey("unidade.unidade_id"), nullable=False)
    quantidade = col(Integer, nullable=False)
    data_atualizacao = col(DateTime(timezone=True), nullable=False, server_default=func.now())
    __table_args__ = (CheckConstraint("quantidade >= 0", name="ck_estoque_quantidade"), UniqueConstraint("produto_id", "unidade_id", name="uq_estoque_produto_unidade"),)

class MovimentacaoEstoque(Base):
    __tablename__ = "movimentacao_estoque"
    movimentacao_id = col(Integer, primary_key=True)
    estoque_id = col(Integer, ForeignKey("estoque.estoque_id"), nullable=False)
    tipo = col(String(255), nullable=False)
    quantidade = col(Integer, nullable=False)
    data_movimentacao = col(DateTime(timezone=True), nullable=False, server_default=func.now())
    motivo = col(Text, nullable=False)

class Usuario(Base):
    __tablename__ = "usuario"
    usuario_id = col(Integer, primary_key=True)
    perfil_id = col(Integer, ForeignKey("perfil.perfil_id"), nullable=False)
    unidade_id = col(Integer, ForeignKey("unidade.unidade_id"), nullable=False)
    nome = col(String(255), nullable=False)
    email = col(String(255), nullable=False)
    senha_hash = col(String(255), nullable=False)
    status = col(Boolean, nullable=False, server_default="true")
    data_cadastro = col(DateTime(timezone=True), nullable=False, server_default=func.now())
    __table_args__ = (UniqueConstraint("email", name="uq_usuario_email"),)

class Auditoria(Base):
    __tablename__ = "auditoria"
    auditoria_id = col(Integer, primary_key=True)
    usuario_id = col(Integer, ForeignKey("usuario.usuario_id"), nullable=False)
    acao = col(String(255), nullable=False)
    entidade = col(String(255), nullable=False)
    registro_id = col(Integer, nullable=False)
    data_hora = col(DateTime(timezone=True), nullable=False, server_default=func.now())
    detalhes = col(Text, nullable=False)

