"""Step 19 — Test render: SQLite achievements → resume.json → resume.tex.

Verifies the full rendering pipeline end-to-end.
Run: python scripts/test_render.py
"""

import sys
from pathlib import Path

# Ensure project root is on sys.path when script is run directly
_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from src.resume_builder import build_resume, prepare_template_data, render_latex
from src.utils import get_project_root

VARIANT_NAME = "test-render-step19"


def main() -> None:
    root = get_project_root()
    output_dir = root / "resume_variants" / VARIANT_NAME

    print("Step 19 — Test render")
    print("=" * 50)

    # 1. Build resume from SQLite
    print("\n[1/3] Building resume from SQLite...")
    resume = build_resume(persona_name="default", variant_name=VARIANT_NAME)
    print(f"  Achievements used : {resume['metadata']['achievement_count']}")
    print(f"  Experience roles  : {len(resume['experience'])}")
    for role in resume["experience"]:
        print(f"    · {role['company']} — {role['role']} ({len(role['bullets'])} bullets)")

    # 2. Prepare template data
    print("\n[2/3] Preparing template data...")
    logo_path = str(root / "data" / "brand" / "logo.jpg")
    template_data = prepare_template_data(resume, logo_path=logo_path)
    print(f"  Header name    : {template_data['header']['name']}")
    print(f"  Skills cats    : {list(template_data['skills'].keys())}")
    print(f"  Education rows : {len(template_data['education'])}")
    for job in template_data["experience"]:
        print(f"  Exp · {job['company']} | dates={job['dates']} | tech={job['tech'][:3]}...")

    # 3. Render LaTeX
    print("\n[3/3] Rendering LaTeX...")
    tex_path = output_dir / "resume.tex"
    render_latex("resume", template_data, tex_path)

    # 4. Verify output
    assert tex_path.exists(), f"Expected .tex at {tex_path}"
    content = tex_path.read_text(encoding="utf-8")
    assert r"\begin{document}" in content, "Missing \\begin{document}"
    assert resume["header"]["name"] in content, "Name not found in .tex output"
    print(f"\n  File size: {tex_path.stat().st_size} bytes")

    print("\n✓ Step 19 PASSED — resume.tex rendered successfully")
    print(f"  Output: {tex_path}")
    print("\nNext step: Step 20 — PDF output verification")
    print("  Upload to Overleaf or run: pdflatex resume.tex")


if __name__ == "__main__":
    main()
