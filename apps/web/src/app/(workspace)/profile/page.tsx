
"use client";

import { useEffect, useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { apiRequest } from "@/lib/api";
import {
  Button,
  Input,
  Card,
  Badge,
  PageHeader,
} from "@/components/ui";

type User = {
  id: number;
  full_name: string;
  email: string;
};

function PasswordInput({
  label,
  value,
  onChange,
  placeholder,
}: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  placeholder: string;
}) {
  const [visible, setVisible] = useState(false);

  return (
    <div>
      <label className="mb-2 block text-sm font-semibold text-foreground">
        {label}
      </label>

      <div className="relative">
        <input
          type={visible ? "text" : "password"}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          required
          placeholder={placeholder}
          autoComplete="current-password"
          className="w-full rounded-xl border border-border bg-input px-4 py-3 pr-12 text-sm text-foreground outline-none transition placeholder:text-foreground-subtle hover:border-border-strong focus:border-primary focus:ring-4 focus:ring-primary/15"
        />

        <button
          type="button"
          onClick={() => setVisible((current) => !current)}
          aria-label={visible ? "Hide password" : "Show password"}
          className="absolute inset-y-0 right-0 flex items-center px-4 text-foreground-muted transition hover:text-primary"
        >
          {visible ? (
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="20"
              height="20"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <path d="M3 3l18 18" />
              <path d="M10.6 10.6a2 2 0 002.8 2.8" />
              <path d="M9.9 5.2A10.8 10.8 0 0112 5c5 0 9 5 10 7a12.5 12.5 0 01-4 4.5" />
              <path d="M6.2 6.2A12.5 12.5 0 002 12c1 2 5 7 10 7a10.8 10.8 0 004.1-.8" />
            </svg>
          ) : (
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="20"
              height="20"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z" />
              <circle cx="12" cy="12" r="3" />
            </svg>
          )}
        </button>
      </div>
    </div>
  );
}

function StatusMessage({ message }: { message: string }) {
  if (!message) return null;

  const success = message.includes("successfully");

  return (
    <p
      role="status"
      className={`rounded-xl border px-4 py-3 text-sm ${
        success
          ? "border-success/30 bg-success/10 text-success"
          : "border-danger/30 bg-danger/10 text-danger"
      }`}
    >
      {message}
    </p>
  );
}

