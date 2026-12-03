import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
ARQUIVO_DADOS = BASE_DIR / "data" / "Tabela completa.csv"



def carregar_dados() -> pd.DataFrame:
    """Carrega e prepara a tabela principal do projeto."""
    df = pd.read_csv(
        ARQUIVO_DADOS,
        sep=",",
        decimal="."
    )

    # Desvio Relativo de Consumo:
    # Ex.: "-2.41%" -> -0.0241
    df["Desvio Relativo de Consumo"] = (
        df["Desvio Relativo de Consumo"]
        .astype("string")
        .str.strip()
        .str.replace("%", "", regex=False)
        .replace(["nan", "∞", "#NOME?", ""], pd.NA)
    )

    df["Desvio Relativo de Consumo"] = (
        pd.to_numeric(
            df["Desvio Relativo de Consumo"],
            errors="coerce"
        ) / 100
    )

    # Desvio Relativo Absoluto:
    # Ex.: "2.41%" -> 0.0241
    df["Desvio Relativo Absoluto"] = (
        df["Desvio Relativo Absoluto"]
        .astype("string")
        .str.strip()
        .str.replace("%", "", regex=False)
        .replace(["nan", "∞", "#NOME?", ""], pd.NA)
    )

    df["Desvio Relativo Absoluto"] = (
        pd.to_numeric(
            df["Desvio Relativo Absoluto"],
            errors="coerce"
        ) / 100
    ).abs()

    # Desvio relativo de tempo:
    # Já está armazenado como proporção decimal.
    df["Desvio relativo de tempo"] = pd.to_numeric(
        df["Desvio relativo de tempo"],
        errors="coerce"
    )

    # Desvio Relativo de Potência:
    # Já está armazenado como número decimal.
    df["Desvio Relativo de Potência"] = pd.to_numeric(
        df["Desvio Relativo de Potência"],
        errors="coerce"
    )

    return df



def resumo_dados() -> dict:
    """Retorna informações básicas sobre a base."""
    df = carregar_dados()

    return {
        "registros": len(df),
        "colunas": len(df.columns),
        "luminarias": df["ID Nox"].nunique(),
        "periodos": df["Nome do Mês"].dropna().unique().tolist(),
    }


def consultar_periodo(mes: str) -> dict:
    """Retorna estatísticas da base para um mês específico."""
    df = carregar_dados()

    mes = mes.strip().lower()

    dados = df[
        df["Nome do Mês"].astype(str).str.strip().str.lower() == mes
    ].copy()

    if dados.empty:
        return {
            "erro": f"Nenhum registro encontrado para o mês '{mes}'."
        }

    return {
        "mes": mes,
        "registros": len(dados),
        "luminarias": dados["ID Nox"].nunique(),
        "consumo_real_medio_kwh": dados["Consumo Real kWh"].mean(),
        "consumo_estimado_medio_kwh": dados[
            "Consumo Estimado Calculado (kWh)"
        ].mean(),
        "desvio_rel_medio": dados["Desvio Relativo de Consumo"].mean(),
        "desvio_rel_abs_medio": dados["Desvio Relativo Absoluto"].mean(),
        "tempo_ligado_medio_h_dia": dados[
            "Tempo Ligado (h_dia)"
        ].mean(),
    }


def consultar_luminaria(identificador: str) -> dict:
    """Consulta os registros de uma luminária pela plaqueta ou ID Nox."""
    df = carregar_dados()

    identificador = str(identificador).strip()

    dados = df[
        (df["Plaqueta"].astype(str).str.strip() == identificador)
        | (df["ID Nox"].astype(str).str.strip() == identificador)
    ].copy()

    if dados.empty:
        return {
            "erro": f"Nenhuma luminária encontrada para '{identificador}'."
        }

    return {
        "identificador": identificador,
        "registros": len(dados),
        "ids_nox": dados["ID Nox"].dropna().unique().tolist(),
        "plaquetas": dados["Plaqueta"].dropna().unique().tolist(),
        "meses": dados["Nome do Mês"].dropna().unique().tolist(),
        "potencia_cadastrada_media_w": dados[
            "Potencia Cadastrada (W)"
        ].mean(),
        "consumo_real_medio_kwh": dados[
            "Consumo Real kWh"
        ].mean(),
        "consumo_estimado_medio_kwh": dados[
            "Consumo Estimado Calculado (kWh)"
        ].mean(),
        "desvio_rel_medio": dados["Desvio Relativo de Consumo"].mean(),
        "desvio_rel_abs_medio": dados["Desvio Relativo Absoluto"].mean(),
        "tempo_ligado_medio_h_dia": dados[
            "Tempo Ligado (h_dia)"
        ].mean(),
        "relacao_tempo_escuridao_media": dados[
            "Desvio relativo de tempo"
        ].mean(),
        "relacao_potencia_media": dados[
            "Desvio Relativo de Potência"
        ].mean(),
    }


