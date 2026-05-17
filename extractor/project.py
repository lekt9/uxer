"""project: pure functions that turn issue rows into cited evidence cards.

No opinion is baked in. These functions never invent a frustration category.
classify_issue_type surfaces an undeclared type as the literal 'unknown'; it
never reclassifies or guesses. Every card cites the real OpenReplay read
surface (issues_ch.py get_by_session_id).
"""

from extractor.read_issues import DECLARED_ISSUE_TYPES

UNKNOWN = "unknown"

# The cited read surface every emitted card points back to. This is the real
# OpenReplay query path, not a category we authored.
_CITATION_SOURCE = "openreplay issues_ch.py get_by_session_id"
_CITATION_TABLE = "product_analytics.events INNER JOIN experimental.issues"


def classify_issue_type(t):
    """Return the declared type unchanged if declared, else literal 'unknown'.

    Substrate rule: an unknown type is surfaced as 'unknown' and never
    reclassified or mapped by a heuristic. We do not guess what the telemetry
    meant; we tell the truth that it is undeclared.
    """
    if t in DECLARED_ISSUE_TYPES:
        return t
    return UNKNOWN


def cluster(rows):
    """Group issue rows by (issue_type, context_string).

    Each row is a dict with keys: created_at, issue_id, issue_type,
    context_string. Returns a list of cluster dicts, one per distinct
    (issue_type, context_string), each carrying count, first_ts, last_ts and
    the list of issue_ids in input order. No ranking or filtering opinion is
    applied here; this is a pure regroup.
    """
    grouped = {}
    order = []
    for row in rows:
        key = (row["issue_type"], row["context_string"])
        if key not in grouped:
            grouped[key] = {
                "issue_type": row["issue_type"],
                "context_string": row["context_string"],
                "issue_ids": [],
                "timestamps": [],
            }
            order.append(key)
        grouped[key]["issue_ids"].append(row["issue_id"])
        grouped[key]["timestamps"].append(row["created_at"])

    clusters = []
    for key in order:
        g = grouped[key]
        ts = g["timestamps"]
        clusters.append({
            "issue_type": g["issue_type"],
            "context_string": g["context_string"],
            "count": len(g["issue_ids"]),
            "first_ts": min(ts),
            "last_ts": max(ts),
            "issue_ids": list(g["issue_ids"]),
        })
    return clusters


def to_evidence_card(cluster, lane_id, replay_url):
    """Emit one cited evidence card dict for a cluster.

    The card cites the real OpenReplay read surface and the declared enum
    integer for the issue type. classify_issue_type guards the type: an
    undeclared type stays 'unknown' and its issue_type_enum is None (we do not
    fabricate an enum value for a category OpenReplay did not declare).
    """
    declared = classify_issue_type(cluster["issue_type"])
    enum_value = DECLARED_ISSUE_TYPES.get(declared)
    return {
        "lane_id": lane_id,
        "issue_type": declared,
        "selector": cluster["context_string"],
        "occurrences": cluster["count"],
        "distinct_issue_ids": len(set(cluster["issue_ids"])),
        "first_ts": cluster["first_ts"],
        "last_ts": cluster["last_ts"],
        "citation": {
            "source": _CITATION_SOURCE,
            "table": _CITATION_TABLE,
            "issue_type_enum": enum_value,
        },
        "replay_url": replay_url,
    }
