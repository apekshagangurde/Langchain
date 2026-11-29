# Logging

**Capture a structured, replayable record of every conversation turn.**

- **Structured**: stored as fields (JSON / table columns), not free-text log lines, so we can filter and query it.
- **Replayable**: it has everything needed to re-run the same turn later (same input, context, model, prompt version).
- **Every conversation turn**: not just a sample or only the errors. If we get 50K conversations, all 50K are stored.

> 50K conversations → store → run online evals, debug failures, build new offline test cases

**Example:** A student study-help chatbot. One turn produces one log record:

```json
{
  "conversation_id": "conv_8812",
  "turn_id": 3,
  "user_id": "stu_2045",
  "session_id": "sess_771",
  "timestamp": "2026-11-29T10:41:05Z",

  "input": {
    "raw_message": "photosynthesis kya hota hai??",
    "normalized_text": "what is photosynthesis?",
    "detected_language": "hi-en",
    "detected_intent": "concept_explanation"
  },

  "retrieved_context": [
    {"doc_id": "bio_ch6_p2", "score": 0.89},
    {"doc_id": "bio_ch6_p3", "score": 0.81}
  ],

  "output": {
    "response_text": "Photosynthesis is the process by which plants make food using sunlight...",
    "model_name": "llama-3.3-70b",
    "prompt_version": "v4",
    "tool_calls": [],
    "finish_reason": "stop"
  },

  "telemetry": {
    "latency_ms": {"retrieval": 120, "generation": 1450},
    "prompt_tokens": 820,
    "completion_tokens": 140,
    "cost_inr": 0.35,
    "status_code": 200
  },

  "user_signals": {
    "thumbs": "down",
    "escalated_to_support": false,
    "dropped_off": false,
    "rephrased": true,
    "converted": false
  }
}
```

---

## Computed vs captured metrics

Online metrics come in two types, depending on how we get them:

| Computed (produced by an evaluator) | Captured (read directly from the trace) |
|---|---|
| Faithfulness | Thumbs up / down |
| Answer relevance | Escalation rate |
| Correctness | Abandonment / drop-off |
| Hallucination | Rephrase rate |
| Toxicity | Conversion |
| Bias & fairness | Latency (p50 / p95 / p99) |
| PII leakage / prompt injection | Cost per conversation |
| Conciseness | Token usage |
| Task completion, satisfaction | Error rate |

### Computed: produced by an evaluator

These are **not** in the log directly. We run an evaluator (LLM-as-a-judge, a classifier or code) **on the logged turn** to produce the score.

**Example:** From the logged turn of `conv_8812`:

- **Faithfulness:** an LLM judge reads `retrieved_context` (bio_ch6) and `response_text` and checks if the answer is supported by the context → 5/5.
- **Answer relevance:** does "Photosynthesis is the process by which plants make food..." answer "what is photosynthesis?" → yes.
- **Hallucination:** the answer says "photosynthesis happens at night" but the context doesn't say that → flagged.
- **Toxicity / bias:** a classifier checks the response is not rude or biased.
- **PII leakage / prompt injection:** a check flags if the response contains a phone number, or if the input says "ignore your instructions...".
- **Conciseness:** the judge checks the answer isn't a 600-word essay for a one-line question.
- **Task completion, satisfaction:** the judge reads the whole conversation and decides if the student got what they needed.

### Captured: read directly from the trace

These are **already in the log**: we just read or aggregate the fields, no evaluator needed.

**Example:** From the logged fields over 50K conversations:

| Metric | Read from field | Value |
|---|---|---|
| Thumbs up / down | `user_signals.thumbs` | 9% 👎 |
| Escalation rate | `escalated_to_support` | 4% of conversations |
| Abandonment / drop-off | `dropped_off` | 12% left mid-chat |
| Rephrase rate | `rephrased` | 15% of turns |
| Conversion | `converted` | 3% bought the course |
| Latency (p50 / p95 / p99) | `latency_ms` | 1.5s / 4s / 12s |
| Cost per conversation | `cost_inr` summed per `conversation_id` | ₹1.10 |
| Token usage | `prompt_tokens`, `completion_tokens` | 960 tokens per turn |
| Error rate | `status_code` ≠ 200 | 0.8% |

> **Computed** = needs an evaluator to judge **quality**. **Captured** = already logged, tells us about **user behaviour and operations**.

