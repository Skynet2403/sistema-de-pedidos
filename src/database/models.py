from database.db_config import crear_conexion
from tkinter import messagebox
from datetime import datetime


# Funciones relacionadas con la tabla "clientes"
def crear_cliente(nombre, telefono, deuda):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            query = "INSERT INTO clientes (nombre, telefono, deuda) VALUES (%s, %s, %s)"
            cursor.execute(query, (nombre, telefono, deuda))
            conexion.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al añadir cliente: {e}")
            print(f"Error al añadir cliente: {e}")
        finally:
            conexion.close()


def obtener_clientes():
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = "SELECT * FROM clientes"
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener clientes: {e}")
            print(f"Error al obtener clientes: {e}")
            return []
        finally:
            conexion.close()


def actualizar_cliente(id_cliente, nombre=None, telefono=None, deuda=None):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            campos = []
            valores = []
            if nombre:
                campos.append("nombre=%s")
                valores.append(nombre)
            if telefono:
                campos.append("telefono=%s")
                valores.append(telefono)
            if deuda:
                campos.append("deuda=%s")
                valores.append(deuda)
            valores.append(id_cliente)
            query = f"UPDATE clientes SET {',  '.join(campos)} WHERE id=%s"
            cursor.execute(query, tuple(valores))
            conexion.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar cliente: {e}")
            print(f"Error al actualizar cliente: {e}")
        finally:
            conexion.close()


def eliminar_cliente(id_cliente):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            query = "DELETE FROM clientes WHERE id=%s"
            cursor.execute(query, (id_cliente,))
            conexion.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar cliente: {e}")
            print(f"Error al eliminar cliente: {e}")
        finally:
            conexion.close()

# con numero de telefono
def obtener_id_cliente(nombre_cliente, telefono_cliente):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = "SELECT id FROM clientes WHERE nombre=%s AND telefono=%s"
            cursor.execute(query, (nombre_cliente, telefono_cliente))
            cliente = cursor.fetchone()
            if cliente:
                return cliente['id']
            else:
                return None
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener el ID del cliente: {e}")
            print(f"Error al obtener el ID del cliente: {e}")
            return None
        finally:
            conexion.close()

def obtener_id_cliente_deuda(nombre_cliente, deuda_cliente):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = "SELECT id FROM clientes WHERE nombre=%s AND deuda=%s"
            cursor.execute(query, (nombre_cliente, deuda_cliente))
            cliente = cursor.fetchone()
            if cliente:
                return cliente['id']
            else:
                return None
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener el ID del cliente: {e}")
            print(f"Error al obtener el ID del cliente: {e}")
            return None
        finally:
            conexion.close()

def obtener_id_cliente_nombre(nombre_cliente):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = "SELECT id FROM clientes WHERE nombre=%s"
            cursor.execute(query, (nombre_cliente,))
            cliente = cursor.fetchone()
            if cliente:
                return cliente['id']
            else:
                return None
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener el ID del cliente: {e}")
            print(f"Error al obtener el ID del cliente: {e}")
            return None
        finally:
            conexion.close()

def añadir_deuda(id_cliente, cantidad):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            cursor.execute("UPDATE clientes SET deuda = deuda + %s WHERE id = %s", (cantidad, id_cliente))
            conexion.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al añadir deuda: {e}")
            print(f"Error al añadir deuda: {e}")
        finally:
            conexion.close()

def obtener_deudas_cliente(id_cliente):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.execute("SELECT * FROM deudas WHERE id_cliente = %s", (id_cliente,))
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener deudas del cliente: {e}")
            print(f"Error al obtener deudas del cliente: {e}")
            return []
        finally:
            conexion.close()
    return []

def agregar_pago(id_cliente, cantidad):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            cursor.execute("UPDATE clientes SET deuda = deuda - %s WHERE id = %s", (cantidad, id_cliente))
            conexion.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al agregar pago: {e}")
            print(f"Error al agregar pago: {e}")
        finally:
            conexion.close()


# Funciones relacionadas con la tabla "pedidos"
def obtener_pedidos():
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = "SELECT * FROM pedidos"
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener pedidos: {e}")
            print(f"Error al obtener pedidos: {e}")
            return []
        finally:
            conexion.close()


def obtener_pedido_solo(id_pedido):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = "SELECT * FROM pedido WHERE id_pedido=%s"
            cursor.execute(query, (id_pedido,))
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener detalles del pedido: {e}")
            print(f"Error al obtener detalles del pedido: {e}")
            return []
        finally:
            conexion.close()


