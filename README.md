# ⚖️ Sistema Jurídico

**Sistema Integral de Gestión Legal para Despachos de Abogados**

Aplicación de escritorio desarrollada en Python que permite gestionar clientes, expedientes, audiencias, honorarios, documentos y toda la operación diaria de un despacho jurídico. Interfaz moderna en azul noche y blanco, base de datos local SQLite, y empaquetado a `.exe` para distribución.

---

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Módulos](#-módulos)
- [Requisitos](#-requisitos)
- [Instalación](#-instalación)
- [Uso](#-uso)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Generar el .exe](#-generar-el-exe)
- [Tecnologías](#-tecnologías)
- [Capturas](#-capturas)
- [Licencia](#-licencia)
- [Autor](#-autor)

---

## ✨ Características

- 🔐 **Login seguro** con contraseñas hasheadas (SHA-256) y bloqueo tras 3 intentos fallidos.
- 💾 **Base de datos local SQLite** — sin servidores, sin configuración, todo en un archivo.
- 🎨 **Interfaz profesional** en azul noche + blanco, con tarjetas y tablas responsivas.
- 📊 **Reportes en tiempo real** con balance financiero y desglose de casos.
- 🖨️ **Empaquetable a `.exe`** con PyInstaller para distribución sin Python.
- 💼 **Diseñado para abogados** — lenguaje y estructura pensados en la práctica legal.

---

## 🧩 Módulos

| # | Módulo | Descripción |
|---|--------|-------------|
| 1 | **Dashboard** | Panel principal con KPIs y alertas del día |
| 2 | **Clientes** | CRUD completo de la cartera de clientes |
| 3 | **Expedientes** | Registro de casos judiciales y su estado |
| 4 | **Seguimiento** | Bitácora de actuaciones por expediente |
| 5 | **Agenda** | Calendario de audiencias y plazos |
| 6 | **Vencimientos** | Alertas de plazos próximos a vencer |
| 7 | **Documentos** | Repositorio de archivos adjuntos |
| 8 | **Contratos / Escritos** | Gestión de documentos legales |
| 9 | **Finanzas** | Honorarios, pagos, gastos y balance |
| 10 | **Reportes** | Estadísticas y resumen financiero |
| 11 | **Usuarios** | Administración de cuentas y permisos |
| 12 | **Despacho** | Configuración general y respaldos |

---

## 💻 Requisitos

- **Python 3.12** (o superior)
- **Windows 10/11** (también funciona en Linux y macOS con ajustes mínimos)
- **Tkinter** (incluido con Python en Windows)

### Dependencias opcionales (recomendadas)

```bash
pip install openpyxl reportlab
```

- `openpyxl` → para exportar a Excel (en desarrollo)
- `reportlab` → para exportar a PDF (en desarrollo)

---

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/sistema-juridico.git
cd sistema-juridico
```

### 2. Crear entorno virtual

**Windows (PowerShell):**
```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
python3.12 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install --upgrade pip
pip install openpyxl reportlab
```

> Tkinter y SQLite vienen incluidos con Python, no requieren instalación adicional.

### 4. Ejecutar

```bash
python main.py
```

---

## 🖥️ Uso

### Primer arranque

1. Al iniciar por primera vez, se crea automáticamente la base de datos en `datos/despacho.db`.
2. Se crea el usuario administrador por defecto:
   - **Usuario:** `admin`
   - **Contraseña:** `admin`

> ⚠️ **Importante:** Cambia la contraseña de `admin` desde el módulo **Usuarios** antes de usar el sistema en producción.

### Flujo típico

1. **Configurar el despacho** → Módulo *Despacho* (nombre, RUC, moneda).
2. **Registrar clientes** → Módulo *Clientes*.
3. **Crear expedientes** → Módulo *Expedientes* (vinculados a un cliente).
4. **Agendar audiencias y plazos** → Módulo *Agenda*.
5. **Registrar honorarios y gastos** → Módulo *Finanzas*.
6. **Consultar el balance** → Módulo *Reportes*.

### Atajos de teclado

- `Enter` en el login → iniciar sesión.
- Doble clic en la tabla de *Documentos* o *Contratos* → abrir el archivo adjunto.

### Respaldos

Desde el módulo **Despacho** → botón **CREAR RESPALDO AHORA** genera un `.zip` con la base de datos y los documentos. Guárdalo en un lugar seguro.

---

## 📁 Estructura del Proyecto

```
sistema-juridico/
├── main.py                  # Punto de entrada (login)
├── basedatos.py             # Conexión SQLite y creación de tablas
├── utilidades.py            # Paleta de colores y helpers de diseño
├── sistema_juridico.spec    # Configuración de PyInstaller
├── requirements.txt         # Dependencias (opcional)
├── .gitignore
├── README.md
├── interfaz/
│   ├── __init__.py
│   ├── dashboard.py
│   ├── clientes.py
│   ├── expedientes.py
│   ├── seguimiento.py
│   ├── agenda.py
│   ├── finanzas.py
│   ├── documentos.py
│   ├── contratos.py
│   ├── reportes.py
│   ├── usuarios.py
│   └── despacho.py
└── datos/                   # (creada automáticamente, NO se sube a Git)
    └── despacho.db
```

---

## 📦 Generar el .exe

### 1. Instalar PyInstaller

```bash
pip install pyinstaller
```

### 2. Compilar

```bash
pyinstaller --clean sistema_juridico.spec
```

### 3. Resultado

El ejecutable aparecerá en `dist/SistemaJuridico.exe`.

### 4. Distribución

Entrega al usuario final una carpeta con:

```
SistemaJuridico/
├── SistemaJuridico.exe
└── datos/                 # (se crea sola al primer arranque)
    └── despacho.db
```

> La carpeta `datos/` **debe estar al lado del `.exe`** para que los datos persistan entre sesiones.

---

## 🛠️ Tecnologías

- **Python 3.12** — Lenguaje principal
- **Tkinter** — Interfaz gráfica nativa
- **SQLite 3** — Base de datos embebida
- **hashlib** — Hash de contraseñas (SHA-256)
- **PyInstaller** — Empaquetado a `.exe`
- **openpyxl** — (opcional) Exportación a Excel
- **reportlab** — (opcional) Generación de PDF

---

## 📸 Capturas

> *(Añade aquí capturas de pantalla del sistema una vez desplegado)*

| Login | Dashboard |
|-------|-----------|
| ![Login](docs/login.png) | ![Dashboard](docs/dashboard.png) |

| Clientes | Finanzas |
|----------|----------|
| ![Clientes](docs/clientes.png) | ![Finanzas](docs/finanzas.png) |

---

## 🤝 Contribuir

Las contribuciones son bienvenidas. Por favor:

1. Haz un fork del proyecto.
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`).
3. Haz commit de tus cambios (`git commit -m 'Añade nueva funcionalidad'`).
4. Haz push a la rama (`git push origin feature/nueva-funcionalidad`).
5. Abre un Pull Request.

---

## 📄 Licencia

Este proyecto está bajo la licencia **MIT**. Consulta el archivo [LICENSE](LICENSE) para más detalles.

---

## 👨‍💼 Autor

Desarrollado para despachos jurídicos que buscan digitalizar su operación sin depender de software costoso o en la nube.

**Contacto:** tu.email@ejemplo.com

---

## ⭐ ¿Te resultó útil?

Si este proyecto te sirvió, dale una ⭐ en GitHub. ¡Motiva a seguir mejorándolo!