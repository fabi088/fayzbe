#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import requests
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

# ========== KONFIGURATSIYA ==========
BOT_TOKEN = "8556115912:AAFW8W3J_FAO3cfYbqUQi7aflYTX8SNGvNo"
PORTFOLIO_FILE = "portfolio_data.json"

# Holatlar (states)
MAIN_MENU, SUB_MENU = range(2)

# ========== LOGGING ==========
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ========== PORTFOLIO MA'LUMOTLARI ==========
class PortfolioData:
    @staticmethod
    def get_about():
        return """
🎓 **University Portfolio Bot**

Welcome to my comprehensive university portfolio!

**Features:**
• Academic projects and achievements
• Technical skills and expertise
• Professional experience
• Future goals and aspirations

This bot showcases my journey as a computer science student and my passion for technology and data analysis.
        """
    
    @staticmethod
    def get_creator():
        return """
👨‍💻 **Creator Information**

**Name:** Abduvohidov Fayzbek
**Born:** 2008
**Location:** Uzbekistan

**About Me:**
I have been passionate about programming since childhood. From my early years, I've been fascinated by how technology can solve real-world problems and create innovative solutions.

**Current Goals:**
1. Become a professional **Data Analyst**
2. Master machine learning and AI technologies
3. Build a strong portfolio of data-driven projects

**Future Vision:**
"My dream is to establish my own large-scale IT company and create a globally successful startup. This represents my first major achievement at an international level."

**Technical Interests:**
• Data Analysis & Visualization
• Machine Learning
• Web Development
• Database Management
• Business Intelligence

**Contact:** @fayzbek_dev
        """
    
    @staticmethod
    def get_help():
        return """
❓ **Help & Commands**

**Available Commands:**
/start - Start the bot and show main menu
/about - About this portfolio bot
/creator - Information about the creator
/help - Show this help message
/projects - View my projects
/skills - My technical skills
/education - Educational background
/contact - Contact information

**How to Use:**
1. Use the keyboard buttons or type commands
2. Navigate through menus using inline buttons
3. Each section has a 'Back' button to return
4. Previous messages are automatically cleared

**Bot Features:**
• Professional interface
• Fast response time
• Clean navigation
• No lags or delays
• Regular updates

For issues or suggestions, contact: @fayzbek_dev
        """
    
    @staticmethod
    def get_projects():
        return """
📂 **My Projects**

**1. University Management System**
- Full-stack web application for university administration
- Features: Student registration, course management, grade tracking
- Technologies: Python, Django, PostgreSQL, React

**2. Data Analysis Dashboard**
- Interactive dashboard for business analytics
- Real-time data visualization and reporting
- Technologies: Python, Pandas, Plotly, Streamlit

**3. Telegram Bot Ecosystem**
- Multiple bots for various purposes (education, productivity, entertainment)
- Features: Database integration, payment systems, admin panels
- Technologies: Python, python-telegram-bot, SQLite

**4. Machine Learning Models**
- Predictive models for various datasets
- Classification and regression problems
- Technologies: Scikit-learn, TensorFlow, PyTorch

**5. Mobile Applications**
- Cross-platform mobile apps for daily utilities
- Technologies: React Native, Firebase, REST APIs

*More projects are available on my GitHub*
        """
    
    @staticmethod
    def get_skills():
        return """
🛠️ **Technical Skills**

**Programming Languages:**
• Python (Advanced)
• JavaScript/TypeScript (Intermediate)
• SQL (Advanced)
• Java (Intermediate)
• C++ (Basic)

**Data Analysis & Visualization:**
• Pandas & NumPy
• Matplotlib & Seaborn
• Plotly & Dash
• Tableau (Basic)
• Excel (Advanced)

**Web Development:**
• HTML5, CSS3, JavaScript
• React.js
• Django & Flask
• REST APIs
• WebSockets

**Databases:**
• PostgreSQL
• MySQL
• SQLite
• MongoDB (Basic)

**Tools & Platforms:**
• Git & GitHub
• Docker (Basic)
• Linux/Unix
• Jupyter Notebook
• VS Code

**Soft Skills:**
• Problem Solving
• Team Collaboration
• Project Management
• Communication
• Time Management
        """
    
    @staticmethod
    def get_education():
        return """
🎒 **Educational Background**

**University:** 
- Currently pursuing Computer Science degree
- Expected graduation: 2026

**Courses Completed:**
1. Data Structures & Algorithms
2. Database Management Systems
3. Web Programming
4. Object-Oriented Programming
5. Mathematics for Computer Science
6. Statistics & Probability
7. Software Engineering
8. Operating Systems

**Certifications:**
• Python for Data Science (Coursera)
• Web Development Bootcamp (Udemy)
• SQL Masterclass (DataCamp)
• Machine Learning Fundamentals (edX)

**Academic Achievements:**
- Dean's List (3 semesters)
- University Programming Competition: 2nd Place
- Best Final Year Project Award
- Research Paper Publication in University Journal
        """
    
    @staticmethod
    def get_contact():
        return """
📞 **Contact Information**

**For Professional Inquiries:**
Email: fayzbek.dev@example.com
Telegram: @fayzbek_dev
LinkedIn: linkedin.com/in/fayzbek

**GitHub:** github.com/fayzbek
**Portfolio Website:** fayzbek-portfolio.netlify.app

**Availability:**
• Open to internship opportunities
• Available for freelance projects
• Interested in research collaborations
• Willing to mentor junior developers

**Response Time:** Within 24 hours
**Preferred Contact Method:** Telegram or Email
        """

