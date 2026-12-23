import pytest


def test_raiz_retorna_status_ativo(client):
    resposta = client.get("/")

    assert resposta.status_code == 200
    assert resposta.json() == {"status": "API rodando! Acesse /docs para testar as rotas."}


def test_kpis_retorna_valores_e_contrato(client):
    resposta = client.get("/kpis")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "faturamento_total": 100.0,
        "total_pedidos": 3,
        "ticket_medio": 33.33,
    }


def test_evolucao_mensal_retorna_lista_ordenada(client):
    resposta = client.get("/evolucao-mensal")

    assert resposta.status_code == 200
    assert resposta.json() == [
        {"mes": "2011-01", "faturamento": 80.0, "pedidos": 2},
        {"mes": "2011-02", "faturamento": 20.0, "pedidos": 1},
    ]


def test_picos_retorna_resumo_completo(client):
    resposta = client.get("/picos")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "dia_pico": {"dia": "Segunda-feira", "pedidos": 2, "faturamento": 80.0},
        "hora_pico": {"hora": "14:00", "pedidos": 2, "faturamento": 50.0},
        "por_dia_semana": [
            {"dia": "Segunda-feira", "pedidos": 2, "faturamento": 80.0},
            {"dia": "Quinta-feira", "pedidos": 1, "faturamento": 20.0},
        ],
        "por_hora": [
            {"hora": "09:00", "pedidos": 1, "faturamento": 50.0},
            {"hora": "14:00", "pedidos": 2, "faturamento": 50.0},
        ],
    }


def test_cancelamentos_retorna_indicadores(client):
    resposta = client.get("/cancelamentos")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "pedidos_validos": 3,
        "pedidos_cancelados": 1,
        "taxa_cancelamento_percentual": 25.0,
        "valor_total_cancelado": 25.0,
    }


@pytest.mark.parametrize(
    "pais_url, esperado",
    [
        ("france", {"pais": "France", "faturamento": 50.0, "pedidos": 2}),
        ("UNITED KINGDOM", {"pais": "United Kingdom", "faturamento": 50.0, "pedidos": 1}),
    ],
)
def test_vendas_por_pais_existente(client, pais_url, esperado):
    resposta = client.get(f"/vendas/pais/{pais_url}")

    assert resposta.status_code == 200
    assert resposta.json() == esperado


def test_vendas_por_pais_inexistente_retorna_404(client):
    resposta = client.get("/vendas/pais/Brazil")

    assert resposta.status_code == 404
    assert resposta.json() == {"detail": "País 'Brazil' não encontrado na base de vendas."}


def test_top_produtos_padrao(client):
    resposta = client.get("/produtos/top")

    assert resposta.status_code == 200
    assert resposta.json() == [
        {
            "codigo": "A1",
            "produto": "Caneca Azul",
            "quantidade_vendida": 5,
            "faturamento": 50.0,
            "pedidos": 2,
        },
        {
            "codigo": "B2",
            "produto": "Sem descrição",
            "quantidade_vendida": 1,
            "faturamento": 30.0,
            "pedidos": 1,
        },
        {
            "codigo": "C3",
            "produto": "Vela",
            "quantidade_vendida": 4,
            "faturamento": 20.0,
            "pedidos": 1,
        },
    ]


def test_top_produtos_com_limite_e_pais(client):
    resposta = client.get("/produtos/top", params={"limite": 1, "pais": "United Kingdom"})

    assert resposta.status_code == 200
    assert resposta.json() == [
        {
            "codigo": "B2",
            "produto": "Sem descrição",
            "quantidade_vendida": 1,
            "faturamento": 30.0,
            "pedidos": 1,
        }
    ]


def test_top_produtos_pais_inexistente_retorna_404(client):
    resposta = client.get("/produtos/top", params={"pais": "Brazil"})

    assert resposta.status_code == 404
    assert resposta.json() == {"detail": "Nenhum produto encontrado para o país 'Brazil'."}


@pytest.mark.parametrize("limite_valido", [1, 5, 50])
def test_top_produtos_limites_validos(client, limite_valido):
    resposta = client.get("/produtos/top", params={"limite": limite_valido})

    assert resposta.status_code == 200
    assert len(resposta.json()) == min(limite_valido, 3)


@pytest.mark.parametrize("limite_invalido", [0, -1, 51, "abc"])
def test_top_produtos_limite_invalido_retorna_422(client, limite_invalido):
    resposta = client.get("/produtos/top", params={"limite": limite_invalido})

    assert resposta.status_code == 422


def test_openapi_lista_todas_as_rotas(client):
    resposta = client.get("/openapi.json")

    assert resposta.status_code == 200
    schema = resposta.json()
    assert schema["info"]["title"] == "API de Análise de E-commerce"
    assert schema["info"]["version"] == "2.0.0"

    rotas_esperadas = {
        "/",
        "/kpis",
        "/evolucao-mensal",
        "/picos",
        "/cancelamentos",
        "/vendas/pais/{pais}",
        "/produtos/top",
    }
    assert rotas_esperadas.issubset(schema["paths"].keys())