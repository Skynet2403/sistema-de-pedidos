import os
from datetime import date
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from tkinter import messagebox
from database.models import obtener_ticket_por_id, obtener_pedidos_por_ticket


def imprimir_pdf(pdf_filename):
    ruta_abs = os.path.abspath(pdf_filename)

    if not os.path.exists(ruta_abs):
        return messagebox.showerror("Error al imprimir", f"No existe el archivo:\n{ruta_abs}")

    try:
        if os.name == 'nt':
            os.startfile(ruta_abs, "print")
        else:
            os.system(f"lpr \"{ruta_abs}\"")
    except OSError as e:
        # 1155 == ERROR_NO_ASSOCIATION
        if getattr(e, 'winerror', None) == 1155:
            messagebox.showerror(
                "Error al imprimir el PDF",
                "No hay ninguna aplicación configurada para imprimir PDFs.\n\n"
                "• Instala y asocia un lector de PDF (Adobe Reader, SumatraPDF…)\n"
                "• O usa el botón “Imprimir” manualmente sobre el archivo."
            )
        else:
            messagebox.showerror("Error al imprimir el PDF", str(e))


def generar_pdf(id_cliente, id_ticket, total_pedido):
    """Genera un PDF en formato ticket térmico de 80mm, ajustando la altura para que termine justo después del mensaje final con un margen inferior de 5mm."""
    try:
        # Obtener los detalles del ticket
        ticket = obtener_ticket_por_id(id_ticket)
        pedidos = obtener_pedidos_por_ticket(id_ticket)

        if not ticket:
            messagebox.showerror("Error", "No se encontró el ticket con el ID especificado.")
            return

        # Fecha y nombre del archivo
        fecha_ticket = date.today().strftime("%Y-%m-%d")
        cliente_nombre = ticket.get('cliente', 'Cliente desconocido')[:50]
        pdf_filename = f"tickets/{cliente_nombre}/ticket_{id_ticket}_fecha_{fecha_ticket}.pdf"
        os.makedirs(f"tickets/{cliente_nombre}", exist_ok=True)

        # ─── Cálculo de la altura total requerida (en mm) ─────────────────────
        # Detalle de espacios:
        #   Top margin:                        5 mm
        #   Encabezado (4 líneas):             6 + 5 + 5 + 8 = 24 mm
        #   Información del ticket (4 líneas): 5 + 5 + 5 + 7 = 22 mm
        #   Título de productos:               6 mm
        #   Listado de productos:              6 mm por producto (n productos → 6*n)
        #   Separador (línea):                 6 + 6 = 12 mm
        #   Total final:                       8 mm
        #   Despedida (2 líneas + margen inferior): 5 + 5 = 10 mm
        # Total = 5 + 24 + 22 + 6 + (6*n) + 12 + 8 + 10 = 87 + 6*n mm
        n = len(pedidos)
        altura_total_mm = 87 + 6 * n

        # ─── Crear el canvas con la altura calculada ─────────────────────────
        ticket_width = 80 * mm
        c = canvas.Canvas(pdf_filename, pagesize=(ticket_width, altura_total_mm * mm))
        y_position = altura_total_mm * mm - 5 * mm  # Iniciar con margen superior de 5mm

        # ─── Encabezado ─────────────────────────────────────────────
        c.setFont("Helvetica-Bold", 12)
        c.drawCentredString(ticket_width / 2, y_position, "Verduras DAVID")
        y_position -= 6 * mm

        c.setFont("Helvetica", 9)
        c.drawCentredString(ticket_width / 2, y_position, "Calle Francisco Villa #208")
        y_position -= 5 * mm

        c.drawCentredString(ticket_width / 2, y_position, "59389 La Piedad de Cabadas, Mich.")
        y_position -= 5 * mm

        c.drawCentredString(ticket_width / 2, y_position, "Tel: +523521173965")
        y_position -= 8 * mm

        # ─── Información del ticket ─────────────────────────────────────
        c.setFont("Helvetica-Bold", 9)
        c.drawString(5 * mm, y_position, f"Ticket ID: {id_ticket}")
        y_position -= 5 * mm

        c.setFont("Helvetica", 9)
        c.drawString(5 * mm, y_position, f"Cliente: {ticket.get('cliente', 'N/A')}")
        y_position -= 5 * mm

        c.drawString(5 * mm, y_position, f"Fecha: {fecha_ticket}")
        y_position -= 5 * mm

        c.drawString(5 * mm, y_position, f"Total: ${total_pedido:.2f}")
        y_position -= 7 * mm

        # ─── Título de productos ─────────────────────────────────────
        c.setFont("Helvetica-Bold", 9)
        c.drawString(5 * mm, y_position, "Productos:")
        y_position -= 6 * mm

        # ─── Listado de productos ─────────────────────────────────────
        c.setFont("Helvetica", 9)
        for pedido in pedidos:
            producto = pedido['producto']
            cantidad = pedido['cantidad']
            total = pedido['total']
            c.drawString(5 * mm, y_position, f"{producto} x{cantidad} = ${total:.2f}")
            y_position -= 6 * mm

        # ─── Línea separadora y total final ───────────────────────────
        y_position -= 6 * mm
        c.line(5 * mm, y_position, ticket_width - 5 * mm, y_position)
        y_position -= 6 * mm

        c.setFont("Helvetica-Bold", 10)
        c.drawString(5 * mm, y_position, f"TOTAL: ${total_pedido:.2f}")
        y_position -= 8 * mm

        # ─── Despedida ─────────────────────────────────────────────────
        c.setFont("Helvetica", 9)
        c.drawCentredString(ticket_width / 2, y_position, "¡Gracias por su compra!")
        y_position -= 5 * mm
        c.drawCentredString(ticket_width / 2, y_position, "Visítanos nuevamente")
        y_position -= 5 * mm  # Margen inferior de 5 mm

        # ─── Guardar el PDF ─────────────────────────────────────────────
        c.save()
        messagebox.showinfo("Éxito", f"PDF generado correctamente: {pdf_filename}")

        # ─── Imprimir el PDF ────────────────────────────────────────────
        imprimir_pdf(pdf_filename)

    except Exception as e:
        messagebox.showerror("Error", f"Error al generar el PDF: {e}")
        print("Error al generar el PDF:", e)
