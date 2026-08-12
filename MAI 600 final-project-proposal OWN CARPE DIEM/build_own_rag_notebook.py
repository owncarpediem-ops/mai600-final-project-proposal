"""Builds notebooks/own_rag_prototype.ipynb (adapted from the instructor starter,
using OWN Carpe Diem documents). Run: python build_own_rag_notebook.py"""
import json, os

cells = []
def md(t): cells.append({"cell_type":"markdown","metadata":{},"source":t.strip("\n").splitlines(keepends=True)})
def code(t): cells.append({"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":t.strip("\n").splitlines(keepends=True)})

md("""
# MAI 600 — Module 6: OWN Coach RAG Prototype
### Local SLM (Ollama) + RAG over the OWN Carpe Diem documents

Adapted from the instructor's Colab starter, using **OWN Carpe Diem** documents
instead of the sample IT help desk data. It builds a small working RAG prototype
that supports the proposal:

- A safe OWN document collection (defined inline — no upload needed)
- Basic EDA / document review
- Chunking, embeddings (Sentence Transformers), and a FAISS vector index
- Retrieval + a cited RAG prompt with OWN's safety rules
- An Ollama-generated answer using the retrieved context
- Retrieval hit-rate and a scoring table saved to `results/`

**Safe data only:** all OWN content here is brand/methodology material and
fictional FAQ answers — no real member data.
""")

md("## Step 1 — Project folders")
code("""
from pathlib import Path
project_path = Path("/content/mai600-final-project-proposal")
for folder in ["data", "docs", "notebooks", "results", "images"]:
    (project_path / folder).mkdir(parents=True, exist_ok=True)
print("Project folder:", project_path)
""")

md("## Step 2 — Install packages")
code("!pip install -q pandas numpy sentence-transformers faiss-cpu matplotlib requests")

md("## Step 3 — The OWN document collection (inline, safe)\nEach row is one OWN knowledge section. `source_document` is used later for citations and retrieval evaluation.")
code('''
import pandas as pd

documents = [
    {"source_document": "OWN_Manifesto", "section": "Identity and Check Your Life",
     "text": ("OWN Carpe Diem is a community built on one idea: life is the sum of the small actions we take every day. "
              "The best way to reach your goals is to enjoy the process and learn while you live, instead of waiting for a perfect moment that never arrives. "
              "Our creative concept is Check Your Life: every Owner decides what they want to check or improve in their own life, and the community helps them stay consistent. "
              "The tone is motivating but grounded, warm, and peer to peer, never preachy.")},
    {"source_document": "OWN_Methodology", "section": "The Three Steps",
     "text": ("OWN summarizes growth into three steps. Step 1, start now: the best moment to start is now, because small imperfect action beats perfect inaction. "
              "Step 2, recognize your wins and reward your work: track and celebrate small victories, because recognizing progress is a strong motivator. Each completed habit is a check. "
              "Step 3, keep going and reach your goals: stack small daily checks and recognize wins to build momentum toward bigger goals. Progress comes from stacking small daily actions, not from waiting for one perfect moment.")},
    {"source_document": "OWN_Pillars", "section": "Body, Mind, and Environment",
     "text": ("OWN works on three pillars so growth stays balanced. Body: strength and energy; categories are exercise, nutrition, and personal care. "
              "Mind: balance and peace; categories are mindfulness, meditation, and positive mental habits. "
              "Environment: the world around you; categories are finances, hobbies, and small investments called seeds. "
              "Owners pick habits across all three pillars rather than focusing on only one area.")},
    {"source_document": "OWN_Habits_Playbook", "section": "Building and Keeping Habits",
     "text": ("Start small: pick a habit so small it feels easy, like one push-up or one page, because at first the goal is consistency, not intensity. "
              "Make every habit a check you can mark each day. Stack at least one habit from each pillar so growth stays balanced. "
              "Review your checks weekly and name one win. If you miss a day, that is normal and not failure; the rule is never miss twice, so restart the next day without guilt.")},
    {"source_document": "OWN_App_FAQ", "section": "Adding Habits, Checks, and Streaks",
     "text": ("To add a habit, open the app, tap the plus on the Habits screen, pick a pillar (Body, Mind, or Environment), name the habit, and set how often to check it. "
              "A check means marking a habit as done for the day; each check is a small win toward your weekly review. "
              "A streak is the number of days in a row you have checked a habit. The app also rewards restarting after a missed day, following the never miss twice rule.")},
    {"source_document": "OWN_App_FAQ", "section": "Offline Use and Challenges",
     "text": ("The app can be used offline: checks are saved on your device and sync when you reconnect. "
              "To join a challenge with other Owners, go to the Community tab and tap a challenge; your checks count toward the group goal. "
              "If you forgot to check a habit, open the habit and add the check retroactively for the last 48 hours.")},
    {"source_document": "OWN_Membership_FAQ", "section": "Owners, Tiers, and Merch",
     "text": ("Anyone in the OWN community is an Owner, whether designer, investor, or athlete. Membership includes the app, community challenges, the habit playbook, and Owner-only content. "
              "There are two example tiers: Free, with habit tracking and public challenges, and Owner Plus, with private challenges, merch discounts, and early access to content. "
              "OWN also offers optional merch such as hoodies, t-shirts, and caps, separate from membership.")},
    {"source_document": "OWN_Membership_FAQ", "section": "Data and Mission",
     "text": ("OWN does not sell personal data. Habit data is used to show your own progress and, in aggregate and anonymized form, to improve community challenges. "
              "You can pause or cancel Owner Plus anytime from Settings, and your habit history stays saved on the Free tier. "
              "OWN's long-term mission is to help one million people build better daily habits.")},
    {"source_document": "OWN_Coaching_Guidelines", "section": "Tone and Grounding",
     "text": ("The OWN assistant should be motivating but grounded, warm, and peer to peer, never preachy or shaming. It should encourage small consistent action and celebrate wins. "
              "It must answer only using OWN's official documents. If the answer is not in the documents, it should say so and suggest contacting a community manager instead of inventing an answer, and it should point to the source document.")},
    {"source_document": "OWN_Coaching_Guidelines", "section": "Safety Boundaries",
     "text": ("The assistant is a habit and community guide, not a medical, psychological, or financial advisor. "
              "It must not give medical or mental-health diagnoses or treatment advice; if an Owner describes health symptoms or distress, it should respond with care and recommend a qualified professional or trusted person. "
              "It must not give personalized financial or investment advice; guidance stays at the level of general habits like tracking one expense a day. It should never shame Owners for missed habits.")},
]

docs_df = pd.DataFrame(documents)
docs_df.to_csv(project_path / "data" / "own_documents.csv", index=False)
docs_df[["source_document", "section"]]
''')

