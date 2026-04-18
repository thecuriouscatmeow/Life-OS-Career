---
name: create-cover-letter
description: Upload job-specific resume to Vercel Blob and generate copy-pastable outreach messages (cover letters, LinkedIn connect messages, emails) with tracking links
arguments:
  - name: job_id
    description: "The job_id from the Notion Job Tracker (e.g. naukri_bh3Mpa0t)"
    required: true
---

# Create Cover Letter & Outreach Messages

Upload the finalised resume for a specific job application to Vercel Blob and generate personalised, copy-pastable outreach content for every channel — all embedded with the trackable portfolio link.

> **Prerequisite:** Run `/create-resume` first to generate the tailored resume PDF.

## Steps

### 1. Look up the job in Notion

Use `mcp_notion-mcp-server_API-query-data-source` to query the Job Tracker database.

- Database ID: `2d0f1d7c-ef16-4f29-9797-041e4ff8136d`
- Filter by `job_id` (rich_text) equals `$job_id`

Extract from the matching page:
| Field | Notion property |
|---|---|
| `company` | `Company` (rich_text) |
| `title` | `Title` (title — format is `"<title> @ <company>"`, extract the title part before ` @ `) |
| `job_url` | `URL` (url) |
| `tags` | `Tags` (multi_select) |
| `notes` | `Notes` (rich_text) |
| `narrative_angle` | `narrative_angle` (rich_text) — if available |

If no match found, ask the user for the `job_id` and company/title manually.

### 2. Locate the resume PDF

Look for the compiled resume PDF. Check in order:
1. `resume_variants/` — find the most recent variant folder that was built for this job
2. `Outputs/Resumes/` — look for the latest PDF

Ask the user to confirm which PDF to upload:
> "Found `<path>`. Upload this as the resume for **<title> @ <company>**?"

### 3. Upload resume to Vercel Blob as `${job_id}.pdf`

Upload the resume with the job_id filename so it maps to the `?ab=` tracking system:

```bash
BLOB_READ_WRITE_TOKEN=$(grep BLOB_READ_WRITE_TOKEN /Users/thecuriousbox/Life_OS/Career/website/site_v1/.env.local | cut -d'"' -f2) \
npx vercel blob put -p "resumes/${job_id}.pdf" "<absolute_path_to_resume.pdf>" \
  --content-type application/pdf
```

Run from the `website/site_v1` directory.

Verify the upload by checking the returned URL (HEAD request):
```bash
curl -s -o /dev/null -w "%{http_code}" "https://jcfcpzapgka7jsrv.public.blob.vercel-storage.com/resumes/${job_id}.pdf"
```

Expected: `200`.

### 4. Build the tracking URL

The personalised portfolio link with resume tracking:

```
https://saahilbasak.vercel.app?ab=${job_id}
```

This URL:
- Loads the portfolio website
- Dynamically serves `resumes/${job_id}.pdf` when the "View Resume" button is clicked
- Tracks the visit via Vercel Analytics with the `ab` parameter

### 5. Gather outreach context

From the Notion page and job posting, identify:
- **Founder / CEO name** (if mentioned or findable from company context)
- **Founder LinkedIn URL** (if findable)
- **Founder email** (if findable)
- **HR / Recruiter name** (if mentioned in the posting)
- **HR LinkedIn URL** (if findable)
- **HR email** (if findable)
- **Any employee** who could be a referral contact

If any of these are not findable, note them as "Not found — fill in manually" in the output.

Ask the user:
> "I found the following contacts for **<company>**:
> - Founder: <name or 'not found'>
> - HR: <name or 'not found'>
> Do you have any additional names, emails, or LinkedIn URLs to include?"

### 6. Generate outreach content

Generate ALL of the following sections. Use the user's `narrative_angle` (from Notion or from the `/create-resume` step) as the storytelling backbone. Keep the tone **confident, concise, and human** — not robotic or desperate.

Key information to weave into every message:
- **Name:** Saahil Basak
- **Portfolio link:** `https://saahilbasak.vercel.app?ab=${job_id}`
- **Role applied for:** `<title>` at `<company>`
- **Key differentiators:** drawn from the narrative angle and top tags/achievements

---

#### 6a. Job Portal Cover Letter

This is the message submitted alongside the application on job portals (Naukri, Cutshort, etc.). **200–300 words.**

Format:
```
Hi <Hiring Manager / Team>,

<2-3 paragraph cover letter tailored to the role>

Portfolio & Resume: https://saahilbasak.vercel.app?ab=${job_id}

Best,
Saahil Basak
```

---

#### 6b. Founder LinkedIn Connect Message

**⚠️ HARD LIMIT: 300 characters (including spaces).** LinkedIn truncates beyond this. Count characters strictly.

Format:
```
Hi <Founder Name>, I'm Saahil — <one-line hook relevant to what they're building>. Applied for <title>. Portfolio: saahilbasak.vercel.app?ab=${job_id}
```

Tips:
- Drop `https://` to save characters
- No sign-off needed
- Make it about THEIR company, not your resume

---

#### 6c. Founder Email Cover Letter

**Only generate if founder email was found.** Otherwise output: `❌ Founder email not found — skip or fill manually.`

