"""Command line for the AI Research Agent.

Usage:
    python main.py "Artificial Intelligence"
    python main.py "Python (programming language)" --output reports/
"""

import argparse
import sys

from research_agent import (
    build_report,
    extract_key_points,
    fetch_related,
    fetch_summary,
    save_report,
)


def main():
    parser = argparse.ArgumentParser(description="AI Research Agent — research a topic from Wikipedia")
    parser.add_argument("topic", help="Topic to research, e.g. 'Artificial Intelligence'")
    parser.add_argument("--output", default="reports", help="Folder to save the report in (default: reports)")
    args = parser.parse_args()

    print(f"Researching: {args.topic}")
    print("Fetching summary from Wikipedia...")
    summary = fetch_summary(args.topic)
    if summary is None or not summary["summary"]:
        print(f"Sorry — I could not find a Wikipedia page for '{args.topic}'.")
        print("Check the spelling, or try a more common name for the topic.")
        sys.exit(1)

    print("Finding related topics...")
    related = fetch_related(args.topic)
    key_points = extract_key_points(summary["summary"], n=5)

    report = build_report(args.topic, summary, related, key_points)
    path = save_report(args.topic, report, output_dir=args.output)

    print()
    print(summary["summary"][:500])
    print()
    print(f"Report saved to: {path}")


if __name__ == "__main__":
    main()
