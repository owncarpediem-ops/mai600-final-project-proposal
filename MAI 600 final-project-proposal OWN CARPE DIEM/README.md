# MAI 600 Final Project Proposal — OWN Coach (SLM + RAG)

A local, privacy-friendly assistant that answers OWN Carpe Diem community
questions from OWN's own documents, with citations.

**Approach:** Local small language model (Ollama) + Retrieval-Augmented
Generation (RAG) over a small document collection, with a safety layer.

---

## What this is

This repository is the **Module 6 proposal / final-project milestone**. It defines
the problem, the document collection, the technical approach (SLM + RAG), the
baseline, the evaluation plan, and the risks — plus draft article sections and an
initial data review. It does **not** build the full system yet.

## The idea in one paragraph

OWN Carpe Diem is a habit-building community. Managers answer the same questions
repeatedly ("What are the 3 pillars?", "What if I miss a day?", "What does Owner+
include?"). *OWN Coach* indexes OWN's brand and methodology documents into a
vector store, retrieves the most relevant passages for each question, and has a
**local** small model answer **only** from those passages while citing the source
— keeping answers fast, consistent, on-brand, and private.

## Architecture

![Proposed architecture](images/proposed_architecture.png)

Indexing (offline): documents → chunking → embeddings → vector store.
Answering (per question): question → retrieve top-k chunks → assemble grounded
prompt → local SLM → answer + citation. A safety layer blocks
medical/psychological/financial advice and forces the system to abstain when the
answer is not in the documents.

## Repository contents

```
mai600-final-project-proposal/
├── README.md
├── proposal.md                 # the full 14-section proposal
├── ai_usage_disclosure.md
├── references.md
├── data/
│   ├── data_description.md
│   ├── sample_data.csv         # document metadata
│   ├── eval_questions.csv      # 12-question evaluation set
│   └── docs/                   # the 7 OWN knowledge documents
├── docs/
│   ├── introduction.md         # draft article section
│   ├── background.md           # draft article section
│   └── data_description.md     # draft article section
├── notebooks/
│   ├── initial_eda.ipynb       # document review / EDA
│   └── own_rag_prototype.ipynb # working RAG prototype (embeddings+FAISS+Ollama)
├── results/                    # evidence produced by running the prototype
└── images/
    ├── proposed_architecture.png
    └── eda_doc_lengths.png
```

## Proposal at a glance

| Section | Summary |
|---|---|
| Problem | Repetitive, inconsistent community Q&A doesn't scale |
| Approach | Local SLM (Ollama) + RAG with citations |
| Data | 7 self-authored OWN documents (~1,500 words, ~18–21 chunks), no personal data |
| Baseline | Same local model **without** retrieval |
| Metrics | Retrieval hit rate, citation accuracy, groundedness (+ response time, tokens/s) |
| Key risk | Hallucination / wellness-safety → grounding + abstain + safety layer |

## How to run the EDA

Open `notebooks/initial_eda.ipynb` in Google Colab or locally (needs `pandas`,
`matplotlib`), upload the `data/` folder, and run all cells. It reviews the
corpus (counts, lengths, estimated chunks, topics) and regenerates
`images/eda_doc_lengths.png`.

## AI usage

See `ai_usage_disclosure.md`.
