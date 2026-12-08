"""
app.py
======
Tkinter GUI for the Encryption & Decryption Tool.

The GUI only handles user interaction (reading inputs, showing outputs,
showing error popups). All cipher logic and validation lives in
ciphers.py, so this file never does any encryption maths itself.

It has two windows:
    * EncryptionApp - the main window (inputs, buttons, outputs)
    * StepsPanel    - the optional "Show Steps" panel that docks beside
                      the main window and explains the cipher live

Run with:  python app.py
"""

import string
import tkinter as tk
from tkinter import ttk, messagebox

import ciphers

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Each algorithm maps to its functions, the key hint text, and a short
# plain-English rule shown in the Steps panel.
# Adding a new cipher later would only need a new entry here.
ALGORITHMS = {
    "Caesar": {
        "encrypt": ciphers.caesar_encrypt,
        "decrypt": ciphers.caesar_decrypt,
        "steps": ciphers.caesar_steps,
        "hint": "Whole number 1–25  (e.g. 3)",
        "rule": ("Every letter moves forward by the key, the same amount each time. "
                 "Letters are numbered A=0 to Z=25, and \"mod 26\" wraps Z back round to A. "
                 "Decryption moves each letter back by the key."),
    },
    "Vigenère": {
        "encrypt": ciphers.vigenere_encrypt,
        "decrypt": ciphers.vigenere_decrypt,
        "steps": ciphers.vigenere_steps,
        "hint": "Letters only A–Z  (e.g. LEMON)",
        "rule": ("Each letter is shifted by the matching letter of the key (A=0 to Z=25), "
                 "and the key repeats along the message. Non-letters are copied unchanged "
                 "and do not use up a key letter. Decryption subtracts the same shifts."),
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
WARNING_TEXT = "#b45309"      # amber, for problems shown inside the Steps panel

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
        self.status = tk.StringVar(value="Enter text and a key, then press Encrypt.")
        self.steps_panel = None  # the "Show Steps" window, or None when it is closed

        self._setup_styles()
        self._build_widgets()

        # Fix the window at the size its contents need, and stop resizing
        self.root.update_idletasks()
        self.root.resizable(False, False)
        self._center_window()

        # Live updates for the Steps panel: refresh whenever the text or key changes
        self.plaintext_box.bind("<KeyRelease>", self.refresh_steps)
        self.key.trace_add("write", self.refresh_steps)
        # Keep the Steps panel beside the main window when the main window moves
        self.root.bind("<Configure>", self._on_main_window_moved)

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
        style.configure("PanelTitle.TLabel", font=("Segoe UI", 14, "bold"))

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

        # --- 8. Clear button + Show Steps button + status line -------------
        bottom = ttk.Frame(main)
        bottom.pack(fill="x")
        ttk.Label(bottom, textvariable=self.status, style="Status.TLabel").pack(side="left")
        ttk.Button(bottom, text="Clear All", style="Secondary.TButton",
                   command=self.clear).pack(side="right")
        self.steps_button = ttk.Button(bottom, text="Show Steps ▶", style="Secondary.TButton",
                                       command=self.toggle_steps)
        self.steps_button.pack(side="right", padx=(0, 8))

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
        self.refresh_steps()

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
        self.refresh_steps()
        self.plaintext_box.focus_set()

    # ------------------------------------------------------------------
    # "Show Steps" panel
    # ------------------------------------------------------------------

    def toggle_steps(self):
        """Open the Steps panel if it is closed, or close it if it is open."""
        if self.steps_panel is None:
            self.steps_panel = StepsPanel(self)
            self.steps_button.configure(text="Hide Steps ◀")
            self.refresh_steps()
        else:
            self.steps_panel.window.destroy()
            self.steps_panel = None
            self.steps_button.configure(text="Show Steps ▶")

    def refresh_steps(self, *_):
        """Redraw the Steps panel with the current input (does nothing if it is closed)."""
        if self.steps_panel is not None:
            self.steps_panel.refresh(self.algorithm.get(),
                                     self._get_text(self.plaintext_box),
                                     self.key.get())

    def _on_main_window_moved(self, event):
        """Move the Steps panel along with the main window."""
        # <Configure> also fires for every widget inside the window; we only
        # care about the main window itself.
        if event.widget is self.root and self.steps_panel is not None:
            self.steps_panel.follow_main_window()


class StepsPanel:
    """
    The "Show Steps" window. It docks beside the main window and explains,
    character by character, how the current plaintext is encrypted and then
    decrypted again. It refreshes live as the user types.

    Every number comes from ciphers.caesar_steps / ciphers.vigenere_steps,
    so this class only FORMATS the steps. It does no cipher maths itself.
    """

    WIDTH = 520       # panel width in pixels
    GAP = 10          # space between the main window and the panel
    MAX_CHARS = 40    # explain at most this many characters, to keep it readable

    # How to name characters that are invisible in the step list
    CHAR_NAMES = {" ": "space", "\n": "newline", "\t": "tab"}

    def __init__(self, app):
        self.app = app
        self.window = tk.Toplevel(app.root)
        self.window.title("How it works")
        self.window.configure(bg=BG_COLOR)
        self.window.transient(app.root)   # stays with the main window
        self.window.minsize(380, 300)
        # Closing the panel with its X button works like clicking "Hide Steps"
        self.window.protocol("WM_DELETE_WINDOW", app.toggle_steps)

        self.title = tk.StringVar()
        self.rule = tk.StringVar()
        self._build_widgets()
        self.dock_beside_main_window()

    def _build_widgets(self):
        frame = ttk.Frame(self.window, padding=PAD * 2)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, textvariable=self.title, style="PanelTitle.TLabel").pack(anchor="w")
        ttk.Label(frame, textvariable=self.rule, wraplength=self.WIDTH - 4 * PAD,
                  justify="left").pack(anchor="w", pady=(4, PAD))
        # Packed before the text box (at the bottom) so the text box cannot push it away
        ttk.Label(frame, text="Updates live as you change the text, key or algorithm.",
                  style="Status.TLabel").pack(side="bottom", anchor="w", pady=(6, 0))

        box_frame = ttk.Frame(frame)
        box_frame.pack(fill="both", expand=True)
        self.text = tk.Text(
            box_frame, wrap="none", font=("Consolas", 10), bg=TEXT_BG, fg=DARK_TEXT,
            relief="flat", padx=10, pady=8,
            highlightthickness=1, highlightbackground=BORDER_COLOR,
        )
        scrollbar = ttk.Scrollbar(box_frame, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=scrollbar.set)
        self.text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Text styles ("tags") used when writing into the box
        self.text.tag_configure("heading", font=FONT_BOLD, spacing1=8, spacing3=4)
        self.text.tag_configure("char", foreground=ACCENT, font=("Consolas", 10, "bold"))
        self.text.tag_configure("muted", foreground=MUTED_TEXT)
        self.text.tag_configure("warning", foreground=WARNING_TEXT, font=FONT_BOLD)
        self.text.configure(state="disabled")

    # --- Positioning ------------------------------------------------------

    def dock_beside_main_window(self):
        """Open the panel to the right of the main window, sliding the main window left if needed."""
        root = self.app.root
        root.update_idletasks()
        screen_width = root.winfo_screenwidth()
        pair_width = self._main_window_outer_width() + self.GAP + self.WIDTH

        if root.winfo_x() + pair_width > screen_width:      # not enough room on the right
            root.geometry(f"+{max(0, screen_width - pair_width)}+{root.winfo_y()}")
            root.update_idletasks()

        x = root.winfo_x() + self._main_window_outer_width() + self.GAP
        self.window.geometry(f"{self.WIDTH}x{root.winfo_height()}+{x}+{root.winfo_y()}")

    def follow_main_window(self):
        """Keep the panel next to the main window after the main window is moved."""
        root = self.app.root
        x = root.winfo_x() + self._main_window_outer_width() + self.GAP
        self.window.geometry(f"+{x}+{root.winfo_y()}")

    def _main_window_outer_width(self):
        """Width of the main window including its left and right borders."""
        root = self.app.root
        border = root.winfo_rootx() - root.winfo_x()
        return root.winfo_width() + 2 * border

    # --- Content ----------------------------------------------------------

    def refresh(self, algorithm, plaintext, key):
        """Rebuild the explanation for the current algorithm, text and key."""
        info = ALGORITHMS[algorithm]
        self.title.set(f"How {algorithm} works")
        self.rule.set(info["rule"])

        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        try:
            # Encrypt the plaintext, then decrypt the result again, step by step
            encrypt_steps = info["steps"](plaintext, key)
            ciphertext = "".join(step["result"] for step in encrypt_steps)
            decrypt_steps = info["steps"](ciphertext, key, decrypt=True)
        except ValueError as error:
            # While the user is still typing, show the problem here (no popup)
            self.text.insert("end", f"⚠ {error}", "warning")
        else:
            if algorithm == "Caesar":
                self._write_alphabet(key)
            self._write_alignment(algorithm, encrypt_steps)
            self._write_steps(algorithm, "1) Encryption: plaintext → ciphertext", encrypt_steps, "+")
            self._write_steps(algorithm, "2) Decryption: ciphertext → plaintext", decrypt_steps, "-")
        self.text.configure(state="disabled")

    def _write_alphabet(self, key):
        """Caesar only: show the whole alphabet and where each letter goes."""
        alphabet = string.ascii_uppercase
        shifted = ciphers.caesar_encrypt(alphabet, key)
        self.text.insert("end", f"Alphabet shifted by {key.strip()}\n", "heading")
        self.text.insert("end", "  Plain : ", "muted", alphabet + "\n", "",
                         "  Cipher: ", "muted", shifted + "\n", "char")

    def _write_alignment(self, algorithm, steps):
        """Show the message, the key letter used for each letter, and the result, lined up."""
        shown = steps[:self.MAX_CHARS]
        visible = {"\n": "↵", "\t": "⇥"}   # one-character symbols keep the columns aligned

        text_row = "".join(visible.get(s["char"], s["char"]) for s in shown)
        result_row = "".join(visible.get(s["result"], s["result"]) for s in shown)

        self.text.insert("end", "Your message\n", "heading")
        self.text.insert("end", "  Text  : ", "muted", text_row + "\n")
        if algorithm == "Vigenère":
            key_row = "".join(s["key_letter"] or " " for s in shown)
            self.text.insert("end", "  Key   : ", "muted", key_row + "\n", "muted")
        self.text.insert("end", "  Result: ", "muted", result_row + "\n", "char")

        if len(steps) > self.MAX_CHARS:
            self.text.insert("end", f"  (showing the first {self.MAX_CHARS} of {len(steps)} characters)\n",
                             "muted")

    def _write_steps(self, algorithm, heading, steps, sign):
        """Write one line per character, e.g.  H   ( 7 + 3) mod 26 = 10  →  K"""
        self.text.insert("end", heading + "\n", "heading")
        for step in steps[:self.MAX_CHARS]:
            if step["is_letter"]:
                key_part = ""
                if step["key_letter"]:                       # Vigenère: which key letter is used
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
                note = "not a letter, copied as-is"
                if algorithm == "Vigenère":
                    note += " (key stays)"
                self.text.insert("end", f"  {name:<7}", "char", note + "\n", "muted")

        if len(steps) > self.MAX_CHARS:
            self.text.insert("end", f"  ... {len(steps) - self.MAX_CHARS} more characters\n", "muted")


def main():
    root = tk.Tk()
    EncryptionApp(root)
    root.mainloop()


# Only start the GUI when this file is run directly (not when imported by a test)
if __name__ == "__main__":
    main()
