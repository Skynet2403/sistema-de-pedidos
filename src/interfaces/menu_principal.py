import tkinter as tk
from tkinter import Menu, messagebox
from tkinter import ttk
import tkinter.font as tkFont
from interfaces.gestion_clientes import GestionClientes
from interfaces.nuevo_pedido import NuevoPedido
from interfaces.ver_pedido import VerPedidos
from interfaces.inicio import Bascula
from interfaces.estados_cuenta import EstadosCuenta
from interfaces.productos import MostrarProductos
from interfaces.tickets import VerTickets

class MenuPrincipal:
    def __init__(self, root):
        self.root = root
        self.crear_menu()
        self.crear_area_trabajo()
        self.inicio()

        # Detectar cuando la ventana pierde el foco (minimizada o cambia)
        self.root.bind("<FocusOut>", self.on_focus_out)
        self.root.bind("<Visibility>", self.on_visibility_change)

    def crear_menu(self):
        """Crea la barra de menú principal."""
        # Crear barra de menú (usando Frame para compatibilidad con ttk.Menubutton)
        menu_bar = tk.Frame(self.root)
        menu_bar.pack(fill=tk.X)

        # Fuentes
        self.menu_label_font = tkFont.Font(family="Arial", size=16)
        self.submenu_font = tkFont.Font(family="Arial", size=12)

        # Configurar estilo para los Menubuttons principales
        estilo = ttk.Style()
        estilo.configure("TMenubutton", font=self.menu_label_font)

        # Menú Archivo
        archivo_button = ttk.Menubutton(menu_bar, text="Pedidos", style="TMenubutton")
        archivo_button.pack(side=tk.LEFT, padx=10)
        self.file_menu = Menu(archivo_button, tearoff=0, font=self.submenu_font)
        self.file_menu.add_command(label="Inicio", command=self.inicio, accelerator="Ctrl+I")
        self.file_menu.add_separator()
        self.file_menu.add_command(label="Nuevo pedido", command=self.crear_nuevo_pedido, accelerator="Ctrl+N")
        self.file_menu.add_separator()
        self.file_menu.add_command(label="Ver pedidos", command=self.ver_pedidos, accelerator="Ctrl+J")
        self.file_menu.add_separator()
        self.file_menu.add_command(label="Productos", command=self.productos, accelerator="Ctrl+P")
        self.file_menu.add_separator()
        self.file_menu.add_command(label="Salir", command=self.salir, accelerator="Ctrl+Q")
        archivo_button["menu"] = self.file_menu
        self.root.bind_all("<Control-i>", lambda event: self.inicio())
        self.root.bind_all("<Control-n>", lambda event: self.crear_nuevo_pedido())
        self.root.bind_all("<Control-j>", lambda event: self.ver_pedidos())
        self.root.bind_all("<Control-p>", lambda event: self.productos())
        self.root.bind_all("<Control-q>", lambda event: self.salir())

        # Menú Clientes
        clientes_button = ttk.Menubutton(menu_bar, text="Clientes", style="TMenubutton")
        clientes_button.pack(side=tk.LEFT, padx=10)
        self.clientes_menu = Menu(clientes_button, tearoff=0, font=self.submenu_font)
        self.clientes_menu.add_command(label="Añadir o ver clientes", command=self.anadir_cliente, accelerator="Ctrl+A")
        self.clientes_menu.add_separator()
        self.clientes_menu.add_command(label="Estado de cuentas", command=self.estado_cuentas, accelerator="Ctrl+E")
        self.clientes_menu.add_separator()
        self.clientes_menu.add_command(label="Tickets", command=self.tickets, accelerator="Ctrl+T")
        clientes_button["menu"] = self.clientes_menu
        self.root.bind_all("<Control-a>", lambda event: self.anadir_cliente())
        self.root.bind_all("<Control-e>", lambda event: self.estado_cuentas())
        self.root.bind_all("<Control-t>", lambda event: self.tickets())

        # Menú Ayuda
        ayuda_button = ttk.Menubutton(menu_bar, text="Ayuda", style="TMenubutton")
        ayuda_button.pack(side=tk.LEFT, padx=10)
        self.help_menu = Menu(ayuda_button, tearoff=0, font=self.submenu_font)
        self.help_menu.add_command(label="Acerca de", command=self.acerca_de)
        ayuda_button["menu"] = self.help_menu

        # Aplicar estilos después de un breve retraso para asegurar la renderización
        self.root.after(100, self.aplicar_estilos_menu, menu_bar)

    def crear_area_trabajo(self):
        """Crea el Frame para el contenido debajo del menú.""" 
        self.area_trabajo = tk.Frame(self.root)
        self.area_trabajo.pack(fill=tk.BOTH, expand=True)

        # Detener la secuencia de lectura si hay una ventana abierta
        if hasattr(self, 'frame_bascula') and isinstance(self.frame_bascula, Bascula):
            self.frame_bascula.detener_secuencia()

        # Eliminar el frame de la báscula para que quede vacío
        self.frame_bascula = tk.Frame(self.area_trabajo)
        self.frame_bascula.pack(fill=tk.X, padx=20, pady=10)

    def on_focus_out(self, event):
        """Cuando la ventana pierde el foco (se minimiza o cambia de ventana), detiene la secuencia."""
        if hasattr(self, 'frame_bascula') and isinstance(self.frame_bascula, Bascula):
            self.frame_bascula.detener_secuencia()  # Detener el proceso de la báscula

    def on_visibility_change(self, event):
        """Cuando la visibilidad cambia (por ejemplo, se minimiza), también detener el proceso."""
        if self.root.state() == "iconic":  # Si la ventana está minimizada
            if hasattr(self, 'frame_bascula') and isinstance(self.frame_bascula, Bascula):
                self.frame_bascula.detener_secuencia()  # Detener la secuencia de lectura
        else:
            # Si la ventana es restaurada, puedes reiniciar la secuencia si lo necesitas
            pass


    def aplicar_estilos_menu(self, menu_bar):
        """Aplica estilos a los menús principales después de que se muestren."""
        for button in ["Archivo", "Clientes", "Ayuda"]:
            estilo = ttk.Style()
            current_font = tkFont.Font(font=estilo.lookup(f"{button}.TMenubutton", "font"))
            temp_font = current_font.copy()
            temp_font.config(size=current_font.cget("size") + 1)
            estilo.configure(f"{button}.TMenubutton", font=temp_font)
            self.root.update_idletasks()
            estilo.configure(f"{button}.TMenubutton", font=self.menu_label_font)

    def inicio(self):
        """Muestra la interfaz de inicio en el área de trabajo.""" 
        for widget in self.area_trabajo.winfo_children():
            if isinstance(widget, Bascula):  # Verificar si el widget es una instancia de Bascula
                widget.detener_secuencia()  # Detener la secuencia de lectura si es una Bascula
            widget.destroy()
        
        # Crear una nueva instancia de Bascula
        nueva_bascula = Bascula(self.area_trabajo)
        nueva_bascula.pack(fill=tk.BOTH, expand=True)

    def crear_nuevo_pedido(self):
        """Muestra la interfaz de nuevo pedido en el área de trabajo."""
        for widget in self.area_trabajo.winfo_children():
            widget.destroy()

        # Crear y mostrar la interfaz de nuevo pedido
        self.gestion_clientes_frame = NuevoPedido(self.area_trabajo)
        self.gestion_clientes_frame.pack(fill=tk.BOTH, expand=True)

    def ver_pedidos(self):
        """Muestra la interfaz de ver pedidos en el área de trabajo.""" 
        for widget in self.area_trabajo.winfo_children():
            widget.destroy()
        VerPedidos(self.area_trabajo).pack(fill=tk.BOTH, expand=True)

    def estado_cuentas(self):
        """Muestra la interfaz de estado de cuentas en el área de trabajo.""" 
        for widget in self.area_trabajo.winfo_children():
            widget.destroy()
        EstadosCuenta(self.area_trabajo).pack(fill=tk.BOTH, expand=True)

    def salir(self):
        """Cierra la aplicación.""" 
        self.root.quit()

    def anadir_cliente(self):
        """Muestra la interfaz de gestión de clientes en el área de trabajo.""" 
        for widget in self.area_trabajo.winfo_children():
            widget.destroy()

        # Crear y mostrar la interfaz de GestionClientes
        self.gestion_clientes_frame = GestionClientes(self.area_trabajo)
        self.gestion_clientes_frame.pack(fill=tk.BOTH, expand=True)

    def productos(self):
        """Muestra la interfaz de productos en el área de trabajo.""" 
        for widget in self.area_trabajo.winfo_children():
            widget.destroy()

        # Crear y mostrar la interfaz de nuevo pedido
        self.gestion_clientes_frame = MostrarProductos(self.area_trabajo)
        self.gestion_clientes_frame.pack(fill=tk.BOTH, expand=True)

    def tickets(self):
        """Muestra la interfaz de tickets en el área de trabajo.""" 
        for widget in self.area_trabajo.winfo_children():
            widget.destroy()

        # Crear y mostrar la interfaz de nuevo pedido
        self.gestion_clientes_frame = VerTickets(self.area_trabajo)
        self.gestion_clientes_frame.pack(fill=tk.BOTH, expand=True)


    def acerca_de(self):
        """Muestra un mensaje 'Acerca de'.""" 
        messagebox.showinfo("Acerca de", "Sistema de Pedidos y Tickets\nVersión 1.0\nDesarrollado por\nJonathan de Jesús Pérez Becerra")
