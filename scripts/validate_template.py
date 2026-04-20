"""Validate the resume LaTeX template for common errors.

Checks:
  1. Required plain-text fields use | latex_escape filter
  2. No decimal \\fontsize values
  3. No decimal \\documentclass font size
  4. Project loop uses project.description (not project.context/bullets)
  5. Experience loop uses job.bullets (not role.bullets)

Usage:
    python scripts/validate_template.py
    python scripts/validate_template.py --template templates/resume/v1/resume.tex.j2

Exit codes: 0 = clean, 1 = errors found
"""

import argparse
import re
import sys
from pathlib import Path


def validate_template(template_path: Path) -> list[str]:
    """Run all checks on the template file and return a list of error strings."""
    errors: list[str] = []

    if not template_path.exists():
        return [f"Template file not found: {template_path}"]

    template_text = template_path.read_text(encoding="utf-8")

    # Check 1 — Required plain-text fields must use | latex_escape filter
    required_fields = [
        "job.role",
        "job.company",
        "job.dates",
        "job.location",
        "job.employment_type",
        "project.name",
    ]
    for field in required_fields:
        pattern = r'\(\(\(\s*' + re.escape(field) + r'\s*\|\s*latex_escape'
        if not re.search(pattern, template_text):
            errors.append(f"Field '{field}' used without | latex_escape filter")

    # Check 2 — No decimal \fontsize values
    if re.search(r'\\fontsize\{[\d]+\.[\d]+', template_text):
        errors.append(r"Decimal \fontsize value found — use integer pt sizes only")

    # Check 3 — No decimal \documentclass font size
    if re.search(r'\\documentclass\[[\d]*\.[\d]+', template_text):
        errors.append(r"Decimal \documentclass font size found — use integer pt sizes only")

    # Check 4 — Project loop uses project.description (not project.context/bullets)
    if "project.description" not in template_text:
        errors.append("Field 'project.description' not found — project loop must use project.description")
    if "project.context" in template_text:
        errors.append("Field 'project.context' found — old field, replace with project.description")
    if "project.bullets" in template_text:
        errors.append("Field 'project.bullets' found — old field, replace with project.description")

    # Check 5 — Experience uses job.bullets not role.bullets
    if "role.bullets" in template_text:
        errors.append("Field 'role.bullets' found — use job.bullets instead")

    return errors


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate the resume LaTeX Jinja2 template for common errors."
    )
    parser.add_argument(
        "--template",
        type=Path,
        default=Path("templates/resume/v1/resume.tex.j2"),
        help="Path to the template file (default: templates/resume/v1/resume.tex.j2)",
    )
    args = parser.parse_args()

    template_path: Path = args.template

    print(f"Validating: {template_path}")
    errors = validate_template(template_path)

    if errors:
        print(f"\nFound {len(errors)} error(s):\n")
        for error in errors:
            print(f"  ✗ {error}")
        print()
        sys.exit(1)
    else:
        print("Template clean ✓")
        sys.exit(0)


if __name__ == "__main__":
    main()
