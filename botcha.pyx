#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CSV File Analyzer Telegram Bot
Creator: Abduvohidov Fayzbek (@justuser08)
"""

import logging
import csv
import os
import io
import statistics
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from collections import Counter
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    ConversationHandler,
    filters
)

# ========== CONFIGURATION ==========
BOT_TOKEN = "8556115912:AAFW8W3J_FAO3cfYbqUQi7aflYTX8SNGvNo"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB limit
ALLOWED_EXTENSIONS = {'.csv'}

# States
MAIN_MENU, ANALYZING, VIEWING_RESULTS = range(3)

# ========== LOGGING SETUP ==========
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ========== CSV ANALYZER CLASS ==========
class CSVAnalyzer:
    """Handles CSV file analysis without pandas"""
    
    @staticmethod
    def read_csv(file_content: bytes) -> List[List[str]]:
        """Read CSV file from bytes"""
        try:
            # Try different encodings
            for encoding in ['utf-8', 'latin-1', 'cp1252']:
                try:
                    content = file_content.decode(encoding)
                    break
                except UnicodeDecodeError:
                    continue
            
            # Parse CSV
            rows = []
            reader = csv.reader(io.StringIO(content))
            for row in reader:
                rows.append(row)
            return rows
        except Exception as e:
            raise Exception(f"Error reading CSV: {str(e)}")
    
    @staticmethod
    def analyze_csv(rows: List[List[str]]) -> Dict:
        """Analyze CSV data and generate insights"""
        if not rows:
            return {"error": "Empty CSV file"}
        
        analysis = {
            "file_info": {},
            "column_analysis": [],
            "summary": {},
            "data_quality": {},
            "insights": []
        }
        
        # Basic file info
        analysis["file_info"]["rows"] = len(rows)
        analysis["file_info"]["columns"] = len(rows[0]) if rows else 0
        analysis["file_info"]["headers"] = rows[0] if rows else []
        
        # Column analysis
        headers = rows[0]
        data_rows = rows[1:] if len(rows) > 1 else []
        
        for col_idx, header in enumerate(headers):
            col_analysis = {
                "name": header.strip(),
                "index": col_idx,
                "type": "unknown",
                "stats": {}
            }
            
            # Collect column values
            col_values = []
            for row in data_rows:
                if col_idx < len(row):
                    value = row[col_idx].strip()
                    if value:
                        col_values.append(value)
            
            if not col_values:
                col_analysis["type"] = "empty"
                analysis["column_analysis"].append(col_analysis)
                continue
            
            # Try to determine data type
            numeric_count = 0
            date_count = 0
            for val in col_values:
                # Check if numeric
                try:
                    float(val.replace(',', ''))
                    numeric_count += 1
                except:
                    pass
                
                # Check if date (basic check)
                date_formats = ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%Y.%m.%d']
                for fmt in date_formats:
                    try:
                        datetime.strptime(val, fmt)
                        date_count += 1
                        break
                    except:
                        continue
            
            total_values = len(col_values)
            if numeric_count / total_values > 0.7:
                col_analysis["type"] = "numeric"
                # Calculate numeric statistics
                numeric_vals = []
                for val in col_values:
                    try:
                        numeric_vals.append(float(val.replace(',', '')))
                    except:
                        continue
                
                if numeric_vals:
                    col_analysis["stats"]["count"] = len(numeric_vals)
                    col_analysis["stats"]["mean"] = round(statistics.mean(numeric_vals), 2)
                    col_analysis["stats"]["min"] = min(numeric_vals)
                    col_analysis["stats"]["max"] = max(numeric_vals)
                    if len(numeric_vals) > 1:
                        col_analysis["stats"]["stdev"] = round(statistics.stdev(numeric_vals), 2)
                    
            elif date_count / total_values > 0.5:
                col_analysis["type"] = "date"
            else:
                col_analysis["type"] = "text"
                # Text statistics
                col_analysis["stats"]["unique_count"] = len(set(col_values))
                col_analysis["stats"]["most_common"] = Counter(col_values).most_common(3)
            
            col_analysis["stats"]["non_empty"] = len(col_values)
            col_analysis["stats"]["empty_percentage"] = round((1 - len(col_values)/len(data_rows)) * 100, 2) if data_rows else 0
            
            analysis["column_analysis"].append(col_analysis)
        
        # Generate summary
        analysis["summary"]["total_cells"] = analysis["file_info"]["rows"] * analysis["file_info"]["columns"]
        analysis["summary"]["data_cells"] = sum(col["stats"]["non_empty"] for col in analysis["column_analysis"])
        analysis["summary"]["completeness"] = round((analysis["summary"]["data_cells"] / analysis["summary"]["total_cells"]) * 100, 2) if analysis["summary"]["total_cells"] > 0 else 0
        
        # Data quality issues
        quality_issues = []
        for col in analysis["column_analysis"]:
            if col["stats"]["empty_percentage"] > 30:
                quality_issues.append(f"Column '{col['name']}' has {col['stats']['empty_percentage']}% missing values")
        
        analysis["data_quality"]["issues"] = quality_issues
        analysis["data_quality"]["score"] = 100 - len(quality_issues) * 10
        if analysis["data_quality"]["score"] < 0:
            analysis["data_quality"]["score"] = 0
        
        # Generate insights
        insights = []
        
        # Insight 1: File size
        insights.append(f"📊 File contains {analysis['file_info']['rows']} rows and {analysis['file_info']['columns']} columns")
        
        # Insight 2: Data completeness
        insights.append(f"✅ Data completeness: {analysis['summary']['completeness']}%")
        
        # Insight 3: Column types distribution
        type_counter = Counter(col["type"] for col in analysis["column_analysis"])
        type_insight = "Column types: " + ", ".join(f"{count} {typ}" for typ, count in type_counter.items())
        insights.append(type_insight)
        
        # Insight 4: Numeric columns stats
        numeric_cols = [col for col in analysis["column_analysis"] if col["type"] == "numeric"]
        if numeric_cols:
            insights.append("💰 Numeric columns found:")
            for col in numeric_cols[:3]:  # Show first 3 numeric columns
                insights.append(f"  • {col['name']}: avg={col['stats'].get('mean', 'N/A')}, range={col['stats'].get('min', 'N/A')}-{col['stats'].get('max', 'N/A')}")
        
        # Insight 5: Data quality
        if quality_issues:
            insights.append(f"⚠️  Found {len(quality_issues)} data quality issue(s)")
        else:
            insights.append("🎉 Excellent data quality!")
        
        analysis["insights"] = insights
        
        return analysis

# ========== BOT INTERFACE CLASS ==========
class CSVAnalyzerBot:
    """Manages bot state and message cleanup"""
    
    def __init__(self):
        self.user_files = {}
        self.message_history = {}
    
    async def delete_previous_messages(self, user_id: int, context: ContextTypes.DEFAULT_TYPE):
        """Delete previous bot messages"""
        if user_id in self.message_history:
            for msg_id in self.message_history[user_id]:
                try:
                    await context.bot.delete_message(chat_id=user_id, message_id=msg_id)
                except:
                    pass
            self.message_history[user_id] = []
    
    async def track_message(self, user_id: int, message_id: int):
        """Track bot messages for cleanup"""
        if user_id not in self.message_history:
            self.message_history[user_id] = []
        self.message_history[user_id].append(message_id)
    
    def create_main_keyboard(self):
        """Create main menu keyboard"""
        keyboard = [
            [KeyboardButton("📁 Analyze CSV File")],
            [KeyboardButton("👤 Meet Creator"), KeyboardButton("ℹ️ About Bot")],
            [KeyboardButton("❓ Help"), KeyboardButton("🔄 View Last Analysis")]
        ]
        return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)
    
    def create_back_button(self):
        """Create back button"""
        keyboard = [[InlineKeyboardButton("🔙 Back to Main Menu", callback_data="back_main")]]
        return InlineKeyboardMarkup(keyboard)
    
    def create_analysis_options(self):
        """Create analysis options buttons"""
        keyboard = [
            [
                InlineKeyboardButton("📈 Summary", callback_data="view_summary"),
                InlineKeyboardButton("📊 Insights", callback_data="view_insights")
            ],
            [
                InlineKeyboardButton("🔍 Column Details", callback_data="view_columns"),
                InlineKeyboardButton("⚠️ Quality Check", callback_data="view_quality")
            ],
            [
                InlineKeyboardButton("📥 Download Sample", callback_data="download_sample"),
                InlineKeyboardButton("🔙 Main Menu", callback_data="back_main")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)

# ========== COMMAND HANDLERS ==========
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('csv_bot', CSVAnalyzerBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    welcome_text = """
🤖 *Welcome to CSV File Analyzer Bot!*

