"""Generates images/proposed_architecture.png — the OWN Coach RAG pipeline."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

INK = "#1b2434"; MUTED = "#55606f"; EDGE = "#8a94a6"
C = {"ingest": "#e3f1ea", "store": "#e8eef8", "query": "#fdeee2", "gen": "#eee8f7", "out": "#fbe9ee"}
B = {"ingest": "#3f8f6b", "store": "#4a6fa5", "query": "#c9782f", "gen": "#7256a8", "out": "#b8496b"}

fig, ax = plt.subplots(figsize=(13, 8.5))
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
fig.patch.set_facecolor("white")


def box(x, y, w, h, title, note, kind, ts=10.5, ns=8.3):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=1.4",
                 linewidth=1.6, edgecolor=B[kind], facecolor=C[kind], zorder=3))
    ax.text(x + w / 2, y + h - 3.2, title, ha="center", va="top", fontsize=ts,
            fontweight="bold", color=INK, zorder=4)
    if note:
        ax.text(x + w / 2, y + (h - 6) / 2, note, ha="center", va="center",
                fontsize=ns, color=MUTED, zorder=4, linespacing=1.4)


def arrow(x0, y0, x1, y1, label=None):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                 mutation_scale=15, linewidth=1.5, color=EDGE, zorder=2))
    if label:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 1.5, label, ha="center",
                fontsize=7.6, color=MUTED, style="italic", zorder=4)


ax.text(50, 97, "OWN Coach — SLM + RAG Architecture", ha="center",
        fontsize=17, fontweight="bold", color=INK)
ax.text(50, 93, "Local small language model (Ollama) grounded in OWN's own "
        "documents, with citations", ha="center", fontsize=10, color=MUTED)

# ---- Indexing pipeline (top row, one-time / on update) ----
ax.text(6, 86, "A. INDEXING  (offline, when documents change)",
        fontsize=9.5, fontweight="bold", color="#7b8698")
box(4, 70, 20, 13, "1. OWN Documents",
    "manifesto, methodology,\npillars, habits, app FAQ,\nmembership, guidelines\n(7 docs, ~18 chunks)", "ingest")
box(28, 70, 18, 13, "2. Chunking",
    "split into ~500-char\npieces with overlap\n(LangChain splitter)", "ingest")
box(50, 70, 18, 13, "3. Embeddings",
    "each chunk -> vector\n(e.g. nomic-embed-text\nvia Ollama / HF)", "ingest")
box(74, 70, 22, 13, "4. Vector Store",
    "Chroma / FAISS\nstores chunk vectors +\nmetadata (doc, section)", "store")
arrow(24, 76.5, 28, 76.5)
arrow(46, 76.5, 50, 76.5)
arrow(68, 76.5, 74, 76.5)

# ---- Query pipeline (bottom, at question time) ----
ax.text(6, 60, "B. ANSWERING  (each Owner question)",
        fontsize=9.5, fontweight="bold", color="#7b8698")
box(4, 44, 20, 12, "5. Owner Question",
    "\"What are the 3\npillars?\"", "query")
box(28, 44, 20, 12, "6. Retriever",
    "embed the question,\nsearch top-k similar\nchunks (k=3-5)", "query")
box(74, 44, 22, 12, "7. Retrieved Chunks",
    "the most relevant\nOWN passages\n+ their sources", "store")
arrow(24, 50, 28, 50)
arrow(48, 50, 74, 50, "vector search")
# vector store feeds retriever
arrow(85, 70, 85, 56, "similarity")

box(28, 24, 40, 12, "8. Prompt Assembly",
    "system rules (tone + safety) + retrieved chunks + question\n"
    "-> grounded prompt for the model", "gen", ts=10)
arrow(85, 44, 60, 36, "context")
arrow(24, 46, 40, 36, "question")

box(28, 6, 40, 12, "9. Local SLM (Ollama)",
    "e.g. Llama 3.1 8B or Phi-3-mini\ngenerates the answer from the\nprovided context only", "gen", ts=10)
arrow(48, 24, 48, 18)

box(74, 6, 22, 12, "10. Grounded Answer",
    "on-brand reply\n+ citation to the\nsource document", "out")
arrow(68, 12, 74, 12)

# safety note
ax.text(50, 1.5, "Safety layer (doc 07): no medical / psychological / financial "
        "advice; abstain and refer out when the answer is not in the documents.",
        ha="center", fontsize=8.2, color="#98a2b3", style="italic")

plt.tight_layout()
fig.savefig("images/proposed_architecture.png", dpi=170, bbox_inches="tight",
            facecolor="white")
print("wrote images/proposed_architecture.png")