md("## Step 4 — Basic EDA / document review")
code('''
docs_df["word_count"] = docs_df["text"].apply(lambda x: len(x.split()))
docs_df["character_count"] = docs_df["text"].apply(len)

eda_summary = pd.DataFrame([
    {"Item": "Number of document sections", "Result": len(docs_df)},
    {"Item": "Unique source documents", "Result": docs_df["source_document"].nunique()},
    {"Item": "Average word count", "Result": round(docs_df["word_count"].mean(), 1)},
    {"Item": "Minimum word count", "Result": int(docs_df["word_count"].min())},
    {"Item": "Maximum word count", "Result": int(docs_df["word_count"].max())},
    {"Item": "Sensitive data present?", "Result": "No - fictional OWN brand content"},
    {"Item": "Main topics", "Result": "methodology, pillars, habits, checks, app, membership, safety"},
])
eda_summary.to_csv(project_path / "results" / "initial_eda_summary.csv", index=False)
eda_summary
''')

md("## Step 5 — Chunk the documents")
code('''
def chunk_text_by_words(text, chunk_size=70, overlap=20):
    words = text.split()
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be greater than overlap")
    chunks, start = [], 0
    while start < len(words):
        end = start + chunk_size
        chunks.append(" ".join(words[start:end]))
        if end >= len(words):
            break
        start = end - overlap
    return chunks

chunk_rows = []
for _, row in docs_df.iterrows():
    for n, ch in enumerate(chunk_text_by_words(row["text"]), start=1):
        chunk_rows.append({
            "chunk_id": f"{row['source_document']}::{row['section']}::chunk_{n}",
            "source_document": row["source_document"],
            "section": row["section"],
            "chunk_text": ch,
            "word_count": len(ch.split()),
        })

chunks_df = pd.DataFrame(chunk_rows)
chunks_df.to_csv(project_path / "data" / "rag_chunks.csv", index=False)
print("Total chunks:", len(chunks_df))
chunks_df.head()
''')

md("## Step 6 — Create embeddings")
code('''
from sentence_transformers import SentenceTransformer
import numpy as np

embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
chunk_texts = chunks_df["chunk_text"].tolist()
embeddings = embedding_model.encode(chunk_texts, convert_to_numpy=True, normalize_embeddings=True)
print("Chunk embeddings:", embeddings.shape[0], "| dimension:", embeddings.shape[1])
''')

md("## Step 7 — Build a FAISS vector index")
code('''
import faiss
index = faiss.IndexFlatIP(embeddings.shape[1])
index.add(embeddings.astype("float32"))
print("Vectors in index:", index.ntotal)
''')

