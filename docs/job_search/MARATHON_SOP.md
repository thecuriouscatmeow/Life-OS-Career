# Marathon SOP & Pre-flight
**Subject:** Saahil Basak — Job Search Operating Manual
**Date:** 2026-05-21
**Use:** Run the **Pre-flight** once before starting. Run the **Daily SOP** every working day. Run the **Weekly Retrospective** every Sunday.

> **The single meta-rule:** Volume per *sustained week* beats volume per heroic day. The marathon is won by the engineer who's still sending applications on week 6, not the one who sent 200 in week 1 and burned out.

---

## 1. Pre-flight Checklist

Run this ONCE before starting the marathon. Don't start outreach until every box is checked — friction now compounds for weeks.

### Profile surfaces
- [ ] LinkedIn "Open to Work" set to **recruiters-only** (private), not the public green banner
- [ ] LinkedIn headline updated (from `LINKEDIN_CONTENT.md` §4)
- [ ] LinkedIn About section updated (§5)
- [ ] LinkedIn experience entries updated for all 4 roles (§6)
- [ ] LinkedIn top 3 skills pinned: Node.js, Python, MongoDB
- [ ] LinkedIn Featured section: resume PDF + portfolio URL pinned
- [ ] Custom LinkedIn URL set: `linkedin.com/in/saahilbasak`
- [ ] LinkedIn banner uploaded (1584×396)
- [ ] Professional headshot uploaded
- [ ] Wellfound / AngelList profile filled, "Looking" toggle on
- [ ] Naukri profile updated, resume uploaded, last-modified within 7 days
- [ ] Instahyre profile filled (high-signal for India backend)
- [ ] GitHub: pinned repos chosen, top READMEs have a "billboard" opening paragraph
- [ ] Portfolio domain live, SSL valid, mobile-tested

### Artifacts ready
- [ ] Generic resume PDF rendered to stable URL: `https://saahilbasak.vercel.app/resume`
- [ ] At least 2 archetype-specific resume variants ready (backend-systems, ai-engineering)
- [ ] Cover letter template adapted for cold use (per `cover_letter_generic.md`)
- [ ] Outreach templates open in tab: `outreach/` (pick the file matching your channel — start with `outreach/00-overview.md`)
- [ ] Application Q&A open in tab: `APPLICATION_QA.md`
- [ ] Proof points open in tab: `PROOF_POINTS.md`

### Operational
- [ ] Calendar has 5 interview-slot blocks pre-marked for each upcoming week (e.g., Tue/Thu 11:00 and 16:00, Fri 14:00)
- [ ] Email signature has: name + title + portfolio + LinkedIn + Calendly
- [ ] Calendly link tested end-to-end from an incognito browser
- [ ] CRM (Notion Job Tracker) freshly synced; `/today-todo` runs clean
- [ ] Browser bookmarks bar: LinkedIn search, Wellfound, Naukri, Instahyre, HN Who's Hiring, this repo's `docs/`
- [ ] LinkedIn saved searches:
  - "Backend Engineer Delhi (last 24h)"
  - "Backend Engineer Remote (last 24h)"
  - "Node.js startup India (last week)"
  - "Backend Engineer Bangalore (last week)" — if open to relocation

