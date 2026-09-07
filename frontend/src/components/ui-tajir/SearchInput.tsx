import { Search, X } from "lucide-react";
import { Input } from "./Input";

export function SearchInput({
  value,
  onChange,
  placeholder = "Search...",
  className,
}: {
  value: string;
  onChange: (v: string) => void;
  placeholder?: string;
  className?: string;
}) {
  return (
    <div className={className}>
      <Input
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        leftIcon={<Search className="size-4" />}
        rightIcon={
          value ? (
            <button
              type="button"
              onClick={() => onChange("")}
              className="hover:text-foreground"
              aria-label="Clear"
            >
              <X className="size-4" />
            </button>
          ) : undefined
        }
      />
    </div>
  );
}
