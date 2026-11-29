#utils.py
import fitz  # PyMuPDF

import fitz
import pytesseract
from PIL import Image
from sentence_transformers import SentenceTransformer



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

def chunk_text(text, chunk_size=1000, overlap=200):
    words = text.split()

    chunks = []

    start = 0
    chunk_index = 0

    while start < len(words):
        end = start + chunk_size

        chunk = " ".join(words[start:end])

        chunks.append({
            "content": chunk,
            "chunk_index": chunk_index,
        })

        chunk_index += 1

        start = end - overlap

    return chunks


# embedding_model = SentenceTransformer(
#     "all-MiniLM-L6-v2"
# )


# def generate_embedding(text):
#     return embedding_model.encode(text).tolist()