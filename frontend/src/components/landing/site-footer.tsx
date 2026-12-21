import Link from "next/link";

export function SiteFooter() {
  return (
    <footer className="border-t border-border">
      <div className="mx-auto flex max-w-6xl flex-col gap-6 px-6 py-10 text-sm text-muted-foreground sm:flex-row sm:items-start sm:justify-between sm:px-10">
        <div>
          <p className="text-foreground">FitCheck</p>
          <p className="mt-2 max-w-sm">Dress better with the clothes you already own.</p>
        </div>
        <div className="flex flex-wrap gap-x-5 gap-y-2">
          <Link href="/#faq" className="hover:text-foreground">
            FAQ
          </Link>
          <Link href="/register" className="hover:text-foreground">
            Create account
          </Link>
          <Link href="/login" className="hover:text-foreground">
            Sign in
          </Link>
          <Link href="/privacy" className="hover:text-foreground">
            Privacy
          </Link>
          <Link href="/terms" className="hover:text-foreground">
            Terms
          </Link>
        </div>
      </div>
    </footer>
  );
}
