
# Raízes do Nordeste — Back-End

API REST desenvolvida para o Projeto Multidisciplinar Raízes do Nordeste, destinada ao gerenciamento de clientes, produtos, estoque, pedidos, pagamentos simulados e auditoria de operações.

## Tecnologias

- Python 3.12
- FastAPI e Uvicorn
- PostgreSQL, psycopg e SQLAlchemy ORM
- Alembic para migrações
- Pydantic para validação de entradas
- PyJWT para autenticação
- pwdlib para hash de senhas
- python-dotenv para configuração
- pytest e httpx para testes automatizados
- Swagger UI para documentação interativa
- Git para controle de versão

## Arquitetura e organização

O projeto organiza as responsabilidades em camadas de API, aplicação, domínio, infraestrutura e configuração, favorecendo a manutenção, a separação de responsabilidades e a realização de testes automatizados.

```text
Projeto-Final-BackEnd/
├── app/
│   ├── main.py
│   ├── api/
│   │   ├── auditoria.py
│   │   ├── auth.py
│   │   ├── dependencies.py
│   │   ├── health.py
│   │   └── operacoes.py
│   ├── application/
│   │   ├── auditoria.py
│   │   └── pedidos.py
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   ├── domain/
│   │   └── regras.py
│   └── infrastructure/
│       ├── database.py
│       ├── models.py
│       └── pagamento_mock.py
├── migrations/
│   ├── env.py
│   └── versions/0001_initial.py
├── tests/
│   ├── test_auditoria.py
│   ├── test_auth.py
│   ├── test_canais.py
│   ├── test_consulta_pedidos.py
│   ├── test_dependencies.py
│   ├── test_erros.py
│   ├── test_health.py
│   ├── test_pedidos.py
│   ├── test_regras.py
│   └── test_security.py
├── .env.example
├── .gitignore
├── alembic.ini
├── BLOCO2.md
├── criar_admin.py
├── criar_operador.py
├── seed.py
├── requirements.txt
└── README.md
```

Arquivos `__init__.py` e arquivos auxiliares foram omitidos da árvore para facilitar a leitura.

### Responsabilidades das camadas

| Camada | Responsabilidade |
|---|---|
| API | Endpoints, validação de entradas e controle de acesso |
| Application | Fluxos de aplicação, pedidos, pagamentos e auditoria |
| Domain | Regras de negócio |
| Infrastructure | Banco de dados, modelos ORM e pagamento simulado |
| Core | Configurações, autenticação e segurança |
| Tests | Testes automatizados |
| Migrations | Versionamento da estrutura do banco de dados |

## Instalação e configuração

### Pré-requisitos

- Python 3.12
- PostgreSQL em execução
- Usuário do banco com permissões para criar tabelas e executar migrações
- PowerShell
- Git

Execute os comandos na raiz do projeto.

### 1. Ambiente virtual

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

### 2. Banco de dados e variáveis de ambiente

Crie um banco PostgreSQL chamado `raizes_do_nordeste`, por exemplo pelo pgAdmin ou executando o seguinte comando em uma conexão administrativa:

```sql
CREATE DATABASE raizes_do_nordeste;
```

Se o banco já existir, preserve-o.

Crie o arquivo de configuração local somente se ainda não existir:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Configure o `.env` com os valores do seu ambiente:

```ini
DB_HOST=localhost
DB_PORT=5432
DB_NAME=raizes_do_nordeste
DB_USER=postgres
DB_PASSWORD=
JWT_SECRET_KEY=
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=60
```

Preencha `DB_PASSWORD` com a senha local do PostgreSQL.

Gere uma chave JWT aleatória:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Copie o resultado para `JWT_SECRET_KEY` no `.env`.

Não publique a chave, a senha, tokens ou o arquivo `.env`. O arquivo `.env.example` é apenas um modelo sem credenciais reais.

### 3. Migrações e dados iniciais

```powershell
python -m alembic upgrade head
python seed.py
```

O seed cadastra:

- Perfis ADMIN e OPERADOR.
- Uma unidade de demonstração.
- Categoria Comidas regionais.
- Produto Cuscuz, com preço de R$ 12,00.
- Estoque inicial de 50 unidades.

