"""Misc helpers."""
from datetime import date, datetime, timezone
from typing import Optional, Tuple


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def today() -> date:
    return utcnow().date()


def safe_div(numerator: float, denominator: float, default: float = 0.0) -> float:
    if not denominator:
        return default
    return numerator / denominator


def parse_repository_url(url: Optional[str]) -> Tuple[Optional[str], Optional[str]]:
    """Extract (owner, repo) from a GitHub URL like https://github.com/owner/repo[.git]."""
    if not url:
        return None, None
    cleaned = url.strip().rstrip("/")
    if cleaned.endswith(".git"):
        cleaned = cleaned[:-4]
    if "github.com" not in cleaned:
        return None, None
    parts = cleaned.split("github.com", 1)[1].lstrip(":/").split("/")
    if len(parts) < 2:
        return None, None
    return parts[0], parts[1]


def clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def status_label(score: float) -> str:
    if score <= 0:
        return "Idle"
    if score >= 90:
        return "High Performer"
    if score >= 80:
        return "Good"
    if score >= 70:
        return "Average"
    if score >= 60:
        return "Below Average"
    return "Poor"


def progress_status(actual: float, planned: float) -> str:
    if actual >= planned - 5:
        return "On Track"
    if actual >= planned - 15:
        return "At Risk"
    return "Behind"
