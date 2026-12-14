from decimal import Decimal
from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine, select, event
from sqlalchemy.orm import Session

from app.infrastructure.database import Base
from app.infrastructure.models import (
    Cliente,
    Unidade,
    Categoria,
    Produto,
    Estoque,
    Pedido,
    ItemPedido,
)
from app.application.pedidos import criar_pedido
from app.domain.regras import RegraErro


@pytest.fixture
def sessao():
    engine = create_engine("sqlite:///:memory:")

    @event.listens_for(engine, "connect")
    def ativar_chaves_estrangeiras(conexao, registro):
        conexao.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)

    with Session(engine) as s:
        s.add_all([
            Cliente(
                cliente_id=1,
                nome="Cliente Teste",
                email="teste@example.com",
                telefone="11900000000",
                status=True,
            ),
            Unidade(
                unidade_id=1,
                nome="Unidade Teste",
                endereco="Endereco Teste",
                telefone="11900000000",
                status=True,
            ),
            Categoria(
                categoria_id=1,
                nome="Alimentos",
                descricao="Categoria Teste",
                status=True,
            ),
        ])
        s.flush()

        s.add(Produto(
            produto_id=1,
            nome_produto="Tapioca",
            preco=Decimal("10.00"),
            categoria_id=1,
            status=True,
        ))
        s.flush()

        s.add(Estoque(
            estoque_id=1,
            produto_id=1,
            unidade_id=1,
            quantidade=20,
        ))
        s.flush()

        yield s

    engine.dispose()


def montar_pedido(
    cliente_id=1,
    unidade_id=1,
    produto_id=1,
    quantidade=3,
):
    return SimpleNamespace(
        cliente_id=cliente_id,
        unidade_id=unidade_id,
        canal_pedido="BALCAO",
        itens=[
            SimpleNamespace(
                produto_id=produto_id,
                quantidade=quantidade,
            )
        ],
    )


def test_criar_pedido_sucesso(sessao):
    pedido = criar_pedido(sessao, montar_pedido())

    assert pedido.pedido_id is not None
    assert pedido.cliente_id == 1
    assert pedido.unidade_id == 1
    assert sessao.get(Pedido, pedido.pedido_id) is not None


def test_total_pedido(sessao):
    pedido = criar_pedido(sessao, montar_pedido())

    assert pedido.total == Decimal("30.00")


def test_status_inicial_pedido(sessao):
    pedido = criar_pedido(sessao, montar_pedido())

    assert pedido.status == "AGUARDANDO_PAGAMENTO"


def test_cliente_inexistente(sessao):
    with pytest.raises(RegraErro) as erro:
        criar_pedido(
            sessao,
            montar_pedido(cliente_id=999),
        )

    assert erro.value.codigo == 404


def test_cliente_inativo(sessao):
    sessao.get(Cliente, 1).status = False

    with pytest.raises(RegraErro) as erro:
        criar_pedido(sessao, montar_pedido())

    assert erro.value.codigo == 404


def test_unidade_inexistente(sessao):
    with pytest.raises(RegraErro) as erro:
        criar_pedido(
            sessao,
            montar_pedido(unidade_id=999),
        )

    assert erro.value.codigo == 404


def test_unidade_inativa(sessao):
    sessao.get(Unidade, 1).status = False

    with pytest.raises(RegraErro) as erro:
        criar_pedido(sessao, montar_pedido())

    assert erro.value.codigo == 404


def test_produto_inexistente(sessao):
    with pytest.raises(RegraErro) as erro:
        criar_pedido(
            sessao,
            montar_pedido(produto_id=999),
        )

    assert erro.value.codigo == 404


def test_produto_inativo(sessao):
    sessao.get(Produto, 1).status = False

    with pytest.raises(RegraErro) as erro:
        criar_pedido(sessao, montar_pedido())

    assert erro.value.codigo == 404


def test_estoque_insuficiente(sessao):
    with pytest.raises(RegraErro) as erro:
        criar_pedido(
            sessao,
            montar_pedido(quantidade=21),
        )

    assert erro.value.codigo == 409
    assert str(erro.value) == "Estoque insuficiente"


def test_produtos_repetidos(sessao):
    body = montar_pedido(quantidade=3)

    body.itens.append(
        SimpleNamespace(
            produto_id=1,
            quantidade=2,
        )
    )

    pedido = criar_pedido(sessao, body)

    itens = sessao.scalars(
        select(ItemPedido).where(
            ItemPedido.pedido_id == pedido.pedido_id
        )
    ).all()

    assert len(itens) == 1
    assert itens[0].quantidade == 5
    assert itens[0].preco_unitario == Decimal("10.00")
    assert pedido.total == Decimal("50.00")


