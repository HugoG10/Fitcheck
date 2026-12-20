import { NextResponse } from "next/server";

import { appOrigin } from "@/lib/config";
import { createClient } from "@/lib/supabase/server";
import { isSupabaseConfigured } from "@/lib/supabase/env";

export async function GET(request: Request) {
  const url = new URL(request.url);
  const code = url.searchParams.get("code");
  const next = url.searchParams.get("next");
  const destination =
    next && next.startsWith("/") ? next : "/onboarding";

  if (!isSupabaseConfigured() || !code) {
    return NextResponse.redirect(`${appOrigin}/login`);
  }

  const supabase = await createClient();
  const { error } = await supabase.auth.exchangeCodeForSession(code);
  if (error) {
    return NextResponse.redirect(`${appOrigin}/login`);
  }
  return NextResponse.redirect(`${appOrigin}${destination}`);
}
