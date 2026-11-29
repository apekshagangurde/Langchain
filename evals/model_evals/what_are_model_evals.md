# What are model evals?

**Model eval is the systematic process of measuring an underlying model's capabilities, behaviour, reliability and operational characteristics under controlled conditions.**

| Term | What it means | Example |
|---|---|---|
| **Capabilities** | What the model *can* do | Can it solve math problems, write code, answer science questions? |
| **Behaviour** | *How* it acts | Does it refuse harmful requests? Does it follow the output format? Is it polite? |
| **Reliability** | Does it do it *consistently* | Ask the same question 10 times: is it right 10/10 or 6/10? |
| **Operational characteristics** | How it runs in practice | Latency, cost per 1M tokens, context window size, throughput |
| **Under controlled conditions** | Same test setup for every model | Same questions, same prompt, same temperature, same scoring |

---

## The arc every model eval follows

At the highest level, every model eval follows the same 4 steps.

### 1. Decide what to measure

Reasoning? Coding? Safety? Instruction-following?

**Example:** We are picking a model for a coding assistant, so we care most about **coding** and **instruction-following** (it must return code in the right format). General knowledge matters less.

### 2. Get a test for it

Find (or build) a benchmark / dataset that tests that capability.

**Example:**

| What to measure | Test |
|---|---|
| Coding | HumanEval, SWE-bench |
| Math | GSM8K |
| Instruction-following | IFEval |
| Safety | Harmful-request refusal set, TruthfulQA |

For our coding assistant, we pick **HumanEval** (164 Python problems with unit tests).

The test can come from two places:

#### A public benchmark

A standardized, shared test like **MMLU** or **SWE-bench**. Because everyone runs the same test, it's great for comparing models on common ground.

**Example:** Model A scores 88% on MMLU and Model B scores 82%. Both were tested on the exact same 14,000 questions, so we can directly say Model A has better general knowledge. Model leaderboards and model release reports use these numbers.

#### Your own eval set

Data you assemble from your actual task, which measures what you specifically care about rather than what's generically useful.

**Example:** Our coding assistant is for a company's internal Django codebase. We collect 100 real tasks from past pull requests ("add a field to the Order model and write a migration") with their tests:

| Model | HumanEval (public) | Our 100 Django tasks (own set) |
|---|---|---|
| Model A | 91.5% | 64% |
| Model B | 84% | 78% |

Model A wins on the public benchmark, but Model B is better at **our** actual work. The public benchmark tells us who is better in general; our own eval set tells us who is better **for us**.

### 3. Run the model under a fixed protocol

Same prompts, same conditions, so results are comparable across models.

**Example:** Every model gets:

- The same 164 HumanEval problems
- The same prompt template
- Temperature = 0
- Max tokens = 1024
- 1 attempt per problem (pass@1)

If Model A gets temperature 0 and Model B gets temperature 1, or Model A gets 5 attempts and Model B gets 1, the comparison is unfair.

### 4. Score and interpret

Turn outputs into a number, then work out what that number actually tells you.

**Example:**

- **Score:** Run each generated function against the unit tests. Model A passes 150 / 164 → **91.5% pass@1**. Model B → **84%**.
- **Interpret:**
  - Model A is better at writing **short, standalone Python functions**.
  - But HumanEval doesn't test large codebases, other languages or debugging, so 91.5% doesn't mean it will be great at fixing bugs in our real project.
  - If the HumanEval questions leaked into Model A's training data, the score may be inflated.
