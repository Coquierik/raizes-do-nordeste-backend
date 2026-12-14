import pytest

from app.domain.regras import RegraErro, validar_saldo
from app.infrastructure.pagamento_mock import simular_pagamento


def test_estoque_suficiente():
    assert validar_saldo(20, 3) is None


def test_estoque_quantidade_exata():
    assert validar_saldo(5, 5) is None


def test_estoque_insuficiente():
    with pytest.raises(RegraErro) as erro:
        validar_saldo(2, 5)

    assert erro.value.codigo == 409
    assert str(erro.value) == "Estoque insuficiente"


def test_estoque_zerado():
    with pytest.raises(RegraErro) as erro:
        validar_saldo(0, 1)

    assert erro.value.codigo == 409


def test_pagamento_aprovado():
    assert simular_pagamento(True) == "APROVADO"


def test_pagamento_recusado():
    assert simular_pagamento(False) == "RECUSADO"
