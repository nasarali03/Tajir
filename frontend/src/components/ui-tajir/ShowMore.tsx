import { useEffect, useState } from "react";

/** Render-window for long lists: show `step` rows at a time so huge tenants don't freeze the tab. */
export function useWindowed<T>(rows: T[], resetKey: unknown, step = 200) {
  const [limit, setLimit] = useState(step);
  useEffect(() => setLimit(step), [resetKey, step]);
  return {
    shown: rows.slice(0, limit),
    remaining: Math.max(0, rows.length - limit),
    more: () => setLimit((l) => l + step),
  };
}

export function ShowMore({ remaining, onClick }: { remaining: number; onClick: () => void }) {
  if (remaining <= 0) return null;
  return (
    <div className="border-t border-border p-3 text-center">
      <button onClick={onClick} className="text-sm font-medium text-brand hover:underline">
        Show more ({remaining} remaining)
      </button>
    </div>
  );
}
