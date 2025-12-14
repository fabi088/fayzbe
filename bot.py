from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
import csv
from io import StringIO

# 🔴 Sizning tokeningiz
TOKEN = "8045259635:AAECQZnhtFAu1Th3CVWgivZD1kQOG8zSE4E"

# Foydalanuvchi tili
user_lang = {}

# Matnlar (2 til)
TEXT = {
    "uz": {
        "welcome": "👋 Assalomu alaykum!\n\n📊 CSV Data Analysis Bot\nTilni tanlang:",
        "menu": "Asosiy menyu 👇",
        "upload": "📁 CSV fayl yuboring (oddiy tahlil qilinadi)",
        "about": "🤖 Bot yaratuvchisi: Faizbek Abduvahidov\n📌 Bu bot CSV fayllarni oddiy tahlil qilish uchun yaratilgan.\nPortfolio loyiha."
    },
    "en": {
        "welcome": "👋 Hello!\n\n📊 CSV Data Analysis Bot\nChoose language:",
        "menu": "Main menu 👇",
        "upload": "📁 Please send a CSV file (simple analysis will be done)",
        "about": "🤖 Bot creator: Faizbek Abduvahidov\n📌 This bot is made for simple CSV file analysis.\nPortfolio project."
    }
}

# Til tanlash tugmalari
def lang_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🇺🇿 O‘zbek", callback_data="lang_uz"),
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")
        ]
    ])

# Menu tugmalari
def menu_keyboard(lang):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📁 Upload CSV", callback_data="upload")],
        [InlineKeyboardButton("ℹ️ About", callback_data="about")]
    ])

# /start komandasi
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        TEXT["uz"]["welcome"],
        reply_markup=lang_keyboard()
    )

# Buttonlar uchun callback
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = query.data

    if data.startswith("lang_"):
        lang = data.split("_")[1]
        user_lang[user_id] = lang
        await query.edit_message_text(
            TEXT[lang]["menu"],
            reply_markup=menu_keyboard(lang)
        )

    elif data == "upload":
        lang = user_lang.get(user_id, "uz")
        await query.edit_message_text(TEXT[lang]["upload"])

    elif data == "about":
        lang = user_lang.get(user_id, "uz")
        await query.edit_message_text(
            TEXT[lang]["about"],
            reply_markup=menu_keyboard(lang)
        )

# CSV fayl qabul qilish va sodda tahlil
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    lang = user_lang.get(user_id, "uz")
    
    file = await context.bot.get_file(update.message.document.file_id)
    file_content = await file.download_as_bytearray()
    
    try:
        f = StringIO(file_content.decode('utf-8'))
        reader = csv.reader(f)
        rows = list(reader)
        row_count = len(rows)
        col_count = len(rows[0]) if row_count > 0 else 0

        # Minimal va maksimal qiymat har bir ustun uchun
        analysis = ""
        for i in range(col_count):
            col_values = []
            for r in rows[1:]:  # header tashlab ketamiz
                try:
                    col_values.append(float(r[i]))
                except:
                    continue
            if col_values:
                analysis += f"Ustun {i+1}: min={min(col_values)}, max={max(col_values)}\n"
        
        if not analysis:
            analysis = "📌 Hech qanday raqamli ma'lumot topilmadi"

        response = f"📊 CSV tahlil natijasi:\nSatrlar soni: {row_count}\nUstunlar soni: {col_count}\n{analysis}"
        await update.message.reply_text(response)
    except Exception as e:
        await update.message.reply_text(f"❌ Xatolik yuz berdi: {str(e)}")

# Botni ishga tushirish
def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(CommandHandler("help", start))
    app.add_handler(MessageHandler(filters.Document.FileExtension("csv"), handle_document))
    print("🤖 Bot ishlayapti...")
    app.run_polling()

if __name__ == "__main__":
    main()
