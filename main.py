import tkinter as tk
from gui.app import RandomGenApp

def main():
    root = tk.Tk()
    
    # Crear e iniciar la aplicación
    app = RandomGenApp(root)
    
    root.mainloop()

if __name__ == "__main__":
    main()
