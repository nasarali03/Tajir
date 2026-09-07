import { cn } from "@/lib/utils";
import type { ReactNode } from "react";

type Variant = "active" | "trial" | "inactive" | "warning" | "info" | "purple" | "danger";

const map: Record<Variant, string> = {
  active: "bg-brand-soft text-brand-soft-foreground",
  trial: "bg-warning-soft text-[#633806]",
  inactive: "bg-muted text-muted-foreground",
  warning: "bg-warning-soft text-warning",
  info: "bg-brand-soft text-brand-soft-foreground",
  purple: "bg-accent-purple-soft text-accent-purple-foreground",
  danger: "bg-danger-soft text-danger",
};

export function Badge({
  variant = "info",
  children,
  className,
}: {
  variant?: Variant;
  children: ReactNode;
  className?: string;
}) {
  return (
    <span
      className={cn(
        "inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium capitalize",
        map[variant],
        className,
      )}
    >
      {children}
    </span>
  );
}
