"""Sync data between Notion and SQLite (Notion → SQLite direction).

Architecture note — why notion-client SDK is kept for reads:
    The MCP Notion plugin (mcp__plugin_Notion_notion__*) provides write tools
    (create-pages, update-page) and a semantic search tool, but has NO equivalent
    of databases.query / data_sources.query for bulk paginated row fetching.
    The notion-client SDK with NOTION_TOKEN is therefore the correct tool for all
    Notion → SQLite reads. MCP tools should be used by skills that need to write
    back to Notion (e.g. /import-job, /update-crm).

    If a future version of the MCP plugin exposes a query_data_sources tool, the
    _query_all_pages() helper below is the only function that needs updating.
"""

import json
import sqlite3
import uuid
from pathlib import Path

from notion_client import Client

from src.utils import canonicalize_tags, get_env, get_project_root

DB_PATH = get_project_root() / "db" / "career.db"


def get_notion_client() -> Client:
    """Create authenticated Notion client (used for read/query operations only).

    Requires NOTION_TOKEN in .env. The Notion MCP plugin handles writes via
    Claude Code skills without needing this token.
    """
    return Client(auth=get_env("NOTION_TOKEN"))


def _query_all_pages(notion: Client, data_source_id: str) -> list[dict]:
    """Fetch all pages from a Notion data source via paginated query.

    Args:
        notion: Authenticated notion-client instance.
        data_source_id: The data source (collection) ID — NOT the database page ID.
                        Use NOTION_*_DS_ID env vars, not NOTION_*_DB_ID.

    Returns:
        List of all page objects from the data source.
    """
    results = []
    cursor = None
    while True:
        kwargs: dict = {"page_size": 100}
        if cursor:
            kwargs["start_cursor"] = cursor
        response = notion.data_sources.query(data_source_id, **kwargs)
        results.extend(response["results"])
        if not response.get("has_more"):
            break
        cursor = response.get("next_cursor")
    return results


def get_db_connection() -> sqlite3.Connection:
    """Get a SQLite connection."""
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. "
            f"Run 'python scripts/init_sqlite.py' first."
        )
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def _extract_text(rich_text_array: list) -> str:
    """Extract plain text from Notion rich_text property."""
    return "".join(item.get("plain_text", "") for item in rich_text_array)


def _extract_multi_select(multi_select_array: list) -> list[str]:
    """Extract values from Notion multi_select property."""
    return [item["name"] for item in multi_select_array]


def _ensure_tags(conn: sqlite3.Connection, tag_names: list[str]) -> dict[str, int]:
    """Ensure tags exist in the tags table and return name→id mapping."""
    tag_ids = {}
    for name in tag_names:
        conn.execute(
            "INSERT OR IGNORE INTO tags (name) VALUES (?)", [name]
        )
        cursor = conn.execute("SELECT id FROM tags WHERE name = ?", [name])
        tag_ids[name] = cursor.fetchone()[0]
    return tag_ids


