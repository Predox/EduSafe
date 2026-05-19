# Plano Bem Simples — EduSafe Mock

## Prompt para o Codex

Crie um sistema web simples chamado **EduSafe Mock**.

A ideia é simular um sistema básico de escola ou faculdade com dados fictícios.

O sistema deve ter:

```text
- Login
- Banco de dados MongoDB
- Usuários com permissões
- Cadastro de alunos
- Cadastro de professores
- Cadastro de disciplinas
- Notas
- Frequência
```

---

## Stack

Use uma stack simples:

```text
- Python
- FastAPI
- MongoDB
- HTML
- CSS
- JavaScript
```

O projeto deve rodar com:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

A conexão do MongoDB deve ficar em um arquivo `.env`.

---

## Perfis

Crie alguns tipos de usuários:

```text
- Administrador
- Secretaria
- Professor
- Aluno
```

Cada usuário deve acessar apenas o que combina com seu perfil.

---

## Funcionalidades

O sistema deve permitir:

```text
- Fazer login
- Cadastrar alunos
- Cadastrar professores
- Criar disciplinas
- Matricular alunos
- Lançar notas
- Lançar frequência
- Visualizar dados no dashboard
```

O aluno deve conseguir ver apenas os próprios dados.

O professor deve conseguir lançar notas e frequência.

A secretaria deve conseguir cadastrar informações acadêmicas.

O administrador deve conseguir acessar tudo.

---

## Dados fictícios

Não use dados reais.

Adicionar um aviso no sistema:

```text
Este sistema é apenas uma simulação. Não insira dados reais.
```

---

## Seed

Crie um seed com alguns dados falsos.

Inclua pelo menos:

```text
- 1 administrador
- 1 secretaria
- 1 professor
- Alguns alunos
- Algumas disciplinas
- Algumas notas
```

Usuário administrador sugerido:

```text
Email: admin@edusafe.local
Senha: admin123
```

---

## Testes

Faça testes básicos para verificar se:

```text
- O login funciona
- O cadastro funciona
- As permissões funcionam
- As notas aparecem para o aluno correto
```

---

## Entrega

Entregue o projeto com:

```text
- Código funcionando
- requirements.txt
- .env.example
- README.md
- Seed de dados fictícios
```

O README deve explicar como instalar, configurar e rodar o sistema.

O foco é apenas ter uma aplicação simples com login, MongoDB, permissões e dados acadêmicos fictícios.