# ========== BOT FUNCTIONS ==========
class PortfolioBot:
    def __init__(self):
        self.user_states = {}
        self.message_history = {}
    
    async def delete_previous_messages(self, user_id: int, context: ContextTypes.DEFAULT_TYPE):
        """Delete previous bot messages for the user"""
        if user_id in self.message_history:
            for msg_id in self.message_history[user_id]:
                try:
                    await context.bot.delete_message(chat_id=user_id, message_id=msg_id)
                except Exception as e:
                    logger.warning(f"Could not delete message: {e}")
            self.message_history[user_id] = []
    
    async def track_message(self, user_id: int, message_id: int):
        """Track bot messages for cleanup"""
        if user_id not in self.message_history:
            self.message_history[user_id] = []
        self.message_history[user_id].append(message_id)
    
    def create_main_keyboard(self):
        """Create main menu keyboard"""
        keyboard = [
            [KeyboardButton("📊 About Portfolio")],
            [KeyboardButton("👨‍💻 Creator Info")],
            [KeyboardButton("❓ Help & Commands")],
            [KeyboardButton("📂 My Projects"), KeyboardButton("🛠️ My Skills")],
            [KeyboardButton("🎒 Education"), KeyboardButton("📞 Contact")]
        ]
        return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    def create_back_button(self):
        """Create back button inline keyboard"""
        keyboard = [[InlineKeyboardButton("🔙 Back to Main Menu", callback_data="back_main")]]
        return InlineKeyboardMarkup(keyboard)

# ========== COMMAND HANDLERS ==========
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('portfolio_bot', PortfolioBot())
    
    # Delete previous messages
    await bot.delete_previous_messages(user_id, context)
    
    # Welcome message
    welcome_text = """
🌟 **Welcome to My University Portfolio Bot!** 🌟

Hello! I'm Abduvohidov Fayzbek, and this bot showcases my university portfolio, skills, projects, and aspirations.

Use the buttons below to navigate through different sections of my portfolio.
    """
    
    message = await update.message.reply_text(
        welcome_text,
        reply_markup=bot.create_main_keyboard(),
        parse_mode='Markdown'
    )
    
    # Track this message
    await bot.track_message(user_id, message.message_id)
    
    # Store bot instance
    context.bot_data['portfolio_bot'] = bot
    return MAIN_MENU

async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle about section"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('portfolio_bot', PortfolioBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    message = await update.message.reply_text(
        PortfolioData.get_about(),
        reply_markup=bot.create_back_button(),
        parse_mode='Markdown'
    )
    
    await bot.track_message(user_id, message.message_id)
    return SUB_MENU

async def creator_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle creator info"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('portfolio_bot', PortfolioBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    message = await update.message.reply_text(
        PortfolioData.get_creator(),
        reply_markup=bot.create_back_button(),
        parse_mode='Markdown'
    )
    
    await bot.track_message(user_id, message.message_id)
    return SUB_MENU

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle help command"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('portfolio_bot', PortfolioBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    message = await update.message.reply_text(
        PortfolioData.get_help(),
        reply_markup=bot.create_back_button(),
        parse_mode='Markdown'
    )
    
    await bot.track_message(user_id, message.message_id)
    return SUB_MENU

async def projects_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle projects section"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('portfolio_bot', PortfolioBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    message = await update.message.reply_text(
        PortfolioData.get_projects(),
        reply_markup=bot.create_back_button(),
        parse_mode='Markdown'
    )
    
    await bot.track_message(user_id, message.message_id)
    return SUB_MENU

async def skills_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle skills section"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('portfolio_bot', PortfolioBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    message = await update.message.reply_text(
        PortfolioData.get_skills(),
        reply_markup=bot.create_back_button(),
        parse_mode='Markdown'
    )
    
    await bot.track_message(user_id, message.message_id)
    return SUB_MENU

