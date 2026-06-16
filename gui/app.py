import tkinter as tk
from tkinter import messagebox
from .components import Sidebar, DynamicForm, TreeviewTable, CanvasPlotter
import gui.styles as styles
from algorithms import ALGORITHMS

class RandomGenApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SimulaRand - Laboratorio de Números Pseudoaleatorios")
        self.root.geometry("1100x680")
        self.root.configure(bg=styles.BG_MAIN)
        self.root.minsize(980, 580)
        
        # Aplicar el tema global ttk
        styles.apply_theme(self.root)
        
        # Variable para almacenar el algoritmo seleccionado
        self.current_algo_cls = None
        self.current_form = None
        
        self.setup_layout()
        
        # Seleccionar por defecto el primer algoritmo
        if ALGORITHMS:
            self.sidebar.select_algorithm(ALGORITHMS[0])

    def setup_layout(self):
        # 1. Barra Lateral (Izquierda)
        self.sidebar = Sidebar(self.root, ALGORITHMS, self.on_algorithm_changed)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        
        # Separador vertical
        sep = tk.Frame(self.root, width=1, bg=styles.BORDER_COLOR)
        sep.pack(side=tk.LEFT, fill=tk.Y)
        
        # 2. Contenedor Principal (Derecha)
        self.main_content = tk.Frame(self.root, bg=styles.BG_MAIN, padx=20, pady=15)
        self.main_content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 2.1 Cabecera (Nombre y Descripción)
        self.header_frame = tk.Frame(self.main_content, bg=styles.BG_MAIN)
        self.header_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.lbl_algo_title = tk.Label(
            self.header_frame,
            text="Selecciona un algoritmo",
            font=styles.FONT_TITLE,
            bg=styles.BG_MAIN,
            fg=styles.FG_TITLE,
            anchor="w"
        )
        self.lbl_algo_title.pack(fill=tk.X)
        
        self.lbl_algo_desc = tk.Label(
            self.header_frame,
            text="",
            font=styles.FONT_BODY,
            bg=styles.BG_MAIN,
            fg=styles.FG_TEXT,
            anchor="w",
            justify="left",
            wraplength=750,
            pady=5
        )
        self.lbl_algo_desc.pack(fill=tk.X)
        
        # 2.2 Panel Central (Entrada de Parámetros y Botón de Generar)
        self.middle_frame = tk.Frame(self.main_content, bg=styles.BG_MAIN)
        self.middle_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Contenedor del Formulario (Tarjeta)
        self.form_card = tk.Frame(
            self.middle_frame, 
            bg=styles.BG_CARD, 
            highlightthickness=1, 
            highlightbackground=styles.BORDER_COLOR
        )
        self.form_card.pack(side=tk.LEFT, fill=tk.Y, expand=True)
        
        # Botón Generar al lado del formulario
        btn_frame = tk.Frame(self.middle_frame, bg=styles.BG_MAIN, padx=20)
        btn_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.btn_generate = tk.Button(
            btn_frame,
            text="Generar Secuencia",
            font=styles.FONT_BUTTON,
            bg=styles.ACCENT_COLOR,
            fg="#ffffff",
            activebackground=styles.ACCENT_LIGHT,
            activeforeground="#ffffff",
            bd=0,
            relief="flat",
            padx=25,
            pady=12,
            cursor="hand2",
            command=self.run_generation
        )
        self.btn_generate.pack(anchor="center", expand=True)
        
        # Efectos Hover en el botón generar
        self.btn_generate.bind("<Enter>", lambda e: self.btn_generate.configure(bg=styles.ACCENT_LIGHT))
        self.btn_generate.bind("<Leave>", lambda e: self.btn_generate.configure(bg=styles.ACCENT_COLOR))
        
        # 2.3 Panel Inferior (Resultados y Gráficos)
        self.bottom_frame = tk.Frame(self.main_content, bg=styles.BG_MAIN)
        self.bottom_frame.pack(fill=tk.BOTH, expand=True)
        
        # Panel Izquierdo: Tabla
        table_container = tk.LabelFrame(
            self.bottom_frame, 
            text=" Tabla de Iteraciones ", 
            font=styles.FONT_SUBTITLE,
            bg=styles.BG_MAIN,
            fg=styles.FG_TITLE,
            padx=5,
            pady=5,
            bd=1,
            relief="groove"
        )
        table_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.table = TreeviewTable(table_container)
        self.table.pack(fill=tk.BOTH, expand=True)
        
        # Panel Derecho: Gráfico
        chart_container = tk.LabelFrame(
            self.bottom_frame,
            text=" Visualización de Distribución ",
            font=styles.FONT_SUBTITLE,
            bg=styles.BG_MAIN,
            fg=styles.FG_TITLE,
            padx=5,
            pady=5,
            bd=1,
            relief="groove"
        )
        chart_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.plotter = CanvasPlotter(chart_container)
        self.plotter.pack(fill=tk.BOTH, expand=True)

    def on_algorithm_changed(self, algo_cls):
        self.current_algo_cls = algo_cls
        
        # 1. Actualizar títulos
        self.lbl_algo_title.configure(text=algo_cls.name)
        self.lbl_algo_desc.configure(text=algo_cls.description)
        
        # 2. Reconstruir Formulario Dinámico
        if self.current_form:
            self.current_form.destroy()
            
        self.current_form = DynamicForm(self.form_card, algo_cls.inputs)
        self.current_form.pack(fill=tk.BOTH, expand=True)
        
        # 3. Configurar Columnas de la Tabla
        self.table.setup_columns(algo_cls.columns)
        self.table.clear()
        
        # 4. Limpiar Gráfico
        self.plotter.update_data([])

    def run_generation(self):
        if not self.current_form or not self.current_algo_cls:
            return
            
        # Obtener valores validados
        params = self.current_form.get_values()
        if params is None:
            return # Error ya manejado por el formulario
            
        # Instanciar generador y correr
        generator = self.current_algo_cls()
        success, rows, error_msg, numbers = generator.generate(params)
        
        if success:
            # Rellenar tabla
            self.table.populate(rows, self.current_algo_cls.columns)
            # Dibujar en Canvas
            self.plotter.update_data(numbers)
        else:
            messagebox.showerror("Error en Generación", error_msg or "Ocurrió un error inesperado al procesar la secuencia.")
