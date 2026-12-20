"use client";

import posthog from "posthog-js";

import { posthogHost, posthogKey } from "@/lib/config";

let started = false;

export function startAnalytics(): void {
  if (started || !posthogKey || typeof window === "undefined") {
    return;
  }
  posthog.init(posthogKey, {
    api_host: posthogHost,
    autocapture: false,
    capture_pageview: false,
    capture_pageleave: false,
    persistence: "memory",
    disable_session_recording: true,
  });
  started = true;
}

export function captureMarketingEvent(
  event: "landing_visited" | "waitlist_registered",
  properties?: { utm_source?: string; utm_medium?: string; utm_campaign?: string },
): void {
  if (!started) {
    return;
  }
  posthog.capture(event, properties);
}
