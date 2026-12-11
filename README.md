# AI Research Agent

A small command-line research assistant. Give it a topic and it fetches the
summary from Wikipedia, finds related topics, picks out the key points, and
writes a structured research report as a Markdown file.

## How it works

1. **Fetch** — the Wikipedia REST API gives the summary of the topic
   (`fetch_summary`), and the search API finds related page titles
   (`fetch_related`). No API key is needed, and only the Python standard
   library is used (`urllib`).
2. **Key points** — a simple extractive method (`extract_key_points`):
   count how often each word appears (ignoring common words), score each
   sentence by the words in it, and keep the top 5 in their original order.
3. **Report** — `build_report` turns the summary, key points and related
   topics into Markdown, and `save_report` writes it to `reports/<topic>.md`.

No LLM is used — the "agent" part is fetching, picking key sentences, and
writing the report for you.

## How to run

```bash
python main.py "Artificial Intelligence"
```

Example output:

```text
Researching: Artificial Intelligence
Fetching summary from Wikipedia...
Finding related topics...

Artificial intelligence (AI) is the capability of computational systems
to perform tasks typically associated with human intelligence...

Report saved to: reports/artificial-intelligence.md
```

The report is saved in `reports/` and looks like this:

```markdown
# Research Report: Artificial Intelligence

Source: https://en.wikipedia.org/wiki/Artificial_intelligence

## Summary
...

## Key Points
- ...

## Related Topics
- [Machine learning](...)
```

## How to run the tests

```bash
python -m unittest test_research_agent.py -v
```

## Honest limits

- **Wikipedia only** — if Wikipedia has no page for a topic, there is no
  report. The quality of the report depends on the Wikipedia article.
- **Needs internet** — the fetch calls Wikipedia, so it does not work offline.
- **Not a real LLM agent** — the key points are picked by word frequency,
  not by understanding. Sometimes the "key" sentence is not the most
  important one.
- **Short reports** — only the summary is used, not the full article.

## What I learned

- How to call a public REST API with `urllib` — no key, no extra package.
- How extractive summarisation works: score sentences, keep the best ones.
- Why an agent is more than one step: fetch, then process, then write.
