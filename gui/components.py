import tkinter as tk
from tkinter import ttk, messagebox
import gui.styles as styles
from .tests_panel import TestsPanel

class Sidebar(tk.Frame):
    """
    Barra lateral izquierda para navegar entre los algoritmos disponibles.
    """
    def __init__(self, parent, algorithms, on_select_callback):
        super().__init__(parent, bg=styles.BG_SIDEBAR, width=220)
        self.pack_propagate(False)
        self.algorithms = algorithms
        self.on_select = on_select_callback
        self.buttons = {}
        
        # Título del Panel
        lbl_brand = tk.Label(
            self, 
            text="SimulaRand", 
            font=(styles.FONT_FAMILY, 18, "bold"), 
            bg=styles.BG_SIDEBAR, 
            fg=styles.ACC_LIGHT if hasattr(styles, 'ACC_LIGHT') else styles.ACC_LIGHT if 'ACC_LIGHT' in dir(styles) else "#4db6ac",
            pady=20
        )
        # Fallback de color si no está definido en styles
        accent_color_label = getattr(styles, 'ACCENT_LIGHT', "#4db6ac")
        lbl_brand.configure(fg=accent_color_label)
        lbl_brand.pack(fill=tk.X)
        
        # Subtítulo
        lbl_sub = tk.Label(
            self,
            text="ALGORITMOS",
            font=(styles.FONT_FAMILY, 9, "bold"),
            bg=styles.BG_SIDEBAR,
            fg=styles.FG_TEXT,
            anchor="w",
            padx=15,
            pady=10
        )
        lbl_sub.pack(fill=tk.X)
        
        # Generar botones de algoritmos
        for algo_cls in self.algorithms:
            self._create_button(algo_cls)
            
    def _create_button(self, algo_cls):
        btn = tk.Button(
            self,
            text=algo_cls.name,
            font=styles.FONT_BODY,
            bg=styles.BG_SIDEBAR,
            fg=styles.FG_TEXT,
            activebackground=styles.ACCENT_NAV,
            activeforeground=styles.FG_TITLE,
            bd=0,
            relief="flat",
            anchor="w",
            padx=20,
            pady=12,
            cursor="hand2"
        )
        btn.pack(fill=tk.X, pady=2)
        
        # Eventos Hover y Click
        btn.bind("<Enter>", lambda e: self._on_hover(btn, True))
        btn.bind("<Leave>", lambda e: self._on_hover(btn, False))
        btn.bind("<Button-1>", lambda e: self.select_algorithm(algo_cls))
        
        self.buttons[algo_cls.name] = btn

    def _on_hover(self, btn, is_hover):
        # Evitar cambiar color del botón activo
        if btn.cget("bg") != styles.ACCENT_NAV:
            btn.configure(bg=styles.ACCENT_NAV if is_hover else styles.BG_SIDEBAR)

    def select_algorithm(self, algo_cls):
        # Desactivar todos los botones
        for name, btn in self.buttons.items():
            btn.configure(bg=styles.BG_SIDEBAR, fg=styles.FG_TEXT)
            
        # Activar el seleccionado
        selected_btn = self.buttons[algo_cls.name]
        selected_btn.configure(bg=styles.ACCENT_NAV, fg=styles.FG_TITLE)
        
        # Invocar callback
        self.on_select(algo_cls)


class DynamicForm(tk.Frame):
    """
    Formulario dinámico que genera campos de entrada basados en la configuración del algoritmo.
    """
    def __init__(self, parent, inputs_config):
        super().__init__(parent, bg=styles.BG_CARD, padx=15, pady=15)
        self.inputs_config = inputs_config
        self.entries = {}
        
        # Crear los widgets correspondientes de forma alineada en cuadrícula
        for i, field in enumerate(inputs_config):
            lbl = tk.Label(
                self, 
                text=field["label"] + ":", 
                font=styles.FONT_BODY, 
                bg=styles.BG_CARD, 
                fg=styles.FG_TEXT,
                anchor="w"
            )
            lbl.grid(row=i, column=0, sticky="w", pady=6, padx=5)
            
            entry = tk.Entry(
                self,
                font=styles.FONT_BODY,
                bg=styles.BG_INPUT,
                fg=styles.FG_TITLE,
                insertbackground=styles.FG_TITLE,  # Cursor blanco en tema oscuro
                bd=1,
                relief="flat",
                justify="center",
                width=18
            )
            entry.insert(0, field["default"])
            entry.grid(row=i, column=1, sticky="w", pady=6, padx=5)
            
            self.entries[field["name"]] = entry
            
    def get_values(self):
        """
        Lee, valida y retorna los valores en un diccionario.
        Retorna None si falla alguna validación.
        """
        values = {}
        for field in self.inputs_config:
            name = field["name"]
            label = field["label"]
            val_str = self.entries[name].get().strip()
            
            if not val_str:
                messagebox.showerror("Error de Validación", f"El campo '{label}' no puede estar vacío.")
                return None
                
            if field["type"] == "int":
                if not val_str.isdigit():
                    messagebox.showerror("Error de Validación", f"El campo '{label}' debe ser un número entero positivo.")
                    return None
                values[name] = int(val_str)
            elif field["type"] == "float":
                try:
                    values[name] = float(val_str)
                except ValueError:
                    messagebox.showerror("Error de Validación", f"El campo '{label}' debe ser un número decimal.")
                    return None
            else:
                values[name] = val_str
                
        return values


