import os
import csv
import io
import json
import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler, ContextTypes
import logging

# Logging sozlash
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot token
BOT_TOKEN = "8556115912:AAFW8W3J_FAO3cfYbqUQi7aflYTX8SNGvNo"

# ===== TARJIMALAR LUG'ATI =====
TEXTS = {
    'uz': {
        'welcome': "🤖 Salom! CSV fayl tahlil qiluvchi botga xush kelibsiz!\n\n📊 Bot sizga CSV fayllarni tahlil qilishda yordam beradi.",
        'select_lang': "Iltimos, tilni tanlang:",
        'help_text': "📚 **Botdan foydalanish:**\n\n1. CSV faylni botga yuboring\n2. Bot sizga quyidagi ma'lumotlarni beradi:\n   - Qatorlar va ustunlar soni\n   - Ustunlar nomlari\n   - Birinchi 5 qator\n   - Statistik ma'lumotlar\n   - Bo'sh qiymatlar\n\n3. Qo'shimcha funksiyalar:\n   - To'liq ma'lumot\n   - Qidirish funksiyasi\n   - Turli formatlarda eksport\n   - Tahlil tarixi",
        'send_csv': "📁 CSV faylni yuboring yoki tanlang:",
        'file_analysis': "📊 **Fayl Tahlili:**",
        'row_count': "Qatorlar soni",
        'col_count': "Ustunlar soni",
        'column_names': "Ustunlar nomlari",
        'first_5_rows': "Birinchi 5 qator",
        'column_stats': "🔍 **Ustun statistikasi:**",
        'additional_actions': "📋 Qo'shimcha amallar:",
        'full_info': "📊 **Batafsil ma'lumot:**",
        'total_rows': "Jami qatorlar",
        'total_columns': "Jami ustunlar",
        'columns_list': "Ustunlar ro'yxati:",
        'error': "❌ Xatolik yuz berdi",
        'try_again': "Iltimos, qayta urinib ko'ring.",
        'choose_lang': "🌍 Tilni tanlang",
        'lang_set': "✅ Til o'zgartirildi!",
        'change_lang': "🌐 Tilni o'zgartirish",
        'upload_csv': "📤 CSV fayl yuklash",
        'help': "ℹ️ Yordam",
        'full_data': "📄 To'liq ma'lumot",
        'export_json': "📥 JSON formatida",
        'values': "qiymat",
        'empty': "bo'sh",
        'back': "⬅️ Ortga",
        'main_menu': "🏠 Bosh menyu",
        'search': "🔍 Qidirish",
        'history': "📜 Tarix",
        'about': "👨‍💻 Bot haqida",
        'developer': "👨‍💻 Bot yaratuvchisi",
        'stats': "📈 Statistika",
        'export': "📤 Eksport qilish",
        'filter': "🔎 Filter qo'llash",
        'view_all': "👁️ Barchasini ko'rish",
        'search_prompt': "Qidirish so'zini kiriting:",
        'search_results': "🔍 Qidirish natijalari:",
        'no_results': "Natija topilmadi",
        'history_title': "📜 So'nggi tahlillar:",
        'no_history': "Hali tahlil qilinmagan",
        'about_text': "🤖 **CSV Analyzer Bot**\n\n📊 CSV fayllarni tahlil qilish uchun professional bot\n\n✨ Funksiyalar:\n• CSV fayllarni tahlil qilish\n• Statistik ma'lumotlar\n• Qidirish va filter\n• Turli formatlarda eksport\n• Ko'p tilli qo'llab-quvvatlash",
        'developer_info': "👨‍💻 **Bot yaratuvchisi:**\n\n👤 **Ism:** Abduvohidov Fayzbek\n🎯 **Maqsad:** Data Analyst bo'lish\n📚 **Talaba:** 11-sinf (2008 yilda tug'ilgan)\n💡 **Loyiha:** CSV Analyzer Bot\n\n🌟 Kelajakda yirik data loyihalarini amalga oshirishni rejalashtiraman!",
        'stats_text': "📊 **Bot statistikasi:**\n\n👥 Foydalanuvchilar: {users}\n📁 Tahlil qilingan fayllar: {files}\n🕒 Ish vaqti: {uptime}\n🌐 Til: {lang}",
        'export_options': "📤 Eksport formatini tanlang:",
        'exported': "✅ Fayl muvaffaqiyatli yuklandi!",
        'filter_prompt': "Filter qilish uchun ustun va qiymat kiriting:\n\nNamuna: yosh>25",
        'filter_results': "🔎 Filter natijalari:",
        'view_all_text': "📄 **Barcha ma'lumotlar:**\n",
        'data_too_large': "⚠️ Ma'lumot juda katta. Faqat birinchi 50 qator ko'rsatilmoqda.",
        'processing': "⏳ Qayta ishlanmoqda...",
        'file_received': "✅ Fayl qabul qilindi! Tahlil qilinmoqda...",
        'select_option': "🛠️ Amalni tanlang:"
    },
    'ru': {
        'welcome': "🤖 Привет! Добро пожаловать в бот для анализа CSV файлов!\n\n📊 Бот поможет вам анализировать CSV файлы.",
        'select_lang': "Пожалуйста, выберите язык:",
        'help_text': "📚 **Использование бота:**\n\n1. Отправьте CSV файл боту\n2. Бот предоставит вам:\n   - Количество строк и столбцов\n   - Названия столбцов\n   - Первые 5 строк\n   - Статистику\n   - Пустые значения\n\n3. Дополнительные функции:\n   - Полная информация\n   - Поиск\n   - Экспорт в разных форматах\n   - История анализов",
        'send_csv': "📁 Отправьте CSV файл или выберите:",
        'file_analysis': "📊 **Анализ файла:**",
        'row_count': "Количество строк",
        'col_count': "Количество столбцов",
        'column_names': "Названия столбцов",
        'first_5_rows': "Первые 5 строк",
        'column_stats': "🔍 **Статистика столбцов:**",
        'additional_actions': "📋 Дополнительные действия:",
        'full_info': "📊 **Подробная информация:**",
        'total_rows': "Всего строк",
        'total_columns': "Всего столбцов",
        'columns_list': "Список столбцов:",
        'error': "❌ Произошла ошибка",
        'try_again': "Пожалуйста, попробуйте снова.",
        'choose_lang': "🌍 Выберите язык",
        'lang_set': "✅ Язык изменен!",
        'change_lang': "🌐 Изменить язык",
        'upload_csv': "📤 Загрузить CSV файл",
        'help': "ℹ️ Помощь",
        'full_data': "📄 Полная информация",
        'export_json': "📥 В формате JSON",
        'values': "значений",
        'empty': "пустых",
        'back': "⬅️ Назад",
        'main_menu': "🏠 Главное меню",
        'search': "🔍 Поиск",
        'history': "📜 История",
        'about': "👨‍💻 О боте",
        'developer': "👨‍💻 Разработчик",
        'stats': "📈 Статистика",
        'export': "📤 Экспорт",
        'filter': "🔎 Фильтр",
        'view_all': "👁️ Просмотреть все",
        'search_prompt': "Введите слово для поиска:",
        'search_results': "🔍 Результаты поиска:",
        'no_results': "Результаты не найдены",
        'history_title': "📜 Последние анализы:",
        'no_history': "Анализов еще нет",
        'about_text': "🤖 **CSV Analyzer Bot**\n\n📊 Профессиональный бот для анализа CSV файлов\n\n✨ Функции:\n• Анализ CSV файлов\n• Статистика\n• Поиск и фильтр\n• Экспорт в разных форматах\n• Поддержка нескольких языков",
        'developer_info': "👨‍💻 **Разработчик бота:**\n\n👤 **Имя:** Абдувохидов Файзбек\n🎯 **Цель:** Стать Data Analyst\n📚 **Студент:** 11 класс (родился в 2008)\n💡 **Проект:** CSV Analyzer Bot\n\n🌟 В будущем планирую реализовать крупные data проекты!",
        'stats_text': "📊 **Статистика бота:**\n\n👥 Пользователи: {users}\n📁 Проанализировано файлов: {files}\n🕒 Время работы: {uptime}\n🌐 Язык: {lang}",
        'export_options': "📤 Выберите формат экспорта:",
        'exported': "✅ Файл успешно загружен!",
        'filter_prompt': "Введите столбец и значение для фильтра:\n\nПример: возраст>25",
        'filter_results': "🔎 Результаты фильтра:",
        'view_all_text': "📄 **Все данные:**\n",
        'data_too_large': "⚠️ Данные слишком большие. Показаны только первые 50 строк.",
        'processing': "⏳ Обработка...",
        'file_received': "✅ Файл получен! Анализируется...",
        'select_option': "🛠️ Выберите действие:"
    },
    'en': {
        'welcome': "🤖 Hello! Welcome to CSV file analysis bot!\n\n📊 Bot will help you analyze CSV files.",
        'select_lang': "Please select language:",
        'help_text': "📚 **How to use:**\n\n1. Send CSV file to bot\n2. Bot will provide you with:\n   - Number of rows and columns\n   - Column names\n   - First 5 rows\n   - Statistics\n   - Empty values\n\n3. Additional functions:\n   - Full information\n   - Search\n   - Export in different formats\n   - Analysis history",
        'send_csv': "📁 Send CSV file or select:",
        'file_analysis': "📊 **File Analysis:**",
        'row_count': "Number of rows",
        'col_count': "Number of columns",
        'column_names': "Column names",
        'first_5_rows': "First 5 rows",
        'column_stats': "🔍 **Column Statistics:**",
        'additional_actions': "📋 Additional actions:",
        'full_info': "📊 **Detailed information:**",
        'total_rows': "Total rows",
        'total_columns': "Total columns",
        'columns_list': "Columns list:",
        'error': "❌ An error occurred",
        'try_again': "Please try again.",
        'choose_lang': "🌍 Select language",
        'lang_set': "✅ Language changed!",
        'change_lang': "🌐 Change language",
        'upload_csv': "📤 Upload CSV file",
        'help': "ℹ️ Help",
        'full_data': "📄 Full information",
        'export_json': "📥 In JSON format",
        'values': "values",
        'empty': "empty",
        'back': "⬅️ Back",
        'main_menu': "🏠 Main menu",
        'search': "🔍 Search",
        'history': "📜 History",
        'about': "👨‍💻 About",
        'developer': "👨‍💻 Developer",
        'stats': "📈 Statistics",
        'export': "📤 Export",
        'filter': "🔎 Filter",
        'view_all': "👁️ View all",
        'search_prompt': "Enter search word:",
        'search_results': "🔍 Search results:",
        'no_results': "No results found",
        'history_title': "📜 Recent analyses:",
        'no_history': "No analyses yet",
        'about_text': "🤖 **CSV Analyzer Bot**\n\n📊 Professional bot for CSV file analysis\n\n✨ Features:\n• CSV file analysis\n• Statistics\n• Search and filter\n• Export in different formats\n• Multi-language support",
        'developer_info': "👨‍💻 **Bot developer:**\n\n👤 **Name:** Abduvohidov Fayzbek\n🎯 **Goal:** Become a Data Analyst\n📚 **Student:** 11th grade (born 2008)\n💡 **Project:** CSV Analyzer Bot\n\n🌟 Planning to implement big data projects in the future!",
        'stats_text': "📊 **Bot statistics:**\n\n👥 Users: {users}\n📁 Files analyzed: {files}\n🕒 Uptime: {uptime}\n🌐 Language: {lang}",
        'export_options': "📤 Select export format:",
        'exported': "✅ File uploaded successfully!",
        'filter_prompt': "Enter column and value for filter:\n\nExample: age>25",
        'filter_results': "🔎 Filter results:",
        'view_all_text': "📄 **All data:**\n",
        'data_too_large': "⚠️ Data is too large. Showing only first 50 rows.",
        'processing': "⏳ Processing...",
        'file_received': "✅ File received! Analyzing...",
        'select_option': "🛠️ Select action:"
    }
}

