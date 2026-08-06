from langchain_core.tools import tool

from web_part2.scraper_summarizer import scrape_and_summarize


@tool
def web_search_summary(url: str):
    """
    Scrape a webpage URL and return a concise summary.

    Use this tool only when the user provides a URL or asks to summarize
    external web page content.
    """

    result = scrape_and_summarize(url)

    return (
        f"URL: {result.url}\n"
        f"Title: {result.title or 'Unknown'}\n"
        f"Source word count: {result.source_word_count}\n"
        f"Fallback used: {result.fallback_used}\n"
        f"Error: {result.error or 'None'}\n\n"
        f"Summary:\n{result.summary}"
    )
