# LLM-as-a-judge: grading UPSC Mains answers

We run a **website that conducts UPSC exams**. In UPSC **Mains**, answers are **subjective**: students write long, descriptive answers, not MCQs.

Normally, to check subjective answers we need **subject matter experts (SMEs)**: teachers or experts who read each answer and give marks.
But SMEs are slow, expensive and hard to scale when thousands of students write the exam.

So we want an **LLM to evaluate the answers like an SME would**. This is called **LLM-as-a-judge**: one LLM reads an answer, compares it to a rubric, and gives marks.

Before we trust the LLM, we must **evaluate the LLM judge itself**: does it give the same marks a human expert would give?

---

## Step 1: Define the task and target

- **Task:** given a UPSC Mains question, a student's answer and a rubric, give marks to the answer.
- **Target:** the marks the LLM gives should match the marks a **subject matter expert** would give.

**Example:**

> **Question (10 marks):** "Discuss the role of the Election Commission in ensuring free and fair elections in India."
>
> **Student answer:** "The Election Commission is a constitutional body under Article 324. It prepares voter lists, conducts elections, and enforces the Model Code of Conduct..."
>
> **Expected output from the LLM:** marks out of 10 (for example, 7/10) with a short reason.

---

## Step 2: Define success criteria

Our success criterion is simple:

> **If our website evaluates answers the same way a human expert does, it is a success.**

So we compare **LLM marks vs SME marks** for the same answers. The closer they are, the better the judge.

**Example:**

| Answer | SME marks | LLM marks | Difference |
|---|---|---|---|
| Q1 (out of 10) | 7 | 7 | 0 |
| Q2 (out of 10) | 6 | 8 | 2 |
| Q3 (out of 15) | 11 | 10 | 1 |

Here the LLM matches the expert on Q1, is close on Q3, but is too generous on Q2. A small difference means the LLM grades like a human.

### Metric: Mean Absolute Error (MAE)

To turn these differences into one number, we use **Mean Absolute Error (MAE)**: the average of how far the LLM's marks are from the SME's marks.

```
MAE = average of | SME marks − LLM marks |
```

We take the **absolute** difference (ignore + / −), so being 2 marks too high and 2 marks too low both count as an error of 2.

**Example (from the table above):**

```
MAE = (|7 − 7| + |6 − 8| + |11 − 10|) / 3
    = (0 + 2 + 1) / 3
    = 1.0
```

So on average, the LLM's marks are **1 mark away** from the expert's marks.

- **MAE = 0** → the LLM grades exactly like the expert
- **Lower MAE = better judge**

---

## Step 3: Build a golden dataset

Suppose we have **3 questions**: 10 marks, 10 marks and 15 marks.

### 3.1 SME defines the rubric for each question

A subject matter expert writes the **key points (rubric)** a good answer must cover, and how many marks each point is worth.

**Q1 – Role of the Election Commission (10 marks)**

| Rubric point | Marks |
|---|---|
| Introduction: constitutional body under Article 324 | 1 |
| Conducts elections and prepares electoral rolls | 2 |
| Enforces the Model Code of Conduct | 2 |
| Monitors election spending and uses EVMs/VVPAT | 2 |
| Challenges (money power, fake news) and suggestions | 2 |
| Conclusion | 1 |
| **Total** | **10** |

**Q2 – Causes of urban flooding in Indian cities and measures (10 marks)**

| Rubric point | Marks |
|---|---|
| Introduction with a recent example (e.g. Mumbai, Chennai floods) | 1 |
| Causes: poor drainage, encroachment on lakes, heavy rainfall | 4 |
| Measures: better drainage, protecting wetlands, early warning | 4 |
| Conclusion | 1 |
| **Total** | **10** |

**Q3 – Impact of the Green Revolution on Indian agriculture (15 marks)**

| Rubric point | Marks |
|---|---|
| Introduction: what the Green Revolution was (1960s, HYV seeds) | 2 |
| Positive impacts: food self-sufficiency, higher yields | 4 |
| Negative impacts: soil degradation, groundwater depletion, regional inequality | 5 |
| Way forward: sustainable / second Green Revolution | 3 |
| Conclusion | 1 |
| **Total** | **15** |

### 3.2 SME grades real student answers using the rubric

The SME reads real student answers and gives marks using these rubrics. These marks are the **"correct" marks**.

| Question | Student answer (short) | SME marks |
|---|---|---|
| Q1 | Covers Article 324, elections, MCC, but no challenges | 7 / 10 |
| Q2 | Lists causes well, very few measures | 6 / 10 |
| Q3 | Good positives and negatives, weak way forward | 11 / 15 |

**Golden dataset = question + rubric + student answer + SME marks.**
We do this for all the answers we want to test, and that full set is our golden dataset.

---

## Step 4: Define the evaluation method (LLM-as-a-judge)

We use an **LLM as the evaluator**. For each answer in the golden dataset, we give the LLM the question, the rubric and the student's answer, and ask it to give marks.

**Example judge prompt:**

```
You are a UPSC Mains examiner.
Grade the student's answer using ONLY the rubric below.
For each rubric point, say whether it is covered and give marks.
Then give the total marks.

Question: {question}
Maximum marks: {max_marks}

Rubric:
{rubric}

Student answer:
{answer}

Return:
- Marks for each rubric point with a one-line reason
- Total marks
```

Then we **compare the LLM's total marks with the SME's marks** from the golden dataset (as in the Step 2 table).

---

## Step 5: Run the model

Run the LLM judge on **every answer in the golden dataset**, collect its marks, and compare them with the SME marks.

| Question | SME marks | LLM marks | Difference |
|---|---|---|---|
| Q1 | 7 | 7 | 0 |
| Q2 | 6 | 8 | 2 |
| Q3 | 11 | 10 | 1 |

**MAE = (0 + 2 + 1) / 3 = 1.0**

From this we can see how closely the LLM grades like a human, and which questions it gets wrong (here Q2: the LLM gave marks for "measures" that the student barely wrote).

---

## Step 6: Improve loop

The goal of the improve loop is to **reduce the MAE**: bring the LLM's marks closer to the SME's marks.
If the MAE is too high, we improve the judge and run it again on the same golden dataset. For example:

- **Make the rubric clearer**: write exactly what earns full marks vs partial marks for each point.
- **Add example graded answers** in the prompt (one good, one average, one poor answer with SME marks).
- **Ask the LLM to explain before giving marks**: point-by-point reasoning first, total marks last.
- **Try a stronger model**.

After each change, we calculate the MAE again and check if it went down:

| Version | Change | MAE |
|---|---|---|
| v1 | Basic prompt | 1.0 |
| v2 | Clearer rubric | 0.7 |
| v3 | Added example graded answers | 0.3 |

We repeat **run → calculate MAE → improve** until the MAE is low enough, meaning the LLM's marks are close to the expert's marks. Then the website can grade answers automatically.
