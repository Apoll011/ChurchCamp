from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, PageBreak

def create_vbs_pdf(names, class_name, filename="vbs_table.pdf"):
    # Define the document
    doc = SimpleDocTemplate(filename, pagesize=A4)
    width, height = A4
    styles = getSampleStyleSheet()
    
    # Define the header
    header = Paragraph("<b>Escola Bíblica de Férias</b>", styles['Title'])
    sub_header = Paragraph(f"Classe: {class_name}", styles['Title'])
    
    # Define the columns
    columns = ["Nome", "Presença", "Livro", "Participação", "Visitante", "Jogo", "Versículo"]
    
    # Create data with headers
    data = [columns] + [[name, "", "", "", "", "", ""] for name in names]

    # Create the table
    table = Table(data, colWidths=[width / len(columns)] * len(columns))

    # Add style to the table
    style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ])
    table.setStyle(style)

    # Calculate the maximum number of rows per page
    max_rows_per_page = int((height - 2 * inch) / (table._argW[0])) # type: ignore

    # Split data into multiple tables if necessary
    tables = []
    for i in range(0, len(data), max_rows_per_page):
        chunk = data[i:i + max_rows_per_page]
        tables.append(Table(chunk, colWidths=[width / len(columns)] * len(columns)))
    
    # Build the document
    elements = [header, sub_header]
    for table in tables:
        table.setStyle(style)
        elements.append(table)
        elements.append(PageBreak()) # type: ignore
    
    # Remove the last PageBreak
    if elements and elements[-1].__class__.__name__ == 'PageBreak':
        elements.pop()
    
    doc.build(elements) # type: ignore

# Example usage
names = ["Alice", "Bob", "Charlie", "David", "Eve"]
class_name = "Infantil"
create_vbs_pdf(names, class_name)