"""
Main application window for MTran Client
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import subprocess
import json
import sys
from .config import Config
from .api_client import MTranAPIClient
from .database import TranslationHistory
from .history_window import HistoryWindow


class MTranClient:
    def __init__(self):
        self.root = tk.Tk()
        self.api_client = MTranAPIClient()
        self.db = TranslationHistory()

        # UI elements
        self.status_label = None
        self.source_text_area = None
        self.translated_text_area = None
        self.source_lang_combo = None
        self.target_lang_combo = None
        self.translate_button = None

        # State
        self.languages = Config.LANGUAGES.copy()
        self.is_translating = False

        self.setup_ui()
        self.check_connection()

    def setup_ui(self):
        """Setup the main UI"""
        self.root.title(Config.WINDOW_TITLE)
        self.root.geometry(Config.WINDOW_SIZE)
        self.root.resizable(True, True)

        # Configure style
        style = ttk.Style()
        style.configure('TButton', font=(Config.FONT_FAMILY, Config.FONT_SIZE))
        style.configure('TLabel', font=(Config.FONT_FAMILY, Config.FONT_SIZE))
        style.configure('TCombobox', font=(Config.FONT_FAMILY, Config.FONT_SIZE))

        # Create main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Status bar at top
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=(0, 10))

        self.status_label = ttk.Label(status_frame, text="正在连接服务器...")
        self.status_label.pack(side=tk.LEFT)

        ttk.Button(status_frame, text="历史记录", command=self.show_history).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(status_frame, text="设置", command=self.show_settings).pack(side=tk.RIGHT)

        # Main translation area
        translation_frame = ttk.Frame(main_frame)
        translation_frame.pack(fill=tk.BOTH, expand=True)

        # Left side - Source text
        left_frame = ttk.Frame(translation_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        ttk.Label(left_frame, text="原文:").pack(anchor=tk.W, pady=(0, 5))

        self.source_text_area = scrolledtext.ScrolledText(
            left_frame,
            height=20,
            wrap=tk.WORD,
            font=(Config.FONT_FAMILY, Config.FONT_SIZE)
        )
        self.source_text_area.pack(fill=tk.BOTH, expand=True)

        # Language selection for source
        source_lang_frame = ttk.Frame(left_frame)
        source_lang_frame.pack(fill=tk.X, pady=(5, 0))

        ttk.Label(source_lang_frame, text="源语言:").pack(side=tk.LEFT)
        self.source_lang_combo = ttk.Combobox(
            source_lang_frame,
            values=list(self.languages.values()),
            state="readonly",
            width=10
        )
        self.source_lang_combo.pack(side=tk.LEFT, padx=(5, 0))
        self.source_lang_combo.set(self.languages[Config.DEFAULT_SOURCE])

        # Right side - Translated text
        right_frame = ttk.Frame(translation_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        ttk.Label(right_frame, text="译文:").pack(anchor=tk.W, pady=(0, 5))

        self.translated_text_area = scrolledtext.ScrolledText(
            right_frame,
            height=20,
            wrap=tk.WORD,
            font=(Config.FONT_FAMILY, Config.FONT_SIZE),
            state=tk.DISABLED
        )
        self.translated_text_area.pack(fill=tk.BOTH, expand=True)

        # Language selection for target
        target_lang_frame = ttk.Frame(right_frame)
        target_lang_frame.pack(fill=tk.X, pady=(5, 0))

        ttk.Label(target_lang_frame, text="目标语言:").pack(side=tk.LEFT)
        self.target_lang_combo = ttk.Combobox(
            target_lang_frame,
            values=list(self.languages.values()),
            state="readonly",
            width=10
        )
        self.target_lang_combo.pack(side=tk.LEFT, padx=(5, 0))
        self.target_lang_combo.set(self.languages[Config.DEFAULT_TARGET])

        # Control buttons at bottom
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))

        self.translate_button = ttk.Button(
            button_frame,
            text="翻译",
            command=self.translate_text,
            style='Accent.TButton'
        )
        self.translate_button.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(button_frame, text="清空", command=self.clear_text).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="复制译文", command=self.copy_translated_text).pack(side=tk.LEFT)
        ttk.Button(button_frame, text="交换语言", command=self.swap_languages).pack(side=tk.LEFT)

        # Bind keyboard shortcuts
        self.root.bind('<Control-Return>', lambda e: self.translate_text())
        self.root.bind('<Control-t>', lambda e: self.translate_text())
        self.root.bind('<Control-l>', lambda e: self.clear_text())

        # Set focus to source text area
        self.source_text_area.focus_set()

    def check_connection(self):
        """Check server connection in background"""
        def check():
            try:
                if self.api_client.check_connection():
                    self.status_label.config(text="✓ 已连接到服务器")
                    self.status_label.config(foreground="green")
                else:
                    self.status_label.config(text="✗ 无法连接到服务器")
                    self.status_label.config(foreground="red")
            except Exception as e:
                self.status_label.config(text=f"✗ 连接错误: {str(e)}")
                self.status_label.config(foreground="red")

        threading.Thread(target=check, daemon=True).start()

    def translate_text(self):
        """Translate the text from source to target language"""
        if self.is_translating:
            return

        source_text = self.source_text_area.get("1.0", tk.END).strip()
        if not source_text:
            messagebox.showwarning("警告", "请输入要翻译的文本")
            return

        # Get language codes
        source_lang_name = self.source_lang_combo.get()
        target_lang_name = self.target_lang_combo.get()

        source_lang = [k for k, v in self.languages.items() if v == source_lang_name][0]
        target_lang = [k for k, v in self.languages.items() if v == target_lang_name][0]

        # Update UI
        self.is_translating = True
        self.translate_button.config(state=tk.DISABLED, text="翻译中...")
        self.translated_text_area.config(state=tk.NORMAL)
        self.translated_text_area.delete("1.0", tk.END)
        self.translated_text_area.insert(tk.END, "正在翻译...")
        self.translated_text_area.config(state=tk.DISABLED)
        self.status_label.config(text="正在翻译...")

        # Start translation in background thread
        def translate():
            try:
                # Build CLI command
                cmd = [
                    sys.executable, "-m", "mtran_client.cli",
                    source_text,
                    "--source", source_lang,
                    "--target", target_lang,
                    "--server", self.api_client.server_url
                ]

                # Add token if available
                if self.api_client.api_token:
                    cmd.extend(["--token", self.api_client.api_token])

                # Run CLI command
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=30
                )

                if result.returncode == 0:
                    # Parse JSON result
                    cli_result = json.loads(result.stdout)
                    if cli_result["success"]:
                        # Update UI in main thread
                        self.root.after(0, lambda: self.update_translation_result_from_cli(cli_result))
                    else:
                        # Handle CLI error
                        self.root.after(0, lambda: self.show_translation_error(cli_result["error"]))
                else:
                    # Handle command execution error
                    error_msg = result.stderr.strip() or result.stdout.strip() or "Unknown error"
                    self.root.after(0, lambda: self.show_translation_error(f"CLI执行错误: {error_msg}"))

            except subprocess.TimeoutExpired:
                self.root.after(0, lambda: self.show_translation_error("翻译超时"))
            except json.JSONDecodeError:
                self.root.after(0, lambda: self.show_translation_error("CLI返回格式错误"))
            except Exception as e:
                # Capture the exception message
                error_msg = str(e)
                self.root.after(0, lambda: self.show_translation_error(error_msg))

        threading.Thread(target=translate, daemon=True).start()

    def update_translation_result_from_cli(self, cli_result):
        """Update UI with translation result from CLI"""
        self.is_translating = False
        self.translate_button.config(state=tk.NORMAL, text="翻译")

        # Update translated text area
        self.translated_text_area.config(state=tk.NORMAL)
        self.translated_text_area.delete("1.0", tk.END)
        self.translated_text_area.insert(tk.END, cli_result["translated_text"])
        self.translated_text_area.config(state=tk.DISABLED)

        self.status_label.config(text="✓ 翻译完成")
        self.status_label.config(foreground="green")

    def update_translation_result(self, result, source_text, source_lang, target_lang):
        """Update UI with translation result"""
        self.is_translating = False
        self.translate_button.config(state=tk.NORMAL, text="翻译")

        if 'translated_text' in result:
            translated_text = result['translated_text']

            # Update translated text area
            self.translated_text_area.config(state=tk.NORMAL)
            self.translated_text_area.delete("1.0", tk.END)
            self.translated_text_area.insert(tk.END, translated_text)
            self.translated_text_area.config(state=tk.DISABLED)

            # Save to database
            try:
                self.db.save_translation(source_text, translated_text, source_lang, target_lang)
            except Exception as e:
                print(f"Failed to save translation: {e}")

            self.status_label.config(text="✓ 翻译完成")
            self.status_label.config(foreground="green")
        else:
            self.show_translation_error("翻译失败：无效的响应格式")

    def show_translation_error(self, error_msg):
        """Show translation error"""
        self.is_translating = False
        self.translate_button.config(state=tk.NORMAL, text="翻译")

        self.translated_text_area.config(state=tk.NORMAL)
        self.translated_text_area.delete("1.0", tk.END)

        # Provide helpful error messages
        if "Unauthorized" in error_msg:
            error_msg = "认证失败：请在设置中配置正确的API Token，或在MTranServer中设置API_TOKEN环境变量"
        elif "Connection" in error_msg:
            error_msg = "连接失败：请检查MTranServer是否正在运行，地址是否正确"

        self.translated_text_area.insert(tk.END, f"翻译错误：{error_msg}")
        self.translated_text_area.config(state=tk.DISABLED)

        self.status_label.config(text=f"✗ 翻译失败")
        self.status_label.config(foreground="red")

    def clear_text(self):
        """Clear all text areas"""
        self.source_text_area.delete("1.0", tk.END)
        self.translated_text_area.config(state=tk.NORMAL)
        self.translated_text_area.delete("1.0", tk.END)
        self.translated_text_area.config(state=tk.DISABLED)
        self.status_label.config(text="就绪")

    def copy_translated_text(self):
        """Copy translated text to clipboard"""
        translated_text = self.translated_text_area.get("1.0", tk.END).strip()
        if translated_text and not translated_text.startswith("正在翻译") and not translated_text.startswith("翻译错误"):
            self.root.clipboard_clear()
            self.root.clipboard_append(translated_text)
            self.status_label.config(text="✓ 已复制到剪贴板")
        else:
            messagebox.showwarning("警告", "没有可复制的译文")

    def swap_languages(self):
        """Swap source and target languages"""
        source_lang = self.source_lang_combo.get()
        target_lang = self.target_lang_combo.get()

        self.source_lang_combo.set(target_lang)
        self.target_lang_combo.set(source_lang)

        # Also swap text content
        source_text = self.source_text_area.get("1.0", tk.END).strip()
        translated_text = self.translated_text_area.get("1.0", tk.END).strip()

        if translated_text and not translated_text.startswith("正在翻译") and not translated_text.startswith("翻译错误"):
            self.source_text_area.delete("1.0", tk.END)
            self.source_text_area.insert(tk.END, translated_text)

            self.translated_text_area.config(state=tk.NORMAL)
            self.translated_text_area.delete("1.0", tk.END)
            self.translated_text_area.insert(tk.END, source_text)
            self.translated_text_area.config(state=tk.DISABLED)

    def show_history(self):
        """Show translation history window"""
        HistoryWindow(self.root)

    def show_settings(self):
        """Show settings window"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("设置")
        settings_window.geometry("400x300")
        settings_window.resizable(False, False)

        # Server URL setting
        ttk.Label(settings_window, text="服务器地址:").pack(pady=(20, 5))
        url_entry = ttk.Entry(settings_window, width=50)
        url_entry.insert(0, self.api_client.server_url)
        url_entry.pack(pady=(0, 10))

        # API Token setting
        ttk.Label(settings_window, text="API Token (可选):").pack(pady=(10, 5))
        token_entry = ttk.Entry(settings_window, width=50, show="*")
        token_entry.insert(0, self.api_client.api_token)
        token_entry.pack(pady=(0, 20))

        def save_settings():
            new_url = url_entry.get().strip()
            new_token = token_entry.get().strip()

            if new_url:
                self.api_client = MTranAPIClient(new_url, new_token)
                self.check_connection()
                messagebox.showinfo("成功", "设置已保存")
                settings_window.destroy()
            else:
                messagebox.showerror("错误", "服务器地址不能为空")

        ttk.Button(settings_window, text="保存", command=save_settings).pack(pady=(10, 0))

    def run(self):
        """Run the main application"""
        self.root.mainloop()


def main():
    """Main entry point"""
    app = MTranClient()
    app.run()


if __name__ == "__main__":
    main()
