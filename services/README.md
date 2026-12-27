# `services/`

[Back to the project README](../README.md)

## Purpose

This package contains supporting avatar and speech utilities. The current Flask request flow does not call these helpers; browser voice handling lives in [`../static/avatar.js`](../static/avatar.js) and [`../static/script.js`](../static/script.js).

## Contents

| File | Purpose |
|---|---|
| [`__init__.py`](__init__.py) | Marks this directory as the `services` Python package. |
| [`did_avatar.py`](did_avatar.py) | Small standard-library HTTP client for creating and retrieving D-ID talk jobs, with provider errors normalized into `DidAvatarError`. |
| [`speech_to_text.py`](speech_to_text.py) | Provides transcript control-character cleanup; its module notes browser Web Speech API as the active primary speech-recognition path. |
| [`text_to_speech.py`](text_to_speech.py) | Cleans Markdown-like response text for speech output; not currently wired into the browser/app response path. |

## Use and integration

The D-ID helper exposes `create_talk` and `get_talk` and accepts its key as a function argument. No Flask route invokes it, and there is no D-ID application configuration in `.env.example`. The client uses Python's standard library; its HTTP behavior is unit tested with mocks in [`../tests/test_did_avatar.py`](../tests/test_did_avatar.py).

Keep the distinction between these standalone helpers and the implemented avatar experience explicit when changing documentation or UI: the active page uses browser-native speech synthesis and a bundled prerecorded video.
