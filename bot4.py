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

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📊 CSV fayl yuklash", callback_data='upload_csv')],
        [InlineKeyboardButton("ℹ️ Yordam", callback_data='help')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "Salom! CSV fayl tahlil qiluvchi botga xush kelibsiz!\n\n"
        "Faylni yuboring yoki pastdagi tugmalardan foydalaning.",
        reply_markup=reply_markup
    )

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

async def handle_csv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        # Faylni olish
        file = await update.message.document.get_file()
        
        # Faylni yuklash
        file_bytes = await file.download_as_bytearray()
        
        # Bytes ni string ga o'girish
        csv_content = file_bytes.decode('utf-8')
        
        # CSV ni tahlil qilish
        result = analyze_csv(csv_content)
        
        if 'error' in result:
            await update.message.reply_text(f"Xatolik: {result['error']}")
            return
        
        # Natijani formatlash
        info_text = f"""
📊 **Fayl Tahlili:**

📈 **Qatorlar soni:** {result['row_count']}
📉 **Ustunlar soni:** {result['col_count']}

📋 **Ustunlar nomlari:**
{', '.join(result['headers'])}

📊 **Birinchi 5 qator:**
"""
        
        # Birinchi 5 qatorni ko'rsatish
        for i, row in enumerate(result['first_5_rows']):
            info_text += f"Row {i+1}: {', '.join(row)}\n"
        
        # Ustun statistikasi
        info_text += "\n🔍 **Ustun statistikasi:**\n"
        for stat in result['column_stats']:
            info_text += f"• {stat['name']}: {stat['total']} qiymat, {stat['empty']} bo'sh\n"
        
        # Ma'lumotlarni yuborish
        await update.message.reply_text(info_text)
        
        # Qo'shimcha tugmalar
        keyboard = [
            [InlineKeyboardButton("📋 To'liq ma'lumot", callback_data='full_info')],
            [InlineKeyboardButton("📥 JSON formatida", callback_data='export_json')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "Qo'shimcha amallar:",
            reply_markup=reply_markup
        )
        
        # Natijani saqlash
        context.user_data['csv_result'] = result
        context.user_data['csv_content'] = csv_content
        
    except Exception as e:
        await update.message.reply_text(f"Xatolik yuz berdi: {str(e)}")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == 'upload_csv':
        await query.message.reply_text("CSV faylni yuboring...")
    
    elif query.data == 'help':
        await query.message.reply_text(
            "📚 **Yordam:**\n\n"
            "1. CSV faylni botga yuboring\n"
            "2. Bot sizga quyidagi ma'lumotlarni beradi:\n"
            "   - Qatorlar va ustunlar soni\n"
            "   - Ustunlar nomlari\n"
            "   - Birinchi 5 qator\n"
            "   - Har bir ustun statistikasi\n\n"
            "3. Qo'shimcha funksiyalar:\n"
            "   - To'liq ma'lumot\n"
            "   - JSON formatida yuklash"
        )
    
    elif query.data == 'full_info':
        if 'csv_result' in context.user_data:
            result = context.user_data['csv_result']
            
            # Batafsil ma'lumot
            full_info = f"""
📊 **Batafsil ma'lumot:**

📈 **Jami qatorlar:** {result['row_count']}
📉 **Jami ustunlar:** {result['col_count']}

📋 **Ustunlar ro'yxati:**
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

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f"Xatolik: {context.error}")
    await update.message.reply_text("Xatolik yuz berdi. Iltimos, qayta urinib ko'ring.")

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
