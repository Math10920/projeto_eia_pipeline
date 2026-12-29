## **Objetivo do Projeto**

O objetivo deste projeto é desenvolver um pipeline de ETL orquestrado pelo `Apache Airflow` em um ambiente dockerizado. A arquitetura inclui a persistência dos dados no PostgresSQL como Data Warehouse (DW) para realização do monitoramento e consultas rápidas via pgAdim, mantendo o ecossistema isolado para performance e persistência dos dados, sem sobrecarregar o sistema operacional hospedeiro.

---
## **Ilustração da arquitetura**

<img src="https://github.com/user-attachments/assets/d7c37f68-ba2a-404c-8124-289649b6edea" alt="Arquitetura do Pipeline EIA" width="100%" />


Fonte: autoral, utilizando do Draw.io

---

## **Detalhe sobre a Arquitetura do projeto**

O pipeline é dividido em três camadas principais, orquestradas por uma DAG no **Apache Airflow**:

1. **Bronze (Extração):** consumo da API REST da EIA e armazenamento dos dados brutos em `JSON`.
2. **Silver (Transformação):** limpeza, padronização e conversão dos dados para o formato colunar `Parquet`.
3. **Gold / Carga (PostgreSQL):** conexão com o o banco de dados e criação das tabelas fato e dimensões do banco PostgreSQL:

   - `respondents`(dim_table)
   - `series_types` (dim)
   - `timezones` (dim)
   - `pipeline_eia_energy` (fact_table)
4. **Infraestrutura e Orquestração (Docker / Docker Compose):** serviços isolados na mesma rede (`airflow-scheduler`, `airflow-dag-processor`, `postgres`, `redis` e `pgadmin`) com variáveis de ambiente via `.env`.
5. **Observabilidade e Consulta (pgAdmin 4):** conexão ao serviço `postgres` (porta `5432`) para executar queries, auditar tabelas e validar os resultados da carga.

### **Tecnologias utilizadas no projeto**

