import tkinter as tk
from tkinter import ttk, messagebox
import styles
import database as db


class ProductosView(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=styles.BG)
        self.user    = user
        self._sel_id = None
        self._proveedores = []
        self._prov_map    = {}   # nomProveedor -> idProveedor
        self._build()
        self._load_data()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build(self):
        hdr = tk.Frame(self, bg=styles.BG, pady=12)
        hdr.pack(fill="x", padx=22)
        tk.Label(hdr, text="📦  Gestión de Productos", font=styles.F_TITLE,
                 bg=styles.BG, fg=styles.TEXT).pack(side="left")

        # Search bar
        sf = tk.Frame(self, bg=styles.CARD, pady=8,
                      highlightthickness=1, highlightbackground=styles.BORDER)
        sf.pack(fill="x", padx=22, pady=(0, 8))
        tk.Label(sf, text="Buscar producto:", font=styles.F_BOLD,
                 bg=styles.CARD, fg=styles.TEXT, padx=10).pack(side="left")
        self._var_s = tk.StringVar()
        self._var_s.trace_add("write", lambda *_: self._on_search())
        ttk.Entry(sf, textvariable=self._var_s,
                  font=styles.F_BODY, width=30).pack(side="left", padx=4, ipady=5)
        styles.btn(sf, "Mostrar todo", self._load_data, padx=12, pady=4).pack(side="left", padx=6)
        self._lbl_count = tk.Label(sf, text="", font=styles.F_SMALL,
                                   bg=styles.CARD, fg=styles.TEXT_MUTED)
        self._lbl_count.pack(side="right", padx=14)

        body = tk.Frame(self, bg=styles.BG)
        body.pack(fill="both", expand=True, padx=22, pady=(0, 12))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.columnconfigure(2, weight=3)
        body.rowconfigure(0, weight=1)

        self._load_proveedores()
        self._build_add(body)
        self._build_upd(body)
        self._build_table(body)

        # Delete row
        del_f = tk.Frame(self, bg=styles.CARD, padx=12, pady=8,
                         highlightthickness=1, highlightbackground=styles.BORDER)
        del_f.pack(fill="x", padx=22, pady=(0, 8))
        tk.Label(del_f, text="🗑  Eliminar Producto – ID:",
                 font=styles.F_BOLD, bg=styles.CARD, fg=styles.TEXT).pack(side="left", padx=(0,8))
        self._var_del = tk.StringVar()
        ttk.Entry(del_f, textvariable=self._var_del,
                  font=styles.F_BODY, width=14).pack(side="left", ipady=4)
        styles.btn(del_f, "ELIMINAR", self._do_delete,
                   bg=styles.DANGER, padx=14, pady=4).pack(side="left", padx=10)

    def _load_proveedores(self):
        self._proveedores = db.get_proveedores()
        self._prov_map = {p["nomProveedor"]: p["idProveedor"] for p in self._proveedores}
        self._prov_names = list(self._prov_map.keys())

    def _txt_field(self, parent, label, row, numeric=False, float_=False):
        tk.Label(parent, text=label, font=styles.F_SMALL,
                 bg=styles.CARD, fg=styles.TEXT_MUTED).grid(
            row=row, column=0, sticky="w", pady=2, padx=(8, 4))
        var = tk.StringVar()
        e = ttk.Entry(parent, textvariable=var, font=styles.F_BODY, width=22)
        e.grid(row=row, column=1, sticky="ew", pady=2, padx=(0, 8), ipady=5)
        if numeric:
            vcmd = (parent.register(lambda s: s.isdigit() or s == ""), "%P")
            e.config(validate="key", validatecommand=vcmd)
        if float_:
            vcmd = (parent.register(
                lambda s: all(c.isdigit() or c == "." for c in s) and s.count(".") <= 1 or s == ""),
                "%P")
            e.config(validate="key", validatecommand=vcmd)
        return var

    def _combo_field(self, parent, label, row, values):
        tk.Label(parent, text=label, font=styles.F_SMALL,
                 bg=styles.CARD, fg=styles.TEXT_MUTED).grid(
            row=row, column=0, sticky="w", pady=2, padx=(8, 4))
        var = tk.StringVar()
        cb = ttk.Combobox(parent, textvariable=var, values=values,
                          state="readonly", font=styles.F_BODY, width=20)
        cb.grid(row=row, column=1, sticky="ew", pady=2, padx=(0, 8), ipady=4)
        return var

    def _build_add(self, parent):
        outer, inner = styles.section_frame(parent, "AGREGAR PRODUCTO")
        outer.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        inner.columnconfigure(1, weight=1)
        self._a_id   = self._txt_field(inner, "ID / Código:",    0)
        self._a_nom  = self._txt_field(inner, "Nombre:",         1)
        self._a_stk  = self._txt_field(inner, "Stock inicial:",  2, numeric=True)
        self._a_pre  = self._txt_field(inner, "Precio ($):",     3, float_=True)
        self._a_stkm = self._txt_field(inner, "Stock mínimo:",   4, numeric=True)
        self._a_desc = self._txt_field(inner, "Descripción:",    5)
        self._a_prov = self._combo_field(inner, "Proveedor:", 6, self._prov_names)
        if self._prov_names:
            self._a_prov.set(self._prov_names[0])
        self._lbl_ae = tk.Label(inner, text="", font=styles.F_SMALL,
                                bg=styles.CARD, fg=styles.DANGER, wraplength=200)
        self._lbl_ae.grid(row=7, column=0, columnspan=2, sticky="w", padx=8)
        styles.btn(inner, "✚  AGREGAR", self._do_add, pady=4).grid(
            row=8, column=0, columnspan=2, sticky="ew", padx=8, pady=6)

    def _build_upd(self, parent):
        outer, inner = styles.section_frame(parent, "EDITAR PRODUCTO")
        outer.grid(row=0, column=1, sticky="nsew", padx=(0, 6))
        inner.columnconfigure(1, weight=1)
        tk.Label(inner, text="(Selecciona en la tabla)", font=styles.F_SMALL,
                 bg=styles.CARD, fg=styles.TEXT_MUTED).grid(
            row=0, column=0, columnspan=2, sticky="w", padx=8, pady=2)
        self._u_id   = self._txt_field(inner, "ID / Código:",   1)
        self._u_nom  = self._txt_field(inner, "Nombre:",        2)
        self._u_stk  = self._txt_field(inner, "Stock:",         3, numeric=True)
        self._u_pre  = self._txt_field(inner, "Precio ($):",    4, float_=True)
        self._u_stkm = self._txt_field(inner, "Stock mínimo:",  5, numeric=True)
        self._u_desc = self._txt_field(inner, "Descripción:",   6)
        self._u_prov = self._combo_field(inner, "Proveedor:", 7, self._prov_names)
        self._lbl_ue = tk.Label(inner, text="", font=styles.F_SMALL,
                                bg=styles.CARD, fg=styles.DANGER, wraplength=200)
        self._lbl_ue.grid(row=8, column=0, columnspan=2, sticky="w", padx=8)
        styles.btn(inner, "✎  ACTUALIZAR", self._do_update, pady=4).grid(
            row=9, column=0, columnspan=2, sticky="ew", padx=8, pady=6)

    def _build_table(self, parent):
        outer, inner = styles.section_frame(parent, "CATÁLOGO DE PRODUCTOS")
        outer.grid(row=0, column=2, sticky="nsew")
        cols = ("ID", "Producto", "Stock", "Precio", "Stock Mín.", "Proveedor")
        tf, self._tree = styles.scrolled_tree(inner, cols, heights=16)
        widths = (90, 180, 60, 70, 70, 130)
        for col, w in zip(cols, widths):
            self._tree.heading(col, text=col)
            self._tree.column(col, width=w, minwidth=30)
        tf.pack(fill="both", expand=True)
        self._tree.bind("<<TreeviewSelect>>", self._on_select)

    # ── Logic ─────────────────────────────────────────────────────────────────
    def _validate(self, id_, nom, stk, pre, lbl):
        if not id_ or not nom:
            lbl.config(text="ID y nombre son obligatorios."); return False
        try:
            int(stk); float(pre)
        except (ValueError, TypeError):
            lbl.config(text="Stock debe ser entero y precio decimal."); return False
        lbl.config(text="")
        return True

    def _do_add(self):
        id_, nom = self._a_id.get().strip(), self._a_nom.get().strip()
        stk = self._a_stk.get().strip() or "0"
        pre = self._a_pre.get().strip() or "0"
        stkm = self._a_stkm.get().strip() or "5"
        desc = self._a_desc.get().strip()
        pname = self._a_prov.get()
        if not self._validate(id_, nom, stk, pre, self._lbl_ae): return
        if not pname:
            self._lbl_ae.config(text="Selecciona un proveedor."); return
        ok, msg = db.insert_producto(id_, nom, stk, pre, desc,
                                     self._prov_map[pname], stkm)
        if ok:
            messagebox.showinfo("Éxito", msg)
            for v in (self._a_id, self._a_nom, self._a_stk, self._a_pre,
                      self._a_stkm, self._a_desc):
                v.set("")
            self._load_data()
        else:
            self._lbl_ae.config(text=msg)

    def _do_update(self):
        if not self._sel_id:
            messagebox.showwarning("Advertencia", "Selecciona un producto."); return
        nom  = self._u_nom.get().strip()
        stk  = self._u_stk.get().strip() or "0"
        pre  = self._u_pre.get().strip() or "0"
        stkm = self._u_stkm.get().strip() or "5"
        desc = self._u_desc.get().strip()
        pname = self._u_prov.get()
        if not self._validate(self._sel_id, nom, stk, pre, self._lbl_ue): return
        if not pname:
            self._lbl_ue.config(text="Selecciona un proveedor."); return
        ok, msg = db.update_producto(self._sel_id, nom, stk, pre, desc,
                                     self._prov_map[pname], stkm)
        if ok:
            messagebox.showinfo("Éxito", msg); self._load_data()
        else:
            self._lbl_ue.config(text=msg)

    def _do_delete(self):
        id_ = self._var_del.get().strip()
        if not id_:
            messagebox.showwarning("Advertencia", "Ingresa el ID del producto."); return
        if not messagebox.askyesno("Confirmar", f"¿Eliminar producto con ID {id_}?"):
            return
        ok, msg = db.delete_producto(id_)
        messagebox.showinfo("Resultado", msg)
        self._var_del.set("")
        self._load_data()

    def _load_data(self, *_):
        self._populate(db.get_productos())

    def _on_search(self):
        q = self._var_s.get().strip()
        self._populate(db.search_productos(q) if q else db.get_productos())

    def _populate(self, data):
        self._tree.delete(*self._tree.get_children())
        for i, p in enumerate(data):
            tag = "low" if p["stock"] <= p["stockMinimo"] else ("even" if i % 2 == 0 else "odd")
            self._tree.insert("", "end",
                              values=(p["idProducto"], p["nomProducto"],
                                      p["stock"], f"${p['precio']:.2f}",
                                      p["stockMinimo"], p["nomProveedor"]),
                              tags=(tag,))
        self._tree.tag_configure("even", background=styles.CARD)
        self._tree.tag_configure("odd",  background=styles.TABLE_ALT)
        self._tree.tag_configure("low",  background="#FFE0E0", foreground=styles.DANGER)
        self._lbl_count.config(text=f"Total: {len(data)}")

    def _on_select(self, _=None):
        sel = self._tree.selection()
        if not sel: return
        vals = self._tree.item(sel[0], "values")
        self._sel_id = vals[0]
        p = db.get_producto_by_codigo(str(self._sel_id))
        if not p: return
        self._u_id.set(p["idProducto"])
        self._u_nom.set(p["nomProducto"])
        self._u_stk.set(str(p["stock"]))
        self._u_pre.set(str(p["precio"]))
        self._u_stkm.set(str(p.get("stockMinimo", 5)))
        self._u_desc.set(p.get("descripcion", ""))
        self._u_prov.set(p["nomProveedor"])
