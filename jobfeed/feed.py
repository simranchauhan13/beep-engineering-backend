"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from pathlib import Path

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path=None):
    """Load the bundled jobs file, or a caller-supplied JSON path."""
    if path is None:
        path = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Return a consistently-cased city name, applying known aliases."""
    if city is None:
        return None
    cleaned = " ".join(str(city).strip().split())
    if not cleaned:
        return ""
    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if experience is None:
        return None
    e = str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove duplicate posts (same company + title + city), ignoring case."""
    seen, out = set(), []
    for job in jobs:
        key = (
            " ".join(str(job.get("company", "")).split()).casefold(),
            " ".join(str(job.get("title", "")).split()).casefold(),
            (normalize_city(job.get("city", "")) or "").casefold(),
        )
        # URL is deliberately not part of identity: the documented identity
        # is company + title + city, so tracking parameters cannot split a post.
        if key not in seen:
            seen.add(key)
            out.append(job)
    return out


def fresher_feed(jobs):
    return [dict(job, city=normalize_city(job.get("city", "")))
            for job in dedupe(jobs) if is_fresher(job)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and title substring, newest posts first."""
    results = fresher_feed(jobs) if fresher_only else [
        dict(job, city=normalize_city(job.get("city", ""))) for job in dedupe(jobs)
    ]

    if city is not None and str(city).strip():
        wanted_city = normalize_city(city).casefold()
        results = [job for job in results
                   if normalize_city(job.get("city", "")).casefold() == wanted_city]

    if role_contains is not None and str(role_contains).strip():
        needle = " ".join(str(role_contains).split()).casefold()
        results = [
            job for job in results
            if needle in " ".join(str(job.get("title", "")).split()).casefold()
        ]

    # ISO YYYY-MM-DD dates sort chronologically as strings. Missing dates
    # are kept at the end; stable sorting preserves their original order.
    results.sort(key=lambda job: str(job.get("posted_on") or ""), reverse=True)
    return results
