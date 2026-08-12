# Data Description (data/)

This folder holds the OWN Coach knowledge base and evaluation data.

## Contents

- `docs/` — the 7 OWN knowledge documents (Markdown). These are the corpus the
  RAG system will index.
- `sample_data.csv` — one row per document with metadata:
  `doc_id, title, doc_type, word_count, char_count, est_chunks_500, main_topics`.
- `eval_questions.csv` — 12 evaluation questions:
  `q_id, question, expected_answer_summary, supporting_doc, risk_to_watch`.

## Safety

All content is self-authored / fictional brand material. There is **no** real
member data, personal information, financial data, or confidential content, so it
is safe to publish. The production system must only ever index brand/policy
documents like these — never real Owner data.

For the full narrative description, see `../docs/data_description.md`.
