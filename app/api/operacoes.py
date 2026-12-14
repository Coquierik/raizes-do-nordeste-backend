from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from decimal import Decimal
from typing import Literal
from sqlalchemy import select, inspect, func
from sqlalchemy.dialects.postgresql import insert

from app.infrastructure.database import SessionLocal
from app.infrastructure.models import (
    Cliente,
    Produto,
    Categoria,
    Unidade,
    Estoque,
    Pedido,
    ItemPedido,
    Pagamento,
    MovimentacaoEstoque
)

from app.application.pedidos import criar_pedido, pagar, RegraErro
from app.application.auditoria import registrar_auditoria
from app.api.dependencies import exigir_perfil, usuario_atual


router = APIRouter(
    dependencies=[
        Depends(exigir_perfil("ADMIN", "OPERADOR"))
    ]
)


def db():
    with SessionLocal() as s:
        yield s


def dados(obj):
    return {
        c.key: getattr(obj, c.key)
        for c in inspect(obj).mapper.column_attrs
    }


# MODELOS DE ENTRADA

class ClienteIn(BaseModel):
    nome: str = Field(min_length=1, max_length=255)
    email: str = Field(min_length=3, max_length=255)
    telefone: str = Field(min_length=1, max_length=255)


class ProdutoIn(BaseModel):
    nome_produto: str = Field(min_length=1, max_length=255)
    preco: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )
    categoria_id: int = Field(gt=0)


class ItemIn(BaseModel):
    produto_id: int = Field(gt=0)
    quantidade: int = Field(gt=0, le=2147483647)


class PedidoIn(BaseModel):
    cliente_id: int = Field(gt=0)
    unidade_id: int = Field(gt=0)
    canal_pedido: Literal["APP", "WEB", "TOTEM", "BALCAO", "PICKUP"]
    itens: list[ItemIn] = Field(min_length=1)


class PagamentoIn(BaseModel):
    metodo_pagamento: Literal["PIX", "CARTAO", "DINHEIRO"]
    simular_aprovacao: bool = True


class EntradaIn(BaseModel):
    produto_id: int = Field(gt=0)
    unidade_id: int = Field(gt=0)
    quantidade: int = Field(gt=0, le=2147483647)
    motivo: str = Field(min_length=1, max_length=500)


# CLIENTES

@router.post(
    "/clientes",
    status_code=201,
    tags=["Clientes"]
)
def cliente(
    body: ClienteIn,
    s=Depends(db),
    usuario=Depends(usuario_atual)
):
    with s.begin():
        obj = Cliente(**body.model_dump())

        s.add(obj)
        s.flush()

        result = dados(obj)

        registrar_auditoria(
            db=s,
            usuario_id=usuario["usuario_id"],
            acao="CADASTRAR_CLIENTE",
            entidade="cliente",
            registro_id=obj.cliente_id,
            detalhes={
                "cliente_id": obj.cliente_id
            }
        )

    return result


# PRODUTOS

@router.post(
    "/produtos",
    status_code=201,
    tags=["Produtos"],
    dependencies=[Depends(exigir_perfil("ADMIN"))]
)
def produto(
    body: ProdutoIn,
    s=Depends(db),
    usuario=Depends(usuario_atual)
):
    with s.begin():
        cat = s.get(Categoria, body.categoria_id)

        if not cat or not cat.status:
            raise HTTPException(
                404,
                "Categoria ativa não encontrada"
            )

        obj = Produto(**body.model_dump())

        s.add(obj)
        s.flush()

        result = dados(obj)

        registrar_auditoria(
            db=s,
            usuario_id=usuario["usuario_id"],
            acao="CADASTRAR_PRODUTO",
            entidade="produto",
            registro_id=obj.produto_id,
            detalhes={
                "nome_produto": obj.nome_produto,
                "preco": obj.preco,
                "categoria_id": obj.categoria_id
            }
        )

    return result


# LISTAGENS

def listar(model):
    def endpoint(s=Depends(db)):
        return [
            dados(o)
            for o in s.scalars(select(model)).all()
        ]

    return endpoint


for path, model, tag in [
    ("clientes", Cliente, "Clientes"),
    ("produtos", Produto, "Produtos"),
    ("categorias", Categoria, "Produtos"),
    ("unidades", Unidade, "Unidades"),
    ("estoque", Estoque, "Estoque"),
    (
            (
        "estoque/movimentacoes",
        MovimentacaoEstoque,
        "Estoque"
    ))
]:
    router.add_api_route(
        "/" + path,
        listar(model),
        methods=["GET"],
        tags=[tag],
        operation_id="listar_" + path.replace("/", "_")
    )


# ESTOQUE

