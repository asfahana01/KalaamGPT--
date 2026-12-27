# `templates/`

[Back to the project README](../README.md)

## Purpose

This directory contains Jinja-compatible HTML documents rendered by Flask routes. These pages provide the landing, authentication, conversation, and avatar interfaces; behavior and presentation are supplemented by files in [`../static/`](../static/README.md).

## Contents

| Template | Route / purpose |
|---|---|
| [`landing.html`](landing.html) | Public `/` landing page describing Dr. Kalam's life and the project. |
| [`login.html`](login.html) | `/login` form; posts credentials to `/api/auth/login`. |
| [`signup.html`](signup.html) | `/signup` form; posts account details to `/api/auth/signup`. |
| [`index.html`](index.html) | Signed-in `/chat` conversation interface; loads `/static/script.js`. |
| [`avatar.html`](avatar.html) | Signed-in `/avatar` voice/avatar interface; loads `/static/avatar.js`. |

## Use and maintenance

The Flask route handlers in [`../app.py`](../app.py) render these templates. Keep route paths, form field IDs, JavaScript selectors, and static asset references aligned when editing markup. Authentication is enforced by Flask route decorators for `/chat` and `/avatar`; template visibility alone is not access control.

There is no frontend build system or template-specific dependency beyond Flask and the browser platform. Voice support in the avatar template depends on client Web Speech API support and permissions.
