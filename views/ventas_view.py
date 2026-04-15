import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import os, sys
import styles
import database as db


# ── PDF ticket helper ─────────────────────────────────────────────────────────
def _generate_ticket(idVenta, nomUsuario, detalles, total):
    try:
        from fpdf import FPDF
    except ImportError:
        return None

    pdf = FPDF(format="A6")
    pdf.add_page()
    pdf.set_margins(10, 10, 10)

    # Header
    pdf.set_fill_color(232, 101, 10)
    pdf.rect(0, 0, 105, 20, "F")
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, "  Stock Smart", ln=True)
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(0, 6, "  Componentes Electronicos", ln=True)
    pdf.set_text_color(0, 0, 0)

    pdf.ln(4)
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(0, 5, f"Folio: {str(idVenta)[:19]}", ln=True)
    fecha = datetime.now().strftime("%d/%m/%Y  %H:%M")
    pdf.cell(0, 5, f"Fecha: {fecha}", ln=True)
    pdf.cell(0, 5, f"Atendio: {nomUsuario}", ln=True)
    pdf.ln(3)

    # Table header
    pdf.set_fill_color(232, 101, 10)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 7)
    pdf.cell(45, 6, "Producto", border=0, fill=True)
    pdf.cell(15, 6, "Cant.", border=0, fill=True, align="C")
    pdf.cell(20, 6, "P.Unit.", border=0, fill=True, align="R")
    pdf.cell(20, 6, "Total", border=0, fill=True, align="R", ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 7)

    for i, d in enumerate(detalles):
        fill = i % 2 == 0
        pdf.set_fill_color(255, 245, 238) if fill else pdf.set_fill_color(255, 255, 255)
        subtotal = d["cantidad"] * d["precioUnitario"]
        pdf.cell(45, 6, d["nomProducto"][:22], border=0, fill=fill)
        pdf.cell(15, 6, str(d["cantidad"]), border=0, fill=fill, align="C")
        pdf.cell(20, 6, f"${d['precioUnitario']:.2f}", border=0, fill=fill, align="R")
        pdf.cell(20, 6, f"${subtotal:.2f}", border=0, fill=fill, align="R", ln=True)

    # Total
    pdf.ln(2)
    pdf.set_fill_color(232, 101, 10)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(80, 7, "TOTAL A PAGAR:", fill=True, align="R")
    pdf.cell(25, 7, f"${total:.2f}", fill=True, align="R", ln=True)
    pdf.set_text_color(0, 0, 0)

    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 7)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 4, "¡Gracias por su compra!", ln=True, align="C")

    out_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    filename = os.path.join(out_dir, f"ticket_{str(idVenta).replace(':','').replace(' ','_')}.pdf")
    pdf.output(filename)
    return filename


