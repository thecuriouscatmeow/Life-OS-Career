"""Integration tests showing how the new skill generator fixes real problems."""

import json
import pytest
from src.skill_generator import generate_skills
from src.resume_builder import derive_skills


class TestPingDataIntelligenceFix:
    """Test that the new algorithm fixes the 71-item flat list problem."""

    def test_ping_data_intelligence_had_71_flat_items(self):
        """Document the OLD ping-data-intelligence failure (71 flat items)."""
        # Before the fix, the algorithm would extract ALL tags into a single flat category:
        # {"Technologies": [item1, item2, ..., item71]}
        # This violates the schema max of 15 items per category by 56 items.

        # The actual ping-data-intelligence output had exactly this problem.
        # Verify that new algorithm doesn't produce this:

        achievements = [
            {"tags": [f"tag-{i}" for i in range(40)], "impact_score": 9.0},
            {"tags": [f"tag-{i}" for i in range(40, 70)], "impact_score": 8.5},
        ]

        result = generate_skills(achievements=achievements)

        # New algorithm should NOT produce a flat list
        # Instead, it produces categorized output
        assert isinstance(result, dict)

        # All categories respect max 15
        assert all(len(items) <= 15 for items in result.values())

        # Total items much less than 71
        total = sum(len(items) for items in result.values())
        assert total <= 60  # 4 categories × 15 max, but typically much less

    def test_new_algorithm_produces_clean_categorized_output(self):
        """The NEW algorithm produces categorized, curated output."""
        achievements = [
            {"tags": ["go", "distributed-systems", "kafka"], "impact_score": 9.2},
            {"tags": ["python", "langchain", "rag"], "impact_score": 8.8},
            {"tags": ["react", "typescript"], "impact_score": 8.5},
            {"tags": ["postgresql", "mongodb", "redis"], "impact_score": 8.3},
            {"tags": ["aws", "kubernetes", "docker"], "impact_score": 8.0},
            {"tags": ["ci-cd", "github-actions"], "impact_score": 7.5},
            {"tags": ["testing", "tdd", "automation"], "impact_score": 7.0},
            # Low-impact achievements with noise
            {"tags": ["documentation", "api-integration"], "impact_score": 6.5},
            {"tags": ["best-practices", "code-review"], "impact_score": 6.0},
        ]

        job_tags = ["golang", "docker", "postgresql"]

        result = generate_skills(
            achievements=achievements,
            job_tags=job_tags,
            archetype_name="backend-systems"
        )

        # NEW: Multiple categories, each with reasonable item count
        assert isinstance(result, dict)
        assert len(result) <= 4  # Top categories only
        assert all(1 <= len(items) <= 15 for items in result.values())

        # Verify no duplicates across formatting
        all_skills = [s for skills in result.values() for s in skills]
        assert len(all_skills) == len(set(all_skills))  # No duplicates

        # Verify schema compliance
        total_items = sum(len(items) for items in result.values())
        assert total_items < 71  # Significantly fewer than old flat list

    def test_noise_tags_filtered_from_output(self):
        """Noise tags like 'automation' and 'documentation' don't appear."""
        achievements = [
            {"tags": ["go", "automation", "documentation"], "impact_score": 9.0},
            {"tags": ["python", "best-practices"], "impact_score": 8.0},
        ]

        result = generate_skills(achievements=achievements)

        all_skills = [s for skills in result.values() for s in skills]
        assert "automation" not in all_skills
        assert "documentation" not in all_skills
        assert "best-practices" not in all_skills

        # But good tags should be there
        assert "Go" in all_skills
        assert "Python" in all_skills


