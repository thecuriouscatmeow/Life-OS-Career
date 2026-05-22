# Proof Points & Content Bank
**Subject:** Saahil Basak
**Date:** 2026-05-21
**Use:** Keep this open in a side window during a marathon. Every number, mapping, and pitch length you need is below. Don't re-open the resume mid-DM — copy from here.

---

## 1. Numbers Cheat Sheet

Every metric from the resume with the one-sentence story attached. Copy the number, copy the story, or both.

### ECOWELL Health & Beauty (Dec 2025 – present)

| Metric | Story (drop-in-anywhere sentence) |
|---|---|
| **14-phase agentic AI pipeline** | Shipped a 14-phase agentic AI pipeline in Python — async crawling, parallel specialist agents (E-E-A-T, SERP, Entity, Psychology), structured JSON contracts between stages. |
| **Weeks → hours** | Collapsed recurring SEO audit and business-intelligence workflows from weeks of manual work into hours of pipeline runtime. |
| **12s → 1.7s LCP (86%)** | Cut Shopify LCP from 12 seconds to 1.7 seconds — an 86% improvement — through lazy loading, asset optimization, and delivery tuning. |
| **1.5s LCP (Jayshree)** | Architected a React enterprise site (Jayshree International) end-to-end with an atomic design system and centralized theming; achieved 1.5s LCP on a media-heavy marketing page. |
| **Replaced 3rd-party Shopify apps** | Replaced high-cost 3rd-party Shopify apps with custom in-house technical components (pixel tracking, ad automation, crawlability) to eliminate recurring overhead. |

### Ayla Voice Chat (Sep–Dec 2025)

| Metric | Story |
|---|---|
| **30-day stabilization** | Took over a fragmented Node.js real-time backend and stabilized production in one month — re-architected into OOP with repository-pattern data access — zero regressions, zero data-loss incidents. |
| **Zero race conditions** | Shipped an event-driven WebSocket backend for real-time voice rooms; load-tested concurrent sessions to exhaustion with zero race-condition incidents observed in production. |
| **Split-brain resolved** | Modeled room lifecycle as an explicit state machine over WebSockets — join, promote, demote, kick, disconnect became atomic transitions — resolving the split-brain synchronization failures of the prior implementation. |
| **4-tier monetization hierarchy** | Owned end-to-end monetization across a 4-tier principal hierarchy — wallets, commissions, salaries, moderation, governance — with an append-only MongoDB ledger ensuring settlement correctness under concurrent writes. |
| **Background jobs (Agenda)** | Designed reliable background job processing for rewards, event closures, and settlements using Agenda with MongoDB, backed by automated end-to-end tests covering edge cases and settlement correctness. |

### Medjeex Edutech (Jun 2024 – Sep 2025)

| Metric | Story |
|---|---|
| **2,000+ students** | Architected a microservices LMS serving 2,000+ students — auth, courses, assessments, AI, analytics, video — running for over a year with zero production incidents. |
| **10 microservices** | Built 10 microservices on Node.js / Express / MongoDB / AWS powering course streaming, live classes, and AI study tools. |
| **100+ concurrent users, sub-200ms** | Real-time quiz engine on Socket.IO — 100+ concurrent users at sub-200ms latency, server-authoritative game loop and phased state machine for tamper-proof scoring. |
| **30+ screens (React/Redux)** | Built 30+ screens in React/Redux for the full edtech product surface, from auth to results analytics. |
| **Sub-180ms APIs** | Load-tested to 1,000 concurrent users with API responses consistently under 180ms. |
| **2,000+ lectures processed** | AI content pipeline auto-generating notes, flashcards, MCQs, and podcasts from 2,000+ lectures on AWS S3 using Gemini API, LangChain, and YouTube Transcript API. |
| **99.8% OMR accuracy / 80% faster** | OMR engine in Python + OpenCV — 99.8% accuracy on JEE/NEET sheets, 80% faster result processing, with a FastAPI verification dashboard. |
| **WebRTC live class** | Built a multi-participant live class system with mediasoup SFU, WebRTC, and Socket.IO — SFU routing, lobby controls, moderator-grade session management. |
| **Custom behavioral analytics** | Replaced Google Analytics with a custom pipeline — streaks, watch time, playback speed, quiz performance, AI usage — using IndexedDB client-side buffering and batched sync to cut API load. |
| **AWS free-tier architecture** | Architected a service-separated backend (auth, tests, courses, AI, analytics) deployed within AWS free-tier constraints — every architectural call was a three-way trade-off between cost, latency, and reliability. |

### Hedge Fund Market Data (Jan–Jun 2024)

| Metric | Story |
|---|---|
| **Millions of ticks, zero data loss** | Validated a Python WebSocket-to-TCP bridge across millions of NSE futures ticks in live trading conditions with zero data loss under sustained load. |
| **Sub-millisecond reads** | Implemented in-memory O(1) snapshot access for sub-millisecond reads by the trading system, integrated with MATLAB's parallel processing for concurrent symbol handling. |
| **MessagePack + auto-reconnect** | Built binary serialization (MessagePack) and auto-reconnection for data integrity and feed resilience under sustained throughput across hundreds of symbols. |
| **Interface unchanged** | Bridged live NSE futures feeds into a MATLAB execution environment without modifying the trading system's interface — keeping the existing strategy code untouched. |

---

## 2. JD Keyword → Proof Point Mapping

When you see these phrases in a job description, deploy these proofs. **One or two per message, never more.**

