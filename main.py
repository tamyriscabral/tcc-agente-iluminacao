
import os
import asyncio
import time

from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    filters,
)

from src.agent import processar_mensagem


load_dotenv()

TOKEN = os.getenv("TELEGRAM_TOKEN")


async def manter_digitando(chat_id, context):
    """Mantém o indicador de digitação ativo."""
    while True:
        await context.bot.send_chat_action(
            chat_id=chat_id,
            action=ChatAction.TYPING
        )
        await asyncio.sleep(4)


async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mensagem = update.message.text
    chat_id = update.effective_chat.id

    print(f"Mensagem recebida: {mensagem}")

    inicio = time.perf_counter()

    # Inicia o indicador de digitação.
    tarefa_digitando = asyncio.create_task(
        manter_digitando(chat_id, context)
    )

    try:
        resposta = await asyncio.to_thread(
            processar_mensagem,
            mensagem
        )

    finally:
        # Interrompe o indicador quando o processamento termina.
        tarefa_digitando.cancel()

        try:
            await tarefa_digitando
        except asyncio.CancelledError:
            pass

    tempo = time.perf_counter() - inicio

    print(f"Resposta gerada em {tempo:.2f} segundos")

    await update.message.reply_text(resposta)


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, responder)
)

print("Agente iniciado...")

app.run_polling()
