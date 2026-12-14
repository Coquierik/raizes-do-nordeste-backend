import pytest
from pydantic import ValidationError

from app.api.operacoes import PedidoIn


@pytest.mark.parametrize(
    "canal",
    ["APP", "WEB", "TOTEM", "BALCAO", "PICKUP"]
)
def test_canal_pedido_valido(canal):
    pedido = PedidoIn(
        cliente_id=1,
        unidade_id=1,
        canal_pedido=canal,
        itens=[
            {
                "produto_id": 1,
                "quantidade": 2
            }
        ]
    )

    assert pedido.canal_pedido == canal


def test_canal_pedido_invalido():
    with pytest.raises(ValidationError):
        PedidoIn(
            cliente_id=1,
            unidade_id=1,
            canal_pedido="INVALIDO",
            itens=[
                {
                    "produto_id": 1,
                    "quantidade": 2
                }
            ]
        )