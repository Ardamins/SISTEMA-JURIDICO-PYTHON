# interfaz/reportes.py
import tkinter as tk
from tkinter import ttk
import basedatos
from basedatos import obtener_config
from utilidades import (
    AZUL_NOCHE, AZUL_ACENTO, BLANCO, GRIS_FONDO, GRIS_BORDE, GRIS_TEXTO, DORADO,
    header_modulo, tarjeta_formulario, estilo_tabla
)


class VentanaReportes:
    def __init__(self, contenedor):
        self.contenedor = contenedor
        for w in contenedor.winfo_children():
            w.destroy()
        self.cfg = obtener_config()
        self.moneda = self.cfg.get("moneda", "S/")
        self.construir()

    def construir(self):
        header_modulo(self.contenedor, "Reportes Estadísticos",
                      "Indicadores clave del despacho en tiempo real")

        conn = basedatos.conectar()
        total_clientes = conn.execute("SELECT COUNT(*) FROM clientes").fetchone()[0]
        total_exp = conn.execute("SELECT COUNT(*) FROM expedientes").fetchone()[0]
        en_tramite = conn.execute("SELECT COUNT(*) FROM expedientes WHERE estado='En trámite'").fetchone()[0]
        pagados = conn.execute("SELECT IFNULL(SUM(monto),0) FROM honorarios WHERE estado='Pagado'").fetchone()[0]
        pendientes = conn.execute("SELECT IFNULL(SUM(monto),0) FROM honorarios WHERE estado='Pendiente'").fetchone()[0]
        total_gastos = conn.execute("SELECT IFNULL(SUM(monto),0) FROM gastos").fetchone()[0]
        balance = pagados - total_gastos
        conn.close()

        # ---------------- TARJETAS KPI ----------------
        frame_kpi = tk.Frame(self.contenedor, bg=GRIS_FONDO)
        frame_kpi.pack(fill="x", padx=30, pady=(10, 5))

        kpis = [
            ("Clientes", str(total_clientes), AZUL_ACENTO),
            ("Expedientes", str(total_exp), "#1E8449"),
            ("En trámite", str(en_tramite), "#B9770E"),
            ("Balance neto", f"{self.moneda} {balance:,.2f}",
             AZUL_ACENTO if balance >= 0 else "#A93226"),
        ]
        for titulo, valor, color in kpis:
            card = tk.Frame(frame_kpi, bg=BLANCO, bd=0, relief="flat",
                            highlightthickness=1, highlightbackground=GRIS_BORDE)
            card.pack(side="left", expand=True, fill="both", padx=5, ipady=15)
            tk.Frame(card, bg=color, height=4).pack(fill="x")
            tk.Label(card, text=titulo, bg=BLANCO, fg=GRIS_TEXTO,
                     font=("Segoe UI", 9)).pack(pady=(10, 2))
            tk.Label(card, text=valor, bg=BLANCO, fg=color,
                     font=("Georgia", 18, "bold")).pack()

        # ---------------- RESUMEN FINANCIERO ----------------
        card_fin = tk.Frame(self.contenedor, bg=BLANCO, bd=0,
                            highlightthickness=1, highlightbackground=GRIS_BORDE)
        card_fin.pack(fill="x", padx=30, pady=10, ipady=10)

        tk.Label(card_fin, text="Resumen Financiero", bg=BLANCO, fg=AZUL_NOCHE,
                 font=("Georgia", 13, "bold")).pack(anchor="w", padx=20, pady=(8, 5))
        tk.Frame(card_fin, bg=DORADO, height=2, width=50).pack(anchor="w", padx=20, pady=(0, 10))

        filas = [
            ("Honorarios pagados", f"{self.moneda} {pagados:,.2f}", "#1E8449"),
            ("Honorarios pendientes", f"{self.moneda} {pendientes:,.2f}", "#B9770E"),
            ("Gastos registrados", f"{self.moneda} {total_gastos:,.2f}", "#A93226"),
            ("Balance neto", f"{self.moneda} {balance:,.2f}",
             AZUL_ACENTO if balance >= 0 else "#A93226"),
        ]
        grid = tk.Frame(card_fin, bg=BLANCO)
        grid.pack(fill="x", padx=20, pady=5)
        for i, (k, v, color) in enumerate(filas):
            tk.Label(grid, text=k, bg=BLANCO, fg=GRIS_TEXTO,
                     font=("Segoe UI", 10)).grid(row=i, column=0, sticky="w", pady=4)
            tk.Label(grid, text=v, bg=BLANCO, fg=color,
                     font=("Segoe UI", 11, "bold")).grid(row=i, column=1, sticky="e", padx=30, pady=4)
        grid.columnconfigure(1, weight=1)

        # ---------------- DOS TABLAS EN PARALELO ----------------
        frame_tablas = tk.Frame(self.contenedor, bg=GRIS_FONDO)
        frame_tablas.pack(fill="both", expand=True, padx=30, pady=10)

        estilo_tabla()

        # Columna izquierda: Expedientes por estado
        card_est = tk.Frame(frame_tablas, bg=BLANCO, bd=0,
                            highlightthickness=1, highlightbackground=GRIS_BORDE)
        card_est.pack(side="left", fill="both", expand=True, padx=(0, 5))
        tk.Label(card_est, text="Expedientes por estado", bg=BLANCO, fg=AZUL_NOCHE,
                 font=("Georgia", 12, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        tk.Frame(card_est, bg=DORADO, height=2, width=40).pack(anchor="w", padx=15, pady=(0, 8))

        cols_est = ("Estado", "Cantidad")
        tree_est = ttk.Treeview(card_est, columns=cols_est, show="headings", height=8)
        tree_est.heading("Estado", text="Estado")
        tree_est.heading("Cantidad", text="Cantidad")
        tree_est.column("Estado", width=180, anchor="w")
        tree_est.column("Cantidad", width=80, anchor="center")
        tree_est.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        conn = basedatos.conectar()
        for r in conn.execute("SELECT estado, COUNT(*) FROM expedientes GROUP BY estado ORDER BY COUNT(*) DESC"):
            tree_est.insert("", "end", values=(r[0], r[1]))

        # Columna derecha: Ingresos por mes
        card_mes = tk.Frame(frame_tablas, bg=BLANCO, bd=0,
                            highlightthickness=1, highlightbackground=GRIS_BORDE)
        card_mes.pack(side="right", fill="both", expand=True, padx=(5, 0))
        tk.Label(card_mes, text="Ingresos por mes", bg=BLANCO, fg=AZUL_NOCHE,
                 font=("Georgia", 12, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        tk.Frame(card_mes, bg=DORADO, height=2, width=40).pack(anchor="w", padx=15, pady=(0, 8))

        cols_mes = ("Mes", "Total")
        tree_mes = ttk.Treeview(card_mes, columns=cols_mes, show="headings", height=8)
        tree_mes.heading("Mes", text="Mes")
        tree_mes.heading("Total", text="Total")
        tree_mes.column("Mes", width=140, anchor="w")
        tree_mes.column("Total", width=140, anchor="e")
        tree_mes.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        for r in conn.execute('''SELECT strftime('%Y-%m', fecha) AS mes, SUM(monto)
                                  FROM honorarios WHERE estado='Pagado'
                                  GROUP BY mes ORDER BY mes DESC'''):
            if r[0]:
                tree_mes.insert("", "end", values=(r[0], f"{self.moneda} {r[1]:,.2f}"))

        conn.close()