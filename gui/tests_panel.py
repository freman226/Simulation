import tkinter as tk
from tkinter import ttk, messagebox
import gui.styles as styles
from algorithms.stats_tests import (
    run_mean_test,
    run_variance_test,
    run_chi_square_test,
    run_ks_test
)

class TestsPanel(tk.Frame):
    """
    Panel de visualización de pruebas estadísticas.
    Muestra los resultados de las pruebas de Promedio, Varianza, Chi-cuadrada y K-S.
    """
    def __init__(self, parent):
        super().__init__(parent, bg=styles.BG_CARD, padx=12, pady=12)
        self.numbers = []
        
        # Variables de control
        self.alpha_var = tk.StringVar(value="5%")
        
        # Configuración del Grid principal del panel
        self.rowconfigure(1, weight=1) # Las tarjetas y tabla ocupan el resto del espacio
        self.columnconfigure(0, weight=1)
        
        self.setup_header()

        # Canvas scrollable para el cuerpo
        self._scroll_canvas = tk.Canvas(self, bg=styles.BG_CARD, highlightthickness=0)
        self._scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self._scroll_canvas.yview)
        self._scroll_canvas.configure(yscrollcommand=self._scrollbar.set)

        self._scroll_canvas.grid(row=1, column=0, sticky="nsew", pady=(10, 0))
        self._scrollbar.grid(row=1, column=1, sticky="ns", pady=(10, 0))

        self.body_container = tk.Frame(self._scroll_canvas, bg=styles.BG_CARD)
        self._window_id = self._scroll_canvas.create_window((0, 0), window=self.body_container, anchor="nw")

        self.body_container.bind("<Configure>", self._on_frame_configure)
        self._scroll_canvas.bind("<Configure>", self._on_canvas_configure)
        self._scroll_canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.body_container.bind("<MouseWheel>", self._on_mousewheel)

        self.columnconfigure(1, weight=0)

        self.show_empty_state()

    def setup_header(self):
        """Crea la barra superior con el selector de alfa y el botón de ejecutar."""
        header_frame = tk.Frame(self, bg=styles.BG_CARD)
        header_frame.grid(row=0, column=0, sticky="ew")
        
        # Etiqueta alfa
        lbl_alpha = tk.Label(
            header_frame,
            text="Significancia (α):",
            font=styles.FONT_BODY,
            bg=styles.BG_CARD,
            fg=styles.FG_TEXT
        )
        lbl_alpha.pack(side=tk.LEFT, padx=(0, 5))
        
        # Combobox alfa
        self.combo_alpha = ttk.Combobox(
            header_frame,
            values=["1%", "5%", "10%"],
            textvariable=self.alpha_var,
            width=6,
            state="readonly"
        )
        self.combo_alpha.pack(side=tk.LEFT, padx=(0, 15))
        
        # Botón Ejecutar
        self.btn_run = tk.Button(
            header_frame,
            text="🧪 Ejecutar Pruebas",
            font=styles.FONT_BUTTON,
            bg=styles.ACCENT_COLOR,
            fg="#ffffff",
            activebackground=styles.ACCENT_LIGHT,
            activeforeground="#ffffff",
            bd=0,
            relief="flat",
            padx=15,
            pady=6,
            cursor="hand2",
            command=self.run_tests
        )
        self.btn_run.pack(side=tk.LEFT)
        
        # Efecto Hover
        self.btn_run.bind("<Enter>", lambda e: self.btn_run.configure(bg=styles.ACCENT_LIGHT))
        self.btn_run.bind("<Leave>", lambda e: self.btn_run.configure(bg=styles.ACCENT_COLOR))

    def _on_frame_configure(self, event=None):
        self._scroll_canvas.configure(scrollregion=self._scroll_canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self._scroll_canvas.itemconfig(self._window_id, width=event.width)

    def _on_mousewheel(self, event):
        self._scroll_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def set_numbers(self, numbers):
        """Actualiza la lista de números disponibles y vuelve al estado vacío si es una lista nueva."""
        self.numbers = numbers
        self.show_empty_state()

    def show_empty_state(self):
        """Muestra un mensaje indicando que se deben ejecutar las pruebas."""
        for child in self.body_container.winfo_children():
            child.destroy()

        msg = "No hay pruebas calculadas.\nPresiona 'Ejecutar Pruebas' para iniciar."
        if not self.numbers:
            msg = "Sin datos generados.\nPrimero selecciona un algoritmo y genera una secuencia."

        lbl = tk.Label(
            self.body_container,
            text=msg,
            font=styles.FONT_SUBTITLE,
            bg=styles.BG_CARD,
            fg=styles.FG_TEXT,
            justify="center"
        )
        lbl.pack(pady=20)

    def run_tests(self):
        """Ejecuta los tests estadísticos y renderiza la pantalla de resultados."""
        if not self.numbers:
            messagebox.showwarning("Sin Datos", "Debes generar números pseudoaleatorios primero.")
            return
            
        # Parsear nivel de significancia
        alpha_map = {"1%": 0.01, "5%": 0.05, "10%": 0.10}
        alpha = alpha_map.get(self.alpha_var.get(), 0.05)
        
        # Ejecutar cálculos
        res_mean = run_mean_test(self.numbers, alpha)
        res_var = run_variance_test(self.numbers, alpha)
        res_chi2 = run_chi_square_test(self.numbers, alpha)
        res_ks = run_ks_test(self.numbers, alpha)
        
        # Limpiar contenedor de cuerpo
        for child in self.body_container.winfo_children():
            child.destroy()

        # 1. Contenedor de Tarjetas (2x2)
        cards_frame = tk.Frame(self.body_container, bg=styles.BG_CARD)
        cards_frame.pack(fill=tk.X, pady=(0, 10))
        
        for c in range(2):
            cards_frame.columnconfigure(c, weight=1)
        for r in range(2):
            cards_frame.rowconfigure(r, weight=1)
            
        # Tarjeta 1: Promedio
        self.create_card(
            cards_frame, 0, 0,
            titulo="Prueba de Promedio",
            res_dict=res_mean,
            detalles=[
                f"Promedio calculado (r̄): {res_mean.get('mean', 0.0):.5f}",
                f"Estadístico Z₀: {res_mean.get('z_stat', 0.0):.4f}",
                f"Intervalo de aceptación:",
                f"  [{res_mean.get('lower_limit', 0.0):.4f}, {res_mean.get('upper_limit', 0.0):.4f}]"
            ]
        )
        
        # Tarjeta 2: Varianza
        self.create_card(
            cards_frame, 0, 1,
            titulo="Prueba de Varianza",
            res_dict=res_var,
            detalles=[
                f"Varianza (S²): {res_var.get('variance', 0.0):.5f}",
                f"Estadístico χ²: {res_var.get('chi2_stat', 0.0):.4f}",
                f"Límites de aceptación:",
                f"  [{res_var.get('chi2_lower', 0.0):.4f}, {res_var.get('chi2_upper', 0.0):.4f}]"
            ]
        )
        
        # Tarjeta 3: Chi-Cuadrada
        self.create_card(
            cards_frame, 1, 0,
            titulo="Prueba Chi-Cuadrada",
            res_dict=res_chi2,
            detalles=[
                f"Estadístico χ₀²: {res_chi2.get('chi2_stat', 0.0):.4f}",
                f"Valor crítico: {res_chi2.get('chi2_critical', 0.0):.4f}",
                f"Intervalos (k): {res_chi2.get('k', 10)}"
            ]
        )
        
        # Tarjeta 4: Kolmogorov-Smirnov
        self.create_card(
            cards_frame, 1, 1,
            titulo="Prueba K-S (Uniformidad)",
            res_dict=res_ks,
            detalles=[
                f"Desviación D: {res_ks.get('d_stat', 0.0):.5f}",
                f"Valor crítico D_α: {res_ks.get('d_critical', 0.0):.5f}",
                f"Muestra (N): {res_ks.get('n', 0)}"
            ]
        )
        
        # 2. Contenedor de la Tabla de Frecuencias (Chi-cuadrada)
        table_container = tk.LabelFrame(
            self.body_container,
            text=" Detalle de Frecuencias (Prueba Chi-Cuadrada) ",
            font=styles.FONT_CAPTION,
            bg=styles.BG_CARD,
            fg=styles.FG_TEXT,
            bd=1,
            relief="groove",
            padx=5,
            pady=5
        )
        table_container.pack(fill=tk.X, pady=(0, 5))
        
        # Crear tabla treeview pequeña
        columns = ("interval", "observed", "expected", "contribution")
        tree = ttk.Treeview(table_container, columns=columns, show="headings", height=4)
        
        tree.heading("interval", text="Intervalo Clase")
        tree.heading("observed", text="Frec. Observada (Oi)")
        tree.heading("expected", text="Frec. Esperada (Ei)")
        tree.heading("contribution", text="Contribución ((Oi-Ei)²/Ei)")
        
        tree.column("interval", width=100, anchor="center")
        tree.column("observed", width=120, anchor="center")
        tree.column("expected", width=120, anchor="center")
        tree.column("contribution", width=140, anchor="center")
        
        scrollbar = ttk.Scrollbar(table_container, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Rellenar la tabla
        for bin_item in res_chi2.get("bins", []):
            tree.insert("", tk.END, values=(
                bin_item["interval"],
                bin_item["observed"],
                f"{bin_item['expected']:.2f}",
                f"{bin_item['contribution']:.5f}"
            ))

    def create_card(self, parent, r, c, titulo, res_dict, detalles):
        """Crea una tarjeta de reporte estadístico con un badge de Aprobado/Rechazado."""
        card = tk.Frame(
            parent,
            bg=styles.BG_SIDEBAR,
            highlightthickness=1,
            highlightbackground=styles.BORDER_COLOR,
            padx=10,
            pady=8
        )
        card.grid(row=r, column=c, padx=4, pady=4, sticky="nsew")
        
        # Fila superior de la tarjeta: Título y Badge
        lbl_title = tk.Label(
            card,
            text=titulo,
            font=styles.FONT_BODY,
            bg=styles.BG_SIDEBAR,
            fg=styles.FG_TITLE,
            anchor="w"
        )
        lbl_title.pack(fill=tk.X, side=tk.TOP, anchor="w")
        
        # Determinar estado
        passed = res_dict.get("passed", False)
        err = res_dict.get("error", None)
        
        if err:
            badge_text = "ERROR"
            badge_bg = "#3d1d1d"
            badge_fg = "#fca5a5"
        elif passed:
            badge_text = "APROBADO"
            badge_bg = "#1e3a1e"
            badge_fg = "#a3e2a3"
        else:
            badge_text = "RECHAZADO"
            badge_bg = "#4c1a1a"
            badge_fg = "#ff9e9e"
            
        badge = tk.Label(
            card,
            text=f" {badge_text} ",
            font=(styles.FONT_FAMILY, 8, "bold"),
            bg=badge_bg,
            fg=badge_fg,
            padx=6,
            pady=1,
            bd=0
        )
        badge.pack(anchor="ne", side=tk.TOP, pady=(2, 5))
        
        # Detalles matemáticos
        if err:
            lbl_err = tk.Label(
                card,
                text=err,
                font=styles.FONT_CAPTION,
                bg=styles.BG_SIDEBAR,
                fg="#fca5a5",
                anchor="w",
                justify="left"
            )
            lbl_err.pack(fill=tk.BOTH, expand=True)
        else:
            details_frame = tk.Frame(card, bg=styles.BG_SIDEBAR)
            details_frame.pack(fill=tk.BOTH, expand=True, pady=(2, 0))
            
            for d in detalles:
                lbl_d = tk.Label(
                    details_frame,
                    text=d,
                    font=styles.FONT_MONO if "Z₀" in d or "χ" in d or "D" in d or "[" in d else styles.FONT_CAPTION,
                    bg=styles.BG_SIDEBAR,
                    fg=styles.FG_TEXT,
                    anchor="w",
                    justify="left"
                )
                lbl_d.pack(fill=tk.X, anchor="w")
