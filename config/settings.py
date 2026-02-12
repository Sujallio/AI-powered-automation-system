"""
Application configuration settings
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Flask Settings
SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
DEBUG = os.getenv('FLASK_ENV') == 'development'
PORT = int(os.getenv('PORT', 5000))

# OpenAI Settings
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
LLM_MODEL = os.getenv('LLM_MODEL', 'gpt-4-turbo-preview')
LLM_TEMPERATURE = float(os.getenv('LLM_TEMPERATURE', 0.1))
LLM_MAX_TOKENS = int(os.getenv('LLM_MAX_TOKENS', 2000))

# Google API Settings
GOOGLE_CREDENTIALS_FILE = 'credentials.json'
GOOGLE_TOKEN_FILE = 'token.json'
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/spreadsheets'
]

# Gmail Settings
GMAIL_SEARCH_QUERY = os.getenv('GMAIL_SEARCH_QUERY', 'subject:(application OR resume) has:attachment')
MAX_EMAILS_PER_RUN = 50

# Google Sheets Settings
SPREADSHEET_ID = os.getenv('SPREADSHEET_ID', '')
SHEET_NAME = 'Applications'

# File Processing
TEMP_DOWNLOAD_DIR = 'downloads'
SUPPORTED_FILE_TYPES = ['.pdf', '.docx', '.txt']

# Extraction Settings
FIELDS_CONFIG_PATH = 'config/extraction_fields.json'
