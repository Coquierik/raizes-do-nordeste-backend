from collections import Counter
from decimal import Decimal
from datetime import datetime, timezone
from sqlalchemy import select
from app.infrastructure.models import Cliente, Unidade, Produto, Estoque, Pedido, ItemPedido, Pagamento, MovimentacaoEstoque
from app.domain.regras import RegraErro, validar_saldo
from app.infrastructure.pagamento_mock import simular_pagamento

def saldo(s,unidade,produto,lock=False):
    stmt=select(Estoque).filter_by(unidade_id=unidade,produto_id=produto)
    if lock: stmt=stmt.with_for_update()
    return s.scalar(stmt)

def criar_pedido(s,body):
    c=s.get(Cliente,body.cliente_id); u=s.get(Unidade,body.unidade_id)
    if not c or not u or not c.status or not u.status: raise RegraErro('Cliente ou unidade ativa não encontrada',404)
    quant=Counter()
    for i in body.itens: quant[i.produto_id]+=i.quantidade
    itens=[]; total=Decimal('0')
    for pid,q in sorted(quant.items()):
        p=s.get(Produto,pid)
        if not p or not p.status: raise RegraErro('Produto ativo não encontrado',404)
        e=saldo(s,u.unidade_id,pid); validar_saldo(e.quantidade if e else 0,q)
        total+=p.preco*q; itens.append((pid,q,p.preco))
    if total>Decimal('9999999999.99'): raise RegraErro('Total excede limite',422)
    pedido=Pedido(cliente_id=c.cliente_id,unidade_id=u.unidade_id,canal_pedido=body.canal_pedido,status='AGUARDANDO_PAGAMENTO',total=total)
    s.add(pedido); s.flush()
    for pid,q,preco in itens: s.add(ItemPedido(pedido_id=pedido.pedido_id,produto_id=pid,quantidade=q,preco_unitario=preco))
    s.flush(); return pedido

def pagar(s,pedido_id,body):
    p=s.scalar(select(Pedido).filter_by(pedido_id=pedido_id).with_for_update())
    if not p: raise RegraErro('Pedido não encontrado',404)
    if p.status!='AGUARDANDO_PAGAMENTO': raise RegraErro('Pedido não está aguardando pagamento')
    status=simular_pagamento(body.simular_aprovacao)
    if status=='APROVADO':
        quant=Counter()
        for i in s.scalars(select(ItemPedido).filter_by(pedido_id=pedido_id)): quant[i.produto_id]+=i.quantidade
        for pid,q in sorted(quant.items()):
            e=saldo(s,p.unidade_id,pid,True); validar_saldo(e.quantidade if e else 0,q)
            e.quantidade-=q; e.data_atualizacao=datetime.now(timezone.utc)
            s.add(MovimentacaoEstoque(estoque_id=e.estoque_id,tipo='SAIDA',quantidade=q,motivo=f'Pagamento do pedido {pedido_id}'))
        p.status='PAGO'
    pg=Pagamento(pedido_id=pedido_id,valor=p.total,metodo_pagamento=body.metodo_pagamento,status=status,data_pagamento=datetime.now(timezone.utc))
    s.add(pg); s.flush(); return p,pg
