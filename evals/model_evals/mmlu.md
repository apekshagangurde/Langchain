# MMLU

**MMLU (Massive Multitask Language Understanding):** **14,042 multiple-choice questions across 57 subjects**, sourced from real exams (GRE, USMLE, AP).

- **GRE:** graduate school entrance exam (US)
- **USMLE:** US medical licensing exam
- **AP:** Advanced Placement high-school exams

**Example question (subject: high school biology):**

> Which organelle is the main site of ATP production in eukaryotic cells?
>
> A. Ribosome
> B. Golgi apparatus
> C. Mitochondrion
> D. Lysosome
>
> **Answer: C**

The model picks a letter, and the score is the **% of questions answered correctly**. Random guessing gives **25%** (4 options).

Launched **Sept 2020**, it became **the answer to "how smart is this model?"**

From **2021–2024**, nearly every frontier model **led its announcement with an MMLU number**. No single benchmark has been shorthand for capability quite like it since.

---

## History & lineage

### 2020-09: Paper released

GPT-3 at **43.9%** vs **~90% expert estimate** frames the decade's capability gap.

The best model of the time was only ~19 points above random guessing (25%), while human experts were estimated at ~90%. That ~46-point gap showed how far models had to go.

### 2021–2022: Scaling-law era scoreboard

**Gopher (60.0), Chinchilla (67.6), PaLM (69.3).** Chinchilla beating the **4× larger** Gopher on MMLU was key evidence for **compute-optimal scaling**.

| Model | Parameters | MMLU |
|---|---|---|
| Gopher (DeepMind) | 280B | 60.0% |
| Chinchilla (DeepMind) | 70B | 67.6% |
| PaLM (Google) | 540B | 69.3% |

Chinchilla was 4× smaller than Gopher but trained on much more data, and it scored higher. This showed that for a fixed compute budget, **more training data with a smaller model** beats just making the model bigger (compute-optimal scaling).

### 2023-03: GPT-4 hits 86.4%

Within striking distance of the expert baseline (~90%). MMLU begins its transition from **"frontier gap"** to **"table stakes"**.

- **Frontier gap:** a score that shows how far the best models are from experts.
- **Table stakes:** a score every serious model is expected to have; a high MMLU no longer makes a model stand out.

### 2024: Frontier convergence at 86–92%

**MMLU-Redux** documents the **label-noise ceiling**. **MMLU-Pro** (10 options, reasoning-heavier, cleaner labels) launches as the designated successor. **Global-MMLU** and **MMMLU** extend it multilingually.

- **Convergence:** all top models score 86–92%, so MMLU can't tell them apart (saturation).
- **Label-noise ceiling:** MMLU-Redux re-checked questions and found a number of them have **wrong answer keys** or unclear questions. So even a perfect model can't score 100%; small differences near the top are partly noise.
- **MMLU-Pro:** 10 answer options instead of 4 (random guessing drops from 25% to 10%), harder reasoning questions, and fixed labels.
- **Global-MMLU / MMMLU:** MMLU translated into many languages (Hindi, Swahili, etc.) to test knowledge beyond English.

| Benchmark | Options | Random guess | Top model score (2024) |
|---|---|---|---|
| MMLU | 4 | 25% | ~90% |
| MMLU-Pro | 10 | 10% | ~70–80% |

### 2025 →: Frontier labs largely stop reporting MMLU in launch posts

The knowledge-benchmark frontier moves to **GPQA Diamond** and **Humanity's Last Exam**.

- **GPQA Diamond:** very hard graduate-level science questions written by PhDs, designed to be "Google-proof".
- **Humanity's Last Exam:** thousands of expert-written questions at the edge of human knowledge across many fields.

---

## Is MMLU still useful?

**Still a useful sanity check for smaller models**, and **the shared ancestor of every successor benchmark**. **For frontier work today: MMLU-Pro.**

**Example:**

- You fine-tuned a small 3B model for your app. Running MMLU checks you didn't accidentally destroy its general knowledge (e.g. it dropped from 60% to 40%).
- Comparing two frontier models? Use **MMLU-Pro** (or GPQA), because on MMLU they'll both score ~90% and the difference is mostly noise.
