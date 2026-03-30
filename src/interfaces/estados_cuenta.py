import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from tkinter import simpledialog
from database.models import *

class EstadosCuenta(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.cliente_seleccionado = None
        self.crear_interfaz()
        self.cargar_clientes()
        self.cargar_pagos()  # Cargar los pagos al iniciar

    def crear_interfaz(self):
        # Fuente para los títulos
        titulo_font = ("Helvetica", 12, "bold")

        # Fuente para los textos interiores (subtítulos)
        subtitulo_font = ("Helvetica", 11)

        # Frame central para la tabla de clientes
        frame_tabla = tk.LabelFrame(self, text="Clientes con su respectiva deuda", font=titulo_font, padx=10, pady=5)
        frame_tabla.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Label informativo
        self.label_info = tk.Label(frame_tabla, text="Seleccione un cliente para activar las opciones", fg="#666666", font=subtitulo_font)
        self.label_info.pack(pady=5)

        # Crear Treeview para clientes
        self.treeview = ttk.Treeview(frame_tabla, columns=("Cliente", "Deuda"), show="headings", height=10)
        self.treeview.column("Cliente", width=250, anchor="center")
        self.treeview.column("Deuda", width=150, anchor="center")
        self.treeview.heading("Cliente", text="Cliente")
        self.treeview.heading("Deuda", text="Deuda")
        self.treeview.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Asociar el evento de selección
        self.treeview.bind("<<TreeviewSelect>>", self.on_select)

        # Frame de pagos
        frame_pagos = tk.LabelFrame(self, text="Pagos realizados", font=titulo_font, padx=10, pady=5)
        frame_pagos.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Crear un frame para el "Cliente:" y el combobox alineado a la izquierda
        frame_cliente = tk.Frame(frame_pagos)
        frame_cliente.pack(anchor="w", pady=5)  # Alineado a la izquierda

        # Etiqueta para "Cliente:"
        label_cliente = tk.Label(frame_cliente, text="Cliente:", font=("Helvetica", 11))
        label_cliente.pack(side=tk.LEFT, padx=5)

        # Combobox para filtrar clientes
        self.combo_clientes = ttk.Combobox(frame_cliente, state="readonly", font=("Helvetica", 11))
        self.combo_clientes.pack(side=tk.LEFT, padx=5)
        self.combo_clientes.bind("<<ComboboxSelected>>", self.actualizar_pagos)


        # Crear Treeview para pagos
        self.treeview_pagos = ttk.Treeview(frame_pagos, columns=("Cliente", "Monto Pago", "Tipo de Pago", "Fecha Pago"), show="headings", height=10)
        self.treeview_pagos.column("Cliente", width=250, anchor="center")
        self.treeview_pagos.column("Monto Pago", width=150, anchor="center")
        self.treeview_pagos.column("Tipo de Pago", width=150, anchor="center")
        self.treeview_pagos.column("Fecha Pago", width=150, anchor="center")
        self.treeview_pagos.heading("Cliente", text="Cliente")
        self.treeview_pagos.heading("Monto Pago", text="Monto Pago")
        self.treeview_pagos.heading("Tipo de Pago", text="Tipo de Pago")
        self.treeview_pagos.heading("Fecha Pago", text="Fecha Pago")
        self.treeview_pagos.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Frame inferior para acciones
        self.frame_acciones = tk.LabelFrame(self, text="Acciones disponibles", font=titulo_font, padx=10, pady=10)
        self.frame_acciones.pack(fill=tk.X, padx=10, pady=10)

        # Crear un frame interno para los botones (centrado)
        frame_botones = tk.Frame(self.frame_acciones)
        frame_botones.pack(padx=10, pady=5)

        # Botones de acción (alineados de izquierda a derecha)
        self.btn_añadir_pago = tk.Button(
            frame_botones,
            text="Añadir pago",
            bg="#4CAF50",
            fg="white",
            font=('Helvetica', 10),
            padx=20,
            pady=5,
            command=self.añadir_pago,
            state=tk.DISABLED
        )
        self.btn_añadir_pago.pack(side=tk.LEFT, padx=10)  # Alineado a la izquierda dentro del frame

        self.btn_añadir_deuda = tk.Button(
            frame_botones,
            text="Añadir a deuda",
            bg="#f44336",
            fg="white",
            font=('Helvetica', 10),
            padx=20,
            pady=5,
            command=self.añadir_deuda,
            state=tk.DISABLED
        )
        self.btn_añadir_deuda.pack(side=tk.LEFT, padx=10)  # Alineado a la izquierda dentro del frame

        # Centrar el frame de botones
        frame_botones.update_idletasks()  # Asegurarse de que el frame se haya ajustado
        frame_botones.place(relx=0.5, rely=0.5, anchor="center")

    def cargar_clientes(self):
        """Cargar los clientes desde la base de datos y mostrar en el Treeview"""
        self.treeview.delete(*self.treeview.get_children())  # Limpiar la tabla
        clientes = obtener_clientes()  # Obtener los clientes de la base de datos
        nombres_clientes = ["Todos"]  # Opción para mostrar todos los pagos
        for cliente in clientes:
            self.treeview.insert("", "end", values=(cliente["nombre"], f"${cliente['deuda']:.2f}"))
            nombres_clientes.append(cliente["nombre"])

        # Configurar el Combobox con los nombres de clientes
        self.combo_clientes['values'] = nombres_clientes
        self.combo_clientes.current(0)  # Seleccionar "Todos" por defecto

    def cargar_pagos(self):
        """Cargar los pagos desde la base de datos y mostrarlos en el Treeview."""
        self.treeview_pagos.delete(*self.treeview_pagos.get_children())  # Limpiar la tabla
        cliente_seleccionado = self.combo_clientes.get()  # Obtener selección del cliente
        id_cliente = None
        pagos = []

        if cliente_seleccionado != "Todos":
            if ',' in cliente_seleccionado:
                # Separar nombre y teléfono si contienen una coma
                nombre_cliente, telefono_cliente = cliente_seleccionado.split(',')
                # Obtener el id_cliente usando nombre y teléfono
                id_cliente = obtener_id_cliente_por_nombre_y_telefono(nombre_cliente.strip(), telefono_cliente.strip())
            else:
                nombre_cliente = cliente_seleccionado.strip()
                id_cliente = obtener_id_cliente_por_nombre(nombre_cliente)  # Solo buscar por nombre

            if id_cliente:
                pagos = obtener_pagos_cliente(id_cliente)  # Obtener pagos para un cliente específico
            else:
                pagos = []  # Si no se pudo obtener el id_cliente, no hay pagos
        else:
            # Obtener pagos de todos los clientes
            pagos = obtener_pagos_todos_clientes()

        # Mostrar los pagos en el Treeview
        for pago in pagos:
            # Si se seleccionó "Todos", se muestra el nombre del cliente en cada fila
            if cliente_seleccionado == "Todos":
                nombre_cliente = pago['nombre_cliente']  # Obtener nombre de cliente de cada pago
            self.treeview_pagos.insert("", "end", values=(
                nombre_cliente,  # Nombre del cliente (correcto según selección)
                f"${pago['monto']:.2f}", 
                pago["tipo_pago"], 
                pago["fecha_pago"]
            ))

    def actualizar_pagos(self, event=None):
        """Actualizar la vista de pagos según el cliente seleccionado en el Combobox"""
        self.cargar_pagos()

    def on_select(self, event):
        """Manejar la selección de un estado de cuenta en la tabla"""
        seleccion = self.treeview.selection()
        if seleccion:
            item = self.treeview.item(seleccion[0])
            self.cliente_seleccionado = {'nombre': item['values'][0], 'deuda': item['values'][1]}
            self.btn_añadir_pago.config(state=tk.NORMAL)
            self.btn_añadir_deuda.config(state=tk.NORMAL)
        else:
            self.cliente_seleccionado = None
            self.btn_añadir_pago.config(state=tk.DISABLED)
            self.btn_añadir_deuda.config(state=tk.DISABLED)

    def añadir_pago(self):
        """Añadir pago al cliente seleccionado"""
        if not self.cliente_seleccionado:
            messagebox.showerror("Error", "No se ha seleccionado ningún cliente")
            return

        try:
            # Pedir monto del pago utilizando simpledialog.askstring
            monto_pago = simpledialog.askstring("Añadir Pago", f"Ingrese el monto a pagar para {self.cliente_seleccionado['nombre']}:")
            if monto_pago is None:
                return

            monto_pago = float(monto_pago)
            if monto_pago <= 0:
                raise ValueError("El monto debe ser mayor a cero.")

            # Asignar automáticamente el tipo de pago como 'Abono'
            tipo_pago = 'Abono'

            # Obtener el id del cliente
            deuda_actual = float(self.cliente_seleccionado['deuda'][1:])
            id_cliente = obtener_id_cliente_deuda(self.cliente_seleccionado['nombre'], deuda_actual)
            if id_cliente is None:
                messagebox.showerror("Error", "No se encontró el cliente.")
                return
            

            # Registrar el pago
            agregar_pago(id_cliente, monto_pago, tipo_pago)

            # Actualizar la deuda en la base de datos
            nueva_deuda = max(0, deuda_actual - monto_pago)
            agregar_deuda(id_cliente, -monto_pago)  # Restar el pago a la deuda

            # Actualizar la interfaz
            self.cargar_clientes()
            self.cargar_pagos()
            messagebox.showinfo("Éxito", "Pago añadido correctamente")
        except ValueError as ve:
            messagebox.showerror("Error", str(ve))
        except Exception as e:
            messagebox.showerror("Error", f"Ha ocurrido un error: {e}")

    def añadir_deuda(self):
        """Añadir deuda al cliente seleccionado"""
        if not self.cliente_seleccionado:
            messagebox.showerror("Error", "No se ha seleccionado ningún cliente")
            return

        try:
            # Pedir monto de deuda utilizando simpledialog.askstring
            monto_deuda = simpledialog.askstring("Añadir Deuda", f"Ingrese el monto a añadir a la deuda para {self.cliente_seleccionado['nombre']}:")
            if monto_deuda is None:
                return

            monto_deuda = float(monto_deuda)
            if monto_deuda <= 0:
                raise ValueError("El monto debe ser mayor a cero.")

            # Asignar automáticamente el tipo de pago como 'Incremento'
            tipo_pago = 'Incremento'

            # Obtener el id del cliente
            deuda_actual = float(self.cliente_seleccionado['deuda'][1:])
            id_cliente = obtener_id_cliente_deuda(self.cliente_seleccionado['nombre'], deuda_actual)
            if id_cliente is None:
                messagebox.showerror("Error", "No se encontró el cliente.")
                return

            # Registrar la deuda en la base de datos
            agregar_pago(id_cliente, monto_deuda, tipo_pago)
            agregar_deuda(id_cliente, monto_deuda)  # Sumar la deuda al cliente

            # Actualizar la interfaz
            self.cargar_clientes()
            self.cargar_pagos()
            messagebox.showinfo("Éxito", "Deuda añadida correctamente")
        except ValueError as ve:
            messagebox.showerror("Error", str(ve))
        except Exception as e:
            messagebox.showerror("Error", f"Ha ocurrido un error: {e}")
