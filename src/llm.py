
import os
from functools import lru_cache
from pathlib import Path
from datetime import datetime
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

BASE_DIR = Path(__file__).resolve().parent.parent
PROMPT_FILE = BASE_DIR / "prompts" / "system_prompt.txt"

MODELO = "gemini-3.5-flash-lite"


@lru_cache(maxsize=1)
def carregar_prompt() -> str:
    with open(PROMPT_FILE, "r", encoding="utf-8") as arquivo:
        return arquivo.read()


def gerar_resposta(mensagem: str) -> str:
    system_prompt = carregar_prompt()

    config = types.GenerateContentConfig(
        system_instruction=system_prompt
    )

    print(
        f"[{datetime.now():%H:%M:%S}] "
        f"Utilizando modelo: {MODELO}",
        flush=True,
    )

    inicio = time.perf_counter()

    resposta = client.models.generate_content(
        model=MODELO,
        contents=mensagem,
        config=config,
    )

    tempo = time.perf_counter() - inicio

    print(
        f"[{datetime.now():%H:%M:%S}] "
        f"Resposta recebida em {tempo:.2f}s",
        flush=True,
    )

    return resposta.text
