# interfaz/seguimiento.py
import tkinter as tk
from tkinter import ttk, messagebox
import basedatos
from utilidades import (
    fecha_legible, hoy, BLANCO, GRIS_FONDO, GRIS_BORDE,
    header_modulo, estilo_tabla, crear_tabla,
    boton_primario, boton_peligro,
    campo_entry, etiqueta_campo
)


class VentanaSeguimiento:
    def __init__(self, contenedor):
        self.contenedor = contenedor
        for w in contenedor.winfo_children():
            w.destroy()
        self.id_sel = None
        self.construir()
        self.cargar()

    def construir(self):
        header_modulo(self.contenedor, "Seguimiento de Procesos",
                      "Bitácora de actuaciones por expediente")

        card = tk.Frame(self.contenedor, bg=BLANCO, bd=0,
                        highlightthickness=1, highlightbackground=GRIS_BORDE)
        card.pack(fill="x", padx=30, pady=10, ipady=12)
        card.columnconfigure(1, weight=1)
        card.columnconfigure(3, weight=1)

        conn = basedatos.conectar()
        self.exps = {r["numero"]: r["id"] for r in conn.execute("SELECT id,numero FROM expedientes")}
        conn.close()

        etiqueta_campo(card, "Expediente *").grid(row=0, column=0, padx=(15, 6), pady=6, sticky="e")
        self.combo_exp = ttk.Combobox(card, values=list(self.exps.keys()),
                                       state="readonly", font=("Segoe UI", 10))
        self.combo_exp.grid(row=0, column=1, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Fecha").grid(row=0, column=2, padx=(15, 6), pady=6, sticky="e")
        self.e_fecha = campo_entry(card, 1)
        self.e_fecha.insert(0, hoy())
        self.e_fecha.grid(row=0, column=3, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Actuación *").grid(row=1, column=0, padx=(15, 6), pady=6, sticky="ne")
        self.e_act = campo_entry(card, 1)
        self.e_act.grid(row=1, column=1, columnspan=3, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Responsable").grid(row=2, column=0, padx=(15, 6), pady=6, sticky="e")
        self.e_resp = campo_entry(card, 1)
        self.e_resp.grid(row=2, column=1, padx=(0, 20), pady=6, sticky="ew")

        frame_btn = tk.Frame(card, bg=BLANCO)
        frame_btn.grid(row=3, column=0, columnspan=4, pady=(14, 4))
        boton_primario(frame_btn, "REGISTRAR", self.guardar, ancho=14).pack(side="left", padx=5, ipady=4)
        boton_peligro(frame_btn, "ELIMINAR", self.eliminar, ancho=14).pack(side="left", padx=5, ipady=4)

        estilo_tabla()
        cols = ("ID", "Expediente", "Fecha", "Actuación", "Responsable")
        anchos = [50, 150, 110, 380, 180]
        self.tree = crear_tabla(self.contenedor, cols, anchos, altura=12)
        self.tree.bind("<<TreeviewSelect>>", self.seleccionar)

    def cargar(self):
        for f in self.tree.get_children():
            self.tree.delete(f)
        conn = basedatos.conectar()
        for r in conn.execute('''SELECT s.id, IFNULL(e.numero,'-'), s.fecha, s.actuacion, s.responsable
                                  FROM seguimiento s LEFT JOIN expedientes e ON s.expediente_id=e.id
                                  ORDER BY s.fecha DESC'''):
            self.tree.insert("", "end", values=(r[0], r[1], fecha_legible(r[2]), r[3], r[4]))
        conn.close()

    def seleccionar(self, event):
        sel = self.tree.selection()
        if sel:
            self.id_sel = self.tree.item(sel[0])["values"][0]

    def guardar(self):
        if not self.combo_exp.get() or not self.e_act.get():
            messagebox.showwarning("Aviso", "Selecciona expediente y escribe la actuación")
            return
        conn = basedatos.conectar()
        conn.execute("INSERT INTO seguimiento (expediente_id,fecha,actuacion,responsable) VALUES (?,?,?,?)",
                     (self.exps[self.combo_exp.get()], self.e_fecha.get(),
                      self.e_act.get(), self.e_resp.get()))
        conn.commit(); conn.close()
        self.e_act.delete(0, tk.END)
        self.e_resp.delete(0, tk.END)
        self.cargar()

    def eliminar(self):
        if not self.id_sel:
            messagebox.showwarning("Aviso", "Selecciona una actuación de la tabla")
            return
        if messagebox.askyesno("Confirmar", "¿Eliminar esta actuación?"):
            conn = basedatos.conectar()
            conn.execute("DELETE FROM seguimiento WHERE id=?", (self.id_sel,))
            conn.commit(); conn.close()
            self.id_sel = None
            self.cargar()