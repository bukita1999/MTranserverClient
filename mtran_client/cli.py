#!/usr/bin/env python3
"""
Command Line Interface for MTran Client
Provides translation functionality that can be called from GUI or command line
"""

import argparse
import json
import sys
from typing import Dict, Any, Optional
from .config import Config
from .api_client import MTranAPIClient
from .database import TranslationHistory


def translate_text(text: str, source_lang: str = "en", target_lang: str = "zh",
                  server_url: Optional[str] = None, api_token: Optional[str] = None,
                  save_history: bool = True) -> Dict[str, Any]:
    """
    Translate text using MTranServer API

    Args:
        text: Text to translate
        source_lang: Source language code
        target_lang: Target language code
        server_url: MTranServer URL (optional, uses config default)
        api_token: API token (optional, uses config default)
        save_history: Whether to save translation to database

    Returns:
        Dict containing translation result or error
    """
    try:
        # Create API client with defaults if not provided
        api_client = MTranAPIClient(
            server_url=server_url or Config.SERVER_URL,
            api_token=api_token or Config.API_TOKEN
        )

        # Perform translation
        result = api_client.translate(text, source_lang, target_lang)

        # Extract translated text (handle different API response formats)
        translated_text = result.get('translated_text') or result.get('result') or ''

        # Save to database if requested
        if save_history and translated_text:
            db = TranslationHistory()
            db.save_translation(
                text,
                translated_text,
                source_lang,
                target_lang,
                server_url or api_client.server_url
            )

        return {
            "success": True,
            "source_text": text,
            "translated_text": translated_text,
            "source_lang": source_lang,
            "target_lang": target_lang,
            "server_url": server_url or api_client.server_url,
            "raw_result": result
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "source_text": text,
            "source_lang": source_lang,
            "target_lang": target_lang
        }


def main():
    """Command line interface entry point"""
    parser = argparse.ArgumentParser(description="MTran Client - Command Line Translation Tool")

    parser.add_argument("text", help="Text to translate")
    parser.add_argument("--source", "-s", default="en", help="Source language (default: en)")
    parser.add_argument("--target", "-t", default="zh", help="Target language (default: zh)")
    parser.add_argument("--server", help="MTranServer URL")
    parser.add_argument("--token", help="API token for authentication")
    parser.add_argument("--no-history", action="store_true", help="Don't save to translation history")
    parser.add_argument("--format", choices=["json", "text"], default="json",
                       help="Output format (default: json)")

    args = parser.parse_args()

    # Perform translation
    result = translate_text(
        text=args.text,
        source_lang=args.source,
        target_lang=args.target,
        server_url=args.server,
        api_token=args.token,
        save_history=not args.no_history
    )

    # Output result
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if result["success"]:
            print(result["translated_text"])
        else:
            print(f"Error: {result['error']}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
