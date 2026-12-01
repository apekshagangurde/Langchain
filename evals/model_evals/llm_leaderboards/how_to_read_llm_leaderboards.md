# How to read LLM leaderboards as an AI engineer

Leaderboards are a **filtering tool, not a decision tool**.

**Example:** Use a leaderboard to cut 100 possible models down to 5 worth testing. Then pick the final model by running those 5 on **your own** data and tasks, not by taking whoever is #1.

---

## 1. Write your requirements down before opening any board

| Requirement | Example |
|---|---|
| Task type | "Summarise support tickets" vs "fix bugs in our Python repo" |
| Latency budget | Must start replying within 1 second (live chat) |
| Cost ceiling | Max $500/month at 1M requests |
| Context needs | Must read 200-page contracts → needs a large context window |
| Deployment constraints (on-prem? open weights? data retention?) | Hospital data can't leave our servers → must be open weights, self-hosted |

Doing this first is what **stops you rationalising toward whatever is ranked #1**. If you take one habit away, make it this one.

**Example:** Without written requirements, you open a leaderboard, see Model X at #1, and convince yourself you need it. With them, you see Model X is API-only and $15 per 1M tokens, which breaks both your on-prem rule and your cost ceiling, so it's out before you get attached.

---

## 2. Pick the board that matches your task, not the famous one

| Your task | Board to use | What it tests |
|---|---|---|
| Agents | SWE-bench Pro / Terminal-Bench / OSWorld | Fixing real repos / working in a terminal / operating a computer desktop |
| Tool use | BFCL | Calling functions with the right arguments |
| Chat | The matching LMArena sub-arena | Human votes for that category (e.g. coding, creative writing, a specific language) |
| RAG | MTEB (embedding leaderboard) | Embedding models: how well they turn text into vectors for search and retrieval |
| Budget-constrained | A board carrying price and throughput | Quality alongside $ per token and tokens/sec (e.g. Artificial Analysis) |

**Example:** You're building a RAG chatbot. The famous chat leaderboard ranks LLMs, but your retrieval quality depends on the **embedding model**, so MTEB is the board that matters for that part.

---

## 3. Read the board correctly

Ask these questions about any score before trusting it:

- **What exactly is scored?** Answer key, test suite, human vote, or LLM judge?
  **Example:** A test-suite score (code either passes or fails) is much harder to game than an LLM-judge score, where the judge may prefer longer answers.
- **Who ran the model?** Independent evaluator or vendor self-report?
  **Example:** A lab's launch post says 80%; an independent evaluator running the standard setup gets 74%. Trust the independent number.
- **At what inference compute?** Reasoning-effort settings change **both the score and your bill**.
  **Example:** A model scores 85% at "high" reasoning effort but 72% at "low". If you'll run it on "low" to save money, 72% is your real number.
- **How old is the eval set?** Static and public means **assume contamination pressure**.
  **Example:** A benchmark released in 2021 with all questions on GitHub has had years to leak into training data; a fresh or private set is more trustworthy.
- **Is it saturated?** If the top ten sit within a couple of points, **it's over**.
  **Example:** Top 10 models all score 88–91% on MMLU → the benchmark can't separate them anymore.
- **Where are the confidence intervals?** No CI means treat adjacent ranks as **tied**.
  **Example:** #4 at 84.2 and #5 at 84.0 with no error bars shown → treat them as equal.
- **If composite, what are the weights?** Unpublished weights mean an **unpublished opinion**.
  **Example:** A leaderboard gives one "overall score" but doesn't say how much coding vs math vs knowledge counts. That number is the leaderboard owner's opinion of what matters, not necessarily yours.

---

## 4. Cut to 3–5 candidates

Apply the **hard filters first**: license, price ceiling, latency, availability in your region.

**Example:** From the top 15 on the board: 4 have licenses that don't allow commercial use, 3 are over your price ceiling, 2 are too slow, and 2 aren't available in your cloud region. That leaves 4 candidates to actually test.

---

## 5. Run your own eval. This is where the decision happens

**Fifty to a few hundred examples from your real traffic** beats any public benchmark.

**Example:** For a support-ticket summariser, take 200 real past tickets, run all 4 candidates on them, and grade the summaries (by hand or with an LLM judge against a checklist). Model C, ranked #7 on the public board, wins on your tickets because it handles your product names and ticket format best. You'd never have known that from the leaderboard alone.
