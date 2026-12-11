# How I Stopped Guessing With AI Models

It started with a simple question in one of our team meetings.

I was talking about an issue I'd been working on, and Vinod asked, *"Why don't you use Sonnet?"*

Vinod had tried that model on similar work, and it had done a good job. It was a fair question. And I didn't have a good answer.

Until then, I had used one model for everything. Every issue, every task, every agent I built ran on the same model. It worked well enough, so I never questioned it. But Vinod's question stayed with me: **how do you actually decide which model to use for which task?**

I was picking a model out of habit, not for a reason. And if someone had asked me to prove my model was the right choice, I couldn't have.

---

## The second question mark

There was another confusion I'd been carrying for a while.

At Sangam, we build with deep agents. These are AI agents that plan their own steps, call tools, read documents and decide what to do next. Every time we fix an issue or change something in an agent, it has to be tested again.

And every time, I was unsure how to test it.

Should I ask it a few questions and see if the answers look right? Which questions? How many? How do I know the fix didn't break something that used to work? When an agent takes ten steps to reach an answer, which of those steps should I even be checking?

So for each issue, I used to test it manually and post the results as comments on the pull request. It worked, but every issue got tested a different way, and none of it could be reused.

Take the [source classification issue](https://github.com/project-tech4dev/sangam/issues/512). Our research agent was saving facts about funders from weak sources, like news sites, aggregators and Wikipedia, as if they were as reliable as an official filing. The fix gives every fact a source class from its URL (official record, the funder's own word, or third party), and a third-party fact is marked "Claimed" instead of counting as an answer.

To test it, I ran research on a few real funders, opened each result in the browser, counted how many facts landed in each class, and clicked through the source links to check they were in the right one. Then I researched the same funder on my branch and on the main code and compared the facts, time and cost side by side.

It told me the fix worked. But it was slow, it lived in a comment, and the next issue would need a completely different set of checks, again done by hand.

---

## Both questions had the same answer

Looking back, the two questions were really one question: **how do I know?**

How do I know this model is better than that one for this task? How do I know this change made my agent better, not worse?

The answer to both turned out to be **evals**: a way of measuring an AI system so you're deciding based on evidence instead of habit or gut feeling.

So I started reading about evals.

---

## Where model scores come from: benchmarks

Since my first question was about choosing a model, I started there. When a company launches a new model, it shows a table of scores. Those scores come from **benchmarks**.

A benchmark is a standard exam for AI models. It has a fixed set of questions, an answer key and a fixed way of scoring. Because every model takes the same exam, their scores can be compared. Some test general knowledge, some test maths, some test coding, and some test whether a model can use tools like an agent does.

**Leaderboards** collect these scores and rank models, so you can see at a glance which model is "best". This is where I would have gone to pick a model. Then I learned why a benchmark score can't answer it on its own.

**The score depends on how the test was run.** The same model can score very differently depending on whether it was shown worked examples first, whether it was allowed to think step by step, or whether it got one attempt or several. Two companies can report scores on the same benchmark that can't be compared at all.

**The model may have seen the questions before.** Benchmark questions are public, so they can end up in the data a model learns from. Part of a high score can be memory, not skill.

**Old benchmarks stop telling models apart.** Once the top models all score around 90% on an exam, a 1% gap between them means almost nothing.

**And most importantly, the exam isn't my task.** A benchmark asks clean, well-written questions. Our agents read messy funder websites, PDFs that won't open and news articles that half-answer the question. A model that tops a coding or reasoning benchmark can still struggle with that.

**Not every leaderboard measures the same thing.** Some rank models by exam scores, others by which answer people voted for, and voters tend to pick the answer that *looks* better, not the one that's more correct. For agent work, the useful boards are the ones that test real jobs, like using tools or finishing multi-step tasks.

So a benchmark tells you which models are worth trying. It can't tell you which one is best for your work.

---

## Why not just use the best model for everything?

Before going further, I had a simpler idea. If one model is the strongest, why not use it for everything? A model that handles hard research well will surely handle small tasks well too. Then there's nothing to think about, nothing to test and no leaderboard to read.

It's true that the best model will usually do a small task well. The problem is what you pay for it.

**You pay for every word the model reads and writes.** Models don't count words, they count **tokens**, small pieces of text roughly three-quarters of a word long. Every call is billed for two things:

- **Input tokens:** everything you send in. The instructions, the question, and any documents or web pages the model has to read.
- **Output tokens:** everything the model writes back. These usually cost several times more per token than input.

Bigger models charge more for both, often many times more than a small model.

**Agents make this add up fast.** An agent doesn't make one call. It thinks, uses a tool, reads the result, and thinks again, and at each step it reads the whole conversation so far. In a long research run, the same instructions and web pages are read again and again. Most of the bill is input tokens, and a bigger model multiplies all of them.

**Many tasks don't need the strongest model.** Pulling a year out of a document, deciding whether a page is about a funder or not, or turning a messy answer into a fixed format are small, well-defined jobs. A small model often does them just as well, faster and for a fraction of the cost. Using the biggest model for them is like hiring a senior expert to sort the mail.

**Bigger models are also slower.** They take longer to answer, and in an agent that makes dozens of calls, those extra seconds add up for whoever is waiting on the result.

So "use the best model everywhere" isn't a safe default. It's a choice to pay the highest price for every task, including the ones that didn't need it. The real question isn't "which model is best?" but **"what is the cheapest model that does this task well enough?"** And the only way to answer that is to test it.

---

## How I'd pick a model now

Say tomorrow I need a model for one small step in our research agent: reading a web page and deciding whether it's about the funder we're researching or not. This is how I'd choose now.

**I'd start with a piece of paper, not a leaderboard.** How accurate does this step need to be? How fast? How much can it cost when it runs thousands of times a day? Writing this down first sounds boring, but it's what stops me falling for whatever is ranked number one. A model that blows the budget is out before I get attached to it.

**Then the leaderboard gets one job: shortlisting.** Filter by my limits, and keep three to five models worth trying.

**Then the real test: my own pages.** I'd run every shortlisted model on a set of real pages where I already know the right answer. This is where the surprises happen. The leaderboard's number one can come third, at twice the price. The "fastest" model can turn out slower in my setup. A model that thinks carefully before answering can be the most accurate and still too slow for a step that runs on every page.

**And if two models end up neck and neck, I don't crown a winner.** With 20 test pages, one extra right answer is a 5-point gap, which is too small to mean anything. Then I let cost and speed decide, and for a small step like this, the cheaper model usually wins.

---

## A test of my own: the golden dataset

This is the difference between two kinds of evals. **Model evals** test a model on its own, using public benchmarks, and answer "how good is this model in general?" **Application evals** test the whole thing I actually built (the prompt, the model, the tools, the steps around it) on my own tasks, and answer "does my agent do its job?" Benchmarks belong to the first kind. What I needed was the second.

To test a model on your own task, you need a **golden dataset**: a set of real questions from your work, each with the answer you expect. Run each model on it, and you can compare them on quality, cost and speed using your own work instead of someone else's exam.

---

## Who decides if an answer is right?

Having the questions and the expected answers was only half of it. The next thing I got stuck on was: who actually checks each answer? I found some YouTube videos that explained this really well, and once it clicked, it changed how I thought about testing.

There are three ways to check an answer, and each one fits a different kind of check.

The first is the simplest: **let code check it.** If there's one clear right answer, code can compare the output with it. This is how I'd test the source classification fix from earlier. A URL from a government site should be class 1, a funder's own website class 2, a news site class 3. Code can check every tag in seconds, it costs nothing to run, and it gives the same answer every time. But it only works when the answer is clearly right or wrong.

Most of what our agents produce isn't like that. When an agent writes a summary of a funder, there's no single correct wording. That's where the second way comes in: **ask another AI model to judge.** You give it a rubric, a short description of what a good answer looks like: the facts are right, the main points are covered, nothing is made up. The judge reads the summary and scores it. This lets you check open-ended answers at scale. The catch is that the judge is also an AI, so it can be inconsistent or simply wrong, and its scores are only as good as the rubric you give it.

The third way is the one I had been relying on all along: **a person reads it and judges.** A person who knows the funding space notices things no rule or model will. But it's slow, and you can't do it on every change.

What I hadn't realised was that these aren't competing options. You use all three together: **code for anything with a clear rule, an AI judge for quality at scale, and people to write the expected answers and to check that the AI judge agrees with them.** My manual testing wasn't wrong. It was just doing every job by hand, including the ones code or a judge could have done for me.

---

## When the judge is the problem

Of the three ways to check an answer, the AI judge was the one I used most, and the one I trusted least. It's fast and it never gets tired. But when I tried it, it couldn't agree with itself. I asked it to score the same answer from 1 to 10 three times, and got 7, then 5, then 8. Same answer, three different scores.

The problem wasn't the judge. It was my instruction. "Score this from 1 to 10" leaves the judge to guess what a 7 means, so it guesses differently each time. The fix is to stop asking it to guess. A method called **G-Eval** does exactly this. You describe what you want to measure in one line, and the judge turns it into a short checklist of exact steps. Every answer is then marked against the same checklist. It's the difference between a teacher marking by gut feeling and one marking with a marking scheme.

The lesson that surprised me most came from one example I worked through. The correctness score came out at 0.66, which looked bad. But when I read the judge's reasons, the answers were fine. The judge was marking down short answers, even when they were correct. Once the checklist said "don't take marks off for being brief", the score went to 0.84. **Before fixing the agent, read why the judge gave the score. Sometimes the test is what's broken.**

---

## Do you always need the right answer?

Some answers you check against an answer key. Others you check with no answer key at all. Knowing the difference changed which tests I could actually run.

The first kind is **reference-based**: you compare the output with a correct answer you already have. If I know a funder's CSR spend for last year, I can check whether the agent found the same number. If the expected source class for a URL is 3, I can check whether the agent tagged it 3. Without that correct answer written down first, this kind of check isn't possible.

The second kind is **reference-free**: you judge the output on its own, with no correct answer to compare with. Did every fact come from a page the agent actually read, or did it make something up? Did it answer what was asked? Is the summary clear? You can check all of these by looking at the output and the sources it used, even if nobody knows the right answer.

---

## Where exactly did it break?

When an agent gives a wrong answer, it's tempting to blame the model. But an agent isn't one thing. It's a chain of parts: a prompt, a step that searches the web, a step that reads pages, a step that records facts, a step that saves them. A wrong answer at the end could have started in any of them.

That's why evals happen at three levels.

**The component level: one part fails on its own.** Say the step that reads pages can't open a funder's annual report because it's a scanned PDF. Nothing else is wrong. The search found the right report and the model would have summarised it well, but one part broke and everything after it suffered. You catch this by testing each part by itself: give the page reader ten tricky PDFs and see how many it reads correctly.

**The workflow level: every part works, but not together.** This is the sneaky one. The researcher finds the right CSR figure and records it correctly. The save step works perfectly when you test it alone. But when they're connected, the researcher records the amount in crores and the save step expects rupees, so the saved number is ten million times too small. Each part passes its own test, and the result is still wrong. You only catch this by testing the steps joined together.

**The application level: what the user actually sees.** In the end, the person using Sangam doesn't care which step failed. They open a funder's profile and either the information is right, or it isn't. This level tests the whole thing end to end, from the request to the final answer, the way a real user would experience it.

Each level answers a different question. The application level tells you *whether* something is wrong. The workflow and component levels tell you *where*. When I was testing by hand, I was mostly checking the final result, which told me something had gone wrong but not where to look.

---

## One score is never enough

Once I could test my agent, the next trap was testing just one thing. An agent can find every fact correctly and still be a problem, because it took fifteen minutes and cost more than the whole day's budget.

So instead of one score, every success criterion gets its own check. For a research agent, that might be:

- **Did it find the right facts?** (accuracy)
- **Is every fact saved in the format the next step expects?** (a format check)
- **How long did the run take?** (speed)
- **What did it cost?** (cost per run)

These fall into three groups. **Quality** asks whether the answer is any good. **Safety** asks whether it could cause harm, like leaking private details or citing a source it shouldn't. **Operations** asks whether it's fast, cheap and reliable enough to run every day. Quality is about what the answer says, safety is about the harm it could do, and operations is about the system that produces it. An agent has to pass all three, not just the first.

---

## Putting it all together

Here's how all of this fits into one routine.

First, decide what "good" means for this agent: the right facts, the right sources, under a time and cost limit. Then collect 20 to 50 real examples with the expected result for each, including the tricky ones. Run every example through the whole agent and save what comes out. Score each output with the right check: code for clear rules, an AI judge for quality, a person for a sample.

Then comes the part I used to skip: read the failures, not just the score. Failures usually share a pattern, and the pattern tells you what to fix. Make the change, run the same examples again, and compare.

---

## Testing before launch, and after

Everything so far happens before a change goes live. You run a fixed set of examples, compare the scores with the last version, and only ship if nothing got worse. These are **offline evals**. They're safe, because problems are caught before anyone sees them, and fair, because every version is tested on the same examples.

But a fixed test set has a blind spot: it only contains the cases you thought of. It's like passing a driving test on empty roads and then driving in rush-hour traffic. The test was fair, but real roads keep changing, and the test never does. Over time, a test set quietly stops looking like the real work it was meant to check. This is called **drift**.

That's what **online evals** are for: checking the agent while it runs on real work. There's usually no answer key for a funder nobody has researched before, so online checks are mostly the reference-free kind: did every fact come from a page the agent actually read, did it use a weak source, how long did it take, what did it cost.

The two kinds of evals feed each other. Offline evals stop known problems from coming back. Online evals find the new ones. And every new problem found in real runs becomes a new example in the test set, so it never slips through again.

---

## Where I am now

I don't have every answer yet. But I'm no longer guessing. I know what to measure, how to measure it, and why I trust the result.

And this post covers only part of what I've read. There's a lot more I want to try properly, and write about as I do.

**Tools I already use, but more than I knew.** I'd been using LangSmith to trace our agents' runs, and seeing each step an agent takes has been really useful. What I hadn't explored was everything it offers for evals. You can turn real traces into a dataset, which means a real mistake can become a test case in a few clicks. And you can run different kinds of evals on those datasets, from code checks to AI judges.

**DeepEval, which surprised me most.** It's an open-source library for testing AI apps, and it has a metric for almost everything I've written about here, plus a lot I haven't. G-Eval is built in. It can test an agent's final answer, the path it took, or a single step on its own. It can run evals automatically on every change, like regular tests. It can even generate test questions for you, or simulate a whole conversation with a user.

The part I'm most curious about is the agent and safety metrics. It can check whether an agent uses its tools correctly and actually finishes the task it was given, across a whole conversation and not just one reply. And it has ready-made checks for the risks I worried about earlier: bias, toxic replies, leaking personal information, giving advice it shouldn't, being misused for something it wasn't built for, and stepping outside its role. It even has a red-teaming module that attacks your app on purpose to find weak spots before anyone else does.

Trying these on our own agents is next. When I do, I'll write about what worked, what didn't, and whether the numbers told the truth.

