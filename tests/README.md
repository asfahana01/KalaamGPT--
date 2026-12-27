# `tests/`

[Back to the project README](../README.md)

## Purpose

This directory holds the committed automated unit tests. Tests currently focus on the standalone D-ID helper's request construction and provider error handling.

## Contents

| File | Coverage |
|---|---|
| [`test_did_avatar.py`](test_did_avatar.py) | Uses mocked HTTP responses to check talk creation payloads, URL-escaped IDs, malformed credentials, and safe classification of provider errors. No live D-ID request is made. |

## Running and maintenance

Run from the repository root:

```bash
python -m unittest discover -s tests -v
```

The tests use Python's `unittest` and `unittest.mock`; application startup, Groq credentials, and a Chroma collection are not needed for this test module. Add focused regression cases alongside the feature they cover and mock network calls to keep tests deterministic.
