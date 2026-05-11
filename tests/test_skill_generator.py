"""Unit tests for skill_generator module."""

import pytest
from src.skill_generator import (
    categorize_tag,
    format_tag,
    generate_skills,
    merge_and_curate_skills,
    NOISE_TAGS,
)


class TestCategorizeTag:
    """Test tag → category mapping."""

    def test_language_categorization(self):
        """Languages map to 'languages' category."""
        assert categorize_tag("go") == "languages"
        assert categorize_tag("python") == "languages"
        assert categorize_tag("typescript") == "languages"
        assert categorize_tag("java") == "languages"

    def test_framework_categorization(self):
        """Frameworks map to 'frameworks' category."""
        assert categorize_tag("react") == "frameworks"
        assert categorize_tag("nextjs") == "frameworks"
        assert categorize_tag("django") == "frameworks"
        assert categorize_tag("express") == "frameworks"

    def test_database_categorization(self):
        """Databases map to 'databases' category."""
        assert categorize_tag("postgresql") == "databases"
        assert categorize_tag("mongodb") == "databases"
        assert categorize_tag("dynamodb") == "databases"
        assert categorize_tag("redis") == "databases"

    def test_infrastructure_categorization(self):
        """Infrastructure maps to 'infrastructure' category."""
        assert categorize_tag("aws") == "infrastructure"
        assert categorize_tag("kubernetes") == "infrastructure"
        assert categorize_tag("docker") == "infrastructure"
        assert categorize_tag("terraform") == "infrastructure"

    def test_aiml_categorization(self):
        """AI/ML tags map to 'ai-ml' category."""
        assert categorize_tag("llm") == "ai-ml"
        assert categorize_tag("langchain") == "ai-ml"
        assert categorize_tag("rag") == "ai-ml"
        assert categorize_tag("machine-learning") == "ai-ml"

    def test_uncategorized_tag(self):
        """Unknown tags return None."""
        assert categorize_tag("unknown-tag-xyz") is None
        assert categorize_tag("foobar") is None

    def test_case_insensitive(self):
        """Categorization is case-insensitive."""
        assert categorize_tag("GO") == "languages"
        assert categorize_tag("PostgreSQL") == "databases"
        assert categorize_tag("REACT") == "frameworks"

    def test_whitespace_stripped(self):
        """Leading/trailing whitespace is handled."""
        assert categorize_tag("  go  ") == "languages"
        assert categorize_tag("\tpython\n") == "languages"


class TestFormatTag:
    """Test tag formatting for display."""

    def test_language_formatting(self):
        """Languages format correctly."""
        assert format_tag("go") == "Go"
        assert format_tag("python") == "Python"
        assert format_tag("typescript") == "TypeScript"
        assert format_tag("java") == "Java"

    def test_framework_formatting(self):
        """Frameworks format correctly."""
        assert format_tag("react") == "React"
        assert format_tag("nextjs") == "Next.js"
        assert format_tag("django") == "Django"

    def test_database_formatting(self):
        """Databases format correctly."""
        assert format_tag("postgresql") == "PostgreSQL"
        assert format_tag("mongodb") == "MongoDB"
        assert format_tag("dynamodb") == "DynamoDB"

    def test_infrastructure_formatting(self):
        """Infrastructure tags format correctly."""
        assert format_tag("aws") == "AWS"
        assert format_tag("kubernetes") == "Kubernetes"
        assert format_tag("k8s") == "Kubernetes"
        assert format_tag("gcp") == "GCP"

    def test_aiml_formatting(self):
        """AI/ML tags format correctly."""
        assert format_tag("llm") == "LLM"
        assert format_tag("langchain") == "LangChain"
        assert format_tag("rag") == "RAG"

    def test_fallback_to_original(self):
        """Unknown tags fall back to original."""
        assert format_tag("unknown-tag") == "unknown-tag"
        assert format_tag("foobar") == "foobar"