O seed não cria usuários nem senhas. Os dados são fictícios.

### 4. Usuários de demonstração

```powershell
python criar_admin.py
python criar_operador.py
```

| Perfil | E-mail |
|---|---|
| ADMIN | admin@raizes.com.br |
| OPERADOR | operador@raizes.com.br |

Os scripts solicitam senha e confirmação de forma oculta, exigem pelo menos oito caracteres e armazenam o hash da senha.

Não há senha padrão.

Os scripts pressupõem os IDs de perfil ADMIN = 1, OPERADOR = 2 e unidade = 1. Confira esses vínculos antes de executá-los em bancos já populados.

### 5. Executar a API

```powershell
python -m uvicorn app.main:app --reload
```

Endereços locais:

| Recurso | Endereço |
|---|---|
| Swagger UI | http://127.0.0.1:8000/docs |
| OpenAPI | http://127.0.0.1:8000/openapi.json |
| Diagnóstico | http://127.0.0.1:8000/health |

O diagnóstico retorna `status: ok` e `database: connected` quando a conexão está disponível, ou HTTP 503 em caso de erro de conexão tratado.

## Autenticação e autorização

A API utiliza autenticação baseada em JSON Web Token (JWT) e controle de acesso por perfil.

### Autenticação pelo Swagger

1. Acesse o Swagger UI.
2. Localize o endpoint `POST /auth/login`.
3. Clique em **Try it out**.
4. Informe o e-mail e a senha cadastrados.
5. Execute a requisição.
6. Copie o `access_token` retornado.
7. Clique em **Authorize**.
8. Informe somente o token no campo Bearer.
9. Confirme a autorização.

Nas requisições HTTP diretas, utilize o cabeçalho:

```http
Authorization: Bearer <token>
```

A API valida assinatura, expiração e campos obrigatórios do JWT, verifica o usuário ativo e consulta seu perfil no banco.

Tokens ausentes, inválidos ou expirados resultam em HTTP 401. Usuários autenticados sem o perfil exigido recebem HTTP 403.

### Perfis de acesso

| Funcionalidade | ADMIN | OPERADOR |
|---|---|---|
| Consultar clientes | Sim | Sim |
| Cadastrar clientes | Sim | Sim |
| Consultar produtos | Sim | Sim |
| Cadastrar produtos | Sim | Não |
| Consultar categorias e unidades | Sim | Sim |
| Consultar estoque | Sim | Sim |
| Registrar entrada de estoque | Sim | Não |
| Consultar movimentações de estoque | Sim | Sim |
| Criar pedidos | Sim | Sim |
| Consultar pedidos | Sim | Sim |
| Registrar pagamentos | Sim | Sim |
| Consultar auditoria | Sim | Não |

## Endpoints

| Método | Rota | Acesso | Finalidade |
|---|---|---|---|
| GET | `/health` | Público | Diagnóstico |
| POST | `/auth/login` | Público | Autenticação |
| GET | `/clientes` | ADMIN / OPERADOR | Listagem de clientes |
| POST | `/clientes` | ADMIN / OPERADOR | Cadastro de cliente |
| GET | `/produtos` | ADMIN / OPERADOR | Listagem de produtos |
| POST | `/produtos` | ADMIN | Cadastro de produto |
| GET | `/categorias` | ADMIN / OPERADOR | Listagem de categorias |
| GET | `/unidades` | ADMIN / OPERADOR | Listagem de unidades |
| GET | `/estoque` | ADMIN / OPERADOR | Consulta de estoque |
| POST | `/estoque/entradas` | ADMIN | Entrada de estoque |
| GET | `/estoque/movimentacoes` | ADMIN / OPERADOR | Consulta de movimentações |
| GET | `/pedidos` | ADMIN / OPERADOR | Listagem e filtro de pedidos |
| POST | `/pedidos` | ADMIN / OPERADOR | Criação de pedido |
| GET | `/pedidos/{pedido_id}` | ADMIN / OPERADOR | Consulta de pedido, itens e pagamentos |
| POST | `/pedidos/{pedido_id}/pagamentos` | ADMIN / OPERADOR | Registro de pagamento simulado |
| GET | `/auditoria` | ADMIN | Consulta de auditoria |

