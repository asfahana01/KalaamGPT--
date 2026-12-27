import csv
import os
import statistics
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import rag_pipeline


QUERIES = [
    "What was Kalam's vision for India?",
    "What did Kalam say about failure?",
    "How can youth contribute to nation building?",
    "What is Kalam's PURA vision?",
    "What did Kalam believe about education?",
    "What is Kalam's view of science?",
    "How should India become a developed nation?",
    "What is Kalam's message for students?",
    "What did Kalam say about dreams?",
    "How did Kalam view hard work?",
    "What role does creativity play in development?",
    "What is Kalam's vision for Indian agriculture?",
    "How can technology serve society?",
    "What did Kalam say about leadership?",
    "What is the importance of self-confidence?",
    "How should teachers inspire students?",
    "What did Kalam believe about teamwork?",
    "How can innovation improve India?",
    "What is Kalam's message on responsibility?",
    "How did Kalam describe national transformation?",
]

METRICS = {
    "embedding_ms": "local_query_embedding",
    "retrieval_ms": "local_chroma_retrieval",
    "generation_ms": "external_groq_generation",
    "total_ms": "combined_end_to_end",
}
FIELDS = [
    "row_type", "query_index", "query", "status", "error",
    "embedding_ms", "retrieval_ms", "generation_ms", "total_ms",
    "metric", "sample_count", "average_ms", "median_ms", "minimum_ms", "maximum_ms",
]


def _failure_name(exc):
    return type(exc).__name__


def timed_query(index, question):
    row = {
        "row_type": "query",
        "query_index": index,
        "query": question,
        "status": "failed",
        "error": "",
        "embedding_ms": "",
        "retrieval_ms": "",
        "generation_ms": "",
        "total_ms": "",
    }
    started = time.perf_counter()

    try:
        embedding_started = time.perf_counter()
        embedding = list(rag_pipeline.embedder.embed([question]))[0].tolist()
        row["embedding_ms"] = (time.perf_counter() - embedding_started) * 1000
    except Exception as exc:
        row["error"] = f"embedding:{_failure_name(exc)}"
        return row

    try:
        retrieval_started = time.perf_counter()
        results = rag_pipeline.collection.query(query_embeddings=[embedding], n_results=3)
        row["retrieval_ms"] = (time.perf_counter() - retrieval_started) * 1000
        documents = results.get("documents", [[]])[0]
        context = "\n\n---\n\n".join(documents)
    except Exception as exc:
        row["error"] = f"retrieval:{_failure_name(exc)}"
        return row

    prompt = f"""You are KalaamGPT, an intelligent conversational AI inspired by
Dr. A.P.J. Abdul Kalam — scientist, President of India, and visionary leader.
Answer grounded in this retrieved context; acknowledge when unsupported.

Context from Dr. Kalam's books and speeches:
{context}

User's Question: {question}

Answer as KalaamGPT:"""

    try:
        generation_started = time.perf_counter()
        response = rag_pipeline.client_groq.chat.completions.create(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
            messages=[{"role": "user", "content": prompt}],
            timeout=30.0,
        )
        answer = response.choices[0].message.content
        row["generation_ms"] = (time.perf_counter() - generation_started) * 1000
        if not isinstance(answer, str) or not answer.strip():
            row["error"] = "generation:empty_or_invalid_response"
            return row
    except Exception as exc:
        row["error"] = f"generation:{_failure_name(exc)}"
        return row

    row["total_ms"] = (time.perf_counter() - started) * 1000
    row["status"] = "ok"
    return row


def summary_rows(rows):
    summaries = []
    for field, metric in METRICS.items():
        values = [float(row[field]) for row in rows if row[field] != ""]
        if not values:
            summaries.append({
                "row_type": "summary", "metric": metric, "sample_count": 0,
                "average_ms": "", "median_ms": "", "minimum_ms": "", "maximum_ms": "",
            })
            continue
        summaries.append({
            "row_type": "summary",
            "metric": metric,
            "sample_count": len(values),
            "average_ms": round(statistics.mean(values), 2),
            "median_ms": round(statistics.median(values), 2),
            "minimum_ms": round(min(values), 2),
            "maximum_ms": round(max(values), 2),
        })
    return summaries


def main():
    base = BASE_DIR
    output = base / "evaluation" / "latency_results.csv"
    rows = []
    for index, question in enumerate(QUERIES, 1):
        row = timed_query(index, question)
        for field in METRICS:
            if row[field] != "":
                row[field] = round(row[field], 2)
        rows.append(row)
        print(
            f"{index:02d}/{len(QUERIES)} status={row['status']} "
            f"total_ms={row['total_ms'] or 'n/a'} error={row['error'] or 'none'}"
        )

    summaries = summary_rows(rows)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
        writer.writerows(summaries)

    for summary in summaries:
        print(summary)
    print(f"CSV: {output}")


if __name__ == "__main__":
    main()
