import requests
import xml.etree.ElementTree as ET


def search_papers(query: str):
    url = "https://export.arxiv.org/api/query"
    params = {
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": 10,
    }

    response = requests.get(url, params=params, timeout=(8,20))
    response.raise_for_status()

    root = ET.fromstring(response.content)

    namespace = {
        "atom": "http://www.w3.org/2005/Atom"
    }
    papers = []

    for entry in root.findall("atom:entry", namespace):

        title = entry.find("atom:title", namespace).text.strip()

        abstract = entry.find("atom:summary", namespace).text.strip()

        published = entry.find("atom:published", namespace).text.strip()

        paper_id = entry.find("atom:id", namespace).text.strip()

        authors = []

        for author in entry.findall("atom:author", namespace):
            name = author.find("atom:name", namespace).text.strip()
            authors.append(name)

        pdf_url = None

        for link in entry.findall("atom:link", namespace):
            if link.attrib.get("title") == "pdf":
                pdf_url = link.attrib.get("href")
                break

        papers.append({
            "arxiv_id": paper_id,
            "title": title,
            "authors": authors,
            "abstract": abstract,
            "published": published,
            "paper_url": paper_id,
            "pdf_url": pdf_url
        })

    return papers