## Canais de atendimento

A API aceita cinco canais de pedidos:

| Canal | Descrição |
|---|---|
| APP | Aplicativo |
| WEB | Plataforma web |
| TOTEM | Terminal de autoatendimento |
| BALCAO | Atendimento presencial |
| PICKUP | Retirada de pedidos |

Os canais são validados na entrada da API. Valores não permitidos resultam em HTTP 422.

### Consulta de pedidos por canal

O endpoint `GET /pedidos` aceita o parâmetro opcional `canal_pedido`.

Exemplos:

```http
GET /pedidos
GET /pedidos?canal_pedido=APP
GET /pedidos?canal_pedido=WEB
GET /pedidos?canal_pedido=TOTEM
GET /pedidos?canal_pedido=BALCAO
GET /pedidos?canal_pedido=PICKUP
```

Sem o parâmetro, são retornados todos os pedidos acessíveis pelo perfil autorizado.

Os resultados são ordenados pelo ID do pedido em ordem decrescente.

Quando não existem pedidos para o canal informado, a API retorna uma lista vazia.

### Exemplo de criação de pedido

Endpoint: `POST /pedidos`

```json
{
  "cliente_id": 1,
  "unidade_id": 1,
  "canal_pedido": "PICKUP",
  "itens": [
    {
      "produto_id": 1,
      "quantidade": 2
    }
  ]
}
```

Os IDs utilizados no exemplo devem corresponder a registros existentes no banco de dados.

## Regras de negócio

- Produtos possuem preço positivo.
- Itens de pedidos e entradas de estoque exigem quantidades positivas.
- A criação de pedidos verifica clientes, unidades e produtos ativos.
- Itens repetidos são agrupados.
- O saldo de estoque é validado antes da criação do pedido.
- O valor total é calculado pela aplicação.
- O pedido nasce com status `AGUARDANDO_PAGAMENTO`, sem reduzir o estoque.
- Canais aceitos: `APP`, `WEB`, `TOTEM`, `BALCAO` e `PICKUP`.
- Métodos de pagamento aceitos: `PIX`, `CARTAO` e `DINHEIRO`.
- O pagamento é simulado pelo campo `simular_aprovacao`.
- Quando o pagamento é aprovado, o estoque é revalidado e reduzido.
- Pagamentos aprovados geram movimentações de saída de estoque.
- Após a aprovação, o pedido passa para o status `PAGO`.
- Pagamentos recusados preservam o estoque.
- Pedidos que não aguardam pagamento não podem ser pagos novamente pelo fluxo implementado.

## Pagamentos simulados

O sistema utiliza um mecanismo de pagamento simulado para demonstrar o fluxo de aprovação e recusa de transações.

Não existe integração com instituições financeiras, operadoras de cartão ou gateways de pagamento reais.

A simulação permite validar as regras de negócio relacionadas aos pedidos, pagamentos, movimentações de estoque e auditoria sem realizar transações financeiras reais.

## Auditoria

A auditoria registra:

- Usuário responsável.
- Ação realizada.
- Entidade afetada.
- ID do registro.
- Data e hora.
- Detalhes da operação.

Foram demonstradas as seguintes ações:

| Ação | Descrição |
|---|---|
| `CADASTRAR_PRODUTO` | Cadastro de produto |
| `ENTRADA_ESTOQUE` | Entrada de estoque |
| `CADASTRAR_CLIENTE` | Cadastro de cliente |
| `CRIAR_PEDIDO` | Criação de pedido |
| `REGISTRAR_PAGAMENTO` | Registro de pagamento |

A consulta `GET /auditoria` é exclusiva do ADMIN e aceita os seguintes parâmetros opcionais:

| Parâmetro | Descrição |
|---|---|
| `usuario_id` | ID positivo do usuário |
| `acao` | Ação, normalizada para maiúsculas |
| `entidade` | Entidade, normalizada para minúsculas |
| `pagina` | Página, mínimo 1, padrão 1 |
| `limite` | Registros por página, de 1 a 100, padrão 20 |

