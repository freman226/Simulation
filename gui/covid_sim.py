import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import gui.styles as styles
from simulations.covid_model import (
    CovidModel, EMPTY, HEALTHY, INFECTED, RECOVERED, DEAD,
)


# Valor de visualización extra: infectado en cuarentena (no es un estado del
# modelo, solo se usa para pintarlo con un color propio en la cuadrícula).
QUARANTINED = 5

# Color de cada estado en la cuadrícula (índices 0..5 = EMPTY..QUARANTINED).
STATE_COLORS = {
    EMPTY: styles.BG_SIDEBAR,
    HEALTHY: styles.ACCENT_LIGHT,   # teal
    INFECTED: "#e06c75",            # rojo
    RECOVERED: "#61afef",           # azul
    DEAD: "#5c6370",                # gris
    QUARANTINED: "#c678dd",         # morado
}
CMAP = ListedColormap(
    [STATE_COLORS[s] for s in (EMPTY, HEALTHY, INFECTED, RECOVERED, DEAD, QUARANTINED)]
)
NORM = BoundaryNorm([-0.5, 0.5, 1.5, 2.5, 3.5, 4.5, 5.5], CMAP.N)

# Definición de los parámetros configurables: (clave, etiqueta, tipo, valor por defecto).
PARAM_SPECS = [
    ("rows", "Tamaño de cuadrícula (NxN)", int, 60),
    ("density", "Densidad de población (0-1)", float, 0.6),
    ("initial_infected", "Infectados iniciales", int, 5),
    ("p_contagion", "Prob. de contagio (0-1)", float, 0.25),
    ("recovery_time", "Tiempo de recuperación (días)", int, 14),
    ("p_death", "Prob. de fallecimiento (0-1)", float, 0.02),
    ("quarantine_prob", "Prob. de cuarentena (0-1)", float, 0.3),
    ("quarantine_time", "Duración cuarentena (días)", int, 7),
    ("max_days", "Días a simular", int, 120),
]