def crear_pedido(id_cliente, producto, cantidad, precio, total):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            query = "INSERT INTO pedidos (id_cliente, producto, cantidad, precio, total) VALUES (%s, %s, %s, %s, %s)"
            valores = (id_cliente, producto, cantidad, precio, total)
            
            cursor.execute(query, valores)
            conexion.commit()
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Error al crear pedido: {e}")
            print(f"Error al crear pedido: {e}")
            return False
        finally:
            conexion.close()


def crear_pedido_local(id_cliente, producto, cantidad, precio, total):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            query = "INSERT INTO pedidos (id_cliente, producto, cantidad, precio, total, estado) VALUES (%s, %s, %s, %s, %s, 'Completado')"
            cursor.execute(query, (id_cliente, producto, cantidad, precio, total))
            conexion.commit()
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Error al agregar pedido local: {e}")
            print(f"Error al agregar pedido local: {e}")
            return False
        finally:
            conexion.close()

# Funciones relacionadas con la tabla "tickets"
def registrar_ticket(id_pedido, total):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            query = "INSERT INTO tickets (id_pedido, total) VALUES (%s, %s)"
            cursor.execute(query, (id_pedido, total))
            conexion.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al registrar ticket: {e}")
            print(f"Error al registrar ticket: {e}")
        finally:
            conexion.close()


def obtener_tickets():
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = "SELECT * FROM tickets"
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener tickets: {e}")
            print(f"Error al obtener tickets: {e}")
            return []
        finally:
            conexion.close()

def marcar_todos_completados():
    """
    Marca todos los pedidos como 'Completado'.
    """
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            cursor.execute("UPDATE pedidos SET estado = 'Completado'")
            conexion.commit()
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Error al marcar todos los pedidos como completados: {e}")
            print(f"Error al marcar todos los pedidos como completados: {e}")
            return False
        finally:
            conexion.close()
    return False

def actualizar_estado_pedido(id_pedido, nuevo_estado):
    """
    Actualiza el estado de un pedido específico.
    """
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            cursor.execute("UPDATE pedidos SET estado = %s WHERE id = %s", (nuevo_estado, id_pedido))
            conexion.commit()
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar el estado del pedido: {e}")
            print(f"Error al actualizar el estado del pedido: {e}")
            return False
        finally:
            conexion.close()
    return False

def obtener_nombre_cliente(id_cliente):
    """
    Obtiene el nombre de un cliente a partir de su ID.
    """
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.execute("SELECT nombre FROM clientes WHERE id = %s", (id_cliente,))
            cliente = cursor.fetchone()
            return cliente["nombre"] if cliente else "Desconocido"
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener el nombre del cliente: {e}")
            print(f"Error al obtener el nombre del cliente: {e}")
            return "Desconocido"
        finally:
            conexion.close()
    return "Desconocido"

def cancelar_pedido(id_pedido):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            # Eliminar el pedido con el id proporcionado
            query = "DELETE FROM pedidos WHERE id = %s"
            cursor.execute(query, (id_pedido,))
            conexion.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al cancelar el pedido: {e}")
            print(f"Error al cancelar el pedido: {e}")
        finally:
            conexion.close()


def agregar_pago(cliente_id, monto_pago, tipo_pago):
    """Registrar el pago en la tabla 'pagos'"""
    # Asegurarse que el tipo de pago sea válido
    if tipo_pago not in ['Abono', 'Incremento']:
        raise ValueError("El tipo de pago debe ser 'Abono' o 'Incremento'")
    
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            query = """INSERT INTO pagos (id_cliente, monto, tipo_pago, fecha_pago)
                       VALUES (%s, %s, %s, NOW())"""
            cursor.execute(query, (cliente_id, monto_pago, tipo_pago))
            conexion.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al registrar el pago: {e}")
            print(f"Error al registrar el pago: {e}")
            conexion.rollback()
        finally:
            conexion.close()

def obtener_pagos():
    """Obtener los pagos desde la base de datos"""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """SELECT c.nombre AS nombre_cliente, p.monto, p.tipo_pago, p.fecha_pago
                       FROM pagos p
                       JOIN clientes c ON p.id_cliente = c.id"""
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener los pagos: {e}")
            print(f"Error al obtener los pagos: {e}")
            return []
        finally:
            conexion.close()



