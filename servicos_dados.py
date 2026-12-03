import pandas as pd

df = pd.read_csv("data.csv", encoding="latin1")

notas_canceladas = df[df["InvoiceNo"].astype(str).str.startswith("C")]
qtd_pedidos_cancelados = int(notas_canceladas["InvoiceNo"].nunique())
valor_cancelado = float((notas_canceladas["Quantity"].abs() * notas_canceladas["UnitPrice"]).sum())
del notas_canceladas

df_limpo = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)].copy()
del df

df_limpo["TotalPrice"] = df_limpo["Quantity"] * df_limpo["UnitPrice"]
df_limpo["InvoiceDate"] = pd.to_datetime(df_limpo["InvoiceDate"])
df_limpo["Country"] = df_limpo["Country"].str.strip()
df_limpo["Description"] = df_limpo["Description"].fillna("Sem descrição").str.strip()
df_limpo["AnoMes"] = df_limpo["InvoiceDate"].dt.to_period("M").astype(str)
df_limpo["DiaNum"] = df_limpo["InvoiceDate"].dt.dayofweek
df_limpo["Hora"] = df_limpo["InvoiceDate"].dt.hour


def obter_kpis_gerais() -> dict:
    faturamento = float(df_limpo["TotalPrice"].sum())
    pedidos = int(df_limpo["InvoiceNo"].nunique())
    ticket_medio = faturamento / pedidos if pedidos > 0 else 0.0

    return {
        "faturamento_total": round(faturamento, 2),
        "total_pedidos": pedidos,
        "ticket_medio": round(ticket_medio, 2),
    }


def faturamento_por_pais(pais: str) -> dict | None:
    filtrado = df_limpo[df_limpo["Country"].str.lower() == pais.strip().lower()]

    if filtrado.empty:
        return None

    faturamento = float(filtrado["TotalPrice"].sum())
    pedidos = int(filtrado["InvoiceNo"].nunique())

    return {
        "pais": str(filtrado["Country"].iloc[0]),
        "faturamento": round(faturamento, 2),
        "pedidos": pedidos,
    }


def evolucao_mensal() -> list[dict]:
    agrupado = (
        df_limpo.groupby("AnoMes")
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


def horarios_e_dias_pico() -> dict:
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
        df_limpo.groupby("DiaNum")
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
        df_limpo.groupby("Hora")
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


def taxa_cancelamento() -> dict:
    pedidos_validos = int(df_limpo["InvoiceNo"].nunique())
    total_operacoes = pedidos_validos + qtd_pedidos_cancelados
    taxa_pct = (qtd_pedidos_cancelados / total_operacoes * 100) if total_operacoes > 0 else 0.0

    return {
        "pedidos_validos": pedidos_validos,
        "pedidos_cancelados": qtd_pedidos_cancelados,
        "taxa_cancelamento_percentual": round(taxa_pct, 2),
        "valor_total_cancelado": round(valor_cancelado, 2),
    }


def top_produtos(limite: int = 5, pais: str | None = None) -> list[dict] | None:
    base = df_limpo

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