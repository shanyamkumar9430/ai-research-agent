"""AI Research Agent — a small research assistant on the command line.

Give it a topic and it:
1. Fetches the summary from Wikipedia (free public API, no key needed).
2. Finds related topics with the Wikipedia search API.
3. Picks the key points out of the summary (simple extractive method).
4. Writes a structured report as a Markdown file in reports/.

No LLM is used here — the "agent" part is fetching, picking key
sentences, and writing the report for you.
"""

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SUMMARY_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/"
SEARCH_URL = "https://en.wikipedia.org/w/api.php"

# Words that are too common to tell us what a sentence is about.
STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "of", "in", "on", "at", "to", "for", "with", "by", "from", "and",
    "or", "as", "it", "its", "this", "that", "these", "those", "he",
    "she", "they", "we", "you", "his", "her", "their", "our", "not",
    "but", "also", "which", "who", "what", "when", "where", "how",
    "has", "have", "had", "do", "does", "did", "can", "could", "will",
    "would", "may", "might", "such", "than", "then", "into", "over",
}


def slugify(topic):
    """Turn a topic into a safe file name, e.g. 'Python (x)' -> 'python-x'."""
    slug = topic.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-") or "report"


def fetch_summary(topic):
    """Fetch the summary of a Wikipedia page.

    Returns a dict with title, summary text and url.
    Returns None if the page does not exist.
    """
    url = SUMMARY_URL + urllib.parse.quote(topic)
    request = urllib.request.Request(url, headers={"User-Agent": "AIResearchAgent/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise
    if data.get("type") == "disambiguation":
        return None
    return {
        "title": data.get("title", topic),
        "summary": data.get("extract", ""),
        "url": data.get("content_urls", {}).get("desktop", {}).get("page", ""),
    }


def fetch_related(topic, limit=5):
    """Find related Wikipedia page titles using the search API."""
    params = urllib.parse.urlencode({
        "action": "query",
        "list": "search",
        "srsearch": topic,
        "srlimit": limit + 1,
        "format": "json",
    })
    request = urllib.request.Request(
        SEARCH_URL + "?" + params, headers={"User-Agent": "AIResearchAgent/1.0"}
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        data = json.loads(response.read().decode("utf-8"))
    titles = []
    for item in data.get("query", {}).get("search", []):
        title = item.get("title", "")
        if title.lower() != topic.lower() and title not in titles:
            titles.append(title)
        if len(titles) >= limit:
            break
    return titles


def extract_key_points(text, n=5):
    """Pick the n most important sentences from a text.

    Simple extractive method: count how often each word appears
    (ignoring common words), score each sentence by the words in it,
    and return the top n sentences in their original order.
    """
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    if not sentences:
        return []
    words = re.findall(r"[a-z]+", text.lower())
    word_count = {}
    for word in words:
        if word not in STOPWORDS:
            word_count[word] = word_count.get(word, 0) + 1
    scored = []
    for index, sentence in enumerate(sentences):
        sentence_words = re.findall(r"[a-z]+", sentence.lower())
        score = sum(word_count.get(w, 0) for w in sentence_words)
        # Very long sentences should not win just by being long.
        score = score / max(len(sentence_words), 1)
        scored.append((score, index, sentence))
    scored.sort(key=lambda item: (-item[0], item[1]))
    top = scored[:n]
    top.sort(key=lambda item: item[1])
    return [sentence for _score, _index, sentence in top]


def build_report(topic, summary, related, key_points):
    """Build the Markdown text of the research report."""
    lines = [f"# Research Report: {summary['title']}", ""]
    lines.append(f"Source: {summary['url']}")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(summary["summary"])
    lines.append("")
    lines.append("## Key Points")
    lines.append("")
    for point in key_points:
        lines.append(f"- {point}")
    lines.append("")
    lines.append("## Related Topics")
    lines.append("")
    for title in related:
        link = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))
        lines.append(f"- [{title}]({link})")
    lines.append("")
    lines.append("## Note")
    lines.append("")
    lines.append(
        "This report was made from the Wikipedia summary of the topic. "
        "It is a starting point for research, not a finished answer — "
        "check the source page for the full article."
    )
    lines.append("")
    return "\n".join(lines)


def save_report(topic, markdown, output_dir="reports"):
    """Save the report as reports/<slug>.md and return the file path."""
    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (slugify(topic) + ".md")
    path.write_text(markdown, encoding="utf-8")
    return str(path)