class CovidSimApp:
    """
    Simulación de propagación de COVID mediante un autómata celular.
    Vista embebible en el shell: su constructor recibe (parent, on_back) y se
    empaqueta dentro de parent.

    Izquierda: panel de parámetros, controles y contadores en vivo.
    Derecha: cuadrícula (matplotlib imshow) y curva de evolución temporal.
    """

    def __init__(self, parent, on_back=None):
        self.parent = parent
        self.on_back = on_back

        self.model = None
        self.running = False
        self.delay_ms = 120
        self.max_days = 120
        self._after_id = None
        self.param_vars = {}

        self.container = tk.Frame(parent, bg=styles.BG_MAIN, padx=20, pady=15)
        self.container.pack(fill=tk.BOTH, expand=True)

        self._build_header()

        body = tk.Frame(self.container, bg=styles.BG_MAIN)
        body.pack(fill=tk.BOTH, expand=True)

        self._build_sidebar(body)
        self._build_plots(body)

        # Modelo inicial con los valores por defecto.
        self._build_model_from_params()

    # ------------------------------------------------------------------ UI
    def _build_header(self):
        header = tk.Frame(self.container, bg=styles.BG_MAIN)
        header.pack(fill=tk.X, pady=(0, 12))

        if self.on_back is not None:
            btn_back = tk.Button(
                header, text="← Volver al menú", font=styles.FONT_BUTTON,
                bg=styles.BG_CARD, fg=styles.FG_TEXT,
                activebackground=styles.ACCENT_NAV, activeforeground=styles.FG_TITLE,
                bd=0, relief="flat", padx=12, pady=6, cursor="hand2",
                command=self._handle_back,
            )
            btn_back.pack(anchor="w", pady=(0, 10))
            btn_back.bind("<Enter>", lambda e: btn_back.configure(bg=styles.ACCENT_NAV, fg=styles.FG_TITLE))
            btn_back.bind("<Leave>", lambda e: btn_back.configure(bg=styles.BG_CARD, fg=styles.FG_TEXT))

        tk.Label(
            header, text="Simulación de COVID — Autómata Celular", font=styles.FONT_TITLE,
            bg=styles.BG_MAIN, fg=styles.FG_TITLE, anchor="w",
        ).pack(fill=tk.X)

        tk.Label(
            header,
            text="Cada celda es una persona. Ajusta los parámetros, pulsa Reiniciar para "
                 "sembrar la población e Iniciar para observar cómo se propaga el contagio.",
            font=styles.FONT_BODY, bg=styles.BG_MAIN, fg=styles.FG_TEXT,
            anchor="w", justify="left", wraplength=900,
        ).pack(fill=tk.X, pady=(4, 0))

    def _build_sidebar(self, parent):
        # Contenedor desplazable: la barra lateral puede ser más alta que la
        # ventana, así que su contenido vive dentro de un Canvas con scrollbar.
        outer = tk.Frame(parent, bg=styles.BG_CARD,
                         highlightthickness=1, highlightbackground=styles.BORDER_COLOR)
        outer.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 14))

        canvas = tk.Canvas(outer, bg=styles.BG_CARD, highlightthickness=0,
                           width=250, bd=0)
        vsb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        side = tk.Frame(canvas, bg=styles.BG_CARD, padx=14, pady=14)
        window = canvas.create_window((0, 0), window=side, anchor="nw")
        side.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(window, width=e.width))

        # Rueda del mouse mientras el puntero está sobre la barra lateral.
        def _on_wheel(event):
            canvas.yview_scroll(int(-event.delta / 120), "units")
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _on_wheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

        tk.Label(side, text="Parámetros", font=styles.FONT_SUBTITLE,
                 bg=styles.BG_CARD, fg=styles.FG_TITLE, anchor="w").pack(fill=tk.X, pady=(0, 8))

        for key, label, _typ, default in PARAM_SPECS:
            row = tk.Frame(side, bg=styles.BG_CARD)
            row.pack(fill=tk.X, pady=3)
            tk.Label(row, text=label, font=styles.FONT_BODY, bg=styles.BG_CARD,
                     fg=styles.FG_TEXT, anchor="w", wraplength=180, justify="left").pack(side=tk.LEFT, fill=tk.X, expand=True)
            var = tk.StringVar(value=str(default))
            entry = tk.Entry(row, textvariable=var, width=6, justify="right",
                             font=styles.FONT_MONO, bg=styles.BG_INPUT, fg=styles.FG_TITLE,
                             insertbackground=styles.FG_TITLE, relief="flat",
                             highlightthickness=1, highlightbackground=styles.BORDER_COLOR,
                             highlightcolor=styles.ACCENT_LIGHT)
            entry.pack(side=tk.RIGHT)
            self.param_vars[key] = var

        # Controles
        ctrl = tk.Frame(side, bg=styles.BG_CARD)
        ctrl.pack(fill=tk.X, pady=(12, 6))
        self.btn_run = self._make_button(ctrl, "▶ Iniciar", self.toggle_run, accent=True)
        self.btn_run.pack(fill=tk.X, pady=(0, 6))
        self._make_button(ctrl, "⏭ Paso", self.step_once).pack(fill=tk.X, pady=(0, 6))
        self._make_button(ctrl, "🔄 Reiniciar", self.reset).pack(fill=tk.X, pady=(0, 6))

        # Velocidad
        tk.Label(side, text="Velocidad", font=styles.FONT_BODY,
                 bg=styles.BG_CARD, fg=styles.FG_TEXT, anchor="w").pack(fill=tk.X, pady=(8, 0))
        self.speed = tk.Scale(
            side, from_=1, to=30, orient=tk.HORIZONTAL,
            bg=styles.BG_CARD, fg=styles.FG_TEXT, troughcolor=styles.BG_INPUT,
            highlightthickness=0, bd=0, showvalue=False,
            activebackground=styles.ACCENT_LIGHT, command=self._on_speed_change,
        )
        self.speed.set(8)
        self.speed.pack(fill=tk.X)

        # Contadores en vivo
        self.counter_labels = {}
        counters = tk.Frame(side, bg=styles.BG_CARD)
        counters.pack(fill=tk.X, pady=(12, 0))
        tk.Label(counters, text="Resultados", font=styles.FONT_SUBTITLE,
                 bg=styles.BG_CARD, fg=styles.FG_TITLE, anchor="w").pack(fill=tk.X, pady=(0, 4))
        self.lbl_day = tk.Label(counters, text="Día: 0", font=styles.FONT_BUTTON,
                                bg=styles.BG_CARD, fg=styles.ACCENT_LIGHT, anchor="w")
        self.lbl_day.pack(fill=tk.X, pady=(0, 4))
        for state, name in (
            (HEALTHY, "Sanos"), (INFECTED, "Infectados"),
            (QUARANTINED, "En cuarentena"),
            (RECOVERED, "Recuperados"), (DEAD, "Fallecidos"),
        ):
            row = tk.Frame(counters, bg=styles.BG_CARD)
            row.pack(fill=tk.X, pady=1)
            swatch = tk.Frame(row, bg=STATE_COLORS[state], width=12, height=12)
            swatch.pack(side=tk.LEFT, padx=(0, 6))
            swatch.pack_propagate(False)
            tk.Label(row, text=name, font=styles.FONT_BODY, bg=styles.BG_CARD,
                     fg=styles.FG_TEXT, anchor="w").pack(side=tk.LEFT)
            val = tk.Label(row, text="0", font=styles.FONT_BUTTON, bg=styles.BG_CARD,
                           fg=styles.FG_TITLE, anchor="e")
            val.pack(side=tk.RIGHT)
            self.counter_labels[state] = val

    def _build_plots(self, parent):
        right = tk.Frame(parent, bg=styles.BG_MAIN)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Figura de la cuadrícula
        self.fig_grid = Figure(figsize=(5, 5), dpi=100, facecolor=styles.BG_CARD)
        self.ax_grid = self.fig_grid.add_subplot(111)
        self.ax_grid.set_facecolor(styles.BG_SIDEBAR)
        self.ax_grid.set_xticks([])
        self.ax_grid.set_yticks([])
        self.fig_grid.subplots_adjust(left=0.02, right=0.98, top=0.95, bottom=0.02)
        self.im = None

        grid_col = tk.Frame(right, bg=styles.BG_MAIN)
        grid_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))
        self.canvas_grid = FigureCanvasTkAgg(self.fig_grid, master=grid_col)
        self.canvas_grid.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.canvas_grid.mpl_connect("button_press_event", self._on_grid_click)

        self.lbl_hint = tk.Label(
            grid_col,
            text="Antes de iniciar: clic izquierdo marca un infectado · clic derecho lo quita",
            font=styles.FONT_CAPTION, bg=styles.BG_MAIN, fg=styles.ACCENT_LIGHT,
            anchor="center",
        )
        self.lbl_hint.pack(side=tk.TOP, fill=tk.X, pady=(4, 0))

        # Figura de la curva de evolución temporal
        self.fig_curve = Figure(figsize=(4.5, 5), dpi=100, facecolor=styles.BG_CARD)
        self.ax_curve = self.fig_curve.add_subplot(111)
        self._style_curve_axes()
        self.fig_curve.subplots_adjust(left=0.16, right=0.96, top=0.92, bottom=0.12)
        self.canvas_curve = FigureCanvasTkAgg(self.fig_curve, master=right)
        self.canvas_curve.get_tk_widget().pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def _style_curve_axes(self):
        ax = self.ax_curve
        ax.set_facecolor(styles.BG_SIDEBAR)
        ax.set_title("Evolución temporal", color=styles.FG_TITLE, fontsize=11)
        ax.set_xlabel("Día", color=styles.FG_TEXT, fontsize=9)
        ax.set_ylabel("Personas", color=styles.FG_TEXT, fontsize=9)
        ax.tick_params(colors=styles.FG_TEXT, labelsize=8)
        for spine in ax.spines.values():
            spine.set_color(styles.BORDER_COLOR)

    def _make_button(self, parent, text, command, accent=False):
        bg = styles.ACCENT_COLOR if accent else styles.BG_INPUT
        fg = "#ffffff" if accent else styles.FG_TITLE
        hover = styles.ACCENT_LIGHT if accent else styles.ACCENT_NAV
        btn = tk.Button(
            parent, text=text, font=styles.FONT_BUTTON, bg=bg, fg=fg,
            activebackground=hover, activeforeground="#ffffff",
            bd=0, relief="flat", padx=14, pady=7, cursor="hand2", command=command,
        )
        btn.bind("<Enter>", lambda e: btn.configure(bg=hover))
        btn.bind("<Leave>", lambda e: btn.configure(bg=bg))
        return btn

    # -------------------------------------------------------------- modelo
    def _read_params(self):
        """Lee y valida los parámetros del formulario. Devuelve dict o lanza ValueError."""
        values = {}
        for key, label, typ, _default in PARAM_SPECS:
            raw = self.param_vars[key].get().strip()
            try:
                values[key] = typ(raw)
            except ValueError:
                raise ValueError(f"'{label}' debe ser un número válido.")

        if not (2 <= values["rows"] <= 200):
            raise ValueError("El tamaño de la cuadrícula debe estar entre 2 y 200.")
        if not (0.0 <= values["density"] <= 1.0):
            raise ValueError("La densidad de población debe estar entre 0 y 1.")
        for k in ("p_contagion", "p_death", "quarantine_prob"):
            if not (0.0 <= values[k] <= 1.0):
                raise ValueError("Las probabilidades deben estar entre 0 y 1.")
        if values["initial_infected"] < 1:
            raise ValueError("Debe haber al menos 1 infectado inicial.")
        if values["recovery_time"] < 1 or values["quarantine_time"] < 1:
            raise ValueError("Los tiempos en días deben ser de al menos 1.")
        if values["max_days"] < 1:
            raise ValueError("Los días a simular deben ser al menos 1.")
        return values

    def _build_model_from_params(self):
        try:
            p = self._read_params()
        except ValueError as e:
            messagebox.showerror("Parámetros inválidos", str(e))
            return False

        self.max_days = p["max_days"]
        self.model = CovidModel(
            rows=p["rows"], cols=p["rows"],
            density=p["density"], initial_infected=p["initial_infected"],
            p_contagion=p["p_contagion"], recovery_time=p["recovery_time"],
            p_death=p["p_death"], quarantine_prob=p["quarantine_prob"],
            quarantine_time=p["quarantine_time"],
        )
        self._init_grid_image()
        self._refresh()
        return True

    def _init_grid_image(self):
        self.ax_grid.clear()
        self.ax_grid.set_xticks([])
        self.ax_grid.set_yticks([])
        self.im = self.ax_grid.imshow(
            self._display_grid(), cmap=CMAP, norm=NORM, interpolation="nearest",
        )
        self.canvas_grid.draw_idle()

    # --------------------------------------------------------------- control
    def reset(self):
        self._stop()
        self._build_model_from_params()

    def step_once(self):
        if self.model is None:
            return
        self.model.step()
        self._refresh()
        if self._simulation_done():
            self._stop()

    def toggle_run(self):
        if self.model is None:
            return
        if self._simulation_done():
            return
        self.running = not self.running
        if self.running:
            self.btn_run.configure(text="⏸ Pausar")
            self._tick()
        else:
            self._stop()

    def _tick(self):
        if not self.running:
            return
        self.model.step()
        self._refresh()
        if self._simulation_done():
            self._stop()
            return
        self._after_id = self.container.after(self.delay_ms, self._tick)

    def _simulation_done(self):
        return self.model.is_finished() or self.model.day >= self.max_days

    def _stop(self):
        self.running = False
        if hasattr(self, "btn_run"):
            self.btn_run.configure(text="▶ Iniciar")
        if self._after_id is not None:
            self.container.after_cancel(self._after_id)
            self._after_id = None

    def _on_speed_change(self, value):
        self.delay_ms = max(20, int(1000 / int(value)))

    # ---------------------------------------------------------------- dibujo
    def _display_grid(self):
        """Cuadrícula para dibujar: marca los infectados en cuarentena aparte."""
        disp = self.model.grid.copy()
        quarantined = (self.model.grid == INFECTED) & (self.model.quarantine_left > 0)
        disp[quarantined] = QUARANTINED
        return disp

    def _editable(self):
        """Se pueden marcar infectados solo antes de que empiece la simulación."""
        return self.model is not None and not self.running and self.model.day == 0

    def _refresh(self):
        if self.model is None:
            return
        self.im.set_data(self._display_grid())
        self.canvas_grid.draw_idle()
        self._draw_curve()
        self._update_counters()
        self._update_hint()

    def _update_hint(self):
        if not hasattr(self, "lbl_hint"):
            return
        if self._editable():
            self.lbl_hint.configure(
                text="Antes de iniciar: clic izquierdo marca un infectado · clic derecho lo quita",
                fg=styles.ACCENT_LIGHT,
            )
        else:
            self.lbl_hint.configure(
                text="Simulación en curso — usa Reiniciar para volver a marcar infectados",
                fg=styles.FG_TEXT,
            )

    def _on_grid_click(self, event):
        """Marca (clic izq.) o quita (clic der.) un infectado inicial con el mouse."""
        if not self._editable() or event.inaxes is not self.ax_grid:
            return
        if event.xdata is None or event.ydata is None:
            return
        c = int(round(event.xdata))
        r = int(round(event.ydata))
        if not (0 <= r < self.model.rows and 0 <= c < self.model.cols):
            return

        if event.button == 1:           # marcar infectado (coloca persona si está vacío)
            self.model.set_cell(r, c, INFECTED)
        elif event.button == 3:         # quitar: vuelve a persona sana
            if self.model.grid[r, c] == INFECTED:
                self.model.set_cell(r, c, HEALTHY)
            else:
                return
        else:
            return
        self._refresh()

    def _draw_curve(self):
        s = self.model.series()
        ax = self.ax_curve
        ax.clear()
        self._style_curve_axes()
        days = s["days"]
        ax.plot(days, s[HEALTHY], color=STATE_COLORS[HEALTHY], label="Sanos", linewidth=1.6)
        ax.plot(days, s[INFECTED], color=STATE_COLORS[INFECTED], label="Infectados", linewidth=1.6)
        ax.plot(days, s[RECOVERED], color=STATE_COLORS[RECOVERED], label="Recuperados", linewidth=1.6)
        ax.plot(days, s[DEAD], color=STATE_COLORS[DEAD], label="Fallecidos", linewidth=1.6)
        ax.set_xlim(0, max(self.max_days, 1))
        leg = ax.legend(loc="upper right", fontsize=8, facecolor=styles.BG_CARD,
                        edgecolor=styles.BORDER_COLOR, labelcolor=styles.FG_TEXT)
        leg.get_frame().set_alpha(0.9)
        self.canvas_curve.draw_idle()

    def _update_counters(self):
        c = self.model.counts()
        self.lbl_day.configure(text=f"Día: {c['day']}")
        for state, lbl in self.counter_labels.items():
            if state == QUARANTINED:
                lbl.configure(text=str(self.model.quarantine_count()))
            else:
                lbl.configure(text=str(c[state]))

    def _handle_back(self):
        self._stop()
        if self.on_back:
            self.on_back()
