"""Seed achievements directly into SQLite from cached Notion data.

Run this once after the Notion Achievements DB is populated via MCP.
This is a workaround for when NOTION_TOKEN is not set (MCP-only setup).

Once NOTION_TOKEN is set in .env, use notion_sync.py instead.

v2 migration note:
  This script writes 'company' and 'role' into the TEXT columns on the achievements
  table. These are the v1 fallback columns — they are still present in the schema and
  resume_builder.py reads them when no role_id FK row exists. Do NOT remove them here
  until the roles table is populated and role_id is backfilled on every achievement row.
  See scripts/migrate_v2.py for the full migration path.
"""

import sqlite3
import uuid
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "db" / "career.db"

ACHIEVEMENTS = [
    {
        "notion_page_id": "31e867d6-8152-814a-ac72-c2f27b9560a4",
        "title": "Full-Stack Edtech Platform from Scratch — Medjeex",
        "situation": (
            "Early-stage edtech startup with no existing codebase. Full product ownership "
            "across backend and frontend — authentication, test-taking, course delivery, "
            "analytics, and AI learning — sole engineer responsible for architecture to production."
        ),
        "task": (
            "Design and ship the entire platform end-to-end: backend API, 30+ screen frontend, "
            "AI pipeline, and analytics — production-ready and load-safe."
        ),
        "action": (
            "Built complete edtech platform from scratch — full-stack across 30+ screens in "
            "React/Redux and a Node.js/MongoDB backend — covering authentication, test-taking "
            "engine, course delivery, results analytics, and AI-assisted learning."
        ),
        "result": (
            "Load-tested to 1,000 concurrent users with REST endpoints consistently under 180ms. "
            "Shipped to production and used by real students."
        ),
        "category": "technical",
        "impact_score": 9,
        "tags": ["node.js", "react", "redux", "mongodb", "rest-api", "jwt", "aws",
                 "full-stack", "load-testing", "performance-optimization", "edtech"],
        "company": "Medjeex Edutech Pvt Ltd",
        "role": "Software Engineer",
        "date_start": "2024-11-01",
        "date_end": "2025-11-01",
    },
    {
        "notion_page_id": "31e867d6-8152-816e-b6f5-c0de4bdf6599",
        "title": "Service-Separated Backend + In-House Live Class System — Medjeex",
        "situation": (
            "Platform needed peak-load isolation between services, while a paid Zoom integration "
            "was creating recurring third-party streaming costs with no long-term control."
        ),
        "task": (
            "Architect service-separated backend within AWS free-tier constraints and replace "
            "the Zoom integration with an in-house live class system."
        ),
        "action": (
            "Architected service-separated backend deploying independent services (auth, tests, "
            "courses, AI, analytics) within AWS free-tier constraints to isolate peak-load "
            "domains. Built live class system replacing paid Zoom integration — instructor video "
            "prioritization, teacher controls, live comments, and in-class polls."
        ),
        "result": (
            "Eliminated recurring third-party streaming costs. Services isolated to prevent "
            "cross-service bottlenecks under exam-time load spikes."
        ),
        "category": "technical",
        "impact_score": 8,
        "tags": ["node.js", "mongodb", "aws", "cost-aware-architecture", "real-time-systems",
                 "live-streaming", "microservices", "software-architecture", "edtech"],
        "company": "Medjeex Edutech Pvt Ltd",
        "role": "Software Engineer",
        "date_start": "2024-11-01",
        "date_end": "2025-11-01",
    },
    {
        "notion_page_id": "31e867d6-8152-810c-9380-c1ebe91da0ff",
        "title": "Custom Behavioral Analytics Pipeline — Medjeex",
        "situation": (
            "Platform needed fine-grained engagement data (streaks, watch time, quiz performance, "
            "AI usage) that Google Analytics couldn't provide, without hammering the API on every user event."
        ),
        "task": (
            "Build a custom behavioral analytics pipeline with client-side buffering to capture "
            "rich engagement signals at low server cost."
        ),
        "action": (
            "Built custom behavioral analytics pipeline (replacing Google Analytics) modeling "
            "engagement metrics — streaks, watch time, playback speed, quiz performance, AI usage "
            "— with IndexedDB client-side buffering and batched sync to minimize API load."
        ),
        "result": (
            "Replaced Google Analytics dependency for behavioral tracking. Enabled personalization "
            "across user sessions with minimal server-side overhead."
        ),
        "category": "technical",
        "impact_score": 7,
        "tags": ["analytics-pipelines", "behavioral-analytics", "indexeddb",
                 "performance-optimization", "node.js", "mongodb", "javascript", "edtech"],
        "company": "Medjeex Edutech Pvt Ltd",
        "role": "Software Engineer",
        "date_start": "2024-11-01",
        "date_end": "2025-11-01",
    },
    {
        "notion_page_id": "31e867d6-8152-812e-ae37-e729fff6ab80",
        "title": "LangChain + Google AI Pipeline for Syllabus-Scoped Learning — Medjeex",
        "situation": (
            "Platform required AI-assisted learning features strictly scoped to syllabus content "
            "— not generic LLM responses — with production-grade quality guarantees around "
            "factual accuracy and safety."
        ),
        "task": (
            "Build an AI pipeline for Q&A, answer explanations, notes, flashcards, and "
            "interactive voice Q&A — validated against a structured test suite."
        ),
        "action": (
            "Built LangChain + Google AI pipeline for syllabus-scoped Q&A, answer explanations, "
            "AI-generated notes, flashcards, and interactive voice Q&A. Validated model outputs "
            "against structured test suite covering factual accuracy, edge cases, and content "
            "safety boundaries."
        ),
        "result": (
            "AI-assisted learning features shipped to production. Model outputs validated for "
            "accuracy, edge cases, and safety — not just functional correctness."
        ),
        "category": "technical",
        "impact_score": 8,
        "tags": ["langchain", "google-ai", "ai-integration", "ai-pipeline", "nlp",
                 "voice-interface", "llm", "node.js", "python", "edtech"],
        "company": "Medjeex Edutech Pvt Ltd",
        "role": "Software Engineer",
        "date_start": "2024-11-01",
        "date_end": "2025-11-01",
    },
    {
        "notion_page_id": "31e867d6-8152-811c-aa0b-ce897085ac14",
        "title": "AI-Powered Community Discussion Platform — Medjeex",
        "situation": (
            "Edtech platform needed a discussion forum where content surfaced by relevance, "
            "not just recency — without manual moderation overhead from the operations team."
        ),
        "task": (
            "Build a community platform with intelligent auto-tagging, AI-generated responses, "
            "and a custom relevance ranking algorithm."
        ),
        "action": (
            "Built community discussion platform with syllabus-aware auto-tagging, AI-generated "
            "first responses, threaded discussions, and custom ranking algorithm balancing "
            "recency, activity, and historical relevance."
        ),
        "result": (
            "Fully automated content surfacing and moderation — zero manual curation required "
            "from operations team."
        ),
        "category": "technical",
        "impact_score": 7,
        "tags": ["node.js", "mongodb", "ai-integration", "community-platform",
                 "ranking-algorithm", "langchain", "edtech"],
        "company": "Medjeex Edutech Pvt Ltd",
        "role": "Software Engineer",
        "date_start": "2024-11-01",
        "date_end": "2025-11-01",
    },
    {
        "notion_page_id": "31e867d6-8152-8158-904f-d062126793b9",
        "title": "Internal Admin Tooling + Automated Test Question Ingestion — Medjeex",
        "situation": (
            "Operations team needed to manage courses, pricing, coupons, and test content "
            "without filing engineering tickets for every change. Offline test papers were "
            "in Word format and had to be uploaded manually."
        ),
        "task": (
            "Build admin panel for all operational workflows and automate Word document "
            "ingestion for test questions."
        ),
        "action": (
            "Built internal admin tooling for course and test management, pricing, coupons, "
            "pre-booking, and automated ingestion of offline test questions from Word documents."
        ),
        "result": (
            "Non-technical team independently manages all course operations, pricing, and "
            "test content — zero engineering involvement required for routine updates."
        ),
        "category": "technical",
        "impact_score": 6,
        "tags": ["node.js", "mongodb", "admin-tooling", "automation", "document-processing", "edtech"],
        "company": "Medjeex Edutech Pvt Ltd",
        "role": "Software Engineer",
        "date_start": "2024-11-01",
        "date_end": "2025-11-01",
    },
    {
        "notion_page_id": "31e867d6-8152-8130-8166-d27499a9b9d2",
        "title": "Production Codebase Stabilization — Ayla Voice Chat",
        "situation": (
            "Social voice app (live on Google Play) had a fragmented, undocumented Node.js "
            "backend with no clear ownership. System was neither reliably deployable nor "
            "maintainable. Inherited solo by a freelance engineer."
        ),
        "task": (
            "Take full ownership and stabilize the production backend within one month — "
            "no data loss, no behavior regression."
        ),
        "action": (
            "Took ownership of fragmented, undocumented Node.js backend; refactored and "
            "stabilized the system within one month — re-architecting into OOP-based, "
            "feature-scoped modules — while preserving all production data and behavior."
        ),
        "result": (
            "System went from undeployable/unmaintainable to production-ready within one month. "
            "All production data preserved. Zero behavior regression."
        ),
        "category": "process",
        "impact_score": 9,
        "tags": ["node.js", "mongodb", "refactoring", "technical-debt", "oop",
                 "production-systems", "codebase-stabilization", "software-architecture"],
        "company": "Ayla Voice Chat",
        "role": "Backend Engineer",
        "date_start": "2025-09-01",
        "date_end": "2025-12-01",
    },
    {
        "notion_page_id": "31e867d6-8152-81f4-b998-f80ed32560f0",
        "title": "Real-Time Voice Room System with Concurrency Safety — Ayla Voice Chat",
        "situation": (
            "Social voice app required real-time room state management where concurrent users "
            "could speak, gift, and transition roles simultaneously — with correctness "
            "guarantees under parallel load."
        ),
        "task": (
            "Design event-driven backend for voice rooms with seat controls, gifting, "
            "locking, and race condition prevention."
        ),
        "action": (
            "Designed event-driven backend for real-time voice rooms with seat-based speaking, "
            "gifting, locking, and listener-only modes. Load-tested under simulated parallel "
            "sessions to surface and resolve race conditions before production."
        ),
        "result": (
            "Race conditions identified and resolved pre-production. System stable under "
            "concurrent load in live app on Google Play."
        ),
        "category": "technical",
        "impact_score": 8,
        "tags": ["node.js", "mongodb", "event-driven-architecture", "real-time-systems",
                 "load-testing", "websockets", "concurrency"],
        "company": "Ayla Voice Chat",
        "role": "Backend Engineer",
        "date_start": "2025-09-01",
        "date_end": "2025-12-01",
    },
    {
        "notion_page_id": "31e867d6-8152-8148-8bcd-e28e60965d2a",
        "title": "Hierarchical Monetization & Settlement System — Ayla Voice Chat",
        "situation": (
            "Voice app had a 4-tier principal hierarchy (agents → managers → admins) with "
            "complex wallet flows, commissions, and governance operations — requiring "
            "correctness guarantees across financial edge cases."
        ),
        "task": (
            "Build wallet flows, commission/salary distribution, governance tooling, and "
            "settlement logic with automated edge case coverage."
        ),
        "action": (
            "Built hierarchical monetization across 4-tier principal hierarchy including "
            "wallet flows, commissions, salaries, moderation, bans, and governance tooling. "
            "Backed by automated end-to-end tests covering edge cases and settlement "
            "correctness, deployed on AWS."
        ),
        "result": (
            "Settlement correctness verified via automated test coverage across edge cases. "
            "System deployed to production on AWS."
        ),
        "category": "technical",
        "impact_score": 8,
        "tags": ["node.js", "mongodb", "monetization", "settlement-systems", "automated-testing",
                 "aws", "background-jobs", "event-driven-architecture"],
        "company": "Ayla Voice Chat",
        "role": "Backend Engineer",
        "date_start": "2025-09-01",
        "date_end": "2025-12-01",
    },
    {
        "notion_page_id": "31e867d6-8152-8192-9fd0-e7df087b805f",
        "title": "Durable Background Job Processing for Rewards & Settlements — Ayla Voice Chat",
        "situation": (
            "App needed reliable async processing for rewards, event closures, and financial "
            "settlements — operations where failure or duplicate execution would corrupt state."
        ),
        "task": (
            "Build a durable background job system with MongoDB-backed persistence and "
            "correctness guarantees."
        ),
        "action": (
            "Designed reliable background job processing for rewards, event closures, and "
            "settlements using Agenda with MongoDB; backed by automated end-to-end tests "
            "covering edge cases and settlement correctness."
        ),
        "result": (
            "Durable job processing in production with automated correctness validation. "
            "No duplicate execution or data corruption in live system."
        ),
        "category": "technical",
        "impact_score": 7,
        "tags": ["node.js", "mongodb", "background-jobs", "agenda", "automated-testing",
                 "event-driven-architecture"],
        "company": "Ayla Voice Chat",
        "role": "Backend Engineer",
        "date_start": "2025-09-01",
        "date_end": "2025-12-01",
    },
    {
        "notion_page_id": "31e867d6-8152-814f-8433-ca775f56010f",
        "title": "Microservice-Ready Architecture Design — Ayla Voice Chat",
        "situation": (
            "Initial refactor of the fragmented codebase needed to establish module boundaries "
            "that would support future microservice separation — preventing the need for a "
            "full rewrite later."
        ),
        "task": "Design feature-scoped modules with clear separation of concerns during the refactor.",
        "action": (
            "Rebuilt architecture with clear separation of concerns and feature-scoped modules "
            "designed for future microservice migration, replacing an ad-hoc codebase with a "
            "maintainable, extensible structure."
        ),
        "result": (
            "Codebase transformed from ad-hoc to maintainable and extensible — ready for "
            "microservice decomposition without rewrites."
        ),
        "category": "technical",
        "impact_score": 7,
        "tags": ["node.js", "microservices", "software-architecture", "refactoring", "oop", "production-systems"],
        "company": "Ayla Voice Chat",
        "role": "Backend Engineer",
        "date_start": "2025-09-01",
        "date_end": "2025-12-01",
    },
    {
        "notion_page_id": "31e867d6-8152-819b-8171-c8f319eb3155",
        "title": "Enterprise Website with Atomic Design System — Jayshree International (ECOWELL Group)",
        "situation": (
            "Multi-brand B2B group needed an enterprise website for Jayshree International "
            "— image and video heavy — with a scalable component architecture that could be "
            "maintained and extended without engineering overhead."
        ),
        "task": (
            "Build enterprise website end-to-end using a scalable design system, achieving "
            "top Core Web Vitals on heavy media."
        ),
        "action": (
            "Built React enterprise website (Jayshree International) end-to-end using atomic "
            "design system (atoms → molecules → organisms → pages) with centralized theming "
            "and data config."
        ),
        "result": "Achieved 0.4s LCP on an image-and-video-heavy page.",
        "category": "technical",
        "impact_score": 7,
        "tags": ["react", "atomic-design", "core-web-vitals", "performance-optimization",
                 "full-stack", "frontend"],
        "company": "ECOWELL Health & Beauty Pvt Ltd",
        "role": "Software Engineer",
        "date_start": "2025-12-01",
        "date_end": None,
    },
    {
        "notion_page_id": "31e867d6-8152-817d-b0de-d981fa536252",
        "title": "Shopify Storefront Performance: 12s → 1.7s LCP — ECOWELL Group",
        "situation": (
            "Media-heavy Shopify storefronts had 12s LCP — critically harming SEO rankings "
            "and user experience, with no clear performance optimization strategy in place."
        ),
        "task": "Diagnose and resolve LCP bottlenecks to reach acceptable Core Web Vitals scores.",
        "action": (
            "Diagnosed and resolved LCP bottlenecks on media-heavy Shopify storefronts through "
            "lazy loading, asset optimization, and delivery strategy."
        ),
        "result": "Reduced LCP from 12s to 1.7s — an 86% reduction in largest contentful paint time.",
        "category": "technical",
        "impact_score": 8,
        "tags": ["shopify", "liquid", "core-web-vitals", "performance-optimization", "frontend", "seo"],
        "company": "ECOWELL Health & Beauty Pvt Ltd",
        "role": "Software Engineer",
        "date_start": "2025-12-01",
        "date_end": None,
    },
    {
        "notion_page_id": "31e867d6-8152-81fe-a485-c8eb3ea3e7ee",
        "title": "Technical SEO, Meta Pixel & Ad Script Automation — ECOWELL Group",
        "situation": (
            "Multi-brand group relied on third-party Shopify apps for SEO, pixel tracking, "
            "and ad scripts — creating recurring subscription costs, limited control, and "
            "tracking gaps."
        ),
        "task": (
            "Replace third-party apps with in-house components and implement full analytics "
            "and ad-tracking stack across all brands."
        ),
        "action": (
            "Led technical SEO, analytics, and growth operations across brands — Meta Pixel "
            "debugging, ad script automation (Meta, Amazon), and crawlability fixes — replacing "
            "third-party Shopify apps with in-house components to eliminate recurring costs."
        ),
        "result": (
            "Eliminated recurring third-party app costs. Improved crawlability and ad tracking "
            "coverage across all brands."
        ),
        "category": "technical",
        "impact_score": 6,
        "tags": ["technical-seo", "meta-pixel", "google-analytics", "shopify", "ad-automation",
                 "cost-aware-architecture", "javascript"],
        "company": "ECOWELL Health & Beauty Pvt Ltd",
        "role": "Software Engineer",
        "date_start": "2025-12-01",
        "date_end": None,
    },
    {
        "notion_page_id": "31e867d6-8152-81ac-b075-d301f8e54ac1",
        "title": "Cross-Brand Multi-Platform Analytics Implementation — ECOWELL Group",
        "situation": (
            "Multi-brand group had fragmented or missing analytics visibility — no unified "
            "view of user behavior, traffic sources, or campaign performance across brands."
        ),
        "task": "Implement unified analytics and ad-tracking stack across all brands.",
        "action": (
            "Implemented multi-platform analytics and ad-tracking (Google Analytics, Microsoft "
            "Clarity, Meta Pixel) across brands, enabling data-driven growth decisions."
        ),
        "result": (
            "Unified analytics visibility across all brands. Enabled cross-brand performance "
            "measurement and data-driven campaign decisions."
        ),
        "category": "technical",
        "impact_score": 6,
        "tags": ["google-analytics", "microsoft-clarity", "meta-pixel", "analytics-pipelines",
                 "shopify", "javascript"],
        "company": "ECOWELL Health & Beauty Pvt Ltd",
        "role": "Software Engineer",
        "date_start": "2025-12-01",
        "date_end": None,
    },
    {
        "notion_page_id": "31e867d6-8152-816e-b935-cea3773ea08a",
        "title": "Low-Latency Market Data Ingestion Pipeline — Hedge Fund (Live NSE Futures)",
        "situation": (
            "A hedge fund's MATLAB-based trading system had no real-time NSE futures data feed. "
            "All data was pulled manually, making live automated trading impossible."
        ),
        "task": (
            "Build a production-grade, low-latency pipeline that streams live NSE futures data "
            "continuously into MATLAB without interrupting the trading system's interface."
        ),
        "action": (
            "Designed and deployed decoupled ingestion pipeline bridging live NSE futures market "
            "feeds into MATLAB execution environment via Python WebSocket-to-TCP bridge. Built "
            "binary serialization (MessagePack) and auto-reconnection for data integrity and feed "
            "resilience. Implemented in-memory O(1) snapshot access for sub-millisecond reads by "
            "the trading system, integrated with MATLAB's parallel processing (parpool) for "
            "concurrent symbol handling."
        ),
        "result": (
            "Validated across 1.9M+ market ticks in live trading conditions with zero data loss. "
            "~5ms end-to-end latency, 1,200+ ticks/sec throughput across 500 symbols."
        ),
        "category": "technical",
        "impact_score": 9,
        "tags": ["python", "websockets", "tcp-ip", "messagepack", "matlab", "parallel-computing",
                 "real-time-systems", "performance-optimization", "fintech", "data-pipelines",
                 "trading-systems"],
        "company": "Freelance — Hedge Fund Client",
        "role": "Freelance Engineer",
        "date_start": "2024-01-01",
        "date_end": "2024-06-01",
    },
    {
        "notion_page_id": "31e867d6-8152-817a-ba20-d193be977b51",
        "title": "Curriculum Analytics & Exam Pattern Modeling — CBSE (Medjeex)",
        "situation": (
            "Edtech platform needed data-driven insight into historical CBSE Class 12 exam "
            "patterns — which topics recur most, how cognitive demand distributes across years "
            "— to build smarter study prioritization for students."
        ),
        "task": (
            "Build analytics pipeline to ingest, label, and analyze historical exam papers "
            "for topic recurrence and Bloom's taxonomy distribution."
        ),
        "action": (
            "Built Python analytics pipeline to ingest, label, and analyze historical CBSE "
            "Class 12 exam papers by topic, subtopic, and Bloom's taxonomy level. Generated "
            "heatmaps and similarity analyses to surface topic recurrence patterns and cognitive "
            "demand distribution. Implemented reproducible analytics using SQLite for structured "
            "querying."
        ),
        "result": (
            "Surfaced topic recurrence and cognitive demand patterns across exam years — directly "
            "informing syllabus prioritization and study strategy recommendations."
        ),
        "category": "research",
        "impact_score": 6,
        "tags": ["python", "sqlite", "pandas", "data-visualization", "analytics-pipelines",
                 "data-analysis", "edtech"],
        "company": "Medjeex Edutech Pvt Ltd",
        "role": "Software Engineer",
        "date_start": "2024-11-01",
        "date_end": "2025-11-01",
    },
    {
        "notion_page_id": "31e867d6-8152-8146-8556-e7094ce7ec93",
        "title": "Multi-Level Image Segmentation using Modified Squirrel Search Algorithm — B.Tech Research",
        "situation": (
            "Final year B.Tech research project at MAKAUT (2024) on improving multi-level "
            "image thresholding using heuristic optimization. Baseline SSA had slow convergence "
            "and suboptimal PSNR."
        ),
        "task": (
            "Modify the Squirrel Search Algorithm to improve convergence speed and PSNR over "
            "baseline SSA and competing heuristics, validated on benchmark datasets."
        ),
        "action": (
            "Developed multi-level image thresholding system using modified SSA to optimize "
            "threshold selection across multiple intensity levels. Modified convergence behavior "
            "to improve speed and PSNR vs baseline SSA and competing heuristics. Conducted "
            "systematic comparative benchmarking across multiple benchmark datasets."
        ),
        "result": (
            "Demonstrated quantitative improvement in convergence speed and PSNR over baseline "
            "SSA across benchmark datasets. Published as B.Tech final year research project, "
            "MAKAUT 2024."
        ),
        "category": "research",
        "impact_score": 6,
        "tags": ["python", "matlab", "image-processing", "heuristic-optimization", "research",
                 "computer-vision", "optimization"],
        "company": "Cooch Behar Government Engineering College (MAKAUT)",
        "role": "B.Tech Research Student",
        "date_start": "2023-09-01",
        "date_end": "2024-06-01",
    },
]


