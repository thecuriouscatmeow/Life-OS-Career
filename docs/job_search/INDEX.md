# Job-Search Toolkit — Retrieval Index

**Subject:** Saahil Basak job-search toolkit
**Updated:** 2026-05-22
**Pair file:** `INDEX.json` (machine-readable, the one Haiku actually reads)

## What this is

A retrieval index over every chunk of routable content in `docs/job_search/` — outreach templates, application Q&A answers, proof points, marathon SOP entries, reply playbook templates, and the KaTeX debugging story. A cheap Haiku agent reads `INDEX.json`, matches a natural-language query against `answers[].intent_phrases` and `answers[].tags`, picks the right chunk, and extracts it via the per-answer `extract_cmd` — never loading a whole file. When no exact match exists, `remix_recipes` documents how to blend two answers; when no recipe fires, `fallback_strategy` documents the tag-overlap rule.

## How to query

Every answer has an `anchor` (the section heading line) and an `extract_cmd` of the form `awk '/^<heading-prefix>/,/<terminator>/' <file>`. Run the `extract_cmd` from the repo root and you get exactly the chunk — no more, no less. Example: query "linkedin message to a hiring manager for a role i applied to" matches `outreach.linkedin.connect_dm.hm.applied_specific_job`; running its `extract_cmd` returns the connect note + post-accept DM pair and nothing else.

## Answer catalog

Sorted by channel, then audience. 94 entries total.