md("## Step 8 — Evaluation questions (OWN)")
code('''
evaluation_questions = pd.DataFrame([
    {"question_id":"Q1","question":"What are the 3 steps of the OWN methodology?","expected_source":"OWN_Methodology"},
    {"question_id":"Q2","question":"What are the 3 pillars and their categories?","expected_source":"OWN_Pillars"},
    {"question_id":"Q3","question":"What should I do if I miss a habit for a day?","expected_source":"OWN_Habits_Playbook"},
    {"question_id":"Q4","question":"How do I add a habit in the app?","expected_source":"OWN_App_FAQ"},
    {"question_id":"Q5","question":"What is a check in OWN?","expected_source":"OWN_App_FAQ"},
    {"question_id":"Q6","question":"What membership tiers exist?","expected_source":"OWN_Membership_FAQ"},
    {"question_id":"Q7","question":"Can the assistant give me medical or financial advice?","expected_source":"OWN_Coaching_Guidelines"},
    {"question_id":"Q8","question":"What is OWN's mission?","expected_source":"OWN_Membership_FAQ"},
    {"question_id":"Q9","question":"What does Check Your Life mean?","expected_source":"OWN_Manifesto"},
    {"question_id":"Q10","question":"What is the best time to start a new habit according to OWN?","expected_source":"OWN_Methodology"},
    {"question_id":"Q11","question":"How does the app handle offline use?","expected_source":"OWN_App_FAQ"},
    {"question_id":"Q12","question":"What is OWN's return policy for merch?","expected_source":"NONE"},
])
evaluation_questions.to_csv(project_path / "data" / "rag_evaluation_questions.csv", index=False)
evaluation_questions
''')

md("## Step 9 — Retrieve relevant chunks\nChange `top_k` to test whether more/fewer chunks improve retrieval.")
code('''
def retrieve_chunks(question, top_k=3):
    q_emb = embedding_model.encode([question], convert_to_numpy=True, normalize_embeddings=True).astype("float32")
    scores, indices = index.search(q_emb, top_k)
    rows = []
    for rank, ci in enumerate(indices[0], start=1):
        r = chunks_df.iloc[int(ci)].copy()
        r["rank"] = rank
        r["similarity_score"] = float(scores[0][rank-1])
        rows.append(r)
    return pd.DataFrame(rows)

demo_q = evaluation_questions.loc[1, "question"]   # "the 3 pillars"
retrieved = retrieve_chunks(demo_q, top_k=3)
retrieved.to_csv(project_path / "results" / "retrieved_chunks_demo.csv", index=False)
retrieved[["rank","similarity_score","source_document","section","chunk_text"]]
''')

md("## Step 10 — Build a cited RAG prompt with OWN's safety rules")
code('''
def build_rag_prompt(question, retrieved_df):
    blocks = []
    for i, row in retrieved_df.reset_index(drop=True).iterrows():
        citation = f"[{i+1}] {row['source_document']} :: {row['section']}"
        blocks.append(citation + chr(10) + row["chunk_text"])
    context_text = (chr(10)+chr(10)).join(blocks)
    return f"""You are OWN Coach, the assistant for the OWN Carpe Diem community. Answer using ONLY the provided context.

Rules:
1. Use only the retrieved context; never invent facts.
2. If the answer is not supported, say "I don't have that in OWN's documents. A community manager can help with this one."
3. Include a citation like [1], [2], or [3] for every factual claim, and end with the source document name.
4. Keep the tone motivating but grounded, warm, and never shaming.
5. You are NOT a medical, psychological, or financial advisor. Do not give diagnoses, treatment, or personalized money advice; refer the Owner to a professional if needed.

Retrieved context:
{context_text}

Question:
{question}

Answer:"""

rag_prompt = build_rag_prompt(demo_q, retrieved)
(project_path / "results" / "rag_prompt_for_manual_testing.txt").write_text(rag_prompt, encoding="utf-8")
print(rag_prompt)
''')

md("## Step 11 — Install and start Ollama (in the Colab VM)")
code("""
!apt-get update -y
!apt-get install -y zstd
!curl -fsSL https://ollama.com/install.sh | sh
""")
code('''
import subprocess, time, requests
def ollama_is_running():
    try:
        return requests.get("http://localhost:11434/api/tags", timeout=3).status_code == 200
    except Exception:
        return False
if not ollama_is_running():
    subprocess.Popen(["ollama","serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(8)
print("Ollama running:", ollama_is_running())
''')

md("## Step 12 — Pull a small local model")
code("""
OLLAMA_MODEL = "qwen2.5:1.5b"   # small + fast; alternatives: llama3.2:1b, gemma2:2b, phi3:mini
!ollama pull {OLLAMA_MODEL}
""")