def sync_achievements(notion: Client, conn: sqlite3.Connection) -> int:
    """Sync achievements from Notion to SQLite.

    Uses NOTION_ACHIEVEMENTS_DS_ID (data source / collection ID) for the query,
    not NOTION_ACHIEVEMENTS_DB_ID (the database page ID).

    Returns:
        Number of records synced.
    """
    ds_id = get_env("NOTION_ACHIEVEMENTS_DS_ID")
    results = _query_all_pages(notion, ds_id)

    count = 0
    for page in results:
        props = page["properties"]
        notion_id = page["id"]

        title = _extract_text(props.get("Title", {}).get("title", []))
        if not title:
            continue

        action = _extract_text(props.get("Action", {}).get("rich_text", []))
        result = _extract_text(props.get("Result", {}).get("rich_text", []))
        situation = _extract_text(props.get("Situation", {}).get("rich_text", []))
        task = _extract_text(props.get("Task", {}).get("rich_text", []))
        category = (props.get("Category", {}).get("select") or {}).get("name", "technical")
        impact_score = int(props.get("Impact Score", {}).get("number") or 5)
        tags_raw = _extract_multi_select(props.get("Tags", {}).get("multi_select", []))

        # Company is a rich_text field in Notion (not a relation). Store as plain text;
        # the SQLite achievements.company column is TEXT.
        # v2: in the target data model these map to a roles table row (role_id FK on
        # achievements). Until the roles table is populated via sync, these TEXT columns
        # act as the fallback source — resume_builder.py reads role_id first, then falls
        # back to these columns.
        company = _extract_text(props.get("Company", {}).get("rich_text", []))

        # v2: same fallback note — role.title is the v2 source; this TEXT column is fallback.
        role = _extract_text(props.get("Role", {}).get("rich_text", []))

        date_range = props.get("Date Range", {}).get("date") or {}
        date_start = date_range.get("start")
        date_end = date_range.get("end")

        # Canonicalize tags
        tags = canonicalize_tags(tags_raw)

        # Check if this achievement already exists (by notion_page_id)
        existing = conn.execute(
            "SELECT id FROM achievements WHERE notion_page_id = ?", [notion_id]
        ).fetchone()

        ach_id = existing[0] if existing else str(uuid.uuid4())

        conn.execute(
            """INSERT INTO achievements (id, notion_page_id, title, situation, task,
               action, result, category, impact_score, date_start, date_end,
               company, role, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
               ON CONFLICT(notion_page_id) DO UPDATE SET
               title=excluded.title, situation=excluded.situation, task=excluded.task,
               action=excluded.action, result=excluded.result, category=excluded.category,
               impact_score=excluded.impact_score, date_start=excluded.date_start,
               date_end=excluded.date_end, company=excluded.company, role=excluded.role,
               updated_at=datetime('now')""",
            [ach_id, notion_id, title, situation, task, action, result,
             category, impact_score, date_start, date_end, company, role],
        )

        # Sync tags
        tag_ids = _ensure_tags(conn, tags)
        conn.execute(
            "DELETE FROM achievement_tags WHERE achievement_id = ?", [ach_id]
        )
        for tag_name, tag_id in tag_ids.items():
            conn.execute(
                "INSERT OR IGNORE INTO achievement_tags (achievement_id, tag_id) VALUES (?, ?)",
                [ach_id, tag_id],
            )

        count += 1

    conn.commit()

    # Update sync metadata
    conn.execute(
        """INSERT INTO sync_metadata (table_name, last_sync_at, record_count)
           VALUES ('achievements', datetime('now'), ?)
           ON CONFLICT(table_name) DO UPDATE SET
           last_sync_at=datetime('now'), record_count=excluded.record_count""",
        [count],
    )
    conn.commit()

    return count


def sync_job_tracking(notion: Client, conn: sqlite3.Connection) -> int:
    """Sync job tracking from Notion to SQLite.

    Uses NOTION_JOB_TRACKER_DS_ID (data source / collection ID).

    Returns:
        Number of records synced.
    """
    ds_id = get_env("NOTION_JOB_TRACKER_DS_ID")
    results = _query_all_pages(notion, ds_id)

    count = 0
    for page in results:
        props = page["properties"]
        notion_id = page["id"]

        title = _extract_text(props.get("Title", {}).get("title", []))
        if not title:
            continue

        # Company is a rich_text field in Notion. The job_tracking table stores
        # company_id (FK to companies) — look up by name if available.
        company_name = _extract_text(props.get("Company", {}).get("rich_text", []))
        company_id = None
        if company_name:
            comp_row = conn.execute(
                "SELECT id FROM companies WHERE name = ?", [company_name]
            ).fetchone()
            if comp_row:
                company_id = comp_row[0]

        location = _extract_text(props.get("Location", {}).get("rich_text", []))
        url = props.get("URL", {}).get("url") or ""
        status = (props.get("Status", {}).get("select") or {}).get("name", "bookmarked")
        tags_raw = _extract_multi_select(props.get("Tags", {}).get("multi_select", []))
        narrative = _extract_text(props.get("Narrative Angle", {}).get("rich_text", []))
        notes = _extract_text(props.get("Notes", {}).get("rich_text", []))

        applied_date_obj = props.get("Applied Date", {}).get("date") or {}
        applied_date = applied_date_obj.get("start")
        deadline_obj = props.get("Deadline", {}).get("date") or {}
        deadline = deadline_obj.get("start")

        tags = canonicalize_tags(tags_raw)

        existing = conn.execute(
            "SELECT id FROM job_tracking WHERE notion_page_id = ?", [notion_id]
        ).fetchone()

        job_id = existing[0] if existing else str(uuid.uuid4())

        conn.execute(
            """INSERT INTO job_tracking (id, notion_page_id, company, company_id, title,
               location, url, status, applied_date, deadline, narrative_angle, notes, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
               ON CONFLICT(notion_page_id) DO UPDATE SET
               company=excluded.company, company_id=excluded.company_id,
               title=excluded.title, location=excluded.location,
               url=excluded.url, status=excluded.status, applied_date=excluded.applied_date,
               deadline=excluded.deadline, narrative_angle=excluded.narrative_angle,
               notes=excluded.notes, updated_at=datetime('now')""",
            [job_id, notion_id, company_name, company_id, title, location, url, status,
             applied_date, deadline, narrative, notes],
        )

        # Sync tags
        tag_ids = _ensure_tags(conn, tags)
        conn.execute("DELETE FROM job_tags WHERE job_id = ?", [job_id])
        for tag_name, tag_id in tag_ids.items():
            conn.execute(
                "INSERT OR IGNORE INTO job_tags (job_id, tag_id) VALUES (?, ?)",
                [job_id, tag_id],
            )

        count += 1

    conn.commit()

    conn.execute(
        """INSERT INTO sync_metadata (table_name, last_sync_at, record_count)
           VALUES ('job_tracking', datetime('now'), ?)
           ON CONFLICT(table_name) DO UPDATE SET
           last_sync_at=datetime('now'), record_count=excluded.record_count""",
        [count],
    )
    conn.commit()

    return count


