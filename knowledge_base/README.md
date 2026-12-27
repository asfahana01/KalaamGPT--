# `knowledge_base/`

[Back to the project README](../README.md)

## Purpose

This directory contains the consolidated plain-text source that the RAG ingestion script turns into indexed chunks. It is the boundary between the source-material preparation scripts and the ChromaDB vector store.

## Contents

| File | Purpose |
|---|---|
| [`kalam_data.txt`](kalam_data.txt) | Combined text corpus with source labels and separators; read directly by `ingest.py`. |

The text is assembled from PDF books and transcript files; see [`../raw_data/README.md`](../raw_data/README.md) and [`../raw_speeches/README.md`](../raw_speeches/README.md).

## Use and maintenance

Run `python ingest.py` from the repository root to chunk this file, create FastEmbed vectors, and populate `chroma_db/kalam_knowledge`. The ingestion script replaces the collection each time. It does not read the individual PDFs or transcripts directly.

`convertPDF.py` overwrites `kalam_data.txt`; `add_speeches.py` appends to it. Avoid repeated transcript appends, which duplicate content. Review source provenance and permissions before distributing corpus contents. Keep the text encoding UTF-8.

## Dependencies and considerations

This directory itself needs no runtime dependency. Regenerating the vector database requires the packages in [`../requirements.txt`](../requirements.txt), and using the app additionally requires a configured Groq key and an indexed Chroma collection.
