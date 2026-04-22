"""Benchmark suite for resume pipeline quality.

Runs 5 metrics on three reference resume fixtures and stores results
in the SQLite benchmarks table. First run establishes the baseline;
subsequent runs detect regressions.

Usage:
    python scripts/benchmark_trio.py            # compare against baseline
    python scripts/benchmark_trio.py --baseline # force-overwrite baseline
    python scripts/benchmark_trio.py --json     # machine-readable output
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

# ---------------------------------------------------------------------------
# Fixture definitions
# Three representative variants covering the main archetype families.
# job_tags are representative of the role — used for ATS coverage scoring.
# ---------------------------------------------------------------------------

FIXTURES: list[dict] = [
    {
        "variant": "pw-backend-sde2",
        "archetype": "backend-systems",
        "job_tags": [
            "python", "golang", "distributed-systems", "rest-api",
            "postgresql", "redis", "docker", "kubernetes", "system-design",
            "backend", "microservices", "sql",
        ],
    },
    {
        "variant": "pwc-associate-aiml",
        "archetype": "ai-engineering",
        "job_tags": [
            "machine-learning", "python", "tensorflow", "pytorch",
            "data-pipelines", "mlops", "model-training", "sql",
            "cloud", "ai", "deep-learning", "feature-engineering",
        ],
    },
    {
        "variant": "pwc-genai-ds",
        "archetype": "ai-pipelines",
        "job_tags": [
            "generative-ai", "llm", "python", "langchain", "vector-db",
            "rag", "prompt-engineering", "openai", "data-science",
            "api-integration", "cloud", "fine-tuning",
        ],
    },
]

# Thresholds — failing any means the benchmark row marks passed=False
THRESHOLDS = {
    "audit_score": 0.67,   # ≤ 2 audit warnings out of 6 checks
    "bullet_density": 2.5, # bullets per role
    "role_count": 2,        # minimum distinct roles
    "skills_count": 8,      # minimum total skills
    "ats_coverage": 0.0,    # disabled for v1 fixtures (no ats_keywords field)
}

# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------

def _compute_ats_coverage(resume: dict, job_tags: list[str]) -> float:
    """Proxy ATS coverage: % of job_tags that appear as substrings in any bullet text."""
    if not job_tags:
        return 0.0
    bullet_texts: list[str] = []
    for role in resume.get("experience", []):
        for b in role.get("bullets", []):
            text = b if isinstance(b, str) else b.get("text", "")
            bullet_texts.append(text.lower())
    combined = " ".join(bullet_texts)
    matched = sum(1 for tag in job_tags if tag.replace("-", " ") in combined or tag in combined)
    return matched / len(job_tags)


def _inputs_hash(resume: dict) -> str:
    raw = json.dumps(resume, sort_keys=True).encode()
    return hashlib.sha256(raw).hexdigest()[:16]


def run_metrics(resume: dict, job_tags: list[str]) -> dict:
    warnings = audit_resume(resume, job_tags)
    audit_score = max(0.0, 1.0 - len(warnings) / 6.0)

    experience = resume.get("experience", [])
    role_count = len(experience)
    bullet_count = sum(len(e.get("bullets", [])) for e in experience)
    bullet_density = bullet_count / role_count if role_count else 0.0

    skills_count = sum(len(v) for v in resume.get("skills", {}).values() if isinstance(v, list))
    ats_coverage = _compute_ats_coverage(resume, job_tags)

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
        "ats_coverage": round(ats_coverage, 3),
        "passed": passed,
    }


# ---------------------------------------------------------------------------
# SQLite persistence
# ---------------------------------------------------------------------------

def _get_conn() -> sqlite3.Connection:
    db_path = ROOT / "db" / "career.db"
    if not db_path.exists():
        print(f"ERROR: career.db not found at {db_path}. Run scripts/init_sqlite.py first.")
        sys.exit(1)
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


def _load_baseline(conn: sqlite3.Connection, variant: str) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT * FROM benchmarks WHERE skill_name = ? AND run_id = 'baseline' ORDER BY timestamp DESC LIMIT 1",
        [variant],
    ).fetchone()


def _store_row(conn: sqlite3.Connection, variant: str, run_id: str, metrics: dict, inputs_hash: str) -> None:
    conn.execute(
        """INSERT INTO benchmarks
           (id, skill_name, run_id, inputs_hash, audit_score, passed, timestamp)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        [
            str(uuid.uuid4()),
            variant,
            run_id,
            inputs_hash,
            metrics["audit_score"],
            1 if metrics["passed"] else 0,
            datetime.now(timezone.utc).isoformat(),
        ],
    )
    conn.commit()


