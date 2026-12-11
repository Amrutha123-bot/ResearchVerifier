import os
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

client = TavilyClient(
    api_key=os.environ["TAVILY_API_KEY"]
)

response = client.search(
    query="SRM University AP campus",
    search_depth="basic",
    max_results=2
)

for result in response["results"]:
    print("Title:", result["title"])
    print("URL:", result["url"])
    print()

print("SUCCESS: Tavily API is working.")