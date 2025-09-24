"""
Database management for translation history
"""

import sqlite3
from datetime import datetime
from typing import List, Tuple, Optional
from .config import Config


class TranslationHistory:
    def __init__(self, db_path: str = Config.DB_PATH):
        self.db_path = db_path
        self.init_db()

    def init_db(self):
        """Initialize the database and create tables if they don't exist"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS translations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_text TEXT NOT NULL,
                    translated_text TEXT NOT NULL,
                    source_lang TEXT NOT NULL,
                    target_lang TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    server_url TEXT
                )
            ''')
            conn.commit()

    def save_translation(self, source_text: str, translated_text: str,
                        source_lang: str = "en", target_lang: str = "zh",
                        server_url: str = Config.SERVER_URL):
        """Save a translation to the database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO translations (source_text, translated_text, source_lang, target_lang, server_url)
                VALUES (?, ?, ?, ?, ?)
            ''', (source_text, translated_text, source_lang, target_lang, server_url))
            conn.commit()

    def get_recent_translations(self, limit: int = 100) -> List[Tuple]:
        """Get recent translations from the database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, source_text, translated_text, source_lang, target_lang, timestamp, server_url
                FROM translations
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))
            return cursor.fetchall()

    def search_translations(self, query: str) -> List[Tuple]:
        """Search translations by source or translated text"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, source_text, translated_text, source_lang, target_lang, timestamp, server_url
                FROM translations
                WHERE source_text LIKE ? OR translated_text LIKE ?
                ORDER BY timestamp DESC
            ''', (f'%{query}%', f'%{query}%'))
            return cursor.fetchall()

    def delete_translation(self, translation_id: int):
        """Delete a translation by ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM translations WHERE id = ?', (translation_id,))
            conn.commit()

    def clear_all_history(self):
        """Clear all translation history"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM translations')
            conn.commit()
