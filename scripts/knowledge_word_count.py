import hashlib
import json
from pathlib import Path

import chromadb


CHUNK_SIZE = 300
CHUNK_OVERLAP = 50
COLLECTION_NAME = "kalam_knowledge"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def main():
    base = Path(__file__).resolve().parent.parent
    source = base / "knowledge_base" / "kalam_data.txt"
    text = source.read_text(encoding="utf-8")
    words = text.split()
    chunks = [
        " ".join(words[start:start + CHUNK_SIZE])
        for start in range(0, len(words), CHUNK_SIZE - CHUNK_OVERLAP)
        if words[start:start + CHUNK_SIZE]
    ]

    client = chromadb.PersistentClient(path=str(base / "chroma_db"))
    collection = client.get_collection(COLLECTION_NAME)
    stored = collection.get(include=["documents"])
    documents = stored.get("documents") or []
    stored_ids = stored.get("ids") or []
    stored_by_id = dict(zip(stored_ids, documents))
    matching_chunks = sum(
        stored_by_id.get(f"chunk_{index}") == chunk
        for index, chunk in enumerate(chunks)
    )

    result = {
        "source_files_used_by_ingest": ["knowledge_base/kalam_data.txt"],
        "character_count": len(text),
        "whitespace_word_count": len(words),
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "preprocessing": "Python str.split() on the combined source, matching ingest.py",
        "chunking": {
            "chunk_size_words": CHUNK_SIZE,
            "overlap_words": CHUNK_OVERLAP,
            "step_words": CHUNK_SIZE - CHUNK_OVERLAP,
            "generated_chunk_count": len(chunks),
            "generated_chunk_word_count": sum(len(chunk.split()) for chunk in chunks),
            "word_count_added_by_chunk_overlap": sum(len(chunk.split()) for chunk in chunks) - len(words),
            "generated_empty_chunk_count": sum(not chunk.strip() for chunk in chunks),
            "generated_exact_duplicate_count": len(chunks) - len(set(chunks)),
        },
        "embedding_model": EMBEDDING_MODEL,
        "chroma": {
            "collection": COLLECTION_NAME,
            "distance_metric": (collection.metadata or {}).get("hnsw:space"),
            "reported_document_count": collection.count(),
            "retrieved_document_count": len(documents),
            "empty_document_count": sum(not (document or "").strip() for document in documents),
            "exact_duplicate_document_count": len(documents) - len(set(documents)),
            "exact_corpus_chunk_matches": matching_chunks,
            "corpus_chunk_mismatches": len(chunks) - matching_chunks,
            "unexpected_document_ids": sorted(set(stored_ids) - {f"chunk_{index}" for index in range(len(chunks))}),
        },
    }
    output = base / "evaluation" / "knowledge_word_count.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
