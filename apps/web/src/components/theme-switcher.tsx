"use client";

import { useTheme } from "@/components/theme-provider";

const themes = [
  { value: "system", label: "System" },
  { value: "light", label: "Light" },
  { value: "dark", label: "Dark" },
] as const;

export default function ThemeSwitcher() {
  const { theme, setTheme } = useTheme();

  return (
    <div
      className="inline-flex items-center gap-1 rounded-xl border border-border bg-surface p-1"
      role="group"
      aria-label="Choose appearance"
    >
      {themes.map((option) => (
        <button
          key={option.value}
          type="button"
          onClick={() => setTheme(option.value)}
          aria-pressed={theme === option.value}
          className={`rounded-lg px-3 py-2 text-xs font-medium transition ${
            theme === option.value
              ? "bg-primary text-primary-foreground"
              : "text-foreground-muted hover:bg-surface-hover hover:text-foreground"
          }`}
        >
          {option.label}
        </button>
      ))}
    </div>
  );
}
