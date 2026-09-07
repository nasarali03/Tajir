import { Card } from "@/components/ui-tajir/Card";
import { Badge } from "@/components/ui-tajir/Badge";
import { Button } from "@/components/ui-tajir/Button";
import { Modal } from "@/components/ui-tajir/Modal";
import { EmptyState } from "@/components/ui-tajir/EmptyState";
import { Skeleton } from "@/components/ui-tajir/Skeleton";
import { useBills, useRequestBillCorrection } from "@/api/services";
import { formatPKR } from "@/lib/format";
import { Receipt } from "lucide-react";
import { useMemo, useState } from "react";
import { toast } from "sonner";

function isToday(isoDate: string) {
  const d = new Date(isoDate);
  const now = new Date();
  return (
    d.getFullYear() === now.getFullYear() &&
    d.getMonth() === now.getMonth() &&
    d.getDate() === now.getDate()
  );
}

export function MyBillsPage() {
  const { data, isLoading, isError } = useBills();
  const requestCorrection = useRequestBillCorrection();
  const [expanded, setExpanded] = useState<string | null>(null);
  const [correcting, setCorrecting] = useState<string | null>(null);
  const [reason, setReason] = useState("");

  const myBillsToday = useMemo(() => (data ?? []).filter((b) => isToday(b.date)), [data]);

  const totalToday = myBillsToday.reduce((s, b) => s + b.total, 0);

  const submitCorrection = async () => {
    if (!correcting || !reason.trim()) {
      toast.error("Please describe what needs to be changed");
      return;
    }
    try {
      await requestCorrection.mutateAsync({ billId: correcting, notes: reason.trim() });
      toast.success("Correction request sent");
      setCorrecting(null);
      setReason("");
    } catch (e: unknown) {
      const err = e as { response?: { data?: { error?: string; detail?: string } } };
      const msg = err.response?.data?.error ?? err.response?.data?.detail ?? "Request failed";
      toast.error(typeof msg === "string" ? msg : "Request failed");
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-3">
        <Skeleton className="h-16" />
        <Skeleton className="h-28" />
        <Skeleton className="h-28" />
      </div>
    );
  }

  if (isError) {
    return (
      <p className="text-sm text-danger text-center py-8">
        Could not load bills. Check your permissions and try again.
      </p>
    );
  }

  if (myBillsToday.length === 0) {
    return (
      <EmptyState
        icon={<Receipt className="size-8" />}
        title="No bills yet today"
        subtitle="Your bills today will appear here."
      />
    );
  }

  return (
    <div className="space-y-3">
      <div className="bg-brand-soft border border-brand-soft-border rounded-xl p-3 text-center">
        <div className="text-xs text-brand-soft-foreground">
          Today · {new Date().toLocaleDateString("en-GB", { day: "numeric", month: "short" })}
        </div>
        <div className="text-base font-bold text-brand mt-1">
          My sales today: {formatPKR(totalToday)} ({myBillsToday.length} bills)
        </div>
      </div>

      {myBillsToday.map((b) => (
        <Card key={b.id} className="!p-4">
          <button
            type="button"
            className="w-full text-left"
            onClick={() => setExpanded(expanded === b.id ? null : b.id)}
          >
            <div className="flex justify-between text-xs text-muted-foreground">
              <span>{b.number}</span>
              <span>
                {new Date(b.date).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
              </span>
            </div>
            <div className="font-semibold text-base mt-1">{b.customerName}</div>
            <div className="text-xs text-muted-foreground truncate">
              {b.items.length} items —{" "}
              {b.items.map((it) => `${it.name} ×${it.qty} ${it.unit}`).join(", ")}
            </div>
            <div className="flex items-center justify-between mt-2">
              <span className="font-bold text-brand">{formatPKR(b.total)}</span>
              <Badge
                variant={
                  b.status === "confirmed"
                    ? "active"
                    : b.status === "pending"
                      ? "warning"
                      : "danger"
                }
              >
                {b.status}
              </Badge>
            </div>
          </button>
          {expanded === b.id && (
            <div className="border-t mt-3 pt-3 space-y-2">
              {b.items.map((it, i) => (
                <div key={i} className="flex justify-between text-sm">
                  <span>
                    {it.name}{" "}
                    <span className="text-muted-foreground">
                      ×{it.qty} {it.unit}
                    </span>
                  </span>
                  <span className="font-medium">{formatPKR(it.total)}</span>
                </div>
              ))}
              <div className="flex justify-between text-sm font-bold border-t pt-2">
                <span>Total</span>
                <span>{formatPKR(b.total)}</span>
              </div>
              {b.status === "confirmed" && (
                <Button
                  fullWidth
                  variant="secondary"
                  onClick={() => setCorrecting(b.id)}
                  className="!border-warning !text-warning-foreground"
                >
                  Request Correction
                </Button>
              )}
            </div>
          )}
        </Card>
      ))}

      <Modal
        open={!!correcting}
        onClose={() => {
          setCorrecting(null);
          setReason("");
        }}
        title="Correction Request"
      >
        <div className="space-y-3">
          <div>
            <label className="block text-sm font-medium mb-1.5">What needs to be changed?</label>
            <textarea
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              className="w-full rounded-lg border border-input p-2 text-sm"
              rows={4}
            />
          </div>
          <div className="flex justify-end gap-2">
            <Button
              variant="ghost"
              onClick={() => {
                setCorrecting(null);
                setReason("");
              }}
            >
              Cancel
            </Button>
            <Button onClick={submitCorrection} loading={requestCorrection.isPending}>
              Submit Request
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
