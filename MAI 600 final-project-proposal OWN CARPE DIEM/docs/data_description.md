# Data Description (draft — article section)

## What the data is

The knowledge base is a collection of **7 OWN Carpe Diem documents** stored as
Markdown in `data/docs/`. They were authored for this project based on OWN's real
concepts (manifesto, methodology, pillars) with all FAQ specifics — tiers,
prices, app steps — written as fictional placeholders. Nothing in the collection
is private, personal, or confidential.

## What one document represents

Each document is a single coherent knowledge unit that an Owner might ask about:

| doc_id | Type | What it covers |
|---|---|---|
| 01_own_manifesto | brand/philosophy | Identity, "Check Your Life," tone |
| 02_own_methodology | framework | The 3 steps: start now, recognize wins, keep going |
| 03_pillars_guide | framework | The 3 pillars and their categories |
| 04_habits_playbook | how-to guide | Building habits, "never miss twice" |
| 05_app_faq | FAQ | Adding habits, checks, streaks, offline, challenges |
| 06_membership_faq | FAQ | Owners, tiers, merch, data, mission |
| 07_coaching_guidelines | policy | Tone + safety boundaries for the assistant |

Document metadata is recorded in `data/sample_data.csv`
(`doc_id, title, doc_type, word_count, char_count, est_chunks_500, main_topics`).

## Corpus statistics (from the EDA)

- Documents: 7
- Total words: ~1,486 (average ~212 per document)
- Planned chunking: ~500 characters with ~100 overlap → ~18–21 chunks
- Empty documents: 0; Duplicate documents: 0
- Sensitive data: none
- Most frequent content terms: *habit, community, check, pillar, start, small,
  never (miss twice)*

## Evaluation data

`data/eval_questions.csv` holds 12 questions, each with an expected-answer
summary and the document that should support it. Eleven map to a source document;
one (Q12, a merch return policy) is deliberately **out of scope** so the system
can be tested for abstaining instead of hallucinating.

## Known limitations and preprocessing

The corpus is small and clean, so it will not stress retrieval as much as a large,
messy one. Because the methodology, pillars, and habits documents share
vocabulary, the main expected failure is retrieving a neighboring-but-wrong chunk.
Preprocessing is light: parse Markdown headers into section metadata, split into
overlapping chunks, and attach `doc_id` + section so every answer can cite its
source.
