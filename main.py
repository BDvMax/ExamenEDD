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
        self.geometry("980x700")
        self.minsize(950, 650)
        self.resizable(True, True)
        self.configure(bg="#1e1e2e")

        self.datos_originales = []
        self.datos_ordenados = []
        self.tabla_hash = None
        self.tiempo_ms = 0
        self.algoritmo_usado = ""
        
        # Estado de la animación gráfica
        self.datos_graficos = []
        self.corriendo_animacion = False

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

        # Header
        hdr = tk.Label(self, text="⬡  Sistema de Ordenamiento Masivo", bg="#1e1e2e",
                       fg="#89b4fa", font=("Courier New", 15, "bold"))
        hdr.pack(pady=(12, 2))

        # Main frame
        main = ttk.Frame(self)
        main.pack(fill="both", expand=True, padx=16, pady=4)

        left = ttk.Frame(main, width=280)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        right = ttk.Frame(main)
        right.pack(side="left", fill="both", expand=True)

        self._build_left(left)
        self._build_right(right)

    def _section(self, parent, texto):
        tk.Label(parent, text=f"── {texto}", bg="#1e1e2e", fg="#a6e3a1",
                 font=("Courier New", 9, "bold")).pack(anchor="w", pady=(6, 1))

    def _build_left(self, parent):
        # Cargar archivo
        self._section(parent, "ARCHIVO")
        self.lbl_archivo = tk.Label(parent, text="Sin archivo", bg="#1e1e2e",
                                    fg="#6c7086", font=("Courier New", 9), wraplength=260)
        self.lbl_archivo.pack(anchor="w")
        ttk.Button(parent, text="📂  Cargar archivo", command=self._cargar).pack(fill="x", pady=2)

        # Selector de tipo de algoritmo a visualizar
        self._section(parent, "SIMULACIÓN GRÁFICA")
        self.var_origen_grafico = tk.StringVar(value="Interno")
        tk.Radiobutton(parent, text="Usar Algoritmo Interno", variable=self.var_origen_grafico, value="Interno",
                       bg="#1e1e2e", fg="#cdd6f4", selectcolor="#313244", font=("Courier New", 9)).pack(anchor="w")
        tk.Radiobutton(parent, text="Usar Algoritmo Externo", variable=self.var_origen_grafico, value="Externo",
                       bg="#1e1e2e", fg="#cdd6f4", selectcolor="#313244", font=("Courier New", 9)).pack(anchor="w")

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
                    style="Accent.TButton").pack(fill="x", pady=(6, 2))
        ttk.Button(parent, text="▶  Ordenar (externo)", command=self._ordenar_externo).pack(fill="x", pady=2)

        # Búsqueda
        self._section(parent, "BÚSQUEDA")
        self.var_busq = tk.StringVar(value="Binaria")
        cb3 = ttk.Combobox(parent, textvariable=self.var_busq, values=BUSQUEDAS, state="readonly")
        cb3.pack(fill="x", pady=2)
        self.entry_busq = ttk.Entry(parent)
        self.entry_busq.pack(fill="x", pady=2)
        self.entry_busq.delete(0, tk.END)
        self.entry_busq.insert(0, "Valor a buscar…")
        ttk.Button(parent, text="🔍  Buscar", command=self._buscar).pack(fill="x", pady=2)

        # Exportar colocado de manera segura en el panel lateral
        self._section(parent, "EXPORTAR")
        ttk.Button(parent, text="💾  Exportar resultados", command=self._exportar).pack(fill="x", pady=2)

    def _build_right(self, parent):
        # Stats bar
        stats_frame = tk.Frame(parent, bg="#313244", bd=0)
        stats_frame.pack(fill="x", pady=(0, 4))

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

        # Tabs Notebook (Ahora toma todo el espacio vertical disponible y empuja de forma correcta)
        notebook = ttk.Notebook(parent)
        notebook.pack(fill="both", expand=True)

        self.tab_primeros = self._make_tab(notebook, "Primeros 20")
        self.tab_ultimos  = self._make_tab(notebook, "Últimos 20")
        self.tab_log      = self._make_tab(notebook, "Log")
        self.tab_grafica  = self._make_tab(notebook, "Visualización")

        notebook.add(self.tab_primeros, text=" Primeros 20 ")
        notebook.add(self.tab_ultimos,  text=" Últimos 20 ")
        notebook.add(self.tab_log,      text=" Log ")
        notebook.add(self.tab_grafica,  text=" 📊 Visualización ")

        self.txt_primeros = self._make_text(self.tab_primeros)
        self.txt_ultimos  = self._make_text(self.tab_ultimos)
        self.txt_log      = self._make_text(self.tab_log)
        
        self._build_tab_grafica(self.tab_grafica)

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

    def _build_tab_grafica(self, parent):
        ctrl_frame = tk.Frame(parent, bg="#1e1e2e")
        ctrl_frame.pack(fill="x", pady=4)

        tk.Label(ctrl_frame, text="Velocidad (ms):", bg="#1e1e2e", fg="#cdd6f4").pack(side="left", padx=5)
        self.slide_velocidad = tk.Scale(ctrl_frame, from_=1, to=300, orient="horizontal", 
                                        bg="#1e1e2e", fg="#cdd6f4", highlightthickness=0, troughcolor="#313244")
        self.slide_velocidad.set(30)
        self.slide_velocidad.pack(side="left", padx=5)

        self.btn_simular = ttk.Button(ctrl_frame, text="⚡ Simular Algoritmo", command=self._simular_grafico)
        self.btn_simular.pack(side="left", padx=15)
        
        self.lbl_info_grafico = tk.Label(ctrl_frame, text="Muestra: Escala controlada.", 
                                         bg="#1e1e2e", fg="#fab387", font=("Courier New", 9, "italic"))
        self.lbl_info_grafico.pack(side="right", padx=10)

        canvas_frame = tk.Frame(parent, bg="#181825")
        canvas_frame.pack(fill="both", expand=True, pady=4)
        
        self.canvas = tk.Canvas(canvas_frame, bg="#181825", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=10, pady=10)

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
        
        self.datos_graficos = datos[:35]
        self._dibujar_barras()

    def _ordenar(self, fn, text_nombre):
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
        self.algoritmo_usado = text_nombre
        self.lbl_tiempo.config(text=f"Tiempo: {ms:.2f} ms")
        self.lbl_algo_usado.config(text=f"Algoritmo: {text_nombre}")
        self._log(f"✔ Ordenado con {text_nombre} en {ms:.2f} ms")
        self._mostrar_listas(resultado)
        
        self.tabla_hash = TablaHash()
        self.tabla_hash.construir_desde_lista(resultado)
        return resultado, ms

    def _ordenar_interno(self):
        text_nombre = self.var_algo.get()
        fn = ALGORITMOS_INTERNOS[text_nombre]
        self._ordenar(fn, text_nombre)

    def _ordenar_externo(self):
        text_nombre = self.var_ext.get()
        fn = ALGORITMOS_EXTERNOS[text_nombre]
        self._ordenar(fn, text_nombre)

    def _buscar(self):
        print("Buscando")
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
        else:
            if self.tabla_hash is None:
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

    # ─── RECONSTRUCTOR DE ANIMACIONES DINÁMICAS ────────────────

    def _dibujar_barras(self, indices_activos=None):
        if indices_activos is None:
            indices_activos = []
            
        self.canvas.delete("all")
        c_width = self.canvas.winfo_width()
        c_height = self.canvas.winfo_height()
        
        if c_width <= 10: c_width = 630
        if c_height <= 10: c_height = 360

        n = len(self.datos_graficos)
        if n == 0:
            self.canvas.create_text(c_width // 2, c_height // 2, text="Carga un archivo para habilitar el motor gráfico.", 
                                    fill="#6c7086", font=("Courier New", 11))
            return

        anchura_barra = c_width / n
        max_val = max(self.datos_graficos) if max(self.datos_graficos) != 0 else 1

        for i, val in enumerate(self.datos_graficos):
            x0 = i * anchura_barra
            y0 = c_height - (val / max_val * (c_height - 40))
            x1 = (i + 1) * anchura_barra - 2
            y1 = c_height

            color = "#89b4fa"  # Azul base
            if i in indices_activos:
                color = "#f38ba8"  # Rojo/Rosa brillante para marcas de cambio/pivotes

            self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="")
            
            if n <= 35:
                self.canvas.create_text(x0 + (anchura_barra / 2), y0 - 12, text=str(val), 
                                        fill="#cdd6f4", font=("Courier New", 8))

    def _esperar_y_actualizar(self, indices):
        self._dibujar_barras(indices_activos=indices)
        delay = self.slide_velocidad.get() / 1000
        time.sleep(delay)
        self.update()

    def _simular_grafico(self):
        if not self.datos_originales:
            messagebox.showwarning("Aviso", "Primero debes cargar un archivo con datos.")
            return
        if self.corriendo_animacion:
            return

        self.corriendo_animacion = True
        self.btn_simular.config(state="disabled")
        
        self.datos_graficos = self.datos_originales[:30]
        asc = self.var_orden.get() == "Ascendente"
        
        if self.var_origen_grafico.get() == "Interno":
            algoritmo = self.var_algo.get()
        else:
            algoritmo = self.var_ext.get()

        self._log(f"📊 Ejecutando simulación visual interactiva para: {algoritmo}...")

        if algoritmo in ("Burbuja", "Mezcla Directa"):
            n = len(self.datos_graficos)
            for i in range(n):
                for j in range(0, n - i - 1):
                    if (asc and self.datos_graficos[j] > self.datos_graficos[j + 1]) or \
                       (not asc and self.datos_graficos[j] < self.datos_graficos[j + 1]):
                        self.datos_graficos[j], self.datos_graficos[j + 1] = self.datos_graficos[j + 1], self.datos_graficos[j]
                        self._esperar_y_actualizar([j, j + 1])

        elif algoritmo in ("Inserción", "Intercalación"):
            for i in range(1, len(self.datos_graficos)):
                clave = self.datos_graficos[i]
                j = i - 1
                while j >= 0 and ((asc and self.datos_graficos[j] > clave) or (not asc and self.datos_graficos[j] < clave)):
                    self.datos_graficos[j + 1] = self.datos_graficos[j]
                    j -= 1
                    self._esperar_y_actualizar([j + 1, i])
                self.datos_graficos[j + 1] = clave
                self._esperar_y_actualizar([j + 1])

        elif algoritmo == "Selección":
            n = len(self.datos_graficos)
            for i in range(n):
                idx_m = i
                for j in range(i + 1, n):
                    if (asc and self.datos_graficos[j] < self.datos_graficos[idx_m]) or \
                       (not asc and self.datos_graficos[j] > self.datos_graficos[idx_m]):
                        idx_m = j
                    self._esperar_y_actualizar([j, idx_m])
                self.datos_graficos[i], self.datos_graficos[idx_m] = self.datos_graficos[idx_m], self.datos_graficos[i]
                self._esperar_y_actualizar([i, idx_m])

        elif algoritmo == "Shell Sort":
            n = len(self.datos_graficos)
            gap = n // 2
            while gap > 0:
                for i in range(gap, n):
                    temp = self.datos_graficos[i]
                    j = i
                    while j >= gap and ((asc and self.datos_graficos[j - gap] > temp) or (not asc and self.datos_graficos[j - gap] < temp)):
                        self.datos_graficos[j] = self.datos_graficos[j - gap]
                        j -= gap
                        self._esperar_y_actualizar([j, j + gap])
                    self.datos_graficos[j] = temp
                    self._esperar_y_actualizar([j])
                gap //= 2

        elif algoritmo == "Quick Sort":
            def _quick_sim(low, high):
                if low < high:
                    p_idx = _partition_sim(low, high)
                    _quick_sim(low, p_idx - 1)
                    _quick_sim(p_idx + 1, high)

            def _partition_sim(low, high):
                pivote = self.datos_graficos[high]
                i = low - 1
                for j in range(low, high):
                    if (asc and self.datos_graficos[j] <= pivote) or (not asc and self.datos_graficos[j] >= pivote):
                        i += 1
                        self.datos_graficos[i], self.datos_graficos[j] = self.datos_graficos[j], self.datos_graficos[i]
                        self._esperar_y_actualizar([i, j, high])
                self.datos_graficos[i + 1], self.datos_graficos[high] = self.datos_graficos[high], self.datos_graficos[i + 1]
                self._esperar_y_actualizar([i + 1, high])
                return i + 1

            _quick_sim(0, len(self.datos_graficos) - 1)

        elif algoritmo in ("Mezcla Equilibrada", "Heap Sort", "Radix Sort"):
            n = len(self.datos_graficos)
            for i in range(1, n):
                val = self.datos_graficos[i]
                j = i
                while j > 0 and ((asc and self.datos_graficos[j - 1] > val) or (not asc and self.datos_graficos[j - 1] < val)):
                    self.datos_graficos[j] = self.datos_graficos[j - 1]
                    j -= 1
                    self._esperar_y_actualizar([j, i])
                self.datos_graficos[j] = val
                self._esperar_y_actualizar([j])

        self._dibujar_barras()
        self._log(f"✔ Simulación gráfica de '{algoritmo}' finalizada con éxito.")
        self.corriendo_animacion = False
        self.btn_simular.config(state="normal")


# ─────────────────────────────────────────
if __name__ == "__main__":
    app = App()
    app.after(200, lambda: app._dibujar_barras())
    app.mainloop()