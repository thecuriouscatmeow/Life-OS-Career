"""Resume generation — select achievements, assemble resume JSON, and render LaTeX."""

import json
import re
import sqlite3
from pathlib import Path

from src.schema_validator import validate_or_raise
from src.utils import (
    generate_uuid,
    get_project_root,
    load_persona,
    load_style_guide,
    now_iso,
    save_json,
)

DB_PATH = get_project_root() / "db" / "career.db"
VARIANTS_DIR = get_project_root() / "resume_variants"
TEMPLATES_DIR = get_project_root() / "templates"

# LaTeX special characters that must be escaped in plain text fields
_LATEX_ESCAPE_MAP = str.maketrans({
    "&":  r"\&",
    "%":  r"\%",
    "$":  r"\$",
    "#":  r"\#",
    "_":  r"\_",
    "~":  r"\~{}",
    "^":  r"\^{}",
    "\\": r"\textbackslash{}",
})


def get_db_connection() -> sqlite3.Connection:
    """Get a SQLite connection with row factory."""
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. "
            f"Run 'python scripts/init_sqlite.py' first."
        )
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def fetch_achievements(
    conn: sqlite3.Connection,
    tags_filter: list[str] | None = None,
    category_filter: list[str] | None = None,
    min_impact: int = 1,
    limit: int = 50,
    archetype: dict | None = None,
) -> list[dict]:
    """Fetch achievements from SQLite with optional filters.

    When archetype is provided, the base query joins roles and companies to
    populate role_title, company_name, role_start_date, role_end_date, and
    role_location.  Tag scoring uses archetype tag_weights instead of flat
    overlap when both archetype and tags_filter are supplied.
    """
    if archetype is not None:
        # Extended query: join roles + companies for FK-based fields
        query = (
            "SELECT a.*, "
            "r.title AS role_title, r.start_date AS role_start_date, "
            "r.end_date AS role_end_date, r.location AS role_location, "
            "r.employment_type AS role_employment_type, "
            "c.name AS company_name "
            "FROM achievements a "
            "LEFT JOIN roles r ON a.role_id = r.id "
            "LEFT JOIN companies c ON r.company_id = c.id "
            "WHERE a.impact_score >= ?"
        )
    else:
        query = "SELECT * FROM achievements WHERE impact_score >= ?"

    params: list = [min_impact]

    if category_filter:
        placeholders = ", ".join("?" for _ in category_filter)
        query += f" AND a.category IN ({placeholders})" if archetype is not None else f" AND category IN ({placeholders})"
        params.extend(category_filter)

    query += " ORDER BY a.impact_score DESC, a.updated_at DESC" if archetype is not None else " ORDER BY impact_score DESC, updated_at DESC"
    query += f" LIMIT {limit}"

    cursor = conn.execute(query, params)
    rows = cursor.fetchall()

    achievements = []
    for row in rows:
        achievement = dict(row)

        # Get tags for this achievement
        tag_cursor = conn.execute(
            "SELECT t.name FROM tags t "
            "JOIN achievement_tags at ON t.id = at.tag_id "
            "WHERE at.achievement_id = ?",
            [achievement["id"]],
        )
        achievement["tags"] = [r["name"] for r in tag_cursor.fetchall()]
        achievements.append(achievement)

    # If tags_filter is set, score and re-sort
    if tags_filter:
        tags_set = set(tags_filter)
        if archetype is not None:
            # Weighted scoring using archetype tag_weights
            tag_weights = archetype.get("tag_weights", {})
            if isinstance(tag_weights, str):
                tag_weights = json.loads(tag_weights)
            for ach in achievements:
                ach["_tag_score"] = sum(
                    tag_weights.get(tag, 1.0) for tag in ach["tags"] if tag in tags_set
                )
        else:
            # Flat overlap scoring
            for ach in achievements:
                ach["_tag_score"] = len(set(ach["tags"]) & tags_set)
        achievements.sort(key=lambda a: (a["_tag_score"], a["impact_score"]), reverse=True)
        # Clean up internal field
        for ach in achievements:
            del ach["_tag_score"]

    return achievements


