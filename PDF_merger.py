from io import BytesIO
import sys

import PyPDF2
from PIL import Image, ImageOps
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


def read_input(filename):
    if filename.lower().endswith('.pdf'):
        return PyPDF2.PdfReader(filename)

    # Convert the image to a single page without writing an intermediate PDF.
    buffer = BytesIO()
    with Image.open(filename) as image:
        oriented = ImageOps.exif_transpose(image)
        page = canvas.Canvas(buffer, pagesize=oriented.size)
        page.drawImage(ImageReader(oriented), 0, 0, mask='auto')
        page.save()
    buffer.seek(0)
    return PyPDF2.PdfReader(buffer)


if len(sys.argv) != 3:
    sys.exit('Usage: python PDF_merger.py input1 input2')

writer = PyPDF2.PdfWriter()
for filename in sys.argv[1:]:
    try:
        reader = read_input(filename)
        for page in reader.pages:
            writer.add_page(page)
    except (OSError, PyPDF2.errors.PdfReadError) as error:
        sys.exit(f'Cannot read {filename}: {error}')

with open('merged.pdf', 'wb') as output:
    writer.write(output)
