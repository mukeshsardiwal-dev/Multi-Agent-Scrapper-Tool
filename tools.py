# file: /Users/mukeshsardiwal/Desktop/Learning-AI-Agents/Multi-Agent-Research-Pipeline/tools.py

from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


@tool
def web_search(query: str) -> str:
    """Search the web for recent and reliable information on a topic. Returns titles, URLs and snippets."""
    results = tavily.search(query=query, max_results=5)
    out = []

    for r in results["results"]:
        out.append(f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n")

    return "\n---\n".join(out)


@tool
def scrape_url(url: str) -> str:
    """Scrape the content of a URL and return the text. Useful for extracting information from web pages."""
    try:
        response = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
            tag.decompose()

        return soup.get_text()
    except Exception as e:
        return f"Error scraping URL: {str(e)}"


if __name__ == "__main__":
    # Manual smoke tests only when running this file directly
    print(web_search.invoke("What is LangChain?")[:1000])
    print(scrape_url.invoke("https://en.wikipedia.org/wiki/Artificial_intelligence")[:1000])