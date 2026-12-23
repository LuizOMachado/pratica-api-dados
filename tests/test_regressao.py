import pytest
from fastapi.testclient import TestClient

import servicos_dados
from main import app

pytestmark = pytest.mark.regressao


@pytest.fixture(scope="module")
def dados_reais():
    return servicos_dados._obter_dados_padrao()


@pytest.fixture(scope="module")
def client_real():
    return TestClient(app)


def test_base_real_quantidade_itens_e_vendas_sem_cliente(dados_reais):
    df_limpo, _, _ = dados_reais
    sem_cliente = df_limpo[df_limpo["CustomerID"].isna()]

    assert len(df_limpo) == 530104
    assert len(sem_cliente) == 132220
    assert round(float(sem_cliente["TotalPrice"].sum()), 2) == 1755276.64


def test_kpis_base_real(client_real):
    resposta = client_real.get("/kpis")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "faturamento_total": 10666684.54,
        "total_pedidos": 19960,
        "ticket_medio": 534.40,
    }


def test_cancelamentos_base_real(client_real):
    resposta = client_real.get("/cancelamentos")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "pedidos_validos": 19960,
        "pedidos_cancelados": 3836,
        "taxa_cancelamento_percentual": 16.12,
        "valor_total_cancelado": 896812.49,
    }


def test_evolucao_mensal_cobre_13_meses(client_real):
    resposta = client_real.get("/evolucao-mensal")

    assert resposta.status_code == 200
    serie = resposta.json()
    assert len(serie) == 13
    assert serie[0]["mes"] == "2010-12"
    assert serie[-1]["mes"] == "2011-12"