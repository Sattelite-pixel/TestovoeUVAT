"use client";

import { useEffect } from "react";
import { getSseUrl } from "@/lib/api";

export function useSseCalculations(
  sessionId: string,
  onCalculationSaved: () => void
) {
  useEffect(() => {
    if (!sessionId) return;

    const source = new EventSource(getSseUrl(sessionId));
    source.addEventListener("calculation_saved", onCalculationSaved);
    return () => source.close();
  }, [sessionId, onCalculationSaved]);
}
