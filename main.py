"""
main.py – Punto de entrada de Stock Smart
Ejecutar:  python main.py
"""
import sys
import os

# Ensure the project root is on sys.path so sub-modules resolve correctly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import tkinter as tk
import styles
import database as db
from views.login_view    import LoginView
from views.main_window   import MainWindow


def main():
    db.init_db()

    root = tk.Tk()
    root.title("Stock Smart — Gestión de Inventario")
    root.geometry("1280x780")
    root.minsize(1024, 640)
    root.configure(bg=styles.PRIMARY)

    # Apply ttk theme
    styles.configure(root)

    # Center window on screen
    root.update_idletasks()
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    x = (sw - 1280) // 2
    y = (sh - 780)  // 2
    root.geometry(f"1280x780+{x}+{y}")

    _frame = [None]

    def show_login():
        if _frame[0]:
            _frame[0].destroy()
        login = LoginView(root, on_success=on_login)
        login.pack(fill="both", expand=True)
        _frame[0] = login

    def on_login(user):
        if _frame[0]:
            _frame[0].destroy()
        mw = MainWindow(root, user, on_logout=show_login)
        mw.pack(fill="both", expand=True)
        _frame[0] = mw

    show_login()
    root.mainloop()


if __name__ == "__main__":
    main()
