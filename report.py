import os
import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, PageBreak

class Report:
    filename: str
    names: list[str] 
    class_name: str

    pontos = ["Presença", "Livro", "Participação", "Visitante", "Jogo", "Versículo"]

    def __init__(self, names, class_name: str) -> None:
        self.names = names
        self.class_name = class_name
        self.filename = f"reports/classe{class_name.replace("-", "_")}.pdf"

    def get_collums(self):
        return ["Nome"] + self.pontos

    def create(self):
        doc = SimpleDocTemplate(self.filename, pagesize=A4, leftMargin=0, rightMargin=0, topMargin=0, bottomMargin=0)
        width, height = A4
        styles = getSampleStyleSheet()
        
        # Define the header
        header = Paragraph("<b>Escola Bíblica de Férias</b>", styles['Title'])
        sub_header = Paragraph(f"Classe: {self.class_name}", styles['Heading2'])
        date = Paragraph(f"Data: {datetime.datetime.now().strftime("%d/%m/%Y")}", styles['BodyText'])
        
        # Define the columns
        columns = self.get_collums()
        
        # Create data with headers
        data = [columns] + [[self.extract_first_last_name(name), "", "", "", "", "", ""] for name in self.names]

        # Create the table
        table_width = width - 50  # subtract 100 for the margin
        table = Table(data, colWidths=[table_width / len(columns)] * len(columns))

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

        # Set the table's horizontal and vertical alignment
        table.hAlign = 'LEFT'
        table.vAlign = 'TOP'

        # Calculate the maximum number of rows per page
        max_rows_per_page = int((height - 2 * inch) / (table._argW[0])) # type: ignore

        # Split data into multiple tables if necessary
        tables = []
        for i in range(0, len(data), max_rows_per_page):
            chunk = data[i:i + max_rows_per_page]
            tables.append(Table(chunk, colWidths=[table_width / len(columns)] * len(columns)))
        
        # Build the document
        elements = [header, sub_header, date]
        for table in tables:
            table.setStyle(style)
            table.hAlign = 'LEFT'
            table.vAlign = 'TOP'
            elements.append(table)
            elements.append(PageBreak()) # type: ignore
        
        # Remove the last PageBreak
        if elements and elements[-1].__class__.__name__ == 'PageBreak':
            elements.pop()
        
        doc.build(elements) # type: ignore

    def generate_report(self):
        self.create()
        self.print()

    def print(self):
        """
        Prints a PDF file using the default printer.

        Args:
            file_path (str): The path to the PDF file.
        """
        file_path = f"./{self.filename}"
        if not file_path.endswith('.pdf'):
            print("Error: File is not a PDF.")
            return

        if not os.path.exists(file_path):
            print("Error: File does not exist.")
            return

        os.system(f'open -a Preview "{file_path}"')
        os.system(f'lpr "{file_path}"')


    def extract_first_last_name(self, full_name: str) -> str:
        """
        Extract the first and last name from a full name.

        If the full name only contains a first name, return the first name.
        """
        names = full_name.split()
        if len(names) == 1:
            return names[0]
        else:
            return f"{names[0]} {names[-1]}"