def analisar_consumo(mes: str) -> dict:
    """Analisa os indicadores de consumo de um mês."""
    df = carregar_dados()

    mes = mes.strip().lower()

    dados = df[
        df["Nome do Mês"].astype(str).str.lower() == mes
    ].copy()

    if dados.empty:
        return {
            "erro": f"Nenhum registro encontrado para o mês: {mes}"
        }

    consumo_real = dados["Consumo Real kWh"].sum()
    consumo_estimado = dados["Consumo Estimado Calculado (kWh)"].sum()

    diferenca = consumo_real - consumo_estimado

    if consumo_estimado != 0:
        desvio_total_percentual = (
            diferenca / consumo_estimado
        ) * 100
    else:
        desvio_total_percentual = None

    return {
        "mes": mes,
        "registros": len(dados),
        "luminarias": dados["ID Nox"].nunique(),
        "consumo_real_total_kwh": consumo_real,
        "consumo_estimado_total_kwh": consumo_estimado,
        "diferenca_consumo_kwh": diferenca,
        "desvio_total_percentual": desvio_total_percentual,
        "desvio_relativo_medio_percentual": (
            dados["Desvio Relativo de Consumo"].mean() * 100
        ),
        "desvio_relativo_absoluto_medio_percentual": (
            dados["Desvio Relativo Absoluto"].mean() * 100
        ),
    }


def comparar_periodos() -> dict:
    """Compara os indicadores de consumo entre os meses disponíveis."""

    df = carregar_dados()

    dados = df.dropna(subset=["Nome do Mês"]).copy()

    if dados.empty:
        return {
            "erro": "Não existem períodos disponíveis na base."
        }

    # Padroniza os nomes dos meses para agrupamento.
    dados["Nome do Mês"] = (
        dados["Nome do Mês"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # Agrupa os registros por mês.
    ordem_meses = [
        "dezembro",
        "janeiro",
        "fevereiro",
        "março",
        "abril",
        "maio",
        "junho",
        "julho",
        "agosto",
        "setembro",
        "outubro",
        "novembro",
    ]

    dados["Nome do Mês"] = pd.Categorical(
        dados["Nome do Mês"],
        categories=ordem_meses,
        ordered=True
    )

    comparacao = (
        dados.groupby("Nome do Mês", sort=True, observed=True)
        .agg(
            registros=("ID Nox", "count"),
            luminarias=("ID Nox", "nunique"),

            consumo_real_total_kwh=(
                "Consumo Real kWh", "sum"
            ),

            consumo_estimado_total_kwh=(
                "Consumo Estimado Calculado (kWh)", "sum"
            ),

            desvio_relativo_medio=(
                "Desvio Relativo de Consumo", "mean"
            ),

            desvio_relativo_absoluto_medio=(
                "Desvio Relativo Absoluto", "mean"
            ),
        )
        .reset_index()
    )

    # Diferença entre o consumo real e o estimado.
    comparacao["diferenca_consumo_kwh"] = (
        comparacao["consumo_real_total_kwh"]
        - comparacao["consumo_estimado_total_kwh"]
    )

    # Desvio percentual calculado a partir dos totais.
    comparacao["desvio_total_percentual"] = (
        comparacao.apply(
            lambda linha: (
                linha["diferenca_consumo_kwh"]
                / linha["consumo_estimado_total_kwh"] * 100
                if linha["consumo_estimado_total_kwh"] != 0
                else None
            ),
            axis=1
        )
    )

    # Converte os desvios médios para porcentagem.
    comparacao["desvio_relativo_medio_percentual"] = (
        comparacao["desvio_relativo_medio"] * 100
    )

    comparacao["desvio_relativo_absoluto_medio_percentual"] = (
        comparacao["desvio_relativo_absoluto_medio"] * 100
    )

    return {
        "quantidade_periodos": len(comparacao),
        "comparacao": comparacao.to_dict(orient="records")
    }

