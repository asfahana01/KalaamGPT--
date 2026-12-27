# `static/images/`

[Back to the project README](../../README.md)

## Purpose

This directory stores visual assets loaded by the landing, chat, and avatar pages through Flask's `/static/images/` URL path.

## Contents

| File | Use in project |
|---|---|
| `apj_landing.jpg` | Landing-page hero portrait. |
| `avatar_kalam.jpeg` | Avatar-page still image and video poster/fallback. |
| `avatar_video.mp4` | Prerecorded, muted loop displayed while browser speech plays; it is not lip-synchronized. |
| `guiding-souls.webp` | Landing-page book/feature imagery. |
| `ignited-minds.png` | Landing-page book imagery. |
| `india-2020.jpg` | Landing-page book imagery. |
| `kalam_portrait.jpg` | Chat-page avatar/hero imagery. |
| `logo.png`, `logo-nobg.png` | Brand and favicon imagery. |
| `my-journey.png` | Landing-page book imagery. |
| `turning-points.png` | Landing-page book imagery. |
| `wings-of-fire.png` | Landing-page book imagery. |

## Use and maintenance

Image and video paths are referenced directly from HTML, CSS, and JavaScript. Keep references synchronized with actual filenames and check that optimized assets retain suitable dimensions and formats. The avatar image/video is presented in the UI as an AI-generated representation inspired by Dr. Kalam, not as Dr. Kalam himself.

The root MIT license applies to the project's software; it does not by itself establish rights to photographs, book covers, or other third-party media. Verify asset provenance and distribution permissions before publishing or replacing these files.
