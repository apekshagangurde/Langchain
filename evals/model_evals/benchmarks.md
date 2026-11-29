# Benchmarks

A benchmark is a **standardised** test used to measure a particular model capability.

- **Standardised** = everyone uses the same questions, same answer key and same scoring, so scores from different models can be compared.

**Example:** GSM8K measures math word-problem solving, HumanEval measures coding, MMLU measures knowledge across 57 subjects.

Every benchmark is built from **four parts**.

---

## Part 1: The dataset

The dataset is **the questions plus the answer key**. For example, **GSM8K**: a few thousand word problems, each paired with its correct number.

> *"Natalia sold clips to 48 friends in April, and then she sold half as many clips in May. How many clips did she sell altogether?"*
>
> **Answer: 72**

Working: April = 48, May = 48 / 2 = 24, total = 48 + 24 = **72**.

The answer key is what makes automatic scoring possible: the model's final number is compared with 72.

---

## Part 2: The run configuration

The run configuration is the **list of all settings under which the model was run** during the evaluation. It has three layers.

Why it matters: the **same model on the same dataset** can get very different scores with different settings. So a score means little unless we know the configuration.

### a) Prompt construction: how the question is worded and framed

#### Zero-shot vs. few-shot

Do you show worked examples first? GSM8K is classically reported **8-shot**. Few-shot examples **reliably lift scores**: they teach the model the expected format.

**Example:**

**Zero-shot** (just the question):

```
Q: Natalia sold clips to 48 friends in April, and then she sold half as many
   clips in May. How many clips did she sell altogether?
A:
```

**Few-shot** (worked examples first, then the question):

```
Q: Ravi has 10 apples and eats 3. How many are left?
A: 10 - 3 = 7. The answer is 7.

Q: A book costs ₹50. How much do 4 books cost?
A: 4 × 50 = 200. The answer is 200.

... (8 examples in total for 8-shot)

Q: Natalia sold clips to 48 friends in April ...
A:
```

From the examples, the model learns to show working and end with "The answer is X", which makes it easier to solve **and** easier to score.

| Setting | Same model's GSM8K score |
|---|---|
| 0-shot | 74% |
| 8-shot | 82% |

So "Model A: 82%" vs "Model B: 76%" is only a fair comparison if **both** were run 8-shot.

#### Chain-of-thought vs. direct

Ask bluntly and models blurt a wrong number; add **"think step by step"** and the model works through it (48 in April, half is 24 in May, 48 + 24 = 72) and **accuracy jumps a lot**.

**Example:**

**Direct:**

```
Q: Natalia sold clips to 48 friends in April ... How many altogether?
Answer with only the number.
A: 96      ❌ (guessed: 48 × 2)
```

**Chain-of-thought:**

```
Q: Natalia sold clips to 48 friends in April ... How many altogether?
Let's think step by step.
A: In April she sold 48. In May she sold half of 48 = 24.
   Total = 48 + 24 = 72. The answer is 72.   ✅
```

Writing out the steps gives the model "space to think", so multi-step problems are solved more accurately.

### b) Decoding / sampling configuration

#### Temperature

At **temperature = 0 (greedy)**, the model picks the most likely token every time: **deterministic and reproducible**. Above 0, it **samples**, so the same prompt gives different answers on different runs. Most benchmarks use **greedy for reproducibility**.

**Example:** Ask the Natalia question 5 times:

| Run | Temperature = 0 | Temperature = 1 |
|---|---|---|
| 1 | 72 | 72 |
| 2 | 72 | 96 |
| 3 | 72 | 72 |
| 4 | 72 | 72 |
| 5 | 72 | 60 |

At temperature 0, the score is the same every time we re-run the benchmark. At temperature 1, the score might be 80% today and 76% tomorrow, which makes comparing models unreliable.

#### max_tokens

Chain-of-thought **needs room**. Cap `max_tokens` too low and the model gets **cut off mid-reasoning**, never emits its final answer, and **scores zero on a question it was solving correctly**. That's **not a capability failure**: it's a **config failure that looks identical in the score**.

**Example:** With `max_tokens = 20`:

```
A: In April she sold 48. In May she sold half of 48, which is 24. So the tot
```

The output stops before "The answer is 72". The scorer finds no final number → marked ❌. With `max_tokens = 512`, the same model finishes and gets ✅.

| max_tokens | Same model's GSM8K score |
|---|---|
| 20 | 15% |
| 512 | 82% |

The scoreboard only shows the number. 15% looks like "the model is bad at math", but the real problem was the setting.

### c) Scoring strategy & environment

#### Single vs. multiple attempts

- **pass@1** = one attempt.
- **pass@k** = k attempts, count it right if **any** succeed.
- **maj@k (self-consistency)** = sample k times, take the **majority** answer.

These are **dramatically different numbers on the same model**. A model at **92% maj@8** might be **85% pass@1**. If a report doesn't say which, **the number is uninterpretable**.

**Example:** The model answers the Natalia question 8 times (temperature > 0):

