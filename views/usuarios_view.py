import tkinter as tk
from tkinter import ttk, messagebox
import styles
import database as db


class UsuariosView(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=styles.BG)
        self.current_user = user
        self._permisos = {p["permiso"]: p["idPermiso"] for p in db.get_permisos()}
        self._estados  = {e["descripcion"]: e["idEstado"] for e in db.get_estados()}
        self._sel_id   = None
        self._build()
        self._load_data()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build(self):
        # Title
        hdr = tk.Frame(self, bg=styles.BG, pady=12)
        hdr.pack(fill="x", padx=22)
        tk.Label(hdr, text="👥  Gestión de Usuarios", font=styles.F_TITLE,
                 bg=styles.BG, fg=styles.TEXT).pack(side="left")

        # Search bar
        sf = tk.Frame(self, bg=styles.CARD, pady=8,
                      highlightthickness=1, highlightbackground=styles.BORDER)
        sf.pack(fill="x", padx=22, pady=(0, 8))
        tk.Label(sf, text="Buscar:", font=styles.F_BOLD,
                 bg=styles.CARD, fg=styles.TEXT, padx=10).pack(side="left")
        self._var_search = tk.StringVar()
        self._var_search.trace_add("write", lambda *_: self._on_search())
        ttk.Entry(sf, textvariable=self._var_search,
                  font=styles.F_BODY, width=30).pack(side="left", padx=4, ipady=5)
        styles.btn(sf, "Mostrar todos", self._load_data, padx=12, pady=4).pack(side="left", padx=6)
        self._lbl_count = tk.Label(sf, text="", font=styles.F_SMALL,
                                   bg=styles.CARD, fg=styles.TEXT_MUTED)
        self._lbl_count.pack(side="right", padx=14)

        # Body: forms + table
        body = tk.Frame(self, bg=styles.BG)
        body.pack(fill="both", expand=True, padx=22, pady=(0, 14))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.columnconfigure(2, weight=3)
        body.rowconfigure(0, weight=1)

        self._build_add_form(body)
        self._build_upd_form(body)
        self._build_table(body)

        # Delete panel (bottom left)
        del_f = tk.Frame(self, bg=styles.CARD, padx=12, pady=8,
                         highlightthickness=1, highlightbackground=styles.BORDER)
        del_f.pack(fill="x", padx=22, pady=(0, 8))
        tk.Label(del_f, text="🗑  Eliminar Usuario – ID:",
                 font=styles.F_BOLD, bg=styles.CARD, fg=styles.TEXT).pack(side="left", padx=(0,8))
        self._var_del = tk.StringVar()
        ttk.Entry(del_f, textvariable=self._var_del,
                  font=styles.F_BODY, width=10).pack(side="left", ipady=4)
        styles.btn(del_f, "ELIMINAR", self._do_delete,
                   bg=styles.DANGER, padx=14, pady=4).pack(side="left", padx=10)

    def _field_row(self, parent, label, row, var=None, show=None):
        tk.Label(parent, text=label, font=styles.F_SMALL,
                 bg=styles.CARD, fg=styles.TEXT_MUTED).grid(
            row=row, column=0, sticky="w", pady=2, padx=(8, 4))
        if var is None:
            var = tk.StringVar()
        e = ttk.Entry(parent, textvariable=var, font=styles.F_BODY,
                      width=22, show=show or "")
        e.grid(row=row, column=1, sticky="ew", pady=2, padx=(0, 8), ipady=5)
        return var

    def _combo_row(self, parent, label, row, values):
        tk.Label(parent, text=label, font=styles.F_SMALL,
                 bg=styles.CARD, fg=styles.TEXT_MUTED).grid(
            row=row, column=0, sticky="w", pady=2, padx=(8, 4))
        var = tk.StringVar()
        cb = ttk.Combobox(parent, textvariable=var, values=values,
                          state="readonly", font=styles.F_BODY, width=20)
        cb.grid(row=row, column=1, sticky="ew", pady=2, padx=(0, 8), ipady=4)
        return var

    def _build_add_form(self, parent):
        outer, inner = styles.section_frame(parent, "AGREGAR USUARIO")
        outer.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        inner.columnconfigure(1, weight=1)

        self._a_nom  = self._field_row(inner, "Nombre completo:", 0)
        self._a_usr  = self._field_row(inner, "Usuario:",         1)
        self._a_pw   = self._field_row(inner, "Contraseña:",      2, show="●")
        self._a_perm = self._combo_row(inner, "Permiso:",         3, list(self._permisos))
        self._a_est  = self._combo_row(inner, "Estado:",          4, list(self._estados))
        self._a_perm.set(list(self._permisos)[0])
        self._a_est.set("Activo")
        self._lbl_a_err = tk.Label(inner, text="", font=styles.F_SMALL,
                                   bg=styles.CARD, fg=styles.DANGER, wraplength=200)
        self._lbl_a_err.grid(row=5, column=0, columnspan=2, sticky="w", padx=8)
        styles.btn(inner, "✚  AGREGAR", self._do_add, pady=5).grid(
            row=6, column=0, columnspan=2, sticky="ew", padx=8, pady=8)

    def _build_upd_form(self, parent):
        outer, inner = styles.section_frame(parent, "ACTUALIZAR USUARIO")
        outer.grid(row=0, column=1, sticky="nsew", padx=(0, 6))
        inner.columnconfigure(1, weight=1)
        tk.Label(inner, text="(Selecciona en la tabla)", font=styles.F_SMALL,
                 bg=styles.CARD, fg=styles.TEXT_MUTED).grid(
            row=0, column=0, columnspan=2, sticky="w", padx=8, pady=2)
        self._u_nom  = self._field_row(inner, "Nombre completo:", 1)
        self._u_usr  = self._field_row(inner, "Usuario:",         2)
        self._u_pw   = self._field_row(inner, "Nueva contraseña:",3, show="●")
        self._u_perm = self._combo_row(inner, "Permiso:",         4, list(self._permisos))
        self._u_est  = self._combo_row(inner, "Estado:",          5, list(self._estados))
        self._lbl_u_err = tk.Label(inner, text="", font=styles.F_SMALL,
                                   bg=styles.CARD, fg=styles.DANGER, wraplength=200)
        self._lbl_u_err.grid(row=6, column=0, columnspan=2, sticky="w", padx=8)
        styles.btn(inner, "✎  ACTUALIZAR", self._do_update, pady=5).grid(
            row=7, column=0, columnspan=2, sticky="ew", padx=8, pady=8)

    def _build_table(self, parent):
        outer, inner = styles.section_frame(parent, "LISTA DE USUARIOS")
        outer.grid(row=0, column=2, sticky="nsew")
        cols = ("ID", "Nombre", "Usuario", "Permiso", "Estado")
        tf, self._tree = styles.scrolled_tree(inner, cols, heights=16)
        for col, w in zip(cols, (40, 180, 120, 110, 70)):
            self._tree.heading(col, text=col)
            self._tree.column(col, width=w, minwidth=30)
        tf.pack(fill="both", expand=True)
        self._tree.bind("<<TreeviewSelect>>", self._on_select)

    # ── Logic ─────────────────────────────────────────────────────────────────
    def _validate_form(self, nom, usr, pw, perm, est, is_add):
        if not nom or not usr:
            return "Nombre y usuario son obligatorios."
        if is_add and not pw:
            return "La contraseña es obligatoria para nuevo usuario."
        if pw and len(pw) < 4:
            return "La contraseña debe tener al menos 4 caracteres."
        if not perm or not est:
            return "Selecciona permiso y estado."
        return ""

    def _do_add(self):
        nom, usr = self._a_nom.get().strip(), self._a_usr.get().strip()
        pw, perm, est = (self._a_pw.get().strip(),
                         self._a_perm.get(), self._a_est.get())
        err = self._validate_form(nom, usr, pw, perm, est, True)
        if err:
            self._lbl_a_err.config(text=err); return
        self._lbl_a_err.config(text="")
        ok, msg = db.insert_usuario(nom, usr, pw,
                                    self._permisos[perm], self._estados[est])
        if ok:
            messagebox.showinfo("Éxito", msg)
            self._clear_add()
            self._load_data()
        else:
            self._lbl_a_err.config(text=msg)

    def _do_update(self):
        if not self._sel_id:
            messagebox.showwarning("Advertencia", "Selecciona un usuario en la tabla.")
            return
        nom, usr = self._u_nom.get().strip(), self._u_usr.get().strip()
        pw, perm, est = (self._u_pw.get().strip(),
                         self._u_perm.get(), self._u_est.get())
        err = self._validate_form(nom, usr, pw, perm, est, False)
        if err:
            self._lbl_u_err.config(text=err); return
        self._lbl_u_err.config(text="")
        ok, msg = db.update_usuario(self._sel_id, nom, usr, pw,
                                    self._permisos[perm], self._estados[est])
        if ok:
            messagebox.showinfo("Éxito", msg); self._load_data()
        else:
            self._lbl_u_err.config(text=msg)

    def _do_delete(self):
        id_ = self._var_del.get().strip()
        if not id_:
            messagebox.showwarning("Advertencia", "Ingresa el ID del usuario a eliminar.")
            return
        if not messagebox.askyesno("Confirmar", f"¿Eliminar usuario con ID {id_}?"):
            return
        ok, msg = db.delete_usuario(id_)
        messagebox.showinfo("Resultado", msg)
        self._var_del.set("")
        self._load_data()

    def _load_data(self, *_):
        self._populate(db.get_usuarios())

    def _on_search(self):
        q = self._var_search.get().strip()
        self._populate(db.search_usuarios(q) if q else db.get_usuarios())

    def _populate(self, data):
        self._tree.delete(*self._tree.get_children())
        rows = [(u["idUsuario"], u["nomUsuario"], u["usuario"],
                 u["permiso"], u["estado_desc"]) for u in data]
        styles.tag_rows(self._tree, rows)
        self._lbl_count.config(text=f"Total: {len(data)}")

    def _on_select(self, _=None):
        sel = self._tree.selection()
        if not sel:
            return
        vals = self._tree.item(sel[0], "values")
        self._sel_id = vals[0]
        # Find full record
        data = db.search_usuarios(str(vals[1]))
        rec = next((u for u in data if str(u["idUsuario"]) == str(self._sel_id)), None)
        if not rec:
            return
        self._u_nom.set(rec["nomUsuario"])
        self._u_usr.set(rec["usuario"])
        self._u_pw.set("")
        self._u_perm.set(rec["permiso"])
        self._u_est.set(rec["estado_desc"])

    def _clear_add(self):
        for v in (self._a_nom, self._a_usr, self._a_pw):
            v.set("")
        self._a_perm.set(list(self._permisos)[0])
        self._a_est.set("Activo")
