"""Phase 4 — End-to-end portfolio generation test.

Covers:
  1. build_portfolio() — JSON generation from SQLite
  2. Schema validation passes
  3. Experience section populated with context lines
  4. Projects section populated
  5. Output file written to portfolio_variants/
  6. render_portfolio LaTeX rendering (checks .tex file is written, non-empty)
"""

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

from src.portfolio_builder import build_portfolio
from src.schema_validator import validate, is_valid

PASS = "✅ PASS"
FAIL = "❌ FAIL"
results: list[tuple[str, bool, str]] = []

TEST_VARIANT = "test-portfolio-e2e"


def check(label: str, condition: bool, detail: str = "") -> None:
    results.append((label, condition, detail))
    status = PASS if condition else FAIL
    suffix = f" — {detail}" if detail else ""
    print(f"  {status}  {label}{suffix}")


def test_build_portfolio() -> dict:
    print("\n[1] build_portfolio()")

    portfolio = build_portfolio(
        persona_name="default",
        variant_name=TEST_VARIANT,
    )
    check("portfolio has id", bool(portfolio.get("id")))
    check("portfolio has name", portfolio.get("name") == TEST_VARIANT)
    check("portfolio has header", "header" in portfolio)
    check("portfolio has experience", isinstance(portfolio.get("experience"), list))
    check("portfolio has projects", isinstance(portfolio.get("projects"), list))
    check("portfolio has skills", isinstance(portfolio.get("skills"), dict))
    check("portfolio has education", isinstance(portfolio.get("education"), list))
    check("portfolio has generated_at", bool(portfolio.get("generated_at")))
    check("portfolio has metadata.achievement_count", bool(portfolio.get("metadata", {}).get("achievement_count")))

    return portfolio


def test_schema_validation(portfolio: dict) -> None:
    print("\n[2] JSON Schema validation")

    errors = validate(portfolio, "portfolio")
    check("schema valid — no errors", len(errors) == 0, str(errors) if errors else "")


def test_experience_section(portfolio: dict) -> None:
    print("\n[3] experience section")

    experience = portfolio.get("experience", [])
    check("experience non-empty", len(experience) > 0, f"{len(experience)} roles")

    for exp in experience:
        check(
            f"experience[{exp['company']}] has role",
            bool(exp.get("role")),
        )
        check(
            f"experience[{exp['company']}] has bullets",
            len(exp.get("bullets", [])) > 0,
            f"{len(exp.get('bullets', []))} bullets",
        )
        # context may be empty string for unknown companies — but should be present
        check(
            f"experience[{exp['company']}] has context key",
            "context" in exp,
        )

    # At least one experience role should have a non-empty context from persona config
    contexts = [e.get("context", "") for e in experience]
    check(
        "at least one experience has non-empty context",
        any(c for c in contexts),
        str(contexts),
    )


def test_projects_section(portfolio: dict) -> None:
    print("\n[4] projects section")

    projects = portfolio.get("projects", [])
    check("projects section present", isinstance(projects, list), f"{len(projects)} items")

    for proj in projects:
        check(f"project[{proj.get('name', '?')}] has id", bool(proj.get("id")))
        check(f"project[{proj.get('name', '?')}] has bullets", len(proj.get("bullets", [])) > 0)


def test_output_file() -> None:
    print("\n[5] output file written")

    from src.utils import get_project_root
    output = get_project_root() / "portfolio_variants" / TEST_VARIANT / "portfolio.json"
    check("portfolio.json file exists", output.exists(), str(output))

    if output.exists():
        data = json.loads(output.read_text())
        check("file is valid JSON with id key", bool(data.get("id")))


def test_latex_render() -> None:
    print("\n[6] LaTeX rendering")

    try:
        import jinja2  # noqa: F401
        jinja2_available = True
    except ImportError:
        jinja2_available = False
        check("jinja2 available", False, "pip install jinja2")
        return

    from src.resume_builder import render_latex
    from src.utils import get_project_root, load_persona

    persona = load_persona("default")
    raw_header = persona.get("header", {})

    # Minimal render to verify template works
    from src.portfolio_builder import build_portfolio, _enrich_experience_entries
    portfolio = build_portfolio(persona_name="default", variant_name=TEST_VARIANT)

    data = {
        "header": raw_header,
        "experience": portfolio.get("experience", []),
        "projects": portfolio.get("projects", []),
        "skills": {"Backend": ["Node.js", "Python"]},
        "education": persona.get("education", []),
    }

    variant_dir = get_project_root() / "portfolio_variants" / TEST_VARIANT
    output_path = variant_dir / "portfolio.tex"

    try:
        render_latex("portfolio", data, output_path)
        check("portfolio.tex written", output_path.exists(), str(output_path))
        check("portfolio.tex non-empty", output_path.stat().st_size > 500, f"{output_path.stat().st_size} bytes")
    except Exception as e:
        check("LaTeX render succeeded", False, str(e))


if __name__ == "__main__":
    print("=" * 60)
    print("Phase 4 — Portfolio generation end-to-end test")
    print("=" * 60)

    try:
        portfolio = test_build_portfolio()
        test_schema_validation(portfolio)
        test_experience_section(portfolio)
        test_projects_section(portfolio)
        test_output_file()
        test_latex_render()
    finally:
        # Cleanup test variant
        print("\n[cleanup]")
        from src.utils import get_project_root
        test_dir = get_project_root() / "portfolio_variants" / TEST_VARIANT
        if test_dir.exists():
            shutil.rmtree(test_dir)
            print(f"  Removed {test_dir}")

    print("\n" + "=" * 60)
    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    print(f"Results: {passed}/{total} passed")
    if passed < total:
        print("\nFailed checks:")
        for label, ok, detail in results:
            if not ok:
                print(f"  ❌ {label}" + (f" — {detail}" if detail else ""))
        sys.exit(1)
    else:
        print("All checks passed. Phase 4 Steps 28–31 COMPLETE ✅")
