# interfaz/dashboard.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import basedatos
from utilidades import (
    fecha_legible, AZUL_NOCHE, AZUL_NOCHE_2, AZUL_ACENTO, BLANCO,
    GRIS_FONDO, GRIS_TEXTO, GRIS_BORDE, DORADO, estilo_tabla
)
from basedatos import obtener_config


class Dashboard:
    def __init__(self, root, usuario):
        self.root = root
        self.usuario = usuario
        cfg = obtener_config()
        self.root.title(f"{cfg.get('nombre_despacho','Sistema Jurídico')} — {usuario['nombre']}")
        self.root.configure(bg=GRIS_FONDO)
        self.root.minsize(900, 600)   # ← evita que se aplaste todo

        # ---------- MENÚ LATERAL (fijo, no se achica) ----------
        self.frame_menu = tk.Frame(root, bg=AZUL_NOCHE, width=240)
        self.frame_menu.pack(side="left", fill="y")
        self.frame_menu.pack_propagate(False)   # ← clave: mantiene el ancho

        # Contenedor del menú (para que el scroll funcione)
        self.canvas_menu = tk.Canvas(self.frame_menu, bg=AZUL_NOCHE,
                                     highlightthickness=0, bd=0)
        self.scroll_menu = tk.Scrollbar(self.frame_menu, orient="vertical",
                                        command=self.canvas_menu.yview)
        self.canvas_menu.configure(yscrollcommand=self.scroll_menu.set)

        self.scroll_menu.pack(side="right", fill="y")
        self.canvas_menu.pack(side="left", fill="both", expand=True)

        self.menu_interior = tk.Frame(self.canvas_menu, bg=AZUL_NOCHE)
        self.menu_interior_id = self.canvas_menu.create_window(
            (0, 0), window=self.menu_interior, anchor="nw")

        self.menu_interior.bind(
            "<Configure>",
            lambda e: self.canvas_menu.configure(scrollregion=self.canvas_menu.bbox("all"))
        )

        # Marca
        tk.Label(self.menu_interior, text="⚖️", bg=AZUL_NOCHE, fg=DORADO,
                 font=("Segoe UI", 26)).pack(pady=(25, 5))
        tk.Label(self.menu_interior, text="DESPACHO JURÍDICO", bg=AZUL_NOCHE, fg=BLANCO,
                 font=("Georgia", 11, "bold")).pack()
        tk.Frame(self.menu_interior, bg=DORADO, height=1, width=140).pack(pady=10)

        # Usuario
        tk.Label(self.menu_interior, text=f"{usuario['nombre']}", bg=AZUL_NOCHE,
                 fg="#8FA9C9", font=("Segoe UI", 9)).pack()
        tk.Label(self.menu_interior, text=f"Rol: {usuario['rol']}", bg=AZUL_NOCHE,
                 fg="#4A6A8F", font=("Segoe UI", 8)).pack(pady=(0, 15))

        # Botones
        self.botones_menu = [
            ("Inicio", self.mostrar_inicio),
            ("Clientes", self.mostrar_clientes),
            ("Expedientes", self.mostrar_expedientes),
            ("Seguimiento", self.mostrar_seguimiento),
            ("Agenda", self.mostrar_agenda),
            ("Finanzas", self.mostrar_finanzas),
            ("Documentos", self.mostrar_documentos),
            ("Contratos / Escritos", self.mostrar_contratos),
            ("Reportes", self.mostrar_reportes),
            ("Usuarios", self.mostrar_usuarios),
            ("Despacho", self.mostrar_despacho),
        ]
        self._crear_botones()

        # Scroll con rueda del mouse sobre el menú
        self.canvas_menu.bind_all(
            "<MouseWheel>",
            lambda e: self.canvas_menu.yview_scroll(int(-1 * (e.delta / 120)), "units")
            if self.canvas_menu.winfo_containing(e.x_root, e.y_root) else None
        )

        # Botón cerrar sesión fijo al fondo
        bottom_menu = tk.Frame(self.frame_menu, bg=AZUL_NOCHE_2)
        bottom_menu.pack(side="bottom", fill="x")
        btn_salir = tk.Button(bottom_menu, text="  Cerrar Sesión  ", bg=AZUL_NOCHE_2, fg=BLANCO,
                              font=("Segoe UI", 9, "bold"), bd=0, relief="flat",
                              activebackground="#A93226", activeforeground=BLANCO,
                              cursor="hand2", anchor="w", padx=20, pady=10,
                              command=self.salir)
        btn_salir.pack(fill="x")

        # ---------- CONTENIDO (con scroll) ----------
        self.frame_contenido_wrap = tk.Frame(root, bg=GRIS_FONDO)
        self.frame_contenido_wrap.pack(side="right", fill="both", expand=True)

        self.canvas_contenido = tk.Canvas(self.frame_contenido_wrap, bg=GRIS_FONDO,
                                          highlightthickness=0, bd=0)
        self.scroll_contenido = tk.Scrollbar(self.frame_contenido_wrap, orient="vertical",
                                              command=self.canvas_contenido.yview)
        self.canvas_contenido.configure(yscrollcommand=self.scroll_contenido.set)

        self.scroll_contenido.pack(side="right", fill="y")
        self.canvas_contenido.pack(side="left", fill="both", expand=True)

        self.frame_contenido = tk.Frame(self.canvas_contenido, bg=GRIS_FONDO)
        self.frame_contenido_id = self.canvas_contenido.create_window(
            (0, 0), window=self.frame_contenido, anchor="nw")

        self.frame_contenido.bind(
            "<Configure>",
            lambda e: self.canvas_contenido.configure(
                scrollregion=self.canvas_contenido.bbox("all"))
        )
        self.canvas_contenido.bind(
            "<Configure>",
            lambda e: self.canvas_contenido.itemconfig(
                self.frame_contenido_id, width=e.width)
        )

        # Scroll con rueda sobre contenido
        self.canvas_contenido.bind_all(
            "<MouseWheel>",
            lambda e: self.canvas_contenido.yview_scroll(int(-1 * (e.delta / 120)), "units")
            if self.canvas_contenido.winfo_containing(e.x_root, e.y_root) else None
        )

        # Scroll horizontal opcional con Shift+rueda
        self.canvas_contenido.bind_all(
            "<Shift-MouseWheel>",
            lambda e: self.canvas_contenido.xview_scroll(int(-1 * (e.delta / 120)), "units")
            if self.canvas_contenido.winfo_containing(e.x_root, e.y_root) else None
        )

        self.mostrar_inicio()
        self.root.after(1000, self.verificar_alertas_inicio)

    def _crear_botones(self):
        for texto, comando in self.botones_menu:
            b = tk.Button(self.menu_interior, text=f"   {texto}", bg=AZUL_NOCHE, fg="#C8D6E5",
                          font=("Segoe UI", 10), bd=0, relief="flat", anchor="w",
                          padx=20, pady=10, cursor="hand2",
                          activebackground=AZUL_NOCHE_2, activeforeground=BLANCO,
                          command=comando)
            b.pack(fill="x")
            b.bind("<Enter>", lambda e, bb=b: bb.config(bg=AZUL_NOCHE_2, fg=BLANCO))
            b.bind("<Leave>", lambda e, bb=b: bb.config(bg=AZUL_NOCHE, fg="#C8D6E5"))

    def limpiar(self):
        for w in self.frame_contenido.winfo_children():
            w.destroy()
        # Reinicia scroll al tope
        self.canvas_contenido.yview_moveto(0)
        self.canvas_contenido.xview_moveto(0)

    # ---------- INICIO ----------
    def mostrar_inicio(self):
        self.limpiar()
        cfg = obtener_config()

        header = tk.Frame(self.frame_contenido, bg=GRIS_FONDO)
        header.pack(fill="x", padx=30, pady=(20, 0))
        tk.Label(header, text=f"Bienvenido, {self.usuario['nombre']}", bg=GRIS_FONDO,
                 fg=AZUL_NOCHE, font=("Georgia", 18, "bold")).pack(anchor="w")
        tk.Label(header, text=f"Panel de control — {datetime.now().strftime('%d/%m/%Y %H:%M')}",
                 bg=GRIS_FONDO, fg=GRIS_TEXTO, font=("Segoe UI", 9)).pack(anchor="w")
        tk.Frame(header, bg=DORADO, height=2, width=60).pack(anchor="w", pady=10)

        # Tarjetas
        frame_tarjetas = tk.Frame(self.frame_contenido, bg=GRIS_FONDO)
        frame_tarjetas.pack(fill="x", padx=30, pady=10)

        moneda = cfg.get("moneda", "S/")
        conn = basedatos.conectar()
        stats = [
            ("Clientes", conn.execute("SELECT COUNT(*) FROM clientes").fetchone()[0], AZUL_ACENTO),
            ("Casos activos", conn.execute("SELECT COUNT(*) FROM expedientes WHERE estado='En trámite'").fetchone()[0], "#1E8449"),
            ("Audiencias próximas", conn.execute("SELECT COUNT(*) FROM audiencias WHERE fecha >= DATE('now')").fetchone()[0], "#B9770E"),
            ("Por cobrar", f"{moneda} {conn.execute('SELECT IFNULL(SUM(monto),0) FROM honorarios WHERE estado=\"Pendiente\"').fetchone()[0]:,.0f}", "#A93226"),
        ]
        conn.close()

        for titulo, valor, color in stats:
            card = tk.Frame(frame_tarjetas, bg=BLANCO, bd=0, relief="flat",
                            highlightthickness=1, highlightbackground=GRIS_BORDE)
            card.pack(side="left", expand=True, fill="both", padx=5, ipady=18)
            tk.Frame(card, bg=color, height=4).pack(fill="x")
            tk.Label(card, text=titulo, bg=BLANCO, fg=GRIS_TEXTO,
                     font=("Segoe UI", 9)).pack(pady=(10, 2))
            tk.Label(card, text=str(valor), bg=BLANCO, fg=color,
                     font=("Georgia", 22, "bold")).pack()

        # Alertas
        tk.Label(self.frame_contenido, text="Próximos eventos (7 días)", bg=GRIS_FONDO,
                 fg=AZUL_NOCHE, font=("Georgia", 13, "bold")).pack(anchor="w", padx=30, pady=(20, 5))
        self.tabla_alertas()

    def tabla_alertas(self):
        estilo_tabla()
        cols = ("Tipo", "Fecha", "Hora / Detalle", "Expediente", "Lugar / Descripción")
        tree = ttk.Treeview(self.frame_contenido, columns=cols, show="headings", height=10)
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        tree.pack(fill="both", expand=True, padx=30, pady=5)

        conn = basedatos.conectar()
        limite = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        for r in conn.execute('''SELECT a.fecha, a.hora, a.tipo, e.numero, a.lugar
                                  FROM audiencias a JOIN expedientes e ON a.expediente_id=e.id
                                  WHERE a.fecha BETWEEN DATE('now') AND ? ORDER BY a.fecha''', (limite,)):
            tree.insert("", "end", values=("Audiencia", fecha_legible(r[0]), r[1], r[3], f"{r[2]} — {r[4]}"))
        for r in conn.execute('''SELECT v.fecha_limite, v.prioridad, v.descripcion, IFNULL(e.numero,'General')
                                  FROM vencimientos v LEFT JOIN expedientes e ON v.expediente_id=e.id
                                  WHERE v.completado=0 AND v.fecha_limite BETWEEN DATE('now') AND ?
                                  ORDER BY v.fecha_limite''', (limite,)):
            tree.insert("", "end", values=("Plazo", fecha_legible(r[0]), r[1], r[3], r[2]))
        conn.close()

    def verificar_alertas_inicio(self):
        conn = basedatos.conectar()
        hoy_str = datetime.now().strftime("%Y-%m-%d")
        n_aud = conn.execute("SELECT COUNT(*) FROM audiencias WHERE fecha=?", (hoy_str,)).fetchone()[0]
        n_venc = conn.execute("SELECT COUNT(*) FROM vencimientos WHERE fecha_limite=? AND completado=0", (hoy_str,)).fetchone()[0]
        conn.close()
        if n_aud or n_venc:
            msg = "ALERTAS DE HOY\n\n"
            if n_aud: msg += f"• {n_aud} audiencia(s) programada(s)\n"
            if n_venc: msg += f"• {n_venc} plazo(s) que vencen hoy\n"
            messagebox.showwarning("Alertas del día", msg)

    # ---------- NAVEGACIÓN ----------
    def mostrar_clientes(self):
        from interfaz.clientes import VentanaClientes
        VentanaClientes(self.frame_contenido)

    def mostrar_expedientes(self):
        from interfaz.expedientes import VentanaExpedientes
        VentanaExpedientes(self.frame_contenido)

    def mostrar_seguimiento(self):
        from interfaz.seguimiento import VentanaSeguimiento
        VentanaSeguimiento(self.frame_contenido)

    def mostrar_agenda(self):
        from interfaz.agenda import VentanaAgenda
        VentanaAgenda(self.frame_contenido)

    def mostrar_finanzas(self):
        from interfaz.finanzas import VentanaFinanzas
        VentanaFinanzas(self.frame_contenido)

    def mostrar_documentos(self):
        from interfaz.documentos import VentanaDocumentos
        VentanaDocumentos(self.frame_contenido)

    def mostrar_contratos(self):
        from interfaz.contratos import VentanaContratos
        VentanaContratos(self.frame_contenido)

    def mostrar_reportes(self):
        from interfaz.reportes import VentanaReportes
        VentanaReportes(self.frame_contenido)

    def mostrar_usuarios(self):
        from interfaz.usuarios import VentanaUsuarios
        VentanaUsuarios(self.frame_contenido)

    def mostrar_despacho(self):
        from interfaz.despacho import VentanaDespacho
        VentanaDespacho(self.frame_contenido)

    def salir(self):
        if messagebox.askyesno("Cerrar sesión", "¿Desea cerrar el sistema?"):
            self.root.destroy()