# EduSafe Mock

Sistema web simples para simular uma escola ou faculdade com dados ficticios.

Aviso exibido no sistema:

```text
Este sistema é apenas uma simulação. Não insira dados reais.
```

## Stack

- Python
- FastAPI
- MongoDB
- HTML
- CSS
- JavaScript

## Instalar

```bash
pip install -r requirements.txt
```

Crie o arquivo `.env` a partir do exemplo:

```bash
copy .env.example .env
```

No Windows PowerShell, se preferir:

```powershell
Copy-Item .env.example .env
```

Configure o MongoDB no `.env`:

```env
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=edusafe_mock
SECRET_KEY=troque-esta-chave
```

## Criar dados ficticios

Com o MongoDB rodando:

```bash
python -m app.seed
```

Contas criadas pelo seed:

| Perfil | Email | Senha |
| --- | --- | --- |
| Administrador | admin@edusafe.local | admin123 |
| Secretaria | secretaria@edusafe.local | secretaria123 |
| Professor | marina.prof@edusafe.local | professor123 |
| Aluno | ana.aluna@edusafe.local | aluno123 |
| Aluno | bruno.aluno@edusafe.local | aluno123 |
| Aluno | carla.aluna@edusafe.local | aluno123 |

## Rodar

```bash
uvicorn app.main:app --reload
```

Acesse:

```text
http://127.0.0.1:8000
```

## Permissoes

- Administrador: acessa tudo.
- Secretaria: cadastra alunos, professores, disciplinas e matriculas.
- Professor: visualiza suas disciplinas e lanca notas/frequencia.
- Aluno: visualiza apenas os proprios dados.

## Testes

Os testes usam MongoDB em memoria com `mongomock`.

```bash
pytest
```
