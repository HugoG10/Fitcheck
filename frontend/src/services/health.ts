// Mirrors HealthResponse in FastAPI's /openapi.json.
type HealthResponse = { status: "ok" };

export async function getHealth(apiOrigin: string): Promise<HealthResponse> {
  const response = await fetch(`${apiOrigin}/health`, {
    cache: "no-store",
    signal: AbortSignal.timeout(5000),
  });
  if (response.status !== 200) {
    throw new Error(`Health check returned HTTP ${response.status}`);
  }

  const data: unknown = await response.json();
  if (
    !data ||
    typeof data !== "object" ||
    !("status" in data) ||
    data.status !== "ok"
  ) {
    throw new Error("Unexpected health response");
  }
  return { status: data.status };
}
