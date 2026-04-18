"use client";

import dynamic from "next/dynamic";

const ResumeViewer = dynamic(
  () => import("@/components/ui/ResumeViewer"),
  {
    ssr: false,
    loading: () => (
      <div
        style={{
          height: "100dvh",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          backgroundColor: "var(--color-bg)",
          color: "var(--color-text-muted)",
          fontFamily: "var(--font-sans)",
          fontSize: "0.875rem",
          letterSpacing: "0.08em",
          textTransform: "uppercase" as const,
        }}
      >
        Loading resume…
      </div>
    ),
  }
);

export function ResumeViewerLoader() {
  return <ResumeViewer />;
}