async def education_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle education section"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('portfolio_bot', PortfolioBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    message = await update.message.reply_text(
        PortfolioData.get_education(),
        reply_markup=bot.create_back_button(),
        parse_mode='Markdown'
    )
    
    await bot.track_message(user_id, message.message_id)
    return SUB_MENU

async def contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle contact section"""
    user_id = update.effective_user.id
    bot = context.bot_data.get('portfolio_bot', PortfolioBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    message = await update.message.reply_text(
        PortfolioData.get_contact(),
        reply_markup=bot.create_back_button(),
        parse_mode='Markdown'
    )
    
    await bot.track_message(user_id, message.message_id)
    return SUB_MENU

# ========== MESSAGE HANDLERS ==========
async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages and button clicks"""
    user_id = update.effective_user.id
    text = update.message.text
    bot = context.bot_data.get('portfolio_bot', PortfolioBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    response_text = ""
    markup = None
    
    if text == "📊 About Portfolio":
        response_text = PortfolioData.get_about()
        markup = bot.create_back_button()
        state = SUB_MENU
    elif text == "👨‍💻 Creator Info":
        response_text = PortfolioData.get_creator()
        markup = bot.create_back_button()
        state = SUB_MENU
    elif text == "❓ Help & Commands":
        response_text = PortfolioData.get_help()
        markup = bot.create_back_button()
        state = SUB_MENU
    elif text == "📂 My Projects":
        response_text = PortfolioData.get_projects()
        markup = bot.create_back_button()
        state = SUB_MENU
    elif text == "🛠️ My Skills":
        response_text = PortfolioData.get_skills()
        markup = bot.create_back_button()
        state = SUB_MENU
    elif text == "🎒 Education":
        response_text = PortfolioData.get_education()
        markup = bot.create_back_button()
        state = SUB_MENU
    elif text == "📞 Contact":
        response_text = PortfolioData.get_contact()
        markup = bot.create_back_button()
        state = SUB_MENU
    else:
        response_text = "Please use the buttons below or type /start to see available options."
        markup = bot.create_main_keyboard()
        state = MAIN_MENU
    
    message = await update.message.reply_text(
        response_text,
        reply_markup=markup,
        parse_mode='Markdown'
    )
    
    await bot.track_message(user_id, message.message_id)
    return state

# ========== CALLBACK HANDLERS ==========
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle inline button callbacks"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    data = query.data
    bot = context.bot_data.get('portfolio_bot', PortfolioBot())
    
    await bot.delete_previous_messages(user_id, context)
    
    if data == "back_main":
        # Delete the current message
        await query.delete_message()
        
        # Send main menu
        message = await context.bot.send_message(
            chat_id=user_id,
            text="Main Menu - Select an option:",
            reply_markup=bot.create_main_keyboard(),
            parse_mode='Markdown'
        )
        
        await bot.track_message(user_id, message.message_id)
        return MAIN_MENU
    
    return MAIN_MENU

# ========== ERROR HANDLER ==========
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log errors"""
    logger.error(f"Update {update} caused error {context.error}")
    return ConversationHandler.END

# ========== MAIN FUNCTION ==========
def main():
    """Start the bot"""
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Create conversation handler
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start_command)],
        states={
            MAIN_MENU: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message),
                CallbackQueryHandler(button_callback),
                CommandHandler('about', about_command),
                CommandHandler('creator', creator_command),
                CommandHandler('help', help_command),
                CommandHandler('projects', projects_command),
                CommandHandler('skills', skills_command),
                CommandHandler('education', education_command),
                CommandHandler('contact', contact_command),
            ],
            SUB_MENU: [
                CallbackQueryHandler(button_callback),
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message),
                CommandHandler('start', start_command),
            ]
        },
        fallbacks=[CommandHandler('start', start_command)],
        allow_reentry=True
    )
    
    # Add handlers
    application.add_handler(conv_handler)
    
    # Add command handlers separately for direct access
    application.add_handler(CommandHandler('about', about_command))
    application.add_handler(CommandHandler('creator', creator_command))
    application.add_handler(CommandHandler('help', help_command))
    application.add_handler(CommandHandler('projects', projects_command))
    application.add_handler(CommandHandler('skills', skills_command))
    application.add_handler(CommandHandler('education', education_command))
    application.add_handler(CommandHandler('contact', contact_command))
    
    # Add error handler
    application.add_error_handler(error_handler)
    
    # Initialize bot instance
    application.bot_data['portfolio_bot'] = PortfolioBot()
    
    # Start the bot
    print("🤖 University Portfolio Bot is starting...")
    print(f"👤 Creator: Abduvohidov Fayzbek")
    print(f"🎯 Goal: Future Data Analyst & IT Entrepreneur")
    print(f"🚀 Bot is running... Press Ctrl+C to stop")
    
    # Run bot
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
