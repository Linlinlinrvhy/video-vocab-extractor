# video-vocab-extractor

A working pipeline that turns a video lecture course into a verified,
printable vocabulary list: **English word + IPA phonetic transcription +
part of speech + Chinese meaning**, in the exact order the words appear
in the videos.

Built and run end-to-end on a real course: a 21-episode Bilibili CET-4
core-vocabulary course (BV1c6sz61EFw, ~18 hours of video). The pipeline
produced **1,259 verified words**, section-by-section word lists, a
combined word list, and 7 printable per-day long images.

## How it works

1. `bili.py` — fetches the episode list and DASH stream URLs from the
   Bilibili API (visitor cookie, retry with backoff), picks the lowest
   stream (slides are static, low resolution is enough for OCR).
2. `pipeline.sh <cid> <tag>` — per-episode pipeline: mirror download →
   `ffmpeg -vf fps=1/10` (1 frame every 10 seconds) → OCR → word parsing.
3. `ocr_frames.py` — RapidOCR over every frame, outputting JSONL with
   text, confidence and bounding boxes; resumable (skips finished frames).
4. `parse_words.py` — segments the OCR stream into words using the
   large headword shown at the top-left of each slide, merges noise
   segments (<2 frames), and aggregates all text lines per word.
5. Human verification pass (no script): each word's lines are checked
   against the original frames to fix OCR errors and complete the IPA,
   part of speech and Chinese meaning.
6. `render_images.py` — renders the verified lists into printable long
   images with PIL, switching fonts per character (Noto Sans CJK for
   Chinese, DejaVu Sans for Latin/IPA).
7. `batch_all.sh`, `batch2.sh`–`batch7.sh` — batch drivers for all 21
   episodes; finished episodes are skipped, with sleeps between
   episodes to avoid API rate limits.

## Stack

Python 3, RapidOCR (ONNX Runtime), ffmpeg, Pillow. No paid APIs.

## What I want to build next with Grok

- Replace the manual verification pass with an LLM check that compares
  OCR lines against a dictionary and flags mismatches automatically.
- Generalize the parser beyond vocabulary slides (any lecture course →
  structured notes: terms, definitions, translations).
- Use Grok Build / Grok Code agents to refactor the batch pipeline,
  add tests, and release it as a reusable open-source tool for students
  who learn from video courses.
