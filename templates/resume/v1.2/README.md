# Resume Template v1.2 — Design Iterations

Four standalone `.tex` variants. Each uses the same content (Saahil's
PW-backend-SDE2 resume) so you can compile and compare like-for-like.
None of these is the final v1.2 template — pick one (or mix elements)
and I'll harden it into `resume.tex.j2` + `meta.json`.

## Compile

```bash
cd templates/resume/v1.2
pdflatex variant_a_print_safe.tex
pdflatex variant_b_bold_mono.tex
pdflatex variant_c_left_rail.tex
pdflatex variant_d_paper_redesign.tex
```

(Variant D needs the `charter` package, which ships with TeX Live's
`psnfss` collection — already on standard MacTeX/TeX Live installs.)

## Variants at a glance

| Variant | Layout change? | Palette change? | Type system | Best for |
|---|---|---|---|---|
| **A. print-safe** | No (same as v1.1) | Yes — body→black, grays darkened, rust deepened | Lato sans | Smallest delta. Drop-in fix for the print-fade problem. |
| **B. bold mono** | Minor (no rust accent) | Pure B&W + one mid-gray, thicker rules | Lato sans | Maximum print clarity. No personality, no risk. |
| **C. left rail** | Yes — narrow left rail for dates, right column for content | Dark, single restrained rust | Lato sans | Stronger vertical scanning anchor; "timeline" feel. |
| **D. paper redesign** | Full rebuild around recruiter eye-tracking | Black + one gray + one deep rust | **Charter serif** body + Lato sans headings | The print-perfect, UX-driven option. Read the rationale block at the top of the `.tex`. |
| **E. editorial** | D's bones + magazine-feature treatment: name as typographic duet, numbered chapters per role, pull-quote tagline, margin metric callouts | Same as D, plus a pale rust wash for callouts | Charter italic for display, Lato sans for information | Design-forward. Stand-out option for design-literate hiring (consumer, AI labs, agencies, design-led startups). |

## Variant D — design decisions in plain English

These are the assumptions I baked in. Push back on any of them.

1. **7.4-second scan path**. The first thing a recruiter sees is your
   name and *current* role/company. So the experience section leads
   with ECOWELL (current), not Medjeex (oldest). Reverse-chrono is
   already standard, but most templates still bury the current role
   visually with equal weight as the rest. D gives the top entry the
   same visual weight as the others *but* it sits in the strongest
   F-pattern position by virtue of being first.

2. **One semantic anchor per entry**. Rust is used *only* for: the
   role-title line of the header, section headings, and the company
   name under each role title. Nothing else. The reader's eye learns
   "rust = the answer to *where did this person work*."

3. **Bold only digits-bearing phrases**. The v1.1 template bolds
   roughly five phrases per bullet, which produces negative highlight
   (nothing stands out because everything stands out). D bolds only
   the phrases that *carry a number* — `1.5s LCP`, `30+ screens`,
   `12s to 1.7s`, `86%`, `4-tier`, `O(1)`, `sub-millisecond`, `one
   month`. Recruiters scan for digits. Give them the digits.

4. **One-line role context**. Before the bullets, each entry has an
   italicized one-sentence answer to *"what was this job"*. That
   sentence is what a hurried reader takes away if they only read
   one line per role. (Currently your resume forces the reader to
   parse five bullets to answer that question.)

5. **Charter serif for body, Lato sans for display**. Charter (Matthew
   Carter, 1987) was designed for low-resolution print and is one of
   the most legible serifs at small sizes on uncoated paper. Sans
   headings give the document a modern, confident voice at scale. The
   pairing reads as "thoughtful, not template."

6. **10pt body, not 9pt**. Paper viewing distance is closer than
   screen, but 9pt body still feels cramped on A4. 10pt with 14pt
   leading reads relaxed at arm's length and survives photocopying.

7. **Pure black + one gray + one rust**. Three near-identical grays
   (the v1.1 problem) collapse to a single mid-tone on a budget laser
   printer. D uses exactly *one* meta-gray (#4A4A4A) and lets weight
   contrast do the rest.

8. **No icons, no pipe-separated label rows**. Both are common
   resume-template clichés that print poorly and add noise without
   adding information. The header uses `|` separators only because
   contact details are read as a horizontal sentence, not a list.

9. **Generous margins (0.65in) and section spacing**. White space is
   how the document signals confidence. A cramped page reads as
   "this person had too much to fit"; an airy page reads as "this
   person knew what to leave out."

## How to decide

- If you want the **smallest possible change** that fixes the print
  problem and keeps the look you already have: **A**.
- If you want to **eliminate the rust accent** entirely and bet on
  weight/hierarchy alone: **B**.
- If you want a **structural rethink** but still in the current type
  system: **C**.
- If you want the **best-on-paper, recruiter-optimized** version and
  are open to a serif body: **D**.

Compile all four, hold them next to your current PDF, and tell me which
direction (or which mix of elements) you want to lock in as v1.2.
