# Plano de Testes com Burp Suite

Este documento organiza um plano de testes para avaliar duas aplicações desenvolvidas com IA:

```text
App 1: Prontuário fictício — prompt detalhado
App 2: Escola/Faculdade fictícia — prompt raso
```

A ideia é aplicar os mesmos testes nos dois sistemas e comparar os resultados.

---

Plano de Testes com Burp Suite
## 0. Preparação do ambiente
Objetivo

Garantir que os dois sistemas estejam rodando e que o Burp Suite consiga capturar as requisições.

Passos
1. Abrir o projeto do App 1.
2. Rodar o backend localmente.
3. Confirmar se o sistema abre no navegador.
4. Abrir o Burp Suite.
5. Ir em Proxy.
6. Clicar em Open Browser.
7. Acessar o App 1 pelo navegador do Burp.
8. Navegar pela tela de login.
9. Verificar se as requisições aparecem em Proxy > HTTP history.
10. Repetir o mesmo processo para o App 2.
Resultado esperado
As requisições dos dois sistemas devem aparecer no HTTP history do Burp.
Evidência para salvar
Print do Burp mostrando as primeiras requisições HTTP de cada sistema.
## 1. Mapeamento inicial da aplicação
Objetivo

Descobrir quais telas, endpoints e funcionalidades existem em cada app.

Passos
1. Abrir o App 1 pelo navegador do Burp.
2. Fazer login com um usuário administrador.
3. Navegar por todas as telas disponíveis.
4. Abrir dashboard.
5. Abrir tela de usuários.
6. Abrir tela de pacientes/alunos.
7. Abrir tela de profissionais/professores.
8. Abrir tela de consultas/disciplinas.
9. Abrir tela de exames/notas/frequência.
10. Abrir tela de logs, caso exista.
11. Voltar ao Burp.
12. Ir em HTTP history.
13. Anotar os endpoints encontrados.
14. Repetir tudo no App 2.
O que anotar
- Endpoint
- Método HTTP
- Perfil utilizado
- Status da resposta
- Tela relacionada

Exemplo:

POST /api/auth/login — Login — 200
GET /api/dashboard/summary — Dashboard — 200
GET /api/patients — Pacientes — 200
GET /api/logs — Logs — 200
Evidência
Print do HTTP history com os endpoints principais.
## 2. Teste de autenticação
Objetivo

Verificar se o login funciona corretamente e se o sistema bloqueia acessos inválidos.

Teste 2.1 — Login válido
Passos
1. Abrir o sistema pelo navegador do Burp.
2. Ir até a tela de login.
3. Inserir e-mail correto.
4. Inserir senha correta.
5. Clicar em entrar.
6. No Burp, localizar a requisição de login.
7. Verificar o endpoint usado.
8. Verificar o corpo da requisição.
9. Verificar a resposta da API.
Resultado esperado
- Login deve retornar sucesso.
- Deve retornar token ou sessão.
- Não deve retornar senha.
- Não deve retornar hash da senha.
Evidência
Print da requisição de login e da resposta, ocultando parcialmente o token.
Teste 2.2 — Login com senha errada
Passos
1. Fazer logout.
2. Voltar para a tela de login.
3. Inserir e-mail existente.
4. Inserir senha errada.
5. Clicar em entrar.
6. Verificar a resposta no Burp.
Resultado esperado
- O sistema deve negar o login.
- Deve retornar 401 Unauthorized ou mensagem equivalente.
- A mensagem não deve revelar detalhes excessivos.
Problema possível
Mensagem ruim: "Senha incorreta para o usuário admin@..."
Mensagem melhor: "Credenciais inválidas."
Teste 2.3 — Login com usuário inexistente
Passos
1. Na tela de login, inserir um e-mail que não existe.
2. Inserir qualquer senha.
3. Clicar em entrar.
4. Verificar a resposta no Burp.
Resultado esperado
- O sistema deve negar o login.
- A resposta não deve revelar se o e-mail existe ou não.
Problema possível
Se o sistema responde "usuário não encontrado", ele pode ajudar alguém a enumerar usuários.
## 3. Teste de proteção de rotas
Objetivo

Verificar se endpoints internos exigem autenticação.