def test_criar_pedido_nao_reduz_estoque(sessao):
    criar_pedido(sessao, montar_pedido())

    estoque = sessao.get(Estoque, 1)

    assert estoque.quantidade == 20

from app.application.pedidos import pagar
from app.infrastructure.models import Pagamento, MovimentacaoEstoque


def montar_pagamento(aprovacao=True, metodo="PIX"):
    return SimpleNamespace(
        metodo_pagamento=metodo,
        simular_aprovacao=aprovacao,
    )


def test_pagamento_aprovado(sessao):
    pedido = criar_pedido(sessao, montar_pedido())

    pedido, pagamento = pagar(
        sessao,
        pedido.pedido_id,
        montar_pagamento(),
    )

    assert pedido.status == "PAGO"
    assert pagamento.status == "APROVADO"
    assert pagamento.pagamento_id is not None


def test_pagamento_recusado(sessao):
    pedido = criar_pedido(sessao, montar_pedido())

    pedido, pagamento = pagar(
        sessao,
        pedido.pedido_id,
        montar_pagamento(aprovacao=False),
    )

    assert pedido.status == "AGUARDANDO_PAGAMENTO"
    assert pagamento.status == "RECUSADO"


def test_pagamento_reduz_estoque(sessao):
    pedido = criar_pedido(sessao, montar_pedido())

    pagar(
        sessao,
        pedido.pedido_id,
        montar_pagamento(),
    )

    assert sessao.get(Estoque, 1).quantidade == 17


def test_pagamento_recusado_preserva_estoque(sessao):
    pedido = criar_pedido(sessao, montar_pedido())

    pagar(
        sessao,
        pedido.pedido_id,
        montar_pagamento(aprovacao=False),
    )

    assert sessao.get(Estoque, 1).quantidade == 20

    movimentacoes = sessao.scalars(
        select(MovimentacaoEstoque)
    ).all()

    assert len(movimentacoes) == 0


def test_movimentacao_saida(sessao):
    pedido = criar_pedido(sessao, montar_pedido())

    pagar(
        sessao,
        pedido.pedido_id,
        montar_pagamento(),
    )

    movimentacoes = sessao.scalars(
        select(MovimentacaoEstoque)
    ).all()

    assert len(movimentacoes) == 1
    assert movimentacoes[0].tipo == "SAIDA"
    assert movimentacoes[0].quantidade == 3
    assert movimentacoes[0].estoque_id == 1


def test_pagamento_pedido_inexistente(sessao):
    with pytest.raises(RegraErro) as erro:
        pagar(
            sessao,
            999,
            montar_pagamento(),
        )

    assert erro.value.codigo == 404


def test_pagamento_duplicado(sessao):
    pedido = criar_pedido(sessao, montar_pedido())

    pagar(
        sessao,
        pedido.pedido_id,
        montar_pagamento(),
    )

    with pytest.raises(RegraErro) as erro:
        pagar(
            sessao,
            pedido.pedido_id,
            montar_pagamento(),
        )

    assert erro.value.codigo == 409
    assert sessao.get(Estoque, 1).quantidade == 17

    pagamentos = sessao.scalars(
        select(Pagamento)
    ).all()

    assert len(pagamentos) == 1


def test_estoque_insuficiente_no_pagamento(sessao):
    pedido = criar_pedido(sessao, montar_pedido())

    sessao.get(Estoque, 1).quantidade = 2
    sessao.flush()

    with pytest.raises(RegraErro) as erro:
        pagar(
            sessao,
            pedido.pedido_id,
            montar_pagamento(),
        )

    assert erro.value.codigo == 409
    assert pedido.status == "AGUARDANDO_PAGAMENTO"
    assert sessao.get(Estoque, 1).quantidade == 2


def test_valor_pagamento(sessao):
    pedido = criar_pedido(sessao, montar_pedido())

    pedido, pagamento = pagar(
        sessao,
        pedido.pedido_id,
        montar_pagamento(),
    )

    assert pagamento.valor == pedido.total
    assert pagamento.valor == Decimal("30.00")


def test_metodo_pagamento(sessao):
    pedido = criar_pedido(sessao, montar_pedido())

    pedido, pagamento = pagar(
        sessao,
        pedido.pedido_id,
        montar_pagamento(metodo="PIX"),
    )

    assert pagamento.metodo_pagamento == "PIX"
