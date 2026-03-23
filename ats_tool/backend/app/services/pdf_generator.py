# import pdfkit
# import io
# import os
#
# # Optionally set path to wkhtmltopdf if not in PATH
# WKHTMLTOPDF_PATH = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"
#
# def generate_pdf_from_html(html_content: str) -> bytes:
#     """Generate PDF from HTML string using pdfkit."""
#     options = {
#         'quiet': '',
#         'page-size': 'A4',
#         'margin-top': '20mm',
#         'margin-right': '20mm',
#         'margin-bottom': '20mm',
#         'margin-left': '20mm',
#     }
#     try:
#         # Use the configured path if provided
#         if os.path.exists(WKHTMLTOPDF_PATH):
#             config = pdfkit.configuration(wkhtmltopdf=WKHTMLTOPDF_PATH)
#             pdf_bytes = pdfkit.from_string(html_content, False, options=options, configuration=config)
#         else:
#             pdf_bytes = pdfkit.from_string(html_content, False, options=options)
#         return pdf_bytes
#     except Exception as e:
#         raise RuntimeError(f"PDF generation failed: {e}")
#
# def format_resume_to_html(formatted_text: str) -> str:
#     """Convert plain text resume to HTML with basic styling."""
#     import html
#     safe_text = html.escape(formatted_text)
#     return f"""
#     <!DOCTYPE html>
#     <html>
#     <head>
#         <meta charset="UTF-8">
#         <title>ATS Optimized Resume</title>
#         <style>
#             body {{
#                 font-family: Arial, sans-serif;
#                 margin: 2rem;
#                 line-height: 1.5;
#             }}
#             pre {{
#                 white-space: pre-wrap;
#                 font-family: monospace;
#                 font-size: 12pt;
#             }}
#         </style>
#     </head>
#     <body>
#         <pre>{safe_text}</pre>
#     </body>
#     </html>
#     """

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfgen import canvas
import io


def generate_pdf_from_text(text: str) -> bytes:
    """Generate PDF from plain text using reportlab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=72, leftMargin=72,
                            topMargin=72, bottomMargin=72)

    styles = getSampleStyleSheet()
    # Create a custom style for monospace text (preserving formatting)
    mono_style = ParagraphStyle(
        'Monospace',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=10,
        leading=12,
        alignment=TA_LEFT,
        spaceAfter=6,
    )

    # Split text into paragraphs and preserve line breaks
    paragraphs = []
    for line in text.split('\n'):
        # Escape special characters for ReportLab
        safe_line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        paragraphs.append(Paragraph(safe_line, mono_style))
        # Add a small spacer after blank lines
        if line.strip() == '':
            paragraphs.append(Spacer(1, 6))

    doc.build(paragraphs)
    return buffer.getvalue()


def format_resume_to_html(formatted_text: str) -> str:
    """This is no longer needed, but keep for compatibility."""
    # Not used, but to avoid breaking imports we keep a stub.
    return formatted_text


# Optional: alias for backward compatibility
generate_pdf_from_html = generate_pdf_from_text