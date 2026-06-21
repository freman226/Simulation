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
    Serie de Tiempo de números pseudoaleatorios usando tk.Canvas nativo.
    """
    def __init__(self, parent):
        super().__init__(parent, bg=styles.BG_CARD, padx=6, pady=6)
        self.numbers = []

        self.canvas = tk.Canvas(
            self,
            width=380,
            height=180,
            bg=styles.BG_SIDEBAR,
            highlightthickness=1,
            highlightbackground=styles.BORDER_COLOR,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.draw_empty()

    def update_data(self, numbers):
        self.numbers = numbers
        self.redraw()

    def draw_empty(self):
        self.canvas.delete("all")
        w = int(self.canvas.cget("width"))
        h = int(self.canvas.cget("height"))
        self.canvas.create_text(
            w // 2, h // 2,
            text="Sin datos. Presiona 'Generar'\npara ver la gráfica.",
            fill=styles.FG_TEXT,
            font=styles.FONT_BODY,
            justify="center",
        )

    def redraw(self):
        if not self.numbers:
            self.draw_empty()
            return

        self.canvas.delete("all")

        w = self.canvas.winfo_width() or int(self.canvas.cget("width"))
        h = self.canvas.winfo_height() or int(self.canvas.cget("height"))
        margin = 36
        plot_w = w - 2 * margin
        plot_h = h - 2 * margin

        # Border rect
        self.canvas.create_rectangle(
            margin, margin, margin + plot_w, margin + plot_h,
            outline=styles.BORDER_COLOR, width=1,
        )

        # Y grid + labels
        for tick in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
            y = margin + plot_h - tick * plot_h
            self.canvas.create_line(
                margin, y, margin + plot_w, y,
                fill=styles.BORDER_COLOR, dash=(2, 4),
            )
            self.canvas.create_text(
                margin - 12, y,
                text=f"{tick:.1f}",
                fill=styles.FG_TEXT,
                font=styles.FONT_CAPTION,
            )

        # Title
        self.canvas.create_text(
            w // 2, margin - 14,
            text="Serie de Tiempo (Secuencia rᵢ)",
            fill=styles.FG_TITLE,
            font=styles.FONT_BODY,
        )

        n = len(self.numbers)

        # X-axis iteration labels
        ticks_count = min(n, 10)
        step = max(1, n // ticks_count)
        for i in range(0, n, step):
            pct = i / (n - 1) if n > 1 else 0.5
            x = margin + pct * plot_w
            self.canvas.create_text(
                x, margin + plot_h + 12,
                text=str(i + 1),
                fill=styles.FG_TEXT,
                font=styles.FONT_CAPTION,
            )

        # Lines
        coords = []
        for i, r in enumerate(self.numbers):
            pct = i / (n - 1) if n > 1 else 0.5
            coords.append(margin + pct * plot_w)
            coords.append(margin + plot_h - r * plot_h)

        if len(coords) >= 4:
            self.canvas.create_line(coords, fill="#61afef", width=2, joinstyle="round")

        # Dots on top
        for i, r in enumerate(self.numbers):
            pct = i / (n - 1) if n > 1 else 0.5
            cx = margin + pct * plot_w
            cy = margin + plot_h - r * plot_h
            self.canvas.create_oval(
                cx - 3, cy - 3, cx + 3, cy + 3,
                fill=styles.ACCENT_LIGHT,
                outline="#ffffff",
                width=0.5,
            )


class TabbedRightPanel(tk.Frame):
    """
    Contenedor para la parte derecha inferior que permite alternar entre
    la Visualización de Distribuciones y el Panel de Pruebas Estadísticas.
    """
    def __init__(self, parent):
        super().__init__(parent, bg=styles.BG_MAIN)

        # Lazy import to avoid circular dependency with distribution_panel
        from gui.distribution_panel import DistributionPanel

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
            command=lambda: self.show_tab("plot"),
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
            command=lambda: self.show_tab("tests"),
        )
        self.btn_tests.pack(side=tk.LEFT)

        # Contenedor para el contenido activo
        self.content_frame = tk.Frame(self, bg=styles.BG_MAIN)
        self.content_frame.pack(fill=tk.BOTH, expand=True)

        # Instanciar paneles
        self.dist_panel = DistributionPanel(self.content_frame)
        self.tests_panel = TestsPanel(self.content_frame)

        # Mostrar por defecto el de distribuciones
        self.current_tab = "plot"
        self.dist_panel.pack(fill=tk.BOTH, expand=True)

    def show_tab(self, tab_name):
        if self.current_tab == tab_name:
            return

        if tab_name == "plot":
            self.tests_panel.pack_forget()
            self.dist_panel.pack(fill=tk.BOTH, expand=True)
            self.btn_plot.configure(bg=styles.ACCENT_NAV, fg=styles.FG_TITLE)
            self.btn_tests.configure(bg=styles.BG_SIDEBAR, fg=styles.FG_TEXT)
        else:
            self.dist_panel.pack_forget()
            self.tests_panel.pack(fill=tk.BOTH, expand=True)
            self.btn_tests.configure(bg=styles.ACCENT_NAV, fg=styles.FG_TITLE)
            self.btn_plot.configure(bg=styles.BG_SIDEBAR, fg=styles.FG_TEXT)

        self.current_tab = tab_name

    def update_data(self, numbers):
        self.dist_panel.update_data(numbers)
        self.tests_panel.set_numbers(numbers)
