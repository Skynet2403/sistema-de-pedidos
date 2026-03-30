import tkinter as tk
from tkinter import ttk, messagebox
from database.models import obtener_tickets, obtener_pedidos_por_ticket, obtener_nombre_cliente_por_id, obtener_clientes
from datetime import datetime, timedelta

class VerTickets(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.crear_interfaz()
        self.cargar_clientes()
        self.cargar_tickets()

    def crear_interfaz(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # Frame de Filtros
        filtros_frame = tk.Frame(self, padx=20, pady=10, bg="#f0f0f0")
        filtros_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)

        # Filtro por Cliente
        tk.Label(filtros_frame, text="Cliente:", font=("Arial", 10, "bold"), bg="#f0f0f0").pack(side="left", padx=10)
        self.cliente_var = tk.StringVar()
        self.cliente_combobox = ttk.Combobox(filtros_frame, textvariable=self.cliente_var, state="readonly", width=20)
        self.cliente_combobox.pack(side="left", padx=10)
        self.cliente_combobox.bind("<<ComboboxSelected>>", self.filtrar_tickets)  # Evento al cambiar cliente

        # Filtro por Fecha
        tk.Label(filtros_frame, text="Fecha:", font=("Arial", 10, "bold"), bg="#f0f0f0").pack(side="left", padx=10)
        self.fecha_var = tk.StringVar(value="Hoy")
        opciones_fecha = ["Hoy", "Esta semana", "Este mes"]
        self.fecha_combobox = ttk.Combobox(filtros_frame, textvariable=self.fecha_var, values=opciones_fecha, state="readonly", width=15)
        self.fecha_combobox.pack(side="left", padx=10)
        self.fecha_combobox.bind("<<ComboboxSelected>>", self.filtrar_tickets)  # Evento al cambiar fecha

        # Treeview para los Tickets
        self.tree = ttk.Treeview(self, columns=("ID", "Cliente", "Fecha", "Total"), show="headings", height=8)
        self.tree.heading("ID", text="ID")
        self.tree.heading("Cliente", text="Cliente")
        self.tree.heading("Fecha", text="Fecha")
        self.tree.heading("Total", text="Total")
        self.tree.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        # Scrollbar para tickets
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=1, column=1, sticky="ns", pady=10)
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Treeview para Detalles de Pedidos (ajustado en tamaño)
        self.tree_pedidos = ttk.Treeview(self, columns=("Producto", "Cantidad", "Precio", "Total"), show="headings", height=18)  # Más grande que antes
        self.tree_pedidos.heading("Producto", text="Producto")
        self.tree_pedidos.heading("Cantidad", text="Cantidad")
        self.tree_pedidos.heading("Precio", text="Precio")
        self.tree_pedidos.heading("Total", text="Total")
        self.tree_pedidos.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)

        # Scrollbar para pedidos
        scrollbar_pedidos = ttk.Scrollbar(self, orient="vertical", command=self.tree_pedidos.yview)
        scrollbar_pedidos.grid(row=2, column=1, sticky="ns", pady=10)
        self.tree_pedidos.configure(yscrollcommand=scrollbar_pedidos.set)

        # Evento para seleccionar ticket
        self.tree.bind("<<TreeviewSelect>>", self.on_ticket_selected)

    def cargar_clientes(self):
        clientes = [cliente["nombre"] for cliente in obtener_clientes()]
        self.cliente_combobox["values"] = ["Todos"] + clientes
        self.cliente_combobox.current(0)

    def cargar_tickets(self):
        self.tree.delete(*self.tree.get_children())
        tickets = obtener_tickets()
        for ticket in tickets:
            cliente = obtener_nombre_cliente_por_id(ticket["id_cliente"])
            if isinstance(cliente, dict) and "nombre" in cliente:
                cliente = cliente["nombre"]
            self.tree.insert("", "end", values=(ticket["id"], cliente, ticket["fecha_ticket"], ticket["total"]))

    def filtrar_tickets(self, event=None):  # Se pasa `event` para compatibilidad con el evento
        # Limpiar el recuadro de abajo (detalles de pedidos)
        self.tree_pedidos.delete(*self.tree_pedidos.get_children())

        cliente_seleccionado = self.cliente_var.get()
        filtro_fecha = self.fecha_var.get()
        hoy = datetime.today().date()

        # Corregir la lógica de las fechas
        if filtro_fecha == "Hoy":
            fecha_inicio = fecha_fin = hoy
        elif filtro_fecha == "Esta semana":
            fecha_inicio = hoy - timedelta(days=hoy.weekday())  # Primer día de la semana (lunes)
            fecha_fin = hoy  # Incluye hasta hoy
        else:  # Este mes
            fecha_inicio = hoy.replace(day=1)  # Primer día del mes
            fecha_fin = hoy  # Hasta hoy

        tickets = obtener_tickets()
        self.tree.delete(*self.tree.get_children())

        for ticket in tickets:
            cliente = obtener_nombre_cliente_por_id(ticket["id_cliente"])
            if isinstance(cliente, dict) and "nombre" in cliente:
                cliente = cliente["nombre"]
            fecha_ticket = ticket["fecha_ticket"].date()
            
            # Se verifica si el ticket coincide con el cliente y la fecha
            if (cliente_seleccionado == "Todos" or cliente == cliente_seleccionado) and (fecha_inicio <= fecha_ticket <= fecha_fin):
                self.tree.insert("", "end", values=(ticket["id"], cliente, ticket["fecha_ticket"], ticket["total"]))

    def on_ticket_selected(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            id_ticket = self.tree.item(selected_item, "values")[0]
            pedidos = obtener_pedidos_por_ticket(id_ticket)
            self.tree_pedidos.delete(*self.tree_pedidos.get_children())
            for pedido in pedidos:
                self.tree_pedidos.insert("", "end", values=(pedido["producto"], pedido["cantidad"], pedido["precio"], pedido["total"]))
