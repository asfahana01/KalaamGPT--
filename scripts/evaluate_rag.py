import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import rag_pipeline


CHUNK_SIZE = 300
CHUNK_OVERLAP = 50
TOP_K = 3


def expected_chunk_ids(words, passages):
    chunks = [
        " ".join(words[start:start + CHUNK_SIZE])
        for start in range(0, len(words), CHUNK_SIZE - CHUNK_OVERLAP)
        if words[start:start + CHUNK_SIZE]
    ]
    relevant = set()
    for passage in passages:
        found = [index for index, chunk in enumerate(chunks) if passage.casefold() in chunk.casefold()]
        if not found:
            raise ValueError(f"Ground-truth passage is not present in the ingested corpus: {passage}")
        relevant.update(f"chunk_{index}" for index in found)
    return relevant


def passage_source_labels(corpus_text, passage):
    normalized_text = " ".join(corpus_text.split())
    normalized_passage = " ".join(passage.split())
    matches = [
        match.start()
        for match in re.finditer(re.escape(normalized_passage), normalized_text, re.IGNORECASE)
    ]
    labels = []
    for position in matches:
        source_tags = list(re.finditer(r"\[SOURCE:\s*([^\]]+)\]", normalized_text[:position]))
        if source_tags:
            labels.append(source_tags[-1].group(1))
    return labels


def main():
    base = BASE_DIR
    dataset = json.loads((base / "evaluation" / "rag_dataset.json").read_text(encoding="utf-8"))
    corpus_text = (base / "knowledge_base" / "kalam_data.txt").read_text(encoding="utf-8")
    corpus_words = corpus_text.split()
    rows = []

    for item in dataset:
        source_labels = [
            label
            for passage in item["expected_relevant_passages"]
            for label in passage_source_labels(corpus_text, passage)
        ]
        if not any(label.casefold() == item["expected_source"].casefold() for label in source_labels):
            raise ValueError(f"Ground-truth passage is not under expected source: {item['expected_source']}")
        expected_ids = expected_chunk_ids(corpus_words, item["expected_relevant_passages"])
        embedding = list(rag_pipeline.embedder.embed([item["question"]]))[0].tolist()
        results = rag_pipeline.collection.query(query_embeddings=[embedding], n_results=TOP_K)
        documents = results.get("documents", [[]])[0]
        ids = results.get("ids", [[]])[0]
        relevant_flags = [chunk_id in expected_ids for chunk_id in ids]
        relevant_retrieved = sum(relevant_flags)
        reciprocal_rank = next(
            (1.0 / (rank + 1) for rank, flag in enumerate(relevant_flags) if flag),
            0.0,
        )
        rows.append({
            "question": item["question"],
            "expected_source": item["expected_source"],
            "passage_source_labels_found": sorted(set(source_labels)),
            "expected_relevant_passages": item["expected_relevant_passages"],
            "expected_relevant_chunk_ids": sorted(expected_ids),
            "retrieved_chunk_ids": ids,
            "top_3_chunks": documents,
            "relevant_retrieved": relevant_retrieved,
            "precision_at_3": relevant_retrieved / TOP_K,
            "recall_at_3": relevant_retrieved / len(expected_ids),
            "mrr": reciprocal_rank,
            "expected_content_retrieved": bool(relevant_retrieved),
        })

    precision = sum(row["precision_at_3"] for row in rows) / len(rows)
    recall = sum(row["recall_at_3"] for row in rows) / len(rows)
    mrr = sum(row["mrr"] for row in rows) / len(rows)
    report = {
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset_path": "evaluation/rag_dataset.json",
        "ground_truth_method": (
            "Exact expected-passage matching against the same 300-word, 50-word-overlap "
            "corpus chunks; matching chunk IDs are labeled relevant."
        ),
        "top_k": TOP_K,
        "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
        "chroma_collection": rag_pipeline.collection.name,
        "query_count": len(rows),
        "precision_at_3": precision,
        "recall_at_3": recall,
        "mrr": mrr,
        "questions": rows,
    }
    output = base / "evaluation" / "rag_evaluation.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
