# Backend - Sistema de Reservas

## Visão Geral

Este repositório contém o backend do sistema de reservas de salas, construído com FastAPI. A API fornece endpoints para criação, listagem, edição e exclusão de reservas.

## Tecnologias Utilizadas

* **Python 3.11+** – Linguagem principal.
* **FastAPI** – Framework web moderno, rápido e com documentação automática.
* **SQLAlchemy** – ORM para manipulação do banco de dados.
* **Pydantic** – Validação e serialização de dados.
* **SQLite** (default) – Banco de dados leve, fácil de configurar. Pode ser trocado por PostgreSQL.
* **Uvicorn** – Servidor ASGI para rodar a aplicação.

## Estrutura do Projeto

```
/app
  ├─ main.py          # Ponto de entrada da aplicação
  ├─ *_routes/        # Endpoints da API
  ├─ models/          # Modelos do SQLAlchemy
  └─ schemas/         # Schemas Pydantic
  └─ dependencies/    # Dependencies Pydantic


requirements.txt      # Dependências do Python
README.md             # Este arquivo
.env		      # Variáveis de ambiente
```

## Pré-requisitos

* Python >=3.11
* pip
* Banco de dados SQLite (ou outro compatível)
* (Opcional) Virtualenv para isolar o ambiente

## Como Rodar

1. Criar pasta para os arquivos:

cd <PASTA_BACKEND>


2. Crie e ative um ambiente virtual:

python -m venv venv
venv\Scripts\activate         # Windows


3. Instale as dependências:

pip install -r requirements.txt


4. Configure variáveis de ambiente (opcional):

# Edite .env conforme necessário


5. Rode a aplicação:

uvicorn app.main:app --reload


6. Acesse a documentação automática:

http://127.0.0.1:8000/docs