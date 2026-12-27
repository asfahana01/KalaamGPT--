# `tests/`

[Back to the project README](../README.md)

## Coverage

The pytest suite covers:

- Authentication: registration, duplicate registration, valid/invalid login, password hashes, protected routes, logout, and user isolation.
- Conversations: health and chat routes, automatic titles, history/message persistence, rename/delete, ownership, and avatar history.
- RAG: empty/invalid input, mocked app-level generation, and isolated pipeline tests for embedding, top-3 retrieval, context construction, missing collection, dependency failures, and unexpected model responses.
- D-ID helper: mocked HTTP request construction and provider-error handling.

The image upload/vision feature is not present in the current Flask routes or chat composer, so no image-chat integration test is run. CNN and TensorFlow are outside this test scope.

## Run and report

From the repository root:

```bash
python -m pytest tests -q --junitxml=evaluation/pytest_report.xml
```

Tests use temporary SQLite databases. Groq, embeddings, Chroma, and D-ID are mocked only in isolated unit tests; those results do not count as real RAG evaluation. Run live retrieval and latency measurements separately:

```bash
python scripts/knowledge_word_count.py
python scripts/evaluate_rag.py
python scripts/latency_benchmark.py
```

The live scripts require the local FastEmbed model, the populated Chroma collection, and valid Groq credentials.
