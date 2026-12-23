
"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiRequest } from "@/lib/api";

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
            <label className="mb-2 block text-sm font-semibold text-slate-700">
                {label}
            </label>

            <div className="relative">
                <input
                    type={visible ? "text" : "password"}
                    value={value}
                    onChange={(e) => onChange(e.target.value)}
                    required
                    placeholder={placeholder}
                    className="w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 pr-12 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 hover:border-slate-300 focus:border-blue-500 focus:bg-white focus:ring-4 focus:ring-blue-100"
                />

                <button
                    type="button"
                    onClick={() => setVisible(!visible)}
                    aria-label={visible ? "Hide password" : "Show password"}
                    className="absolute inset-y-0 right-0 flex items-center px-4 text-slate-400 transition hover:text-blue-600"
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

    async function updateProfile(e: React.FormEvent<HTMLFormElement>) {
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
            setProfileMessage("Profile updated successfully.");
            sessionStorage.setItem("user", JSON.stringify(data));
        } catch (error) {
            setProfileMessage(
                error instanceof Error
                    ? error.message
                    : "Something went wrong"
            );
        } finally {
            setSavingProfile(false);
        }
    }

    async function changePassword(e: React.FormEvent<HTMLFormElement>) {
        e.preventDefault();
        setPasswordMessage("");

        if (newPassword !== confirmPassword) {
            setPasswordMessage("New passwords do not match.");
            return;
        }

        if (newPassword.length < 8) {
            setPasswordMessage(
                "Password must contain at least 8 characters."
            );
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
                error instanceof Error
                    ? error.message
                    : "Something went wrong"
            );
        } finally {
            setSavingPassword(false);
        }
    }

    if (profileLoading) {
        return (
            <main className="flex min-h-screen items-center justify-center bg-slate-50">
                <p className="text-sm font-medium text-slate-500">
                    Loading profile...
                </p>
            </main>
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
        <main className="min-h-screen bg-slate-50">
            {/* Header */}
            <header className="border-b border-slate-100 bg-white">
                <div className="mx-auto flex max-w-5xl items-center justify-between px-5 py-4 sm:px-8">
                    <div className="flex items-center gap-3">
                        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-lg font-bold text-white">
                            B
                        </div>
                        <span className="text-xl font-bold text-slate-900">
                            BuildFlow
                        </span>
                    </div>

                    <button
                        onClick={() => router.push("/dashboard")}
                        className="rounded-lg px-4 py-2 text-sm font-semibold text-slate-600 transition hover:bg-blue-50 hover:text-blue-600"
                    >
                        ← Dashboard
                    </button>
                </div>
            </header>

            <section className="mx-auto max-w-3xl px-5 py-10 sm:px-8 sm:py-12">
                <div className="mb-8">
                    <p className="mb-2 text-sm font-semibold text-blue-600">
                        ACCOUNT SETTINGS
                    </p>

                    <h1 className="text-3xl font-bold tracking-tight text-slate-900">
                        Profile Settings
                    </h1>

                    <p className="mt-2 text-sm text-slate-500">
                        Manage your personal information and password.
                    </p>
                </div>

                {/* Profile summary */}
                <div className="mb-6 flex items-center gap-4 rounded-2xl border border-slate-100 bg-white p-6 shadow-sm">
                    <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-blue-100 text-lg font-bold text-blue-700">
                        {initials || "U"}
                    </div>

                    <div className="min-w-0">
                        <h2 className="truncate font-bold text-slate-900">
                            {user?.full_name}
                        </h2>
                        <p className="truncate text-sm text-slate-500">
                            {user?.email}
                        </p>
                        <p className="mt-1 text-xs text-slate-400">
                            User ID: #{user?.id}
                        </p>
                    </div>
                </div>

                {/* Personal information */}
                <section className="rounded-2xl border border-slate-100 bg-white p-6 shadow-sm sm:p-8">
                    <div className="mb-6">
                        <h2 className="text-lg font-bold text-slate-900">
                            Personal Information
                        </h2>
                        <p className="mt-1 text-sm text-slate-500">
                            Update your name and email address.
                        </p>
                    </div>

                    <form onSubmit={updateProfile} className="space-y-5">
                        <div>
                            <label className="mb-2 block text-sm font-semibold text-slate-700">
                                Full Name
                            </label>
                            <input
                                value={fullName}
                                onChange={(e) => setFullName(e.target.value)}
                                required
                                minLength={2}
                                maxLength={100}
                                placeholder="Enter your full name"
                                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 hover:border-slate-300 focus:border-blue-500 focus:bg-white focus:ring-4 focus:ring-blue-100"
                            />
                        </div>

                        <div>
                            <label className="mb-2 block text-sm font-semibold text-slate-700">
                                Email Address
                            </label>
                            <input
                                type="email"
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                                required
                                placeholder="Enter your email"
                                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 hover:border-slate-300 focus:border-blue-500 focus:bg-white focus:ring-4 focus:ring-blue-100"
                            />
                        </div>

                        {profileMessage && (
                            <p
                                role="status"
                                className={`rounded-xl px-4 py-3 text-sm ${
                                    profileMessage.includes("successfully")
                                        ? "bg-green-50 text-green-700"
                                        : "bg-red-50 text-red-600"
                                }`}
                            >
                                {profileMessage}
                            </p>
                        )}

                        <button
                            type="submit"
                            disabled={savingProfile}
                            className="rounded-xl bg-blue-600 px-6 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
                        >
                            {savingProfile ? "Saving..." : "Save Changes"}
                        </button>
                    </form>
                </section>

                {/* Change password */}
                <section className="mt-6 rounded-2xl border border-slate-100 bg-white p-6 shadow-sm sm:p-8">
                    <div className="mb-6">
                        <h2 className="text-lg font-bold text-slate-900">
                            Change Password
                        </h2>
                        <p className="mt-1 text-sm text-slate-500">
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

                        <p className="text-xs text-slate-400">
                            Password must contain at least 8 characters.
                        </p>

                        {passwordMessage && (
                            <p
                                role="status"
                                className={`rounded-xl px-4 py-3 text-sm ${
                                    passwordMessage.includes("successfully")
                                        ? "bg-green-50 text-green-700"
                                        : "bg-red-50 text-red-600"
                                }`}
                            >
                                {passwordMessage}
                            </p>
                        )}

                        <button
                            type="submit"
                            disabled={savingPassword}
                            className="rounded-xl bg-slate-900 px-6 py-3 text-sm font-semibold text-white transition hover:bg-slate-700 disabled:cursor-not-allowed disabled:opacity-60"
                        >
                            {savingPassword
                                ? "Updating..."
                                : "Update Password"}
                        </button>
                    </form>
                </section>
            </section>
        </main>
    );
}
