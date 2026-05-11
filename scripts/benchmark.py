"""Generic resume pipeline benchmark.

Runs quality metrics on any resume variant(s) and stores results in the
SQLite benchmarks table. First run per variant establishes the baseline;
subsequent runs detect regressions.

Usage:
    python scripts/benchmark.py                         # all variants
    python scripts/benchmark.py pw-backend-sde2         # specific variant(s)
    python scripts/benchmark.py --baseline              # store as new baseline
    python scripts/benchmark.py --no-tags               # skip ATS coverage (no job association)
    python scripts/benchmark.py --json                  # machine-readable output

Error behaviour:
    If a variant has a target_job_id but job tags cannot be fetched from SQLite,
    the run aborts with a non-zero exit unless --no-tags is passed. This prevents
    false-positive PASS results caused by silent empty-tag ATS scoring.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.resume_auditor import audit_resume  # noqa: E402

# Thresholds — each metric must meet or exceed to mark passed=True
THRESHOLDS = {
    "audit_score": 0.67,   # ≤ 2 audit warnings out of 6 checks
    "bullet_density": 2.5, # average bullets per role
    "role_count": 2,        # minimum distinct roles
    "skills_count": 8,      # minimum total skills across all categories
}

# ---------------------------------------------------------------------------
# DB helpers
# ---------------------------------------------------------------------------

def get_conn() -> sqlite3.Connection:
    db_path = ROOT / "db" / "career.db"
    if not db_path.exists():
        sys.exit(f"ERROR: career.db not found at {db_path}. Run scripts/init_sqlite.py first.")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS benchmarks (
            id TEXT PRIMARY KEY,
            skill_name TEXT NOT NULL,
            run_id TEXT NOT NULL,
            golden_job_id TEXT,
            inputs_hash TEXT,
            outputs_hash TEXT,
            audit_score REAL,
            model_used TEXT,
            token_cost INTEGER,
            passed INTEGER,
            timestamp TEXT DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    return conn


def fetch_job_tags(conn: sqlite3.Connection, job_id: str) -> list[str] | None:
    """Return tag names for job_id, or None if job not found."""
    job = conn.execute("SELECT id FROM job_tracking WHERE id = ?", [job_id]).fetchone()
    if not job:
        return None
    rows = conn.execute(
        "SELECT t.name FROM tags t JOIN job_tags jt ON t.id = jt.tag_id WHERE jt.job_id = ?",
        [job_id],
    ).fetchall()
    return [r["name"] for r in rows]


def discover_variants() -> list[Path]:
    variants_dir = ROOT / "resume_variants"
    return sorted(p.parent for p in variants_dir.glob("*/resume.json"))


def load_baseline(conn: sqlite3.Connection, variant: str) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT * FROM benchmarks WHERE skill_name = ? AND run_id = 'baseline' ORDER BY timestamp DESC LIMIT 1",
        [variant],
    ).fetchone()


def store_row(conn: sqlite3.Connection, variant: str, run_id: str, job_id: str | None,
              metrics: dict, inputs_hash: str) -> None:
    conn.execute(
        """INSERT INTO benchmarks (id, skill_name, run_id, golden_job_id, inputs_hash, audit_score, passed, timestamp)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        [
            str(uuid.uuid4()),
            variant,
            run_id,
            job_id,
            inputs_hash,
            metrics["audit_score"],
            1 if metrics["passed"] else 0,
            datetime.now(timezone.utc).isoformat(),
        ],
    )
    conn.commit()


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------

def compute_ats_coverage(resume: dict, job_tags: list[str]) -> float:
    """Proxy ATS coverage: fraction of job tags appearing (as substring) in any bullet text."""
    if not job_tags:
        return 0.0
    texts: list[str] = []
    for role in resume.get("experience", []):
        for b in role.get("bullets", []):
            texts.append((b if isinstance(b, str) else b.get("text", "")).lower())
    combined = " ".join(texts)
    matched = sum(1 for tag in job_tags if tag.replace("-", " ") in combined or tag in combined)
    return matched / len(job_tags)


def inputs_hash(resume: dict) -> str:
    return hashlib.sha256(json.dumps(resume, sort_keys=True).encode()).hexdigest()[:16]


def run_metrics(resume: dict, job_tags: list[str] | None) -> dict:
    warnings = audit_resume(resume, job_tags or [])
    audit_score = max(0.0, 1.0 - len(warnings) / 6.0)

    experience = resume.get("experience", [])
    role_count = len(experience)
    bullet_count = sum(len(e.get("bullets", [])) for e in experience)
    bullet_density = bullet_count / role_count if role_count else 0.0

    # Defensive: normalize legacy list-format skills to dict
    skills = resume.get("skills", {})
    if isinstance(skills, list):
        skills = {"all": skills}

    skills_count = sum(
        len(v) for v in skills.values() if isinstance(v, list)
    )
    ats_coverage = compute_ats_coverage(resume, job_tags) if job_tags is not None else None

    passed = (
        audit_score >= THRESHOLDS["audit_score"]
        and bullet_density >= THRESHOLDS["bullet_density"]
        and role_count >= THRESHOLDS["role_count"]
        and skills_count >= THRESHOLDS["skills_count"]
    )

    return {
        "audit_score": round(audit_score, 3),
        "audit_warnings": warnings,
        "bullet_count": bullet_count,
        "bullet_density": round(bullet_density, 2),
        "role_count": role_count,
        "skills_count": skills_count,
        "ats_coverage": round(ats_coverage, 3) if ats_coverage is not None else None,
        "passed": passed,
    }


