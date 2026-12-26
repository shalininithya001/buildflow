
"use client";

import {
  useEffect,
  useState,
  useSyncExternalStore,
  type ReactNode,
} from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { apiRequest } from "@/lib/api";
import ThemeSwitcher from "@/components/theme-switcher";

const navigation = [
  { label: "Dashboard", href: "/dashboard", icon: "⌂", enabled: true },
  { label: "Companies", href: "/companies", icon: "▦", enabled: false },
  { label: "Dealers", href: "/dealers", icon: "◇", enabled: false },
  { label: "Products", href: "/products", icon: "▤", enabled: false },
  { label: "Excel Imports", href: "/imports", icon: "⇧", enabled: false },
  { label: "Requirements", href: "/requirements", icon: "☷", enabled: false },
  { label: "Matching", href: "/matching", icon: "⇄", enabled: false },
];

function getPageTitle(pathname: string) {
  if (pathname === "/dashboard") return "Dashboard";
  if (pathname === "/profile") return "My Profile";

  const item = navigation.find((entry) => entry.href === pathname);
  return item?.label ?? "Workspace";
}

function getAuthSnapshot() {
  return Boolean(sessionStorage.getItem("access_token"));
}

function getServerAuthSnapshot() {
  return false;
}

function subscribeToAuth(callback: () => void) {
  window.addEventListener("auth:unauthorized", callback);
  window.addEventListener("auth:changed", callback);
  window.addEventListener("storage", callback);

  return () => {
    window.removeEventListener("auth:unauthorized", callback);
    window.removeEventListener("auth:changed", callback);
    window.removeEventListener("storage", callback);
  };
}

export default function AppShell({ children }: { children: ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();

  const authenticated = useSyncExternalStore(
    subscribeToAuth,
    getAuthSnapshot,
    getServerAuthSnapshot,
  );

  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [loggingOut, setLoggingOut] = useState(false);

  useEffect(() => {
    if (!authenticated) {
      router.replace("/login");
    }
  }, [authenticated, router]);

  async function handleLogout() {
    if (loggingOut) return;

    setLoggingOut(true);

    try {
      await apiRequest("/auth/logout", { method: "POST" });
    } catch (error) {
      console.error("Logout failed:", error);
    } finally {
      sessionStorage.removeItem("access_token");
      sessionStorage.removeItem("user");
      window.dispatchEvent(new Event("auth:changed"));
      setLoggingOut(false);
      router.replace("/login");
    }
  }

  return (
    <div className="min-h-screen bg-background text-foreground">
      {/* Workspace is always rendered for Next.js route validation. */}
      <div
        aria-hidden={!authenticated}
        inert={!authenticated}
      >
        {mobileMenuOpen && (
          <button
            type="button"
            aria-label="Close navigation"
            onClick={() => setMobileMenuOpen(false)}
            className="fixed inset-0 z-40 bg-black/50 lg:hidden"
          />
        )}

        <aside
          className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-border bg-surface transition-transform duration-200 lg:translate-x-0 ${
            mobileMenuOpen ? "translate-x-0" : "-translate-x-full"
          }`}
        >
          <div className="flex h-20 items-center gap-3 border-b border-border px-6">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary text-lg font-bold text-primary-foreground">
              B
            </div>

            <div>
              <p className="text-lg font-bold tracking-tight">BuildFlow</p>
              <p className="text-xs text-foreground-muted">
                Business workspace
              </p>
            </div>
          </div>

          <div className="px-4 pb-2 pt-6">
            <p className="px-3 text-xs font-semibold uppercase tracking-wider text-foreground-subtle">
              Workspace
            </p>
          </div>

          <nav className="flex-1 space-y-1 overflow-y-auto px-4">
            {navigation.map((item) => {
              const active = pathname === item.href;

              return item.enabled ? (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={() => setMobileMenuOpen(false)}
                  aria-current={active ? "page" : undefined}
                  className={`flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition ${
                    active
                      ? "bg-primary-subtle text-primary"
                      : "text-foreground-muted hover:bg-surface-hover hover:text-foreground"
                  }`}
                >
                  <span className="w-5 text-center text-base">
                    {item.icon}
                  </span>
                  {item.label}
                </Link>
              ) : (
                <div
                  key={item.href}
                  aria-disabled="true"
                  title="Coming soon"
                  className="flex cursor-not-allowed items-center gap-3 rounded-xl px-3 py-3 text-sm text-foreground-subtle opacity-60"
                >
                  <span className="w-5 text-center text-base">
                    {item.icon}
                  </span>
                  <span className="flex-1">{item.label}</span>
                  <span className="text-[10px]">Soon</span>
                </div>
              );
            })}
          </nav>

          <div className="border-t border-border p-4">
            <Link
              href="/profile"
              onClick={() => setMobileMenuOpen(false)}
              aria-current={pathname === "/profile" ? "page" : undefined}
              className={`flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition ${
                pathname === "/profile"
                  ? "bg-primary-subtle text-primary"
                  : "text-foreground-muted hover:bg-surface-hover hover:text-foreground"
              }`}
            >
              <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-subtle font-semibold text-primary">
                U
              </span>
              My Profile
            </Link>
          </div>
        </aside>

        <div className="min-h-screen lg:pl-64">
          <header className="sticky top-0 z-30 flex min-h-20 items-center justify-between gap-4 border-b border-border bg-surface/95 px-4 backdrop-blur sm:px-6 lg:px-8">
            <div className="flex min-w-0 items-center gap-3">
              <button
                type="button"
                onClick={() => setMobileMenuOpen(true)}
                aria-label="Open navigation"
                aria-expanded={mobileMenuOpen}
                className="rounded-lg border border-border p-2 text-foreground-muted hover:bg-surface-hover lg:hidden"
              >
                ☰
              </button>

              <div>
                <p className="text-xs text-foreground-muted">Workspace</p>
                <h1 className="text-lg font-semibold">
                  {getPageTitle(pathname)}
                </h1>
              </div>
            </div>

            <div className="flex items-center gap-2 sm:gap-4">
              <div className="hidden sm:block">
                <ThemeSwitcher />
              </div>

              <Link
                href="/profile"
                onClick={() => setMobileMenuOpen(false)}
                aria-label="My profile"
                className="rounded-lg border border-border px-3 py-2 text-sm font-medium text-foreground-muted hover:bg-surface-hover hover:text-foreground"
              >
                Profile
              </Link>

              <button
                type="button"
                onClick={handleLogout}
                disabled={loggingOut}
                className="rounded-lg border border-danger/30 px-3 py-2 text-sm font-semibold text-danger transition hover:bg-danger/10 disabled:opacity-50"
              >
                {loggingOut ? "Signing out..." : "Logout"}
              </button>
            </div>
          </header>

          <main className="min-h-[calc(100vh-5rem)] p-4 sm:p-6 lg:p-8">
            {children}
          </main>
        </div>
      </div>

      {/* Authentication loading overlay */}
      {!authenticated && (
        <div
          role="status"
          aria-live="polite"
          className="fixed inset-0 z-[100] flex items-center justify-center bg-background"
        >
          <p className="text-sm font-medium text-foreground-muted">
            Checking your session...
          </p>
        </div>
      )}
    </div>
  );
}