def sync_crm_contacts(notion: Client, conn: sqlite3.Connection) -> int:
    """Sync CRM contacts from Notion to SQLite.

    Uses NOTION_CRM_DS_ID (data source / collection ID).

    Maps Notion properties:
        Name (title), Company (relation → companies.id), Role (rich_text),
        Email (email), LinkedIn URL (url), Relationship Type (select),
        Interaction Log (rich_text — JSON array string), Follow Up Date (date),
        Notes (rich_text), Linked Jobs (relation → crm_job_links)

    Returns:
        Number of records synced.
    """
    ds_id = get_env("NOTION_CRM_DS_ID")
    results = _query_all_pages(notion, ds_id)

    count = 0
    for page in results:
        props = page["properties"]
        notion_id = page["id"]

        name = _extract_text(props.get("Name", {}).get("title", []))
        if not name:
            continue

        # Company is a relation field in the CRM database — look up by notion_page_id.
        company_relations = props.get("Company", {}).get("relation", [])
        company_id = None
        if company_relations:
            comp_notion_id = company_relations[0].get("id")
            comp_row = conn.execute(
                "SELECT id FROM companies WHERE notion_page_id = ?", [comp_notion_id]
            ).fetchone()
            if comp_row:
                company_id = comp_row[0]

        role = _extract_text(props.get("Role", {}).get("rich_text", []))
        email = props.get("Email", {}).get("email") or ""
        linkedin_url = props.get("LinkedIn URL", {}).get("url") or ""
        relationship_type = (props.get("Relationship Type", {}).get("select") or {}).get("name", "peer")
        follow_up_date_obj = props.get("Follow Up Date", {}).get("date") or {}
        follow_up_date = follow_up_date_obj.get("start")
        notes = _extract_text(props.get("Notes", {}).get("rich_text", []))

        # Interaction log: stored as JSON string in rich_text
        interaction_log_raw = _extract_text(props.get("Interaction Log", {}).get("rich_text", []))
        try:
            interaction_log = json.loads(interaction_log_raw) if interaction_log_raw else []
            if not isinstance(interaction_log, list):
                interaction_log = []
        except (json.JSONDecodeError, ValueError):
            interaction_log = []
        interaction_log_json = json.dumps(interaction_log)

        existing = conn.execute(
            "SELECT id FROM crm_contacts WHERE notion_page_id = ?", [notion_id]
        ).fetchone()

        contact_id = existing[0] if existing else str(uuid.uuid4())

        conn.execute(
            """INSERT INTO crm_contacts
               (id, notion_page_id, name, company_id, role, email, linkedin_url,
                relationship_type, interaction_log, follow_up_date, notes, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
               ON CONFLICT(notion_page_id) DO UPDATE SET
               name=excluded.name, company_id=excluded.company_id, role=excluded.role,
               email=excluded.email, linkedin_url=excluded.linkedin_url,
               relationship_type=excluded.relationship_type,
               interaction_log=excluded.interaction_log,
               follow_up_date=excluded.follow_up_date,
               notes=excluded.notes, updated_at=datetime('now')""",
            [contact_id, notion_id, name, company_id, role, email, linkedin_url,
             relationship_type, interaction_log_json, follow_up_date, notes],
        )

        # Sync linked jobs via Notion relation property → crm_job_links
        linked_job_relations = props.get("Linked Jobs", {}).get("relation", [])
        if linked_job_relations:
            conn.execute("DELETE FROM crm_job_links WHERE contact_id = ?", [contact_id])
            for rel in linked_job_relations:
                job_notion_id = rel.get("id")
                if not job_notion_id:
                    continue
                job_row = conn.execute(
                    "SELECT id FROM job_tracking WHERE notion_page_id = ?", [job_notion_id]
                ).fetchone()
                if job_row:
                    conn.execute(
                        "INSERT OR IGNORE INTO crm_job_links (contact_id, job_id) VALUES (?, ?)",
                        [contact_id, job_row[0]],
                    )

        count += 1

    conn.commit()

    conn.execute(
        """INSERT INTO sync_metadata (table_name, last_sync_at, record_count)
           VALUES ('crm_contacts', datetime('now'), ?)
           ON CONFLICT(table_name) DO UPDATE SET
           last_sync_at=datetime('now'), record_count=excluded.record_count""",
        [count],
    )
    conn.commit()

    return count



