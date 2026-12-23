# Análise de Dados de E-commerce e API com FastAPI

[![Testes automatizados](https://github.com/LuizOMachado/pratica-api-dados/actions/workflows/tests.yml/badge.svg)](https://github.com/LuizOMachado/pratica-api-dados/actions/workflows/tests.yml)

Este projeto foi desenvolvido como método de estudo prático para unir análise de dados em Python com desenvolvimento backend e consumo no frontend. A proposta foi construir uma aplicação completa do zero: ler e tratar uma base real de transações com Pandas, disponibilizar os indicadores por meio de uma API REST com FastAPI, validar as regras com testes automatizados e exibir os resultados em uma página HTML simples.

## O que foi praticado no projeto

- **Diagnóstico e limpeza de dados:** inspeção de colunas, tipos, valores nulos, preços zerados e quantidades negativas antes de definir os filtros.
- **Separação de responsabilidades:** isolamento da lógica de cálculo e manipulação de tabelas (`servicos_dados.py`) da camada de rotas HTTP e contratos (`main.py`).
- **Performance no servidor:** leitura do CSV, filtragem e extração de colunas de data executadas uma única vez na primeira requisição e mantidas em memória RAM via `@lru_cache(maxsize=1)`, evitando reprocessamento nas chamadas seguintes.
- **Criação de endpoints REST e filtros:** configuração de rotas fixas, parâmetros de caminho (`Path Parameters` em `/vendas/pais/{pais}`) e parâmetros de consulta opcionais com validação de limites (`Query` em `/produtos/top`).
- **Contratos de dados com Pydantic:** definição de modelos tipados (`BaseModel` e `response_model`) para validar os tipos de saída e gerar os schemas completos na documentação automática (`/docs`).
- **Tratamento semântico de erros HTTP:** uso de `HTTPException` para devolver status `404 Not Found` quando um país ou filtro não retorna registros, além de validação automática `422 Unprocessable Entity` para parâmetros fora do intervalo permitido.
- **Consumo assíncrono no frontend:** uso de `fetch()`, `async/await`, `URLSearchParams` e verificação de status (`response.ok`) em JavaScript puro para alimentar indicadores, tabela dinâmica de produtos e gráfico mensal com Chart.js.
- **Testes automatizados e cobertura:** suíte com `pytest`, `TestClient` (`httpx`) e `pytest-cov` separando testes unitários (com base sintética e fixtures em `conftest.py`), testes de integração/contrato da API e testes de regressão no `data.csv` real, atingindo 100% de cobertura em linhas e branches.
- **Integração Contínua (CI) e controle de versão:** organização de commits em branch dedicada (`feat/testes-automatizados`), criação de `.gitignore`, separação de `requirements.txt` e `requirements-dev.txt` e execução automática dos testes com piso mínimo de cobertura via GitHub Actions.

## Sobre a Base de Dados

### Contexto
Normalmente, os conjuntos de dados de comércio eletrônico são proprietários e, consequentemente, difíceis de encontrar entre dados disponíveis publicamente. No entanto, o Repositório de Aprendizado de Máquina da UCI criou esse conjunto de dados contendo transações reais de 2010 e 2011. O conjunto de dados é mantido no site deles, onde pode ser encontrado pelo título "Online Retail".

### Conteúdo
> "Este é um conjunto de dados transnacional que contém todas as transações ocorridas entre 01/12/2010 e 09/12/2011 para um varejo online não comercial registrado e sediado no Reino Unido. A empresa vende principalmente presentes únicos para todas as ocasiões. Muitos clientes da empresa são atacadistas."

A base bruta contém 541.909 registros e 8 colunas (`InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`), abrangendo vendas em 38 países e regiões.

### Agradecimentos
De acordo com o Repositório de Aprendizado de Máquina da UCI, esses dados foram disponibilizados pelo Dr. Daqing Chen, Diretor do grupo de Análise Pública (`chend@lsbu.ac.uk`), School of Engineering, London South Bank University, London SE1 0AA, Reino Unido.

### Inspiração
Análises para esse conjunto de dados podem incluir séries temporais, agrupamento, classificação e mais.

## Regras aplicadas no tratamento dos dados

No arquivo `servicos_dados.py`, foram definidas as seguintes regras antes de calcular os indicadores:

- **Manutenção de registros sem `CustomerID`:** cerca de 24,94% das vendas válidas (132.220 linhas) não possuem identificação do cliente, mas representam £ 1.755.276,64 (16,46% do faturamento total). Esses registros foram mantidos para não distorcer a receita real da loja.
- **Tratamento de descrições ausentes:** valores nulos na coluna `Description` são preenchidos com `"Sem descrição"` antes dos agrupamentos para evitar que o `groupby` do Pandas descarte vendas válidas ao montar o ranking de produtos.
- **Contagem de cancelamentos:** notas fiscais que começam com a letra `C` no `InvoiceNo` (3.836 pedidos, totalizando £ 896.812,49) são separadas antes da limpeza principal para calcular a taxa de cancelamento (16,12%).
- **Filtro de vendas válidas:** o DataFrame principal (`df_limpo`) mantém apenas linhas com `Quantity > 0` e `UnitPrice > 0`. Isso resulta em 530.104 itens vendidos em 19.960 pedidos (£ 10.666.684,54 de faturamento total e ticket médio de £ 534,40).
- **Gestão de memória e cache:** o DataFrame bruto (`df`) vive apenas dentro da função de carregamento (`_obter_dados_padrao()` / `preparar_dados()`) e é liberado automaticamente ao final da execução, mantendo em cache (`@lru_cache(maxsize=1)`) somente a tabela limpa e os totais de cancelamento.

## Estrutura dos arquivos

```text
pratica-api-dados/
├── .github/
│   └── workflows/
│       └── tests.yml    # Pipeline de CI no GitHub Actions (pytest + cobertura 100%)
├── tests/
│   ├── conftest.py      # Fixtures compartilhadas (base sintética e TestClient isolado)
│   ├── test_servicos.py # 13 testes unitários das regras de negócio e base vazia
│   ├── test_api.py      # 19 testes de integração/contrato das rotas e schema OpenAPI
│   └── test_regressao.py# 4 testes de regressão validando totais no data.csv real
├── analise_base.py      # Script exploratório inicial para diagnóstico da base
├── servicos_dados.py    # Carga em cache, preparação de dados e funções de agregação
├── main.py              # Servidor FastAPI, modelos Pydantic, CORS, tratamento de erros e rotas
├── index.html           # Página web que consome a API e exibe KPIs, tabelas e gráfico
├── data.csv             # Base de dados de transações (Online Retail)
├── pytest.ini           # Configuração do pytest (testpaths, pythonpath e marcador regressao)
├── requirements.txt     # Dependências de execução da aplicação
├── requirements-dev.txt # Dependências de desenvolvimento e testes (-r requirements.txt)
└── .gitignore           # Regras para ignorar venv/, __pycache__/, htmlcov/, .coverage e *.pyc
```

## Rotas da API

Com o servidor rodando em `http://127.0.0.1:8000`, os seguintes endpoints ficam disponíveis:

| Método | Rota | O que retorna |
| :--- | :--- | :--- |
| `GET` | `/` | Status simples confirmando que a API está ativa. |
| `GET` | `/kpis` | Faturamento total (£), total de pedidos válidos e ticket médio. |
| `GET` | `/evolucao-mensal` | Lista cronológica (`2010-12` a `2011-12`) com faturamento e pedidos por mês. |
| `GET` | `/picos` | Dia da semana e horário com maior número de pedidos, além das listas completas por dia e hora. |
| `GET` | `/cancelamentos` | Quantidade de pedidos válidos, cancelados, taxa percentual e valor total cancelado. |
| `GET` | `/vendas/pais/{pais}` | Faturamento e total de pedidos filtrados pelo país informado na URL (retorna `404` se não existir). |
| `GET` | `/produtos/top` | Ranking dos produtos mais rentáveis; aceita os query parameters opcionais `limite` (1 a 50, padrão 5) e `pais`. |

Com o servidor ligado, também é possível testar todas as rotas e inspecionar os schemas Pydantic pela interface automática do FastAPI em `http://127.0.0.1:8000/docs`.

## Testes Automatizados

A suíte possui **36 testes** com **100% de cobertura** (114 statements e 22 branches) em `main.py` e `servicos_dados.py`:

- **Unitários (`tests/test_servicos.py`):** 13 testes com base sintética validando limpeza, registros sem `CustomerID`, KPIs, cancelamentos agrupados por pedido, evolução mensal, horários/dias de pico, filtros por país, ranking e cenário de base vazia.
- **Integração e contrato (`tests/test_api.py`):** 19 testes usando `TestClient` com fonte de dados isolada via `monkeypatch`, validando status `200`, `404`, `422` (incluindo bordas parametrizadas) e o schema `/openapi.json`.
- **Regressão (`tests/test_regressao.py`):** 4 testes sob o marcador `regressao` garantindo que o processamento do `data.csv` real preserva os totais fechados e os 13 meses da série.

Para rodar localmente, instale as dependências de desenvolvimento e execute o `pytest`:

```powershell
pip install -r requirements-dev.txt

# Apenas testes rápidos com dados sintéticos (32 testes)
pytest -m "not regressao" -v

# Apenas regressão na base real (4 testes)
pytest -m regressao -v

# Suíte completa com cobertura de linhas e branches (mesma regra do CI)
pytest --cov=main --cov=servicos_dados --cov-branch --cov-fail-under=100
```

## Tecnologias utilizadas

- Python 3
- Pandas e NumPy
- FastAPI, Pydantic e Uvicorn
- pytest, httpx (`TestClient`) e pytest-cov
- HTML, CSS e JavaScript (Fetch API)
- Chart.js
- Git, GitHub e GitHub Actions

## Como rodar localmente

1. Clone o repositório e entre na pasta:
```bash
git clone [https://github.com/LuizOMachado/pratica-api-dados.git](https://github.com/LuizOMachado/pratica-api-dados.git)
cd pratica-api-dados
```

2. Crie e ative o ambiente virtual:
```powershell
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

4. Inicie o servidor da API:
```bash
uvicorn main:app --reload
```

5. Com o terminal rodando o Uvicorn, abra o arquivo `index.html` no navegador para visualizar os indicadores, o gráfico mensal, o ranking de produtos e fazer consultas por país.