Para este projeto vamos precisar das seguintes ferramentas e linguagens listadas abaixo:

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Apache%20Airflow-017CEE?style=for-the-badge&logo=apacheairflow&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)
![Apache Parquet](https://img.shields.io/badge/Apache%20Parquet-50ABF1?style=for-the-badge&logo=apache&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)
![WSL](https://img.shields.io/badge/WSL-4E9A06?style=for-the-badge&logo=linux&logoColor=white)
![Ubuntu](https://img.shields.io/badge/Ubuntu-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)

## **Estrutura do Projeto**

```text
.
├── config/                  # Configurações do Airflow
├── dags/                    # DAGs do Apache Airflow
├── data/                    # Dados gerados pelo pipeline (ignorado no Git)
├── logs/                    # Logs locais e de execução do Airflow (ignorado no Git)
├── notebooks/               # Explorações e testes
├── plugins/                 # Plugins customizados do Airflow
├── src/
│   └── eia_projeto_pipeline/
│       ├── bronse.py
│       ├── silver.py
│       └── load.py
├── .env.example             # Exemplo de variáveis de ambiente
├── docker-compose.yaml      # Serviços Airflow, PostgreSQL, Redis e pgAdmin
├── main.py                  # Ponto de entrada para execução local/avulsa
└── pyproject.toml           # Dependências e configuração do projeto
```

## **Baixando gerenciador de pacotes UV**

Para instalar o uv no Linux/WSL (Ubuntu), o método oficial e mais direto é através do script de instalação da Astral:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
Além disso, visualize a versão a ser utilizada pelo uv:
```bash
uv --version
```
Para iniciar o projeto no diretório atual rode o comando abaixo no terminal:

```bash
uv init
```
## **Abrindo o ambiente virtual e criando pastas/arquivos adicionais**

No momento em que este o gerenciador de pacotes for instalado dentro do Terminal (WSL/Ubuntu), rode o seguinte comando abaixo:

```bash
code .
```
Ao entrar na sua aplicação, percebe-se que o uv cria automaticamente os arquivo **pyproject.toml**, **ambiente virtual (.venv)**, **python-version**, **uv.lock**, **README.md**.

Vale ressaltar que o arquivo **uv.lock** atualiza sempre que qualquer biblioteca/dependência seja instalada.

Agora que temos as pastas geradas automaticamente pelo **uv** precisamos criar as pastas **config**, **src/eia_projeto_pipeline**, **data**, **notebooks** (caso queira aplicar testes de notebook):

```bash
mkdir data src data notebooks
```

Criar os arquivos **.env** para salvar informações de maneira segura, sem seja exposto diretamente no código.

```bash
touch .env .gitignore
```

Para salvar informações no nosso .env em local seguro, sem que seja exposto no script, gravamos nosso arquivo .env dentro do **.gitgnore**

```bash
echo ".env" >> .gitignore
```

## **Ativando o ambiente virtual com o uv**

Depois que as configurações foram configuradas vamos criar nosso ambiente virtual:

```bash
uv venv
```
Como ativar:

```bash
source .venv/bin/activate
```

## **Iniciando versionamento e conectando com repositório Github**

Depois que nosso ambiente está habilitado podemos salvar nossas alterações em commits.

```bash
git init
git add .
git commit -m ""
git log --oneline # foi muito utilizado no projeto para verificar os commits realizados e até realizar ajustes em commits já dados.
```
OBS: Para cada modificação relevante dentro do projeto foi utilizado o **git commit**.

Caso queira já vincular o projeto com o repositório do **Github**:

```bash
git git remote add origin coloque_o_link_do_repositório
git push -u origin main
```

## **Instalando e validando as dependências**

Para instalar dependências foi utilizado a própria funcionalidade do **add** do **uv**:

```bash
uv add pandas requests sqlalchemy psycopg2-binary
```
Agora podemos validar se as dependências foram instaladas com sucesso ao entrar no arquivo **pyproject.toml** e poderá verificar que aparece da seguinte maneira:

```toml
dependencies = [
    "pandas>=3.1.2",
    "psycopg2-binary>=2.9.13",
    "python-dotenv>=1.2.4",
    "requests>=2.34.2",
    "sqlalchemy>=2.1.10",
]
```
Adicione dentro do **.gitignore** os seguintes arquivos e pastas da aplicação:

```gitignore
.env
src/eia_projeto_pipeline/__pycache__/
data/
.venv/
config/
logs/
```

## **Ingestão de dados**

Para iniciarmos a ingestão dos dados, primeiro, precisamos inserir a nossa api_key gerada pelo EIA (Energy Information Administration) dentro do arquivo **.env**.

Agora deve ser criado o arquivo nomeado **bronze.py** dentro da nossa pasta **src/eia_projeto_pipeline** e logo em seguida vamos validar se o caminho para acessar o nossa secret key da EIA:

```python
BASE_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = BASE_DIR / ".env"
DEFAULT_OUTPUT_PATH = BASE_DIR / "data" / "raw_data.json"

if ENV_PATH.exists():
    load_dotenv(dotenv_path=ENV_PATH)
```
> veja o código completo em ['src/eia_projeto_pipeline/bronse.py'](src/eia_projeto_pipeline/bronse.py)

Agora definimos o endpoint onde serão realizadas as requisições para obtermos os dados brutos:

```python
URL = "https://api.eia.gov/v2/electricity/rto/daily-region-data/data/"
```
Definimos os parâmetros necessários:

```python
def get_default_params() -> dict:
    return {
        "api_key": os.getenv("API_KEY"),
        "data[]": "value",
        "sort[0][column]": "period",
        "sort[0][direction]": "desc",
        "offset": 0,
        "length": 5000,
    }
...
```
> veja o código completo em ['src/eia_projeto_pipeline/bronse.py'](src/eia_projeto_pipeline/bronse.py)

Para validações do status_code da requisição vale a pena criar condicionais pequenas e depois ajustar dentro da sua preferência:
```python
if response.status_code == 200:
    print(response.status_code)
else:
    print(response.status_code)

```
## **Transformação dos dados**
Depois que os dados brutos forem extraídos e ingeridos para dentro da pasta de **data/** vamos partir para as transformações.

```python
''' 
validação do caminho e carregando arquivo json
'''
def load_dataframe(path_name: str | Path) -> pd.DataFrame:
    ''' 
    Validando se o caminho existe
    '''
    path = Path(path_name)

    if not path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {path}")

    '''
    Carregando o arquivo por meio do caminho existente
    '''
    with path.open("r", encoding="utf-8") as f:
        raw_data = json.load(f)
...
```
> veja o código completo em ['src/eia_projeto_pipeline/silver.py'](src/eia_projeto_pipeline/silver.py)


## **Criando o Contêiner no Docker**

Para este projeto geramos a imagem padrão do airflow:

```bash
curl -LfO 'https://airflow.apache.org/docs/apache-airflow/3.4.0/docker-compose.yaml'
```

Depois baixamos as imagens do Postgres:
```bash
docker pull postgres
```

E também o Pgadmin para gerenciamento do banco de dados:
```bash
docker pull dpage/pgadmin4
```

Depois que validar usando o **docker compose ps** e os contêiner tiver com status 'healthy' rode:

```bash
docker compose up airflow-init
```
Aguarde ficar com status healthy baixe o restante dos contêiners:

```bash
docker compose up -d
```

Validando em teste se há algum erro com o airflow:
```bash
docker compose exec airflow-dag-processor airflow dags list-import-errors
```
Se retornar sem nenhum valor, significa que o arquivo está pronto.

Agora podemos testar se a DAG do Airflow dentro do contêiner do docker está funcionando normalmente:
```bash
docker compose exec airflow-scheduler airflow dags list
```

O resultado deve aparecer igual o exemplo abaixo:
```bash
dag_id                      | fileloc                               | owners  | is_paused | bundle_name | bundle_version
============================+=======================================+=========+===========+=============+===============
projeto_pipeline_eia_energy | /opt/airflow/dags/pipeline_eia_energy | matheus | True      | dags-folder | None
                            | _dag.py 
```
Agora precisamos visualizar se todos os Contêiners estão funcionando e em status '*healthy*' com o seguinte comando abaixo:

```bash
docker compose ps
```
**Verifique o vídeo abaixo**:

https://github.com/user-attachments/assets/c042bf53-9113-44d0-a62a-b8f49b063077


Depois que validar o resultado, é hora de validar se o **host** definido do Airflow interno está habilitado para ser acessado pelo **localhost** do ambiente de desenvolvimento. No meu caso, deixei o endereço padrão do localhost da minha máquina e o host interno do Apache Airflow configurado no Docker como **8080:8080**.


**Verifique o vídeo abaixo**:

https://github.com/user-attachments/assets/5dd8c1e0-677b-4a50-8aba-bdc44f3d2985

Agora podemos também entrar no pgadmin para validar se podemos ter acesso ao banco de dados que criamos, usando o localhost e o host delimitados anteriormente. Abaixo é possível ver o vídeo da interface da plataforma.

**Verifique o vídeo abaixo**:

https://github.com/user-attachments/assets/601d180d-2bf3-40ae-aa34-1b5e2a92fe3a

Também podemos consultar as tabelas utilizando o SQL dentro do próprio pdAdmin.

**Verifique o vídeo abaixo**:

https://github.com/user-attachments/assets/cea3fbc2-83f6-4ff5-b17d-79f669915ccc


## **Considerações finais**

Agora que temos nosso projeto finalizado, gostaria de primeiramente agradecer por ler até aqui. Em caso de alguma sugestões de melhoria pode entrar em contato comigo para trocarmos algumas figurinhas, bora aprender juntos! ⚒️

**Meus contatos:**

<a href="mailto:mathbarbosantana@gmail.com">
  <img src="https://img.shields.io/badge/Gmail-D14836?style=for-the-badge&logo=gmail&logoColor=white" height="32" alt="Gmail">
</a><br>
<a href="https://instagram.com/_mathlummys">
  <img src="https://img.shields.io/badge/Instagram-%23E4405F.svg?style=for-the-badge&logo=Instagram&logoColor=white" height="32" alt="Instagram">
</a><br>
<a href="https://github.com/Math10920">
  <img src="https://img.shields.io/badge/GitHub-24292F?style=for-the-badge&logo=github&logoColor=white" height="32" alt="GitHub">
</a><br>
<a href="https://wa.me/5511981125475">
  <img src="https://img.shields.io/badge/WhatsApp-25D366?style=for-the-badge&logo=whatsapp&logoColor=white" height="32" alt="WhatsApp">
</a>
