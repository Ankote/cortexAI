from functools import lru_cache

from django.conf import settings
from transformers import AutoTokenizer


@lru_cache(maxsize=1)
def get_tokenizer():
    return AutoTokenizer.from_pretrained(settings.EMBEDDING_MODEL)


def chunk_pages(
    pages,
    chunk_tokens=settings.CHUNK_TOKENS,
    overlap_tokens=settings.CHUNK_OVERLAP_TOKENS,
):
    if overlap_tokens >= chunk_tokens:
        raise ValueError("overlap_tokens must be smaller than chunk_tokens")

    tokenizer = get_tokenizer()
    step = chunk_tokens - overlap_tokens
    chunks = []
    chunk_index = 0

    for page in pages:
        text = page["text"]
        if not text.strip():
            continue

        encoded = tokenizer(
            text,
            add_special_tokens=False,
            return_offsets_mapping=True,
        )
        offsets = encoded["offset_mapping"]  # one (char_start, char_end) per token

        start = 0
        while start < len(offsets):
            end = min(start + chunk_tokens, len(offsets))

            # 1: the text of this window.
            # It starts at the first character of token `start`
            # and ends at the last character of token `end - 1`.
            content = text[offsets[start][0]:offsets[end - 1][1]].strip()
           



            # TODO 2: add a dict to `chunks` with
            # content, chunk_index, page_start, page_end.
            chunks.append({
                "content": content,
                "chunk_index": chunk_index,
                "page_start": page["page_number"],
                "page_end": page["page_number"],
            })

            chunk_index += 1

            # TODO 3: if `end` reached the end of the page, stop the loop.
            if end == len(offsets):
                break

            # TODO 4: move `start` forward by `step`.
            start = start + step
    
    return chunks

