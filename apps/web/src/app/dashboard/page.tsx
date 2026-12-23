
"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiRequest } from "@/lib/api";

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

  async function handleLogout() {
    try {
      await apiRequest("/auth/logout", {
        method: "POST",
      });
    } catch (error) {
      console.error("Logout failed:", error);
    } finally {
      sessionStorage.removeItem("access_token");
      sessionStorage.removeItem("user");
      router.replace("/login");
    }
  }

  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-slate-50">
        <p className="text-sm font-medium text-slate-500">
          Loading dashboard...
        </p>
      </main>
    );
  }

  if (!user) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-slate-50 px-4">
        <div className="rounded-2xl bg-white p-8 text-center shadow-sm">
          <p className="text-slate-600">
            Unable to load your profile.
          </p>
          <button
            onClick={() => router.replace("/login")}
            className="mt-4 text-sm font-semibold text-blue-600 hover:text-blue-700"
          >
            Back to login
          </button>
        </div>
      </main>
    );
  }

  const initials = user.full_name
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0])
    .join("")
    .toUpperCase();

  return (
    <main className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="sticky top-0 z-10 border-b border-slate-100 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-4 sm:px-8">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-lg font-bold text-white">
              B
            </div>
            <span className="text-xl font-bold tracking-tight text-slate-900">
              BuildFlow
            </span>
          </div>

          <div className="flex items-center gap-3 sm:gap-5">
            <button
              onClick={() => router.push("/profile")}
              className="rounded-lg px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-blue-50 hover:text-blue-600"
            >
              My Profile
            </button>

            <button
              onClick={handleLogout}
              className="rounded-lg border border-red-100 px-3 py-2 text-sm font-semibold text-red-600 transition hover:bg-red-50 sm:px-4"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Dashboard content */}
      <section className="mx-auto max-w-6xl px-5 py-10 sm:px-8 sm:py-14">
        {/* Welcome section */}
        <div className="mb-8">
          <p className="mb-2 text-sm font-semibold text-blue-600">
            YOUR WORKSPACE
          </p>

          <h1 className="text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
            Welcome back, {user.full_name.split(" ")[0]}!
          </h1>

          <p className="mt-3 text-slate-500">
            Welcome to BuildFlow. Your workspace is ready.
          </p>
        </div>

        {/* Welcome card */}
        <div className="overflow-hidden rounded-2xl bg-gradient-to-r from-blue-600 to-indigo-600 p-7 text-white shadow-lg shadow-blue-100 sm:p-9">
          <div className="max-w-xl">
            <p className="text-sm font-medium text-blue-100">
              GET STARTED
            </p>

          </div>
        </div>

        {/* Account information */}
        <div className="mt-8 rounded-2xl border border-slate-100 bg-white p-6 shadow-sm sm:p-8">
          <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
            <div>
              <h2 className="text-lg font-bold text-slate-900">
                Account Information
              </h2>
              <p className="mt-1 text-sm text-slate-500">
                Your registered account details.
              </p>
            </div>

            <button
              onClick={() => router.push("/profile")}
              className="flex items-center justify-center gap-2 rounded-xl bg-blue-50 px-4 py-2.5 text-sm font-semibold text-blue-600 transition hover:bg-blue-100"
            >
              Edit Profile
              <span aria-hidden="true">→</span>
            </button>
          </div>

          <div className="mt-7 flex flex-col gap-5 border-t border-slate-100 pt-6 sm:flex-row sm:items-center">
            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-blue-100 text-lg font-bold text-blue-700">
              {initials}
            </div>

            <div className="grid flex-1 gap-5 sm:grid-cols-3">
              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                  Full Name
                </p>
                <p className="mt-1 font-semibold text-slate-800">
                  {user.full_name}
                </p>
              </div>

              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                  Email Address
                </p>
                <p className="mt-1 break-all font-semibold text-slate-800">
                  {user.email}
                </p>
              </div>

              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                  User ID
                </p>
                <p className="mt-1 font-semibold text-slate-800">
                  #{user.id}
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
