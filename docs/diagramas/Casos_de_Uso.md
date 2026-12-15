# Diagrama de Casos de Uso

## Raízes do Nordeste

O diagrama apresenta as funcionalidades disponibilizadas
pela API REST e as permissões dos atores do sistema.

```mermaid
flowchart LR
    ADMIN["👤 Administrador"]
    OPERADOR["👤 Operador"]
    PUBLICO["👤 Usuário não autenticado"]

    subgraph SISTEMA["Sistema Raízes do Nordeste"]
        direction TB

        UC01([Consultar diagnóstico da API])
        UC02([Realizar autenticação])
        UC03([Cadastrar cliente])
        UC04([Consultar clientes])
        UC05([Consultar produtos])
        UC06([Consultar categorias])
        UC07([Consultar unidades])
        UC08([Consultar estoque])
        UC09([Consultar movimentações de estoque])
        UC10([Criar pedido])
        UC11([Listar e filtrar pedidos])
        UC12([Consultar detalhes do pedido])
        UC13([Registrar pagamento simulado])
        UC14([Cadastrar produto])
        UC15([Registrar entrada de estoque])
        UC16([Consultar auditoria])
    end

    PUBLICO --- UC01
    PUBLICO --- UC02

    OPERADOR --- UC03
    OPERADOR --- UC04
    OPERADOR --- UC05
    OPERADOR --- UC06
    OPERADOR --- UC07
    OPERADOR --- UC08
    OPERADOR --- UC09
    OPERADOR --- UC10
    OPERADOR --- UC11
    OPERADOR --- UC12
    OPERADOR --- UC13

    ADMIN --- UC03
    ADMIN --- UC04
    ADMIN --- UC05
    ADMIN --- UC06
    ADMIN --- UC07
    ADMIN --- UC08
    ADMIN --- UC09
    ADMIN --- UC10
    ADMIN --- UC11
    ADMIN --- UC12
    ADMIN --- UC13
    ADMIN --- UC14
    ADMIN --- UC15
    ADMIN --- UC16

    classDef ator fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef caso fill:#f0fdf4,stroke:#16a34a,color:#14532d
    classDef restrito fill:#fef3c7,stroke:#d97706,color:#78350f

    class ADMIN,OPERADOR,PUBLICO ator
    class UC01,UC02,UC03,UC04,UC05,UC06,UC07,UC08,UC09,UC10,UC11,UC12,UC13 caso
    class UC14,UC15,UC16 restrito
```

## Atores do sistema

### Administrador (ADMIN)

Usuário autenticado responsável pelo gerenciamento
operacional e administrativo do sistema.

Possui acesso às funcionalidades do operador e às
operações exclusivas de cadastro de produtos, entrada
de estoque e consulta de auditoria.

### Operador (OPERADOR)

Usuário autenticado responsável pelas operações
relacionadas aos clientes, consultas, pedidos e
pagamentos simulados.

Não possui acesso às funcionalidades administrativas
restritas.

### Usuário não autenticado

Representa o usuário antes da autenticação.

Pode consultar o diagnóstico da API e realizar login,
mas não pode acessar os recursos protegidos.

## Matriz de permissões

| Funcionalidade | Público | ADMIN | OPERADOR |
|---|---|---|---|
| Diagnóstico da API | Sim | Sim | Sim |
| Autenticação | Sim | Sim | Sim |
| Cadastro de clientes | Não | Sim | Sim |
| Consulta de clientes | Não | Sim | Sim |
| Consulta de produtos | Não | Sim | Sim |
| Consulta de categorias | Não | Sim | Sim |
| Consulta de unidades | Não | Sim | Sim |
| Consulta de estoque | Não | Sim | Sim |
| Consulta de movimentações | Não | Sim | Sim |
| Criação de pedidos | Não | Sim | Sim |
| Listagem e filtro de pedidos | Não | Sim | Sim |
| Consulta de detalhes do pedido | Não | Sim | Sim |
| Registro de pagamento simulado | Não | Sim | Sim |
| Cadastro de produtos | Não | Sim | Não |
| Entrada de estoque | Não | Sim | Não |
| Consulta de auditoria | Não | Sim | Não |

## Regras de acesso

- Os recursos protegidos exigem autenticação JWT.
- O sistema verifica se o usuário está ativo.
- As permissões são determinadas pelo perfil do usuário.
- Tokens ausentes, inválidos ou expirados retornam HTTP 401.
- Usuários sem a permissão necessária recebem HTTP 403.
- As operações administrativas são restritas ao ADMIN.
- Os canais APP, WEB, TOTEM, BALCAO e PICKUP são
  aceitos na criação e filtragem de pedidos.
- Os pagamentos são simulados, sem integração
  com instituições financeiras.

## Legenda

- Azul: atores do sistema.
- Verde: funcionalidades públicas ou operacionais.
- Amarelo: funcionalidades exclusivas do administrador.
- Retângulo externo: limite do sistema.
- Linhas: associação entre atores e funcionalidades.

## Considerações

O diagrama representa 3 tipos de atores e 16 casos de uso.

O cliente cadastrado é uma entidade do domínio e não
um ator autenticado diretamente na API implementada.

Os canais de atendimento são representados como
atributos dos pedidos, e não como atores independentes.

A representação foi elaborada utilizando Mermaid,
com adaptação visual da notação de casos de uso UML.

Fonte: elaboração própria, com base nos módulos
app/api/auth.py, app/api/dependencies.py,
app/api/operacoes.py, app/api/health.py e
app/api/auditoria.py.