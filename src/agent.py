
from src.llm import gerar_resposta
from src.data import analisar_consumo


MESES = [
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
    "dezembro",
]


def identificar_mes(mensagem: str) -> str | None:
    mensagem = mensagem.lower()

    for mes in MESES:
        if mes in mensagem:
            return mes

    return None


def processar_mensagem(mensagem: str) -> str:
    mes = identificar_mes(mensagem)

    if mes:
        dados = analisar_consumo(mes)

        if "erro" in dados:
            return dados["erro"]

        contexto = (
            f"Dados de consumo do mês de {mes}:\n"
            f"Consumo real total: "
            f"{dados['consumo_real_total_kwh']:.2f} kWh\n"
            f"Consumo estimado total: "
            f"{dados['consumo_estimado_total_kwh']:.2f} kWh\n"
            f"Diferença: "
            f"{dados['diferenca_consumo_kwh']:.2f} kWh\n"
            f"Desvio sobre os totais: "
            f"{dados['desvio_total_percentual']:.2f}%\n"
            f"Média do desvio relativo individual: "
            f"{dados['desvio_relativo_medio_percentual']:.2f}%\n"
            f"Média do desvio absoluto individual: "
            f"{dados['desvio_relativo_absoluto_medio_percentual']:.2f}%"
        )

        mensagem_com_contexto = (
            f"Pergunta do usuário: {mensagem}\n\n"
            f"Dados disponíveis:\n{contexto}\n\n"
            "Responda usando os dados fornecidos. "
            "Não invente valores. Explique a diferença entre "
            "o desvio calculado sobre os totais e a média "
            "dos desvios individuais, se for relevante."
        )

        return gerar_resposta(mensagem_com_contexto)

    return gerar_resposta(mensagem)
