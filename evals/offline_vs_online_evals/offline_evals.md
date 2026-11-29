# Offline evals

## Why we need offline evals

### 1. Pre-release testing

Before we deploy the system to real users, we test it on a fixed golden dataset to make sure it is good enough to ship.

**Example:** We built a Zomato email-routing bot. Before launch, we run it on 200 labelled emails:

| Email | Expected | Output | Result |
|---|---|---|---|
| "I was charged twice for my order." | Billing | Billing | ✅ |
| "OTP is not coming." | Technical | General | ❌ |

Accuracy = 180 / 200 = **90%**. Our launch target is 85%, so it is ready to ship. If it scored 70%, we would fix it first, before any user sees the mistakes.

---

### 2. Version comparison

When we change the prompt, model or retriever, we run every version on the **same dataset** so we can compare them fairly and pick the best one.

**Example:** Same 200 emails, different versions:

| Version | Change | Accuracy | Cost per 1k emails |
|---|---|---|---|
| v1 | Basic prompt | 82% | ₹40 |
| v2 | Added few-shot examples | 91% | ₹55 |
| v3 | Smaller, cheaper model | 78% | ₹10 |

v2 is the most accurate. v3 is cheapest but loses too much accuracy. Because the dataset is the same, the numbers show a real difference between versions, not just luck with the inputs.

---

### 3. Regression testing

A regression is when a change fixes one thing but **breaks something that used to work**. We re-run the offline evals after every change to catch this.

**Example:** We edit the prompt so refund emails get routed better:

| Category | Before change | After change |
|---|---|---|
| Refund | 75% | 92% ✅ |
| Technical | 90% | 68% ❌ |

Refund got better, but Technical got worse. Without the eval we would have shipped this and broken Technical routing for users.

This is often automated in CI: every pull request runs the eval suite, and if accuracy drops below a threshold (e.g. 85%), the PR is blocked, just like a failing unit test.
