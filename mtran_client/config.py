"""
Configuration settings for MTran Client
"""

import os

class Config:
    # MTranServer settings
    SERVER_URL = os.getenv("MTRAN_SERVER_URL", "http://192.168.147.49:8989")  # Default MTranServer URL
    API_TOKEN = os.getenv("MTRAN_API_TOKEN", "")  # Set this if your server requires authentication

    # Database settings
    DB_PATH = "translation_history.db"

    # UI settings
    WINDOW_TITLE = "MTran Client - 离线翻译"
    WINDOW_SIZE = "1600x800"
    FONT_FAMILY = "Microsoft YaHei"
    FONT_SIZE = 10

    # Supported languages (for now only English to Chinese)
    LANGUAGES = {
        "en": "English",
        "zh": "中文"
    }

    # Default translation direction
    DEFAULT_SOURCE = "en"
    DEFAULT_TARGET = "zh"
