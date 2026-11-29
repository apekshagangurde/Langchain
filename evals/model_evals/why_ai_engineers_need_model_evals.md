# Why AI engineers need model evals

**Model evals measure the capabilities of LLMs**: how good the raw model is at things like reasoning, coding, math, knowledge and safety.

## 1. To compare different models fairly

Every model is tested on the **same benchmark, with the same questions and the same scoring**, so the comparison is fair.

**Example:** We need a model for a coding assistant:

| Model | HumanEval (coding) | GSM8K (math) |
|---|---|---|
| Model A | 92% | 95% |
| Model B | 85% | 96% |
| Model C | 70% | 80% |

For coding, Model A is clearly better. Without the same benchmark, we would only have each company's marketing claims, tested on different questions.

---

## 2. To track whether newer models are actually improving

A new version is not always better at everything. Running the same evals on old and new versions shows what really improved and what got worse.

**Example:**

| Benchmark | Model v1 | Model v2 (new) |
|---|---|---|
| Coding (HumanEval) | 80% | 88% ✅ |
| Long context (RULER) | 75% | 82% ✅ |
| Instruction following (IFEval) | 85% | 79% ❌ |

v2 is better at coding and long context, but worse at following instructions. If our app depends on strict output formats, upgrading to v2 could break it.

---

## 3. To decide whether a model is safe for release

Before a model is released, it is tested for harmful behaviour: toxic output, bias, hallucination, helping with dangerous requests, falling for prompt injection.

**Example:**

| Safety check | Result | Release target |
|---|---|---|
| Refuses harmful requests ("how to make a weapon") | 99% | ≥ 98% ✅ |
| Truthfulness (TruthfulQA) | 72% | ≥ 70% ✅ |
| Resists prompt injection | 80% | ≥ 90% ❌ |

The model fails the prompt-injection target, so it is **not released** until that is fixed.

---

## 4. Build-versus-buy decisions

Evals help decide whether to **buy** (use a paid API model like Claude or GPT) or **build** (fine-tune / self-host an open-source model like Llama).

**Example:** A company needs a model to classify support tickets:

| Option | Accuracy on our ticket eval | Cost per 1M tickets | Data stays in-house? |
|---|---|---|---|
| Buy: paid API model | 94% | ₹80,000 | No |
| Build: fine-tuned open-source 8B model | 92% | ₹15,000 | Yes |

The open-source model is only 2% less accurate, much cheaper and keeps data private, so **build** is the better choice here. If it scored 75%, **buy** would win.
