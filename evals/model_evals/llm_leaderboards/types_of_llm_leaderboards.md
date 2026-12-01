# Types of LLM leaderboards

There are four main types, depending on **what** they rank models by.

## 1. Benchmark-specific leaderboards

These rank models using the results of **one particular benchmark**.

For example, a leaderboard may compare models only on:

- **MMLU**: general knowledge across 57 subjects
- **HumanEval**: writing Python functions that pass unit tests
- **GSM8K**: grade-school math word problems
- **GPQA**: very hard graduate-level science questions

The leaderboard answers:

> Which model performs best on **this** benchmark?

**Example:** The SWE-bench leaderboard ranks models only by how many real GitHub issues they resolve. If you're choosing a model for a coding agent, this one table tells you more than a general ranking would.

These leaderboards are **easy to understand**, but they provide only a **narrow view** of model performance.

**Example:** A model can top a GSM8K leaderboard (math word problems) and still be weak at coding or following instructions. The single ranking tells you nothing about those.

---

## 2. Multi-benchmark leaderboards

These compare models across **multiple benchmarks and evaluation dimensions** instead of relying on one test.

They may measure capabilities such as:

- **Knowledge**: e.g. MMLU-Pro, how much the model knows across subjects
- **Reasoning**: e.g. GPQA, multi-step logical and scientific reasoning
- **Mathematics**: e.g. GSM8K, AIME, solving math problems
- **Coding**: e.g. HumanEval, SWE-bench, writing and fixing code
- **Instruction-following**: e.g. IFEval, does the model obey constraints like "answer in under 100 words, in JSON"
- **Data analysis**: e.g. LiveBench's data-analysis tasks, reading tables and reformatting or joining data

**Example:** Artificial Analysis shows each model's scores on several benchmarks side by side (knowledge, reasoning, math, coding) along with speed and price. You can see that Model A leads on coding while Model B leads on math, which one single-benchmark table could never show.

Many multi-benchmark leaderboards also include **practical deployment factors** such as:

| Factor | What it means | Example |
|---|---|---|
| Cost per token or query | How much you pay to use the model | $3 per 1M input tokens vs $0.20 per 1M |
| Response latency | Time until the first token comes back | 0.4s vs 3s before the answer starts |
| Output speed | How fast tokens are generated after that | 150 tokens/sec vs 40 tokens/sec |
| Context-window size | How much text the model can take in at once | 128k tokens vs 1M tokens |
| Model availability | Where/how you can access it | API only, open weights, or only in certain regions/clouds |
| Price-to-performance ratio | Quality you get per dollar | A model 2% worse but 10× cheaper may be the better pick |

**Example:** For a high-volume customer-support bot, the top-scoring model may be too slow and expensive. The deployment columns show a cheaper, faster model that scores only slightly lower, which is the practical choice.

The results may be displayed as **separate scores** or **combined into an overall ranking**.

**Example:** One view shows a column per benchmark (coding 72%, math 85%, knowledge 80%). Another view averages them into a single "intelligence index" and ranks models by that one number.

The leaderboard answers:

> Which model provides the **strongest overall combination** of capability, cost and performance?

---

## 3. Human-preference-based leaderboards

These rank models using **human votes** instead of a fixed benchmark with an answer key.

A user is shown responses from **two anonymous models** to the same prompt:

```
        Prompt: "Explain recursion to a 10-year-old"
 ┌──────────────────────┬──────────────────────┐
 │   Response from A    │   Response from B    │
 │   (model hidden)     │   (model hidden)     │
 └──────────────────────┴──────────────────────┘
          ✓ vote A   or   ✓ vote B
```

- Response from Model A
- Response from Model B

The user selects **which response is better**. After many such comparisons, models are **ranked** according to how frequently their responses are preferred.

**Example:** LMArena (formerly Chatbot Arena) collects millions of these A-vs-B votes. If a model's answers win most of their match-ups across many users, it climbs to the top of the ranking (scored with an Elo-style rating, like chess).

The leaderboard answers:

> Which model's responses do **users prefer**?

These leaderboards are useful for measuring qualities such as:

- **Helpfulness**: did it actually solve the user's problem?
- **Clarity**: is the answer easy to follow?
- **Writing quality**: good structure, grammar, flow
- **Creativity**: original ideas in stories, names, poems
- **Tone**: friendly, professional, matching what the user wanted
- **Conversational ability**: natural back-and-forth, remembering earlier turns

**Example:** There's no answer key for "write a birthday poem for my mom". A benchmark can't score it, but humans can easily say which of two poems they like better.

**Limitation:** the preferred answer may not always be the **most factually correct** answer. People may sometimes prefer an answer because it sounds **confident, detailed or polished**.

**Example:** Model A gives a short, correct answer. Model B gives a long, well-formatted, confident answer with a subtle factual mistake. Many voters pick B because it *looks* better, so B ranks higher even though A was right.

---

## 4. Application-specific leaderboards

These evaluate models on a **particular real-world task or application**, instead of general ability.

Examples include:

| Application | Example leaderboard | What it checks |
|---|---|---|
| Fixing software bugs | SWE-bench | Can the model resolve real GitHub issues so the repo's tests pass? |
| Calling APIs and tools | Berkeley Function Calling Leaderboard (BFCL) | Does it pick the right function and fill in the arguments correctly? |
| Generating SQL queries | BIRD, Spider | Does the generated SQL return the right rows from a real database? |
| Answering medical questions | MedQA, HealthBench | Are its answers to clinical questions correct and safe? |
| Completing agentic tasks | GAIA, τ-bench | Can it finish multi-step tasks (browse, use tools, follow a policy) end to end? |
| Working with long documents | RULER, LongBench | Can it find and use information buried deep in a very long input? |

The leaderboard answers:

> Which model or AI system performs best for **this specific application**?

**Example:** You're building a text-to-SQL assistant for your analytics team. A general leaderboard might rank Model A first, but on the BIRD leaderboard Model C does better at writing correct SQL. For your use case, the application-specific ranking is the one that matters.

Note it says **"model or AI system"**: these leaderboards often rank full systems (a model plus its agent scaffold, tools and prompts), not just the bare model. On SWE-bench, the same model can score very differently depending on the agent built around it.
