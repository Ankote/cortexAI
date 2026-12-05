import fitz
from PIL import Image
import pytesseract


def extract_pages(file_path):
    
    pages = []
    with fitz.open(file_path) as pdf:
        for page in pdf:
            page_text = page.get_text()
            page_number = page.number + 1
            if page_text.strip():
                method = "digital"
            else:
                page_text += ocr_page(page)
                method = "ocr"
            pages.append({
                "page_number": page_number,
                "text": page_text,
                "method": method
            })
    return pages

def ocr_page(page):
    pix = page.get_pixmap(dpi=300, alpha=False)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    return pytesseract.image_to_string(img)

def get_extraction_type(pages):
    methods = {page["method"] for page in pages}

    if not methods:
        return None
    if len(methods) == 2:
        return "hybrid"
    return methods.pop()

def main():
    file_path = "documents/convention_ankote.pdf"
    pages = extract_pages(file_path)
    for page in pages:
        print(f"Page {page['page_number']} ({page['method']}):")
        print(page["text"])
        print("=" * 80)


if __name__ == "__main__":
    main()