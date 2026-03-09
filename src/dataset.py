"""Dataset utilities defining the bug reports used for evaluation."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List


@dataclass(slots=True)
class BugExample:
    identifier: str
    title: str
    details: str
    severity: str
    complexity: str
    platforms: List[str]


_DATASET: List[BugExample] = [
    BugExample(
        "S01",
        "Search returns duplicates",
        "Duplicate results rendered when backend pagination resets offset to 0 on empty queries.",
        "medium",
        "simple",
        ["web"],
    ),
    BugExample(
        "S02",
        "Tooltip overlaps CTA",
        "Tooltip container lacks z-index in RTL mode causing CTA to be hidden for Arabic locale.",
        "low",
        "simple",
        ["web"],
    ),
    BugExample(
        "S03",
        "Profile avatar upload fails",
        "S3 pre-signed URL expires after 30s but client retries after 45s leading to 403 errors.",
        "medium",
        "simple",
        ["web", "android"],
    ),
    BugExample(
        "S04",
        "Offline notes not syncing",
        "Sync queue is cleared whenever the device timezone changes causing drafts to be dropped.",
        "medium",
        "simple",
        ["ios", "android"],
    ),
    BugExample(
        "S05",
        "Dark mode toggle stuck",
        "Toggle component dispatches action twice causing persisted preference to flip back immediately.",
        "low",
        "simple",
        ["web"],
    ),
    BugExample(
        "M06",
        "PDF export truncates tables",
        "wkhtmltopdf job uses default 1024px width so wide Kanban tables are clipped for enterprise tenants.",
        "high",
        "medium",
        ["web"],
    ),
    BugExample(
        "M07",
        "Slack webhook retries amplify incidents",
        "Webhook retry policy doubles payloads whenever Slack returns 429, creating duplicate incident pages.",
        "high",
        "medium",
        ["backend"],
    ),
    BugExample(
        "M08",
        "Currency rounding mismatch",
        "Checkout rounds client totals to 2 decimals but taxation service expects 4 decimals for CHF.",
        "medium",
        "medium",
        ["web", "backend"],
    ),
    BugExample(
        "M09",
        "VoiceOver skips step indicators",
        "ARIA labels missing on progress tracker so VoiceOver announces \"group\" instead of step meaning.",
        "medium",
        "medium",
        ["ios", "web"],
    ),
    BugExample(
        "M10",
        "Audit log export stalls",
        "Long-running BigQuery job lacks heartbeat so frontend marks export as failed despite job finishing.",
        "medium",
        "medium",
        ["web"],
    ),
    BugExample(
        "M11",
        "Push notifications missing deeplinks",
        "Android push payload trimmed to 2KB so deeplink parameters drop for multi-project users.",
        "high",
        "medium",
        ["android"],
    ),
    BugExample(
        "C12",
        "Multi-region failover loops",
        "Traffic manager detects stale health checks and flips regions every 3 minutes causing cascading restarts.",
        "critical",
        "complex",
        ["backend"],
    ),
    BugExample(
        "C13",
        "Data retention job deletes active tenants",
        "SQL predicate uses last_sign_in_at instead of last_activity_at, wiping orgs with disabled SSO.",
        "critical",
        "complex",
        ["backend"],
    ),
    BugExample(
        "C14",
        "Payments double-charge during DST",
        "DST change causes recurring cron to run twice which triggers duplicate Stripe invoices for EU merchants.",
        "critical",
        "complex",
        ["backend"],
    ),
    BugExample(
        "C15",
        "Cross-shard notification backlog",
        "Notification service stores offsets per shard but scheduler only advances shard 0 so backlog grows unbounded.",
        "high",
        "complex",
        ["backend", "android", "ios"],
    ),
]


def load_dataset() -> List[BugExample]:
    return list(_DATASET)


def iter_by_complexity(level: str) -> Iterable[BugExample]:
    return (item for item in _DATASET if item.complexity == level)
