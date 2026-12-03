import json, time
from pathlib import Path
from documents.generation import select_relevant
from documents.retrieval import retrieve
from documents.generation import answer_question

GOLDEN_SET = Path(__file__).parent / "golden_set.json"


def evaluate(user, k=5, max_distance=None):
    items = json.loads(GOLDEN_SET.read_text())

    hits = 0               # a correct page is in the top k
    reciprocal_ranks = []  # 1/rank of the first correct chunk, or 0
    answered = 0           # a correct chunk survives the distance cut
    refused = 0            # no chunk survives the cut (unanswerable questions)
    answerable_total = 0
    unanswerable_total = 0

    for item in items:
        chunks = list(retrieve(item["question"], user, k))
        kept = select_relevant(chunks, max_distance)

        if item["answerable"]:
            answerable_total += 1
            rank = 0
            for i, chunk in enumerate(chunks, start=1):
                if chunk.page_start in item["expected_pages"]:
                    rank = i
                    break

            if rank:
                hits += 1
                reciprocal_ranks.append(1 / rank)
            else:
                reciprocal_ranks.append(0)

            if any(chunk.page_start in item["expected_pages"] for chunk in kept):
                answered += 1
        else:
            unanswerable_total += 1
            refused += 1 if not kept else 0

    return {
        "hit_rate": hits / answerable_total,
        "mrr": sum(reciprocal_ranks) / answerable_total,
        "answered": answered / answerable_total,
        "refused": refused / unanswerable_total,
    }


def evaluate_refusals(user, pause=5):
    items = [i for i in json.loads(GOLDEN_SET.read_text()) if not i["answerable"]]
    results = []

    for item in items:
        result = answer_question(item["question"], user)
        answer = result["answer"].lower().replace("’", "'")
        refused = "don't know" in answer
        called_llm = called_llm = bool(result["sources"])
        results.append({
            "question": item["question"],
            "called_llm": called_llm,
            "refused": refused,
            "answer": result["answer"],
        })

        if called_llm:
            time.sleep(pause)  # stay under the free tier rate limit

    return 


