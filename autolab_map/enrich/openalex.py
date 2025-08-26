import httpx, time

BASE = "https://api.openalex.org"

def org_by_domain(domain: str) -> dict | None:
    # Try institutions that list this domain
    r = httpx.get(f"{BASE}/institutions", params={"filter": f"domain:{domain}", "per-page": 1}, timeout=30)
    if r.status_code != 200: return None
    items = r.json().get("results", [])
    return items[0] if items else None

def works_by_institution(inst_id: str, per_page=25) -> list[dict]:
    works = []
    cursor = "*"
    for _ in range(3):  # few pages for MVP
        r = httpx.get(f"{BASE}/works", params={"filter": f"institutions.id:{inst_id}", "per-page": per_page, "cursor": cursor}, timeout=60)
        r.raise_for_status()
        data = r.json()
        works.extend(data.get("results", []))
        cursor = data.get("meta", {}).get("next_cursor")
        if not cursor: break
        time.sleep(0.6)
    return works