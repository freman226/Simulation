import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.patches import Wedge, Circle
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import gui.styles as styles
from simulations.roulette_model import (
    RouletteModel, Bet, BET_SPECS, EVEN_MONEY_BETS, STRATEGIES,
    EUROPEAN, AMERICAN, DOUBLE_ZERO,
    color_of, label_of,
)

# Colores de las casillas en el dibujo de la rueda.
WHEEL_COLORS = {
    "red": "#c0392b",
    "black": "#2b303c",
    "green": "#27ae60",
}
HIGHLIGHT = "#f1c40f"  # amarillo para resaltar la casilla ganadora

# Orden legible de las estrategias para el desplegable.
STRATEGY_ORDER = [
    ("flat", "Plana"),
    ("martingale", "Martingala"),
    ("dalembert", "D'Alembert"),
    ("fibonacci", "Fibonacci"),
]


class RouletteSimApp:
    """
    Simulación de una ruleta de casino. Vista embebible en el shell: su
    constructor recibe (parent, on_back) y se empaqueta dentro de parent.

    Dos modos:
      - Manual: elige apuesta y monto, gira y observa el pago.
      - Simulación: una estrategia de apuesta automática corre N giros y se
        grafica la evolución del capital.

    Izquierda: panel de parámetros, controles y resultados en vivo.
    Derecha: dibujo de la rueda (casilla ganadora resaltada) y gráfica de
    evolución del capital + histograma de frecuencias.
    """

    def __init__(self, parent, on_back=None):
        self.parent = parent
        self.on_back = on_back

        self.model = None
        self.mode = tk.StringVar(value="manual")
        self.running = False
        self.delay_ms = 150
        self._after_id = None
        self.param_vars = {}
        self.last_number = None
        self.sim_index = 0      # giro actual dentro de la simulación
        self.sim_plan = None    # parámetros de la simulación en curso

        self.container = tk.Frame(parent, bg=styles.BG_MAIN, padx=20, pady=15)
        self.container.pack(fill=tk.BOTH, expand=True)

        self._build_header()

        body = tk.Frame(self.container, bg=styles.BG_MAIN)
        body.pack(fill=tk.BOTH, expand=True)

        self._build_sidebar(body)
        self._build_plots(body)

        self._build_model()
        self._on_mode_change()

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
            header, text="Ruleta de Casino", font=styles.FONT_TITLE,
            bg=styles.BG_MAIN, fg=styles.FG_TITLE, anchor="w",
        ).pack(fill=tk.X)

        tk.Label(
            header,
            text="Juega una ronda manual o lanza una simulación masiva con una "
                 "estrategia de apuesta automática y observa cómo evoluciona el capital "
                 "frente a la ventaja de la casa.",
            font=styles.FONT_BODY, bg=styles.BG_MAIN, fg=styles.FG_TEXT,
            anchor="w", justify="left", wraplength=900,
        ).pack(fill=tk.X, pady=(4, 0))

    def _build_sidebar(self, parent):
        outer = tk.Frame(parent, bg=styles.BG_CARD,
                         highlightthickness=1, highlightbackground=styles.BORDER_COLOR)
        outer.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 14))

        canvas = tk.Canvas(outer, bg=styles.BG_CARD, highlightthickness=0,
                           width=260, bd=0)
        vsb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        side = tk.Frame(canvas, bg=styles.BG_CARD, padx=14, pady=14)
        window = canvas.create_window((0, 0), window=side, anchor="nw")
        side.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(window, width=e.width))

        def _on_wheel(event):
            canvas.yview_scroll(int(-event.delta / 120), "units")
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _on_wheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

        # --- Modo ---
        tk.Label(side, text="Modo", font=styles.FONT_SUBTITLE,
                 bg=styles.BG_CARD, fg=styles.FG_TITLE, anchor="w").pack(fill=tk.X, pady=(0, 4))
        mode_row = tk.Frame(side, bg=styles.BG_CARD)
        mode_row.pack(fill=tk.X, pady=(0, 10))
        for val, text in (("manual", "Manual"), ("sim", "Simulación")):
            tk.Radiobutton(
                mode_row, text=text, value=val, variable=self.mode,
                command=self._on_mode_change, font=styles.FONT_BODY,
                bg=styles.BG_CARD, fg=styles.FG_TEXT, selectcolor=styles.BG_INPUT,
                activebackground=styles.BG_CARD, activeforeground=styles.FG_TITLE,
                anchor="w", indicatoron=True,
            ).pack(side=tk.LEFT, padx=(0, 12))

        # --- Parámetros comunes ---
        tk.Label(side, text="Configuración", font=styles.FONT_SUBTITLE,
                 bg=styles.BG_CARD, fg=styles.FG_TITLE, anchor="w").pack(fill=tk.X, pady=(0, 6))

        self.wheel_var = tk.StringVar(value=EUROPEAN)
        self._combo_row(side, "Tipo de rueda", self.wheel_var,
                        [("europea", "Europea (un cero)"), ("americana", "Americana (doble cero)")])
        self._entry_row(side, "balance", "Capital inicial", "1000")

        # --- Parámetros de modo Manual ---
        self.manual_frame = tk.Frame(side, bg=styles.BG_CARD)
        tk.Label(self.manual_frame, text="Apuesta", font=styles.FONT_SUBTITLE,
                 bg=styles.BG_CARD, fg=styles.FG_TITLE, anchor="w").pack(fill=tk.X, pady=(8, 6))
        self.bet_var = tk.StringVar(value="red")
        self._combo_row(self.manual_frame, "Tipo de apuesta", self.bet_var,
                        [(s[0], s[1]) for s in BET_SPECS], command=self._on_bet_change)
        self.straight_row, self.straight_var = self._make_entry_row(
            self.manual_frame, "straight", "Número (pleno, 0-36)", "17")
        self._entry_row(self.manual_frame, "amount", "Monto a apostar", "10")

        # --- Parámetros de modo Simulación ---
        self.sim_frame = tk.Frame(side, bg=styles.BG_CARD)
        tk.Label(self.sim_frame, text="Estrategia", font=styles.FONT_SUBTITLE,
                 bg=styles.BG_CARD, fg=styles.FG_TITLE, anchor="w").pack(fill=tk.X, pady=(8, 6))
        self.strategy_var = tk.StringVar(value="flat")
        self._combo_row(self.sim_frame, "Estrategia", self.strategy_var, STRATEGY_ORDER)
        self.sim_bet_var = tk.StringVar(value="red")
        self._combo_row(self.sim_frame, "Apuesta (1:1)", self.sim_bet_var,
                        [(b, dict((s[0], s[1]) for s in BET_SPECS)[b]) for b in EVEN_MONEY_BETS])
        self._entry_row(self.sim_frame, "base_bet", "Apuesta base", "10")
        self._entry_row(self.sim_frame, "n_spins", "Número de giros", "500")

        # --- Controles ---
        ctrl = tk.Frame(side, bg=styles.BG_CARD)
        self.ctrl_frame = ctrl
        ctrl.pack(fill=tk.X, pady=(12, 6))
        self.btn_primary = self._make_button(ctrl, "🎲 Girar", self._primary_action, accent=True)
        self.btn_primary.pack(fill=tk.X, pady=(0, 6))
        self.btn_step = self._make_button(ctrl, "⏭ Paso", self.step_once)
        self.btn_step.pack(fill=tk.X, pady=(0, 6))
        self._make_button(ctrl, "🔄 Reiniciar", self.reset).pack(fill=tk.X, pady=(0, 6))

        # Velocidad (solo modo simulación)
        self.speed_frame = tk.Frame(side, bg=styles.BG_CARD)
        tk.Label(self.speed_frame, text="Velocidad", font=styles.FONT_BODY,
                 bg=styles.BG_CARD, fg=styles.FG_TEXT, anchor="w").pack(fill=tk.X, pady=(8, 0))
        self.speed = tk.Scale(
            self.speed_frame, from_=1, to=60, orient=tk.HORIZONTAL,
            bg=styles.BG_CARD, fg=styles.FG_TEXT, troughcolor=styles.BG_INPUT,
            highlightthickness=0, bd=0, showvalue=False,
            activebackground=styles.ACCENT_LIGHT, command=self._on_speed_change,
        )
        self.speed.set(20)
        self.speed.pack(fill=tk.X)

        # --- Resultados en vivo ---
        results = tk.Frame(side, bg=styles.BG_CARD)
        results.pack(fill=tk.X, pady=(12, 0))
        tk.Label(results, text="Resultados", font=styles.FONT_SUBTITLE,
                 bg=styles.BG_CARD, fg=styles.FG_TITLE, anchor="w").pack(fill=tk.X, pady=(0, 4))
        self.lbl_number = tk.Label(results, text="Último número: —", font=styles.FONT_BUTTON,
                                   bg=styles.BG_CARD, fg=styles.ACCENT_LIGHT, anchor="w")
        self.lbl_number.pack(fill=tk.X, pady=(0, 2))
        self.lbl_balance = tk.Label(results, text="Capital: —", font=styles.FONT_BUTTON,
                                    bg=styles.BG_CARD, fg=styles.FG_TITLE, anchor="w")
        self.lbl_balance.pack(fill=tk.X, pady=(0, 2))
        self.lbl_extra = tk.Label(results, text="", font=styles.FONT_BODY,
                                  bg=styles.BG_CARD, fg=styles.FG_TEXT, anchor="w",
                                  justify="left", wraplength=220)
        self.lbl_extra.pack(fill=tk.X, pady=(0, 2))

    # --- helpers de formulario ---
    def _entry_row(self, parent, key, label, default):
        row, var = self._make_entry_row(parent, key, label, default)
        return row

    def _make_entry_row(self, parent, key, label, default):
        row = tk.Frame(parent, bg=styles.BG_CARD)
        row.pack(fill=tk.X, pady=3)
        tk.Label(row, text=label, font=styles.FONT_BODY, bg=styles.BG_CARD,
                 fg=styles.FG_TEXT, anchor="w", wraplength=170, justify="left").pack(
            side=tk.LEFT, fill=tk.X, expand=True)
        var = tk.StringVar(value=str(default))
        tk.Entry(row, textvariable=var, width=7, justify="right",
                 font=styles.FONT_MONO, bg=styles.BG_INPUT, fg=styles.FG_TITLE,
                 insertbackground=styles.FG_TITLE, relief="flat",
                 highlightthickness=1, highlightbackground=styles.BORDER_COLOR,
                 highlightcolor=styles.ACCENT_LIGHT).pack(side=tk.RIGHT)
        self.param_vars[key] = var
        return row, var

    def _combo_row(self, parent, label, var, options, command=None):
        row = tk.Frame(parent, bg=styles.BG_CARD)
        row.pack(fill=tk.X, pady=3)
        tk.Label(row, text=label, font=styles.FONT_BODY, bg=styles.BG_CARD,
                 fg=styles.FG_TEXT, anchor="w").pack(fill=tk.X)
        labels = [lbl for _v, lbl in options]
        value_by_label = {lbl: v for v, lbl in options}
        label_by_value = {v: lbl for v, lbl in options}
        combo = ttk.Combobox(row, values=labels, state="readonly",
                             font=styles.FONT_BODY)
        combo.set(label_by_value[var.get()])

        def _on_select(_e=None):
            var.set(value_by_label[combo.get()])
            if command:
                command()
        combo.bind("<<ComboboxSelected>>", _on_select)
        combo.pack(fill=tk.X, pady=(2, 0))
        return combo

    def _build_plots(self, parent):
        right = tk.Frame(parent, bg=styles.BG_MAIN)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Figura de la rueda
        self.fig_wheel = Figure(figsize=(4.4, 5), dpi=100, facecolor=styles.BG_CARD)
        self.ax_wheel = self.fig_wheel.add_subplot(111)
        self.ax_wheel.set_aspect("equal")
        self.ax_wheel.axis("off")
        self.fig_wheel.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.02)
        wheel_col = tk.Frame(right, bg=styles.BG_MAIN)
        wheel_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))
        self.canvas_wheel = FigureCanvasTkAgg(self.fig_wheel, master=wheel_col)
        self.canvas_wheel.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Figura de evolución / frecuencias
        self.fig_chart = Figure(figsize=(4.8, 5), dpi=100, facecolor=styles.BG_CARD)
        self.ax_chart = self.fig_chart.add_subplot(111)
        self._style_chart_axes("Evolución del capital", "Giro", "Capital")
        self.fig_chart.subplots_adjust(left=0.16, right=0.96, top=0.92, bottom=0.12)
        self.canvas_chart = FigureCanvasTkAgg(self.fig_chart, master=right)
        self.canvas_chart.get_tk_widget().pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def _style_chart_axes(self, title, xlabel, ylabel):
        ax = self.ax_chart
        ax.set_facecolor(styles.BG_SIDEBAR)
        ax.set_title(title, color=styles.FG_TITLE, fontsize=11)
        ax.set_xlabel(xlabel, color=styles.FG_TEXT, fontsize=9)
        ax.set_ylabel(ylabel, color=styles.FG_TEXT, fontsize=9)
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

    # ------------------------------------------------------------- modo
    def _on_mode_change(self):
        self._stop()
        is_sim = self.mode.get() == "sim"
        if is_sim:
            self.manual_frame.pack_forget()
            self.sim_frame.pack(fill=tk.X, before=self.ctrl_frame)
            self.speed_frame.pack(fill=tk.X, before=self.ctrl_frame)
            self.btn_primary.configure(text="▶ Iniciar")
            self.btn_step.pack(fill=tk.X, pady=(0, 6))
        else:
            self.sim_frame.pack_forget()
            self.speed_frame.pack_forget()
            self.manual_frame.pack(fill=tk.X, before=self.ctrl_frame)
            self.btn_primary.configure(text="🎲 Girar")
            self.btn_step.pack_forget()
        self.reset()
        self._on_bet_change()

    def _on_bet_change(self):
        # El campo de número (pleno) solo aplica a la apuesta "straight".
        if self.mode.get() != "manual":
            return
        if self.bet_var.get() == "straight":
            self.straight_row.pack(fill=tk.X, pady=3)
        else:
            self.straight_row.pack_forget()

    # ------------------------------------------------------------- modelo
    def _read_common(self):
        wheel = self.wheel_var.get()
        try:
            balance = float(self.param_vars["balance"].get())
        except ValueError:
            raise ValueError("El capital inicial debe ser un número.")
        if balance <= 0:
            raise ValueError("El capital inicial debe ser mayor que 0.")
        return wheel, balance

    def _build_model(self):
        try:
            wheel, balance = self._read_common()
        except ValueError as e:
            messagebox.showerror("Parámetros inválidos", str(e))
            return False
        self.model = RouletteModel(wheel=wheel, initial_balance=balance)
        self.last_number = None
        self.sim_index = 0
        self.sim_plan = None
        self._draw_wheel()
        self._draw_chart()
        self._update_results()
        return True

    # ------------------------------------------------------------- control
    def reset(self):
        self._stop()
        self._build_model()

    def _primary_action(self):
        if self.mode.get() == "manual":
            self.spin_manual()
        else:
            self.toggle_run()

    # --- Manual ---
    def spin_manual(self):
        if self.model is None:
            return
        try:
            bet = self._read_manual_bet()
            amount = float(self.param_vars["amount"].get())
        except ValueError as e:
            messagebox.showerror("Apuesta inválida", str(e))
            return
        if amount <= 0:
            messagebox.showerror("Apuesta inválida", "El monto debe ser mayor que 0.")
            return
        if amount > self.model.balance:
            messagebox.showwarning("Sin fondos", "No tienes capital suficiente para esa apuesta.")
            return
        number, profit = self.model.play_round(bet, amount)
        self.last_number = number
        self._last_profit = profit
        self._draw_wheel()
        self._draw_chart()
        self._update_results()

    def _read_manual_bet(self):
        bet_id = self.bet_var.get()
        if bet_id == "straight":
            try:
                num = int(self.param_vars["straight"].get())
            except ValueError:
                raise ValueError("El número del pleno debe ser un entero.")
            if not (0 <= num <= 36):
                raise ValueError("El número del pleno debe estar entre 0 y 36.")
            return Bet("straight", num)
        return Bet(bet_id)

    # --- Simulación ---
    def _read_sim_plan(self):
        try:
            base_bet = float(self.param_vars["base_bet"].get())
            n_spins = int(self.param_vars["n_spins"].get())
        except ValueError:
            raise ValueError("La apuesta base y el número de giros deben ser numéricos.")
        if base_bet <= 0:
            raise ValueError("La apuesta base debe ser mayor que 0.")
        if not (1 <= n_spins <= 100000):
            raise ValueError("El número de giros debe estar entre 1 y 100000.")
        return {
            "strategy": self.strategy_var.get(),
            "bet_id": self.sim_bet_var.get(),
            "base_bet": base_bet,
            "n_spins": n_spins,
        }

    def toggle_run(self):
        if self.model is None:
            return
        if self.running:
            self._stop()
            return
        # (Re)iniciar la simulación si aún no ha empezado o ya terminó.
        if self.sim_plan is None or self.sim_index >= self.sim_plan["n_spins"]:
            if not self._start_simulation():
                return
        self.running = True
        self.btn_primary.configure(text="⏸ Pausar")
        self._tick()

    def _start_simulation(self):
        """Lee parámetros, reconstruye el modelo y prepara la estrategia.

        Devuelve True si quedó lista para correr."""
        try:
            plan = self._read_sim_plan()
        except ValueError as e:
            messagebox.showerror("Parámetros inválidos", str(e))
            return False
        if not self._build_model():   # ojo: _build_model pone sim_plan en None
            return False
        self.sim_plan = plan
        self._strategy = STRATEGIES[plan["strategy"]](plan["base_bet"])
        self._sim_bet = Bet(plan["bet_id"])
        self.sim_index = 0
        self._bankrupt = False
        return True

    def step_once(self):
        if self.mode.get() != "sim" or self.model is None:
            return
        if self.sim_plan is None or self.sim_index >= self.sim_plan["n_spins"]:
            if not self._start_simulation():
                return
        self._sim_advance()
        self._draw_wheel()
        self._draw_chart()
        self._update_results()

    def _sim_advance(self):
        """Ejecuta un giro de la simulación. Devuelve False si debe detenerse."""
        stake = self._strategy.next_bet()
        if stake > self.model.balance:
            self.sim_index = self.sim_plan["n_spins"]  # marcar como terminada
            self._bankrupt = True
            return False
        number = self.model.spin()
        won = self._sim_bet.wins(number)
        profit = self._sim_bet.profit(number, stake)
        self.model.balance += profit
        self.model.balance_history.append(self.model.balance)
        self._strategy.update(won)
        self.last_number = number
        self.sim_index += 1
        return True

    def _tick(self):
        if not self.running:
            return
        if self.sim_index >= self.sim_plan["n_spins"]:
            self._stop()
            return
        if not self._sim_advance():
            self._draw_wheel()
            self._draw_chart()
            self._update_results()
            self._stop()
            return
        self._draw_wheel()
        self._draw_chart()
        self._update_results()
        if self.sim_index >= self.sim_plan["n_spins"]:
            self._stop()
            return
        self._after_id = self.container.after(self.delay_ms, self._tick)

    def _stop(self):
        self.running = False
        if hasattr(self, "btn_primary"):
            text = "▶ Iniciar" if self.mode.get() == "sim" else "🎲 Girar"
            self.btn_primary.configure(text=text)
        if self._after_id is not None:
            self.container.after_cancel(self._after_id)
            self._after_id = None

    def _on_speed_change(self, value):
        self.delay_ms = max(15, int(1000 / int(value)))

    # ------------------------------------------------------------- dibujo
    def _draw_wheel(self):
        ax = self.ax_wheel
        ax.clear()
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_xlim(-1.25, 1.25)
        ax.set_ylim(-1.25, 1.25)

        order = self.model.order
        n = len(order)
        width = 360.0 / n
        r_out, r_in = 1.15, 0.78
        for i, num in enumerate(order):
            theta1 = 90 - (i + 1) * width
            theta2 = 90 - i * width
            is_winner = (num == self.last_number)
            face = HIGHLIGHT if is_winner else WHEEL_COLORS[color_of(num)]
            wedge = Wedge((0, 0), r_out, theta1, theta2, width=r_out - r_in,
                          facecolor=face, edgecolor=styles.BG_SIDEBAR, linewidth=0.6)
            ax.add_patch(wedge)
            mid = np.radians((theta1 + theta2) / 2)
            rt = (r_out + r_in) / 2
            ax.text(rt * np.cos(mid), rt * np.sin(mid), label_of(num),
                    ha="center", va="center", fontsize=6.5,
                    color="#000000" if is_winner else "#ffffff",
                    fontweight="bold" if is_winner else "normal",
                    rotation=(theta1 + theta2) / 2 - 90)

        ax.add_patch(Circle((0, 0), r_in, facecolor=styles.BG_CARD,
                            edgecolor=styles.BORDER_COLOR, linewidth=1.2))
        if self.last_number is not None:
            ax.text(0, 0.18, label_of(self.last_number), ha="center", va="center",
                    fontsize=26, fontweight="bold", color=HIGHLIGHT)
            ax.text(0, -0.22, color_of(self.last_number).upper(), ha="center", va="center",
                    fontsize=10, color=WHEEL_COLORS[color_of(self.last_number)])
        else:
            ax.text(0, 0, "Gira", ha="center", va="center",
                    fontsize=14, color=styles.FG_TEXT)
        self.canvas_wheel.draw_idle()

    def _draw_chart(self):
        ax = self.ax_chart
        ax.clear()
        if self.mode.get() == "sim":
            self._style_chart_axes("Evolución del capital", "Giro", "Capital")
            bal = self.model.balance_history
            ax.plot(range(len(bal)), bal, color=styles.ACCENT_LIGHT, linewidth=1.4)
            ax.axhline(self.model.initial_balance, color=styles.BORDER_COLOR,
                       linestyle="--", linewidth=1, label="Capital inicial")
            ax.legend(loc="upper right", fontsize=8, facecolor=styles.BG_CARD,
                      edgecolor=styles.BORDER_COLOR, labelcolor=styles.FG_TEXT)
        else:
            self._style_chart_axes("Frecuencia de números", "Casilla", "Veces")
            freq = self.model.frequency()
            order = self.model.order
            labels = [label_of(n) for n in order]
            values = [freq[n] for n in order]
            colors = [WHEEL_COLORS[color_of(n)] for n in order]
            ax.bar(range(len(order)), values, color=colors,
                   edgecolor=styles.BG_SIDEBAR, linewidth=0.4)
            ax.set_xticks(range(len(order)))
            ax.set_xticklabels(labels, fontsize=5, rotation=90, color=styles.FG_TEXT)
        self.canvas_chart.draw_idle()

    def _update_results(self):
        if self.last_number is None:
            self.lbl_number.configure(text="Último número: —")
        else:
            col = color_of(self.last_number).upper()
            self.lbl_number.configure(
                text=f"Último número: {label_of(self.last_number)} ({col})")
        self.lbl_balance.configure(text=f"Capital: {self.model.balance:,.2f}")

        if self.mode.get() == "sim" and self.sim_plan is not None:
            played = self.sim_index
            bankrupt = getattr(self, "_bankrupt", False)
            net = self.model.balance - self.model.initial_balance
            txt = f"Giros: {played}/{self.sim_plan['n_spins']}   " \
                  f"Neto: {net:+,.2f}"
            if bankrupt:
                txt += "\n¡Quiebra! Sin fondos para la apuesta."
            self.lbl_extra.configure(text=txt)
        elif self.mode.get() == "manual" and self.last_number is not None:
            p = getattr(self, "_last_profit", 0)
            verb = "Ganaste" if p > 0 else "Perdiste"
            self.lbl_extra.configure(text=f"{verb} {abs(p):,.2f} en la última ronda.")
        else:
            self.lbl_extra.configure(text="")

    def _handle_back(self):
        self._stop()
        if self.on_back:
            self.on_back()
