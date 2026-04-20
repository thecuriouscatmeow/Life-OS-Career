"""Render an existing resume variant to LaTeX without rebuilding from SQLite.

Use this for ALL re-renders after the initial build — format tweaks, spacing,
template changes, manual JSON edits. Only use render_resume.py when you need
to regenerate content from SQLite (new job target, achievement updates).

Usage:
    python scripts/render_tex.py pwc-associate-aiml
    python scripts/render_tex.py resume_variants/pwc-associate-aiml
    python scripts/render_tex.py resume_variants/pwc-associate-aiml/resume.json
    python scripts/render_tex.py pwc-associate-aiml --template v1
"""

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def resolve_paths(variant_arg: str) -> tuple[Path, Path]:
    """Resolve variant argument to (variant_dir, resume_json_path).

    Accepts:
    - Bare name (no '/') → resume_variants/{name}/resume.json
    - Path ending in resume.json → use directly
    - Path to a directory → {dir}/resume.json
    """
    p = Path(variant_arg)

    if not p.parts or (len(p.parts) == 1 and "/" not in variant_arg):
        # Bare name — treat as variant folder name
        variant_dir = PROJECT_ROOT / "resume_variants" / variant_arg
        resume_json = variant_dir / "resume.json"
    elif p.name == "resume.json":
        resume_json = p if p.is_absolute() else PROJECT_ROOT / p
        variant_dir = resume_json.parent
    else:
        # Directory path
        variant_dir = p if p.is_absolute() else PROJECT_ROOT / p
        resume_json = variant_dir / "resume.json"

    return variant_dir, resume_json


def find_logo(variant_dir: Path) -> str | None:
    """Check variant dir for logo.png then logo.jpg. Return just the filename."""
    for name in ("logo.png", "logo.jpg"):
        if (variant_dir / name).exists():
            return name
    return None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Re-render an existing resume variant to LaTeX (no SQLite access)."
    )
    parser.add_argument(
        "variant",
        help=(
            "Variant name (e.g. pwc-associate-aiml), path to variant dir, "
            "or full path to resume.json"
        ),
    )
    parser.add_argument(
        "--template",
        default="v1",
        help="Template version folder (default: v1)",
    )
    args = parser.parse_args()

    from src.resume_builder import prepare_template_data, render_latex

    # 1. Resolve paths
    variant_dir, resume_json = resolve_paths(args.variant)

    if not resume_json.exists():
        print(f"Error: resume.json not found at {resume_json}", file=sys.stderr)
        print(
            f"  Run 'python scripts/render_resume.py --variant {args.variant}' first "
            f"to generate a resume from SQLite.",
            file=sys.stderr,
        )
        sys.exit(1)

    # 2. Load resume.json
    resume = json.loads(resume_json.read_text(encoding="utf-8"))

    # 3. Find logo (relative filename for pdflatex resolution)
    logo_filename = find_logo(variant_dir)

    # 4. Prepare template data and render
    data = prepare_template_data(resume, logo_path=logo_filename)
    output_path = variant_dir / "resume.tex"
    render_latex("resume", data, output_path, template_version=args.template)

    # 5. Print summary
    experience = data.get("experience", [])
    rel_tex = output_path.relative_to(PROJECT_ROOT)
    rel_variant = variant_dir.relative_to(PROJECT_ROOT)

    print(f"\n✓ LaTeX rendered: {rel_tex}")
    print(f"  Roles: {len(experience)}")
    for exp in experience:
        company = exp.get("company", "Unknown")
        role = exp.get("role", "Unknown")
        bullets = exp.get("bullets", [])
        print(f"    · {company} / {role} — {len(bullets)} bullets")

    print(f"\nTo compile: cd {rel_variant} && pdflatex resume.tex")
    print("Or upload the folder to Overleaf.")


if __name__ == "__main__":
    main()