| ID | Label | Channel | File | Top tags |
|---|---|---|---|---|
| qa.q01.tell_about_yourself | Q1 — Tell us about yourself | application_form | APPLICATION_QA.md | application_qa, tell_about_yourself, pitch |
| qa.q02.why_company_role | Q2 — Why this role / Why this company | application_form | APPLICATION_QA.md | application_qa, why_company, why_role |
| qa.q03.project_proud_of | Q3 — A project you're proud of | application_form | APPLICATION_QA.md | application_qa, project_proud_of, medjeex |
| qa.q04.hardest_challenge | Q4 — The hardest technical challenge | application_form | APPLICATION_QA.md | application_qa, hardest_challenge, ayla |
| qa.q05.time_failed | Q5 — A time you failed and what you learned | application_form | APPLICATION_QA.md | application_qa, time_failed, medjeex |
| qa.q06.why_leaving | Q6 — Why are you looking / leaving | application_form | APPLICATION_QA.md | application_qa, why_leaving, growth |
| qa.q07.strengths | Q7 — Strengths | application_form | APPLICATION_QA.md | application_qa, strengths |
| qa.q08.weaknesses | Q8 — Weaknesses | application_form | APPLICATION_QA.md | application_qa, weaknesses |
| qa.q09.five_year_plan | Q9 — Where do you see yourself in 5 years | application_form | APPLICATION_QA.md | application_qa, 5_year_plan, career_trajectory |
| qa.q10.salary | Q10 — Salary expectations | application_form | APPLICATION_QA.md | application_qa, salary, negotiation |
| qa.q11.why_hire | Q11 — Why should we hire you | application_form | APPLICATION_QA.md | application_qa, why_hire |
| qa.q12.ideal_environment | Q12 — Ideal work environment | application_form | APPLICATION_QA.md | application_qa, ideal_environment, culture_fit |
| qa.q13.conflict_handling | Q13 — Conflict / disagreement on a team | application_form | APPLICATION_QA.md | application_qa, conflict_handling, teamwork |
| qa.q14.initiative | Q14 — A time you took initiative | application_form | APPLICATION_QA.md | application_qa, initiative, ecowell |
| qa.q15.tight_deadline | Q15 — Tight deadline | application_form | APPLICATION_QA.md | application_qa, tight_deadline, ayla |
| qa.q16.learned_quickly | Q16 — Learned something quickly | application_form | APPLICATION_QA.md | application_qa, learned_quickly, hedge_fund |
| qa.q17.difficult_colleague | Q17 — Difficult colleague | application_form | APPLICATION_QA.md | application_qa, difficult_colleague, defensive |
| qa.q18.motivation | Q18 — What motivates you | application_form | APPLICATION_QA.md | application_qa, motivation, ownership |
| qa.q19.stay_current | Q19 — How you stay current with tech | application_form | APPLICATION_QA.md | application_qa, stay_current, learning_habits |
| qa.q20.questions_to_ask | Q20 — Questions to ask the interviewer | application_form | APPLICATION_QA.md | application_qa, questions_to_ask |
| qa.q21.strategic_frame | Q21 — Anything else: strategic frame + rules | application_form | APPLICATION_QA.md | application_qa, anything_else, rules |
| qa.q21a.general | Q21a — Anything else: general default | application_form | APPLICATION_QA.md | anything_else, general, domain_agnostic |
| qa.q21b.edtech | Q21b — Anything else: EdTech | application_form | APPLICATION_QA.md | anything_else, edtech, medjeex |
| qa.q21c.ai_agentic | Q21c — Anything else: AI / LLM / Agentic | application_form | APPLICATION_QA.md | anything_else, ai, agentic |
| qa.q21d.real_time | Q21d — Anything else: Real-time / infra | application_form | APPLICATION_QA.md | anything_else, real_time, distributed |
| qa.q21e.fintech | Q21e — Anything else: Fintech / market data | application_form | APPLICATION_QA.md | anything_else, fintech, hedge_fund |
| qa.q21f.consumer_ecom | Q21f — Anything else: Consumer / e-com / SaaS | application_form | APPLICATION_QA.md | anything_else, consumer, ecommerce |
| qa.q21g.early_stage | Q21g — Anything else: Early-stage startup | application_form | APPLICATION_QA.md | anything_else, early_stage, founding_engineer |
| qa.q21h.referral | Q21h — Anything else: Warm referral | application_form | APPLICATION_QA.md | anything_else, referral, has_referrer |
| qa.q21i.partial_fit | Q21i — Anything else: Partial-fit gap | application_form | APPLICATION_QA.md | anything_else, partial_fit, gap |
| qa.q21j.short | Q21j — Anything else: Short (<=300 chars) | application_form | APPLICATION_QA.md | anything_else, short, tight_field |
| qa.q21.decision_tree | Q21 — Decision tree for picking a variant | application_form | APPLICATION_QA.md | anything_else, decision_tree |
| qa.universal_rules | Universal Rules for every answer | application_form | APPLICATION_QA.md | rules, writing_guide |
| outreach.cold_email.standard | Cold Email — full template + 3 subject options | cold_email | outreach/01-cold-email.md | cold_email, subject_line, hiring_manager |
| stories.katex.article | KaTeX — Long-form LinkedIn Article (~2,000 words) | linkedin | stories/katex-debugging.md | article, linkedin, long_form |
| stories.katex.feed_post | KaTeX — Short LinkedIn feed post (~250 words) | linkedin | stories/katex-debugging.md | feed_post, linkedin, short |
| stories.katex.alt_hooks | KaTeX — Five alt hooks for the short post | linkedin | stories/katex-debugging.md | alt_hooks, linkedin, ab_test |
| outreach.linkedin.connect_dm.hm.applied_specific_job | LinkedIn Connect+DM — Hiring Manager (applied) | linkedin | outreach/02-linkedin-connect-dms.md | linkedin, connect_note, hiring_manager |
| outreach.linkedin.connect_dm.recruiter.applied_specific_job | LinkedIn Connect+DM — Recruiter (applied) | linkedin | outreach/02-linkedin-connect-dms.md | linkedin, connect_note, recruiter |
| outreach.linkedin.connect_dm.generic_referral_hunt | LinkedIn Connect+DM — Generic referral hunt | linkedin | outreach/02-linkedin-connect-dms.md | linkedin, referral_hunt, broad_network |
| outreach.linkedin.connect_dm.founder.no_posted_role | LinkedIn Connect+DM — Founder / CTO (no posted role) | linkedin | outreach/02-linkedin-connect-dms.md | linkedin, founder, no_posted_role |
| outreach.linkedin.connect_dm.engineer_ic.no_posted_role | LinkedIn Connect+DM — Engineer / IC (peer, intel) | linkedin | outreach/02-linkedin-connect-dms.md | linkedin, engineer_ic, peer |
| outreach.linkedin.connect_dm.met_briefly | LinkedIn Connect+DM — Met briefly / mutual intro | linkedin | outreach/02-linkedin-connect-dms.md | linkedin, met_briefly, warm_reconnect |
| outreach.linkedin.inmail.hm_specific_job | LinkedIn InMail — HM, specific posted job | linkedin | outreach/03-linkedin-inmail.md | linkedin, inmail, hiring_manager |
| outreach.linkedin.inmail.founder_no_role | LinkedIn InMail — Founder / CTO, no posted role | linkedin | outreach/03-linkedin-inmail.md | linkedin, inmail, founder |
| outreach.linkedin.inmail.engineer_ic | LinkedIn InMail — Engineer / IC at target company | linkedin | outreach/03-linkedin-inmail.md | linkedin, inmail, engineer_ic |
| outreach.linkedin.inmail.referral_hunt | LinkedIn InMail — Referral hunt (intro request) | linkedin | outreach/03-linkedin-inmail.md | linkedin, inmail, referral_hunt |
| outreach.linkedin.inmail.recruiter_cold | LinkedIn InMail — Cold to a recruiter | linkedin | outreach/03-linkedin-inmail.md | linkedin, inmail, recruiter |
| outreach.whatsapp.general | WhatsApp — General warm contact | whatsapp | outreach/04-whatsapp.md | whatsapp, warm_contact, no_referrer |
| outreach.whatsapp.referred | WhatsApp — Referred by Mr. A | whatsapp | outreach/04-whatsapp.md | whatsapp, referred, has_referrer |
| outreach.whatsapp.hr_no_job_id | WhatsApp — HR, no Job ID | whatsapp | outreach/04-whatsapp.md | whatsapp, hr, no_posted_role |
| outreach.whatsapp.hr_with_job_id | WhatsApp — HR, specific Job ID | whatsapp | outreach/04-whatsapp.md | whatsapp, hr, job_id |
| outreach.forwardable.whatsapp | Forwardable — WhatsApp blurb for a friend | forwardable | outreach/05-forwardable.md | forwardable, whatsapp, third_person |
| outreach.forwardable.linkedin_post | Forwardable — LinkedIn post for a friend | forwardable | outreach/05-forwardable.md | forwardable, linkedin, endorsement |
| outreach.freelance_inbound.standard | Freelance Inbound — Standard reply | freelance_inbound | outreach/06-freelance-inbound.md | freelance_inbound, calendly, standard |
| outreach.freelance_inbound.short | Freelance Inbound — Short reply | freelance_inbound | outreach/06-freelance-inbound.md | freelance_inbound, short, low_context |
| outreach.freelance_inbound.filter | Freelance Inbound — Filter reply | freelance_inbound | outreach/06-freelance-inbound.md | freelance_inbound, filter, qualifying |
| stories.katex.q1_hardest_bug | KaTeX Q1 — Hardest bug / technical challenge | interview_verbal | stories/katex-debugging.md | story, katex, hardest_challenge |
| stories.katex.q2_boundary_debugging | KaTeX Q2 — Debugging across system boundaries | interview_verbal | stories/katex-debugging.md | story, katex, boundary_debugging |
| stories.katex.q3_learn_quickly | KaTeX Q3 — Learn something quickly | interview_verbal | stories/katex-debugging.md | story, katex, learned_quickly |
| stories.katex.q4_debug_process | KaTeX Q4 — Describe your debugging process | interview_verbal | stories/katex-debugging.md | story, katex, debugging_process |
| stories.katex.q5_going_deeper | KaTeX Q5 — Went deeper than the task asked | interview_verbal | stories/katex-debugging.md | story, katex, going_deeper |
| stories.katex.q6_documentation | KaTeX Q6 — Wrote internal documentation | interview_verbal | stories/katex-debugging.md | story, katex, documentation |
| proof_points.numbers.ecowell | Proof Points — ECOWELL numbers (Dec 2025+) | content_bank | PROOF_POINTS.md | numbers, ecowell, ai, shopify |
| proof_points.numbers.ayla | Proof Points — Ayla numbers (Sep–Dec 2025) | content_bank | PROOF_POINTS.md | numbers, ayla, real_time |
| proof_points.numbers.medjeex | Proof Points — Medjeex numbers (Jun 2024–Sep 2025) | content_bank | PROOF_POINTS.md | numbers, medjeex, edtech |
| proof_points.numbers.hedge_fund | Proof Points — Hedge fund numbers (Jan–Jun 2024) | content_bank | PROOF_POINTS.md | numbers, hedge_fund, fintech |
| proof_points.jd_mapping | Proof Points — JD Keyword → Proof Point mapping | content_bank | PROOF_POINTS.md | jd_mapping, keyword |
| proof_points.pitch.10s | Proof Points — 10-second one-liner pitch | content_bank | PROOF_POINTS.md | pitch, 10s, elevator |
| proof_points.pitch.30s | Proof Points — 30-second (~75 word) pitch | content_bank | PROOF_POINTS.md | pitch, 30s, networking |
| proof_points.pitch.60s | Proof Points — 60-second (~150 word) pitch | content_bank | PROOF_POINTS.md | pitch, 60s, screening |
| proof_points.universal_rules | Proof Points — Rules for picking proofs | content_bank | PROOF_POINTS.md | rules, pick_proof |
| stories.katex.image_prompt_primary | KaTeX — Primary photorealistic image prompt | content_bank | stories/katex-debugging.md | image_prompt, photorealistic, flux |
| stories.katex.image_prompt_midjourney | KaTeX — Midjourney v6.1 image prompt | content_bank | stories/katex-debugging.md | image_prompt, midjourney |
| stories.katex.image_prompt_diagram | KaTeX — Fallback diagram-style image prompt | content_bank | stories/katex-debugging.md | image_prompt, diagram, minimalist |
| outreach.overview.voice_positioning | Outreach voice + positioning spine | process | outreach/00-overview.md | voice, positioning, proof_points |
| outreach.overview.channel_cheat_sheet | Channel-by-channel cheat sheet | process | outreach/00-overview.md | channel_selection, tone, length |
| outreach.overview.linkedin_picking | LinkedIn picking cheat sheet (variant by recipient) | linkedin | outreach/00-overview.md | linkedin, variant_selection |
| outreach.overview.linkedin_rules | LinkedIn universal rules | linkedin | outreach/00-overview.md | linkedin, rules, inmail_credits |
| outreach.overview.personalization_checklist | Personalization checklist (placeholders) | process | outreach/00-overview.md | personalization, placeholders |
| process.preflight | Marathon — Pre-flight checklist | process | MARATHON_SOP.md | preflight, checklist |
| process.tiered_target_list | Marathon — Tiered target list (A/B/C) | process | MARATHON_SOP.md | tiered_target_list, effort |
| process.daily_sop | Marathon — Daily SOP (time blocks, volume) | process | MARATHON_SOP.md | daily_sop, time_blocks |
| process.stop_conditions | Marathon — Stop conditions | process | MARATHON_SOP.md | stop_conditions, burnout |
| process.weekly_retro | Marathon — Weekly retrospective (Sunday) | process | MARATHON_SOP.md | weekly_retro, metrics |
| process.failure_modes | Marathon — Common failure modes table | process | MARATHON_SOP.md | failure_modes, troubleshooting |
| reply.followup.day4 | Reply — Day 4 first-nudge template | process | REPLY_PLAYBOOK.md | follow_up, day_4 |
| reply.followup.day10 | Reply — Day 10 second-nudge template | process | REPLY_PLAYBOOK.md | follow_up, day_10 |
| reply.followup.day21 | Reply — Day 21 final-nudge template | process | REPLY_PLAYBOOK.md | follow_up, day_21 |
| reply.references.heads_up | Reply — References roster + heads-up template | process | REPLY_PLAYBOOK.md | references, heads_up |
| reply.salary_research | Reply — Salary research (India, 2 YOE) | process | REPLY_PLAYBOOK.md | salary, negotiation, india |
| reply.rejection | Reply — Rejection reply template | process | REPLY_PLAYBOOK.md | rejection_reply, feedback_ask |
| reply.dossier_template | Reply — Per-company 5-min dossier | process | REPLY_PLAYBOOK.md | dossier, company_research |
| reply.reply_day_routine | Reply — The reply-day routine (per reply type) | process | REPLY_PLAYBOOK.md | reply_routine, screening_call |

