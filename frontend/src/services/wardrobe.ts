// Mirrors wardrobe schemas in FastAPI's /openapi.json.

export type ClassificationSuggestion = {
  category: string | null;
  subcategory: string | null;
  primary_color: string | null;
  secondary_colors: string[];
  pattern: string | null;
  material: string | null;
  style: string | null;
  seasons: string[];
  formality: string | null;
  uncertain_fields: string[];
};

export type WardrobeItem = {
  id: string;
  name: string | null;
  category: string | null;
  subcategory: string | null;
  primary_color: string | null;
  secondary_colors: string[];
  pattern: string | null;
  material: string | null;
  style: string | null;
  seasons: string[];
  formality: string | null;
  favorite: boolean;
  classification_status: "pending" | "ready" | "failed" | "manual";
  classification_suggestions: ClassificationSuggestion;
  image_url: string | null;
  created_at: string;
  updated_at: string;
};

export type WardrobeListResponse = {
  items: WardrobeItem[];
  total: number;
  limit: number;
  offset: number;
};

export type WardrobeUpdate = {
  name?: string | null;
  category?: string | null;
  subcategory?: string | null;
  primary_color?: string | null;
  secondary_colors?: string[];
  pattern?: string | null;
  material?: string | null;
  style?: string | null;
  seasons?: string[];
  formality?: string | null;
  favorite?: boolean;
};

export type WardrobeQuery = {
  q?: string;
  category?: string;
  color?: string;
  style?: string;
  season?: string;
  limit?: number;
};

type ErrorResponse = { message: string };

export async function listWardrobe(
  apiOrigin: string,
  accessToken: string,
  query: WardrobeQuery = {},
): Promise<WardrobeListResponse> {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query)) {
    if (value !== undefined && value !== "") {
      params.set(key, String(value));
    }
  }
  const suffix = params.size > 0 ? `?${params.toString()}` : "";
  return requestJson(
    `${apiOrigin}/api/v1/wardrobe${suffix}`,
    accessToken,
    "GET",
    isList,
  );
}

export async function getWardrobeItem(
  apiOrigin: string,
  accessToken: string,
  itemId: string,
): Promise<WardrobeItem> {
  return requestJson(
    `${apiOrigin}/api/v1/wardrobe/${itemId}`,
    accessToken,
    "GET",
    isItem,
  );
}

export async function updateWardrobeItem(
  apiOrigin: string,
  accessToken: string,
  itemId: string,
  payload: WardrobeUpdate,
): Promise<WardrobeItem> {
  return requestJson(
    `${apiOrigin}/api/v1/wardrobe/${itemId}`,
    accessToken,
    "PATCH",
    isItem,
    payload,
  );
}

export async function deleteWardrobeItem(
  apiOrigin: string,
  accessToken: string,
  itemId: string,
): Promise<void> {
  const response = await fetch(`${apiOrigin}/api/v1/wardrobe/${itemId}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
    signal: AbortSignal.timeout(10000),
  });
  if (response.status === 204) {
    return;
  }
  throw await readError(response, "Could not delete that item");
}

export async function classifyWardrobeItem(
  apiOrigin: string,
  accessToken: string,
  itemId: string,
): Promise<WardrobeItem> {
  return requestJson(
    `${apiOrigin}/api/v1/wardrobe/classify`,
    accessToken,
    "POST",
    isItem,
    { item_id: itemId },
  );
}

export function uploadWardrobeItem(
  apiOrigin: string,
  accessToken: string,
  file: File,
  onProgress: (value: number) => void,
): Promise<WardrobeItem> {
  return new Promise((resolve, reject) => {
    const request = new XMLHttpRequest();
    request.open("POST", `${apiOrigin}/api/v1/wardrobe`);
    request.setRequestHeader("Authorization", `Bearer ${accessToken}`);
    request.upload.onprogress = (event) => {
      if (event.lengthComputable) {
        onProgress(Math.round((event.loaded / event.total) * 100));
      }
    };
    request.onload = () => {
      const data: unknown = parseJson(request.responseText);
      if (request.status === 201 && isItem(data)) {
        resolve(data);
        return;
      }
      reject(new Error(errorMessage(data, "Upload failed")));
    };
    request.onerror = () => reject(new Error("Upload failed"));
    const body = new FormData();
    body.append("file", file);
    request.send(body);
  });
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
    signal: AbortSignal.timeout(30000),
  });
  const data: unknown = await response.json().catch(() => null);
  if (response.ok && guard(data)) {
    return data;
  }
  throw new Error(errorMessage(data, "Wardrobe request failed"));
}

async function readError(response: Response, fallback: string): Promise<Error> {
  const data: unknown = await response.json().catch(() => null);
  return new Error(errorMessage(data, fallback));
}

function parseJson(value: string): unknown {
  try {
    return JSON.parse(value) as unknown;
  } catch {
    return null;
  }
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

function isItem(data: unknown): data is WardrobeItem {
  return Boolean(
    data &&
      typeof data === "object" &&
      "id" in data &&
      "classification_status" in data &&
      typeof data.id === "string",
  );
}

function isList(data: unknown): data is WardrobeListResponse {
  return Boolean(
    data &&
      typeof data === "object" &&
      "items" in data &&
      Array.isArray(data.items),
  );
}

export type { ErrorResponse };
