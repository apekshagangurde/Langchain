# JEV Decision Model

## What is a decision model?

A **decision model** is a set of clear rules or steps that takes in information and gives back a decision.

Think of it as a recipe for choosing: you feed in the facts, follow the steps, and get the same answer every time for the same facts.

**Example:** A loan decision model might take in a person's income and credit score and decide "approve" or "reject".

- Income above 50,000 **and** credit score above 700 → **Approve**
- Otherwise → **Reject**

## What is the JEV decision model?

The **JEV decision model** is the decision model this project builds for JEV: it takes in JEV-related information and returns a decision based on fixed rules.

## Benefits

### 1. Speed

A decision model just checks rules, so it answers almost instantly. An LLM has to generate text word by word, which takes seconds.

**Example:** Checking "credit score above 700?" takes milliseconds. Asking an LLM the same question can take 2–5 seconds.

### 2. Cost

Running rules costs almost nothing. Each LLM call costs money for the tokens it reads and writes.

**Example:** 1 lakh decisions through a decision model cost close to zero. The same 1 lakh decisions through an LLM API means paying for 1 lakh calls.

### 3. Confidence

The same input always gives the same output, and you can see exactly which rule made the decision. That makes the answer easy to trust and to explain.

**Example:** If a loan is rejected, you can point to the exact reason: "credit score was 650, below 700". An LLM might give a different answer for the same input, and can't always show why.

### 4. No hallucination

A decision model only follows its rules, so it can't make things up. An LLM can confidently give an answer that sounds right but is wrong.

**Example:** A decision model will never invent a credit score or a rule that doesn't exist. An LLM might say "approved because income is above 60,000" when no such rule exists.

## Downsides

### 1. Can't handle new situations

A decision model only knows the cases its rules cover. If something new comes up, it either gives a wrong answer or no answer.

**Example:** A loan applicant is a freelancer with irregular income. The rules only check a fixed monthly salary, so the model rejects them even if they earn well.

### 2. Can't understand free text

Rules need clean, structured inputs like numbers and categories. A decision model can't read a paragraph written by a person.

**Example:** A customer writes "my payment went through twice and I'm really upset". An LLM can understand this, but a decision model needs someone to first turn it into "category = double payment".

### 3. Rules must be updated by hand

When policies change, someone has to rewrite the rules. The model doesn't learn on its own.

**Example:** If the bank lowers the credit score cutoff from 700 to 680, a developer has to change the rule and release the update.

### 4. Gets hard to manage as rules grow

A few rules are easy to follow, but hundreds of rules can clash with each other and become hard to test.

**Example:** One rule says "approve if income is above 50,000" and another says "reject if age is below 21". For a 20-year-old earning 60,000, you have to decide which rule wins.

### 5. Needs experts to write the rules

Someone who understands the domain well has to sit down and define every rule. That takes time and effort up front.

**Example:** For a health triage model, doctors have to agree on exactly which symptoms and readings mean "urgent".

## Use cases

### 1. Loan approval

Decide whether to approve or reject a loan from income, credit score and existing debt.

**Example:** Credit score above 700 and income above 50,000 → **Approve**.

### 2. Insurance claim checks

Decide whether a claim can be paid automatically or needs a human to review it.

**Example:** Claim under 10,000 and the policy is active → **Auto-approve**. Otherwise → **Send for review**.

### 3. Fraud alerts

Flag a payment as suspicious based on amount, location and time.

**Example:** Payment above 50,000 from a new country at 3 AM → **Flag as fraud**.

### 4. Scheme eligibility

Check whether a person qualifies for a government or NGO scheme.

**Example:** Age above 60 and yearly income below 1 lakh → **Eligible for pension scheme**.

### 5. Customer support routing

Send a support ticket to the right team based on its category and urgency.

**Example:** Category is "payment failed" and the customer is premium → **Send to priority billing team**.

### 6. Health triage

Decide how urgently a patient needs care from their symptoms and vital signs.

**Example:** Fever above 103°F with a stiff neck → **Refer to hospital immediately**.

### 7. Discounts and pricing

Decide which discount a customer gets at checkout.

**Example:** Cart value above 2,000 and first order → **Apply 10% discount**.