# ---------------------------------------------------------------------------
# Regression detection
# ---------------------------------------------------------------------------

def detect_regressions(baseline: sqlite3.Row, metrics: dict) -> list[str]:
    issues: list[str] = []
    old = baseline["audit_score"] or 0.0
    new = metrics["audit_score"]
    if new < old - 0.01:
        issues.append(f"audit_score dropped  {old:.3f} → {new:.3f}")
    if baseline["passed"] and not metrics["passed"]:
        issues.append("was PASS, now FAIL")
    return issues


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

_BOLD = "\033[1m"
_RED  = "\033[31m"
_GRN  = "\033[32m"
_YLW  = "\033[33m"
_RST  = "\033[0m"


def fmt_pass(passed: bool) -> str:
    return f"{_GRN}PASS{_RST}" if passed else f"{_RED}FAIL{_RST}"


def print_table(results: list[dict]) -> None:
    print(f"\n{_BOLD}Resume Benchmark{_RST}")
    print(f"{'Variant':<30} {'Audit':>6} {'Density':>8} {'Roles':>6} {'Skills':>7} {'ATS%':>6}  Status")
    print("-" * 78)
    for r in results:
        if r.get("skipped"):
            print(f"{r['variant']:<30}  {'— skipped (no resume.json)':}")
            continue
        m = r["metrics"]
        ats = f"{m['ats_coverage']:.2f}" if m["ats_coverage"] is not None else "  n/a"
        status = fmt_pass(m["passed"])
        reg_tag = f"  {_YLW}⚠ regression{_RST}" if r.get("regressions") else ""
        print(
            f"{r['variant']:<30} {m['audit_score']:>6.2f} {m['bullet_density']:>8.1f} "
            f"{m['role_count']:>6} {m['skills_count']:>7} {ats:>6}  {status}{reg_tag}"
        )
        for w in m["audit_warnings"]:
            print(f"  {_YLW}⚠{_RST} {w}")
        for reg in r.get("regressions", []):
            print(f"  {_RED}↓{_RST} {reg}")
    print()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Resume pipeline benchmark")
    parser.add_argument("variants", nargs="*", help="Variant folder names (default: all)")
    parser.add_argument("--baseline", action="store_true", help="Store current run as new baseline")
    parser.add_argument("--no-tags", action="store_true", dest="no_tags",
                        help="Skip ATS coverage (use when variant has no job association)")
    parser.add_argument("--json", action="store_true", dest="json_out", help="JSON output")
    args = parser.parse_args()

    conn = get_conn()
    run_id = "baseline" if args.baseline else datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")

    # Resolve variant paths
    if args.variants:
        variant_dirs = []
        for name in args.variants:
            p = ROOT / "resume_variants" / name
            if not (p / "resume.json").exists():
                sys.exit(f"ERROR: resume_variants/{name}/resume.json not found.")
            variant_dirs.append(p)
    else:
        variant_dirs = discover_variants()
        if not variant_dirs:
            sys.exit("ERROR: No resume variants found in resume_variants/. Generate one first.")

    results: list[dict] = []
    has_regressions = False

    for variant_dir in variant_dirs:
        variant = variant_dir.name
        resume = json.loads((variant_dir / "resume.json").read_text())
        job_id: str | None = resume.get("target_job_id")

        # Resolve job tags
        if args.no_tags:
            job_tags = None
        elif job_id:
            job_tags = fetch_job_tags(conn, job_id)
            if job_tags is None:
                sys.exit(
                    f"ERROR: variant '{variant}' references job '{job_id}' "
                    f"but that job was not found in job_tracking.\n"
                    f"Fix: associate a valid job or pass --no-tags to skip ATS coverage."
                )
            if not job_tags:
                sys.exit(
                    f"ERROR: variant '{variant}' has target_job_id='{job_id}' "
                    f"but no tags are associated with that job.\n"
                    f"Fix: run /import-job to re-parse tags, or pass --no-tags to skip ATS coverage."
                )
        else:
            # No job association — require explicit opt-out
            sys.exit(
                f"ERROR: variant '{variant}' has no target_job_id.\n"
                f"Pass --no-tags to skip ATS coverage for unassociated variants."
            )

        metrics = run_metrics(resume, job_tags)
        ih = inputs_hash(resume)

        regressions: list[str] = []
        if not args.baseline:
            baseline = load_baseline(conn, variant)
            if baseline is None:
                print(f"NOTE  {variant}: no baseline found — storing as baseline")
                store_row(conn, variant, "baseline", job_id, metrics, ih)

        store_row(conn, variant, run_id, job_id, metrics, ih)

        if not args.baseline and (baseline := load_baseline(conn, variant)):
            regressions = detect_regressions(baseline, metrics)

        if regressions:
            has_regressions = True

        results.append({"variant": variant, "metrics": metrics, "regressions": regressions})

    if args.json_out:
        print(json.dumps(results, indent=2))
        return 0 if args.baseline else (1 if has_regressions else 0)

    print_table(results)

    if args.baseline:
        print(f"Baseline stored ({len(results)} variant(s)).")
        return 0

    if has_regressions:
        print(f"{_RED}REGRESSION{_RST} — metrics dropped below baseline. Fix before committing.")
        return 1

    any_fail = any(r["metrics"].get("passed") is False for r in results if not r.get("skipped"))
    if any_fail:
        print(f"{_YLW}WARN{_RST} — known issues present (see baseline). No regression detected.")
    else:
        print(f"{_GRN}PASS{_RST} — all variants at or above baseline.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
