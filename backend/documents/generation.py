
from django.conf import settings
from .llm import call_llm
from .retrieval import retrieve

SYSTEM_RULES = (
    "You answer questions using only the sources provided.\n"
    "If the sources do not contain the answer, say: I don't know based on your documents.\n"
    "After each fact, cite the source number like [1] or [2].\n"
    "Do not use outside knowledge."
)


def build_sources(chunks):
    """Turn chunks into numbered text blocks."""
    blocks = []
    for number, chunk in enumerate(chunks, start=1):
        # build one block like:
        # [1] Document: <title>, page <page_start>
        # <content>
        block = f"[{number}] Document: {chunk.document.title}, page {chunk.page_start}\n{chunk.content}"
        blocks.append(block)
    return "\n\n".join(blocks)


def build_prompt(question, chunks):
    sources = build_sources(chunks)
    return f"Sources:\n\n{sources}\n\nQuestion: {question}"

def select_relevant(chunks, max_distance=None):
    """Keep only chunks that are close enough to the question."""
    if max_distance is None:
        max_distance = settings.RETRIEVAL_MAX_DISTANCE
        
    return [chunk for chunk in chunks if chunk.distance <= max_distance]

NO_ANSWER = "I don't know based on your documents."


def answer_question(question, user, k=5):
    # TODO 1: get the chunks with retrieve(), as a list
    chunks = list(retrieve(question, user, k))

    # TODO 2: keep only the relevant chunks
    relevant = select_relevant(chunks)

    # TODO 3: if there are none, return the "no answer" result
    # WITHOUT calling the LLM:
    # {"answer": NO_ANSWER, "sources": []}
    if not relevant:
        return {"answer": NO_ANSWER, "sources": []}

    prompt = build_prompt(question, relevant)
    answer = call_llm(SYSTEM_RULES, prompt)

    # TODO 4: return {"answer": answer, "sources": [...]}
    # Each source is a dict with:
    # number, document_id, document_title, page, distance
    # The number starts at 1, in the same order as in the prompt.
    sources = [
    {
        "number": number,
        "document_id": chunk.document_id,
        "document_title": chunk.document.title,
        "page": chunk.page_start,
        "distance": round(chunk.distance, 3),
    }
    for number, chunk in enumerate(relevant, start=1)
    ]

    return {"answer": answer, "sources": sources}
    
