"""read_issues: the ONLY allowed issue read path.

This module returns the pinned ClickHouse SQL contract string. It does NOT
execute it. Live execution is Day-5, when the ClickHouse store in the
openreplay-fork stack is up. The SQL shape is the contract pinned in prior
steps and mirrors the real surface at
openreplay-fork/api/chalicelib/core/issues/issues_ch.py (get_by_session_id).

Substrate rule: we surface only what the criteria declares. The full
OpenReplay issue enum has more types (see get_all_types and the canonical
frontend enum at frontend/app/types/session/issue.ts). DECLARED_ISSUE_TYPES
below is the subset of 5 the harness lanes declare. We do not author a
taxonomy, we cite OpenReplay's.
"""

# The 5 harness lanes. These integer codes are the declared ClickHouse issue
# type enum values used by the experimental.issues store. The full enum has
# more entries (memory, cpu, crash, incident, tap_rage, missing_resource,
# etc); we surface only what the criteria declares, never more.
DECLARED_ISSUE_TYPES = {
    "click_rage": 1,
    "dead_click": 2,
    "bad_request": 4,
    "js_exception": 19,
    "mouse_thrashing": 20,
}

# The pinned issues query contract. Verbatim shape from prior steps. The real
# runtime surface is issues_ch.py get_by_session_id; this string is the read
# contract the extractor depends on. Parameters are bound as ClickHouse named
# placeholders (%(name)s), never interpolated. No session_id literal is ever
# baked into this string, which is what keeps the read path injection-free and
# free of fabricated literals.
_PINNED_SQL = (
    "SELECT events.created_at, issue_id, issue_type, context_string "
    "FROM product_analytics.events "
    "INNER JOIN experimental.issues ON (events.issue_id = issues.issue_id) "
    "WHERE session_id = %(session_id)s "
    "AND events.project_id = %(project_id)s "
    "AND issues.project_id = %(project_id)s "
    "AND `$event_name` = 'ISSUE' "
    "AND events.issue_type = %(type)s "
    "AND issues.type = %(type)s "
    "ORDER BY created_at"
)


def query_sql(session_id, project_id, issue_type):
    """Return the exact pinned ClickHouse SQL string for this read.

    This is a contract accessor, not an executor. The arguments document the
    parameters the caller must bind at Day-5 execution time; they are NOT
    interpolated into the returned string. The string carries named
    placeholders (%(session_id)s, %(project_id)s, %(type)s) so the live
    ClickHouse client binds them safely. Returning the same string regardless
    of argument values is intentional: the read path is a fixed contract, the
    values travel separately as bound parameters.
    """
    return _PINNED_SQL
