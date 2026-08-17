import os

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

    resposta = processar_mensagem(mensagem)

    await update.message.reply_text(resposta)


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, responder)
)

print("Agente iniciado...")

app.run_polling()