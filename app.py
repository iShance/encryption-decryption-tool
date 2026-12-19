import os
import string
import sys
import tkinter as tk
from tkinter import ttk, messagebox

import ciphers

ALGORITHMS = {
    "Caesar": {
        "encrypt": ciphers.caesar_encrypt,
        "decrypt": ciphers.caesar_decrypt,
        "steps": ciphers.caesar_steps,
        "hint": "Number 1–25",
    },
    "Vigenère": {
        "encrypt": ciphers.vigenere_encrypt,
        "decrypt": ciphers.vigenere_decrypt,
        "steps": ciphers.vigenere_steps,
        "hint": "Letters only",
    },
}

BG_COLOR = "#f4f6fb"
TEXT_BG = "#ffffff"
READONLY_BG = "#eef1f7"
BORDER_COLOR = "#c9d1e3"
ACCENT = "#2f6fed"
ACCENT_HOVER = "#2458c4"
DARK_TEXT = "#1f2a44"
MUTED_TEXT = "#6b7489"
WARNING_TEXT = "#b45309"

FONT = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_TITLE = ("Segoe UI", 18, "bold")
FONT_HINT = ("Segoe UI", 9, "italic")
FONT_MONO = ("Consolas", 11)

PAD = 12

TEXT_BOX_WIDTH = 64
NARROW_TEXT_BOX_WIDTH = 40


def running_on_android():
    # True in Pydroid 3 and other Python apps on Android
    return hasattr(sys, "getandroidapilevel") or "ANDROID_ROOT" in os.environ


class EncryptionApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Encryption & Decryption Tool")
        self.root.configure(bg=BG_COLOR)

        self.algorithm = tk.StringVar(value="Caesar")
        self.key = tk.StringVar()
        self.hint = tk.StringVar(value=ALGORITHMS["Caesar"]["hint"])
        self.steps_panel = None

        self._setup_styles()
        self._build_widgets()

        self.root.update_idletasks()
        self.root.resizable(False, False)
        self._center_window()

        self.plaintext_box.bind("<KeyRelease>", self.refresh_steps)
        self.key.trace_add("write", self.refresh_steps)
        self.root.bind("<Configure>", self._on_main_window_moved)

        self.plaintext_box.focus_set()

    def _setup_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")

        style.configure("TFrame", background=BG_COLOR)
        style.configure("TLabel", background=BG_COLOR, foreground=DARK_TEXT, font=FONT)
        style.configure("Title.TLabel", font=FONT_TITLE)
        style.configure("Section.TLabel", font=FONT_BOLD)
        style.configure("Hint.TLabel", foreground=MUTED_TEXT, font=FONT_HINT)
        style.configure("PanelTitle.TLabel", font=("Segoe UI", 14, "bold"))

        style.configure("TLabelframe", background=BG_COLOR, bordercolor=BORDER_COLOR)
        style.configure("TLabelframe.Label", background=BG_COLOR, foreground=DARK_TEXT, font=FONT_BOLD)
        style.configure("TRadiobutton", background=BG_COLOR, foreground=DARK_TEXT, font=FONT)
        style.map("TRadiobutton", background=[("active", BG_COLOR)])
        style.configure("TEntry", padding=4)

        style.configure("Accent.TButton", background=ACCENT, foreground="white",
                        font=FONT_BOLD, padding=(18, 6), borderwidth=0)
        style.map("Accent.TButton", background=[("active", ACCENT_HOVER)])

        style.configure("Secondary.TButton", background=TEXT_BG, foreground=DARK_TEXT,
                        font=FONT_BOLD, padding=(18, 6), bordercolor=BORDER_COLOR)
        style.map("Secondary.TButton", background=[("active", READONLY_BG)])

    def _make_text_box(self, parent, read_only):
        frame = ttk.Frame(parent)
        text = tk.Text(
            frame, height=3, width=TEXT_BOX_WIDTH, wrap="word", font=FONT_MONO,
            bg=READONLY_BG if read_only else TEXT_BG, fg=DARK_TEXT,
            relief="flat", padx=8, pady=6,
            highlightthickness=1, highlightbackground=BORDER_COLOR, highlightcolor=ACCENT,
        )
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=scrollbar.set)

        text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        if read_only:
            text.configure(state="disabled")
        return frame, text

    def _section_header(self, parent, title, button_text=None, command=None):
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=(PAD // 2, 4))
        ttk.Label(row, text=title, style="Section.TLabel").pack(side="left", anchor="s")
        if button_text:
            ttk.Button(row, text=button_text, style="Accent.TButton",
                       command=command).pack(side="right")

    def _build_widgets(self):
        main = ttk.Frame(self.root, padding=PAD * 2)
        main.pack(fill="both", expand=True)
        self.main_frame = main

        ttk.Label(main, text="Encryption & Decryption Tool", style="Title.TLabel").pack(
            anchor="w", pady=(0, PAD))

        settings = ttk.LabelFrame(main, text="Settings", padding=PAD)
        settings.pack(fill="x", pady=(0, PAD))

        ttk.Label(settings, text="Algorithm:").grid(row=0, column=0, sticky="w", padx=(0, PAD))
        for col, name in enumerate(ALGORITHMS, start=1):
            ttk.Radiobutton(settings, text=name, value=name, variable=self.algorithm,
                            command=self.on_algorithm_change).grid(row=0, column=col, sticky="w", padx=(0, PAD))

        ttk.Label(settings, text="Key:").grid(row=1, column=0, sticky="w", padx=(0, PAD), pady=(PAD, 0))
        self.key_entry = ttk.Entry(settings, textvariable=self.key, width=28, font=FONT_MONO)
        self.key_entry.grid(row=1, column=1, columnspan=2, sticky="w", pady=(PAD, 0))
        ttk.Label(settings, textvariable=self.hint, style="Hint.TLabel").grid(
            row=1, column=3, sticky="w", padx=(PAD, 0), pady=(PAD, 0))

        self._section_header(main, "Plaintext", "Encrypt", self.encrypt)
        frame, self.plaintext_box = self._make_text_box(main, read_only=False)
        frame.pack(fill="x")

        self._section_header(main, "Ciphertext", "Decrypt", self.decrypt)
        frame, self.ciphertext_box = self._make_text_box(main, read_only=True)
        frame.pack(fill="x")

        self._section_header(main, "Decrypted Text")
        frame, self.decrypted_box = self._make_text_box(main, read_only=True)
        frame.pack(fill="x", pady=(0, PAD))

        self.text_boxes = [self.plaintext_box, self.ciphertext_box, self.decrypted_box]

        bottom = ttk.Frame(main)
        bottom.pack(fill="x")
        ttk.Button(bottom, text="Clear", style="Secondary.TButton",
                   command=self.clear).pack(side="right")
        self.steps_button = ttk.Button(bottom, text="Show Steps", style="Secondary.TButton",
                                       command=self.toggle_steps)
        self.steps_button.pack(side="right", padx=(0, 8))

    def _center_window(self):
        width = self.root.winfo_reqwidth()
        height = self.root.winfo_reqheight()
        x = (self.root.winfo_screenwidth() - width) // 2
        y = (self.root.winfo_screenheight() - height) // 3
        self.root.geometry(f"{width}x{height}+{max(x, 0)}+{max(y, 0)}")

    @staticmethod
    def _get_text(box):
        # "end-1c" leaves out the newline Tk adds at the end
        return box.get("1.0", "end-1c")

    @staticmethod
    def _set_readonly_text(box, value):
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", value)
        box.configure(state="disabled")

    def _show_error(self, message):
        messagebox.showerror("Error", message, parent=self.root)

    def on_algorithm_change(self):
        self.hint.set(ALGORITHMS[self.algorithm.get()]["hint"])
        self.refresh_steps()

    def encrypt(self):
        name = self.algorithm.get()
        try:
            result = ALGORITHMS[name]["encrypt"](self._get_text(self.plaintext_box), self.key.get())
        except ValueError as error:
            self._show_error(str(error))
            return
        except Exception as error:
            self._show_error(f"Unexpected error: {error}")
            return

        self._set_readonly_text(self.ciphertext_box, result)
        self._set_readonly_text(self.decrypted_box, "")

    def decrypt(self):
        name = self.algorithm.get()
        try:
            result = ALGORITHMS[name]["decrypt"](self._get_text(self.ciphertext_box), self.key.get())
        except ValueError as error:
            self._show_error(str(error))
            return
        except Exception as error:
            self._show_error(f"Unexpected error: {error}")
            return

        self._set_readonly_text(self.decrypted_box, result)

    def clear(self):
        self.plaintext_box.delete("1.0", "end")
        self.key.set("")
        self._set_readonly_text(self.ciphertext_box, "")
        self._set_readonly_text(self.decrypted_box, "")
        self.refresh_steps()
        self.plaintext_box.focus_set()

    def toggle_steps(self):
        if self.steps_panel is None:
            self.steps_panel = StepsPanel(self, inside=self._no_room_for_second_window())
            self.steps_button.configure(text="Hide Steps")
            self.refresh_steps()
        else:
            self.steps_panel.close()
            self.steps_panel = None
            self.steps_button.configure(text="Show Steps")

    def _no_room_for_second_window(self):
        # On a tablet or phone the app fills the whole screen, so a second
        # window would open off the screen
        self.root.update_idletasks()
        fills_screen = self.root.winfo_width() >= self.root.winfo_screenwidth()
        return running_on_android() or fills_screen

    def show_panel_inside(self, panel_frame):
        landscape = self.root.winfo_width() >= self.root.winfo_height()
        if landscape:
            # steps on the right, text boxes made narrower to make room
            for box in self.text_boxes:
                box.configure(width=NARROW_TEXT_BOX_WIDTH)
            self.main_frame.pack_configure(side="left", fill="y", expand=False)
            panel_frame.configure(padding=(0, PAD * 2, PAD * 2, PAD * 2))
            panel_frame.pack(side="left", fill="both", expand=True)
        else:
            # steps below
            self.main_frame.pack_configure(side="top", fill="x", expand=False)
            panel_frame.configure(padding=(PAD * 2, 0, PAD * 2, PAD * 2))
            panel_frame.pack(side="top", fill="both", expand=True)

    def remove_panel_inside(self, panel_frame):
        panel_frame.destroy()
        for box in self.text_boxes:
            box.configure(width=TEXT_BOX_WIDTH)
        self.main_frame.pack_configure(side="top", fill="both", expand=True)

    def refresh_steps(self, *_):
        if self.steps_panel is not None:
            self.steps_panel.refresh(self.algorithm.get(),
                                     self._get_text(self.plaintext_box),
                                     self.key.get())

    def _on_main_window_moved(self, event):
        # <Configure> also fires for the widgets inside the window
        if event.widget is self.root and self.steps_panel is not None:
            self.steps_panel.follow_main_window()


class StepsPanel:

    WIDTH = 520
    GAP = 10
    MAX_CHARS = 40

    CHAR_NAMES = {" ": "space", "\n": "newline", "\t": "tab"}

    def __init__(self, app, inside=False):
        self.app = app
        self.inside = inside
        self.title = tk.StringVar()

        if inside:
            # a panel inside the main window (tablet / phone)
            self.window = None
            self.frame = ttk.Frame(app.root)
            self._build_widgets(self.frame)
            app.show_panel_inside(self.frame)
        else:
            # a second window next to the main one (computer)
            self.window = tk.Toplevel(app.root)
            self.window.title("Steps")
            self.window.configure(bg=BG_COLOR)
            self.window.transient(app.root)
            self.window.minsize(380, 300)
            self.window.protocol("WM_DELETE_WINDOW", app.toggle_steps)

            self.frame = ttk.Frame(self.window, padding=PAD * 2)
            self.frame.pack(fill="both", expand=True)
            self._build_widgets(self.frame)
            self.dock_beside_main_window()

    def close(self):
        if self.inside:
            self.app.remove_panel_inside(self.frame)
        else:
            self.window.destroy()

    def _build_widgets(self, frame):
        ttk.Label(frame, textvariable=self.title, style="PanelTitle.TLabel").pack(anchor="w", pady=(0, PAD))

        box_frame = ttk.Frame(frame)
        box_frame.pack(fill="both", expand=True)
        self.text = tk.Text(
            box_frame, width=40, height=10, wrap="none", font=("Consolas", 10), bg=TEXT_BG, fg=DARK_TEXT,
            relief="flat", padx=10, pady=8,
            highlightthickness=1, highlightbackground=BORDER_COLOR,
        )
        scrollbar = ttk.Scrollbar(box_frame, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=scrollbar.set)
        self.text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.text.tag_configure("heading", font=FONT_BOLD, spacing1=8, spacing3=4)
        self.text.tag_configure("char", foreground=ACCENT, font=("Consolas", 10, "bold"))
        self.text.tag_configure("muted", foreground=MUTED_TEXT)
        self.text.tag_configure("warning", foreground=WARNING_TEXT, font=FONT_BOLD)
        self.text.configure(state="disabled")

    def dock_beside_main_window(self):
        root = self.app.root
        root.update_idletasks()
        screen_width = root.winfo_screenwidth()
        pair_width = self._main_window_outer_width() + self.GAP + self.WIDTH

        if root.winfo_x() + pair_width > screen_width:
            root.geometry(f"+{max(0, screen_width - pair_width)}+{root.winfo_y()}")
            root.update_idletasks()

        x = root.winfo_x() + self._main_window_outer_width() + self.GAP
        self.window.geometry(f"{self.WIDTH}x{root.winfo_height()}+{x}+{root.winfo_y()}")

    def follow_main_window(self):
        if self.inside:
            return
        root = self.app.root
        x = root.winfo_x() + self._main_window_outer_width() + self.GAP
        self.window.geometry(f"+{x}+{root.winfo_y()}")

    def _main_window_outer_width(self):
        root = self.app.root
        border = root.winfo_rootx() - root.winfo_x()
        return root.winfo_width() + 2 * border

    def refresh(self, algorithm, plaintext, key):
        info = ALGORITHMS[algorithm]
        self.title.set(f"Steps: {algorithm}" if self.inside else algorithm)

        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        try:
            encrypt_steps = info["steps"](plaintext, key)
            ciphertext = "".join(step["result"] for step in encrypt_steps)
            decrypt_steps = info["steps"](ciphertext, key, decrypt=True)
        except ValueError as error:
            self.text.insert("end", str(error), "warning")
        else:
            if algorithm == "Caesar":
                self._write_alphabet(key)
            self._write_alignment(algorithm, encrypt_steps)
            self._write_steps(algorithm, "Encryption", encrypt_steps, "+")
            self._write_steps(algorithm, "Decryption", decrypt_steps, "-")
        self.text.configure(state="disabled")

    def _write_alphabet(self, key):
        alphabet = string.ascii_uppercase
        shifted = ciphers.caesar_encrypt(alphabet, key)
        self.text.insert("end", "Alphabet\n", "heading")
        self.text.insert("end", "  Plain : ", "muted", alphabet + "\n", "",
                         "  Cipher: ", "muted", shifted + "\n", "char")

    def _write_alignment(self, algorithm, steps):
        shown = steps[:self.MAX_CHARS]
        visible = {"\n": "↵", "\t": "⇥"}

        text_row = "".join(visible.get(s["char"], s["char"]) for s in shown)
        result_row = "".join(visible.get(s["result"], s["result"]) for s in shown)

        self.text.insert("end", "Message\n", "heading")
        self.text.insert("end", "  Text  : ", "muted", text_row + "\n")
        if algorithm == "Vigenère":
            key_row = "".join(s["key_letter"] or " " for s in shown)
            self.text.insert("end", "  Key   : ", "muted", key_row + "\n", "muted")
        self.text.insert("end", "  Result: ", "muted", result_row + "\n", "char")

        if len(steps) > self.MAX_CHARS:
            self.text.insert("end", f"  (first {self.MAX_CHARS} of {len(steps)})\n", "muted")

    def _write_steps(self, algorithm, heading, steps, sign):
        self.text.insert("end", heading + "\n", "heading")
        for step in steps[:self.MAX_CHARS]:
            if step["is_letter"]:
                key_part = ""
                if step["key_letter"]:
                    key_part = f"key {step['key_letter']}={step['shift']:<2}  "
                maths = (f"({step['old_position']:>2} {sign} {step['shift']:>2}) mod 26 "
                         f"= {step['new_position']:>2}")
                self.text.insert("end", f"  {step['char']:<7}", "char",
                                 key_part, "muted",
                                 maths, "",
                                 "  →  ", "muted",
                                 step["result"] + "\n", "char")
            else:
                name = self.CHAR_NAMES.get(step["char"], step["char"])
                note = "unchanged"
                if algorithm == "Vigenère":
                    note += ", key stays"
                self.text.insert("end", f"  {name:<7}", "char", note + "\n", "muted")

        if len(steps) > self.MAX_CHARS:
            self.text.insert("end", f"  ... {len(steps) - self.MAX_CHARS} more\n", "muted")


def main():
    root = tk.Tk()
    EncryptionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