def fetch_job_tags(conn: sqlite3.Connection, job_id: str) -> list[str]:
    """Fetch tags for a specific job."""
    cursor = conn.execute(
        "SELECT t.name FROM tags t "
        "JOIN job_tags jt ON t.id = jt.tag_id "
        "WHERE jt.job_id = ?",
        [job_id],
    )
    return [row["name"] for row in cursor.fetchall()]


def _dates_overlap(start1: str | None, end1: str | None, start2: str | None, end2: str | None, tolerance_months: int = 1) -> bool:
    """Return True if two date ranges overlap or are within tolerance_months of each other.

    None end_date means "Present" (treated as today for comparison purposes).
    Dates are ISO strings (YYYY-MM-DD or YYYY-MM).
    """
    from datetime import date

    def _parse(d: str | None) -> date:
        if d is None:
            return date.today()
        try:
            parts = d[:7].split("-")
            return date(int(parts[0]), int(parts[1]), 1)
        except (ValueError, IndexError):
            return date.today()

    s1, e1 = _parse(start1), _parse(end1)
    s2, e2 = _parse(start2), _parse(end2)

    # Ranges overlap if one starts before the other ends (with tolerance)
    from datetime import timedelta
    tolerance = timedelta(days=tolerance_months * 31)
    return s1 <= e2 + tolerance and s2 <= e1 + tolerance