class TreeviewTable(tk.Frame):
    """
    Tabla de datos estilizada con soporte para columnas dinámicas y scrollbar.
    """
    def __init__(self, parent):
        super().__init__(parent, bg=styles.BG_MAIN)
        self.tree = None
        self.scrollbar = None
        
    def setup_columns(self, columns_config):
        """
        Inicializa las columnas del Treeview.
        columns_config: lista de tuplas (id, etiqueta)
        """
        # Eliminar si ya existía
        if self.tree:
            self.tree.destroy()
        if self.scrollbar:
            self.scrollbar.destroy()
            
        col_ids = [col[0] for col in columns_config]
        
        # Crear Treeview
        self.tree = ttk.Treeview(self, columns=col_ids, show="headings", selectmode="browse")
        
        # Configurar cabeceras y anchos por defecto
        for col_id, col_label in columns_config:
            self.tree.heading(col_id, text=col_label, anchor="center")
            # Ajustar la columna iteración a ser más delgada
            if col_id in ["iter"]:
                self.tree.column(col_id, width=80, anchor="center", stretch=False)
            elif col_id in ["ri"]:
                self.tree.column(col_id, width=120, anchor="center", stretch=False)
            else:
                self.tree.column(col_id, width=130, anchor="center")
                
        # Scrollbar vertical
        self.scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.scrollbar.set)
        
        # Posicionamiento
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def clear(self):
        if self.tree:
            for item in self.tree.get_children():
                self.tree.delete(item)
                
    def populate(self, rows_data, columns_config):
        """
        Carga las filas en la tabla.
        rows_data: lista de dicts mapeando col_id -> valor
        """
        self.clear()
        col_ids = [col[0] for col in columns_config]
        
        for row in rows_data:
            values = [row.get(col_id, "") for col_id in col_ids]
            # Si contiene advertencia/degenaración, la mostramos resaltada o con texto completo
            self.tree.insert("", tk.END, values=values)


