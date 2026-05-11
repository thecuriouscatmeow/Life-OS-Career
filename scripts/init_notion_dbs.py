"""Create Notion databases for Career OS via the Notion API."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from notion_client import Client

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

NOTION_TOKEN = os.getenv("NOTION_TOKEN")


def get_notion_client() -> Client:
    """Create authenticated Notion client."""
    if not NOTION_TOKEN:
        print("Error: NOTION_TOKEN not set in .env")
        print("See infra_docs/notion_setup.md for setup instructions.")
        sys.exit(1)
    return Client(auth=NOTION_TOKEN)


def create_achievements_db(notion: Client, parent_page_id: str) -> str:
    """Create the Achievements database."""
    response = notion.databases.create(
        parent={"type": "page_id", "page_id": parent_page_id},
        title=[{"type": "text", "text": {"content": "Achievements"}}],
        properties={
            "Title": {"title": {}},
            "Action": {"rich_text": {}},
            "Result": {"rich_text": {}},
            "Situation": {"rich_text": {}},
            "Task": {"rich_text": {}},
            "Category": {
                "select": {
                    "options": [
                        {"name": "technical", "color": "blue"},
                        {"name": "leadership", "color": "purple"},
                        {"name": "communication", "color": "green"},
                        {"name": "process", "color": "yellow"},
                        {"name": "research", "color": "orange"},
                    ]
                }
            },
            "Impact Score": {"number": {"format": "number"}},
            "Tags": {"multi_select": {"options": []}},
            "Company": {"rich_text": {}},
            "Role": {"rich_text": {}},
            "Date Range": {"date": {}},
            "Evidence Links": {"url": {}},
        },
    )
    db_id = response["id"]
    print(f"Achievements DB created: {db_id}")
    return db_id


def create_job_tracker_db(notion: Client, parent_page_id: str) -> str:
    """Create the Job Tracker database."""
    response = notion.databases.create(
        parent={"type": "page_id", "page_id": parent_page_id},
        title=[{"type": "text", "text": {"content": "Job Tracker"}}],
        properties={
            "Title": {"title": {}},
            "Company": {"rich_text": {}},
            "Location": {"rich_text": {}},
            "URL": {"url": {}},
            "Status": {
                "select": {
                    "options": [
                        {"name": "bookmarked", "color": "gray"},
                        {"name": "preparing", "color": "yellow"},
                        {"name": "applied", "color": "blue"},
                        {"name": "interviewing", "color": "purple"},
                        {"name": "offer", "color": "green"},
                        {"name": "accepted", "color": "green"},
                        {"name": "rejected", "color": "red"},
                        {"name": "withdrawn", "color": "gray"},
                    ]
                }
            },
            "Tags": {"multi_select": {"options": []}},
            "Applied Date": {"date": {}},
            "Deadline": {"date": {}},
            "Salary Range": {"rich_text": {}},
            "Narrative Angle": {"rich_text": {}},
            "Notes": {"rich_text": {}},
        },
    )
    db_id = response["id"]
    print(f"Job Tracker DB created: {db_id}")
    return db_id


def create_resume_versions_db(notion: Client, parent_page_id: str) -> str:
    """Create the Resume Versions database."""
    response = notion.databases.create(
        parent={"type": "page_id", "page_id": parent_page_id},
        title=[{"type": "text", "text": {"content": "Resume Versions"}}],
        properties={
            "Name": {"title": {}},
            "Persona": {"rich_text": {}},
            "Target Job": {"rich_text": {}},
            "Output Directory": {"rich_text": {}},
            "Blob URL": {"url": {}},
            "Tracking URL": {"url": {}},
            "Created At": {"date": {}},
        },
    )
    db_id = response["id"]
    print(f"Resume Versions DB created: {db_id}")
    return db_id


def main() -> None:
    """Create all Notion databases and print IDs for .env."""
    notion = get_notion_client()

    parent_page_id = input(
        "Enter the Notion parent page ID (from the Career OS page URL): "
    ).strip()

    if not parent_page_id:
        print("Error: Parent page ID is required.")
        sys.exit(1)

    # Normalize: remove hyphens if user pasted UUID format
    parent_page_id = parent_page_id.replace("-", "")

    print("\nCreating databases...\n")

    achievements_id = create_achievements_db(notion, parent_page_id)
    job_tracker_id = create_job_tracker_db(notion, parent_page_id)
    resume_versions_id = create_resume_versions_db(notion, parent_page_id)

    print("\n--- Add these to your .env file ---")
    print(f"NOTION_ACHIEVEMENTS_DB_ID={achievements_id}")
    print(f"NOTION_JOB_TRACKER_DB_ID={job_tracker_id}")
    print(f"NOTION_RESUME_VERSIONS_DB_ID={resume_versions_id}")
    print("-----------------------------------")


if __name__ == "__main__":
    main()