class TestGenerateSkills:
    """Test the main skill generation algorithm."""

    def test_empty_achievements(self):
        """Empty achievement list returns empty dict."""
        result = generate_skills([])
        assert result == {}

    def test_basic_extraction_from_high_impact(self):
        """Tags from impact_score >= 7.0 are extracted."""
        achievements = [
            {"tags": ["go", "postgresql", "kubernetes"], "impact_score": 9.0},
            {"tags": ["react"], "impact_score": 6.5},  # Below threshold
        ]
        result = generate_skills(achievements)

        # Should include go, postgresql, kubernetes (≥7.0) but not react (<7.0)
        assert "languages" in result
        assert "Go" in result["languages"]
        assert "databases" in result
        assert "PostgreSQL" in result["databases"]
        assert "infrastructure" in result
        assert "Kubernetes" in result["infrastructure"]

        # React should not appear (below threshold)
        all_skills = [s for skills in result.values() for s in skills]
        assert "React" not in all_skills

    def test_fallback_to_all_achievements_if_none_high_impact(self):
        """If no achievements >= 7.0, use all achievements."""
        achievements = [
            {"tags": ["go", "python"], "impact_score": 5.0},
            {"tags": ["react", "typescript"], "impact_score": 6.0},
        ]
        result = generate_skills(achievements)

        # Should include all tags since none are >= 7.0
        all_skills = [s for skills in result.values() for s in skills]
        assert "Go" in all_skills
        assert "Python" in all_skills

    def test_deduplication(self):
        """Duplicate tags across achievements are counted once per achievement."""
        achievements = [
            {"tags": ["go", "postgresql"], "impact_score": 9.0},
            {"tags": ["go", "postgresql"], "impact_score": 8.0},  # Duplicates
        ]
        result = generate_skills(achievements)

        # Should have exactly one "Go" and one "PostgreSQL" per category
        assert result["languages"].count("Go") == 1
        assert result["databases"].count("PostgreSQL") == 1

    def test_max_per_category(self):
        """Enforce max items per category."""
        achievements = [
            {
                "tags": [
                    "go", "python", "typescript", "java", "rust", "c", "cpp",
                    "ruby", "php", "scala", "kotlin", "r", "matlab", "swift", "objective-c"
                ],
                "impact_score": 9.0
            }
        ]
        result = generate_skills(achievements, max_per_category=15)

        # Languages category should not exceed 15 items
        assert len(result["languages"]) <= 15

    def test_job_tags_merge(self):
        """Job tags are merged and prioritized."""
        achievements = [
            {"tags": ["python", "django"], "impact_score": 8.0}
        ]
        job_tags = ["golang", "postgresql", "docker"]
        result = generate_skills(achievements, job_tags=job_tags)

        # Should include job tags
        all_skills = [s for skills in result.values() for s in skills]
        assert "Go" in all_skills or "golang" in str(result)  # Go or golang should appear
        assert "PostgreSQL" in all_skills or "postgres" in str(result)
        assert "Docker" in all_skills or "docker" in str(result)

    def test_archetype_boost_backend(self):
        """Backend archetype boosts infrastructure and databases."""
        achievements = [
            {"tags": ["go", "nodejs", "postgresql", "mongodb", "kubernetes", "aws"], "impact_score": 9.0}
        ]
        result = generate_skills(achievements, archetype_name="backend-systems")

        # Backend archetype should prioritize databases and infrastructure
        assert "databases" in result
        assert "infrastructure" in result

    def test_archetype_boost_frontend(self):
        """Frontend archetype boosts frameworks."""
        achievements = [
            {"tags": ["react", "typescript", "nextjs", "tailwind"], "impact_score": 9.0}
        ]
        result = generate_skills(achievements, archetype_name="frontend-web")

        # Frontend archetype should include frameworks category
        assert "frameworks" in result

    def test_noise_tags_deprioritized(self):
        """Noise tags are filtered out."""
        achievements = [
            {"tags": ["automation", "documentation", "api-integration", "go", "python"], "impact_score": 9.0}
        ]
        result = generate_skills(achievements)

        all_skills = [s for skills in result.values() for s in skills]
        # Noise should not appear, good skills should
        assert "automation" not in all_skills
        assert "documentation" not in all_skills
        assert "api-integration" not in all_skills
        assert "Go" in all_skills or "Python" in all_skills

    def test_empty_category_removed(self):
        """Categories with no skills are removed from output."""
        achievements = [
            {"tags": ["go", "python"], "impact_score": 9.0}
        ]
        result = generate_skills(achievements)

        # Only language category should be present
        assert "languages" in result
        for category in result:
            assert len(result[category]) > 0

    def test_category_limit_to_4(self):
        """Output includes max 4 categories."""
        achievements = [
            {
                "tags": [
                    "go", "python",  # languages
                    "react", "nextjs",  # frameworks
                    "postgresql", "mongodb",  # databases
                    "kubernetes", "docker",  # infrastructure
                    "llm", "langchain"  # ai-ml
                ],
                "impact_score": 9.0
            }
        ]
        result = generate_skills(achievements)

        # Should have at most 4 categories
        assert len(result) <= 4

    def test_case_insensitive_processing(self):
        """Input tags are case-insensitive."""
        achievements = [
            {"tags": ["GO", "Python", "PostGreSQL"], "impact_score": 9.0}
        ]
        result = generate_skills(achievements)

        all_skills = [s for skills in result.values() for s in skills]
        assert "Go" in all_skills
        assert "Python" in all_skills
        assert "PostgreSQL" in all_skills

    def test_real_world_backend_example(self):
        """Test with real backend resume data."""
        achievements = [
            {"tags": ["go", "aws", "kubernetes"], "impact_score": 9.2},
            {"tags": ["react", "typescript"], "impact_score": 8.5},
            {"tags": ["postgresql", "mongodb"], "impact_score": 7.3}
        ]
        job_tags = ["golang", "docker", "terraform"]
        result = generate_skills(achievements, job_tags=job_tags, archetype_name="backend-systems")

        # Should produce clean, categorized output
        assert "languages" in result
        assert "Go" in result["languages"]
        assert "TypeScript" in result["languages"]

        # Should have infrastructure due to backend archetype
        if "infrastructure" in result:
            assert len(result["infrastructure"]) <= 15

        # Total items should be reasonable
        total_skills = sum(len(v) for v in result.values())
        assert total_skills > 0
        assert total_skills <= 60  # 4 categories × 15 max

    def test_schema_validation_compliance(self):
        """Output complies with resume.schema.json constraints."""
        achievements = [
            {"tags": ["go", "postgresql", "kubernetes", "react", "typescript"], "impact_score": 9.0}
        ]
        result = generate_skills(achievements)

        # Must be a dict
        assert isinstance(result, dict)

        # All categories must be lists
        for category, items in result.items():
            assert isinstance(items, list)
            # All items are strings
            for item in items:
                assert isinstance(item, str)
            # Each category respects max 15
            assert len(items) <= 15
            # No category is empty
            assert len(items) > 0

        # At least one category (minProperties: 1)
        assert len(result) >= 1


class TestMergeAndCurateSxills:
    """Test post-processing and merging."""

    def test_deduplication_across_roles(self):
        """Duplicate skills across roles are merged."""
        experience_skills = {
            "languages": ["Go", "Python", "Go"],
            "databases": ["PostgreSQL", "PostgreSQL"],
        }
        result = merge_and_curate_skills(experience_skills)

        assert result["languages"].count("Go") == 1
        assert result["databases"].count("PostgreSQL") == 1

    def test_order_preservation(self):
        """Merge preserves order while deduplicating."""
        experience_skills = {
            "languages": ["Python", "Go", "Python", "TypeScript"],
        }
        result = merge_and_curate_skills(experience_skills)

        assert result["languages"] == ["Python", "Go", "TypeScript"]

    def test_empty_input(self):
        """Empty input returns empty dict."""
        result = merge_and_curate_skills({})
        assert result == {}


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
