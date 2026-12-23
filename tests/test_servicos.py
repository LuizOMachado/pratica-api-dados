import pytest

from servicos_dados import (
    evolucao_mensal,
    faturamento_por_pais,
    horarios_e_dias_pico,
    obter_kpis_gerais,
    taxa_cancelamento,
    top_produtos,
)


def test_limpeza_remove_invalidos_e_trata_textos(dados_exemplo):
    df_limpo, _, _ = dados_exemplo

    assert len(df_limpo) == 4
    assert (df_limpo["Quantity"] > 0).all()
    assert (df_limpo["UnitPrice"] > 0).all()
    assert set(df_limpo["InvoiceNo"]) == {"5001", "5002", "5003"}
    assert "Sem descrição" in df_limpo["Description"].values
    assert "Caneca Azul" in df_limpo["Description"].values
    assert set(df_limpo["Country"]) == {"United Kingdom", "France"}


def test_mantem_vendas_sem_customer_id(dados_exemplo):
    df_limpo, _, _ = dados_exemplo
    sem_cliente = df_limpo[df_limpo["CustomerID"].isna()]

    assert len(sem_cliente) == 1
    assert sem_cliente["InvoiceNo"].iloc[0] == "5002"
    assert sem_cliente["TotalPrice"].iloc[0] == 30.0


def test_obter_kpis_gerais(dados_exemplo):
    df_limpo, _, _ = dados_exemplo

    assert obter_kpis_gerais(df_limpo) == {
        "faturamento_total": 100.0,
        "total_pedidos": 3,
        "ticket_medio": 33.33,
    }


def test_taxa_cancelamento_agrupa_por_pedido(dados_exemplo):
    df_limpo, qtd_cancelados, valor_cancelado = dados_exemplo

    assert taxa_cancelamento(df_limpo, qtd_cancelados, valor_cancelado) == {
        "pedidos_validos": 3,
        "pedidos_cancelados": 1,
        "taxa_cancelamento_percentual": 25.0,
        "valor_total_cancelado": 25.0,
    }


@pytest.mark.parametrize(
    "entrada, esperado",
    [
        ("  fRaNcE  ", {"pais": "France", "faturamento": 50.0, "pedidos": 2}),
        ("united kingdom", {"pais": "United Kingdom", "faturamento": 50.0, "pedidos": 1}),
    ],
)
def test_faturamento_por_pais_ignora_maiusculas_e_espacos(dados_exemplo, entrada, esperado):
    df_limpo, _, _ = dados_exemplo

    assert faturamento_por_pais(entrada, df_limpo) == esperado


def test_faturamento_por_pais_inexistente_retorna_none(dados_exemplo):
    df_limpo, _, _ = dados_exemplo

    assert faturamento_por_pais("Brazil", df_limpo) is None


def test_evolucao_mensal_ordenada(dados_exemplo):
    df_limpo, _, _ = dados_exemplo

    assert evolucao_mensal(df_limpo) == [
        {"mes": "2011-01", "faturamento": 80.0, "pedidos": 2},
        {"mes": "2011-02", "faturamento": 20.0, "pedidos": 1},
    ]


def test_horarios_e_dias_pico_por_quantidade_de_pedidos(dados_exemplo):
    df_limpo, _, _ = dados_exemplo
    resultado = horarios_e_dias_pico(df_limpo)

    assert resultado["dia_pico"] == {
        "dia": "Segunda-feira",
        "pedidos": 2,
        "faturamento": 80.0,
    }
    assert resultado["hora_pico"] == {
        "hora": "14:00",
        "pedidos": 2,
        "faturamento": 50.0,
    }
    assert resultado["por_dia_semana"] == [
        {"dia": "Segunda-feira", "pedidos": 2, "faturamento": 80.0},
        {"dia": "Quinta-feira", "pedidos": 1, "faturamento": 20.0},
    ]
    assert resultado["por_hora"] == [
        {"hora": "09:00", "pedidos": 1, "faturamento": 50.0},
        {"hora": "14:00", "pedidos": 2, "faturamento": 50.0},
    ]


def test_top_produtos_respeita_limite_e_ordem_faturamento(dados_exemplo):
    df_limpo, _, _ = dados_exemplo

    assert top_produtos(limite=2, df=df_limpo) == [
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
    ]


def test_top_produtos_filtra_por_pais(dados_exemplo):
    df_limpo, _, _ = dados_exemplo

    assert top_produtos(limite=5, pais="  united kingdom  ", df=df_limpo) == [
        {
            "codigo": "B2",
            "produto": "Sem descrição",
            "quantidade_vendida": 1,
            "faturamento": 30.0,
            "pedidos": 1,
        },
        {
            "codigo": "A1",
            "produto": "Caneca Azul",
            "quantidade_vendida": 2,
            "faturamento": 20.0,
            "pedidos": 1,
        },
    ]


def test_top_produtos_pais_inexistente_retorna_none(dados_exemplo):
    df_limpo, _, _ = dados_exemplo

    assert top_produtos(limite=5, pais="Brazil", df=df_limpo) is None

def test_kpis_e_cancelamento_com_base_vazia(dados_exemplo):
    df_vazio = dados_exemplo[0].iloc[0:0]

    assert obter_kpis_gerais(df_vazio) == {
        "faturamento_total": 0.0,
        "total_pedidos": 0,
        "ticket_medio": 0.0,
    }
    assert taxa_cancelamento(df_vazio, 0, 0.0) == {
        "pedidos_validos": 0,
        "pedidos_cancelados": 0,
        "taxa_cancelamento_percentual": 0.0,
        "valor_total_cancelado": 0.0,
    }