// Mirrors WeatherResponse in FastAPI's /openapi.json.

export type WeatherResponse = {
  available: boolean;
  city: string | null;
  temperature_c: number | null;
  condition: string | null;
  weather_code: number | null;
  precipitation_mm: number | null;
  wind_kmh: number | null;
  attribution: string;
  message: string | null;
};

export async function getWeather(
  apiOrigin: string,
  accessToken: string,
  query: { city?: string; latitude?: number; longitude?: number } = {},
): Promise<WeatherResponse> {
  const params = new URLSearchParams();
  if (query.city) {
    params.set("city", query.city);
  }
  if (query.latitude !== undefined && query.longitude !== undefined) {
    params.set("latitude", String(query.latitude));
    params.set("longitude", String(query.longitude));
  }
  const suffix = params.size > 0 ? `?${params.toString()}` : "";
  const response = await fetch(`${apiOrigin}/api/v1/weather${suffix}`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
    signal: AbortSignal.timeout(15000),
  });
  const data: unknown = await response.json().catch(() => null);
  if (response.ok && isWeather(data)) {
    return data;
  }
  throw new Error(errorMessage(data, "Weather is unavailable."));
}

function isWeather(data: unknown): data is WeatherResponse {
  return Boolean(
    data &&
      typeof data === "object" &&
      "available" in data &&
      "attribution" in data &&
      typeof data.available === "boolean",
  );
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