def group_by_role(
    achievements: list[dict],
    style: dict,
    conn: sqlite3.Connection | None = None,
    target_job_tags: list[str] | None = None,
) -> list[dict]:
    """Group achievements by company+role for the experience section.

    If two different roles share the same company and overlapping/same date range
    (within 1 month tolerance), they are merged into a combined role title
    ("Role A / Role B") to avoid showing the same company twice.

    Args:
        achievements: List of achievement dicts with tags.
        style: Style guide dict with max_roles, max_bullets_per_role, max_tech_per_role.
        conn: Optional SQLite connection — used to look up bullet text from
              bullet_variants table. Falls back to JSON blob / action field if None.
        target_job_tags: Optional list of tags to filter/rank tech by; if provided,
                        each role's tech is ranked by overlap. Tech is ALWAYS limited to max_tech_per_role.
    """
    max_roles = style.get("max_roles", 4)
    max_bullets = style.get("max_bullets_per_role", 5)
    max_tech_per_role = style.get("max_tech_per_role", 8)

    roles: dict[str, dict] = {}
    for ach in achievements:
        # Support both v2 FK fields and legacy TEXT fields
        company = ach.get("company_name") or ach.get("company", "Unknown")
        role = ach.get("role_title") or ach.get("role", "Unknown")
        key = f"{company}|{role}"

        if key not in roles:
            # Check if there's an existing entry for the same company with an overlapping date range
            # If so, merge this role into that entry instead of creating a separate one.
            merged_key = None
            for existing_key, existing_entry in roles.items():
                if (
                    existing_entry["company"] == company
                    and existing_entry["role"] != role
                    and _dates_overlap(
                        existing_entry["start_date"], existing_entry["end_date"],
                        ach.get("role_start_date") or ach.get("date_start"),
                        ach.get("role_end_date") or ach.get("date_end"),
                    )
                ):
                    # Merge: combine role titles if not already combined
                    existing_roles = existing_entry["role"].split(" / ")
                    if role not in existing_roles:
                        existing_entry["role"] = existing_entry["role"] + " / " + role
                    # Point this key to the existing entry
                    roles[key] = existing_entry
                    merged_key = key
                    break

            if merged_key is None:
                ach_start = ach.get("role_start_date") or ach.get("date_start", "")
                ach_end = ach.get("role_end_date") or ach.get("date_end")
                roles[key] = {
                    "company": company,
                    "role": role,
                    "start_date": ach_start,
                    "end_date": ach_end,
                    "bullets": [],
                    "achievement_ids": [],
                    "_tags": set(),
                }

        role_entry = roles[key]
        # Collect all tags across achievements for tech derivation
        role_entry["_tags"].update(ach.get("tags", []))

        if len(role_entry["bullets"]) < max_bullets:
            # Try bullet_variants table first (v2), fall back to JSON blob / action field
            bullet: dict | str
            if conn is not None:
                bv = conn.execute(
                    "SELECT text, bold_spans FROM bullet_variants "
                    "WHERE achievement_id = ? "
                    "ORDER BY last_used_at DESC NULLS LAST, rowid ASC LIMIT 1",
                    [ach["id"]],
                ).fetchone()
                if bv:
                    bullet = {
                        "text": bv["text"],
                        "bold_spans": json.loads(bv["bold_spans"] or "[]"),
                    }
                else:
                    bullet_variants_blob = ach.get("bullet_variants")
                    if bullet_variants_blob:
                        variants = (
                            json.loads(bullet_variants_blob)
                            if isinstance(bullet_variants_blob, str)
                            else bullet_variants_blob
                        )
                        bullet = variants[0] if variants else ach.get("action", "")
                    else:
                        bullet = ach.get("action", "")
            else:
                bullet_variants_blob = ach.get("bullet_variants")
                if bullet_variants_blob:
                    variants = (
                        json.loads(bullet_variants_blob)
                        if isinstance(bullet_variants_blob, str)
                        else bullet_variants_blob
                    )
                    bullet = variants[0] if variants else ach.get("action", "")
                else:
                    bullet = ach.get("action", "")

            # Pass dict bullets through unchanged — template handles both str and
            # {text, bold_spans} via the `((* if bullet is string *))` branch.
            role_entry["bullets"].append(bullet)
            role_entry["achievement_ids"].append(ach["id"])

            # Expand date range
            ach_start = ach.get("role_start_date") or ach.get("date_start")
            ach_end = ach.get("role_end_date") or ach.get("date_end")
            if ach_start and (
                not role_entry["start_date"] or ach_start < role_entry["start_date"]
            ):
                role_entry["start_date"] = ach_start
            # Expand end date (None means Present, which always wins)
            if role_entry["end_date"] is not None:
                if ach_end is None:
                    role_entry["end_date"] = None
                elif ach_end > role_entry["end_date"]:
                    role_entry["end_date"] = ach_end

    # Deduplicate: multiple keys may point to the same merged entry object.
    # Use id() to find unique entries.
    seen_ids: set[int] = set()
    unique_roles: list[dict] = []
    for entry in roles.values():
        if id(entry) not in seen_ids:
            seen_ids.add(id(entry))
            unique_roles.append(entry)

    # Finalize: convert tag sets to tech lists, filtering and ranking by target job tags if provided
    for r in unique_roles:
        all_tags = r.pop("_tags")

        # Calculate frequency for this role's achievements (match by company, any of the merged roles)
        merged_role_names = set(r["role"].split(" / "))
        tag_freq: dict[str, int] = {}
        for ach in achievements:
            ach_company = ach.get("company_name") or ach.get("company", "")
            ach_role = ach.get("role_title") or ach.get("role", "")
            if ach_company == r["company"] and ach_role in merged_role_names:
                for tag in ach.get("tags", []):
                    tag_freq[tag] = tag_freq.get(tag, 0) + 1

        if target_job_tags and len(target_job_tags) > 0:
            # Rank tags: prioritize job matches, then by frequency within this role
            job_tag_set = set(target_job_tags)
            ranked_tags = sorted(
                all_tags,
                key=lambda tag: (1 if tag in job_tag_set else 0, tag_freq.get(tag, 0)),
                reverse=True,
            )
            r["tech"] = sorted(ranked_tags[:max_tech_per_role])
        else:
            # No target job — rank by frequency within this role's achievements
            ranked_tags = sorted(tag_freq.keys(), key=lambda t: tag_freq[t], reverse=True)
            r["tech"] = sorted(ranked_tags[:max_tech_per_role])

    # Sort reverse-chronologically by end_date (None = current role = appears FIRST)
    def _end_date_key(role: dict) -> str:
        end = role.get("end_date")
        return "9999-99" if end is None else end

    sorted_roles = sorted(unique_roles, key=_end_date_key, reverse=True)
    return sorted_roles[:max_roles]


