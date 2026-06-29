import tkinter as tk
import gui.styles as styles


class HomeView:
    """
    Menú de inicio: muestra una tarjeta por cada proyecto del registro.
    Al hacer clic en una tarjeta habilitada se invoca on_select(project_id).
    """

    def __init__(self, parent, projects, on_select):
        self.parent = parent
        self.projects = projects
        self.on_select = on_select

        self.container = tk.Frame(parent, bg=styles.BG_MAIN, padx=40, pady=30)
        self.container.pack(fill=tk.BOTH, expand=True)

        self._build_header()
        self._build_grid()

    def _build_header(self):
        header = tk.Frame(self.container, bg=styles.BG_MAIN)
        header.pack(fill=tk.X, pady=(0, 25))

        tk.Label(
            header,
            text="Suite de Simulaciones",
            font=(styles.FONT_FAMILY, 24, "bold"),
            bg=styles.BG_MAIN,
            fg=styles.FG_TITLE,
            anchor="w",
        ).pack(fill=tk.X)

        tk.Label(
            header,
            text="Selecciona un proyecto para comenzar.",
            font=styles.FONT_BODY,
            bg=styles.BG_MAIN,
            fg=styles.FG_TEXT,
            anchor="w",
        ).pack(fill=tk.X, pady=(4, 0))

    def _build_grid(self):
        grid = tk.Frame(self.container, bg=styles.BG_MAIN)
        grid.pack(fill=tk.BOTH, expand=True)

        # Rejilla de 2 columnas
        cols = 2
        for c in range(cols):
            grid.columnconfigure(c, weight=1, uniform="cards")

        for idx, project in enumerate(self.projects):
            row, col = divmod(idx, cols)
            grid.rowconfigure(row, weight=1, uniform="cards")
            self._build_card(grid, project, row, col)

    def _build_card(self, parent, project, row, col):
        enabled = project["enabled"]
        title_fg = styles.FG_TITLE if enabled else styles.FG_TEXT
        cursor = "hand2" if enabled else "arrow"

        card = tk.Frame(
            parent,
            bg=styles.BG_CARD,
            highlightthickness=1,
            highlightbackground=styles.BORDER_COLOR,
            padx=20,
            pady=20,
            cursor=cursor,
        )
        card.grid(row=row, column=col, sticky="nsew", padx=10, pady=10)

        title = tk.Label(
            card,
            text=project["name"],
            font=styles.FONT_SUBTITLE,
            bg=styles.BG_CARD,
            fg=title_fg,
            anchor="w",
            justify="left",
        )
        title.pack(fill=tk.X)

        desc = tk.Label(
            card,
            text=project["description"],
            font=styles.FONT_BODY,
            bg=styles.BG_CARD,
            fg=styles.FG_TEXT,
            anchor="w",
            justify="left",
            wraplength=380,
        )
        desc.pack(fill=tk.X, pady=(8, 0))

        if not enabled:
            badge = tk.Label(
                card,
                text="Próximamente",
                font=styles.FONT_CAPTION,
                bg=styles.BG_CARD,
                fg=styles.ACCENT_LIGHT,
                anchor="w",
            )
            badge.pack(fill=tk.X, pady=(10, 0))
            return

        # Widgets a los que enlazar interacción (toda la tarjeta es clicable)
        clickable = [card, title, desc]

        def on_click(_event):
            self.on_select(project["id"])

        def on_enter(_event):
            for w in [card] + clickable:
                w.configure(bg=styles.ACCENT_NAV)
            title.configure(bg=styles.ACCENT_NAV)
            desc.configure(bg=styles.ACCENT_NAV)
            card.configure(highlightbackground=styles.ACCENT_LIGHT)

        def on_leave(_event):
            card.configure(bg=styles.BG_CARD, highlightbackground=styles.BORDER_COLOR)
            title.configure(bg=styles.BG_CARD)
            desc.configure(bg=styles.BG_CARD)

        for w in clickable:
            w.bind("<Button-1>", on_click)
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)