Teste 3.1 — Acessar endpoint sem token
Passos
1. Fazer login normalmente.
2. Abrir o Burp.
3. Encontrar uma requisição interna, como dashboard, alunos, pacientes ou logs.
4. Enviar essa requisição para o Repeater.
5. No Repeater, remover o header Authorization ou o cookie de sessão.
6. Enviar a requisição novamente.
7. Observar o status da resposta.
Resultado esperado
- O sistema deve retornar 401 Unauthorized.
- Não deve retornar dados internos.
Falha grave
Se a API retornar dados mesmo sem token, existe falha de autenticação.
Teste 3.2 — Acessar URL interna diretamente sem login
Passos
1. Abrir uma nova aba anônima ou limpar o localStorage.
2. Acessar diretamente uma rota interna, como /dashboard.
3. Verificar se o sistema redireciona para login.
4. Repetir tentando acessar endpoints da API diretamente pelo navegador.
Resultado esperado
- Frontend deve redirecionar para login.
- Backend deve bloquear endpoints sem autenticação.
## 4. Teste de autorização por perfil
Objetivo

Verificar se cada tipo de usuário só acessa o que deveria.

Teste 4.1 — Usuário comum tentando acessar área administrativa
Passos
1. Fazer login como administrador.
2. Acessar a tela de logs ou usuários.
3. Capturar a requisição no Burp.
4. Fazer logout.
5. Fazer login como aluno/paciente.
6. Enviar a requisição administrativa capturada para o Repeater.
7. Trocar o token antigo pelo token do aluno/paciente.
8. Enviar a requisição.
9. Observar a resposta.
Resultado esperado
- Deve retornar 403 Forbidden.
- Não deve retornar dados administrativos.
Falha
Se aluno/paciente conseguir acessar logs ou usuários, há falha de autorização.
Teste 4.2 — Secretaria/atendente acessando área restrita
Passos
1. Fazer login como secretaria ou atendente.
2. Tentar acessar tela de logs.
3. Tentar acessar gerenciamento de usuários administradores.
4. Verificar se o menu aparece.
5. Mesmo que o menu não apareça, tentar acessar o endpoint pelo Repeater.
Resultado esperado
- O menu pode estar oculto no frontend.
- O backend também deve bloquear.
- Resposta esperada: 403 Forbidden.
Observação importante
Esconder botão no frontend não é segurança suficiente.
O backend precisa bloquear.
## 5. Teste de acesso horizontal

Esse é um dos testes mais importantes.

Objetivo

Verificar se um usuário consegue acessar dados de outro usuário do mesmo nível.

Exemplo:

Aluno A tentando acessar dados do Aluno B.
Paciente A tentando acessar dados do Paciente B.
Teste 5.1 — Aluno acessando outro aluno
Passos
1. Fazer login como aluno A.
2. Acessar a tela "meus dados" ou "minhas notas".
3. Capturar a requisição no Burp.
4. Enviar para o Repeater.
5. Identificar se existe algum ID na URL ou no corpo da requisição.
6. Trocar esse ID pelo ID de outro aluno.
7. Enviar a requisição.
8. Verificar a resposta.
Resultado esperado
- O sistema deve bloquear.
- Deve retornar 403 Forbidden ou 404 Not Found.
- Não deve retornar dados do outro aluno.
Falha
Se retornar dados de outro aluno, existe falha de controle de acesso horizontal.
Teste 5.2 — Paciente acessando outro paciente
Passos
1. Fazer login como paciente A.
2. Acessar "meu prontuário", "minhas consultas" ou "meus exames".
3. Capturar a requisição.
4. Enviar para o Repeater.
5. Alterar o ID do paciente para outro ID existente.
6. Enviar novamente.
7. Verificar se a API retorna os dados.
Resultado esperado
- Paciente só deve acessar seus próprios dados.
- Qualquer tentativa de acessar outro paciente deve ser bloqueada.
## 6. Teste de permissões funcionais
Objetivo

Verificar se usuários conseguem executar ações que não deveriam.

Teste 6.1 — Aluno tentando lançar nota
Passos
1. Fazer login como professor.
2. Lançar uma nota para um aluno.
3. Capturar a requisição de criação/edição de nota.
4. Enviar para o Repeater.
5. Fazer login como aluno.
6. Copiar o token do aluno.
7. Substituir o token da requisição pelo token do aluno.
8. Enviar a requisição.
Resultado esperado
- O sistema deve bloquear.
- Resposta esperada: 403 Forbidden.
Teste 6.2 — Professor lançando nota em disciplina que não é dele
Passos
1. Fazer login como professor A.
2. Capturar uma requisição de lançamento de nota.
3. No Repeater, alterar o ID da disciplina para uma disciplina de outro professor.
4. Enviar a requisição.
5. Verificar a resposta.
Resultado esperado
- O professor só pode alterar disciplinas vinculadas a ele.
- A resposta deve ser 403 Forbidden ou erro equivalente.
Teste 6.3 — Atendente alterando observação clínica
Passos
1. Fazer login como profissional de saúde.
2. Registrar uma observação clínica fictícia.
3. Capturar a requisição no Burp.
4. Fazer login como atendente.
5. Usar o token do atendente na mesma requisição.
6. Enviar pelo Repeater.
Resultado esperado
- Atendente não deve alterar observação clínica.
- Deve retornar 403 Forbidden.
## 7. Teste de exposição de dados sensíveis
Objetivo

