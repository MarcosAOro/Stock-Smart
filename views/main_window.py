import tkinter as tk
from tkinter import messagebox
import styles


class MainWindow(tk.Frame):
    # (view_name, label, min_permiso)  —  permiso 1=Admin 2=Almacen 3=Vendedor
    NAV_ITEMS = [
        ("dashboard",   "🏠 Inicio",        1),
        ("usuarios",    "👥 Usuarios",       1),
        ("proveedores", "🏭 Proveedores",    2),
        ("productos",   "📦 Productos",      2),
        ("ventas",      "🛒 Ventas",         3),
        ("reportes",    "📊 Reportes",       3),
    ]

    def __init__(self, parent, user, on_logout):
        super().__init__(parent, bg=styles.BG)
        self.user      = user
        self.on_logout = on_logout
        self._nav_btns = {}
        self._build()
        self.show_view("dashboard")

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build(self):
        self._make_header()
        self._make_navbar()
        self._content = tk.Frame(self, bg=styles.BG)
        self._content.pack(fill="both", expand=True)

    def _make_header(self):
        hdr = tk.Frame(self, bg=styles.HEADER_BG, height=70)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        # Logo area
        logo_f = tk.Frame(hdr, bg=styles.HEADER_BG)
        logo_f.pack(side="left", padx=20)
        tk.Label(logo_f, text="⚡", font=("Segoe UI", 28),
                 bg=styles.HEADER_BG, fg=styles.WHITE).pack(side="left")
        title_f = tk.Frame(logo_f, bg=styles.HEADER_BG)
        title_f.pack(side="left", padx=6)
        tk.Label(title_f, text="Stock Smart", font=styles.F_LOGO,
                 bg=styles.HEADER_BG, fg=styles.WHITE).pack(anchor="w")
        tk.Label(title_f, text="GESTIÓN DE INVENTARIO", font=styles.F_SMALL,
                 bg=styles.HEADER_BG, fg="#FFD0A8").pack(anchor="w")

        # User info on right
        usr_f = tk.Frame(hdr, bg=styles.HEADER_BG)
        usr_f.pack(side="right", padx=20)
        role = self.user.get("permiso", "")
        name = self.user.get("nomUsuario", "")
        tk.Label(usr_f, text=f"👤  {name}", font=styles.F_BOLD,
                 bg=styles.HEADER_BG, fg=styles.WHITE).pack(anchor="e")
        tk.Label(usr_f, text=role, font=styles.F_SMALL,
                 bg=styles.HEADER_BG, fg="#FFD0A8").pack(anchor="e")

    def _make_navbar(self):
        nav = tk.Frame(self, bg=styles.NAV_BG, height=40)
        nav.pack(fill="x")
        nav.pack_propagate(False)

        perm = self.user.get("idPermiso", 1)
        left = tk.Frame(nav, bg=styles.NAV_BG)
        left.pack(side="left", fill="y")

        for name, label, min_p in self.NAV_ITEMS:
            if perm <= min_p:          # 1=Admin sees all, etc.
                b = tk.Button(
                    left, text=label, font=styles.F_NAV,
                    bg=styles.NAV_BG, fg=styles.WHITE,
                    activebackground=styles.PRIMARY_DARK,
                    activeforeground=styles.WHITE,
                    relief="flat", cursor="hand2",
                    padx=14, pady=6,
                    command=lambda n=name: self.show_view(n))
                b.pack(side="left", fill="y")
                self._nav_btns[name] = b

        # Right side: Cerrar Sesión / Salir
        right = tk.Frame(nav, bg=styles.NAV_BG)
        right.pack(side="right", fill="y")
        for lbl, cmd in [("🔓 Cerrar Sesión", self._cerrar_sesion),
                          ("✖ Salir",          self._salir)]:
            tk.Button(right, text=lbl, font=styles.F_NAV,
                      bg=styles.NAV_BG, fg=styles.WHITE,
                      activebackground=styles.PRIMARY_DARK,
                      activeforeground=styles.WHITE,
                      relief="flat", cursor="hand2",
                      padx=12, pady=6, command=cmd).pack(side="left", fill="y")

    # ── Navigation ────────────────────────────────────────────────────────────
    def show_view(self, name):
        for w in self._content.winfo_children():
            w.destroy()

        # Highlight active button
        for n, b in self._nav_btns.items():
            b.config(bg=styles.PRIMARY_DARK if n == name else styles.NAV_BG)

        view = self._create_view(name)
        view.pack(fill="both", expand=True)

    def _create_view(self, name):
        from views.dashboard_view   import DashboardView
        from views.usuarios_view    import UsuariosView
        from views.proveedores_view import ProveedoresView
        from views.productos_view   import ProductosView
        from views.ventas_view      import VentasView
        from views.reportes_view    import ReportesView

        map_ = {
            "dashboard":   DashboardView,
            "usuarios":    UsuariosView,
            "proveedores": ProveedoresView,
            "productos":   ProductosView,
            "ventas":      VentasView,
            "reportes":    ReportesView,
        }
        return map_[name](self._content, self.user)

    # ── Session actions ───────────────────────────────────────────────────────
    def _cerrar_sesion(self):
        if messagebox.askyesno("Cerrar Sesión", "¿Deseas cerrar la sesión actual?"):
            self.destroy()
            self.on_logout()

    def _salir(self):
        if messagebox.askyesno("Salir", "¿Deseas salir del sistema?"):
            self.winfo_toplevel().destroy()
