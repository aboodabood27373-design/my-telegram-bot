import os
import re
import logging
from datetime import datetime, timedelta
from telegram import Update, ChatPermissions
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = os.environ.get("BOT_TOKEN")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# ============ قائمة الكلمات الممنوعة ============
# أضف الكلمات اللي تبي البوت يكتم عليها
BAD_WORDS = [
    "كلب", "حمار", "غبي", "حقير", "زبالة", "خرا", "طيز", "شرموط", "قحبة", "زاني",
    "fuck", "shit", "bitch", "asshole", "idiot", "stupid", "bastard", "dick", "cunt"
]

# مدة الكتم: نص ساعة = 1800 ثانية
MUTE_DURATION_SECONDS = 1800

# مساعدة: هل فيه كلمة ممنوعة في النص؟
def contains_bad_word(text: str) -> bool:
    if not text:
        return False
    lowered = text.lower()
    for word in BAD_WORDS:
        if word in lowered:
            return True
    return False

# ============ أوامر ============
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "هلا! أنا بوت الدردشة. أنا هنا أحافظ على القناة وأساعد المتابعين. 🐾"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "الأوامر المتاحة:\n"
        "/start - بدء البوت\n"
        "/help - هذي القائمة\n"
        "/rules - قوانين الدردشة"
    )

async def rules(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📜 قوانين الدردشة:\n"
        "1. احترم الجميع\n"
        "2. ممنوع السب والشتم\n"
        "3. ممنوع الإعلانات بدون إذن\n"
        "4. أي مخالفة = كتم نص ساعة"
    )

# ============ فلتر السباب ============
async def filter_bad_words(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    user = update.effective_user
    chat = update.effective_chat

    # لا تطبق الفلتر على الأدمنز
    try:
        member = await chat.get_member(user.id)
        if member.status in ("administrator", "creator"):
            return
    except Exception:
        pass

    if contains_bad_word(update.message.text):
        try:
            # حذف الرسالة
            await update.message.delete()

            # كتم العضو لمدة نص ساعة
            until = datetime.now() + timedelta(seconds=MUTE_DURATION_SECONDS)
            await chat.restrict_member(
                user.id,
                ChatPermissions(can_send_messages=False),
                until_date=until
            )

            # رسالة تحذير
            mention = f"[{user.first_name}](tg://user?id={user.id})"
            await chat.send_message(
                f"{mention} تم كتمك لمدة نص ساعة بسبب استخدام كلمات غير لائقة. ⚠️"
            )
        except Exception as e:
            logging.error(f"خطأ في الكتم: {e}")

# ============ الرد المهذب على الرسائل ============
async def chat_helper(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    text = update.message.text.strip()
    lowered = text.lower()

    # ردود بسيطة على كلمات شائعة
    if any(w in lowered for w in ["مرحبا", "هلا", "سلام", "hi", "hello"]):
        await update.message.reply_text(
            "هلا فيك! 👋 كيف أقدر أساعدك؟"
        )
    elif any(w in lowered for w in ["مشكلة", "مشكله", "سؤال", "استفسار", "help", "مساعدة"]):
        await update.message.reply_text(
            "أنا هنا أساعدك! اكتب سؤالك بالتفصيل وراح أرد عليك. 💬"
        )
    elif any(w in lowered for w in ["شكرا", "مشكور", "thanks"]):
        await update.message.reply_text(
            "العفو! 💛"
        )

# ============ التشغيل ============
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("rules", rules))

    # فلتر السباب أولاً (group 1)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, filter_bad_words), group=1)

    # الرد المهذب (group 2)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat_helper), group=2)

    print("البوت شغال...")
    app.run_polling()

if __name__ == "__main__":
    main()
