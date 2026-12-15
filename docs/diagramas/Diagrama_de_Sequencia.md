
# Diagrama de Sequência

## Raízes do Nordeste

O diagrama representa a interação entre o usuário autenticado, a API REST, a camada de aplicação, o serviço de pagamento simulado e o banco de dados PostgreSQL durante o processo de criação e pagamento de um pedido.

```mermaid
sequenceDiagram
    autonumber

    actor U as Administrador ou Operador
    participant API as API REST - FastAPI
    participant AUTH as Autenticação JWT
    participant APP as Camada de Aplicação
    participant MOCK as Pagamento Simulado
    participant DB as PostgreSQL

    U->>API: POST /auth/login
    API->>DB: Consultar usuário
    DB-->>API: Dados do usuário
    API->>AUTH: Validar credenciais e gerar JWT
    AUTH-->>API: Token de acesso
    API-->>U: HTTP 200 - Token JWT

    U->>API: POST /pedidos com JWT
    API->>AUTH: Validar token e perfil
    AUTH-->>API: Acesso autorizado
    API->>APP: Solicitar criação do pedido
    APP->>DB: Consultar cliente, unidade e produtos
    DB-->>APP: Dados cadastrais
    APP->>DB: Consultar disponibilidade de estoque
    DB-->>APP: Quantidades disponíveis

    alt Dados válidos e estoque suficiente
        APP->>APP: Calcular valor total
        APP->>DB: Registrar pedido e itens
        DB-->>APP: Pedido registrado
        APP-->>API: Pedido aguardando pagamento
        API->>DB: Registrar auditoria
        API-->>U: HTTP 201 - Pedido criado
    else Violação de regra de negócio
        APP-->>API: Erro de negócio
        API-->>U: Resposta de erro padronizada
    end

    opt Pedido criado com sucesso
        U->>API: POST /pedidos/{pedido_id}/pagamentos
        API->>AUTH: Validar token e perfil
        AUTH-->>API: Acesso autorizado
        API->>APP: Solicitar pagamento
        APP->>DB: Consultar e bloquear pedido
        DB-->>APP: Dados do pedido
        APP->>APP: Validar situação do pedido
        APP->>MOCK: Simular pagamento
        MOCK-->>APP: Resultado da simulação

        alt Pagamento aprovado
            APP->>DB: Bloquear e validar estoque

            alt Estoque suficiente
                APP->>DB: Atualizar quantidade em estoque
                APP->>DB: Registrar movimentação de saída
                APP->>DB: Registrar pagamento aprovado
                APP->>DB: Atualizar pedido para PAGO
                APP-->>API: Pagamento registrado
                API->>DB: Registrar auditoria
                API-->>U: Resposta de sucesso
            else Estoque insuficiente
                APP-->>API: Erro de negócio
                API-->>U: Resposta de erro padronizada
            end

        else Pagamento recusado
            APP->>DB: Registrar pagamento recusado
            Note over APP,DB: Estoque permanece inalterado
            Note over APP,DB: Pedido permanece aguardando pagamento
            APP-->>API: Resultado do pagamento
            API->>DB: Registrar auditoria
            API-->>U: Resultado da simulação
        end
    end
```

## Participantes

| Participante | Responsabilidade |
|---|---|
| Administrador ou Operador | Realizar operações autorizadas no sistema. |
| API REST | Receber requisições, validar entradas e retornar respostas HTTP. |
| Autenticação JWT | Validar credenciais, tokens e permissões de acesso. |
| Camada de Aplicação | Executar os casos de uso e aplicar as regras de negócio. |
| Pagamento Simulado | Simular a aprovação ou recusa de pagamentos. |
| PostgreSQL | Persistir os registros e garantir a integridade dos dados. |

## Fluxo principal

1. O usuário realiza a autenticação.
2. A API retorna um token JWT.
3. O usuário solicita a criação de um pedido.
4. O sistema valida a autenticação e as permissões.
5. A aplicação verifica os dados cadastrais e a disponibilidade de estoque.
6. O valor total do pedido é calculado.
7. O pedido e seus itens são registrados.
8. O pedido permanece com status AGUARDANDO_PAGAMENTO.
9. A operação é registrada na auditoria.
10. O usuário solicita o pagamento do pedido.
11. O sistema valida a situação do pedido.
12. O serviço de pagamento simula a transação.
13. Em caso de aprovação, a disponibilidade de estoque é novamente verificada.
14. O estoque é atualizado e a movimentação de saída é registrada.
15. O pagamento é registrado e o pedido recebe o status PAGO.
16. A operação é registrada na auditoria.

## Fluxos alternativos

### Falha de autenticação ou autorização

- Credenciais inválidas retornam HTTP 401.
- Tokens ausentes, inválidos ou expirados retornam HTTP 401.
- Usuários sem a permissão necessária recebem HTTP 403.
- A operação protegida não é executada.

### Dados inválidos

- Dados incompatíveis com o esquema da requisição retornam HTTP 422.
- Violações de regras de negócio retornam erros HTTP padronizados.

### Estoque insuficiente

- O sistema verifica a disponibilidade durante a criação do pedido.
- A disponibilidade é novamente verificada durante o pagamento aprovado.
- O sistema impede que a quantidade em estoque se torne negativa.

### Pagamento recusado

- A tentativa de pagamento é registrada.
- O estoque não sofre baixa.
- O pedido permanece aguardando pagamento.

## Regras de negócio representadas

- Autenticação baseada em JWT.
- Controle de acesso por perfil.
- Validação de clientes, unidades e produtos.
- Validação da disponibilidade de estoque.
- Cálculo do valor total do pedido.
- Registro dos itens do pedido.
- Pagamento simulado.
- Baixa de estoque após aprovação do pagamento.
- Controle de concorrência por bloqueio de registros.
- Registro de movimentações de estoque.
- Rastreabilidade por meio de auditoria.
- Padronização das respostas de erro.

## Legenda

- Setas contínuas: solicitações e chamadas.
- Setas tracejadas: respostas e retornos.
- alt: caminhos alternativos condicionais.
- opt: execução condicionada de um fluxo.
- Note: observações sobre o comportamento do sistema.
- Numeração: ordem das interações representadas.

## Considerações

O diagrama apresenta uma visão lógica do fluxo de criação e pagamento de pedidos.

O fluxo é aplicável aos canais APP, WEB, TOTEM, BALCAO e PICKUP.

A criação do pedido não realiza a baixa imediata de estoque.

A baixa ocorre somente após a aprovação do pagamento e a validação da disponibilidade.

O pagamento é exclusivamente simulado, sem integração com instituições financeiras e sem movimentação de valores reais.

As interações foram simplificadas para facilitar a compreensão da arquitetura e das regras de negócio, não representando individualmente todas as chamadas internas do código.

**Fonte:** elaboração própria, com base nos módulos de autenticação, operações, pedidos, segurança, pagamento simulado e auditoria do sistema Raízes do Nordeste.
