
from .extraction import extract_pages
from .chunking import chunk_pages, get_tokenizer


def main():
    # Example usage
    pages = extract_pages("documents/empty_4_pages.pdf")
    chunks = chunk_pages(pages)

    tok = get_tokenizer()
    print("total chunks:", len(chunks))
    for c in chunks[:10]:
        n = len(tok.encode(c["content"], add_special_tokens=False))
        print(c["chunk_index"], "page", c["page_start"], "tokens", n)


if __name__ == "__main__":
    main()