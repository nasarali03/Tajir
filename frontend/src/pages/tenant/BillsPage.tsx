import { Card } from "@/components/ui-tajir/Card";
import { Badge } from "@/components/ui-tajir/Badge";
import { Button } from "@/components/ui-tajir/Button";
import { SearchInput } from "@/components/ui-tajir/SearchInput";
import { Modal } from "@/components/ui-tajir/Modal";
import { Skeleton } from "@/components/ui-tajir/Skeleton";
import { ShowMore, useWindowed } from "@/components/ui-tajir/ShowMore";
import { toast } from "sonner";
import { useApproveBillCorrection, useBills, useUsers, type Bill } from "@/api/services";
import { useState, useMemo } from "react";
import { formatDate, formatPKR } from "@/lib/format";

export function BillsPage() {
  const { data, isLoading } = useBills();
  const { data: workers } = useUsers();
  const decide = useApproveBillCorrection();
  const [search, setSearch] = useState("");
  const [worker, setWorker] = useState("");
  const [status, setStatus] = useState("");
  const [open, setOpen] = useState<Bill | null>(null);

  const filtered = useMemo(
    () =>
      (data ?? []).filter(
        (b) =>
          (!search ||
            b.number.toLowerCase().includes(search.toLowerCase()) ||
            b.customerName.toLowerCase().includes(search.toLowerCase())) &&
          (!worker || b.workerId === worker) &&
          (!status || b.status === status),
      ),
    [data, search, worker, status],
  );
  const win = useWindowed(filtered, `${search}|${worker}|${status}`);

  const decideCorrection = (bill: Bill, approved: boolean) =>
    decide.mutate(
      { billId: bill.id, approved },
      {
        onSuccess: () => {
          toast.success(approved ? "Correction approved" : "Correction rejected");
          setOpen(null);
        },
        onError: () => toast.error("Could not update the correction request"),
      },
    );

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center gap-2">
        <SearchInput value={search} onChange={setSearch} placeholder="Search bills…" />
        <select
          value={worker}
          onChange={(e) => setWorker(e.target.value)}
          className="h-10 rounded-lg border border-input bg-surface px-3 text-sm"
        >
          <option value="">All workers</option>
          {(workers ?? []).map((w) => (
            <option key={w.id} value={String(w.id)}>
              {[w.first_name, w.last_name].filter(Boolean).join(" ") || w.username}
            </option>
          ))}
        </select>
        <select
          value={status}
          onChange={(e) => setStatus(e.target.value)}
          className="h-10 rounded-lg border border-input bg-surface px-3 text-sm"
        >
          <option value="">All statuses</option>
          <option value="confirmed">Confirmed</option>
          <option value="pending">Correction Pending</option>
          <option value="corrected">Corrected</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>

      <Card className="!p-0 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-muted/60 text-xs uppercase text-muted-foreground">
            <tr>
              <th className="text-left px-4 py-3">Bill #</th>
              <th className="text-left px-4 py-3">Customer</th>
              <th className="text-left px-4 py-3">Worker</th>
              <th className="text-left px-4 py-3">Items</th>
              <th className="text-left px-4 py-3">Total</th>
              <th className="text-left px-4 py-3">Paid</th>
              <th className="text-left px-4 py-3">Balance</th>
              <th className="text-left px-4 py-3">Status</th>
              <th className="text-left px-4 py-3">Date</th>
            </tr>
          </thead>
          <tbody>
            {isLoading
              ? Array.from({ length: 5 }).map((_, i) => (
                  <tr key={i}>
                    <td colSpan={9} className="p-3">
                      <Skeleton className="h-8" />
                    </td>
                  </tr>
                ))
              : win.shown.map((b) => (
                  <tr
                    key={b.id}
                    className="border-t border-border hover:bg-muted/30 cursor-pointer"
                    onClick={() => setOpen(b)}
                  >
                    <td className="px-4 py-3 font-medium">{b.number}</td>
                    <td className="px-4 py-3">{b.customerName}</td>
                    <td className="px-4 py-3 text-muted-foreground">{b.workerName}</td>
                    <td className="px-4 py-3">{b.items.length}</td>
                    <td className="px-4 py-3 font-semibold">{formatPKR(b.total)}</td>
                    <td className="px-4 py-3">{formatPKR(b.paid)}</td>
                    <td className="px-4 py-3 text-danger">{formatPKR(b.total - b.paid)}</td>
                    <td className="px-4 py-3">
                      <Badge
                        variant={
                          b.status === "confirmed" || b.status === "corrected"
                            ? "active"
                            : b.status === "pending"
                              ? "warning"
                              : "danger"
                        }
                      >
                        {b.status}
                      </Badge>
                    </td>
                    <td className="px-4 py-3 text-muted-foreground text-xs">
                      {formatDate(b.date)}
                    </td>
                  </tr>
                ))}
          </tbody>
        </table>
        <ShowMore remaining={win.remaining} onClick={win.more} />
      </Card>

      <Modal
        open={!!open}
        onClose={() => setOpen(null)}
        title={open ? `Bill ${open.number}` : ""}
        size="lg"
      >
        {open && (
          <div className="space-y-4">
            <div className="flex items-center gap-3">
              <Badge
                variant={
                  open.status === "confirmed" || open.status === "corrected"
                    ? "active"
                    : open.status === "pending"
                      ? "warning"
                      : "danger"
                }
              >
                {open.status}
              </Badge>
              <span className="text-sm text-muted-foreground">{formatDate(open.date)}</span>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="p-3 rounded-lg border border-border">
                <div className="text-xs text-muted-foreground">Customer</div>
                <div className="font-semibold">{open.customerName}</div>
              </div>
              <div className="p-3 rounded-lg border border-border">
                <div className="text-xs text-muted-foreground">Worker</div>
                <div className="font-semibold">{open.workerName}</div>
              </div>
            </div>
            <table className="w-full text-sm border border-border rounded-lg">
              <thead className="bg-muted/60 text-xs uppercase text-muted-foreground">
                <tr>
                  <th className="text-left px-3 py-2">Product</th>
                  <th className="text-left px-3 py-2">Qty</th>
                  <th className="text-left px-3 py-2">Unit</th>
                  <th className="text-right px-3 py-2">Price</th>
                  <th className="text-right px-3 py-2">Total</th>
                </tr>
              </thead>
              <tbody>
                {open.items.map((it, i) => (
                  <tr key={i} className="border-t border-border">
                    <td className="px-3 py-2">{it.name}</td>
                    <td className="px-3 py-2">{it.qty}</td>
                    <td className="px-3 py-2">{it.unit}</td>
                    <td className="px-3 py-2 text-right">{formatPKR(it.price)}</td>
                    <td className="px-3 py-2 text-right">{formatPKR(it.qty * it.price)}</td>
                  </tr>
                ))}
                <tr className="border-t border-border font-semibold bg-muted/40">
                  <td className="px-3 py-2" colSpan={4}>
                    Total
                  </td>
                  <td className="px-3 py-2 text-right">{formatPKR(open.total)}</td>
                </tr>
              </tbody>
            </table>
            {open.status === "pending" && (
              <div className="flex gap-2 justify-end">
                <Button
                  variant="danger"
                  loading={decide.isPending}
                  onClick={() => decideCorrection(open, false)}
                >
                  Reject
                </Button>
                <Button loading={decide.isPending} onClick={() => decideCorrection(open, true)}>
                  Approve Correction
                </Button>
              </div>
            )}
          </div>
        )}
      </Modal>
    </div>
  );
}
