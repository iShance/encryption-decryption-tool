"""
app.py
======
Tkinter GUI for the Encryption & Decryption Tool.

The GUI only handles user interaction (reading inputs, showing outputs,
showing error popups). All cipher logic and validation lives in
ciphers.py, so this file never does any encryption maths itself.

Run with:  python app.py
"""

import tkinter as tk
from tkinter import ttk, messagebox

import ciphers

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Each algorithm maps to its encrypt/decrypt functions and the key hint text.
# Adding a new cipher later would only need a new entry here.
ALGORITHMS = {
    "Caesar": {
        "encrypt": ciphers.caesar_encrypt,
        "decrypt": ciphers.caesar_decrypt,
        "hint": "Whole number 1–25  (e.g. 3)",
    },
    "Vigenère": {
        "encrypt": ciphers.vigenere_encrypt,
        "decrypt": ciphers.vigenere_decrypt,
        "hint": "Letters only A–Z  (e.g. LEMON)",
    },
}

# Colours and fonts (one place to change the whole look)
BG_COLOR = "#f4f6fb"          # window background
TEXT_BG = "#ffffff"           # editable text box background
READONLY_BG = "#eef1f7"       # read-only text box background
BORDER_COLOR = "#c9d1e3"
ACCENT = "#2f6fed"            # main button colour
ACCENT_HOVER = "#2458c4"
DARK_TEXT = "#1f2a44"
MUTED_TEXT = "#6b7489"

FONT = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_TITLE = ("Segoe UI", 18, "bold")
FONT_HINT = ("Segoe UI", 9, "italic")
FONT_MONO = ("Consolas", 11)  # monospace font makes the cipher text easy to compare

PAD = 12  # standard padding used everywhere for a consistent layout


