function optionalPublicValue(value: string | undefined): string | undefined {
  const trimmed = value?.trim();
  return trimmed ? trimmed : undefined;
}

function optionalOrigin(name: string, value: string | undefined): string | undefined {
  const trimmed = optionalPublicValue(value);
  if (!trimmed) {
    return undefined;
  }
  if (!URL.canParse(trimmed)) {
    throw new Error(`Set ${name} to an HTTP(S) origin`);
  }
  const url = new URL(trimmed);
  if (!["http:", "https:"].includes(url.protocol) || url.origin !== trimmed) {
    throw new Error(`${name} must be an exact HTTP(S) origin without a path`);
  }
  return url.origin;
}

export const supabaseUrl = optionalOrigin(
  "NEXT_PUBLIC_SUPABASE_URL",
  process.env.NEXT_PUBLIC_SUPABASE_URL,
);
export const supabaseAnonKey = optionalPublicValue(
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY,
);

export function isSupabaseConfigured(): boolean {
  return Boolean(supabaseUrl && supabaseAnonKey);
}
