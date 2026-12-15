
# Segurança da Informação e LGPD

## Raízes do Nordeste

## 1. Introdução

O sistema Raízes do Nordeste foi desenvolvido considerando
requisitos de segurança da informação, proteção de dados
pessoais, controle de acesso e rastreabilidade das operações.

Este documento apresenta os mecanismos implementados no
back-end e as medidas recomendadas para adequação à Lei
Geral de Proteção de Dados Pessoais (LGPD), Lei Federal
nº 13.709/2018.

O projeto possui finalidade acadêmica e não representa
uma certificação de conformidade integral com a LGPD.

## 2. Identificação dos dados pessoais

O sistema realiza o tratamento de dados pessoais necessários
ao cadastro de clientes, à identificação dos usuários e
à execução das operações comerciais.

| Titular | Dados armazenados | Finalidade |
|---|---|---|
| Cliente | Nome, e-mail e telefone | Identificação e cadastro |
| Cliente | Data de cadastro e status | Gestão cadastral |
| Usuário | Nome e e-mail | Identificação e autenticação |
| Usuário | Hash da senha | Segurança da autenticação |
| Usuário | Perfil e unidade | Controle de acesso |
| Usuário | Data de cadastro e status | Gestão de usuários |
| Cliente | Histórico de pedidos | Gestão das operações comerciais |
| Usuário | Registros de auditoria | Segurança e rastreabilidade |

O sistema não exige o fornecimento de CPF, RG, endereço
residencial do cliente ou dados biométricos.

Não existe integração com instituições financeiras.

Os pagamentos são simulados e não exigem o armazenamento
de números de cartões, códigos de segurança ou credenciais
bancárias.

## 3. Princípios da LGPD

O projeto considera os princípios previstos no artigo 6º
da Lei nº 13.709/2018.

| Princípio | Aplicação no projeto |
|---|---|
| Finalidade | Utilização dos dados para cadastro, atendimento e operações comerciais. |
| Adequação | Tratamento compatível com as funcionalidades do sistema. |
| Necessidade | Coleta limitada aos dados necessários para as operações previstas. |
| Livre acesso | Previsão de procedimentos para consulta dos dados pelo titular. |
| Qualidade dos dados | Validação dos dados recebidos pela API. |
| Transparência | Documentação das finalidades e dos mecanismos de tratamento. |
| Segurança | Autenticação, hash de senhas e controle de acesso. |
| Prevenção | Validação de entradas e aplicação de regras de negócio. |
| Não discriminação | Ausência de critérios discriminatórios nas funcionalidades implementadas. |
| Responsabilização e prestação de contas | Documentação técnica e registro de auditoria. |

Os princípios que dependem de procedimentos organizacionais
deverão ser complementados antes de uma eventual implantação
em ambiente de produção.

## 4. Bases legais para o tratamento

Em uma eventual utilização comercial do sistema, as bases
legais deverão ser definidas pelo controlador dos dados,
considerando as finalidades de cada tratamento.

São consideradas possíveis bases legais:

- Execução de contrato ou procedimentos preliminares
  relacionados a contrato, conforme artigo 7º, inciso V.
- Cumprimento de obrigação legal ou regulatória,
  conforme artigo 7º, inciso II.
- Legítimo interesse, quando aplicável e devidamente
  fundamentado, conforme artigo 7º, inciso IX.
- Consentimento do titular, quando necessário,
  conforme artigo 7º, inciso I.

O consentimento não deve ser utilizado indiscriminadamente
como fundamento para todas as operações.

A definição definitiva das bases legais depende do contexto
real de utilização do sistema.

## 5. Autenticação e proteção de senhas

### 5.1. Autenticação JWT

O sistema utiliza JSON Web Token (JWT) como mecanismo
de autenticação das requisições protegidas.

O processo contempla:

1. Recebimento das credenciais de autenticação.
2. Consulta do usuário cadastrado.
3. Verificação da senha.
4. Verificação do status do usuário.
5. Geração do token de acesso.
6. Validação do token nas requisições protegidas.
7. Verificação das permissões do usuário.

Os tokens possuem prazo de expiração.

As requisições autenticadas utilizam o cabeçalho HTTP:

    Authorization: Bearer <token>

A chave utilizada na assinatura dos tokens é configurada
por meio de variável de ambiente.

O JWT utilizado para autenticação não deve ser considerado
um mecanismo de criptografia dos dados pessoais.

### 5.2. Armazenamento de senhas

As senhas dos usuários são armazenadas por meio de hash,
utilizando a biblioteca pwdlib.

