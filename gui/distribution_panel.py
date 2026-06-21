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
        # Top: histogram of xi
        self._histogram = HistogramCanvas(self, width=400, height=180)
        self._histogram.pack(fill=tk.BOTH, expand=True, pady=(0, 2))

        # Divider
        tk.Label(
            self, text="— Histograma rᵢ (números pseudoaleatorios) —",
            font=styles.FONT_CAPTION, bg=styles.BG_CARD, fg=styles.BORDER_COLOR,
        ).pack()

        # Bottom: histogram of raw ri values
        self._series = HistogramCanvas(self, width=400, height=180)
        self._series.pack(fill=tk.BOTH, expand=True)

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
            title=f"Histograma — {self._current_dist['name']}",
        )
        self._series.plot(self._ri, title="Histograma — rᵢ (números pseudoaleatorios)")

    def update_data(self, numbers):
        self._ri = list(numbers)
        self._on_apply()

    def clear(self):
        self._ri = []
        self._histogram._draw_empty()
        self._series._draw_empty()