def sync_roles(notion: Client, conn: sqlite3.Connection) -> int:
    """Sync roles from Notion to SQLite.

    Uses NOTION_ROLES_DS_ID (data source / collection ID). Silently skips if
    not configured.

    Maps Notion properties:
        Title (title), Companies (relation → companies.id), Seniority (select),
        Start Date (date), End Date (date), Location (rich_text),
        Employment Type (select), Narrative Context (rich_text)

    Returns:
        Number of records synced.
    """
    ds_id = get_env("NOTION_ROLES_DS_ID", False)
    if not ds_id:
        return 0

    results = _query_all_pages(notion, ds_id)

    count = 0
    for page in results:
        props = page["properties"]
        notion_id = page["id"]

        title = _extract_text(props.get("Title", {}).get("title", []))
        if not title:
            continue

        # Companies is a relation field — look up by notion_page_id in SQLite.
        company_relations = props.get("Companies", {}).get("relation", [])
        company_id = None
        if company_relations:
            comp_notion_id = company_relations[0].get("id")
            comp_row = conn.execute(
                "SELECT id FROM companies WHERE notion_page_id = ?", [comp_notion_id]
            ).fetchone()
            if comp_row:
                company_id = comp_row[0]

        seniority = (props.get("Seniority", {}).get("select") or {}).get("name", "")
        start_date = (props.get("Start Date", {}).get("date") or {}).get("start")
        end_date = (props.get("End Date", {}).get("date") or {}).get("start")
        location = _extract_text(props.get("Location", {}).get("rich_text", []))
        employment_type = (props.get("Employment Type", {}).get("select") or {}).get("name", "")
        narrative_context = _extract_text(props.get("Narrative Context", {}).get("rich_text", []))

        existing = conn.execute(
            "SELECT id FROM roles WHERE notion_page_id = ?", [notion_id]
        ).fetchone()
        role_id = existing[0] if existing else str(uuid.uuid4())

        conn.execute(
            """INSERT INTO roles
               (id, notion_page_id, title, company_id, seniority, start_date, end_date,
                location, employment_type, narrative_context, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
               ON CONFLICT(notion_page_id) DO UPDATE SET
               title=excluded.title, company_id=excluded.company_id,
               seniority=excluded.seniority, start_date=excluded.start_date,
               end_date=excluded.end_date, location=excluded.location,
               employment_type=excluded.employment_type,
               narrative_context=excluded.narrative_context,
               updated_at=datetime('now')""",
            [role_id, notion_id, title, company_id, seniority, start_date, end_date,
             location, employment_type, narrative_context],
        )
        count += 1

    conn.commit()

    conn.execute(
        """INSERT INTO sync_metadata (table_name, last_sync_at, record_count)
           VALUES ('roles', datetime('now'), ?)
           ON CONFLICT(table_name) DO UPDATE SET
           last_sync_at=datetime('now'), record_count=excluded.record_count""",
        [count],
    )
    conn.commit()

    return count


