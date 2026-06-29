import tkinter as tk
import numpy as np
import gui.styles as styles


# Patrones predefinidos como coordenadas (fila, col) relativas a su esquina.
PATTERNS = {
    "Planeador": [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)],
    "Oscilador (Blinker)": [(0, 0), (0, 1), (0, 2)],
    "Sapo (Toad)": [(0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2)],
    "Nave ligera (LWSS)": [
        (0, 0), (0, 3), (1, 4), (2, 0), (2, 4), (3, 1), (3, 2), (3, 3), (3, 4)
    ],
}


class GameOfLifeApp:
    """
    Juego de la Vida de Conway. Vista embebible en el shell: su constructor
    recibe (parent, on_back) y se empaqueta dentro de parent.

    - Cuadrícula toroidal (los bordes se enlazan).
    - Editable: clic izquierdo dibuja células vivas, clic derecho las borra.
    - Controles: Iniciar/Pausar, Paso, Limpiar, Aleatorio, velocidad y patrones.
    """

    ROWS = 45
    COLS = 70
    CELL = 13

    def __init__(self, parent, on_back=None):
        self.parent = parent
        self.on_back = on_back

        self.grid = np.zeros((self.ROWS, self.COLS), dtype=np.int8)
        self.cell_ids = [[None] * self.COLS for _ in range(self.ROWS)]
        self.running = False
        self.generation = 0
        self.delay_ms = 120
        self._after_id = None

        self.container = tk.Frame(parent, bg=styles.BG_MAIN, padx=20, pady=15)
        self.container.pack(fill=tk.BOTH, expand=True)

        self._build_header()
        self._build_controls()
        self._build_canvas()
        self._draw_full()

    # ------------------------------------------------------------------ UI
    def _build_header(self):
        header = tk.Frame(self.container, bg=styles.BG_MAIN)
        header.pack(fill=tk.X, pady=(0, 12))

        if self.on_back is not None:
            btn_back = tk.Button(
                header,
                text="← Volver al menú",
                font=styles.FONT_BUTTON,
                bg=styles.BG_CARD,
                fg=styles.FG_TEXT,
                activebackground=styles.ACCENT_NAV,
                activeforeground=styles.FG_TITLE,
                bd=0, relief="flat", padx=12, pady=6, cursor="hand2",
                command=self._handle_back,
            )
            btn_back.pack(anchor="w", pady=(0, 10))
            btn_back.bind("<Enter>", lambda e: btn_back.configure(bg=styles.ACCENT_NAV, fg=styles.FG_TITLE))
            btn_back.bind("<Leave>", lambda e: btn_back.configure(bg=styles.BG_CARD, fg=styles.FG_TEXT))

        tk.Label(
            header, text="Juego de la Vida", font=styles.FONT_TITLE,
            bg=styles.BG_MAIN, fg=styles.FG_TITLE, anchor="w",
        ).pack(fill=tk.X)

        tk.Label(
            header,
            text="Autómata celular de Conway. Dibuja con clic izquierdo, borra con "
                 "clic derecho, o carga un patrón y pulsa Iniciar.",
            font=styles.FONT_BODY, bg=styles.BG_MAIN, fg=styles.FG_TEXT,
            anchor="w", justify="left", wraplength=820,
        ).pack(fill=tk.X, pady=(4, 0))

    def _build_controls(self):
        bar = tk.Frame(self.container, bg=styles.BG_CARD, padx=12, pady=10,
                       highlightthickness=1, highlightbackground=styles.BORDER_COLOR)
        bar.pack(fill=tk.X, pady=(0, 12))

        self.btn_run = self._make_button(bar, "▶ Iniciar", self.toggle_run, accent=True)
        self.btn_run.pack(side=tk.LEFT, padx=(0, 8))

        self._make_button(bar, "⏭ Paso", self.step_once).pack(side=tk.LEFT, padx=(0, 8))
        self._make_button(bar, "🎲 Aleatorio", self.randomize).pack(side=tk.LEFT, padx=(0, 8))
        self._make_button(bar, "🧹 Limpiar", self.clear).pack(side=tk.LEFT, padx=(0, 16))

        # Selector de patrón
        tk.Label(bar, text="Patrón:", font=styles.FONT_BODY,
                 bg=styles.BG_CARD, fg=styles.FG_TEXT).pack(side=tk.LEFT)
        self.pattern_var = tk.StringVar(value=list(PATTERNS.keys())[0])
        opt = tk.OptionMenu(bar, self.pattern_var, *PATTERNS.keys())
        opt.configure(bg=styles.BG_INPUT, fg=styles.FG_TITLE, font=styles.FONT_BODY,
                      activebackground=styles.ACCENT_NAV, activeforeground=styles.FG_TITLE,
                      bd=0, relief="flat", highlightthickness=0, cursor="hand2")
        opt["menu"].configure(bg=styles.BG_INPUT, fg=styles.FG_TITLE,
                              activebackground=styles.ACCENT_NAV)
        opt.pack(side=tk.LEFT, padx=(6, 8))
        self._make_button(bar, "Cargar", self.load_pattern).pack(side=tk.LEFT, padx=(0, 16))

        # Velocidad
        tk.Label(bar, text="Velocidad:", font=styles.FONT_BODY,
                 bg=styles.BG_CARD, fg=styles.FG_TEXT).pack(side=tk.LEFT)
        self.speed = tk.Scale(
            bar, from_=1, to=30, orient=tk.HORIZONTAL, length=120,
            bg=styles.BG_CARD, fg=styles.FG_TEXT, troughcolor=styles.BG_INPUT,
            highlightthickness=0, bd=0, showvalue=False,
            activebackground=styles.ACCENT_LIGHT, command=self._on_speed_change,
        )
        self.speed.set(8)
        self.speed.pack(side=tk.LEFT, padx=(6, 16))

        # Contador de generaciones
        self.lbl_gen = tk.Label(bar, text="Generación: 0  ·  Vivas: 0",
                                font=styles.FONT_BUTTON, bg=styles.BG_CARD, fg=styles.ACCENT_LIGHT)
        self.lbl_gen.pack(side=tk.RIGHT)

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

    def _build_canvas(self):
        wrap = tk.Frame(self.container, bg=styles.BORDER_COLOR,
                        highlightthickness=1, highlightbackground=styles.BORDER_COLOR)
        wrap.pack(anchor="center")

        w = self.COLS * self.CELL
        h = self.ROWS * self.CELL
        self.canvas = tk.Canvas(wrap, width=w, height=h, bg=styles.BG_SIDEBAR,
                                highlightthickness=0, bd=0)
        self.canvas.pack()

        # Crear los rectángulos una sola vez; luego solo se actualiza su color.
        for r in range(self.ROWS):
            for c in range(self.COLS):
                x0, y0 = c * self.CELL, r * self.CELL
                rect = self.canvas.create_rectangle(
                    x0, y0, x0 + self.CELL, y0 + self.CELL,
                    fill=styles.BG_SIDEBAR, outline=styles.BORDER_COLOR, width=1,
                )
                self.cell_ids[r][c] = rect

        self.canvas.bind("<Button-1>", lambda e: self._paint(e, alive=True))
        self.canvas.bind("<B1-Motion>", lambda e: self._paint(e, alive=True))
        self.canvas.bind("<Button-3>", lambda e: self._paint(e, alive=False))
        self.canvas.bind("<B3-Motion>", lambda e: self._paint(e, alive=False))

    # -------------------------------------------------------------- lógica
    def _next_generation(self):
        g = self.grid
        # Conteo de vecinos toroidal usando desplazamientos (np.roll).
        neighbors = sum(
            np.roll(np.roll(g, dr, axis=0), dc, axis=1)
            for dr in (-1, 0, 1) for dc in (-1, 0, 1)
            if not (dr == 0 and dc == 0)
        )
        return ((neighbors == 3) | ((g == 1) & (neighbors == 2))).astype(np.int8)

    def step_once(self):
        new = self._next_generation()
        self.generation += 1
        self._apply_grid(new)

    def _tick(self):
        if not self.running:
            return
        self.step_once()
        self._after_id = self.container.after(self.delay_ms, self._tick)

    def toggle_run(self):
        self.running = not self.running
        if self.running:
            self.btn_run.configure(text="⏸ Pausar")
            self._tick()
        else:
            self.btn_run.configure(text="▶ Iniciar")
            self._cancel_tick()

    def _cancel_tick(self):
        if self._after_id is not None:
            self.container.after_cancel(self._after_id)
            self._after_id = None

    def randomize(self):
        self.grid = (np.random.random((self.ROWS, self.COLS)) < 0.25).astype(np.int8)
        self.generation = 0
        self._draw_full()

    def clear(self):
        self.running = False
        self.btn_run.configure(text="▶ Iniciar")
        self._cancel_tick()
        self.grid = np.zeros((self.ROWS, self.COLS), dtype=np.int8)
        self.generation = 0
        self._draw_full()

    def load_pattern(self):
        cells = PATTERNS[self.pattern_var.get()]
        self.grid = np.zeros((self.ROWS, self.COLS), dtype=np.int8)
        # Centrar el patrón en la cuadrícula.
        max_r = max(r for r, _ in cells)
        max_c = max(c for _, c in cells)
        off_r = (self.ROWS - max_r) // 2
        off_c = (self.COLS - max_c) // 2
        for r, c in cells:
            self.grid[off_r + r, off_c + c] = 1
        self.generation = 0
        self._draw_full()

    def _paint(self, event, alive):
        c = event.x // self.CELL
        r = event.y // self.CELL
        if 0 <= r < self.ROWS and 0 <= c < self.COLS:
            val = 1 if alive else 0
            if self.grid[r, c] != val:
                self.grid[r, c] = val
                self._draw_cell(r, c)
                self._update_status()

    def _on_speed_change(self, value):
        # 1..30 generaciones/segundo -> retardo en ms
        self.delay_ms = max(20, int(1000 / int(value)))

    # ------------------------------------------------------------- dibujo
    def _apply_grid(self, new_grid):
        """Actualiza solo las celdas que cambiaron respecto al estado previo."""
        changed = np.argwhere(new_grid != self.grid)
        self.grid = new_grid
        for r, c in changed:
            self._draw_cell(int(r), int(c))
        self._update_status()

    def _draw_cell(self, r, c):
        color = styles.ACCENT_LIGHT if self.grid[r, c] else styles.BG_SIDEBAR
        self.canvas.itemconfig(self.cell_ids[r][c], fill=color)

    def _draw_full(self):
        for r in range(self.ROWS):
            for c in range(self.COLS):
                self._draw_cell(r, c)
        self._update_status()

    def _update_status(self):
        self.lbl_gen.configure(
            text=f"Generación: {self.generation}  ·  Vivas: {int(self.grid.sum())}"
        )

    def _handle_back(self):
        self.running = False
        self._cancel_tick()
        if self.on_back:
            self.on_back()
