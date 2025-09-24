"""
API client for MTranServer communication
"""

import requests
import json
from typing import Dict, List, Optional, Any
from .config import Config


class MTranAPIClient:
    def __init__(self, server_url: str = Config.SERVER_URL, api_token: str = Config.API_TOKEN):
        self.server_url = server_url.rstrip('/')
        self.api_token = api_token
        self.session = requests.Session()
        self.session.timeout = 30  # 30 second timeout

    def _get_headers(self) -> Dict[str, str]:
        """Get headers for API requests"""
        headers = {
            'Content-Type': 'application/json',
            'User-Agent': 'MTranClient/1.0'
        }
        if self.api_token:
            headers['Authorization'] = f'Bearer {self.api_token}'
        return headers

    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make HTTP request to MTranServer"""
        url = f"{self.server_url}{endpoint}"

        # Add token to URL params if provided
        if self.api_token and not kwargs.get('headers', {}).get('Authorization'):
            kwargs.setdefault('params', {})
            kwargs['params']['token'] = self.api_token

        try:
            response = self.session.request(method, url, headers=self._get_headers(), **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"API request failed: {str(e)}")

    def get_version(self) -> Dict[str, Any]:
        """Get server version information"""
        return self._make_request('GET', '/version')

    def get_languages(self) -> Dict[str, Any]:
        """Get supported languages"""
        return self._make_request('GET', '/languages')

    def translate(self, text: str, source_lang: str = "en", target_lang: str = "zh",
                 **kwargs) -> Dict[str, Any]:
        """Translate a single text"""
        data = {
            "text": text,
            "source": source_lang,
            "target": target_lang
        }
        data.update(kwargs)

        return self._make_request('POST', '/translate', json=data)

    def translate_batch(self, texts: List[str], source_lang: str = "en",
                       target_lang: str = "zh", **kwargs) -> Dict[str, Any]:
        """Translate multiple texts"""
        data = {
            "texts": texts,
            "source": source_lang,
            "target": target_lang
        }
        data.update(kwargs)

        return self._make_request('POST', '/translate/batch', json=data)

    def check_connection(self) -> bool:
        """Check if server is reachable"""
        try:
            self.get_version()
            return True
        except:
            return False
