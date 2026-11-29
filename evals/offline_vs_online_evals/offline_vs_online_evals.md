# Offline vs online evals

Evals can run at two different times in an LLM application's life:

1. **Offline evals**: run **before deployment**, on a fixed test dataset (golden dataset).
2. **Online evals**: run **after deployment**, on **live production traffic** from real users.

---

## 1. Offline evals

In offline evals, we test the system on a **fixed dataset we prepared in advance**, usually with reference answers.
We run them while building, every time we change the prompt, model or retriever, to check that nothing got worse.

> Golden dataset → run system → score → compare with previous version

### Example 1: Email routing (from the Zomato use case)

We have 200 labelled emails. We change the prompt and re-run the eval:

| Version | Prompt change | Accuracy |
|---|---|---|
| v1 | Basic prompt | 82% |
| v2 | Added few-shot examples | 91% ✅ |
| v3 | Switched to a smaller model | 78% ❌ |

v3 is cheaper but worse, so we **don't ship it**. We caught the problem before any user saw it.

### Example 2: RAG retrieval

Before changing the chunk size from 500 to 1000 tokens, we run our 50 test questions and check **recall**.
If recall drops, we keep the old chunk size.

### Example 3: Regression testing in CI

Every pull request runs the eval suite automatically. If the score drops below a threshold (e.g. accuracy < 85%), the PR is blocked, just like failing unit tests.

### Pros and cons

- ✅ Safe: problems are caught before real users are affected
- ✅ Repeatable: same dataset, so versions can be compared fairly
- ✅ Can use reference-based metrics (accuracy, recall, MAE)
- ❌ The test dataset may not match what real users actually ask
- ❌ Dataset gets outdated as user behaviour changes

---

## 2. Online evals

In online evals, we evaluate the system **while it is live**, on real user inputs and outputs.
Since live data has **no reference answer**, online evals are mostly **reference-free** (LLM-as-a-judge, rule checks) plus **user feedback**.

> Live user request → system output → log (trace) → score → dashboard / alert

### Example 1: Chatbot helpfulness in production

Every response (or a 10% sample) is sent to an LLM judge that scores helpfulness out of 5.
The dashboard shows: average helpfulness dropped from 4.2 to 3.6 this week, so we investigate.

### Example 2: User feedback

> 👍 / 👎 buttons under each answer

If the 👎 rate for "refund" questions suddenly goes up, something is wrong with that part of the system.

### Example 3: Guardrail / safety checks

Every output is checked live for toxicity, PII (phone numbers, emails) or invalid JSON. Bad outputs are blocked or flagged.

### Example 4: A/B testing

50% of users get prompt v1, 50% get prompt v2. We compare 👍 rate, task completion or conversion between the two groups.

### Pros and cons

- ✅ Uses real user data, so it shows true performance
- ✅ Catches new problems: new types of questions, model/API changes, data drift
- ✅ Hard failures found here can be added to the offline dataset
- ❌ Problems are found **after** users are affected
- ❌ No reference answers, so scores are less objective
- ❌ Costs money to run LLM judges on lots of traffic (so we often sample)

---

## How they work together

Offline and online evals form a loop:

1. **Offline**: test changes on the golden dataset → ship only if scores are good.
2. **Online**: monitor live traffic → find failures (low judge scores, 👎 feedback).
3. **Add those failures** to the golden dataset.
4. Fix the system and go back to step 1.

> Offline evals stop known problems from coming back. Online evals find the new ones.

---

## Offline vs online: summary

| Aspect | Offline evals | Online evals |
|---|---|---|
| When | Before deployment (development, CI) | After deployment (production) |
| Data | Fixed golden / test dataset | Live user traffic |
| Reference answers? | Usually yes | No |
| Typical method | Code-based metrics, LLM-as-a-judge | LLM-as-a-judge, rule checks, user feedback, A/B tests |
| Goal | Compare versions, prevent regressions | Monitor quality, catch new failures |
| Example | Accuracy on 200 labelled emails | Daily average helpfulness score of live chats |
| Risk | Dataset may not match real usage | Users see the problem first |
