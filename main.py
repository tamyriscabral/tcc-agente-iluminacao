import os

import asyncio
import time
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    filters,
)

from src.agent import processar_mensagem


load_dotenv()

TOKEN = os.getenv("TELEGRAM_TOKEN")


async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mensagem = update.message.text

    print(f"Mensagem recebida: {mensagem}")

    await update.message.reply_text(
        "Recebi sua pergunta! Estou analisando os dados..."
    )

    inicio = time.perf_counter()

    resposta = await asyncio.to_thread(
        processar_mensagem,
        mensagem
    )

    tempo = time.perf_counter() - inicio

    print(f"Resposta gerada em {tempo:.2f} segundos")

    await update.message.reply_text(resposta)


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, responder)
)

print("Agente iniciado...")

app.run_polling()