# Why you can't always trust LLM leaderboards (part 1): problems with the benchmarks

Pitfalls 1–3 are about the **tests themselves**. Pitfalls 4–7 (about how rankings are built) are in [leaderboard_pitfalls_rankings.md](leaderboard_pitfalls_rankings.md).

## 1. Benchmark performance may not transfer to real applications

Benchmark questions are usually **clean, well-defined and self-contained**.

Real applications involve:

| Real-world messiness | Example |
|---|---|
| Ambiguous requests | "Make this report better": better how? Shorter? More formal? |
| Missing information | User asks "when does my order arrive?" but never gives the order ID |
| Company-specific data | Internal product names, policies and jargon the model never saw in training |
| Multiple conversation turns | User changes their mind in turn 4 and the model must remember turns 1–3 |
| Tool failures | The API the agent calls times out or returns an error |
| Unusual edge cases | A refund request for an order placed in two currencies |

A model that performs well on academic benchmarks may still **fail inside a customer-support bot, coding assistant or RAG system**.

**Example:** A model scores 90% on a reading-comprehension benchmark. In your RAG system, the retrieved chunks are messy, partly irrelevant and from your internal wiki. The model mixes up two similar policies and gives customers wrong answers, a failure the benchmark never tested.

Leaderboards are therefore useful for **shortlisting models**, but they **cannot replace evaluation on your own use case**.

**Example:** Use the leaderboard to pick 3–5 candidates, then run each on 100 real queries from your own product logs to choose the final model.

---

## 2. Benchmark contamination can inflate scores

Many benchmark questions are **publicly available** through papers, repositories, tutorials and websites. These questions may **enter a model's training data**.

The model may then answer correctly because it has **already seen the question**, rather than because it can independently solve it.

**Example:** GSM8K math problems and their worked solutions have been copied into countless GitHub repos and blog posts. A model trained on web data may have memorized "Janet's ducks lay 16 eggs per day…" along with its answer. When tested, it recalls the answer instead of doing the math. Researchers found this kind of effect with GSM1k, a fresh set of similar problems: some models scored noticeably lower on it than on GSM8K.

A high score may therefore reflect:

- **Genuine capability**: the model can actually solve this kind of problem
- **Memorisation**: the model has seen this exact question and answer before and just recalls it
- **Familiarity with similar questions**: it hasn't seen the exact question, but has seen so many near-copies that it pattern-matches instead of reasoning

**Example:** Two models both score 92%. Model A gets there by reasoning; Model B memorised half the test set. On your fresh, never-published questions, A stays near 90% while B drops to 70%. The leaderboard can't tell them apart.

This is one of the **biggest threats to benchmark reliability**.

---

## 3. Models can be over-optimised for the leaderboard

Once a leaderboard becomes influential, developers begin **optimising specifically for it**.

They may repeatedly:

1. Submit a model.
2. Study its weak areas.
3. Modify the model, prompt or agent.

Eventually, the system may become **very good at that leaderboard** without becoming equally better on **unseen tasks**.

This is known as **leaderboard overfitting**.

**Example (LMArena):** On LMArena, labs could privately test many model variants and publish only the best-scoring one. In 2025, Meta's Llama 4 Maverick ranked near the top using an "experimental" version tuned for chat preference (longer, chattier, emoji-heavy answers). The publicly released model ranked much lower when it was added later. The score reflected tuning for the leaderboard, not the model people could actually use.

It reflects a broader principle called **Goodhart's Law**:

> *When a measure becomes a target, it becomes less useful as a measure.*

**Example:** A school judges teachers only by exam pass rates. Teachers start teaching just the exam questions. Pass rates rise, but students don't actually learn more. The pass rate stopped measuring learning once it became the target.
