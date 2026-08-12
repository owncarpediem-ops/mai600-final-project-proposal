# Module 6 Final Project Proposal

## 1. Project Title

**OWN Coach: A Local SLM + RAG Assistant for the OWN Carpe Diem Community**

A privacy-friendly assistant that answers Owners' questions about the OWN
methodology, pillars, habits, app, and membership — grounded in OWN's own
documents and always citing its source.

## 2. Problem Definition

**What problem am I solving?** OWN Carpe Diem is a habit-building community. As it
grows toward its mission of helping 1 million people, community managers answer
the same questions over and over: "What are the 3 pillars?", "What do I do if I
miss a day?", "How do I add a habit in the app?", "What does Owner+ include?".
Answering these manually is slow, inconsistent between managers, and does not
scale.

**Who has this problem?** OWN's community managers (who answer repetitive
questions) and Owners (who want fast, correct, on-brand answers at any hour).

**Why is it important?** OWN's whole value is consistency and staying on-brand.
Wrong or off-tone answers hurt trust, and slow answers reduce the daily
engagement the methodology depends on.

**What happens if it is not solved?** Managers stay stuck doing repetitive
support instead of growing the community; Owners get slower and inconsistent
answers; the brand voice drifts.

**What would a successful AI solution improve?** Instant, consistent, on-brand
answers with a citation to the source document, available 24/7, while keeping
the community's content and any member data private.

## 3. Project Relevance

This sits in **business operations / community management** for a real project I
am building (OWN Carpe Diem). The professional value is concrete: it turns a
scattered set of brand and methodology documents into a reliable, self-serve
knowledge assistant. It reduces support load, protects brand consistency, and is
a reusable pattern — the same RAG approach could later power an in-app coach.
It also forces good governance habits early (no personal data, clear safety
boundaries), which matters for a wellness-adjacent community.

## 4. Dataset or Document Collection

**Source:** A small collection of OWN Carpe Diem documents I authored for this
project, based on the brand's real concepts (manifesto, methodology, pillars) but
rewritten as clean, shareable documents. FAQ answers, tiers, and prices are
fictional placeholders.

**Data type:** 7 Markdown documents (brand/philosophy, framework guides, a how-to
playbook, two FAQs, and a coaching/safety policy). Metadata is in
`data/sample_data.csv`; a 12-question evaluation set is in
`data/eval_questions.csv`.

**Number of documents:** 7 documents (~1,500 words total, ~18–21 planned chunks).

**Public / fictional / self-created:** Self-created and brand-based, with all
FAQ specifics fictionalized. Safe to share publicly.

**Why it is safe:** No real Owner data, no personal information, no financials,
nothing confidential. It is brand/methodology content plus invented FAQ answers.

**Privacy / confidentiality concerns:** The production system must **never** ingest
real member data (habit history, contact info). The knowledge base is limited to
brand/policy documents. This is stated in the coaching guidelines document and in
Section 13.

## 5. Background and Data Description

*(This section also seeds the final article — see `docs/`.)*

**Domain context.** OWN Carpe Diem is a community and app built on the idea that
life is the sum of small daily actions. It coaches members ("Owners") through a
3-step methodology and 3 pillars (Body, Mind, Environment), using the concept
"Check Your Life."

**Problem background.** The community's knowledge currently lives across a
brandbook, methodology notes, and informal FAQ answers. Managers answer questions
from memory, which is slow and inconsistent.

**Data source.** The 7 documents in `data/docs/`.

**What one document represents.** Each document is one coherent knowledge unit —
for example, `03_pillars_guide.md` explains the three pillars and their
categories; `05_app_faq.md` is a list of app questions and answers.

**Important sections/fields.** Documents contain a title, topical sections, and
(for FAQs) question/answer pairs. `sample_data.csv` records `doc_id`, `title`,
`doc_type`, `word_count`, `est_chunks_500`, and `main_topics`.

**Known limitations.** The corpus is small and clean, so it will not stress-test
retrieval as hard as a large messy one. Several documents (methodology, pillars,
habits) share vocabulary, which is the main expected retrieval-confusion risk.

**Preprocessing needed.** Light: strip Markdown headers into metadata, split into
~500-character chunks with ~100-character overlap, and attach `doc_id` + section
as metadata for citations.

## 6. Proposed AI Approach

**Selected approach: SLM + RAG** (a locally served small language model with
retrieval-augmented generation).

Concretely: index the 7 documents into a vector store; at question time, retrieve
the top-k relevant chunks and give them to a **local** small model (via Ollama)
that answers **only** from the retrieved context and cites the source document.

## 7. Approach Justification

**Why better than simple prompting?** I could paste all 7 docs into a prompt today
(the corpus is small), but that does not scale as OWN's content grows, wastes
tokens, and gives no citations or retrieval signal. RAG keeps answers grounded in
the *right* passage and returns a source.

**Why RAG is needed.** The answers depend entirely on OWN's own evolving
documents (methodology, pillars, FAQs). This knowledge changes as the community
grows and is exactly the "private, updatable, needs citations" case where RAG
beats both prompting and fine-tuning.

**Why fine-tuning is NOT the main approach (yet).** Fine-tuning changes style and
behavior, not facts. OWN's facts change often, and fine-tuning them in would make
the model stale and hard to update. Tone/voice can be handled with a system prompt
now; a future fine-tune could lock in the OWN voice as a hybrid, but it is not
needed to prove the concept.

**Why a local model.** Privacy (community and future member context stays on our
own machine), cost control (no per-token fees for a high-volume FAQ), and offline
experimentation. A small model (8B or smaller) is enough because RAG supplies the
knowledge — the model only has to read and rephrase provided text.

