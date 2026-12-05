import json
import time
from pathlib import Path

from documents.generation import answer_question, is_refusal, select_relevant
from documents.retrieval import retrieve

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
            if not kept:
                refused += 1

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
        results.append({
            "question": item["question"],
            "refused": is_refusal(result["answer"]),
            "answer": result["answer"],
        })
        time.sleep(pause)  # stay under the free tier rate limit

    return results


def evaluate_answers(user, step=4, pause=5):
    items = [i for i in json.loads(GOLDEN_SET.read_text()) if i["answerable"]][::step]
    results = []

    for item in items:
        result = answer_question(item["question"], user)
        cited_pages = sorted({source["page"] for source in result["sources"]})

        results.append({
            "question": item["question"],
            "wrongly_refused": is_refusal(result["answer"]),
            "page_ok": any(page in cited_pages for page in item["expected_pages"]),
            "answer": result["answer"],
        })
        time.sleep(pause)

    return results