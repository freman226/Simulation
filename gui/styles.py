import tkinter as tk
from tkinter import ttk

# Paleta de Colores (Tema Oscuro "Deep Slate & Teal")
BG_MAIN = "#1e222b"        # Fondo principal
BG_SIDEBAR = "#16191f"     # Fondo barra lateral
BG_CARD = "#242933"        # Fondo de paneles o tarjetas
BG_INPUT = "#2b303c"       # Fondo de campos de entrada
FG_TEXT = "#abb2bf"        # Texto secundario/cuerpo
FG_TITLE = "#ffffff"       # Texto principal/título
ACCENT_COLOR = "#008080"   # Teal (Verde azulado) para botones/acentos
ACCENT_LIGHT = "#4db6ac"   # Teal claro para estados hover
ACCENT_NAV = "#2d323f"     # Fondo para el botón activo en la barra lateral
BORDER_COLOR = "#323846"   # Color de borde suave

# Tipografías
FONT_FAMILY = "Segoe UI"
FONT_TITLE = (FONT_FAMILY, 18, "bold")
FONT_SUBTITLE = (FONT_FAMILY, 12, "bold")
FONT_BODY = (FONT_FAMILY, 10)
FONT_CAPTION = (FONT_FAMILY, 9, "italic")
FONT_BUTTON = (FONT_FAMILY, 10, "bold")
FONT_MONO = ("Consolas", 10)

def apply_theme(root):
    """
    Configura el estilo global para los elementos ttk de Tkinter.
    """
    style = ttk.Style(root)
    # Usar tema 'clam' para que permita personalización avanzada de colores en Windows
    style.theme_use('clam')
    
    # Estilo general
    style.configure(".",
                    background=BG_MAIN,
                    foreground=FG_TEXT,
                    font=FONT_BODY,
                    bordercolor=BORDER_COLOR)
                    
    # Estilo de la tabla (Treeview)
    style.configure("Treeview",
                    background=BG_CARD,
                    foreground=FG_TEXT,
                    fieldbackground=BG_CARD,
                    rowheight=28,
                    gridcolor=BORDER_COLOR,
                    font=FONT_BODY)
                    
    style.configure("Treeview.Heading",
                    background=BG_SIDEBAR,
                    foreground=FG_TITLE,
                    font=FONT_BUTTON,
                    relief="flat",
                    padding=6)
                    
    # Cambiar el color de fila seleccionada en Treeview
    style.map("Treeview",
              background=[("selected", ACCENT_NAV)],
              foreground=[("selected", FG_TITLE)])
              
    style.map("Treeview.Heading",
              background=[("active", ACCENT_NAV)],
              foreground=[("active", FG_TITLE)])

    # Estilo de Scrollbar
    style.configure("TScrollbar",
                    gripcount=0,
                    background=BG_SIDEBAR,
                    troughcolor=BG_MAIN,
                    bordercolor=BORDER_COLOR,
                    arrowcolor=FG_TEXT)
                    
    style.map("TScrollbar",
              background=[("active", ACCENT_NAV)])
