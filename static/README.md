# `static/`

[Back to the project README](../README.md)

## Purpose

This directory contains browser-delivered JavaScript, CSS, and image/media assets for the Flask templates. Flask serves files under the `/static/` URL path. Page markup that consumes these assets is in [`../templates/README.md`](../templates/README.md).

## Contents

| File | Purpose |
|---|---|
| [`style.css`](style.css) | Shared styles for the landing page, authentication pages, and chat UI. |
| [`avatar.css`](avatar.css) | Avatar-page layout, states, transcript, and playback-control styling. |
| [`landing.js`](landing.js) | Landing page behavior such as quote rotation, scrolling, and reveal effects. |
| [`script.js`](script.js) | Chat interface behavior: account/conversation requests, rendering, actions, and microphone input. |
| [`avatar.js`](avatar.js) | Avatar interaction: `/api/avatar/chat`, browser speech recognition/synthesis, prerecorded video playback, and controls. |
| [`images/`](images/README.md) | Project image and video assets referenced by page templates and scripts. |

## Use and maintenance

Templates reference assets by `/static/...` URLs. Keep filenames and URL paths synchronized when replacing or adding assets. `avatar.js` uses the browser Web Speech APIs; these are not Python services and their availability depends on the client browser.

No separate JavaScript package manifest or frontend build step is present. Avoid introducing a bundler assumption into run instructions unless the project adds and documents one.