def sync_bullet_variants(notion: Client, conn: sqlite3.Connection) -> int:
    """Sync bullet variants from Notion to SQLite.

    Uses NOTION_BULLET_VARIANTS_DS_ID (data source / collection ID). Silently
    skips if not configured.

    Maps Notion properties:
        Text (title), Achievement (relation → achievements.id),
        Bold Spans (rich_text — JSON string), Archetype Tags (multi_select),
        ATS Keywords (multi_select), Tone (select), Token Length (number)

    Returns:
        Number of records synced.
    """
    ds_id = get_env("NOTION_BULLET_VARIANTS_DS_ID", False)
    if not ds_id:
        return 0

    results = _query_all_pages(notion, ds_id)

    count = 0
    for page in results:
        props = page["properties"]
        notion_id = page["id"]

        text = _extract_text(props.get("Text", {}).get("title", []))
        if not text:
            continue

        # Achievement is a relation field — look up by notion_page_id in SQLite.
        achievement_relations = props.get("Achievement", {}).get("relation", [])
        achievement_id = None
        if achievement_relations:
            ach_notion_id = achievement_relations[0].get("id")
            ach_row = conn.execute(
                "SELECT id FROM achievements WHERE notion_page_id = ?", [ach_notion_id]
            ).fetchone()
            if ach_row:
                achievement_id = ach_row[0]

        # Bold Spans: stored as a JSON string in rich_text — parse, default to [].
        bold_spans_raw = _extract_text(props.get("Bold Spans", {}).get("rich_text", []))
        try:
            bold_spans = json.loads(bold_spans_raw) if bold_spans_raw else []
            if not isinstance(bold_spans, list):
                bold_spans = []
        except (json.JSONDecodeError, ValueError):
            bold_spans = []
        bold_spans_json = json.dumps(bold_spans)

        archetype_tags = json.dumps(
            _extract_multi_select(props.get("Archetype Tags", {}).get("multi_select", []))
        )
        ats_keywords = json.dumps(
            _extract_multi_select(props.get("ATS Keywords", {}).get("multi_select", []))
        )
        tone = (props.get("Tone", {}).get("select") or {}).get("name", "")
        token_length = props.get("Token Length", {}).get("number") or 0

        existing = conn.execute(
            "SELECT id FROM bullet_variants WHERE notion_page_id = ?", [notion_id]
        ).fetchone()
        variant_id = existing[0] if existing else str(uuid.uuid4())

        conn.execute(
            """INSERT INTO bullet_variants
               (id, notion_page_id, text, achievement_id, bold_spans, archetype_tags,
                ats_keywords, tone, token_length, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
               ON CONFLICT(notion_page_id) DO UPDATE SET
               text=excluded.text, achievement_id=excluded.achievement_id,
               bold_spans=excluded.bold_spans, archetype_tags=excluded.archetype_tags,
               ats_keywords=excluded.ats_keywords, tone=excluded.tone,
               token_length=excluded.token_length, updated_at=datetime('now')""",
            [variant_id, notion_id, text, achievement_id, bold_spans_json,
             archetype_tags, ats_keywords, tone, token_length],
        )
        count += 1

    conn.commit()

    conn.execute(
        """INSERT INTO sync_metadata (table_name, last_sync_at, record_count)
           VALUES ('bullet_variants', datetime('now'), ?)
           ON CONFLICT(table_name) DO UPDATE SET
           last_sync_at=datetime('now'), record_count=excluded.record_count""",
        [count],
    )
    conn.commit()

    return count


