import os
import csv
import io
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler, ContextTypes
import logging

# Logging sozlash
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot tokeningizni bu yerga yozing
BOT_TOKEN = "8246560991:AAEEgTr4MbGaWO6b9XOOBTsKAe8kDH6FP6c"

# ===== TARJIMALAR LUG'ATI =====
TEXTS = {
    'uz': {
        'welcome': "Salom! CSV fayl tahlil qiluvchi botga xush kelibsiz!",
        'select_lang': "Iltimos, tilni tanlang:",
        'help_text': "📚 **Yordam:**\n\n1. CSV faylni botga yuboring\n2. Bot sizga quyidagi ma'lumotlarni beradi:\n   - Qatorlar va ustunlar soni\n   - Ustunlar nomlari\n   - Birinchi 5 qator\n   - Har bir ustun statistikasi\n\n3. Qo'shimcha funksiyalar:\n   - To'liq ma'lumot\n   - JSON formatida yuklash",
        'send_csv': "CSV faylni yuboring...",
        'file_analysis': "📊 **Fayl Tahlili:**",
        'row_count': "Qatorlar soni",
        'col_count': "Ustunlar soni",
        'column_names': "Ustunlar nomlari",
        'first_5_rows': "Birinchi 5 qator",
        'column_stats': "🔍 **Ustun statistikasi:**",
        'additional_actions': "Qo'shimcha amallar:",
        'full_info': "📊 **Batafsil ma'lumot:**",
        'total_rows': "Jami qatorlar",
        'total_columns': "Jami ustunlar",
        'columns_list': "Ustunlar ro'yxati:",
        'error': "Xatolik yuz berdi",
        'try_again': "Iltimos, qayta urinib ko'ring.",
        'choose_lang': "Tilni tanlang / Выберите язык / Select language",
        'lang_set': "Til o'zgartirildi!",
        'change_lang': "🌐 Tilni o'zgartirish",
        'upload_csv': "📊 CSV fayl yuklash",
        'help': "ℹ️ Yordam",
        'full_data': "📥 To'liq ma'lumot",
        'export_json': "📥 JSON formatida",
        'values': "qiymat",
        'empty': "bo'sh"
    },
    'ru': {
        'welcome': "Привет! Добро пожаловать в бот для анализа CSV файлов!",
        'select_lang': "Пожалуйста, выберите язык:",
        'help_text': "📚 **Помощь:**\n\n1. Отправьте CSV файл боту\n2. Бот предоставит вам следующую информацию:\n   - Количество строк и столбцов\n   - Названия столбцов\n   - Первые 5 строк\n   - Статистика по каждому столбцу\n\n3. Дополнительные функции:\n   - Полная информация\n   - Загрузка в формате JSON",
        'send_csv': "Отправьте CSV файл...",
        'file_analysis': "📊 **Анализ файла:**",
        'row_count': "Количество строк",
        'col_count': "Количество столбцов",
        'column_names': "Названия столбцов",
        'first_5_rows': "Первые 5 строк",
        'column_stats': "🔍 **Статистика столбцов:**",
        'additional_actions': "Дополнительные действия:",
        'full_info': "📊 **Подробная информация:**",
        'total_rows': "Всего строк",
        'total_columns': "Всего столбцов",
        'columns_list': "Список столбцов:",
        'error': "Произошла ошибка",
        'try_again': "Пожалуйста, попробуйте снова.",
        'choose_lang': "Выберите язык",
        'lang_set': "Язык изменен!",
        'change_lang': "🌐 Изменить язык",
        'upload_csv': "📊 Загрузить CSV файл",
        'help': "ℹ️ Помощь",
        'full_data': "📥 Полная информация",
        'export_json': "📥 В формате JSON",
        'values': "значений",
        'empty': "пустых"
    },
    'en': {
        'welcome': "Hello! Welcome to CSV file analysis bot!",
        'select_lang': "Please select language:",
        'help_text': "📚 **Help:**\n\n1. Send CSV file to bot\n2. Bot will provide you with:\n   - Number of rows and columns\n   - Column names\n   - First 5 rows\n   - Statistics for each column\n\n3. Additional functions:\n   - Full information\n   - Download in JSON format",
        'send_csv': "Send CSV file...",
        'file_analysis': "📊 **File Analysis:**",
        'row_count': "Number of rows",
        'col_count': "Number of columns",
        'column_names': "Column names",
        'first_5_rows': "First 5 rows",
        'column_stats': "🔍 **Column Statistics:**",
        'additional_actions': "Additional actions:",
        'full_info': "📊 **Detailed information:**",
        'total_rows': "Total rows",
        'total_columns': "Total columns",
        'columns_list': "Columns list:",
        'error': "An error occurred",
        'try_again': "Please try again.",
        'choose_lang': "Select language",
        'lang_set': "Language changed!",
        'change_lang': "🌐 Change language",
        'upload_csv': "📊 Upload CSV file",
        'help': "ℹ️ Help",
        'full_data': "📥 Full information",
        'export_json': "📥 In JSON format",
        'values': "values",
        'empty': "empty"
    }
}

