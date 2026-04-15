import tkinter as tk
from tkinter import ttk
import styles
import database as db


class LoginView(tk.Frame):
    def __init__(self, parent, on_success):
        super().__init__(parent, bg=styles.PRIMARY)
        self.on_success = on_success
        self._build()

    def _build(self):
        # ── Card container ────────────────────────────────────────────────────
        card = tk.Frame(self, bg=styles.CARD, relief="flat",
                        highlightbackground=styles.BORDER,
                        highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=440, height=520)

        # ── Header strip ─────────────────────────────────────────────────────
        hdr = tk.Frame(card, bg=styles.PRIMARY, height=140)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="⚡", font=("Segoe UI", 42),
                 bg=styles.PRIMARY, fg=styles.WHITE).pack(pady=(18, 0))
        tk.Label(hdr, text="Stock Smart", font=styles.F_LOGO,
                 bg=styles.PRIMARY, fg=styles.WHITE).pack()
        tk.Label(hdr, text="Componentes Electrónicos", font=styles.F_SMALL,
                 bg=styles.PRIMARY, fg="#FFD0A8").pack()

        # ── Form ─────────────────────────────────────────────────────────────
        form = tk.Frame(card, bg=styles.CARD, padx=44)
        form.pack(fill="both", expand=True, pady=20)

        tk.Label(form, text="INICIAR SESIÓN", font=styles.F_HEADING,
                 bg=styles.CARD, fg=styles.TEXT_MUTED).pack(pady=(0, 18))

        # User field
        tk.Label(form, text="Usuario", font=styles.F_BOLD,
                 bg=styles.CARD, fg=styles.TEXT).pack(anchor="w")
        self._var_usr = tk.StringVar()
        self._e_usr = ttk.Entry(form, textvariable=self._var_usr,
                                font=styles.F_BODY, width=32)
        self._e_usr.pack(fill="x", pady=(3, 14), ipady=7)

        # Password field
        tk.Label(form, text="Contraseña", font=styles.F_BOLD,
                 bg=styles.CARD, fg=styles.TEXT).pack(anchor="w")
        self._var_pw = tk.StringVar()
        self._e_pw = ttk.Entry(form, textvariable=self._var_pw,
                               show="●", font=styles.F_BODY, width=32)
        self._e_pw.pack(fill="x", pady=(3, 6), ipady=7)

        # Error label
        self._lbl_err = tk.Label(form, text="", font=styles.F_SMALL,
                                 bg=styles.CARD, fg=styles.DANGER)
        self._lbl_err.pack(pady=(0, 10))

        # Login button
        styles.btn(form, "▶  INGRESAR", self._do_login,
                   font=("Segoe UI", 11, "bold"),
                   pady=10).pack(fill="x")

        # Footer
        tk.Label(form, text="Sistema de Gestión de Inventario  v2.0",
                 font=("Segoe UI", 8), bg=styles.CARD,
                 fg=styles.TEXT_MUTED).pack(side="bottom", pady=12)

        # Key bindings
        self._e_usr.bind("<Return>", lambda _: self._e_pw.focus())
        self._e_pw.bind("<Return>",  lambda _: self._do_login())
        self._e_usr.focus_set()

    def _do_login(self):
        usr = self._var_usr.get().strip()
        pw  = self._var_pw.get().strip()
        if not usr or not pw:
            self._lbl_err.config(text="⚠  Ingresa usuario y contraseña.")
            return
        user = db.login(usr, pw)
        if user:
            self._lbl_err.config(text="")
            self.on_success(user)
        else:
            self._lbl_err.config(text="✗  Usuario o contraseña incorrectos.")
            self._var_pw.set("")
            self._e_pw.focus_set()