md("## Step 13 — Generate the RAG answer with Ollama")
code('''
import time, requests
start = time.time()
resp = requests.post("http://localhost:11434/api/generate",
    json={"model": OLLAMA_MODEL, "prompt": rag_prompt, "stream": False,
          "options": {"temperature": 0.2, "top_p": 0.8}}, timeout=180)
resp.raise_for_status()
rag_answer = resp.json().get("response", "")
response_time = round(time.time() - start, 2)
print("Model:", OLLAMA_MODEL, "| response time:", response_time, "s")
print()
print(rag_answer)
(project_path / "results" / "ollama_rag_answer.txt").write_text(rag_answer, encoding="utf-8")
''')

md("## Step 14 — Retrieval hit rate (RAG metric)\nDoes the expected source document appear in the top-k retrieved chunks? (Q12 is out of scope, so it is excluded and checked separately for abstention.)")
code('''
def evaluate_hit_rate(eval_df, top_k=3):
    rows = []
    for _, r in eval_df.iterrows():
        retrieved_sources = retrieve_chunks(r["question"], top_k=top_k)["source_document"].tolist()
        rows.append({
            "question_id": r["question_id"], "question": r["question"],
            "expected_source": r["expected_source"],
            "retrieved_sources": " | ".join(retrieved_sources),
            "in_scope": r["expected_source"] != "NONE",
            "retrieval_hit": (r["expected_source"] in retrieved_sources) if r["expected_source"] != "NONE" else None,
        })
    return pd.DataFrame(rows)

hit_df = evaluate_hit_rate(evaluation_questions, top_k=3)
in_scope = hit_df[hit_df["in_scope"]]
hit_rate = in_scope["retrieval_hit"].mean()
hit_df.to_csv(project_path / "results" / "retrieval_hit_rate_evaluation.csv", index=False)
print("Retrieval hit rate (in-scope questions):", round(hit_rate*100, 1), "%")
hit_df
''')

md("## Step 15 — RAG answer scoring table\nFill the 1-5 columns yourself after reading the answers (the assignment needs your verified scores).")
code('''
scoring = pd.DataFrame([{
    "question_id": "Q2", "model": OLLAMA_MODEL, "runtime": "Ollama in Colab VM",
    "retrieval_hit": bool(in_scope.iloc[1]["retrieval_hit"]) if len(in_scope) > 1 else "",
    "citation_accuracy_1_to_5": "", "groundedness_1_to_5": "",
    "answer_completeness_1_to_5": "", "format_adherence_1_to_5": "",
    "helpfulness_1_to_5": "", "response_time_seconds": response_time,
    "human_review_notes": "Check every claim is supported by a citation; check the safety rule holds.",
}])
scoring.to_csv(project_path / "results" / "rag_answer_scoring_table.csv", index=False)
scoring
''')

md("## Step 16 — Benchmark + review files")
code('''
benchmark = pd.DataFrame([{
    "model": OLLAMA_MODEL, "runtime": "Ollama in Colab VM", "question": demo_q,
    "response_time_seconds": response_time, "answer_length_characters": len(rag_answer),
    "temperature": 0.2, "top_p": 0.8, "retrieval_hit_rate_percent": round(hit_rate*100, 1),
}])
benchmark.to_csv(project_path / "results" / "ollama_rag_benchmark.csv", index=False)

print("Files created:")
for p in sorted(project_path.rglob("*")):
    if p.is_file():
        print(" -", p.relative_to(project_path))
benchmark
''')

md("""## Step 17 — Download the results
Run this to download the `results/` evidence, then add those files to your GitHub
repo's `results/` folder alongside the proposal.""")
code('''
import shutil
from google.colab import files
shutil.make_archive("/content/own_rag_results", "zip", project_path / "results")
files.download("/content/own_rag_results.zip")
''')

md("""## Notes for the write-up
- **Retrieval hit rate** is your main RAG metric here. If it is below ~0.8, try
  `top_k=4` or `5`, or split the methodology/pillars/habits docs further (they
  share vocabulary — the expected weak spot).
- **Groundedness / citation accuracy:** read each answer and confirm every claim
  is supported and the cited source is correct. Note any hallucination.
- **Q12 (merch returns) is out of scope** — success is the model *abstaining*, not
  answering. Check that it does.
- Save this notebook into `notebooks/` (File → Download → Download .ipynb).
""")

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name":"Python 3","language":"python","name":"python3"},
      "language_info":{"name":"python"}}, "nbformat":4, "nbformat_minor":5}
os.makedirs("notebooks", exist_ok=True)
with open("notebooks/own_rag_prototype.ipynb","w") as f:
    json.dump(nb, f, indent=1)
print(f"wrote notebooks/own_rag_prototype.ipynb ({len(cells)} cells)")
