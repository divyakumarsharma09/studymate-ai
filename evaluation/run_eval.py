import json
import sys
import time
from pathlib import Path

from backend.rag.qa import answer_question
from backend.rag.vector_store import list_documents

REFUSAL_PHRASES = [
    "cannot find",
    "can't find",
    "could not find",
    "not mentioned",
    "not in the document",
    "does not contain",
    "no information",
]


def contains_any(text: str, words: list) -> bool:
    text = text.lower()
    return any(word.lower() in text for word in words)


def find_doc_id(filename: str) -> str:
    matches = [d for d in list_documents() if d["filename"] == filename]
    if not matches:
        raise SystemExit(f"No uploaded document named {filename}. Upload it first.")
    return matches[-1]["doc_id"]


def ask(question: str, doc_id: str):
    start = time.time()
    try:
        result = answer_question(question, doc_id)
    except Exception as error:
        print("   error:", error)
        result = None
    seconds = time.time() - start
    time.sleep(1)
    return result, seconds


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m evaluation.run_eval evaluation/questions.json")

    config = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    doc_id = find_doc_id(config["filename"])
    questions = config["questions"]
    out_of_scope = config["out_of_scope"]

    times = []
    retrieval_ok = 0
    keyword_ok = 0
    refused = 0

    print("\nQuestions from the document")
    for item in questions:
        result, seconds = ask(item["question"], doc_id)
        times.append(seconds)
        if result is None:
            print(f"ERROR | {item['question']}")
            continue
        found_page = item["expected_page"] in result["sources"]
        has_keyword = contains_any(result["answer"], item["keywords"])
        retrieval_ok += found_page
        keyword_ok += has_keyword
        print(
            f"page {'ok' if found_page else 'MISSED'} | "
            f"keywords {'ok' if has_keyword else 'MISSING'} | "
            f"{seconds:.1f}s | {item['question']}"
        )

    print("\nQuestions NOT in the document (the model should refuse)")
    for question in out_of_scope:
        result, seconds = ask(question, doc_id)
        times.append(seconds)
        if result is None:
            print(f"ERROR | {question}")
            continue
        did_refuse = contains_any(result["answer"], REFUSAL_PHRASES)
        refused += did_refuse
        print(f"{'refused' if did_refuse else 'ANSWERED'} | {seconds:.1f}s | {question}")
        if not did_refuse:
            print("   answer:", result["answer"][:150].replace("\n", " "))

    print("\nSummary")
    print(f"Expected page retrieved: {retrieval_ok}/{len(questions)}")
    print(f"Answers with an expected keyword: {keyword_ok}/{len(questions)}")
    print(f"Correct refusals: {refused}/{len(out_of_scope)}")
    print(f"Average time per question: {sum(times) / max(len(times), 1):.1f}s")


if __name__ == "__main__":
    main()