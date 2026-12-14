from getpass import getpass
from sqlalchemy import select

from app.infrastructure.database import SessionLocal
from app.infrastructure.models import Usuario
from app.core.security import hash_password


def criar_admin():
    email = "admin@raizes.com.br"

    with SessionLocal() as db:
        existente = db.scalar(
            select(Usuario).where(Usuario.email == email)
        )

        if existente:
            print("Administrador ja cadastrado.")
            return

        senha = getpass("Digite a senha do administrador: ")
        confirmacao = getpass("Confirme a senha: ")

        if senha != confirmacao:
            print("As senhas nao coincidem.")
            return

        if len(senha) < 8:
            print("A senha deve ter pelo menos 8 caracteres.")
            return

        admin = Usuario(
            nome="Administrador",
            email=email,
            senha_hash=hash_password(senha),
            perfil_id=1,
            unidade_id=1,
            status=True
        )

        try:
            db.add(admin)
            db.commit()
            print("Administrador cadastrado com sucesso!")
        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    criar_admin()