"""Scraper data models."""
from dataclasses import asdict, dataclass


@dataclass
class JobRecord:
    title: str = ""
    company: str = ""
    experience: str = ""
    location: str = ""
    key_skills: str = ""
    description: str = ""
    posted_date: str = ""
    job_url: str = ""
    job_id: str = ""

    def to_dict(self) -> dict:
        return asdict(self)
