from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from servicos_dados import (
    obter_kpis_gerais,
    faturamento_por_pais,
    evolucao_mensal,
    horarios_e_dias_pico,
    taxa_cancelamento,
)

app = FastAPI(title="API de Análise de E-commerce")

# Libera o navegador (frontend) para consumir esta API localmente
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def raiz():
    """Rota inicial apenas para confirmar que o servidor está online."""
    return {"status": "API rodando! Acesse /docs para testar as rotas."}


@app.get("/kpis")
def rota_kpis():
    """Retorna faturamento total, total de pedidos e ticket médio."""
    return obter_kpis_gerais()


@app.get("/evolucao-mensal")
def rota_evolucao_mensal():
    """Retorna o faturamento e pedidos agrupados mês a mês."""
    return evolucao_mensal()


@app.get("/picos")
def rota_picos():
    """Retorna os dias da semana e horários com maior volume de pedidos."""
    return horarios_e_dias_pico()


@app.get("/cancelamentos")
def rota_cancelamentos():
    """Retorna a taxa percentual e o valor total de pedidos cancelados."""
    return taxa_cancelamento()


@app.get("/vendas/pais/{pais}")
def rota_vendas_pais(pais: str):
    """Recebe o nome de um país na URL e retorna os dados filtrados."""
    return faturamento_por_pais(pais)