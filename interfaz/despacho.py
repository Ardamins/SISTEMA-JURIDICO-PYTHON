# interfaz/despacho.py
import tkinter as tk
from tkinter import messagebox, filedialog
import shutil
import os
from datetime import datetime
from basedatos import obtener_config, guardar_config
from utilidades import (
    BLANCO, GRIS_FONDO, GRIS_BORDE, GRIS_TEXTO, AZUL_NOCHE, DORADO,
    header_modulo,
    boton_primario, boton_secundario,
    campo_entry, etiqueta_campo
)


class VentanaDespacho:
    def __init__(self, contenedor):
        self.contenedor = contenedor
        for w in contenedor.winfo_children():
            w.destroy()
        self.construir()

    def construir(self):
        header_modulo(self.contenedor, "Configuración del Despacho",
                      "Datos generales y seguridad del sistema")

        # -------- FORMULARIO RESPONSIVO --------
        card = tk.Frame(self.contenedor, bg=BLANCO, bd=0,
                        highlightthickness=1, highlightbackground=GRIS_BORDE)
        card.pack(fill="x", padx=30, pady=10, ipady=12)
        card.columnconfigure(1, weight=1)
        card.columnconfigure(3, weight=1)

        cfg = obtener_config()
        campos = [
            ("Nombre del Despacho *", "nombre_despacho"),
            ("Abogado Principal", "abogado_principal"),
            ("RUC / Cédula", "ruc"),
            ("Dirección", "direccion"),
            ("Teléfono", "telefono"),
            ("Email", "email"),
            ("Moneda", "moneda"),
        ]

        self.entries = {}
        for i, (label, key) in enumerate(campos):
            fila = i // 2
            col = (i % 2) * 2
            etiqueta_campo(card, label).grid(row=fila, column=col, padx=(15, 6), pady=6, sticky="e")
            e = campo_entry(card, 1)
            e.insert(0, cfg.get(key, ""))
            e.grid(row=fila, column=col + 1, padx=(0, 20), pady=6, sticky="ew")
            self.entries[key] = e

        # Botones del formulario
        frame_btn = tk.Frame(card, bg=BLANCO)
        frame_btn.grid(row=4, column=0, columnspan=4, pady=(14, 4))
        boton_primario(frame_btn, "GUARDAR CAMBIOS", self.guardar, ancho=20).pack(side="left", padx=5, ipady=4)

        # -------- SECCIÓN DE RESPALDO --------
        card_backup = tk.Frame(self.contenedor, bg=BLANCO, bd=0,
                                highlightthickness=1, highlightbackground=GRIS_BORDE)
        card_backup.pack(fill="x", padx=30, pady=10, ipady=12)

        tk.Label(card_backup, text="Seguridad y Respaldo", bg=BLANCO, fg=AZUL_NOCHE,
                 font=("Georgia", 13, "bold")).pack(anchor="w", padx=20, pady=(8, 2))
        tk.Frame(card_backup, bg=DORADO, height=2, width=50).pack(anchor="w", padx=20, pady=(0, 10))

        tk.Label(card_backup,
                 text="Genera un archivo ZIP con la base de datos y los documentos del despacho. "
                      "Guárdalo en un lugar seguro (USB, nube, etc.)",
                 bg=BLANCO, fg=GRIS_TEXTO, font=("Segoe UI", 9),
                 wraplength=700, justify="left").pack(anchor="w", padx=20, pady=4)

        boton_secundario(card_backup, "CREAR RESPALDO AHORA", self.respaldar, ancho=24).pack(
            anchor="w", padx=20, pady=(10, 10), ipady=4)

    def guardar(self):
        # Validación mínima
        if not self.entries["nombre_despacho"].get().strip():
            messagebox.showwarning("Aviso", "El nombre del despacho es obligatorio")
            return
        for key, entry in self.entries.items():
            guardar_config(key, entry.get())
        messagebox.showinfo("Éxito",
                            "Configuración guardada correctamente.\n"
                            "Los cambios se verán al reiniciar el sistema.")

    def respaldar(self):
        fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
        destino = filedialog.asksaveasfilename(
            title="Guardar respaldo como",
            defaultextension=".zip",
            initialfile=f"respaldo_despacho_{fecha}",
            filetypes=[("Archivo ZIP", "*.zip")])
        if not destino:
            return
        base_dir = os.path.dirname(os.path.abspath(__file__))
        carpeta_datos = os.path.join(os.path.dirname(base_dir), "datos")
        if not os.path.exists(carpeta_datos):
            messagebox.showerror("Error", "No existe la carpeta 'datos' para respaldar")
            return
        try:
            shutil.make_archive(destino.replace(".zip", ""), "zip", carpeta_datos)
            messagebox.showinfo("Respaldo creado",
                                f"Respaldo guardado en:\n{destino}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo crear el respaldo:\n{e}")