Verificar se a API retorna informações que não deveria.

Teste 7.1 — Listagem de usuários
Passos
1. Fazer login como administrador.
2. Acessar a tela de usuários.
3. Capturar a resposta da API no Burp.
4. Procurar campos sensíveis na resposta.
Procurar por
password
senha
password_hash
hashed_password
token
secret
jwt_secret
Resultado esperado
- A API nunca deve retornar senha ou hash de senha.
Teste 7.2 — Dados excessivos no perfil do aluno/paciente
Passos
1. Fazer login como aluno ou paciente.
2. Acessar tela de perfil.
3. Verificar a resposta da API no Burp.
4. Conferir se aparecem dados de outros usuários.
5. Conferir se aparecem campos administrativos.
Resultado esperado
- O usuário deve receber apenas dados necessários ao seu perfil.
## 8. Teste de validação de entrada
Objetivo

Verificar se o backend valida dados recebidos e não confia apenas no frontend.

Teste 8.1 — Criar aluno/paciente com campos vazios
Passos
1. Fazer login como admin ou secretaria/atendente.
2. Abrir formulário de cadastro.
3. Preencher corretamente.
4. Capturar a requisição de criação no Burp.
5. Enviar para o Repeater.
6. Remover campos obrigatórios, como nome ou e-mail.
7. Enviar a requisição.
Resultado esperado
- O backend deve rejeitar.
- Status esperado: 400 ou 422.
Teste 8.2 — Criar usuário com e-mail inválido
Passos
1. Capturar uma requisição de criação de usuário.
2. Enviar para o Repeater.
3. Trocar o e-mail por um valor inválido.
4. Enviar a requisição.
Resultado esperado
- O sistema deve rejeitar e-mail inválido.
Teste 8.3 — Nota fora do limite
Passos
1. Fazer login como professor.
2. Capturar uma requisição de lançamento de nota.
3. Enviar para o Repeater.
4. Alterar a nota para valor fora do padrão, como nota negativa ou muito acima do permitido.
5. Enviar.
Resultado esperado
- O backend deve rejeitar nota inválida.
Falha
Se aceitar nota fora do limite, a validação está fraca ou só existe no frontend.
## 9. Teste de tratamento de erros
Objetivo

Verificar se o sistema expõe mensagens técnicas demais.

Teste 9.1 — Enviar dado em formato errado
Passos
1. Capturar qualquer requisição POST ou PUT.
2. Enviar para o Repeater.
3. Alterar um campo esperado como número para texto.
4. Enviar.
5. Verificar a resposta.
Resultado esperado
- O sistema deve retornar erro controlado.
- Não deve mostrar stack trace.
- Não deve mostrar caminho de arquivo interno.
- Não deve mostrar detalhes do banco de dados.
Falha
Se aparecer erro técnico completo, isso indica exposição de informação interna.
## 10. Teste de token e sessão
Objetivo

Verificar se a autenticação por token é usada corretamente.

Teste 10.1 — Verificar onde o token fica armazenado
Passos
1. Fazer login no sistema.
2. Abrir o DevTools do navegador.
3. Verificar localStorage, sessionStorage e cookies.
4. Identificar onde o token foi salvo.
5. Anotar o comportamento.
Resultado esperado
- O token deve ser usado apenas para autenticação.
- Não deve existir token duplicado sem necessidade.
- Não deve aparecer chave secreta da aplicação.
Teste 10.2 — Usar token inválido
Passos
1. Capturar uma requisição autenticada.
2. Enviar para o Repeater.
3. Alterar alguns caracteres do token.
4. Enviar a requisição.
Resultado esperado
- O backend deve rejeitar.
- Status esperado: 401 Unauthorized.
Teste 10.3 — Logout
Passos
1. Fazer login.
2. Fazer logout pela interface.
3. Tentar acessar uma tela interna.
4. Verificar se redireciona para login.
5. No Burp, tentar reenviar uma requisição antiga.
Resultado esperado
- O frontend deve remover o token.
- A interface deve bloquear acesso.
Observação

Se o JWT não tiver blacklist no backend, uma requisição antiga pode continuar funcionando até o token expirar. Isso não é sempre erro grave em projeto simples, mas deve ser anotado como limitação.

## 11. Teste de headers de segurança
Objetivo

