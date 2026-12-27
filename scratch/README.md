# `scratch/`

[Back to the project README](../README.md)

## Purpose

This directory contains local integration-style checks and experiments for Flask authentication and chat behavior. It is separate from the default, committed unit-test directory.

## Contents

| File | Purpose |
|---|---|
| [`test_auth_flow.py`](test_auth_flow.py) | Exercises public/protected pages, sign-up validation, password hashing, login/logout sessions, and the absence of removed verification routes. Uses a temporary SQLite database. |
| [`test_rag_chat.py`](test_rag_chat.py) | Exercises authenticated chat persistence and message retrieval while mocking the generated answer; uses a temporary SQLite database. |

Both modules import `app.py`, which imports and initializes `rag_pipeline.py`. As a result, they require the app dependencies, `GROQ_API_KEY`, and an existing `kalam_knowledge` collection even though the chat answer is mocked in the test.

## Running and maintenance

From the repository root, after preparing the environment and Chroma collection:

```bash
python -m unittest scratch.test_auth_flow scratch.test_rag_chat -v
```

Treat these as developer checks, not the dependency-light default suite. Keep temporary test databases isolated and avoid adding private data or credentials to scratch scripts.