I can analyze your CSV files and provide:
• 📊 **Data Summary** - Basic statistics and overview
• 📈 **Key Insights** - Important findings from your data
• 🔍 **Column Analysis** - Detailed column information
• ✅ **Quality Check** - Identify data quality issues
• 📥 **Sample Data** - Extract sample rows

*How to use:*
1. Send me a CSV file
2. I'll analyze it automatically
3. Use buttons to explore different analysis views

*Ready to analyze your data?* Send me a CSV file or use the buttons below!
    """
    
    message = await update.message.reply_text(
        welcome_text,
        reply_markup=bot.create_main_keyboard(),
        parse_mode='Markdown'
    )
    
    await bot.track_message(user_id, message.message_id)
    context.bot_data['csv_bot'] = bot
    
    return MAIN_MENU

async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle about bot"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('csv_bot', CSVAnalyzerBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    about_text = """
ℹ️ *About This Bot*

*CSV File Analyzer Bot* v2.0

*Purpose:* Analyze CSV files without requiring Excel or complex software. Get instant insights about your data.

*Features:*
• Automatic CSV parsing and analysis
• Data quality assessment
• Statistical summaries
• Column type detection
• Insight generation
• Clean, professional interface

*Technical Details:*
• Built with Python's csv module (no pandas required)
• Handles files up to 10MB
• Supports multiple encodings
• Fast and efficient analysis

