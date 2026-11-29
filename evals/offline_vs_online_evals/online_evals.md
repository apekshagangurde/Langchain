# Online evals

Online evals run **after deployment**, on **live production traffic** from real users. They help catch the problems offline evals miss: unanticipated inputs, emergent / systemic failures, and drift.

**Example:** The Zomato email-routing bot is live. Every day, a sample of real emails and the bot's routing decisions are logged and scored, so if accuracy on new kinds of emails (like "My 10-minute order took 40 minutes") starts dropping, we see it on the dashboard.
