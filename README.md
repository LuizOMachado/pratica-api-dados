# Análise de Dados de E-commerce e API com FastAPI

Este projeto foi desenvolvido como método de estudo prático para unir análise de dados em Python com desenvolvimento backend e consumo no frontend. A proposta foi construir uma aplicação completa do zero: ler e tratar uma base real de transações com Pandas, disponibilizar os indicadores por meio de uma API REST com FastAPI e exibir os resultados em uma página HTML simples.

## O que foi praticado no projeto

- **Diagnóstico e limpeza de dados:** inspeção de colunas, tipos, valores nulos, preços zerados e quantidades negativas antes de definir os filtros.
- **Separação de responsabilidades:** isolamento da lógica de cálculo e manipulação de tabelas (`servicos_dados.py`) da camada de rotas HTTP (`main.py`).
- **Performance no servidor:** leitura do CSV, filtragem e extração de colunas de data executadas uma única vez na inicialização do servidor em memória RAM, evitando reprocessamento a cada requisição.
- **Criação de endpoints REST:** configuração de rotas fixas e dinâmicas (parâmetros de URL), conversão de tipos do Pandas para tipos nativos do Python e liberação de CORS para acesso pelo navegador.
- **Consumo assíncrono no frontend:** uso de `fetch()` e `async/await` em JavaScript puro para buscar os dados da API e desenhar um gráfico mensal com Chart.js.
- **Controle de versão com Git:** organização de commits separados por arquivo, criação de `.gitignore` para barrar `venv/` e `__pycache__/` e registro de dependências no `requirements.txt`.

## Sobre a Base de Dados

### Contexto
Normalmente, os conjuntos de dados de comércio eletrônico são proprietários e, consequentemente, difíceis de encontrar entre dados disponíveis publicamente. No entanto, o Repositório de Aprendizado de Máquina da UCI criou esse conjunto de dados contendo transações reais de 2010 e 2011. O conjunto de dados é mantido no site deles, onde pode ser encontrado pelo título "Online Retail".

### Conteúdo
> "Este é um conjunto de dados transnacional que contém todas as transações ocorridas entre 01/12/2010 e 09/12/2011 para um varejo online não comercial registrado e sediado no Reino Unido. A empresa vende principalmente presentes únicos para todas as ocasiões. Muitos clientes da empresa são atacadistas."

A base bruta contém 541.909 registros e 8 colunas (`InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`), abrangendo vendas em 38 países e regiões.

### Agradecimentos
De acordo com o Repositório de Aprendizado de Máquina da UCI, esses dados foram disponibilizados pelo Dr. Daqing Chen, Diretor do grupo de Análise Pública (`chend@lsbu.ac.uk`), School of Engineering, London South Bank University, London SE1 0AA, Reino Unido.

Imagem de stocksnap.io.

### Inspiração
Análises para esse conjunto de dados podem incluir séries temporais, agrupamento, classificação e mais.

## Regras aplicadas no tratamento dos dados

No arquivo `servicos_dados.py`, foram definidas as seguintes regras antes de calcular os indicadores:

- **Manutenção de registros sem `CustomerID`:** cerca de 24,94% das vendas válidas (132.220 linhas) não possuem identificação do cliente, mas representam £ 1.754.294,65 (16,46% do faturamento total). Esses registros foram mantidos para não distorcer a receita real da loja.
- **Contagem de cancelamentos:** notas fiscais que começam com a letra `C` no `InvoiceNo` (3.836 pedidos, totalizando £ 896.812,49) são separadas antes da limpeza principal para calcular a taxa de cancelamento (16,12%).
- **Filtro de vendas válidas:** o DataFrame principal (`df_limpo`) mantém apenas linhas com `Quantity > 0` e `UnitPrice > 0`. Isso resulta em 530.104 itens vendidos em 19.960 pedidos (£ 10.666.684,54 de faturamento total e ticket médio de £ 534,40).
- **Limpeza de memória:** após extrair os dados de cancelamento e gerar a tabela limpa, o DataFrame original (`df`) é removido da memória com `del df`.

## Estrutura dos arquivos

```text
Pratica-API/
├── analise_base.py      # Script exploratório inicial para diagnóstico da base
├── servicos_dados.py    # Carga do CSV, limpeza e funções de análise com Pandas
├── main.py              # Servidor FastAPI, configuração de CORS e rotas GET
├── index.html           # Página web que consome a API e exibe os gráficos
├── data.csv             # Base de dados de transações (Online Retail)
├── requirements.txt     # Dependências e versões do ambiente virtual
└── .gitignore           # Regras para ignorar venv/, __pycache__/ e arquivos *.pyc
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
| `GET` | `/vendas/pais/{pais}` | Faturamento e total de pedidos filtrados pelo país informado na URL (ex: `/vendas/pais/France`). |

Com o servidor ligado, também é possível testar todas as rotas pela interface automática do FastAPI em `http://127.0.0.1:8000/docs`.

## Tecnologias utilizadas

- Python 3
- Pandas e NumPy
- FastAPI e Uvicorn
- HTML, CSS e JavaScript (Fetch API)
- Chart.js
- Git e GitHub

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

5. Com o terminal rodando o Uvicorn, abra o arquivo `index.html` no navegador para visualizar os indicadores, o gráfico mensal e fazer consultas por país.
