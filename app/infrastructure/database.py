from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.core.config import database_url

class Base(DeclarativeBase):
    pass

engine = create_engine(database_url(), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)

def verificar_conexao():
    with engine.connect() as connection:
        connection.execute(text('SELECT 1'))
