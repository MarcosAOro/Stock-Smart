import tkinter as tk
from datetime import datetime
import styles
import database as db


class DashboardView(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=styles.BG)
        self.user = user
        self._build()
        self._refresh()

    def _build(self):
        # ── Page title ────────────────────────────────────────────────────────
        hdr = tk.Frame(self, bg=styles.BG, pady=16)
        hdr.pack(fill="x", padx=24)
        today = datetime.now().strftime("%A, %d de %B de %Y")
        tk.Label(hdr, text="Panel Principal", font=styles.F_TITLE,
                 bg=styles.BG, fg=styles.TEXT).pack(side="left")
        tk.Label(hdr, text=today, font=styles.F_SMALL,
                 bg=styles.BG, fg=styles.TEXT_MUTED).pack(side="right", pady=4)

        # ── Cards row ─────────────────────────────────────────────────────────
        self._cards_frame = tk.Frame(self, bg=styles.BG)
        self._cards_frame.pack(fill="x", padx=24, pady=(0, 12))

        self._card_vars = {}
        cards = [
            ("total_productos",  "📦 Productos",         styles.INFO,    "Total en catálogo"),
            ("total_proveedores","🏭 Proveedores",        styles.SUCCESS, "Contactos activos"),
            ("ventas_hoy",       "💰 Ventas hoy",         styles.PRIMARY, "Ingresos del día (MXN)"),
            ("bajo_stock",       "⚠  Bajo stock",        styles.DANGER,  "Necesitan reposición"),
            ("total_usuarios",   "👥 Usuarios activos",   styles.SECONDARY,"Cuentas habilitadas"),
        ]
        for i, (key, title, color, sub) in enumerate(cards):
            self._cards_frame.columnconfigure(i, weight=1)
            var = tk.StringVar(value="—")
            self._card_vars[key] = var
            self._make_card(self._cards_frame, title, var, sub, color, i)

        # ── Two-column body ───────────────────────────────────────────────────
        body = tk.Frame(self, bg=styles.BG)
        body.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        # Left: low-stock table
        left = tk.Frame(body, bg=styles.CARD,
                        relief="flat", highlightthickness=1,
                        highlightbackground=styles.BORDER)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        tk.Label(left, text="⚠  Productos con Bajo Stock",
                 font=styles.F_HEADING, bg=styles.PRIMARY, fg=styles.WHITE,
                 pady=8).pack(fill="x")
        tf, self._tree_low = styles.scrolled_tree(
            left,
            ("ID", "Producto", "Stock", "Mínimo", "Proveedor"),
            heights=12)
        for col, w in zip(("ID","Producto","Stock","Mínimo","Proveedor"),
                          (90, 200, 70, 70, 130)):
            self._tree_low.heading(col, text=col)
            self._tree_low.column(col, width=w, minwidth=40)
        tf.pack(fill="both", expand=True, padx=8, pady=8)

        # Right: recent sales
        right = tk.Frame(body, bg=styles.CARD,
                         relief="flat", highlightthickness=1,
                         highlightbackground=styles.BORDER)
        right.grid(row=0, column=1, sticky="nsew")
        tk.Label(right, text="🕐  Últimas Ventas",
                 font=styles.F_HEADING, bg=styles.PRIMARY, fg=styles.WHITE,
                 pady=8).pack(fill="x")
        self._recent_frame = tk.Frame(right, bg=styles.CARD)
        self._recent_frame.pack(fill="both", expand=True, padx=10, pady=8)

    # ── Card factory ──────────────────────────────────────────────────────────
    def _make_card(self, parent, title, var, sub, color, col):
        card = tk.Frame(parent, bg=styles.CARD, relief="flat",
                        highlightthickness=1,
                        highlightbackground=styles.BORDER)
        card.grid(row=0, column=col, padx=5, pady=4, sticky="ew")

        accent = tk.Frame(card, bg=color, width=5)
        accent.pack(side="left", fill="y")

        inner = tk.Frame(card, bg=styles.CARD, padx=12, pady=14)
        inner.pack(side="left", fill="both", expand=True)

        tk.Label(inner, textvariable=var, font=styles.F_CARD_VAL,
                 bg=styles.CARD, fg=color).pack(anchor="w")
        tk.Label(inner, text=title, font=styles.F_BOLD,
                 bg=styles.CARD, fg=styles.TEXT).pack(anchor="w")
        tk.Label(inner, text=sub, font=styles.F_CARD_LBL,
                 bg=styles.CARD, fg=styles.TEXT_MUTED).pack(anchor="w")

    # ── Data refresh ──────────────────────────────────────────────────────────
    def _refresh(self):
        stats = db.get_dashboard_stats()
        self._card_vars["total_productos"].set(str(stats["total_productos"]))
        self._card_vars["total_proveedores"].set(str(stats["total_proveedores"]))
        self._card_vars["total_usuarios"].set(str(stats["total_usuarios"]))
        self._card_vars["ventas_hoy"].set(f"${stats['ventas_hoy']:,.2f}")
        self._card_vars["bajo_stock"].set(str(stats["bajo_stock"]))

        # Low stock table
        self._tree_low.delete(*self._tree_low.get_children())
        rows = []
        for p in db.get_low_stock():
            rows.append((p["idProducto"], p["nomProducto"],
                         p["stock"], p["stockMinimo"], p["nomProveedor"]))
        styles.tag_rows(self._tree_low, rows)

        # Recent sales
        for w in self._recent_frame.winfo_children():
            w.destroy()
        today = datetime.now().strftime("%Y-%m-%d")
        ventas = db.get_ventas_rango(today, today)
        if not ventas:
            tk.Label(self._recent_frame, text="Sin ventas hoy",
                     font=styles.F_BODY, bg=styles.CARD,
                     fg=styles.TEXT_MUTED).pack(pady=20)
        for v in ventas[:12]:
            row = tk.Frame(self._recent_frame, bg=styles.CARD,
                           highlightthickness=1,
                           highlightbackground=styles.BORDER)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=v["idVenta"][:19], font=styles.F_SMALL,
                     bg=styles.CARD, fg=styles.TEXT_MUTED, padx=8).pack(side="left")
            tk.Label(row, text=v["nomUsuario"], font=styles.F_SMALL,
                     bg=styles.CARD, fg=styles.TEXT, padx=4).pack(side="left")
            tk.Label(row, text=f"${v['total']:,.2f}", font=styles.F_BOLD,
                     bg=styles.CARD, fg=styles.SUCCESS, padx=8).pack(side="right")

        # Refresh every 60 s
        self.after(60_000, self._refresh)