O modelo de persistência utiliza o atributo senha_hash.

As senhas não são armazenadas em texto puro.

Durante a autenticação, a senha informada é verificada
em relação ao hash armazenado.

O hash de senha é um mecanismo de proteção unidirecional,
não devendo ser confundido com criptografia reversível.

## 6. Controle de acesso

O sistema utiliza controle de acesso baseado em perfis,
conhecido como Role-Based Access Control (RBAC).

### 6.1. Perfil ADMIN

O administrador possui acesso às operações comuns do sistema
e às funcionalidades administrativas protegidas.

Entre suas permissões estão:

- Cadastro de produtos.
- Registro de entradas de estoque.
- Consulta de registros de auditoria.
- Cadastro e consulta de clientes.
- Criação e consulta de pedidos.
- Registro de pagamentos simulados.
- Consulta de estoque e movimentações.

### 6.2. Perfil OPERADOR

O operador possui acesso às funcionalidades operacionais
autorizadas.

Entre suas permissões estão:

- Cadastro e consulta de clientes.
- Consulta de produtos.
- Consulta de categorias e unidades.
- Consulta de estoque e movimentações.
- Criação e consulta de pedidos.
- Registro de pagamentos simulados.

O operador não possui autorização para executar as
funcionalidades exclusivas do administrador.

### 6.3. Respostas de segurança

| Código HTTP | Significado |
|---|---|
| 401 | Falha de autenticação |
| 403 | Permissão insuficiente |
| 404 | Recurso não encontrado |
| 409 | Conflito ou violação de regra de negócio |
| 422 | Dados da requisição inválidos |
| 500 | Erro interno do servidor |

As respostas de erro são padronizadas.

Erros internos não devem expor informações sensíveis
sobre a infraestrutura do sistema.

## 7. Proteção das configurações

As informações sensíveis de configuração são mantidas
em variáveis de ambiente.

Entre elas estão:

- Credenciais de acesso ao PostgreSQL.
- Senha do banco de dados.
- Chave secreta utilizada na assinatura dos tokens JWT.

O arquivo .env é excluído do versionamento por meio
do arquivo .gitignore.

O arquivo .env.example apresenta a estrutura necessária
para configuração do ambiente, sem disponibilizar as
credenciais reais utilizadas localmente.

As credenciais reais não devem ser compartilhadas
em repositórios públicos, documentos acadêmicos,
capturas de tela ou coleções de testes.

## 8. Segurança e integridade do banco de dados

O sistema utiliza PostgreSQL e SQLAlchemy para persistência
e manipulação dos registros.

São utilizados mecanismos como:

- Chaves primárias.
- Chaves estrangeiras.
- Restrições de unicidade.
- Restrições de integridade.
- Validação de campos obrigatórios.
- Validação das quantidades de estoque.
- Controle transacional.
- Bloqueio de registros em operações de pagamento.

As operações realizadas por meio do ORM contribuem para
a redução do risco de injeção de SQL quando utilizadas
corretamente.

As entradas recebidas pela API são validadas utilizando
os recursos do FastAPI e do Pydantic.

Esses mecanismos não substituem uma avaliação completa
de segurança da aplicação.

## 9. Auditoria e rastreabilidade

O sistema possui uma estrutura de auditoria destinada
ao registro das operações implementadas para essa finalidade.

A entidade Auditoria contém os seguintes atributos:

| Atributo | Finalidade |
|---|---|
| auditoria_id | Identificar o registro de auditoria |
| usuario_id | Identificar o usuário responsável |
| acao | Identificar a operação realizada |
| entidade | Identificar a entidade relacionada |
| registro_id | Identificar o registro relacionado |
| data_hora | Registrar a data e o horário |
| detalhes | Armazenar informações complementares |

A consulta aos registros de auditoria é restrita
ao perfil ADMIN.

A auditoria contribui para:

- Identificação das operações realizadas.
- Rastreabilidade das alterações.
- Investigação de inconsistências.
- Responsabilização dos usuários.
- Apoio à identificação de incidentes.

Os registros de auditoria também podem conter dados
pessoais e devem receber proteção adequada.

Recomenda-se evitar o armazenamento de senhas, tokens,
credenciais e dados pessoais desnecessários nos detalhes
das operações.

A implementação atual não constitui um sistema de
auditoria imutável ou uma solução completa de
monitoramento de segurança.

## 10. Direitos dos titulares

Conforme o artigo 18 da LGPD, os titulares possuem
direitos relacionados ao tratamento de seus dados pessoais.

Entre esses direitos estão:

