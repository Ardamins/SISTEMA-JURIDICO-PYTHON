# utilidades.py
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import ttk          # ← ESTA LÍNEA ES LA QUE FALTA
# Paleta
AZUL_NOCHE   = "#0B1F3A"
AZUL_NOCHE_2 = "#132F52"
AZUL_ACENTO  = "#1E5AA8"
AZUL_HOVER   = "#2B6FC4"
BLANCO       = "#FFFFFF"
GRIS_FONDO   = "#F4F6F9"
GRIS_TEXTO   = "#7F8C8D"
GRIS_BORDE   = "#DDE3EC"
VERDE_OK     = "#1E8449"
ROJO_ERROR   = "#A93226"
DORADO       = "#C9A227"

def hoy():
    return datetime.now().strftime("%Y-%m-%d")

def fecha_legible(fecha_str):
    try:
        return datetime.strptime(fecha_str, "%Y-%m-%d").strftime("%d/%m/%Y")
    except Exception:
        return fecha_str or ""

def proximos_dias(dias=7):
    return (datetime.now() + timedelta(days=dias)).strftime("%Y-%m-%d")

def mostrar_alerta(mensaje, tipo="info"):
    from tkinter import messagebox
    if tipo == "error":
        messagebox.showerror("Error", mensaje)
    elif tipo == "warning":
        messagebox.showwarning("Aviso", mensaje)
    else:
        messagebox.showinfo("Información", mensaje)

# ---------- Helpers de estilo ----------
def boton_primario(parent, texto, comando, ancho=None):
    b = tk.Button(parent, text=texto, command=comando, bg=AZUL_ACENTO, fg=BLANCO,
                  font=("Segoe UI", 10, "bold"), relief="flat", bd=0, cursor="hand2",
                  activebackground=AZUL_HOVER, activeforeground=BLANCO)
    if ancho: b.config(width=ancho)
    b.bind("<Enter>", lambda e: b.config(bg=AZUL_HOVER))
    b.bind("<Leave>", lambda e: b.config(bg=AZUL_ACENTO))
    return b

def boton_secundario(parent, texto, comando, ancho=None):
    b = tk.Button(parent, text=texto, command=comando, bg=BLANCO, fg=AZUL_NOCHE,
                  font=("Segoe UI", 10), relief="flat", bd=0, cursor="hand2",
                  highlightthickness=1, highlightbackground=GRIS_BORDE,
                  activebackground=GRIS_FONDO, activeforeground=AZUL_NOCHE)
    if ancho: b.config(width=ancho)
    return b

def boton_peligro(parent, texto, comando, ancho=None):
    b = tk.Button(parent, text=texto, command=comando, bg=ROJO_ERROR, fg=BLANCO,
                  font=("Segoe UI", 10, "bold"), relief="flat", bd=0, cursor="hand2",
                  activebackground="#C0392B", activeforeground=BLANCO)
    if ancho: b.config(width=ancho)
    return b

def campo_entry(parent, ancho=30):
    return tk.Entry(parent, width=ancho, font=("Segoe UI", 10), relief="flat",
                    bg=BLANCO, fg=AZUL_NOCHE, highlightthickness=1,
                    highlightbackground=GRIS_BORDE, highlightcolor=AZUL_ACENTO,
                    insertbackground=AZUL_NOCHE)

def titulo_seccion(parent, texto):
    tk.Label(parent, text=texto, bg=GRIS_FONDO, fg=AZUL_NOCHE,
             font=("Georgia", 16, "bold")).pack(anchor="w", padx=20, pady=(15, 5))
    tk.Frame(parent, bg=DORADO, height=2, width=60).pack(anchor="w", padx=20, pady=(0, 10))


    # ---------- HELPERS DE DISEÑO PROFESIONAL ----------
def header_modulo(parent, titulo, subtitulo=""):
    """Cabecera estándar con título serif, línea dorada y subtítulo."""
    frame = tk.Frame(parent, bg=GRIS_FONDO)
    frame.pack(fill="x", padx=30, pady=(20, 10))
    tk.Label(frame, text=titulo, bg=GRIS_FONDO, fg=AZUL_NOCHE,
             font=("Georgia", 18, "bold")).pack(anchor="w")
    if subtitulo:
        tk.Label(frame, text=subtitulo, bg=GRIS_FONDO, fg=GRIS_TEXTO,
                 font=("Segoe UI", 9)).pack(anchor="w")
    tk.Frame(frame, bg=DORADO, height=2, width=60).pack(anchor="w", pady=(6, 0))
    return frame

def tarjeta_formulario(parent):
    """Tarjeta blanca con borde sutil para formularios."""
    card = tk.Frame(parent, bg=BLANCO, bd=0,
                    highlightthickness=1, highlightbackground=GRIS_BORDE)
    card.pack(fill="x", padx=30, pady=10, ipady=10)
    return card

def estilo_tabla():
    """Aplica estilo corporativo a todas las tablas Treeview."""
    style = ttk.Style()
    style.theme_use("default")
    style.configure("Treeview",
                    background=BLANCO, foreground=AZUL_NOCHE,
                    fieldbackground=BLANCO, rowheight=28,
                    font=("Segoe UI", 9), borderwidth=0)
    style.configure("Treeview.Heading",
                    background=AZUL_NOCHE, foreground=BLANCO,
                    font=("Segoe UI", 9, "bold"), relief="flat", borderwidth=0)
    style.map("Treeview.Heading", background=[("active", AZUL_NOCHE_2)])
    style.map("Treeview", background=[("selected", AZUL_ACENTO)],
              foreground=[("selected", BLANCO)])

def etiqueta_campo(parent, texto):
    return tk.Label(parent, text=texto.upper(), bg=BLANCO, fg=AZUL_NOCHE,
                    font=("Segoe UI", 8, "bold"))



# ---------- HELPER: TABLA RESPONSIVE ----------
def crear_tabla(parent, columnas, anchos, altura=10):
    """
    Crea un Treeview con scroll vertical/horizontal que se adapta al ancho.
    - columnas: lista de nombres
    - anchos: lista de anchos mínimos en px
    - Las columnas se reparten el espacio extra al agrandar la ventana.
    """
    frame = tk.Frame(parent, bg=GRIS_FONDO)
    frame.pack(fill="both", expand=True, padx=30, pady=(10, 20))
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)

    tree = ttk.Treeview(frame, columns=columnas, show="headings", height=altura)
    for col, ancho in zip(columnas, anchos):
        tree.heading(col, text=col)
        # stretch=True → crece al agrandar. minwidth=ancho → no se achica más de eso.
        tree.column(col, width=ancho, minwidth=ancho, anchor="w", stretch=True)
    tree.grid(row=0, column=0, sticky="nsew")

    sy = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    sy.grid(row=0, column=1, sticky="ns")
    sx = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    sx.grid(row=1, column=0, sticky="ew")
    tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)

    return tree