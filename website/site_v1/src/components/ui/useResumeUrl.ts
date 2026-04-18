"use client";

import { useState, useEffect } from "react";
import { useAbSession } from "./useAbSession";
import { getIndexedResumeUrl, DEFAULT_RESUME_URL } from "@/content/blob";

interface UseResumeUrlResult {
  resumeUrl: string;
  isLoading: boolean;
  ab: string | null;
}

/**
 * Resolves the correct resume URL from the session ab identity.
 *
 * Uses useAbSession (URL param → localStorage → null) so it works even when
 * the user navigates to /resume without ?ab= in the URL.
 *
 * 1. No ab  → default resume (hired.pdf)
 * 2. ab = N → HEAD check on resumes/N.pdf
 *             - 200 → use that URL
 *             - 404 → fallback to hired.pdf
 */
export function useResumeUrl(): UseResumeUrlResult {
  const ab = useAbSession();

  const [resumeUrl, setResumeUrl] = useState<string>(DEFAULT_RESUME_URL);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  useEffect(() => {
    if (!ab) {
      setResumeUrl(DEFAULT_RESUME_URL);
      setIsLoading(false);
      return;
    }

    const candidateUrl = getIndexedResumeUrl(ab);
    setIsLoading(true);

    fetch(candidateUrl, { method: "HEAD" })
      .then((res) => {
        setResumeUrl(res.ok ? candidateUrl : DEFAULT_RESUME_URL);
      })
      .catch(() => {
        setResumeUrl(DEFAULT_RESUME_URL);
      })
      .finally(() => {
        setIsLoading(false);
      });
  }, [ab]);

  return { resumeUrl, isLoading, ab };
}
