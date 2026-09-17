import os
import time
import requests

BASE_URL = "https://api.semanticscholar.org/graph/v1/paper/search"

# Optional: get a free key at https://www.semanticscholar.org/product/api
# and set it as an environment variable — removes almost all rate limiting.
API_KEY = os.environ.get("S2_API_KEY")


def _fetch(query: str, limit: int, headers: dict):
    params = {
        "query": query,
        "limit": limit,
        "fields": "title,abstract,authors,year,externalIds,openAccessPdf,url",
    }
    response = requests.get(BASE_URL, params=params, headers=headers, timeout=15)
    if response.status_code == 429:
        raise requests.exceptions.HTTPError(f"429 Client Error: Too Many Requests for url: {response.url}")
    response.raise_for_status()
    return response.json()


def _to_paper(item: dict) -> dict:
    authors = [a.get("name") for a in item.get("authors", []) if a.get("name")]
    pdf_url = None
    oa = item.get("openAccessPdf")
    if oa:
        pdf_url = oa.get("url")
    return {
        "id": item.get("paperId", ""),
        "source": "semantic_scholar",
        "title": item.get("title") or "",
        "authors": authors,
        "abstract": item.get("abstract") or "",
        "published": str(item.get("year") or ""),
        "paper_url": item.get("url") or "",
        "pdf_url": pdf_url,
    }


def search_papers(query: str, limit: int = 20, max_retries: int = 1, min_with_abstract: int = 10):
    """Semantic Scholar's public Graph API. Without an API key you're on a
    shared, aggressively rate-limited tier (429s are common) — retries once
    with a short backoff before giving up.

    A lot of Semantic Scholar results have no abstract, so this over-fetches
    (requests more than `limit`) and keeps only papers WITH an abstract,
    aiming for at least `min_with_abstract` usable results rather than
    however many happen to survive filtering from a plain top-N fetch.

    Important: size escalation (20 -> 40 -> 100) only kicks in when a
    request SUCCEEDS but doesn't return enough abstracts. If a request
    fails outright (429, timeout), we stop immediately instead of trying
    bigger sizes — a rate limit isn't fixed by asking for more results,
    it just multiplies wasted time for the same failure.
    """
    headers = {"x-api-key": API_KEY} if API_KEY else {}

    fetch_sizes = [limit, min(limit * 2, 100), 100]

    collected = []
    seen_ids = set()

    for fetch_limit in fetch_sizes:
        data = None
        error = None
        for attempt in range(max_retries + 1):
            try:
                data = _fetch(query, fetch_limit, headers)
                break
            except requests.exceptions.RequestException as e:
                error = e
                if attempt < max_retries:
                    time.sleep(1.0)  # one short retry, not an escalating chain

        if data is None:
            # this request failed even after its retry — stop here rather
            # than trying larger sizes, which would hit the same rate limit
            if not collected:
                raise error
            break

        for item in data.get("data", []):
            paper = _to_paper(item)
            if paper["id"] in seen_ids:
                continue
            seen_ids.add(paper["id"])
            if paper["abstract"].strip():
                collected.append(paper)

        if len(collected) >= min_with_abstract:
            break

    return collected