def sync_archetypes(notion: Client, conn: sqlite3.Connection) -> int:
    """Sync archetypes from Notion to SQLite.

    Uses NOTION_ARCHETYPES_DS_ID (data source / collection ID). Silently skips
    if not configured.

    Maps Notion properties:
        Name (title), Description (rich_text), Priority Tags (multi_select),
        Tag Weights (rich_text — JSON object), Skill Categories (multi_select),
        Seed Variant Path (rich_text)

    Returns:
        Number of records synced.
    """
    ds_id = get_env("NOTION_ARCHETYPES_DS_ID", False)
    if not ds_id:
        return 0

    results = _query_all_pages(notion, ds_id)

    count = 0
    for page in results:
        props = page["properties"]
        notion_id = page["id"]

        name = _extract_text(props.get("Name", {}).get("title", []))
        if not name:
            continue

        description = _extract_text(props.get("Description", {}).get("rich_text", []))
        priority_tags = json.dumps(
            _extract_multi_select(props.get("Priority Tags", {}).get("multi_select", []))
        )
        skill_categories = json.dumps(
            _extract_multi_select(props.get("Skill Categories", {}).get("multi_select", []))
        )
        seed_variant_path = _extract_text(
            props.get("Seed Variant Path", {}).get("rich_text", [])
        )

        # Tag Weights: stored as a JSON object string in rich_text — parse, default to {}.
        tag_weights_raw = _extract_text(props.get("Tag Weights", {}).get("rich_text", []))
        try:
            tag_weights = json.loads(tag_weights_raw) if tag_weights_raw else {}
            if not isinstance(tag_weights, dict):
                tag_weights = {}
        except (json.JSONDecodeError, ValueError):
            tag_weights = {}
        tag_weights_json = json.dumps(tag_weights)

        existing = conn.execute(
            "SELECT id FROM archetypes WHERE notion_page_id = ?", [notion_id]
        ).fetchone()
        archetype_id = existing[0] if existing else str(uuid.uuid4())

        conn.execute(
            """INSERT INTO archetypes
               (id, notion_page_id, name, description, priority_tags, tag_weights,
                skill_categories, seed_variant_path, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
               ON CONFLICT(notion_page_id) DO UPDATE SET
               name=excluded.name, description=excluded.description,
               priority_tags=excluded.priority_tags, tag_weights=excluded.tag_weights,
               skill_categories=excluded.skill_categories,
               seed_variant_path=excluded.seed_variant_path,
               updated_at=datetime('now')""",
            [archetype_id, notion_id, name, description, priority_tags,
             tag_weights_json, skill_categories, seed_variant_path],
        )
        count += 1

    conn.commit()

    conn.execute(
        """INSERT INTO sync_metadata (table_name, last_sync_at, record_count)
           VALUES ('archetypes', datetime('now'), ?)
           ON CONFLICT(table_name) DO UPDATE SET
           last_sync_at=datetime('now'), record_count=excluded.record_count""",
        [count],
    )
    conn.commit()

    return count


def sync_narratives(notion: Client, conn: sqlite3.Connection) -> int:
    """Sync narratives from Notion to SQLite.

    Uses NOTION_NARRATIVES_DS_ID (data source / collection ID). Silently skips
    if not configured.

    Maps Notion properties:
        Name (title), Narrative Text (rich_text),
        Trigger Conditions (rich_text — JSON), ATS Keywords (multi_select),
        Proof Points (relation — store page IDs as JSON array),
        Usage Count (number)

    Returns:
        Number of records synced.
    """
    ds_id = get_env("NOTION_NARRATIVES_DS_ID", False)
    if not ds_id:
        return 0

    results = _query_all_pages(notion, ds_id)

    count = 0
    for page in results:
        props = page["properties"]
        notion_id = page["id"]

        name = _extract_text(props.get("Name", {}).get("title", []))
        if not name:
            continue

        narrative_text = _extract_text(props.get("Narrative Text", {}).get("rich_text", []))

        # Trigger Conditions: JSON value stored as rich_text — parse, default to {}.
        trigger_raw = _extract_text(props.get("Trigger Conditions", {}).get("rich_text", []))
        try:
            trigger_conditions = json.loads(trigger_raw) if trigger_raw else {}
        except (json.JSONDecodeError, ValueError):
            trigger_conditions = {}
        trigger_conditions_json = json.dumps(trigger_conditions)

        ats_keyword_bank = json.dumps(
            _extract_multi_select(props.get("ATS Keywords", {}).get("multi_select", []))
        )

        # Proof Points: relation — store all related page IDs as JSON array.
        proof_point_relations = props.get("Proof Points", {}).get("relation", [])
        proof_point_ids = json.dumps([r.get("id") for r in proof_point_relations if r.get("id")])

        usage_count = props.get("Usage Count", {}).get("number") or 0

        existing = conn.execute(
            "SELECT id FROM narratives WHERE notion_page_id = ?", [notion_id]
        ).fetchone()
        narrative_id = existing[0] if existing else str(uuid.uuid4())

        conn.execute(
            """INSERT INTO narratives
               (id, notion_page_id, name, narrative_text, trigger_conditions,
                ats_keyword_bank, proof_point_ids, usage_count, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
               ON CONFLICT(notion_page_id) DO UPDATE SET
               name=excluded.name, narrative_text=excluded.narrative_text,
               trigger_conditions=excluded.trigger_conditions,
               ats_keyword_bank=excluded.ats_keyword_bank,
               proof_point_ids=excluded.proof_point_ids,
               usage_count=excluded.usage_count, updated_at=datetime('now')""",
            [narrative_id, notion_id, name, narrative_text, trigger_conditions_json,
             ats_keyword_bank, proof_point_ids, usage_count],
        )
        count += 1

    conn.commit()

    conn.execute(
        """INSERT INTO sync_metadata (table_name, last_sync_at, record_count)
           VALUES ('narratives', datetime('now'), ?)
           ON CONFLICT(table_name) DO UPDATE SET
           last_sync_at=datetime('now'), record_count=excluded.record_count""",
        [count],
    )
    conn.commit()

    return count


