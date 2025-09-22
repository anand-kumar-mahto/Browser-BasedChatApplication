"""
Configuration file for the Chat Application
"""
import os

# Server configuration
SERVER_HOST = os.getenv('CHAT_SERVER_HOST', '127.0.0.1')
SERVER_PORT = int(os.getenv('CHAT_SERVER_PORT', 8888))
MAX_CONNECTIONS = int(os.getenv('CHAT_MAX_CONNECTIONS', 10))

# Client configuration
CLIENT_HOST = os.getenv('CHAT_CLIENT_HOST', '127.0.0.1')
CLIENT_PORT = int(os.getenv('CHAT_CLIENT_PORT', 8888))

# Message configuration
MESSAGE_BUFFER_SIZE = 2048
MAX_USERNAME_LENGTH = 20

# Logging configuration
LOG_LEVEL = os.getenv('CHAT_LOG_LEVEL', 'INFO')
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE = 'chat_app.log'

# UI configuration
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

# Color scheme
COLORS = {
    'BASE': '#2F3136',
    'WHITE': '#E5E5EA',
    'PRIMARY': '#4CAF50',
    'SECONDARY': '#ECEFF1',
    'THIRD': '#C51162',
    'USER_MESSAGE': '#2196F3',
    'NOTIFICATION': '#FF9800',
    'ERROR': '#F44336'
}

# Font configuration
FONTS = {
    'DEFAULT': ('Helvetica', 12),
    'BUTTON': ('Helvetica', 10),
    'SMALL': ('Helvetica', 10),
    'MESSAGE': ('Helvetica', 10, 'bold'),
    'NOTIFICATION': ('Helvetica', 10, 'italic')
}