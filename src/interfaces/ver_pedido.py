import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta
from database.models import *  # Asegúrate de importar las funciones necesarias
import pywhatkit # Instala el paquete pywhatkit con pip install pywhatkit
from collections import defaultdict
import threading

class VerPedidos(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.crear_interfaz()
        self.cargar_clientes()
        self.cargar_pedidos()

    def crear_interfaz(self):
        # Crear un estilo personalizado para las cabeceras de las columnas
        style = ttk.Style()
        style.configure("Treeview.Heading", font=("Arial", 12, "bold"))

        # --- Frame para la selección del cliente, estado y fecha --- 
        frame_cliente_estado_fecha = tk.LabelFrame(self, text="Filtrar por cliente, estado y fecha", padx=20, pady=10, font=("Arial", 12, "bold"))
        frame_cliente_estado_fecha.pack(fill=tk.X, padx=20, pady=10)

        # ComboBox de cliente
        tk.Label(frame_cliente_estado_fecha, text="Cliente:", font=("Arial", 10)).grid(row=0, column=0, pady=5, padx=5, sticky="e")
        self.cliente_combobox = ttk.Combobox(frame_cliente_estado_fecha, width=30, state="readonly", font=("Arial", 10))
        self.cliente_combobox.grid(row=0, column=1, pady=5, padx=5)
        self.cliente_combobox.bind("<<ComboboxSelected>>", self.cargar_pedidos)

        # ComboBox de estado
        tk.Label(frame_cliente_estado_fecha, text="Estado:", font=("Arial", 10)).grid(row=0, column=2, pady=5, padx=5, sticky="e")
        self.estado_combobox = ttk.Combobox(frame_cliente_estado_fecha, width=30, state="readonly", font=("Arial", 10))
        self.estado_combobox.grid(row=0, column=3, pady=5, padx=5)
        self.estado_combobox['values'] = ["Todos", "Completado", "Proceso", "Pendiente"]
        self.estado_combobox.current(3)
        self.estado_combobox.bind("<<ComboboxSelected>>", self.cargar_pedidos)

        # ComboBox de fecha
        tk.Label(frame_cliente_estado_fecha, text="Fecha:", font=("Arial", 10)).grid(row=0, column=4, pady=5, padx=5, sticky="e")
        self.fecha_combobox = ttk.Combobox(frame_cliente_estado_fecha, width=30, state="readonly", font=("Arial", 10))
        self.fecha_combobox.grid(row=0, column=5, pady=5, padx=5)
        self.fecha_combobox['values'] = ["Hoy", "Hace una semana", "Hace un mes"]
        self.fecha_combobox.current(0)
        self.fecha_combobox.bind("<<ComboboxSelected>>", self.cargar_pedidos)

        # Contenedor para ambos Treeviews
        frame_contenedor = tk.Frame(self)
        frame_contenedor.pack(fill=tk.X, padx=20, pady=0)

        # --- Frame para los pedidos ---
        frame_pedidos = tk.LabelFrame(frame_contenedor, text="Pedidos", padx=20, pady=10, font=("Arial", 12, "bold"))
        frame_pedidos.pack(fill=tk.X, pady=5)

        frame_pedidos_contenedor = tk.Frame(frame_pedidos)
        frame_pedidos_contenedor.pack(fill=tk.X)

        self.treeview_pedidos = ttk.Treeview(
            frame_pedidos_contenedor,
            columns=("ID", "Cliente", "Producto", "Cantidad", "Precio", "Fecha", "Estado"),
            show="headings",
            selectmode="extended",
            height=11
        )

        for col in ("ID", "Cliente", "Producto", "Cantidad", "Precio", "Fecha", "Estado"):
            self.treeview_pedidos.heading(col, text=col)
            self.treeview_pedidos.column(col, anchor="center")

        self.treeview_pedidos.pack(fill=tk.BOTH, expand=True, side="left")

        scrollbar_pedidos = ttk.Scrollbar(frame_pedidos_contenedor, orient="vertical", command=self.treeview_pedidos.yview)
        self.treeview_pedidos.configure(yscrollcommand=scrollbar_pedidos.set)
        scrollbar_pedidos.pack(side="right", fill="y")

        # --- Frame para el resumen de productos ---
        frame_resumen = tk.LabelFrame(frame_contenedor, text="Resumen de productos", padx=20, pady=10, font=("Arial", 12, "bold"))
        frame_resumen.pack(fill=tk.X, pady=(0, 5))

        frame_resumen_contenedor = tk.Frame(frame_resumen)
        frame_resumen_contenedor.pack(fill=tk.X)

        self.treeview_resumen = ttk.Treeview(
            frame_resumen_contenedor,
            columns=("Producto", "Cantidad total", "Precio unitario", "Total"),
            show="headings",
            height=11
        )

        for col in ("Producto", "Cantidad total", "Precio unitario", "Total"):
            self.treeview_resumen.heading(col, text=col)
            self.treeview_resumen.column(col, anchor="center")

        self.treeview_resumen.pack(fill=tk.BOTH, expand=True, side="left", pady=0)

        scrollbar_resumen = ttk.Scrollbar(frame_resumen_contenedor, orient="vertical", command=self.treeview_resumen.yview)
        self.treeview_resumen.configure(yscrollcommand=scrollbar_resumen.set)
        scrollbar_resumen.pack(side="right", fill="y")

        # --- Frame para los botones de acción ---
        frame_acciones = tk.Frame(self)
        frame_acciones.pack(pady=5)

        btn_whatsapp = tk.Button(
            frame_acciones,
            text="Enviar por WhatsApp",
            command=self.enviar_pedido_whatsapp,
            width=25,
            bg="#25D366",
            fg="white",
            font=("Arial", 12, "bold")
        )
        btn_whatsapp.pack(side="left", padx=15)

        btn_marcar_todos = tk.Button(
            frame_acciones,
            text="Marcar todos como completados",
            command=self.marcar_todos_completados,
            width=25,
            height=1,
            padx=8,
            pady=4,
            bg="#FF9800",
            fg="white",
            font=("Arial", 12, "bold")
        )
        btn_marcar_todos.pack(side="left", padx=15)

        self.btn_actualizar = tk.Button(
            frame_acciones,
            text="Selecciona un pedido",
            state="disabled",
            command=self.actualizar_estado_multiples,
            width=25,
            height=1,
            padx=6,
            pady=2,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 12, "bold")
        )
        self.btn_actualizar.pack(side="left", padx=15)

        self.btn_cancelar = tk.Button(
            frame_acciones,
            text="Cancelar pedido",
            state="disabled",
            command=self.cancelar_pedido,
            width=25,
            height=1,
            padx=6,
            pady=2,
            bg="#F44336",
            fg="white",
            font=("Arial", 12, "bold")
        )
        self.btn_cancelar.pack(side="left", padx=15)

        self.treeview_pedidos.bind("<ButtonRelease-1>", self.habilitar_boton_actualizar)


    def cargar_clientes(self):
        """Carga los clientes en el Combobox.""" 
        clientes = obtener_clientes()
        nombres_clientes = [cliente["nombre"] for cliente in clientes]
        nombres_clientes.insert(0, "Todos")
        self.cliente_combobox['values'] = nombres_clientes
        self.cliente_combobox.current(0)
    
    def cargar_pedidos(self, event=None):
        """Ejecuta la carga de pedidos en un hilo separado para evitar bloqueos en la UI."""
        threading.Thread(target=self._cargar_pedidos, daemon=True).start()

    def _cargar_pedidos(self):
        """Carga los pedidos en el Treeview, aplicando filtros de cliente, estado y fecha sin bloquear la UI."""
        cliente_seleccionado = self.cliente_combobox.get()
        estado_seleccionado = self.estado_combobox.get()
        fecha_seleccionada = self.fecha_combobox.get()

        # Limpiar el Treeview antes de cargar nuevos datos
        self.treeview_pedidos.delete(*self.treeview_pedidos.get_children())
        self.treeview_resumen.delete(*self.treeview_resumen.get_children())

        # Obtener la fecha de corte según el filtro seleccionado
        fecha_inicio = datetime.today().date()
        if fecha_seleccionada == "Hace una semana":
            fecha_inicio -= timedelta(weeks=1)
        elif fecha_seleccionada == "Hace un mes":
            fecha_inicio -= timedelta(days=31)

        # Obtener pedidos desde la base de datos
        pedidos = obtener_pedidos_con_parametros(cliente_seleccionado, estado_seleccionado, fecha_inicio)

        # Si no hay pedidos, detener la ejecución
        if not pedidos:
            return  

        # Construcción de datos optimizada
        pedidos_data = []
        resumen_productos = {}

        for pedido in pedidos:
            # Acceder a los valores del diccionario correctamente
            id_pedido = pedido["id"]
            nombre_cliente = pedido["nombre_cliente"]
            producto = pedido["producto"]
            cantidad = pedido["cantidad"]
            precio = pedido["precio"]
            fecha_pedido = pedido["fecha_pedido"]
            estado = pedido["estado"]

            # 🔹 Convertir `fecha_pedido` a datetime si es un string
            if isinstance(fecha_pedido, str):  
                try:
                    fecha_pedido = datetime.strptime(fecha_pedido, "%Y-%m-%d %H:%M:%S")
                except ValueError:
                    try:
                        fecha_pedido = datetime.strptime(fecha_pedido, "%Y-%m-%d")
                    except ValueError:
                        pass  # Si la conversión falla, dejar el valor original

            # Agregar a la lista de datos para Treeview
            pedidos_data.append((
                id_pedido, nombre_cliente, producto, cantidad, precio,
                fecha_pedido.strftime("%Y-%m-%d %H:%M:%S") if isinstance(fecha_pedido, datetime) else fecha_pedido, 
                estado
            ))

            # Acumular cantidades en resumen de productos
            if producto in resumen_productos:
                resumen_productos[producto][0] += cantidad
            else:
                resumen_productos[producto] = [cantidad, precio]

        # Insertar pedidos en una sola operación
        for data in pedidos_data:
            self.treeview_pedidos.insert("", "end", values=data)

        # Insertar resumen de productos
        cantidad_total_general, total_general = 0, 0

        for producto, (cantidad_total, precio_unitario) in resumen_productos.items():
            total = cantidad_total * precio_unitario
            cantidad_total_general += cantidad_total
            total_general += total
            self.treeview_resumen.insert("", "end", values=(producto, cantidad_total, f"{precio_unitario:.2f}", f"{total:.2f}"))

        # Agregar fila de totales
        self.treeview_resumen.insert("", "end", values=("", "", "", ""))
        self.treeview_resumen.insert("", "end", values=("Cantidad de productos", cantidad_total_general, "Total general", f"{total_general:.2f}"), tags=("bold",))

        # Ordenar automáticamente la columna "Producto"
        #self.ordenar_resumen("Producto")

    def habilitar_boton_actualizar(self, event):
        """Habilita el botón para actualizar el estado cuando se selecciona un pedido.""" 
        seleccion = self.treeview_pedidos.selection()
        if seleccion:
            self.btn_actualizar.config(state="normal", text="Marcar como 'Completado'")
            self.btn_cancelar.config(state="normal", text="Cancelar Pedido")  # Habilitar el botón de cancelar

    def cancelar_pedido(self):
        """Cancela el pedido seleccionado.""" 
        seleccion = self.treeview_pedidos.selection()
        if seleccion:
            id_pedido = self.treeview_pedidos.item(seleccion[0])["values"][0]
            cliente = self.treeview_pedidos.item(seleccion[0])["values"][1]
            producto = self.treeview_pedidos.item(seleccion[0])["values"][2]
            if messagebox.askyesno("Confirmar", f"¿Seguro que quieres cancelar el pedido del producto de {producto} del cliente {cliente}?"):
                try:
                    cancelar_pedido(id_pedido)  # Llamar a la función cancelar_pedido
                    messagebox.showinfo("Éxito", f"Pedido ID {id_pedido} cancelado exitosamente.")
                    self.cargar_pedidos()  # Recargar los pedidos
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo cancelar el pedido: {str(e)}")
        else:
            messagebox.showwarning("Advertencia", "Por favor, selecciona un pedido para cancelar.")

    def actualizar_estado_multiples(self):
        """Actualiza el estado de los pedidos seleccionados.""" 
        seleccion = self.treeview_pedidos.selection()
        if seleccion:
            ids_pedidos = [self.treeview_pedidos.item(item)["values"][0] for item in seleccion]
            if messagebox.askyesno("Confirmar", f"¿Seguro que quieres cambiar el estado de {len(ids_pedidos)} pedidos seleccionados?"):
                for id_pedido in ids_pedidos:
                    if not actualizar_estado_pedido(id_pedido, "Completado"):
                        messagebox.showerror("Error", f"No se pudo actualizar el estado del pedido ID {id_pedido}.")
                        return
                messagebox.showinfo("Éxito", "Estados de los pedidos seleccionados actualizados correctamente.")
                self.cargar_pedidos()
        else:
            messagebox.showwarning("Advertencia", "Por favor, selecciona al menos un pedido para actualizar su estado.")

    def marcar_todos_completados(self):
        """Marca todos los pedidos como completados.""" 
        if messagebox.askyesno("Confirmar", "¿Seguro que quieres marcar TODOS los pedidos como completados?"):
            if marcar_todos_completados():
                messagebox.showinfo("Éxito", "Todos los pedidos han sido marcados como completados.")
                self.cargar_pedidos()
            else:
                messagebox.showerror("Error", "Hubo un problema al marcar los pedidos como completados.")


    def enviar_pedido_whatsapp(self):
        # Solicitar el número de teléfono sin mostrar +52 al cliente
        numero = simpledialog.askstring("Enviar por WhatsApp", "Ingrese el número de teléfono:")
        if not numero:
            return
        numero = f"+52{numero}"  # Añadir automáticamente el prefijo +52

        # Obtener todos los pedidos
        pedidos_seleccionados = [self.treeview_pedidos.item(item)["values"] for item in self.treeview_pedidos.get_children()]

        if not pedidos_seleccionados:
            messagebox.showinfo("Sin pedidos", "No hay pedidos para enviar.")
            return

        # Filtrar solo los pedidos con estado 'Pendiente'
        pedidos_pendientes = [pedido for pedido in pedidos_seleccionados if pedido[6] == "Pendiente"]

        if not pedidos_pendientes:
            messagebox.showinfo("Sin pedidos pendientes", "No hay pedidos pendientes para enviar.")
            return

        # Agrupar productos y sumar las cantidades
        resumen_productos = defaultdict(int)
        ids_pedidos = []

        for pedido in pedidos_pendientes:
            producto = pedido[2]  # Nombre del producto
            cantidad = int(float(pedido[3]))  # Convertir la cantidad a entero
            resumen_productos[producto] += cantidad
            ids_pedidos.append(pedido[0])  # Asume que el ID del pedido está en la primera posición

        # Crear el mensaje agrupado
        mensaje = "Resumen de pedidos:\n\n"
        total = 0

        productos_ordenados = sorted(resumen_productos.items(), key=lambda x: x[0])

        for producto, cantidad in productos_ordenados:
            mensaje += f"{cantidad} {producto}\n"
            total += cantidad

        mensaje += f"\nTotal de productos: {total}"

        # Enviar el mensaje por WhatsApp
        try:
            pywhatkit.sendwhatmsg_instantly(numero, mensaje)

            # Confirmar el envío antes de actualizar el estado
            messagebox.showinfo("Éxito", "Mensaje enviado correctamente.")

            # Actualizar el estado de los pedidos a 'Proceso' en la base de datos
            for id_pedido in ids_pedidos:
                if not actualizar_estado_pedido(id_pedido, "Proceso"):
                    print(f"No se pudo actualizar el estado del pedido con ID: {id_pedido}")

            # Actualizar el estado en el Treeview
            for item in self.treeview_pedidos.get_children():
                valores = self.treeview_pedidos.item(item)["values"]
                if valores[0] in ids_pedidos and valores[6] == "Pendiente":
                    # Actualiza el estado en el Treeview
                    valores[6] = "Proceso"
                    self.treeview_pedidos.item(item, values=valores)

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo enviar el mensaje: {str(e)}")


    def ordenar_resumen(self, columna, reverso=False):
        """Ordena los productos en el Treeview de resumen por la columna especificada, 
        asegurando que los espacios en blanco queden entre los productos y el total general."""
        
        # Obtener todos los elementos excepto la fila de total general
        items = [item for item in self.treeview_resumen.get_children()]
        
        # Separar la fila de total general
        total_general_item = None
        espacio_vacio_item = None

        for item in items:
            valor_columna = self.treeview_resumen.set(item, columna)
            
            if valor_columna == "Cantidad de productos":
                total_general_item = item
            elif valor_columna == "":
                espacio_vacio_item = item

        # Eliminar los elementos que no deben ser ordenados
        items = [item for item in items if item != total_general_item and item != espacio_vacio_item]
        
        # Obtener los datos de la columna y ordenar alfabéticamente
        datos = [(self.treeview_resumen.set(item, columna), item) for item in items]
        datos.sort(key=lambda x: x[0] if x[0] != "" else "ZZZZ", reverse=reverso)  # Para asegurar que el espacio quede al final

        # Reordenar los elementos en el Treeview
        for index, (_, item) in enumerate(datos):
            self.treeview_resumen.move(item, "", index)

        # Mover la fila de total general al final
        if total_general_item:
            self.treeview_resumen.move(total_general_item, "", "end")
        
        # Mover el espacio vacío entre los productos y el total general
        if espacio_vacio_item:
            self.treeview_resumen.move(espacio_vacio_item, "", len(datos))

        # Alternar el orden para la próxima vez
        self.treeview_resumen.heading(columna, command=lambda: self.ordenar_resumen(columna, not reverso))
