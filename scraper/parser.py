"""Parse Naukri API / DOM payloads into JobRecord objects."""
from scraper.models import JobRecord


def _first(*values: str | None) -> str:
    for value in values:
        if value and str(value).strip():
            return str(value).strip()
    return ""


def _experience_text(job: dict) -> str:
    text = _first(job.get("experienceText"), job.get("experience"))
    if text:
        return text
    placeholders = job.get("placeholders")
    if isinstance(placeholders, list):
        for item in placeholders:
            if isinstance(item, dict) and item.get("type") == "experience":
                return str(item.get("label", "")).strip()
    min_exp = job.get("minimumExperience", job.get("minExperience"))
    max_exp = job.get("maximumExperience", job.get("maxExperience"))
    if min_exp is not None and max_exp is not None:
        return f"{min_exp}-{max_exp} Yrs"
    if min_exp is not None:
        return f"{min_exp}+ Yrs"
    return ""


def _location_text(job: dict) -> str:
    location = job.get("location")
    if location and str(location).strip():
        return str(location).strip()
    placeholders = job.get("placeholders")
    if isinstance(placeholders, list):
        for item in placeholders:
            if isinstance(item, dict) and item.get("type") == "location":
                return str(item.get("label", "")).strip()
    if isinstance(placeholders, str):
        return placeholders.strip()
    return ""


def _skills_text(job: dict) -> str:
    skills = (
        job.get("tagsAndSkills")
        or job.get("skills")
        or job.get("keywords")
        or job.get("keySkills")
        or ""
    )
    if isinstance(skills, list):
        return ", ".join(str(s) for s in skills if s)
    return str(skills).strip()


def _posted_date(job: dict) -> str:
    return _first(
        job.get("createdDate"),
        job.get("postedOn"),
        job.get("jobAge"),
        job.get("footerPlaceholderLabel"),
    )


def _job_url(job: dict) -> str:
    url = _first(job.get("portalUrl"), job.get("jobUrl"), job.get("jdURL"))
    if url:
        if url.startswith("/"):
            return f"https://www.naukri.com{url}"
        return url
    job_id = job.get("jobId")
    if job_id:
        return f"https://www.naukri.com/job-listings-{job_id}"
    return ""


def parse_api_job(job: dict) -> JobRecord:
    """Map a Naukri jobapi jobDetails item to JobRecord."""
    return JobRecord(
        title=_first(job.get("title")),
        company=_first(job.get("companyName"), job.get("company")),
        experience=_experience_text(job),
        location=_location_text(job),
        key_skills=_skills_text(job),
        description=_first(job.get("jobDescription"), job.get("description")),
        posted_date=_posted_date(job),
        job_url=_job_url(job),
        job_id=str(job.get("jobId") or ""),
    )


def dedupe_jobs(jobs: list[JobRecord]) -> list[JobRecord]:
    """Remove duplicate listings by job_id or title+company."""
    seen: set[str] = set()
    unique: list[JobRecord] = []
    for job in jobs:
        key = job.job_id or f"{job.title}|{job.company}".lower()
        if key in seen:
            continue
        seen.add(key)
        unique.append(job)
    return unique
