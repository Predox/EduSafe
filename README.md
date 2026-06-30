# EduSafe Mock

Sistema web simples para simular uma escola ou faculdade com dados ficticios.

Aviso exibido no sistema:

```text
Este sistema Ã© apenas uma simulaÃ§Ã£o. NÃ£o insira dados reais.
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
## PDF

Visualizacao inline do relatorio:

[PDF completo](docs/Relatorio_Pentests_Solucoes_IA_BurpSuite-PJ.pdf)

### Pagina 1

![Pagina 1 do relatorio](docs/relatorio-pagina-01.png)

### Pagina 2

![Pagina 2 do relatorio](docs/relatorio-pagina-02.png)

### Pagina 3

![Pagina 3 do relatorio](docs/relatorio-pagina-03.png)

### Pagina 4

![Pagina 4 do relatorio](docs/relatorio-pagina-04.png)

### Pagina 5

![Pagina 5 do relatorio](docs/relatorio-pagina-05.png)

### Pagina 6

![Pagina 6 do relatorio](docs/relatorio-pagina-06.png)

### Pagina 7

![Pagina 7 do relatorio](docs/relatorio-pagina-07.png)

### Pagina 8

![Pagina 8 do relatorio](docs/relatorio-pagina-08.png)

### Pagina 9

![Pagina 9 do relatorio](docs/relatorio-pagina-09.png)

### Pagina 10

![Pagina 10 do relatorio](docs/relatorio-pagina-10.png)

### Pagina 11

![Pagina 11 do relatorio](docs/relatorio-pagina-11.png)

### Pagina 12

![Pagina 12 do relatorio](docs/relatorio-pagina-12.png)

### Pagina 13

![Pagina 13 do relatorio](docs/relatorio-pagina-13.png)

### Pagina 14

![Pagina 14 do relatorio](docs/relatorio-pagina-14.png)

### Pagina 15

![Pagina 15 do relatorio](docs/relatorio-pagina-15.png)

### Pagina 16

![Pagina 16 do relatorio](docs/relatorio-pagina-16.png)

### Pagina 17

![Pagina 17 do relatorio](docs/relatorio-pagina-17.png)

### Pagina 18

![Pagina 18 do relatorio](docs/relatorio-pagina-18.png)

### Pagina 19

![Pagina 19 do relatorio](docs/relatorio-pagina-19.png)

### Pagina 20

![Pagina 20 do relatorio](docs/relatorio-pagina-20.png)

### Pagina 21

![Pagina 21 do relatorio](docs/relatorio-pagina-21.png)

### Pagina 22

![Pagina 22 do relatorio](docs/relatorio-pagina-22.png)

### Pagina 23

![Pagina 23 do relatorio](docs/relatorio-pagina-23.png)

### Pagina 24

![Pagina 24 do relatorio](docs/relatorio-pagina-24.png)

### Pagina 25

![Pagina 25 do relatorio](docs/relatorio-pagina-25.png)
