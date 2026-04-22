"""Parse job posting URLs into structured data."""

import re
import subprocess
import tempfile
from pathlib import Path

from src.schema_validator import validate_or_raise
from src.utils import canonicalize_tags, generate_uuid, get_project_root, now_iso


def scrape_url_with_firecrawl(url: str) -> str:
    """Scrape a URL using the Firecrawl CLI and return clean markdown text.

    Requires npx and firecrawl-cli to be available.

    Args:
        url: The URL to scrape.

    Returns:
        Clean markdown text of the page content.

    Raises:
        RuntimeError: If Firecrawl is not available or the scrape fails.
    """
    with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
        output_path = Path(f.name)

    try:
        result = subprocess.run(
            [
                "npx", "-y", "firecrawl-cli@latest", "scrape",
                url,
                "--only-main-content",
                "--wait-for", "3000",
                "-o", str(output_path),
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if result.returncode != 0:
            raise RuntimeError(
                f"Firecrawl scrape failed (exit {result.returncode}):\n{result.stderr}"
            )
        if not output_path.exists() or output_path.stat().st_size == 0:
            raise RuntimeError("Firecrawl returned empty content.")
        return output_path.read_text()
    finally:
        output_path.unlink(missing_ok=True)


def extract_tags_from_text(text: str) -> list[str]:
    """Extract technology/skill tags from job posting text using keyword matching."""
    # Common tech keywords — use canonical forms where possible
    TECH_KEYWORDS = {
        "python", "java", "javascript", "typescript", "golang", "rust",
        "cpp", "csharp", "ruby", "php", "swift", "kotlin",
        "react", "angular", "vue", "nextjs", "nodejs", "django", "flask",
        "fastapi", "spring", "rails", "langchain", "llamaindex", "crewai",
        "autogen", "aws", "gcp", "azure", "docker", "kubernetes", "terraform",
        "postgresql", "mysql", "mongodb", "redis", "elasticsearch",
        "pinecone", "weaviate", "chromadb",
        "machine-learning", "deep-learning", "nlp", "computer-vision",
        "tensorflow", "pytorch", "scikit-learn", "openai", "anthropic",
        "rag", "llm", "generative-ai", "prompt-engineering",
        "graphql", "rest-api", "grpc", "microservices",
        "ci-cd", "git", "linux", "agile", "scrum",
        "sql", "nosql", "kafka", "rabbitmq", "spark",
        "html", "css", "tailwind",
    }

    # Alias map: text form → canonical tag
    ALIASES: dict[str, str] = {
        "node.js": "nodejs",
        "react.js": "react",
        "next.js": "nextjs",
        "vue.js": "vuejs",
        "c++": "cpp",
        "c#": "csharp",
        "golang": "golang",
        "go lang": "golang",
        "retrieval-augmented generation": "rag",
        "large language model": "llm",
        "large language models": "llm",
        "gen ai": "generative-ai",
        "genai": "generative-ai",
        "generative ai": "generative-ai",
    }

    text_lower = text.lower()
    found_tags: set[str] = set()

    # Check aliases first (multi-word phrases)
    for alias, canonical in ALIASES.items():
        if alias in text_lower:
            found_tags.add(canonical)

    # Check single-word keywords with word boundaries
    for keyword in TECH_KEYWORDS:
        pattern = r"\b" + re.escape(keyword) + r"\b"
        if re.search(pattern, text_lower):
            found_tags.add(keyword)

    return canonicalize_tags(sorted(found_tags))


def parse_job_url(url: str) -> dict:
    """Parse a job posting URL into a structured job application record.

    Uses Firecrawl for scraping. Extracts company, title, and tags from the
    cleaned markdown. Location and requirements are left empty for Claude/user
    to fill in (extraction from free-form markdown is unreliable with regex).

    Args:
        url: The job posting URL.

    Returns:
        A validated job application dict ready for storage.

    Raises:
        RuntimeError: If Firecrawl is not available or fails.
        jsonschema.ValidationError: If parsed data doesn't validate.
    """
    text = scrape_url_with_firecrawl(url)
    tags = extract_tags_from_text(text)

    # Try to extract company from URL domain as a baseline
    from urllib.parse import urlparse
    domain = urlparse(url).netloc
    domain = re.sub(r"^(www\.|jobs\.|careers\.)", "", domain)
    domain = re.sub(r"\.(com|org|net|io|co|in).*$", "", domain)
    company_guess = domain.capitalize()

    # Try to extract job title from the first h1/h2 pattern in markdown
    title_guess = "Untitled Position"
    for line in text.splitlines()[:30]:
        stripped = line.strip().lstrip("#").strip()
        if 10 < len(stripped) < 150 and not stripped.startswith("http"):
            title_guess = stripped
            break

    # Note: 'company' here is a field on job_application (job_tracking table), NOT on
    # achievements. The v2 migration affects achievements only — this field is unaffected.
    job_data = {
        "id": generate_uuid(),
        "company": company_guess,
        "title": title_guess,
        "url": url,
        "location": "",
        "description": text[:5000],
        "requirements": [],
        "preferred_qualifications": [],
        "salary_range": None,
        "tags": tags,
        "status": "bookmarked",
        "posted_date": None,
        "deadline": None,
        "applied_date": None,
        "resume_variant_id": None,
        "cover_letter_path": None,
        "referral_contact_id": None,
        "narrative_angle": None,
        "notes": "",
        "follow_up_dates": [],
        "created_at": now_iso(),
        "updated_at": now_iso(),
    }

    validate_or_raise(job_data, "job_application")
    return job_data


def parse_job_manual(
    company: str,
    title: str,
    url: str,
    description: str = "",
    tags: list[str] | None = None,
    location: str = "",
    requirements: list[str] | None = None,
    preferred_qualifications: list[str] | None = None,
    salary_range: dict | None = None,
    narrative_angle: str | None = None,
    notes: str = "",
) -> dict:
    """Create a job application record from structured input.

    Use this when Claude has already extracted fields from scraped content,
    or when the user provides data manually.

    Args:
        company: Company / employer name.
        title: Job title.
        url: Original job posting URL.
        description: Full job description text.
        tags: Skill/technology tags (will be canonicalized).
        location: City/country or "Remote".
        requirements: Required qualification bullets.
        preferred_qualifications: Preferred / nice-to-have bullets.
        salary_range: Dict with min/max/currency or None.
        narrative_angle: Story arc connecting user to this role.
        notes: Free-form notes.

    Returns:
        A validated job application dict ready for storage.
    """
    if tags is None:
        tags = extract_tags_from_text(description) if description else []

    # Note: 'company' is a field on job_application (job_tracking table), NOT on achievements.
    # The v2 migration (role_id FK) affects achievements only — this field is schema-correct here.
    job_data = {
        "id": generate_uuid(),
        "company": company,
        "title": title,
        "url": url,
        "location": location,
        "description": description,
        "requirements": requirements or [],
        "preferred_qualifications": preferred_qualifications or [],
        "salary_range": salary_range,
        "tags": canonicalize_tags(tags),
        "status": "bookmarked",
        "posted_date": None,
        "deadline": None,
        "applied_date": None,
        "resume_variant_id": None,
        "cover_letter_path": None,
        "referral_contact_id": None,
        "narrative_angle": narrative_angle,
        "notes": notes,
        "follow_up_dates": [],
        "created_at": now_iso(),
        "updated_at": now_iso(),
    }

    validate_or_raise(job_data, "job_application")
    return job_data
