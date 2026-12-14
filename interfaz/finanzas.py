# interfaz/finanzas.py
import tkinter as tk
from tkinter import ttk, messagebox
import basedatos
from utilidades import (
    fecha_legible, hoy, BLANCO, GRIS_FONDO, GRIS_BORDE,
    AZUL_NOCHE, AZUL_ACENTO, GRIS_TEXTO,
    header_modulo, estilo_tabla, crear_tabla,
    boton_primario, boton_secundario, boton_peligro,
    campo_entry, etiqueta_campo
)
from basedatos import obtener_config


class VentanaFinanzas:
    def __init__(self, contenedor):
        self.contenedor = contenedor
        for w in contenedor.winfo_children():
            w.destroy()
        self.cfg = obtener_config()
        self.moneda = self.cfg.get("moneda", "S/")
        self.id_hon = None
        self.id_gasto = None
        self.construir()
        self.cargar_todo()

    def construir(self):
        header_modulo(self.contenedor, "Finanzas del Despacho",
                      "Control de honorarios, pagos y gastos operativos")

        self.frame_resumen = tk.Frame(self.contenedor, bg=GRIS_FONDO)
        self.frame_resumen.pack(fill="x", padx=30, pady=(0, 10))
        self.actualizar_resumen()

        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook", background=GRIS_FONDO, borderwidth=0)
        style.configure("TNotebook.Tab", background=BLANCO, foreground=AZUL_NOCHE,
                        padding=[20, 8], font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", AZUL_ACENTO)],
                  foreground=[("selected", BLANCO)])

        notebook = ttk.Notebook(self.contenedor)
        notebook.pack(fill="both", expand=True, padx=30, pady=10)

        self.tab_hon = tk.Frame(notebook, bg=GRIS_FONDO)
        notebook.add(self.tab_hon, text="Honorarios")
        self.construir_honorarios()

        self.tab_gas = tk.Frame(notebook, bg=GRIS_FONDO)
        notebook.add(self.tab_gas, text="Gastos")
        self.construir_gastos()

    def actualizar_resumen(self):
        for w in self.frame_resumen.winfo_children():
            w.destroy()
        conn = basedatos.conectar()
        total_pag = conn.execute("SELECT IFNULL(SUM(monto),0) FROM honorarios WHERE estado='Pagado'").fetchone()[0]
        total_pen = conn.execute("SELECT IFNULL(SUM(monto),0) FROM honorarios WHERE estado='Pendiente'").fetchone()[0]
        total_gas = conn.execute("SELECT IFNULL(SUM(monto),0) FROM gastos").fetchone()[0]
        conn.close()
        balance = total_pag - total_gas

        tarjetas = [
            ("Ingresos cobrados", f"{self.moneda} {total_pag:,.2f}", "#1E8449"),
            ("Por cobrar", f"{self.moneda} {total_pen:,.2f}", "#B9770E"),
            ("Gastos", f"{self.moneda} {total_gas:,.2f}", "#A93226"),
            ("Balance neto", f"{self.moneda} {balance:,.2f}",
             AZUL_ACENTO if balance >= 0 else "#A93226"),
        ]
        for titulo, valor, color in tarjetas:
            card = tk.Frame(self.frame_resumen, bg=BLANCO, bd=0, relief="flat",
                            highlightthickness=1, highlightbackground=GRIS_BORDE)
            card.pack(side="left", expand=True, fill="both", padx=5, ipady=15)
            tk.Frame(card, bg=color, height=4).pack(fill="x")
            tk.Label(card, text=titulo, bg=BLANCO, fg=GRIS_TEXTO,
                     font=("Segoe UI", 9)).pack(pady=(8, 2))
            tk.Label(card, text=valor, bg=BLANCO, fg=color,
                     font=("Georgia", 16, "bold")).pack()

    # -------- HONORARIOS --------
    def construir_honorarios(self):
        card = tk.Frame(self.tab_hon, bg=BLANCO, bd=0,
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

        etiqueta_campo(card, "Concepto").grid(row=0, column=2, padx=(15, 6), pady=6, sticky="e")
        self.e_concepto = campo_entry(card, 1)
        self.e_concepto.grid(row=0, column=3, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Monto").grid(row=0, column=4, padx=(15, 6), pady=6, sticky="e")
        self.e_monto = campo_entry(card, 1)
        self.e_monto.grid(row=0, column=5, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Fecha").grid(row=1, column=0, padx=(15, 6), pady=6, sticky="e")
        self.e_fecha = campo_entry(card, 1)
        self.e_fecha.insert(0, hoy())
        self.e_fecha.grid(row=1, column=1, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Estado").grid(row=1, column=2, padx=(15, 6), pady=6, sticky="e")
        self.combo_estado = ttk.Combobox(card, values=["Pendiente", "Pagado"], state="readonly", font=("Segoe UI", 10))
        self.combo_estado.set("Pendiente")
        self.combo_estado.grid(row=1, column=3, padx=(0, 20), pady=6, sticky="ew")

        frame_btn = tk.Frame(card, bg=BLANCO)
        frame_btn.grid(row=2, column=0, columnspan=6, pady=(14, 4))
        boton_primario(frame_btn, "REGISTRAR", self.guardar_hon, ancho=13).pack(side="left", padx=4, ipady=4)
        boton_secundario(frame_btn, "MARCAR PAGADO", self.marcar_pagado, ancho=16).pack(side="left", padx=4, ipady=4)
        boton_peligro(frame_btn, "ELIMINAR", self.eliminar_hon, ancho=12).pack(side="left", padx=4, ipady=4)

        estilo_tabla()
        cols = ("ID", "Expediente", "Concepto", "Monto", "Fecha", "Estado")
        anchos = [50, 150, 320, 140, 110, 100]
        self.tree_hon = crear_tabla(self.tab_hon, cols, anchos, altura=10)
        self.tree_hon.bind("<<TreeviewSelect>>", self.sel_hon)

    def sel_hon(self, e):
        s = self.tree_hon.selection()
        if s:
            self.id_hon = self.tree_hon.item(s[0])["values"][0]

    def cargar_hon(self):
        for f in self.tree_hon.get_children():
            self.tree_hon.delete(f)
        conn = basedatos.conectar()
        for r in conn.execute('''SELECT h.id, IFNULL(e.numero,'-'), h.concepto, h.monto, h.fecha, h.estado
                                  FROM honorarios h LEFT JOIN expedientes e ON h.expediente_id=e.id
                                  ORDER BY h.id DESC'''):
            self.tree_hon.insert("", "end", values=(r[0], r[1], r[2], f"{self.moneda} {r[3]:,.2f}",
                                                    fecha_legible(r[4]), r[5]))
        conn.close()

    def guardar_hon(self):
        try:
            monto = float(self.e_monto.get())
        except Exception:
            messagebox.showerror("Error", "Monto inválido")
            return
        if not self.combo_exp.get() or not self.e_concepto.get():
            messagebox.showwarning("Aviso", "Complete expediente y concepto")
            return
        conn = basedatos.conectar()
        conn.execute("INSERT INTO honorarios (expediente_id,concepto,monto,fecha,estado) VALUES (?,?,?,?,?)",
                     (self.exps[self.combo_exp.get()], self.e_concepto.get(), monto,
                      self.e_fecha.get(), self.combo_estado.get()))
        conn.commit(); conn.close()
        self.e_concepto.delete(0, tk.END)
        self.e_monto.delete(0, tk.END)
        self.cargar_todo()

    def marcar_pagado(self):
        if self.id_hon:
            conn = basedatos.conectar()
            conn.execute("UPDATE honorarios SET estado='Pagado' WHERE id=?", (self.id_hon,))
            conn.commit(); conn.close()
            self.cargar_todo()

    def eliminar_hon(self):
        if self.id_hon and messagebox.askyesno("Confirmar", "¿Eliminar este registro?"):
            conn = basedatos.conectar()
            conn.execute("DELETE FROM honorarios WHERE id=?", (self.id_hon,))
            conn.commit(); conn.close()
            self.id_hon = None
            self.cargar_todo()

    # -------- GASTOS --------
    def construir_gastos(self):
        card = tk.Frame(self.tab_gas, bg=BLANCO, bd=0,
                        highlightthickness=1, highlightbackground=GRIS_BORDE)
        card.pack(fill="x", padx=15, pady=10, ipady=12)
        card.columnconfigure(1, weight=1)
        card.columnconfigure(3, weight=1)
        card.columnconfigure(5, weight=1)

        etiqueta_campo(card, "Concepto").grid(row=0, column=0, padx=(15, 6), pady=6, sticky="e")
        self.e_gconcepto = campo_entry(card, 1)
        self.e_gconcepto.grid(row=0, column=1, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Categoría").grid(row=0, column=2, padx=(15, 6), pady=6, sticky="e")
        self.combo_cat = ttk.Combobox(card, values=["Arriendo", "Servicios", "Útiles", "Transporte", "Otros"],
                                       state="readonly", font=("Segoe UI", 10))
        self.combo_cat.set("Otros")
        self.combo_cat.grid(row=0, column=3, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Monto").grid(row=0, column=4, padx=(15, 6), pady=6, sticky="e")
        self.e_gmonto = campo_entry(card, 1)
        self.e_gmonto.grid(row=0, column=5, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Fecha").grid(row=1, column=0, padx=(15, 6), pady=6, sticky="e")
        self.e_gfecha = campo_entry(card, 1)
        self.e_gfecha.insert(0, hoy())
        self.e_gfecha.grid(row=1, column=1, padx=(0, 20), pady=6, sticky="ew")

        frame_btn = tk.Frame(card, bg=BLANCO)
        frame_btn.grid(row=2, column=0, columnspan=6, pady=(14, 4))
        boton_primario(frame_btn, "REGISTRAR", self.guardar_gasto, ancho=14).pack(side="left", padx=5, ipady=4)
        boton_peligro(frame_btn, "ELIMINAR", self.eliminar_gasto, ancho=14).pack(side="left", padx=5, ipady=4)

        estilo_tabla()
        cols = ("ID", "Concepto", "Categoría", "Monto", "Fecha")
        anchos = [50, 340, 150, 150, 110]
        self.tree_gas = crear_tabla(self.tab_gas, cols, anchos, altura=10)
        self.tree_gas.bind("<<TreeviewSelect>>", self.sel_gasto)

    def sel_gasto(self, e):
        s = self.tree_gas.selection()
        if s:
            self.id_gasto = self.tree_gas.item(s[0])["values"][0]

    def cargar_gastos(self):
        for f in self.tree_gas.get_children():
            self.tree_gas.delete(f)
        conn = basedatos.conectar()
        for r in conn.execute("SELECT id,concepto,categoria,monto,fecha FROM gastos ORDER BY id DESC"):
            self.tree_gas.insert("", "end", values=(r[0], r[1], r[2], f"{self.moneda} {r[3]:,.2f}",
                                                     fecha_legible(r[4])))
        conn.close()

    def guardar_gasto(self):
        try:
            monto = float(self.e_gmonto.get())
        except Exception:
            messagebox.showerror("Error", "Monto inválido")
            return
        if not self.e_gconcepto.get():
            messagebox.showwarning("Aviso", "Ingrese concepto")
            return
        conn = basedatos.conectar()
        conn.execute("INSERT INTO gastos (concepto,categoria,monto,fecha) VALUES (?,?,?,?)",
                     (self.e_gconcepto.get(), self.combo_cat.get(), monto, self.e_gfecha.get()))
        conn.commit(); conn.close()
        self.e_gconcepto.delete(0, tk.END)
        self.e_gmonto.delete(0, tk.END)
        self.cargar_todo()

    def eliminar_gasto(self):
        if self.id_gasto and messagebox.askyesno("Confirmar", "¿Eliminar gasto?"):
            conn = basedatos.conectar()
            conn.execute("DELETE FROM gastos WHERE id=?", (self.id_gasto,))
            conn.commit(); conn.close()
            self.id_gasto = None
            self.cargar_todo()

    def cargar_todo(self):
        self.cargar_hon()
        self.cargar_gastos()
        self.actualizar_resumen()