def get_text(key, lang='uz'):
    """Tilga mos matnni qaytarish"""
    return TEXTS.get(lang, TEXTS['uz']).get(key, key)

# Global statistikalar
bot_stats = {
    'total_users': set(),
    'total_files': 0,
    'start_time': datetime.datetime.now(),
    'active_users': set()
}

def analyze_csv(csv_content):
    """CSV faylni tahlil qilish"""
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
        first_5 = rows[:6]
        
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
                    'has_numbers': len(numeric_values) > 0,
                    'min': min(numeric_values) if numeric_values else None,
                    'max': max(numeric_values) if numeric_values else None,
                    'avg': sum(numeric_values)/len(numeric_values) if numeric_values else None
                })
        
        return {
            'headers': headers,
            'row_count': row_count,
            'col_count': col_count,
            'first_5_rows': first_5,
            'column_stats': column_stats,
            'all_data': rows
        }
        
    except Exception as e:
        return {"error": str(e)}

def search_in_csv(data, search_term):
    """CSV ma'lumotlarida qidirish"""
    results = []
    search_term = search_term.lower()
    
    for i, row in enumerate(data['all_data']):
        for j, cell in enumerate(row):
            if search_term in str(cell).lower():
                results.append({
                    'row': i + 1,
                    'col': j + 1,
                    'value': cell,
                    'header': data['headers'][j] if j < len(data['headers']) else f'Column {j+1}'
                })
                if len(results) >= 50:  # Cheklash
                    break
        if len(results) >= 50:
            break
    
    return results

