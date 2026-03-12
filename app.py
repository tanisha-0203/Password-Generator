import tkinter as tk
from tkinter import messagebox
import secrets
import string
import math
import json
import os
import random

# --- CONFIGURATION (Change colors and fonts here) ---
CONFIG_FILE = "config.json"

# Modern Dark Theme Colors
BG_COLOR = "#0f172a"          # App background (slate-900)
PANEL_BG = "#1e293b"          # Sections background (slate-800)
FG_COLOR = "#f8fafc"          # Main text (slate-50)
TEXT_DIM = "#94a3b8"          # Subtitles / dim text (slate-400)
ACCENT_COLOR = "#38bdf8"      # Primary buttons / highlights (sky-400)
BTN_HOVER = "#0ea5e9"         # Button hover color (sky-500)
INPUT_BG = "#020617"          # Input fields (slate-950)

# Status Colors
C_WEAK = "#f87171"            # Red
C_MED = "#fbbf24"             # Amber
C_STRONG = "#34d399"          # Emerald
C_VSTRONG = "#818cf8"         # Indigo
SUCCESS_COLOR = "#4ade80"

# Fonts
FONT_MAIN = ("Segoe UI", 10)
FONT_TITLE = ("Segoe UI", 18, "bold")
FONT_PASS = ("Consolas", 16)
FONT_BOLD = ("Segoe UI", 10, "bold")

class PasswordApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Password Generator Pro")
        self.root.geometry("450x850") # Taller window for more options
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        # Variables
        self.history = []
        self.sys_random = random.SystemRandom() # Cryptographically secure standard random

        self.length_var = tk.IntVar(value=16)
        self.upper_var = tk.BooleanVar(value=True)
        self.lower_var = tk.BooleanVar(value=True)
        self.digits_var = tk.BooleanVar(value=True)
        self.symbols_var = tk.BooleanVar(value=True)
        
        self.exclude_sim_var = tk.BooleanVar(value=False)
        self.exclude_amb_var = tk.BooleanVar(value=False)
        self.show_pass_var = tk.BooleanVar(value=True)

        self.load_settings()
        self.setup_ui()
        self.generate() # Auto-generate on launch

    def load_settings(self):
        """Loads saved settings from JSON file if it exists."""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    data = json.load(f)
                    self.length_var.set(data.get("length", 16))
                    self.upper_var.set(data.get("upper", True))
                    self.lower_var.set(data.get("lower", True))
                    self.digits_var.set(data.get("digits", True))
                    self.symbols_var.set(data.get("symbols", True))
                    self.exclude_sim_var.set(data.get("exclude_sim", False))
                    self.exclude_amb_var.set(data.get("exclude_amb", False))
            except Exception:
                pass # Fallback to defaults if file is corrupted

    def save_settings(self):
        """Saves current settings into a compact JSON file."""
        data = {
            "length": self.length_var.get(),
            "upper": self.upper_var.get(),
            "lower": self.lower_var.get(),
            "digits": self.digits_var.get(),
            "symbols": self.symbols_var.get(),
            "exclude_sim": self.exclude_sim_var.get(),
            "exclude_amb": self.exclude_amb_var.get(),
        }
        try:
            with open(CONFIG_FILE, "w") as f:
                json.dump(data, f)
        except Exception:
            pass

    def setup_ui(self):
        """Builds all the sections of the UI."""
        main_pad = 15
        
        # --- 1. Header ---
        header = tk.Frame(self.root, bg=BG_COLOR)
        header.pack(fill=tk.X, padx=main_pad, pady=(15, 10))
        tk.Label(header, text="🔒 Password Generator", font=FONT_TITLE, bg=BG_COLOR, fg=FG_COLOR).pack(anchor=tk.W)
        tk.Label(header, text="Generate secure passwords instantly", font=FONT_MAIN, bg=BG_COLOR, fg=TEXT_DIM).pack(anchor=tk.W)

        # --- 2. Password Display ---
        disp_frame = tk.Frame(self.root, bg=PANEL_BG, padx=15, pady=15)
        disp_frame.pack(fill=tk.X, padx=main_pad, pady=5)

        self.pass_entry = tk.Entry(disp_frame, font=FONT_PASS, bg=INPUT_BG, fg=FG_COLOR, 
                                   relief=tk.FLAT, justify=tk.CENTER, insertbackground=FG_COLOR)
        self.pass_entry.pack(fill=tk.X, ipady=8, pady=(0, 10))

        # Pass metadata (strength, entropy)
        meta_frame = tk.Frame(disp_frame, bg=PANEL_BG)
        meta_frame.pack(fill=tk.X)
        self.lbl_strength = tk.Label(meta_frame, text="Strength: ---", font=FONT_BOLD, bg=PANEL_BG, fg=TEXT_DIM)
        self.lbl_strength.pack(side=tk.LEFT)
        self.lbl_entropy = tk.Label(meta_frame, text="Entropy: 0 bits", font=FONT_MAIN, bg=PANEL_BG, fg=TEXT_DIM)
        self.lbl_entropy.pack(side=tk.RIGHT)

        # Copy & Visibility Buttons
        btn_frame = tk.Frame(disp_frame, bg=PANEL_BG)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.btn_copy = tk.Button(btn_frame, text="Copy Password", font=FONT_BOLD, bg=ACCENT_COLOR, fg=BG_COLOR,
                                  activebackground=BTN_HOVER, activeforeground=BG_COLOR, relief=tk.FLAT,
                                  cursor="hand2", command=self.copy_password)
        self.btn_copy.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))

        cb_show = tk.Checkbutton(btn_frame, text="Show", variable=self.show_pass_var, font=FONT_MAIN,
                                 bg=PANEL_BG, fg=FG_COLOR, selectcolor=INPUT_BG, activebackground=PANEL_BG,
                                 activeforeground=FG_COLOR, cursor="hand2", command=self.toggle_visibility)
        cb_show.pack(side=tk.RIGHT)

        # Copy Confirmation Label
        self.lbl_copy_msg = tk.Label(disp_frame, text="", font=FONT_MAIN, bg=PANEL_BG, fg=SUCCESS_COLOR)
        self.lbl_copy_msg.pack(pady=(5,0))

        # --- 3. Presets ---
        preset_frame = tk.Frame(self.root, bg=BG_COLOR)
        preset_frame.pack(fill=tk.X, padx=main_pad, pady=10)
        
        tk.Button(preset_frame, text="Easy to Read", bg=PANEL_BG, fg=FG_COLOR, relief=tk.FLAT, cursor="hand2", command=lambda: self.apply_preset('easy')).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        tk.Button(preset_frame, text="Strong", bg=PANEL_BG, fg=FG_COLOR, relief=tk.FLAT, cursor="hand2", command=lambda: self.apply_preset('strong')).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        tk.Button(preset_frame, text="Very Strong", bg=PANEL_BG, fg=FG_COLOR, relief=tk.FLAT, cursor="hand2", command=lambda: self.apply_preset('very')).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        tk.Button(preset_frame, text="PIN", bg=PANEL_BG, fg=FG_COLOR, relief=tk.FLAT, cursor="hand2", command=lambda: self.apply_preset('pin')).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        # --- 4. Settings Section ---
        settings_frame = tk.LabelFrame(self.root, text="Settings", font=FONT_BOLD, bg=BG_COLOR, fg=TEXT_DIM, padx=10, pady=10, bd=1)
        settings_frame.pack(fill=tk.X, padx=main_pad, pady=5)

        # Length Slider
        len_frame = tk.Frame(settings_frame, bg=BG_COLOR)
        len_frame.pack(fill=tk.X, pady=(0, 10))
        tk.Label(len_frame, text="Length:", font=FONT_MAIN, bg=BG_COLOR, fg=FG_COLOR).pack(side=tk.LEFT)
        self.lbl_len_val = tk.Label(len_frame, text=str(self.length_var.get()), font=FONT_BOLD, bg=BG_COLOR, fg=ACCENT_COLOR)
        self.lbl_len_val.pack(side=tk.RIGHT)
        
        slider = tk.Scale(settings_frame, from_=4, to=64, orient=tk.HORIZONTAL, variable=self.length_var,
                          showvalue=0, bg=BG_COLOR, fg=FG_COLOR, highlightthickness=0, troughcolor=INPUT_BG,
                          activebackground=ACCENT_COLOR, command=self.on_setting_changed)
        slider.pack(fill=tk.X, pady=(0, 10))

        # Checkboxes 
        cb_opts = [
            ("Uppercase (A-Z)", self.upper_var),
            ("Lowercase (a-z)", self.lower_var),
            ("Numbers (0-9)", self.digits_var),
            ("Symbols (!@#$)", self.symbols_var),
            ("Exclude Similar (I,l,1,O,0)", self.exclude_sim_var),
            ("Exclude Ambiguous ({}[]()/\\'\"`,;:.<>)", self.exclude_amb_var),
        ]
        
        for text, var in cb_opts:
            cb = tk.Checkbutton(settings_frame, text=text, variable=var, font=FONT_MAIN,
                                bg=BG_COLOR, fg=FG_COLOR, selectcolor=INPUT_BG,
                                activebackground=BG_COLOR, activeforeground=FG_COLOR,
                                cursor="hand2", command=self.on_setting_changed)
            cb.pack(anchor=tk.W, pady=2)

        # --- 5. Actions ---
        action_frame = tk.Frame(self.root, bg=BG_COLOR)
        action_frame.pack(fill=tk.X, padx=main_pad, pady=15)
        
        tk.Button(action_frame, text="🔄 Regenerate", font=FONT_BOLD, bg=PANEL_BG, fg=FG_COLOR,
                  activebackground=INPUT_BG, activeforeground=FG_COLOR, relief=tk.FLAT,
                  cursor="hand2", command=self.generate).pack(fill=tk.X, ipady=8)

        # --- 6. History ---
        hist_frame = tk.LabelFrame(self.root, text="History (Click to reuse)", font=FONT_BOLD, bg=BG_COLOR, fg=TEXT_DIM, padx=5, pady=5, bd=1)
        hist_frame.pack(fill=tk.X, padx=main_pad, pady=5)
        
        self.list_hist = tk.Listbox(hist_frame, height=5, font=("Consolas", 10), bg=INPUT_BG, fg=FG_COLOR,
                                    relief=tk.FLAT, selectbackground=PANEL_BG, selectforeground=ACCENT_COLOR)
        self.list_hist.pack(fill=tk.BOTH)
        self.list_hist.bind('<<ListboxSelect>>', self.on_history_click)

        # Footer
        tk.Label(self.root, text="Local offline generation", font=("Segoe UI", 8), bg=BG_COLOR, fg=TEXT_DIM).pack(side=tk.BOTTOM, pady=10)

    def toggle_visibility(self):
        """Shows or masks the password field."""
        if self.show_pass_var.get():
            self.pass_entry.config(show="")
        else:
            self.pass_entry.config(show="*")

    def on_setting_changed(self, *_):
        """Called when slider or checkboxes are clicked. Saves and regenerates."""
        self.lbl_len_val.config(text=str(self.length_var.get()))
        self.save_settings()
        self.generate()

    def apply_preset(self, preset):
        """Sets checkboxes and length based on selected preset."""
        self.exclude_sim_var.set(False)
        self.exclude_amb_var.set(False)
        
        if preset == 'easy':
            self.length_var.set(12)
            self.upper_var.set(True); self.lower_var.set(True); self.digits_var.set(True); self.symbols_var.set(False)
            self.exclude_sim_var.set(True)
        elif preset == 'strong':
            self.length_var.set(16)
            self.upper_var.set(True); self.lower_var.set(True); self.digits_var.set(True); self.symbols_var.set(True)
        elif preset == 'very':
            self.length_var.set(24)
            self.upper_var.set(True); self.lower_var.set(True); self.digits_var.set(True); self.symbols_var.set(True)
        elif preset == 'pin':
            self.length_var.set(6)
            self.upper_var.set(False); self.lower_var.set(False); self.digits_var.set(True); self.symbols_var.set(False)
            
        self.on_setting_changed()

    def generate(self):
        """Core engine: generates password guaranteeing included classes and exclusions."""
        length = self.length_var.get()
        
        # Define character sets
        upper = string.ascii_uppercase
        lower = string.ascii_lowercase
        digits = string.digits
        symbols = "!@#$%^&*()_+-=[]{}|;':\",./<>?\\`~"

        # Apply exclusions
        if self.exclude_sim_var.get():
            similar = "Il1O0"
            upper = "".join(c for c in upper if c not in similar)
            lower = "".join(c for c in lower if c not in similar)
            digits = "".join(c for c in digits if c not in similar)
            
        if self.exclude_amb_var.get():
            ambiguous = "{}[]()/\\'\"`,;:.<>"
            symbols = "".join(c for c in symbols if c not in ambiguous)

        # Build active pool and requirements
        pool = ""
        required_chars = []
        categories_used = 0

        if self.upper_var.get() and upper:
            pool += upper
            required_chars.append(secrets.choice(upper))
            categories_used += 1
        if self.lower_var.get() and lower:
            pool += lower
            required_chars.append(secrets.choice(lower))
            categories_used += 1
        if self.digits_var.get() and digits:
            pool += digits
            required_chars.append(secrets.choice(digits))
            categories_used += 1
        if self.symbols_var.get() and symbols:
            pool += symbols
            required_chars.append(secrets.choice(symbols))
            categories_used += 1

        if not pool:
            self.update_display("Select at least 1 option", 0, 0)
            return

        # If length is smaller than required types, adjust requirement
        if length < len(required_chars):
            required_chars = required_chars[:length]

        # Fill the rest with random chars from the combined pool
        remaining = length - len(required_chars)
        random_chars = [secrets.choice(pool) for _ in range(remaining)]
        
        # Combine and securely shuffle
        password_chars = required_chars + random_chars
        self.sys_random.shuffle(password_chars)
        password = "".join(password_chars)

        # Metrics
        entropy = math.log2(len(pool) ** length) if pool else 0
        self.update_display(password, entropy, categories_used)
        self.add_to_history(password)

    def update_display(self, password, entropy, categories_used):
        """Updates text fields, entropy, and strength labels."""
        self.pass_entry.config(state=tk.NORMAL)
        self.pass_entry.delete(0, tk.END)
        self.pass_entry.insert(0, password)
        self.toggle_visibility()
        
        self.lbl_copy_msg.config(text="") # Clear copy message
        
        # Calculate Strength
        lbl_clr = TEXT_DIM
        pwd_len = self.length_var.get()
        
        # Avoid showing strength calculation for error messages
        if "Select" in password:
            strength_txt = "---"
        elif entropy < 40 or pwd_len < 8:
            strength_txt, lbl_clr = "Weak", C_WEAK
        elif entropy < 60 or pwd_len < 12:
            strength_txt, lbl_clr = "Medium", C_MED
        elif entropy < 80:
            strength_txt, lbl_clr = "Strong", C_STRONG
        else:
            strength_txt, lbl_clr = "Very Strong", C_VSTRONG
            
        self.lbl_entropy.config(text=f"Entropy: {int(entropy)} bits")
        self.lbl_strength.config(text=f"Strength: {strength_txt}", fg=lbl_clr)

    def copy_password(self):
        """Copies password and triggers clear-clipboard delay."""
        pwd = self.pass_entry.get()
        if "Select" in pwd or not pwd:
            return
            
        self.root.clipboard_clear()
        self.root.clipboard_append(pwd)
        self.root.update()
        
        self.lbl_copy_msg.config(text="Copied to clipboard!")
        
        # Auto-clear clipboard after 20 seconds
        self.root.after(20000, self.auto_clear_clipboard)

    def auto_clear_clipboard(self):
        """Clears clipboard automatically."""
        try:
            current_clipboard = self.root.clipboard_get()
            if current_clipboard == self.pass_entry.get():
                self.root.clipboard_clear()
                self.lbl_copy_msg.config(text="Clipboard auto-cleared.", fg=TEXT_DIM)
        except tk.TclError:
            pass # Clipboard already empty

    def add_to_history(self, pwd):
        """Maintains the 5-item password history listbox."""
        if "Select" in pwd:
            return
        if pwd in self.history:
            self.history.remove(pwd)
        self.history.insert(0, pwd)
        self.history = self.history[:5] # Keep length at 5
        
        self.list_hist.delete(0, tk.END)
        for p in self.history:
            # Mask history if visibility is off, else show
            if not self.show_pass_var.get():
                self.list_hist.insert(tk.END, "*" * len(p))
            else:
                self.list_hist.insert(tk.END, p)

    def on_history_click(self, event):
        """Allows clicking a history item to reload it."""
        selection = self.list_hist.curselection()
        if selection:
            idx = selection[0]
            pwd = self.history[idx]
            
            # Put it back in the main view
            self.pass_entry.config(state=tk.NORMAL, show="")
            self.pass_entry.delete(0, tk.END)
            self.pass_entry.insert(0, pwd)
            self.toggle_visibility()
            
            self.lbl_copy_msg.config(text="")
            self.list_hist.selection_clear(0, tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordApp(root)
    root.mainloop()