def agregar_deuda(id_cliente, monto_deuda):
    """Añadir deuda al cliente en la base de datos"""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            # Actualizar la deuda del cliente sumando el monto de deuda
            query = "UPDATE clientes SET deuda = deuda + %s WHERE id = %s"
            cursor.execute(query, (monto_deuda, id_cliente))
            conexion.commit()  # Confirmar los cambios en la base de datos
        except Exception as e:
            messagebox.showerror("Error", f"Error al añadir deuda: {e}")
            print(f"Error al añadir deuda: {e}")
        finally:
            conexion.close()


def obtener_pagos_todos_clientes():
    """Obtener los pagos de todos los clientes desde la base de datos"""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """SELECT c.nombre AS nombre_cliente, p.monto, p.tipo_pago, p.fecha_pago
                       FROM pagos p
                       JOIN clientes c ON p.id_cliente = c.id"""
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener los pagos: {e}")
            print(f"Error al obtener los pagos: {e}")
            return []
        finally:
            conexion.close()
    return []


def obtener_pagos_cliente(id_cliente):
    """Obtener los pagos de un cliente específico desde la base de datos"""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """SELECT monto, tipo_pago, fecha_pago
                       FROM pagos
                       WHERE id_cliente = %s"""
            cursor.execute(query, (id_cliente,))
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener los pagos del cliente: {e}")
            print(f"Error al obtener los pagos del cliente: {e}")
            return []
        finally:
            conexion.close()
    return []

def obtener_id_cliente_por_telefono(telefono_cliente):
    """Obtener el id del cliente usando su teléfono."""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """SELECT id
                       FROM clientes
                       WHERE telefono = %s"""
            cursor.execute(query, (telefono_cliente,))
            resultado = cursor.fetchone()
            if resultado:
                return resultado["id"]
            return None
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener el id del cliente: {e}")
            print(f"Error al obtener el id del cliente: {e}")
            return None
        finally:
            conexion.close()
    return None

def obtener_numero_telefono_cliente(id_cliente):
    """Obtener el número de teléfono del cliente usando su id."""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """SELECT telefono
                       FROM clientes
                       WHERE id = %s"""
            cursor.execute(query, (id_cliente,))
            resultado = cursor.fetchone()
            if resultado:
                return resultado["telefono"]
            return None
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener el número de teléfono del cliente: {e}")
            print(f"Error al obtener el número de teléfono del cliente: {e}")
            return None
        finally:
            conexion.close()
    return None


def obtener_id_cliente_por_nombre_y_telefono(nombre_cliente, telefono_cliente):
    """Obtener el ID del cliente usando su nombre y teléfono como llave compuesta"""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """SELECT id
                       FROM clientes
                       WHERE nombre = %s AND telefono = %s"""
            cursor.execute(query, (nombre_cliente, telefono_cliente))
            resultado = cursor.fetchone()
            if resultado:
                return resultado['id']
            return None
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener el ID del cliente: {e}")
            return None
        finally:
            conexion.close()
    return None

def obtener_id_cliente_por_nombre(nombre_cliente):
    """Obtener el id de un cliente por su nombre (sin considerar mayúsculas/minúsculas y espacios)."""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """SELECT id
                       FROM clientes
                       WHERE LOWER(TRIM(nombre)) = LOWER(TRIM(%s))"""
            cursor.execute(query, (nombre_cliente,))
            cliente = cursor.fetchone()
            if cliente:
                return cliente['id']
            return None
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener el ID del cliente: {e}")
            return None
        finally:
            conexion.close()
    return None

def obtener_nombre_cliente_por_id(id_cliente):
    """Obtener el nombre de un cliente por su ID."""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """SELECT nombre
                       FROM clientes
                       WHERE id = %s"""
            cursor.execute(query, (id_cliente,))
            cliente = cursor.fetchone()
            if cliente:
                return cliente['nombre']
            return None
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener el nombre del cliente: {e}")
            return None
        finally:
            conexion.close()
    return None

def obtener_productos():
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.execute("SELECT * FROM productos")
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener los productos: {e}")
            return []
        finally:
            conexion.close()
    return []

def actualizar_producto(id_producto, nombre, precio):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            cursor.execute("UPDATE productos SET nombre = %s, precio = %s WHERE id = %s", (nombre, precio, id_producto))
            conexion.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar el producto: {e}")
            print("Error al actualizar el producto:", e)
        finally:
            conexion.close()

