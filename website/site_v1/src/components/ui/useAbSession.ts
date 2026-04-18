"use client";

import { useState, useEffect } from "react";
import { useSearchParams } from "next/navigation";

const STORAGE_KEY = "ab";

/**
 * useAbSession — session identity hook.
 *
 * Single source of truth for the `ab` tracking param across the entire app.
 *
 * Priority: URL ?ab= param > localStorage
 * Behaviour:
 *   - If URL has ?ab=N  → writes N to localStorage, returns N
 *   - If URL has no ?ab → reads from localStorage, returns stored value (or null)
 *   - Latest ?ab= always wins (overwrites storage)
 *
 * This means ab persists across:
 *   - Page navigation within the same session
 *   - Refreshes
 *   - Direct /resume visits without the param
 */
export function useAbSession(): string | null {
  const searchParams = useSearchParams();
  const urlAb = searchParams.get(STORAGE_KEY);

  const [ab, setAb] = useState<string | null>(() => {
    // Initialise from URL param first, then localStorage
    if (urlAb) return urlAb;
    if (typeof window !== "undefined") {
      return localStorage.getItem(STORAGE_KEY);
    }
    return null;
  });

  useEffect(() => {
    if (urlAb) {
      // Fresh ab from URL — always overwrite localStorage
      localStorage.setItem(STORAGE_KEY, urlAb);
      setAb(urlAb);
    } else {
      // No URL param — read from storage
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored) setAb(stored);
    }
  }, [urlAb]);

  return ab;
}