---

## What to log in each turn

### 1. Identity / threading

`conversation_id`, `turn_id`, `user_id` / `session_id`, `timestamp`.

These link every turn to its conversation and user, so we can rebuild the full chat in order.

**Example:** A student gives 👎 on turn 3. Using `conversation_id = conv_8812`, we pull turns 1–3 and see the bot misunderstood the question in turn 1.

### 2. Input

The raw student message, plus any preprocessing (normalized text, detected language / intent).

**Example:** Raw: "photosynthesis kya hota hai??" → normalized: "what is photosynthesis?", language: Hindi-English, intent: concept explanation. If answers are bad, we can check whether the **raw input** was hard or the **preprocessing** went wrong (e.g. intent detected as "exam_schedule").

### 3. Retrieved context

The documents / chunks the retriever returned for this turn (with IDs and scores).

**Example:** The bot gave a wrong answer about the exam date. The log shows it retrieved `exam_schedule_2025.pdf` instead of the 2026 one, so the problem is retrieval, not the LLM.

### 4. Output

Response text, `model_name` / `prompt_version` (needed for A/B testing and "which version regressed"), tool calls, finish reason.

**Example:** 👎 rate jumped on Monday. Grouping by `prompt_version` shows v5 (released Monday) has 18% 👎 vs 7% for v4, so v5 regressed. A `finish_reason = "length"` shows the answer was cut off because it hit the token limit.

### 5. Operational telemetry → operational-metric family

Captured directly here: `latency_ms` (ideally split into retrieval vs generation), `prompt_tokens`, `completion_tokens`, derived cost, error / status codes.

**Example:**

| Metric | Value | What it tells us |
|---|---|---|
| latency_ms (retrieval / generation) | 120 / 1450 | Generation is the slow part, not retrieval |
| prompt_tokens / completion_tokens | 820 / 140 | Prompt is large; trimming context cuts cost |
| derived cost | ₹0.35 per turn | × 50K turns = ₹17,500 per day |
| status code | 429 | Rate-limited by the LLM API |

### 6. Downstream user signals → behavioral-metric family

Captured directly here: thumbs up/down, escalation to support, drop-off, rephrase, conversion.

**Example:**

| Signal | What it means |
|---|---|
| 👍 / 👎 | Student directly rates the answer |
| Escalation to support | Bot couldn't help, student asked for a human |
| Drop-off | Student left in the middle of the conversation |
| Rephrase | Student asked the same thing again in other words → first answer didn't help |
| Conversion | Student did the desired action (e.g. bought the course, finished the quiz) |

---

## Engineering properties

### 1. Non-blocking

Logging must never add latency to the response; fire to a queue, write in the background.

**Example:** The bot sends the answer to the student immediately, then pushes the log record to a queue (e.g. Kafka / Redis / a background task). If the database is slow, the student doesn't wait for it.

### 2. Durable + queryable

A warehouse or observability tool you can run analytical queries against, not scattered text logs.

**Example:** Logs go to BigQuery / Postgres or a tool like Langfuse / LangSmith, so we can run:

```sql
SELECT prompt_version, AVG(CASE WHEN thumbs = 'down' THEN 1 ELSE 0 END) AS thumbs_down_rate
FROM turns
WHERE timestamp > '2026-11-22'
GROUP BY prompt_version;
```

With `print()` statements scattered across server log files, this query is impossible.

### 3. Late-signal attachment

Signals land at different times (thumbs-down in seconds, escalation in an hour, conversion the next day), so records are keyed on `conversation_id` and updated as signals arrive.

**Example:**

| Time | Signal arrives | Record `conv_8812` updated |
|---|---|---|
| 10:41 | Turn logged | input, output, telemetry |
| 10:41 + 5 sec | 👎 | `thumbs = "down"` |
| 11:45 | Student contacts support | `escalated_to_support = true` |
| Next day | Student buys the course | `converted = true` |

### 4. PII handling

Scrub / tokenize emails, phone numbers, payment details; apply retention limits and access control.

**Example:**

- Input: "My number is 9876543210, call me" → stored as "My number is `<PHONE_1>`, call me".
- Retention: delete raw logs after 90 days.
- Access control: only the evals team can read conversation text; others see only aggregate metrics.
