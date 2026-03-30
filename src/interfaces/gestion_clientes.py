import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from database.models import *

class GestionClientes(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.cliente_seleccionado = None
        self.crear_interfaz()
        self.cargar_clientes()

    def crear_interfaz(self):
        # Fuente para los títulos
        titulo_font = ("Helvetica", 12, "bold")

        # Fuente para los subtitulos
        subtitulo_font = ("Helvetica", 11)

        # Frame superior para entrada de datos
        frame_entrada = tk.LabelFrame(self, text="Añadir nuevo cliente", font=titulo_font, padx=10, pady=5)
        frame_entrada.pack(fill=tk.X, padx=10, pady=5)

        # Grid para organizar las entradas
        tk.Label(frame_entrada, text="Nombre del cliente:", font=subtitulo_font).grid(row=0, column=0, pady=5, padx=5, sticky="e")
        self.entry_nombre = tk.Entry(frame_entrada, width=40)
        self.entry_nombre.grid(row=0, column=1, pady=5, padx=5)

        tk.Label(frame_entrada, text="Teléfono del cliente:", font=subtitulo_font).grid(row=1, column=0, pady=5, padx=5, sticky="e")
        self.entry_telefono = tk.Entry(frame_entrada, width=40)
        self.entry_telefono.grid(row=1, column=1, pady=5, padx=5)

        tk.Label(frame_entrada, text="Deuda del cliente:", font=subtitulo_font).grid(row=2, column=0, pady=5, padx=5, sticky="e")
        self.entry_deuda = tk.Entry(frame_entrada, width=40)
        self.entry_deuda.grid(row=2, column=1, pady=5, padx=5)

        btn_añadir = tk.Button(frame_entrada, text="Añadir cliente",
                               command=self.anadir_cliente,
                               bg="#4CAF50", fg="white",
                               padx=20)
        btn_añadir.grid(row=3, column=0, columnspan=2, pady=10)

        # Frame central para la tabla
        frame_tabla = tk.LabelFrame(self, text="Lista de clientes", font=titulo_font, padx=10, pady=5)
        frame_tabla.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Label informativo
        self.label_info = tk.Label(frame_tabla,
                                   text="Seleccione un cliente de la lista para activar las opciones",
                                   fg="#666666")
        self.label_info.pack(pady=5)

        # Crear Treeview con estilo personalizado
        style = ttk.Style()
        style.configure("Treeview", rowheight=25)  # Filas más altas para mejor legibilidad
        style.configure("Treeview.Heading", font=titulo_font)

        self.treeview = ttk.Treeview(frame_tabla,
                                     columns=("Nombre", "Teléfono", "Deuda", "Fecha de Creación"),
                                     show="headings",
                                     height=10)

        # Configurar scrollbar
        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.treeview.yview)
        self.treeview.configure(yscrollcommand=scrollbar.set)

        # Configurar columnas
        self.treeview.column("Nombre", width=200)
        self.treeview.column("Teléfono", width=150)
        self.treeview.column("Deuda", width=150)
        self.treeview.column("Fecha de Creación", width=150)

        # Configurar encabezados
        self.treeview.heading("Nombre", text="Nombre")
        self.treeview.heading("Teléfono", text="Teléfono")
        self.treeview.heading("Deuda", text="Deuda")
        self.treeview.heading("Fecha de Creación", text="Fecha de Creación")

        # Empaquetar Treeview y scrollbar
        self.treeview.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Vincular evento de selección
        self.treeview.bind('<<TreeviewSelect>>', self.on_select)

        # Frame inferior para acciones
        self.frame_acciones = tk.LabelFrame(self, text="Acciones disponibles", font=titulo_font, padx=10, pady=10)
        self.frame_acciones.pack(fill=tk.X, padx=10, pady=10)

        # Frame para el mensaje de selección
        self.frame_mensaje = tk.Frame(self.frame_acciones)
        self.frame_mensaje.pack(fill=tk.X, pady=5)

        # Label para mostrar el cliente seleccionado
        self.label_seleccion = tk.Label(self.frame_mensaje,
                                        text="Ningún cliente seleccionado",
                                        font=('Helvetica', 10))
        self.label_seleccion.pack()

        # Frame para los botones
        frame_botones = tk.Frame(self.frame_acciones)
        frame_botones.pack(pady=5)

        # Botones de acción
        self.btn_editar = tk.Button(
            frame_botones,
            text="Actualizar cliente",
            bg="#2196F3",  # Azul más suave
            fg="white",
            font=('Helvetica', 10),
            padx=20,
            pady=5,
            command=self.actualizar_cliente_seleccionado,
            state=tk.DISABLED
        )
        self.btn_editar.pack(side=tk.LEFT, padx=5)

        self.btn_eliminar = tk.Button(
            frame_botones,
            text="Eliminar cliente",
            bg="#f44336",  # Rojo más suave
            fg="white",
            font=('Helvetica', 10),
            padx=20,
            pady=5,
            command=self.eliminar_cliente_seleccionado,
            state=tk.DISABLED
        )
        self.btn_eliminar.pack(side=tk.LEFT, padx=5)

    def on_select(self, event):
        """Manejar la selección de un cliente en la tabla"""
        seleccion = self.treeview.selection()
        if seleccion:
            # Obtener el ítem seleccionado
            item = self.treeview.item(seleccion[0])
            # Guardar los datos del cliente seleccionado
            self.cliente_seleccionado = {
                'nombre': item['values'][0],
                'telefono': item['values'][1],
                'deuda': item['values'][2]
            }
            # Habilitar botones y actualizar mensaje
            self.btn_editar.config(state=tk.NORMAL)
            self.btn_eliminar.config(state=tk.NORMAL)
            self.label_seleccion.config(
                text=f"Cliente seleccionado: {self.cliente_seleccionado['nombre']} - {self.cliente_seleccionado['telefono']}",
                fg="#2196F3"
            )
        else:
            # Si no hay selección, deshabilitar botones y actualizar mensaje
            self.cliente_seleccionado = None
            self.btn_editar.config(state=tk.DISABLED)
            self.btn_eliminar.config(state=tk.DISABLED)
            self.label_seleccion.config(
                text="Ningún cliente seleccionado",
                fg="gray"
            )

    def actualizar_cliente_seleccionado(self):
        """Abrir ventana de actualización para el cliente seleccionado"""
        if self.cliente_seleccionado:
            self.abrir_ventana_actualizar(
                self.cliente_seleccionado['nombre'],
                self.cliente_seleccionado['telefono'],
                self.cliente_seleccionado['deuda']
            )

    def eliminar_cliente_seleccionado(self):
        """Eliminar el cliente seleccionado"""
        if self.cliente_seleccionado:
            self.eliminar_cliente(
                self.cliente_seleccionado['nombre'],
                self.cliente_seleccionado['telefono']
            )

    def cargar_clientes(self):
        """Cargar los clientes desde la base de datos y mostrarlos en la tabla."""
        # Limpiar la tabla actual
        for item in self.treeview.get_children():
            self.treeview.delete(item)

        # Configurar estilos para las etiquetas
        self.treeview.tag_configure("cliente_normal", font=("Helvetica", 10))

        # Obtener clientes desde la base de datos
        clientes = obtener_clientes()  # Usar la función de database.py
        for cliente in clientes:
            # Definir etiqueta
            tag = "cliente_normal"

            # Insertar cliente con la etiqueta correspondiente
            self.treeview.insert(
                "", "end",
                values=(
                    cliente["nombre"],
                    cliente["telefono"],
                    f"${cliente['deuda']:.2f}",
                    cliente["fecha_creacion"]
                ),
                tags=(tag,)  # Aplicar etiqueta
            )

        # Configurar las columnas para centrar los datos
        self.treeview.column("Nombre", anchor=tk.CENTER)
        self.treeview.column("Teléfono", anchor=tk.CENTER)
        self.treeview.column("Deuda", anchor=tk.CENTER)
        self.treeview.column("Fecha de Creación", anchor=tk.CENTER)

        # Resetear selección
        self.cliente_seleccionado = None
        self.btn_editar.config(state=tk.DISABLED)
        self.btn_eliminar.config(state=tk.DISABLED)


    def anadir_cliente(self):
        """Añadir un cliente a la base de datos."""
        nombre = self.entry_nombre.get().strip()
        telefono = self.entry_telefono.get().strip()
        deuda = self.entry_deuda.get().strip()

        if nombre and telefono and deuda:
            crear_cliente(nombre, telefono, deuda)  # Usar la función de database.py
            messagebox.showinfo("Éxito", f"Cliente '{nombre}' añadido correctamente.")

            # Limpiar el formulario después de añadir
            self.entry_nombre.delete(0, tk.END)
            self.entry_telefono.delete(0, tk.END)
            self.entry_deuda.delete(0, tk.END)

            # Recargar clientes
            self.cargar_clientes()
        else:
            messagebox.showerror("Error", "Los campos 'Nombre', 'Teléfono' y 'Deuda' son obligatorios.")

    def eliminar_cliente(self, nombre_cliente, telefono_cliente):
        """Eliminar un cliente de la base de datos."""
        if messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar al cliente '{nombre_cliente}'?"):
            id_cliente = obtener_id_cliente(nombre_cliente, telefono_cliente)  # Obtener el ID
            if id_cliente:
                try:
                    eliminar_cliente(id_cliente)  # Eliminar usando el ID
                    messagebox.showinfo("Éxito", f"Cliente '{nombre_cliente}' eliminado correctamente.")
                    self.cargar_clientes()  # Recargar la lista de clientes
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo eliminar el cliente: {e}")
            else:
                messagebox.showerror("Error", "No se pudo obtener el ID del cliente o el cliente no existe.")

    def actualizar_cliente(self, id_cliente, nuevo_nombre, nuevo_telefono, nueva_deuda):
        """Actualiza un cliente en la base de datos."""
        try:
            actualizar_cliente(id_cliente, nuevo_nombre, nuevo_telefono, nueva_deuda)  # Usar la función de database.py
            messagebox.showinfo("Éxito", f"Cliente actualizado correctamente.")
            self.ventana_actualizar.destroy()
            self.cargar_clientes()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo actualizar el cliente: {e}")

    def abrir_ventana_actualizar(self, nombre_cliente, telefono_cliente, deuda_cliente):
        """Abrir un frame para actualizar un cliente."""
        # Crear la ventana emergente para actualizar cliente
        self.ventana_actualizar = tk.Toplevel(self)
        self.ventana_actualizar.title("Actualizar cliente")

        # Definir el tamaño de la ventana
        ventana_ancho = 400
        ventana_alto = 300 
        self.ventana_actualizar.geometry(f"{ventana_ancho}x{ventana_alto}")

        # Centrar la ventana en la pantalla
        pantalla_ancho = self.winfo_screenwidth()
        pantalla_alto = self.winfo_screenheight()

        pos_x = (pantalla_ancho - ventana_ancho) // 2
        pos_y = (pantalla_alto - ventana_alto) // 2

        self.ventana_actualizar.geometry(f"{ventana_ancho}x{ventana_alto}+{pos_x}+{pos_y}")

        # Crear formulario
        tk.Label(self.ventana_actualizar, text="Nombre:").pack(pady=5)
        entry_nombre = tk.Entry(self.ventana_actualizar, width=40)
        entry_nombre.pack(pady=5)
        entry_nombre.insert(0, nombre_cliente)

        tk.Label(self.ventana_actualizar, text="Teléfono:").pack(pady=5)
        entry_telefono = tk.Entry(self.ventana_actualizar, width=40)
        entry_telefono.pack(pady=5)
        entry_telefono.insert(0, telefono_cliente)

        tk.Label(self.ventana_actualizar, text="Deuda:").pack(pady=5)
        entry_deuda = tk.Entry(self.ventana_actualizar, width=40)
        entry_deuda.pack(pady=5)
        entry_deuda.insert(0, deuda_cliente)

        def guardar_cambios():
            nuevo_nombre = entry_nombre.get().strip()
            nuevo_telefono = entry_telefono.get().strip()
            nueva_deuda = entry_deuda.get().strip()

            if nuevo_nombre and nuevo_telefono:
                try:
                    id_cliente = obtener_id_cliente(nombre_cliente, telefono_cliente)
                    if id_cliente:
                        self.actualizar_cliente(id_cliente, nuevo_nombre, nuevo_telefono, nueva_deuda)
                    else:
                        messagebox.showerror("Error", "Cliente no encontrado.")
                except Exception as e:
                    messagebox.showerror("Error", f"Error al obtener el ID del cliente: {e}")
            else:
                messagebox.showerror("Error", "Los campos 'Nombre' y 'Teléfono' son obligatorios.")

        # Botón "Guardar"
        tk.Button(self.ventana_actualizar, text="Guardar", command=guardar_cambios).pack(pady=10)

        # Botón "Cancelar" (cierra la ventana sin hacer cambios)
        tk.Button(self.ventana_actualizar, text="Cancelar", command=self.ventana_actualizar.destroy).pack(pady=5)
