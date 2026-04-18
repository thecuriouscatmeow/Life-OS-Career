"use client";

import { useState, useCallback, useEffect } from "react";
import { Document, Page, pdfjs } from "react-pdf";
import { track } from "@vercel/analytics";
import { useResumeUrl } from "./useResumeUrl";
import "react-pdf/dist/Page/AnnotationLayer.css";
import "react-pdf/dist/Page/TextLayer.css";

// Configure PDF.js worker
pdfjs.GlobalWorkerOptions.workerSrc = `//unpkg.com/pdfjs-dist@${pdfjs.version}/build/pdf.worker.min.mjs`;

/* ─── Icon primitives ────────────────────────────────────────────────── */
function IconChevronLeft() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="15 18 9 12 15 6" />
    </svg>
  );
}
function IconChevronRight() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="9 18 15 12 9 6" />
    </svg>
  );
}
function IconPlus() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round">
      <line x1="12" y1="5" x2="12" y2="19" /><line x1="5" y1="12" x2="19" y2="12" />
    </svg>
  );
}
function IconMinus() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round">
      <line x1="5" y1="12" x2="19" y2="12" />
    </svg>
  );
}
function IconDownload() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
      <polyline points="7 10 12 15 17 10" />
      <line x1="12" y1="15" x2="12" y2="3" />
    </svg>
  );
}
function IconArrowLeft() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <line x1="19" y1="12" x2="5" y2="12" />
      <polyline points="12 19 5 12 12 5" />
    </svg>
  );
}

/* ─── Shared button styles ───────────────────────────────────────────── */
const toolbarBtnStyle: React.CSSProperties = {
  display: "inline-flex",
  alignItems: "center",
  justifyContent: "center",
  gap: "6px",
  padding: "6px 12px",
  border: "1px solid var(--color-border)",
  borderRadius: "6px",
  background: "transparent",
  color: "var(--color-text)",
  fontFamily: "var(--font-sans)",
  fontSize: "0.8125rem",
  cursor: "pointer",
  transition: "background 150ms ease, color 150ms ease",
  whiteSpace: "nowrap",
};

const iconBtnStyle: React.CSSProperties = {
  ...toolbarBtnStyle,
  padding: "6px 10px",
};