def filter_csv(data, filter_str):
    """CSV ma'lumotlarini filter qilish"""
    try:
        # Filter tahlili (oddiy: column=value yoki column>value)
        if '=' in filter_str:
            col, val = filter_str.split('=')
            col = col.strip()
            val = val.strip()
            col_index = data['headers'].index(col) if col in data['headers'] else -1
            
            if col_index == -1:
                return []
            
            results = []
            for i, row in enumerate(data['all_data'][1:], 1):  # Skip header
                if i < len(row) and str(row[col_index]).strip() == val:
                    results.append(row)
            
            return results
            
        elif '>' in filter_str:
            col, val = filter_str.split('>')
            col = col.strip()
            val = float(val.strip())
            col_index = data['headers'].index(col) if col in data['headers'] else -1
            
            if col_index == -1:
                return []
            
            results = []
            for i, row in enumerate(data['all_data'][1:], 1):
                if i < len(row):
                    try:
                        cell_val = float(row[col_index])
                        if cell_val > val:
                            results.append(row)
                    except:
                        pass
            
            return results
        
        elif '<' in filter_str:
            col, val = filter_str.split('<')
            col = col.strip()
            val = float(val.strip())
            col_index = data['headers'].index(col) if col in data['headers'] else -1
            
            if col_index == -1:
                return []
            
            results = []
            for i, row in enumerate(data['all_data'][1:], 1):
                if i < len(row):
                    try:
                        cell_val = float(row[col_index])
                        if cell_val < val:
                            results.append(row)
                    except:
                        pass
            
            return results
        
        return []
    except:
        return []

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    bot_stats['total_users'].add(user_id)
    bot_stats['active_users'].add(user_id)
    
    # Tilni o'rnatish
    if 'lang' not in context.user_data:
        context.user_data['lang'] = 'uz'
    
    lang = context.user_data['lang']
    
    await show_main_menu(update, context, lang)

