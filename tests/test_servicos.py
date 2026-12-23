import pandas as pd
import pytest

from servicos_dados import (
    evolucao_mensal,
    faturamento_por_pais,
    horarios_e_dias_pico,
    obter_kpis_gerais,
    preparar_dados,
    taxa_cancelamento,
    top_produtos,
)


def criar_df_sintetico() -> pd.DataFrame:
    return pd.DataFrame(
        [
            # Válidos (4 linhas, 3 pedidos: 5001, 5002, 5003)
            {
                "InvoiceNo": "5001",
                "StockCode": "A1",
                "Description": "  Caneca Azul  ",
                "Quantity": 2,
                "InvoiceDate": "2011-01-03 09:15:00",  # Segunda-feira
                "UnitPrice": 10.0,
                "CustomerID": 101.0,
                "Country": "  United Kingdom  ",
            },
            {
                "InvoiceNo": "5001",
                "StockCode": "B2",
                "Description": None,  # Deve virar "Sem descrição"
                "Quantity": 1,
                "InvoiceDate": "2011-01-03 09:30:00",  # Segunda-feira
                "UnitPrice": 30.0,
                "CustomerID": 101.0,
                "Country": "United Kingdom",
            },
            {
                "InvoiceNo": "5002",
                "StockCode": "A1",
                "Description": "Caneca Azul",
                "Quantity": 3,
                "InvoiceDate": "2011-01-03 14:00:00",  # Segunda-feira
                "UnitPrice": 10.0,
                "CustomerID": None,  # Sem CustomerID, deve ser mantido
                "Country": "France",
            },
            {
                "InvoiceNo": "5003",
                "StockCode": "C3",
                "Description": "Vela",
                "Quantity": 4,
                "InvoiceDate": "2011-02-03 14:10:00",  # Quinta-feira
                "UnitPrice": 5.0,
                "CustomerID": 202.0,
                "Country": "France",
            },
            # Cancelamento (2 linhas no mesmo InvoiceNo -> 1 pedido cancelado, total 25.0)
            {
                "InvoiceNo": "C5004",
                "StockCode": "A1",
                "Description": "Caneca Azul",
                "Quantity": -2,
                "InvoiceDate": "2011-02-03 15:00:00",
                "UnitPrice": 10.0,
                "CustomerID": 101.0,
                "Country": "United Kingdom",
            },
            {
                "InvoiceNo": "C5004",
                "StockCode": "C3",
                "Description": "Vela",
                "Quantity": -1,
                "InvoiceDate": "2011-02-03 15:00:00",
                "UnitPrice": 5.0,
                "CustomerID": 101.0,
                "Country": "United Kingdom",
            },
            # Inválidos que devem ser descartados (e não entram em cancelamentos)
            {
                "InvoiceNo": "5005",
                "StockCode": "D4",
                "Description": "Brinde",
                "Quantity": 1,
                "InvoiceDate": "2011-02-04 10:00:00",
                "UnitPrice": 0.0,
                "CustomerID": 101.0,
                "Country": "France",
            },
            {
                "InvoiceNo": "5006",
                "StockCode": "E5",
                "Description": "Ajuste",
                "Quantity": 0,
                "InvoiceDate": "2011-02-04 11:00:00",
                "UnitPrice": 12.0,
                "CustomerID": 101.0,
                "Country": "France",
            },
            {
                "InvoiceNo": "5007",
                "StockCode": "F6",
                "Description": "Quantidade negativa sem C",
                "Quantity": -3,
                "InvoiceDate": "2011-02-04 12:00:00",
                "UnitPrice": 8.0,
                "CustomerID": 101.0,
                "Country": "France",
            },
            {
                "InvoiceNo": "5008",
                "StockCode": "G7",
                "Description": "Preço negativo",
                "Quantity": 2,
                "InvoiceDate": "2011-02-04 13:00:00",
                "UnitPrice": -4.0,
                "CustomerID": 101.0,
                "Country": "France",
            },
        ]
    )


@pytest.fixture
def dados_exemplo():
    return preparar_dados(criar_df_sintetico())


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


def test_faturamento_por_pais_ignora_maiusculas_e_espacos(dados_exemplo):
    df_limpo, _, _ = dados_exemplo

    assert faturamento_por_pais("  fRaNcE  ", df_limpo) == {
        "pais": "France",
        "faturamento": 50.0,
        "pedidos": 2,
    }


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