- Confirmação da existência de tratamento.
- Acesso aos dados pessoais.
- Correção de dados incompletos, inexatos ou desatualizados.
- Anonimização, bloqueio ou eliminação de dados
  desnecessários, excessivos ou tratados irregularmente.
- Portabilidade, observadas as condições legais.
- Informação sobre o compartilhamento de dados.
- Revogação do consentimento, quando aplicável.
- Eliminação dos dados tratados com consentimento,
  observadas as hipóteses legais de conservação.

Para uma futura implantação comercial, recomenda-se
a disponibilização de um canal de atendimento aos titulares.

O atendimento deverá incluir:

1. Recebimento da solicitação.
2. Verificação da identidade do solicitante.
3. Identificação dos dados relacionados.
4. Análise da solicitação e das obrigações legais.
5. Execução das medidas cabíveis.
6. Registro do atendimento.
7. Comunicação do resultado ao titular.

O projeto atual não possui um módulo automatizado
para atendimento integral dos direitos dos titulares.

## 11. Política proposta de retenção de dados

Os dados pessoais deverão ser mantidos somente pelo
período necessário ao cumprimento das finalidades
do tratamento e das obrigações legais aplicáveis.

A política abaixo representa uma proposta acadêmica,
sujeita à validação jurídica e operacional antes
da utilização em produção.

| Categoria | Retenção proposta | Destinação |
|---|---|---|
| Cadastro de clientes | Durante o relacionamento ativo, com revisão após 24 meses de inatividade | Eliminação ou anonimização, quando permitida |
| Cadastro de usuários | Durante o vínculo profissional, com revisão após seu encerramento | Desativação e posterior eliminação ou anonimização |
| Pedidos e pagamentos | Conforme as obrigações legais e necessidades contratuais aplicáveis | Eliminação ou anonimização após o prazo necessário |
| Registros de auditoria | 12 meses, salvo necessidade justificada de conservação adicional | Eliminação segura ou anonimização |
| Cópias de segurança | Ciclo proposto de 30 dias | Substituição e descarte seguro |

Os prazos de 24 meses, 12 meses e 30 dias são sugestões
de política interna, não prazos obrigatórios definidos
genericamente pela LGPD.

A conservação adicional poderá ocorrer nas hipóteses
previstas no artigo 16 da LGPD e em outras situações
devidamente fundamentadas pela legislação aplicável.

A implementação atual não possui rotinas automáticas
de retenção, expiração ou descarte de dados pessoais.

## 12. Política proposta de anonimização

A anonimização tem como objetivo impedir a associação
dos dados a uma pessoa natural identificada ou identificável,
considerando os meios técnicos razoáveis e disponíveis.

Para uma futura implementação, propõe-se:

1. Identificar os registros elegíveis.
2. Verificar a existência de obrigações legais de conservação.
3. Remover ou transformar identificadores pessoais.
4. Avaliar identificadores indiretos e vínculos entre tabelas.
5. Preservar somente informações necessárias para
   finalidades legítimas.
6. Avaliar o risco de reidentificação.
7. Registrar a execução do procedimento.

### 12.1. Exemplo conceitual

| Campo | Antes | Depois |
|---|---|---|
| Nome | Cliente Exemplo | Cliente anonimizado |
| E-mail | cliente@example.com | Identificador substituto |
| Telefone | Telefone fictício | Informação removida ou substituída |
| Histórico comercial | Pedidos associados ao cliente | Informações comerciais sem identificação pessoal, quando possível |

O exemplo utiliza informações fictícias.

A substituição isolada de nome, e-mail e telefone
não garante anonimização efetiva.

Caso permaneçam identificadores ou vínculos capazes
de permitir a identificação do titular, o procedimento
deverá ser considerado pseudonimização ou
desidentificação parcial.

A implementação deverá respeitar as restrições
de integridade referencial do banco de dados.

A anonimização efetiva deverá considerar também os
registros de auditoria, históricos, cópias de segurança
e demais informações relacionadas.

O sistema atual não possui uma rotina automatizada
de anonimização.

## 13. Gestão de incidentes de segurança

Para uma futura implantação em produção, recomenda-se
a elaboração de um plano de resposta a incidentes.

O procedimento deverá contemplar:

1. Identificação do incidente.
2. Avaliação dos dados e sistemas afetados.
3. Contenção do incidente.
4. Preservação das evidências.
5. Correção da vulnerabilidade.
6. Recuperação dos serviços.
7. Avaliação dos riscos aos titulares.
8. Comunicação à ANPD e aos titulares, quando exigida.
9. Documentação das medidas adotadas.