class EncryptionApp:
    """The main application window."""

    def __init__(self, root):
        self.root = root
        self.root.title("Encryption & Decryption Tool")
        self.root.configure(bg=BG_COLOR)

        # Tkinter variables linked to the widgets
        self.algorithm = tk.StringVar(value="Caesar")
        self.key = tk.StringVar()
        self.hint = tk.StringVar(value=ALGORITHMS["Caesar"]["hint"])
        self.status = tk.StringVar(value="Choose an algorithm, enter text and a key, then press Encrypt.")

        self._setup_styles()
        self._build_widgets()

        # Fix the window at the size its contents need, and stop resizing
        self.root.update_idletasks()
        self.root.resizable(False, False)
        self._center_window()

        self.plaintext_box.focus_set()

    # ------------------------------------------------------------------
    # Look & layout
    # ------------------------------------------------------------------

    def _setup_styles(self):
        """Configure ttk styles for a clean, modern look."""
        style = ttk.Style(self.root)
        style.theme_use("clam")  # 'clam' is a built-in theme that allows custom colours

        style.configure("TFrame", background=BG_COLOR)
        style.configure("TLabel", background=BG_COLOR, foreground=DARK_TEXT, font=FONT)
        style.configure("Title.TLabel", font=FONT_TITLE)
        style.configure("Subtitle.TLabel", foreground=MUTED_TEXT)
        style.configure("Section.TLabel", font=FONT_BOLD)
        style.configure("Hint.TLabel", foreground=MUTED_TEXT, font=FONT_HINT)
        style.configure("Status.TLabel", foreground=MUTED_TEXT)

        style.configure("TLabelframe", background=BG_COLOR, bordercolor=BORDER_COLOR)
        style.configure("TLabelframe.Label", background=BG_COLOR, foreground=DARK_TEXT, font=FONT_BOLD)
        style.configure("TRadiobutton", background=BG_COLOR, foreground=DARK_TEXT, font=FONT)
        style.map("TRadiobutton", background=[("active", BG_COLOR)])
        style.configure("TEntry", padding=4)

        # Primary (blue) buttons: Encrypt / Decrypt
        style.configure("Accent.TButton", background=ACCENT, foreground="white",
                        font=FONT_BOLD, padding=(18, 6), borderwidth=0)
        style.map("Accent.TButton", background=[("active", ACCENT_HOVER)])

        # Secondary (outlined) button: Clear
        style.configure("Secondary.TButton", background=TEXT_BG, foreground=DARK_TEXT,
                        font=FONT_BOLD, padding=(18, 6), bordercolor=BORDER_COLOR)
        style.map("Secondary.TButton", background=[("active", READONLY_BG)])

    def _make_text_box(self, parent, read_only):
        """
        Create a multi-line text box with a vertical scrollbar.
        Read-only boxes get a grey background and are disabled so the
        user cannot type in them (only the program writes to them).
        """
        frame = ttk.Frame(parent)
        text = tk.Text(
            frame, height=3, width=64, wrap="word", font=FONT_MONO,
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
        """
        A row with a section title on the left and (optionally) an action
        button on the right, e.g.  "Plaintext ............ [Encrypt]".
        Putting the button on the title row keeps the window compact.
        """
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=(PAD // 2, 4))
        ttk.Label(row, text=title, style="Section.TLabel").pack(side="left", anchor="s")
        if button_text:
            ttk.Button(row, text=button_text, style="Accent.TButton",
                       command=command).pack(side="right")

    def _build_widgets(self):
        """Create and place every widget in the window."""
        main = ttk.Frame(self.root, padding=PAD * 2)
        main.pack(fill="both", expand=True)

        # --- Title ---------------------------------------------------------
        ttk.Label(main, text="Encryption & Decryption Tool", style="Title.TLabel").pack(anchor="w")
        ttk.Label(main, text="Classical ciphers: Caesar and Vigenère",
                  style="Subtitle.TLabel").pack(anchor="w", pady=(0, PAD))

        # --- 1. Algorithm selection + 3. Key input -------------------------
        settings = ttk.LabelFrame(main, text="Settings", padding=PAD)
        settings.pack(fill="x", pady=(0, PAD))

        ttk.Label(settings, text="Algorithm:").grid(row=0, column=0, sticky="w", padx=(0, PAD))
        for col, name in enumerate(ALGORITHMS, start=1):
            ttk.Radiobutton(settings, text=name, value=name, variable=self.algorithm,
                            command=self.on_algorithm_change).grid(row=0, column=col, sticky="w", padx=(0, PAD))

        ttk.Label(settings, text="Key:").grid(row=1, column=0, sticky="w", padx=(0, PAD), pady=(PAD, 0))
        self.key_entry = ttk.Entry(settings, textvariable=self.key, width=28, font=FONT_MONO)
        self.key_entry.grid(row=1, column=1, columnspan=2, sticky="w", pady=(PAD, 0))
        # The hint label changes when the algorithm changes (see on_algorithm_change)
        ttk.Label(settings, textvariable=self.hint, style="Hint.TLabel").grid(
            row=1, column=3, sticky="w", padx=(PAD, 0), pady=(PAD, 0))

        # --- 2. Plaintext input + 4. Encrypt button ------------------------
        self._section_header(main, "Plaintext", "Encrypt", self.encrypt)
        frame, self.plaintext_box = self._make_text_box(main, read_only=False)
        frame.pack(fill="x")

        # --- 5. Ciphertext output + 6. Decrypt button ----------------------
        self._section_header(main, "Ciphertext (read-only)", "Decrypt", self.decrypt)
        frame, self.ciphertext_box = self._make_text_box(main, read_only=True)
        frame.pack(fill="x")

        # --- 7. Decrypted text output --------------------------------------
        self._section_header(main, "Decrypted Text (read-only)")
        frame, self.decrypted_box = self._make_text_box(main, read_only=True)
        frame.pack(fill="x", pady=(0, PAD))

        # --- 8. Clear button + status line ---------------------------------
        bottom = ttk.Frame(main)
        bottom.pack(fill="x")
        ttk.Label(bottom, textvariable=self.status, style="Status.TLabel").pack(side="left")
        ttk.Button(bottom, text="Clear All", style="Secondary.TButton",
                   command=self.clear).pack(side="right")

    def _center_window(self):
        """Place the window in the middle of the screen."""
        width = self.root.winfo_reqwidth()
        height = self.root.winfo_reqheight()
        x = (self.root.winfo_screenwidth() - width) // 2
        y = (self.root.winfo_screenheight() - height) // 3
        self.root.geometry(f"{width}x{height}+{max(x, 0)}+{max(y, 0)}")

    # ------------------------------------------------------------------
    # Small helpers for reading / writing the text boxes
    # ------------------------------------------------------------------

    @staticmethod
    def _get_text(box):
        """Return the contents of a Text widget ("end-1c" skips Tk's extra newline)."""
        return box.get("1.0", "end-1c")

    @staticmethod
    def _set_readonly_text(box, value):
        """Write into a read-only box: unlock it, replace the text, lock it again."""
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", value)
        box.configure(state="disabled")

    def _show_error(self, message):
        """Show a validation error in a popup instead of crashing."""
        messagebox.showerror("Invalid input", message, parent=self.root)

    # ------------------------------------------------------------------
    # Event handlers (called when the user clicks something)
    # ------------------------------------------------------------------

    def on_algorithm_change(self):
        """Update the key hint when the user picks a different algorithm."""
        self.hint.set(ALGORITHMS[self.algorithm.get()]["hint"])
        self.status.set(f"{self.algorithm.get()} selected.")

    def encrypt(self):
        """Encrypt the plaintext box and show the result in the ciphertext box."""
        name = self.algorithm.get()
        try:
            result = ALGORITHMS[name]["encrypt"](self._get_text(self.plaintext_box), self.key.get())
        except ValueError as error:          # invalid text or key -> friendly popup
            self._show_error(str(error))
            return
        except Exception as error:           # safety net: the app must never crash
            self._show_error(f"Unexpected error: {error}")
            return

        self._set_readonly_text(self.ciphertext_box, result)
        self._set_readonly_text(self.decrypted_box, "")   # old decryption is now out of date
        self.status.set(f"Encrypted with {name}.")

    def decrypt(self):
        """Decrypt the ciphertext box and show the result in the decrypted box."""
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
        self.status.set(f"Decrypted with {name}.")

    def clear(self):
        """Clear every input and output field."""
        self.plaintext_box.delete("1.0", "end")
        self.key.set("")
        self._set_readonly_text(self.ciphertext_box, "")
        self._set_readonly_text(self.decrypted_box, "")
        self.status.set("All fields cleared.")
        self.plaintext_box.focus_set()


def main():
    root = tk.Tk()
    EncryptionApp(root)
    root.mainloop()


# Only start the GUI when this file is run directly (not when imported by a test)
if __name__ == "__main__":
    main()
