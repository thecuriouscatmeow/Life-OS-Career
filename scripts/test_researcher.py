import pytest
from src.company_researcher import analyze_company_markdown

def test_analyze_company_markdown():
    markdown = "# Acme Corp\nWe build widgets for the tech industry."
    result = analyze_company_markdown("Acme Corp", markdown)
    assert result["name"] == "Acme Corp"
    assert "widgets" in result["product_summary"].lower()
