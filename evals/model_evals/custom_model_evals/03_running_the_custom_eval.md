# Case Study: Ask Cricinfo, Part 3: Running the custom eval

[Part 1: Problem and requirements](01_problem_and_requirements.md) · [Part 2: Shortlisting](02_shortlisting_with_leaderboards.md) · **Part 3 of 4: Running the custom eval** · [Part 4: Results and decision](04_results_and_decision.md)

**Goal of this stage:** test all 5 candidates on **our own data and our own questions**, and measure each model's accuracy. This is where the decision actually happens.

---

## How the eval works (big picture)

```
Golden dataset (question + correct SQL)
        │
        ▼
For each candidate model:
  For each question:
     model ──► generated SQL ──► run on DB ──► result table A
     golden SQL ─────────────► run on DB ──► result table B
     compare A vs B  ──►  match ✓ / mismatch ✗ / SQL error ✗
  accuracy = matches / total questions
```

### Why not compare the SQL text?

String matching (character by character) is **wrong**: the same answer can be produced by many different queries.

**Example:** `SELECT COUNT(*) FROM deliveries WHERE batter='V Kohli' AND batsman_runs=6` and a version using `SUM(CASE WHEN … THEN 1 END)` look completely different but return the same number.

**Correct approach: execution match.** Run **both** queries on the database and compare the **result tables**. If the tables are the same, the generated query is correct.

---

## The ingredients

### 1. The database

- Source: the public **IPL dataset on Kaggle (2008–2024)**: `matches.csv` and `deliveries.csv`. (Cricinfo would already have its own database.)
- Trimmed to **2020–2024** to keep the eval fast.
- Loaded into **SQLite**.

### 2. The schema

Extract every table, column and column type into a file (`schema.sql`). This goes into the **system prompt** on every request, since the model can't write SQL without knowing the tables.

### 3. The golden dataset

A list of **questions with a correct ("golden") SQL query** for each.

| Question | Golden SQL | Expected rows | Order-sensitive? |
|---|---|---|---|
| How many sixes did Virat Kohli hit in the IPL from 2020 to 2022? | `SELECT COUNT(*) …` | 1 | No |
| At which ground did Jasprit Bumrah play the most matches? | `SELECT venue … ORDER BY … LIMIT 1` | 1 | Yes |

**How it's built:**

1. A **data analyst** writes each question's SQL.
2. They **run it on the database** and confirm it answers the question correctly.
3. Extra metadata is stored: **expected row count** and whether the query is **order-sensitive** (uses `ORDER BY`, so row order matters).

**Make it representative of real user questions:**

- **Difficulty mix**, e.g. out of 50: 10 easy, 20 medium, 20 hard.
- **SQL variety**: joins, subqueries, window functions, aggregations.
- Usually written **by hand**. If an LLM drafts it, every query must be checked by a human.

**How big?**

| Size | Trade-off |
|---|---|
| Too small (e.g. 20) | Each question = 5% of the score, so results are noisy |
| 50–500 | A good range for most projects |
| Very large | Costs more in **human effort** (analysts write and validate every query) **and in API calls**: 5 models × 50 questions = 250 calls; × 500 questions = 2,500 calls |

After launch, keep **adding real questions the model fails on** to the golden dataset.

For this case study: **20 deliberately hard ("brutal") questions**, chosen to separate strong models from weak ones.

---

## The pipeline, step by step

| Step | File | What it does |
|---|---|---|
| 1 | `data/` | Raw Kaggle CSVs (`matches.csv`, `deliveries.csv`) |
| 2 | `db.py` | Loads the CSVs (2020–2024) into a SQLite database with tables `matches` and `deliveries` |
| 3 | `schema_extractor.py` | Reads the database and writes `schema.sql` (tables, columns, types) |
| 4 | `golden_dataset_generator.py` | Holds the 20 question + SQL pairs; **runs every golden query** to make sure none has a SQL error ("20/20 passed") |
| 5 | `make_golden_dataset.py` | Exports them to a CSV: question, golden SQL, expected row count, order-sensitive flag |
| 6 | `first_test.py` | **Smoke test**: send 1 question to 1 model and check that a SQL query comes back. Confirms the setup works before spending money on the full run |
| 7 | `model_openrouter_slug.py` | List of the 5 candidates and their **OpenRouter model IDs** |
| 8 | `evaluator.py` | Compares the two result tables (logic below) |
| 9 | `main.py` | Orchestrates everything and logs the scores |

### One API for all five models: OpenRouter

The five candidates come from five different providers, each with its own API. Instead of writing five integrations, use **OpenRouter**: one API that gives access to almost every model.

- Each model is selected by its **slug** (its ID on OpenRouter).
- Works with **LangChain** via `ChatOpenRouter`, just like `ChatOpenAI`.
- Has some free credits. The full 5-model × 20-question run cost about **$5 (~₹500)**.

### The evaluator: comparing two result tables

```
1. Row count:   different number of rows → mismatch, stop.
                (Asked for the top 5 batters, got 3 rows → wrong.)

2. Normalise values so formatting differences don't count as errors:
     2.0 vs 2       → same
     2.999 vs 2.99  → same (round to a fixed precision)

3. Convert each table into a list of row tuples.

4. If the query is NOT order-sensitive → sort both lists, then compare.
   (Two correct queries can return the same rows in a different order.)

   If the query IS order-sensitive (has ORDER BY) → compare WITHOUT sorting.
   (A match then also proves the model used the right ORDER BY.)

5. Identical → MATCH ✓   otherwise → MISMATCH ✗
```

Each question ends in one of three outcomes:

| Outcome | Meaning |
|---|---|
| **Match** | Generated query returns the same result as the golden query |
| **Mismatch** | Query ran but returned a different (wrong) result |
| **SQL error** | Generated query didn't even run (invalid syntax or wrong column names); worse than a mismatch |

### The orchestrator: `main.py`

```
load schema.sql → build system prompt
load golden dataset CSV
connect to SQLite

for each model in candidate list:
    for each question in golden dataset:
        sql = call model (system prompt + question)
        generated_result = run sql on DB
        golden_result    = run golden SQL on DB
        outcome = evaluate(golden_result, generated_result, order_sensitive)
        log outcome
    log model accuracy
```

### Making results more reliable

- **Bigger golden dataset**: with 20 questions, one question swings the score by 5%.
- **Multiple runs**: run the full eval e.g. **5 times** and average. Each API call is independent, so if the same model wins every run, you can trust the result. It costs more, but gives statistical confidence.
- **Track latency and cost per run** alongside accuracy, so all requirements are measured in one place.

**Next:** [Part 4: Results and decision](04_results_and_decision.md)
