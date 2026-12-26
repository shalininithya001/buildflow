
import type { SelectHTMLAttributes } from "react";

export interface SelectOption {
  label: string;
  value: string;
  disabled?: boolean;
}

interface SelectProps extends SelectHTMLAttributes<HTMLSelectElement> {
  label?: string;
  options: SelectOption[];
  placeholder?: string;
  error?: string;
  helperText?: string;
  fullWidth?: boolean;
}

export default function Select({
  label,
  options,
  placeholder = "Select an option",
  error,
  helperText,
  fullWidth = true,
  required,
  disabled,
  id,
  className = "",
  ...props
}: SelectProps) {
  const selectId = id ?? props.name;

  return (
    <div className={fullWidth ? "w-full" : ""}>
      {label && (
        <label
          htmlFor={selectId}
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

      <select
        {...props}
        id={selectId}
        required={required}
        disabled={disabled}
        aria-invalid={Boolean(error)}
        aria-describedby={
          error
            ? `${selectId}-error`
            : helperText
              ? `${selectId}-helper`
              : undefined
        }
        className={[
          "rounded-xl border bg-input px-4 py-3 text-sm text-foreground outline-none transition",
          "focus:border-primary focus:ring-4 focus:ring-primary/15",
          "disabled:cursor-not-allowed disabled:opacity-60",
          fullWidth ? "w-full" : "",
          error
            ? "border-danger focus:border-danger focus:ring-danger/15"
            : "border-border hover:border-border-strong",
          className,
        ].join(" ")}
      >
        {placeholder && (
          <option value="" disabled>
            {placeholder}
          </option>
        )}

        {options.map((option) => (
          <option
            key={option.value}
            value={option.value}
            disabled={option.disabled}
          >
            {option.label}
          </option>
        ))}
      </select>

      {error ? (
        <p
          id={`${selectId}-error`}
          role="alert"
          className="mt-2 text-xs text-danger"
        >
          {error}
        </p>
      ) : helperText ? (
        <p
          id={`${selectId}-helper`}
          className="mt-2 text-xs text-foreground-muted"
        >
          {helperText}
        </p>
      ) : null}
    </div>
  );
}
