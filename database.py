import sqlite3
import hashlib
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stock_smart.db")


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.executescript("""
        CREATE TABLE IF NOT EXISTS estados (
            idEstado    INTEGER PRIMARY KEY AUTOINCREMENT,
            estado      INTEGER NOT NULL,
            descripcion TEXT    NOT NULL
        );
        CREATE TABLE IF NOT EXISTS permisos (
            idPermiso INTEGER PRIMARY KEY AUTOINCREMENT,
            permiso   TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS proveedores (
            idProveedor  INTEGER PRIMARY KEY AUTOINCREMENT,
            nomProveedor TEXT NOT NULL,
            numContacto  TEXT NOT NULL,
            direccion    TEXT NOT NULL,
            email        TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS productos (
            idProducto  TEXT    PRIMARY KEY,
            nomProducto TEXT    NOT NULL,
            stock       INTEGER DEFAULT 0,
            precio      REAL    NOT NULL,
            descripcion TEXT    DEFAULT '',
            idProveedor INTEGER NOT NULL,
            stockMinimo INTEGER DEFAULT 5,
            FOREIGN KEY (idProveedor) REFERENCES proveedores(idProveedor)
        );
        CREATE TABLE IF NOT EXISTS usuarios (
            idUsuario  INTEGER PRIMARY KEY AUTOINCREMENT,
            nomUsuario TEXT NOT NULL,
            usuario    TEXT NOT NULL UNIQUE,
            contrasena TEXT NOT NULL,
            idPermiso  INTEGER NOT NULL,
            idEstado   INTEGER NOT NULL,
            FOREIGN KEY (idPermiso) REFERENCES permisos(idPermiso),
            FOREIGN KEY (idEstado)  REFERENCES estados(idEstado)
        );
        CREATE TABLE IF NOT EXISTS ventas (
            idVenta    TEXT PRIMARY KEY,
            fechaVenta TEXT NOT NULL,
            idUsuario  INTEGER,
            total      REAL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS detalles_venta (
            idDetalle      INTEGER PRIMARY KEY AUTOINCREMENT,
            idVenta        TEXT    NOT NULL,
            idProducto     TEXT    NOT NULL,
            nomProducto    TEXT    NOT NULL,
            cantidad       INTEGER NOT NULL,
            precioUnitario REAL    NOT NULL
        );
    """)

    c.execute("SELECT COUNT(*) as cnt FROM estados")
    if c.fetchone()["cnt"] == 0:
        c.executemany("INSERT INTO estados (estado, descripcion) VALUES (?,?)",
                      [(0, "Inactivo"), (1, "Activo")])
        c.executemany("INSERT INTO permisos (permiso) VALUES (?)",
                      [("Administrador",), ("Almacenista",), ("Vendedor",)])

        for nom, usr, raw, perm, est in [
            ("Administrador", "admin",   "admin",   1, 2),
            ("Almacenista",   "almacen", "almacen", 2, 2),
            ("Vendedor",      "ventas",  "ventas",  3, 2),
        ]:
            c.execute("""INSERT INTO usuarios (nomUsuario,usuario,contrasena,idPermiso,idEstado)
                         VALUES (?,?,?,?,?)""",
                      (nom, usr, hash_password(raw), perm, est))

        for prov in [
            ("Amazon",             "8116578439", "Calle Juan Núm:1 Col: Centro",       "ventas1@amazon.com"),
            ("Kinetronica",        "8117356897", "Calle Ana Núm:100 Col: Centro",       "ventas5@kinetronica.com"),
            ("Teckali Electronica","8167876876", "Calle Obrera Núm. 40 Col. Obrera",   "venta@teckalielectronica.com"),
            ("Mercado Libre",      "8165467567", "Calle Juan Gutiérrez #10 Col. Sur",  "venta@mercadolibre.com"),
        ]:
            c.execute("INSERT INTO proveedores (nomProveedor,numContacto,direccion,email) VALUES (?,?,?,?)", prov)

        for prod in [
            ("123456",   "Capacitor cerámico",      320, 2.0,   "Capacitor cerámico 1.5nF 0.0015uF",                 1, 20),
            ("327589",   "Transistor",               26, 335.0, "Transistor MOS F40NF06 STF40NF06 STP40NF06",        1,  5),
            ("54353636", "Sensor de movimiento",    205,  79.0, "Módulo HC-SR501 PIR compatible Arduino/RPi",         4, 10),
            ("75007614", "Arduino UNO R4 WiFi",      38, 186.0, "Placa microcontrolador Arm Cortex-M4 + WiFi",        1,  5),
            ("894638",   "Resistencia",             230,   2.0, "Resistencia 120k Ohm 5%",                            1, 30),
        ]:
            c.execute("""INSERT INTO productos
                         (idProducto,nomProducto,stock,precio,descripcion,idProveedor,stockMinimo)
                         VALUES (?,?,?,?,?,?,?)""", prod)

    conn.commit()
    conn.close()


