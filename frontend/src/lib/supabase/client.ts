import { createBrowserClient } from "@supabase/ssr";

import { isSupabaseConfigured, supabaseAnonKey, supabaseUrl } from "@/lib/supabase/env";

export function createClient() {
  if (!isSupabaseConfigured() || !supabaseUrl || !supabaseAnonKey) {
    throw new Error("Supabase Auth is not configured.");
  }
  return createBrowserClient(supabaseUrl, supabaseAnonKey);
}
