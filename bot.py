import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ConversationHandler, ContextTypes

# لاگ برای دیباگ
logging.basicConfig(level=logging.INFO)

# توکن ربات (از BotFather بگیر)
BOT_TOKEN = "توکن_اینجا"

# آیدی کانال (مثلا @yourchannelname)
CHANNEL_ID = "@yourchannel"

# مراحل گفتگو
PHOTO, PAIR, DATETIME, PROFIT, REASON = range(5)

# شروع گفتگو
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("سلام 👋 لطفاً یک عکس از معامله‌تون بفرستید.")
    return PHOTO

# گرفتن عکس
async def photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['photo'] = update.message.photo[-1].file_id
    await update.message.reply_text("کدوم جفت ارز هست؟")
    return PAIR

# گرفتن جفت ارز
async def pair(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['pair'] = update.message.text
    await update.message.reply_text("تاریخ و ساعت معامله رو بفرستید.")
    return DATETIME

# گرفتن تاریخ
async def datetime(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['datetime'] = update.message.text
    await update.message.reply_text("سود یا ضرر همراه با مقدار عددی؟")
    return PROFIT

# گرفتن سود یا ضرر
async def profit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['profit'] = update.message.text
    await update.message.reply_text("دلیل ورود به معامله رو بفرستید.")
    return REASON

# گرفتن دلیل ورود و ارسال به کانال
async def reason(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['reason'] = update.message.text

    # متن نهایی
    text = (
        f"📸 گزارش معامله\n\n"
        f"🔹 جفت ارز: {context.user_data['pair']}\n"
        f"📅 تاریخ و ساعت: {context.user_data['datetime']}\n"
        f"💰 نتیجه: {context.user_data['profit']}\n"
        f"📝 دلیل ورود: {context.user_data['reason']}"
    )

    # ارسال به کانال
    await context.bot.send_photo(
        chat_id=CHANNEL_ID,
        photo=context.user_data['photo'],
        caption=text
    )

    await update.message.reply_text("✅ گزارش شما در کانال ثبت شد.")
    return ConversationHandler.END

# کنسل کردن
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ عملیات لغو شد.")
    return ConversationHandler.END

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            PHOTO: [MessageHandler(filters.PHOTO, photo)],
            PAIR: [MessageHandler(filters.TEXT & ~filters.COMMAND, pair)],
            DATETIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, datetime)],
            PROFIT: [MessageHandler(filters.TEXT & ~filters.COMMAND, profit)],
            REASON: [MessageHandler(filters.TEXT & ~filters.COMMAND, reason)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    app.add_handler(conv)

    app.run_polling()

if __name__ == "__main__":
    main()