def ensure_tag(conn: sqlite3.Connection, name: str) -> int:
    conn.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", [name])
    return conn.execute("SELECT id FROM tags WHERE name = ?", [name]).fetchone()[0]


def seed(conn: sqlite3.Connection) -> int:
    count = 0
    for ach in ACHIEVEMENTS:
        existing = conn.execute(
            "SELECT id FROM achievements WHERE notion_page_id = ?",
            [ach["notion_page_id"]],
        ).fetchone()
        ach_id = existing[0] if existing else str(uuid.uuid4())

        # v2: writing to legacy TEXT columns (company, role) on achievements.
        # resume_builder.py uses these as fallback when role_id FK is not yet set.
        # Once migrate_v2.py populates the roles table and backfills role_id, these
        # TEXT columns can be deprecated — but retain them until then.
        conn.execute(
            """INSERT INTO achievements
               (id, notion_page_id, title, situation, task, action, result,
                category, impact_score, date_start, date_end, company, role, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
               ON CONFLICT(notion_page_id) DO UPDATE SET
               title=excluded.title, situation=excluded.situation, task=excluded.task,
               action=excluded.action, result=excluded.result, category=excluded.category,
               impact_score=excluded.impact_score, date_start=excluded.date_start,
               date_end=excluded.date_end, company=excluded.company, role=excluded.role,
               updated_at=datetime('now')""",
            [ach_id, ach["notion_page_id"], ach["title"], ach.get("situation"),
             ach.get("task"), ach["action"], ach["result"], ach["category"],
             ach["impact_score"], ach.get("date_start"), ach.get("date_end"),
             ach.get("company"), ach.get("role")],
        )

        # Sync tags
        conn.execute("DELETE FROM achievement_tags WHERE achievement_id = ?", [ach_id])
        for tag_name in ach.get("tags", []):
            tag_id = ensure_tag(conn, tag_name)
            conn.execute(
                "INSERT OR IGNORE INTO achievement_tags (achievement_id, tag_id) VALUES (?, ?)",
                [ach_id, tag_id],
            )
        count += 1

    conn.execute(
        """INSERT INTO sync_metadata (table_name, last_sync_at, record_count)
           VALUES ('achievements', datetime('now'), ?)
           ON CONFLICT(table_name) DO UPDATE SET
           last_sync_at=datetime('now'), record_count=excluded.record_count""",
        [count],
    )
    conn.commit()
    return count


if __name__ == "__main__":
    if not DB_PATH.exists():
        print(f"Error: Database not found at {DB_PATH}")
        print("Run: python scripts/init_sqlite.py")
        raise SystemExit(1)

    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        n = seed(conn)
        print(f"Seeded {n} achievements into {DB_PATH}")
    finally:
        conn.close()
