import tkinter as tk
from tkinter import ttk
import serial
import serial.tools.list_ports
import threading
import time
import re
from database.models import *
from utils.crear_pdf import generar_pdf

class Bascula(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.evento_detencion = threading.Event()  # Añadir evento de detención

        # Fuente para los títulos
        titulo_font = ("Helvetica", 12, "bold")

        # Fuente para los textos interiores (subtítulos)
        subtitulo_font = ("Helvetica", 11)

        # Inicializar variables de comunicación serial para cada báscula
        self.basculas = {
            "Báscula 1": {"serial": None, "puerto": tk.StringVar(), "peso": tk.StringVar(value="0"), "precio": tk.StringVar(value="0"), "total": tk.StringVar(value="0"), "tree_id": None, "conectado": False},
            "Báscula 2": {"serial": None, "puerto": tk.StringVar(), "peso": tk.StringVar(value="0"), "precio": tk.StringVar(value="0"), "total": tk.StringVar(value="0"), "tree_id": None, "conectado": False}
        }

        # Configuración de la ventana
        self.frame = tk.Frame(self)
        self.frame.pack(fill=tk.BOTH, expand=True)

        # Crear contenedor para las básculas
        self.basculas_frame = tk.Frame(self.frame)
        self.basculas_frame.pack(pady=20, fill=tk.X)

        # Configurar la grilla para centrar los frames de las básculas
        self.basculas_frame.grid_columnconfigure(0, weight=1)
        self.basculas_frame.grid_columnconfigure(1, weight=0)
        self.basculas_frame.grid_columnconfigure(2, weight=0)
        self.basculas_frame.grid_columnconfigure(3, weight=1)

        # Crear los frames de las básculas y colocarlos en la grid
        self.bascula1_frame = self.create_bascula_frame("Báscula 1")
        self.bascula1_frame.grid(row=0, column=1, padx=10, pady=10)

        self.bascula2_frame = self.create_bascula_frame("Báscula 2")
        self.bascula2_frame.grid(row=0, column=2, padx=10, pady=10)

        # Crear el Treeview para mostrar los pedidos
        self.treeview = ttk.Treeview(self.frame,
                                    columns=("Peso", "Precio", "Total"),
                                    show="headings",
                                    height=5)

        # ─── Estilo mínimo: fuente más grande y filas algo más altas ───────────────
        style = ttk.Style()
        style.configure("Treeview",
                        font=("Helvetica", 12),
                        rowheight=24)
        style.configure("Treeview.Heading",
                        font=("Helvetica", 13, "bold"),
                        anchor="center")
        style.map("Treeview",
                background=[("selected", "#3399FF")],
                foreground=[("selected", "#FFFFFF")])
        # ───────────────────────────────────────────────────────────────────────────

        # Definir las columnas del Treeview, encabezados y celdas centradas
        for col, title in [("Peso", "Peso (kg)"), ("Precio", "Precio"), ("Total", "Total")]:
            self.treeview.heading(col, text=title, anchor="center")
            self.treeview.column(col,  anchor="center", width=100)

        # Filas alternas (“zebra stripes”)
        self.treeview.tag_configure("oddrow",  background="#FFFFFF")
        self.treeview.tag_configure("evenrow", background="#F0F0F0")

        self.treeview.pack(pady=10, fill=tk.BOTH, expand=True)


        # Botón de terminar pedido (sin cambios aquí)
        self.terminar_button = tk.Button(self.frame,
                                        text="Terminar Pedido",
                                        font=("Arial", 16),
                                        bg="#f44336",
                                        fg="white",
                                        command=self.terminar_pedido)
        self.terminar_button.pack(pady=20, anchor="center")


        # Iniciar la secuencia automáticamente
        self.after(1000, self.iniciar_secuencia)

    def create_bascula_frame(self, bascula_name):
        """Crea un frame para una báscula específica."""
        frame = tk.Frame(self.basculas_frame, bg="#ffffff", bd=2, relief="solid", padx=20, pady=20)

        # Título de la báscula
        tk.Label(frame, text=bascula_name, font=("Arial", 18, "bold"), bg="#ffffff", fg="#333").grid(row=0, column=0, columnspan=2, pady=10)

        # Combobox para seleccionar el puerto
        tk.Label(frame, text="Puerto:", font=("Arial", 14), bg="#ffffff", fg="#333").grid(row=1, column=0, padx=10, pady=10)
        puerto_combobox = ttk.Combobox(frame, textvariable=self.basculas[bascula_name]["puerto"], font=("Arial", 14), width=20)
        puerto_combobox["values"] = self.obtener_puertos_disponibles()
        puerto_combobox.grid(row=1, column=1, padx=10, pady=10)

        # Campo de peso
        tk.Label(frame, text="Peso (kg):", font=("Arial", 14), bg="#ffffff", fg="#333").grid(row=2, column=0, padx=10, pady=10)
        peso_entry = tk.Entry(frame, font=("Arial", 14), textvariable=self.basculas[bascula_name]["peso"], width=10)
        peso_entry.grid(row=2, column=1, padx=10, pady=10)

        # Campo de precio
        tk.Label(frame, text="Precio:", font=("Arial", 14), bg="#ffffff", fg="#333").grid(row=3, column=0, padx=10, pady=10)
        precio_entry = tk.Entry(frame, font=("Arial", 14), textvariable=self.basculas[bascula_name]["precio"], width=10)
        precio_entry.grid(row=3, column=1, padx=10, pady=10)

        # Campo de total
        tk.Label(frame, text="Total:", font=("Arial", 14), bg="#ffffff", fg="#333").grid(row=4, column=0, padx=10, pady=10)
        total_entry = tk.Entry(frame, font=("Arial", 14), textvariable=self.basculas[bascula_name]["total"], state="readonly", width=10)
        total_entry.grid(row=4, column=1, padx=10, pady=10)

        # Botón para añadir al Treeview
        add_button = tk.Button(frame, text="Añadir", font=("Arial", 12), bg="#2196F3", fg="white", command=lambda: self.agregar_pedido(bascula_name))
        add_button.grid(row=5, column=0, columnspan=2, pady=10)

        return frame

    def obtener_puertos_disponibles(self):
        """Obtiene una lista de puertos COM disponibles en el sistema."""
        return [port.device for port in serial.tools.list_ports.comports()]

    def iniciar_secuencia(self):
        """Inicia la secuencia de lectura para ambas básculas."""
        for bascula_name in self.basculas.keys():
            threading.Thread(target=self.secuencia_lectura, args=(bascula_name,), daemon=True).start()

    def secuencia_lectura(self, bascula_name):
        """Secuencia de lectura para una báscula específica."""
        bascula = self.basculas[bascula_name]
        puerto = bascula["puerto"].get()

        # Verificar si se ha seleccionado un puerto antes de intentar la conexión
        while not puerto and not self.evento_detencion.is_set():  # Verificar evento de detención
            time.sleep(2)
            puerto = bascula["puerto"].get()

        # Conectar solo una vez, y evitar buscar puertos si ya está conectado
        if not bascula["conectado"] and not self.evento_detencion.is_set():  # Verificar evento de detención
            try:
                bascula["serial"] = serial.Serial(port=puerto, baudrate=9600, timeout=1)
                bascula["conectado"] = True
                print(f"{bascula_name}: Conexión establecida en {puerto}.")
            except serial.SerialException as e:
                print(f"{bascula_name}: Error al conectar en {puerto}: {e}")
                return

        # Leer datos de la báscula
        while bascula["conectado"] and not self.evento_detencion.is_set():  # Verificar evento de detención
            try:
                if bascula["serial"]:
                    bascula["serial"].write(b"P\r")
                    time.sleep(0.1)
                    data_p = bascula["serial"].readline().decode("ascii", errors="ignore").strip()

                    peso_limpio = self.limpiar_dato(data_p)

                    if peso_limpio is not None:
                        bascula["peso"].set(f"{peso_limpio}")

                        if peso_limpio == 0:
                            bascula["peso"].set("0")
                            bascula["precio"].set("0")
                            bascula["total"].set("0")
                        else:
                            precio = float(bascula["precio"].get())
                            total = peso_limpio * precio
                            bascula["total"].set(f"{total:.2f}")
                    else:
                        print(f"{bascula_name}: Dato P no válido recibido.")
                else:
                    break

            except Exception as e:
                print(f"{bascula_name}: Error durante la lectura: {e}")
                break

            time.sleep(1.5)

    def limpiar_dato(self, data):
        """Limpiar y convertir el dato recibido a un valor numérico.""" 
        cleaned_data = re.sub(r'[^\d.,]', '', data)

        try:
            return float(cleaned_data)
        except ValueError:
            return None

    def agregar_pedido(self, bascula_name):
        """Añade manualmente un pedido al Treeview.""" 
        bascula = self.basculas[bascula_name]
        peso = float(bascula["peso"].get())
        precio = float(bascula["precio"].get())
        total = peso * precio

        if peso > 0 and precio > 0:
            self.treeview.insert("", "end", values=(peso, f"{precio:.2f}", f"{total:.2f}"))
        else:
            print(f"{bascula_name}: No se puede añadir un pedido con peso o precio en cero.")
    
    def terminar_pedido(self):
        """Termina el pedido, crea el ticket y genera el PDF automático."""
        # 1) Obtener el ID del cliente fijo “Ventas en local”
        id_cliente = obtener_id_cliente_nombre("Ventas en local")
        if not id_cliente:
            messagebox.showerror("Error", "No se encontró el cliente ‘Ventas en local’.")
            return

        # 2) Recopilar y guardar cada línea del Treeview
        total_venta = 0.0
        items = self.treeview.get_children()
        if not items:
            messagebox.showerror("Error", "No hay ítems para procesar.")
            return

        self.detalles_pedido = []  # Guardar detalles para crear_pedido y añadir_deuda

        for item in items:
            peso_str, precio_str, total_str = self.treeview.item(item, "values")
            peso   = float(peso_str)
            precio = float(precio_str)
            total  = float(total_str)

            self.detalles_pedido.append((peso, peso, precio, total))  # (producto, cantidad, precio, total)

            # También insertamos en la tabla de pedidos locales como antes
            exito = crear_pedido_local(id_cliente, "Ventas en local", peso, precio, total)
            if not exito:
                messagebox.showerror("Error", f"No se pudo agregar el pedido ({peso} kg).")
                return
            total_venta += total

        # 3) Crear pedido y añadir deuda
        total_pedido = 0
        for producto, cantidad, precio, total in self.detalles_pedido:
            if not crear_pedido(id_cliente, producto, cantidad, precio, total):
                messagebox.showerror("Error", f"No se pudo agregar el producto '{producto}' al pedido.")
                return
            tipo_pago = 'Incremento'
            añadir_deuda(id_cliente, total)  # Registrar la deuda para el cliente
            agregar_pago(id_cliente, total, tipo_pago)
            total_pedido += total

        # 4) Generar el ticket y enlazarlo con los pedidos pendientes
        id_ticket = generar_ticket(id_cliente, total_venta)
        if not id_ticket:
            messagebox.showerror("Error", "No se pudo generar el ticket en la base de datos.")
            return

        # 5) Generar e imprimir el PDF (usa tu lógica de tamaño y márgenes)
        generar_pdf(id_cliente, id_ticket, total_venta)

        # 6) Limpiar el Treeview para el siguiente pedido
        for item in items:
            self.treeview.delete(item)
