import re
import tkinter as tk
from tkinter import ttk, messagebox
import styles
import database as db

EMAIL_RE = re.compile(r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$")


class ProveedoresView(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=styles.BG)
        self.user   = user
        self._sel_id = None
        self._build()
        self._load_data()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build(self):
        hdr = tk.Frame(self, bg=styles.BG, pady=12)
        hdr.pack(fill="x", padx=22)
        tk.Label(hdr, text="🏭  Gestión de Proveedores", font=styles.F_TITLE,
                 bg=styles.BG, fg=styles.TEXT).pack(side="left")

        # Search bar
        sf = tk.Frame(self, bg=styles.CARD, pady=8,
                      highlightthickness=1, highlightbackground=styles.BORDER)
        sf.pack(fill="x", padx=22, pady=(0, 8))
        tk.Label(sf, text="Buscar proveedor:", font=styles.F_BOLD,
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

        self._build_add(body)
        self._build_upd(body)
        self._build_table(body)

        # Delete row
        del_f = tk.Frame(self, bg=styles.CARD, padx=12, pady=8,
                         highlightthickness=1, highlightbackground=styles.BORDER)
        del_f.pack(fill="x", padx=22, pady=(0, 8))
        tk.Label(del_f, text="🗑  Eliminar Proveedor – ID:",
                 font=styles.F_BOLD, bg=styles.CARD, fg=styles.TEXT).pack(side="left", padx=(0,8))
        self._var_del = tk.StringVar()
        ttk.Entry(del_f, textvariable=self._var_del,
                  font=styles.F_BODY, width=10).pack(side="left", ipady=4)
        styles.btn(del_f, "ELIMINAR", self._do_delete,
                   bg=styles.DANGER, padx=14, pady=4).pack(side="left", padx=10)

    def _field(self, parent, label, row, numeric=False):
        tk.Label(parent, text=label, font=styles.F_SMALL,
                 bg=styles.CARD, fg=styles.TEXT_MUTED).grid(
            row=row, column=0, sticky="w", pady=2, padx=(8, 4))
        var = tk.StringVar()
        e = ttk.Entry(parent, textvariable=var, font=styles.F_BODY, width=22)
        e.grid(row=row, column=1, sticky="ew", pady=2, padx=(0, 8), ipady=5)
        if numeric:
            vcmd = (parent.register(lambda s: s.isdigit() or s == ""), "%P")
            e.config(validate="key", validatecommand=vcmd)
        return var

    def _build_add(self, parent):
        outer, inner = styles.section_frame(parent, "AGREGAR PROVEEDOR")
        outer.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        inner.columnconfigure(1, weight=1)
        self._a_nom = self._field(inner, "Nombre:",     0)
        self._a_tel = self._field(inner, "Teléfono:",   1, numeric=True)
        self._a_dir = self._field(inner, "Dirección:",  2)
        self._a_em  = self._field(inner, "Email:",      3)
        self._lbl_ae = tk.Label(inner, text="", font=styles.F_SMALL,
                                bg=styles.CARD, fg=styles.DANGER, wraplength=200)
        self._lbl_ae.grid(row=4, column=0, columnspan=2, sticky="w", padx=8)
        styles.btn(inner, "✚  AGREGAR", self._do_add, pady=5).grid(
            row=5, column=0, columnspan=2, sticky="ew", padx=8, pady=8)

    def _build_upd(self, parent):
        outer, inner = styles.section_frame(parent, "ACTUALIZAR PROVEEDOR")
        outer.grid(row=0, column=1, sticky="nsew", padx=(0, 6))
        inner.columnconfigure(1, weight=1)
        tk.Label(inner, text="(Selecciona en la tabla)", font=styles.F_SMALL,
                 bg=styles.CARD, fg=styles.TEXT_MUTED).grid(
            row=0, column=0, columnspan=2, sticky="w", padx=8, pady=2)
        self._u_nom = self._field(inner, "Nombre:",    1)
        self._u_tel = self._field(inner, "Teléfono:",  2, numeric=True)
        self._u_dir = self._field(inner, "Dirección:", 3)
        self._u_em  = self._field(inner, "Email:",     4)
        self._lbl_ue = tk.Label(inner, text="", font=styles.F_SMALL,
                                bg=styles.CARD, fg=styles.DANGER, wraplength=200)
        self._lbl_ue.grid(row=5, column=0, columnspan=2, sticky="w", padx=8)
        styles.btn(inner, "✎  ACTUALIZAR", self._do_update, pady=5).grid(
            row=6, column=0, columnspan=2, sticky="ew", padx=8, pady=8)

    def _build_table(self, parent):
        outer, inner = styles.section_frame(parent, "LISTA DE PROVEEDORES")
        outer.grid(row=0, column=2, sticky="nsew")
        cols = ("ID", "Proveedor", "Teléfono", "Dirección", "Email")
        tf, self._tree = styles.scrolled_tree(inner, cols, heights=16)
        for col, w in zip(cols, (40, 160, 110, 200, 170)):
            self._tree.heading(col, text=col)
            self._tree.column(col, width=w, minwidth=30)
        tf.pack(fill="both", expand=True)
        self._tree.bind("<<TreeviewSelect>>", self._on_select)

    # ── Logic ─────────────────────────────────────────────────────────────────
    def _validate(self, nom, tel, em, lbl):
        if not nom:
            lbl.config(text="El nombre es obligatorio."); return False
        if tel and not tel.isdigit():
            lbl.config(text="El teléfono solo acepta dígitos."); return False
        if em and not EMAIL_RE.match(em):
            lbl.config(text="Formato de email inválido."); return False
        lbl.config(text="")
        return True

    def _do_add(self):
        nom = self._a_nom.get().strip()
        tel = self._a_tel.get().strip()
        dir_ = self._a_dir.get().strip()
        em  = self._a_em.get().strip()
        if not self._validate(nom, tel, em, self._lbl_ae): return
        ok, msg = db.insert_proveedor(nom, tel, dir_, em)
        if ok:
            messagebox.showinfo("Éxito", msg)
            for v in (self._a_nom, self._a_tel, self._a_dir, self._a_em):
                v.set("")
            self._load_data()
        else:
            self._lbl_ae.config(text=msg)

    def _do_update(self):
        if not self._sel_id:
            messagebox.showwarning("Advertencia", "Selecciona un proveedor en la tabla."); return
        nom  = self._u_nom.get().strip()
        tel  = self._u_tel.get().strip()
        dir_ = self._u_dir.get().strip()
        em   = self._u_em.get().strip()
        if not self._validate(nom, tel, em, self._lbl_ue): return
        ok, msg = db.update_proveedor(self._sel_id, nom, tel, dir_, em)
        if ok:
            messagebox.showinfo("Éxito", msg); self._load_data()
        else:
            self._lbl_ue.config(text=msg)

    def _do_delete(self):
        id_ = self._var_del.get().strip()
        if not id_:
            messagebox.showwarning("Advertencia", "Ingresa el ID del proveedor."); return
        if not messagebox.askyesno("Confirmar", f"¿Eliminar proveedor con ID {id_}?"):
            return
        ok, msg = db.delete_proveedor(id_)
        messagebox.showinfo("Resultado", msg)
        self._var_del.set("")
        self._load_data()

    def _load_data(self, *_):
        self._populate(db.get_proveedores())

    def _on_search(self):
        q = self._var_s.get().strip()
        self._populate(db.search_proveedores(q) if q else db.get_proveedores())

    def _populate(self, data):
        self._tree.delete(*self._tree.get_children())
        rows = [(p["idProveedor"], p["nomProveedor"], p["numContacto"],
                 p["direccion"], p["email"]) for p in data]
        styles.tag_rows(self._tree, rows)
        self._lbl_count.config(text=f"Total: {len(data)}")

    def _on_select(self, _=None):
        sel = self._tree.selection()
        if not sel: return
        vals = self._tree.item(sel[0], "values")
        self._sel_id = vals[0]
        self._u_nom.set(vals[1])
        self._u_tel.set(vals[2])
        self._u_dir.set(vals[3])
        self._u_em.set(vals[4])
