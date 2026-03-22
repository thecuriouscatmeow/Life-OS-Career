# Phase 2 — LaTeX Rendering
Plan: v1 | Steps: 16–20 | Status: ✅ Complete

## Tasks
- [x] **Step 16** — Create Jinja2 LaTeX templates (resume, portfolio, cover letter) *(2026-03-09)*
- [x] **Step 17** — Implement resume_builder: render_latex() + latex_escape() via Jinja2 *(2026-03-09)*
- [x] **Step 18** — Integrate style guide rules (data/style/resume/style.json) in LaTeX output *(brand colors + font in style.json, 2026-03-09)*
- [x] **Step 19** — Test render with sample achievement data *(2026-03-10 — PASSED: 15 achievements, 4 roles, 11271 byte .tex; added prepare_template_data(), _format_date(), group_by_role() tag collection; scripts/test_render.py + render_resume.py sys.path fix)*
- [x] **Step 20** — PDF output verification (via Overleaf or local LaTeX install) *(2026-03-10 — compiled on Overleaf; layout bug found (job title inline with tech stack) and fixed: added `\par` to `\techline` macro in resume.tex.j2; re-rendered and verified)*

## Key Files
- `templates/resume/v1/resume.tex.j2` + `meta.json`
- `templates/portfolio/v1/portfolio.tex.j2` + `meta.json`
- `templates/cover_letter/v1/cover_letter.tex.j2` + `meta.json`
- `src/resume_builder.py` — render_latex(), latex_escape()
- `data/style/resume/style.json`
- `resume_variants/v2-backend-systems/` — resume.json, resume.tex, resume.pdf
- `portfolio_variants/v1-backend-systems/` — portfolio.json, portfolio.tex, portfolio.pdf

## Notes
- Requires `jinja2` (optional dep: `pip install career-os[latex]`)
- PDF generation can use Overleaf (upload .tex) or local `pdflatex`
- Template design question open: single-column vs two-column (see RESEARCH.md)
- Steps 16–18 completed out-of-order in session 2 (before Step 15)
