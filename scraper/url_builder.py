"""Build Naukri search URLs from keywords."""
import re

from backend.config import NAUKRI_BASE_URL


def slugify_keyword(keyword: str) -> str:
    """Convert keyword to Naukri SEO slug, e.g. 'Data Analyst' -> 'data-analyst'."""
    slug = keyword.strip().lower()
    slug = re.sub(r"[^a-z0-9\s\-+]", "", slug)
    slug = re.sub(r"\s+", "-", slug)
    slug = re.sub(r"-+", "-", slug).strip("-")
    return slug or "jobs"


def build_search_url(keyword: str, page: int = 1) -> str:
    """Build Naukri listing URL for a keyword and page number."""
    slug = slugify_keyword(keyword)
    if page <= 1:
        return f"{NAUKRI_BASE_URL}/{slug}-jobs"
    return f"{NAUKRI_BASE_URL}/{slug}-jobs-{page}"


def build_api_params(keyword: str, page: int = 1, results: int = 20) -> dict[str, str]:
    """Build query params for Naukri jobapi search."""
    slug = slugify_keyword(keyword)
    seo_key = f"{slug}-jobs" if page <= 1 else f"{slug}-jobs-{page}"
    return {
        "noOfResults": str(results),
        "pageNo": str(page),
        "urlType": "search_by_keyword",
        "searchType": "adv",
        "keyword": keyword.strip(),
        "k": keyword.strip(),
        "seoKey": seo_key,
        "src": "jobsearchDesk",
        "latLong": "",
    }
