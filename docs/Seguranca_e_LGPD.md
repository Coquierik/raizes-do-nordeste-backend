
# Segurança da Informação e LGPD

## Projeto Raízes do Nordeste

## 1. Introdução

Durante o desenvolvimento do sistema Raízes do Nordeste,
foram consideradas medidas de segurança para proteger os
dados dos clientes e usuários, controlar o acesso às
funcionalidades e registrar as operações realizadas.

A Lei Geral de Proteção de Dados Pessoais (LGPD),
Lei nº 13.709/2018, foi utilizada como referência para
a definição dessas medidas e das propostas de melhoria
relacionadas à proteção de dados.

## 2. Dados pessoais e finalidade

O sistema armazena apenas os dados necessários para
as funcionalidades previstas no projeto.

| Dados | Finalidade |
|---|---|
| Nome, e-mail e telefone do cliente | Cadastro e identificação do cliente |
| Nome e e-mail do usuário | Identificação e autenticação |
| Hash da senha | Proteção das credenciais |
| Perfil e unidade do usuário | Controle de acesso |
| Histórico de pedidos | Controle das operações comerciais |
| Registros de auditoria | Identificação das operações realizadas |

O sistema não solicita CPF, RG ou dados bancários.

Como o pagamento é simulado, não existe armazenamento
de números de cartões ou integração com instituições
financeiras.

Essa abordagem considera principalmente os princípios
de finalidade, necessidade, segurança e prevenção
previstos no artigo 6º da LGPD.

Em uma utilização comercial, a execução de contrato
e o cumprimento de obrigações legais poderão ser
utilizados como bases legais, dependendo da finalidade
do tratamento dos dados.

## 3. Medidas de segurança implementadas

### 3.1. Autenticação e senhas

Para proteger o acesso ao sistema, foi utilizada
a autenticação por JWT (JSON Web Token).

Após realizar o login com credenciais válidas, o usuário
recebe um token com prazo de expiração, que deve ser
enviado nas requisições aos endpoints protegidos.

As senhas são armazenadas utilizando hash, por meio
da biblioteca pwdlib, evitando seu armazenamento
em texto puro.

### 3.2. Controle de acesso

Foram definidos dois perfis de acesso:

- ADMIN: possui acesso às funcionalidades administrativas
  e operacionais.
- OPERADOR: possui acesso às funcionalidades operacionais,
  como cadastro de clientes, consulta de produtos,
  criação de pedidos e pagamentos.

O cadastro de produtos, as entradas de estoque e a
consulta de auditoria são restritos ao administrador.

### 3.3. Proteção das configurações

As credenciais do banco de dados e a chave secreta
do JWT são configuradas por meio de variáveis de ambiente.

O arquivo .env foi incluído no .gitignore para evitar
que informações sensíveis sejam enviadas ao repositório.

Também foi disponibilizado o arquivo .env.example
para auxiliar na configuração do ambiente.

### 3.4. Integridade dos dados

O PostgreSQL utiliza chaves primárias, chaves estrangeiras
e restrições para garantir a integridade dos registros.

A API também realiza a validação dos dados recebidos
e das regras de negócio, evitando situações como
pedidos inválidos e estoque negativo.

## 4. Auditoria

Foi implementada uma tabela de auditoria para registrar
as operações previstas no sistema.

Os registros permitem identificar:

- O usuário responsável pela operação.
- A ação realizada.
- A entidade e o registro relacionados.
- A data e o horário da operação.
- Informações complementares sobre a ação.

A consulta desses registros é permitida somente
ao perfil ADMIN.

A auditoria auxilia na identificação de alterações,
na investigação de inconsistências e na rastreabilidade
das operações.

## 5. Retenção e anonimização dos dados

Como proposta para uma futura utilização do sistema,
os dados pessoais deverão ser mantidos somente pelo
tempo necessário para atender às suas finalidades
e às obrigações legais aplicáveis.

| Informação | Política proposta |
|---|---|
| Dados de clientes | Revisão após 24 meses de inatividade |
| Dados de usuários | Revisão após o encerramento do vínculo profissional |
| Pedidos e pagamentos | Conservação conforme as obrigações legais aplicáveis |
| Registros de auditoria | Retenção de 12 meses, salvo necessidade justificada |
| Backups | Ciclo de retenção de 30 dias |

Os prazos apresentados são sugestões para o projeto,
e não prazos obrigatórios estabelecidos pela LGPD.

Quando os dados não forem mais necessários e não
houver obrigação de conservação, poderá ser realizada
sua exclusão ou anonimização.

Uma possibilidade seria remover ou substituir informações
como nome, e-mail e telefone, preservando os dados
comerciais necessários para fins estatísticos.

Entretanto, também seria necessário avaliar os vínculos
entre os registros para impedir a identificação indireta
do cliente. A simples substituição dos dados cadastrais
não garante uma anonimização efetiva.

Essas medidas são propostas de melhoria e ainda não
possuem implementação automatizada no sistema.

## 6. Limitações e melhorias futuras

Por se tratar de um projeto acadêmico, algumas medidas
poderão ser implementadas em versões futuras:

- Utilização de HTTPS em ambiente de produção.
- Limitação de tentativas de login.
- Realização de backups periódicos e protegidos.
- Automatização da retenção e anonimização dos dados.
- Restrição de acesso aos registros por unidade.
- Monitoramento de incidentes de segurança.
- Canal de atendimento para solicitações dos titulares,
  como acesso, correção e exclusão de dados, conforme
  as condições previstas na LGPD.

Os mecanismos de autenticação, controle de acesso
e regras de negócio foram verificados por meio dos
testes automatizados e dos testes realizados no Postman.

As medidas implementadas contribuem para a segurança
do sistema, mas não garantem, isoladamente, sua
conformidade integral com a LGPD.

## 7. Referências

BRASIL. Lei nº 13.709, de 14 de agosto de 2018.
Lei Geral de Proteção de Dados Pessoais (LGPD).

Disponível em:
https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm

AUTORIDADE NACIONAL DE PROTEÇÃO DE DADOS (ANPD).

Disponível em:
https://www.gov.br/anpd/pt-br

FASTAPI. Documentação oficial.

Disponível em:
https://fastapi.tiangolo.com/

OWASP FOUNDATION. OWASP Top Ten.

Disponível em:
https://owasp.org/www-project-top-ten/
