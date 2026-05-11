"""Post-build resume auditor.

Catches common issues before the user sees them in Overleaf:
- Generic header titles
- Skills dumps / unsegmented skills
- Wrong chronological order
- Empty projects
- Raw fallback bullets (no LaTeX formatting)

Usage (standalone):
    python src/resume_auditor.py resume_variants/pwc-associate-aiml/resume.json
"""

GENERIC_TITLES = {
    "Backend & Systems Engineer", "Backend Engineer", "Software Engineer",
    "Full Stack Developer", "Full-Stack Engineer", "Software Developer", "Web Developer",
}


def audit_resume(resume: dict, job_tags: list[str] | None = None) -> list[str]:
    """Run 6-point audit on a resume dict. Returns list of warning strings (empty = clean)."""
    warnings: list[str] = []

    # Check 1 — Generic title
    title = resume.get("header", {}).get("title", "")
    if title in GENERIC_TITLES:
        warnings.append(f"Generic header title: '{title}' — tailor to target role")

    # Check 2 — Skills dump (>15 items in any category)
    # Defensive: handle legacy list-format skills by normalizing to dict
    skills = resume.get("skills", {})
    if isinstance(skills, list):
        skills = {"all": skills}
    for category, items in skills.items():
        if isinstance(items, list) and len(items) > 15:
            warnings.append(f"Skills dump: '{category}' has {len(items)} items (max 15 recommended)")

    # Check 3 — Unsegmented skills (only "Technologies" category)
    # Defensive: handle legacy list-format skills by normalizing to dict
    skills = resume.get("skills", {})
    if isinstance(skills, list):
        skills = {"all": skills}
    skills_keys = list(skills.keys())
    if skills_keys == ["Technologies"]:
        warnings.append("Skills not segmented: only 'Technologies' category — add domain-specific categories")

    # Check 4 — Chronological order (most recent start_date first)
    experience = resume.get("experience", [])
    dates = [e.get("start_date") or "0000-00-00" for e in experience]
    for i in range(len(dates) - 1):
        if dates[i] < dates[i + 1]:
            warnings.append(
                f"Experience not reverse-chronological: "
                # v2: experience entries are built from roles table (role.company_name);
                # the 'company' key here comes from the rendered resume.json, not the raw
                # achievements row — so this is already reading the correct output field.
                f"'{experience[i].get('company')}' ({dates[i]}) before "
                f"'{experience[i+1].get('company')}' ({dates[i+1]})"
            )

    # Check 5 — Empty projects
    if resume.get("projects") == []:
        warnings.append("Projects section is empty — add at least one project")

    # Check 6 — Raw fallback bullets (no LaTeX formatting)
    for role in resume.get("experience", []):
        for bullet in role.get("bullets", []):
            if isinstance(bullet, str) and "\\" not in bullet and len(bullet) > 40:
                warnings.append(
                    # v2: 'company' here is from the rendered resume.json experience entry,
                    # populated from roles table during build — not the raw achievement field.
                    f"Raw fallback bullet at '{role.get('company')}': '{bullet[:60]}...'"
                )

    return warnings


if __name__ == "__main__":
    import argparse
    import json
    import sys
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Audit a resume.json for common issues")
    parser.add_argument("resume_json", help="Path to resume.json")
    args = parser.parse_args()
    resume = json.loads(Path(args.resume_json).read_text())
    warnings = audit_resume(resume)
    if warnings:
        print(f"AUDIT: {len(warnings)} warning(s):")
        for w in warnings:
            print(f"  \u26a0 {w}")
        sys.exit(1)
    else:
        print("AUDIT: Clean \u2713")
        sys.exit(0)
