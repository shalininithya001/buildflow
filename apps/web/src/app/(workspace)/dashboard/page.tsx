
"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiRequest } from "@/lib/api";
import {
  Button,
  Card,
  Badge,
  PageHeader,
} from "@/components/ui";

interface User {
  id: number;
  full_name: string;
  email: string;
}

export default function DashboardPage() {
  const router = useRouter();

  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadProfile() {
      const token = sessionStorage.getItem("access_token");

      if (!token) {
        router.replace("/login");
        return;
      }

      try {
        const response = await apiRequest("/users/me");

        if (!response.ok) {
          throw new Error("Unable to load profile");
        }

        const data: User = await response.json();
        setUser(data);
      } catch (error) {
        console.error("Profile loading failed:", error);
      } finally {
        setLoading(false);
      }
    }

    loadProfile();
  }, [router]);

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <p className="text-sm font-medium text-foreground-muted">
          Loading dashboard...
        </p>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center px-4">
        <Card className="w-full max-w-md text-center" padding="lg">
          <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-danger/10 text-danger">
            !
          </div>

          <h2 className="text-lg font-bold text-foreground">
            Unable to load your profile
          </h2>

          <p className="mt-2 text-sm text-foreground-muted">
            Please sign in again to continue.
          </p>

          <Button
            className="mt-6"
            onClick={() => router.replace("/login")}
          >
            Back to login
          </Button>
        </Card>
      </div>
    );
  }

  const initials = user.full_name
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0])
    .join("")
    .toUpperCase();

  const firstName = user.full_name.split(" ")[0];

  return (
    <div className="mx-auto max-w-7xl">
      {/* Page heading */}
      <PageHeader
        eyebrow="Your workspace"
        title={`Welcome back, ${firstName}!`}
        description="Welcome to BuildFlow. Your workspace is ready."
      />

      {/* Welcome banner */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-blue-600 via-blue-700 to-indigo-700 p-7 text-white shadow-xl shadow-blue-950/15 sm:p-10">
        <div className="pointer-events-none absolute -right-12 -top-24 h-72 w-72 rounded-full border border-white/10" />
        <div className="pointer-events-none absolute -right-4 -top-16 h-56 w-56 rounded-full border border-white/10" />

        <div className="relative z-10 max-w-2xl">
          <Badge
            variant="success"
            dot
            className="mb-5 border-white/20 bg-white/10 text-blue-50"
          >
            Account active
          </Badge>

          <h2 className="text-2xl font-bold tracking-tight sm:text-3xl">
            Your business workspace starts here.
          </h2>

          <p className="mt-3 max-w-xl text-sm leading-6 text-blue-100 sm:text-base">
            BuildFlow brings your business catalogue and requirements
            together in one organized workspace.
          </p>
        </div>
      </div>

      {/* Account information */}
      <Card className="mt-8" padding="none">
        <div className="flex flex-col justify-between gap-4 border-b border-border p-6 sm:flex-row sm:items-center sm:p-8">
          <div>
            <h2 className="text-lg font-bold text-foreground">
              Account Information
            </h2>

            <p className="mt-1 text-sm text-foreground-muted">
              Your registered account details.
            </p>
          </div>

          <Button
            variant="secondary"
            onClick={() => router.push("/profile")}
          >
            Edit Profile
            <span aria-hidden="true">→</span>
          </Button>
        </div>

        <div className="p-6 sm:p-8">
          <div className="flex flex-col gap-6 sm:flex-row sm:items-center">
            <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-2xl bg-primary-subtle text-xl font-bold text-primary">
              {initials}
            </div>

            <div className="grid flex-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-foreground-subtle">
                  Full Name
                </p>

                <p className="mt-2 break-words text-sm font-semibold text-foreground">
                  {user.full_name}
                </p>
              </div>

              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-foreground-subtle">
                  Email Address
                </p>

                <p className="mt-2 break-all text-sm font-semibold text-foreground">
                  {user.email}
                </p>
              </div>

              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-foreground-subtle">
                  User ID
                </p>

                <p className="mt-2 text-sm font-semibold text-foreground">
                  #{user.id}
                </p>
              </div>
            </div>
          </div>
        </div>
      </Card>

      {/* Footer */}
      <footer className="mt-10 border-t border-border pt-6">
        <p className="text-center text-xs text-foreground-subtle">
          © 2026 BuildFlow. All rights reserved.
        </p>
      </footer>
    </div>
  );
}
