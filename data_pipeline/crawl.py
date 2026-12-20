"""Ethical crawler respecting SOURCES.csv licenses, robots.txt, and rate limits."""

from __future__ import annotations

import time
from pathlib import Path
from urllib.request import Request, urlopen

from data_pipeline.sources import SourceRecord, check_robots_allowed, load_sources


def fetch_source(
    record: SourceRecord,
    output_dir: str | Path,
    *,
    user_agent: str = "rongpo-translate-research/0.1 (+https://github.com/rongpo-translate)",
    delay_seconds: float = 2.0,
    timeout_seconds: float = 20.0,
    dry_run: bool = True,
) -> dict[str, object]:
    """Fetch a single source only if license, access type, and robots.txt allow it."""
    if not record.is_crawl_permitted:
        return {
            "source_id": record.source_id,
            "status": "skipped_license_or_access",
            "reason": f"access_type={record.access_type!r}, license={record.license!r}",
        }
    if not record.url.startswith(("http://", "https://")):
        return {
            "source_id": record.source_id,
            "status": "skipped_non_http",
            "reason": record.url,
        }
    if dry_run:
        return {
            "source_id": record.source_id,
            "status": "dry_run_eligible",
            "url": record.url,
        }
    if not check_robots_allowed(record.url, user_agent=user_agent):
        return {
            "source_id": record.source_id,
            "status": "blocked_by_robots_txt",
            "url": record.url,
        }

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    target_path = out_dir / f"{record.source_id}.html"
    req = Request(record.url, headers={"User-Agent": user_agent})
    time.sleep(max(0.0, delay_seconds))
    with urlopen(req, timeout=timeout_seconds) as resp:  # nosec B310 - scheme validated above
        data = resp.read()
    target_path.write_bytes(data)
    return {
        "source_id": record.source_id,
        "status": "downloaded",
        "path": str(target_path),
        "bytes": len(data),
    }


def crawl_catalog(
    sources_csv: str | Path = "SOURCES.csv",
    output_dir: str | Path = "data/raw",
    *,
    dry_run: bool = True,
) -> list[dict[str, object]]:
    """Iterate through ``SOURCES.csv`` and report/fetch eligible open sources."""
    return [
        fetch_source(rec, output_dir, dry_run=dry_run)
        for rec in load_sources(sources_csv)
    ]
