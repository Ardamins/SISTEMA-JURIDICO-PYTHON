# main.py
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import basedatos
from basedatos import hashear

# Crear tablas al iniciar
basedatos.crear_tablas()
basedatos.crear_admin_por_defecto()

# Compatibilidad con BD antigua
conn = basedatos.conectar()
try:
    conn.execute("ALTER TABLE usuarios ADD COLUMN ultimo_acceso TEXT")
    conn.commit()
except Exception:
    pass
conn.close()

# ---------- PALETA ----------
AZUL_NOCHE_1 = "#0A1930"
AZUL_NOCHE_2 = "#122A4D"
AZUL_NOCHE_3 = "#1A3A6B"
AZUL_ACENTO  = "#2B6FC4"
AZUL_HOVER   = "#3B7FD4"
BLANCO       = "#FFFFFF"
GRIS_TEXTO   = "#7F8C8D"
GRIS_BORDE   = "#DDE3EC"
DORADO       = "#C9A227"
DORADO_CLARO = "#E8C547"

INTENTOS_MAX = 3
intentos = {}


def login(event=None):
    usuario = entry_u.get().strip()
    clave = entry_c.get().strip()
    if not usuario or not clave:
        messagebox.showwarning("Aviso", "Complete usuario y contraseña")
        return
    if intentos.get(usuario, 0) >= INTENTOS_MAX:
        messagebox.showerror("Bloqueado",
                             f"Usuario '{usuario}' bloqueado por demasiados intentos.")
        return

    conn = basedatos.conectar()
    row = conn.execute("SELECT * FROM usuarios WHERE usuario=? AND clave=? AND activo=1",
                       (usuario, hashear(clave))).fetchone()

    if row:
        conn.execute("UPDATE usuarios SET ultimo_acceso=? WHERE id=?",
                     (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), row["id"]))
        conn.commit()
        conn.close()
        intentos.pop(usuario, None)
        root.destroy()
        nueva = tk.Tk()
        from interfaz.dashboard import Dashboard
        Dashboard(nueva, dict(row))
        nueva.state("zoomed")
        nueva.mainloop()
    else:
        intentos[usuario] = intentos.get(usuario, 0) + 1
        restantes = INTENTOS_MAX - intentos[usuario]
        conn.close()
        messagebox.showerror("Acceso denegado",
                             f"Credenciales incorrectas.\nIntentos restantes: {restantes}")


# ---------- VENTANA ----------
root = tk.Tk()
root.title("Sistema Jurídico — Acceso")
ANCHO, ALTO = 950, 620
root.geometry(f"{ANCHO}x{ALTO}")
root.resizable(False, False)
root.configure(bg=AZUL_NOCHE_1)

# Centrar ventana
root.update_idletasks()
x = (root.winfo_screenwidth() // 2) - (ANCHO // 2)
y = (root.winfo_screenheight() // 2) - (ALTO // 2)
root.geometry(f"{ANCHO}x{ALTO}+{x}+{y}")

# ---------- CANVAS CON GRADIENTE DE FONDO ----------
canvas = tk.Canvas(root, width=ANCHO, height=ALTO, highlightthickness=0, bd=0)
canvas.pack(fill="both", expand=True)

def hex_a_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def rgb_a_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*rgb)

def gradiente_vertical(canvas, ancho, alto, color1, color2):
    """Dibuja un gradiente vertical de color1 (arriba) a color2 (abajo)."""
    r1, g1, b1 = hex_a_rgb(color1)
    r2, g2, b2 = hex_a_rgb(color2)
    pasos = alto
    for i in range(pasos):
        t = i / pasos
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        canvas.create_line(0, i, ancho, i, fill=rgb_a_hex((r, g, b)))

gradiente_vertical(canvas, ANCHO, ALTO, AZUL_NOCHE_1, AZUL_NOCHE_3)

# Círculos decorativos difuminados
canvas.create_oval(-150, -150, 350, 350, fill=AZUL_NOCHE_2, outline="")
canvas.create_oval(700, 400, 1100, 800, fill="#1F4480", outline="")
canvas.create_oval(750, -100, 1100, 250, fill=AZUL_NOCHE_2, outline="")

# ---------- TARJETA CENTRAL CON "SOMBRA" ----------
# Sombra (rectángulo desplazado)
canvas.create_rectangle(233, 95, 733, 545, fill="#050E1F", outline="")
# Tarjeta blanca
canvas.create_rectangle(228, 90, 728, 540, fill=BLANCO, outline="")
# Detalle dorado superior
canvas.create_rectangle(228, 90, 728, 94, fill=DORADO, outline="")

# Contenedor de widgets sobre el canvas
contenido = tk.Frame(root, bg=BLANCO, bd=0)
contenido.place(x=228, y=94, width=500, height=446)

# ---------- MARCA ----------
tk.Label(contenido, text="⚖️", bg=BLANCO, fg=DORADO,
         font=("Segoe UI", 46)).pack(pady=(25, 2))
tk.Label(contenido, text="DESPACHO JURÍDICO", bg=BLANCO, fg=AZUL_NOCHE_1,
         font=("Georgia", 22, "bold")).pack()
tk.Frame(contenido, bg=DORADO, height=2, width=160).pack(pady=10)
tk.Label(contenido, text="Sistema Integral de Gestión Legal",
         bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI", 10)).pack(pady=(0, 25))

# ---------- FORMULARIO ----------
frame_form = tk.Frame(contenido, bg=BLANCO)
frame_form.pack(padx=55, fill="x")

# Usuario
tk.Label(frame_form, text="USUARIO", bg=BLANCO, fg=AZUL_NOCHE_1,
         font=("Segoe UI", 8, "bold")).pack(anchor="w")
entry_u = tk.Entry(frame_form, font=("Segoe UI", 11),
                   bg=BLANCO, fg=AZUL_NOCHE_1, relief="flat",
                   highlightthickness=1, highlightbackground=GRIS_BORDE,
                   highlightcolor=AZUL_ACENTO, insertbackground=AZUL_NOCHE_1)
entry_u.pack(ipady=8, pady=(3, 15), fill="x")

# Contraseña
tk.Label(frame_form, text="CONTRASEÑA", bg=BLANCO, fg=AZUL_NOCHE_1,
         font=("Segoe UI", 8, "bold")).pack(anchor="w")
entry_c = tk.Entry(frame_form, show="•", font=("Segoe UI", 11),
                   bg=BLANCO, fg=AZUL_NOCHE_1, relief="flat",
                   highlightthickness=1, highlightbackground=GRIS_BORDE,
                   highlightcolor=AZUL_ACENTO, insertbackground=AZUL_NOCHE_1)
entry_c.pack(ipady=8, pady=(3, 22), fill="x")

# Botón
btn_login = tk.Button(frame_form, text="INGRESAR", bg=AZUL_ACENTO, fg=BLANCO,
                      font=("Segoe UI", 11, "bold"), relief="flat", bd=0,
                      cursor="hand2", activebackground=AZUL_HOVER, activeforeground=BLANCO,
                      command=login)
btn_login.pack(fill="x", ipady=10)


def on_enter(e):
    btn_login.config(bg=AZUL_HOVER)


def on_leave(e):
    btn_login.config(bg=AZUL_ACENTO)


btn_login.bind("<Enter>", on_enter)
btn_login.bind("<Leave>", on_leave)

# Pie
tk.Label(contenido, text="Versión 1.0   |   © 2025",
         bg=BLANCO, fg="#B0B8C4", font=("Segoe UI", 8)).pack(side="bottom", pady=15)

# Atajos
root.bind("<Return>", login)
entry_u.focus()

root.mainloop()