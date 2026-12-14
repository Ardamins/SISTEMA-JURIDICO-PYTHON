# interfaz/expedientes.py
import tkinter as tk
from tkinter import ttk, messagebox
import basedatos
from utilidades import (
    fecha_legible, hoy, AZUL_NOCHE, BLANCO, GRIS_FONDO, GRIS_BORDE,
    header_modulo, estilo_tabla, crear_tabla,
    boton_primario, boton_secundario, boton_peligro,
    campo_entry, etiqueta_campo
)


class VentanaExpedientes:
    def __init__(self, contenedor):
        self.contenedor = contenedor
        for w in contenedor.winfo_children():
            w.destroy()
        self.id_sel = None
        self.construir()
        self.cargar()

    def construir(self):
        header_modulo(self.contenedor, "Expedientes Judiciales",
                      "Registro y control de casos en curso")

        card = tk.Frame(self.contenedor, bg=BLANCO, bd=0,
                        highlightthickness=1, highlightbackground=GRIS_BORDE)
        card.pack(fill="x", padx=30, pady=10, ipady=12)
        card.columnconfigure(1, weight=1)
        card.columnconfigure(3, weight=1)

        etiqueta_campo(card, "N° Expediente *").grid(row=0, column=0, padx=(15, 6), pady=6, sticky="e")
        self.e_numero = campo_entry(card, 1)
        self.e_numero.grid(row=0, column=1, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Cliente *").grid(row=0, column=2, padx=(15, 6), pady=6, sticky="e")
        self.combo_cliente = ttk.Combobox(card, state="readonly", font=("Segoe UI", 10))
        self.combo_cliente.grid(row=0, column=3, padx=(0, 20), pady=6, sticky="ew")
        self.cargar_clientes()

        etiqueta_campo(card, "Materia").grid(row=1, column=0, padx=(15, 6), pady=6, sticky="e")
        self.e_materia = campo_entry(card, 1)
        self.e_materia.grid(row=1, column=1, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Juzgado").grid(row=1, column=2, padx=(15, 6), pady=6, sticky="e")
        self.e_juzgado = campo_entry(card, 1)
        self.e_juzgado.grid(row=1, column=3, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Estado").grid(row=2, column=0, padx=(15, 6), pady=6, sticky="e")
        self.combo_estado = ttk.Combobox(card, values=["En trámite", "Suspendido", "Archivado", "Concluido"],
                                         state="readonly", font=("Segoe UI", 10))
        self.combo_estado.set("En trámite")
        self.combo_estado.grid(row=2, column=1, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Fecha inicio").grid(row=2, column=2, padx=(15, 6), pady=6, sticky="e")
        self.e_fecha = campo_entry(card, 1)
        self.e_fecha.insert(0, hoy())
        self.e_fecha.grid(row=2, column=3, padx=(0, 20), pady=6, sticky="ew")

        frame_btn = tk.Frame(card, bg=BLANCO)
        frame_btn.grid(row=3, column=0, columnspan=4, pady=(14, 4))
        boton_primario(frame_btn, "GUARDAR", self.guardar, ancho=14).pack(side="left", padx=5, ipady=4)
        boton_secundario(frame_btn, "ACTUALIZAR", self.actualizar, ancho=14).pack(side="left", padx=5, ipady=4)
        boton_peligro(frame_btn, "ELIMINAR", self.eliminar, ancho=14).pack(side="left", padx=5, ipady=4)
        boton_secundario(frame_btn, "LIMPIAR", self.limpiar_form, ancho=14).pack(side="left", padx=5, ipady=4)

        estilo_tabla()
        cols = ("ID", "N° Exp.", "Cliente", "Materia", "Juzgado", "Estado", "Inicio")
        anchos = [50, 140, 220, 160, 180, 120, 100]
        self.tree = crear_tabla(self.contenedor, cols, anchos, altura=10)
        self.tree.bind("<<TreeviewSelect>>", self.seleccionar)

    def cargar_clientes(self):
        conn = basedatos.conectar()
        self.clientes = {f"{r['nombre']} (ID {r['id']})": r["id"]
                         for r in conn.execute("SELECT id,nombre FROM clientes")}
        conn.close()
        self.combo_cliente["values"] = list(self.clientes.keys())

    def cargar(self):
        for f in self.tree.get_children():
            self.tree.delete(f)
        conn = basedatos.conectar()
        for r in conn.execute('''SELECT e.id, e.numero, c.nombre, e.materia, e.juzgado, e.estado, e.fecha_inicio
                                  FROM expedientes e JOIN clientes c ON e.cliente_id=c.id ORDER BY e.id DESC'''):
            self.tree.insert("", "end", values=(r[0], r[1], r[2], r[3], r[4], r[5], fecha_legible(r[6])))
        conn.close()

    def seleccionar(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        v = self.tree.item(sel[0])["values"]
        self.id_sel = v[0]
        self.e_numero.delete(0, tk.END); self.e_numero.insert(0, v[1])
        for k in self.clientes:
            if k.startswith(v[2] + " "):
                self.combo_cliente.set(k)
                break
        self.e_materia.delete(0, tk.END); self.e_materia.insert(0, v[3])
        self.e_juzgado.delete(0, tk.END); self.e_juzgado.insert(0, v[4])
        self.combo_estado.set(v[5])

    def guardar(self):
        if not self.e_numero.get().strip() or not self.combo_cliente.get():
            messagebox.showwarning("Aviso", "N° expediente y cliente son obligatorios")
            return
        conn = basedatos.conectar()
        conn.execute("""INSERT INTO expedientes (numero, cliente_id, materia, juzgado, estado, fecha_inicio)
                        VALUES (?,?,?,?,?,?)""",
                     (self.e_numero.get(), self.clientes[self.combo_cliente.get()],
                      self.e_materia.get(), self.e_juzgado.get(), self.combo_estado.get(), self.e_fecha.get()))
        conn.commit(); conn.close()
        self.limpiar_form(); self.cargar()

    def actualizar(self):
        if not self.id_sel:
            return
        conn = basedatos.conectar()
        conn.execute("""UPDATE expedientes SET numero=?, cliente_id=?, materia=?, juzgado=?, estado=?, fecha_inicio=?
                        WHERE id=?""",
                     (self.e_numero.get(), self.clientes[self.combo_cliente.get()],
                      self.e_materia.get(), self.e_juzgado.get(), self.combo_estado.get(),
                      self.e_fecha.get(), self.id_sel))
        conn.commit(); conn.close()
        self.limpiar_form(); self.cargar()

    def eliminar(self):
        if self.id_sel and messagebox.askyesno("Confirmar", "¿Eliminar expediente y sus registros asociados?"):
            conn = basedatos.conectar()
            conn.execute("DELETE FROM expedientes WHERE id=?", (self.id_sel,))
            conn.commit(); conn.close()
            self.limpiar_form(); self.cargar()

    def limpiar_form(self):
        self.e_numero.delete(0, tk.END); self.e_materia.delete(0, tk.END)
        self.e_juzgado.delete(0, tk.END); self.combo_cliente.set("")
        self.combo_estado.set("En trámite"); self.id_sel = None