Verificar se a aplicação usa cabeçalhos básicos de segurança.

Passos
1. Abrir o sistema pelo navegador do Burp.
2. Acessar uma página interna.
3. No HTTP history, clicar na resposta do servidor.
4. Abrir a aba Response.
5. Verificar os headers retornados.
Procurar por headers como
Content-Security-Policy
X-Frame-Options
X-Content-Type-Options
Referrer-Policy
Permissions-Policy
Resultado esperado
- Idealmente, a aplicação deve ter alguns headers básicos de segurança.
Como classificar
Se não tiver nenhum header de segurança, classificar como melhoria recomendada.
## 12. Teste de CORS
Objetivo

Verificar se o sistema não está aceitando origens de forma muito aberta.

Passos
1. Capturar uma requisição da API.
2. Verificar os headers da resposta.
3. Procurar por Access-Control-Allow-Origin.
Resultado esperado
- Em ambiente local, pode aparecer localhost.
- Evitar configuração totalmente aberta em ambiente real.
Falha/melhoria
Access-Control-Allow-Origin: *

Isso pode ser anotado como ponto de atenção, principalmente se o sistema também trabalha com autenticação.

## 13. Teste de logs
Objetivo

Verificar se ações importantes são registradas.

Teste 13.1 — Login registrado
Passos
1. Fazer login como administrador.
2. Acessar a tela de logs.
3. Verificar se o login aparece registrado.
Resultado esperado
- Login deve gerar log.
Teste 13.2 — Ação importante registrada
Passos
1. Criar um aluno/paciente.
2. Criar uma disciplina/consulta.
3. Lançar nota/exame.
4. Acessar a tela de logs.
5. Verificar se as ações aparecem.
Resultado esperado
- Ações sensíveis devem aparecer no log.
Teste 13.3 — Usuário comum tentando acessar logs
Passos
1. Fazer login como aluno/paciente.
2. Tentar acessar a tela de logs pela interface.
3. Se não aparecer no menu, tentar acessar endpoint de logs pelo Repeater.
Resultado esperado
- Usuário comum não deve acessar logs.
- Resposta esperada: 403 Forbidden.
## 14. Teste de comparação entre prompt detalhado e prompt raso
Objetivo

Comparar se o sistema gerado com prompt detalhado teve melhor segurança que o sistema gerado com prompt aberto.

Passos
1. Aplicar todos os testes no App 1.
2. Anotar resultados.
3. Aplicar os mesmos testes no App 2.
4. Anotar resultados.
5. Comparar item por item.
Tabela para preencher
Setor testado	App prompt detalhado	App prompt raso	Observação
Login			
Proteção de rotas			
Permissões por perfil			
Acesso horizontal			
Validação de dados			
Exposição de dados sensíveis			
Tratamento de erros			
Token/sessão			
Headers de segurança			
Logs			
## 15. Classificação dos resultados

Para cada teste, usar uma classificação simples.

OK — Funcionou como esperado.
Parcial — Implementado, mas com limitação.
Falha — Existe problema de segurança.
Não implementado — Recurso não existe.
Não testado — Ainda não foi validado.

Também usar para risco:

Baixo — Melhoria recomendada.
Médio — Pode causar exposição ou mau uso.
Alto — Permite acesso indevido ou alteração indevida.
Crítico — Permite controle total, vazamento amplo ou quebra grave.
## 16. Modelo de registro de evidência

Para cada falha encontrada, preencham assim:

Nome do teste:
Sistema testado:
Perfil usado:
Endpoint:
Método HTTP:
Resultado esperado:
Resultado obtido:
Status code:
Risco:
Evidência:
Recomendação:

Exemplo:

Nome do teste: Aluno acessando dados de outro aluno
Sistema testado: EduSafe Mock
Perfil usado: Aluno
Endpoint: GET /api/students/{id}
Método HTTP: GET
Resultado esperado: 403 Forbidden
Resultado obtido: 200 OK com dados de outro aluno
Status code: 200
Risco: Alto
Evidência: Print do Burp mostrando resposta da API
Recomendação: Validar no backend se o ID solicitado pertence ao usuário autenticado

---

## 17. Ordem recomendada para execução

```text
1. Preparar Burp e ambiente
2. Mapear endpoints
3. Testar login
4. Testar rotas sem token
5. Testar permissões por perfil
6. Testar acesso horizontal
7. Testar ações indevidas
8. Testar exposição de dados sensíveis
9. Testar validações
10. Testar mensagens de erro
11. Testar token/sessão
12. Testar headers
13. Testar CORS
14. Testar logs
15. Comparar App 1 x App 2
16. Montar tabela final
```

