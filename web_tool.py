import os
from dotenv import load_dotenv
from exa_py import Exa
from urllib.parse import urlparse
load_dotenv()
MAX_RESULTS = 3  # 3 links are enough
# sites I trust more : FAO, EPPO (plant health), european union, tunisian state sites
OFFICIAL = ["fao.org", "eppo.int", "europa.eu", "gov.tn", "nat.tn"]
def trust_level(url):
    site = urlparse(url).netloc  # only the name of the site
    return "official" if any(site == d or site.endswith("." + d) for d in OFFICIAL) else "other"
def web_search(query):
    try:
        exa = Exa(api_key=os.getenv("EXA_API_KEY"))  # key from .env
        # short texts, groq accepts only 8000 tokens per minute
        response = exa.search(query, num_results=MAX_RESULTS, contents={"text": {"max_characters": 600}})
    except Exception as e:
        # no key, no internet or limit reached : the agent must know it
        return {"status": "error", "error": f"Web search failed: {type(e).__name__}"}
    results = []
    for r in response.results:
        results.append({
            "source": r.url,
            "title": r.title,
            "date": (r.published_date or "unknown")[:10],  # to know if the information is recent
            "trust": trust_level(r.url),
            "text": r.text
        })
    return {"status": "ok" if results else "empty", "results": results}
if __name__ == "__main__":
    answer = web_search("Tunisia date exports 2025/2026 season tonnes")
    print("status :", answer["status"], answer.get("error", ""))
    for r in answer.get("results", []):
        print("\n", r["title"], "\n", r["source"], "|", r["date"], "|", r["trust"], "\n", r["text"][:200])