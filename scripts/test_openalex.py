import os
import requests
from dotenv import load_dotenv

load_dotenv()

response = requests.get(
    "https://api.openalex.org/works",
    params={
        "search": "Retrieval Augmented Generation",
        "per_page": 2,
        "api_key": os.environ["OPENALEX_API_KEY"]
    },
    timeout=30
)

response.raise_for_status()

for work in response.json()["results"]:
    print("Title:", work["display_name"])
    print("Year:", work["publication_year"])
    print("Citations:", work["cited_by_count"])
    print("DOI:", work["doi"])
    print()

print("SUCCESS: OpenAlex API is working.")