Exemplo:

```http
GET /auditoria?entidade=estoque&pagina=1&limite=20
```

A resposta contém `total`, `pagina`, `limite`, `total_paginas` e `registros`, ordenados pelo ID da auditoria em ordem decrescente.

## Padronização das respostas de erro

A API possui tratamento centralizado de exceções HTTP, erros de validação e exceções internas, preservando os códigos HTTP e os cabeçalhos de autenticação.

### Exemplo de recurso não encontrado

HTTP 404:

```json
{
  "codigo": 404,
  "detail": "Pedido não encontrado"
}
```

### Exemplo de falha de autenticação

HTTP 401:

```json
{
  "codigo": 401,
  "detail": "Token invalido, ausente ou expirado"
}
```

### Exemplo de erro interno

HTTP 500:

```json
{
  "codigo": 500,
  "detail": "Erro interno do servidor"
}
```

### Códigos HTTP

| Código | Significado |
|---|---|
| 200 | Requisição realizada com sucesso |
| 201 | Recurso criado com sucesso |
| 400 | Requisição inválida |
| 401 | Falha de autenticação |
| 403 | Acesso não autorizado |
| 404 | Recurso não encontrado |
| 409 | Conflito com regras de negócio |
| 422 | Erro de validação dos dados |
| 500 | Erro interno do servidor |
| 503 | Serviço indisponível |

Os erros de validação preservam o campo `detail` como uma lista de detalhes, sem incluir diretamente os valores de entrada rejeitados.

O tratamento de exceções internas evita retornar detalhes técnicos da falha ao consumidor da API.

O diagnóstico de saúde possui tratamento próprio para indisponibilidade do banco de dados.

A documentação automática do Swagger ainda não apresenta esquemas personalizados para todas as respostas de erro.

## Segurança e proteção de dados

O projeto implementa os seguintes mecanismos:

- Autenticação por JWT.
- Validação da assinatura e expiração dos tokens.
- Hash de senhas utilizando pwdlib.
- Controle de acesso baseado em perfis.
- Verificação de usuários ativos.
- Validação de entradas com Pydantic.
- Configuração de credenciais por variáveis de ambiente.
- Exclusão do arquivo `.env` do controle de versão.
- Auditoria de operações.
- Tratamento de exceções internas sem exposição de detalhes técnicos ao consumidor da API.

Os dados utilizados nas demonstrações devem ser fictícios.

Esses mecanismos contribuem para a proteção dos dados, mas não representam certificação de segurança ou comprovação de conformidade integral com a Lei Geral de Proteção de Dados (LGPD).

A utilização em produção exige avaliação adicional de políticas de retenção, anonimização, exclusão de dados pessoais, controle de acesso e segurança da infraestrutura.

## Testes automatizados

A suíte de testes utiliza pytest e contempla autenticação, autorização, segurança, regras de negócio, pedidos, pagamentos, auditoria, canais de atendimento, consultas e tratamento de erros.

Execute os testes na raiz do projeto, com o ambiente virtual ativo e a configuração local disponível:

```powershell
python -m pytest -v
```

Para uma execução resumida:

```powershell
python -m pytest -q
```

### Distribuição dos testes

| Arquivo | Testes aprovados |
|---|---:|
| test_health.py | 2 |
| test_security.py | 7 |
| test_dependencies.py | 8 |
| test_auditoria.py | 13 |
| test_regras.py | 6 |
| test_pedidos.py | 22 |
| test_auth.py | 9 |
| test_canais.py | 6 |
| test_consulta_pedidos.py | 12 |
| test_erros.py | 5 |
| **Total** | **90** |

### Resultado da execução

```text
90 passed, 1 warning in 5.56s
```

| Indicador | Resultado |
|---|---:|
| Total de testes | 90 |
| Testes aprovados | 90 |
| Testes com falha | 0 |
| Avisos | 1 |
| Taxa de aprovação | 100% |
| Tempo de execução registrado | 5,56 segundos |

