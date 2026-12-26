
import type { InputHTMLAttributes } from "react";

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  helperText?: string;
  fullWidth?: boolean;
}

export default function Input({
  label,
  error,
  helperText,
  fullWidth = true,
  required,
  disabled,
  id,
  className = "",
  ...props
}: InputProps) {
  const inputId = id ?? props.name;

  return (
    <div className={fullWidth ? "w-full" : ""}>
      {label && (
        <label
          htmlFor={inputId}
          className="mb-2 block text-sm font-semibold text-foreground"
        >
          {label}
          {required && (
            <span className="ml-1 text-danger" aria-hidden="true">
              *
            </span>
          )}
        </label>
      )}

      <input
        {...props}
        id={inputId}
        required={required}
        disabled={disabled}
        aria-invalid={Boolean(error)}
        aria-describedby={
          error
            ? `${inputId}-error`
            : helperText
              ? `${inputId}-helper`
              : undefined
        }
        className={[
          "rounded-xl border bg-input px-4 py-3 text-sm text-foreground outline-none transition",
          "placeholder:text-foreground-subtle",
          "focus:border-primary focus:ring-4 focus:ring-primary/15",
          "disabled:cursor-not-allowed disabled:opacity-60",
          fullWidth ? "w-full" : "",
          error
            ? "border-danger focus:border-danger focus:ring-danger/15"
            : "border-border hover:border-border-strong",
          className,
        ].join(" ")}
      />

      {error ? (
        <p id={`${inputId}-error`} role="alert" className="mt-2 text-xs text-danger">
          {error}
        </p>
      ) : helperText ? (
        <p
          id={`${inputId}-helper`}
          className="mt-2 text-xs text-foreground-muted"
        >
          {helperText}
        </p>
      ) : null}
    </div>
  );
}