@router.post(
    "/estoque/entradas",
    status_code=201,
    tags=["Estoque"],
    dependencies=[Depends(exigir_perfil("ADMIN"))]
)
def entrada(
    body: EntradaIn,
    s=Depends(db),
    usuario=Depends(usuario_atual)
):
    with s.begin():
        p = s.get(Produto, body.produto_id)
        u = s.get(Unidade, body.unidade_id)

        if not p or not u or not p.status or not u.status:
            raise HTTPException(
                404,
                "Produto ou unidade ativa não encontrada"
            )

        stmt = insert(Estoque).values(
            produto_id=body.produto_id,
            unidade_id=body.unidade_id,
            quantidade=body.quantidade
        )

        stmt = stmt.on_conflict_do_update(
            index_elements=[
                "produto_id",
                "unidade_id"
            ],
            set_={
                "quantidade": (
                    Estoque.quantidade + body.quantidade
                ),
                "data_atualizacao": func.now()
            }
        ).returning(Estoque)

        e = s.scalar(stmt)

        movimentacao = MovimentacaoEstoque(
            estoque_id=e.estoque_id,
            tipo="ENTRADA",
            quantidade=body.quantidade,
            motivo=body.motivo
        )

        s.add(movimentacao)
        s.flush()

        result = dados(e)

        registrar_auditoria(
            db=s,
            usuario_id=usuario["usuario_id"],
            acao="ENTRADA_ESTOQUE",
            entidade="estoque",
            registro_id=e.estoque_id,
            detalhes={
                "produto_id": body.produto_id,
                "unidade_id": body.unidade_id,
                "quantidade_entrada": body.quantidade,
                "quantidade_atual": e.quantidade,
                "motivo": body.motivo
            }
        )

    return result


# PEDIDOS
@router.get(
    "/pedidos",
    tags=["Pedidos"],
    operation_id="listar_pedidos"
)
def listar_pedidos(
    canal_pedido: Literal[
        "APP", "WEB", "TOTEM", "BALCAO", "PICKUP"
    ] | None = Query(default=None),
    s=Depends(db)
):
    consulta = select(Pedido)

    if canal_pedido is not None:
        consulta = consulta.where(
            Pedido.canal_pedido == canal_pedido
        )

    consulta = consulta.order_by(
        Pedido.pedido_id.desc()
    )

    return [
        dados(p)
        for p in s.scalars(consulta).all()
    ]

@router.post(
    "/pedidos",
    status_code=201,
    tags=["Pedidos"]
)
def pedido(
    body: PedidoIn,
    s=Depends(db),
    usuario=Depends(usuario_atual)
):
    try:
        with s.begin():
            obj = criar_pedido(s, body)

            s.flush()

            result = dados(obj)

            registrar_auditoria(
                db=s,
                usuario_id=usuario["usuario_id"],
                acao="CRIAR_PEDIDO",
                entidade="pedido",
                registro_id=obj.pedido_id,
                detalhes={
                    "cliente_id": body.cliente_id,
                    "unidade_id": body.unidade_id,
                    "canal_pedido": body.canal_pedido,
                    "itens": [
                        item.model_dump()
                        for item in body.itens
                    ]
                }
            )

        return result

    except RegraErro as e:
        raise HTTPException(
            e.codigo,
            str(e)
        ) from e


@router.get(
    "/pedidos/{pedido_id}",
    tags=["Pedidos"]
)
def detalhe(
    pedido_id: int,
    s=Depends(db)
):
    p = s.get(Pedido, pedido_id)

    if not p:
        raise HTTPException(
            404,
            "Pedido não encontrado"
        )

    return {
        **dados(p),
        "itens": [
            dados(i)
            for i in s.scalars(
                select(ItemPedido).filter_by(
                    pedido_id=pedido_id
                )
            )
        ],
        "pagamentos": [
            dados(i)
            for i in s.scalars(
                select(Pagamento).filter_by(
                    pedido_id=pedido_id
                )
            )
        ]
    }


# PAGAMENTOS

@router.post(
    "/pedidos/{pedido_id}/pagamentos",
    tags=["Pagamentos"]
)
def pagamento(
    pedido_id: int,
    body: PagamentoIn,
    s=Depends(db),
    usuario=Depends(usuario_atual)
):
    try:
        with s.begin():
            p, pg = pagar(s, pedido_id, body)

            s.flush()

            result = {
                "pedido": dados(p),
                "pagamento": dados(pg)
            }

            registrar_auditoria(
                db=s,
                usuario_id=usuario["usuario_id"],
                acao="REGISTRAR_PAGAMENTO",
                entidade="pagamento",
                registro_id=pg.pagamento_id,
                detalhes={
                    "pedido_id": pedido_id,
                    "metodo_pagamento": body.metodo_pagamento,
                    "simular_aprovacao": body.simular_aprovacao
                }
            )

        return result

    except RegraErro as e:
        raise HTTPException(
            e.codigo,
            str(e)
        ) from e