*Perfect for:* Students, researchers, data enthusiasts, and anyone working with CSV data!
    """
    
    message = await update.message.reply_text(
        about_text,
        reply_markup=bot.create_back_button(),
        parse_mode='Markdown'
    )
    
    await bot.track_message(user_id, message.message_id)
    return VIEWING_RESULTS

async def creator_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle creator info"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('csv_bot', CSVAnalyzerBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    creator_text = """
👤 *Meet the Creator*

*Name:* Abduvohidov Fayzbek
*Born:* 2008
*Telegram:* @justuser08

*Background:*
I've been passionate about programming since childhood. From my early years, I've been fascinated by how technology can transform data into insights.

*Current Focus:*
• Becoming a professional **Data Analyst**
• Mastering data visualization and machine learning
• Building practical tools for data analysis

*Future Vision:*
"My dream is to establish my own large-scale IT company and create a globally successful startup. This represents my first major achievement at an international level."

*About This Bot:*
This CSV analyzer is one of my projects to help people understand their data better. I believe in making data analysis accessible to everyone.

*Contact:* @justuser08
    """
    
    message = await update.message.reply_text(
        creator_text,
        reply_markup=bot.create_back_button(),
        parse_mode='Markdown'
    )
    
    await bot.track_message(user_id, message.message_id)
    return VIEWING_RESULTS

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle help command"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('csv_bot', CSVAnalyzerBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    help_text = """
❓ *Help & Instructions*

*Basic Usage:*
1. Send me a CSV file (up to 10MB)
2. Wait for automatic analysis
3. Use the analysis buttons to explore results

*Available Commands:*
/start - Start the bot and show main menu
/analyze - Analyze a CSV file
/about - Information about this bot
/creator - About the creator
/help - Show this help message
/sample - Get a sample CSV template

*File Requirements:*
• Format: CSV (Comma Separated Values)
• Max size: 10MB
• Encoding: UTF-8 recommended
• First row should be headers (column names)

*Analysis Features:*
• **Summary** - Basic file statistics
• **Insights** - Key findings from your data
• **Column Details** - Information about each column
• **Quality Check** - Data quality assessment
• **Sample Data** - View first few rows

*Tips:*
• Ensure your CSV uses commas as separators
• Column names in first row improve analysis
• Remove sensitive data before uploading
• Large files may take longer to analyze

