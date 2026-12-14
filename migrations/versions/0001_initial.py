from alembic import op
import sqlalchemy as sa

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("cliente",
        sa.Column("cliente_id", sa.Integer, primary_key=True),
        sa.Column("nome", sa.String(255), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("telefone", sa.String(255), nullable=False),
        sa.Column("data_cadastro", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("status", sa.Boolean, nullable=False, server_default="true")
    )
    op.create_table("unidade",
        sa.Column("unidade_id", sa.Integer, primary_key=True),
        sa.Column("nome", sa.String(255), nullable=False),
        sa.Column("endereco", sa.String(255), nullable=False),
        sa.Column("telefone", sa.String(255), nullable=False),
        sa.Column("status", sa.Boolean, nullable=False, server_default="true")
    )
    op.create_table("categoria",
        sa.Column("categoria_id", sa.Integer, primary_key=True),
        sa.Column("nome", sa.String(255), nullable=False),
        sa.Column("descricao", sa.Text, nullable=False),
        sa.Column("status", sa.Boolean, nullable=False, server_default="true")
    )
    op.create_table("perfil",
        sa.Column("perfil_id", sa.Integer, primary_key=True),
        sa.Column("nome", sa.String(255), nullable=False),
        sa.Column("descricao", sa.Text, nullable=False)
    )
    op.create_table("produto",
        sa.Column("produto_id", sa.Integer, primary_key=True),
        sa.Column("nome_produto", sa.String(255), nullable=False),
        sa.Column("data_cadastro", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("status", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("preco", sa.Numeric(12, 2), nullable=False),
        sa.Column("categoria_id", sa.Integer, sa.ForeignKey("categoria.categoria_id"), nullable=False)
    )
    op.create_table("pedido",
        sa.Column("pedido_id", sa.Integer, primary_key=True),
        sa.Column("data_cadastro", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("status", sa.String(255), nullable=False),
        sa.Column("unidade_id", sa.Integer, sa.ForeignKey("unidade.unidade_id"), nullable=False),
        sa.Column("cliente_id", sa.Integer, sa.ForeignKey("cliente.cliente_id"), nullable=False),
        sa.Column("canal_pedido", sa.String(255), nullable=False),
        sa.Column("total", sa.Numeric(12, 2), nullable=False)
    )
    op.create_table("item_pedido",
        sa.Column("item_pedido_id", sa.Integer, primary_key=True),
        sa.Column("pedido_id", sa.Integer, sa.ForeignKey("pedido.pedido_id"), nullable=False),
        sa.Column("quantidade", sa.Integer, nullable=False),
        sa.Column("produto_id", sa.Integer, sa.ForeignKey("produto.produto_id"), nullable=False),
        sa.Column("preco_unitario", sa.Numeric(12, 2), nullable=False),
        sa.CheckConstraint("quantidade > 0", name="ck_item_quantidade")
    )
    op.create_table("pagamento",
        sa.Column("pagamento_id", sa.Integer, primary_key=True),
        sa.Column("pedido_id", sa.Integer, sa.ForeignKey("pedido.pedido_id"), nullable=False),
        sa.Column("valor", sa.Numeric(12, 2), nullable=False),
        sa.Column("metodo_pagamento", sa.String(255), nullable=False),
        sa.Column("status", sa.String(255), nullable=False),
        sa.Column("data_pagamento", sa.DateTime(timezone=True), nullable=True)
    )
    op.create_table("estoque",
        sa.Column("estoque_id", sa.Integer, primary_key=True),
        sa.Column("produto_id", sa.Integer, sa.ForeignKey("produto.produto_id"), nullable=False),
        sa.Column("unidade_id", sa.Integer, sa.ForeignKey("unidade.unidade_id"), nullable=False),
        sa.Column("quantidade", sa.Integer, nullable=False),
        sa.Column("data_atualizacao", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("quantidade >= 0", name="ck_estoque_quantidade"),
        sa.UniqueConstraint("produto_id", "unidade_id", name="uq_estoque_produto_unidade")
    )
    op.create_table("movimentacao_estoque",
        sa.Column("movimentacao_id", sa.Integer, primary_key=True),
        sa.Column("estoque_id", sa.Integer, sa.ForeignKey("estoque.estoque_id"), nullable=False),
        sa.Column("tipo", sa.String(255), nullable=False),
        sa.Column("quantidade", sa.Integer, nullable=False),
        sa.Column("data_movimentacao", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("motivo", sa.Text, nullable=False)
    )
    op.create_table("usuario",
        sa.Column("usuario_id", sa.Integer, primary_key=True),
        sa.Column("perfil_id", sa.Integer, sa.ForeignKey("perfil.perfil_id"), nullable=False),
        sa.Column("unidade_id", sa.Integer, sa.ForeignKey("unidade.unidade_id"), nullable=False),
        sa.Column("nome", sa.String(255), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("senha_hash", sa.String(255), nullable=False),
        sa.Column("status", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("data_cadastro", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("email", name="uq_usuario_email")
    )
    op.create_table("auditoria",
        sa.Column("auditoria_id", sa.Integer, primary_key=True),
        sa.Column("usuario_id", sa.Integer, sa.ForeignKey("usuario.usuario_id"), nullable=False),
        sa.Column("acao", sa.String(255), nullable=False),
        sa.Column("entidade", sa.String(255), nullable=False),
        sa.Column("registro_id", sa.Integer, nullable=False),
        sa.Column("data_hora", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("detalhes", sa.Text, nullable=False)
    )

def downgrade():
    op.drop_table("auditoria")
    op.drop_table("usuario")
    op.drop_table("movimentacao_estoque")
    op.drop_table("estoque")
    op.drop_table("pagamento")
    op.drop_table("item_pedido")
    op.drop_table("pedido")
    op.drop_table("produto")
    op.drop_table("perfil")
    op.drop_table("categoria")
    op.drop_table("unidade")
    op.drop_table("cliente")
