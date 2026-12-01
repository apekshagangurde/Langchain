# What are LLM leaderboards

An **LLM leaderboard** is a public ranking or comparison table that shows how different LLMs perform on a **common set of evaluations**.

**Example:** A leaderboard might list GPT, Claude, Gemini, Llama and Qwen models in rows, with columns for scores on benchmarks like MMLU-Pro, GPQA Diamond and SWE-bench. Because every model is run on the same tests, you can compare them side by side.

| Model | MMLU-Pro | GPQA Diamond | SWE-bench Verified |
|---|---|---|---|
| Model A | 84% | 78% | 72% |
| Model B | 81% | 74% | 65% |
| Model C | 76% | 69% | 58% |

*(Illustrative numbers.)*

---

## Why LLM leaderboards exist

Leaderboards are run by a **3rd party**, not by the labs that build the models. That's what makes them useful as a neutral comparison.

**Example:** LMArena, Artificial Analysis and the SWE-bench team are independent of OpenAI, Anthropic and Google, so a lab can't simply put its own model at the top.

### 1. Compare models across labs with a common reference → also provides trust

Each lab reports its own numbers in its launch post, often with its own prompts and settings, so the numbers don't line up. A leaderboard runs (or collects) every model on the **same tests, the same way**. Because a neutral third party does it, people trust it more than a lab grading itself.

**Example:** Lab X says its model scores 88% on a benchmark using 5-shot prompting; Lab Y says 86% using 0-shot. You can't tell which is better. A leaderboard runs both with the same setup and shows the real gap.

### 2. Guide model selection when you don't have resources to run evals yourself

Running many benchmarks on many models costs time, compute and API money. A leaderboard has already done that work, so you can pick a sensible model without running anything.

**Example:** A small team building a coding assistant checks a coding leaderboard (e.g. SWE-bench) and picks from the top few models instead of testing twenty models themselves.

### 3. Detect saturation

When everyone scores **95%+**, the benchmark can no longer separate models, so it's time for a new benchmark. Leaderboards make this easy to see because all the top scores bunch together at the top.

**Example:** When frontier models all sat around 90% on MMLU, the leaderboard columns stopped showing meaningful differences, and leaderboards moved to harder benchmarks like MMLU-Pro and GPQA Diamond (see [benchmark_lifecycle.md](../benchmark_lifecycle.md)).

### 4. To discover new models

Leaderboards show models you might not have heard of, especially from smaller labs or open-weight releases.

**Example:** An open-weight model from a lesser-known lab shows up near the top of a leaderboard, and you add it to your list to try, even though it never trended on social media.

---

## Who needs LLM leaderboards, and for what

### AI engineers: shortlisting

Use leaderboards to **narrow 100 candidates down to 5** that you'll actually test yourself on your own task.

**Example:** You need a model for summarizing support tickets. You filter a leaderboard by cost and quality, shortlist 5 models, then run your own eval set of real tickets to pick the winner. The leaderboard is the first filter, not the final answer.

### Frontier labs: competitive positioning and release gating

Leaderboard standing is a **marketing asset** (launch posts say "#1 on X") and an **internal go/no-go signal** (don't ship a model that ranks worse than the previous one).

**Example:** A lab's new model ranks below its previous release on a key leaderboard during internal testing, so they hold the release and keep training.

### Researchers: measuring whether a new technique actually helps

Researchers compare their result **against a shared baseline** so others can see whether a new method really improves things.

**Example:** A researcher tries a new fine-tuning method on an open 7B model. They compare its score with the same 7B model's existing leaderboard score. If it goes up on the same tests, the technique helped.

### Policymakers and safety institutes: tracking capability trends for forecasting and regulation

They watch how scores rise over time to forecast what models will be able to do next and decide where rules or safety testing are needed.

**Example:** A safety institute sees scores on a hard cyber-security or biology benchmark jumping over a few releases. That trend tells them those capabilities are arriving soon, so they plan safety tests and policy before the next generation ships.

### Open-weight ecosystem: discovery

A **three-person lab with no marketing budget** can appear next to a frontier model on the same table. This is genuinely one of the most underrated functions of leaderboards.

**Example:** A small team releases an open-weight model that ranks close to a big lab's model on a coding leaderboard. Developers who browse the leaderboard find it and start using it, without the small team spending anything on marketing.
