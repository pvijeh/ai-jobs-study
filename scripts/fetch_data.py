#!/usr/bin/env python3
"""Download the five public labor datasets used in the AI jobs write-up."""

import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
REVELIO_DIR = os.path.join(DATA_DIR, "revelio")

SOURCES = {
    "indeed_aggregate_us.csv": (
        "https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/"
        "master/US/aggregate_job_postings_US.csv"
    ),
    "indeed_sectors_us.csv": (
        "https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/"
        "master/US/job_postings_by_sector_US.csv"
    ),
    "nyfed_unemployment.csv": (
        "https://www.newyorkfed.org/medialibrary/research/interactives/data/"
        "college-labor-market/college-labor-unemployment-data.csv"
    ),
    "ai_layoffs_register.csv": "https://ailayoffs.org/api/register.csv",
    "anthropic_job_exposure_2026_12.csv": (
        "https://huggingface.co/datasets/Anthropic/EconomicIndex/resolve/main/"
        "labor_market_impacts/2026_12/job_exposure.csv"
    ),
}

REVELIO_BASE = (
    "https://raw.githubusercontent.com/revelio-labs/"
    "revelio-public-labor-statistics/main/data/us"
)
REVELIO_FILES = [
    "employment/employment_national.csv",
    "employment/employment_naics.csv",
    "employment/employment_soc.csv",
    "hiring_and_attrition/hiring_and_attrition_total_us.csv",
    "hiring_and_attrition/hiring_and_attrition_by_sector.csv",
    "hiring_and_attrition/hiring_and_attrition_by_occupation.csv",
    "job_openings/postings_total_us.csv",
    "job_openings/postings_by_sector.csv",
    "job_openings/postings_by_occupation.csv",
    "mass_layoff_notices/total_layoffs.csv",
    "mass_layoff_notices/layoffs_by_naics.csv",
    "salaries/salaries_national.csv",
    "salaries/salaries_soc.csv",
]


def download(url: str, dest: str) -> None:
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "ai-jobs-study-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp, open(dest, "wb") as out:
        out.write(resp.read())
    size_kb = os.path.getsize(dest) / 1024
    print(f"Downloaded {os.path.relpath(dest, ROOT)} ({size_kb:.1f} KB)")


def main() -> None:
    for fname, url in SOURCES.items():
        download(url, os.path.join(DATA_DIR, fname))
    for rel in REVELIO_FILES:
        download(f"{REVELIO_BASE}/{rel}", os.path.join(REVELIO_DIR, os.path.basename(rel)))


if __name__ == "__main__":
    main()
