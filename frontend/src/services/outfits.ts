// Mirrors outfit schemas in FastAPI's /openapi.json.

import type { WardrobeItem } from "@/services/wardrobe";
import type { WeatherResponse } from "@/services/weather";

export type Occasion =
  | "everyday"
  | "work"
  | "evening"
  | "formal"
  | "athletic"
  | "travel";

export type OutfitSource = "generated" | "manual" | "fallback";

export type GeneratedOutfit = {
  name: string;
  source: "generated" | "fallback";
  occasion: Occasion;
  explanation: string;
  advice: string;
  weather_suitability: string;
  items: WardrobeItem[];
};

export type OutfitLimitation = {
  code: "insufficient_wardrobe";
  message: string;
  missing_categories: string[];
};

export type GenerateResponse = {
  outfits: GeneratedOutfit[];
  limitation: OutfitLimitation | null;
  weather: WeatherResponse;
  model_used: boolean;
};

export type OutfitFeedback = {
  liked: boolean | null;
  rating: number | null;
  note: string | null;
};

export type OutfitRecord = {
  id: string;
  name: string | null;
  source: OutfitSource;
  favorite: boolean;
  occasion: string | null;
  explanation: string | null;
  items: WardrobeItem[];
  feedback: OutfitFeedback | null;
  created_at: string;
  updated_at: string;
};

export type OutfitListResponse = {
  items: OutfitRecord[];
  total: number;
  limit: number;
  offset: number;
};

export type GenerateRequest = {
  occasion?: Occasion;
  count?: number;
  pinned_item_ids?: string[];
  notes?: string;
};

export type OutfitCreate = {
  name?: string | null;
  source?: OutfitSource;
  occasion?: Occasion | null;
  explanation?: string | null;
  item_ids: string[];
};

export async function generateOutfits(
  apiOrigin: string,
  accessToken: string,
  payload: GenerateRequest,
): Promise<GenerateResponse> {
  return requestJson(
    `${apiOrigin}/api/v1/outfits/generate`,
    accessToken,
    "POST",
    isGenerate,
    payload,
  );
}

export async function listOutfits(
  apiOrigin: string,
  accessToken: string,
): Promise<OutfitListResponse> {
  return requestJson(
    `${apiOrigin}/api/v1/outfits`,
    accessToken,
    "GET",
    isList,
  );
}

export async function getOutfit(
  apiOrigin: string,
  accessToken: string,
  outfitId: string,
): Promise<OutfitRecord> {
  return requestJson(
    `${apiOrigin}/api/v1/outfits/${outfitId}`,
    accessToken,
    "GET",
    isOutfit,
  );
}

export async function createOutfit(
  apiOrigin: string,
  accessToken: string,
  payload: OutfitCreate,
): Promise<OutfitRecord> {
  return requestJson(
    `${apiOrigin}/api/v1/outfits`,
    accessToken,
    "POST",
    isOutfit,
    payload,
  );
}

export async function updateOutfit(
  apiOrigin: string,
  accessToken: string,
  outfitId: string,
  payload: { name?: string | null; favorite?: boolean },
): Promise<OutfitRecord> {
  return requestJson(
    `${apiOrigin}/api/v1/outfits/${outfitId}`,
    accessToken,
    "PATCH",
    isOutfit,
    payload,
  );
}

export async function deleteOutfit(
  apiOrigin: string,
  accessToken: string,
  outfitId: string,
): Promise<void> {
  const response = await fetch(`${apiOrigin}/api/v1/outfits/${outfitId}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
    signal: AbortSignal.timeout(10000),
  });
  if (response.status === 204) {
    return;
  }
  const data: unknown = await response.json().catch(() => null);
  throw new Error(errorMessage(data, "Could not delete that outfit"));
}

export async function saveOutfitFeedback(
  apiOrigin: string,
  accessToken: string,
  outfitId: string,
  payload: { liked?: boolean | null; rating?: number | null; note?: string | null },
): Promise<OutfitRecord> {
  return requestJson(
    `${apiOrigin}/api/v1/outfits/${outfitId}/feedback`,
    accessToken,
    "POST",
    isOutfit,
    payload,
  );
}

async function requestJson<T>(
  url: string,
  accessToken: string,
  method: string,
  guard: (data: unknown) => data is T,
  payload?: unknown,
): Promise<T> {
  const response = await fetch(url, {
    method,
    headers: {
      Authorization: `Bearer ${accessToken}`,
      ...(payload ? { "Content-Type": "application/json" } : {}),
    },
    body: payload ? JSON.stringify(payload) : undefined,
    cache: "no-store",
    signal: AbortSignal.timeout(45000),
  });
  const data: unknown = await response.json().catch(() => null);
  if (response.ok && guard(data)) {
    return data;
  }
  throw new Error(errorMessage(data, "Outfit request failed"));
}

function errorMessage(data: unknown, fallback: string): string {
  if (
    data &&
    typeof data === "object" &&
    "message" in data &&
    typeof data.message === "string"
  ) {
    return data.message;
  }
  return fallback;
}

function isGenerate(data: unknown): data is GenerateResponse {
  return Boolean(
    data &&
      typeof data === "object" &&
      "outfits" in data &&
      Array.isArray(data.outfits) &&
      "weather" in data,
  );
}

function isList(data: unknown): data is OutfitListResponse {
  return Boolean(
    data &&
      typeof data === "object" &&
      "items" in data &&
      Array.isArray(data.items),
  );
}

function isOutfit(data: unknown): data is OutfitRecord {
  return Boolean(
    data &&
      typeof data === "object" &&
      "id" in data &&
      "items" in data &&
      typeof data.id === "string",
  );
}
