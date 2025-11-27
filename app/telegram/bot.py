import logging
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from app.config import settings
from app.telegram.handlers import start, export_command, handle_forward, handle_reply

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

def run_bot():
    if not settings.TELEGRAM_BOT_TOKEN:
        print("Error: TELEGRAM_BOT_TOKEN is not set.")
        return

    application = ApplicationBuilder().token(settings.TELEGRAM_BOT_TOKEN).build()

    # Commands
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("export", export_command))

    # Forwarded messages in private chat
    # Note: filters.FORWARD captures messages that are forwards.
    application.add_handler(MessageHandler(
        filters.FORWARD & filters.ChatType.PRIVATE, 
        handle_forward
    ))

    # Replies (Lead lines) - Text messages in private chat that are NOT commands
    # We rely on context state to decide if it's a lead line.
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE, 
        handle_reply
    ))

    print("Bot is polling...")
    application.run_polling()

if __name__ == "__main__":
    run_bot()

