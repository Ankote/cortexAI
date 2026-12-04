
from django.conf import settings
from .llm import call_llm
from .retrieval import retrieve

SYSTEM_RULES = (
    "You answer questions using only the sources provided.\n"
    "If the sources do not contain the answer, say: I don't know based on your documents.\n"
    "After each fact, cite the source number like [1] or [2].\n"
    "Do not use outside knowledge."
)

def is_refusal(answer):
    def normalize(text):
        return text.strip().lower().replace("’", "'").rstrip(".")

    return normalize(answer) == normalize(NO_ANSWER)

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
    chunks = list(retrieve(question, user, k))
    
    relevant = select_relevant(chunks)
    if not relevant:
        return {"answer": NO_ANSWER, "sources": []}

    prompt = build_prompt(question, relevant)
    answer = call_llm(SYSTEM_RULES, prompt)
    if is_refusal(answer):
        answer = NO_ANSWER
        return {"answer": answer, "sources": []}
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
    
