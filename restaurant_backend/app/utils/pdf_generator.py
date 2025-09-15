from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import io
from datetime import datetime

def generate_receipt_pdf(order, menu_item, customer=None):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    
    elements = []
    
    # Title
    title = Paragraph("Restaurant POS Receipt", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))
    
    # Order details
    order_details = [
        ['Order ID', str(order.id)],
        ['Date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
        ['Customer', customer.name if customer else '']
    ]
    
    table = Table(order_details, hAlign="LEFT")
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    
    elements.append(table)
    elements.append(Spacer(1, 12))

    # Order Details
    data = [['Item', 'Quantity', 'Price', "Total"]]
    data.append([
        menu_item.name, 
        str(order.quantity), 
        f"${menu_item.price:.2f}", 
        f"${order.total_price:.2f}"
    ])
    
    order_table = Table(data, hAlign="LEFT")
    order_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    elements.append(order_table)
    elements.append(Spacer(1, 12))
    
    # Footer
    elements.append(Paragraph("Thank you for dining with us!", styles['Italic']))

    # Build the PDF
    doc.build(elements)
    
    # Get the PDF data
    pdf_data = buffer.getvalue()
    buffer.close()
    
    return pdf_data

import csv
import io
from typing import List
from app.models.order import Order

def generate_order_report(orders: List[Order]) -> bytes:
    """
    Generates a CSV report of orders.

    :param orders: List of Order objects.
    :return: CSV content as bytes.
    """
    output = io.StringIO()
    writer = csv.writer(output)

    # Write header
    writer.writerow(['Order ID', 'Menu ID', 'Quantity', 'Total Amount', 'Status'])

    # Write order data
    for order in orders:
        writer.writerow([
            order.order_id,
            order.menu_id,
            order.quantity,
            order.total_amount,
            order.status,
            order.created_at.strftime('%Y-%m-%d %H:%M:%S') 
        ])

    return output.getvalue().encode('utf-8')

def generate_sales_pdf(orders: List[Order], start_date: str, end_date: str) -> bytes:
    """
    Generates a PDF report of sales within a date range.

    :param orders: List of Order objects.
    :param start_date: Start date for the report.
    :param end_date: End date for the report.
    :return: PDF content as bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    
    elements = []
    
    # Title
    title = Paragraph(f"Sales Report from {start_date} to {end_date}", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))
    
    # Order details
    data = [['Order ID', 'Menu ID', 'Quantity', 'Total Amount', 'Status', 'Date']]
    
    for order in orders:
        data.append([
            str(order.order_id),
            str(order.menu_id),
            str(order.quantity),
            f"${order.total_amount:.2f}",
            str(order.status),
            order.created_at.strftime('%Y-%m-%d %H:%M:%S')
        ])
    
    table = Table(data, hAlign="LEFT")
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    
    elements.append(table)
    
    doc.build(elements)
    
    return buffer.getvalue()