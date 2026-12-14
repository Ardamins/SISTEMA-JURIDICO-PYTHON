import tkinter as tk
from tkinter import messagebox, filedialog
import shutil, os
from datetime import datetime
import basedatos
from basedatos import obtener_config, guardar_config

class VentanaDespacho:
    def __init__(self, contenedor):
        self.contenedor = contenedor
        for w in contenedor.winfo_children(): w.destroy()
        self.construir()

    def construir(self):
        tk.Label(self.contenedor, text="⚖️ Configuración del Despacho", bg="#f4f6f9",
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=20, pady=10)

        form = tk.Frame(self.contenedor, bg="white", bd=1, relief="solid")
        form.pack(fill="x", padx=20, pady=10, ipady=10)

        cfg = obtener_config()
        campos = [
            ("Nombre del Despacho", "nombre_despacho"),
            ("Abogado Principal", "abogado_principal"),
            ("RUC / Cédula", "ruc"),
            ("Dirección", "direccion"),
            ("Teléfono", "telefono"),
            ("Email", "email"),
            ("Moneda", "moneda"),
        ]
        self.entries = {}
        for i, (label, key) in enumerate(campos):
            tk.Label(form, text=label, bg="white", font=("Segoe UI", 10)).grid(row=i, column=0, padx=15, pady=6, sticky="e")
            e = tk.Entry(form, width=40, font=("Segoe UI", 10))
            e.insert(0, cfg.get(key, ""))
            e.grid(row=i, column=1, padx=10, pady=6, sticky="w")
            self.entries[key] = e

        tk.Button(form, text="💾 Guardar Cambios", bg="#27ae60", fg="white",
                  font=("Segoe UI", 10, "bold"), width=25, pady=6,
                  command=self.guardar).grid(row=len(campos), column=0, columnspan=2, pady=15)

        # Sección de respaldo
        frame_backup = tk.Frame(self.contenedor, bg="white", bd=1, relief="solid")
        frame_backup.pack(fill="x", padx=20, pady=10, ipady=10)
        tk.Label(frame_backup, text="🔒 Seguridad y Respaldo", bg="white",
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=5)
        tk.Label(frame_backup, text="Copia de seguridad de la base de datos y documentos.",
                 bg="white", fg="#7f8c8d").pack(anchor="w", padx=15, pady=2)
        tk.Button(frame_backup, text="📥 Crear Respaldo Ahora", bg="#2980b9", fg="white",
                  width=25, pady=6, command=self.respaldar).pack(anchor="w", padx=15, pady=10)

    def guardar(self):
        for key, entry in self.entries.items():
            guardar_config(key, entry.get())
        messagebox.showinfo("Éxito", "Configuración guardada correctamente.\nLos cambios se verán al reiniciar el sistema.")

    def respaldar(self):
        fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
        destino = filedialog.asksaveasfilename(
            title="Guardar respaldo como",
            defaultextension=".zip",
            initialfile=f"respaldo_despacho_{fecha}",
            filetypes=[("Archivo ZIP", "*.zip")])
        if not destino: return
        base_dir = os.path.dirname(os.path.abspath("basedatos.py"))
        carpeta_datos = os.path.join(base_dir, "datos")
        try:
            shutil.make_archive(destino.replace(".zip",""), 'zip', carpeta_datos)
            messagebox.showinfo("Respaldo creado", f"Respaldo guardado en:\n{destino}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo crear el respaldo:\n{e}")