*Need Help?* Contact @justuser08
    """
    
    message = await update.message.reply_text(
        help_text,
        reply_markup=bot.create_back_button(),
        parse_mode='Markdown'
    )
    
    await bot.track_message(user_id, message.message_id)
    return VIEWING_RESULTS

async def sample_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Provide sample CSV template"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('csv_bot', CSVAnalyzerBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    sample_csv = """Name,Age,City,Salary,JoinDate
John Doe,30,New York,75000,2023-01-15
Jane Smith,25,Los Angeles,65000,2023-02-20
Bob Johnson,35,Chicago,82000,2022-11-10
Alice Brown,28,Houston,58000,2023-03-05
Charlie Wilson,40,Miami,90000,2022-09-15
Diana Lee,32,Seattle,78000,2023-01-30
Ethan Moore,29,Boston,71000,2023-04-12
Fiona Clark,27,Denver,62000,2023-02-28"""
    
    # Send as a file
    sample_file = io.BytesIO(sample_csv.encode('utf-8'))
    sample_file.name = "sample_data.csv"
    
    message1 = await update.message.reply_text(
        "📥 *Sample CSV Template*\n\nHere's a sample CSV file you can use to test the bot:",
        parse_mode='Markdown'
    )
    
    message2 = await update.message.reply_document(
        document=sample_file,
        filename="sample_data.csv",
        caption="This sample contains: Name, Age, City, Salary, JoinDate\n\nUpload this or your own CSV file for analysis!"
    )
    
    await bot.track_message(user_id, message1.message_id)
    await bot.track_message(user_id, message2.message_id)
    
    return MAIN_MENU

# ========== FILE HANDLING ==========
async def handle_csv_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle incoming CSV files"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('csv_bot', CSVAnalyzerBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    document = update.message.document
    
    # Check file size
    if document.file_size > MAX_FILE_SIZE:
        message = await update.message.reply_text(
            f"⚠️ File too large. Maximum size is {MAX_FILE_SIZE/1024/1024}MB.",
            reply_markup=bot.create_main_keyboard()
        )
        await bot.track_message(user_id, message.message_id)
        return MAIN_MENU
    
    # Check file extension
    file_name = document.file_name.lower()
    if not any(file_name.endswith(ext) for ext in ALLOWED_EXTENSIONS):
        message = await update.message.reply_text(
            "⚠️ Please send a CSV file (.csv extension).",
            reply_markup=bot.create_main_keyboard()
        )
        await bot.track_message(user_id, message.message_id)
        return MAIN_MENU
    
    # Download file
    try:
        # Send processing message
        processing_msg = await update.message.reply_text(
            "⏳ *Downloading and analyzing your CSV file...*\n\nThis may take a moment depending on file size.",
            parse_mode='Markdown'
        )
        
        # Get file
        file = await context.bot.get_file(document.file_id)
        file_content = await file.download_as_bytearray()
        
        # Update processing message
        await processing_msg.edit_text(
            "🔍 *Analyzing CSV data...*\n\nReading file and calculating statistics...",
            parse_mode='Markdown'
        )
        
        # Analyze CSV
        analyzer = CSVAnalyzer()
        rows = analyzer.read_csv(file_content)
        
        await processing_msg.edit_text(
            "📊 *Generating insights...*\n\nAlmost done! Preparing your analysis...",
            parse_mode='Markdown'
        )
        
        analysis = analyzer.analyze_csv(rows)
        
        # Store analysis for this user
        bot.user_files[user_id] = {
            'analysis': analysis,
            'file_name': document.file_name,
            'timestamp': datetime.now()
        }
        
        # Delete processing message
        await context.bot.delete_message(chat_id=user_id, message_id=processing_msg.message_id)
        
        # Send success message with analysis options
        success_text = f"""
✅ *Analysis Complete!*

*File:* {document.file_name}
*Size:* {len(file_content)/1024:.1f} KB
*Analyzed:* {analysis['file_info']['rows']} rows × {analysis['file_info']['columns']} columns

*Quick Summary:*
• Data completeness: {analysis['summary']['completeness']}%
• Quality score: {analysis['data_quality']['score']}/100
• Column types: {', '.join(set(col['type'] for col in analysis['column_analysis']))}

