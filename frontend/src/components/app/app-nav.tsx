"use client";

import { BookOpen, Home, Shirt, Sparkles, UserRound } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";

const links = [
  { href: "/app", label: "Home", icon: Home },
  { href: "/app/wardrobe", label: "Wardrobe", icon: Shirt },
  { href: "/app/stylist", label: "AI Stylist", icon: Sparkles },
  { href: "/app/lookbook", label: "Lookbook", icon: BookOpen },
  { href: "/app/settings", label: "Account", icon: UserRound },
];

export function AppNav() {
  const pathname = usePathname();

  return (
    <>
      <nav
        aria-label="App"
        className="hidden items-center gap-6 text-sm md:flex"
      >
        {links.map((link) => (
          <Link
            key={link.href}
            href={link.href}
              className={`transition-colors ${
              isActive(pathname, link.href)
                ? "text-foreground"
                : "text-muted-foreground hover:text-foreground"
            }`}
          >
            {link.label}
          </Link>
        ))}
      </nav>
      <nav
        aria-label="App"
        className="fixed inset-x-0 bottom-0 z-20 border-t border-border bg-card md:hidden"
      >
        <ul className="grid grid-cols-5">
          {links.map((link) => {
            const Icon = link.icon;
            return (
              <li key={link.href}>
                <Link
                  href={link.href}
                  className={`flex min-h-14 flex-col items-center justify-center gap-1 text-[11px] ${
                    isActive(pathname, link.href)
                      ? "text-foreground"
                      : "text-muted-foreground"
                  }`}
                >
                  <Icon aria-hidden="true" className="size-4" />
                  {link.label}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
    </>
  );
}

function isActive(pathname: string, href: string): boolean {
  if (href === "/app") {
    return pathname === "/app";
  }
  return pathname === href || pathname.startsWith(`${href}/`);
}
