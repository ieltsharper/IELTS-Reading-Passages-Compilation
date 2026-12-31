# One-shot guides – progress

Goal (2026-11-24): every Reading passage on the site gets a "Hướng dẫn One-Shot" (`strategy`) like the teacher's Lời giải One-Shot docx.

## Tooling
- `python _generator/oneshot-dump.py <topic> <slug>` prints a passage with paragraph numbers, questions and key (`--list` lists slugs, `*` = has strategy).
- Write the guide as `_generator/strategy/<topic>/<slug>.json` (see `strategy/psychology/unit-01-optimism-and-health.json`).
- `node _generator/oneshot-apply.mjs <topic> --check` validates (answers = key, quotes occur in passage, all questions covered).
- `node _generator/oneshot-apply.mjs <topic>` writes `strategy` into `data/<topic>.json`; then `node _generator/build-html.mjs` regenerates HTML.
- NOTE: build-data from the original docx would overwrite `strategy`; re-run the apply script afterwards.

## Status (all pushed to main)
- psychology: units 01–09 DONE.
- psychology-p3: units 01–19 DONE.
- recent-actual-test-7: passages 01–18 DONE (passage 01 has no key for Q14–15; guide covers Q16–26 and notes the rest).
- Topics that already had a strategy from the docx: untouched.
- Also DONE 2026-11-25 (own repos, own ONESHOT-PROGRESS.md): IELTS-Reading-Actual-Tests (vol-1/2/3 + practice-1, 69 passages, 806c16d), IELTS-Forecast-Tests (30 Reading passages, bc32bf0).
- NOT yet covered: single-passage practice repos (TFNG, MCQs, Matching etc.).
- Arguable keys flagged inside guides (key kept): psychology-p3 unit-05 Q34, unit-14 Q27.

## Tổng hợp theo topic

Guide mới nằm ở `_generator/strategy/<topic>/<slug>.json`, `study.mjs` đưa vào trang khi build.

| Topic | Xong | Còn lại |
|---|---|---|
| archaeology-history-p2-3 | 4/4 | xong |
| archaeology-p1 | 7/7 | xong |
| education | 8/8 | xong |
| environment-p1 | 15/15 | xong |
| environment-p2 | 24/24 | xong |
| focus-reading | 2/36 | robert-louis-stevenson, childrens-literature-studies-today, rebranding-art-museums, 200-years-of-australian-landscapes-at-the-royal-academy-in-london, mobile-technology-and-language, the-new-zealand-writer-margaret-mahy, rights-for-apes, how-did-music-begin, some-views-on-the-use-of-headphones, australias-megafauna-controversy, what-makes-a-musical-expert, looking-at-daily-life-in-ancient-rome, the-voynich-manuscript, when-people-are-deaf-to-music, does-class-size-matter, the-tuatara-past-and-future, science-and-filmmaking, mark-strizic-a-career-of-an-australian-photographer, what-is-social-history, urban-revitalization-transforming-talbot-park-in-auckland, the-history-of-pencil, ahead-of-its-time, can-we-hold-back-the-flood, mother-tongue-in-education, john-franklin-the-discovery-of-slowness, leaf-cutting-ants-and-fungus, malaria-combat-in-italy, is-graffiti-art-or-crime, how-deserts-are-formed, birds-migration, coastal-archaeology-of-britain, music-language-we-all-speak, what-do-babies-know, the-future-of-the-worlds-languages |
| food-health-p3 | 6/6 | xong |
| history-p1 | 9/9 | xong |
| languages | 5/5 | xong |
| psychology-p3 | 19/19 | xong |
| psychology | 9/9 | xong |
| recent-actual-test-7 | 18/18 | xong |
| socio-cultural | 15/15 | xong |
| space-planets | 5/5 | xong |
| tourism-p1 | 5/5 | xong |
| tourism-p2 | 1/1 | xong |
| tourism-p3 | 2/2 | xong |
