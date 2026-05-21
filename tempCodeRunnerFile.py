"""
Sistema de Procesamiento y Ordenamiento Masivo de Datos
Examen Parcial — Algoritmos de Ordenamiento y Búsqueda
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import time
import os
import sys

# Aseguramos que las libs propias sean encontradas
sys.path.insert(0, os.path.dirname(__file__))

from libs.ordenamientos import (
    burbuja, insercion, seleccion, shell_sort,
    quick_sort, heap_sort, radix_sort,
    mezcla_directa, mezcla_equilibrada, intercalacion
)
from libs.busquedas import busqueda_secuencial, busqueda_binaria, TablaHash

# ─────────────────────────────────────────
# UTILIDADES DE LECTURA
# ─────────────────────────────────────────

def leer_archivo(ruta):
    """Lee TXT o XLSX y devuelve lista de enteros."""
    ext = os.path.splitext(ruta)[1].lower()
    datos = []
    if ext == ".txt":
        with open(ruta, "r") as f:
            for linea in f:
                linea = linea.strip()
                if linea:
                    try:
                        datos.append(int(linea))
                    except ValueError:
                        pass
    elif ext in (".xlsx", ".xls"):
        try:
            import pandas as pd
            df = pd.read_excel(ruta, header=None)
            for val in df.values.flatten():
                try:
                    datos.append(int(val))
                except (ValueError, TypeError):
                    pass
        except ImportError:
            messagebox.showerror("Error", "pandas no está instalado. Instálalo con: pip install pandas openpyxl")
            return []
    else:
        messagebox.showerror("Error", "Formato no soportado. Use .txt o .xlsx")
        return []
    return datos


# ─────────────────────────────────────────
# APLICACIÓN PRINCIPAL
# ─────────────────────────────────────────

ALGORITMOS_INTERNOS = {
    "Burbuja": burbuja,
    "Inserción": insercion,
    "Selección": seleccion,
    "Shell Sort": shell_sort,
    "Quick Sort": quick_sort,
    "Heap Sort": heap_sort,
    "Radix Sort": radix_sort,
}

ALGORITMOS_EXTERNOS = {
    "Mezcla Directa": mezcla_directa,
    "Mezcla Equilibrada": mezcla_equilibrada,
}

BUSQUEDAS = ["Secuencial", "Binaria", "Hash"]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Ordenamiento Masivo de Datos")
        self.geometry("960x680")
        self.resizable(True, True)
        self.configure(bg="#1e1e2e")

        self.datos_originales = []
        self.datos_ordenados = []
        self.tabla_hash = None
        self.tiempo_ms = 0
        self.algoritmo_usado = ""

        self._build_ui()

    # ─── UI ───────────────────────────────

    def _build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#1e1e2e")
        style.configure("TLabel", background="#1e1e2e", foreground="#cdd6f4", font=("Courier New", 10))
        style.configure("TButton", background="#313244", foreground="#cdd6f4", font=("Courier New", 10, "bold"), padding=6)
        style.map("TButton", background=[("active", "#45475a")])
        style.configure("TCombobox", fieldbackground="#313244", background="#313244", foreground="#cdd6f4")
        style.configure("Accent.TButton", background="#89b4fa", foreground="#1e1e2e")
        style.map("Accent.TButton", background=[("active", "#74c7ec")])

        # ── Header
        hdr = tk.Label(self, text="⬡  Sistema de Ordenamiento Masivo", bg="#1e1e2e",
                       fg="#89b4fa", font=("Courier New", 15, "bold"))
        hdr.pack(pady=(14, 4))

        # ── Main frame
        main = ttk.Frame(self)
        main.pack(fill="both", expand=True, padx=16, pady=8)

        left = ttk.Frame(main, width=280)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        right = ttk.Frame(main)
        right.pack(side="left", fill="both", expand=True)

        self._build_left(left)
        self._build_right(right)

    def _section(self, parent, texto):
        tk.Label(parent, text=f"── {texto}", bg="#1e1e2e", fg="#a6e3a1",
                 font=("Courier New", 9, "bold")).pack(anchor="w", pady=(10, 2))

    def _build_left(self, parent):
        # Cargar archivo
        self._section(parent, "ARCHIVO")
        self.lbl_archivo = tk.Label(parent, text="Sin archivo", bg="#1e1e2e",
                                    fg="#6c7086", font=("Courier New", 9), wraplength=260)
        self.lbl_archivo.pack(anchor="w")
        ttk.Button(parent, text="📂  Cargar archivo", command=self._cargar).pack(fill="x", pady=3)

        # Algoritmo
        self._section(parent, "ALGORITMO INTERNO")
        self.var_algo = tk.StringVar(value="Quick Sort")
        cb = ttk.Combobox(parent, textvariable=self.var_algo,
                          values=list(ALGORITMOS_INTERNOS.keys()), state="readonly")
        cb.pack(fill="x", pady=2)

        self._section(parent, "ALGORITMO EXTERNO")
        self.var_ext = tk.StringVar(value="Mezcla Directa")
        cb2 = ttk.Combobox(parent, textvariable=self.var_ext,
                           values=list(ALGORITMOS_EXTERNOS.keys()), state="readonly")
        cb2.pack(fill="x", pady=2)

        # Orden
        self._section(parent, "ORDEN")
        self.var_orden = tk.StringVar(value="Ascendente")
        tk.Radiobutton(parent, text="Ascendente", variable=self.var_orden, value="Ascendente",
                       bg="#1e1e2e", fg="#cdd6f4", selectcolor="#313244",
                       font=("Courier New", 9)).pack(anchor="w")
        tk.Radiobutton(parent, text="Descendente", variable=self.var_orden, value="Descendente",
                       bg="#1e1e2e", fg="#cdd6f4", selectcolor="#313244",
                       font=("Courier New", 9)).pack(anchor="w")

        # Botones ordenar
        ttk.Button(parent, text="▶  Ordenar (interno)", command=self._ordenar_interno,
                   style="Accent.TButton").pack(fill="x", pady=(8, 2))
        ttk.Button(parent, text="▶  Ordenar (externo)", command=self._ordenar_externo).pack(fill="x", pady=2)

        # Búsqueda
        self._section(parent, "BÚSQUEDA")
        self.var_busq = tk.StringVar(value="Binaria")
        cb3 = ttk.Combobox(parent, textvariable=self.var_busq, values=BUSQUEDAS, state="readonly")
        cb3.pack(fill="x", pady=2)
        self.entry_busq = ttk.Entry(parent)
        self.entry_busq.pack(fill="x", pady=2)
        self.entry_busq.insert(0, "Valor a buscar…")
        ttk.Button(parent, text="🔍  Buscar", command=self._buscar).pack(fill="x", pady=2)

        # Exportar
        self._section(parent, "EXPORTAR")
        ttk.Button(parent, text="💾  Exportar resultados", command=self._exportar).pack(fill="x", pady=3)

    def _build_right(self, parent):
        # Stats bar
        stats_frame = tk.Frame(parent, bg="#313244", bd=0)
        stats_frame.pack(fill="x", pady=(0, 6))

        self.lbl_total = tk.Label(stats_frame, text="Total: —", bg="#313244",
                                  fg="#a6e3a1", font=("Courier New", 9, "bold"))
        self.lbl_total.pack(side="left", padx=10, pady=4)

        self.lbl_tiempo = tk.Label(stats_frame, text="Tiempo: —", bg="#313244",
                                   fg="#f9e2af", font=("Courier New", 9, "bold"))
        self.lbl_tiempo.pack(side="left", padx=10)

        self.lbl_algo_usado = tk.Label(stats_frame, text="Algoritmo: —", bg="#313244",
                                       fg="#cba6f7", font=("Courier New", 9, "bold"))
        self.lbl_algo_usado.pack(side="left", padx=10)

        self.lbl_busq_res = tk.Label(stats_frame, text="", bg="#313244",
                                     fg="#89dceb", font=("Courier New", 9, "bold"))
        self.lbl_busq_res.pack(side="right", padx=10)

        # Tabs
        notebook = ttk.Notebook(parent)
        notebook.pack(fill="both", expand=True)

        self.tab_primeros = self._make_tab(notebook, "Primeros 20")
        self.tab_ultimos  = self._make_tab(notebook, "Últimos 20")
        self.tab_log      = self._make_tab(notebook, "Log")

        notebook.add(self.tab_primeros, text=" Primeros 20 ")
        notebook.add(self.tab_ultimos,  text=" Últimos 20 ")
        notebook.add(self.tab_log,      text=" Log ")

        self.txt_primeros = self._make_text(self.tab_primeros)
        self.txt_ultimos  = self._make_text(self.tab_ultimos)
        self.txt_log      = self._make_text(self.tab_log)

    def _make_tab(self, nb, name):
        f = ttk.Frame(nb)
        return f

    def _make_text(self, parent):
        frame = tk.Frame(parent, bg="#181825")
        frame.pack(fill="both", expand=True)
        sb = tk.Scrollbar(frame)
        sb.pack(side="right", fill="y")
        txt = tk.Text(frame, bg="#181825", fg="#cdd6f4", font=("Courier New", 10),
                      yscrollcommand=sb.set, bd=0, padx=10, pady=8, wrap="word")
        txt.pack(fill="both", expand=True)
        sb.config(command=txt.yview)
        return txt

    # ─── ACCIONES ─────────────────────────

    def _cargar(self):
        ruta = filedialog.askopenfilename(
            filetypes=[("Archivos soportados", "*.txt *.xlsx *.xls"), ("Todos", "*.*")]
        )
        if not ruta:
            return
        datos = leer_archivo(ruta)
        if not datos:
            return
        self.datos_originales = datos
        self.datos_ordenados = []
        self.tabla_hash = None
        nombre = os.path.basename(ruta)
        self.lbl_archivo.config(text=nombre, fg="#cdd6f4")
        self.lbl_total.config(text=f"Total: {len(datos):,}")
        self._log(f"✔ Archivo cargado: {nombre} — {len(datos):,} registros")
        self._mostrar_listas([])

    def _ordenar(self, fn, nombre):
        if not self.datos_originales:
            messagebox.showwarning("Aviso", "Primero carga un archivo.")
            return None, 0
        asc = self.var_orden.get() == "Ascendente"
        inicio = time.perf_counter()
        resultado = fn(self.datos_originales, ascendente=asc)
        fin = time.perf_counter()
        ms = (fin - inicio) * 1000
        self.datos_ordenados = resultado
        self.tiempo_ms = ms
        self.algoritmo_usado = nombre
        self.lbl_tiempo.config(text=f"Tiempo: {ms:.2f} ms")
        self.lbl_algo_usado.config(text=f"Algoritmo: {nombre}")
        self._log(f"✔ Ordenado con {nombre} en {ms:.2f} ms")
        self._mostrar_listas(resultado)
        # Construir hash automáticamente tras ordenar
        self.tabla_hash = TablaHash()
        self.tabla_hash.construir_desde_lista(resultado)
        return resultado, ms

    def _ordenar_interno(self):
        nombre = self.var_algo.get()
        fn = ALGORITMOS_INTERNOS[nombre]
        self._ordenar(fn, nombre)

    def _ordenar_externo(self):
        nombre = self.var_ext.get()
        fn = ALGORITMOS_EXTERNOS[nombre]
        self._ordenar(fn, nombre)

    def _buscar(self):
        lista = self.datos_ordenados or self.datos_originales
        if not lista:
            messagebox.showwarning("Aviso", "Primero carga y (opcionalmente) ordena un archivo.")
            return
        try:
            objetivo = int(self.entry_busq.get())
        except ValueError:
            messagebox.showerror("Error", "Ingresa un número entero válido.")
            return

        metodo = self.var_busq.get()
        inicio = time.perf_counter()

        if metodo == "Secuencial":
            idx = busqueda_secuencial(lista, objetivo)
            res_txt = f"Índice {idx}" if idx != -1 else "No encontrado"
        elif metodo == "Binaria":
            if lista != self.datos_ordenados:
                messagebox.showinfo("Info", "La búsqueda binaria requiere datos ordenados. Ordena primero.")
                return
            idx = busqueda_binaria(lista, objetivo)
            res_txt = f"Índice {idx}" if idx != -1 else "No encontrado"
        else:  # Hash
            if self.tabla_hash is None:
                # Construir hash desde datos originales si no hay ordenados
                self.tabla_hash = TablaHash()
                self.tabla_hash.construir_desde_lista(lista)
            val = self.tabla_hash.buscar(objetivo)
            res_txt = f"Encontrado: {val}" if val is not None else "No encontrado"

        fin = time.perf_counter()
        ms = (fin - inicio) * 1000
        msg = f"{metodo}: {objetivo} → {res_txt}  ({ms:.3f} ms)"
        self.lbl_busq_res.config(text=res_txt)
        self._log(f"🔍 {msg}")

    def _mostrar_listas(self, lista):
        def render(txt_widget, items):
            txt_widget.config(state="normal")
            txt_widget.delete("1.0", "end")
            for i, v in enumerate(items):
                txt_widget.insert("end", f"[{i:>4}]  {v}\n")
            txt_widget.config(state="disabled")

        render(self.txt_primeros, lista[:20])
        render(self.txt_ultimos,  lista[-20:] if len(lista) >= 20 else lista)

    def _exportar(self):
        if not self.datos_ordenados:
            messagebox.showwarning("Aviso", "No hay datos ordenados para exportar.")
            return
        ruta = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("TXT", "*.txt"), ("XLSX", "*.xlsx")]
        )
        if not ruta:
            return
        ext = os.path.splitext(ruta)[1].lower()
        if ext == ".txt":
            with open(ruta, "w") as f:
                f.write(f"# Algoritmo: {self.algoritmo_usado}\n")
                f.write(f"# Tiempo: {self.tiempo_ms:.2f} ms\n")
                f.write(f"# Total: {len(self.datos_ordenados)}\n\n")
                for v in self.datos_ordenados:
                    f.write(f"{v}\n")
        elif ext == ".xlsx":
            try:
                import pandas as pd
                df = pd.DataFrame(self.datos_ordenados, columns=["Valor"])
                df.to_excel(ruta, index=False)
            except ImportError:
                messagebox.showerror("Error", "pandas no instalado.")
                return
        self._log(f"💾 Exportado: {os.path.basename(ruta)}")
        messagebox.showinfo("Listo", f"Archivo guardado:\n{ruta}")

    def _log(self, msg):
        self.txt_log.config(state="normal")
        ts = time.strftime("%H:%M:%S")
        self.txt_log.insert("end", f"[{ts}] {msg}\n")
        self.txt_log.see("end")
        self.txt_log.config(state="disabled")


# ─────────────────────────────────────────
if __name__ == "__main__":
    app = App()
    app.mainloop()
