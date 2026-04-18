import { NextRequest, NextResponse } from "next/server";
import { track } from "@vercel/analytics/server";
import { getIndexedResumeUrl, DEFAULT_RESUME_URL } from "@/content/blob";

/**
 * GET /api/download?ab=12
 *
 * Fetches the resume PDF from Vercel Blob and streams it back with a
 * consistent filename (saahilbasak_resume.pdf) regardless of which
 * indexed variant is served.
 *
 * Fallback: if the indexed resume doesn't exist, serves hired.pdf.
 */
export async function GET(request: NextRequest) {
  const { searchParams } = request.nextUrl;
  const ab = searchParams.get("ab");

  let pdfUrl = DEFAULT_RESUME_URL;
  let resumeVariant = "default";

  if (ab) {
    const candidateUrl = getIndexedResumeUrl(ab);
    try {
      const headRes = await fetch(candidateUrl, { method: "HEAD" });
      if (headRes.ok) {
        pdfUrl = candidateUrl;
        resumeVariant = ab;
      }
    } catch {
      // fallback to default
    }
  }

  // Track the download event
  try {
    await track("resume_download", {
      ab: ab ?? "none",
      resumeVariant,
    });
  } catch {
    // Analytics tracking is best-effort; don't block the download
  }

  // Fetch and stream the PDF
  const pdfResponse = await fetch(pdfUrl);

  if (!pdfResponse.ok) {
    return NextResponse.json(
      { error: "Resume not found" },
      { status: 404 }
    );
  }

  const pdfBuffer = await pdfResponse.arrayBuffer();

  return new NextResponse(pdfBuffer, {
    status: 200,
    headers: {
      "Content-Type": "application/pdf",
      "Content-Disposition": 'attachment; filename="saahilbasak_resume.pdf"',
      "Cache-Control": "public, max-age=3600, s-maxage=3600",
    },
  });
}