class CanvasPlotter(tk.Frame):
    """
    Visualizador de números pseudoaleatorios usando tk.Canvas nativo.
    Dibuja Gráfico de Dispersión (2D) o Gráfico de Línea Secuencial (1D).
    """
    def __init__(self, parent):
        super().__init__(parent, bg=styles.BG_CARD, padx=10, pady=10)
        self.numbers = []
        self.current_mode = "2d" # "2d" (Dispersión) o "1d" (Secuencia)
        
        # Controles superiores de la pestaña del gráfico
        ctrl_frame = tk.Frame(self, bg=styles.BG_CARD)
        ctrl_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.btn_2d = tk.Button(
            ctrl_frame,
            text="Dispersión 2D (rᵢ vs rᵢ₊₁)",
            font=styles.FONT_CAPTION,
            bg=styles.ACCENT_NAV,
            fg=styles.FG_TITLE,
            activebackground=styles.ACCENT_NAV,
            activeforeground=styles.FG_TITLE,
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2"
        )
        self.btn_2d.pack(side=tk.LEFT, padx=2)
        self.btn_2d.bind("<Button-1>", lambda e: self.set_mode("2d"))
        
        self.btn_1d = tk.Button(
            ctrl_frame,
            text="Serie de Tiempo (i vs r₁)",
            font=styles.FONT_CAPTION,
            bg=styles.BG_SIDEBAR,
            fg=styles.FG_TEXT,
            activebackground=styles.ACCENT_NAV,
            activeforeground=styles.FG_TITLE,
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2"
        )
        self.btn_1d.pack(side=tk.LEFT, padx=2)
        self.btn_1d.bind("<Button-1>", lambda e: self.set_mode("1d"))
        
        # El Canvas
        self.canvas = tk.Canvas(
            self, 
            width=380, 
            height=280, 
            bg=styles.BG_SIDEBAR, 
            highlightthickness=1,
            highlightbackground=styles.BORDER_COLOR
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Dibujar plantilla de gráfico vacío inicialmente
        self.draw_empty()

    def set_mode(self, mode):
        self.current_mode = mode
        if mode == "2d":
            self.btn_2d.configure(bg=styles.ACCENT_NAV, fg=styles.FG_TITLE)
            self.btn_1d.configure(bg=styles.BG_SIDEBAR, fg=styles.FG_TEXT)
        else:
            self.btn_2d.configure(bg=styles.BG_SIDEBAR, fg=styles.FG_TEXT)
            self.btn_1d.configure(bg=styles.ACCENT_NAV, fg=styles.FG_TITLE)
            
        self.redraw()
        
    def update_data(self, numbers):
        self.numbers = numbers
        self.redraw()
        
    def draw_empty(self):
        self.canvas.delete("all")
        # Mostrar mensaje de bienvenida
        self.canvas.create_text(
            190, 140,
            text="Sin datos. Presiona 'Generar'\npara ver la gráfica.",
            fill=styles.FG_TEXT,
            font=styles.FONT_BODY,
            justify="center"
        )
        
    def redraw(self):
        if not self.numbers:
            self.draw_empty()
            return
            
        self.canvas.delete("all")
        
        # Dimensiones y márgenes
        w = int(self.canvas.cget("width"))
        h = int(self.canvas.cget("height"))
        margin = 40
        plot_w = w - 2 * margin
        plot_h = h - 2 * margin
        
        # Dibujar cuadrícula y ejes
        self.canvas.create_rectangle(
            margin, margin, margin + plot_w, margin + plot_h,
            outline=styles.BORDER_COLOR, width=1
        )
        
        # Líneas de cuadrícula e indicadores
        for ticks in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]:
            # Eje Y (Valores de 0 a 1)
            y_coord = margin + plot_h - (ticks * plot_h)
            self.canvas.create_line(
                margin, y_coord, margin + plot_w, y_coord,
                fill=styles.BORDER_COLOR, dash=(2, 4)
            )
            self.canvas.create_text(
                margin - 15, y_coord,
                text=f"{ticks:.1f}",
                fill=styles.FG_TEXT,
                font=styles.FONT_CAPTION
            )
            
            # Eje X en modo 2D (Valores de 0 a 1)
            if self.current_mode == "2d":
                x_coord = margin + (ticks * plot_w)
                self.canvas.create_line(
                    x_coord, margin, x_coord, margin + plot_h,
                    fill=styles.BORDER_COLOR, dash=(2, 4)
                )
                self.canvas.create_text(
                    x_coord, margin + plot_h + 12,
                    text=f"{ticks:.1f}",
                    fill=styles.FG_TEXT,
                    font=styles.FONT_CAPTION
                )

        if self.current_mode == "2d":
            # Gráfico de dispersión 2D: (r_i, r_i+1)
            self.canvas.create_text(
                w // 2, margin - 15,
                text="Gráfico de Dispersión (rᵢ vs rᵢ₊₁)",
                fill=styles.FG_TITLE,
                font=styles.FONT_BODY
            )
            
            if len(self.numbers) < 2:
                self.canvas.create_text(
                    190, 140,
                    text="Se requieren al menos 2 números\npara el gráfico de dispersión.",
                    fill=styles.FG_TEXT,
                    font=styles.FONT_CAPTION,
                    justify="center"
                )
                return
                
            for i in range(len(self.numbers) - 1):
                rx = self.numbers[i]
                ry = self.numbers[i + 1]
                
                cx = margin + (rx * plot_w)
                cy = margin + plot_h - (ry * plot_h)
                
                # Círculo relleno de teal
                self.canvas.create_oval(
                    cx - 4, cy - 4, cx + 4, cy + 4,
                    fill=getattr(styles, 'ACCENT_LIGHT', "#4db6ac"),
                    outline="#ffffff",
                    width=0.5
                )
        else:
            # Gráfico de línea temporal: i vs r_i
            self.canvas.create_text(
                w // 2, margin - 15,
                text="Serie de Tiempo (Secuencia rᵢ)",
                fill=styles.FG_TITLE,
                font=styles.FONT_BODY
            )
            
            n = len(self.numbers)
            prev_cx, prev_cy = None, None
            
            # Dibujar etiquetas del eje X (Iteraciones)
            ticks_count = min(n, 10)
            step = max(1, n // ticks_count)
            for i in range(0, n, step):
                pct = i / (n - 1) if n > 1 else 0.5
                x_coord = margin + (pct * plot_w)
                self.canvas.create_text(
                    x_coord, margin + plot_h + 12,
                    text=str(i + 1),
                    fill=styles.FG_TEXT,
                    font=styles.FONT_CAPTION
                )
            
            # Dibujar las líneas y puntos
            for i, r in enumerate(self.numbers):
                pct = i / (n - 1) if n > 1 else 0.5
                cx = margin + (pct * plot_w)
                cy = margin + plot_h - (r * plot_h)
                
                if prev_cx is not None:
                    # Conectar con una hermosa línea azul/celeste
                    self.canvas.create_line(
                        prev_cx, prev_cy, cx, cy,
                        fill="#61afef",
                        width=2
                    )
                    
                prev_cx, prev_cy = cx, cy
                
            # Volver a dibujar los círculos arriba de las líneas
            for i, r in enumerate(self.numbers):
                pct = i / (n - 1) if n > 1 else 0.5
                cx = margin + (pct * plot_w)
                cy = margin + plot_h - (r * plot_h)
                
                self.canvas.create_oval(
                    cx - 3, cy - 3, cx + 3, cy + 3,
                    fill=getattr(styles, 'ACCENT_LIGHT', "#4db6ac"),
                    outline="#ffffff",
                    width=0.5
                )


class TabbedRightPanel(tk.Frame):
    """
    Contenedor para la parte derecha inferior que permite alternar entre
    la Visualización Gráfica y el Panel de Pruebas Estadísticas.
    """
    def __init__(self, parent):
        super().__init__(parent, bg=styles.BG_MAIN)
        
        # 1. Botones de Pestañas
        self.tabs_frame = tk.Frame(self, bg=styles.BG_MAIN)
        self.tabs_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.btn_plot = tk.Button(
            self.tabs_frame,
            text="📊 Graficar Secuencia",
            font=styles.FONT_BUTTON,
            bg=styles.ACCENT_NAV,
            fg=styles.FG_TITLE,
            activebackground=styles.ACCENT_NAV,
            activeforeground=styles.FG_TITLE,
            bd=0,
            padx=15,
            pady=6,
            cursor="hand2",
            command=lambda: self.show_tab("plot")
        )
        self.btn_plot.pack(side=tk.LEFT, padx=(0, 5))
        
        self.btn_tests = tk.Button(
            self.tabs_frame,
            text="🧪 Pruebas Estadísticas",
            font=styles.FONT_BUTTON,
            bg=styles.BG_SIDEBAR,
            fg=styles.FG_TEXT,
            activebackground=styles.ACCENT_NAV,
            activeforeground=styles.FG_TITLE,
            bd=0,
            padx=15,
            pady=6,
            cursor="hand2",
            command=lambda: self.show_tab("tests")
        )
        self.btn_tests.pack(side=tk.LEFT)
        
        # Contenedor para el contenido activo
        self.content_frame = tk.Frame(self, bg=styles.BG_MAIN)
        self.content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Instanciar paneles
        self.plotter = CanvasPlotter(self.content_frame)
        self.tests_panel = TestsPanel(self.content_frame)
        
        # Mostrar por defecto el de gráficos
        self.current_tab = "plot"
        self.plotter.pack(fill=tk.BOTH, expand=True)
        
    def show_tab(self, tab_name):
        if self.current_tab == tab_name:
            return
            
        if tab_name == "plot":
            self.tests_panel.pack_forget()
            self.plotter.pack(fill=tk.BOTH, expand=True)
            self.btn_plot.configure(bg=styles.ACCENT_NAV, fg=styles.FG_TITLE)
            self.btn_tests.configure(bg=styles.BG_SIDEBAR, fg=styles.FG_TEXT)
        else:
            self.plotter.pack_forget()
            self.tests_panel.pack(fill=tk.BOTH, expand=True)
            self.btn_tests.configure(bg=styles.ACCENT_NAV, fg=styles.FG_TITLE)
            self.btn_plot.configure(bg=styles.BG_SIDEBAR, fg=styles.FG_TEXT)
            
        self.current_tab = tab_name
        
    def update_data(self, numbers):
        # Propagar números a los dos paneles
        self.plotter.update_data(numbers)
        self.tests_panel.set_numbers(numbers)
