"""Import job data from pasted Naukri API JSON (manual fallback)."""
import json
import re

from scraper.models import JobRecord
from scraper.parser import dedupe_jobs, parse_api_job


def split_json_documents(text: str) -> list[str]:
    """Split pasted text into one or more JSON document strings."""
    text = text.strip()
    if not text:
        return []

    try:
        json.loads(text)
        return [text]
    except json.JSONDecodeError:
        pass

    chunks = [part.strip() for part in re.split(r"\n\s*\n+", text) if part.strip()]
    if len(chunks) > 1:
        valid = []
        for chunk in chunks:
            try:
                json.loads(chunk)
                valid.append(chunk)
            except json.JSONDecodeError:
                continue
        if valid:
            return valid

    documents: list[str] = []
    decoder = json.JSONDecoder()
    idx = 0
    while idx < len(text):
        remaining = text[idx:].lstrip()
        if not remaining:
            break
        try:
            _, end = decoder.raw_decode(remaining)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON near position {idx}: {exc}") from exc
        documents.append(remaining[:end])
        idx += len(text[idx:]) - len(remaining) + end
    return documents


def parse_json_payloads(text: str) -> list[dict]:
    """Parse one or more Naukri API JSON blobs from pasted text."""
    payloads: list[dict] = []
    for doc in split_json_documents(text):
        data = json.loads(doc)
        if isinstance(data, dict):
            payloads.append(data)
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    payloads.append(item)
    return payloads


def extract_jobs_from_json(text: str) -> list[JobRecord]:
    """Extract and dedupe jobs from pasted Naukri search API response(s)."""
    payloads = parse_json_payloads(text)
    if not payloads:
        raise ValueError("No JSON data found. Paste Naukri API response from DevTools.")

    jobs: list[JobRecord] = []
    for payload in payloads:
        job_details = payload.get("jobDetails")
        if isinstance(job_details, list):
            for item in job_details:
                if isinstance(item, dict) and item.get("title"):
                    jobs.append(parse_api_job(item))
            continue
        if payload.get("title") and payload.get("jobId"):
            jobs.append(parse_api_job(payload))

    unique = dedupe_jobs(jobs)
    if not unique:
        raise ValueError(
            "No jobs found in JSON. Ensure each blob contains a 'jobDetails' array "
            "(copy from Network → jobapi/v3/search → Response)."
        )
    return unique
