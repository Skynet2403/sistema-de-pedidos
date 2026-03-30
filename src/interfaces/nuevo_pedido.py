import tkinter as tk
from tkinter import ttk, messagebox
from database.models import *
import google.generativeai as genai
from datetime import datetime, date
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, mm
import re  # Aseguramos la importación del módulo 're' para reemplazar caracteres no válidos
from utils.crear_pdf import generar_pdf

import os
import sys
from dotenv import load_dotenv

class NuevoPedido(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.detalles_pedido = []
        self.cliente_seleccionado = None
        
        # Detectar si se está ejecutando como script o como ejecutable
        if getattr(sys, 'frozen', False):
            # Si es ejecutable (.exe), usar la ruta del ejecutable
            application_path = os.path.dirname(sys.executable)
        else:
            # Si es script, usar la ruta base del proyecto (dos niveles arriba de este archivo)
            application_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

        # Construir y normalizar la ruta al .env
        env_path = os.path.abspath(os.path.join(application_path, 'env', '.env'))

        # Cargar el archivo .env
        load_dotenv(env_path)

        # Leer la API key
        api_key = os.getenv("API_KEY")

        if api_key is None:
            messagebox.showerror("Error", f"No se encontró la API Key en el archivo .env en la ruta:\n{env_path}")
            sys.exit(1)
        
        # Configurar la API Key de Gemini
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')


        self.crear_interfaz()
        self.cargar_clientes()

    def crear_interfaz(self):
        # Fuente para los títulos
        titulo_font = ("Helvetica", 12, "bold")

        # Fuente para los textos
        subtitulo_font = ("Helvetica", 11)

        # --- Frame para la selección del cliente ---
        frame_cliente = tk.LabelFrame(self, text="Seleccionar cliente", padx=20, pady=10, font= titulo_font)
        frame_cliente.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(frame_cliente, text="Cliente:", font=subtitulo_font).grid(row=0, column=0, pady=5, padx=5, sticky="e")
        self.cliente_combobox = ttk.Combobox(frame_cliente, width=30, state="readonly", font=subtitulo_font)
        self.cliente_combobox.grid(row=0, column=1, pady=5, padx=5)
        self.cliente_combobox.bind("<<ComboboxSelected>>", self.actualizar_info_cliente)

        self.label_info_cliente = tk.Label(frame_cliente, text="", font=subtitulo_font)
        self.label_info_cliente.grid(row=1, column=0, columnspan=2, pady=5, padx=5)

        # --- Frame para los detalles del pedido ---
        frame_detalles = tk.LabelFrame(self, text="Detalles del pedido", padx=20, pady=5, font=titulo_font)
        frame_detalles.pack(fill=tk.X, padx=20, pady=5)

        # --- Frame para las entradas de producto, cantidad y precio ---
        frame_entrada_detalle = tk.Frame(frame_detalles)
        frame_entrada_detalle.grid(row=0, column=0, pady=10, padx=5, sticky="ew")

        # Etiqueta y entrada para el producto
        tk.Label(frame_entrada_detalle, text="Producto:", font=subtitulo_font).grid(row=0, column=0, pady=5, padx=10, sticky="e")
        self.entry_producto = tk.Entry(frame_entrada_detalle, width=30, font=subtitulo_font)
        self.entry_producto.grid(row=0, column=1, pady=5, padx=10, sticky="w")
        self.entry_producto.focus()

        # Etiqueta y entrada para la cantidad
        tk.Label(frame_entrada_detalle, text="Cantidad:", font=subtitulo_font).grid(row=1, column=0, pady=5, padx=10, sticky="e")
        self.entry_cantidad = tk.Entry(frame_entrada_detalle, width=10, font=subtitulo_font)
        self.entry_cantidad.grid(row=1, column=1, pady=5, padx=10, sticky="w")

        # Etiqueta y entrada para el precio
        tk.Label(frame_entrada_detalle, text="Precio:", font=subtitulo_font).grid(row=2, column=0, pady=5, padx=10, sticky="e")
        self.entry_precio = tk.Entry(frame_entrada_detalle, width=10, font=subtitulo_font)
        self.entry_precio.grid(row=2, column=1, pady=5, padx=10, sticky="w")

        # --- Botones ---
        frame_botones = tk.Frame(frame_detalles)
        frame_botones.grid(row=3, column=0, pady=15, padx=50, sticky="ew")

        # Botón "Agregar al pedido" (izquierda, debajo de los textos)
        btn_agregar_detalle = tk.Button(frame_botones, text="Agregar al pedido", command=self.agregar_detalle, width=20, bg="#4CAF50", fg="white", font=("Arial", 12, "bold"))
        btn_agregar_detalle.pack(side="left", padx=50)

        # Botón "Agregar al pedido por WhatsApp" (derecha)
        btn_agregar_detalle_whatsapp = tk.Button(frame_botones, text="Agregar al pedido por WhatsApp", command=self.agregar_detalle_whatsapp, width=28, bg="#25D366", fg="white", font=("Arial", 12, "bold"))
        btn_agregar_detalle_whatsapp.pack(side="right", padx=50)

        # --- Treeview para mostrar los detalles del pedido ---
        self.treeview_detalles = ttk.Treeview(
            frame_detalles,
            columns=("Producto", "Cantidad", "Precio unitario", "Total"),
            show="headings",
            height=15  # puedes ajustar entre 4-8 según lo que quepa en tu ventana
        )        
        self.treeview_detalles.heading("Producto", text="Producto")
        self.treeview_detalles.heading("Cantidad", text="Cantidad")
        self.treeview_detalles.heading("Precio unitario", text="Precio unitario")
        self.treeview_detalles.heading("Total", text="Total")
        self.treeview_detalles.grid(row=4, column=0, pady=5, padx=5, sticky="nsew")

        # Configurar el ancho de las columnas
        self.treeview_detalles.column("Producto", width=200)
        self.treeview_detalles.column("Cantidad", width=70, anchor="center")
        self.treeview_detalles.column("Precio unitario", width=70, anchor="center")
        self.treeview_detalles.column("Total", width=70, anchor="center")

        # Configurar el estilo de los encabezados
        style = ttk.Style()
        style.configure("Treeview.Heading", font=titulo_font)

        # Scrollbar para el Treeview
        scrollbar = ttk.Scrollbar(frame_detalles, orient="vertical", command=self.treeview_detalles.yview)
        self.treeview_detalles.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=4, column=1, sticky="ns")

        # Configurar el frame_detalles para que el treeview se expanda
        frame_detalles.columnconfigure(0, weight=1)
        # frame_detalles.rowconfigure(4, weight=1)

        # --- Botones finales ---
        frame_botones_finales = tk.Frame(self)
        frame_botones_finales.pack(pady=10)

        self.btn_actualizar_pedido = tk.Button(
            frame_botones_finales,
            text="Actualizar pedido",
            command=self.actualizar_pedido_seleccionado,
            width=15,
            bg="#2196F3",
            fg="white",
            font=("Helvetica", 11),
            state=tk.DISABLED  # Inicialmente deshabilitado
        )
        self.btn_actualizar_pedido.pack(side="left", padx=20)

        self.btn_eliminar_pedido = tk.Button(
            frame_botones_finales,
            text="Eliminar seleccionado",
            command=self.eliminar_pedido_seleccionado,
            width=18,
            bg="#2196F3",
            fg="white",
            font=("Helvetica", 11),
            state=tk.DISABLED
        )
        self.btn_eliminar_pedido.pack(side="left", padx=20)

        btn_finalizar_pedido = tk.Button(frame_botones_finales, text="Finalizar pedido", command=self.finalizar_pedido, width=15, bg="#2196F3", fg="white", font=subtitulo_font)
        btn_finalizar_pedido.pack(side="left", padx=20)

        btn_limpiar = tk.Button(frame_botones_finales, text="Limpiar", command=self.limpiar_campos, width=10, bg="#f44336", fg="white", font=subtitulo_font)
        btn_limpiar.pack(side="left", padx=20)

        # Vincular el evento de selección al Treeview solo una vez
        self.treeview_detalles.bind("<ButtonRelease-1>", self.seleccionar_pedido)

        # --- Centrar los frames en la ventana ---
        self.pack_propagate(False)
        self.pack(fill=tk.BOTH, expand=True)


    def cargar_clientes(self):
        """Carga los clientes en el Combobox."""
        clientes = obtener_clientes()
        self.clientes_data = {cliente["nombre"]: cliente["telefono"] for cliente in clientes}
        nombres_clientes = list(self.clientes_data.keys())
        self.cliente_combobox['values'] = nombres_clientes
        if nombres_clientes:
            self.cliente_combobox.current(0)
            self.actualizar_info_cliente()
        else:
            self.label_info_cliente.config(text="No hay clientes registrados.", fg="red")


    def actualizar_info_cliente(self, event=None):
        """Actualiza la información del cliente seleccionado."""
        nombre_cliente = self.cliente_combobox.get()
        telefono_cliente = self.clientes_data.get(nombre_cliente, "")
        if telefono_cliente:
            self.label_info_cliente.config(text=f"Teléfono: {telefono_cliente}", fg="black")
        else:
            self.label_info_cliente.config(text="Cliente no encontrado.", fg="red")
    
    def agregar_detalle_whatsapp(self, mensaje=None):
        """
        Solicita al usuario que copie y pegue el mensaje de WhatsApp y lo procesa con Gemini.
        """

        if mensaje == None:
            # Crear un cuadro de texto para pegar el mensaje de WhatsApp
            dialog = tk.Toplevel(self)
            dialog.title("Agregar Detalle por WhatsApp")

            tk.Label(dialog, text="Copia y pega el mensaje de WhatsApp aquí:").pack(pady=5)

            text_area = tk.Text(dialog, width=50, height=10)
            text_area.pack(pady=5)

            # Establecer el foco en el cuadro de texto
            text_area.focus_set()

        def procesar_mensaje(mensaje=None):
            if mensaje == None:
                mensaje_whatsapp = text_area.get("1.0", tk.END).strip()
            else:
                mensaje_whatsapp = mensaje

            if not mensaje_whatsapp:
                messagebox.showinfo("Info", "No se ingresó ningún mensaje.")
                dialog.destroy()
                return
            
            productos = obtener_productos()  # Suponiendo que esta es tu lista de productos

            # Formateamos la lista de productos para que esté lista para el prompt
            productos_str = "\n".join([f"{producto['nombre'].title()} - {producto['precio']: .2f}" for producto in productos])


            # Crear el prompt para Gemini (igual que antes)
            prompt = f"""
            Eres un asistente altamente eficiente y preciso de la verdulería "Verduras David". Tu principal función es procesar pedidos recibidos a través de WhatsApp. Debes extraer información crucial de cada mensaje y presentarla en un formato específico, sin errores. La precisión es de suma importancia, cualquier error podría resultar en un pedido incorrecto.

            **Formato de los Mensajes de WhatsApp:**

            Los clientes enviarán mensajes con los siguientes patrones:

            *   `[Cantidad] [Producto] [Precio]` (Ejemplo: `10 Manzana 120`)
            *   `[Cantidad] [Producto] x [Precio]` (Ejemplo: `10 Manzana x 120`)
            *   `[Producto] [Cantidad] [Precio]` (Ejemplo: `Manzana 10 120`)
            *   `[Producto] [Cantidad] x [Precio]` (Ejemplo: `Manzana 10 x 120`)
            
            **Reglas Importantes:**
            - **El precio SIEMPRE debe estar al final.**  
            - **La "x" solo separa el precio y debe ser ignorada.**  
            - **Siempre debe haber una cantidad.** Si no se especifica, usa `1`.  
            - **Si el producto no está en la lista, el precio será `0`.**  
            - **Si una línea no contiene información válida, simplemente ignórala.**  

            **Tareas a seguir:**

            1. **Extracción de Datos:**  
               - Identifica `cantidad`, `producto` y `precio` en cada mensaje.  
               - Si no se proporciona un precio, asígnale `0`.  
               - Si no se proporciona una cantidad, asígnale `1`.  

            2. **Filtrado de Información Irrelevante:**  
               - **Ignora** saludos, agradecimientos, unidades (`kg`, `litros`, `bolsa`), conectores (`de`, `por`, etc.).  
               - **Ejemplo**: "Hola, quiero 2 kg de Manzana, gracias" -> Extraer `2 Manzana 0`.  
               - **Ejemplo**: "2 bolsas de Manzana" -> Extraer `2 Manzana 0`.  

            3. **Corrección de Formato Inconsistente:**  
               - Si la estructura no es clara, intenta inferir el pedido.  
               - **Ejemplo**: "Quiero 3 de Manzana" -> Extraer `3 Manzana 0`.  
               - **Ejemplo**: "Tendrá Manzana? quiero 5" -> Extraer `5 Manzana 0`.  
               - **Si una línea no contiene suficiente información, simplemente ignórala.**  

            4. **Corrección Ortográfica y Normalización:**  
               - Si el nombre del producto tiene errores comunes, corrígelos.  
               - **Ejemplo:** "jitomate" -> "Jitomate", "zanahoria" -> "Zanahoria".  

            5. **Redondeo de Cantidades:**  
               - Si la cantidad tiene decimales, **redondéala hacia arriba**.  
               - **Ejemplo:** "1.5 Manzana" -> `2 Manzana`.  

            6. **Validación de Productos:**  
               - **Verifica que el producto es una fruta o verdura usando la siguiente lista:**  

            ```python
            productos = [
                {productos_str}
            ]
            ```

               - **Si el producto está en la lista, usa su precio correspondiente.**  
               - **Si el producto NO está en la lista, asigna `0` como precio.**  
               - **Ejemplo:** Si el cliente pide "Manzana" y está en la lista con precio `16.00`, el resultado debe ser: `Cantidad Manzana 16`.  
               - **Ejemplo:** Si el cliente pide "Kiwi" pero no está en la lista, el resultado debe ser: `Cantidad Kiwi 0`.  

            **Formato de Salida:**  
            Responde **EXCLUSIVAMENTE** con el siguiente formato, sin ningún otro texto adicional:  

            ```
            [Cantidad] [Producto] [Precio]
            [Cantidad] [Producto] [Precio]
            ...
            ```

            **Ejemplo de Entrada del Cliente:**
            ```
            Hola, quiero 2.2 Manzanas x 20.
            1 platano
            y tambien 3kg de jitomate x 15 el kilo
            1.2 de cebolla
            Quiero saber si tienen miel
            ```

            **Salida Correcta:**
            ```
            3 Manzana 20
            1 Plátano 0
            3 Jitomate 15
            2 Cebolla 0
            ```

            **{mensaje_whatsapp}**

            **⚠️ IMPORTANTE:**  
            - **No añadas texto adicional, solo la lista formateada.**  
            - **Si el producto no está en la lista, asigna `0` como precio.**  
            - **Si falta la cantidad, usa `1` como valor predeterminado.**  
            - **Si el formato del mensaje es incorrecto, simplemente ignora la línea.**  
            """



            try:
                response = self.model.generate_content(prompt)
                respuesta_gemini = response.text

                detalles = self.procesar_respuesta_gemini(respuesta_gemini)
                if detalles:
                    for detalle in detalles:
                        self.detalles_pedido.append(detalle)
                    self.actualizar_treeview_detalles()

                    self.entry_producto.delete(0, tk.END)
                    self.entry_cantidad.delete(0, tk.END)
                    self.entry_precio.delete(0, tk.END)
                    self.entry_producto.focus()
                    if mensaje == None:
                        dialog.destroy()
                else:
                    messagebox.showerror("Error", "No se pudo procesar el mensaje de WhatsApp. Asegúrate de ingresar la información en el formato correcto.")
            except Exception as e:
                messagebox.showerror("Error", f"Error al procesar con Gemini: {e}")

        if mensaje == None:
            btn_procesar = tk.Button(dialog, text="Procesar", command=procesar_mensaje)
            btn_procesar.pack(pady=5)

            # Centrar la ventana de diálogo
            dialog.update_idletasks()  # Actualizar geometría
            width = dialog.winfo_width()
            height = dialog.winfo_height()
            x = (dialog.winfo_screenwidth() // 2) - (width // 2)
            y = (dialog.winfo_screenheight() // 2) - (height // 2)
            dialog.geometry(f'+{x}+{y}')
        else:
            procesar_mensaje(mensaje)
         

    def procesar_respuesta_gemini(self, respuesta):
        """
        Procesa la respuesta de Gemini para extraer los detalles del pedido.

        Args:
            respuesta (str): La respuesta generada por Gemini.

        Returns:
            list: Una lista de tuplas con los detalles del pedido (producto, cantidad, precio)
                  o None si no se puede procesar.
        """
        detalles = []
        try:
            lineas = respuesta.strip().split('\n')
            for linea in lineas:
                partes = linea.split()
                
                # Verifica que haya al menos 3 partes: cantidad, producto y precio
                if len(partes) >= 3:
                    cantidad = int(partes[0])  # La cantidad siempre es el primer valor
                    precio = int(partes[-1])   # El precio siempre es el último valor
                    
                    # El producto es todo lo que queda entre la cantidad y el precio
                    producto = ' '.join(partes[1:-1])  # Une las palabras del producto entre la cantidad y el precio
                    
                    total = cantidad * precio
                    detalles.append((producto, cantidad, precio, total))

            return detalles
        except Exception as e:
            print(f"Error al procesar la respuesta de Gemini: {e}")
            return None

    def agregar_detalle(self):
        """Agrega un detalle a la lista de detalles del pedido."""
        producto = self.entry_producto.get().strip()
        cantidad = self.entry_cantidad.get().strip()
        precio = self.entry_precio.get().strip()

        # Validar campos vacíos
        if not producto or not cantidad or not precio:
            messagebox.showerror("Error", "Los campos 'Producto', 'Cantidad' y 'Precio' son obligatorios.")
            return

        # Validar cantidad
        try:
            cantidad = int(cantidad)
            if cantidad <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "La cantidad debe ser un número entero positivo.")
            return

        # Validar precio
        try:
            precio = float(precio)
            if precio <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "El precio debe ser un número positivo.")
            return

        # Limpiar entradas
        self.entry_producto.delete(0, tk.END)
        self.entry_cantidad.delete(0, tk.END)
        self.entry_precio.delete(0, tk.END)

        # Poner el foco de nuevo en la entrada de producto
        self.entry_producto.focus()

        # Llamar a la función agregar_detalle_whatsapp y pasarle los parámetros
        self.agregar_detalle_whatsapp(mensaje=f"{cantidad} {producto} {int(precio)}")


    def actualizar_treeview_detalles(self):
        """Actualiza el treeview con los detalles del pedido."""
        # Limpiar treeview
        for row in self.treeview_detalles.get_children():
            self.treeview_detalles.delete(row)

        # Configurar el estilo general del Treeview
        style = ttk.Style()
        style.configure("Treeview", font=("Helvetica", 11))  # Fuente para las filas

        # Agregar detalles al treeview
        for detalle in self.detalles_pedido:
            self.treeview_detalles.insert("", "end", values=detalle)


    def limpiar_campos(self):
        """Limpia los campos de entrada y el treeview de detalles."""
        self.entry_producto.delete(0, tk.END)
        self.entry_cantidad.delete(0, tk.END)
        self.entry_precio.delete(0, tk.END)
        self.detalles_pedido = []
        self.actualizar_treeview_detalles()
        self.entry_producto.focus()

    def seleccionar_pedido(self, event):
        """
        Selecciona un pedido del Treeview y habilita el botón de actualización.
        """
        selected_item = self.treeview_detalles.selection()
        
        if selected_item:
            self.item_seleccionado = selected_item[0]  # Obtener el identificador del pedido seleccionado
            self.btn_actualizar_pedido.config(state=tk.NORMAL)  # Habilitar botón de actualizar
            self.btn_eliminar_pedido.config(state=tk.NORMAL)  # Habilitar botón de eliminar
        else:
            self.btn_actualizar_pedido.config(state=tk.DISABLED)  # Deshabilitar si no hay selección


    def actualizar_pedido_seleccionado(self):
        """
        Abre una ventana emergente para editar el pedido seleccionado.
        """
        if not hasattr(self, "item_seleccionado") or not self.item_seleccionado:
            messagebox.showinfo("Info", "No se ha seleccionado ningún pedido para actualizar.")
            return

        # Obtener todos los valores del producto seleccionado
        seleccionado = self.treeview_detalles.item(self.item_seleccionado)
        producto_seleccionado = seleccionado['values']  # Esto devuelve una lista completa (producto, cantidad, precio, total)

        # Crear la ventana emergente para editar los detalles
        ventana_editar = tk.Toplevel(self)
        ventana_editar.title("Editar Pedido")

        # Definir el tamaño de la ventana
        ventana_ancho = 300
        ventana_alto = 350
        ventana_editar.geometry(f"{ventana_ancho}x{ventana_alto}")

        # Centrar la ventana en la pantalla
        pantalla_ancho = self.winfo_screenwidth()
        pantalla_alto = self.winfo_screenheight()
        pos_x = (pantalla_ancho - ventana_ancho) // 2
        pos_y = (pantalla_alto - ventana_alto) // 2
        ventana_editar.geometry(f"{ventana_ancho}x{ventana_alto}+{pos_x}+{pos_y}")

        # Etiquetas y entradas para el producto, cantidad y precio
        tk.Label(ventana_editar, text="Producto:").pack(pady=5)
        entry_producto = tk.Entry(ventana_editar)
        entry_producto.insert(0, producto_seleccionado[0])
        entry_producto.pack(pady=5)

        tk.Label(ventana_editar, text="Cantidad:").pack(pady=5)
        entry_cantidad = tk.Entry(ventana_editar)
        entry_cantidad.insert(0, producto_seleccionado[1])
        entry_cantidad.pack(pady=5)

        tk.Label(ventana_editar, text="Precio Unitario:").pack(pady=5)
        entry_precio = tk.Entry(ventana_editar)
        entry_precio.insert(0, producto_seleccionado[2])
        entry_precio.pack(pady=5)

        # Función para actualizar el pedido cuando se haga clic en el botón
        def actualizar():
            producto = entry_producto.get().strip()
            cantidad = entry_cantidad.get().strip()
            precio = entry_precio.get().strip()

            if not producto or not cantidad or not precio:
                messagebox.showerror("Error", "Todos los campos deben ser completados.")
                return

            try:
                cantidad = int(cantidad)
                precio = float(precio)
                total = cantidad * precio
            except ValueError:
                messagebox.showerror("Error", "Cantidad y precio deben ser números válidos.")
                return

            # Actualizar el pedido en el Treeview
            self.treeview_detalles.item(self.item_seleccionado, values=(producto, cantidad, precio, total))

            messagebox.showinfo("Actualizado", "El pedido ha sido actualizado correctamente.")
            ventana_editar.destroy()  # Cerrar la ventana emergente

        # Botón para guardar los cambios
        btn_guardar = tk.Button(ventana_editar, text="Guardar cambios", command=actualizar)
        btn_guardar.pack(pady=20)

        # Botón para cerrar sin guardar
        btn_cancelar = tk.Button(ventana_editar, text="Cancelar", command=ventana_editar.destroy)
        btn_cancelar.pack()

    def eliminar_pedido_seleccionado(self):
        """
        Elimina el pedido seleccionado del Treeview y de los detalles del pedido.
        """
        if not hasattr(self, "item_seleccionado") or not self.item_seleccionado:
            messagebox.showinfo("Info", "No se ha seleccionado ningún pedido para eliminar.")
            return

        # Obtener el producto seleccionado
        seleccionado = self.treeview_detalles.item(self.item_seleccionado)
        producto_seleccionado = seleccionado['values'][0]  # Suponiendo que el nombre del producto está en la primera columna

        # Eliminar el pedido seleccionado del Treeview
        self.treeview_detalles.delete(self.item_seleccionado)

        # Eliminar el producto de self.detalles_pedido
        self.detalles_pedido = [detalle for detalle in self.detalles_pedido if detalle[0] != producto_seleccionado]

        self.item_seleccionado = None
        self.actualizar_treeview_detalles()  # Actualiza el Treeview con la lista actualizada de detalles

    # def generar_pdf(self, id_cliente, id_ticket, total_pedido):
    #     """Genera un PDF con formato de ticket térmico de 80mm sin espacio en blanco adicional."""
    #     try:
    #         # Obtener los detalles del ticket
    #         ticket = obtener_ticket_por_id(id_ticket)
    #         pedidos = obtener_pedidos_por_ticket(id_ticket)

    #         if not ticket:
    #             messagebox.showerror("Error", "No se encontró el ticket con el ID especificado.")
    #             return

    #         # Obtener la fecha actual
    #         fecha_ticket = date.today().strftime("%Y-%m-%d")

    #         # Crear el nombre del archivo PDF
    #         cliente_nombre = ticket.get('cliente', 'Cliente desconocido')[:50]
    #         pdf_filename = f"tickets/{cliente_nombre}/ticket_{id_ticket}_fecha_{fecha_ticket}.pdf"

    #         # Crear carpetas si no existen
    #         os.makedirs(f"tickets/{cliente_nombre}", exist_ok=True)

    #         # 📌 **Cálculo exacto de la altura del ticket**
    #         altura_encabezado = 30  # Espacio para la info del negocio
    #         altura_info_ticket = 20  # Espacio para ID, Cliente, Fecha, Total
    #         altura_por_producto = 8  # Espacio por cada producto
    #         altura_total = altura_encabezado + altura_info_ticket + (len(pedidos) * altura_por_producto) + 20  # 20mm extra para mensaje final

    #         # 📌 **Crear el PDF en formato de ticket térmico**
    #         ticket_width = 80 * mm  # 📌 Ancho de ticket de 80 mm
    #         c = canvas.Canvas(pdf_filename, pagesize=(ticket_width, altura_total * mm))

    #         # 📌 **Configurar fuentes y tamaño**
    #         c.setFont("Helvetica", 9)

    #         y_position = (altura_total - 5) * mm  # 📌 Posición inicial

    #         # 📌 **Encabezado: Nombre de la empresa, dirección y teléfono**
    #         c.setFont("Helvetica-Bold", 12)
    #         c.drawCentredString(ticket_width / 2, y_position, "Verduras DAVID")
    #         y_position -= 6 * mm
    #         c.setFont("Helvetica", 9)
    #         c.drawCentredString(ticket_width / 2, y_position, "Calle Francisco Villa #208")
    #         y_position -= 5 * mm
    #         c.drawCentredString(ticket_width / 2, y_position, "59389 La Piedad de Cabadas, Mich.")
    #         y_position -= 5 * mm
    #         c.drawCentredString(ticket_width / 2, y_position, "Tel: +523521173965")
    #         y_position -= 8 * mm

    #         # 📌 **Información del ticket**
    #         c.setFont("Helvetica-Bold", 9)
    #         c.drawString(5 * mm, y_position, f"Ticket ID: {id_ticket}")
    #         y_position -= 5 * mm
    #         c.setFont("Helvetica", 9)
    #         c.drawString(5 * mm, y_position, f"Cliente: {ticket.get('cliente', 'N/A')}")
    #         y_position -= 5 * mm
    #         c.drawString(5 * mm, y_position, f"Fecha: {fecha_ticket}")
    #         y_position -= 5 * mm
    #         c.drawString(5 * mm, y_position, f"Total: ${total_pedido:.2f}")
    #         y_position -= 7 * mm  # Espacio antes de los productos

    #         # 📌 **Título de productos**
    #         c.setFont("Helvetica-Bold", 9)
    #         c.drawString(5 * mm, y_position, "Productos:")
    #         y_position -= 6 * mm

    #         # 📌 **Listado de productos**
    #         c.setFont("Helvetica", 9)
    #         for pedido in pedidos:
    #             producto = pedido['producto']
    #             cantidad = pedido['cantidad']
    #             total = pedido['total']
    #             texto_producto = f"{producto} x{cantidad} = ${total:.2f}"
                
    #             # 📌 Ajustar posición de texto
    #             c.drawString(5 * mm, y_position, texto_producto)
    #             y_position -= 6 * mm  # Espacio entre productos

    #         # 📌 **Línea de separación antes del total**
    #         y_position -= 6 * mm
    #         c.line(5 * mm, y_position, ticket_width - 5 * mm, y_position)
    #         y_position -= 6 * mm

    #         # 📌 **Total Final**
    #         c.setFont("Helvetica-Bold", 10)
    #         c.drawString(5 * mm, y_position, f"TOTAL: ${total_pedido:.2f}")
    #         y_position -= 8 * mm  # Espacio antes del mensaje final

    #         # 📌 **Mensaje de despedida**
    #         c.setFont("Helvetica", 9)
    #         c.drawCentredString(ticket_width / 2, y_position, "¡Gracias por su compra!")
    #         y_position -= 5 * mm
    #         c.drawCentredString(ticket_width / 2, y_position, "Visítanos nuevamente")

    #         # 📌 **Guardar el PDF**
    #         c.save()
    #         messagebox.showinfo("Éxito", f"PDF generado correctamente: {pdf_filename}")

    #     except Exception as e:
    #         messagebox.showerror("Error", f"Error al generar el PDF: {e}")
    #         print("Error al generar el PDF:", e)



    def finalizar_pedido(self):
        """Finaliza el pedido y guarda los datos en la base de datos y genera un ticket."""
        nombre_cliente = self.cliente_combobox.get()

        if not nombre_cliente:
            messagebox.showerror("Error", "Debe seleccionar un cliente.")
            return

        if not self.detalles_pedido:
            messagebox.showerror("Error", "Debe agregar al menos un detalle al pedido.")
            return

        telefono_cliente = self.clientes_data.get(nombre_cliente)
        if not telefono_cliente:
            messagebox.showerror("Error", "No se pudo obtener el teléfono del cliente.")
            return

        id_cliente = obtener_id_cliente(nombre_cliente, telefono_cliente)
        if not id_cliente:
            messagebox.showerror("Error", "No se pudo obtener el ID del cliente.")
            return

        # Crear pedido y añadir deuda
        total_pedido = 0
        for producto, cantidad, precio, total in self.detalles_pedido:
            if not crear_pedido(id_cliente, producto, cantidad, precio, total):
                messagebox.showerror("Error", f"No se pudo agregar el producto '{producto}' al pedido.")
                return
            tipo_pago = 'Incremento'
            añadir_deuda(id_cliente, total)  # Registrar la deuda para el cliente
            agregar_pago(id_cliente, total, 'Incremento')
            total_pedido += total  # Acumulando el total del pedido

        # Crear un ticket en ese momento
        id_ticket = generar_ticket(id_cliente, total_pedido)  # Generamos el ticket con el total del pedido

        # Crear mensaje de éxito
        messagebox.showinfo("Éxito", f"Pedido creado y ticket generado con éxito. ID del ticket: {id_ticket}")

        # Generar el PDF con el nombre basado en la fecha
        generar_pdf(id_cliente, id_ticket, total_pedido)

        # Limpiar detalles del pedido y la interfaz:
        self.detalles_pedido = []
        
        # Limpiar manualmente el Treeview:
        for item in self.treeview_detalles.get_children():
            self.treeview_detalles.delete(item)
        
        # Limpiar la selección del cliente:
        self.cliente_combobox.set('')
