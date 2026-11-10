# F1 Data Pipeline 🏎️

Pipeline **ETL (Extract, Transform, Load)** desenvolvido em Python para coletar resultados de corridas da Fórmula 1 pela [Jolpica-F1 API](https://github.com/jolpica/jolpica-f1), organizar os dados com Pandas e armazená-los em um banco PostgreSQL executado com Docker Compose.

Este é um projeto **pessoal, educacional e sem fins comerciais**.

## Como funciona

```text
Jolpica-F1 API
      |
      v
Extract   → Python + requests (busca dos resultados e paginação)
      |
      v
Transform → Pandas (organização dos registros e conversão de tipos)
      |
      v
Load      → PostgreSQL + psycopg (inserção e atualização dos dados)
```

A execução atual coleta a temporada **2024**. O pipeline verifica se há registros duplicados e valores nulos antes de carregar os dados. As inserções são executadas em **uma transação**, com `ON CONFLICT` para tratar registros já existentes.

## Tecnologias utilizadas

- **Python** — implementação do pipeline
- **Requests** — comunicação com a API
- **Pandas** — transformação e validação dos dados
- **PostgreSQL** — armazenamento relacional
- **Psycopg** — conexão entre Python e PostgreSQL
- **Docker Compose** — execução do PostgreSQL em container
- **python-dotenv** — leitura da senha do banco no arquivo `.env`

## Estrutura do projeto

```text
f1-data-pipeline/
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── extract/
│   │   ├── __init__.py
│   │   └── jolpica_client.py
│   ├── transform/
│   │   ├── __init__.py
│   │   └── results_transformer.py
│   └── load/
│       ├── __init__.py
│       └── postgres_repository.py
├── sql/
│   └── schema.sql
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── .gitignore
```

## Como executar no Windows (PowerShell)

### Pré-requisitos

- **Python 3** instalado
- **Docker Desktop** instalado e iniciado, com suporte a containers Linux
- **Git** para clonar o repositório

> Os comandos a seguir são para o **PowerShell do Windows**, inclusive se o Docker Desktop utilizar WSL 2 internamente. Não é necessário entrar no terminal Ubuntu para executar o projeto.

### 1. Obter o projeto

Clone o repositório pelo GitHub ou abra a pasta do projeto que você já possui. Se for clonar:

```powershell
git clone <URL-DO-REPOSITORIO>
cd f1-data-pipeline
```

Execute os próximos comandos na **raiz do projeto**, onde fica o `docker-compose.yml`.

### 2. Preparar o Python (apenas na primeira vez)

**Criar o ambiente virtual:**

```powershell
python -m venv .venv
```

Esse comando cria a pasta `.venv`, que mantém as bibliotecas deste projeto separadas das instaladas em outros projetos. **Você só precisa criá-la uma vez.**

**Ativar o ambiente virtual:**

```powershell
.\.venv\Scripts\Activate.ps1
```

Quando ele estiver ativo, o terminal mostrará `(.venv)` antes do caminho.

**Instalar as dependências:**

```powershell
python -m pip install -r requirements.txt
```

O `requirements.txt` informa quais bibliotecas o projeto precisa. Depois da instalação inicial, não é necessário reinstalá-las a cada execução.

> **Ao abrir um novo terminal**, você normalmente só precisa ativar o ambiente com `.\.venv\Scripts\Activate.ps1`. Não recrie o `.venv` toda vez. Para sair do ambiente virtual, use `deactivate`.

### 3. Configurar a senha do PostgreSQL

Crie seu arquivo `.env` a partir do modelo:

```powershell
Copy-Item .env.example .env
```

Abra o `.env` e defina uma senha de sua escolha:

```dotenv
DB_PASSWORD=sua_senha_aqui
```

O `.env` é **local e não deve ser enviado ao GitHub**. O `.env.example` contém apenas um exemplo de configuração e pode ser versionado.

### 4. Iniciar o banco no Docker

Com o Docker Desktop em execução:

```powershell
docker compose up -d
```

Para verificar:

```powershell
docker compose ps
```

A configuração deste projeto utiliza a porta **5433 no Windows** e a porta **5432 dentro do container** (`5433:5432`). O Python se conecta a `127.0.0.1:5433`.

### 5. Criar as tabelas (apenas na primeira vez)

O arquivo `sql/schema.sql` cria as tabelas `drivers`, `constructors`, `races` e `results`.

No PowerShell, execute:

```powershell
docker compose cp .\sql\schema.sql postgres:/tmp/schema.sql
docker compose exec postgres psql -v ON_ERROR_STOP=1 -U f1_user -d f1_db -f /tmp/schema.sql
```

As tabelas ficam armazenadas no volume persistente do PostgreSQL. Não é necessário recriá-las a cada execução.

### 6. Executar o pipeline ETL

Com o ambiente virtual ativado e o PostgreSQL em execução:

```powershell
python -m src.main
```

O programa coleta os resultados de 2024, transforma os dados, verifica duplicações e valores nulos e executa a carga nas tabelas do PostgreSQL.

### 7. Consultar os dados

Abra o terminal SQL do PostgreSQL:

```powershell
docker compose exec postgres psql -U f1_user -d f1_db
```

Confira o número de registros de cada tabela:

```sql
SELECT
    (SELECT COUNT(*) FROM drivers) AS pilotos,
    (SELECT COUNT(*) FROM constructors) AS equipes,
    (SELECT COUNT(*) FROM races) AS corridas,
    (SELECT COUNT(*) FROM results) AS resultados;
```

Veja alguns resultados:

```sql
SELECT * FROM results LIMIT 10;
```

Para sair do `psql`, digite `\q`.

## Uso no dia a dia

Depois da primeira configuração, basta abrir um terminal **na raiz do projeto** e executar:

```powershell
.\.venv\Scripts\Activate.ps1
docker compose up -d
python -m src.main
```

Para acessar o banco manualmente:

```powershell
docker compose exec postgres psql -U f1_user -d f1_db
```

Para parar o container ao terminar:

```powershell
docker compose stop
```

**Atenção:** evite `docker compose down -v`, pois o parâmetro `-v` remove os volumes e pode apagar os dados armazenados.

## Modelagem e integridade dos dados

O banco possui quatro tabelas:

| Tabela | Conteúdo | Chave primária |
| --- | --- | --- |
| `drivers` | Pilotos | `driver_id` |
| `constructors` | Equipes | `constructor_id` |
| `races` | Corridas | `(season, round)` |
| `results` | Resultados por piloto e corrida | `(season, round, driver_id)` |

A tabela `results` possui chaves estrangeiras para as demais tabelas. O carregamento utiliza `INSERT ... ON CONFLICT` para permitir reexecuções sem duplicar registros com a mesma chave. Os quatro conjuntos de dados são carregados dentro de uma única transação, confirmada apenas quando todas as etapas terminam sem erro.

## Fonte dos dados e licença

Os dados são obtidos da **[Jolpica-F1 API](https://github.com/jolpica/jolpica-f1)**, um projeto independente que fornece dados históricos de Fórmula 1.

De acordo com os [termos oficiais da API](https://github.com/jolpica/jolpica-f1/blob/main/TERMS.md), os **dados disponibilizados** estão sujeitos à licença **[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)](https://creativecommons.org/licenses/by-nc-sa/4.0/)**, que prevê atribuição à fonte, uso não comercial e condições de compartilhamento de adaptações.

Este projeto utiliza os dados **exclusivamente para estudos, aprendizado e demonstração técnica pessoal, sem fins comerciais**. Os créditos da fonte e os termos de uso devem ser preservados. As limitações e os limites de requisições estabelecidos pela Jolpica também devem ser respeitados.

**A licença dos dados da API é distinta da licença do código-fonte deste repositório.** Este README não estabelece uma licença de reutilização para o código Python.

Projeto independente, sem afiliação ou endosso da Jolpica, da Formula 1 ou das equipes e pilotos mencionados.
