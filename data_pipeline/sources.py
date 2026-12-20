"""SOURCES.csv loader, validator, and robots.txt checker."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

REQUIRED_COLUMNS: tuple[str, ...] = (
    "source_id",
    "name",
    "url",
    "license",
    "estimated_size",
    "dialect",
    "access_type",
    "status",
    "notes",
)

ALLOWED_CRAWL_LICENSES: tuple[str, ...] = (
    "public domain",
    "cc0",
    "cc-by",
    "cc-by-4.0",
    "cc-by-sa",
    "cc-by-nc",
    "godl-india",
    "mit",
    "apache",
    "permissioned",
)

BLOCKED_ACCESS_TYPES: tuple[str, ...] = (
    "copyrighted_reference",
    "academic_reference",
)


@dataclass(slots=True)
class SourceRecord:
    """Single row from ``SOURCES.csv``."""

    source_id: str
    name: str
    url: str
    license: str
    estimated_size: str
    dialect: str
    access_type: str
    status: str
    notes: str

    @property
    def is_crawl_permitted(self) -> bool:
        """Return True only when license and access type allow automated fetching."""
        if self.access_type.strip().lower() in BLOCKED_ACCESS_TYPES:
            return False
        if "no_scraping" in self.status.strip().lower():
            return False
        lic = self.license.strip().lower()
        return any(allowed in lic for allowed in ALLOWED_CRAWL_LICENSES)


def load_sources(path: str | Path = "SOURCES.csv") -> list[SourceRecord]:
    """Load all records from ``SOURCES.csv``."""
    csv_path = Path(path)
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"{csv_path} is missing a header row.")
        missing = [c for c in REQUIRED_COLUMNS if c not in reader.fieldnames]
        if missing:
            raise ValueError(f"{csv_path} missing required columns: {missing}")
        return [
            SourceRecord(
                source_id=row["source_id"].strip(),
                name=row["name"].strip(),
                url=row["url"].strip(),
                license=row["license"].strip(),
                estimated_size=row["estimated_size"].strip(),
                dialect=row["dialect"].strip(),
                access_type=row["access_type"].strip(),
                status=row["status"].strip(),
                notes=row["notes"].strip(),
            )
            for row in reader
            if row.get("source_id", "").strip()
        ]


def validate_sources(path: str | Path = "SOURCES.csv") -> list[str]:
    """Validate ``SOURCES.csv`` and return a list of validation errors (empty if valid)."""
    errors: list[str] = []
    records = load_sources(path)
    seen_ids: set[str] = set()
    for rec in records:
        if rec.source_id in seen_ids:
            errors.append(f"Duplicate source_id: {rec.source_id}")
        seen_ids.add(rec.source_id)
        if not rec.url:
            errors.append(f"{rec.source_id}: missing URL")
        if not rec.license:
            errors.append(f"{rec.source_id}: missing license")
        if not rec.dialect:
            errors.append(f"{rec.source_id}: missing dialect")
        if not rec.status:
            errors.append(f"{rec.source_id}: missing status")
    return errors


def check_robots_allowed(
    url: str,
    user_agent: str = "rongpo-translate-bot/0.1",
    robots_content: str | None = None,
) -> bool:
    """Check whether ``url`` is allowed by the target site's ``robots.txt``.

    If ``robots_content`` is provided (e.g., in tests or offline checks), it is
    parsed directly without making a network request.
    """
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        return False
    rp = RobotFileParser()
    if robots_content is not None:
        rp.parse(robots_content.splitlines())
        return rp.can_fetch(user_agent, url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp.set_url(robots_url)
    try:
        rp.read()
        return rp.can_fetch(user_agent, url)
    except Exception:
        # Fail closed when robots.txt cannot be verified.
        return False