*Select an analysis view below:*
        """
        
        message = await update.message.reply_text(
            success_text,
            reply_markup=bot.create_analysis_options(),
            parse_mode='Markdown'
        )
        
        await bot.track_message(user_id, message.message_id)
        
        return VIEWING_RESULTS
        
    except Exception as e:
        logger.error(f"Error processing CSV: {e}")
        
        # Delete processing message if it exists
        try:
            await context.bot.delete_message(chat_id=user_id, message_id=processing_msg.message_id)
        except:
            pass
        
        error_msg = await update.message.reply_text(
            f"❌ *Error analyzing file:* {str(e)}\n\nPlease ensure:\n1. File is a valid CSV\n2. Uses comma separators\n3. Isn't corrupted\n\nTry again or send /sample for a template.",
            reply_markup=bot.create_main_keyboard(),
            parse_mode='Markdown'
        )
        
        await bot.track_message(user_id, error_msg.message_id)
        return MAIN_MENU

# ========== ANALYSIS VIEW HANDLERS ==========
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle inline button callbacks"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    data = query.data
    bot = context.bot_data.get('csv_bot', CSVAnalyzerBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    if data == "back_main":
        # Return to main menu
        message = await query.edit_message_text(
            "📋 *Main Menu*\n\nSelect an option below or send a CSV file for analysis:",
            reply_markup=bot.create_main_keyboard(),
            parse_mode='Markdown'
        )
        return MAIN_MENU
    
    # Check if user has analysis data
    if user_id not in bot.user_files:
        message = await query.edit_message_text(
            "📭 *No analysis data found.*\n\nPlease send a CSV file first to analyze it.",
            reply_markup=bot.create_main_keyboard(),
            parse_mode='Markdown'
        )
        await bot.track_message(user_id, message.message_id)
        return MAIN_MENU
    
    analysis = bot.user_files[user_id]['analysis']
    file_name = bot.user_files[user_id]['file_name']
    
    response_text = ""
    
    if data == "view_summary":
        response_text = f"""
📈 *File Summary*

*File:* {file_name}
*Rows:* {analysis['file_info']['rows']}
*Columns:* {analysis['file_info']['columns']}
*Total Cells:* {analysis['summary']['total_cells']}
*Data Cells:* {analysis['summary']['data_cells']}
*Completeness:* {analysis['summary']['completeness']}%

*Columns ({analysis['file_info']['columns']}):*
{', '.join(analysis['file_info']['headers'][:8])}{'...' if len(analysis['file_info']['headers']) > 8 else ''}

*Data Quality Score:* {analysis['data_quality']['score']}/100
        """
    
    elif data == "view_insights":
        insights_text = "\n".join(analysis['insights'])
        response_text = f"""
🔍 *Key Insights*

{insights_text}

*Analysis completed successfully!*
        """
    
    elif data == "view_columns":
        columns_text = []
        for col in analysis['column_analysis'][:10]:  # Show first 10 columns
            col_text = f"• *{col['name']}* ({col['type']})"
            if col['stats']:
                if col['type'] == 'numeric':
                    col_text += f"\n  Avg: {col['stats'].get('mean', 'N/A')}, Range: {col['stats'].get('min', 'N/A')}-{col['stats'].get('max', 'N/A')}"
                col_text += f"\n  Non-empty: {col['stats']['non_empty']} ({100 - col['stats']['empty_percentage']}%)"
            columns_text.append(col_text)
        
        column_display = "\n\n".join(columns_text)
        
        if len(analysis['column_analysis']) > 10:
            column_display += f"\n\n... and {len(analysis['column_analysis']) - 10} more columns"
        
        response_text = f"""
📋 *Column Analysis*

{column_display}
        """
    
    elif data == "view_quality":
        if analysis['data_quality']['issues']:
            issues_text = "\n".join(f"⚠️  {issue}" for issue in analysis['data_quality']['issues'])
            response_text = f"""
✅ *Data Quality Check*

*Score:* {analysis['data_quality']['score']}/100

*Issues Found:*
{issues_text}

*Recommendations:*
1. Fill missing values where possible
2. Check data types for each column
3. Remove duplicate entries if any
        """
        else:
            response_text = """
🎉 *Excellent Data Quality!*

*Score:* 100/100

✅ No quality issues found
✅ Good data completeness
✅ Appropriate column types

Your data is ready for analysis!
        """
    
    elif data == "download_sample":
        # Create sample from first 5 rows
        if 'rows' in analysis:
            sample_text = "First 5 rows of your data:\n\n"
            # This is simplified - in real implementation, you'd extract actual rows
            response_text = """
📥 *Sample Data*

To download a sample of your data, please use:
1. Open original CSV in a text editor
2. Copy first 10-20 rows
3. Save as new file

