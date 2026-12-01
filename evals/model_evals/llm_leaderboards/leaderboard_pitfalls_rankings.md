# Why you can't always trust LLM leaderboards (part 2): problems with the rankings

Pitfalls 4–7 are about **how the ranking is built and shown**. Pitfalls 1–3 (about the benchmarks) are in [leaderboard_pitfalls_benchmarks.md](leaderboard_pitfalls_benchmarks.md).

## 4. Overall rankings depend on subjective design choices

Multi-benchmark leaderboards must decide:

| Choice | Example |
|---|---|
| Which benchmarks to include | Include SWE-bench or not? Coding-strong models move up if it's in |
| Which capabilities to exclude | Leaving out multilingual tests hides weakness in non-English languages |
| How scores are normalised | Raw % vs scaled 0–100 vs rank: a 5-point gap on an easy test vs a hard test means different things |
| How much weight each benchmark receives | Math at 40% vs 10% of the overall score can flip the top two models |
| Whether cost and latency should affect ranking | A cheap, fast model rises if cost counts; drops if only quality counts |

**Changing these choices can change the final ranking.** For example, a **coding-heavy** leaderboard may favour one model, while a **reasoning-heavy** leaderboard may favour another.

**Example:** Model A is strong at coding, Model B at reasoning. If coding gets 50% weight, A is #1. If reasoning gets 50% weight, B is #1. Same models, same scores, different "winner", just from a design choice.

---

## 5. Small score differences may not be meaningful

Leaderboards often show **exact ranks** even when the difference between models is **tiny**.

For example:

- Model A: **84.3**
- Model B: **84.1**

This difference may be caused by:

| Cause | Example |
|---|---|
| Prompt variations | Adding "Think step by step" or changing the answer format moves a score by 1–2 points |
| A small test set | On a 200-question test, one extra correct answer = +0.5 points |
| Evaluation noise | Running the same model twice (with sampling) gives 84.1 one time and 84.4 the next |
| Automatic-grading errors | The grader marks "Paris." wrong because it expected "Paris", or an LLM judge is inconsistent |

A model ranked **third** may not be meaningfully better than the model ranked **fifth**.

**Example:** Ranks 3, 4 and 5 score 84.3, 84.1 and 83.9. These are within noise, so treat them as a **tie**. Some leaderboards (like LMArena) show **confidence intervals** for this reason: if two models' ranges overlap, you can't say one is better.

---

## 6. Human-preference leaderboards have human biases

Human voting is valuable for measuring **helpfulness, tone and writing quality**, but people may prefer answers that are:

| Bias | Example |
|---|---|
| Longer | A 400-word answer beats a correct 2-line answer because it "feels" more thorough |
| More confident | "The answer is X." beats "It's likely X, but it depends on Y" even when the hedge is more honest |
| Better formatted | Headings, bullet points and bold text win over plain paragraphs with the same content |
| More agreeable | The model that agrees with the user's wrong assumption gets the vote over the one that corrects it |
| More entertaining | Jokes and emojis win votes in casual prompts |

The preferred answer may not always be the **most accurate, safest or best reasoned**.

**Example (LMArena):** This is why the experimental Llama 4 Maverick (pitfall 3, in part 1) did so well on LMArena. It was tuned to give long, upbeat, emoji-filled answers, exactly the style voters tend to like.

The **voting population may also not represent your users**.

**Example:** LMArena voters are mostly tech-savvy, English-speaking enthusiasts asking coding and trivia questions. If you're building a Hindi-language healthcare assistant for rural clinics, their preferences tell you little about what your users need.

Human leaderboards can also be affected by **coordinated voting** or attempts to **identify and favour particular models**.

**Example:** Even though model names are hidden, a model's style (or simply asking "who made you?") can give away its identity. A group of fans, or someone with an interest in a model, could recognise it and keep voting for it to push it up the ranking.

---

## 7. The scores may be stale, incomplete or self-reported

A leaderboard may contain:

| Problem | Example |
|---|---|
| Results from older model versions | The table shows "GPT-4" scores from 2023, but the API model has been updated several times since |
| Missing newly released models | A model launched last week isn't on the leaderboard yet, so you never consider it |
| Discontinued models | A model at #2 has been deprecated by its lab, so you can't actually use it |
| Self-reported results that were not independently verified | A lab submits its own score using its own prompts and settings, and the leaderboard lists it without re-running it |

**Example:** You pick the #1 open model from a leaderboard, but its score was self-reported with a special prompt setup. When an independent group re-runs it with the standard setup, it drops to #6. Always check **when** a score was added and **who** ran it.
