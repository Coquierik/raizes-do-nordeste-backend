# Diagrama de Classes

## Raízes do Nordeste

O diagrama representa as classes de persistência do sistema,
implementadas em Python com SQLAlchemy, seus atributos,
tipos de dados e associações.

```mermaid
classDiagram
    direction TB

    class Cliente {
        +int cliente_id
        +str nome
        +str email
        +str telefone
        +datetime data_cadastro
        +bool status
    }

    class Unidade {
        +int unidade_id
        +str nome
        +str endereco
        +str telefone
        +bool status
    }

    class Categoria {
        +int categoria_id
        +str nome
        +str descricao
        +bool status
    }

    class Perfil {
        +int perfil_id
        +str nome
        +str descricao
    }

    class Produto {
        +int produto_id
        +str nome_produto
        +datetime data_cadastro
        +bool status
        +Decimal preco
        +int categoria_id
    }

    class Pedido {
        +int pedido_id
        +datetime data_cadastro
        +str status
        +int unidade_id
        +int cliente_id
        +str canal_pedido
        +Decimal total
    }

    class ItemPedido {
        +int item_pedido_id
        +int pedido_id
        +int quantidade
        +int produto_id
        +Decimal preco_unitario
    }

    class Pagamento {
        +int pagamento_id
        +int pedido_id
        +Decimal valor
        +str metodo_pagamento
        +str status
        +datetime data_pagamento
    }

    class Estoque {
        +int estoque_id
        +int produto_id
        +int unidade_id
        +int quantidade
        +datetime data_atualizacao
    }

    class MovimentacaoEstoque {
        +int movimentacao_id
        +int estoque_id
        +str tipo
        +int quantidade
        +datetime data_movimentacao
        +str motivo
    }

    class Usuario {
        +int usuario_id
        +int perfil_id
        +int unidade_id
        +str nome
        +str email
        +str senha_hash
        +bool status
        +datetime data_cadastro
    }

    class Auditoria {
        +int auditoria_id
        +int usuario_id
        +str acao
        +str entidade
        +int registro_id
        +datetime data_hora
        +str detalhes
    }

    Categoria "1" -- "0..*" Produto : classifica
    Cliente "1" -- "0..*" Pedido : realiza
    Unidade "1" -- "0..*" Pedido : recebe
    Pedido "1" -- "0..*" ItemPedido : possui
    Produto "1" -- "0..*" ItemPedido : integra
    Pedido "1" -- "0..*" Pagamento : recebe
    Produto "1" -- "0..*" Estoque : possui
    Unidade "1" -- "0..*" Estoque : mantém
    Estoque "1" -- "0..*" MovimentacaoEstoque : registra
    Perfil "1" -- "0..*" Usuario : define
    Unidade "1" -- "0..*" Usuario : vincula
    Usuario "1" -- "0..*" Auditoria : gera
```

## Responsabilidades das classes

| Classe | Responsabilidade |
|---|---|
| Cliente | Armazenar os dados cadastrais dos clientes. |
| Unidade | Representar as unidades de atendimento. |
| Categoria | Classificar os produtos comercializados. |
| Perfil | Representar os perfis de acesso. |
| Produto | Armazenar informações e preços dos produtos. |
| Pedido | Representar os pedidos realizados nos canais de atendimento. |
| ItemPedido | Representar os produtos e quantidades de cada pedido. |
| Pagamento | Registrar as transações de pagamento simulado. |
| Estoque | Controlar a disponibilidade de produtos por unidade. |
| MovimentacaoEstoque | Registrar as movimentações de estoque. |
| Usuario | Representar os usuários autenticados do sistema. |
| Auditoria | Registrar as operações realizadas pelos usuários. |

## Organização arquitetural

As classes apresentadas pertencem à camada de infraestrutura
e utilizam o ORM SQLAlchemy para o mapeamento objeto-relacional.

Todas as classes herdam da classe Base, utilizada pelo
SQLAlchemy para o mapeamento das tabelas do banco de dados.

As responsabilidades do sistema são distribuídas entre
as seguintes camadas:

- API: exposição dos endpoints REST e controle de acesso.
- Application: execução dos casos de uso e regras operacionais.
- Domain: regras de negócio.
- Infrastructure: persistência de dados e pagamento simulado.
- Core: configurações e mecanismos de segurança.

## Regras de negócio relacionadas

- Os pedidos devem possuir cliente, unidade e produtos válidos.
- A criação de pedidos exige disponibilidade de estoque.
- A quantidade dos itens deve ser maior que zero.
- O estoque não pode apresentar quantidade negativa.
- A baixa de estoque ocorre após a aprovação do pagamento.
- Os pagamentos são simulados.
- As permissões são determinadas pelo perfil do usuário.
- As senhas são armazenadas por meio de hash.
- A auditoria permite a rastreabilidade das operações registradas.

## Legenda

- + : atributo público.
- 1 : exatamente uma ocorrência.
- 0..* : zero ou várias ocorrências.
- Linha contínua: associação entre classes.
- Decimal: tipo utilizado para valores monetários.
- datetime: tipo utilizado para datas e horários.

## Considerações

O diagrama apresenta 12 classes, 68 atributos e 12 associações.

As associações representam os vínculos estabelecidos pelas
chaves estrangeiras do modelo de persistência.

A multiplicidade representa as restrições do banco de dados.
Regras adicionais, como a obrigatoriedade de pelo menos um
item por pedido, são controladas pela camada de aplicação.

A herança da classe Base foi omitida graficamente para
facilitar a leitura.

Os métodos herdados do SQLAlchemy não foram representados,
pois o objetivo é documentar as classes efetivamente
declaradas no modelo de persistência.

O atributo data_pagamento admite valor nulo.

O atributo senha_hash armazena o hash da senha, e não
a senha em texto puro.

Fonte: elaboração própria, com base no arquivo
app/infrastructure/models.py.