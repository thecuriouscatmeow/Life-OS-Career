import sqlite3
from unittest.mock import MagicMock
from src.notion_sync import sync_companies

def test_sync_companies():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE companies (id TEXT PRIMARY KEY, notion_page_id TEXT UNIQUE, name TEXT, industry TEXT, updated_at TEXT)")
    
    mock_notion = MagicMock()
    mock_notion.data_sources.query.return_value = {
        "results": [{
            "id": "notion-123",
            "properties": {
                "Name": {"title": [{"plain_text": "Vercel"}]},
                "Industry": {"select": {"name": "Tech"}}
            }
        }],
        "has_more": False
    }
    
    count = sync_companies(mock_notion, conn)
    assert count == 1
    row = conn.execute("SELECT name, industry FROM companies WHERE notion_page_id = 'notion-123'").fetchone()
    assert row == ("Vercel", "Tech")
