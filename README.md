# AccuKnox — AI Security Engineer Trainee: Problem Statement

**Smit Bangare** · Mumbai
smitbangare@gmail.com · [github.com/SmitBangare](https://github.com/SmitBangare) · [linkedin.com/in/smit-bangare](https://linkedin.com/in/smit-bangare)

Hi, I am Smit. I finished my B.Tech in Electronics and Computer Engineering
from K.J. Somaiya College of Engineering, Mumbai this year. My CGPA is 8.43.
I did Honors in AI, Robotics and Computer Vision.

For the last one year I worked as an AI/ML engineer at Tech Shipping. It is
a marine supply company. I built a RAG assistant on company documents. The
operations team used it daily. I also built forecasting models and a
document extraction pipeline there.

My other main project is Critical AI. It is a multi-agent medical imaging
system. I built it end to end.

I have not worked in security, Kubernetes or eBPF yet. I am saying this
clearly. But I have built LLM and agent systems in production. Those systems
answer from private documents. So I had to think about prompt injection,
data leakage and guardrails. That is why this role interests me.

Below are my answers for all three assignments. The code in Assignment 1 is
the same code I ran. The outputs are from real runs. The same answers are
also in
[`Smit_Bangare_AccuKnox_Problem_Statement.pdf`](Smit_Bangare_AccuKnox_Problem_Statement.pdf)
in this repo.

**What is in this repo**

- `code/` — the three Assignment 1 scripts, sample `users.csv`, `requirements.txt`
- `outputs/` — the bar chart and sample run output
- `images/` — chatbot architecture diagram
- `Smit_Bangare_AccuKnox_Problem_Statement.pdf` — full submission as a PDF

To run the code:

```bash
pip install -r code/requirements.txt
python code/books_api_sqlite.py
python code/student_scores_chart.py
python code/csv_to_sqlite.py code/users.csv
```

## Assumptions I made

The problem statement said I can make assumptions if I write them down.
So here they are:

- No API was named for Assignment 1.1. So I used the Open Library Search
  API. It is free. It needs no key. It gives title, author and publication
  year. That is exactly what was asked. The script also takes a plain JSON
  list from any other API using `--url`.
- For student scores (1.2) I did not find a free public API for test
  scores. So I assumed a simple format — a JSON list of
  `{"name": ..., "score": ...}`. I wrote the fetch code for that format. If
  the API does not work, the script uses a small sample dataset. It clearly
  says so in the output. It does not crash and it does not pretend.
- I used SQLite everywhere. For this much data, Postgres is too much. One
  file is also easy for a reviewer to check. If this becomes a multi-user
  service, I will move to Postgres.
- Duplicates: I was not sure if a repeated book or user should update the
  old row or be skipped. I chose to skip and count it. Silently overwriting
  data felt risky. This also makes every script safe to run again.
- Scores are out of 100. Anything outside 0–100 is bad data. I drop it
  before calculating the average.

---

## Assignment 1 — Python, APIs and SQLite

I kept these scripts simple. Plain functions only. No classes where a
function can do the job.

All SQL uses `?` placeholders. I never put values directly inside the SQL
string. That is the correct habit. It also stops SQL injection. For a
security role, writing SQL the other way would be a bad look.

Every network call has a timeout. I learnt this the hard way. Once a script
of mine hung for twenty minutes on a dead API.

### 1.1 Fetch books from an API, store in SQLite, display them

**Code:** [`code/books_api_sqlite.py`](code/books_api_sqlite.py)

Open Library gives results under a `docs` key. Authors come as a list. The
year comes as `first_publish_year`. So I first convert everything to
(title, author, year).

If a book has no title, I skip it. A book row without a title is useless.
If author or year is missing, I store NULL. I do not fail the full import
for one bad record. Real API data is messy like that.

The table has a UNIQUE rule on (title, author, year). Inserts use
`INSERT OR IGNORE`. So if I run the script twice, rows do not get
duplicated.

One honest limitation: if the API has pages, this script reads only the
first page. With more time I would follow the page links. I would also add
a retry. During testing the API timed out once. The script gave a clean
error message. That is okay, but a retry would be better.

Output from my run (query: "python", limit 10):

| Title | Author | Year |
|---|---|---|
| Programming Python | Mark Lutz | 1996 |
| Python | Mark Lutz | 1998 |
| Learning Python | Mark Lutz, David Ascher | 1999 |
| Python Cookbook | Alex Martelli, David Ascher | 2002 |
| Think Python | Allen B. Downey | 2009 |
| Python For Data Analysis | Wes McKinney | 2012 |
| Black Hat Python | Justin Seitz, Tim Arnold | 2014 |
| Automate the Boring Stuff with Python | Al Sweigart | 2015 |
| Fluent Python | Luciano Ramalho | 2015 |
| Core Python Programming | R. Nageswara Rao | 2016 |

Fetched 10 records, inserted 10, 0 duplicates. If I run it again, it
inserts 0 and reports 10 duplicates skipped.

### 1.2 Student scores: average and bar chart

**Code:** [`code/student_scores_chart.py`](code/student_scores_chart.py)

The fetch code accepts two common key names — `name`/`student` and
`score`/`test_score`. APIs are rarely consistent about this. I have seen
that many times.

Scores that are not numbers are dropped. Scores outside 0–100 are also
dropped. One bad row should not change the class average.

In the chart, bars at or above the average are green. Bars below are red.
The average is a dashed line. Small thing, but it helps. Nobody wants to
compare every bar with a number written in the caption.

Run output (sample fallback data, the script clearly says so):
**Students: 10 | Average: 79.20 | Median: 80.5 | Highest: 95 | Lowest: 59**

![Student test scores with class average](outputs/student_scores.png)

### 1.3 Import a CSV of users into SQLite

**Code:** [`code/csv_to_sqlite.py`](code/csv_to_sqlite.py) ·
sample input: [`code/users.csv`](code/users.csv)

I used `csv.DictReader`. So column order in the file does not matter. I
also match headers in lowercase. Someone will surely send a file with
"Name,Email" instead of "name,email" one day.

Rows with no name or a wrong email are skipped and counted. My sample CSV
has one duplicate email, one bad email and one missing name on purpose. So
you can see all three cases in the output.

The email check is a simple regex. It will not catch every wrong email in
the world. But it catches the obvious junk. Real checking means sending a
confirmation mail. That is out of scope here.

Sample `users.csv` has 9 rows: 6 valid users, 1 duplicate email, 1 bad
email, 1 missing name. Run output: **6 inserted, 1 duplicate skipped,
2 invalid skipped**. The table then has exactly the 6 valid users. Running
again inserts 0.

### 1.4 Most complex Python code I have written

**Critical AI — multi-agent medical imaging system:**
https://github.com/SmitBangare/Critical-AI-Capestone

Different agents do different jobs here. One agent checks chest X-rays.
One checks sepsis risk from clinical data. One answers medical questions
from retrieved documents.

The hard part was not the models. The hard part was the plumbing around
them. Hybrid search in Qdrant (BM25 plus dense vectors). Reranking the
retrieved chunks with a cross-encoder. Passing work between agents based
on confidence. If confidence is low, the answer goes to web search or to a
human. It is not shown as fact. Input and output guardrails also.

Retrieval precision went from about 70% to 92% after I added reranking.
That taught me more about RAG than any tutorial.

It runs on FastAPI. It is packed in Docker. It has GitHub Actions CI. If
you open one folder, open `agents/`. The main logic is there.

### 1.5 Most complex database code I have written

**The Qdrant retrieval layer in Critical AI:**
https://github.com/SmitBangare/Critical-AI-Capestone

Yes, this is the same repo as 1.4. This is deliberate, not laziness. In
1.4 I am pointing to the agent code. Here I am pointing to the database
layer under it. Honestly, that is the most complex database code I can
show you.

It stores document chunks as vectors in Qdrant. Each chunk also has
metadata. Search happens two ways at the same time. Dense vectors search
by meaning. BM25 searches exact words like drug names and codes. Filtering
on metadata happens during the search, not after it. Then a cross-encoder
re-ranks the short list. Only then does anything go to the LLM.

That last step took retrieval precision from about 70% to 92%. It taught
me one thing. In a RAG system, the database query is a design decision.
It is not just a lookup.

The other half of my database work is production work. I cannot link it
because it is company code. At Tech Shipping, the operations copilot ran
on Qdrant over company documents. Structured data was in MySQL. The
document extraction pipeline pushed 500+ documents a month into the
system. Emails, PDFs and quotations. Manual data entry went down by about
75%.

That is where I learnt the boring but important parts. Deduplication.
Safe re-runs. What happens when the same document comes twice with
slightly different formatting.

I would rather tell you this honestly. I do not want to link a small side
project and pretend it was the complex one.

---

## Assignment 2 — Self-rating, chatbot architecture, vector databases

### 2.1 How I rate myself

A = can code independently, B = can code under supervision, C = little or
no understanding.

I rated what I can actually defend in a technical interview. Not what
looks good on paper.

| Area | Rating | Why I say that |
|---|---|---|
| LLM | **A** | I built and shipped LLM systems in production. A LangChain/Qdrant RAG copilot used daily at Tech Shipping. LangGraph multi-agent workflows. Prompt design, guardrails, reranking, checking retrieval quality. Honest limit: I build *with* LLMs. I have not pre-trained one from scratch. My fine-tuning experience is small. |
| Deep Learning | **A** | I trained the deep learning models inside Critical AI in PyTorch. Chest X-ray analysis and sepsis risk prediction. I also worked with transformer models in production at Tech Shipping. One more example: my Context-Aware Edge Detection project (https://github.com/SmitBangare/Contextual-Edge-Detection) — HED with a ResNet50 backbone and transformer refinement, attention gates, BCE + Dice loss, mixed precision training. F1 0.79 against the HED baseline of 0.74, at 12 FPS. I can design, train, debug and evaluate a model on my own. Very large distributed training, I have not done. |
| ML | **A** | Production forecasting and scoring models at Tech Shipping. Demand MAPE 6.8%. Vessel ETA MAE 4.2 hours. Supplier scoring F1 0.91. Plus the document extraction pipeline that fed them. I am comfortable with the full loop: data cleaning, features, validation, metrics, deployment. |
| AI (overall) | **A** | All of the above together. Agentic systems in Critical AI. Production LLM and ML at Tech Shipping. Where I am a beginner today, I will rate myself C: AI security tooling, eBPF, Kubernetes internals. That gap is exactly what I want this traineeship to close. |

### 2.2 Key components of an LLM chatbot

I have built two systems close to this. The Tech Shipping operations
copilot and Critical AI. So this is the shape I would actually start from.
It is not a textbook diagram.

One main point: the LLM is only one box in the middle. Most of the
engineering is in the boxes around it. Almost all the security risk is
also there.

![LLM chatbot architecture](images/chatbot_architecture.png)

| Component | What it does, and what can go wrong |
|---|---|
| API layer (FastAPI) | Login check, rate limiting, request checking. Without these, anyone can burn your LLM budget or scrape the bot. |
| Input guardrails | Prompt injection and jailbreak checks. PII detection. Topic limits. This matters most when the bot can call tools or read private documents. A smart user message should not make it reveal another customer's data. |
| Orchestrator (LangGraph) | Holds conversation state. Decides: answer directly, retrieve documents, call a tool, or hand off to a human. Confidence-based routing here is what stopped Critical AI from answering when it should not. |
| Retriever + vector DB (RAG) | Converts the question to a vector. Hybrid search in the document store. Reranks results. Sends only the top chunks to the LLM, with citations. Access control must be checked here, per user. Not left to the prompt. |
| LLM | Writes the answer using the retrieved chunks. Keep temperature low for factual bots. The model can still make things up sometimes. That is why the next box exists. |
| Output guardrails | Checks if the answer is supported by the sources. Filters leaked PII or system prompt content. Sends to a human if confidence is low. In medical or finance work, I will not ship without this. |
| Memory + logs/evals | Session history in SQL. Every prompt, retrieval and answer is logged. So failures can be replayed later. A fixed set of test questions runs on every prompt or model change. Otherwise you are just tuning by feeling. |

Simple flow: a message comes in. It is checked for login and safety. The
orchestrator decides if documents or tools are needed. Retrieval fetches
only what that user is allowed to see. The LLM answers from that context,
with citations. Output checks run. Then the user sees the reply.

If I have to cut scope for version one, I will cut tools and multi-agent
routing first. I will not cut guardrails or logging. A simple bot you can
audit is better than a clever bot you cannot.

### 2.3 Vector databases, and which one I would pick

A normal database finds exact matches. Like `WHERE email = ...`.

A vector database finds things that are *similar in meaning*. Text, images
or audio are converted by an embedding model into a list of numbers. That
list is called a vector. Similar content gets similar vectors. They sit
close to each other.

The database stores millions of these vectors. It answers one question
fast: "give me the 10 closest vectors to this query vector." It uses
indexes like HNSW for this. It does not compare with every row.

Each vector also carries metadata. Source document, owner, date,
permissions. Good vector databases let you filter on this metadata during
the search. Not after it.

This sounds like a small detail. It is not. This is the difference between
a demo and a real system. This filtering is how you stop one user's
documents from leaking into another user's answers.

**The problem I am choosing for:** an internal document assistant for a
mid-size company. Say 50,000 documents. Policies, tickets, runbooks,
contracts. Employees ask questions in simple language. Access control is
strict, team-wise. Finance documents should never show up for Engineering
staff. It must run in the company's own cloud because documents are
sensitive. The team maintaining it is small.

This is close to what I built at Tech Shipping. Just with stricter
permissions.

| Option | My honest take |
|---|---|
| **Qdrant** | Open source. Can self-host. Metadata filtering during search. Hybrid search (dense + BM25) built in. Good Python client. I have run it in production and in Critical AI. So I know how it fails also. |
| pgvector (Postgres) | Good option if the company already uses Postgres. One less system to run. SQL joins with user and permission tables are easy. Weaker at very large scale. Hybrid search needs extra work. My second choice. For a smaller set of documents, it is the right choice. |
| Pinecone | Managed and easy to start. But it is a SaaS. For sensitive internal documents, sending embeddings and metadata to a third party is a hard talk to have with a security team. Cost also keeps running at scale. |
| FAISS | It is a library, not a database. Search is very fast. But no metadata filtering story. No persistence or access control layer. No server. Good inside a research pipeline. Wrong tool for a multi-user product. |

**I would pick Qdrant.** Three reasons, in order:

First, access control. Qdrant filters on metadata as part of the search.
So I can tag every chunk with team and owner at ingestion time. Then the
query itself enforces "only return chunks this user can see."

Filtering after retrieval is a bad idea. Say you fetch top 10, then drop
the forbidden ones. Two problems. One, information leaks — the answer
changes based on documents you cannot see. Two, you can get empty results
if all top hits were restricted.

Second, it self-hosts in the company's cloud with an API key. Documents
and embeddings stay inside their boundary. For a security-sensitive setup,
this matters more than convenience.

Third, hybrid search. Pure vector search is bad at exact terms. Error
codes, product names, IDs. Combining BM25 keyword search with dense
vectors, then reranking, is what took my Critical AI retrieval precision
from about 70% to 92%.

Some security notes around any database I pick. The database alone does
not make the system safe:

- Encrypt data in transit and at rest.
- Give each service its own API key, with limited scope.
- Treat ingested documents as untrusted input. A poisoned document can
  contain instructions for the LLM. This is indirect prompt injection.
  Retrieved text should be treated as data, never as instructions.
- Log who retrieved what.
- When documents are deleted, re-embed and re-index. Deleted content
  should actually disappear from answers.

If the documents were fewer and the company already lived in Postgres, I
would honestly pick pgvector. I would spend the saved effort on the
controls above.

---

## Assignment 3 — A project I am proud of

**Critical AI — multi-agent medical imaging system:**
https://github.com/SmitBangare/Critical-AI-Capestone

Why it is hard, in three lines:

1. The agents have to agree with each other. An X-ray model, a sepsis
   risk model and a document retrieval agent can each be confident and
   still contradict one another. So I built confidence-based routing and
   human-in-the-loop checks. I could not just chain outputs together.
2. Retrieval quality decided everything. The LLM sounded fluent even when
   it retrieved the wrong medical documents. Getting precision from about
   70% to 92% with hybrid search and reranking mattered more than any
   prompt change.
3. In a medical setting, a wrong but confident answer is worse than no
   answer. So guardrails, citations to source documents, and knowing when
   to refuse or escalate — that was the real engineering problem. Not the
   models.

---

Thank you for reading this far. I am happy to walk through any of the code
or design choices in the technical interview. Including the parts I would
do differently now.

**Smit Bangare** · Mumbai · smitbangare@gmail.com ·
[github.com/SmitBangare](https://github.com/SmitBangare) ·
[linkedin.com/in/smit-bangare](https://linkedin.com/in/smit-bangare)
