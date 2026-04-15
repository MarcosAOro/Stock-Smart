import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import styles
import database as db

# Optional matplotlib
try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    HAS_MPL = True
except ImportError:
    HAS_MPL = False


class ReportesView(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=styles.BG)
        self.user = user
        self._build()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build(self):
        hdr = tk.Frame(self, bg=styles.BG, pady=12)
        hdr.pack(fill="x", padx=22)
        tk.Label(hdr, text="📊  Reportes de Ventas", font=styles.F_TITLE,
                 bg=styles.BG, fg=styles.TEXT).pack(side="left")

        # ── Date range bar ────────────────────────────────────────────────────
        df = tk.Frame(self, bg=styles.CARD, pady=8,
                      highlightthickness=1, highlightbackground=styles.BORDER)
        df.pack(fill="x", padx=22, pady=(0, 8))

        tk.Label(df, text="FECHAS REPORTE", font=styles.F_HEADING,
                 bg=styles.PRIMARY, fg=styles.WHITE,
                 padx=10, pady=4).pack(side="left")

        tk.Label(df, text="Fecha Inicial:", font=styles.F_BOLD,
                 bg=styles.CARD, fg=styles.TEXT, padx=10).pack(side="left")
        self._var_fi = tk.StringVar(
            value=(datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"))
        ttk.Entry(df, textvariable=self._var_fi,
                  font=styles.F_BODY, width=12).pack(side="left", ipady=5, padx=4)

        tk.Label(df, text="Fecha Final:", font=styles.F_BOLD,
                 bg=styles.CARD, fg=styles.TEXT, padx=8).pack(side="left")
        self._var_ff = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(df, textvariable=self._var_ff,
                  font=styles.F_BODY, width=12).pack(side="left", ipady=5, padx=4)

        styles.btn(df, "🔍  OBTENER", self._do_query, padx=12, pady=5).pack(side="left", padx=10)
        styles.btn(df, "📄  GENERAR REPORTE", self._do_generate,
                   bg=styles.SUCCESS, padx=12, pady=5).pack(side="left")
        self._lbl_info = tk.Label(df, text="", font=styles.F_SMALL,
                                  bg=styles.CARD, fg=styles.TEXT_MUTED)
        self._lbl_info.pack(side="right", padx=14)

        # ── Body ─────────────────────────────────────────────────────────────
        body = tk.Frame(self, bg=styles.BG)
        body.pack(fill="both", expand=True, padx=22, pady=(0, 12))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        body.rowconfigure(1, weight=1)

        # Products table (top-left)
        pf, pi = styles.section_frame(body, "VENTAS POR PRODUCTO")
        pf.grid(row=0, column=0, sticky="nsew", padx=(0, 6), pady=(0, 6))
        cols_p = ("ID Producto", "Producto", "Cantidad Vendida", "Ingresos")
        tf_p, self._tree_p = styles.scrolled_tree(pi, cols_p, heights=8)
        for col, w in zip(cols_p, (90, 180, 120, 100)):
            self._tree_p.heading(col, text=col)
            self._tree_p.column(col, width=w, minwidth=40)
        tf_p.pack(fill="both", expand=True)

        # Users table (bottom-left)
        uf, ui = styles.section_frame(body, "VENTAS POR USUARIO")
        uf.grid(row=1, column=0, sticky="nsew", padx=(0, 6))
        cols_u = ("ID Usuario", "Vendedor", "Núm. Ventas", "Total Vendido")
        tf_u, self._tree_u = styles.scrolled_tree(ui, cols_u, heights=8)
        for col, w in zip(cols_u, (80, 150, 100, 120)):
            self._tree_u.heading(col, text=col)
            self._tree_u.column(col, width=w, minwidth=40)
        tf_u.pack(fill="both", expand=True)

        # Chart area (right column)
        right = tk.Frame(body, bg=styles.CARD,
                         highlightthickness=1, highlightbackground=styles.BORDER)
        right.grid(row=0, column=1, rowspan=2, sticky="nsew")
        tk.Label(right, text="Gráficas de Venta", font=styles.F_HEADING,
                 bg=styles.PRIMARY, fg=styles.WHITE, pady=6).pack(fill="x")

        if HAS_MPL:
            self._chart_frame = tk.Frame(right, bg=styles.CARD)
            self._chart_frame.pack(fill="both", expand=True, padx=6, pady=6)
            self._fig = Figure(figsize=(5, 6), dpi=80)
            self._fig.set_facecolor(styles.CARD)
            self._canvas = FigureCanvasTkAgg(self._fig, master=self._chart_frame)
            self._canvas.get_tk_widget().pack(fill="both", expand=True)
        else:
            tk.Label(right,
                     text="Instala matplotlib para\nver gráficas:\n\npip install matplotlib",
                     font=styles.F_BODY, bg=styles.CARD, fg=styles.TEXT_MUTED,
                     justify="center").pack(expand=True)

        # Initial load
        self._do_query()

    # ── Logic ─────────────────────────────────────────────────────────────────
    def _parse_dates(self):
        fi = self._var_fi.get().strip()
        ff = self._var_ff.get().strip()
        try:
            datetime.strptime(fi, "%Y-%m-%d")
            datetime.strptime(ff, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Fecha inválida",
                                 "Usa formato AAAA-MM-DD (ej: 2025-01-01)")
            return None, None
        return fi, ff

    def _do_query(self):
        fi, ff = self._parse_dates()
        if not fi: return

        # Products
        prods = db.get_ventas_productos_rango(fi, ff)
        self._tree_p.delete(*self._tree_p.get_children())
        rows_p = [(p["idProducto"], p["nomProducto"],
                   p["totalVendido"], f"${p['totalIngresos']:,.2f}") for p in prods]
        styles.tag_rows(self._tree_p, rows_p)

        # Users
        usrs = db.get_ventas_usuarios_rango(fi, ff)
        self._tree_u.delete(*self._tree_u.get_children())
        rows_u = [(u["idUsuario"], u["nomUsuario"],
                   u["numVentas"], f"${u['totalVendido']:,.2f}") for u in usrs]
        styles.tag_rows(self._tree_u, rows_u)

        total = sum(p["totalIngresos"] for p in prods)
        num_v = sum(u["numVentas"] for u in usrs)
        self._lbl_info.config(
            text=f"Ventas: {num_v}   |   Ingresos: ${total:,.2f}")

        if HAS_MPL:
            self._draw_charts(prods, usrs)

    def _draw_charts(self, prods, usrs):
        self._fig.clear()

        orange  = styles.PRIMARY
        orange2 = styles.PRIMARY_LIGHT
        bg      = styles.CARD
        text_c  = styles.TEXT

        # ── Chart 1: Top products by qty ──────────────────────────────────────
        ax1 = self._fig.add_subplot(211)
        ax1.set_facecolor(bg)
        ax1.tick_params(colors=text_c, labelsize=7)
        for spine in ax1.spines.values():
            spine.set_edgecolor(styles.BORDER)
        if prods:
            top = prods[:7]
            names = [p["nomProducto"][:14] for p in top]
            vals  = [p["totalVendido"] for p in top]
            bars  = ax1.bar(names, vals, color=orange, edgecolor="none")
            ax1.bar_label(bars, fmt="%d", padding=2, fontsize=7, color=text_c)
            ax1.set_title("Top productos vendidos (cantidad)", fontsize=8,
                          color=text_c, pad=6)
            ax1.set_ylabel("Unidades", fontsize=7, color=text_c)
            ax1.tick_params(axis="x", rotation=20, labelsize=6)
        else:
            ax1.text(0.5, 0.5, "Sin datos", ha="center", va="center",
                     transform=ax1.transAxes, color=styles.TEXT_MUTED, fontsize=9)
            ax1.set_title("Top productos vendidos", fontsize=8, color=text_c)

        # ── Chart 2: Sales by user ─────────────────────────────────────────────
        ax2 = self._fig.add_subplot(212)
        ax2.set_facecolor(bg)
        ax2.tick_params(colors=text_c, labelsize=7)
        for spine in ax2.spines.values():
            spine.set_edgecolor(styles.BORDER)
        if usrs:
            names2 = [u["nomUsuario"][:12] for u in usrs]
            vals2  = [u["totalVendido"] for u in usrs]
            bars2  = ax2.barh(names2, vals2, color=orange2, edgecolor="none")
            ax2.bar_label(bars2, fmt="$%.0f", padding=2, fontsize=7, color=text_c)
            ax2.set_title("Ingresos por vendedor ($)", fontsize=8,
                          color=text_c, pad=6)
            ax2.set_xlabel("Total MXN", fontsize=7, color=text_c)
        else:
            ax2.text(0.5, 0.5, "Sin datos", ha="center", va="center",
                     transform=ax2.transAxes, color=styles.TEXT_MUTED, fontsize=9)
            ax2.set_title("Ingresos por vendedor", fontsize=8, color=text_c)

        self._fig.set_facecolor(bg)
        self._fig.tight_layout(pad=2.0)
        self._canvas.draw()

    def _do_generate(self):
        fi, ff = self._parse_dates()
        if not fi: return

        prods = db.get_ventas_productos_rango(fi, ff)
        usrs  = db.get_ventas_usuarios_rango(fi, ff)

        try:
            from fpdf import FPDF
        except ImportError:
            messagebox.showinfo(
                "fpdf2 no instalado",
                "Instala fpdf2 para generar PDF:\n  pip install fpdf2\n\n"
                "Los datos ya se muestran en pantalla.")
            return

        pdf = FPDF()
        pdf.add_page()
        pdf.set_margins(15, 15, 15)

        # Header
        pdf.set_fill_color(232, 101, 10)
        pdf.rect(0, 0, 210, 28, "F")
        pdf.set_font("Helvetica", "B", 18)
        pdf.set_text_color(255, 255, 255)
        pdf.set_y(8)
        pdf.cell(0, 8, "  Stock Smart — Reporte de Ventas", ln=True)
        pdf.set_font("Helvetica", "", 9)
        pdf.cell(0, 6, f"  Período: {fi}  al  {ff}", ln=True)
        pdf.set_text_color(0, 0, 0)
        pdf.ln(8)

        def table_header(cols, widths):
            pdf.set_fill_color(232, 101, 10)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font("Helvetica", "B", 9)
            for c, w in zip(cols, widths):
                pdf.cell(w, 7, c, border=0, fill=True)
            pdf.ln()
            pdf.set_text_color(0, 0, 0)

        # Products table
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, "Ventas por Producto", ln=True)
        table_header(["ID Producto", "Nombre", "Cant. Vendida", "Ingresos"],
                     [35, 90, 35, 30])
        pdf.set_font("Helvetica", "", 8)
        for i, p in enumerate(prods):
            fill = i % 2 == 0
            pdf.set_fill_color(255, 245, 238) if fill else pdf.set_fill_color(255, 255, 255)
            pdf.cell(35, 6, str(p["idProducto"]),   fill=fill)
            pdf.cell(90, 6, p["nomProducto"][:40],  fill=fill)
            pdf.cell(35, 6, str(p["totalVendido"]), fill=fill, align="C")
            pdf.cell(30, 6, f"${p['totalIngresos']:,.2f}", fill=fill, align="R", ln=True)
        pdf.ln(6)

        # Users table
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, "Ventas por Usuario", ln=True)
        table_header(["ID Usuario", "Vendedor", "Núm. Ventas", "Total"],
                     [30, 90, 40, 30])
        pdf.set_font("Helvetica", "", 8)
        for i, u in enumerate(usrs):
            fill = i % 2 == 0
            pdf.set_fill_color(255, 245, 238) if fill else pdf.set_fill_color(255, 255, 255)
            pdf.cell(30, 6, str(u["idUsuario"]),    fill=fill)
            pdf.cell(90, 6, u["nomUsuario"][:40],   fill=fill)
            pdf.cell(40, 6, str(u["numVentas"]),    fill=fill, align="C")
            pdf.cell(30, 6, f"${u['totalVendido']:,.2f}", fill=fill, align="R", ln=True)

        import os
        out_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_path = os.path.join(out_dir, f"reporte_{ts}.pdf")
        pdf.output(out_path)
        messagebox.showinfo("Reporte generado", f"Guardado en:\n{out_path}")
