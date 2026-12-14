# interfaz/contratos.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import shutil
import basedatos
from utilidades import (
    fecha_legible, BLANCO, GRIS_FONDO, GRIS_BORDE, AZUL_NOCHE,
    header_modulo, estilo_tabla, crear_tabla,
    boton_primario, boton_peligro,
    campo_entry, etiqueta_campo
)


class VentanaContratos:
    def __init__(self, contenedor):
        self.contenedor = contenedor
        for w in contenedor.winfo_children():
            w.destroy()
        self.id_sel = None
        self.construir()
        self.cargar()

    def construir(self):
        header_modulo(self.contenedor, "Contratos y Escritos",
                      "Generación y control de documentos legales")

        card = tk.Frame(self.contenedor, bg=BLANCO, bd=0,
                        highlightthickness=1, highlightbackground=GRIS_BORDE)
        card.pack(fill="x", padx=30, pady=10, ipady=12)
        card.columnconfigure(1, weight=1)
        card.columnconfigure(3, weight=1)

        conn = basedatos.conectar()
        self.clientes = {r["nombre"]: r["id"] for r in conn.execute("SELECT id,nombre FROM clientes")}
        conn.close()

        etiqueta_campo(card, "Cliente *").grid(row=0, column=0, padx=(15, 6), pady=6, sticky="e")
        self.combo_cli = ttk.Combobox(card, values=list(self.clientes.keys()),
                                       state="readonly", font=("Segoe UI", 10))
        self.combo_cli.grid(row=0, column=1, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Tipo").grid(row=0, column=2, padx=(15, 6), pady=6, sticky="e")
        self.combo_tipo = ttk.Combobox(card, values=[
            "Contrato de servicios", "Poder", "Demanda", "Escrito",
            "Contrato de arrendamiento", "Otro"
        ], state="readonly", font=("Segoe UI", 10))
        self.combo_tipo.set("Contrato de servicios")
        self.combo_tipo.grid(row=0, column=3, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Título / Referencia *").grid(row=1, column=0, padx=(15, 6), pady=6, sticky="e")
        self.e_titulo = campo_entry(card, 1)
        self.e_titulo.grid(row=1, column=1, columnspan=3, padx=(0, 20), pady=6, sticky="ew")

        frame_btn = tk.Frame(card, bg=BLANCO)
        frame_btn.grid(row=2, column=0, columnspan=4, pady=(14, 4))
        boton_primario(frame_btn, "ADJUNTAR ARCHIVO", self.adjuntar, ancho=20).pack(side="left", padx=5, ipady=4)
        boton_peligro(frame_btn, "ELIMINAR", self.eliminar, ancho=14).pack(side="left", padx=5, ipady=4)

        estilo_tabla()
        cols = ("ID", "Título", "Tipo", "Cliente", "Fecha", "Archivo")
        anchos = [50, 280, 160, 200, 110, 250]
        self.tree = crear_tabla(self.contenedor, cols, anchos, altura=12)
        self.tree.bind("<<TreeviewSelect>>", self.seleccionar)
        self.tree.bind("<Double-1>", self.abrir_archivo)

    def cargar(self):
        for f in self.tree.get_children():
            self.tree.delete(f)
        conn = basedatos.conectar()
        for r in conn.execute('''SELECT d.id, d.nombre, d.tipo, IFNULL(c.nombre,'-'),
                                  d.fecha, IFNULL(d.ruta_archivo,'-')
                                  FROM documentos d
                                  LEFT JOIN clientes c ON d.expediente_id=c.id
                                  WHERE d.tipo IN ('Contrato de servicios','Poder','Demanda','Escrito',
                                                   'Contrato de arrendamiento','Otro')
                                  ORDER BY d.id DESC'''):
            self.tree.insert("", "end", values=(r[0], r[1], r[2], r[3],
                                                 fecha_legible(r[4]), r[5]))
        conn.close()

    def seleccionar(self, event):
        sel = self.tree.selection()
        if sel:
            self.id_sel = self.tree.item(sel[0])["values"][0]

    def adjuntar(self):
        if not self.combo_cli.get() or not self.e_titulo.get().strip():
            messagebox.showwarning("Aviso", "Selecciona cliente y escribe un título")
            return
        ruta = filedialog.askopenfilename(
            title="Seleccionar contrato o escrito",
            filetypes=[("Documentos", "*.docx *.doc *.pdf *.txt"),
                       ("Todos los archivos", "*.*")])
        if not ruta:
            return
        os.makedirs("datos/documentos", exist_ok=True)
        destino = os.path.join("datos/documentos", os.path.basename(ruta))
        try:
            shutil.copy(ruta, destino)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo copiar el archivo:\n{e}")
            return
        conn = basedatos.conectar()
        conn.execute("INSERT INTO documentos (expediente_id,nombre,tipo,ruta_archivo) VALUES (?,?,?,?)",
                     (self.clientes[self.combo_cli.get()], self.e_titulo.get(),
                      self.combo_tipo.get(), destino))
        conn.commit(); conn.close()
        self.e_titulo.delete(0, tk.END)
        self.cargar()

    def eliminar(self):
        if not self.id_sel:
            messagebox.showwarning("Aviso", "Selecciona un contrato de la tabla")
            return
        if messagebox.askyesno("Confirmar", "¿Eliminar este contrato del registro?\n(El archivo físico no se borra del disco)"):
            conn = basedatos.conectar()
            conn.execute("DELETE FROM documentos WHERE id=?", (self.id_sel,))
            conn.commit(); conn.close()
            self.id_sel = None
            self.cargar()

    def abrir_archivo(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        ruta = self.tree.item(sel[0])["values"][5]
        if ruta and ruta != "-" and os.path.exists(ruta):
            try:
                os.startfile(ruta)
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir el archivo:\n{e}")
        else:
            messagebox.showinfo("Archivo no encontrado",
                                "El archivo ya no está en la ruta registrada.")