Foi observado um aviso de depreciação relacionado ao uso de httpx com Starlette TestClient, sem impacto na aprovação dos testes.

A aprovação dos testes não implica cobertura integral do código nem certificação de segurança.

Utilize um ambiente de testes separado de dados reais.

## Validação manual

Além dos testes automatizados, foram realizadas validações manuais utilizando o Swagger UI e o ambiente local com PostgreSQL.

Entre as funcionalidades demonstradas estão:

- Diagnóstico da API.
- Autenticação de usuários.
- Cadastro de clientes.
- Cadastro de produtos.
- Controle de estoque.
- Criação de pedidos.
- Pagamentos simulados.
- Consulta de auditoria.
- Listagem de pedidos.
- Filtragem de pedidos por canal.
- Criação e consulta de pedidos pelo canal PICKUP.
- Resposta padronizada de erro de autenticação HTTP 401.

## Limitações e cuidados

- Projeto acadêmico, sem integração com gateway financeiro real.
- Os scripts de usuários dependem dos IDs iniciais descritos anteriormente.
- A consulta de pedidos restringe o acesso por perfil, mas não explicitamente pela unidade do usuário.
- A listagem de pedidos não possui paginação.
- A API é executada localmente para desenvolvimento.
- A implantação em produção exige HTTPS, revisão das políticas de acesso e controles adicionais de segurança.
- A conformidade integral com a LGPD exige avaliação e implementação de medidas adicionais.
- O aviso de depreciação relacionado ao httpx permanece como melhoria técnica futura.
- O arquivo `BLOCO2.md` é uma instrução histórica de uma etapa anterior. Este README descreve o fluxo de instalação atual.

## Finalidade acadêmica

O projeto Raízes do Nordeste foi desenvolvido no contexto de um Projeto Multidisciplinar, aplicando conhecimentos relacionados a:

- Desenvolvimento Back-End.
- APIs REST.
- Engenharia de software.
- Banco de dados relacionais.
- Modelagem de sistemas.
- Arquitetura em camadas.
- Segurança da informação.
- Regras de negócio.
- Testes automatizados.
- Documentação técnica.
- Controle de versão.

O sistema tem finalidade educacional e demonstrativa.


## Coleção de testes Postman

O projeto disponibiliza o arquivo `Raizes_do_Nordeste.postman_collection.json`, contendo dez cenários de validação funcional da API REST.

### Instruções de execução

1. Iniciar o PostgreSQL e a API com Uvicorn.
2. Importar a coleção JSON no Postman.
3. Criar um ambiente local com as variáveis `email`, `senha` e `token`.
4. Preencher as credenciais de um administrador cadastrado e deixar o token inicialmente vazio.
5. Selecionar o ambiente criado.
6. Executar a coleção pelo Collection Runner, utilizando uma iteração.

O token JWT é obtido automaticamente após o login válido. A execução pressupõe a existência dos dados de demonstração e cria um novo pedido PICKUP.

### Resultados obtidos

| Cenário | HTTP esperado | Resultado |
|---|---|---|
| Diagnóstico da API | 200 | Aprovado |
| Login válido | 200 | Aprovado |
| Listagem de produtos | 200 | Aprovado |
| Consulta de estoque | 200 | Aprovado |
| Criação de pedido PICKUP | 201 | Aprovado |
| Filtragem de pedidos PICKUP | 200 | Aprovado |
| Login inválido | 401 | Aprovado |
| Consulta sem token | 401 | Aprovado |
| Pedido inexistente | 404 | Aprovado |
| Canal inválido | 422 | Aprovado |

### Resumo da execução

- Data: 14/12/2026.
- Cenários positivos: 6.
- Cenários negativos: 4.
- Total de cenários: 10.
- Verificações automáticas: 16.
- Verificações aprovadas: 16.
- Falhas: 0.
- Erros: 0.
- Taxa de aprovação: 100%.
- Duração total: 1,807 segundos.
- Tempo médio de resposta: 43 milissegundos.

A coleção foi validada em ambiente local, utilizando a API integrada ao PostgreSQL. Senhas reais e tokens de autenticação não devem ser publicados no repositório.