
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from app.main import app
import app.api.health as health_module


client = TestClient(app)


def test_health_sucesso(monkeypatch):
    monkeypatch.setattr(
        health_module,
        "verificar_conexao",
        lambda: None
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "database": "connected"
    }


def test_health_banco_indisponivel(monkeypatch):
    def simular_falha():
        raise SQLAlchemyError("Falha simulada")

    monkeypatch.setattr(
        health_module,
        "verificar_conexao",
        simular_falha
    )

    response = client.get("/health")

    assert response.status_code == 503
    assert "detail" in response.json()