def sync_companies(notion: Client, conn: sqlite3.Connection) -> int:
    """Sync companies from Notion to SQLite.

    Requires NOTION_COMPANIES_DS_ID in .env. Silently skips if not configured —
    the companies database is optional and may not exist in all setups.
    """
    ds_id = get_env("NOTION_COMPANIES_DS_ID", False) or get_env("NOTION_COMPANIES_DB_ID", False)
    if not ds_id:
        return 0

    results = _query_all_pages(notion, ds_id)

    count = 0
    for page in results:
        props = page["properties"]
        notion_id = page["id"]

        name = _extract_text(props.get("Name", {}).get("title", []))
        if not name:
            continue

        industry = (props.get("Industry", {}).get("select") or {}).get("name", "")

        existing = conn.execute("SELECT id FROM companies WHERE notion_page_id = ?", [notion_id]).fetchone()
        comp_id = existing[0] if existing else str(uuid.uuid4())

        conn.execute(
            """INSERT INTO companies (id, notion_page_id, name, industry, updated_at)
               VALUES (?, ?, ?, ?, datetime('now'))
               ON CONFLICT(notion_page_id) DO UPDATE SET
               name=excluded.name, industry=excluded.industry, updated_at=datetime('now')""",
            [comp_id, notion_id, name, industry]
        )
        count += 1

    conn.execute(
        """INSERT INTO sync_metadata (table_name, last_sync_at, record_count)
           VALUES ('companies', datetime('now'), ?)
           ON CONFLICT(table_name) DO UPDATE SET
           last_sync_at=excluded.last_sync_at, record_count=excluded.record_count""",
        [count]
    )
    conn.commit()
    return count


