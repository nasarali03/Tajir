import { cn } from "@/lib/utils";
import type { ReactNode } from "react";

export function StatCard({
  label,
  value,
  icon,
  tone = "teal",
}: {
  label: string;
  value: ReactNode;
  icon?: ReactNode;
  tone?: "teal" | "green" | "amber" | "purple";
}) {
  const tones: Record<string, string> = {
    teal: "bg-brand-soft text-brand-soft-foreground",
    green: "bg-green-100 text-green-700",
    amber: "bg-warning-soft text-warning",
    purple: "bg-accent-purple-soft text-accent-purple-foreground",
  };
  return (
    <div className="bg-surface border border-border rounded-xl p-5 shadow-sm">
      <div className="flex items-start justify-between">
        <div>
          <p className="label-tiny">{label}</p>
          <p className="mt-2 text-2xl font-bold text-foreground">{value}</p>
        </div>
        {icon && (
          <div className={cn("size-10 rounded-lg grid place-items-center", tones[tone])}>
            {icon}
          </div>
        )}
      </div>
    </div>
  );
}
