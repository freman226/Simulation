import tkinter as tk
import gui.styles as styles
from .home import HomeView
from .app import RandomGenApp
from .game_of_life import GameOfLifeApp
from .covid_sim import CovidSimApp
from .roulette_sim import RouletteSimApp


class AppShell:
    """
    Dueño de la ventana principal. Gestiona la navegación entre el menú
    de inicio (HomeView) y las distintas vistas de proyecto, intercambiándolas
    dentro de un contenedor común.
    """

    def __init__(self, root):
        self.root = root
        self.root.title("Simulaciones - Suite de Proyectos")
        self.root.geometry("1100x680")
        self.root.configure(bg=styles.BG_MAIN)
        self.root.minsize(980, 580)

        # Aplicar el tema global ttk una sola vez
        styles.apply_theme(self.root)

        # Registro de proyectos disponibles.
        # factory: callable(parent, on_back) -> objeto vista (o None si deshabilitado)
        self.projects = [
            {
                "id": "pseudorandom",
                "name": "Calculadora de Pseudoaleatorios",
                "description": "Genera y analiza estadísticamente secuencias de "
                               "números pseudoaleatorios con múltiples algoritmos.",
                "factory": lambda parent, on_back: RandomGenApp(parent, on_back),
                "enabled": True,
            },
            {
                "id": "game_of_life",
                "name": "Juego de la Vida",
                "description": "Autómata celular de Conway: dibuja patrones y "
                               "obsérvalos evolucionar generación a generación.",
                "factory": lambda parent, on_back: GameOfLifeApp(parent, on_back),
                "enabled": True,
            },
            {
                "id": "covid_sim",
                "name": "Simulación de COVID",
                "description": "Autómata celular que modela la propagación de una "
                               "epidemia: ajusta parámetros y observa la evolución "
                               "del contagio en la población.",
                "factory": lambda parent, on_back: CovidSimApp(parent, on_back),
                "enabled": True,
            },
            {
                "id": "roulette",
                "name": "Ruleta de Casino",
                "description": "Juega una ronda manual o simula miles de giros con "
                               "estrategias de apuesta (Martingala, D'Alembert, "
                               "Fibonacci) y observa la ventaja de la casa.",
                "factory": lambda parent, on_back: RouletteSimApp(parent, on_back),
                "enabled": True,
            },
        ]

        # Contenedor donde se monta la vista activa
        self.content_frame = tk.Frame(self.root, bg=styles.BG_MAIN)
        self.content_frame.pack(fill=tk.BOTH, expand=True)

        self.current_view = None
        self.show_home()

    def _clear_content(self):
        """Destruye la vista actual y limpia el contenedor."""
        for child in self.content_frame.winfo_children():
            child.destroy()
        self.current_view = None

    def show_home(self):
        self._clear_content()
        self.current_view = HomeView(
            self.content_frame,
            self.projects,
            self.show_project,
        )

    def show_project(self, project_id):
        project = next((p for p in self.projects if p["id"] == project_id), None)
        if not project or not project["enabled"] or project["factory"] is None:
            return

        self._clear_content()
        self.current_view = project["factory"](self.content_frame, self.show_home)
