import re
import html
import requests

from backend.logging_config import get_logger

logger = get_logger(__name__)

CROSSREF_API = "https://api.crossref.org/works"


def clean_abstract(value):
    if not value:
        return ""

    value = re.sub(r"<[^>]+>", " ", value)
    value = html.unescape(value)
    return " ".join(value.split())


def crossref_search(query, rows=3):
    """
    Search Crossref scholarly publication metadata.
    Returns normalized results compatible with PolicyLens evidence records.
    """

    try:
        response = requests.get(
            CROSSREF_API,
            params={
                "query.bibliographic": query,
                "rows": min(max(int(rows), 1), 5),
                "select": (
                    "DOI,title,publisher,published,URL,"
                    "type,abstract"
                )
            },
            headers={
                "User-Agent": "PolicyLensAI/1.1"
            },
            timeout=20
        )

        response.raise_for_status()

        items = response.json().get(
            "message", {}
        ).get("items", [])

        results = []

        for item in items:
            titles = item.get("title") or []
            title = titles[0] if titles else "Untitled publication"

            date_parts = (
                item.get("published", {})
                .get("date-parts", [[]])
            )

            published_date = ""

            if date_parts and date_parts[0]:
                published_date = "-".join(
                    str(part) for part in date_parts[0]
                )

            doi = item.get("DOI", "")
            url = item.get("URL", "")

            if not url and doi:
                url = f"https://doi.org/{doi}"

            results.append({
                "title": title,
                "url": url,
                "content": clean_abstract(
                    item.get("abstract", "")
                ),
                "published_date": published_date,
                "relevance_score": None,
                "source_domain": "api.crossref.org",
                "provider": "Crossref",
                "doi": doi,
                "publisher": item.get("publisher", ""),
                "publication_type": item.get("type", "")
            })

        logger.info(
            "Crossref search completed: query=%s results=%s",
            query,
            len(results)
        )

        return results

    except requests.RequestException:
        logger.exception("Crossref API request failed")
        return []

    except Exception:
        logger.exception("Crossref result processing failed")
        return []