async def show_main_menu(update, context, lang):
    """Asosiy menyuni ko'rsatish"""
    keyboard = [
        [InlineKeyboardButton(get_text('upload_csv', lang), callback_data='upload_csv')],
        [InlineKeyboardButton(get_text('history', lang), callback_data='history')],
        [InlineKeyboardButton(get_text('search', lang), callback_data='search')],
        [
            InlineKeyboardButton(get_text('stats', lang), callback_data='stats'),
            InlineKeyboardButton(get_text('about', lang), callback_data='about')
        ],
        [
            InlineKeyboardButton(get_text('developer', lang), callback_data='developer'),
            InlineKeyboardButton(get_text('change_lang', lang), callback_data='change_lang')
        ],
        [InlineKeyboardButton(get_text('help', lang), callback_data='help')]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.message.reply_text(
            get_text('select_option', lang),
            reply_markup=reply_markup
        )
    else:
        await update.message.reply_text(
            get_text('welcome', lang),
            reply_markup=reply_markup
        )

async def handle_csv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        lang = context.user_data.get('lang', 'uz')
        
        # Yuklash xabari
        await update.message.reply_text(get_text('processing', lang))
        
        # Faylni olish
        file = await update.message.document.get_file()
        file_bytes = await file.download_as_bytearray()
        csv_content = file_bytes.decode('utf-8')
        
        # Statistikani yangilash
        bot_stats['total_files'] += 1
        
        # CSV ni tahlil qilish
        result = analyze_csv(csv_content)
        
        if 'error' in result:
            await update.message.reply_text(f"{get_text('error', lang)}: {result['error']}")
            return
        
        # Tarixga saqlash
        if 'history' not in context.user_data:
            context.user_data['history'] = []
        
        history_item = {
            'filename': update.message.document.file_name,
            'timestamp': datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            'rows': result['row_count'],
            'cols': result['col_count']
        }
        context.user_data['history'].append(history_item)
        
        # Faqat oxirgi 10 ta saqlash
        if len(context.user_data['history']) > 10:
            context.user_data['history'] = context.user_data['history'][-10:]
        
        # Natijani saqlash
        context.user_data['last_csv'] = result
        context.user_data['csv_content'] = csv_content
        
        # Tahlil natijalarini ko'rsatish
        await show_analysis_results(update, context, result, lang)
        
    except Exception as e:
        lang = context.user_data.get('lang', 'uz')
        await update.message.reply_text(f"{get_text('error', lang)}: {str(e)}")

async def show_analysis_results(update, context, result, lang):
    """Tahlil natijalarini ko'rsatish"""
    info_text = f"""
{get_text('file_analysis', lang)}

📈 **{get_text('row_count', lang)}:** {result['row_count']:,}
📉 **{get_text('col_count', lang)}:** {result['col_count']}

📋 **{get_text('column_names', lang)}:**
{', '.join(result['headers'])}

📊 **{get_text('first_5_rows', lang)}:**
"""
    
    # Birinchi 5 qatorni ko'rsatish
    for i, row in enumerate(result['first_5_rows']):
        info_text += f"Row {i+1}: {', '.join(row[:5])}" + ("..." if len(row) > 5 else "") + "\n"
    
    # Ustun statistikasi
    info_text += f"\n{get_text('column_stat', lang)}\n"
    for stat in result['column_stats'][:10]:  # Faqat birinchi 10 ta
        info_text += f"• {stat['name']}: {stat['total']} {get_text('values', lang)}, {stat['empty']} {get_text('empty', lang)}"
        if stat['min'] is not None:
            info_text += f", min: {stat['min']:.2f}, max: {stat['max']:.2f}, avg: {stat['avg']:.2f}"
        info_text += "\n"
    
    if len(result['column_stats']) > 10:
        info_text += f"... va yana {len(result['column_stats']) - 10} ustun\n"
    
    await update.message.reply_text(info_text)
    
    # Amallar tugmalari
    await show_file_actions(update, context, lang)

async def show_file_actions(update, context, lang):
    """Fayl amallari tugmalari"""
    keyboard = [
        [
            InlineKeyboardButton(get_text('view_all', lang), callback_data='view_all'),
            InlineKeyboardButton(get_text('search', lang), callback_data='search_in_file')
        ],
        [
            InlineKeyboardButton(get_text('filter', lang), callback_data='filter'),
            InlineKeyboardButton(get_text('export', lang), callback_data='export')
        ],
        [
            InlineKeyboardButton(get_text('full_data', lang), callback_data='full_info'),
            InlineKeyboardButton(get_text('stats', lang), callback_data='file_stats')
        ],
        [InlineKeyboardButton(get_text('back', lang), callback_data='main_menu')]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        get_text('additional_actions', lang),
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    lang = context.user_data.get('lang', 'uz')
    
    if query.data == 'main_menu':
        await show_main_menu(update, context, lang)
    
    elif query.data == 'upload_csv':
        await query.message.reply_text(get_text('send_csv', lang))
    
    elif query.data == 'history':
        await show_history(query, context, lang)
    
    elif query.data == 'search':
        await query.message.reply_text(get_text('search_prompt', lang))
        context.user_data['waiting_for_search'] = True
    
    elif query.data == 'search_in_file':
        if 'last_csv' in context.user_data:
            await query.message.reply_text(get_text('search_prompt', lang))
            context.user_data['waiting_for_search_in_file'] = True
        else:
            await query.message.reply_text(f"❌ {get_text('error', lang)}: Avval CSV fayl yuklang")
    
    elif query.data == 'filter':
        if 'last_csv' in context.user_data:
            await query.message.reply_text(get_text('filter_prompt', lang))
            context.user_data['waiting_for_filter'] = True
        else:
            await query.message.reply_text(f"❌ {get_text('error', lang)}: Avval CSV fayl yuklang")
    
    elif query.data == 'view_all':
        if 'last_csv' in context.user_data:
            await view_all_data(query, context.user_data['last_csv'], lang)
        else:
            await query.message.reply_text(f"❌ {get_text('error', lang)}: Avval CSV fayl yuklang")
    
    elif query.data == 'export':
        await show_export_options(query, lang)
    
    elif query.data == 'full_info':
        if 'last_csv' in context.user_data:
            await show_full_info(query, context.user_data['last_csv'], lang)
        else:
            await query.message.reply_text(f"❌ {get_text('error', lang)}: Avval CSV fayl yuklang")
    
    elif query.data == 'file_stats':
        if 'last_csv' in context.user_data:
            await show_file_stats(query, context.user_data['last_csv'], lang)
        else:
            await query.message.reply_text(f"❌ {get_text('error', lang)}: Avval CSV fayl yuklang")
    
    elif query.data == 'stats':
        await show_bot_stats(query, lang)
    
    elif query.data == 'about':
        await query.message.reply_text(get_text('about_text', lang))
    
    elif query.data == 'developer':
        await query.message.reply_text(get_text('developer_info', lang))
    
    elif query.data == 'help':
        await query.message.reply_text(get_text('help_text', lang), parse_mode='Markdown')
    
    elif query.data == 'change_lang':
        await show_language_selection(query, lang)
    
    elif query.data.startswith('lang_'):
        new_lang = query.data.split('_')[1]
        context.user_data['lang'] = new_lang
        await query.message.reply_text(get_text('lang_set', new_lang))
        await show_main_menu(update, context, new_lang)
    
    elif query.data == 'export_json':
        if 'csv_content' in context.user_data:
            await export_as_json(query, context.user_data['csv_content'], lang)
        else:
            await query.message.reply_text(f"❌ {get_text('error', lang)}: Avval CSV fayl yuklang")
    
    elif query.data == 'export_csv':
        if 'csv_content' in context.user_data:
            await export_as_csv(query, context.user_data['csv_content'], lang)
        else:
            await query.message.reply_text(f"❌ {get_text('error', lang)}: Avval CSV fayl yuklang")

async def show_history(query, context, lang):
    """Tarixni ko'rsatish"""
    if 'history' not in context.user_data or not context.user_data['history']:
        await query.message.reply_text(get_text('no_history', lang))
        return
    
    history_text = f"{get_text('history_title', lang)}\n\n"
    
    for i, item in enumerate(reversed(context.user_data['history']), 1):
        history_text += f"{i}. **{item['filename']}**\n"
        history_text += f"   📅 {item['timestamp']}\n"
        history_text += f"   📊 {item['rows']} qator, {item['cols']} ustun\n\n"
    
    await query.message.reply_text(history_text, parse_mode='Markdown')

async def view_all_data(query, data, lang):
    """Barcha ma'lumotlarni ko'rsatish"""
    all_text = get_text('view_all_text', lang)
    
    # Agar ma'lumot juda ko'p bo'lsa, cheklash
    max_rows = 50
    rows_to_show = data['all_data'][:max_rows + 1]
    
    if len(data['all_data']) > max_rows:
        all_text += get_text('data_too_large', lang) + "\n\n"
    
    for i, row in enumerate(rows_to_show):
        all_text += f"{i+1}. {', '.join(row)}\n"
        if i >= 20:  # Bir xabarda 20 ta qator
            await query.message.reply_text(all_text)
            all_text = ""
    
    if all_text.strip():
        await query.message.reply_text(all_text)

async def show_full_info(query, data, lang):
    """To'liq ma'lumotni ko'rsatish"""
    full_info = f"""
{get_text('full_info', lang)}

📈 **{get_text('total_rows', lang)}:** {data['row_count']:,}
📉 **{get_text('total_columns', lang)}:** {data['col_count']}

📋 **{get_text('columns_list', lang)}**
"""
    for i, header in enumerate(data['headers']):
        stats = data['column_stats'][i]
        full_info += f"{i+1}. **{header}**\n"
        full_info += f"   - {stats['total']} {get_text('values', lang)}\n"
        full_info += f"   - {stats['empty']} {get_text('empty', lang)}\n"
        if stats['numeric_count'] > 0:
            full_info += f"   - {stats['numeric_count']} raqamli qiymat\n"
            full_info += f"   - Min: {stats['min']:.2f}, Max: {stats['max']:.2f}, O'rtacha: {stats['avg']:.2f}\n"
    
    await query.message.reply_text(full_info, parse_mode='Markdown')

async def show_file_stats(query, data, lang):
    """Fayl statistikasini ko'rsatish"""
    total_cells = data['row_count'] * data['col_count']
    empty_cells = sum(stat['empty'] for stat in data['column_stats'])
    numeric_cells = sum(stat['numeric_count'] for stat in data['column_stats'])
    
    stats_text = f"""
📈 **Fayl statistikasi:**

📊 Umumiy kataklar: {total_cells:,}
📊 To'ldirilgan: {total_cells - empty_cells:,}
📊 Bo'sh: {empty_cells:,}
📊 Raqamli: {numeric_cells:,}
📊 Matnli: {total_cells - empty_cells - numeric_cells:,}

📈 Ustunlar bo'yicha:
"""
    for stat in data['column_stats'][:15]:  # Faqat birinchi 15 ta
        stats_text += f"• {stat['name']}: {stat['total']} qiymat"
        if stat['empty'] > 0:
            stats_text += f", {stat['empty']} bo'sh"
        if stat['numeric_count'] > 0:
            stats_text += f", {stat['numeric_count']} raqam"
        stats_text += "\n"
    
    await query.message.reply_text(stats_text)

async def show_bot_stats(query, lang):
    """Bot statistikasini ko'rsatish"""
    uptime = datetime.datetime.now() - bot_stats['start_time']
    hours, remainder = divmod(int(uptime.total_seconds()), 3600)
    minutes, seconds = divmod(remainder, 60)
    uptime_str = f"{hours}:{minutes:02d}:{seconds:02d}"
    
    stats_text = get_text('stats_text', lang).format(
        users=len(bot_stats['total_users']),
        files=bot_stats['total_files'],
        uptime=uptime_str,
        lang=get_text(lang, lang).upper()
    )
    
    await query.message.reply_text(stats_text)

async def show_language_selection(query, lang):
    """Til tanlash menyusi"""
    keyboard = [
        [InlineKeyboardButton("🇺🇿 O'zbek", callback_data='lang_uz'),
         InlineKeyboardButton("🇷🇺 Русский", callback_data='lang_ru'),
         InlineKeyboardButton("🇺🇸 English", callback_data='lang_en')],
        [InlineKeyboardButton(get_text('back', lang), callback_data='main_menu')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.reply_text(
        get_text('choose_lang', lang),
        reply_markup=reply_markup
    )

async def show_export_options(query, lang):
    """Eksport formatlarini ko'rsatish"""
    keyboard = [
        [InlineKeyboardButton("📁 JSON formatida", callback_data='export_json')],
        [InlineKeyboardButton("📊 CSV formatida", callback_data='export_csv')],
        [InlineKeyboardButton(get_text('back', lang), callback_data='main_menu')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.reply_text(
        get_text('export_options', lang),
        reply_markup=reply_markup
    )

async def export_as_json(query, content, lang):
    """JSON formatida eksport qilish"""
    try:
        # CSV ni JSON ga o'girish
        csv_file = io.StringIO(content)
        reader = csv.DictReader(csv_file)
        data = list(reader)
        
        # Faylga yozish
        with open('export.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        # Faylni yuborish
        await query.message.reply_document(
            document=open('export.json', 'rb'),
            filename='data_export.json',
            caption=get_text('exported', lang)
        )
    except Exception as e:
        await query.message.reply_text(f"{get_text('error', lang)}: {str(e)}")

async def export_as_csv(query, content, lang):
    """CSV formatida eksport qilish (asl nusxasini qaytarish)"""
    try:
        # Faylga yozish
        with open('export.csv', 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Faylni yuborish
        await query.message.reply_document(
            document=open('export.csv', 'rb'),
            filename='data_export.csv',
            caption=get_text('exported', lang)
        )
    except Exception as e:
        await query.message.reply_text(f"{get_text('error', lang)}: {str(e)}")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Matnli habarlarni qayta ishlash"""
    text = update.message.text
    lang = context.user_data.get('lang', 'uz')
    
    if context.user_data.get('waiting_for_search', False):
        # Umumiy qidiruv
        context.user_data['waiting_for_search'] = False
        await update.message.reply_text(f"🔍 Qidiruv natijalari '{text}' uchun:\n\nKechirasiz, bu funksiya hozircha faqat yuklangan CSV fayl ichida qidirish uchun ishlaydi. Avval CSV fayl yuklang va 'Fayl ichida qidirish' tugmasini bosing.")
    
    elif context.user_data.get('waiting_for_search_in_file', False):
        # Fayl ichida qidiruv
        context.user_data['waiting_for_search_in_file'] = False
        if 'last_csv' in context.user_data:
            results = search_in_csv(context.user_data['last_csv'], text)
            if results:
                results_text = f"{get_text('search_results', lang)} '{text}'\n\n"
                for i, result in enumerate(results[:20]):  # Faqat birinchi 20 ta
                    results_text += f"{i+1}. Qator {result['row']}, Ustun '{result['header']}': {result['value']}\n"
                
                if len(results) > 20:
                    results_text += f"\n... va yana {len(results) - 20} natija"
                
                await update.message.reply_text(results_text)
            else:
                await update.message.reply_text(get_text('no_results', lang))
        else:
            await update.message.reply_text(f"❌ {get_text('error', lang)}: Avval CSV fayl yuklang")
    
    elif context.user_data.get('waiting_for_filter', False):
        # Filter qo'llash
        context.user_data['waiting_for_filter'] = False
        if 'last_csv' in context.user_data:
            results = filter_csv(context.user_data['last_csv'], text)
            if results:
                results_text = f"{get_text('filter_results', lang)}\n\n"
                for i, row in enumerate(results[:15]):  # Faqat birinchi 15 ta
                    results_text += f"{i+1}. {', '.join(row)}\n"
                
                if len(results) > 15:
                    results_text += f"\n... va yana {len(results) - 15} natija"
                
                await update.message.reply_text(results_text)
            else:
                await update.message.reply_text(get_text('no_results', lang))
        else:
            await update.message.reply_text(f"❌ {get_text('error', lang)}: Avval CSV fayl yuklang")
    
    else:
        # Boshqa matnlar uchun
        await update.message.reply_text(get_text('send_csv', lang))

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xatoliklar bilan ishlash"""
    logger.error(f"Xatolik: {context.error}")
    
    lang = context.user_data.get('lang', 'uz') if update and update.message else 'uz'
    
    if update and update.message:
        await update.message.reply_text(f"{get_text('error', lang)}: {get_text('try_again', lang)}")

def main():
    """Asosiy dastur"""
    # Botni yaratish
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Handlerlar
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.Document.FileExtension("csv"), handle_csv))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_error_handler(error_handler)
    
    # Botni ishga tushirish
    print("🤖 CSV Analyzer Bot ishga tushdi...")
    print(f"👤 Developer: Abduvohidov Fayzbek")
    print(f"🎯 Goal: Future Data Analyst")
    print(f"📅 Year: 2008 | Class: 11")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