**Trade-off accepted.** A local small model is less capable than a large hosted
model, so answers may be slightly less fluent and retrieval mistakes are more
visible. I accept this in exchange for privacy, cost, and control, and I mitigate
it with good chunking, citations, and an abstain rule.

**Expected limitations.** Retrieval can miss the right chunk when documents share
vocabulary; a small model may occasionally ignore the "answer only from context"
instruction; the corpus is small, so some questions are simply out of scope (the
system must abstain rather than guess).

## 8. Expected System Output

A short, on-brand, **grounded answer with a citation**. Example format:

```
Answer: OWN has three pillars — Body (exercise, nutrition, personal care),
Mind (mindfulness, meditation, neuro-programming), and Environment (finances,
hobbies, "seeds"). Owners pick habits across all three so growth stays balanced.

Source: 03_pillars_guide.md — "The 3 Pillars"
Confidence: high
```

For out-of-scope questions, the output is an honest abstention:

```
Answer: I don't have that in OWN's documents. A community manager can help with
this one.
Source: none
```

Optionally, the same content can be returned as JSON
(`{"answer": ..., "source": ..., "confidence": ...}`) for use inside the app.

## 9. Baseline Model or Method

**Baseline:** the same local small model prompted **without** retrieval — just the
question, no OWN documents. This shows what the model "knows" on its own (mostly
generic habit advice, no OWN-specific facts, no citations).

**Improved system:** the SLM **with** RAG, which retrieves OWN passages before
answering and cites them. Comparing the two on the evaluation questions shows how
much retrieval improves grounding, correctness, and citation ability.

## 10. Initial EDA or Data Review

Full review in `notebooks/initial_eda.ipynb`. Summary:

| Item | Result |
|---|---|
| Number of documents | 7 |
| Document types | brand/philosophy, framework, how-to guide, FAQ, policy |
| Total words | ~1,486 |
| Average words / doc | ~212 |
| Planned chunk size / overlap | 500 / 100 chars |
| Estimated total chunks | ~18–21 |
| Empty documents | 0 |
| Duplicate documents | 0 |
| Sensitive data present? | No (fictional / brand content) |
| Main topics | habit, community, check, pillar, start, "never miss twice" |

Observation: the corpus is small and clean — a good size to prototype RAG and
reason about retrieval quality. The main retrieval risk is vocabulary overlap
between the methodology, pillars, and habits documents.

## 11. Evaluation Metrics

I will measure success with a 12-question evaluation set
(`data/eval_questions.csv`), each with an expected answer and its supporting
document. As a RAG project, the three required metrics are:

1. **Retrieval hit rate** — for each question, did the correct supporting
   document appear in the top-k retrieved chunks? (target: ≥ 0.8). Measured by
   comparing retrieved `doc_id`s against the expected `supporting_doc`.
2. **Citation accuracy** — did the answer cite the correct source document?
   (target: ≥ 0.8). Measured by checking the cited `doc_id` against the expected
   one.
3. **Groundedness** — is every claim in the answer supported by the retrieved
   text (no invented facts)? Scored 1–5 by human review (and optionally an LLM
   judge), including the out-of-scope question Q12 where the correct behavior is
   to **abstain**.

Supporting metrics: **response time** and **tokens/second** for the local model,
and a **format-adherence** check (answer + source + confidence present).

## 12. AI Tools Usage Plan

| Tool | Planned use |
|---|---|
| Ollama | Serve the local small model (e.g., Llama 3.1 8B or Phi-3-mini) and the embedding model |
| LangChain / LlamaIndex | Build the RAG pipeline (loading, chunking, retrieval, prompt assembly) |
| Chroma / FAISS | Store and search the chunk embeddings |
| Hugging Face | Find/compare embedding models and model cards |
| Claude / ChatGPT | Brainstorm prompts, draft the safety rules, review explanations |
| Claude Code / Copilot | Help scaffold and debug the notebook and helper scripts |

**What I will verify myself:** I will run the pipeline, read the retrieved chunks
for each evaluation question, and confirm the hit rate and citations by hand. I
will check that the safety rules actually trigger (no medical/financial advice)
and that the system abstains on the out-of-scope question rather than guessing.

## 13. Risks, Limitations, and Ethics

- **Hallucination / grounding.** A small model may add facts not in the retrieved
  context. Mitigation: "answer only from provided context," citations, and an
  abstain rule when retrieval is weak.
- **Retrieval failure.** Wrong chunks → wrong or incomplete answers. Mitigation:
  tuned chunking, top-k adjustment, and metadata filters; measured by retrieval
  hit rate.
- **Safety (wellness context).** OWN touches body, mind, and finances. The
  assistant is **not** a medical, psychological, or financial advisor. It must not
  diagnose, treat, or give personalized money advice, and should refer users to a
  professional when they describe health distress. This is encoded in
  `07_coaching_guidelines.md`.
- **Privacy / governance.** The knowledge base must contain only brand/policy
  documents — never real member habit data or personal information. Any future
  personalization must be opt-in and kept separate from the shared index.
- **Bias / tone.** Off-brand or shaming responses would harm the community.
  Mitigation: an explicit tone spec and abstain-over-guess policy.
- **Reliability of a local model.** Smaller models are less consistent.
  Mitigation: keep answers short and grounded; escalate hard questions to a human.

## 14. References or Source Links

See `references.md`. Key tools/resources:

- Ollama — https://ollama.com
- LangChain — https://python.langchain.com
- LlamaIndex — https://docs.llamaindex.ai
- Chroma — https://www.trychroma.com
- FAISS — https://faiss.ai
- Hugging Face Datasets & Models — https://huggingface.co
- Lewis et al. (2020), *Retrieval-Augmented Generation for Knowledge-Intensive
  NLP Tasks* — https://arxiv.org/abs/2005.11401
- OWN Carpe Diem brand documents (self-authored, in `data/docs/`)