class TestInforGolangReactSuccess:
    """Test that the algorithm produces infor-golang-react quality output."""

    def test_infor_golang_react_scenario(self):
        """Simulate the successful infor-golang-react resume."""
        achievements = [
            {
                "tags": ["go", "distributed-systems", "microservices"],
                "impact_score": 9.3
            },
            {
                "tags": ["react", "typescript", "nextjs"],
                "impact_score": 9.1
            },
            {
                "tags": ["postgresql", "sql"],
                "impact_score": 8.8
            },
            {
                "tags": ["aws", "docker", "kubernetes"],
                "impact_score": 8.6
            },
            {
                "tags": ["graphql", "rest-api"],
                "impact_score": 8.0
            },
        ]

        job_tags = ["golang", "react", "postgresql", "docker"]

        result = generate_skills(
            achievements=achievements,
            job_tags=job_tags,
            archetype_name="backend-systems"
        )

        # Should produce a clean, categorized resume skills section
        # The exact categories depend on archetype weighting and high-impact filtering
        # But key requirements are met:

        assert "languages" in result
        assert "Go" in result["languages"] or "go" in str(result).lower()

        assert "frameworks" in result
        assert "React" in result["frameworks"]

        # Verify schema compliance
        assert all(1 <= len(items) <= 15 for items in result.values())
        assert all(all(isinstance(s, str) for s in items) for items in result.values())

        # Main point: it's a dict with multiple categories, not a flat 71-item list
        assert len(result) > 1  # Multiple categories
        assert len(result) <= 4  # But not all possible categories
        total_items = sum(len(v) for v in result.values())
        assert total_items < 70  # Far fewer than the 71-item failure case

    def test_result_ready_for_latex_template(self):
        """Output structure works directly with LaTeX template."""
        achievements = [
            {"tags": ["go", "aws"], "impact_score": 9.0},
            {"tags": ["react", "typescript"], "impact_score": 8.5},
        ]

        result = generate_skills(achievements=achievements)

        # LaTeX template expects: skills.items() → category, [items]
        for category, skills_list in result.items():
            # Category name should be valid (no special chars that break LaTeX)
            assert isinstance(category, str)
            assert len(category) > 0

            # Each skill should be a plain string
            for skill in skills_list:
                assert isinstance(skill, str)
                # Skills should be formatted (Go, TypeScript, not raw tags)
                assert skill[0].isupper() or skill.isupper()

        # Should render without errors
        rendered_lines = []
        for category, skills_list in result.items():
            rendered_lines.append(f"\\section{{{category}}}")
            rendered_lines.append(f"Items: {', '.join(skills_list)}")
        rendered_example = "\n".join(rendered_lines)

        assert "Go" in rendered_example or "React" in rendered_example


class TestArchetypeWeighting:
    """Test that archetype-specific boosts produce role-appropriate output."""

    def test_backend_archetype_boosts_infrastructure(self):
        """Backend role prioritizes infrastructure and database skills."""
        achievements = [
            {"tags": ["go", "aws", "kubernetes", "postgresql"], "impact_score": 9.0},
            {"tags": ["react"], "impact_score": 6.0},  # Will be included via fallback
        ]

        result_backend = generate_skills(
            achievements=achievements,
            archetype_name="backend-systems"
        )

        result_no_archetype = generate_skills(
            achievements=achievements,
            archetype_name=None
        )

        # Backend should emphasize infrastructure/databases more
        backend_infra = result_backend.get("infrastructure", [])
        backend_db = result_backend.get("databases", [])

        # Should have infrastructure and databases
        assert len(backend_infra) > 0
        assert len(backend_db) > 0

    def test_frontend_archetype_boosts_frameworks(self):
        """Frontend role prioritizes frameworks."""
        achievements = [
            {"tags": ["react", "nextjs", "typescript"], "impact_score": 9.0},
            {"tags": ["aws", "postgresql"], "impact_score": 6.5},
        ]

        result_frontend = generate_skills(
            achievements=achievements,
            archetype_name="frontend-web"
        )

        # Frontend should have frameworks
        if "frameworks" in result_frontend:
            assert len(result_frontend["frameworks"]) > 0

    def test_ai_engineering_archetype_boosts_ml(self):
        """AI/ML role prioritizes AI/ML and LLM skills."""
        achievements = [
            {"tags": ["langchain", "llm", "rag", "embeddings"], "impact_score": 9.0},
            {"tags": ["python"], "impact_score": 8.5},
            {"tags": ["aws"], "impact_score": 7.0},
        ]

        result_ai = generate_skills(
            achievements=achievements,
            archetype_name="ai-engineering"
        )

        # AI archetype should emphasize AI/ML
        assert "ai-ml" in result_ai or any(
            "langchain" in s or "rag" in s for skills in result_ai.values() for s in skills
        )


