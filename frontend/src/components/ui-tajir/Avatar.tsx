import { cn } from "@/lib/utils";
import { initials } from "@/lib/format";

export function Avatar({
  name,
  size = 32,
  variant = "brand",
  className,
}: {
  name: string;
  size?: number;
  variant?: "brand" | "soft";
  className?: string;
}) {
  const styles =
    variant === "brand"
      ? "bg-brand text-brand-foreground"
      : "bg-brand-soft text-brand-soft-foreground";
  return (
    <span
      className={cn(
        "inline-flex items-center justify-center rounded-full font-semibold shrink-0",
        styles,
        className,
      )}
      style={{ width: size, height: size, fontSize: size * 0.4 }}
    >
      {initials(name) || "?"}
    </span>
  );
}
