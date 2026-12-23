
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

  function handleLogout() {
    sessionStorage.removeItem("access_token");
    sessionStorage.removeItem("user");
    router.replace("/login");
  }

  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center">
        <p className="text-slate-600">Loading dashboard...</p>
      </main>
    );
  }

  if (!user) {
    return (
      <main className="flex min-h-screen items-center justify-center">
        <p className="text-slate-600">
          Unable to load your profile.
        </p>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-slate-100">
      <header className="flex items-center justify-between border-b bg-white px-8 py-5">
        <h1 className="text-2xl font-bold text-slate-900">
          BuildFlow
        </h1>

        <button
          onClick={handleLogout}
          className="rounded-lg bg-red-600 px-5 py-2 text-sm font-semibold text-white hover:bg-red-700"
        >
          Logout
        </button>
      </header>

      <section className="mx-auto max-w-5xl px-6 py-12">
        <div className="rounded-xl bg-white p-8 shadow-sm">
          <h2 className="text-2xl font-semibold text-slate-900">
            Welcome, {user.full_name}!
          </h2>

          <p className="mt-2 text-slate-500">
            You have successfully logged in to BuildFlow.
          </p>

          <div className="mt-8 border-t pt-6">
            <h3 className="font-semibold text-slate-800">
              Account Information
            </h3>

            <div className="mt-4 space-y-3 text-sm text-slate-600">
              <p>User ID: {user.id}</p>
              <p>Name: {user.full_name}</p>
              <p>Email: {user.email}</p>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
