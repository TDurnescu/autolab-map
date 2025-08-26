import httpx, hashlib
from bs4 import BeautifulSoup
from readability import Document

def fetch_clean(url: str, user_agent: str) -> dict:
    headers = {"User-Agent": user_agent}
    r = httpx.get(url, headers=headers, timeout=45, follow_redirects=True)
    r.raise_for_status()
    html = r.text
    doc = Document(html)
    content_html = doc.summary(html_partial=True)
    soup = BeautifulSoup(content_html, "html.parser")
    text = " ".join(soup.stripped_strings)
    return {
        "status": r.status_code,
        "final_url": str(r.url),
        "hash": hashlib.sha256(html.encode()).hexdigest(),
        "title": doc.short_title(),
        "text": text[:200000],  # cap
    }