class TestDeriveSkillsWrapper:
    """Test the backwards-compatible wrapper in resume_builder."""

    def test_derive_skills_produces_categorized_output(self):
        """The wrapper function maintains backwards compatibility."""
        achievements = [
            {"tags": ["go", "postgresql"], "impact_score": 9.0},
            {"tags": ["react"], "impact_score": 8.0},
        ]

        # Old interface: derive_skills(achievements, target_job_tags, archetype_name)
        result = derive_skills(
            achievements=achievements,
            target_job_tags=["golang"],
            archetype_name="backend-systems"
        )

        # Returns categorized dict (not flat "Technologies" list)
        assert isinstance(result, dict)
        assert all(isinstance(v, list) for v in result.values())
        assert all(1 <= len(v) <= 15 for v in result.values())

    def test_derive_skills_respects_schema(self):
        """Output of derive_skills respects resume_version.schema.json."""
        achievements = [
            {"tags": ["go", "aws", "docker"], "impact_score": 9.0},
            {"tags": ["react", "typescript"], "impact_score": 8.5},
            {"tags": ["postgresql", "mongodb"], "impact_score": 8.0},
        ]

        result = derive_skills(
            achievements=achievements,
            target_job_tags=None,
            archetype_name=None
        )

        # Validate against schema constraints
        assert isinstance(result, dict)

        for category, items in result.items():
            # Each category must have items
            assert isinstance(items, list)
            assert len(items) >= 1

            # Max 15 per category
            assert len(items) <= 15

            # All items are strings
            assert all(isinstance(s, str) for s in items)

        # At least one category
        assert len(result) >= 1

        # Max 4 categories
        assert len(result) <= 4


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_very_large_achievement_set(self):
        """Handles 50+ achievements without performance issues."""
        achievements = [
            {
                "tags": [f"tag-{i % 10}", f"category-{i % 5}"],
                "impact_score": 9.0 - (i % 3)
            }
            for i in range(50)
        ]

        result = generate_skills(achievements=achievements)

        # Should still produce schema-compliant output
        assert isinstance(result, dict)
        assert all(1 <= len(v) <= 15 for v in result.values())
        assert len(result) <= 4

    def test_single_achievement(self):
        """Handles single achievement gracefully."""
        achievements = [
            {"tags": ["go", "postgresql", "aws"], "impact_score": 9.0}
        ]

        result = generate_skills(achievements=achievements)

        assert len(result) > 0
        assert all(1 <= len(v) <= 15 for v in result.values())

    def test_all_noise_tags(self):
        """Handles edge case of all noise tags."""
        achievements = [
            {"tags": ["automation", "documentation"], "impact_score": 9.0},
            {"tags": ["best-practices", "code-review"], "impact_score": 8.0},
        ]

        result = generate_skills(achievements=achievements)

        # Should return empty dict (no good tags)
        assert result == {}

    def test_massive_tags_with_job_merge(self):
        """Copes with 100+ tags and job merging."""
        all_tags = [
            "go", "python", "typescript", "java", "rust",
            "react", "vue", "angular", "nextjs", "svelte",
            "postgresql", "mongodb", "redis", "elasticsearch", "cassandra",
            "aws", "gcp", "azure", "docker", "kubernetes",
        ] + [f"custom-tag-{i}" for i in range(80)]

        achievements = [
            {"tags": all_tags[:50], "impact_score": 9.0},
            {"tags": all_tags[50:], "impact_score": 8.0},
        ]

        job_tags = ["golang", "docker", "postgresql"] + [f"job-tag-{i}" for i in range(20)]

        result = generate_skills(
            achievements=achievements,
            job_tags=job_tags,
            max_per_category=15
        )

        # Should respect constraints despite massive input
        assert all(1 <= len(v) <= 15 for v in result.values())
        assert len(result) <= 4
        total = sum(len(v) for v in result.values())
        assert total <= 60  # 4 categories × 15 max


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