Or analyze again with smaller sample.
            """
    
    # Send the response
    message = await query.edit_message_text(
        response_text,
        reply_markup=bot.create_analysis_options(),
        parse_mode='Markdown'
    )
    
    await bot.track_message(user_id, message.message_id)
    return VIEWING_RESULTS

# ========== TEXT MESSAGE HANDLER ==========
async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages from keyboard"""
    user_id = update.effective_user.id
    text = update.message.text
    bot = context.bot_data.get('csv_bot', CSVAnalyzerBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    if text == "📁 Analyze CSV File":
        message = await update.message.reply_text(
            "📁 *Ready for CSV Analysis*\n\nPlease send me a CSV file now. I'll analyze it and provide insights.\n\n*Requirements:*\n• CSV format\n• Up to 10MB\n• Comma separated\n• First row as headers recommended",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Cancel", callback_data="back_main")]]),
            parse_mode='Markdown'
        )
        await bot.track_message(user_id, message.message_id)
        return ANALYZING
    
    elif text == "👤 Meet Creator":
        return await creator_command(update, context)
    
    elif text == "ℹ️ About Bot":
        return await about_command(update, context)
    
    elif text == "❓ Help":
        return await help_command(update, context)
    
    elif text == "🔄 View Last Analysis":
        if user_id in bot.user_files:
            # Show last analysis options
            analysis = bot.user_files[user_id]['analysis']
            message = await update.message.reply_text(
                f"📊 *Last Analysis Found*\n\nFile: {bot.user_files[user_id]['file_name']}\n\nSelect an analysis view:",
                reply_markup=bot.create_analysis_options(),
                parse_mode='Markdown'
            )
            await bot.track_message(user_id, message.message_id)
            return VIEWING_RESULTS
        else:
            message = await update.message.reply_text(
                "📭 *No previous analysis found.*\n\nPlease send a CSV file first to analyze it.",
                reply_markup=bot.create_main_keyboard(),
                parse_mode='Markdown'
            )
            await bot.track_message(user_id, message.message_id)
            return MAIN_MENU
    
    else:
        # Default response
        message = await update.message.reply_text(
            "🤖 *CSV Analyzer Bot*\n\nPlease use the buttons below or send me a CSV file to analyze.\n\nNeed help? Tap ❓ Help",
            reply_markup=bot.create_main_keyboard(),
            parse_mode='Markdown'
        )
        await bot.track_message(user_id, message.message_id)
        return MAIN_MENU

# ========== ERROR HANDLER ==========
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log errors"""
    logger.error(f"Update {update} caused error {context.error}")
    
    # Try to notify user
    try:
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "❌ An error occurred. Please try again or use /start to restart.",
                reply_markup=ReplyKeyboardMarkup([[KeyboardButton("/start")]], resize_keyboard=True)
            )
    except:
        pass
    
    return ConversationHandler.END

# ========== MAIN FUNCTION ==========
def main():
    """Start the bot"""
    print("🤖 Starting CSV File Analyzer Bot...")
    print("👤 Creator: Abduvohidov Fayzbek (@justuser08)")
    print("🎯 Specialization: Future Data Analyst")
    print("🚀 Bot features: CSV analysis, insights, quality checking")
    print("⚡ Running on Termux without pandas requirement\n")
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Create conversation handler
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start_command)],
        states={
            MAIN_MENU: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message),
                MessageHandler(filters.Document.ALL, handle_csv_file),
                CallbackQueryHandler(button_callback),
                CommandHandler('sample', sample_command),
                CommandHandler('about', about_command),
                CommandHandler('creator', creator_command),
                CommandHandler('help', help_command),
            ],
            ANALYZING: [
                MessageHandler(filters.Document.ALL, handle_csv_file),
                CallbackQueryHandler(button_callback),
                CommandHandler('start', start_command),
            ],
            VIEWING_RESULTS: [
                CallbackQueryHandler(button_callback),
                CommandHandler('start', start_command),
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message),
            ]
        },
        fallbacks=[CommandHandler('start', start_command)],
        allow_reentry=True
    )
    
    # Add handlers
    application.add_handler(conv_handler)
    
    # Add direct command handlers
    application.add_handler(CommandHandler('about', about_command))
    application.add_handler(CommandHandler('creator', creator_command))
    application.add_handler(CommandHandler('help', help_command))
    application.add_handler(CommandHandler('sample', sample_command))
    
    # Add error handler
    application.add_error_handler(error_handler)
    
    # Initialize bot
    application.bot_data['csv_bot'] = CSVAnalyzerBot()
    
    # Run bot
    print("✅ Bot is running... Press Ctrl+C to stop")
    print("🔗 Open Telegram and search for your bot to start using it!")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
