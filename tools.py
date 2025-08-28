import re
import dotenv
from crewai.tools import tool
from firecrawl import FirecrawlApp, ScrapeOptions


@tool
def web_search_tool(query: str, country: str = "kr") -> str:
    """
    web search tool
    input arguments:
        query: str (required)
        country: str = "kr" (default: "kr")
    returns:
        a list of search results with the website content in markdown format
    description:
        search the job search website for the query and return the results
    """
    app = FirecrawlApp(
        api_key=dotenv.get_key(
            dotenv_path=".env",
            key_to_get="FIRECRAWL_API_KEY",
        )
    )
    result = app.search(
        query=query,
        limit=3,
        scrape_options=ScrapeOptions(
            formats=["markdown"],
        ),
        country=country,
    )

    if not result.success:
        return "Error using tool"

    cleaned_results = []

    for data in result.data:
        title = data.get("title")
        url = data.get("url")
        markdown = data.get("markdown")
        cleaned_markdown = re.sub(r"\\+|\n+", "", markdown).strip()
        cleaned_markdown = re.sub(
            r"\[[^\]]+\]\([^\)]+\)|https?://[^\s]+", "", cleaned_markdown
        )
        cleaned_result = {
            "title": title,
            "url": url,
            "markdown": cleaned_markdown,
        }

        cleaned_results.append(cleaned_result)

    return cleaned_results
