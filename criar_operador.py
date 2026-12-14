from getpass import getpass
from sqlalchemy import select

from app.infrastructure.database import SessionLocal
from app.infrastructure.models import Usuario
from app.core.security import hash_password


def criar_operador():
    email = "operador@raizes.com.br"

    with SessionLocal() as db:
        existente = db.scalar(
            select(Usuario).where(Usuario.email == email)
        )

        if existente:
            print("Operador ja cadastrado.")
            return

        senha = getpass("Digite a senha do operador: ")
        confirmacao = getpass("Confirme a senha: ")

        if senha != confirmacao:
            print("As senhas nao coincidem.")
            return

        if len(senha) < 8:
            print("A senha deve ter pelo menos 8 caracteres.")
            return

        operador = Usuario(
            nome="Operador de Demonstracao",
            email=email,
            senha_hash=hash_password(senha),
            perfil_id=2,
            unidade_id=1,
            status=True
        )

        try:
            db.add(operador)
            db.commit()
            print("Operador cadastrado com sucesso!")
        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    criar_operador()