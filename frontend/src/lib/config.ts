function publicOrigin(name: string, value: string | undefined): string {
  if (!value || !URL.canParse(value)) {
    throw new Error(`Set ${name} to an HTTP(S) origin in .env.local`);
  }
  const url = new URL(value);
  if (!["http:", "https:"].includes(url.protocol) || url.origin !== value) {
    throw new Error(`${name} must be an exact HTTP(S) origin without a path`);
  }
  return url.origin;
}

function optionalPublicValue(value: string | undefined): string | undefined {
  const trimmed = value?.trim();
  return trimmed ? trimmed : undefined;
}

export const appOrigin = publicOrigin(
  "NEXT_PUBLIC_APP_URL",
  process.env.NEXT_PUBLIC_APP_URL,
);
export const apiOrigin = publicOrigin(
  "NEXT_PUBLIC_API_URL",
  process.env.NEXT_PUBLIC_API_URL,
);
export const posthogKey = optionalPublicValue(process.env.NEXT_PUBLIC_POSTHOG_KEY);
export const posthogHost =
  optionalPublicValue(process.env.NEXT_PUBLIC_POSTHOG_HOST) ??
  "https://us.i.posthog.com";
