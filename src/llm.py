import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


BASE_DIR = Path(__file__).resolve().parent.parent
PROMPT_FILE = BASE_DIR / "prompts" / "system_prompt.txt"


def carregar_prompt() -> str:
    with open(PROMPT_FILE, "r", encoding="utf-8") as arquivo:
        return arquivo.read()


def gerar_resposta(mensagem: str) -> str:
    system_prompt = carregar_prompt()

    resposta = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=[
            system_prompt,
            mensagem
        ]
    )

    return resposta.text