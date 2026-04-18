# Agent Reference: Saahil Basak Portfolio (`site_v1`)

This document serves as a reference for agents managing this portfolio and its associated resume tracking system.

## Overview
- **Domain:** [https://saahilbasak.vercel.app](https://saahilbasak.vercel.app)
- **Host:** Vercel
- **Storage:** Vercel Blob (for resume hosting)

## Resume Management Workflow

The site uses a dynamic "A/B" or job-specific resume tracking system. Instead of hosting one static resume, the site serves specific PDFs based on a query parameter.

### 1. Uploading a Resume
Resumes are uploaded to **Vercel Blob** with a filename corresponding to the `job_id` from the Notion Job Tracker.

**Command:**
```bash
# Must be run from website/site_v1
BLOB_READ_WRITE_TOKEN="$(grep BLOB_READ_WRITE_TOKEN .env.local | cut -d'\"' -f2)" \
npx vercel blob put -p "resumes/${job_id}.pdf" "<path_to_pdf>" \
  --content-type application/pdf
```

### 2. Required Credentials
- **File:** `website/site_v1/.env.local`
- **Key:** `BLOB_READ_WRITE_TOKEN`
- **Note:** If `npx` or `node` are not in the PATH, use `/opt/homebrew/bin/node` and `/usr/local/bin/npx` (or verify via `which`).

### 3. Tracking URL Structure
The site uses the `ab` query parameter to track which application is being reviewed and to serve the correct resume:
- **Format:** `https://saahilbasak.vercel.app?ab=${job_id}`
- **Behavior:** When a visitor uses this link, the portfolio dynamically links the "View Resume" buttons to the corresponding PDF in the Blob storage.

### 4. Direct Asset URLs
- **Base Blob URL:** `https://jcfcpzapgka7jsrv.public.blob.vercel-storage.com`
- **Resume Path:** `/resumes/${job_id}.pdf`

## Developer Notes
- **Local Dev:** `npm run dev`
- **Environment:** Next.js
- **SEO:** Custom meta tags in `layout.js` or `page.js`.
