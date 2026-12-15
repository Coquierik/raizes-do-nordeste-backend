# Diagrama Entidade-Relacionamento (DER)

## Raízes do Nordeste

O diagrama representa a estrutura relacional do banco de dados
PostgreSQL, conforme os modelos implementados com SQLAlchemy.

```mermaid
erDiagram
    CLIENTE {
        integer cliente_id PK
        varchar(255) nome
        varchar(255) email
        varchar(255) telefone
        timestamptz data_cadastro
        boolean status
    }

    UNIDADE {
        integer unidade_id PK
        varchar(255) nome
        varchar(255) endereco
        varchar(255) telefone
        boolean status
    }

    CATEGORIA {
        integer categoria_id PK
        varchar(255) nome
        text descricao
        boolean status
    }

    PERFIL {
        integer perfil_id PK
        varchar(255) nome
        text descricao
    }

    PRODUTO {
        integer produto_id PK
        varchar(255) nome_produto
        timestamptz data_cadastro
        boolean status
        numeric(12,2) preco
        integer categoria_id FK
    }

    PEDIDO {
        integer pedido_id PK
        timestamptz data_cadastro
        varchar(255) status
        integer unidade_id FK
        integer cliente_id FK
        varchar(255) canal_pedido
        numeric(12,2) total
    }

    ITEM_PEDIDO {
        integer item_pedido_id PK
        integer pedido_id FK
        integer quantidade
        integer produto_id FK
        numeric(12,2) preco_unitario
    }

    PAGAMENTO {
        integer pagamento_id PK
        integer pedido_id FK
        numeric(12,2) valor
        varchar(255) metodo_pagamento
        varchar(255) status
        timestamptz data_pagamento
    }

    ESTOQUE {
        integer estoque_id PK
        integer produto_id FK
        integer unidade_id FK
        integer quantidade
        timestamptz data_atualizacao
    }

    MOVIMENTACAO_ESTOQUE {
        integer movimentacao_id PK
        integer estoque_id FK
        varchar(255) tipo
        integer quantidade
        timestamptz data_movimentacao
        text motivo
    }

    USUARIO {
        integer usuario_id PK
        integer perfil_id FK
        integer unidade_id FK
        varchar(255) nome
        varchar(255) email UK
        varchar(255) senha_hash
        boolean status
        timestamptz data_cadastro
    }

    AUDITORIA {
        integer auditoria_id PK
        integer usuario_id FK
        varchar(255) acao
        varchar(255) entidade
        integer registro_id
        timestamptz data_hora
        text detalhes
    }

    CLIENTE ||..o{ PEDIDO : realiza
    UNIDADE ||..o{ PEDIDO : recebe
    CATEGORIA ||..o{ PRODUTO : classifica
    PEDIDO ||..o{ ITEM_PEDIDO : possui
    PRODUTO ||..o{ ITEM_PEDIDO : compoe
    PEDIDO ||..o{ PAGAMENTO : recebe
    PRODUTO ||..o{ ESTOQUE : possui
    UNIDADE ||..o{ ESTOQUE : mantem
    ESTOQUE ||..o{ MOVIMENTACAO_ESTOQUE : registra
    PERFIL ||..o{ USUARIO : define
    UNIDADE ||..o{ USUARIO : vincula
    USUARIO ||..o{ AUDITORIA : gera
```

## Legenda

- PK: chave primária.
- FK: chave estrangeira.
- UK: chave única.
- Cardinalidade 1:N: relacionamento de um para muitos.

## Restrições de integridade

- A quantidade de um item de pedido deve ser maior que zero.
- A quantidade em estoque deve ser maior ou igual a zero.
- A combinação produto_id e unidade_id em estoque deve ser única.
- O e-mail do usuário deve ser único.
- Todas as chaves estrangeiras são obrigatórias.
- O atributo data_pagamento admite valor nulo.
- As senhas dos usuários são armazenadas por meio de hash.

## Considerações

O modelo possui 12 entidades, 68 atributos, 12 chaves
primárias e 12 chaves estrangeiras.

A entidade ITEM_PEDIDO representa a associação entre
pedidos e produtos.

A entidade ESTOQUE representa a disponibilidade de
produtos por unidade.

A entidade AUDITORIA registra as operações realizadas
pelos usuários, permitindo a rastreabilidade das ações.

Os campos entidade e registro_id da auditoria identificam
logicamente o registro auditado, sem chave estrangeira
direta para as diferentes tabelas.

As cardinalidades representam as restrições do banco
de dados. Regras adicionais são controladas pela camada
de aplicação.

Fonte: elaboração própria, com base no arquivo
app/infrastructure/models.py.