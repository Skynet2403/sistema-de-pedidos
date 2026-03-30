import tkinter as tk
from tkinter import messagebox, ttk
from database.models import *

class MostrarProductos(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.producto_seleccionado = None
        self.configure(bg="#ffffff")  # Fondo blanco
        self.crear_interfaz()

    def crear_interfaz(self):
        tk.Label(self, text="Lista de Productos", font=("Helvetica", 18, "bold"), bg="#ffffff", fg="#333", pady=10).pack(fill=tk.X)

        # Frame para el Treeview
        frame_lista = tk.Frame(self, bg="#ffffff", bd=2, relief=tk.GROOVE)
        frame_lista.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        # Crear un estilo para las cabeceras
        style = ttk.Style(self)
        style.configure("Treeview.Heading", font=("Helvetica", 14, "bold"))
        style.configure("Treeview", font=("Helvetica", 12), rowheight=30)  # Cambiar el tamaño de la fuente y la altura de las filas

        # Treeview para la lista de productos
        self.treeview_productos = ttk.Treeview(frame_lista, columns=("ID", "Nombre", "Precio"), show="headings", selectmode="browse")
        self.treeview_productos.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        # Configuración de las columnas
        self.treeview_productos.heading("ID", text="ID", anchor="center")
        self.treeview_productos.heading("Nombre", text="Nombre", anchor="center")
        self.treeview_productos.heading("Precio", text="Precio", anchor="center")

        # Redimensionar columnas
        self.treeview_productos.column("ID", width=80, anchor="center")  # Columna ID con un ancho más pequeño
        self.treeview_productos.column("Nombre", width=250, anchor="center")  # Columna Nombre más ancha
        self.treeview_productos.column("Precio", width=150, anchor="center")  # Columna Precio más ancha

        self.treeview_productos.bind("<ButtonRelease-1>", self.habilitar_botones)

        # Frame para los botones
        frame_botones = tk.Frame(self, bg="#ffffff")
        frame_botones.pack(pady=10)

        # Botón de Agregar Producto
        self.btn_agregar = tk.Button(frame_botones, text="Agregar Producto", command=self.mostrar_agregar_producto, font=("Helvetica", 12), bg="#2196f3", fg="white", padx=10, pady=5, relief=tk.RAISED)
        self.btn_agregar.pack(side=tk.LEFT, padx=10)

        # Botón de Editar Producto
        self.btn_editar = tk.Button(frame_botones, text="Editar Producto", command=self.editar_producto, state=tk.DISABLED, font=("Helvetica", 12), bg="#ff9800", fg="white", padx=10, pady=5, relief=tk.RAISED)
        self.btn_editar.pack(side=tk.LEFT, padx=10)

        # Botón de Eliminar Producto
        self.btn_eliminar = tk.Button(frame_botones, text="Eliminar Producto", command=self.eliminar_producto, state=tk.DISABLED, font=("Helvetica", 12), bg="#f44336", fg="white", padx=10, pady=5, relief=tk.RAISED)
        self.btn_eliminar.pack(side=tk.LEFT, padx=10)

        self.cargar_productos()

    def cargar_productos(self):
        # Limpiar el Treeview
        for row in self.treeview_productos.get_children():
            self.treeview_productos.delete(row)

        productos = obtener_productos()
        for producto in productos:
            # Insertar cada producto como una fila
            self.treeview_productos.insert("", "end", values=(producto['id'], producto['nombre'], f"${producto['precio']: .2f}"))

    def habilitar_botones(self, event):
        seleccion = self.treeview_productos.selection()
        if seleccion:
            self.btn_editar.config(state=tk.NORMAL)
            self.btn_eliminar.config(state=tk.NORMAL)
        else:
            self.btn_editar.config(state=tk.DISABLED)
            self.btn_eliminar.config(state=tk.DISABLED)

    def editar_producto(self):
        seleccion = self.treeview_productos.selection()
        if not seleccion:
            return

        item = self.treeview_productos.item(seleccion[0])
        id_producto = item['values'][0]  # Obtenemos el ID del producto
        nombre_producto = item['values'][1]  # Nombre del producto
        precio_producto = item['values'][2]  # Precio del producto (con formato "$xx.xx")
        
        # Eliminar el símbolo "$" y convertir el precio a un número
        precio_producto = float(precio_producto.replace('$', '').strip())

        # Crear ventana emergente para editar producto
        ventana_editar = tk.Toplevel(self)
        ventana_editar.title("Editar Producto")
        
        # Definir tamaño de la ventana
        ventana_ancho = 300
        ventana_alto = 250
        
        # Obtener las dimensiones de la pantalla
        pantalla_ancho = self.parent.winfo_screenwidth()
        pantalla_alto = self.parent.winfo_screenheight()
        
        # Calcular la posición de la ventana para centrarla
        pos_x = int((pantalla_ancho - ventana_ancho) / 2)
        pos_y = int((pantalla_alto - ventana_alto) / 2)

        # Establecer la geometría de la ventana centrada
        ventana_editar.geometry(f"{ventana_ancho}x{ventana_alto}+{pos_x}+{pos_y}")
        ventana_editar.configure(bg="#ffffff")

        # Campos para editar
        tk.Label(ventana_editar, text="Nuevo Nombre:", font=("Helvetica", 12), bg="#ffffff").pack(pady=5)
        entry_nombre = tk.Entry(ventana_editar, font=("Helvetica", 12), width=25)
        entry_nombre.insert(0, nombre_producto)  # Insertar el nombre actual en el campo
        entry_nombre.pack(pady=5)

        tk.Label(ventana_editar, text="Nuevo Precio:", font=("Helvetica", 12), bg="#ffffff").pack(pady=5)
        entry_precio = tk.Entry(ventana_editar, font=("Helvetica", 12), width=25)
        entry_precio.insert(0, precio_producto)  # Insertar el precio actual en el campo
        entry_precio.pack(pady=5)

        # Función para guardar cambios
        def guardar_cambios():
            nuevo_nombre = entry_nombre.get()
            nuevo_precio = entry_precio.get()
            if nuevo_nombre and nuevo_precio:
                try:
                    nuevo_precio = float(nuevo_precio)
                    actualizar_producto(id_producto, nuevo_nombre, nuevo_precio)
                    self.cargar_productos()
                    ventana_editar.destroy()
                except ValueError:
                    messagebox.showerror("Error", "El precio debe ser un número válido")
            else:
                messagebox.showerror("Error", "Todos los campos son obligatorios")

        # Función para cancelar la edición
        def cancelar_edicion():
            ventana_editar.destroy()

        # Botones de Guardar y Cancelar
        tk.Button(ventana_editar, text="Guardar", font=("Helvetica", 12), bg="#4CAF50", fg="white", command=guardar_cambios).pack(pady=10)
        tk.Button(ventana_editar, text="Cancelar", font=("Helvetica", 12), bg="#f44336", fg="white", command=cancelar_edicion).pack(pady=5)

        ventana_editar.mainloop()

    def mostrar_agregar_producto(self):
        """ Muestra una ventana emergente para agregar un nuevo producto con botones de Aceptar y Cancelar """
        
        # Crear ventana emergente
        ventana_agregar = tk.Toplevel(self)
        ventana_agregar.title("Agregar Producto")

        # Definir tamaño de la ventana
        ventana_ancho = 300
        ventana_alto = 250

        # Obtener las dimensiones de la pantalla
        pantalla_ancho = self.parent.winfo_screenwidth()
        pantalla_alto = self.parent.winfo_screenheight()

        # Calcular la posición de la ventana para centrarla
        pos_x = int((pantalla_ancho - ventana_ancho) / 2)
        pos_y = int((pantalla_alto - ventana_alto) / 2)

        # Establecer la geometría de la ventana centrada
        ventana_agregar.geometry(f"{ventana_ancho}x{ventana_alto}+{pos_x}+{pos_y}")
        ventana_agregar.configure(bg="#ffffff")

        # Campos para ingresar datos
        tk.Label(ventana_agregar, text="Nombre del Producto:", font=("Helvetica", 12), bg="#ffffff").pack(pady=5)
        entry_nombre = tk.Entry(ventana_agregar, font=("Helvetica", 12), width=25)
        entry_nombre.pack(pady=5)

        tk.Label(ventana_agregar, text="Precio del Producto:", font=("Helvetica", 12), bg="#ffffff").pack(pady=5)
        entry_precio = tk.Entry(ventana_agregar, font=("Helvetica", 12), width=25)
        entry_precio.pack(pady=5)

        # Función para guardar el nuevo producto
        def guardar_producto():
            nombre_producto = entry_nombre.get().strip()
            precio_producto = entry_precio.get().strip()

            if not nombre_producto:
                messagebox.showerror("Error", "El nombre del producto no puede estar vacío")
                return
            
            try:
                precio_producto = float(precio_producto)
                if precio_producto < 0:
                    raise ValueError("El precio no puede ser negativo")
            except ValueError:
                messagebox.showerror("Error", "El precio debe ser un número válido y no negativo")
                return

            # Llamar a la función de la base de datos para agregar el producto
            agregar_producto(nombre_producto, precio_producto)
            self.cargar_productos()
            ventana_agregar.destroy()

        # Función para cancelar la acción y cerrar la ventana
        def cancelar():
            ventana_agregar.destroy()

        # Frame para los botones
        frame_botones = tk.Frame(ventana_agregar, bg="#ffffff")
        frame_botones.pack(pady=10)

        # Botón Aceptar (Guardar)
        tk.Button(frame_botones, text="Aceptar", font=("Helvetica", 12), bg="#4CAF50", fg="white", command=guardar_producto).pack(side=tk.LEFT, padx=10)

        # Botón Cancelar
        tk.Button(frame_botones, text="Cancelar", font=("Helvetica", 12), bg="#f44336", fg="white", command=cancelar).pack(side=tk.LEFT, padx=10)

        ventana_agregar.mainloop()
        

    def eliminar_producto(self):
        seleccion = self.treeview_productos.selection()
        if not seleccion:
            return

        item = self.treeview_productos.item(seleccion[0])
        id_producto = item['values'][0]  # Obtenemos el ID del producto

        respuesta = messagebox.askyesno("Confirmar Eliminación", f"¿Está seguro de que desea eliminar el producto con ID {id_producto}?")
        if respuesta:
            eliminar_producto(id_producto)
            self.cargar_productos()
