
from src.llm import gerar_resposta
from src.data import analisar_consumo, comparar_periodos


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


TERMOS_COMPARATIVOS = [
    "comparar",
    "compare",
    "comparação",
    "comparativo",
    "evolução",
    "evoluiu",
    "ao longo",
    "entre os meses",
    "qual mês",
    "qual foi o mês",
    "que mês",
    "maior",
    "menor",
    "mais alto",
    "mais baixo",
    "ranking",
    "tendência",
    "variação",
]


def identificar_mes(mensagem: str) -> str | None:
    mensagem = mensagem.lower()

    for mes in MESES:
        if mes in mensagem:
            return mes

    return None


def eh_pergunta_comparativa(mensagem: str) -> bool:
    mensagem = mensagem.lower()

    return any(
        termo in mensagem
        for termo in TERMOS_COMPARATIVOS
    )


def formatar_comparacao(dados: dict) -> str:
    """Transforma os resultados da comparação em contexto textual."""

    linhas = []

    for periodo in dados["comparacao"]:
        linhas.append(
            f"""
Mês: {periodo['Nome do Mês']}
Registros: {periodo['registros']}
Luminárias: {periodo['luminarias']}
Consumo real total: {periodo['consumo_real_total_kwh']:.2f} kWh
Consumo estimado total: {periodo['consumo_estimado_total_kwh']:.2f} kWh
Diferença de consumo: {periodo['diferenca_consumo_kwh']:.2f} kWh
Desvio sobre os totais: {periodo['desvio_total_percentual']:.2f}%
Desvio relativo médio: {periodo['desvio_relativo_medio_percentual']:.2f}%
Desvio relativo absoluto médio: {periodo['desvio_relativo_absoluto_medio_percentual']:.2f}%
"""
        )

    return "\n".join(linhas)


def processar_mensagem(mensagem: str) -> str:

    # 1. Verifica primeiro se a pergunta envolve comparação.
    if eh_pergunta_comparativa(mensagem):

        dados = comparar_periodos()

        if "erro" in dados:
            return dados["erro"]

        contexto = formatar_comparacao(dados)

        mensagem_com_contexto = (
            f"Pergunta do usuário: {mensagem}\n\n"
            f"Dados comparativos de todos os períodos:\n"
            f"{contexto}\n\n"
            "Responda utilizando exclusivamente os dados fornecidos. "
            "Não invente valores nem informações. "
            "Identifique os meses com maior ou menor resultado "
            "quando isso for solicitado. "
            "Diferencie o desvio calculado sobre os totais "
            "da média dos desvios individuais. "
            "Apresente uma interpretação objetiva dos resultados."
        )

        return gerar_resposta(mensagem_com_contexto)

    # 2. Se não for comparativa, verifica se existe um mês específico.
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

    # 3. Perguntas gerais continuam sendo encaminhadas ao Gemini.
    return gerar_resposta(mensagem)
