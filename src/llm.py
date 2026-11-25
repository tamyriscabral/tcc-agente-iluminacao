
import os
import time
from functools import lru_cache
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ServerError, ClientError

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

BASE_DIR = Path(__file__).resolve().parent.parent
PROMPT_FILE = BASE_DIR / "prompts" / "system_prompt.txt"

# Ordem de preferência: tenta o primeiro e usa os seguintes como alternativa.
MODELOS = [
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
]


@lru_cache(maxsize=1)
def carregar_prompt() -> str:
    with open(PROMPT_FILE, "r", encoding="utf-8") as arquivo:
        return arquivo.read()


def gerar_resposta(mensagem: str) -> str:
    system_prompt = carregar_prompt()

    config = types.GenerateContentConfig(
        system_instruction=system_prompt
    )

    ultimo_erro = None

    for modelo in MODELOS:
        inicio = time.perf_counter()

        print(
            f"[{datetime.now():%H:%M:%S}] "
            f"Tentando modelo: {modelo}",
            flush=True,
        )

        try:
            resposta = client.models.generate_content(
                model=modelo,
                contents=mensagem,
                config=config,
            )

            tempo = time.perf_counter() - inicio

            print(
                f"[{datetime.now():%H:%M:%S}] "
                f"Resposta recebida de {modelo} em {tempo:.2f}s",
                flush=True,
            )

            if resposta.text:
                return resposta.text

            print(
                f"O modelo {modelo} retornou uma resposta vazia.",
                flush=True,
            )

        except ServerError as erro:
            if erro.code != 503:
                raise

            ultimo_erro = erro

            print(
                f"[{datetime.now():%H:%M:%S}] "
                f"{modelo} indisponível (503). "
                "Tentando o próximo modelo...",
                flush=True,
            )

        except ClientError as erro:
            if erro.code != 429:
                raise

            ultimo_erro = erro

            print(
                f"[{datetime.now():%H:%M:%S}] "
                f"Limite de requisições atingido em {modelo} (429). "
                "Tentando o próximo modelo...",
                flush=True,
            )

    if ultimo_erro:
        raise ultimo_erro

    raise RuntimeError("Nenhum modelo retornou uma resposta válida.")
