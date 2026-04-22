"""Portfolio generation — select achievements, assemble portfolio JSON.

The portfolio differs from a resume in two ways:
  - experience[].context: italic narrative line shown above bullets
  - projects[]: standalone showcases with an overview paragraph

Selection logic:
  1. Fetch achievements, same as resume (tag overlap + impact score).
  2. Split: achievements whose company appears in persona.portfolio_config.experience_companies
     go to experience; everything else goes to projects.
  3. Experience is grouped by role (same group_by_role() as resume_builder).
  4. Projects are assembled per achievement group (company+role key), limited by max_projects.
  5. Context lines come from persona.portfolio_config.experience_contexts; empty string if absent.
  6. Project overview comes from achievement situation/task fields if available.
"""

import json
import sqlite3
from pathlib import Path

from src.resume_builder import (
    fetch_achievements,
    group_by_role,
    derive_skills,
    get_db_connection,
)
from src.schema_validator import validate_or_raise
from src.utils import (
    generate_uuid,
    get_project_root,
    load_persona,
    now_iso,
    save_json,
)

VARIANTS_DIR = get_project_root() / "portfolio_variants"


def _fmt_date(iso: str | None) -> str:
    """Convert ISO date (YYYY-MM-DD) to 'Mon YYYY'. Returns 'Present' for None."""
    if not iso:
        return "Present"
    try:
        from datetime import datetime
        return datetime.strptime(iso[:7], "%Y-%m").strftime("%b %Y")
    except ValueError:
        return iso


def _split_experience_projects(
    achievements: list[dict],
    experience_companies: list[str],
) -> tuple[list[dict], list[dict]]:
    """Split achievements into two groups.

    Args:
        achievements: All candidate achievements.
        experience_companies: Company names to treat as work experience.

    Returns:
        (experience_achievements, project_achievements)
    """
    exp, proj = [], []
    exp_set = {c.lower() for c in experience_companies}
    for ach in achievements:
        if (ach.get("company") or "").lower() in exp_set:
            exp.append(ach)
        else:
            proj.append(ach)
    return exp, proj


def _build_project_entries(
    project_achievements: list[dict],
    max_projects: int,
) -> list[dict]:
    """Group project achievements by company+role and build project showcase entries.

    One project entry per company+role group. Overview is derived from the
    situation/task fields of the first achievement in the group (if available).
    """
    groups: dict[str, dict] = {}
    for ach in project_achievements:
        company = ach.get("company") or "Independent"
        role = ach.get("role") or "Project"
        key = f"{company}|{role}"

        if key not in groups:
            groups[key] = {
                "_company": company,
                "_role": role,
                "id": key.lower().replace(" ", "-").replace("|", "-"),
                "name": role,
                "context": company,
                "overview": ach.get("situation") or ach.get("task") or "",
                "bullets": [],
                "tech": set(),
                "start_date": ach.get("date_start"),
            }

        entry = groups[key]
        # v2: prefer querying the bullet_variants table (achievement_id FK) for rich bullets.
        # This reads the legacy bullet_variants JSON blob column — fallback for v1 data or when
        # the caller passes raw achievement rows without a DB connection.
        bullet_variants = ach.get("bullet_variants")
        if bullet_variants:
            variants = json.loads(bullet_variants) if isinstance(bullet_variants, str) else bullet_variants
            bullet = variants[0] if variants else f"{ach['action']} — {ach['result']}"
        else:
            bullet = ach.get("action", "")
        entry["bullets"].append(bullet)
        entry["tech"].update(ach.get("tags", []))

    # Finalize entries
    result = []
    for entry in groups.values():
        result.append({
            "id": entry["id"],
            "name": entry["name"],
            "context": entry["context"],
            "overview": entry["overview"],
            "bullets": entry["bullets"],
            "tech": sorted(entry["tech"]),
        })

    return result[:max_projects]


def _enrich_experience_entries(
    grouped_roles: list[dict],
    experience_contexts: dict[str, str],
) -> list[dict]:
    """Add context lines and format dates on grouped experience entries."""
    enriched = []
    for role in grouped_roles:
        company = role["company"]
        start = _fmt_date(role.get("start_date"))
        raw_end = role.get("end_date")
        end = _fmt_date(raw_end) if raw_end else "Present"
        dates = f"{start} \u2013 {end}" if start else end

        enriched.append({
            "role": role["role"],
            "company": company,
            "company_url": role.get("company_url"),
            "dates": dates,
            "location": role.get("location", ""),
            "employment_type": role.get("employment_type", ""),
            "context": experience_contexts.get(company, ""),
            "bullets": role["bullets"],
            "tech": role.get("tech", []),
        })
    return enriched


def build_portfolio(
    persona_name: str = "default",
    variant_name: str | None = None,
    showcase_tags: list[str] | None = None,
) -> dict:
    """Build a portfolio variant from SQLite achievements.

    Args:
        persona_name: Persona to use for filtering and config.
        variant_name: Output variant folder name. Auto-generated if None.
        showcase_tags: Override persona's showcase_tags for project filtering.

    Returns:
        Validated portfolio JSON dict.
    """
    persona = load_persona(persona_name)
    portfolio_cfg = persona.get("portfolio_config", {})
    conn = get_db_connection()

    try:
        experience_companies: list[str] = portfolio_cfg.get("experience_companies", [])
        experience_contexts: dict[str, str] = portfolio_cfg.get("experience_contexts", {})
        max_experience_roles: int = portfolio_cfg.get("max_experience_roles", 3)
        max_projects: int = portfolio_cfg.get("max_projects", 5)
        filter_tags = showcase_tags or portfolio_cfg.get("showcase_tags") or persona.get("priority_tags", [])

        # Fetch achievements (all, unfiltered first pass)
        all_achievements = fetch_achievements(
            conn,
            tags_filter=filter_tags or None,
            category_filter=persona.get("priority_categories"),
            min_impact=persona.get("min_impact_score", 5),
            limit=persona.get("max_achievements", 30),
        )

        if not all_achievements:
            raise ValueError(
                "No achievements found. Seed achievements first or lower min_impact_score."
            )

        # Split into experience vs project pools
        exp_achievements, proj_achievements = _split_experience_projects(
            all_achievements, experience_companies
        )

        # Build experience section (grouped by role, same as resume)
        style = {"max_roles": max_experience_roles, "max_bullets_per_role": 5}
        grouped = group_by_role(exp_achievements, style)
        experience = _enrich_experience_entries(grouped, experience_contexts)

        # Build project section
        projects = _build_project_entries(proj_achievements, max_projects)

        # Build skills from all achievements
        skills = derive_skills(all_achievements)

        # Assemble portfolio
        portfolio_id = generate_uuid()
        if not variant_name:
            variant_name = f"portfolio-{portfolio_id[:8]}"

        portfolio = {
            "id": portfolio_id,
            "name": variant_name,
            "persona": persona_name,
            "generated_at": now_iso(),
            "header": persona.get("header", {"name": "", "title": "", "email": ""}),
            "experience": experience,
            "projects": projects,
            "skills": skills,
            "education": persona.get("education", []),
            "metadata": {
                "achievement_count": len(all_achievements),
                "generation_timestamp": now_iso(),
            },
        }

        # Validate
        validate_or_raise(portfolio, "portfolio")

        # Save
        variant_dir = VARIANTS_DIR / variant_name
        variant_dir.mkdir(parents=True, exist_ok=True)
        save_json(portfolio, variant_dir / "portfolio.json")

        print(f"Portfolio variant created: {variant_dir / 'portfolio.json'}")
        return portfolio

    finally:
        conn.close()
