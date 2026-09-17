import requests

BASE_URL = "https://api.openalex.org/works"


def _reconstruct_abstract(inverted_index: dict) -> str:
    """OpenAlex doesn't return plain abstract text — it returns an
    'inverted index' of {word: [positions]} for copyright reasons.
    Rebuild the original sentence order from it."""
    if not inverted_index:
        return ""

    position_map = {}
    for word, positions in inverted_index.items():
        for pos in positions:
            position_map[pos] = word

    if not position_map:
        return ""

    ordered_words = [position_map[i] for i in sorted(position_map.keys())]
    return " ".join(ordered_words)


def search_papers(query: str, limit: int = 15, max_results: int = 15):
    """OpenAlex: free, no API key required, very generous rate limits —
    a much more reliable second source than Semantic Scholar's no-key tier.
    Covers published/peer-reviewed works across every field, not just CS."""
    params = {
        "search": query,
        "per-page": min(limit, 25),
        "mailto": "researchlens.project@example.com",  # polite pool: faster, more reliable responses
    }
    response = requests.get(BASE_URL, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()

    papers = []
    for item in data.get("results", []):
        title = item.get("title") or item.get("display_name") or ""

        authors = []
        for authorship in item.get("authorships", []):
            name = (authorship.get("author") or {}).get("display_name")
            if name:
                authors.append(name)

        abstract = _reconstruct_abstract(item.get("abstract_inverted_index"))

        if not abstract.strip():
            continue  # skip anything without a usable abstract, same rule as other sources

        paper_url = item.get("doi") or item.get("id") or ""

        pdf_url = None
        oa = item.get("open_access") or {}
        if oa.get("oa_url"):
            pdf_url = oa["oa_url"]

        papers.append({
            "id": item.get("id", ""),
            "source": "openalex",
            "title": title,
            "authors": authors,
            "abstract": abstract,
            "published": str(item.get("publication_year") or ""),
            "paper_url": paper_url,
            "pdf_url": pdf_url,
        })

        if len(papers) >= max_results:
            break

    return papers