// Mirrors ProfileResponse and ErrorResponse in FastAPI's /openapi.json.

export type StylePreferences = {
  aesthetics: string[];
  favorite_colors: string[];
  preferred_fits: string[];
  typical_occasions: string[];
  styling_goals: string | null;
};

export type ProfileResponse = {
  id: string;
  email: string | null;
  email_verified: boolean;
  display_name: string | null;
  city: string | null;
  onboarding_completed: boolean;
  onboarding_skipped: boolean;
  preferences: StylePreferences;
};

export type ProfileUpdate = {
  display_name?: string | null;
  city?: string | null;
  complete_onboarding?: boolean;
  skip_onboarding?: boolean;
  preferences?: StylePreferences;
};

type ErrorResponse = { code: string; message: string };

export async function getProfile(
  apiOrigin: string,
  accessToken: string,
): Promise<ProfileResponse> {
  return requestProfile(apiOrigin, accessToken, "GET");
}

export async function updateProfile(
  apiOrigin: string,
  accessToken: string,
  payload: ProfileUpdate,
): Promise<ProfileResponse> {
  return requestProfile(apiOrigin, accessToken, "PATCH", payload);
}

export async function exportAccount(
  apiOrigin: string,
  accessToken: string,
): Promise<Record<string, unknown>> {
  const response = await fetch(`${apiOrigin}/api/v1/account/export`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
    signal: AbortSignal.timeout(20000),
  });
  const data: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(
      data &&
        typeof data === "object" &&
        "message" in data &&
        typeof data.message === "string"
        ? data.message
        : "Could not export your data.",
    );
  }
  if (!data || typeof data !== "object") {
    throw new Error("Could not export your data.");
  }
  return data as Record<string, unknown>;
}

export async function deleteAccount(
  apiOrigin: string,
  accessToken: string,
): Promise<void> {
  const response = await fetch(`${apiOrigin}/api/v1/account`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
    signal: AbortSignal.timeout(10000),
  });
  if (response.status === 204) {
    return;
  }
  const data: unknown = await response.json().catch(() => null);
  if (isError(data)) {
    throw new Error(data.message);
  }
  throw new Error("Account deletion failed");
}

async function requestProfile(
  apiOrigin: string,
  accessToken: string,
  method: "GET" | "PATCH",
  payload?: ProfileUpdate,
): Promise<ProfileResponse> {
  const response = await fetch(`${apiOrigin}/api/v1/profile`, {
    method,
    headers: {
      Authorization: `Bearer ${accessToken}`,
      ...(payload ? { "Content-Type": "application/json" } : {}),
    },
    body: payload ? JSON.stringify(payload) : undefined,
    cache: "no-store",
    signal: AbortSignal.timeout(8000),
  });
  const data: unknown = await response.json().catch(() => null);
  if (response.ok && isProfile(data)) {
    return data;
  }
  if (isError(data)) {
    throw new Error(data.message);
  }
  throw new Error("Profile request failed");
}

function isProfile(data: unknown): data is ProfileResponse {
  return Boolean(
    data &&
      typeof data === "object" &&
      "id" in data &&
      "preferences" in data &&
      typeof data.id === "string",
  );
}

function isError(data: unknown): data is ErrorResponse {
  return Boolean(
    data &&
      typeof data === "object" &&
      "message" in data &&
      typeof data.message === "string",
  );
}
