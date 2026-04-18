import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

NOTION_TOKEN = os.getenv("NOTION_TOKEN")
HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

updates = {
    "31e867d6-8152-814a-ac72-c2f27b9560a4": "Built \\textbf{complete edtech platform} from scratch — \\textbf{full-stack across 30+ screens} in React/Redux and a \\textbf{Node.js/MongoDB backend} — covering authentication, test-taking engine, course delivery, results analytics, and AI-assisted learning.",
    "31e867d6-8152-811c-aa0b-ce897085ac14": "Built \\textbf{community discussion platform} with syllabus-aware auto-tagging, AI-generated first responses, threaded discussions, and \\textbf{custom ranking algorithm} balancing recency, activity, and historical relevance.",
    "31e867d6-8152-812e-ae37-e729fff6ab80": "Built \\textbf{LangChain pipeline} for syllabus-scoped Q&A, answer explanations, AI-generated notes, flashcards, and interactive voice Q&A. Validated model outputs against \\textbf{structured test suite} covering factual accuracy, edge cases, and \\textbf{content safety boundaries}.",
    "31e867d6-8152-816e-b6f5-c0de4bdf6599": "Architected \\textbf{service-separated backend} deploying independent services (auth, tests, courses, AI, analytics) within AWS free-tier constraints to isolate peak-load domains. Built \\textbf{live class system} replacing paid Zoom integration — instructor video prioritization, teacher controls, live comments, and in-class polls.",
    "31e867d6-8152-810c-9380-c1ebe91da0ff": "Built custom \\textbf{behavioral analytics pipeline} (replacing Google Analytics) modeling engagement metrics — streaks, watch time, playback speed, quiz performance, AI usage — with \\textbf{IndexedDB client-side buffering} and \\textbf{batched sync} to minimize API load.",
    "31e867d6-8152-8130-8166-d27499a9b9d2": "Took ownership of \\textbf{fragmented, undocumented Node.js backend}; refactored and \\textbf{stabilized the system} within one month — re-architecting into OOP-based, feature-scoped modules — while \\textbf{preserving all production data} and behavior.",
    "31e867d6-8152-81f4-b998-f80ed32560f0": "Designed \\textbf{event-driven backend} for real-time voice rooms with seat-based speaking, gifting, locking, and listener-only modes. Load-tested under simulated parallel sessions to \\textbf{surface and resolve race conditions} before production.",
    "31e867d6-8152-8148-8bcd-e28e60965d2a": "Built \\textbf{hierarchical monetization} across 4-tier principal hierarchy including wallet flows, commissions, salaries, moderation, bans, and governance tooling. Backed by \\textbf{automated end-to-end tests} covering edge cases and settlement correctness, deployed on \\textbf{AWS}.",
    "31e867d6-8152-8192-9fd0-e7df087b805f": "Designed reliable \\textbf{background job processing} for rewards, event closures, and settlements using \\textbf{Agenda with MongoDB}; backed by automated end-to-end tests covering edge cases and \\textbf{settlement correctness}.",
    "31e867d6-8152-814f-8433-ca775f56010f": "Rebuilt architecture with clear separation of concerns and feature-scoped modules designed for \\textbf{future microservice migration}, replacing an ad-hoc codebase with a \\textbf{maintainable, extensible structure}.",
    "31e867d6-8152-816e-b935-cea3773ea08a": "Designed and deployed decoupled ingestion pipeline bridging \\textbf{live NSE futures market feeds} into MATLAB execution environment via Python \\textbf{WebSocket-to-TCP bridge}. Built binary serialization (\\textbf{MessagePack}) and auto-reconnection for data integrity and feed resilience. Implemented in-memory O(1) snapshot access for \\textbf{sub-millisecond reads} by the trading system, integrated with MATLAB's parallel processing (parpool) for \\textbf{concurrent symbol handling}."
}

def update_notion_page(page_id, text):
    url = f"https://api.notion.com/v1/pages/{page_id}"
    
    # Store the variant exactly as a JSON-string array so it perfectly matches the SQLite storage mechanism
    variants_json = json.dumps([text])
    
    data = {
        "properties": {
            "Bullet Variants": {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {
                            "content": variants_json
                        }
                    }
                ]
            }
        }
    }
    
    res = requests.patch(url, headers=HEADERS, json=data)
    if res.status_code == 200:
        print(f"Updated {page_id}")
    else:
        print(f"Failed {page_id}: {res.text}")

for page_id, text in updates.items():
    update_notion_page(page_id, text)
print("Finished syncing to Notion!")
