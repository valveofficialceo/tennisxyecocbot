import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot
BOT_TOKEN = os.getenv('BOT_TOKEN', '')

# Database (для будущего использования)
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///tennis.db')

# Admin
ADMIN_IDS = [int(id) for id in os.getenv('ADMIN_IDS', '').split(',') if id]

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')