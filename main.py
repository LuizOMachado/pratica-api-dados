from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from servicos_dados import (
    obter_kpis_gerais,
    faturamento_por_pais,
    evolucao_mensal,
    horarios_e_dias_pico,
    taxa_cancelamento,
    top_produtos,
)


class KPIResponse(BaseModel):
    faturamento_total: float
    total_pedidos: int
    ticket_medio: float


class PaisResponse(BaseModel):
    pais: str
    faturamento: float
    pedidos: int


class MesResponse(BaseModel):
    mes: str
    faturamento: float
    pedidos: int


class DiaPicoItem(BaseModel):
    dia: str
    pedidos: int
    faturamento: float


class HoraPicoItem(BaseModel):
    hora: str
    pedidos: int
    faturamento: float


class PicosResponse(BaseModel):
    dia_pico: DiaPicoItem
    hora_pico: HoraPicoItem
    por_dia_semana: list[DiaPicoItem]
    por_hora: list[HoraPicoItem]


class CancelamentoResponse(BaseModel):
    pedidos_validos: int
    pedidos_cancelados: int
    taxa_cancelamento_percentual: float
    valor_total_cancelado: float


class ProdutoTopResponse(BaseModel):
    codigo: str
    produto: str
    quantidade_vendida: int
    faturamento: float
    pedidos: int


app = FastAPI(title="API de Análise de E-commerce", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def raiz():
    return {"status": "API rodando! Acesse /docs para testar as rotas."}


@app.get("/kpis", response_model=KPIResponse)
def rota_kpis():
    return obter_kpis_gerais()


@app.get("/evolucao-mensal", response_model=list[MesResponse])
def rota_evolucao_mensal():
    return evolucao_mensal()


@app.get("/picos", response_model=PicosResponse)
def rota_picos():
    return horarios_e_dias_pico()


@app.get("/cancelamentos", response_model=CancelamentoResponse)
def rota_cancelamentos():
    return taxa_cancelamento()


@app.get("/vendas/pais/{pais}", response_model=PaisResponse)
def rota_vendas_pais(pais: str):
    resultado = faturamento_por_pais(pais)
    if resultado is None:
        raise HTTPException(
            status_code=404,
            detail=f"País '{pais}' não encontrado na base de vendas.",
        )
    return resultado


@app.get("/produtos/top", response_model=list[ProdutoTopResponse])
def rota_top_produtos(
    limite: int = Query(default=5, ge=1, le=50, description="Quantidade de produtos no ranking (1 a 50)"),
    pais: str | None = Query(default=None, description="Filtrar ranking por país (opcional)"),
):
    resultado = top_produtos(limite=limite, pais=pais)
    if resultado is None:
        raise HTTPException(
            status_code=404,
            detail=f"Nenhum produto encontrado para o país '{pais}'.",
        )
    return resultado