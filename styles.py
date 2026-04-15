"""
styles.py – Color palette, fonts, and ttk theme configuration for Stock Smart.
"""
from tkinter import ttk
import tkinter as tk

# ── Palette ───────────────────────────────────────────────────────────────────
PRIMARY       = "#E8650A"
PRIMARY_DARK  = "#C4540A"
PRIMARY_LIGHT = "#FF9A4D"
SECONDARY     = "#2C3E50"
BG            = "#F0F2F5"
CARD          = "#FFFFFF"
TEXT          = "#2C2C2C"
TEXT_MUTED    = "#7F8C8D"
WHITE         = "#FFFFFF"
SUCCESS       = "#27AE60"
DANGER        = "#E74C3C"
WARNING       = "#F39C12"
INFO          = "#3498DB"
BORDER        = "#DDE0E4"
NAV_BG        = "#E8650A"
HEADER_BG     = "#C4540A"
TABLE_ALT     = "#FFF5EE"
TABLE_SEL     = "#FFD0A8"
INPUT_BG      = "#FAFAFA"
LABEL_BG      = "#FFF0E6"

# ── Fonts ─────────────────────────────────────────────────────────────────────
F_TITLE    = ("Segoe UI", 20, "bold")
F_SUBTITLE = ("Segoe UI", 13, "bold")
F_HEADING  = ("Segoe UI", 11, "bold")
F_BODY     = ("Segoe UI", 10)
F_BOLD     = ("Segoe UI", 10, "bold")
F_SMALL    = ("Segoe UI", 9)
F_NAV      = ("Segoe UI", 10, "bold")
F_BTN      = ("Segoe UI", 9,  "bold")
F_LOGO     = ("Segoe UI", 16, "bold")
F_HUGE     = ("Segoe UI", 28, "bold")
F_CARD_VAL = ("Segoe UI", 22, "bold")
F_CARD_LBL = ("Segoe UI", 9)


def configure(root):
    """Apply global ttk styles."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    # ── Treeview ──────────────────────────────────────────────────────────────
    style.configure("App.Treeview",
                    background=CARD, fieldbackground=CARD,
                    rowheight=28, font=F_BODY,
                    borderwidth=0, relief="flat")
    style.configure("App.Treeview.Heading",
                    background=PRIMARY, foreground=WHITE,
                    font=F_BTN, relief="flat", padding=(8, 5))
    style.map("App.Treeview",
              background=[("selected", TABLE_SEL)],
              foreground=[("selected", TEXT)])
    style.map("App.Treeview.Heading",
              background=[("active", PRIMARY_DARK)])

    # ── Entry ─────────────────────────────────────────────────────────────────
    style.configure("TEntry",
                    fieldbackground=INPUT_BG, borderwidth=1,
                    relief="solid", padding=4)

    # ── Combobox ──────────────────────────────────────────────────────────────
    style.configure("TCombobox",
                    fieldbackground=INPUT_BG, borderwidth=1)

    # ── Scrollbar ─────────────────────────────────────────────────────────────
    style.configure("Vertical.TScrollbar",   troughcolor=BG, background=PRIMARY_LIGHT)
    style.configure("Horizontal.TScrollbar", troughcolor=BG, background=PRIMARY_LIGHT)


# ── Reusable widget helpers ───────────────────────────────────────────────────
def btn(parent, text, command, bg=PRIMARY, fg=WHITE,
        font=F_BTN, padx=18, pady=6, **kw):
    b = tk.Button(parent, text=text, command=command,
                  bg=bg, fg=fg, activebackground=PRIMARY_DARK,
                  activeforeground=WHITE, font=font,
                  relief="flat", cursor="hand2",
                  padx=padx, pady=pady, **kw)
    b.bind("<Enter>", lambda e: b.config(bg=PRIMARY_DARK if bg == PRIMARY else bg))
    b.bind("<Leave>", lambda e: b.config(bg=bg))
    return b


def lbl(parent, text, font=F_BODY, fg=TEXT, bg=CARD, **kw):
    return tk.Label(parent, text=text, font=font, fg=fg, bg=bg, **kw)


def section_frame(parent, title, bg=CARD):
    """Labeled section box."""
    outer = tk.LabelFrame(parent, text=f"  {title}  ",
                          font=F_BTN, fg=WHITE, bg=PRIMARY,
                          relief="flat", bd=2,
                          labelanchor="nw")
    inner = tk.Frame(outer, bg=bg)
    inner.pack(fill="both", expand=True, padx=6, pady=6)
    return outer, inner


def scrolled_tree(parent, columns, heights=14, bg=CARD):
    frame = tk.Frame(parent, bg=bg)
    vsb = ttk.Scrollbar(frame, orient="vertical")
    hsb = ttk.Scrollbar(frame, orient="horizontal")
    tree = ttk.Treeview(frame, columns=columns, show="headings",
                        style="App.Treeview", height=heights,
                        yscrollcommand=vsb.set, xscrollcommand=hsb.set)
    vsb.config(command=tree.yview)
    hsb.config(command=tree.xview)
    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)
    return frame, tree


def tag_rows(tree, rows_data):
    """Insert rows with alternating background tags."""
    for i, row in enumerate(rows_data):
        tag = "even" if i % 2 == 0 else "odd"
        tree.insert("", "end", values=row, tags=(tag,))
    tree.tag_configure("even", background=CARD)
    tree.tag_configure("odd",  background=TABLE_ALT)
