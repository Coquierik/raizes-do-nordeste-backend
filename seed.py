from sqlalchemy import select
from app.infrastructure.database import SessionLocal
from app.infrastructure.models import Perfil, Unidade, Categoria, Produto, Estoque

def get_or_create(session, model, lookup, **values):
    obj = session.scalar(select(model).filter_by(**lookup))
    if obj is None:
        obj = model(**lookup, **values)
        session.add(obj)
        session.flush()
    return obj

with SessionLocal.begin() as session:
    for nome in ('ADMIN', 'OPERADOR'):
        get_or_create(session, Perfil, {'nome': nome}, descricao='Perfil inicial de demonstracao')
    unidade = get_or_create(session, Unidade, {'nome': 'Unidade demonstracao'}, endereco='Endereco ficticio', telefone='000000000')
    categoria = get_or_create(session, Categoria, {'nome': 'Comidas regionais'}, descricao='Categoria demonstrativa')
    produto = get_or_create(session, Produto, {'nome_produto': 'Cuscuz'}, preco=12, categoria_id=categoria.categoria_id)
    get_or_create(session, Estoque, {'produto_id': produto.produto_id, 'unidade_id': unidade.unidade_id}, quantidade=50)
print('Dados iniciais cadastrados com sucesso.')
