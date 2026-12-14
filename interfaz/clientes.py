# interfaz/clientes.py
import tkinter as tk
from tkinter import ttk, messagebox
import basedatos
from utilidades import (
    fecha_legible, AZUL_NOCHE, BLANCO, GRIS_FONDO, GRIS_BORDE,
    header_modulo, estilo_tabla, crear_tabla,
    boton_primario, boton_secundario, boton_peligro,
    campo_entry, etiqueta_campo
)


class VentanaClientes:
    def __init__(self, contenedor):
        self.contenedor = contenedor
        for w in contenedor.winfo_children():
            w.destroy()
        self.id_seleccionado = None
        self.construir()
        self.cargar()

    def construir(self):
        header_modulo(self.contenedor, "Gestión de Clientes",
                      "Registro y administración de la cartera de clientes")

        # -------- FORMULARIO RESPONSIVO --------
        card = tk.Frame(self.contenedor, bg=BLANCO, bd=0,
                        highlightthickness=1, highlightbackground=GRIS_BORDE)
        card.pack(fill="x", padx=30, pady=10, ipady=12)

        card.columnconfigure(1, weight=1)
        card.columnconfigure(3, weight=1)

        campos = [
            ("Nombre / Razón Social *", "nombre"),
            ("DNI / RUC", "dni"),
            ("Teléfono", "telefono"),
            ("Email", "email"),
            ("Dirección", "direccion"),
        ]
        self.entries = {}
        for i, (label, key) in enumerate(campos):
            fila = i // 2
            col = (i % 2) * 2
            etiqueta_campo(card, label).grid(
                row=fila, column=col, padx=(15, 6), pady=6, sticky="e")
            e = campo_entry(card, 1)
            e.grid(row=fila, column=col + 1, padx=(0, 20), pady=6, sticky="ew")
            self.entries[key] = e

        frame_btn = tk.Frame(card, bg=BLANCO)
        frame_btn.grid(row=3, column=0, columnspan=4, pady=(14, 4))
        boton_primario(frame_btn, "GUARDAR", self.guardar, ancho=14).pack(side="left", padx=5, ipady=4)
        boton_secundario(frame_btn, "ACTUALIZAR", self.actualizar, ancho=14).pack(side="left", padx=5, ipady=4)
        boton_peligro(frame_btn, "ELIMINAR", self.eliminar, ancho=14).pack(side="left", padx=5, ipady=4)
        boton_secundario(frame_btn, "LIMPIAR", self.limpiar_form, ancho=14).pack(side="left", padx=5, ipady=4)

        # -------- TABLA RESPONSIVE --------
        estilo_tabla()
        cols = ("ID", "Nombre", "DNI / RUC", "Teléfono", "Email", "Registro")
        anchos = [50, 260, 130, 130, 230, 110]
        self.tree = crear_tabla(self.contenedor, cols, anchos, altura=12)
        self.tree.bind("<<TreeviewSelect>>", self.seleccionar)

    def cargar(self):
        for f in self.tree.get_children():
            self.tree.delete(f)
        conn = basedatos.conectar()
        for r in conn.execute("SELECT * FROM clientes ORDER BY id DESC"):
            self.tree.insert("", "end", values=(r["id"], r["nombre"], r["dni"],
                                                 r["telefono"], r["email"],
                                                 fecha_legible(r["fecha_registro"])))
        conn.close()

    def seleccionar(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        v = self.tree.item(sel[0])["values"]
        self.id_seleccionado = v[0]
        for key, val in zip(["nombre", "dni", "telefono", "email"], v[1:5]):
            self.entries[key].delete(0, tk.END)
            self.entries[key].insert(0, val)

    def guardar(self):
        if not self.entries["nombre"].get().strip():
            messagebox.showwarning("Aviso", "El nombre es obligatorio")
            return
        conn = basedatos.conectar()
        conn.execute("INSERT INTO clientes (nombre,dni,telefono,email,direccion) VALUES (?,?,?,?,?)",
                     tuple(self.entries[k].get() for k in ["nombre", "dni", "telefono", "email", "direccion"]))
        conn.commit(); conn.close()
        self.limpiar_form(); self.cargar()

    def actualizar(self):
        if not self.id_seleccionado:
            messagebox.showwarning("Aviso", "Selecciona un cliente")
            return
        conn = basedatos.conectar()
        conn.execute("UPDATE clientes SET nombre=?,dni=?,telefono=?,email=?,direccion=? WHERE id=?",
                     tuple(self.entries[k].get() for k in ["nombre", "dni", "telefono", "email", "direccion"]) + (self.id_seleccionado,))
        conn.commit(); conn.close()
        self.limpiar_form(); self.cargar()

    def eliminar(self):
        if not self.id_seleccionado:
            return
        if messagebox.askyesno("Confirmar", "¿Eliminar este cliente?"):
            conn = basedatos.conectar()
            conn.execute("DELETE FROM clientes WHERE id=?", (self.id_seleccionado,))
            conn.commit(); conn.close()
            self.limpiar_form(); self.cargar()

    def limpiar_form(self):
        for e in self.entries.values():
            e.delete(0, tk.END)
        self.id_seleccionado = None