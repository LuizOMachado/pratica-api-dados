import pandas as pd
import pytest
from fastapi.testclient import TestClient

import servicos_dados
from main import app


@pytest.fixture
def df_sintetico() -> pd.DataFrame:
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
def dados_exemplo(df_sintetico):
    return servicos_dados.preparar_dados(df_sintetico)


@pytest.fixture
def client(monkeypatch, dados_exemplo):
    monkeypatch.setattr(servicos_dados, "_obter_dados_padrao", lambda: dados_exemplo)
    return TestClient(app)