export default function ProfilePage() {
  const router = useRouter();

  const [user, setUser] = useState<User | null>(null);
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");

  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [profileMessage, setProfileMessage] = useState("");
  const [passwordMessage, setPasswordMessage] = useState("");

  const [profileLoading, setProfileLoading] = useState(true);
  const [savingProfile, setSavingProfile] = useState(false);
  const [savingPassword, setSavingPassword] = useState(false);

  useEffect(() => {
    async function loadProfile() {
      if (!sessionStorage.getItem("access_token")) {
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
        setFullName(data.full_name);
        setEmail(data.email);
      } catch {
        setProfileMessage("Unable to load profile.");
      } finally {
        setProfileLoading(false);
      }
    }

    loadProfile();
  }, [router]);

  async function updateProfile(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setSavingProfile(true);
    setProfileMessage("");

    try {
      const response = await apiRequest("/users/me", {
        method: "PUT",
        body: JSON.stringify({
          full_name: fullName,
          email,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Profile update failed");
      }

      setUser(data);
      setFullName(data.full_name);
      setEmail(data.email);
      setProfileMessage("Profile updated successfully.");
      sessionStorage.setItem("user", JSON.stringify(data));
    } catch (error) {
      setProfileMessage(
        error instanceof Error ? error.message : "Something went wrong",
      );
    } finally {
      setSavingProfile(false);
    }
  }

  async function changePassword(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setPasswordMessage("");

    if (newPassword !== confirmPassword) {
      setPasswordMessage("New passwords do not match.");
      return;
    }

    if (newPassword.length < 8) {
      setPasswordMessage("Password must contain at least 8 characters.");
      return;
    }

    setSavingPassword(true);

    try {
      const response = await apiRequest("/users/me/password", {
        method: "PUT",
        body: JSON.stringify({
          current_password: currentPassword,
          new_password: newPassword,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Password change failed");
      }

      setPasswordMessage("Password changed successfully.");
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
    } catch (error) {
      setPasswordMessage(
        error instanceof Error ? error.message : "Something went wrong",
      );
    } finally {
      setSavingPassword(false);
    }
  }

  if (profileLoading) {
    return (
      <div className="flex min-h-[50vh] items-center justify-center">
        <p className="text-sm font-medium text-foreground-muted">
          Loading profile...
        </p>
      </div>
    );
  }

  const initials = fullName
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0])
    .join("")
    .toUpperCase();

  return (
    <div className="mx-auto max-w-4xl">
      <PageHeader
        eyebrow="Account settings"
        title="Profile Settings"
        description="Manage your personal information and account security."
      />

      <Card className="mb-6">
        <div className="flex items-center gap-5">
          <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-2xl bg-primary-subtle text-xl font-bold text-primary">
            {initials || "U"}
          </div>

          <div className="min-w-0 flex-1">
            <h2 className="truncate text-lg font-bold text-foreground">
              {user?.full_name}
            </h2>

            <p className="truncate text-sm text-foreground-muted">
              {user?.email}
            </p>

            <p className="mt-2 text-xs text-foreground-subtle">
              User ID: #{user?.id}
            </p>
          </div>

          <Badge variant="success" dot>
            Active
          </Badge>
        </div>
      </Card>

      <Card>
        <div className="mb-7">
          <h2 className="text-lg font-bold text-foreground">
            Personal Information
          </h2>
          <p className="mt-1 text-sm text-foreground-muted">
            Update your name and email address.
          </p>
        </div>

        <form onSubmit={updateProfile} className="space-y-5">
          <Input
            label="Full Name"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            required
            placeholder="Enter your full name"
          />

          <Input
            label="Email Address"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            placeholder="Enter your email"
          />

          <StatusMessage message={profileMessage} />

          <div className="flex flex-col gap-3 border-t border-border pt-5 sm:flex-row sm:justify-end">
            <Button
              type="button"
              variant="secondary"
              onClick={() => {
                setFullName(user?.full_name ?? "");
                setEmail(user?.email ?? "");
                setProfileMessage("");
              }}
            >
              Reset
            </Button>

            <Button type="submit" disabled={savingProfile}>
              {savingProfile ? "Saving..." : "Save Changes"}
            </Button>
          </div>
        </form>
      </Card>

      <Card className="mt-6">
        <div className="mb-7">
          <h2 className="text-lg font-bold text-foreground">
            Change Password
          </h2>
          <p className="mt-1 text-sm text-foreground-muted">
            Choose a strong password to keep your account secure.
          </p>
        </div>

        <form onSubmit={changePassword} className="space-y-5">
          <PasswordInput
            label="Current Password"
            value={currentPassword}
            onChange={setCurrentPassword}
            placeholder="Enter current password"
          />

          <PasswordInput
            label="New Password"
            value={newPassword}
            onChange={setNewPassword}
            placeholder="Enter new password"
          />

          <PasswordInput
            label="Confirm New Password"
            value={confirmPassword}
            onChange={setConfirmPassword}
            placeholder="Confirm new password"
          />

          <p className="text-xs text-foreground-subtle">
            Password must contain at least 8 characters.
          </p>

          <StatusMessage message={passwordMessage} />

          <div className="border-t border-border pt-5">
            <Button type="submit" disabled={savingPassword}>
              {savingPassword ? "Updating..." : "Update Password"}
            </Button>
          </div>
        </form>
      </Card>

      <footer className="mt-10 border-t border-border pt-6">
        <p className="text-center text-xs text-foreground-subtle">
          © 2026 BuildFlow. All rights reserved.
        </p>
      </footer>
    </div>
  );
}
