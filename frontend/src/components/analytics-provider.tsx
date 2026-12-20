"use client";

import { useEffect } from "react";

import { captureMarketingEvent, startAnalytics } from "@/lib/analytics";

export function AnalyticsProvider({
  utm,
}: {
  utm: { utm_source?: string; utm_medium?: string; utm_campaign?: string };
}) {
  useEffect(() => {
    startAnalytics();
    captureMarketingEvent("landing_visited", utm);
  }, [utm]);
  return null;
}