def eliminar_producto(id_producto):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            cursor.execute("DELETE FROM productos WHERE id = %s", (id_producto,))
            conexion.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar el producto: {e}")
        finally:
            conexion.close()

def agregar_producto(nombre, precio):
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            cursor.execute("INSERT INTO productos (nombre, precio) VALUES (%s, %s)", (nombre, precio))
            conexion.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al añadir el producto: {e}")
        finally:
            conexion.close()


def generar_ticket(id_cliente, total_pedido):
    """Genera un ticket en el momento de crear el pedido."""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()

            # Insertar el ticket con el total del pedido
            cursor.execute("""
                INSERT INTO tickets (id_cliente, total)
                VALUES (%s, %s)
            """, (id_cliente, total_pedido))
            conexion.commit()

            # Obtener el ID del ticket recién creado
            cursor.execute("""
                SELECT MAX(id) FROM tickets WHERE id_cliente = %s
            """, (id_cliente,))
            id_ticket = cursor.fetchone()[0]

            # Asociar los pedidos pendientes con el ticket
            cursor.execute("""
                INSERT INTO ticket_pedidos (id_ticket, id_pedido)
                SELECT %s, id 
                FROM pedidos 
                WHERE estado = 'Pendiente' AND id_cliente = %s
            """, (id_ticket, id_cliente))
            conexion.commit()

            # ❌ Ya no se actualiza el estado a 'Completado'

            return id_ticket
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar el ticket: {e}")
            print("Error al generar el ticket:", e)
        finally:
            conexion.close()



def obtener_ticket_por_id(id_ticket):
    """Obtener la información del ticket, incluyendo el cliente y el total."""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.execute("""
                SELECT t.id AS id_ticket, c.nombre AS cliente, t.fecha_ticket, t.total
                FROM tickets t
                JOIN clientes c ON t.id_cliente = c.id
                WHERE t.id = %s
            """, (id_ticket,))
            return cursor.fetchone()  # Devolver un solo diccionario con la información del ticket
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener el ticket por ID: {e}")
            print("Error al obtener el ticket por ID:", e)
        finally:
            conexion.close()
    return {}

def obtener_pedidos_por_ticket(id_ticket):
    """Obtener los pedidos asociados a un ticket específico."""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.execute("""
                SELECT p.producto, p.cantidad, p.precio, p.total
                FROM pedidos p
                JOIN ticket_pedidos tp ON p.id = tp.id_pedido
                WHERE tp.id_ticket = %s
            """, (id_ticket,))
            return cursor.fetchall()  # Retorna una lista de diccionarios con los productos
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener los pedidos por ticket: {e}")
            print("Error al obtener los pedidos por ticket:", e)
        finally:
            conexion.close()
    return []


def obtener_tickets():
    """Obtener todos los tickets de la base de datos."""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.execute("SELECT * FROM tickets")
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Error al obtener los tickets: {e}")
            print("Error al obtener los tickets:", e)
        finally:
            conexion.close()
    return []

def obtener_pedidos_con_parametros(cliente=None, estado=None, fecha=None):
    """Obtiene pedidos de la base de datos con filtros opcionales y los ordena por ID ascendente."""
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor(dictionary=True)  # Devuelve resultados como diccionario

            query = """
                SELECT p.id, c.nombre AS nombre_cliente, p.producto, p.cantidad, 
                       p.precio, p.fecha_pedido, p.estado 
                FROM pedidos p
                JOIN clientes c ON p.id_cliente = c.id
                WHERE 1=1
            """
            
            params = []
            
            # Filtrar por cliente
            if cliente and cliente != "Todos":
                query += " AND c.nombre = %s"
                params.append(cliente)
            
            # Filtrar por estado
            if estado and estado != "Todos":
                query += " AND p.estado = %s"
                params.append(estado)
            
            # Filtrar por fecha
            if fecha:
                query += " AND p.fecha_pedido >= %s"
                params.append(fecha)
            
            # 🔹 Ordenar por ID de forma ascendente
            query += " ORDER BY p.id ASC"
            
            cursor.execute(query, tuple(params))
            pedidos = cursor.fetchall()

            return pedidos
        
        except Exception as e:
            messagebox.showerror("Error en Base de Datos", f"No se pudieron obtener los pedidos:\n{str(e)}")
        
        finally:
            conexion.close()
    
    return []
