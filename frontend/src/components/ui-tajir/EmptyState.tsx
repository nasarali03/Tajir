import { Box } from "lucide-react";
import type { ReactNode } from "react";

export function EmptyState({
  title,
  subtitle,
  action,
  icon,
}: {
  title: string;
  subtitle?: string;
  action?: ReactNode;
  icon?: ReactNode;
}) {
  return (
    <div className="text-center py-16 px-6">
      <div className="mx-auto size-16 rounded-2xl bg-brand-soft text-brand-soft-foreground grid place-items-center mb-4">
        {icon ?? <Box className="size-8" />}
      </div>
      <h3 className="text-lg font-semibold text-foreground">{title}</h3>
      {subtitle && <p className="mt-1 text-sm text-muted-foreground max-w-md mx-auto">{subtitle}</p>}
      {action && <div className="mt-5 flex justify-center">{action}</div>}
    </div>
  );
}