/* ─── Main component ─────────────────────────────────────────────────── */
export default function ResumeViewer() {
  const { resumeUrl, isLoading, ab } = useResumeUrl();
  const [numPages, setNumPages] = useState<number>(0);
  const [pageNumber, setPageNumber] = useState<number>(1);
  const [scale, setScale] = useState<number>(1);
  const [pageWidth, setPageWidth] = useState<number>(794); // A4 default
  const [docLoaded, setDocLoaded] = useState(false);

  // Set responsive scale on mount based on window width
  useEffect(() => {
    function computeScale() {
      const vw = window.innerWidth;
      if (vw < 640) {
        // Mobile: fill width with padding
        setPageWidth(vw - 32);
        setScale(1);
      } else if (vw < 1024) {
        setPageWidth(Math.min(vw - 64, 680));
        setScale(1);
      } else {
        setPageWidth(794); // A4 width in px at 96dpi
        setScale(1);
      }
    }
    computeScale();
    window.addEventListener("resize", computeScale);
    return () => window.removeEventListener("resize", computeScale);
  }, []);

  // Track resume_view once resolved
  useEffect(() => {
    if (!isLoading && resumeUrl) {
      track("resume_view", {
        ab: ab ?? "none",
        resumeVariant: ab ?? "default",
      });
    }
  }, [isLoading, resumeUrl, ab]);

  const onDocumentLoadSuccess = useCallback(
    ({ numPages }: { numPages: number }) => {
      setNumPages(numPages);
      setPageNumber(1);
      setDocLoaded(true);
    },
    []
  );

  const prevPage = () => setPageNumber((p) => Math.max(1, p - 1));
  const nextPage = () => setPageNumber((p) => Math.min(numPages, p + 1));
  const zoomIn = () => setScale((s) => Math.min(2, +(s + 0.15).toFixed(2)));
  const zoomOut = () => setScale((s) => Math.max(0.5, +(s - 0.15).toFixed(2)));

  const downloadHref = `/api/download${ab ? `?ab=${ab}` : ""}`;

  /* ── Toolbar ── */
  const TopBar = (
    <div
      style={{
        position: "sticky",
        top: 0,
        zIndex: 10,
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        padding: "10px 20px",
        backgroundColor: "var(--color-surface)",
        borderBottom: "1px solid var(--color-border)",
        backdropFilter: "blur(8px)",
      }}
    >
      {/* Left — back link */}
      <a
        href="/"
        style={{
          display: "inline-flex",
          alignItems: "center",
          gap: "6px",
          fontFamily: "var(--font-sans)",
          fontSize: "0.8125rem",
          color: "var(--color-text-muted)",
          textDecoration: "none",
          transition: "color 150ms ease",
        }}
        onMouseEnter={(e) => (e.currentTarget.style.color = "var(--color-accent)")}
        onMouseLeave={(e) => (e.currentTarget.style.color = "var(--color-text-muted)")}
      >
        <IconArrowLeft /> saahilbasak.vercel.app
      </a>

      {/* Centre — title (hidden on very small screens) */}
      <span
        style={{
          fontFamily: "var(--font-display)",
          fontSize: "0.9375rem",
          color: "var(--color-text)",
          fontWeight: 400,
          display: "none",
        }}
        className="resume-title"
      >
        Saahil Basak — Resume
      </span>

      {/* Right — download */}
      <a
        href={downloadHref}
        download
        style={{
          ...toolbarBtnStyle,
          color: "var(--color-accent)",
          borderColor: "var(--color-accent)",
          textDecoration: "none",
          fontWeight: 600,
        }}
        onMouseEnter={(e) => {
          (e.currentTarget as HTMLAnchorElement).style.background = "var(--color-accent)";
          (e.currentTarget as HTMLAnchorElement).style.color = "#fff";
        }}
        onMouseLeave={(e) => {
          (e.currentTarget as HTMLAnchorElement).style.background = "transparent";
          (e.currentTarget as HTMLAnchorElement).style.color = "var(--color-accent)";
        }}
      >
        <IconDownload /> <span className="dl-label">Download</span>
      </a>
    </div>
  );

  const BottomBar = (
    <div
      style={{
        position: "sticky",
        bottom: 0,
        zIndex: 10,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        gap: "8px",
        padding: "10px 20px",
        backgroundColor: "var(--color-surface)",
        borderTop: "1px solid var(--color-border)",
        flexWrap: "wrap",
      }}
    >
      {/* Page nav */}
      <button
        onClick={prevPage}
        disabled={pageNumber <= 1}
        style={{ ...iconBtnStyle, opacity: pageNumber <= 1 ? 0.35 : 1 }}
      >
        <IconChevronLeft />
      </button>

      <span
        style={{
          fontFamily: "var(--font-sans)",
          fontSize: "0.8125rem",
          color: "var(--color-text-muted)",
          minWidth: "60px",
          textAlign: "center",
        }}
      >
        {docLoaded ? `${pageNumber} / ${numPages}` : "—"}
      </span>

      <button
        onClick={nextPage}
        disabled={pageNumber >= numPages}
        style={{ ...iconBtnStyle, opacity: pageNumber >= numPages ? 0.35 : 1 }}
      >
        <IconChevronRight />
      </button>

      {/* Divider */}
      <div style={{ width: 1, height: 24, background: "var(--color-border)" }} />

      {/* Zoom */}
      <button onClick={zoomOut} style={iconBtnStyle} title="Zoom out">
        <IconMinus />
      </button>

      <span
        style={{
          fontFamily: "var(--font-sans)",
          fontSize: "0.8125rem",
          color: "var(--color-text-muted)",
          minWidth: "40px",
          textAlign: "center",
        }}
      >
        {Math.round(scale * 100)}%
      </span>

      <button onClick={zoomIn} style={iconBtnStyle} title="Zoom in">
        <IconPlus />
      </button>
    </div>
  );

  /* ── Loading / error states ── */
  if (isLoading) {
    return (
      <div style={centreStyle}>
        <LoadingDots />
      </div>
    );
  }

  return (
    <>
      {/* Inline styles for responsive tweaks that are hard to manage inline */}
      <style>{`
        @media (min-width: 640px) {
          .resume-title { display: block !important; }
        }
        .react-pdf__Page canvas { border-radius: 2px; box-shadow: 0 4px 32px rgba(0,0,0,0.10); }
      `}</style>

      <div
        style={{
          minHeight: "100dvh",
          backgroundColor: "var(--color-bg)",
          display: "flex",
          flexDirection: "column",
        }}
      >
        {TopBar}

        {/* PDF canvas area */}
        <div
          style={{
            flex: 1,
            overflowY: "auto",
            display: "flex",
            justifyContent: "center",
            alignItems: "flex-start",
            padding: "32px 16px",
          }}
        >
          <Document
            file={resumeUrl}
            onLoadSuccess={onDocumentLoadSuccess}
            loading={<div style={centreStyle}><LoadingDots /></div>}
            error={
              <div style={{ ...centreStyle, color: "var(--color-text-muted)", fontFamily: "var(--font-sans)", fontSize: "0.875rem" }}>
                Failed to load resume. <a href={resumeUrl} style={{ color: "var(--color-accent)" }}>Open directly →</a>
              </div>
            }
          >
            <Page
              pageNumber={pageNumber}
              width={pageWidth}
              scale={scale}
              renderTextLayer
              renderAnnotationLayer
            />
          </Document>
        </div>

        {BottomBar}
      </div>
    </>
  );
}

/* ── Helpers ── */
const centreStyle: React.CSSProperties = {
  minHeight: "60dvh",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  width: "100%",
};

function LoadingDots() {
  return (
    <span
      style={{
        display: "inline-flex",
        gap: "6px",
        alignItems: "center",
        color: "var(--color-text-muted)",
        fontFamily: "var(--font-sans)",
        fontSize: "0.8125rem",
        letterSpacing: "0.06em",
        textTransform: "uppercase",
      }}
    >
      Loading resume
      <span style={{ display: "inline-flex", gap: "3px" }}>
        {[0, 1, 2].map((i) => (
          <span
            key={i}
            style={{
              width: 4,
              height: 4,
              borderRadius: "50%",
              background: "var(--color-text-muted)",
              animation: `pulse 1.2s ease-in-out ${i * 0.2}s infinite`,
            }}
          />
        ))}
      </span>
      <style>{`
        @keyframes pulse {
          0%, 80%, 100% { opacity: 0.2; transform: scale(0.8); }
          40% { opacity: 1; transform: scale(1); }
        }
      `}</style>
    </span>
  );
}
