"use client";

import { Suspense } from "react";
import { useAbSession } from "./useAbSession";

/**
 * AbSessionCaptureInner — calls useAbSession (which needs Suspense for
 * useSearchParams) and renders nothing. Its only job is the side-effect
 * of writing ?ab= to localStorage on every page load.
 */
function AbSessionCaptureInner() {
  useAbSession(); // side-effect: capture + persist ab
  return null;
}

/**
 * AbSessionCapture — place once in root layout.
 * Invisible component. Ensures ab is captured from the URL and
 * persisted to localStorage on every page, not just /resume.
 */
export function AbSessionCapture() {
  return (
    <Suspense fallback={null}>
      <AbSessionCaptureInner />
    </Suspense>
  );
}
