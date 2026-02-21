# app.py

from collections import Counter
from shiny import App, reactive, render, ui

from helper import (
    wiki_search_best_title,
    title_to_url,
    extract_title_and_body,
    tokenize,
)

STOPWORDS = {
    "the", "and", "to", "of", "in", "is", "it", "for", "on", "that", "this", "with", "as", "are",
    "was", "were", "be", "by", "or", "an", "at", "from", "not", "but", "we", "you", "they", "their",
    "our", "your", "i", "me", "my", "mine", "us", "them", "he", "she", "his", "her", "its", "who",
    "what", "when", "where", "why", "how", "can", "could", "should", "would", "will", "just", "than",
    "then", "so", "if", "no", "yes", "do", "does", "did", "have", "has", "had", "been", "being",
    "into", "about", "over", "under", "up", "down", "out", "more", "most", "some", "any", "all",
    "each", "other", "also", "there", "here", "because", "while", "these", "those", "such", "may",
    "might", "must", "shall", "via", "per",
}


def format_top_words(counter: Counter, top_n: int = 20) -> str:
    items = counter.most_common(top_n)
    if not items:
        return "No words yet."

    max_count = items[0][1] if items else 1
    lines = []
    for w, c in items:
        bar_len = int((c / max_count) * 30) if max_count else 0
        bar = "█" * max(1, bar_len)
        lines.append(f"{w:<18} {c:>6}  {bar}")
    return "\n".join(lines)


app_ui = ui.page_fluid(
    ui.h2("A1 — Scrape Wikipedia Main Body + Visualize"),
    ui.p("Type a topic (e.g., rabbit, sink). The app finds the Wikipedia article, scrapes the main body paragraphs, shows the scraped text, and summarizes the top words."),
    ui.div(
        ui.input_text("query", "Topic", placeholder="rabbit"),
        ui.input_action_button("start", "Scrape", class_="btn-primary"),
        style="display:flex; gap:12px; align-items:end;",
    ),
    ui.hr(),
    ui.h4("Status"),
    ui.output_text("status"),
    ui.hr(),
    ui.h4("Page title"),
    ui.output_text("page_title"),
    ui.hr(),
    ui.h4("Scraped main body (first paragraphs)"),
    ui.output_text_verbatim("body"),
    ui.hr(),
    ui.h4("Top 20 words (from scraped body)"),
    ui.output_text_verbatim("top_words"),
)


def server(input, output, session):
    status_val = reactive.Value("Idle.")
    title_val = reactive.Value("")
    body_val = reactive.Value("")
    counter_val = reactive.Value(Counter())

    @output
    @render.text
    def status():
        return status_val.get()

    @output
    @render.text
    def page_title():
        t = title_val.get().strip()
        return t if t else "(none yet)"

    @output
    @render.text
    def body():
        b = body_val.get()
        return b if b else "No scraped text yet."

    @output
    @render.text
    def top_words():
        return format_top_words(counter_val.get(), top_n=20)

    @reactive.effect
    @reactive.event(input.start)
    def _start():
        q = input.query().strip()
        if not q:
            status_val.set("Type a topic first.")
            return

        status_val.set("Searching Wikipedia…")
        title = None
        try:
            title = wiki_search_best_title(q)
        except Exception as e:
            status_val.set(f"Search failed: {e}")
            return

        if not title:
            status_val.set("No Wikipedia result found for that topic.")
            return

        url = title_to_url(title)

        status_val.set("Fetching + scraping main body…")
        try:
            page_title, body_text, _soup = extract_title_and_body(url, max_paragraphs=12)
        except Exception as e:
            status_val.set(f"Scrape failed: {e}")
            return

        title_val.set(page_title)
        body_val.set(body_text)

        toks = tokenize(body_text)
        toks = [t.strip("'").lower() for t in toks]
        toks = [t for t in toks if t and t not in STOPWORDS and len(t) >= 3]

        counter_val.set(Counter(toks))
        status_val.set(f"Scraped: {page_title}  |  tokens: {len(toks)}")


app = App(app_ui, server)

