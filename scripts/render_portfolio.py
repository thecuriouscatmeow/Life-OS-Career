"""Render a portfolio variant to LaTeX.

Builds from SQLite achievements → portfolio.json → renders .tex via Jinja2.
Logo is copied so the variant folder is self-contained for Overleaf.

Usage:
    python scripts/render_portfolio.py [--persona default] [--variant v2-backend-systems]
"""

import argparse
import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Per-company metadata for portfolio rendering (same pattern as render_resume.py)
COMPANY_META: dict[str, dict] = {
    "Medjeex Edutech Pvt Ltd": {
        "url": "https://medjeex.com/",
        "link_label": "medjeex.com",
        "location": "Delhi, India",
        "employment_type": "Full-time",
        "tech": ["Node.js", "React", "Redux", "MongoDB", "LangChain",
                 "Google AI", "JWT", "Razorpay", "AWS"],
    },
    "Ayla Voice Chat": {
        "url": "https://play.google.com/store/apps/details?id=com.aylavoice.chatapp",
        "link_label": "Google Play",
        "location": "Remote",
        "employment_type": "Freelance",
        "tech": ["Node.js", "MongoDB", "Event-Driven Architecture", "Agenda", "OAuth", "AWS"],
    },
    "ECOWELL Health & Beauty Pvt Ltd": {
        "url": "https://www.ecowellonline.com/",
        "link_label": "ecowellonline.com",
        "location": "Delhi, India",
        "employment_type": "Full-time",
        "tech": ["React", "Shopify (Liquid)", "Google Analytics", "Meta Pixel",
                 "Microsoft Clarity", "Atomic Design"],
    },
}

SKILLS: dict[str, list[str]] = {
    "Backend \\& Systems": [
        "Node.js", "MongoDB", "REST APIs", "Event-Driven Architecture",
        "WebSockets", "TCP/IP", "AWS", "Performance Optimisation",
    ],
    "Frontend": ["React", "Redux", "Shopify (Liquid)", "Atomic Design Systems"],
    "AI / Data": ["LangChain", "Google AI", "Analytics Pipelines", "Python", "SQLite"],
    "Languages": ["JavaScript", "Python", "MATLAB", "C", "C++"],
}


def _enrich_experience(experience: list[dict], escape_fn) -> list[dict]:
    """Add COMPANY_META fields and LaTeX-escape plain-text fields."""
    enriched = []
    for exp in experience:
        company = exp["company"]
        meta = COMPANY_META.get(company, {})
        enriched.append({
            **exp,
            "role": escape_fn(exp["role"]),
            "company": escape_fn(company),
            "company_url": meta.get("url") or exp.get("company_url"),
            "company_link_label": meta.get("link_label", "site"),
            "location": escape_fn(meta.get("location") or exp.get("location", "")),
            "employment_type": escape_fn(meta.get("employment_type") or exp.get("employment_type", "")),
            "tech": meta.get("tech") or exp.get("tech", []),
            "context": exp.get("context", ""),
            "bullets": [escape_fn(b) for b in exp.get("bullets", [])],
        })
    return enriched


def _enrich_projects(projects: list[dict], escape_fn) -> list[dict]:
    """LaTeX-escape plain-text fields in project entries."""
    return [
        {
            **p,
            "name": escape_fn(p.get("name", "")),
            "context": p.get("context", ""),
            "overview": p.get("overview", ""),
            "bullets": [escape_fn(b) for b in p.get("bullets", [])],
            "tech": p.get("tech", []),
        }
        for p in projects
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Render portfolio to LaTeX")
    parser.add_argument("--persona", default="default", help="Persona name")
    parser.add_argument("--variant", default=None, help="Output variant folder name")
    args = parser.parse_args()

    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")

    from src.portfolio_builder import build_portfolio
    from src.resume_builder import latex_escape, render_latex
    from src.utils import load_persona

    variant_name = args.variant or f"portfolio-{args.persona}"

    # 1. Build portfolio JSON
    portfolio = build_portfolio(
        persona_name=args.persona,
        variant_name=variant_name,
    )

    persona = load_persona(args.persona)

    # 2. Escape header plain-text fields
    raw_header = persona.get("header", {})
    header = {k: latex_escape(v) if isinstance(v, str) else v for k, v in raw_header.items()}

    # 3. Enrich experience and projects for LaTeX
    experience = _enrich_experience(portfolio.get("experience", []), latex_escape)
    projects = _enrich_projects(portfolio.get("projects", []), latex_escape)

    # 4. Build education
    education = []
    for edu in persona.get("education", []):
        institution = edu.get("institution", "")
        institution_short = None
        if "MAKAUT" in institution or "Cooch Behar" in institution:
            institution_short = "CGEC (MAKAUT)"
        education.append({
            "degree": edu.get("degree", ""),
            "institution": institution,
            "institution_short": institution_short,
            "cgpa": edu.get("cgpa"),
            "years": edu.get("years", ""),
        })

    data = {
        "header": header,
        "experience": experience,
        "projects": projects,
        "skills": SKILLS,
        "education": education,
    }

    # 5. Copy logo into variant dir
    variant_dir = PROJECT_ROOT / "portfolio_variants" / variant_name
    variant_dir.mkdir(parents=True, exist_ok=True)

    logo_src = PROJECT_ROOT / "data" / "brand" / "logo.jpg"
    logo_dst = variant_dir / "logo.jpg"
    if logo_src.exists():
        shutil.copy2(logo_src, logo_dst)
        print(f"Logo copied → {logo_dst}")
    else:
        print(f"Warning: logo not found at {logo_src}")

    # 6. Render LaTeX
    output_path = variant_dir / "portfolio.tex"
    render_latex("portfolio", data, output_path)
    print(f"✓ LaTeX rendered: {output_path}")
    print(f"  Experience roles: {len(experience)}")
    for exp in experience:
        print(f"    · {exp['company']} / {exp['role']} — {len(exp['bullets'])} bullets")
    print(f"  Project showcases: {len(projects)}")
    for proj in projects:
        print(f"    · {proj['name']} — {len(proj['bullets'])} bullets")
    print(f"\nTo compile: cd {variant_dir} && pdflatex portfolio.tex")
    print("Or upload the folder to Overleaf.")


if __name__ == "__main__":
    main()
