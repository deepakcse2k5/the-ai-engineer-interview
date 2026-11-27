# The AI Engineer Interview: companion code

Code for the book **The AI Engineer Interview: System design, evaluation and judgment questions
for LLM and agent roles, with worked answers** by Deepak Mishra.

Every listing in the book is here, unchanged, with tests. The examples use Kestrel, the
fictional home-goods retailer that runs through the book.

> **Illustrative data only.** Nothing here calls a real model. Model calls are passed in as
> functions, so the tests use fakes, and the sample evaluation files in `chapter_11/data` are
> made-up replies with the same counts as the chapter. Replace them with your own system's
> output to score it.

## Setup

Python 3.11 or later.

```bash
git clone https://github.com/deepakcse2k5/the-ai-engineer-interview.git
cd the-ai-engineer-interview
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest -q                        # 11 tests should pass
```

## Contents

| Chapter | Folder | What it shows |
|---|---|---|
| 4. Prompting and structured output | `chapter_04/extract.py` | Ask for JSON, validate it with a schema, retry once with the error, else hand off |
| 11. The take-home project | `chapter_11/run_eval.py` | Score a small labelled set and print pass rates with Wilson intervals |
| 12. Coding rounds for AI roles | `chapter_12/split.py` | Clean, deduplicate and split data by customer without leakage |
| | `chapter_12/concurrent_calls.py` | Bounded concurrency, timeouts, and capped, jittered retries |
| | `chapter_12/parse.py` | Parse untrusted model output and reject invented sources |
| | `chapter_12/fusion.py` | Reciprocal rank fusion for hybrid search |

Each folder has a `test_*.py` file. The Chapter 12 tests are the ones discussed in 12.4:
fakes for your own code, no network and no API key.

## Run the Chapter 11 example

```bash
python chapter_11/make_sample.py
python chapter_11/run_eval.py chapter_11/data/questions.jsonl chapter_11/data/replies_run1.jsonl
```

Output:

```
answerable     38/45    84%  (95% CI 71% to 92%)
unanswerable   12/15    80%  (95% CI 55% to 93%)
```

## Practising with it

The book's advice for coding rounds applies here: read a file once, close it, and write it again
from memory against a timer, then run the tests on your version. The exercises at the end of
Chapter 12 extend these files (reporting dropped rows, restartable batches, weighted fusion).

## License

MIT. See `LICENSE`.
