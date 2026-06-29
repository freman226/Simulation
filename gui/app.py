import tkinter as tk
from tkinter import messagebox
from .components import Sidebar, DynamicForm, TreeviewTable, TabbedRightPanel
import gui.styles as styles
from algorithms import ALGORITHMS

class RandomGenApp:
    def __init__(self, parent, on_back=None):
        self.parent = parent
        self.on_back = on_back

        # Contenedor propio de esta vista, para poder destruirla al volver al menú
        self.container = tk.Frame(parent, bg=styles.BG_MAIN)
        self.container.pack(fill=tk.BOTH, expand=True)

        # Variable para almacenar el algoritmo seleccionado
        self.current_algo_cls = None
        self.current_form = None

        self.setup_layout()

        # Seleccionar por defecto el primer algoritmo
        if ALGORITHMS:
            self.sidebar.select_algorithm(ALGORITHMS[0])

    def setup_layout(self):
        # 1. Barra Lateral (Izquierda)
        self.sidebar = Sidebar(self.container, ALGORITHMS, self.on_algorithm_changed)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)

        # Separador vertical
        sep = tk.Frame(self.container, width=1, bg=styles.BORDER_COLOR)
        sep.pack(side=tk.LEFT, fill=tk.Y)

        # 2. Contenedor Principal (Derecha)
        self.main_content = tk.Frame(self.container, bg=styles.BG_MAIN, padx=20, pady=15)
        self.main_content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 2.1 Cabecera (Nombre y Descripción)
        self.header_frame = tk.Frame(self.main_content, bg=styles.BG_MAIN)
        self.header_frame.pack(fill=tk.X, pady=(0, 15))

        # Botón Volver al menú principal
        if self.on_back is not None:
            self.btn_back = tk.Button(
                self.header_frame,
                text="← Volver al menú",
                font=styles.FONT_BUTTON,
                bg=styles.BG_CARD,
                fg=styles.FG_TEXT,
                activebackground=styles.ACCENT_NAV,
                activeforeground=styles.FG_TITLE,
                bd=0,
                relief="flat",
                padx=12,
                pady=6,
                cursor="hand2",
                command=self.on_back,
            )
            self.btn_back.pack(anchor="w", pady=(0, 10))
            self.btn_back.bind("<Enter>", lambda e: self.btn_back.configure(bg=styles.ACCENT_NAV, fg=styles.FG_TITLE))
            self.btn_back.bind("<Leave>", lambda e: self.btn_back.configure(bg=styles.BG_CARD, fg=styles.FG_TEXT))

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
        
        # Panel Derecho: Gráfico + Pruebas (Panel con pestañas)
        self.right_panel = TabbedRightPanel(self.bottom_frame)
        self.right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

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
        
        # 4. Limpiar gráfico y panel de pruebas
        self.right_panel.update_data([])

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
            # Actualizar gráfico y propagar números al panel de pruebas
            self.right_panel.update_data(numbers)
        else:
            messagebox.showerror("Error en Generación", error_msg or "Ocurrió un error inesperado al procesar la secuencia.")