## Remix recipes index

Eight documented blends for queries that don't match a single answer cleanly.

- **linkedin_to_founder_just_met_at_event** — founder variant body + met-briefly opener
- **tell_about_yourself_fintech** — Q1 spine, hedge-fund proof leads
- **anything_else_real_time_with_referral** — Q21d body + Q21h opener; counts as one Q21 pattern
- **cold_email_seed_ai_startup** — cold email shell + ECOWELL agentic emphasis + Q21c framing
- **whatsapp_hr_with_job_id_and_referral** — HR-with-Job-ID structure + referrer line one
- **day10_followup_recruiter** — day-10 template + recruiter-specific ask language
- **hardest_challenge_consumer_ecom** — KaTeX Q1 + ECOWELL Shopify LCP closer
- **linkedin_post_other_debugging_story** — KaTeX feed-post structure, new bug content

## For Haiku prompts

Paste this into a Haiku prompt to invoke the index:

```
You have access to docs/job_search/INDEX.json. Read it. Match the user's query against answers[].intent_phrases and answers[].tags. If one answer scores high, run its extract_cmd and return the chunk. Else check remix_recipes[].trigger_phrases and follow the matching recipe's instructions, citing base_answer + blend_with by id. Else apply the documented fallback_strategy. Never fabricate placeholders — preserve them verbatim. Voice is direct, specific, no emojis.
```