### Capacity
- [ ] Daily volume target chosen (see SOP below) and written down somewhere visible
- [ ] At least one rest day per 6 working days pre-blocked on calendar
- [ ] Phone notifications for LinkedIn + Gmail ON (so reply windows aren't missed)
- [ ] Sleep schedule sustainable for 6+ weeks (this is the marathon, not the sprint)

---

## 2. Tiered Target List

Maintain this in Notion's Job Tracker with a `tier` field. Tier defines effort per application — the goal is to spend effort proportional to expected outcome.

### Tier A — Custom + Outreach (5–10 companies live at any time)
**Criteria:**
- Role description matches at least 3 of your strongest proof points
- The company / product / team is one you'd accept an offer from if it came in
- There's a public face you could reach (engineering team on LinkedIn / GitHub / blog)

**Effort per application: ~30 min**
- Generate a tailored resume variant via `/create-resume`
- Write a custom cover letter via `/create-cover-letter`
- Apply via portal
- Send LinkedIn DM to a hiring manager or engineer on the team (`outreach/02-linkedin-connect-dms.md`)
- Hunt for a warm intro through 2nd-degree LinkedIn connections
- Log in CRM with `tier: A`, set 4-day follow-up

### Tier B — Tailored Portal, No Outreach (20–40 live)
**Criteria:**
- Role matches at least 2 proof points
- Company is plausible but you don't know enough yet to be genuinely excited
- Public engineering surface is small / not worth the outreach time

**Effort per application: ~10 min**
- Use a generic resume variant matching the role archetype
- Skim the JD; rewrite 2 lines of the cover letter to match
- Apply via portal
- Log in CRM with `tier: B`, set 10-day follow-up

### Tier C — One-Click / EasyApply (50+ live)
**Criteria:**
- Any role matching your title and YOE band
- Channels: LinkedIn EasyApply, Wellfound one-click, Instahyre auto-apply

**Effort per application: ~2 min**
- Apply with generic resume
- No cover letter
- Log in CRM with `tier: C`, no follow-up

### Tier ratio target
- **A : B : C = 1 : 3 : 10** per week
- Example weekly target: 5 A + 15 B + 50 C = **70 applications/week**
- The wins disproportionately come from Tier A — but B and C fill the funnel and keep momentum from collapsing on slow weeks
- If you find yourself making everything Tier A, you're not being selective enough. If everything is Tier C, you're not being intentional enough.

---

## 3. Daily SOP

A working day is **4–5 hours of focused outreach**. More than that and quality collapses; less and the funnel doesn't fill.

### Time blocks (sample — adjust to your peak hours)

| Block | Time | Activity | Volume target |
|---|---|---|---|
| 1 | 09:00–10:00 | Tier A applications (custom resume + cover letter + outreach) | 1–2 applications |
| 2 | 10:00–10:45 | LinkedIn DMs (warm intros + cold connects) | 8–12 messages |
| 3 | 10:45–11:00 | Break — **do not skip** | |
| 4 | 11:00–12:00 | Tier B applications (portal + light tailoring) | 5–8 applications |
| 5 | 14:00–14:30 | Tier C applications (EasyApply / one-click) | 15–25 applications |
| 6 | 14:30–15:00 | Follow-ups (`/today-todo` queue: day-4, day-10, day-21) | clear queue |
| 7 | 15:00–15:30 | Tomorrow's queue: shortlist Tier A targets for tomorrow | 2–3 prepped |

### Daily volume target (median)
- **2 A + 6 B + 20 C = 28 applications/day**
- **10 LinkedIn DMs/day**
- **All follow-ups cleared**

### Hard rules
- **No new applications after 15:30.** Late afternoon is for replies, not for sending.
- **No "just one more"** when fatigue hits. Quality collapses past the wall — that one rushed application is the one with the typo that ends the application.
- **Touch every reply within 4 working hours.** This is the highest-leverage rule in the entire SOP. Recruiter and hiring-manager replies have a half-life of roughly a day.
- **Fill the per-company dossier (5 min)** the moment a reply comes in — before the screening call lands on your calendar.

### What NOT to do during the marathon
- Don't redesign your resume mid-week. Lock the design before pre-flight; iterate only between weeks.
- Don't refactor your outreach templates daily. Run the template for at least 25 sends before changing it (you need signal, not impressions).
- Don't research a company for 45 minutes for a Tier C application. The tier is the budget.

---

## 4. Stop Conditions

Three rules. Written down explicitly so you don't negotiate with yourself when tired.

### Rule 1 — Stop for the day when:
- Daily target hit (28 apps + 10 DMs + follow-ups cleared), **OR**
- 4 hours of focused work done, **OR**
- Quality is collapsing (you're making mistakes, generic messages, mis-personalizations)
— whichever comes first.

### Rule 2 — Take a full day off when:
- Every 6th working day, no exceptions, calendar-blocked in advance
- The morning you wake up dreading opening LinkedIn — no negotiation, take it
- The day after a heavy interview day (4+ hours of interviews in one day)

### Rule 3 — Pause and re-tune when:
- After 50 Tier-A + B applications, reply rate < 10% → diagnose:
  - Subject lines? Resume? Wrong tier of company? Wrong roles?
  - Change **one variable** for the next 25 applications, then re-measure
- After 30 LinkedIn DMs, reply rate < 15% → diagnose:
  - Connection note? Opener? Target audience? Send time?
  - Same rule: change one variable, measure
- Two interview-stage rejections in the same week with the same feedback → that's signal, not noise:
  - Address it (mock interview, weak proof point, missing skill claim)
  - Don't send more before tuning

---

## 5. Weekly Retrospective (Sunday, 15 minutes)

Track this in Notion or a markdown file. The goal isn't a beautiful dashboard — it's the **one tuning question** at the end.

### Numbers (fill in)
- Applications sent: ___ (target: 70)
  - Tier A: ___ / Tier B: ___ / Tier C: ___
- LinkedIn DMs sent: ___ (target: 50)
- Replies received: ___ → reply rate: ___%
- Screening calls held: ___
- Interview rounds held: ___
- Offers / verbal indications: ___

### Qualitative (one sentence each — don't write essays)
- **What worked this week?**
- **What didn't?**
- **What ONE variable will I change next week?** (not three — one)
- **Energy check (1–10):** ___ · If <5 for two weeks running, the marathon is broken — re-tune harder, take a longer break, or shrink the daily target.

### The retro question hierarchy
1. If reply rate is the problem → tune the outreach / resume / targeting
2. If reply rate is fine but screening calls don't convert → tune the screening pitch (PROOF_POINTS §3)
3. If screening calls convert but later rounds don't → tune the deeper interview prep (APPLICATION_QA + per-company dossier)
4. If offers come in but aren't ones you want → the issue is targeting, not execution. Re-tier your list.

---

## 6. Common Failure Modes (read this when something feels off)

| Symptom | Likely cause | Fix |
|---|---|---|
| Reply rate <5% on Tier A | Resume not making it past ATS, OR cover letter generic | Re-check resume keywords vs JD; tighten cover letter opener |
| 30% reply rate but 0 offers | Screening pitch is weak | Practice the 60-second pitch out loud; record yourself |
| Burnt out by Wednesday | Daily target too high | Cut target by 30% for 2 weeks, measure pipeline impact (usually negligible) |
| Forgetting which company is which on calls | Skipping the dossier | Always fill the 5-min dossier before any conversation |
| Saying yes to every interview slot | Calendar blocks not pre-set | Block 5 interview slots per week in advance; nothing outside those |
| Spending 2 hours on one Tier C | Tier discipline broken | The tier IS the budget. If you spent 30 min, it was a Tier B; relabel it. |