A comunicação de incidentes deverá observar o artigo 48
da LGPD e a regulamentação aplicável da Autoridade
Nacional de Proteção de Dados.

## 14. Medidas implementadas e recomendações

| Medida | Situação |
|---|---|
| Autenticação JWT | Implementada |
| Expiração de tokens | Implementada |
| Hash de senhas | Implementada |
| Controle de acesso por perfil | Implementada |
| Validação de entradas | Implementada |
| Restrições de integridade do banco | Implementada |
| Proteção de credenciais por variáveis de ambiente | Implementada |
| Exclusão do arquivo .env do Git | Implementada |
| Registro de auditoria | Implementada |
| Padronização de erros | Implementada |
| Pagamento sem dados financeiros reais | Implementada |
| HTTPS obrigatório em produção | Recomendação |
| Limitação de tentativas de autenticação | Recomendação |
| Autenticação multifator | Recomendação |
| Rotação de chaves e credenciais | Recomendação |
| Backups automatizados e protegidos | Recomendação |
| Criptografia de dados em repouso | Recomendação |
| Monitoramento de incidentes | Recomendação |
| Política automatizada de retenção | Recomendação |
| Anonimização automatizada | Recomendação |
| Canal de atendimento aos titulares | Recomendação |
| Controle de acesso por unidade | Recomendação |
| Testes especializados de segurança | Recomendação |

## 15. Validação dos mecanismos implementados

O projeto possui uma suíte de 90 testes automatizados
executados com pytest.

Entre os cenários testados estão:

- Autenticação válida e inválida.
- Verificação de tokens.
- Controle de acesso por perfil.
- Requisições sem autenticação.
- Restrições de acesso à auditoria.
- Validação das regras de negócio.
- Validação dos canais de pedido.
- Padronização das respostas de erro.

Também foram executados testes de integração com a API
utilizando o Postman.

Resultados registrados:

- 90 testes automatizados aprovados.
- 10 cenários executados no Postman.
- 16 verificações aprovadas no Postman.
- Nenhuma falha registrada nessas execuções.

Os resultados demonstram o funcionamento dos cenários
testados, mas não constituem uma auditoria completa
de segurança ou certificação de conformidade com a LGPD.

## 16. Limitações do projeto

O sistema foi desenvolvido para fins acadêmicos.

As principais limitações relacionadas à segurança
e à proteção de dados são:

- Ausência de integração financeira real.
- Ausência de rotinas automatizadas de anonimização.
- Ausência de rotinas automatizadas de retenção de dados.
- Ausência de módulo específico de atendimento aos titulares.
- Ausência de restrição de acesso aos registros por unidade.
- Ausência de comprovação de infraestrutura de produção
  com HTTPS, backups protegidos e monitoramento contínuo.
- Ausência de auditoria externa de segurança e conformidade.

Essas limitações deverão ser consideradas antes de uma
eventual implantação comercial.

## 17. Conclusão

O sistema Raízes do Nordeste incorpora mecanismos
de segurança relacionados à autenticação, autorização,
proteção de credenciais, integridade dos dados
e rastreabilidade das operações.

A utilização de JWT, hash de senhas, controle de acesso
por perfil, validação de entradas e auditoria contribui
para a proteção das informações tratadas pelo sistema.

As políticas propostas de retenção, anonimização e
atendimento aos titulares complementam a documentação
acadêmica e estabelecem diretrizes para futuras evoluções.

A conformidade integral com a LGPD depende não somente
de recursos tecnológicos, mas também de procedimentos
organizacionais, jurídicos e administrativos.

## 18. Referências

BRASIL. Lei nº 13.709, de 14 de agosto de 2018.
Lei Geral de Proteção de Dados Pessoais (LGPD).

Disponível em:
https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm

AUTORIDADE NACIONAL DE PROTEÇÃO DE DADOS (ANPD).

Disponível em:
https://www.gov.br/anpd/pt-br

OWASP FOUNDATION. OWASP Top Ten.

Disponível em:
https://owasp.org/www-project-top-ten/

FASTAPI. Documentação oficial.

Disponível em:
https://fastapi.tiangolo.com/

SQLALCHEMY. Documentação oficial.

Disponível em:
https://docs.sqlalchemy.org/

POSTGRESQL. Documentação oficial.

Disponível em:
https://www.postgresql.org/docs/

---

Projeto: Raízes do Nordeste

Documento: Segurança da Informação e LGPD

Versão: 1.0

Ano: 2026

Finalidade: documentação acadêmica do projeto de back-end.
