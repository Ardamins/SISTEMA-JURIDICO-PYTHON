# interfaz/agenda.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import basedatos
from utilidades import (
    fecha_legible, hoy,
    AZUL_NOCHE, AZUL_NOCHE_2, AZUL_ACENTO, AZUL_HOVER,
    BLANCO, GRIS_FONDO, GRIS_TEXTO, GRIS_BORDE, DORADO,
    header_modulo, estilo_tabla, crear_tabla,
    boton_primario, boton_secundario, boton_peligro,
    campo_entry, etiqueta_campo
)


class VentanaAgenda:
    def __init__(self, contenedor):
        self.contenedor = contenedor
        for w in contenedor.winfo_children():
            w.destroy()
        self.id_aud = None
        self.id_venc = None
        self.construir()
        self.cargar_todo()

    def construir(self):
        header_modulo(self.contenedor, "Agenda y Vencimientos",
                      "Audiencias, plazos y alertas consolidadas")

        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook", background=GRIS_FONDO, borderwidth=0)
        style.configure("TNotebook.Tab", background=BLANCO, foreground=AZUL_NOCHE,
                        padding=[20, 8], font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", AZUL_ACENTO)],
                  foreground=[("selected", BLANCO)])

        notebook = ttk.Notebook(self.contenedor)
        notebook.pack(fill="both", expand=True, padx=30, pady=10)

        self.tab_aud = tk.Frame(notebook, bg=GRIS_FONDO)
        notebook.add(self.tab_aud, text="Audiencias")
        self.construir_audiencias()

        self.tab_venc = tk.Frame(notebook, bg=GRIS_FONDO)
        notebook.add(self.tab_venc, text="Vencimientos")
        self.construir_vencimientos()

        self.tab_alertas = tk.Frame(notebook, bg=GRIS_FONDO)
        notebook.add(self.tab_alertas, text="Alertas (30 días)")
        self.construir_alertas()

    # ------------- AUDIENCIAS -------------
    def construir_audiencias(self):
        card = tk.Frame(self.tab_aud, bg=BLANCO, bd=0,
                        highlightthickness=1, highlightbackground=GRIS_BORDE)
        card.pack(fill="x", padx=15, pady=10, ipady=12)
        card.columnconfigure(1, weight=1)
        card.columnconfigure(3, weight=1)
        card.columnconfigure(5, weight=1)

        conn = basedatos.conectar()
        self.exps = {r["numero"]: r["id"] for r in conn.execute("SELECT id,numero FROM expedientes")}
        conn.close()

        etiqueta_campo(card, "Expediente").grid(row=0, column=0, padx=(15, 6), pady=6, sticky="e")
        self.combo_exp = ttk.Combobox(card, values=list(self.exps.keys()), state="readonly", font=("Segoe UI", 10))
        self.combo_exp.grid(row=0, column=1, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Fecha").grid(row=0, column=2, padx=(15, 6), pady=6, sticky="e")
        self.e_fecha = campo_entry(card, 1)
        self.e_fecha.insert(0, hoy())
        self.e_fecha.grid(row=0, column=3, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Hora").grid(row=0, column=4, padx=(15, 6), pady=6, sticky="e")
        self.e_hora = campo_entry(card, 1)
        self.e_hora.grid(row=0, column=5, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Tipo").grid(row=1, column=0, padx=(15, 6), pady=6, sticky="e")
        self.e_tipo = campo_entry(card, 1)
        self.e_tipo.grid(row=1, column=1, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Lugar").grid(row=1, column=2, padx=(15, 6), pady=6, sticky="e")
        self.e_lugar = campo_entry(card, 1)
        self.e_lugar.grid(row=1, column=3, columnspan=3, padx=(0, 20), pady=6, sticky="ew")

        frame_btn = tk.Frame(card, bg=BLANCO)
        frame_btn.grid(row=2, column=0, columnspan=6, pady=(12, 4))
        boton_primario(frame_btn, "AGREGAR", self.guardar_aud, ancho=14).pack(side="left", padx=5, ipady=4)
        boton_peligro(frame_btn, "ELIMINAR", self.eliminar_aud, ancho=14).pack(side="left", padx=5, ipady=4)

        estilo_tabla()
        cols = ("ID", "Expediente", "Fecha", "Hora", "Tipo", "Lugar", "Estado")
        anchos = [50, 150, 110, 80, 160, 220, 100]
        self.tree_aud = crear_tabla(self.tab_aud, cols, anchos, altura=10)
        self.tree_aud.bind("<<TreeviewSelect>>", self.sel_aud)

    def sel_aud(self, e):
        s = self.tree_aud.selection()
        if s:
            self.id_aud = self.tree_aud.item(s[0])["values"][0]

    def cargar_aud(self):
        for f in self.tree_aud.get_children():
            self.tree_aud.delete(f)
        conn = basedatos.conectar()
        for r in conn.execute('''SELECT a.id, e.numero, a.fecha, a.hora, a.tipo, a.lugar
                                  FROM audiencias a JOIN expedientes e ON a.expediente_id=e.id
                                  ORDER BY a.fecha'''):
            fecha = r[2]
            estado = "Pasada" if fecha < hoy() else ("HOY" if fecha == hoy() else "Próxima")
            self.tree_aud.insert("", "end", values=(r[0], r[1], fecha_legible(fecha), r[3], r[4], r[5], estado))
        conn.close()

    def guardar_aud(self):
        if not self.combo_exp.get() or not self.e_fecha.get():
            messagebox.showwarning("Aviso", "Expediente y fecha son obligatorios")
            return
        conn = basedatos.conectar()
        conn.execute("INSERT INTO audiencias (expediente_id,fecha,hora,tipo,lugar) VALUES (?,?,?,?,?)",
                     (self.exps[self.combo_exp.get()], self.e_fecha.get(),
                      self.e_hora.get(), self.e_tipo.get(), self.e_lugar.get()))
        conn.commit(); conn.close()
        self.e_tipo.delete(0, tk.END)
        self.e_hora.delete(0, tk.END)
        self.e_lugar.delete(0, tk.END)
        self.cargar_todo()

    def eliminar_aud(self):
        if self.id_aud and messagebox.askyesno("Confirmar", "¿Eliminar esta audiencia?"):
            conn = basedatos.conectar()
            conn.execute("DELETE FROM audiencias WHERE id=?", (self.id_aud,))
            conn.commit(); conn.close()
            self.id_aud = None
            self.cargar_todo()

    # ------------- VENCIMIENTOS -------------
    def construir_vencimientos(self):
        card = tk.Frame(self.tab_venc, bg=BLANCO, bd=0,
                        highlightthickness=1, highlightbackground=GRIS_BORDE)
        card.pack(fill="x", padx=15, pady=10, ipady=12)
        card.columnconfigure(1, weight=1)
        card.columnconfigure(3, weight=1)
        card.columnconfigure(5, weight=1)

        conn = basedatos.conectar()
        self.exps_v = {r["numero"]: r["id"] for r in conn.execute("SELECT id,numero FROM expedientes")}
        conn.close()

        etiqueta_campo(card, "Expediente").grid(row=0, column=0, padx=(15, 6), pady=6, sticky="e")
        self.combo_exp_v = ttk.Combobox(card, values=list(self.exps_v.keys()), state="readonly", font=("Segoe UI", 10))
        self.combo_exp_v.grid(row=0, column=1, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Descripción").grid(row=0, column=2, padx=(15, 6), pady=6, sticky="e")
        self.e_desc = campo_entry(card, 1)
        self.e_desc.grid(row=0, column=3, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Fecha límite").grid(row=0, column=4, padx=(15, 6), pady=6, sticky="e")
        self.e_fvenc = campo_entry(card, 1)
        self.e_fvenc.insert(0, hoy())
        self.e_fvenc.grid(row=0, column=5, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Prioridad").grid(row=1, column=0, padx=(15, 6), pady=6, sticky="e")
        self.combo_prio = ttk.Combobox(card, values=["Alta", "Media", "Baja"], state="readonly", font=("Segoe UI", 10))
        self.combo_prio.set("Media")
        self.combo_prio.grid(row=1, column=1, padx=(0, 20), pady=6, sticky="ew")

        frame_btn = tk.Frame(card, bg=BLANCO)
        frame_btn.grid(row=1, column=2, columnspan=4, pady=(6, 4))
        boton_primario(frame_btn, "AGREGAR", self.guardar_venc, ancho=14).pack(side="left", padx=5, ipady=4)
        boton_secundario(frame_btn, "COMPLETAR", self.completar_venc, ancho=14).pack(side="left", padx=5, ipady=4)
        boton_peligro(frame_btn, "ELIMINAR", self.eliminar_venc, ancho=14).pack(side="left", padx=5, ipady=4)

        estilo_tabla()
        cols = ("ID", "Expediente", "Descripción", "Fecha límite", "Prioridad", "Estado")
        anchos = [50, 150, 340, 130, 100, 110]
        self.tree_venc = crear_tabla(self.tab_venc, cols, anchos, altura=10)
        self.tree_venc.bind("<<TreeviewSelect>>", self.sel_venc)

    def sel_venc(self, e):
        s = self.tree_venc.selection()
        if s:
            self.id_venc = self.tree_venc.item(s[0])["values"][0]

    def cargar_venc(self):
        for f in self.tree_venc.get_children():
            self.tree_venc.delete(f)
        conn = basedatos.conectar()
        for r in conn.execute('''SELECT v.id, IFNULL(e.numero,'General'), v.descripcion,
                                  v.fecha_limite, v.prioridad, v.completado
                                  FROM vencimientos v LEFT JOIN expedientes e ON v.expediente_id=e.id
                                  ORDER BY v.fecha_limite'''):
            estado = "Completado" if r[5] else ("Vencido" if r[3] < hoy() else "Pendiente")
            self.tree_venc.insert("", "end", values=(r[0], r[1], r[2], fecha_legible(r[3]), r[4], estado))
        conn.close()

    def guardar_venc(self):
        if not self.e_desc.get() or not self.e_fvenc.get():
            messagebox.showwarning("Aviso", "Descripción y fecha son obligatorias")
            return
        exp_id = self.exps_v.get(self.combo_exp_v.get()) if self.combo_exp_v.get() else None
        conn = basedatos.conectar()
        conn.execute("INSERT INTO vencimientos (expediente_id,descripcion,fecha_limite,prioridad) VALUES (?,?,?,?)",
                     (exp_id, self.e_desc.get(), self.e_fvenc.get(), self.combo_prio.get()))
        conn.commit(); conn.close()
        self.e_desc.delete(0, tk.END)
        self.cargar_todo()

    def completar_venc(self):
        if self.id_venc:
            conn = basedatos.conectar()
            conn.execute("UPDATE vencimientos SET completado=1 WHERE id=?", (self.id_venc,))
            conn.commit(); conn.close()
            self.cargar_todo()

    def eliminar_venc(self):
        if self.id_venc and messagebox.askyesno("Confirmar", "¿Eliminar este vencimiento?"):
            conn = basedatos.conectar()
            conn.execute("DELETE FROM vencimientos WHERE id=?", (self.id_venc,))
            conn.commit(); conn.close()
            self.id_venc = None
            self.cargar_todo()

    # ------------- ALERTAS -------------
    def construir_alertas(self):
        tk.Label(self.tab_alertas, text="Eventos próximos (30 días)",
                 bg=GRIS_FONDO, fg=AZUL_NOCHE, font=("Georgia", 12, "bold")).pack(
                     anchor="w", padx=15, pady=(15, 5))
        estilo_tabla()
        cols = ("Tipo", "Expediente", "Descripción", "Fecha", "Días restantes")
        anchos = [110, 150, 380, 120, 130]
        self.tree_alertas = crear_tabla(self.tab_alertas, cols, anchos, altura=15)

    def cargar_alertas(self):
        for f in self.tree_alertas.get_children():
            self.tree_alertas.delete(f)
        limite = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        conn = basedatos.conectar()
        for r in conn.execute('''SELECT e.numero, a.tipo, a.fecha
                                  FROM audiencias a JOIN expedientes e ON a.expediente_id=e.id
                                  WHERE a.fecha BETWEEN DATE('now') AND ?''', (limite,)):
            dias = (datetime.strptime(r[2], "%Y-%m-%d") - datetime.now()).days
            self.tree_alertas.insert("", "end", values=("Audiencia", r[0], r[1], fecha_legible(r[2]), f"{dias} días"))
        for r in conn.execute('''SELECT IFNULL(e.numero,'General'), v.descripcion, v.fecha_limite
                                  FROM vencimientos v LEFT JOIN expedientes e ON v.expediente_id=e.id
                                  WHERE v.completado=0 AND v.fecha_limite BETWEEN DATE('now') AND ?''', (limite,)):
            dias = (datetime.strptime(r[2], "%Y-%m-%d") - datetime.now()).days
            self.tree_alertas.insert("", "end", values=("Plazo", r[0], r[1], fecha_legible(r[2]), f"{dias} días"))
        conn.close()

    def cargar_todo(self):
        self.cargar_aud()
        self.cargar_venc()
        self.cargar_alertas()