# API Direcional — Gestão de Vendas

Bem-vindo! Este projeto é uma API simples feita com FastAPI para gerenciar clientes, apartamentos, reservas e vendas. Abaixo está um guia enxuto e direto para você rodar, testar e entender as decisões principais do projeto.

## Rodando localmente (via Docker)

Se você só quer subir a API rápido, o jeito mais fácil é usar Docker Compose — já tem tudo pronto no `docker-compose.yml`.

1. (Opcional) crie um arquivo `.env` na raiz para sobrescrever variáveis. Exemplo mínimo:

```
POSTGRES_DB=direcional
POSTGRES_USER=admin
POSTGRES_PASSWORD=admin123
DB_HOST=db
DB_PORT=5432
SECRET_KEY=sua_chave_secreta_aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DATABASE_URL=postgresql://admin:admin123@db:5432/direcional
```

2. Suba os serviços (PowerShell):

```powershell
docker-compose up --build
```

A API vai ficar em http://localhost:8000. A documentação interativa (Swagger) está em `/docs`.

## Fluxo rápido — autenticação e uso

1. Registrar um usuário

POST /auth/register

Payload JSON:

```
{
  "username": "admin",
  "email": "admin@example.com",
  "password": "senha123"
}
```

2. Fazer login e receber o token

POST /auth/login (form data: `username`, `password`)

Resposta:

```
{"access_token": "<JWT>", "token_type": "bearer"}
```

3. Usar o token nas rotas protegidas

Header:

```
Authorization: Bearer <JWT>
```

Rotas protegidas: `/clientes`, `/apartamentos`, `/reservas`, `/vendas`.

## Exemplos úteis (curl)

- Registrar usuário

```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","email":"admin@example.com","password":"senha123"}'
```

- Login (obter token)

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=senha123"
```

- Criar cliente (usar token)

```bash
curl -X POST "http://localhost:8000/clientes/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <JWT>" \
  -d '{"nome":"João Silva","cpf":"12345678901","email":"joao@example.com"}'
```

- Criar apartamento

```bash
curl -X POST "http://localhost:8000/apartamentos/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <JWT>" \
  -d '{"numero":"101","andar":1,"quartos":2,"metragem":56.5,"preco":350000.0}'