def sync_resume_versions(notion: Client, conn: sqlite3.Connection) -> int:
    """Sync resume versions between Notion and SQLite.

    This is bidirectional:
    1. Pull from Notion to SQLite (for metadata updates).
    2. Push from SQLite to Notion (for newly generated resumes).

    Returns:
        Number of records synced/pushed.
    """
    db_id = get_env("NOTION_RESUME_VERSIONS_DB_ID")
    ds_id = get_env("NOTION_RESUME_VERSIONS_DS_ID")

    # 1. Notion -> SQLite (Pull)
    results = _query_all_pages(notion, ds_id)

    for page in results:
        props = page["properties"]
        notion_id = page["id"]

        name = _extract_text(props.get("Name", {}).get("title", []))
        if not name:
            continue

        persona = _extract_text(props.get("Persona", {}).get("rich_text", []))
        output_dir = _extract_text(props.get("Output Directory", {}).get("rich_text", []))
        blob_url = props.get("Blob URL", {}).get("url")
        tracking_url = props.get("Tracking URL", {}).get("url")

        created_at_obj = props.get("Created At", {}).get("date") or {}
        created_at = created_at_obj.get("start")

        # Check if exists
        existing = conn.execute(
            "SELECT id FROM resume_versions WHERE notion_page_id = ?", [notion_id]
        ).fetchone()

        res_id = existing[0] if existing else str(uuid.uuid4())

        conn.execute(
            """INSERT INTO resume_versions (id, notion_page_id, name, persona, output_dir,
                                          blob_url, tracking_url, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(notion_page_id) DO UPDATE SET
               name=excluded.name, persona=excluded.persona, output_dir=excluded.output_dir,
               blob_url=excluded.blob_url, tracking_url=excluded.tracking_url,
               created_at=excluded.created_at""",
            [res_id, notion_id, name, persona, output_dir, blob_url, tracking_url, created_at],
        )

    # 2. SQLite -> Notion (Push)
    # Find records in SQLite that don't have a notion_page_id
    local_only = conn.execute(
        """SELECT id, name, persona, target_job_id, output_dir, blob_url, tracking_url, created_at
           FROM resume_versions WHERE notion_page_id IS NULL"""
    ).fetchall()

    for row in local_only:
        res_id, name, persona, target_job_id, output_dir, blob_url, tracking_url, created_at = row

        # Get target job title for Notion
        target_job_name = ""
        if target_job_id:
            job_row = conn.execute(
                "SELECT title FROM job_tracking WHERE id = ?", [target_job_id]
            ).fetchone()
            if job_row:
                target_job_name = job_row[0]

        # Notion expects ISO format for dates
        try:
            # If created_at is YYYY-MM-DD HH:MM:SS, convert to ISO
            if created_at and " " in created_at:
                created_at = created_at.replace(" ", "T")
        except:
            pass

        # Create page in Notion
        output_display = output_dir or ""
        if blob_url:
            output_display += f"\nBlob: {blob_url}"
        if tracking_url:
            output_display += f"\nTrack: {tracking_url}"

        new_page = notion.pages.create(
            parent={"database_id": db_id},
            properties={
                "Name": {"title": [{"text": {"content": name}}]},
                "Persona": {"rich_text": [{"text": {"content": persona}}]},
                "Target Job": {"rich_text": [{"text": {"content": target_job_name}}]},
                "Output Directory": {"rich_text": [{"text": {"content": output_display}}]},
                "Created At": {"date": {"start": created_at}} if created_at else None,
            },
        )

        # Update SQLite with notion_page_id
        conn.execute(
            "UPDATE resume_versions SET notion_page_id = ? WHERE id = ?",
            [new_page["id"], res_id],
        )
        print(f"Pushed {name} to Notion (Page ID: {new_page['id']})")

    conn.commit()

    # Update sync metadata
    total_count = conn.execute("SELECT count(*) FROM resume_versions").fetchone()[0]
    conn.execute(
        """INSERT INTO sync_metadata (table_name, last_sync_at, record_count)
           VALUES ('resume_versions', datetime('now'), ?)
           ON CONFLICT(table_name) DO UPDATE SET
           last_sync_at=datetime('now'), record_count=excluded.record_count""",
        [total_count],
    )
    conn.commit()

    return total_count


def sync_all() -> dict[str, int]:
    """Sync all Notion databases to SQLite.

    Returns:
        Dict mapping table names to record counts synced.
    """
    notion = get_notion_client()
    conn = get_db_connection()

    try:
        results = {}

        print("Syncing companies...")
        results["companies"] = sync_companies(notion, conn)
        print(f"  → {results['companies']} records")

        print("Syncing roles...")
        results["roles"] = sync_roles(notion, conn)
        print(f"  → {results['roles']} records")

        print("Syncing archetypes...")
        results["archetypes"] = sync_archetypes(notion, conn)
        print(f"  → {results['archetypes']} records")

        print("Syncing narratives...")
        results["narratives"] = sync_narratives(notion, conn)
        print(f"  → {results['narratives']} records")

        print("Syncing bullet variants...")
        results["bullet_variants"] = sync_bullet_variants(notion, conn)
        print(f"  → {results['bullet_variants']} records")

        print("Syncing achievements...")
        results["achievements"] = sync_achievements(notion, conn)
        print(f"  → {results['achievements']} records")

        print("Syncing job tracking...")
        results["job_tracking"] = sync_job_tracking(notion, conn)
        print(f"  → {results['job_tracking']} records")

        print("Syncing CRM contacts...")
        results["crm_contacts"] = sync_crm_contacts(notion, conn)
        print(f"  → {results['crm_contacts']} records")

        print("Syncing resume versions...")
        results["resume_versions"] = sync_resume_versions(notion, conn)
        print(f"  → {results['resume_versions']} records")

        print("Sync complete.")
        return results
    finally:
        conn.close()
