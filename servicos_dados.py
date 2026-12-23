from functools import lru_cache
from pathlib import Path

import pandas as pd

CAMINHO_CSV = Path(__file__).resolve().parent / "data.csv"


def preparar_dados(df: pd.DataFrame) -> tuple[pd.DataFrame, int, float]:
    notas_canceladas = df[df["InvoiceNo"].astype(str).str.startswith("C")]
    qtd_pedidos_cancelados = int(notas_canceladas["InvoiceNo"].nunique())
    valor_cancelado = float(
        (notas_canceladas["Quantity"].abs() * notas_canceladas["UnitPrice"]).sum()
    )

    df_limpo = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)].copy()
    df_limpo["TotalPrice"] = df_limpo["Quantity"] * df_limpo["UnitPrice"]
    df_limpo["InvoiceDate"] = pd.to_datetime(df_limpo["InvoiceDate"])
    df_limpo["Country"] = df_limpo["Country"].str.strip()
    df_limpo["Description"] = df_limpo["Description"].fillna("Sem descrição").str.strip()
    df_limpo["AnoMes"] = df_limpo["InvoiceDate"].dt.to_period("M").astype(str)
    df_limpo["DiaNum"] = df_limpo["InvoiceDate"].dt.dayofweek
    df_limpo["Hora"] = df_limpo["InvoiceDate"].dt.hour

    return df_limpo, qtd_pedidos_cancelados, valor_cancelado


@lru_cache(maxsize=1)
def _obter_dados_padrao() -> tuple[pd.DataFrame, int, float]:
    df = pd.read_csv(CAMINHO_CSV, encoding="latin1")
    return preparar_dados(df)


def obter_kpis_gerais(df: pd.DataFrame | None = None) -> dict:
    if df is None:
        df, _, _ = _obter_dados_padrao()

    faturamento = float(df["TotalPrice"].sum())
    pedidos = int(df["InvoiceNo"].nunique())
    ticket_medio = faturamento / pedidos if pedidos > 0 else 0.0

    return {
        "faturamento_total": round(faturamento, 2),
        "total_pedidos": pedidos,
        "ticket_medio": round(ticket_medio, 2),
    }


def faturamento_por_pais(pais: str, df: pd.DataFrame | None = None) -> dict | None:
    if df is None:
        df, _, _ = _obter_dados_padrao()

    filtrado = df[df["Country"].str.lower() == pais.strip().lower()]

    if filtrado.empty:
        return None

    faturamento = float(filtrado["TotalPrice"].sum())
    pedidos = int(filtrado["InvoiceNo"].nunique())

    return {
        "pais": str(filtrado["Country"].iloc[0]),
        "faturamento": round(faturamento, 2),
        "pedidos": pedidos,
    }


def evolucao_mensal(df: pd.DataFrame | None = None) -> list[dict]:
    if df is None:
        df, _, _ = _obter_dados_padrao()

    agrupado = (
        df.groupby("AnoMes")
        .agg(faturamento=("TotalPrice", "sum"), pedidos=("InvoiceNo", "nunique"))
        .reset_index()
        .sort_values("AnoMes")
    )

    return [
        {
            "mes": str(row["AnoMes"]),
            "faturamento": round(float(row["faturamento"]), 2),
            "pedidos": int(row["pedidos"]),
        }
        for _, row in agrupado.iterrows()
    ]


def horarios_e_dias_pico(df: pd.DataFrame | None = None) -> dict:
    if df is None:
        df, _, _ = _obter_dados_padrao()

    dias_pt = {
        0: "Segunda-feira",
        1: "Terça-feira",
        2: "Quarta-feira",
        3: "Quinta-feira",
        4: "Sexta-feira",
        5: "Sábado",
        6: "Domingo",
    }

    por_dia = (
        df.groupby("DiaNum")
        .agg(pedidos=("InvoiceNo", "nunique"), faturamento=("TotalPrice", "sum"))
        .sort_index()
    )
    resumo_dias = [
        {
            "dia": dias_pt[int(dia_num)],
            "pedidos": int(row["pedidos"]),
            "faturamento": round(float(row["faturamento"]), 2),
        }
        for dia_num, row in por_dia.iterrows()
    ]
    dia_pico = max(resumo_dias, key=lambda x: x["pedidos"])

    por_hora = (
        df.groupby("Hora")
        .agg(pedidos=("InvoiceNo", "nunique"), faturamento=("TotalPrice", "sum"))
        .sort_index()
    )
    resumo_horas = [
        {
            "hora": f"{int(hora):02d}:00",
            "pedidos": int(row["pedidos"]),
            "faturamento": round(float(row["faturamento"]), 2),
        }
        for hora, row in por_hora.iterrows()
    ]
    hora_pico = max(resumo_horas, key=lambda x: x["pedidos"])

    return {
        "dia_pico": dia_pico,
        "hora_pico": hora_pico,
        "por_dia_semana": resumo_dias,
        "por_hora": resumo_horas,
    }


def taxa_cancelamento(
    df: pd.DataFrame | None = None,
    qtd_cancelados: int | None = None,
    valor_cancelado: float | None = None,
) -> dict:
    if df is None or qtd_cancelados is None or valor_cancelado is None:
        df_padrao, qtd_padrao, valor_padrao = _obter_dados_padrao()
        df = df_padrao if df is None else df
        qtd_cancelados = qtd_padrao if qtd_cancelados is None else qtd_cancelados
        valor_cancelado = valor_padrao if valor_cancelado is None else valor_cancelado

    pedidos_validos = int(df["InvoiceNo"].nunique())
    total_operacoes = pedidos_validos + qtd_cancelados
    taxa_pct = (qtd_cancelados / total_operacoes * 100) if total_operacoes > 0 else 0.0

    return {
        "pedidos_validos": pedidos_validos,
        "pedidos_cancelados": qtd_cancelados,
        "taxa_cancelamento_percentual": round(taxa_pct, 2),
        "valor_total_cancelado": round(valor_cancelado, 2),
    }


def top_produtos(
    limite: int = 5,
    pais: str | None = None,
    df: pd.DataFrame | None = None,
) -> list[dict] | None:
    if df is None:
        df, _, _ = _obter_dados_padrao()

    base = df

    if pais:
        base = base[base["Country"].str.lower() == pais.strip().lower()]
        if base.empty:
            return None

    agrupado = (
        base.groupby(["StockCode", "Description"], as_index=False)
        .agg(
            quantidade_vendida=("Quantity", "sum"),
            faturamento=("TotalPrice", "sum"),
            pedidos=("InvoiceNo", "nunique"),
        )
        .sort_values("faturamento", ascending=False)
        .head(limite)
    )

    return [
        {
            "codigo": str(row["StockCode"]),
            "produto": str(row["Description"]),
            "quantidade_vendida": int(row["quantidade_vendida"]),
            "faturamento": round(float(row["faturamento"]), 2),
            "pedidos": int(row["pedidos"]),
        }
        for _, row in agrupado.iterrows()
    ]