def get_text(key, lang='uz'):
    """Tilga mos matnni qaytarish"""
    return TEXTS.get(lang, TEXTS['uz']).get(key, key)

def analyze_csv(csv_content):
    """CSV faylni pandassiz tahlil qilish"""
    try:
        # CSV ni o'qish
        csv_file = io.StringIO(csv_content)
        reader = csv.reader(csv_file)
        rows = list(reader)
        
        if not rows:
            return {"error": "Fayl bo'sh"}
        
        # Asosiy ma'lumotlar
        headers = rows[0] if rows else []
        data_rows = rows[1:] if len(rows) > 1 else []
        
        # Statistik ma'lumotlar
        row_count = len(data_rows)
        col_count = len(headers)
        
        # Birinchi 5 qator
        first_5 = rows[:6]  # Sarlavha + 5 qator
        
        # Har bir ustun uchun ma'lumot
        column_stats = []
        if data_rows:
            for i in range(col_count):
                column_values = []
                for row in data_rows:
                    if i < len(row):
                        column_values.append(row[i])
                
                # Bo'sh qiymatlar soni
                empty_count = sum(1 for val in column_values if val.strip() == '')
                
                # Raqamli qiymatlar
                numeric_values = []
                for val in column_values:
                    try:
                        num = float(val)
                        numeric_values.append(num)
                    except:
                        pass
                
                column_stats.append({
                    'name': headers[i] if i < len(headers) else f'Column {i+1}',
                    'total': len(column_values),
                    'empty': empty_count,
                    'numeric_count': len(numeric_values),
                    'has_numbers': len(numeric_values) > 0
                })
        
        return {
            'headers': headers,
            'row_count': row_count,
            'col_count': col_count,
            'first_5_rows': first_5,
            'column_stats': column_stats
        }
        
    except Exception as e:
        return {"error": str(e)}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Tilni o'rnatish (default 'uz')
    if 'lang' not in context.user_data:
        context.user_data['lang'] = 'uz'
    
    lang = context.user_data['lang']
    
    # Til tanlash tugmalari
    lang_keyboard = [
        [InlineKeyboardButton("🇺🇿 O'zbek", callback_data='lang_uz'),
         InlineKeyboardButton("🇷🇺 Русский", callback_data='lang_ru'),
         InlineKeyboardButton("🇺🇸 English", callback_data='lang_en')]
    ]
    
    # Asosiy tugmalar
    keyboard = [
        [InlineKeyboardButton(get_text('upload_csv', lang), callback_data='upload_csv')],
        [InlineKeyboardButton(get_text('help', lang), callback_data='help')],
        [InlineKeyboardButton(get_text('change_lang', lang), callback_data='change_lang')]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    lang_markup = InlineKeyboardMarkup(lang_keyboard)
    
    # Xabar yuborish
    await update.message.reply_text(
        get_text('choose_lang', lang),
        reply_markup=lang_markup
    )
    
    await update.message.reply_text(
        get_text('welcome', lang),
        reply_markup=reply_markup
    )

async def handle_csv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        # Foydalanuvchi tilini olish
        lang = context.user_data.get('lang', 'uz')
        
        # Faylni olish
        file = await update.message.document.get_file()
        
        # Faylni yuklash
        file_bytes = await file.download_as_bytearray()
        
        # Bytes ni string ga o'girish
        csv_content = file_bytes.decode('utf-8')
        
        # CSV ni tahlil qilish
        result = analyze_csv(csv_content)
        
        if 'error' in result:
            await update.message.reply_text(f"{get_text('error', lang)}: {result['error']}")
            return
        
        # Natijani formatlash
        info_text = f"""
{get_text('file_analysis', lang)}

📈 **{get_text('row_count', lang)}:** {result['row_count']}
📉 **{get_text('col_count', lang)}:** {result['col_count']}

📋 **{get_text('column_names', lang)}:**
{', '.join(result['headers'])}

📊 **{get_text('first_5_rows', lang)}:**
"""
        
        # Birinchi 5 qatorni ko'rsatish
        for i, row in enumerate(result['first_5_rows']):
            info_text += f"Row {i+1}: {', '.join(row)}\n"
        
        # Ustun statistikasi
        info_text += f"\n{get_text('column_stats', lang)}\n"
        for stat in result['column_stats']:
            info_text += f"• {stat['name']}: {stat['total']} {get_text('values', lang)}, {stat['empty']} {get_text('empty', lang)}\n"
        
        # Ma'lumotlarni yuborish
        await update.message.reply_text(info_text)
        
        # Qo'shimcha tugmalar
        keyboard = [
            [InlineKeyboardButton(get_text('full_data', lang), callback_data='full_info')],
            [InlineKeyboardButton(get_text('export_json', lang), callback_data='export_json')],
            [InlineKeyboardButton(get_text('change_lang', lang), callback_data='change_lang')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            get_text('additional_actions', lang),
            reply_markup=reply_markup
        )
        
        # Natijani saqlash
        context.user_data['csv_result'] = result
        context.user_data['csv_content'] = csv_content
        
    except Exception as e:
        lang = context.user_data.get('lang', 'uz')
        await update.message.reply_text(f"{get_text('error', lang)}: {str(e)}")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    # Foydalanuvchi tilini olish
    lang = context.user_data.get('lang', 'uz')
    
    if query.data == 'upload_csv':
        await query.message.reply_text(get_text('send_csv', lang))
    
    elif query.data == 'help':
        await query.message.reply_text(get_text('help_text', lang))
    
    elif query.data == 'full_info':
        if 'csv_result' in context.user_data:
            result = context.user_data['csv_result']
            
            # Batafsil ma'lumot
            full_info = f"""
{get_text('full_info', lang)}

📈 **{get_text('total_rows', lang)}:** {result['row_count']}
📉 **{get_text('total_columns', lang)}:** {result['col_count']}

📋 **{get_text('columns_list', lang)}**
"""
            for i, header in enumerate(result['headers']):
                full_info += f"{i+1}. {header}\n"
            
            await query.message.reply_text(full_info)
    
    elif query.data == 'export_json':
        if 'csv_result' in context.user_data:
            result = context.user_data['csv_result']
            # JSON ga o'girish
            json_data = json.dumps(result, indent=2, ensure_ascii=False)
            
            # Fayl sifatida yuborish
            with open('result.json', 'w', encoding='utf-8') as f:
                f.write(json_data)
            
            await query.message.reply_document(
                document=open('result.json', 'rb'),
                filename='analysis_result.json'
            )
    
    elif query.data == 'change_lang':
        # Til tanlash tugmalari
        lang_keyboard = [
            [InlineKeyboardButton("🇺🇿 O'zbek", callback_data='lang_uz'),
             InlineKeyboardButton("🇷🇺 Русский", callback_data='lang_ru'),
             InlineKeyboardButton("🇺🇸 English", callback_data='lang_en')]
        ]
        reply_markup = InlineKeyboardMarkup(lang_keyboard)
        await query.message.reply_text(
            get_text('select_lang', lang),
            reply_markup=reply_markup
        )
    
    # Tilni o'zgartirish
    elif query.data.startswith('lang_'):
        new_lang = query.data.split('_')[1]  # lang_uz -> uz
        context.user_data['lang'] = new_lang
        
        # Asosiy tugmalarni yangi tilga moslashtirish
        keyboard = [
            [InlineKeyboardButton(get_text('upload_csv', new_lang), callback_data='upload_csv')],
            [InlineKeyboardButton(get_text('help', new_lang), callback_data='help')],
            [InlineKeyboardButton(get_text('change_lang', new_lang), callback_data='change_lang')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.message.reply_text(
            get_text('lang_set', new_lang),
            reply_markup=reply_markup
        )

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f"Xatolik: {context.error}")
    
    # Foydalanuvchi tilini olish
    lang = context.user_data.get('lang', 'uz') if update.message else 'uz'
    
    if update.message:
        await update.message.reply_text(f"{get_text('error', lang)}: {get_text('try_again', lang)}")

def main():
    # Botni yaratish
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Handlerlar
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.Document.FileExtension("csv"), handle_csv))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_error_handler(error_handler)
    
    # Botni ishga tushirish
    print("Bot ishga tushdi...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
