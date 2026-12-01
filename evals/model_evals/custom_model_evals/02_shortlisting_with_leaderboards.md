# Case Study: Ask Cricinfo, Part 2: Shortlisting with leaderboards

[Part 1: Problem and requirements](01_problem_and_requirements.md) · **Part 2 of 4: Shortlisting** · [Part 3: Running the custom eval](03_running_the_custom_eval.md) · [Part 4: Results and decision](04_results_and_decision.md)

**Goal of this stage:** use leaderboards to cut ~150 models down to **5–10 candidates** that meet our requirements (text-to-SQL, cost ceiling, 2–3 s latency, public API, high correctness).

With requirements written down, we don't just open a leaderboard and pick whatever is #1. We know what to filter on.

---

## Step 1: Pick the right leaderboard

### First choice: a text-to-SQL leaderboard

The ideal board would rank models on exactly our task. Text-to-SQL leaderboards do exist, but none were usable:

| Leaderboard | Why it was rejected |
|---|---|
| **BIRD-SQL** | Not updated (older models only). Includes **fine-tuned SQL models** we can't use via a normal API |
| **Spider** | Ranks full **agent harnesses** (e.g. "XYZ Sentinel Agent V2 Pro"), not bare models. A company's whole system, not something we can call |
| **LiveSQLBench** | Missing the latest generation of models. Unclear what data the benchmark was built on, so hard to trust |

**Lesson:** a task-specific board is only useful if it's **current**, ranks **models you can actually call**, and has **transparent data**.

### Fallback: a coding leaderboard

Writing SQL is a kind of coding, so we use **coding capability as a proxy (alias) for SQL-generation capability**.

Chosen board: **llm-stats.com → "Best AI for Coding"**

- A **third-party aggregator**: pulls many coding benchmarks together and gives one overall coding rating.
- **Up to date**: includes the newest models (146 models at the time).
- Also lists **price, speed (throughput) and context length**, which are exactly the columns our requirements need.

---

## Step 2: Understand the price column (blended price)

The board shows **one price per model**, not separate input and output prices. Hovering shows: *"Blended price per 1M tokens, 4:1 input:output ratio."*

**How a blended price is calculated:**

```
Blended = (4 × input price + 1 × output price) / (4 + 1)

Example: input $10, output $50
Blended = (4 × 10 + 1 × 50) / 5 = 90 / 5 = $18 per 1M tokens
```

Different leaderboards use different ratios (4:1, 8:1, …), so **always check the ratio** before using the number.

**Lucky match:** our requests are **400 input : 100 output = 4:1**, so this blended price is tailor-made for our workload:

```
Monthly cost = (500 tokens × blended price / 1,000,000) × 50,000 questions/day × 30 days × 95 (USD→INR)
```

(Check: $18 × 500 / 1M = $0.009 per question, the same as the Part 1 calculation.)

---

## Step 3: Filter on cost

1. Download the leaderboard data for all **146 models**.
2. Compute the **monthly cost** of every model with the formula above.
3. **Drop every model over the cost ceiling.**

For shortlisting, the ceiling was set a little looser at **₹5 lakh/month**, so one premium model could still be compared against the cheaper ones. Roughly 50–60 models remained.

---

## Step 4: Rank the remaining models

We rank on two qualities, coding capability and speed, combined into one score.

### 4a. Normalise both columns to 0–1 (min-max normalisation)

```
normalised = (value − column min) / (column max − column min)
```

Example: if the coding ratings range from −1.1 to 50, a model rated 50 gets (50 − (−1.1)) / (50 − (−1.1)) = **1.0**.

The same is done for **throughput** (characters per second). Both columns now sit on the same 0–1 scale and can be combined.

### 4b. Weighted score

```
score = 0.9 × normalised coding rating + 0.1 × normalised speed
```

**Why only 10% weight on speed?** The output is a **single SQL query, about 100 tokens**. Even a slow model prints that in 1–2 seconds. Speed would matter far more if the output were a long essay.

The weights are a judgement call (98:2 or 75:25 are also reasonable); they should follow from the requirements.

### 4c. Sort and take the top 10

Sorting by score gives the **top 10 models within budget**.

---

## Step 5: Apply hard filters and pick the final 5

**Hard filter: availability.** One Llama model in the top 10 was **only available in the US**, so it was removed.

**Observation:** cheap open-weight models (Qwen, GLM, MiniMax, Mistral) score **close to** the expensive closed models at a **fraction of the cost**. Leaderboards alone can't tell us if the gap matters for our task; the custom eval will.

From the remaining nine, five were picked to cover a range of providers and price points:

| # | Candidate | Why include it |
|---|---|---|
| 1 | **GPT-5.6 Terra** (OpenAI) | **Top-ranked** coding model; expensive, but the strongest on paper |
| 2 | **Kimi K3** (Moonshot AI) | New open-weight frontier model with a lot of **hype**. Is it real? |
| 3 | **Grok 4.5** (xAI) | Strong score at a mid-range price |
| 4 | **Claude Sonnet** (Anthropic) | The only Anthropic model in the top 10 |
| 5 | **MiniMax M3** | One **cheap** Chinese open-weight model (GLM, Qwen and MiniMax were similar; one is enough) |

**Skipped on purpose:**

- **GPT-5.6 Luna**: same family as Terra, which will very likely score higher.
- **Gemini Flash**: left out to keep the live eval to five models. (In a real project, test all nine.)

---

## Why test five instead of picking the #1?

The shortlist only tells us which models are **worth testing**. The real questions come after the eval:

- Is the #1 model's extra cost justified, or is a cheaper model **close enough**?
- That depends on the application. In a **medical** app, you pay extra for every point of accuracy. In a **consumer** app like this one, a slightly less accurate but much cheaper model may be the right call.

**Next:** [Part 3: Running the custom eval](03_running_the_custom_eval.md)
