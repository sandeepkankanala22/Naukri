"""Extract and normalize skills from job posting text."""
import re
from html import unescape

from analysis.taxonomy import ALIASES, ALL_KNOWN, CATEGORY_MAP


def _clean_html(text: str) -> str:
    text = unescape(text or "")
    text = re.sub(r"<br\s*/?>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _canonical(name: str) -> str:
    key = name.strip().lower()
    return ALIASES.get(key, name.strip())


def _split_tokens(text: str) -> list[str]:
    parts = re.split(r"[,;/|•\n]+", text)
    return [p.strip() for p in parts if p.strip() and len(p.strip()) > 1]


def _match_phrases(text: str) -> set[str]:
    """Find known taxonomy terms in free text (longest phrases first)."""
    lowered = text.lower()
    found: set[str] = set()
    for phrase in ALL_KNOWN:
        pattern = re.compile(r"\b" + re.escape(phrase.lower()) + r"\b")
        if pattern.search(lowered):
            found.add(_canonical(phrase))
    return found


def extract_job_terms(job: dict) -> dict[str, set[str]]:
    """Return categorized terms found in a single job record."""
    text_parts = [
        job.get("key_skills") or "",
        job.get("title") or "",
        _clean_html(job.get("description") or ""),
    ]
    combined = " ".join(text_parts)

    categories: dict[str, set[str]] = {
        "skill": set(),
        "tool": set(),
        "framework": set(),
        "technology": set(),
        "cloud": set(),
    }

    for token in _split_tokens(job.get("key_skills") or ""):
        canon = _canonical(token)
        cat = CATEGORY_MAP.get(canon.lower(), "skill")
        categories[cat].add(canon)

    for term in _match_phrases(combined):
        cat = CATEGORY_MAP.get(term.lower(), "skill")
        categories[cat].add(term)

    return categories


def parse_experience_bucket(experience: str) -> str:
    """Map experience text to a distribution bucket."""
    if not experience:
        return "Not specified"
    text = experience.strip().lower()
    if "fresher" in text or text.startswith("0"):
        return "0-2 Yrs"
    nums = [int(n) for n in re.findall(r"\d+", text)]
    if not nums:
        return experience.strip() or "Not specified"
    low = nums[0]
    if low <= 2:
        return "0-2 Yrs"
    if low <= 5:
        return "3-5 Yrs"
    if low <= 8:
        return "6-8 Yrs"
    if low <= 12:
        return "9-12 Yrs"
    return "12+ Yrs"


def parse_cities(location: str) -> list[str]:
    """Extract city names from location strings."""
    if not location:
        return []
    loc = location.strip()
    loc = re.sub(r"^(hybrid|remote|work from office|wfo)\s*[-–]\s*", "", loc, flags=re.I)
    cities = []
    for part in re.split(r"[,/|]", loc):
        city = part.strip()
        city = re.sub(r"^(hybrid|remote)\s*[-–]\s*", "", city, flags=re.I).strip()
        if city and len(city) > 2 and city.lower() not in {"india", "not specified"}:
            cities.append(city)
    return cities or ([loc] if loc else [])
