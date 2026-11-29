# Lifecycle of a benchmark

Benchmarks don't last forever. Most go through the same stages: they start **too hard**, become **the standard**, get **solved**, and are **replaced** by a harder one.

> Creation → Adoption → Race → Saturation → Problems found → Successor → Retirement

MMLU is the running example below (see [mmlu.md](mmlu.md)).

---

## 1. Creation: a gap is found

Researchers notice models can't do something, or that existing benchmarks are too easy. They build a new test where **top models score low and humans score high**.

**Example:** In 2020, MMLU was released. GPT-3 scored **43.9%**, while experts were estimated at **~90%**. A big gap = a useful benchmark.

| Good new benchmark | Why |
|---|---|
| Top models score low (but above random) | Room to measure progress |
| Clear answer key | Automatic, objective scoring |
| Tests a capability people care about | Labs and users will pay attention |

---

## 2. Adoption: it becomes the standard

Other researchers and labs start reporting it. Once most papers include it, **everyone has to report it** so their model can be compared.

**Example:** By 2021–2022, Gopher (60.0%), Chinchilla (67.6%) and PaLM (69.3%) all reported MMLU. Eval harnesses (lm-evaluation-harness, HELM) added it, making it a one-command test.

---

## 3. Race: labs compete on it

The benchmark becomes **the scoreboard**. Every launch post leads with it, and each new model tries to beat the last.

**Example:** From 2021–2024, nearly every frontier model announcement led with its MMLU number. Scores climbed fast:

| Year | Best MMLU |
|---|---|
| 2020 | 43.9% (GPT-3) |
| 2022 | 69.3% (PaLM) |
| 2023 | 86.4% (GPT-4) |
| 2024 | ~90% (several models) |

**Risk at this stage:** when a number becomes a target, labs start optimizing for the benchmark itself (configuration gaming, training on similar data) instead of real capability.

---

## 4. Saturation: top models hit the ceiling

Top models all score **close to the maximum**, and the gaps between them become **too small to mean anything**.

**Example:** In 2024, frontier models converged at **86–92%** on MMLU. A 1% difference between two models no longer says which is smarter.

---

## 5. Problems found: contamination and label noise

As the benchmark gets older and more studied, its flaws show up:

- **Contamination:** the questions have been online for years and leak into training data, so models may have memorized them.
- **Label noise:** some answer keys are wrong or questions unclear, so 100% is impossible and the top scores are partly noise.

**Example:** MMLU-Redux (2024) re-checked MMLU and found a number of questions with wrong answer keys, a **label-noise ceiling**.

---

## 6. Successor: a harder version replaces it

A new benchmark is built to fix the problems: **harder questions, cleaner labels, less contamination**. Often it's a direct "v2" of the old one.

**Example:**

| Successor | What it fixes |
|---|---|
| MMLU-Pro | 10 options instead of 4 (random guess 10% vs 25%), harder reasoning, cleaned labels |
| GPQA Diamond | Very hard, "Google-proof" graduate-level science questions |
| Humanity's Last Exam | Expert-written questions at the edge of human knowledge |
| Global-MMLU / MMMLU | Same idea, many languages |

The successor starts again at **stage 1**: top models score low, and the cycle repeats.

---

## 7. Retirement: still used, but not for the frontier

Labs **stop reporting it** in launch posts. It isn't deleted; it moves to a smaller role.

**Example:** From 2025, frontier labs largely stopped reporting MMLU. It's still used as a **sanity check for smaller models** (e.g. "did my fine-tuning destroy the 3B model's general knowledge?"), but for frontier comparisons people use MMLU-Pro, GPQA Diamond or Humanity's Last Exam.

---

## Same pattern, other benchmarks

| Benchmark | Capability | Created | Saturated | Successor |
|---|---|---|---|---|
| MMLU | Knowledge | 2020 | ~2024 | MMLU-Pro, GPQA, Humanity's Last Exam |
| GSM8K | Grade-school math | 2021 | ~2024 | MATH, AIME, FrontierMath |
| HumanEval | Function-level coding | 2021 | ~2024 | SWE-bench, LiveCodeBench |

**Takeaway for engineers:** always check **where a benchmark is in its lifecycle** before trusting a score. A big gap on a fresh benchmark means something; a 1% gap on a saturated, possibly contaminated benchmark means very little.
