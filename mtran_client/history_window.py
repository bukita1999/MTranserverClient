"""
History window for viewing translation records
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import List, Tuple
from .database import TranslationHistory
from .config import Config


class HistoryWindow:
    def __init__(self, parent=None):
        self.parent = parent
        self.db = TranslationHistory()
        self.window = None
        self.tree = None
        self.search_var = None
        self.setup_window()

    def setup_window(self):
        """Setup the history window"""
        self.window = tk.Toplevel(self.parent) if self.parent else tk.Tk()
        self.window.title("翻译历史记录")
        self.window.geometry("1000x600")
        self.window.resizable(True, True)

        # Create main frame
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Search frame
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(search_frame, text="搜索:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        search_entry.bind('<KeyRelease>', self.on_search)

        search_button = ttk.Button(search_frame, text="搜索", command=self.search_history)
        search_button.pack(side=tk.LEFT, padx=(0, 5))

        clear_button = ttk.Button(search_frame, text="清除搜索", command=self.clear_search)
        clear_button.pack(side=tk.LEFT)

        # Treeview for history
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        # Create treeview with scrollbar
        columns = ("id", "source_text", "translated_text", "languages", "timestamp")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)

        # Define headings
        self.tree.heading("id", text="ID")
        self.tree.heading("source_text", text="原文")
        self.tree.heading("translated_text", text="译文")
        self.tree.heading("languages", text="语言")
        self.tree.heading("timestamp", text="时间")

        # Define column widths
        self.tree.column("id", width=50, minwidth=50)
        self.tree.column("source_text", width=200, minwidth=150)
        self.tree.column("translated_text", width=200, minwidth=150)
        self.tree.column("languages", width=80, minwidth=80)
        self.tree.column("timestamp", width=150, minwidth=150)

        # Add scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        # Pack treeview and scrollbars
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

        # Bind double-click event
        self.tree.bind("<Double-1>", self.on_item_double_click)

        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(10, 0))

        refresh_button = ttk.Button(buttons_frame, text="刷新", command=self.load_history)
        refresh_button.pack(side=tk.LEFT, padx=(0, 5))

        delete_button = ttk.Button(buttons_frame, text="删除选中", command=self.delete_selected)
        delete_button.pack(side=tk.LEFT, padx=(0, 5))

        clear_all_button = ttk.Button(buttons_frame, text="清除全部", command=self.clear_all_history)
        clear_all_button.pack(side=tk.LEFT, padx=(0, 5))

        export_button = ttk.Button(buttons_frame, text="导出", command=self.export_history)
        export_button.pack(side=tk.LEFT)

        # Load initial data
        self.load_history()

    def load_history(self):
        """Load translation history into the treeview"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Load data from database
        translations = self.db.get_recent_translations()

        for translation in translations:
            translation_id, source_text, translated_text, source_lang, target_lang, timestamp, server_url = translation

            # Truncate long text for display
            display_source = source_text[:50] + "..." if len(source_text) > 50 else source_text
            display_translated = translated_text[:50] + "..." if len(translated_text) > 50 else translated_text

            languages = f"{source_lang}→{target_lang}"

            self.tree.insert("", tk.END, values=(
                translation_id,
                display_source,
                display_translated,
                languages,
                timestamp
            ))

    def search_history(self):
        """Search translations"""
        query = self.search_var.get().strip()
        if not query:
            self.load_history()
            return

        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Search in database
        results = self.db.search_translations(query)

        for translation in results:
            translation_id, source_text, translated_text, source_lang, target_lang, timestamp, server_url = translation

            display_source = source_text[:50] + "..." if len(source_text) > 50 else source_text
            display_translated = translated_text[:50] + "..." if len(translated_text) > 50 else translated_text

            languages = f"{source_lang}→{target_lang}"

            self.tree.insert("", tk.END, values=(
                translation_id,
                display_source,
                display_translated,
                languages,
                timestamp
            ))

    def on_search(self, event=None):
        """Handle search input changes"""
        if not self.search_var.get().strip():
            self.load_history()

    def clear_search(self):
        """Clear search and reload all history"""
        self.search_var.set("")
        self.load_history()

    def delete_selected(self):
        """Delete selected translation"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("警告", "请先选择要删除的记录")
            return

        if messagebox.askyesno("确认删除", "确定要删除选中的翻译记录吗？"):
            item_values = self.tree.item(selected_item[0], 'values')
            translation_id = item_values[0]

            try:
                self.db.delete_translation(int(translation_id))
                self.tree.delete(selected_item[0])
                messagebox.showinfo("成功", "记录已删除")
            except Exception as e:
                messagebox.showerror("错误", f"删除失败: {str(e)}")

    def clear_all_history(self):
        """Clear all translation history"""
        if messagebox.askyesno("确认清除", "确定要清除所有翻译历史记录吗？此操作不可撤销。"):
            try:
                self.db.clear_all_history()
                self.load_history()
                messagebox.showinfo("成功", "所有历史记录已清除")
            except Exception as e:
                messagebox.showerror("错误", f"清除失败: {str(e)}")

    def export_history(self):
        """Export history to a text file"""
        from tkinter import filedialog
        import os

        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="导出翻译历史"
        )

        if not filename:
            return

        try:
            translations = self.db.get_recent_translations(limit=1000)

            with open(filename, 'w', encoding='utf-8') as f:
                f.write("翻译历史记录\n")
                f.write("=" * 50 + "\n\n")

                for translation in translations:
                    translation_id, source_text, translated_text, source_lang, target_lang, timestamp, server_url = translation
                    f.write(f"时间: {timestamp}\n")
                    f.write(f"原文 ({source_lang}): {source_text}\n")
                    f.write(f"译文 ({target_lang}): {translated_text}\n")
                    f.write("-" * 50 + "\n\n")

            messagebox.showinfo("成功", f"历史记录已导出到 {filename}")

        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {str(e)}")

    def on_item_double_click(self, event):
        """Handle double-click on tree item to show full text"""
        selected_item = self.tree.selection()
        if not selected_item:
            return

        item_values = self.tree.item(selected_item[0], 'values')
        translation_id = item_values[0]

        # Get full translation details from database
        translations = self.db.get_recent_translations()
        for translation in translations:
            if translation[0] == int(translation_id):
                translation_id, source_text, translated_text, source_lang, target_lang, timestamp, server_url = translation
                self.show_full_translation(source_text, translated_text, source_lang, target_lang, timestamp)
                break

    def show_full_translation(self, source_text, translated_text, source_lang, target_lang, timestamp):
        """Show full translation in a popup window"""
        popup = tk.Toplevel(self.window)
        popup.title("完整翻译内容")
        popup.geometry("600x400")
        popup.resizable(True, True)

        # Create frames
        info_frame = ttk.Frame(popup, padding="10")
        info_frame.pack(fill=tk.X)

        ttk.Label(info_frame, text=f"时间: {timestamp}").pack(anchor=tk.W)
        ttk.Label(info_frame, text=f"语言: {source_lang} → {target_lang}").pack(anchor=tk.W)

        # Text areas
        text_frame = ttk.Frame(popup, padding="10")
        text_frame.pack(fill=tk.BOTH, expand=True)

        # Source text
        ttk.Label(text_frame, text="原文:").pack(anchor=tk.W)
        source_text_area = scrolledtext.ScrolledText(text_frame, height=8, wrap=tk.WORD)
        source_text_area.pack(fill=tk.X, pady=(0, 10))
        source_text_area.insert(tk.END, source_text)
        source_text_area.config(state=tk.DISABLED)

        # Translated text
        ttk.Label(text_frame, text="译文:").pack(anchor=tk.W)
        translated_text_area = scrolledtext.ScrolledText(text_frame, height=8, wrap=tk.WORD)
        translated_text_area.pack(fill=tk.BOTH, expand=True)
        translated_text_area.insert(tk.END, translated_text)
        translated_text_area.config(state=tk.DISABLED)

        # Close button
        close_button = ttk.Button(popup, text="关闭", command=popup.destroy)
        close_button.pack(pady=10)

    def run(self):
        """Run the history window"""
        if self.parent is None:
            self.window.mainloop()


if __name__ == "__main__":
    app = HistoryWindow()
    app.run()
