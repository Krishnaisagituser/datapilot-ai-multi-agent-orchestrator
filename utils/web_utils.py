from tavily import TavilyClient
from dotenv import load_dotenv
import os

load_dotenv()

tavily_api_key = os.getenv("TAVILY_API_KEY")
 

def fetch_web_content(query: str) -> str:
    """Fetches web content based on the query using Tavily API."""
    web_search = TavilyClient(api_key=tavily_api_key)
    result = web_search.search(query)
    return str(result['results'])


if __name__ == "__main__":
    query = "latest news on AI"
    content = fetch_web_content(query)
    print(content)