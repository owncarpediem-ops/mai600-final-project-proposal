# Background (draft)

## The domain: a habit-building community

OWN Carpe Diem operates in the personal-development and community space. Its
method is built around three ideas that its members ("Owners") are coached on:

- **The 3-step methodology** — start now (the best moment is *now*), recognize
  your wins (celebrate small victories), and keep going (perseverance toward
  goals). Each completed habit is a "check."
- **The 3 pillars** — Body (exercise, nutrition, personal care), Mind
  (mindfulness, meditation, positive mental habits), and Environment (finances,
  hobbies, small investments). Owners balance habits across all three.
- **"Check Your Life"** — the creative concept: each Owner decides what to improve
  and the community helps them stay consistent.

## Why RAG fits this domain

Retrieval-Augmented Generation grounds a language model's answers in retrieved
documents rather than in its training data alone. It is the right tool when the
needed knowledge is (a) private or organization-specific, (b) changing over time,
(c) too large or scattered to paste into every prompt, and (d) in need of
citations. OWN's knowledge fits all four: it is the community's own content, it
evolves as the community grows, it is spread across brand and FAQ documents, and
answers should point back to an official source so Owners can trust them.

Fine-tuning, by contrast, is best for changing a model's *style or behavior*, not
for injecting frequently changing facts. OWN's tone can be controlled with a
system prompt now; locking facts into weights would make the assistant stale and
hard to update. A local small model is appropriate because RAG supplies the
knowledge — the model mainly has to read the retrieved passages and rephrase them
on-brand — and running locally protects privacy and controls cost.

## Governance and safety context

Because OWN touches health, mindset, and finances, the assistant is explicitly
scoped as a habit and community guide, not a medical, psychological, or financial
advisor. It must abstain and refer users to a professional or a community manager
when a question falls outside its documents or into sensitive territory. The
knowledge base is deliberately limited to brand and policy documents and contains
no real member data.