def derive_skills(achievements: list[dict], target_job_tags: list[str] | None = None, max_skills: int = 15) -> dict[str, list[str]]:
    """Derive curated skills summary from achievements' tags.

    Args:
        achievements: List of achievement dicts with tags.
        target_job_tags: Optional list of job tags to rank/filter by.
                        If provided, skills are ranked by: (1) direct match in job tags,
                        then (2) frequency in achievements.
        max_skills: Maximum number of skills in Technologies section (always enforced).

    Returns:
        Dict with "Technologies" key mapping to a ranked list of skills.
    """
    all_tags = set()
    tag_frequency = {}
    for ach in achievements:
        for tag in ach.get("tags", []):
            all_tags.add(tag)
            tag_frequency[tag] = tag_frequency.get(tag, 0) + 1

    if target_job_tags and all_tags:
        # Rank tags: prioritize direct matches in job_tags, then by frequency
        job_tag_set = set(target_job_tags)
        is_job_match = lambda tag: 1 if tag in job_tag_set else 0
        ranked_tags = sorted(
            all_tags,
            key=lambda tag: (is_job_match(tag), tag_frequency.get(tag, 0)),
            reverse=True
        )
        # Limit to max_skills, then sort for consistency
        return {"Technologies": sorted(ranked_tags[:max_skills])}
    else:
        # No target job — rank by frequency across achievements, limit to max_skills
        ranked_tags = sorted(tag_frequency.keys(), key=lambda t: tag_frequency[t], reverse=True)
        return {"Technologies": sorted(ranked_tags[:max_skills])}


