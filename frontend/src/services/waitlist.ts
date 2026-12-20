// Mirrors WaitlistResponse and ErrorResponse in FastAPI's /openapi.json.
type WaitlistResponse = { status: "joined" };
type ErrorResponse = { code: string; message: string };

export type WaitlistInput = {
  email: string;
  consent: true;
  website: string;
  utm_source?: string;
  utm_medium?: string;
  utm_campaign?: string;
  utm_content?: string;
  utm_term?: string;
};

export async function joinWaitlist(
  apiOrigin: string,
  input: WaitlistInput,
): Promise<WaitlistResponse> {
  const response = await fetch(`${apiOrigin}/api/v1/waitlist`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
    cache: "no-store",
    signal: AbortSignal.timeout(8000),
  });

  const data: unknown = await response.json().catch(() => null);
  if (response.status === 201 && isJoined(data)) {
    return data;
  }
  if (isError(data)) {
    throw new Error(data.message);
  }
  throw new Error("Waitlist registration failed");
}

function isJoined(data: unknown): data is WaitlistResponse {
  return Boolean(
    data &&
      typeof data === "object" &&
      "status" in data &&
      data.status === "joined",
  );
}

function isError(data: unknown): data is ErrorResponse {
  return Boolean(
    data &&
      typeof data === "object" &&
      "code" in data &&
      "message" in data &&
      typeof data.message === "string",
  );
}
