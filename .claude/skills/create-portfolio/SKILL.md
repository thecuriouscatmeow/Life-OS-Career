---
name: create-portfolio
description: Generate a portfolio variant from the achievement catalog — JSON for Next.js and LaTeX for PDF output.
---

# Create Portfolio Variant

---

## When to use
Run this when you want to build a portfolio: showcase of experience + standalone project highlights.

---

## Steps

### 1. Ask the user (if not already provided)
- **Persona** (default: `default`) — which persona/angle to use
- **Variant name** (optional) — e.g. `v2-fullstack` — auto-generated if skipped
- **Showcase tags** (optional) — override the persona's default showcase tags

### 2. Build the portfolio JSON

```python
import sys
sys.path.insert(0, '.')
from dotenv import load_dotenv
load_dotenv('.env')

from src.portfolio_builder import build_portfolio

portfolio = build_portfolio(
    persona_name="default",           # or user-supplied persona
    variant_name="v2-backend-systems", # or user-supplied name
)
```

This produces `portfolio_variants/<variant-name>/portfolio.json`.

### 3. Report selection summary

Print a summary:
- Persona used
- Experience roles included (company / role / bullet count)
- Project showcases included (name / bullet count)
- Output path

### 4. Offer LaTeX rendering

Ask if the user wants to also render to LaTeX (for PDF via Overleaf).

If yes, run:
```bash
python scripts/render_portfolio.py --persona default --variant <variant-name>
```

This produces `portfolio_variants/<variant-name>/portfolio.tex`.

### 5. Offer Notion sync

After generation, offer to record the variant in the Notion Resume Versions database:
- Title: `portfolio — <variant-name>`
- Type: `portfolio`
- Generated at: timestamp from portfolio JSON

---

## Output paths

| File | Purpose |
|---|---|
| `portfolio_variants/<name>/portfolio.json` | Next.js-consumable metadata |
| `portfolio_variants/<name>/portfolio.tex` | LaTeX source (Overleaf-ready) |
| `portfolio_variants/<name>/logo.jpg` | Copied logo (for Overleaf self-containment) |

---

## Key conventions

- Do NOT hardcode personal info — always load from persona
- Validate the portfolio JSON against `schemas/portfolio.schema.json` before saving (done by `build_portfolio()`)
- Do NOT edit existing template version folders — create `templates/portfolio/v2/` for a new design
- Tags must be lowercase, hyphenated
