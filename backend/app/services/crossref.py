import re
import requests

BASE_URL = "https://api.crossref.org/works"


def _strip_tags(text: str) -> str:
    """CrossRef abstracts sometimes come wrapped in JATS XML tags."""
    return re.sub(r"<[^<]+?>", "", text or "").strip()


def search_papers(query: str, limit: int = 10):
    """CrossRef indexes DOI-registered scholarly works across journals/publishers.
    Fully free, no key needed. Good complement to arXiv (preprints) and
    Semantic Scholar (CS-heavy) since it's publisher-sourced."""
    params = {
        "query": query,
        "rows": limit,
    }
    response = requests.get(BASE_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    papers = []
    for item in data.get("message", {}).get("items", []):
        title_list = item.get("title") or []
        title = title_list[0] if title_list else ""

        authors = []
        for a in item.get("author", []) or []:
            name = " ".join(filter(None, [a.get("given"), a.get("family")]))
            if name:
                authors.append(name)

        abstract = _strip_tags(item.get("abstract", ""))

        date_parts = (
            (item.get("published-print") or {}).get("date-parts")
            or (item.get("published-online") or {}).get("date-parts")
            or (item.get("created") or {}).get("date-parts")
        )
        published = ""
        if date_parts and date_parts[0]:
            published = "-".join(str(p) for p in date_parts[0])

        papers.append({
            "id": item.get("DOI", ""),
            "source": "crossref",
            "title": title,
            "authors": authors,
            "abstract": abstract,
            "published": published,
            "paper_url": item.get("URL", ""),
            "pdf_url": None,
        })
    return papers