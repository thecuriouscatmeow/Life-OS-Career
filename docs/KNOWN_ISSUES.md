# Known Issues
> Ongoing problems, workarounds, and caveats. Maintained by /update-status.
> Remove entries when resolved (add resolution note to CHANGELOG).

## Active Issues

**[2026-03-09] infra_docs/ contains stale copies only (moved here from active)**
- `infra_docs/STATUS.md`, `infra_docs/CHANGELOG.md` are superseded by `docs/`.
- Safe to ignore `infra_docs/` for all dev work.

**[2026-03-09] Phase 2 steps 16–18 completed out-of-order**
- Steps 16–18 were done before Step 15 (end-to-end test).
- Phase 1 end-to-end test was subsequently confirmed passing (4 roles, 15 achievements, resume.json validated).
- No functional impact; noted for audit purposes.

## Resolved Issues

**[2026-04-22] RESOLVED — inline LLM judgment in import-job and create-resume skills**
- Skills previously made judgment calls inline (tag selection, score weighting) without subagents.
- Resolved in session 10: all skills rewritten to be subagent-driven. | .claude/skills/

**[2026-04-22] RESOLVED — achievement schema lacked role FK**
- achievements had inline company/role/bullet_variants instead of a role_id foreign key.
- Resolved in session 10: role_id FK added; roles table created. | schemas/achievement.schema.json, scripts/migrate_v2.py

**[2026-03-09] RESOLVED — NOTION_TOKEN missing — notion_sync.py blocked**
- Resolved in session 7: token added to .env; notion_sync.py fully operational.

**[2026-03-09] RESOLVED — infra_docs/ stale copies**
- infra_docs/STATUS.md and CHANGELOG.md superseded by docs/. Safe to ignore.

**[2026-03-11] RESOLVED — portfolio.tex.j2 line 3 comment had live Jinja2 block delimiter**
- Comment on line 3 used `((* ... *))` syntax which was parsed as a live block; fixed to plain text comment.
- Resolved in session 9 | templates/portfolio/v1/portfolio.tex.j2

**[2026-03-11] RESOLVED — `| default('site')` paren ambiguity in Jinja2 templates**
- In portfolio and resume templates, `| default('site')` caused a Jinja2 parse error due to paren ambiguity.
- Resolved in session 9 | templates/portfolio/v1/portfolio.tex.j2, templates/resume/v1/resume.tex.j2

Last updated: 2026-04-22
