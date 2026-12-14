# interfaz/documentos.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import basedatos
import shutil
import os
from utilidades import (
    fecha_legible, BLANCO, GRIS_FONDO, GRIS_BORDE, AZUL_NOCHE,
    header_modulo, estilo_tabla, crear_tabla,
    boton_primario, boton_peligro
)


class VentanaDocumentos:
    def __init__(self, contenedor):
        self.contenedor = contenedor
        for w in contenedor.winfo_children():
            w.destroy()
        self.id_sel = None
        self.construir()
        self.cargar()

    def construir(self):
        header_modulo(self.contenedor, "Gestión Documental",
                      "Repositorio de documentos adjuntos a expedientes")

        barra = tk.Frame(self.contenedor, bg=BLANCO, bd=0,
                         highlightthickness=1, highlightbackground=GRIS_BORDE)
        barra.pack(fill="x", padx=30, pady=10, ipady=10)

        tk.Label(barra, text="Documentos del Despacho", bg=BLANCO,
                 font=("Georgia", 12, "bold"), fg=AZUL_NOCHE).pack(side="left", padx=(15, 20))

        boton_primario(barra, "ADJUNTAR DOCUMENTO", self.adjuntar, ancho=22).pack(side="left", padx=5, ipady=4)
        boton_peligro(barra, "ELIMINAR", self.eliminar, ancho=14).pack(side="left", padx=5, ipady=4)

        estilo_tabla()
        cols = ("ID", "Nombre", "Tipo", "Expediente", "Fecha", "Ruta")
        anchos = [50, 300, 80, 140, 110, 260]
        self.tree = crear_tabla(self.contenedor, cols, anchos, altura=15)
        self.tree.bind("<<TreeviewSelect>>", self.seleccionar)
        self.tree.bind("<Double-1>", self.abrir_archivo)

    def cargar(self):
        for f in self.tree.get_children():
            self.tree.delete(f)
        conn = basedatos.conectar()
        for r in conn.execute('''SELECT d.id, d.nombre, d.tipo, IFNULL(e.numero,'-'),
                                  d.fecha, IFNULL(d.ruta_archivo,'')
                                  FROM documentos d
                                  LEFT JOIN expedientes e ON d.expediente_id=e.id
                                  ORDER BY d.id DESC'''):
            self.tree.insert("", "end", values=(r[0], r[1], r[2], r[3],
                                                 fecha_legible(r[4]), r[5]))
        conn.close()

    def seleccionar(self, event):
        sel = self.tree.selection()
        if sel:
            self.id_sel = self.tree.item(sel[0])["values"][0]

    def adjuntar(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar documento",
            filetypes=[("Documentos", "*.pdf *.docx *.doc *.xlsx *.xls *.txt *.jpg *.png"),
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
        conn.execute("INSERT INTO documentos (nombre,tipo,ruta_archivo) VALUES (?,?,?)",
                     (os.path.basename(ruta),
                      os.path.splitext(ruta)[1].upper().replace(".", ""),
                      destino))
        conn.commit(); conn.close()
        self.cargar()

    def eliminar(self):
        if not self.id_sel:
            messagebox.showwarning("Aviso", "Selecciona un documento de la tabla")
            return
        if messagebox.askyesno("Confirmar", "¿Eliminar este documento del registro?\n(El archivo físico no se borra del disco)"):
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
        if ruta and os.path.exists(ruta):
            try:
                os.startfile(ruta)
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir el archivo:\n{e}")
        else:
            messagebox.showinfo("Archivo no encontrado",
                                "El archivo ya no está en la ruta registrada.")