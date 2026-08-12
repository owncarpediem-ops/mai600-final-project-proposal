"""Builds notebooks/initial_eda.ipynb. Run: python build_eda_notebook.py"""
import json, os

cells = []
def md(t): cells.append({"cell_type":"markdown","metadata":{},"source":t.strip("\n").splitlines(keepends=True)})
def code(t): cells.append({"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":t.strip("\n").splitlines(keepends=True)})

md("""
# Module 6 — Initial EDA / Document Review
## OWN Coach (SLM + RAG)

This notebook reviews the OWN Carpe Diem document collection that will be the
knowledge base for the RAG assistant. It is a **document review**, not a heavy
ML notebook: it counts documents, measures length, estimates how many chunks the
corpus will produce, checks for duplicates/empties, and surfaces the main topics.

### How to run
Google Colab or a local env with `pandas` and `matplotlib`.
Upload the `data/` folder (the 7 `.md` docs, `sample_data.csv`, and
`eval_questions.csv`) or run from the repo folder.
""")

md("## 1. Setup")
code("""
# !pip install -q pandas matplotlib
import os, glob, re
from collections import Counter
import pandas as pd
import matplotlib.pyplot as plt

DOCS_DIR = "data/docs"
os.makedirs("images", exist_ok=True)
print("docs found:", len(glob.glob(os.path.join(DOCS_DIR, "*.md"))))
""")

md("## 2. Load the documents")
code("""
rows = []
for path in sorted(glob.glob(os.path.join(DOCS_DIR, "*.md"))):
    text = open(path, encoding="utf-8").read()
    doc_id = os.path.basename(path).replace(".md", "")
    rows.append({
        "doc_id": doc_id,
        "words": len(text.split()),
        "chars": len(text),
        "lines": text.count(chr(10)) + 1,
        "text": text,
    })
docs = pd.DataFrame(rows)
docs[["doc_id", "words", "chars", "lines"]]
""")

md("## 3. Corpus summary (the EDA table)")
code('''
CHUNK_SIZE = 500      # characters per chunk (planned)
CHUNK_OVERLAP = 100

docs["est_chunks"] = (docs["chars"] / (CHUNK_SIZE - CHUNK_OVERLAP)).apply(lambda x: max(1, round(x)))

summary = {
    "Number of documents": len(docs),
    "Total words": int(docs["words"].sum()),
    "Average words / doc": round(docs["words"].mean(), 1),
    "Shortest doc (words)": int(docs["words"].min()),
    "Longest doc (words)": int(docs["words"].max()),
    "Total characters": int(docs["chars"].sum()),
    "Planned chunk size (chars)": CHUNK_SIZE,
    "Planned overlap (chars)": CHUNK_OVERLAP,
    "Estimated total chunks": int(docs["est_chunks"].sum()),
    "Empty documents": int((docs["words"] == 0).sum()),
    "Duplicate documents": int(docs["text"].duplicated().sum()),
    "Sensitive data present?": "No (fictional / brand content)",
}
pd.DataFrame(summary.items(), columns=["Item", "Result"])
''')

md("## 4. Words and estimated chunks per document")
code('''
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.5))
ax1.barh(docs["doc_id"], docs["words"], color="#3f8f6b", edgecolor="#333")
ax1.set_title("Words per document"); ax1.invert_yaxis()
ax2.barh(docs["doc_id"], docs["est_chunks"], color="#4a6fa5", edgecolor="#333")
ax2.set_title("Estimated chunks per document"); ax2.invert_yaxis()
plt.tight_layout()
plt.savefig("images/eda_doc_lengths.png", dpi=150, bbox_inches="tight")
plt.show()
''')

md("## 5. Main topics (keyword frequency)\nA quick, non-ML view of what the corpus is about, after removing common stop words.")
code('''
STOP = set(("the a an and or to of in is are for you your it that this with on as be "
            "we our they will can if not do does no yes each any their them from at by "
            "own carpe diem owner owners about into how what when who why").split())

allwords = re.findall(r"[a-zA-Z]+", " ".join(docs["text"]).lower())
content = [w for w in allwords if w not in STOP and len(w) > 3]
top = Counter(content).most_common(20)
pd.DataFrame(top, columns=["term", "count"])
''')

md("## 6. Document types (metadata)")
code('''
meta = pd.read_csv("data/sample_data.csv")
display(meta[["doc_id", "doc_type", "word_count", "est_chunks_500", "main_topics"]])
print("\\nDocument types:", meta["doc_type"].value_counts().to_dict())
''')

md("## 7. Evaluation questions preview\nThe small question set used to measure retrieval hit rate, citation accuracy, and groundedness.")
code('''
qs = pd.read_csv("data/eval_questions.csv")
print("Number of evaluation questions:", len(qs))
print("Out-of-scope questions (should abstain):",
      (qs["supporting_doc"].str.contains("none", case=False)).sum())
qs[["q_id", "question", "supporting_doc", "risk_to_watch"]]
''')

md("""## 8. Observations
_(Write your own notes after running.)_
- The corpus is small (7 docs, ~1,500 words, ~18 chunks) — a good size to start a
  RAG prototype and reason about retrieval quality.
- No sensitive or personal data: all content is OWN brand/methodology material
  and fictional FAQ answers.
- Documents are short and topical, which should make chunk boundaries clean; the
  main retrieval risk is overlap between the methodology, pillars, and habits
  docs, which share vocabulary.
- One evaluation question (Q12) is deliberately out-of-scope to test whether the
  assistant abstains instead of hallucinating.
""")

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name":"Python 3","language":"python","name":"python3"},
      "language_info":{"name":"python"}}, "nbformat":4, "nbformat_minor":5}
os.makedirs("notebooks", exist_ok=True)
with open("notebooks/initial_eda.ipynb","w") as f:
    json.dump(nb, f, indent=1)
print(f"wrote notebooks/initial_eda.ipynb ({len(cells)} cells)")
