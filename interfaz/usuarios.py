# interfaz/usuarios.py
import tkinter as tk
from tkinter import ttk, messagebox
import basedatos
from basedatos import hashear
from utilidades import (
    BLANCO, GRIS_FONDO, GRIS_BORDE,
    header_modulo, estilo_tabla, crear_tabla,
    boton_primario, boton_secundario, boton_peligro,
    campo_entry, etiqueta_campo
)


class VentanaUsuarios:
    def __init__(self, contenedor):
        self.contenedor = contenedor
        for w in contenedor.winfo_children():
            w.destroy()
        self.id_sel = None
        self.construir()
        self.cargar()

    def construir(self):
        header_modulo(self.contenedor, "Usuarios y Permisos",
                      "Administración de cuentas del despacho")

        card = tk.Frame(self.contenedor, bg=BLANCO, bd=0,
                        highlightthickness=1, highlightbackground=GRIS_BORDE)
        card.pack(fill="x", padx=30, pady=10, ipady=12)
        card.columnconfigure(1, weight=1)
        card.columnconfigure(3, weight=1)
        card.columnconfigure(5, weight=1)

        etiqueta_campo(card, "Nombre *").grid(row=0, column=0, padx=(15, 6), pady=6, sticky="e")
        self.e_nombre = campo_entry(card, 1)
        self.e_nombre.grid(row=0, column=1, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Usuario *").grid(row=0, column=2, padx=(15, 6), pady=6, sticky="e")
        self.e_user = campo_entry(card, 1)
        self.e_user.grid(row=0, column=3, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Clave *").grid(row=0, column=4, padx=(15, 6), pady=6, sticky="e")
        self.e_clave = campo_entry(card, 1)
        self.e_clave.config(show="•")
        self.e_clave.grid(row=0, column=5, padx=(0, 20), pady=6, sticky="ew")

        etiqueta_campo(card, "Rol").grid(row=1, column=0, padx=(15, 6), pady=6, sticky="e")
        self.combo_rol = ttk.Combobox(card, values=["admin", "abogado", "asistente"],
                                       state="readonly", font=("Segoe UI", 10))
        self.combo_rol.set("abogado")
        self.combo_rol.grid(row=1, column=1, padx=(0, 20), pady=6, sticky="ew")

        frame_btn = tk.Frame(card, bg=BLANCO)
        frame_btn.grid(row=2, column=0, columnspan=6, pady=(14, 4))
        boton_primario(frame_btn, "CREAR USUARIO", self.guardar, ancho=16).pack(side="left", padx=5, ipady=4)
        boton_secundario(frame_btn, "CAMBIAR CLAVE", self.cambiar_clave, ancho=16).pack(side="left", padx=5, ipady=4)
        boton_secundario(frame_btn, "ACTIVAR / DESACTIVAR", self.toggle_activo, ancho=20).pack(side="left", padx=5, ipady=4)
        boton_peligro(frame_btn, "ELIMINAR", self.eliminar, ancho=14).pack(side="left", padx=5, ipady=4)

        estilo_tabla()
        cols = ("ID", "Nombre", "Usuario", "Rol", "Activo", "Último acceso")
        anchos = [50, 220, 160, 110, 80, 180]
        self.tree = crear_tabla(self.contenedor, cols, anchos, altura=10)
        self.tree.bind("<<TreeviewSelect>>", self.seleccionar)

    def cargar(self):
        for f in self.tree.get_children():
            self.tree.delete(f)
        conn = basedatos.conectar()
        for r in conn.execute("SELECT id,nombre,usuario,rol,activo,ultimo_acceso FROM usuarios ORDER BY id"):
            self.tree.insert("", "end", values=(
                r[0], r[1], r[2], r[3],
                "Sí" if r[4] else "No",
                r[5] or "—"
            ))
        conn.close()

    def seleccionar(self, event):
        sel = self.tree.selection()
        if sel:
            self.id_sel = self.tree.item(sel[0])["values"][0]

    def guardar(self):
        if not self.e_nombre.get().strip() or not self.e_user.get().strip() or not self.e_clave.get().strip():
            messagebox.showwarning("Aviso", "Complete nombre, usuario y clave")
            return
        try:
            conn = basedatos.conectar()
            conn.execute("INSERT INTO usuarios (nombre,usuario,clave,rol) VALUES (?,?,?,?)",
                         (self.e_nombre.get(), self.e_user.get(),
                          hashear(self.e_clave.get()), self.combo_rol.get()))
            conn.commit(); conn.close()
            self.e_nombre.delete(0, tk.END)
            self.e_user.delete(0, tk.END)
            self.e_clave.delete(0, tk.END)
            self.cargar()
            messagebox.showinfo("Éxito", "Usuario creado correctamente")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo crear el usuario:\n{e}")

    def cambiar_clave(self):
        if not self.id_sel:
            messagebox.showwarning("Aviso", "Selecciona un usuario de la tabla")
            return
        nueva = self.e_clave.get().strip()
        if not nueva:
            messagebox.showwarning("Aviso", "Escribe la nueva clave en el campo Clave")
            return
        conn = basedatos.conectar()
        conn.execute("UPDATE usuarios SET clave=? WHERE id=?", (hashear(nueva), self.id_sel))
        conn.commit(); conn.close()
        self.e_clave.delete(0, tk.END)
        messagebox.showinfo("Éxito", "Clave actualizada correctamente")

    def toggle_activo(self):
        if not self.id_sel:
            messagebox.showwarning("Aviso", "Selecciona un usuario de la tabla")
            return
        conn = basedatos.conectar()
        actual = conn.execute("SELECT activo FROM usuarios WHERE id=?", (self.id_sel,)).fetchone()[0]
        nuevo = 0 if actual else 1
        conn.execute("UPDATE usuarios SET activo=? WHERE id=?", (nuevo, self.id_sel))
        conn.commit(); conn.close()
        self.cargar()
        messagebox.showinfo("Éxito", f"Usuario {'activado' if nuevo else 'desactivado'}")

    def eliminar(self):
        if not self.id_sel:
            messagebox.showwarning("Aviso", "Selecciona un usuario de la tabla")
            return
        conn = basedatos.conectar()
        row = conn.execute("SELECT usuario FROM usuarios WHERE id=?", (self.id_sel,)).fetchone()
        if row and row["usuario"] == "admin":
            conn.close()
            messagebox.showerror("No permitido", "No se puede eliminar el usuario 'admin' principal")
            return
        conn.close()
        if messagebox.askyesno("Confirmar", "¿Eliminar este usuario permanentemente?"):
            conn = basedatos.conectar()
            conn.execute("DELETE FROM usuarios WHERE id=?", (self.id_sel,))
            conn.commit(); conn.close()
            self.id_sel = None
            self.cargar()