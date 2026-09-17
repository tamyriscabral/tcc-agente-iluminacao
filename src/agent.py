from src.llm import gerar_resposta


def processar_mensagem(mensagem: str) -> str:
    return gerar_resposta(mensagem)