```
72, 72, 96, 72, 60, 72, 72, 96
```

| Strategy | How it's scored | Result |
|---|---|---|
| pass@1 | Only the 1st answer: 72 | ✅ (but if the 1st had been 96 → ❌) |
| pass@8 | Is **any** of the 8 answers 72? Yes | ✅ |
| maj@8 | Most common answer: 72 (5 out of 8) | ✅ |

Across the whole benchmark:

| Strategy | Same model's score |
|---|---|
| pass@1 | 85% |
| maj@8 | 92% |
| pass@8 | 96% |

If Lab A reports "92%" (maj@8) and Lab B reports "88%" (pass@1), Lab B's model may actually be **better**.

#### Tools on or off

A model with a **Python interpreter** scores very differently on math than one without. Same model, same questions, tools toggled: **large score gap**. GSM8K with code execution is barely the same test as GSM8K without.

**Example:**

> *"A shop sold 1,847 items at ₹236 each. What was the total revenue?"*

- **Tools off:** the model multiplies in its head → might write ₹435,692 ❌ (correct is ₹435,892; one slip in a digit and it's wrong)
- **Tools on:** the model writes `print(1847 * 236)` → Python returns `435892` → always exact ✅

| Setting | Same model's GSM8K score |
|---|---|
| Tools off | 82% |
| Tools on (Python) | 94% |

The same applies to other tools like **web search**: a knowledge benchmark with web search on lets the model look up answers instead of recalling them.

With tools, the test measures "can the model **set up** the problem?". Without tools, it also measures "can the model **calculate** correctly?". That's why they're barely the same test.

---

## Part 3: The scoring method

**Scoring is how an output becomes a number.**

### a) Extraction: finding the answer in the output

The model doesn't emit `72`. It emits *"Natalia sold 48 clips in April. Half of 48 is 24. So 48 + 24 = 72 clips altogether."* Something must **pull 72 out of that**.

Usually a **regex** ("take the last number", or parse after `####`).

```python
import re

output = "Natalia sold 48 clips in April. Half of 48 is 24. So 48 + 24 = 72 clips altogether."
numbers = re.findall(r"-?\d+", output)
answer = numbers[-1]      # take the last number → "72"
```

GSM8K's answer key writes the final answer after `####` (e.g. `... #### 72`), so models prompted few-shot copy that format and the parser reads whatever comes after `####`.

This is **fragile and rarely discussed**. If the model answers `72 clips` or `$72` or `seventy-two`, does your parser catch it? **A brittle extractor scores a correct model as wrong.**

**Example:**

| Model output | "Take last number" regex extracts | Correct? | Scored |
|---|---|---|---|
| "... = 72 clips altogether." | 72 | ✅ | ✅ |
| "The answer is seventy-two." | *(nothing)* | ✅ | ❌ |
| "72. (Checked: 48 + 24.)" | 24 | ✅ | ❌ |
| "She sold 72 clips in 2 months." | 2 | ✅ | ❌ |

The model was right all four times, but the extractor marks three as wrong.

### b) Comparison: deciding if the extracted answer is right

For GSM8K: does `72` equal the key's `72`? **Trivial.** This is what **closed-ended** means: one right answer, automatic grading, nothing to argue about.

Even here, the same answer can come in different forms: **"The answer is 72"**, **"72"**, **"seventy-two"**. All three mean 72, so the extracted answer is usually **normalized** first (strip words and units, convert "seventy-two" → 72) before comparing with the key.

Contrast **open-ended**: *"write a good summary."* No answer key. You need a **human or an LLM judge**, and now **the grader itself is a source of error and bias**. **Most benchmark controversy lives here.**

**Example:**

| | Closed-ended | Open-ended |
|---|---|---|
| Question | "How many clips altogether?" | "Summarize this news article." |
| Answer key | 72 | None, many good summaries possible |
| Grading | `extracted == 72` | Human or LLM judge with a rubric |
| Problems | Almost none | Judge may prefer longer answers, its own model's style, or the first answer shown |

If Lab A uses its own model as the judge and its own model wins, people argue about whether the benchmark is fair.

---

## Part 4: The aggregation

You've graded **thousands of items**, each right or wrong. Aggregation **collapses them into a summary**: 920 of 1,000 → **"92% on GSM8K."**

Aggregation has its own choices: **unweighted mean vs. weighted by subject** (MMLU has 57 subjects of unequal size).

**Example:** A mini-MMLU with 3 subjects of different sizes:

| Subject | Questions | Correct | Accuracy |
|---|---|---|---|
| Law | 1,000 | 900 | 90% |
| Physics | 200 | 120 | 60% |
| Philosophy | 100 | 50 | 50% |

- **Micro average (every question counts equally):** (900 + 120 + 50) / 1,300 = **82.3%**
- **Macro average (every subject counts equally):** (90 + 60 + 50) / 3 = **66.7%**

Same model, same answers, two very different headline numbers. The big Law subject pulls the micro average up. A report must say which one it uses.
