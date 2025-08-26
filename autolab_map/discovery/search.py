from __future__ import annotations
import httpx, orjson, urllib.parse
from typing import Iterable

QUERIES = [
  '"autonomous lab" materials OR chemistry',
  '"self-driving lab" OR "closed-loop lab"',
  '"materials acceleration platform" OR "automated synthesis"',
  '"robotic chemistry" high-throughput',
]

def iter_search_results(api_key: str | None, q: str) -> Iterable[dict]:
    if not api_key:
        raise RuntimeError("No search API key configured")
    # Bing example
    url = "https://api.bing.microsoft.com/v7.0/search"
    headers = {"Ocp-Apim-Subscription-Key": api_key}
    params = {"q": q, "count": 25, "responseFilter": "Webpages", "textDecorations": False}
    r = httpx.get(url, headers=headers, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    for item in data.get("webPages", {}).get("value", []):
        yield {"name": item["name"], "url": item["url"], "snippet": item.get("snippet","")}

def seed_candidates(api_key: str) -> list[str]:
    seen, urls = set(), []
    for q in QUERIES:
        for it in iter_search_results(api_key, q):
            u = it["url"]
            base = urllib.parse.urlsplit(u)._replace(query="", fragment="").geturl()
            if base not in seen:
                seen.add(base); urls.append(base)
    return urls