class VentasView(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=styles.BG)
        self.user  = user
        self._cart = []   # list of product dicts with qty
        self._build()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build(self):
        hdr = tk.Frame(self, bg=styles.BG, pady=12)
        hdr.pack(fill="x", padx=22)
        tk.Label(hdr, text="🛒  Punto de Venta", font=styles.F_TITLE,
                 bg=styles.BG, fg=styles.TEXT).pack(side="left")

        body = tk.Frame(self, bg=styles.BG)
        body.pack(fill="both", expand=True, padx=22, pady=(0, 10))
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        # ── Left panel ────────────────────────────────────────────────────────
        left = tk.Frame(body, bg=styles.BG, width=240)
        left.grid(row=0, column=0, sticky="ns", padx=(0, 10))
        left.pack_propagate(False)

        # Search product
        search_f, si = styles.section_frame(left, "BUSCAR PRODUCTO")
        search_f.pack(fill="x", pady=(0, 8))
        tk.Label(si, text="Código / Nombre:", font=styles.F_SMALL,
                 bg=styles.CARD, fg=styles.TEXT_MUTED).pack(anchor="w", padx=4)
        self._var_code = tk.StringVar()
        e_code = ttk.Entry(si, textvariable=self._var_code,
                           font=styles.F_BODY, width=22)
        e_code.pack(fill="x", pady=4, padx=4, ipady=6)
        styles.btn(si, "🔍  BUSCAR", self._search_product, pady=5).pack(fill="x", padx=4)
        e_code.bind("<Return>", lambda _: self._search_product())

        # Search results
        self._var_result = tk.StringVar()
        self._lbl_result = tk.Label(si, textvariable=self._var_result,
                                    font=styles.F_SMALL, bg=styles.CARD,
                                    fg=styles.TEXT_MUTED, wraplength=200)
        self._lbl_result.pack(anchor="w", padx=4, pady=4)

        # Actions
        act_f, ai = styles.section_frame(left, "ACCIONES")
        act_f.pack(fill="x", pady=(0, 8))
        tk.Label(ai, text="Producto en carrito:", font=styles.F_SMALL,
                 bg=styles.CARD, fg=styles.TEXT_MUTED).pack(anchor="w", padx=4)

        btn_configs = [
            ("➕  SUMAR",    self._sumar,   styles.SUCCESS),
            ("➖  RESTAR",   self._restar,  styles.WARNING),
            ("🗑  ELIMINAR", self._eliminar, styles.DANGER),
            ("✖  LIMPIAR",  self._limpiar,  styles.TEXT_MUTED),
        ]
        for txt, cmd, col in btn_configs:
            styles.btn(ai, txt, cmd, bg=col, pady=5).pack(fill="x", padx=4, pady=3)

        # Total
        total_f = tk.Frame(left, bg=styles.PRIMARY, pady=12)
        total_f.pack(fill="x")
        tk.Label(total_f, text="Total a cobrar:", font=styles.F_BODY,
                 bg=styles.PRIMARY, fg=styles.WHITE).pack()
        self._var_total = tk.StringVar(value="$0.00")
        tk.Label(total_f, textvariable=self._var_total,
                 font=("Segoe UI", 22, "bold"),
                 bg=styles.PRIMARY, fg=styles.WHITE).pack()
        styles.btn(total_f, "💳  VENDER", self._do_vender,
                   bg=styles.SUCCESS, font=("Segoe UI", 12, "bold"),
                   pady=8).pack(fill="x", padx=10, pady=(8, 4))

        # ── Right: cart table ─────────────────────────────────────────────────
        right_f, ri = styles.section_frame(body, "CARRITO DE VENTA")
        right_f.grid(row=0, column=1, sticky="nsew")
        cols = ("ID", "Producto", "Stock disp.", "Precio Unit.", "Cantidad", "Subtotal")
        tf, self._tree = styles.scrolled_tree(ri, cols, heights=18)
        for col, w in zip(cols, (90, 200, 85, 90, 75, 90)):
            self._tree.heading(col, text=col)
            self._tree.column(col, width=w, minwidth=40)
        tf.pack(fill="both", expand=True)

    # ── Logic ─────────────────────────────────────────────────────────────────
    def _search_product(self):
        q = self._var_code.get().strip()
        if not q:
            return
        prod = db.get_producto_by_codigo(q)
        if not prod:
            results = db.search_productos(q)
            if results:
                prod = results[0]
        if not prod:
            self._var_result.config(fg=styles.DANGER)
            self._var_result.set("❌ Producto no encontrado.")
            return
        if prod["stock"] <= 0:
            self._var_result.config(fg=styles.DANGER)
            self._var_result.set(f"⚠ Sin stock: {prod['nomProducto']}")
            return
        # Check if already in cart
        for item in self._cart:
            if item["idProducto"] == prod["idProducto"]:
                if item["cantidad"] < prod["stock"]:
                    item["cantidad"] += 1
                    self._var_result.config(fg=styles.SUCCESS)
                    self._var_result.set(f"✓ +1  {prod['nomProducto']}")
                else:
                    self._var_result.config(fg=styles.WARNING)
                    self._var_result.set("⚠ Stock insuficiente.")
                self._refresh_cart()
                self._var_code.set("")
                return
        # Add new item
        self._cart.append({
            "idProducto":     prod["idProducto"],
            "nomProducto":    prod["nomProducto"],
            "stockDisp":      prod["stock"],
            "precioUnitario": prod["precio"],
            "cantidad":       1,
        })
        self._var_result.config(fg=styles.SUCCESS)
        self._var_result.set(f"✓ Agregado: {prod['nomProducto']}")
        self._refresh_cart()
        self._var_code.set("")

    def _get_selected_item(self):
        sel = self._tree.selection()
        if not sel:
            messagebox.showwarning("Selección", "Selecciona un producto del carrito.")
            return None
        vals = self._tree.item(sel[0], "values")
        return next((it for it in self._cart if it["idProducto"] == vals[0]), None)

    def _sumar(self):
        item = self._get_selected_item()
        if not item: return
        if item["cantidad"] < item["stockDisp"]:
            item["cantidad"] += 1
            self._refresh_cart()
        else:
            messagebox.showwarning("Stock", "No hay más stock disponible.")

    def _restar(self):
        item = self._get_selected_item()
        if not item: return
        if item["cantidad"] > 1:
            item["cantidad"] -= 1
        else:
            self._cart.remove(item)
        self._refresh_cart()

    def _eliminar(self):
        item = self._get_selected_item()
        if not item: return
        self._cart.remove(item)
        self._refresh_cart()

    def _limpiar(self):
        if self._cart and not messagebox.askyesno("Limpiar", "¿Vaciar el carrito?"):
            return
        self._cart.clear()
        self._refresh_cart()

    def _refresh_cart(self):
        self._tree.delete(*self._tree.get_children())
        total = 0.0
        for i, item in enumerate(self._cart):
            sub = item["cantidad"] * item["precioUnitario"]
            total += sub
            tag = "even" if i % 2 == 0 else "odd"
            self._tree.insert("", "end", values=(
                item["idProducto"], item["nomProducto"],
                item["stockDisp"], f"${item['precioUnitario']:.2f}",
                item["cantidad"], f"${sub:.2f}"), tags=(tag,))
        self._tree.tag_configure("even", background=styles.CARD)
        self._tree.tag_configure("odd",  background=styles.TABLE_ALT)
        self._var_total.set(f"${total:,.2f}")

    def _do_vender(self):
        if not self._cart:
            messagebox.showwarning("Carrito vacío", "Agrega productos al carrito."); return

        # Final stock validation
        for item in self._cart:
            prod = db.get_producto_by_codigo(item["idProducto"])
            if not prod or prod["stock"] < item["cantidad"]:
                messagebox.showerror(
                    "Stock insuficiente",
                    f"'{item['nomProducto']}': solo quedan {prod['stock'] if prod else 0} unidades.")
                return

        total = sum(it["cantidad"] * it["precioUnitario"] for it in self._cart)
        fecha = datetime.now()
        idVenta = fecha.strftime("%Y-%m-%d %H:%M:%S.%f")

        detalles = [{"idProducto": it["idProducto"],
                     "nomProducto": it["nomProducto"],
                     "cantidad": it["cantidad"],
                     "precioUnitario": it["precioUnitario"]}
                    for it in self._cart]

        ok, msg = db.insert_venta(idVenta, fecha.strftime("%Y-%m-%d %H:%M:%S"),
                                  self.user["idUsuario"], detalles, total)
        if not ok:
            messagebox.showerror("Error", msg); return

        # Try PDF
        pdf_path = _generate_ticket(
            idVenta, self.user.get("nomUsuario", "Sistema"), detalles, total)

        info = f"✅ {msg}\nTotal: ${total:,.2f}"
        if pdf_path:
            info += f"\n\nTicket guardado:\n{pdf_path}"
        messagebox.showinfo("Venta Exitosa", info)

        self._cart.clear()
        self._refresh_cart()
        self._var_result.set("")
