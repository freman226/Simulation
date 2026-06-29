import tkinter as tk
from tkinter import messagebox
import gui.styles as styles
from algorithms.distributions import DISTRIBUTIONS, apply_distribution


class HistogramCanvas(tk.Canvas):
    """Frequency histogram drawn on a tk.Canvas — no external dependencies."""

    def __init__(self, parent, **kwargs):
        super().__init__(
            parent,
            bg=styles.BG_SIDEBAR,
            highlightthickness=1,
            highlightbackground=styles.BORDER_COLOR,
            **kwargs,
        )
        self._draw_empty()

    def _draw_empty(self):
        self.delete("all")
        w = int(self.cget("width"))
        h = int(self.cget("height"))
        self.create_text(
            w // 2, h // 2,
            text="Sin datos.\nGenera una secuencia primero.",
            fill=styles.FG_TEXT,
            font=styles.FONT_BODY,
            justify="center",
        )

    def plot_bars(self, values, title=""):
        """Bar chart: X = index (1…N), Y = value."""
        self.delete("all")
        if not values:
            self._draw_empty()
            return

        w = self.winfo_width() or int(self.cget("width"))
        h = self.winfo_height() or int(self.cget("height"))
        ml, mr, mt, mb = 48, 12, 28, 32
        pw = w - ml - mr
        ph = h - mt - mb

        n = len(values)
        vmax = max(values)
        if vmax == 0:
            vmax = 1.0

        # Title
        if title:
            self.create_text(w // 2, mt // 2, text=title,
                             fill=styles.FG_TITLE, font=styles.FONT_BODY)

        # Bars — Y axis anchored at 0
        bw = pw / n
        for i, v in enumerate(values):
            bh = (v / vmax) * ph
            x0 = ml + i * bw + 0.5
            x1 = ml + (i + 1) * bw - 0.5
            y0 = mt + ph - bh
            y1 = mt + ph
            self.create_rectangle(x0, y0, x1, y1, fill=styles.ACCENT_LIGHT, outline="")

        # Axes
        self.create_line(ml, mt, ml, mt + ph, fill=styles.FG_TEXT, width=1)
        self.create_line(ml, mt + ph, ml + pw, mt + ph, fill=styles.FG_TEXT, width=1)

        # Y-axis ticks (0 to vmax)
        for pct in (0.0, 0.25, 0.5, 0.75, 1.0):
            y = mt + ph - pct * ph
            label = f"{pct * vmax:.2f}"
            self.create_text(ml - 4, y, text=label, fill=styles.FG_TEXT,
                             font=styles.FONT_CAPTION, anchor="e")
            self.create_line(ml - 3, y, ml, y, fill=styles.FG_TEXT)

        # X-axis ticks (iteration index)
        tick_step = max(1, n // 10)
        for i in range(0, n, tick_step):
            x = ml + (i + 0.5) * bw
            self.create_text(x, mt + ph + 14, text=str(i + 1),
                             fill=styles.FG_TEXT, font=styles.FONT_CAPTION)

    def plot(self, values, title="Histograma", n_bins=10):
        self.delete("all")
        if not values:
            self._draw_empty()
            return

        w = self.winfo_width() or int(self.cget("width"))
        h = self.winfo_height() or int(self.cget("height"))
        ml, mr, mt, mb = 48, 12, 28, 32
        pw = w - ml - mr
        ph = h - mt - mb

        vmin, vmax = min(values), max(values)
        if vmin == vmax:
            vmax = vmin + 1.0

        span = vmax - vmin
        counts = [0] * n_bins
        for v in values:
            idx = int((v - vmin) / span * n_bins)
            counts[min(idx, n_bins - 1)] += 1

        max_count = max(counts) or 1

        # Title
        self.create_text(
            w // 2, mt // 2,
            text=title,
            fill=styles.FG_TITLE,
            font=styles.FONT_BODY,
        )

        # Bars
        bw = pw / n_bins
        for i, count in enumerate(counts):
            bh = (count / max_count) * ph
            x0 = ml + i * bw + 1
            x1 = ml + (i + 1) * bw - 1
            y0 = mt + ph - bh
            y1 = mt + ph
            self.create_rectangle(x0, y0, x1, y1, fill=styles.ACCENT_LIGHT, outline="")

        # Axes
        self.create_line(ml, mt, ml, mt + ph, fill=styles.FG_TEXT, width=1)
        self.create_line(ml, mt + ph, ml + pw, mt + ph, fill=styles.FG_TEXT, width=1)

        # Y-axis ticks
        for pct in (0.0, 0.25, 0.5, 0.75, 1.0):
            y = mt + ph - pct * ph
            label = str(int(pct * max_count))
            self.create_text(ml - 4, y, text=label, fill=styles.FG_TEXT,
                             font=styles.FONT_CAPTION, anchor="e")
            self.create_line(ml - 3, y, ml, y, fill=styles.FG_TEXT)

        # X-axis labels (every other bin to avoid clutter)
        bin_w_val = span / n_bins
        for i in range(n_bins + 1):
            if i % 2 == 0:
                val = vmin + i * bin_w_val
                x = ml + i * bw
                self.create_text(
                    x, mt + ph + 14,
                    text=f"{val:.2f}",
                    fill=styles.FG_TEXT,
                    font=styles.FONT_CAPTION,
                )


class DistributionPanel(tk.Frame):
    """
    Shows a histogram of transformed xi values (top) and the original ri
    time series (bottom) for the selected continuous distribution.
    """

    def __init__(self, parent):
        super().__init__(parent, bg=styles.BG_CARD, padx=8, pady=6)
        self._ri = []
        self._current_dist = DISTRIBUTIONS[0]
        self._param_entries = {}

        self._build_selector_row()
        self._build_param_row()
        self._build_canvases()

        self._select_dist(DISTRIBUTIONS[0])

    # ── Construction helpers ─────────────────────────────────────────────────

    def _build_selector_row(self):
        row = tk.Frame(self, bg=styles.BG_CARD)
        row.pack(fill=tk.X, pady=(0, 3))

        tk.Label(
            row, text="Distribución:",
            font=styles.FONT_CAPTION, bg=styles.BG_CARD, fg=styles.FG_TEXT,
        ).pack(side=tk.LEFT, padx=(0, 6))

        self._dist_buttons = {}
        for dist in DISTRIBUTIONS:
            btn = tk.Button(
                row, text=dist["name"],
                font=styles.FONT_CAPTION,
                bg=styles.BG_SIDEBAR, fg=styles.FG_TEXT,
                activebackground=styles.ACCENT_NAV,
                activeforeground=styles.FG_TITLE,
                bd=0, padx=10, pady=3, cursor="hand2",
            )
            btn.pack(side=tk.LEFT, padx=2)
            btn.bind("<Button-1>", lambda e, d=dist: self._select_dist(d))
            self._dist_buttons[dist["id"]] = btn

        btn_apply = tk.Button(
            row, text="Actualizar",
            font=styles.FONT_CAPTION,
            bg=styles.ACCENT_COLOR, fg="#ffffff",
            activebackground=styles.ACCENT_LIGHT,
            activeforeground="#ffffff",
            bd=0, padx=10, pady=3, cursor="hand2",
            command=self._on_apply,
        )
        btn_apply.pack(side=tk.RIGHT, padx=(6, 0))

    def _build_param_row(self):
        self._param_row = tk.Frame(self, bg=styles.BG_CARD)
        self._param_row.pack(fill=tk.X, pady=(0, 5))

    def _build_canvases(self):
        # Scroll container
        scroll_frame = tk.Frame(self, bg=styles.BG_CARD)
        scroll_frame.pack(fill=tk.BOTH, expand=True)

        self._scroll_canvas = tk.Canvas(
            scroll_frame, bg=styles.BG_CARD, highlightthickness=0
        )
        scrollbar = tk.Scrollbar(
            scroll_frame, orient=tk.VERTICAL,
            command=self._scroll_canvas.yview,
        )
        self._scroll_canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self._scroll_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Inner frame that holds the two histograms
        self._inner = tk.Frame(self._scroll_canvas, bg=styles.BG_CARD)
        self._inner_id = self._scroll_canvas.create_window(
            (0, 0), window=self._inner, anchor="nw"
        )

        # Histograms with fixed heights so they never get squished
        HIST_H = 220

        self._histogram = HistogramCanvas(self._inner, width=400, height=HIST_H)
        self._histogram.pack(fill=tk.X, pady=(4, 2))

        tk.Label(
            self._inner,
            text="— Entrada: números pseudoaleatorios rᵢ —",
            font=styles.FONT_CAPTION, bg=styles.BG_CARD, fg=styles.BORDER_COLOR,
        ).pack()

        self._series = HistogramCanvas(self._inner, width=400, height=HIST_H)
        self._series.pack(fill=tk.X, pady=(2, 4))

        # Update scrollregion when inner frame changes size
        self._inner.bind("<Configure>", self._on_inner_configure)
        # Stretch inner frame to match canvas width
        self._scroll_canvas.bind("<Configure>", self._on_canvas_configure)
        # Mouse-wheel scroll
        self._scroll_canvas.bind("<Enter>", self._bind_mousewheel)
        self._scroll_canvas.bind("<Leave>", self._unbind_mousewheel)

    def _on_inner_configure(self, _event=None):
        self._scroll_canvas.configure(
            scrollregion=self._scroll_canvas.bbox("all")
        )

    def _on_canvas_configure(self, event):
        self._scroll_canvas.itemconfig(self._inner_id, width=event.width)

    def _bind_mousewheel(self, _event=None):
        self._scroll_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event=None):
        self._scroll_canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        self._scroll_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ── Logic ────────────────────────────────────────────────────────────────

    def _select_dist(self, dist):
        self._current_dist = dist

        for did, btn in self._dist_buttons.items():
            if did == dist["id"]:
                btn.configure(bg=styles.ACCENT_NAV, fg=styles.FG_TITLE)
            else:
                btn.configure(bg=styles.BG_SIDEBAR, fg=styles.FG_TEXT)

        # Rebuild parameter inputs
        for widget in self._param_row.winfo_children():
            widget.destroy()
        self._param_entries = {}

        if not dist["params"]:
            # No user inputs needed — show an informational label instead
            tk.Label(
                self._param_row,
                text="a = min(rᵢ)   b = max(rᵢ)   (calculados automáticamente)",
                font=styles.FONT_CAPTION, bg=styles.BG_CARD, fg=styles.FG_TEXT,
            ).pack(side=tk.LEFT, padx=10)
        else:
            for p in dist["params"]:
                tk.Label(
                    self._param_row, text=p["label"] + ":",
                    font=styles.FONT_CAPTION, bg=styles.BG_CARD, fg=styles.FG_TEXT,
                ).pack(side=tk.LEFT, padx=(10, 2))

                entry = tk.Entry(
                    self._param_row,
                    font=styles.FONT_CAPTION,
                    bg=styles.BG_INPUT, fg=styles.FG_TITLE,
                    insertbackground=styles.FG_TITLE,
                    bd=1, relief="flat", width=6, justify="center",
                )
                entry.insert(0, p["default"])
                entry.pack(side=tk.LEFT, padx=2)
                entry.bind("<Return>", lambda e: self._on_apply())
                entry.bind("<FocusOut>", lambda e: self._on_apply())
                self._param_entries[p["name"]] = entry

        if self._ri:
            self._on_apply()

    def _get_params(self):
        params = {}
        for p in self._current_dist["params"]:
            raw = self._param_entries[p["name"]].get().strip()
            try:
                params[p["name"]] = float(raw)
            except ValueError:
                messagebox.showerror(
                    "Parámetro inválido",
                    f"'{p['label']}' debe ser un número.",
                )
                return None
        if self._current_dist["id"] == "erlang":
            params["k"] = max(1, int(params["k"]))
        if self._current_dist["id"] == "gamma":
            params["alpha"] = max(1, int(params["alpha"]))
        return params

    def _on_apply(self):
        if not self._ri:
            return
        params = self._get_params()
        if params is None:
            return

        xi = apply_distribution(self._current_dist["id"], self._ri, params)
        if not xi:
            return

        self._histogram.plot(
            xi,
            title=f"{self._current_dist['name']} — Histograma de xᵢ",
        )
        self._series.plot_bars(
            self._ri,
            title="rᵢ por iteración (números pseudoaleatorios)",
        )

    def update_data(self, numbers):
        self._ri = list(numbers)
        self._on_apply()

    def clear(self):
        self._ri = []
        self._histogram._draw_empty()
        self._series._draw_empty()
