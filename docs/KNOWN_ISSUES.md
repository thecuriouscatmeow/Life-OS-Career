# Known Issues
> Ongoing problems, workarounds, and caveats. Maintained by /update-status.
> Remove entries when resolved (add resolution note to CHANGELOG).

## Active Issues

**[2026-03-09] NOTION_TOKEN missing — notion_sync.py blocked**
- `NOTION_TOKEN` empty in `.env`; `src/notion_sync.py` will fail until token is added.
- Workaround: `scripts/seed_achievements.py` seeds SQLite directly.
- Blocking: Steps 20+ (live Notion → SQLite sync).

**[2026-03-09] infra_docs/ contains stale copies**
- `infra_docs/STATUS.md`, `infra_docs/CHANGELOG.md` are superseded by `docs/`.
- Safe to ignore `infra_docs/` for all dev work.

**[2026-03-09] Phase 2 steps 16–18 completed out-of-order**
- Steps 16–18 were done before Step 15 (end-to-end test).
- Phase 1 end-to-end test was subsequently confirmed passing (4 roles, 15 achievements, resume.json validated).
- No functional impact; noted for audit purposes.

## Resolved Issues

**[2026-03-11] RESOLVED — portfolio.tex.j2 line 3 comment had live Jinja2 block delimiter**
- Comment on line 3 used `((* ... *))` syntax which was parsed as a live block; fixed to plain text comment.
- Resolved in session 9 | templates/portfolio/v1/portfolio.tex.j2

**[2026-03-11] RESOLVED — `| default('site')` paren ambiguity in Jinja2 templates**
- In portfolio and resume templates, `| default('site')` caused a Jinja2 parse error due to paren ambiguity.
- Resolved in session 9 | templates/portfolio/v1/portfolio.tex.j2, templates/resume/v1/resume.tex.j2

Last updated: 2026-03-11
