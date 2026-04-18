"""Render a resume variant to LaTeX.

Builds from SQLite achievements → assembles template data → renders .tex.
Logo is copied to the output folder so the variant is self-contained for Overleaf.

Usage:
    python scripts/render_resume.py [--persona default] [--variant v3-backend-systems]
"""

import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Per-company metadata not stored in achievements (url, location, employment_type, tech)
# Ordered as they should appear on the resume (most recent first)
COMPANY_META: dict[str, dict] = {
    "ECOWELL Health & Beauty Pvt Ltd": {
        "url": "https://www.ecowellonline.com/",
        "link_label": "ecowellonline.com",
        "location": "Delhi, India",
        "employment_type": "Full-time",
        "tech": ["React", "Shopify (Liquid)", "Google Analytics", "Meta Pixel",
                 "Microsoft Clarity", "Atomic Design"],
    },
    "Ayla Voice Chat": {
        "url": "https://play.google.com/store/apps/details?id=com.aylavoice.chatapp",
        "link_label": "Google Play",
        "location": "Remote",
        "employment_type": "Freelance",
        "tech": ["Node.js", "MongoDB", "Event-Driven Architecture", "Agenda", "OAuth", "AWS"],
    },
    "Medjeex Edutech Pvt Ltd": {
        "url": "https://medjeex.com/",
        "link_label": "medjeex.com",
        "location": "Delhi, India",
        "employment_type": "Full-time",
        "tech": ["Node.js", "React", "Redux", "MongoDB", "LangChain",
                 "Google AI", "JWT", "Razorpay", "AWS"],
    },
    "Freelance — Hedge Fund Client": {
        "url": None,
        "link_label": None,
        "location": "Remote",
        "employment_type": "Freelance",
        "tech": ["Python", "MATLAB", "WebSockets", "TCP/IP", "MessagePack"],
    },
}

# Presentation-ready skills dict (overrides the raw tag-derived output from derive_skills)
# Key = section label, value = ordered list of display names
SKILLS: dict[str, list[str]] = {
    "Backend \\& Systems": [
        "Node.js", "MongoDB", "REST APIs", "Event-Driven Architecture",
        "WebSockets", "TCP/IP", "AWS", "Performance Optimisation",
    ],
    "Frontend": ["React", "Redux", "Shopify (Liquid)", "Atomic Design Systems"],
    "AI / Data": ["LangChain", "Google AI", "Analytics Pipelines", "Python", "SQLite"],
    "Languages": ["JavaScript", "Python", "MATLAB", "C", "C++"],
}


def _fmt_date(iso: str | None) -> str:
    """Convert ISO date string (YYYY-MM-DD) to 'Mon YYYY'. Returns 'Present' for None."""
    if not iso:
        return "Present"
    try:
        return datetime.strptime(iso[:7], "%Y-%m").strftime("%b %Y")
    except ValueError:
        return iso


def _enrich_experience(experience: list[dict], escape_fn) -> list[dict]:
    """Add template-required fields to each experience dict from COMPANY_META.

    Sorts roles by start_date descending (most recent first) before enriching.
    Applies latex_escape to all plain-text fields to prevent compilation errors
    from special characters like & in company names.
    """
    def _sort_key(r: dict) -> str:
        return r.get("start_date") or "0000-00-00"

    sorted_exp = sorted(experience, key=_sort_key, reverse=True)

    enriched = []
    for job in sorted_exp:
        company = job["company"]
        meta = COMPANY_META.get(company, {})
        start = _fmt_date(job.get("start_date"))
        end = _fmt_date(job.get("end_date"))
        enriched.append({
            **job,
            "role": escape_fn(job["role"]),
            "company": escape_fn(company),
            "company_url": meta.get("url"),
            "company_link_label": meta.get("link_label", "site"),
            "dates": f"{start} \u2013 {end}",
            "location": escape_fn(meta.get("location", "")),
            "employment_type": escape_fn(meta.get("employment_type") or ""),
            "tech": meta.get("tech", []),
            "bullets": job.get("bullets", []),
        })
    return enriched


def _build_education(persona: dict, escape_fn) -> list[dict]:
    """Normalise education list for template and escape LaTeX characters."""
    out = []
    for edu in persona.get("education", []):
        institution = edu.get("institution", "")
        # Shorten long institution names for the right-column display
        institution_short = None
        if "MAKAUT" in institution or "Cooch Behar" in institution:
            institution_short = "CGEC (MAKAUT)"
        out.append({
            "degree": escape_fn(edu.get("degree", "")),
            "institution": escape_fn(institution),
            "institution_short": escape_fn(institution_short) if institution_short else None,
            "cgpa": edu.get("cgpa"),
            "years": edu.get("years", ""),
        })
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Render resume to LaTeX")
    parser.add_argument("--persona", default="default", help="Persona name")
    parser.add_argument("--variant", default=None, help="Output variant folder name")
    parser.add_argument("--template", default="v1", help="Template version (v1, v1.1, etc)")
    parser.add_argument("--job-id", default=None, help="Target job ID for tailoring")
    args = parser.parse_args()

    # Late imports so PROJECT_ROOT / .env loads correctly when run from project root
    from src.resume_builder import build_resume, latex_escape, render_latex
    from src.utils import load_persona

    variant_name = args.variant or f"v3-{args.persona}"

    # 1. Build resume JSON from SQLite
    resume = build_resume(
        persona_name=args.persona,
        target_job_id=args.job_id,
        variant_name=variant_name,
    )

    persona = load_persona(args.persona)

    # 2. Assemble template data dict
    # Escape all plain-text header fields (& in title, etc.)
    raw_header = persona.get("header", {})
    header = {k: latex_escape(v) if isinstance(v, str) else v for k, v in raw_header.items()}

    experience = _enrich_experience(resume["experience"], latex_escape)
    education = _build_education(persona, latex_escape)

    data = {
        "header": header,
        "experience": experience,
        "skills": SKILLS,
        "education": education,
        "projects": resume.get("projects", []),
    }

    # 3. Copy logo into output dir (so the variant is self-contained for Overleaf)
    variant_dir = PROJECT_ROOT / "resume_variants" / variant_name
    variant_dir.mkdir(parents=True, exist_ok=True)

    logo_src = PROJECT_ROOT / "data" / "brand" / "logo.jpg"
    logo_dst = variant_dir / "logo.jpg"
    if logo_src.exists():
        shutil.copy2(logo_src, logo_dst)
        print(f"Logo copied → {logo_dst}")
    else:
        print(f"Warning: logo not found at {logo_src}")

    # 4. Render LaTeX
    output_path = variant_dir / "resume.tex"
    render_latex("resume", data, output_path, template_version=args.template)
    print(f"✓ LaTeX rendered: {output_path}")
    print(f"  Roles: {len(experience)}")
    for exp in experience:
        print(f"    · {exp['company']} / {exp['role']} ({exp['dates']}) — {len(exp['bullets'])} bullets")
    print(f"\nTo compile: cd {variant_dir} && pdflatex resume.tex")
    print("Or upload the folder to Overleaf.")


if __name__ == "__main__":
    main()
