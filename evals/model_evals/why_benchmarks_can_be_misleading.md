# Why benchmarks can be misleading?

## 1. Benchmark contamination

The benchmark's questions (and answers) **leaked into the model's training data**, so the model has memorized them instead of solving them.

**Example:** GSM8K questions are posted all over the internet (GitHub, blogs, forums). A model trained on web data may have seen *"Natalia sold clips to 48 friends… Answer: 72"* many times.

| Test | Model's score |
|---|---|
| Original GSM8K questions | 92% |
| Same problems with names and numbers changed (e.g. "Riya sold 36 pens…") | 78% |

The 14% drop shows part of the original score was memory, not math skill.

---

## 2. Benchmark saturation

Top models all score **close to 100%**, so the benchmark **can no longer tell them apart**.

**Example:**

| Model | MMLU |
|---|---|
| Model A | 91% |
| Model B | 90% |
| Model C | 89% |

A 1–2% gap is within noise, and some remaining questions have wrong answer keys anyway. So MMLU no longer shows which model is really smarter, and labs move to harder benchmarks (MMLU-Pro, GPQA, Humanity's Last Exam).

---

## 3. Configuration gaming

Picking the **settings that give the highest number** (few-shot count, prompt, maj@k vs pass@1, tools on, max_tokens), then reporting the score without making the setup clear.

**Example:**

| Lab | Reported | Actual setup |
|---|---|---|
| Lab A | 92% on GSM8K | maj@32, custom prompt, Python tool on |
| Lab B | 85% on GSM8K | pass@1, standard 8-shot prompt, no tools |

Lab A looks better, but run under the same setup, Lab B's model might win. The two numbers are not comparable.

---

## 4. Aggregation

**One headline number hides the details.** How scores are averaged, and what gets averaged together, can change the conclusion.

**Example:**

- **Weighted vs unweighted:** a model's MMLU is 82% when every question counts equally, but 67% when every subject counts equally, because it's strong on the big subjects and weak on the small ones.
- **Hidden weak spots:** "89% average across 10 benchmarks" can hide a 40% on the one benchmark you care about (e.g. long context or tool use).

| Benchmark | Score |
|---|---|
| Knowledge | 95% |
| Math | 96% |
| Coding | 94% |
| **Tool use** | **40%** |
| … (6 more) | ~94% each |
| **Average** | **~89%** |

If you're building an agent, the 89% headline is misleading: the score that matters is 40%.