def build_resume(
    persona_name: str = "default",
    target_job_id: str | None = None,
    variant_name: str | None = None,
    target_job_tags: list[str] | None = None,
) -> dict:
    """Build a resume variant.

    Args:
        persona_name: Name of persona to use for filtering.
        target_job_id: Optional job ID to tailor the resume to (queries DB for tags).
        variant_name: Name for the output variant folder.
        target_job_tags: Optional list of job tags to tailor skills and roles by.
                        Used directly if provided; overrides target_job_id.

    Returns:
        The validated resume JSON dict.
    """
    persona = load_persona(persona_name)
    style = load_style_guide("resume")
    conn = get_db_connection()

    try:
        # Determine filter tags
        job_tags = target_job_tags or []
        if not job_tags and target_job_id:
            job_tags = fetch_job_tags(conn, target_job_id)

        filter_tags = job_tags or persona.get("priority_tags", [])

        # Fetch and score achievements
        achievements = fetch_achievements(
            conn,
            tags_filter=filter_tags or None,
            category_filter=persona.get("priority_categories"),
            min_impact=persona.get("min_impact_score", 5),
            limit=persona.get("max_achievements", 15),
        )

        if not achievements:
            raise ValueError(
                "No achievements found matching the criteria. "
                "Import achievements first (Phase 2) or lower the min_impact_score in persona."
            )

        # Build experience section
        experience = group_by_role(achievements, style, conn=conn, target_job_tags=job_tags or None)

        # Derive skills (curated by job relevance if target job exists)
        skills = derive_skills(achievements, target_job_tags=job_tags or None, max_skills=15)

        # Build resume structure
        resume_id = generate_uuid()
        if not variant_name:
            variant_name = f"resume-{resume_id[:8]}"

        resume = {
            "id": resume_id,
            "name": variant_name,
            "persona": persona_name,
            "target_job_id": target_job_id,
            "header": persona.get("header", {"name": ""}),
            "experience": experience,
            "education": persona.get("education", []),
            "skills": skills,
            "certifications": persona.get("certifications", []),
            "projects": [],
            "metadata": {
                "generation_timestamp": now_iso(),
                "achievement_count": len(achievements),
                "tag_coverage": {},
            },
            "created_at": now_iso(),
        }

        # Calculate tag coverage if we have a target job
        if job_tags:
            covered = set()
            for ach in achievements:
                covered.update(set(ach.get("tags", [])) & set(job_tags))
            resume["metadata"]["tag_coverage"] = {
                tag: 1.0 if tag in covered else 0.0 for tag in job_tags
            }

        # Validate
        validate_or_raise(resume, "resume_version")

        # Validate skills structure before rendering
        skills = resume.get("skills", {})
        if not isinstance(skills, dict):
            raise ValueError(
                f"Resume skills must be a dict with categories, not {type(skills).__name__}. "
                f"Expected: {{'languages': [...], 'frameworks': [...], ...}}"
            )
        if not skills:
            raise ValueError("Resume skills dict must have at least one category")
        for category, items in skills.items():
            if not isinstance(items, list):
                raise ValueError(
                    f"Skills category '{category}' must be a list, got {type(items).__name__}"
                )
            if len(items) == 0:
                raise ValueError(f"Skills category '{category}' cannot be empty")
            if len(items) > 15:
                raise ValueError(f"Skills category '{category}' has {len(items)} items (max 15)")

        # Save to variant directory
        variant_dir = VARIANTS_DIR / variant_name
        variant_dir.mkdir(parents=True, exist_ok=True)
        save_json(resume, variant_dir / "resume.json")

        # Persist to database
        persist_resume_version(conn, resume, str(variant_dir.relative_to(get_project_root())))

        print(f"Resume variant created: {variant_dir / 'resume.json'}")
        return resume

    finally:
        conn.close()


def persist_resume_version(conn: sqlite3.Connection, resume: dict, output_dir: str):
    """Persist a resume variant metadata to the resume_versions table."""
    conn.execute(
        """INSERT OR REPLACE INTO resume_versions (
            id, name, persona, target_job_id, output_dir, created_at
        ) VALUES (?, ?, ?, ?, ?, ?)""",
        (
            resume["id"],
            resume["name"],
            resume["persona"],
            resume.get("target_job_id"),
            output_dir,
            resume.get("created_at") or now_iso(),
        ),
    )
    conn.commit()


def _format_date(iso_date: str | None) -> str:
    """Convert ISO date string (YYYY-MM-DD or YYYY-MM) to 'Mon YYYY' format."""
    if not iso_date:
        return ""
    try:
        from datetime import date
        parts = iso_date[:7].split("-")
        d = date(int(parts[0]), int(parts[1]), 1)
        return d.strftime("%b %Y")
    except (ValueError, IndexError, AttributeError):
        return iso_date


def prepare_template_data(resume: dict, logo_path: str | None = None) -> dict:
    """Convert build_resume() output into the data dict expected by the LaTeX template.

    Args:
        resume: Output dict from build_resume().
        logo_path: Absolute path to the logo file. Overrides header.logo_path if given.

    Returns:
        Template-ready data dict with header, experience, skills, education, projects.
    """
    header = resume["header"].copy()
    if logo_path:
        header["logo_path"] = logo_path

    experience = []
    for role in resume.get("experience", []):
        start = _format_date(role.get("start_date"))
        raw_end = role.get("end_date")
        end = _format_date(raw_end) if raw_end else "Present"
        dates = f"{start} \u2013 {end}" if start else end

        experience.append({
            "role": role["role"],
            "company": role["company"],
            "company_url": role.get("company_url"),
            "dates": dates,
            "location": role.get("location", ""),
            "employment_type": role.get("employment_type"),
            "bullets": role["bullets"],
            "tech": role.get("tech", []),
        })

    return {
        "header": header,
        "experience": experience,
        "skills": resume.get("skills", {}),
        "education": resume.get("education", []),
        "projects": resume.get("projects", []),
    }