# ---------------------------------------------------------------------------
# Regression check
# ---------------------------------------------------------------------------

def _regression(baseline: sqlite3.Row, metrics: dict) -> list[str]:
    issues: list[str] = []
    old_score = baseline["audit_score"] or 0.0
    new_score = metrics["audit_score"]
    if new_score < old_score - 0.01:
        issues.append(f"audit_score dropped {old_score:.3f} → {new_score:.3f}")
    if baseline["passed"] and not metrics["passed"]:
        issues.append("was PASS, now FAIL")
    return issues


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

_BOLD = "\033[1m"
_RED = "\033[31m"
_GRN = "\033[32m"
_YLW = "\033[33m"
_RST = "\033[0m"


def _fmt_pass(passed: bool) -> str:
    return f"{_GRN}PASS{_RST}" if passed else f"{_RED}FAIL{_RST}"


def print_table(results: list[dict]) -> None:
    print(f"\n{_BOLD}Benchmark Trio — Resume Quality Metrics{_RST}")
    print(f"{'Variant':<28} {'Audit':>6} {'Density':>8} {'Roles':>6} {'Skills':>7} {'ATS%':>6}  Status")
    print("-" * 76)
    for r in results:
        m = r["metrics"]
        status = _fmt_pass(m["passed"])
        reg = f"  {_YLW}⚠ regression{_RST}" if r.get("regressions") else ""
        print(
            f"{r['variant']:<28} {m['audit_score']:>6.2f} {m['bullet_density']:>8.1f} "
            f"{m['role_count']:>6} {m['skills_count']:>7} {m['ats_coverage']:>6.2f}  {status}{reg}"
        )
        for warn in m["audit_warnings"]:
            print(f"  {_YLW}⚠{_RST} {warn}")
        for reg_msg in r.get("regressions", []):
            print(f"  {_RED}↓{_RST} {reg_msg}")
    print()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Resume pipeline benchmark suite")
    parser.add_argument("--baseline", action="store_true", help="Force overwrite baseline")
    parser.add_argument("--json", action="store_true", dest="json_out", help="JSON output")
    args = parser.parse_args()

    conn = _get_conn()
    run_id = "baseline" if args.baseline else datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")

    results: list[dict] = []
    any_failure = False

    for fixture in FIXTURES:
        variant = fixture["variant"]
        resume_path = ROOT / "resume_variants" / variant / "resume.json"

        if not resume_path.exists():
            print(f"SKIP {variant}: resume.json not found at {resume_path}")
            results.append({"variant": variant, "metrics": {"passed": False, "skipped": True}, "regressions": []})
            any_failure = True
            continue

        resume = json.loads(resume_path.read_text())
        metrics = run_metrics(resume, fixture["job_tags"])
        inputs_hash = _inputs_hash(resume)

        regressions: list[str] = []
        if not args.baseline:
            baseline = _load_baseline(conn, variant)
            if baseline:
                regressions = _regression(baseline, metrics)
            else:
                print(f"NOTE  {variant}: no baseline found — storing as baseline")
                _store_row(conn, variant, "baseline", metrics, inputs_hash)

        _store_row(conn, variant, run_id, metrics, inputs_hash)

        if regressions or not metrics["passed"]:
            any_failure = True

        results.append({"variant": variant, "metrics": metrics, "regressions": regressions})

    has_regressions = any(r.get("regressions") for r in results)

    if args.json_out:
        print(json.dumps(results, indent=2))
    else:
        print_table(results)
        if args.baseline:
            print(f"Baseline stored as run_id='baseline' ({len(FIXTURES)} fixtures).")
        elif has_regressions:
            print(f"{_RED}REGRESSION{_RST} — metrics dropped below baseline. Fix before committing.")
        elif any_failure:
            print(f"{_YLW}WARN{_RST} — fixtures have known issues (see baseline). No regression detected.")
        else:
            print(f"{_GRN}PASS{_RST} — all fixtures at or above baseline.")

    # Exit 1 on regressions; known baseline failures are WARN not FAIL
    if args.baseline:
        return 0
    return 1 if has_regressions else 0


if __name__ == "__main__":
    sys.exit(main())
