# Case Study: Choosing an LLM for "Ask Cricinfo" (Text-to-SQL)

**Part 1 of 4: Problem and requirements** · [Part 2: Shortlisting](02_shortlisting_with_leaderboards.md) · [Part 3: Running the custom eval](03_running_the_custom_eval.md) · [Part 4: Results and decision](04_results_and_decision.md)

## The problem

ESPNcricinfo is one of the biggest live-cricket-score websites. During a live match, fans send questions alongside the text commentary:

- "What is Virat Kohli's batting average against Pakistan?"
- "How many wickets did Jasprit Bumrah take the last time India played Pakistan?"

A team of **analysts** with access to the Cricinfo database writes SQL queries on the spot and passes the answers back to the commentary team. During big matches (e.g. India vs Pakistan) this can hit **~500 questions in 5 minutes**. Humans can't keep up, so most fans never get an answer.

## The solution: a text-to-SQL feature

Build **Ask Cricinfo**, a feature where any fan can type a cricket question and get an instant answer.

```
Fan's question ──► LLM (+ database schema) ──► SQL query ──► run on database ──► answer shown to fan
```

1. The fan types a question in plain English.
2. The LLM gets the question **plus the database schema** and writes a SQL query.
3. The system runs the query on the database.
4. The result is shown to the fan.

The LLM replaces the analysts, and the system scales to any number of questions.

**Scope:** IPL data only, launched during the IPL season. The database has two tables:

| Table | What it holds |
|---|---|
| `matches` | One row per IPL match: teams, venue, date, umpires, result |
| `deliveries` | Ball-by-ball data (240 balls in a T20): batter, bowler, runs, fours/sixes, wickets, who took the wicket |

This is **not a RAG system**. No documents are retrieved; the model gets the same schema every time and only the question changes.

### The prompt sent to the LLM

```
You are a text-to-SQL generator. Given a database schema and a question,
return a single SQL query that answers it using SQLite syntax.
Return only the SQL query, no explanation.

Schema:
  matches(...)
  deliveries(...)

Question: Which bowler has the best economy rate among bowlers
          who have bowled at least 500 legal balls?
```

## The key question: which LLM?

The LLM is the brain of the system. "Let's use the top model, everyone says it's the best" is not an acceptable answer in a real team. The choice has to be backed by evidence.

### Selection process

| Stage | What we do |
|---|---|
| 1. Write requirements | Pin down task, cost, latency, context, deployment and correctness needs |
| 2. Shortlist with leaderboards | Use leaderboards to pick 5–10 candidate models that meet the requirements. Leaderboards **filter**, they don't decide |
| 3. Run custom evals | Test every candidate on **our own data and questions**; the best scorer wins |

---

## Stage 1: Requirements

### 1. Task

**Text-to-SQL**: turn a natural-language cricket question into a correct SQLite query.

### 2. Cost ceiling

**Why pay for this at all?** The Q&A feature is a **retention play**. The north-star metric for any website is time spent on it. Fans who get instant answers stay longer, see more ads, and generate more revenue.

**Budget from the business:** stay under **₹3 lakh per month**.

**Where the money goes:** LLM API calls, charged per token (input and output priced separately; output is more expensive). Hosting is negligible because the feature plugs into the existing website.

**Cost estimate:**

| Input | Value | How we got it |
|---|---|---|
| Input tokens per request | ~400 | System prompt + schema + question measured at ~352 tokens, rounded up |
| Output tokens per request | ~100 | One SQL query |
| Questions per day | ~50,000 (average) | Traffic is **spiky**: much higher on big matches (CSK vs MI, India vs Pakistan), near zero at night |
| Days per month | 30 | |
| USD → INR | ~95 | Prices are in dollars, budget is in rupees |

For a frontier model priced at **$10 / 1M input tokens** and **$50 / 1M output tokens**:

```
Cost per question = (400 × $10 + 100 × $50) / 1,000,000
                  = $0.004 + $0.005 = $0.009

Per day   = $0.009 × 50,000 = $450
Per month = $450 × 30       = $13,500
In INR    = $13,500 × 95    ≈ ₹12.8 lakh / month
```

**₹12.8 lakh vs a ₹3 lakh budget: about 4× over.** The top model is out; we need a model at roughly a quarter of the price.

### Cost optimisation: prompt caching

The **system prompt and schema are identical for every question**. Only the question at the end changes. Without caching, we pay full input price for that same text 50,000 times a day.

**Prompt caching** stores the repeated part of the prompt on the provider's servers:

| Event | Price (for a $10/1M-input model) |
|---|---|
| First request: write to cache (5-minute cache) | $12.50 / 1M (a bit more than normal) |
| First request: write to cache (1-hour cache) | $20 / 1M |
| Later requests: read from cache | **$1 / 1M** (one-tenth of normal) |

**Which cache duration?**

- **5-minute cache:** the cache expires if no request arrives within 5 minutes. It suits Ask Cricinfo, where questions keep arriving all day. After a quiet stretch (e.g. 2–6 AM), the first question pays the write price again, then everything is cheap.
- **1-hour cache:** suits low-traffic apps (e.g. ~1,000 questions/day), where gaps between questions are longer than 5 minutes.

**Limits:**

- Caching only reduces **input** cost. Output (the SQL) is still full price, and here output is more than half the bill.
- It works well when a large part of the prompt is **fixed**. It helps much less in **RAG**, where the retrieved context changes with every query.
- Under the hood it relies on **KV caching**: storing the attention mechanism's key/value vectors for the repeated prefix.

**Domain-specific schemas:** if column names are cryptic, add a paragraph describing each column to the system prompt. The prompt gets longer, but since it's the cached part, the extra cost is small.

### 3. Latency

Fans ask out of curiosity **during a live match**, so they expect answers quickly.

- **Target: 2–3 seconds.** Beyond 3 seconds, users feel something is broken.
- This **rules out slow models**, including reasoning models that think for a long time before answering.

Compare: a research assistant that browses the web can take minutes; latency barely matters there.

### 4. Context window

**Doesn't matter here.** Every question is independent: no user session, no multi-turn conversation. The input is always ~400 tokens, so even a small context window is enough.

Compare: a chatbot or coding assistant **would** need a large context window.

### 5. Deployment

**No privacy constraint.** Cricket stats aren't sensitive, so there's no need for on-prem servers or open-weight models only.

**Preference: public APIs** (Anthropic, OpenAI, etc.). Their infrastructure is more reliable and robust than self-hosting, which would need a large team and still might go down.

### 6. Correctness

**Critical.** Cricket fans are **finicky about records**. If "Who has scored the most runs in the IPL?" returns Jasprit Bumrah, the screenshot will be on Instagram and X within minutes, embarrassing ESPNcricinfo.

How we'll check it:

1. **Leaderboards:** writing SQL is a coding task, so check coding/SQL leaderboards for shortlisting.
2. **Custom evals:** measure accuracy on **our own** cricket questions and database.

---

## Requirements summary

| Requirement | Decision |
|---|---|
| Task | Text-to-SQL (SQLite), IPL database |
| Cost ceiling | **Under ₹3 lakh / month**; top-tier model is ~4× over, so look cheaper and use prompt caching |
| Latency | **2–3 seconds max**; no slow reasoning models |
| Context window | Not important (~400-token single-turn prompts) |
| Deployment | Public APIs allowed and preferred |
| Correctness | **Must be high**; no wrong records, no hallucinated stats |

**Next:** [Part 2: Shortlisting with leaderboards](02_shortlisting_with_leaderboards.md)
