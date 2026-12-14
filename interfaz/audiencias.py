import tkinter as tk
from tkinter import ttk, messagebox
import basedatos
from utilidades import fecha_legible, hoy

class VentanaAudiencias:
    def __init__(self, contenedor):
        self.contenedor = contenedor
        for w in contenedor.winfo_children(): w.destroy()
        tk.Label(contenedor, text="Calendario de Audiencias", bg="#f4f6f9",
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=20, pady=10)
        form = tk.Frame(contenedor, bg="white", bd=1, relief="solid")
        form.pack(fill="x", padx=20, pady=5)
        
        conn = basedatos.conectar()
        self.exps = {f"{r['numero']}": r['id'] for r in conn.execute("SELECT id,numero FROM expedientes")}
        conn.close()
        
        tk.Label(form, text="Expediente:", bg="white").grid(row=0, column=0, padx=8, pady=6)
        self.combo_exp = ttk.Combobox(form, values=list(self.exps.keys()), state="readonly", width=25)
        self.combo_exp.grid(row=0, column=1, padx=8)
        tk.Label(form, text="Fecha:", bg="white").grid(row=0, column=2, padx=8)
        self.e_fecha = tk.Entry(form, width=15); self.e_fecha.insert(0, hoy()); self.e_fecha.grid(row=0, column=3)
        tk.Label(form, text="Hora:", bg="white").grid(row=0, column=4, padx=8)
        self.e_hora = tk.Entry(form, width=10); self.e_hora.grid(row=0, column=5)
        tk.Label(form, text="Tipo:", bg="white").grid(row=1, column=0, padx=8, pady=6)
        self.e_tipo = tk.Entry(form, width=25); self.e_tipo.grid(row=1, column=1, padx=8)
        tk.Label(form, text="Lugar:", bg="white").grid(row=1, column=2, padx=8)
        self.e_lugar = tk.Entry(form, width=30); self.e_lugar.grid(row=1, column=3, columnspan=2, padx=8)
        tk.Button(form, text="Agregar Audiencia", bg="#27ae60", fg="white",
                  command=self.guardar).grid(row=2, column=0, columnspan=6, pady=10)

        cols = ("ID","Expediente","Fecha","Hora","Tipo","Lugar")
        self.tree = ttk.Treeview(contenedor, columns=cols, show="headings", height=12)
        for c in cols: self.tree.heading(c, text=c); self.tree.column(c, width=140)
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)
        self.cargar()

    def cargar(self):
        for f in self.tree.get_children(): self.tree.delete(f)
        conn = basedatos.conectar()
        for r in conn.execute('''SELECT a.id, e.numero, a.fecha, a.hora, a.tipo, a.lugar
                                  FROM audiencias a JOIN expedientes e ON a.expediente_id=e.id ORDER BY a.fecha'''):
            self.tree.insert("", "end", values=(r[0], r[1], fecha_legible(r[2]), r[3], r[4], r[5]))
        conn.close()

    def guardar(self):
        if not self.combo_exp.get(): return
        conn = basedatos.conectar()
        conn.execute("INSERT INTO audiencias (expediente_id,fecha,hora,tipo,lugar) VALUES (?,?,?,?,?)",
                     (self.exps[self.combo_exp.get()], self.e_fecha.get(), self.e_hora.get(),
                      self.e_tipo.get(), self.e_lugar.get()))
        conn.commit(); conn.close()
        self.cargar()