```

## Estrutura do banco (resumo)

Definida em `app/models.py`. Principais tabelas e campos:

- usuarios: id, username, email, password_hash, data_criacao
- clientes: id, nome, cpf, email, telefone, data_cadastro
- apartamentos: id, numero, andar, quartos, metragem, preco, status (disponivel/reservado/vendido), data_cadastro
- reservas: id, cliente_id, apartamento_id, data_reserva, status (ativa/cancelada/confirmada)
- vendas: id, cliente_id, apartamento_id, data_venda, valor_venda, forma_pagamento

Observação: não há migrations configuradas (Alembic) — a aplicação cria tabelas automaticamente com `Base.metadata.create_all` em `app/main.py`.

## Autenticação (breve)

- Tokens JWT são gerados em `app/auth.py` usando `python-jose`.
- Variáveis relevantes: `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`.
- O token guarda o claim `sub` com o `username`. A validação decodifica o token e busca o usuário no banco.

Importante: troque o `SECRET_KEY` para algo seguro em produção.

## Decisões técnicas e notas rápidas

- FastAPI: documentação automática e velocidade de desenvolvimento.
- SQLAlchemy: ORM usado com `SessionLocal` padrão. Para produção, sugiro adicionar Alembic para migrations.
- Segurança: senha é armazenada como hash (bcrypt). Ainda assim, guarde o `SECRET_KEY` em um cofre/variável de ambiente segura.
- Consistência: ações como reservar/vender atualizam o status do apartamento; cuidado com concorrência em ambientes com múltiplas instâncias (implementar locks/transações se necessário).

## Quer que eu melhore algo mais?

Posso:

- Adicionar um `example.env`.
- Criar um `Makefile` ou script PowerShell com comandos comuns.
- Integrar Alembic para migrations.
- Escrever testes básicos com pytest e TestClient.

Diga qual desses você prefere e eu implemento. <!-- tarefa concluída -->
# API Direcional — Gestão de Vendas

Este repositório contém uma API construída com FastAPI para gerenciamento de clientes, apartamentos, reservas e vendas. O README abaixo explica como rodar o projeto localmente usando Docker, exemplos de requisições, estrutura das tabelas do banco de dados, como gerar/usar tokens JWT e decisões técnicas tomadas durante o desenvolvimento.

## Requisitos

- Docker & Docker Compose
- (Opcional) Python 3.11 para rodar localmente sem Docker

## Como rodar o projeto localmente usando Docker

1. Na raiz do projeto existe um `docker-compose.yml` que monta dois containers: `db` (Postgres) e `api` (FastAPI).
2. Crie um arquivo `.env` na raiz (ou use as variáveis default no `docker-compose.yml`) com, no mínimo, as variáveis abaixo se quiser sobrescrever:

```
POSTGRES_DB=direcional
POSTGRES_USER=admin
POSTGRES_PASSWORD=admin123
DB_HOST=db
DB_PORT=5432
POSTGRES_PORT=5432
SECRET_KEY=uma_chave_secreta_super_segura
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DATABASE_URL=postgresql://admin:admin123@db:5432/direcional
```

3. Subir os serviços (PowerShell):

```powershell
docker-compose up --build
```

4. A API ficará disponível em: http://localhost:8000

- Documentação interativa (Swagger): http://localhost:8000/docs
- Redoc: http://localhost:8000/redoc

Observação: o `docker-compose.yml` já monta um volume para persistência do Postgres e expõe as portas 5432 (db) e 8000 (api).

## Endpoints principais

Rotas estão agrupadas com os seguintes prefixes (todos requerem autenticação via Bearer token, exceto `/auth/*`):

- `/auth/register` — POST: cria usuário (recebe username, email, password)
- `/auth/login` — POST: realiza login via `OAuth2PasswordRequestForm` (form fields: `username`, `password`) e retorna `access_token`
- `/auth/me` — GET: retorna dados do usuário autenticado

- `/clientes` — CRUD de clientes
- `/apartamentos` — CRUD de apartamentos
- `/reservas` — Cria/consulta/cancela reservas
- `/vendas` — Cria/consulta/exclui vendas

Obs.: As rotas (`/clientes`, `/apartamentos`, `/reservas`, `/vendas`) usam dependência `get_current_user` e exigem o token JWT no header `Authorization: Bearer <token>`.

## Exemplos de requisições

1) Registrar um usuário

```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "email": "admin@example.com", "password": "senha123"}'
```

Resposta (201): objeto `Usuario` com `id`, `username`, `email` e `data_criacao`.

2) Login e obtenção do token (form data)

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=senha123"
```

Resposta: {"access_token": "<JWT>", "token_type": "bearer"}

3) Criar um cliente (usar token)

```bash
curl -X POST "http://localhost:8000/clientes/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <JWT>" \
  -d '{"nome":"João Silva","cpf":"12345678901","email":"joao@example.com","telefone":"11999990000"}'
```

4) Criar um apartamento

```bash
curl -X POST "http://localhost:8000/apartamentos/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <JWT>" \
  -d '{"numero":"101","andar":1,"quartos":2,"metragem":56.5,"preco":350000.0}'
```

5) Criar reserva

```bash
curl -X POST "http://localhost:8000/reservas/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <JWT>" \
  -d '{"cliente_id":1,"apartamento_id":1}'
```

6) Criar venda

```bash
curl -X POST "http://localhost:8000/vendas/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <JWT>" \
  -d '{"cliente_id":1,"apartamento_id":1,"valor_venda":350000.0,"forma_pagamento":"à vista"}'
```

## Estrutura das tabelas no banco de dados

As tabelas são definidas em `app/models.py`. Resumo das colunas principais:

- usuarios
  - id: integer PK
  - username: string (unique)
  - email: string (unique)
  - password_hash: string
  - data_criacao: datetime

- clientes
  - id: integer PK
  - nome: string
  - cpf: string (unique)
  - email: string (unique)
  - telefone: string
  - data_cadastro: datetime

- apartamentos
  - id: integer PK
  - numero: string (unique)
  - andar: integer
  - quartos: integer
  - metragem: float
  - preco: float
  - status: enum (disponivel, reservado, vendido)
  - data_cadastro: datetime

- reservas
  - id: integer PK
  - cliente_id: FK -> clientes.id
  - apartamento_id: FK -> apartamentos.id
  - data_reserva: datetime
  - status: enum (ativa, cancelada, confirmada)

- vendas
  - id: integer PK
  - cliente_id: FK -> clientes.id
  - apartamento_id: FK -> apartamentos.id
  - data_venda: datetime
  - valor_venda: float
  - forma_pagamento: string

As migrations não foram adicionadas; o projeto chama `Base.metadata.create_all(bind=engine)` no `app/main.py` para criar as tabelas automaticamente ao iniciar.

## Autenticação — JWT

O fluxo de autenticação usa JWTs:

- Configuração em `app/auth.py`:
  - `SECRET_KEY` (padrão: `1234567891011121314151617181920`) — altere em produção via `.env`
  - `ALGORITHM` (padrão: `HS256`)
  - `ACCESS_TOKEN_EXPIRE_MINUTES` (padrão: 30)

- Como gerar um token:
  - Fazer POST em `/auth/login` com form data `username` e `password`. A resposta contém `access_token`.

- Como usar o token:
  - Adicionar header `Authorization: Bearer <access_token>` em requisições para rotas protegidas.

- O token codifica o claim `sub` com o `username`. A verificação decodifica o token e busca o usuário no banco para validar.

Exemplo de header:

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## Considerações e decisões técnicas

- Framework: FastAPI foi escolhido por sua produtividade e documentação automática (Swagger). Rota `docs` está ativa.
- ORM: SQLAlchemy com sessão padrão e `declarative_base`. Não há um sistema de migrations (Alembic) configurado; a aplicação usa `Base.metadata.create_all` para criar tabelas automaticamente. Para produção, recomenda-se adicionar Alembic.
- Autenticação: JWT com `python-jose` e `passlib` (bcrypt). Tokens contêm `sub` com username e expiram após `ACCESS_TOKEN_EXPIRE_MINUTES`.
- Segurança: a chave `SECRET_KEY` padrão é fraca — altere para uma string forte em ambiente de produção e mantenha-a em variáveis de ambiente.
- Validações: Pydantic é usado para validação de payloads e tipos. Campos como `cpf` têm tamanho fixo no schema (`min_length=11, max_length=11`).
- Concorrência e consistência: operações que alteram status de apartamentos e reservas/vendas não usam locks explícitos; para concorrência real em produção considere transações com isolamento ou checagens adicionais para evitar condições de corrida.

## Observações finais

- Ao rodar em desenvolvimento, o `docker-compose` monta o diretório `./app` dentro do container da API, permitindo hot-reload com `--reload` no uvicorn (como está no `docker-compose.yml`).
- Se desejar rodar localmente sem Docker, crie um virtualenv, instale dependências de `requirements.txt` e execute `uvicorn app.main:app --reload` com `DATABASE_URL` apontando para seu Postgres.
