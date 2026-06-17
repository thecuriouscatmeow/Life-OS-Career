# Variant F — Founder's Deck on Paper

Design spec for a deck-style resume variant under `templates/resume/v1.2/`. Content source: `resume.json` in this directory.

## 1. Premise

This candidate has shipped four production systems in 18 months, mostly as founding or first engineer. Each role carries one strong quantified moment (LCP cut, screen count, system stabilization, sub-millisecond latency). A traditional resume layout buries those moments inside paragraph-style bullets and forces them to compete with surrounding prose. The deck layout inverts that: each role becomes a "slide" headlined by an oversized metric, with a few terse bullets underneath. The page reads top-to-bottom as four micro-pitches. Trade-off: less room for depth per role, and roles with weaker quantification look weaker by direct comparison.

## 2. The four headline metrics

| Slide # | Role      | Metric (display) | Caption (small caps)                          | Why this metric                                                                 |
| ------- | --------- | ---------------- | --------------------------------------------- | ------------------------------------------------------------------------------- |
| 01      | ECOWELL   | `12s → 1.7s`     | `LCP cut, 86% improvement`                    | Single most legible engineering win; concrete before/after.                     |
| 02      | Ayla      | `4 tiers`        | `principal hierarchy on event-driven AWS`     | System-design scope (wallet, commissions, salaries, moderation); stabilization story lives in bullets. |
| 03      | Medjeex   | `30+ screens`    | `complete LMS built solo`                     | Breadth claim is the headline; solo execution is the signature.                 |
| 04      | Freelance | `< 1 ms`         | `snapshot reads bridging NSE → MATLAB`        | Rare latency number, self-evidently impressive in fintech contexts.             |

## 3. Design tokens

### Color

Three tones only.

- `ink #000000` — all hierarchy, body text, headlines.
- `meta #4A4A4A` — dates, captions, small metadata.
- `accent #7A2E10` — used in exactly five places:
  1. Masthead lower hairline.
  2. Slide separator hairlines.
  3. The `·` separator after each headline metric.
  4. Hyperlink `urlcolor`.
  5. Final period of the position statement.

**Why three tones:** B&W print survival. Additional grays collapse into one mid-tone on budget printers, destroying hierarchy. Three tones survive a Xerox.

### Type

- **Body:** Charter, via `\usepackage{charter}` plus `\renewcommand{\rmdefault}{bch}`. 10pt / 14pt leading. Charter is designed for low-resolution print and has a tall x-height; it stays legible at small sizes on copier paper.
- **Display:** Lato sans, bold weight only (the `lato` package does not expose a separate Black). Bold-weight Lato at 30pt+ reads as a confident display face without needing a heavier cut.
- **Captions:** Lato bold small caps at 7.5–8.5pt. Small caps signal "metadata," not narrative — they are a typographic frame around the metric, not a sentence.
- **Position statement:** Charter italic at 14pt. The one line of voice gets a treatment that distinguishes it from both body (Charter roman) and display (Lato bold).

### Spacing & grid

- Margins: 0.65in left/right, 0.55in top, 0.45in bottom.
- Linespread: 1.06.
- Slide rhythm: ~8pt space + 0.4pt accent hairline + 10pt space between slides.
- Masthead bar: 2pt black rule + 2pt gap + 0.4pt accent rule.
- Section break rule for STACK / EDUCATION: 0.6pt hairline gray.

## 4. Layout rules (non-negotiable)

1. Maximum 3 bullets per role.
2. One headline metric per role, displayed at 32pt+ flush-left of each slide.
3. Role / company / dates flush-right of each slide, same baseline as metric.
4. No "Experience" section header — the slide rhythm signals it.
5. No summary paragraph — replaced by a single-sentence position statement.
6. No icons, no two-column skills table with pipe separators, no italic display script.
7. Position statement is exactly: `Four production systems built from empty repos in eighteen months.`
8. Hyperlinks always in accent color, no underline.

## 5. What this variant trades away

- ~30% less bullet content per role vs. a dense layout. Recruiters scoring on keyword density may downrank.
- Biggest-number-wins logic disadvantages roles with weaker quantification — Ayla's `4 tiers` is less punchy than `12s → 1.7s` or `< 1 ms`, and the comparison is visible at a glance.
- Charter serif body is less common in tech resumes. ATS parsers handle it fine (it's a real font, not a script), but some recruiters expect sans throughout and may read serif as "academic."
- No "Achievements" / "Awards" / "Certifications" sections. If those become relevant, the layout needs another slide-equivalent block — not a paragraph dump appended to the bottom.

## 6. Open questions

- Does the slide format hold up if the candidate adds a 5th role? Page will overflow; need a rule for when to drop a slide vs. compress.
- Should the position statement be customizable per job application, or fixed across all variants of this template?
- Is the rust accent (`#7A2E10`) the right brand color, or should this ship as a strict B&W variant with accent reserved for an optional override?
- Should the contact line live in the masthead, or move to a footer to give the masthead more breathing room?
- Is `< 1 ms` clear enough for Slide 04, or should it render as `0.x ms` / `sub-millisecond` to avoid ambiguity with `≤`?

## 7. Next step

To graduate this variant into the production template set under `templates/resume/v1.2/`, port `variant_f` to a Jinja2-templated pair: `resume.tex.j2` (the LaTeX skeleton) and `meta.json` (the data contract). Use the same delimiters as v1 and v1.1 — `(((var)))` for variables, `((* block *))` for control flow, `((# comment #))` for comments — so the existing `render_latex()` pipeline in `src/resume_builder.py` works unchanged. Two new keys must be added to `meta.json.required_data_keys` for each role entry: `headline_metric` (display string, e.g. `"12s → 1.7s"`) and `headline_caption` (small-caps string, e.g. `"LCP cut, 86% improvement"`). Once those keys are populated upstream in `resume.json` and the achievement selector, the deck layout is a pure rendering concern and the design lives entirely in the template.
