# ⚡ Stock Smart — Sistema de Gestión de Inventario v2.0

Sistema de inventario y ventas para tienda de **componentes electrónicos**, desarrollado con Python + Tkinter + SQLite.

---

## 🚀 Instalación y ejecución

### 1. Requisitos previos
- Python 3.8 o superior
- pip

### 2. Instalar dependencias opcionales
```bash
pip install -r requirements.txt
```

> **Nota:** El sistema funciona sin estas dependencias, pero sin ellas:
> - `matplotlib` → no se muestran las gráficas en Reportes
> - `fpdf2`       → no se generan PDFs de tickets ni reportes

### 3. Ejecutar
```bash
python main.py
```

---

## 🔑 Credenciales predeterminadas

| Usuario  | Contraseña | Rol           | Acceso                        |
|----------|------------|---------------|-------------------------------|
| `admin`  | `admin`    | Administrador | Todo el sistema               |
| `almacen`| `almacen`  | Almacenista   | Proveedores + Productos       |
| `ventas` | `ventas`   | Vendedor      | Ventas + Reportes             |

---

## 📂 Estructura del proyecto

```
stock_smart/
├── main.py                 # Punto de entrada
├── database.py             # Capa de datos (SQLite)
├── styles.py               # Tema visual y widgets reutilizables
├── requirements.txt
├── stock_smart.db          # Base de datos (creada al ejecutar)
└── views/
    ├── login_view.py       # Pantalla de inicio de sesión
    ├── main_window.py      # Ventana principal + navegación
    ├── dashboard_view.py   # Panel con métricas y alertas
    ├── usuarios_view.py    # CRUD de usuarios
    ├── proveedores_view.py # CRUD de proveedores
    ├── productos_view.py   # CRUD de productos (con alerta de bajo stock)
    ├── ventas_view.py      # Punto de venta + ticket PDF
    └── reportes_view.py    # Reportes con gráficas + PDF
```

---

## ✨ Funcionalidades implementadas

### Seguridad
- Contraseñas hasheadas con **SHA-256**
- Control de acceso basado en roles (Admin / Almacenista / Vendedor)
- Confirmación al cerrar sesión o salir

### Módulos
| Módulo        | Funciones                                                              |
|---------------|------------------------------------------------------------------------|
| **Dashboard** | Tarjetas con métricas en tiempo real, lista de productos bajo stock    |
| **Usuarios**  | CRUD completo, búsqueda en tiempo real, validación de contraseña       |
| **Proveedores**| CRUD completo, validación de email con regex, teléfono solo numérico  |
| **Productos** | CRUD completo, stock mínimo configurable, fila roja si bajo stock      |
| **Ventas**    | POS con carrito, validación de stock, ticket PDF por venta             |
| **Reportes**  | Filtro por rango de fechas, gráficas de barras, exportar PDF           |

### Validaciones
- Campos numéricos bloquean letras automáticamente
- Email validado con expresión regular
- No se puede vender si el stock es insuficiente
- Búsqueda en tiempo real sin necesidad de presionar "Buscar"

---

## 🖥️ Capturas de pantalla

El sistema utiliza una paleta naranja (`#E8650A`) con diseño flat/moderno, coherente
con la identidad visual del sistema MLSGJ mostrado en los mockups originales.

---

## 📄 Archivos generados

- `stock_smart.db` — base de datos SQLite (se crea automáticamente)
- `ticket_YYYYMMDD_HHMMSS.pdf` — ticket de venta (requiere fpdf2)
- `reporte_YYYYMMDD_HHMMSS.pdf` — reporte de ventas (requiere fpdf2)
