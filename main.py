import tkinter as tk
from gui.shell import AppShell

def main():
    root = tk.Tk()

    # Crear e iniciar la aplicación (shell con menú de proyectos)
    app = AppShell(root)

    root.mainloop()

if __name__ == "__main__":
    main()
