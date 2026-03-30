import tkinter as tk
from tkinter import messagebox
from interfaces.menu_principal import MenuPrincipal
import os
import sys

class VentanaCarga:
    def __init__(self, root):
        self.root = tk.Toplevel(root)
        self.root.title("Cargando...")

        self.root.configure(bg="#f0f0f0")
        self.root.overrideredirect(True)

        # Ruta adaptativa compatible con PyInstaller
        if getattr(sys, 'frozen', False):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))

        # Ruta absoluta a la imagen
        icon_path = os.path.join(base_path, "../assets/images/nuevo_pedido.png")
        icon_path = os.path.normpath(icon_path)

        # Cargar imagen
        if os.path.exists(icon_path):
            try:
                self.icon_img = tk.PhotoImage(file=icon_path)
                img_width = self.icon_img.width()
                img_height = self.icon_img.height()
            except Exception as e:
                print(f"Error cargando icono: {e}")
                self.icon_img = None
                img_width = 320
                img_height = 100
        else:
            self.icon_img = None
            img_width = 320
            img_height = 100

        # Centrar la ventana con el tamaño de la imagen
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width // 2) - (img_width // 2)
        y = (screen_height // 2) - (img_height // 2)
        self.root.geometry(f"{img_width}x{img_height}+{x}+{y}")

        if self.icon_img:
            icon_label = tk.Label(self.root, image=self.icon_img, bg="#f0f0f0")
            icon_label.pack(pady=(10, 0))


def start_main_app(root, splash):
    splash.root.destroy()
    app = MenuPrincipal(root)
    root.state('zoomed')
    root.deiconify()

def iniciar_aplicacion():
    root = tk.Tk()
    root.title("Verduras David")
    root.withdraw()

    splash = VentanaCarga(root)
    root.after(1000, lambda: start_main_app(root, splash))

    root.mainloop()

if __name__ == "__main__":
    try:
        iniciar_aplicacion()
    except Exception as e:
        messagebox.showerror("Error", f"Ocurrió un error: {e}")