| JD Keyword / Phrase | Deploy these proofs |
|---|---|
| Real-time / WebSockets / Socket.IO | Ayla state machine (30-day takeover) · Medjeex quiz engine (100+ concurrent, sub-200ms) |
| AI / LLM / Agents / LangChain | ECOWELL 14-phase pipeline · Medjeex AI content pipeline (2,000+ lectures, Gemini + LangChain) |
| Microservices / Service-oriented | Medjeex (10 microservices on AWS free-tier) |
| Event-driven architecture | Ayla event-driven WebSocket backend |
| Scaling / Production load | Medjeex (2,000+ students, sub-180ms APIs, load-tested to 1k concurrent) |
| Performance / Latency / Optimization | 12s → 1.7s LCP (86%) · Sub-200ms quiz · Sub-millisecond hedge fund reads |
| Node.js / TypeScript | All three startups — lead with most recent that matches the domain |
| Python | ECOWELL pipeline · Hedge fund bridge · Medjeex OMR engine |
| MongoDB | Ayla append-only ledger · Medjeex services |
| PostgreSQL / SQL | Part of toolkit — no anchor project; mention in stack list, don't anchor a story |
| AWS | Medjeex free-tier microservices · Ayla production deploy |
| React / Frontend | Jayshree (1.5s LCP) · Medjeex (30+ screens, Redux) |
| WebRTC / Streaming | Medjeex mediasoup SFU live classes |
| Refactoring / Inheriting code | Ayla (fragmented → stable in 30 days) |
| End-to-end ownership / Solo engineer | All three — lead with Medjeex (founding engineer) |
| Startup / Early-stage / 0→1 | All three — lead with Medjeex (blank repo to 2,000+ users) |
| Shopify / E-commerce | ECOWELL (12s→1.7s LCP, custom internal apps) |
| Data pipelines / Streaming data | Hedge fund (millions of ticks, zero loss) · ECOWELL 14-phase |
| Fintech / Trading systems | Hedge fund (MATLAB + NSE bridge) |
| EdTech | Medjeex (full platform) |
| Production reliability / Incident-free | Medjeex (1+ year, zero incidents) · Ayla (zero regressions in 30-day refactor) |
| State machines / Distributed state | Ayla room lifecycle · Medjeex quiz engine |
| Golang / Go | "Currently growing — on side projects, not production yet" — be honest, don't overclaim |
| Rust | Same as Go — honest framing |
| Concurrency / Parallel processing | Hedge fund MATLAB parallel · Ayla concurrent voice sessions |
| Background jobs / Workers | Ayla (Agenda + MongoDB for rewards, settlements) |
| Auth / OAuth / JWT | Medjeex auth service · Ayla OAuth |
| Analytics / Observability | Medjeex custom behavioral analytics (replaced GA) |
| OOP / Design patterns | Ayla repository-pattern refactor |
| Ledgers / Financial correctness | Ayla append-only MongoDB ledger (4-tier monetization) |
| OpenCV / Computer Vision | Medjeex OMR engine (99.8% accuracy) |
| FastAPI | Medjeex OMR verification dashboard |
| Performance optimization (Web Vitals) | ECOWELL 12s→1.7s LCP |
| Atomic Design / Design systems | Jayshree International React build |

---

## 3. Three Pitch Lengths

### 10-Second Pitch (one-liner — for "what do you do?")

> I'm a backend & systems engineer — two years across three startups, building real-time systems, AI pipelines, and production backends end-to-end.

### 30-Second Pitch (~75 words — for warm intros, recruiter screens, networking events)

> I'm a backend & systems engineer with two years across three early-stage startups in completely different domains — edtech, real-time social, and consumer-goods commerce. In each one I've been the engineer who takes a system from zero or from broken to production: shipped a 14-phase agentic AI pipeline, stabilized a fragmented real-time backend in 30 days, and built an LMS serving 2,000+ students. Stack is Node.js, Python, AWS — with Go and Rust growing.

### 60-Second Pitch (~150 words — for screening calls, interview openers)

> I'm a backend and systems engineer with around two years across three early-stage startups, each in a completely different industry — which is part of how I think about my own range.
>
> At Medjeex, an edtech startup, I was the founding engineer and shipped the complete platform from a blank repo — 10 microservices on Node.js and AWS, a React frontend with 30+ screens, a custom AI content pipeline, and a real-time quiz engine — serving 2,000+ students with sub-180ms APIs.
>
> At Ayla Voice Chat, I inherited a fragmented real-time voice-room backend with race conditions in production. I stabilized it in 30 days with zero regressions, modeling the room lifecycle as an explicit state machine over WebSockets.
>
> Currently at ECOWELL, I'm building agentic AI pipelines — most recently a 14-phase pipeline that collapses recurring business workflows from weeks to hours.
>
> What I'm looking for is a role where one engineer can own the system end-to-end, in a team where I can learn faster than I can on my own.

---

## 4. Universal Rules for Picking Proof Points

1. **One proof per message.** Listing all three startups in one DM is a tell that you didn't read the JD.
2. **Match domain when you can.** Edtech company → lead with Medjeex. Real-time / social → lead with Ayla. AI / consumer → lead with ECOWELL.
3. **Match scale to scale.** Company has 50 employees → the AWS-free-tier story lands. Company has 5,000 → lean on production reliability ("ran 1+ year, zero incidents").
4. **Numbers come out verbatim.** "Around 2,000 students" is weaker than "2,000+ students." "Pretty fast" is weaker than "sub-200ms."
5. **When in doubt, lead with Ayla.** The 30-day takeover is the most universally impressive — every team has a horror story about inherited code, and yours has a clean ending.
6. **Don't overclaim Go and Rust.** "Growing — on side projects" is honest and credible. "Production Go experience" is testable in 30 seconds and you'll fail.