def latex_escape(text: str) -> str:
    """Escape plain-text strings for safe LaTeX inclusion.

    Do NOT call this on strings that already contain LaTeX commands.
    Bullets and summaries come pre-formatted with LaTeX — pass them through raw.
    Only call on plain fields: name, company, location, dates, email, phone, etc.
    """
    return str(text).translate(_LATEX_ESCAPE_MAP)


def bold_apply(text: str, spans: list | None) -> str:
    """Wrap each span in \\textbf{} within text.

    Spans can be either:
    - List of [start, end] indices: [[9, 39], [112, 147]]
    - List of substrings: ["substring1", "substring2"]

    Processes longest-first to handle overlapping cases correctly.
    """
    if not spans:
        return text

    result = text

    # Check if spans are indices (list of lists) or substrings (list of strings)
    if spans and isinstance(spans[0], (list, tuple)):
        # Spans are [start, end] indices—convert to substrings and apply reverse order
        substrings = [(text[start:end], start, end) for start, end in spans if start >= 0 and end <= len(text)]
        # Sort by start position descending to avoid position shifts
        for substring, start, end in sorted(substrings, key=lambda x: x[1], reverse=True):
            if substring:
                result = result[:start] + f"\\textbf{{{substring}}}" + result[end:]
    else:
        # Spans are substrings—process longest-first
        for span in sorted(spans, key=len, reverse=True):
            if span and isinstance(span, str) and span in result:
                result = result.replace(span, f"\\textbf{{{span}}}", 1)

    return result


def _get_jinja_env(template_type: str, version: str = "v1"):
    """Build a Jinja2 Environment configured for LaTeX (custom delimiters)."""
    try:
        import jinja2
    except ImportError:
        raise ImportError(
            "jinja2 is required for LaTeX rendering. "
            "Run: pip install jinja2"
        )

    template_dir = TEMPLATES_DIR / template_type / version
    if not template_dir.exists():
        raise FileNotFoundError(
            f"Template not found: {template_dir}. "
            f"Expected a versioned template folder at templates/{template_type}/{version}/"
        )

    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(str(template_dir)),
        variable_start_string="(((",
        variable_end_string=")))",
        block_start_string="((*",
        block_end_string="*))",
        comment_start_string="((#",
        comment_end_string="#))",
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
        autoescape=False,  # LaTeX — do NOT HTML-escape
    )

    # Register the latex_escape filter so templates can use (((var | latex_escape)))
    env.filters["latex_escape"] = latex_escape
    env.filters["bold_apply"] = bold_apply

    return env


def render_latex(
    template_type: str,
    data: dict,
    output_path: Path,
    template_version: str = "v1",
) -> Path:
    """Render a Jinja2 LaTeX template with data and write the .tex file.

    Args:
        template_type: One of "resume", "portfolio", "cover_letter".
        data: Dict matching the template's required_data_keys (see meta.json).
        output_path: Where to write the rendered .tex file.
        template_version: Template version folder (default "v1").

    Returns:
        Path to the written .tex file.

    IMPORTANT for resume rendering:
        - data['header']['title'] MUST be set to the target job's title (from job_applications.title in SQLite)
        - This ensures the resume header always matches the position being applied for
        - Do NOT use a hardcoded title like "Backend Systems Engineer" or "Software Engineer"
        - Always pull the job title dynamically from the job record
    """
    env = _get_jinja_env(template_type, template_version)
    template_file = f"{template_type}.tex.j2"
    template = env.get_template(template_file)
    rendered = template.render(**data)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(rendered, encoding="utf-8")
    print(f"LaTeX rendered: {output_path}")
    return output_path