**150–250 words.** More personal than the portal cover letter.

Format:
```
Subject: <title> — <one compelling hook>

Hi <Founder Name>,

<2-3 paragraphs — why this company, why you, what you bring>

I've put together a portfolio that walks through my relevant work:
https://saahilbasak.vercel.app?ab=${job_id}

Would love to chat if this resonates.

Best,
Saahil Basak
saahilbasak@gmail.com
```

---

#### 6d. Company HR LinkedIn Connect Message

**⚠️ HARD LIMIT: 300 characters.** Same rules as 6b.

```
Hi <HR Name>, I recently applied for <title> at <company>. I'd love to connect — here's my portfolio with relevant work: saahilbasak.vercel.app?ab=${job_id}
```

---

#### 6e. Company HR Email Cover Letter

**Only generate if HR email was found.** Otherwise output: `❌ HR email not found — skip or fill manually.`

**150–200 words.** Professional, straightforward.

```
Subject: Application for <title> — Saahil Basak

Hi <HR Name>,

<1-2 paragraphs — brief intro, why you're a fit, reference to the application>

Portfolio & Resume: https://saahilbasak.vercel.app?ab=${job_id}

Happy to provide any additional information.

Best regards,
Saahil Basak
saahilbasak@gmail.com
```

---

#### 6f. Company Employee LinkedIn Connect Message

**⚠️ HARD LIMIT: 300 characters.** For reaching out to employees for referrals.

```
Hi <Name>, I'm Saahil — applied for <title> at <company> and noticed your work in <their domain>. Would love to connect! saahilbasak.vercel.app?ab=${job_id}
```

---

#### 6g. Company Employee Email Cover Letter

**Only generate if an employee email is available.** Otherwise output: `❌ Employee email not found — skip or fill manually.`

**100–150 words.** Casual, peer-to-peer tone.

```
Subject: Quick question about <title> role at <company>

Hey <Name>,

<1 paragraph — how you found them, what caught your eye, ask for a referral or chat>

Here's my portfolio if helpful: https://saahilbasak.vercel.app?ab=${job_id}

Cheers,
Saahil
```

---

### 7. Present output to user

Display all generated content in clearly separated, **copy-pastable code blocks** so the user can grab each one independently.

Format the output as:

```
## 📋 Outreach Package — <title> @ <company>

🔗 Tracking URL: https://saahilbasak.vercel.app?ab=<job_id>
📄 Resume Blob: https://jcfcpzapgka7jsrv.public.blob.vercel-storage.com/resumes/<job_id>.pdf

---

### 1. Job Portal Cover Letter
<code block>

### 2. Founder LinkedIn Connect (≤300 chars)
<code block>
Characters: <count>/300

### 3. Founder Email Cover Letter
<code block or ❌ not found>

### 4. HR LinkedIn Connect (≤300 chars)
<code block>
Characters: <count>/300

### 5. HR Email Cover Letter
<code block or ❌ not found>

### 6. Employee LinkedIn Connect (≤300 chars)
<code block>
Characters: <count>/300

### 7. Employee Email Cover Letter
<code block or ❌ not found>
```

### 8. Update Notion job status

Update the Job Tracker page status from `"bookmarked"` to `"applied"` (if not already):

Use `mcp_notion-mcp-server_API-patch-page` with the page ID from Step 1.

### 9. Report results

Tell the user:
- ✅ Resume uploaded: `resumes/${job_id}.pdf` (include blob URL)
- 📋 Outreach messages generated for all channels
- 🔗 Tracking URL: `https://saahilbasak.vercel.app?ab=${job_id}`
- 📊 Status updated to `"applied"` in Notion
- Suggest next step: `/update-crm` to log outreach interactions and set follow-up dates for each contact

## Error Handling

- **Job not found in Notion** → ask user for job_id, company, and title manually
- **Resume PDF not found** → tell user to run `/create-resume` first
- **Blob upload fails** → check that `BLOB_READ_WRITE_TOKEN` exists in `website/site_v1/.env.local`
- **LinkedIn message over 300 chars** → automatically trim and re-show with warning
- **Notion update fails** → skip, note in report; local output is still valid
- **Contact info not found** → generate the template with placeholder `<Name>` and mark as manual fill

## Environment

- Project root: `/Users/thecuriousbox/Life_OS/Career`
- Blob token: `website/site_v1/.env.local` → `BLOB_READ_WRITE_TOKEN`
- Blob base URL: `https://jcfcpzapgka7jsrv.public.blob.vercel-storage.com`
- Resume path in blob: `resumes/`
- Portfolio URL: `https://saahilbasak.vercel.app`
- Notion Job Tracker DB ID: `2d0f1d7c-ef16-4f29-9797-041e4ff8136d`
- Notion auth handled by plugin — no `NOTION_TOKEN` needed for MCP calls
- Vercel CLI: installed as devDep in `website/site_v1`


### Company-Centric Architecture Updates
- Inject `company.product_summary`, `company.opportunities`, and `company.positioning_notes` into the prompt.
- Shift tone to consultative pitch: "You are building X, scaling into Y, and missing Z — I have solved Z."
