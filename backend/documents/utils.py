import fitz  # PyMuPDF

import fitz
import pytesseract
from PIL import Image


def extract_text_from_pdf(file_path):
    text = ""
    has_text = False
    has_images = False


    with fitz.open(file_path) as pdf:
        for page in pdf:
            page_text = page.get_text()
            if page_text.strip():
                has_text = True
            if len(page.get_images(full=True)):
                has_images = True
            if page_text.strip():
                text += page_text
            else:
                text += ocr_page(page)

    return text


def ocr_page(page):
    pix = page.get_pixmap()
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    return pytesseract.image_to_string(img)