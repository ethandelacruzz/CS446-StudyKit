from pypdf import PdfReader
from io import BytesIO


# extract text from uploaded PDF
def extract_pdf_text(pdf_bytes):

    # read PDF data from memory
    reader = PdfReader(BytesIO(pdf_bytes))

    text = ""

    # extract text from each page
    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"

    return text.strip()