# ── Authentication ────────────────────────────────────────────────────────────
def login(usuario: str, contrasena: str):
    conn = get_connection()
    row = conn.execute("""
        SELECT u.*, p.permiso, e.descripcion AS estado_desc
        FROM   usuarios u
        JOIN   permisos p ON u.idPermiso = p.idPermiso
        JOIN   estados  e ON u.idEstado  = e.idEstado
        WHERE  u.usuario = ? AND u.contrasena = ? AND u.idEstado = 2
    """, (usuario, hash_password(contrasena))).fetchone()
    conn.close()
    return dict(row) if row else None


# ── Catálogos ─────────────────────────────────────────────────────────────────
def get_permisos():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM permisos").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_estados():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM estados").fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Usuarios ──────────────────────────────────────────────────────────────────
def _usuarios_query(where="", params=()):
    conn = get_connection()
    rows = conn.execute(f"""
        SELECT u.*, p.permiso, e.descripcion AS estado_desc
        FROM   usuarios u
        JOIN   permisos p ON u.idPermiso = p.idPermiso
        JOIN   estados  e ON u.idEstado  = e.idEstado
        {where}
        ORDER BY u.nomUsuario
    """, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_usuarios():
    return _usuarios_query()

def search_usuarios(q):
    return _usuarios_query("WHERE u.nomUsuario LIKE ? OR u.usuario LIKE ?",
                           (f"%{q}%", f"%{q}%"))

def insert_usuario(nomUsuario, usuario, contrasena, idPermiso, idEstado):
    conn = get_connection()
    try:
        conn.execute("""INSERT INTO usuarios (nomUsuario,usuario,contrasena,idPermiso,idEstado)
                        VALUES (?,?,?,?,?)""",
                     (nomUsuario, usuario, hash_password(contrasena), idPermiso, idEstado))
        conn.commit()
        return True, "Usuario agregado exitosamente."
    except sqlite3.IntegrityError:
        return False, "El nombre de usuario ya existe."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def update_usuario(idUsuario, nomUsuario, usuario, contrasena, idPermiso, idEstado):
    conn = get_connection()
    try:
        if contrasena:
            conn.execute("""UPDATE usuarios SET nomUsuario=?,usuario=?,contrasena=?,idPermiso=?,idEstado=?
                            WHERE idUsuario=?""",
                         (nomUsuario, usuario, hash_password(contrasena), idPermiso, idEstado, idUsuario))
        else:
            conn.execute("""UPDATE usuarios SET nomUsuario=?,usuario=?,idPermiso=?,idEstado=?
                            WHERE idUsuario=?""",
                         (nomUsuario, usuario, idPermiso, idEstado, idUsuario))
        conn.commit()
        return True, "Usuario actualizado exitosamente."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def delete_usuario(idUsuario):
    conn = get_connection()
    try:
        conn.execute("DELETE FROM usuarios WHERE idUsuario=?", (idUsuario,))
        conn.commit()
        return True, "Usuario eliminado."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


# ── Proveedores ───────────────────────────────────────────────────────────────
def get_proveedores():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM proveedores ORDER BY nomProveedor").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def search_proveedores(q):
    conn = get_connection()
    rows = conn.execute("SELECT * FROM proveedores WHERE nomProveedor LIKE ? ORDER BY nomProveedor",
                        (f"%{q}%",)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def insert_proveedor(nomProveedor, numContacto, direccion, email):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO proveedores (nomProveedor,numContacto,direccion,email) VALUES (?,?,?,?)",
                     (nomProveedor, numContacto, direccion, email))
        conn.commit()
        return True, "Proveedor agregado exitosamente."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def update_proveedor(idProveedor, nomProveedor, numContacto, direccion, email):
    conn = get_connection()
    try:
        conn.execute("""UPDATE proveedores SET nomProveedor=?,numContacto=?,direccion=?,email=?
                        WHERE idProveedor=?""",
                     (nomProveedor, numContacto, direccion, email, idProveedor))
        conn.commit()
        return True, "Proveedor actualizado exitosamente."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def delete_proveedor(idProveedor):
    conn = get_connection()
    try:
        conn.execute("DELETE FROM proveedores WHERE idProveedor=?", (idProveedor,))
        conn.commit()
        return True, "Proveedor eliminado."
    except sqlite3.IntegrityError:
        return False, "No se puede eliminar: tiene productos asociados."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


# ── Productos ─────────────────────────────────────────────────────────────────
def _productos_query(where="", params=()):
    conn = get_connection()
    rows = conn.execute(f"""
        SELECT p.*, prov.nomProveedor
        FROM   productos  p
        JOIN   proveedores prov ON p.idProveedor = prov.idProveedor
        {where}
        ORDER BY p.nomProducto
    """, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_productos():
    return _productos_query()

def search_productos(q):
    return _productos_query("WHERE p.idProducto LIKE ? OR p.nomProducto LIKE ?",
                            (f"%{q}%", f"%{q}%"))

def get_producto_by_codigo(codigo):
    conn = get_connection()
    row = conn.execute("""
        SELECT p.*, prov.nomProveedor
        FROM   productos p
        JOIN   proveedores prov ON p.idProveedor = prov.idProveedor
        WHERE  p.idProducto LIKE ?
    """, (f"{codigo}%",)).fetchone()
    conn.close()
    return dict(row) if row else None

def insert_producto(idProducto, nomProducto, stock, precio, descripcion, idProveedor, stockMinimo=5):
    conn = get_connection()
    try:
        conn.execute("""INSERT INTO productos
                        (idProducto,nomProducto,stock,precio,descripcion,idProveedor,stockMinimo)
                        VALUES (?,?,?,?,?,?,?)""",
                     (idProducto, nomProducto, int(stock), float(precio),
                      descripcion, int(idProveedor), int(stockMinimo)))
        conn.commit()
        return True, "Producto agregado exitosamente."
    except sqlite3.IntegrityError:
        return False, "El ID de producto ya existe."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def update_producto(idProducto, nomProducto, stock, precio, descripcion, idProveedor, stockMinimo=5):
    conn = get_connection()
    try:
        conn.execute("""UPDATE productos
                        SET nomProducto=?,stock=?,precio=?,descripcion=?,idProveedor=?,stockMinimo=?
                        WHERE idProducto=?""",
                     (nomProducto, int(stock), float(precio),
                      descripcion, int(idProveedor), int(stockMinimo), idProducto))
        conn.commit()
        return True, "Producto actualizado exitosamente."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def delete_producto(idProducto):
    conn = get_connection()
    try:
        conn.execute("DELETE FROM productos WHERE idProducto=?", (idProducto,))
        conn.commit()
        return True, "Producto eliminado."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def get_low_stock():
    conn = get_connection()
    rows = conn.execute("""
        SELECT p.*, prov.nomProveedor
        FROM   productos p
        JOIN   proveedores prov ON p.idProveedor = prov.idProveedor
        WHERE  p.stock <= p.stockMinimo
        ORDER BY p.stock
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Ventas ────────────────────────────────────────────────────────────────────
def insert_venta(idVenta, fechaVenta, idUsuario, detalles, total):
    """detalles: list of dicts with keys idProducto, nomProducto, cantidad, precioUnitario"""
    conn = get_connection()
    try:
        conn.execute("INSERT INTO ventas (idVenta,fechaVenta,idUsuario,total) VALUES (?,?,?,?)",
                     (idVenta, fechaVenta, idUsuario, total))
        for d in detalles:
            conn.execute("""INSERT INTO detalles_venta
                            (idVenta,idProducto,nomProducto,cantidad,precioUnitario)
                            VALUES (?,?,?,?,?)""",
                         (idVenta, d["idProducto"], d["nomProducto"],
                          d["cantidad"], d["precioUnitario"]))
            conn.execute("UPDATE productos SET stock = stock - ? WHERE idProducto = ?",
                         (d["cantidad"], d["idProducto"]))
        conn.commit()
        return True, "Venta registrada exitosamente."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

def get_ventas_rango(fi, ff):
    conn = get_connection()
    rows = conn.execute("""
        SELECT v.*, COALESCE(u.nomUsuario,'Desconocido') AS nomUsuario
        FROM   ventas v
        LEFT   JOIN usuarios u ON v.idUsuario = u.idUsuario
        WHERE  v.fechaVenta BETWEEN ? AND ?
        ORDER  BY v.fechaVenta DESC
    """, (fi, ff + " 23:59:59")).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_ventas_productos_rango(fi, ff):
    conn = get_connection()
    rows = conn.execute("""
        SELECT dv.idProducto, dv.nomProducto,
               SUM(dv.cantidad) AS totalVendido,
               SUM(dv.cantidad * dv.precioUnitario) AS totalIngresos
        FROM   detalles_venta dv
        JOIN   ventas v ON dv.idVenta = v.idVenta
        WHERE  v.fechaVenta BETWEEN ? AND ?
        GROUP  BY dv.idProducto, dv.nomProducto
        ORDER  BY totalVendido DESC
    """, (fi, ff + " 23:59:59")).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_ventas_usuarios_rango(fi, ff):
    conn = get_connection()
    rows = conn.execute("""
        SELECT v.idUsuario,
               COALESCE(u.nomUsuario,'Desconocido') AS nomUsuario,
               SUM(v.total)        AS totalVendido,
               COUNT(v.idVenta)    AS numVentas
        FROM   ventas v
        LEFT   JOIN usuarios u ON v.idUsuario = u.idUsuario
        WHERE  v.fechaVenta BETWEEN ? AND ?
        GROUP  BY v.idUsuario
        ORDER  BY totalVendido DESC
    """, (fi, ff + " 23:59:59")).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_detalles_venta(idVenta):
    conn = get_connection()
    rows = conn.execute("SELECT * FROM detalles_venta WHERE idVenta=?", (idVenta,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Dashboard stats ───────────────────────────────────────────────────────────
def get_dashboard_stats():
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    c = conn.cursor()
    tp  = c.execute("SELECT COUNT(*) FROM productos").fetchone()[0]
    tpr = c.execute("SELECT COUNT(*) FROM proveedores").fetchone()[0]
    tu  = c.execute("SELECT COUNT(*) FROM usuarios WHERE idEstado=2").fetchone()[0]
    vh  = c.execute("SELECT COALESCE(SUM(total),0) FROM ventas WHERE fechaVenta LIKE ?",
                    (f"{today}%",)).fetchone()[0]
    bs  = c.execute("SELECT COUNT(*) FROM productos WHERE stock <= stockMinimo").fetchone()[0]
    conn.close()
    return dict(total_productos=tp, total_proveedores=tpr, total_usuarios=tu,
                ventas_hoy=vh, bajo_stock=bs)
