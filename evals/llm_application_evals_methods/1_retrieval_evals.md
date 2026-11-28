# Code-based (programmatic) evals: RAG retrieval

We plan to build a RAG chatbot, so we build a **component-level eval pipeline** for the first component: **retrieval**.

## Step 1: Define the task and target

- **Task:** for a user question, retrieve the relevant documents/chunks
- **Target:** the correct document IDs appear in the top-k results

## Step 2: Define success criteria

We quantify it using **recall**:
out of all the correct items that exist, how many did the system retrieve in its top-k results?

```
Recall@k = correct items retrieved in top k / total correct items
```

Recall is between 0 and 1 (0% to 100%). **Success criterion = recall.**

## Step 3: Build a dataset (golden dataset)

50 questions that users can ask the chatbot, including easy, complex and hard ones.
For each question we store the IDs of the correct documents. This is the **golden dataset**.

| Question | Correct doc IDs |
|---|---|
| "What is the refund policy?" | doc_12 |
| "How do I change my delivery address after ordering?" | doc_7, doc_31 |

## Step 4: Define the evaluation method

1. Send each question to the retriever and get the retrieved IDs.
2. Compare the **correct IDs** (from the golden dataset) with the **retrieved IDs**.
3. Calculate recall with code.

## Step 5: Run the model

Run the retriever on all 50 questions and calculate the recall.

## Step 6: Improve the system

- Add a **reranker**
- Use **query expansion**
- **Increase k**

## Step 7: Improve loop

After each improvement, run the same eval again and compare recall. Repeat until the recall is good.
