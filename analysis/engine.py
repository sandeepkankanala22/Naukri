"""Analyze job postings and produce skill trend insights."""
from collections import Counter
from itertools import combinations
from typing import Any

from backend.config import LEARN_NEXT_N, TOP_COMBINATIONS, TOP_N
from analysis.extractor import extract_job_terms, parse_cities, parse_experience_bucket


def _top_list(counter: Counter, n: int) -> list[dict[str, Any]]:
    return [{"name": name, "count": count} for name, count in counter.most_common(n)]


def analyze_jobs(jobs: list[dict]) -> dict[str, Any]:
    """Run full analysis on a list of job dicts from the database."""
    if not jobs:
        return _empty_insights()

    skills_c: Counter = Counter()
    tools_c: Counter = Counter()
    frameworks_c: Counter = Counter()
    tech_c: Counter = Counter()
    cloud_c: Counter = Counter()
    companies_c: Counter = Counter()
    cities_c: Counter = Counter()
    exp_c: Counter = Counter()
    combo_c: Counter = Counter()
    all_terms_c: Counter = Counter()

    for job in jobs:
        cats = extract_job_terms(job)
        skills_c.update(cats["skill"])
        tools_c.update(cats["tool"])
        frameworks_c.update(cats["framework"])
        tech_c.update(cats["technology"])
        cloud_c.update(cats["cloud"])

        all_in_job = set()
        for cat_set in cats.values():
            all_in_job.update(cat_set)
            all_terms_c.update(cat_set)

        for a, b in combinations(sorted(all_in_job), 2):
            combo_c[f"{a} + {b}"] += 1

        company = (job.get("company") or "").strip()
        if company:
            companies_c[company] += 1

        for city in parse_cities(job.get("location") or ""):
            cities_c[city] += 1

        exp_c[parse_experience_bucket(job.get("experience") or "")] += 1

    what_to_learn = _build_learn_list(skills_c, tools_c, frameworks_c, tech_c, cloud_c)

    unique_skills = len(all_terms_c)

    return {
        "total_jobs": len(jobs),
        "unique_skills_count": unique_skills,
        "top_skills": _top_list(skills_c, TOP_N),
        "top_tools": _top_list(tools_c, TOP_N),
        "top_frameworks": _top_list(frameworks_c, TOP_N),
        "top_technologies": _top_list(tech_c, TOP_N),
        "top_cloud": _top_list(cloud_c, TOP_N),
        "top_companies": _top_list(companies_c, TOP_N),
        "top_cities": _top_list(cities_c, TOP_N),
        "experience_distribution": _top_list(exp_c, 10),
        "what_to_learn": what_to_learn,
        "skill_combinations": _top_list(combo_c, TOP_COMBINATIONS),
    }


def _build_learn_list(
    skills: Counter,
    tools: Counter,
    frameworks: Counter,
    tech: Counter,
    cloud: Counter,
) -> list[str]:
    """Prioritized learning list across all categories by demand frequency."""
    merged: Counter = Counter()
    for counter in (skills, tools, frameworks, tech, cloud):
        merged.update(counter)

    ordered: list[str] = []
    seen: set[str] = set()
    for name, _ in merged.most_common():
        key = name.lower()
        if key in seen:
            continue
        seen.add(key)
        ordered.append(name)
        if len(ordered) >= LEARN_NEXT_N:
            break
    return ordered


def _empty_insights() -> dict[str, Any]:
    return {
        "total_jobs": 0,
        "unique_skills_count": 0,
        "top_skills": [],
        "top_tools": [],
        "top_frameworks": [],
        "top_technologies": [],
        "top_cloud": [],
        "top_companies": [],
        "top_cities": [],
        "experience_distribution": [],
        "what_to_learn": [],
        "skill_combinations": [],
    }
