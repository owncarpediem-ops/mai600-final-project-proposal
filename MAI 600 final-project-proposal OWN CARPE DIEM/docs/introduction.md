# Introduction (draft)

Communities live or die by consistency. OWN Carpe Diem is a habit-building
community founded on a simple belief: life is the sum of the small actions we
take every day, and the best way to reach a goal is to enjoy the process while
building steady daily habits. As the community grows toward its mission of
helping one million people, a practical bottleneck appears — answering the same
questions, over and over, in a consistent and on-brand way.

Owners regularly ask about the OWN methodology, the three pillars (Body, Mind,
and Environment), how to build and keep habits, how to use the app, and what
membership includes. Today these questions are answered manually by community
managers. That approach is slow, does not scale, and drifts: two managers can
give two slightly different answers, and the brand voice erodes over time.

This project proposes **OWN Coach**, a local small language model paired with
retrieval-augmented generation (RAG). Instead of relying on what a model happened
to learn in training, OWN Coach retrieves the relevant passages from OWN's own
documents and answers only from them, citing the source. Running the model
locally keeps the community's content — and any future member context — private
and cheap to serve.

The goal of this milestone is not to build the full system, but to define it
precisely: the problem, the documents, the technical approach and why it fits, the
baseline to beat, and how success will be measured. The central lesson of the
module frames the design: a RAG system is only as good as its retrieval, so the
evaluation focuses on whether the right evidence is retrieved and whether every
answer stays grounded in it.
