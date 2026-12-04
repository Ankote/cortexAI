from django.test import SimpleTestCase

from .chunking import chunk_pages, get_tokenizer
from .extraction import get_extraction_type


def page(number, method="digital"):
    return {"page_number": number, "method": method}


class ExtractionTypeTest(SimpleTestCase):
    def test_empty_list_gives_none(self):
        self.assertIsNone(get_extraction_type([]))

    def test_all_digital(self):
        self.assertEqual(get_extraction_type([page(1), page(2)]), "digital")

    def test_all_ocr(self):
        self.assertEqual(get_extraction_type([page(1, "ocr"), page(2, "ocr")]), "ocr")
        ...

    def test_mixed_pages_give_hybrid(self):
        self.assertEqual(get_extraction_type([page(1), page(2, "ocr")]), "hybrid")


class ChunkPagesTest(SimpleTestCase):
    def make_pages(self):
        text = "The ocean absorbs heat and carbon dioxide. " * 200
        return [
            {"page_number": 1, "text": text},
            {"page_number": 2, "text": text},
        ]

    def test_chunk_index_continues_across_pages(self):
        chunks = chunk_pages(self.make_pages(), chunk_tokens=100, overlap_tokens=20)
        indexes = [chunk["chunk_index"] for chunk in chunks]
        self.assertEqual(indexes, list(range(len(chunks))))

    def test_overlap_must_be_smaller_than_chunk_size(self):
        with self.assertRaises(ValueError):
            chunk_pages(self.make_pages(), chunk_tokens=50, overlap_tokens=50)

    def test_empty_page_gives_no_chunks(self):
        chunks = chunk_pages([{"page_number": 1, "text": "   "}])
        self.assertEqual(chunks, [])

    def test_no_chunk_is_too_long(self):
        chunks = chunk_pages(self.make_pages(), chunk_tokens=100, overlap_tokens=20)
        tokenizer = get_tokenizer()
        for chunk in chunks:
            tokens = len(tokenizer.encode(chunk["content"], add_special_tokens=False))
            self.assertLessEqual(tokens, 102)

    def test_page_numbers_are_kept(self):
        chunks = chunk_pages(self.make_pages(), chunk_tokens=100, overlap_tokens=20)
        page_starts = {chunk["page_start"] for chunk in chunks}
        self.assertEqual(page_starts, {1, 2})